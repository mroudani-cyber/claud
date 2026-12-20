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
} from 'three/tsl';
import { SkyMesh } from 'three/addons/objects/SkyMesh.js';
import { CSMShadowNode } from 'three/addons/csm/CSMShadowNode.js';
import { bumpNormal } from './materials.js';

export const LAYOUT = {
	plaza: 13,                                   // half size of the stone plaza
	lane: { x0: - 3.5, x1: 3.5, z0: 13, z1: 70 }, // asphalt sprint lane
	curb: { z: - 9, x0: - 7, x1: 7, h: 0.12 },
	ramps: [ { x: - 20, z: - 4, deg: 10, len: 8, w: 3 }, { x: - 20, z: 6, deg: 20, len: 5, w: 3 } ],
	stairs: { x: - 20, z: - 16, rise: 0.17, run: 0.3, steps: 6, w: 3 },
};

function groundMaterial( wetness ) {

	const m = new THREE.MeshPhysicalNodeMaterial();
	const p = positionWorld.xz;
	const L = LAYOUT;
	const ax = abs( p.x ), az = abs( p.y );
	// zone masks
	const plaza = smoothstep( L.plaza + 0.15, L.plaza - 0.15, max( ax, az ) );
	const lane = smoothstep( 0.15, - 0.15, max( abs( p.x.sub( ( L.lane.x0 + L.lane.x1 ) / 2 ) ).sub( ( L.lane.x1 - L.lane.x0 ) / 2 ), abs( p.y.sub( ( L.lane.z0 + L.lane.z1 ) / 2 ) ).sub( ( L.lane.z1 - L.lane.z0 ) / 2 ) ) ).mul( plaza.oneMinus() );
	const earth = clamp( float( 1 ).sub( plaza ).sub( lane ), 0, 1 );

	// --- stone: slabs 1.0 x 0.75 m laid in running bond, each a slightly different stone
	const row = floor( p.y.div( 0.75 ) );
	const sx = p.x.add( fract( row.mul( 0.5 ) ).mul( 1.0 ) );
	const cell = vec2( floor( sx ), row );
	const uvS = vec2( fract( sx ), fract( p.y.div( 0.75 ) ) );
	const edgeD = min( min( uvS.x, uvS.x.oneMinus() ), min( uvS.y, uvS.y.oneMinus() ).mul( 0.75 ) );
	const grout = smoothstep( 0.012, 0.004, edgeD );
	const bevel = smoothstep( 0.0, 0.03, edgeD );
	const tint = hash( cell.x.mul( 17.1 ).add( cell.y.mul( 3.7 ) ) );
	const tint2 = hash( cell.x.mul( 5.3 ).add( cell.y.mul( 11.9 ) ).add( 7 ) );
	const stoneN = mx_fractal_noise_float( vec3( p.x.mul( 3 ), p.y.mul( 3 ), tint.mul( 50 ) ), 4, 2, 0.55 ).mul( 0.5 ).add( 0.5 );
	const crackC = mx_worley_noise_float( vec3( p.x.mul( 2.2 ), p.y.mul( 2.2 ), tint2.mul( 10 ) ) );
	const crack = smoothstep( 0.012, 0.0, abs( crackC.sub( 0.5 ) ) ).mul( step( 0.8, tint2 ) );
	let stone = mix( vec3( 0.25, 0.235, 0.21 ), vec3( 0.36, 0.34, 0.31 ), tint ).mul( mix( float( 0.78 ), float( 1.12 ), stoneN ) );
	stone = mix( stone, vec3( 0.2, 0.21, 0.17 ), smoothstep( 0.6, 0.9, tint2 ).mul( 0.35 ) ); // lichen-stained slabs
	stone = mix( stone, vec3( 0.07, 0.065, 0.06 ), max( grout, crack ) );
	const stoneH = bevel.mul( 0.6 ).add( stoneN.mul( 0.25 ) ).sub( crack.mul( 0.5 ) );

	// --- asphalt: aggregate in a dark binder, worn lighter in the wheel... the foot paths
	const agg = mx_worley_noise_float( vec3( p.x.mul( 90 ), p.y.mul( 90 ), 0 ) );
	const aggN = mx_noise_float( vec3( p.x.mul( 40 ), p.y.mul( 40 ), 3 ) ).mul( 0.5 ).add( 0.5 );
	const asphCrack = smoothstep( 0.02, 0.0, abs( mx_worley_noise_float( vec3( p.x.mul( 0.6 ), p.y.mul( 0.6 ), 1 ) ).sub( 0.5 ) ) );
	let asph = mix( vec3( 0.045, 0.045, 0.047 ), vec3( 0.12, 0.118, 0.112 ), smoothstep( 0.3, 0.1, agg ).mul( aggN ) );
	asph = mix( asph, vec3( 0.02, 0.02, 0.02 ), asphCrack.mul( 0.8 ) );
	// lane markings: edge lines and a tick every 5 m
	const laneX = p.x.sub( ( L.lane.x0 + L.lane.x1 ) / 2 );
	const edgeLine = smoothstep( 0.06, 0.04, abs( abs( laneX ).sub( 3.2 ) ) );
	const tick = smoothstep( 0.07, 0.05, abs( fract( p.y.div( 5 ).add( 0.5 ) ).sub( 0.5 ).mul( 5 ) ) ).mul( smoothstep( 0.9, 0.85, abs( laneX ).div( 3.2 ) ).oneMinus().add( step( abs( laneX ), 0.4 ) ) );
	const paint = clamp( edgeLine.add( tick ), 0, 1 ).mul( mix( float( 0.55 ), float( 1 ), aggN ) );
	asph = mix( asph, vec3( 0.62, 0.6, 0.55 ), paint );
	const asphH = smoothstep( 0.3, 0.05, agg ).mul( 0.5 ).sub( asphCrack );

	// --- packed earth: fine soil, pebbles, a few ruts
	const pebC = mx_worley_noise_float( vec3( p.x.mul( 14 ), p.y.mul( 14 ), 0 ) );
	const peb = smoothstep( 0.22, 0.12, pebC ).mul( step( 0.55, mx_noise_float( vec3( p.x.mul( 3 ), p.y.mul( 3 ), 9 ) ).mul( 0.5 ).add( 0.5 ) ) );
	const soilN = mx_fractal_noise_float( vec3( p.x.mul( 1.5 ), p.y.mul( 1.5 ), 2 ), 5, 2, 0.55 ).mul( 0.5 ).add( 0.5 );
	let soil = mix( vec3( 0.16, 0.115, 0.075 ), vec3( 0.3, 0.24, 0.17 ), soilN );
	soil = mix( soil, vec3( 0.36, 0.34, 0.31 ), peb );
	// grid markers on the earth: a faint chalk line every 5 m
	const gx = abs( fract( p.x.div( 5 ) ).sub( 0.5 ) ).mul( 5 ), gz = abs( fract( p.y.div( 5 ) ).sub( 0.5 ) ).mul( 5 );
	const grid = smoothstep( 2.47, 2.49, max( gx, gz ) ).mul( 0.35 );
	soil = mix( soil, vec3( 0.55, 0.53, 0.48 ), grid );
	const soilH = soilN.mul( 0.4 ).add( peb );

	// --- wetness and puddles
	const wet = wetness;
	const low = mx_fractal_noise_float( vec3( p.x.mul( 0.35 ), p.y.mul( 0.35 ), 4 ), 3, 2, 0.5 ).mul( 0.5 ).add( 0.5 );
	const puddleLevel = wet.mul( 0.3 ).add( grout.mul( 0.25 ).mul( plaza ) ).add( asphCrack.mul( 0.15 ).mul( lane ) );
	const puddle = smoothstep( 0.0, 0.04, puddleLevel.sub( low ) ).mul( step( 0.05, wet ) );
	const porosity = plaza.mul( 0.5 ).add( lane.mul( 0.35 ) ).add( earth.mul( 0.6 ) );

	let col = stone.mul( plaza ).add( asph.mul( lane ) ).add( soil.mul( earth ) );
	col = col.mul( mix( float( 1 ), float( 1 ).sub( porosity ), wet.mul( 0.85 ) ) );
	col = mix( col, col.mul( 0.55 ), puddle );
	m.colorNode = col;
	const rough = float( 0.82 ).mul( plaza ).add( mix( float( 0.9 ), float( 0.55 ), paint ).mul( lane ) ).add( float( 0.95 ).mul( earth ) );
	m.roughnessNode = mix( mix( rough, rough.mul( 0.45 ), wet ), float( 0.03 ), puddle );
	m.metalnessNode = float( 0 );
	const h = stoneH.mul( plaza ).add( asphH.mul( lane ) ).add( soilH.mul( earth ) ).mul( puddle.oneMinus() );
	m.normalNode = bumpNormal( h, 0.012 );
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

	/** Prefiltered sky lighting; redone when the weather turns. */
	updateEnvironment() {

		this.envDirty = false;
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
		this.sun.intensity = 5.2 * ( 1 - 0.8 * overcast );
		this.hemi.intensity = 0.08 + 0.3 * overcast;
		this.scene.fog.density = 0.0045 + 0.012 * overcast;
		this.scene.fog.color.setRGB( 0.62 - 0.2 * overcast, 0.68 - 0.2 * overcast, 0.75 - 0.2 * overcast );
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
		const g = new THREE.Mesh( geo, groundMaterial( this.weather.wetness ) );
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
