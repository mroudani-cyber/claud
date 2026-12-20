// WeatherWind: a 3D curl-noise wind field with gusts and a wind zone, plus rain
// and the wetness it leaves on every material.
//
// wind.at( p ) gives the air velocity (m/s) at a world point: a mean flow, a
// divergence-free curl-noise swirl that drifts with the air, and gusts. Cloth,
// rope, pouches, armor lames, smoke, rain and the knight's posture all read it.
import * as THREE from 'three/webgpu';
import { uniform, vec3, uv, sin } from 'three/tsl';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// ---- 3D simplex noise (Gustavson), small and allocation-free
const G3 = [ 1, 1, 0, - 1, 1, 0, 1, - 1, 0, - 1, - 1, 0, 1, 0, 1, - 1, 0, 1, 1, 0, - 1, - 1, 0, - 1, 0, 1, 1, 0, - 1, 1, 0, 1, - 1, 0, - 1, - 1 ];
const perm = new Uint8Array( 512 );
{

	const p = new Uint8Array( 256 );
	for ( let i = 0; i < 256; i ++ ) p[ i ] = i;
	let s = 1234567;
	for ( let i = 255; i > 0; i -- ) {

		s = ( s * 16807 ) % 2147483647;
		const j = s % ( i + 1 );
		[ p[ i ], p[ j ] ] = [ p[ j ], p[ i ] ];

	}

	for ( let i = 0; i < 512; i ++ ) perm[ i ] = p[ i & 255 ];

}

export function simplex3( x, y, z ) {

	const F3 = 1 / 3, G = 1 / 6;
	const s = ( x + y + z ) * F3;
	const i = Math.floor( x + s ), j = Math.floor( y + s ), k = Math.floor( z + s );
	const t = ( i + j + k ) * G;
	const x0 = x - i + t, y0 = y - j + t, z0 = z - k + t;
	let i1, j1, k1, i2, j2, k2;
	if ( x0 >= y0 ) {

		if ( y0 >= z0 ) [ i1, j1, k1, i2, j2, k2 ] = [ 1, 0, 0, 1, 1, 0 ];
		else if ( x0 >= z0 ) [ i1, j1, k1, i2, j2, k2 ] = [ 1, 0, 0, 1, 0, 1 ];
		else [ i1, j1, k1, i2, j2, k2 ] = [ 0, 0, 1, 1, 0, 1 ];

	} else {

		if ( y0 < z0 ) [ i1, j1, k1, i2, j2, k2 ] = [ 0, 0, 1, 0, 1, 1 ];
		else if ( x0 < z0 ) [ i1, j1, k1, i2, j2, k2 ] = [ 0, 1, 0, 0, 1, 1 ];
		else [ i1, j1, k1, i2, j2, k2 ] = [ 0, 1, 0, 1, 1, 0 ];

	}

	const ii = i & 255, jj = j & 255, kk = k & 255;
	let n = 0;
	const corner = ( dx, dy, dz, gi ) => {

		let tt = 0.6 - dx * dx - dy * dy - dz * dz;
		if ( tt < 0 ) return 0;
		tt *= tt;
		const g = ( gi % 12 ) * 3;
		return tt * tt * ( G3[ g ] * dx + G3[ g + 1 ] * dy + G3[ g + 2 ] * dz );

	};

	n += corner( x0, y0, z0, perm[ ii + perm[ jj + perm[ kk ] ] ] );
	n += corner( x0 - i1 + G, y0 - j1 + G, z0 - k1 + G, perm[ ii + i1 + perm[ jj + j1 + perm[ kk + k1 ] ] ] );
	n += corner( x0 - i2 + 2 * G, y0 - j2 + 2 * G, z0 - k2 + 2 * G, perm[ ii + i2 + perm[ jj + j2 + perm[ kk + k2 ] ] ] );
	n += corner( x0 - 1 + 3 * G, y0 - 1 + 3 * G, z0 - 1 + 3 * G, perm[ ii + 1 + perm[ jj + 1 + perm[ kk + 1 ] ] ] );
	return 32 * n;

}

export class Weather {

	constructor() {

		this.speed = 4.5;          // mean wind speed, m/s (keys 1 and 2)
		this.direction = 0.6;      // where the wind blows toward, radians about +Y
		this.turbulence = 0.45;    // curl swirl strength, as a fraction of the speed
		this.gustiness = 0.45;     // how strong and frequent the gusts are
		this.raining = false;
		this.rain = 0;             // 0..1 intensity, eases toward the toggle
		this.wetness = uniform( 0 ); // 0..1, read by every material
		this.time = 0;
		this.gust = 0;             // current gust factor added to the speed (0 = calm)
		this.gustTarget = 0;
		this.gustTimer = 3;
		this.gustHold = 0;
		this.forced = 0;           // a gust requested by the player or a test
		// a marked strip of the arena where the wind is funnelled to twice the speed
		this.zone = { x0: 14, x1: 26, z0: - 30, z1: 30, gain: 2.2 };
		this._v = new THREE.Vector3();

	}

	/** Start a strong gust now (the G key, and the stumble audit). */
	blast( strength = 1.6, seconds = 2.2 ) {

		this.gustTarget = strength;
		this.gustHold = seconds;
		this.forced = seconds;

	}

	update( dt ) {

		this.time += dt;
		// gusts: a Poisson-ish process; each gust ramps up fast and dies slowly
		if ( this.forced > 0 ) this.forced -= dt;
		else {

			this.gustTimer -= dt;
			if ( this.gustTimer <= 0 ) {

				this.gustTarget = this.gustiness * ( 0.5 + Math.random() * 1.1 );
				this.gustHold = 0.8 + Math.random() * 2.2;
				this.gustTimer = ( 4 + Math.random() * 8 ) / Math.max( 0.2, this.gustiness );

			}

		}

		this.gustHold -= dt;
		const target = this.gustHold > 0 ? this.gustTarget : 0;
		const rate = target > this.gust ? 2.8 : 0.7;
		this.gust += ( target - this.gust ) * Math.min( 1, rate * dt );
		// rain eases in and out; wetness builds over ~25 s and dries over ~90 s
		this.rain += ( ( this.raining ? 1 : 0 ) - this.rain ) * Math.min( 1, dt * 0.5 );
		const w = this.wetness.value;
		this.wetness.value = this.raining ? Math.min( 1, w + dt / 25 * ( 0.3 + this.rain ) ) : Math.max( 0, w - dt / 90 );

	}

	zoneGain( x, z ) {

		const Z = this.zone;
		if ( x < Z.x0 - 3 || x > Z.x1 + 3 || z < Z.z0 || z > Z.z1 ) return 1;
		const edge = Math.min( x - ( Z.x0 - 3 ), ( Z.x1 + 3 ) - x, 3 ) / 3;
		return 1 + ( Z.gain - 1 ) * Math.max( 0, edge );

	}

	/** Mean wind speed at a point including gust and zone, without the swirl. */
	strength( x = 0, z = 0 ) {

		return this.speed * ( 1 + this.gust ) * this.zoneGain( x, z );

	}

	/** Air velocity at a world point. Writes into out (or a scratch vector). */
	at( p, out = this._v ) {

		const s = this.strength( p.x, p.z );
		const dx = Math.sin( this.direction ), dz = Math.cos( this.direction );
		// curl of a noise vector potential, advected with the mean flow: eddies travel downwind
		const k = 0.18, e = 0.35;
		const t = this.time * 0.35;
		const ax = p.x * k - dx * this.time * s * k * 0.6, ay = p.y * k, az = p.z * k - dz * this.time * s * k * 0.6;
		const n1 = ( x, y, z ) => simplex3( x, y, z + t );
		const n2 = ( x, y, z ) => simplex3( x + 31.4, y - 12.1, z + t );
		const n3 = ( x, y, z ) => simplex3( x - 7.7, y + 45.2, z + t );
		const cx = ( n3( ax, ay + e, az ) - n3( ax, ay - e, az ) - n2( ax, ay, az + e ) + n2( ax, ay, az - e ) ) / ( 2 * e );
		const cy = ( n1( ax, ay, az + e ) - n1( ax, ay, az - e ) - n3( ax + e, ay, az ) + n3( ax - e, ay, az ) ) / ( 2 * e );
		const cz = ( n2( ax + e, ay, az ) - n2( ax - e, ay, az ) - n1( ax, ay + e, az ) + n1( ax, ay - e, az ) ) / ( 2 * e );
		const sw = s * this.turbulence * 0.5;
		// wind is slower near the ground (log profile, rough ground)
		const h = Math.max( 0.05, p.y );
		const prof = Math.min( 1.15, Math.log( h / 0.03 ) / Math.log( 2 / 0.03 ) );
		return out.set( ( dx * s + cx * sw ) * prof, cy * sw * 0.4 * prof, ( dz * s + cz * sw ) * prof );

	}

}

/** Rain streaks drawn round the camera, falling and slanting with the wind. */
export class Rain {

	constructor( scene, weather, count = 9000 ) {

		this.weather = weather;
		this.count = count;
		// two crossed quads, so a streak never turns edge-on to the camera
		// a drop falling through 1/60 s of exposure smears into a streak ~14 cm long; seen against an
		// overcast sky it reads by the light it catches, brighter than the cloud behind it, with
		// soft, tapered ends
		const a = new THREE.PlaneGeometry( 0.011, 0.3 ), b = a.clone().rotateY( Math.PI / 2 );
		const geo = mergeGeometries( [ a, b ] );
		geo.translate( 0, 0.15, 0 );
		// both faces: seen from behind, half the streaks were culled and the rain fell on one side only
		const mat = new THREE.MeshBasicNodeMaterial( { transparent: true, depthWrite: false, side: THREE.DoubleSide } );
		mat.colorNode = vec3( 0.86, 0.9, 0.95 );
		// (no fade across: the quad is only about a pixel wide, a fade there erased it)
		mat.opacityNode = sin( uv().y.mul( Math.PI ) ).mul( 0.7 );
		this.mesh = new THREE.InstancedMesh( geo, mat, count );
		this.mesh.frustumCulled = false;
		this.mesh.visible = false;
		this.mesh.castShadow = false;
		this.mesh.layers.set( 1 ); // effects layer: no AO from transparent streaks
		scene.add( this.mesh );
		this.p = new Float32Array( count * 3 );
		this.box = 10;
		for ( let i = 0; i < count; i ++ ) this.reset( i, true );
		this.m = new THREE.Matrix4();
		this.q = new THREE.Quaternion();
		this.up = new THREE.Vector3( 0, 1, 0 );
		this.dir = new THREE.Vector3();
		this.s = new THREE.Vector3( 1, 1, 1 );
		this.pos = new THREE.Vector3();
		this.center = new THREE.Vector3();

	}

	reset( i, anywhere ) {

		this.p[ i * 3 ] = ( Math.random() - 0.5 ) * this.box * 2;
		this.p[ i * 3 + 1 ] = anywhere ? Math.random() * 14 : 12 + Math.random() * 2;
		this.p[ i * 3 + 2 ] = ( Math.random() - 0.5 ) * this.box * 2;

	}

	update( dt, camera ) {

		const w = this.weather;
		const n = Math.floor( this.count * w.rain );
		this.mesh.visible = n > 10;
		if ( ! this.mesh.visible ) return;
		this.mesh.count = n;
		this.center.set( camera.position.x, 0, camera.position.z );
		const wind = w.at( this.pos.set( this.center.x, 6, this.center.z ) ).clone();
		const fall = 8.5; // terminal velocity of a 2 mm drop
		// a drop takes a second or two to pick up the wind and never fully matches a gust:
		// its drift is held under the fall speed, or rain in the wind strip runs sideways
		const hw = Math.hypot( wind.x, wind.z ), cap = fall * 0.9;
		if ( hw > cap ) wind.multiplyScalar( cap / hw );
		this.dir.set( wind.x, - fall, wind.z );
		const len = this.dir.length();
		this.q.setFromUnitVectors( this.up, this.dir.clone().negate().normalize() );
		for ( let i = 0; i < n; i ++ ) {

			const k = i * 3;
			this.p[ k ] += wind.x * dt;
			this.p[ k + 1 ] -= fall * dt;
			this.p[ k + 2 ] += wind.z * dt;
			// keep the streaks in a box that follows the camera
			let x = this.p[ k ] - this.center.x, z = this.p[ k + 2 ] - this.center.z;
			if ( x > this.box ) this.p[ k ] -= this.box * 2; else if ( x < - this.box ) this.p[ k ] += this.box * 2;
			if ( z > this.box ) this.p[ k + 2 ] -= this.box * 2; else if ( z < - this.box ) this.p[ k + 2 ] += this.box * 2;
			if ( this.p[ k + 1 ] < 0 ) {

				this.p[ k + 1 ] += 14;

			}

			// a streak never closer than 3 m to the lens (there it fills the screen like a
			// scratch), and never thinner than about a pixel further out, so the rain reads as a
			// curtain at distance rather than vanishing past a few metres
			const dx = this.p[ k ] - camera.position.x, dy = this.p[ k + 1 ] - camera.position.y, dz = this.p[ k + 2 ] - camera.position.z;
			const dist = Math.sqrt( dx * dx + dy * dy + dz * dz );
			const ws = dist < 3 ? 0 : Math.min( 3, Math.max( 1, dist * 0.0014 / 0.011 ) );
			this.s.set( ws, ws > 0 ? Math.min( 1.25, len / fall ) : 0, ws );
			this.m.compose( this.pos.set( this.p[ k ], this.p[ k + 1 ], this.p[ k + 2 ] ), this.q, this.s );
			this.mesh.setMatrixAt( i, this.m );

		}

		this.mesh.instanceMatrix.needsUpdate = true;

	}

}
