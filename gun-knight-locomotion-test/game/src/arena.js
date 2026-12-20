// Arena: the flat test ground. No house, no props to hide behind: a plaza of
// weathered stone slabs, an asphalt sprint lane, packed earth all round, ramps
// of 10 and 20 degrees, a flight of stairs to a platform, a 12 cm curb for the
// step-edge stumble, and a wind strip marked with streamers. Metric scale.
//
// Lighting: a physical sky (Rayleigh + Mie scattering, clouds) that also lights
// the scene through a prefiltered environment map, and a sun with cascaded soft
// shadows. Rain darkens the ground and fills its low spots with puddles.
import * as THREE from 'three/webgpu';
import {
	Fn, float, vec2, vec3, mix, clamp, smoothstep, abs, max, min, floor, fract, sin, step,
	positionWorld, mx_noise_float, mx_fractal_noise_float, mx_worley_noise_float, hash, uniform,
	texture, normalize, transformNormalToView, normalView, time, equirectUV, normalWorldGeometry, cameraPosition,
} from 'three/tsl';
import { SkyMesh } from 'three/addons/objects/SkyMesh.js';
import { CSMShadowNode } from 'three/addons/csm/CSMShadowNode.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { bumpNormal } from './materials.js';

export const LAYOUT = {
	plaza: 13,                                   // half size of the stone plaza
	lane: { x0: - 3.5, x1: 3.5, z0: 13, z1: 70 }, // asphalt sprint lane
	curb: { z: - 9, x0: - 7, x1: 7, h: 0.12 },
	ramps: [ { x: - 20, z: - 4, deg: 10, len: 8, w: 3 }, { x: - 20, z: 6, deg: 20, len: 5, w: 3 } ],
	stairs: { x: - 20, z: - 16, rise: 0.17, run: 0.3, steps: 6, w: 3 },
};

// ---------------------------------------------------------------- scanned PBR ground
// Poly Haven CC0 photogrammetry sets (assets/pbr/CREDITS.md), packed two maps a set
// to stay inside the 16-texture limit of a fragment shader:
//   <set>_cd.webp  albedo (sRGB) + height in alpha
//   <set>_nr.webp  OpenGL normal X, Y + roughness + ambient occlusion
const TL = new THREE.TextureLoader();
function pbrSet( name ) {

	const s = {};
	for ( const k of [ 'cd', 'nr' ] ) {

		const t = TL.load( `assets/pbr/${ name }_${ k }.webp` );
		t.wrapS = t.wrapT = THREE.RepeatWrapping;
		t.anisotropy = 8;
		t.premultiplyAlpha = false;
		if ( k === 'cd' ) t.colorSpace = THREE.SRGBColorSpace;
		s[ k ] = t;

	}

	return s;

}

/** One set at one UV: albedo, tangent-space normal (uv frame), ARM, height. */
function readSet( S, u ) {

	const cd = texture( S.cd, u ), nr = texture( S.nr, u );
	const nxy = nr.xy.mul( 2 ).sub( 1 );
	const nz = float( 1 ).sub( nxy.dot( nxy ) ).max( 0 ).sqrt();
	return {
		col: cd.rgb,
		nor: vec3( nxy, nz ),
		arm: vec3( nr.a, nr.b, 0 ), // as ARM: r = AO, g = roughness
		h: cd.a,
	};

}

/**
 * Anti-tiling: a second read of the same set turned 90 degrees, scaled and shifted, blended
 * in by a slow noise so the 2-3 m repeat never lines up across the field.
 */
function readSetVaried( S, u, mask ) {

	const A = readSet( S, u );
	const u2 = vec2( u.y, u.x.negate() ).mul( 0.83 ).add( vec2( 0.37, 0.61 ) );
	const B = readSet( S, u2 );
	// B's normal is in its turned frame: turn it back (see the uv2 mapping above)
	const nB = vec3( B.nor.y.negate(), B.nor.x, B.nor.z );
	return {
		col: mix( A.col, B.col, mask ),
		nor: mix( A.nor, nB, mask ),
		arm: mix( A.arm, B.arm, mask ),
		h: mix( A.h, B.h, mask ),
	};

}

/** Rain rings on standing water: each 25 cm cell drops a ring at its own time. */
const ripples = Fn( ( [ p, t ] ) => {

	let h = float( 0 );
	for ( const [ off, sp ] of [ [ 0, 1.3 ], [ 0.5, 1.7 ] ] ) {

		const q = p.mul( 4 ).add( off );
		const c = floor( q );
		const f = fract( q );
		const r1 = hash( c.x.mul( 13.1 ).add( c.y.mul( 7.7 ) ).add( off * 31 ) );
		const r2 = hash( c.x.mul( 3.3 ).add( c.y.mul( 17.9 ) ).add( off * 11 ) );
		const ctr = vec2( r1, r2 ).mul( 0.5 ).add( 0.25 );
		const ph = fract( t.mul( sp ).add( r1.mul( 7 ) ) );
		const d = f.sub( ctr ).length();
		const ringR = ph.mul( 0.45 );
		const band = smoothstep( 0.09, 0.0, abs( d.sub( ringR ) ) );
		h = h.add( sin( d.sub( ringR ).mul( 70 ) ).mul( band ).mul( ph.oneMinus().pow( 2 ) ) );

	}

	return h;

} );

function groundMaterial( wetness, rainU ) {

	const m = new THREE.MeshPhysicalNodeMaterial();
	const p = positionWorld.xz;
	const L = LAYOUT;
	const ax = abs( p.x ), az = abs( p.y );
	// zone masks
	const plaza = smoothstep( L.plaza + 0.15, L.plaza - 0.15, max( ax, az ) );
	const lane = smoothstep( 0.15, - 0.15, max( abs( p.x.sub( ( L.lane.x0 + L.lane.x1 ) / 2 ) ).sub( ( L.lane.x1 - L.lane.x0 ) / 2 ), abs( p.y.sub( ( L.lane.z0 + L.lane.z1 ) / 2 ) ).sub( ( L.lane.z1 - L.lane.z0 ) / 2 ) ) ).mul( plaza.oneMinus() );
	const earth = clamp( float( 1 ).sub( plaza ).sub( lane ), 0, 1 );

	// UVs: u along +x, v along -z, the frame PlaneGeometry would have (T=+x, B=-z, N=+y)
	const uvW = vec2( p.x, p.y.negate() );
	const vary = smoothstep( 0.3, 0.7, mx_noise_float( vec3( p.mul( 0.12 ), 5 ) ).mul( 0.5 ).add( 0.5 ) );
	const big = mx_fractal_noise_float( vec3( p.mul( 0.05 ), 1 ), 3, 2, 0.5 ).mul( 0.5 ).add( 0.5 ); // 20 m tone drift
	const C = readSetVaried( pbrSet( 'cobble' ), uvW.div( 2.4 ), vary );
	const A = readSet( pbrSet( 'asphalt' ), uvW.div( 3.0 ) );
	const F = readSetVaried( pbrSet( 'field' ), uvW.div( 2.6 ), vary );

	// lane markings painted on the asphalt: edge lines and a tick every 5 m
	const laneX = p.x.sub( ( L.lane.x0 + L.lane.x1 ) / 2 );
	const edgeLine = smoothstep( 0.06, 0.04, abs( abs( laneX ).sub( 3.2 ) ) );
	const tick = smoothstep( 0.07, 0.05, abs( fract( p.y.div( 5 ).add( 0.5 ) ).sub( 0.5 ).mul( 5 ) ) ).mul( step( abs( laneX ), 0.4 ) );
	const paint = clamp( edgeLine.add( tick ), 0, 1 ).mul( smoothstep( 0.25, 0.6, A.h ) ); // worn off the low aggregate

	// the forest floor reads as meadow: a green cast under the grass, stronger with distance
	// where the blades fade out and the ground alone has to carry the field
	const far = smoothstep( 8, 22, positionWorld.xz.sub( cameraPosition.xz ).length() );
	const meadow = mix( vec3( 0.11, 0.15, 0.045 ), vec3( 0.2, 0.22, 0.08 ), F.h );
	const fieldCol = mix( F.col, meadow, mix( float( 0.35 ), float( 0.75 ), far ) );
	let col = C.col.mul( plaza ).add( mix( A.col, vec3( 0.62, 0.6, 0.55 ), paint ).mul( lane ) ).add( fieldCol.mul( earth ) );
	col = col.mul( mix( float( 0.88 ), float( 1.1 ), big ) );
	const nTS = C.nor.mul( plaza ).add( A.nor.mul( lane ) ).add( F.nor.mul( earth ) );
	const arm = C.arm.mul( plaza ).add( A.arm.mul( lane ) ).add( F.arm.mul( earth ) );
	const hgt = C.h.mul( plaza ).add( A.h.mul( lane ) ).add( F.h.mul( earth ) );

	// --- rain: porous stone and soil darken, everything gets a water film, and water stands
	// in the low parts of the height map first (cobble joints, ruts) then in the broad dips
	const wet = wetness;
	const dips = mx_fractal_noise_float( vec3( p.mul( 0.3 ), 4 ), 3, 2, 0.5 ).mul( 0.5 ).add( 0.5 );
	// soil drinks the rain: the field only holds water in the deepest dips; cobble joints
	// fill first, then the low slabs; asphalt in its cracks and ruts
	const level = wet.mul( 0.46 );
	const surf = hgt.mul( 0.6 ).add( dips.mul( 0.4 ) ).add( lane.mul( 0.06 ) ).add( earth.mul( 0.16 ) );
	const puddle = smoothstep( 0.0, 0.035, level.sub( surf ) ).mul( step( 0.05, wet ) );
	const porosity = plaza.mul( 0.45 ).add( lane.mul( 0.3 ) ).add( earth.mul( 0.6 ) );
	col = col.mul( mix( float( 1 ), float( 1 ).sub( porosity ), wet.mul( 0.8 ) ) );
	col = mix( col, col.mul( 0.5 ), puddle ); // water over dark wet ground

	m.colorNode = col;
	const rough = arm.g;
	m.roughnessNode = mix( mix( rough, rough.mul( 0.4 ), wet ), float( 0.02 ), puddle );
	m.metalnessNode = float( 0 );
	m.aoNode = mix( arm.r, float( 1 ), puddle );

	// normals: the map's (nx, ny, nz) in the T=+x, B=-z, N=+y frame is (nx, nz, -ny) in world
	const nWorld = normalize( vec3( nTS.x, nTS.z, nTS.y.negate() ) );
	const nMap = transformNormalToView( nWorld );
	const rip = ripples( p, time ).mul( rainU );
	const nWater = bumpNormal( rip, 0.0015 );
	// a thin film already softens the relief; standing water flattens it
	m.normalNode = normalize( mix( mix( nMap, normalView, wet.mul( 0.35 ) ), nWater, puddle ) );
	return m;

}

function concreteMaterial( wetness ) {

	const m = new THREE.MeshPhysicalNodeMaterial();
	const p = positionWorld;
	const n = mx_fractal_noise_float( p.mul( 2.5 ), 4, 2, 0.5 ).mul( 0.5 ).add( 0.5 );
	const pores = smoothstep( 0.12, 0.05, mx_worley_noise_float( p.mul( 40 ) ) );
	const col = mix( vec3( 0.3, 0.29, 0.27 ), vec3( 0.42, 0.41, 0.38 ), n ).mul( pores.mul( - 0.4 ).add( 1 ) );
	m.colorNode = col.mul( mix( float( 1 ), float( 0.55 ), wetness ) );
	m.roughnessNode = mix( float( 0.85 ), float( 0.35 ), wetness );
	m.normalNode = bumpNormal( n.mul( 0.5 ).sub( pores ), 0.006 );
	return m;

}

// ---------------------------------------------------------------- sky photo helpers
const h2f = THREE.DataUtils.fromHalfFloat, f2h = THREE.DataUtils.toHalfFloat;
const texel = ( img, x, y, out ) => {

	const i = ( y * img.width + x ) * 4, d = img.data;
	const half = d instanceof Uint16Array;
	out[ 0 ] = half ? h2f( d[ i ] ) : d[ i ];
	out[ 1 ] = half ? h2f( d[ i + 1 ] ) : d[ i + 1 ];
	out[ 2 ] = half ? h2f( d[ i + 2 ] ) : d[ i + 2 ];
	return out;

};

/** Where the sun is in an equirect photo (its brightest texel), and the horizon colour. */
function skyInfo( tex ) {

	const img = tex.image, W = img.width, H = img.height, c = [ 0, 0, 0 ];
	let best = - 1, bx = 0, by = 0;
	for ( let y = 0; y < H / 2; y += 2 ) for ( let x = 0; x < W; x += 2 ) {

		texel( img, x, y, c );
		const l = c[ 0 ] * 0.2126 + c[ 1 ] * 0.7152 + c[ 2 ] * 0.0722;
		if ( l > best ) { best = l; bx = x; by = y; }

	}

	// row 0 is the zenith (equirectUV: v = asin(y) / pi + 0.5, shown with flipY)
	const el = ( 0.5 - ( by + 0.5 ) / H ) * Math.PI;
	const phi = ( ( bx + 0.5 ) / W - 0.5 ) * 2 * Math.PI;
	const dir = new THREE.Vector3( Math.cos( el ) * Math.cos( phi ), Math.sin( el ), Math.cos( el ) * Math.sin( phi ) );
	// horizon: the mean of the band 1-4 degrees up, all the way round
	const horizon = new THREE.Color( 0, 0, 0 );
	let n = 0;
	for ( let y = Math.floor( H * ( 0.5 - 4 / 180 ) ); y < H * ( 0.5 - 1 / 180 ); y ++ ) for ( let x = 0; x < W; x += 8 ) {

		texel( img, x, y, c );
		horizon.r += c[ 0 ]; horizon.g += c[ 1 ]; horizon.b += c[ 2 ]; n ++;

	}

	horizon.multiplyScalar( 1 / Math.max( 1, n ) );
	return { dir, horizon, peak: best };

}

/** A 1K copy with every texel's brightest channel held under `cap`, for prefiltered lighting. */
function clampedCopy( tex, cap ) {

	const img = tex.image, W = 1024, H = 512, sx = img.width / W, sy = img.height / H;
	const out = new Uint16Array( W * H * 4 ), c = [ 0, 0, 0 ];
	for ( let y = 0; y < H; y ++ ) for ( let x = 0; x < W; x ++ ) {

		texel( img, Math.floor( ( x + 0.5 ) * sx ), Math.floor( ( y + 0.5 ) * sy ), c );
		const m = Math.max( c[ 0 ], c[ 1 ], c[ 2 ] ), k = m > cap ? cap / m : 1;
		const i = ( y * W + x ) * 4;
		out[ i ] = f2h( c[ 0 ] * k ); out[ i + 1 ] = f2h( c[ 1 ] * k ); out[ i + 2 ] = f2h( c[ 2 ] * k ); out[ i + 3 ] = f2h( 1 );

	}

	const t = new THREE.DataTexture( out, W, H, THREE.RGBAFormat, THREE.HalfFloatType );
	t.mapping = THREE.EquirectangularReflectionMapping;
	t.colorSpace = tex.colorSpace;
	t.flipY = tex.flipY;
	t.minFilter = t.magFilter = THREE.LinearFilter;
	t.generateMipmaps = false;
	t.needsUpdate = true;
	return t;

}

export class Arena {

	constructor( renderer, scene, world, RAPIER, weather ) {

		this.renderer = renderer;
		this.scene = scene;
		this.world = world;
		this.RAPIER = RAPIER;
		this.weather = weather;
		this.colliders = [];
		this.buildSky();
		this.buildGround();
		this.buildFeatures();
		this.buildStreamers();

	}

	// ---------------------------------------------------------------- sky & sun
	buildSky() {

		const sky = new SkyMesh();
		sky.scale.setScalar( 4500 );
		sky.turbidity.value = 3.2;
		sky.rayleigh.value = 1.2;
		sky.mieCoefficient.value = 0.004;
		sky.mieDirectionalG.value = 0.82;
		sky.cloudCoverage.value = 0.35;
		sky.cloudDensity.value = 0.45;
		this.sky = sky;
		this.scene.add( sky );
		this.sunElevation = 38;
		this.sunAzimuth = 215;
		this.sunDir = new THREE.Vector3();
		const sun = new THREE.DirectionalLight( 0xfff1df, 5.2 );
		sun.castShadow = true;
		sun.shadow.mapSize.set( 2048, 2048 );
		sun.shadow.bias = - 0.0003;
		sun.shadow.normalBias = 0.025;
		sun.shadow.radius = 3; // soft PCF penumbra
		this.sun = sun;
		this.scene.add( sun, sun.target );
		this.hemi = new THREE.HemisphereLight( 0xbfd4ee, 0x5a4a3a, 0.08 );
		this.scene.add( this.hemi );
		this.scene.fog = new THREE.FogExp2( 0xb4c2d0, 0.0045 );
		this.setSun( this.sunElevation, this.sunAzimuth );
		this.useCSM = false;

	}

	enableCSM( camera, cascades = 3 ) {

		try {

			const csm = new CSMShadowNode( this.sun, { cascades, maxFar: 70, mode: 'practical', lightMargin: 40 } );
			csm.fade = true;
			this.sun.shadow.shadowNode = csm;
			this.csm = csm;
			this.useCSM = true;

		} catch ( e ) {

			console.warn( 'CSM unavailable, single shadow map', e );

		}

	}

	setSun( elevation, azimuth ) {

		const phi = THREE.MathUtils.degToRad( 90 - elevation ), theta = THREE.MathUtils.degToRad( azimuth );
		this.sunDir.setFromSphericalCoords( 1, phi, theta );
		this.sky.sunPosition.value.copy( this.sunDir );
		// low sun goes warmer: an approximate 5600 K midday to 3500 K near the horizon
		const k = THREE.MathUtils.clamp( elevation / 40, 0, 1 );
		this.sun.color.setRGB( 1, 0.78 + 0.17 * k, 0.6 + 0.3 * k );
		this.envDirty = true;

	}

	/**
	 * Photographed skies (Poly Haven CC0, assets/sky): real cumulus over a clear sun for dry
	 * weather and a full overcast for rain, cross-faded with the rain. The sun light is put
	 * where the sun is in the photo, so the shadows agree with the sky.
	 */
	async loadSky() {

		this.pmrem = this.pmrem || new THREE.PMREMGenerator( this.renderer );
		const load = ( f ) => new HDRLoader().loadAsync( f );
		let sun, ov;
		try {

			[ sun, ov ] = await Promise.all( [ load( 'assets/sky/sun_4k.hdr' ), load( 'assets/sky/overcast_2k.hdr' ) ] );

		} catch ( e ) {

			console.warn( 'sky photos missing, keeping the physical sky', e );
			return;

		}

		for ( const t of [ sun, ov ] ) {

			t.mapping = THREE.EquirectangularReflectionMapping;
			t.generateMipmaps = false;

		}

		const info = skyInfo( sun );
		// turn the photo about the vertical so its sun stands where the arena's sun was
		// (front-left of the knight's usual heading, behind the camera): he is lit, not backlit
		const want = new THREE.Vector3().setFromSphericalCoords( 1, THREE.MathUtils.degToRad( 90 - this.sunElevation ), THREE.MathUtils.degToRad( this.sunAzimuth ) );
		const turn = Math.atan2( want.x, want.z ) - Math.atan2( info.dir.x, info.dir.z );
		info.dir.applyAxisAngle( new THREE.Vector3( 0, 1, 0 ), turn );
		this.skyTurn = turn;
		this.scene.environmentRotation.set( 0, turn, 0 );
		this.sunDir.copy( info.dir );
		this.sky.sunPosition.value.copy( info.dir );
		this.fogSun = info.horizon;
		this.fogOver = skyInfo( ov ).horizon;
		// lighting: a 1K copy with the sun's core clamped, or the sun would light twice
		// (once from the directional light, once from the environment)
		this.envSun = this.pmrem.fromEquirectangular( clampedCopy( sun, 2 ) );
		this.envOver = this.pmrem.fromEquirectangular( clampedCopy( ov, 2 ) );
		this.uOver = this.uOver || uniform( 0 );
		this.uSkyGain = uniform( 1 );
		// below the horizon the "pure sky" photos hold a mirrored sky: hold the horizon instead
		const d = normalWorldGeometry;
		const ct = Math.cos( turn ), st = Math.sin( turn );
		const dir = normalize( vec3( d.x.mul( ct ).sub( d.z.mul( st ) ), max( d.y, 0.012 ), d.x.mul( st ).add( d.z.mul( ct ) ) ) );
		const uvS = equirectUV( dir );
		this.scene.backgroundNode = mix( texture( sun, uvS ).rgb, texture( ov, uvS ).rgb, this.uOver ).mul( this.uSkyGain );
		this.scene.remove( this.sky );
		this.hdr = true;
		this._envAt = - 1;
		this.setSunFromDir( info.dir );

	}

	setSunFromDir( dir ) {

		this.sunDir.copy( dir ).normalize();
		const k = THREE.MathUtils.clamp( this.sunDir.y / 0.5, 0, 1 );
		this.sun.color.setRGB( 1, 0.8 + 0.16 * k, 0.64 + 0.28 * k );

	}

	/** Prefiltered sky lighting; redone when the weather turns. */
	updateEnvironment() {

		this.envDirty = false;
		if ( this.hdr ) {

			this.scene.environment = this._envAt > 0.5 ? this.envOver.texture : this.envSun.texture;
			// sky light about a quarter of the direct sun on a clear day, as measured outdoors
			this.scene.environmentIntensity = 0.6;
			return;

		}

		this.pmrem = this.pmrem || new THREE.PMREMGenerator( this.renderer );
		const envScene = new THREE.Scene();
		const s = new SkyMesh();
		s.scale.setScalar( 100 );
		for ( const k of [ 'turbidity', 'rayleigh', 'mieCoefficient', 'mieDirectionalG', 'cloudCoverage', 'cloudDensity' ] ) s[ k ].value = this.sky[ k ].value;
		s.sunPosition.value.copy( this.sunDir );
		s.showSunDisc.value = 0;
		envScene.add( s );
		// the ground: steel facing down reflects sunlit stone, not more sky
		const g = new THREE.Mesh( new THREE.CircleGeometry( 90, 48 ).rotateX( - Math.PI / 2 ), new THREE.MeshBasicMaterial( { color: new THREE.Color( this.groundRadiance ?? 0.2, ( this.groundRadiance ?? 0.2 ) * 0.95, ( this.groundRadiance ?? 0.2 ) * 0.88 ) } ) );
		g.position.y = - 1.6;
		envScene.add( g );
		this.pmrem = this.pmrem || new THREE.PMREMGenerator( this.renderer );
		const rt = this.pmrem.fromScene( envScene, 0.02, 0.1, 400 );
		this.envRT?.dispose();
		this.envRT = rt;
		this.scene.environment = rt.texture;
		this.scene.environmentIntensity = 0.5;

	}

	/** Follow the knight with the sun's shadow and react to the weather. */
	update( dt, focus ) {

		const w = this.weather;
		const overcast = Math.max( w.rain, 0 );
		this.sky.cloudCoverage.value = 0.35 + 0.5 * overcast;
		this.sky.cloudDensity.value = 0.45 + 0.4 * overcast;
		this.sky.turbidity.value = 3.2 + 6 * overcast;
		this.sun.intensity = 6.0 * ( 1 - 0.85 * overcast );
		this.hemi.intensity = 0.08 + 0.3 * overcast;
		this.scene.fog.density = 0.0045 + 0.012 * overcast;
		if ( this.hdr ) {

			this.uOver.value = overcast;
			// fog takes the colour of the photo's horizon, so the ground meets the sky
			this._fog = this._fog || new THREE.Color();
			this._fog.copy( this.fogSun ).lerp( this.fogOver, overcast ).multiplyScalar( this.fogGain ?? 1 );
			this.scene.fog.color.copy( this._fog );

		} else this.scene.fog.color.setRGB( 0.62 - 0.2 * overcast, 0.68 - 0.2 * overcast, 0.75 - 0.2 * overcast );
		if ( this.uRain ) this.uRain.value = w.rain;
		const flip = Math.abs( overcast - ( this._envAt ?? - 1 ) ) > 0.2;
		if ( flip || this.envDirty ) {

			this._envAt = overcast;
			this.updateEnvironment();

		}

		if ( ! this.useCSM ) {

			const s = this.sun.shadow.camera;
			const r = 7;
			s.left = - r; s.right = r; s.top = r; s.bottom = - r; s.near = 1; s.far = 80;
			s.updateProjectionMatrix();
			// snap to shadow texels so the edges do not crawl as he walks
			const texel = ( 2 * r ) / this.sun.shadow.mapSize.x;
			const fx = Math.round( focus.x / texel ) * texel, fz = Math.round( focus.z / texel ) * texel;
			this.sun.target.position.set( fx, 0, fz );

		} else this.sun.target.position.set( focus.x, 0, focus.z );

		this.sun.position.copy( this.sun.target.position ).addScaledVector( this.sunDir, 40 );
		this.updateStreamers( dt );

	}

	// ---------------------------------------------------------------- ground
	buildGround() {

		const geo = new THREE.PlaneGeometry( 240, 240, 1, 1 ).rotateX( - Math.PI / 2 );
		this.uRain = uniform( 0 );
		const g = new THREE.Mesh( geo, groundMaterial( this.weather.wetness, this.uRain ) );
		g.receiveShadow = true;
		g.name = 'ground';
		this.scene.add( g );
		this.ground = g;
		const R = this.RAPIER;
		const body = this.world.createRigidBody( R.RigidBodyDesc.fixed().setTranslation( 0, - 0.5, 0 ) );
		this.world.createCollider( R.ColliderDesc.cuboid( 120, 0.5, 120 ).setFriction( 0.9 ), body );

	}

	box( w, h, d, x, y, z, rx = 0, mat = this.concrete ) {

		const mesh = new THREE.Mesh( new THREE.BoxGeometry( w, h, d ), mat );
		mesh.position.set( x, y, z );
		mesh.rotation.x = rx;
		mesh.castShadow = mesh.receiveShadow = true;
		this.scene.add( mesh );
		const R = this.RAPIER;
		const q = new THREE.Quaternion().setFromEuler( mesh.rotation );
		const body = this.world.createRigidBody( R.RigidBodyDesc.fixed().setTranslation( x, y, z ).setRotation( q ) );
		this.colliders.push( this.world.createCollider( R.ColliderDesc.cuboid( w / 2, h / 2, d / 2 ).setFriction( 0.9 ), body ) );
		return mesh;

	}

	buildFeatures() {

		this.concrete = concreteMaterial( this.weather.wetness );
		const L = LAYOUT;
		// curb for the step-edge stumble: 12 cm high
		const c = L.curb;
		this.box( c.x1 - c.x0, c.h, 0.3, ( c.x0 + c.x1 ) / 2, c.h / 2, c.z );
		// ramps, run along +z, each with a landing at the top and a way down at the back
		for ( const r of L.ramps ) {

			const a = THREE.MathUtils.degToRad( r.deg );
			const top = Math.sin( a ) * r.len;
			const t = 0.3;
			// a slab tilted about x: its upper surface goes from ground at z0 to `top` at z1
			const zc = r.z - Math.cos( a ) * r.len / 2;
			this.box( r.w, t, r.len, r.x, top / 2 - Math.cos( a ) * t / 2, zc, - a ); // negative: the +z end is the high one
			this.box( r.w, top, 2, r.x, top / 2, r.z + 1 - 0.01 );

		}

		// stairs to a platform, and a second flight down the far side
		const s = L.stairs;
		for ( let i = 0; i < s.steps; i ++ ) {

			const h = s.rise * ( i + 1 );
			this.box( s.w, h, s.run, s.x, h / 2, s.z + i * s.run );

		}

		const ph = s.rise * s.steps;
		this.box( s.w, ph, 3, s.x, ph / 2, s.z + s.steps * s.run + 1.5 - 0.15 );
		for ( let i = 0; i < s.steps; i ++ ) {

			const h = ph - s.rise * ( i + 1 );
			if ( h > 0.01 ) this.box( s.w, h, s.run, s.x, h / 2, s.z + s.steps * s.run + 3 - 0.15 + i * s.run + s.run / 2 );

		}

	}

	// ---------------------------------------------------------------- wind streamers
	buildStreamers() {

		// poles with cloth streamers along the wind strip and at the plaza corners:
		// they show the wind field at a glance (Verlet ribbons, 2 x 12 points)
		const Z = this.weather.zone;
		const spots = [];
		for ( let z = - 24; z <= 24; z += 8 ) spots.push( [ Z.x0, z ], [ Z.x1, z ] );
		for ( const [ x, z ] of [ [ - 13, - 13 ], [ 13, - 13 ], [ - 13, 13 ], [ 13, 13 ] ] ) spots.push( [ x, z ] );
		const poleMat = new THREE.MeshStandardNodeMaterial( { color: 0x2a2622, roughness: 0.6, metalness: 0.6 } );
		const clothMat = new THREE.MeshStandardNodeMaterial( { color: 0xb8421d, roughness: 0.85, side: THREE.DoubleSide } );
		const zoneMat = new THREE.MeshStandardNodeMaterial( { color: 0xd8b23a, roughness: 0.85, side: THREE.DoubleSide } );
		this.streamers = [];
		const N = 12, H = 3.2;
		for ( const [ x, z ] of spots ) {

			const pole = new THREE.Mesh( new THREE.CylinderGeometry( 0.03, 0.04, H, 8 ), poleMat );
			pole.position.set( x, H / 2, z );
			pole.castShadow = true;
			this.scene.add( pole );
			const geo = new THREE.BufferGeometry();
			const pos = new Float32Array( N * 2 * 3 );
			geo.setAttribute( 'position', new THREE.BufferAttribute( pos, 3 ) );
			const idx = [];
			for ( let i = 0; i < N - 1; i ++ ) idx.push( i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2 );
			geo.setIndex( idx );
			const inZone = Math.abs( x - Z.x0 ) < 0.1 || Math.abs( x - Z.x1 ) < 0.1;
			const mesh = new THREE.Mesh( geo, inZone ? zoneMat : clothMat );
			mesh.frustumCulled = false;
			mesh.castShadow = true;
			this.scene.add( mesh );
			const p = [], q = [];
			for ( let i = 0; i < N; i ++ ) for ( let j = 0; j < 2; j ++ ) {

				const v = new THREE.Vector3( x + i * 0.12, H - 0.05 - j * 0.3, z );
				p.push( v ); q.push( v.clone() );

			}

			this.streamers.push( { mesh, p, q, x, z, H, N } );

		}

	}

	updateStreamers( dt ) {

		const h = Math.min( dt, 1 / 30 );
		const seg = 0.12, wid = 0.3, g = - 9.8;
		const w = new THREE.Vector3();
		for ( const s of this.streamers ) {

			const { p, q, N } = s;
			for ( let k = 0; k < p.length; k ++ ) {

				const i = k >> 1;
				if ( i === 0 ) continue;
				const v = p[ k ].clone().sub( q[ k ] );
				q[ k ].copy( p[ k ] );
				this.weather.at( p[ k ], w );
				// cloth drag: relative air speed pushes the ribbon, flapping comes from the curl noise
				const rel = w.sub( v.clone().divideScalar( h ) );
				v.multiplyScalar( 0.985 ).addScaledVector( rel, 0.9 * h * h * 6 ).add( new THREE.Vector3( 0, g * h * h * 0.35, 0 ) );
				p[ k ].add( v );

			}

			for ( let it = 0; it < 4; it ++ ) {

				p[ 0 ].set( s.x, s.H - 0.05, s.z );
				p[ 1 ].set( s.x, s.H - 0.35, s.z );
				for ( let i = 0; i < N - 1; i ++ ) for ( let j = 0; j < 2; j ++ ) this.link( p[ i * 2 + j ], p[ ( i + 1 ) * 2 + j ], seg, i === 0 );
				for ( let i = 1; i < N; i ++ ) this.link( p[ i * 2 ], p[ i * 2 + 1 ], wid, false );

			}

			const a = s.mesh.geometry.attributes.position;
			for ( let k = 0; k < p.length; k ++ ) a.setXYZ( k, p[ k ].x, p[ k ].y, p[ k ].z );
			a.needsUpdate = true;
			s.mesh.geometry.computeVertexNormals();

		}

	}

	link( a, b, len, pinA ) {

		const d = b.clone().sub( a );
		const l = d.length() || 1e-6;
		const e = ( l - len ) / l;
		if ( pinA ) b.addScaledVector( d, - e );
		else {

			a.addScaledVector( d, e * 0.5 );
			b.addScaledVector( d, - e * 0.5 );

		}

	}

}
