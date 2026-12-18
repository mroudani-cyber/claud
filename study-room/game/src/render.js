// Rendering: a raster pipeline to play in, a path tracer for the real image.
//
// Hybrid mode (default) draws the raster pipeline while you move and hands
// over to the path tracer once the camera has been still for a moment; the
// path traced image keeps refining, then Intel OIDN denoises it.
import * as THREE from 'three/webgpu';
import {
	pass, mrt, output, diffuseColor, normalView, packNormalToRGB, unpackRGBToNormal, sample, velocity,
	metalness, roughness, vec2, vec3, vec4, uniform, convertToTexture, screenUV, builtinAOContext,
	smoothstep, mix, float, pow, abs, clamp, max,
} from 'three/tsl';
import { ssr } from 'three/addons/tsl/display/SSRNode.js';
import { ssgi } from 'three/addons/tsl/display/SSGINode.js';
import { ao as gtao } from 'three/addons/tsl/display/GTAONode.js';
import { traa } from 'three/addons/tsl/display/TRAANode.js';
import { smaa } from 'three/addons/tsl/display/SMAANode.js';
import { fxaa } from 'three/addons/tsl/display/FXAANode.js';
import { fsr1 } from 'three/addons/tsl/display/FSR1Node.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { godrays } from 'three/addons/tsl/display/GodraysNode.js';
import { WebGPUPathTracer, OIDNDenoiser, FSRUpscaler, FogVolumeNodeMaterial } from 'three-gpu-pathtracer/webgpu';
import { Upscaler } from '@pmndrs/upscaler';
import { initUNetFromURL } from 'oidn-webgpu';

export class StudyRenderer {

	constructor( renderer, scene, camera, settings, lights ) {

		this.renderer = renderer;
		this.scene = scene;
		this.camera = camera;
		this.settings = settings;
		this.lights = lights; // { sun, points }
		this.pipeline = null;
		this.pipelineError = null;
		this.tracer = null;
		this.tracerReady = false;
		this.tracerError = null;
		this.mode = 'raster'; // what drew the last frame
		this.stillTime = 0;
		this.exposure = uniform( 1 );
		this.dirty = { pipeline: true, tracerScene: false };
		this.fog = null;

		settings.addEventListener( 'change', ( e ) => this.onSetting( e.detail.key ) );
		this.applyShadows();
		this.applyAnisotropy();

	}

	onSetting( key ) {

		if ( [ 'ssr', 'ssgi', 'ao', 'aa', 'godrays', 'bloom', 'renderScale', 'upscaler', 'sharpness', 'shadows' ].includes( key ) ) this.dirty.pipeline = true;
		if ( key === 'shadows' ) this.applyShadows();
		if ( key === 'textureQuality' ) this.applyAnisotropy();
		if ( this.tracer ) this.configureTracer( key );

	}

	applyShadows() {

		const size = this.settings.get( 'shadows' );
		const sun = this.lights.sun;
		sun.castShadow = size > 0;
		if ( size > 0 ) {

			sun.shadow.mapSize.set( size, size );
			sun.shadow.map?.dispose();
			sun.shadow.map = null;

		}

		this.renderer.shadowMap.enabled = size > 0;
		this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

	}

	applyAnisotropy() {

		const a = Math.min( this.settings.get( 'textureQuality' ), this.renderer.getMaxAnisotropy?.() ?? 16 );
		this.scene.traverse( ( o ) => {

			if ( ! o.material ) return;
			for ( const m of Array.isArray( o.material ) ? o.material : [ o.material ] ) {

				for ( const k of [ 'map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap' ] ) {

					if ( m[ k ] && m[ k ].anisotropy !== a ) {

						m[ k ].anisotropy = a;
						m[ k ].needsUpdate = true;

					}

				}

			}

		} );

	}

	// ------------------------------------------------------------------ raster
	buildPipeline() {

		this.dirty.pipeline = false;
		this.pipeline?.dispose?.();
		this.pipeline = null;
		const s = this.settings;
		const camera = this.camera;
		try {

			const pipeline = new THREE.RenderPipeline( this.renderer );
			const scenePass = pass( this.scene, camera );
			const scale = s.get( 'renderScale' );
			const useFsr = scale < 0.999 && s.get( 'upscaler' ) === 'fsr';
			if ( scale < 0.999 ) scenePass.setResolutionScale( scale );

			const needsMRT = s.get( 'ssr' ) || s.get( 'ssgi' ) || s.get( 'aa' ) === 'traa';
			if ( needsMRT ) {

				scenePass.setMRT( mrt( {
					output, diffuseColor, normal: packNormalToRGB( normalView ),
					metalrough: vec2( metalness, roughness ), velocity,
				} ) );

			}

			// ambient occlusion darkens only indirect light: a sunlit wall stays sunlit
			// (multiplying the whole image by AO is what painted grey smudges on the walls)
			if ( s.get( 'ao' ) && ! s.get( 'ssgi' ) ) {

				const pre = pass( this.scene, camera );
				if ( scale < 0.999 ) pre.setResolutionScale( scale );
				pre.setMRT( mrt( { output: normalView } ) );
				const ao = gtao( pre.getTextureNode( 'depth' ), pre.getTextureNode(), camera );
				ao.radius.value = 0.35;
				ao.distanceExponent.value = 1.5;
				ao.thickness.value = 0.6;
				scenePass.contextNode = builtinAOContext( ao.getTextureNode().sample( screenUV ).r );

			}

			let color = scenePass.getTextureNode( 'output' );
			const depth = scenePass.getTextureNode( 'depth' );
			let normal = null;
			if ( needsMRT ) {

				const normalTex = scenePass.getTextureNode( 'normal' );
				normal = sample( ( uv ) => unpackRGBToNormal( normalTex.sample( uv ) ) );

			}

			if ( s.get( 'ssgi' ) ) {

				// screen-space GI: bounce light from the sunlit rug onto the walls. Its
				// occlusion term is applied gently: it would otherwise also darken
				// direct light, the shadow-like smudges seen on walls
				const diffuse = scenePass.getTextureNode( 'diffuseColor' );
				const gi = ssgi( color, depth, normal, camera );
				gi.sliceCount.value = 2;
				gi.stepCount.value = 12;
				gi.radius.value = 2.5;
				gi.thickness.value = 0.25;
				gi.aoIntensity.value = 0.6;
				gi.giIntensity.value = 4;
				color = vec4( color.rgb.mul( mix( float( 1 ), gi.a, 0.35 ) ).add( diffuse.rgb.mul( gi.rgb ) ), color.a );

			}

			if ( s.get( 'ssr' ) ) {

				// reflections only where a real surface would show them: glossy materials
				// (varnished floor, glass, brass, polished wood), weighted by Fresnel.
				// Rough plaster, fabric and paper reflect nothing.
				const mr = scenePass.getTextureNode( 'metalrough' );
				const refl = ssr( convertToTexture( color ), depth, normal, {
					metalnessNode: mr.r, roughnessNode: max( mr.g, mix( float( 0.3 ), float( 0 ), mr.r ) ), reflectNonMetals: true, camera, // blur: wax and varnish are never mirror-sharp
				} );
				refl.maxDistance.value = 2.5;
				refl.thickness.value = 0.015; // thin: thick hit tests smear false reflections
				refl.quality.value = 0.6;
				refl.screenEdgeFade.value = 0.25;
				refl.blurQuality = 2;
				const rough = mr.g;
				const metal = mr.r;
				const n = normal.sample( screenUV );
				const cosT = clamp( abs( n.z ), 0, 1 ); // view-space normal facing the camera
				// Fresnel with roughness (Schlick, Lagarde): rough surfaces never go
				// mirror-like at grazing angles, which is what made the floor read as water
				const f0 = mix( float( 0.04 ), float( 0.7 ), metal );
				const fmax = max( float( 1 ).sub( rough ), f0 );
				const fresnel = f0.add( fmax.sub( f0 ).mul( pow( float( 1 ).sub( cosT ), 5 ) ) );
				// per material: glass and polished brass fully, varnished wood a soft
				// sheen, plaster, fabric, paper and the rug nothing at all
				const gloss = pow( float( 1 ).sub( smoothstep( 0.04, 0.38, rough ) ), 2 );
				// the reflection is light added on top of the surface's own colour
				// (the raster's sky reflection is dim indoors); dielectrics are capped
				// so the wood grain always shows through
				const cap = mix( float( 0.15 ), float( 0.85 ), metal );
				const k = clamp( refl.a.mul( gloss ).mul( max( fresnel, metal.mul( 0.6 ) ) ), 0, cap );
				color = vec4( color.rgb.add( refl.rgb.mul( k ) ).sub( color.rgb.mul( k ).mul( metal ) ), color.a );

			}

			if ( s.get( 'godrays' ) && this.lights.sun.castShadow ) {

				const rays = godrays( depth, camera, this.lights.sun );
				const tint = vec3( ...this.lights.sun.color.toArray() );
				color = vec4( color.rgb.add( rays.r.mul( tint ).mul( 0.35 ) ), color.a );

			}

			if ( s.get( 'bloom' ) ) color = color.add( bloom( color, 0.12, 0.4, 0.85 ) );

			const aa = s.get( 'aa' );
			if ( aa === 'traa' ) color = traa( color, depth, scenePass.getTextureNode( 'velocity' ), camera );
			else if ( aa === 'smaa' ) color = smaa( color );
			else if ( aa === 'fxaa' ) color = fxaa( color );

			if ( useFsr ) color = fsr1( color, 2 - 2 * s.get( 'sharpness' ) );

			pipeline.outputNode = color;
			this.pipeline = pipeline;
			this.pipelineError = null;

		} catch ( err ) {

			// keep playing on the plain forward renderer
			console.warn( 'post-processing disabled:', err );
			this.pipelineError = err.message;
			this.pipeline = null;

		}

	}

	// ------------------------------------------------------------------ path tracer
	async initTracer( onProgress ) {

		if ( this.tracer || this.tracerError ) return;
		try {

			const t = new WebGPUPathTracer( this.renderer );
			t.addEventListener( 'progress', ( e ) => onProgress?.( e ) );
			this.tracer = t;
			this.updateFog();
			this.configureTracer();
			await this.asTraced( () => t.setScene( this.scene, this.camera ) );
			this.tracerReady = true;

		} catch ( err ) {

			console.warn( 'path tracer unavailable:', err );
			this.tracerError = err.message;
			this.tracer = null;

		}

	}

	updateFog() {

		// a box of faint dust filling the room: the path tracer scatters the
		// sunbeam through it physically (single scattering, like Cycles)
		const want = this.settings.get( 'ptFog' );
		if ( want && ! this.fog ) {

			const room = this.scene.getObjectByName( 'floor' );
			const box = new THREE.Box3().setFromObject( room );
			const size = box.getSize( new THREE.Vector3() );
			const geo = new THREE.BoxGeometry( size.x - 0.1, 3.0, size.z - 0.1 );
			const mat = Object.assign( new FogVolumeNodeMaterial( { color: 0xfff4e6 } ), { density: 0.012 } );
			this.fog = new THREE.Mesh( geo, mat );
			this.fog.position.set( ( box.min.x + box.max.x ) / 2, 1.55, ( box.min.z + box.max.z ) / 2 );
			this.fog.visible = true;
			this.fog.layers.set( 1 ); // not drawn by the raster pipeline
			this.scene.add( this.fog );
			this.dirty.tracerScene = true;

		} else if ( ! want && this.fog ) {

			this.scene.remove( this.fog );
			this.fog = null;
			this.dirty.tracerScene = true;

		}

	}

	configureTracer( key ) {

		const t = this.tracer;
		if ( ! t ) return;
		const s = this.settings;
		t.maxBounces = s.get( 'ptBounces' );
		t.maxSamples = s.get( 'ptSamples' );
		t.renderScale = s.get( 'ptScale' );
		t.targetFrameTime = s.get( 'ptFrameBudget' );
		t.maxFogBounces = 1;
		t.filterGlossyFactor = 0.5;
		t.clampIndirect = 8;
		t.minSamples = 1;
		t.renderDelay = 0;
		t.fadeDuration = 300;
		if ( ! key || key === 'ptDenoise' ) {

			t.setDenoiser( s.get( 'ptDenoise' ) ? new OIDNDenoiser( {
				initUNetFromURL, auxWeightsUrl: 'oidn/rt_hdr_alb_nrm.tza',
			} ) : null );

		}

		if ( ! key || key === 'ptUpscale' || key === 'ptScale' ) {

			const fsr = s.get( 'ptUpscale' ) === 'fsr' && s.get( 'ptScale' ) < 0.999;
			t.setUpscaler( fsr ? new FSRUpscaler( { Upscaler, sharpness: 0.3 } ) : null );

		}

		if ( key === 'ptFog' ) this.updateFog();
		t.reset();

	}

	// The raster image fakes some light (fills, dimmed lamps, dim sky
	// indoors); the path tracer must see the physical values instead.
	asTraced( fn ) {

		const s = this.scene;
		const saved = [];
		s.traverse( ( o ) => {

			if ( o.userData.rasterOnly ) {

				saved.push( [ o, 'visible', o.visible ] );
				o.visible = false;

			} else if ( o.isLight && o.userData.ptIntensity !== undefined ) {

				saved.push( [ o, 'intensity', o.intensity ] );
				o.intensity = o.userData.ptIntensity;

			}

		} );
		const env = s.environmentIntensity;
		s.environmentIntensity = 1;
		try {

			return fn();

		} finally {

			s.environmentIntensity = env;
			for ( const [ o, k, v ] of saved ) o[ k ] = v;

		}

	}

	// called after objects move (chess pieces, other players)
	transformsChanged() {

		if ( this.tracerReady ) this.tracer.updateTransforms();

	}

	// called after objects are added or removed (a player joins, a promotion)
	structureChanged() {

		this.dirty.tracerScene = true;

	}

	// ------------------------------------------------------------------ frame
	render( dt, cameraMoving ) {

		const s = this.settings;
		this.renderer.toneMappingExposure = this.baseExposure * Math.pow( 2, s.get( 'exposure' ) );
		const want = s.get( 'renderer' );
		this.stillTime = cameraMoving ? 0 : this.stillTime + dt;
		const tracing = this.tracerReady && (
			want === 'path' || ( want === 'hybrid' && this.stillTime > s.get( 'ptStillDelay' ) ) || this.photoMode );

		if ( tracing ) {

			// entering a still: let the game bring the tracer's copy of
			// moving things (skinned bodies, simulated hair) up to date
			if ( this.mode !== 'path' && this.tracerReady ) this.beforeTrace?.();
			if ( this.dirty.tracerScene ) {

				this.dirty.tracerScene = false;
				this.asTraced( () => this.tracer.setScene( this.scene, this.camera ) );

			}

			if ( this.mode !== 'path' || cameraMoving ) this.tracer.updateCamera();
			this.tracer.renderSample();
			// until the first full sample lands, keep showing the raster frame
			if ( this.samples >= 1 || want === 'path' ) {

				this.mode = 'path';
				return;

			}

		}

		this.mode = 'raster';
		if ( this.dirty.pipeline ) this.buildPipeline();
		if ( this.pipeline ) this.pipeline.render();
		else this.renderer.render( this.scene, this.camera );

	}

	get samples() {

		return this.tracer?._lastSampleCounts?.min ?? 0;

	}

}
