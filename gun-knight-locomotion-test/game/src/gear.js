// RopeAndGearPhysics: everything that hangs off the knight and moves on its own.
//
//   - a coiled rope on the left hip with a free 0.7 m tail (Verlet rope, bending
//     stiffness, collides with thighs, hips, shield)
//   - a heavy leather satchel on the left rear hip hanging from a short chain
//     (chain links are a Verlet chain; the 2.4 kg satchel is its last, heavy point)
//   - a weighted ammo pouch at the right front of the belt (rigid pendulum)
//   - tattered tabard strips front and back (light cloth: the wind owns them)
//   - the sword on his back, the holstered revolver and the shield swing a little
//     on their straps (damped pendulums with limits that keep them clear of the steel)
//
// Wind reaches every point through drag: light cloth flutters, the weighted
// pouch barely moves; inertia comes from the body's real motion.
import * as THREE from 'three/webgpu';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const G = new THREE.Vector3( 0, - 9.81, 0 );
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _d = new THREE.Vector3(), _w = new THREE.Vector3();
const _q = new THREE.Quaternion();

// ---------------------------------------------------------------- body colliders
class Capsules {

	constructor( knight ) {

		const B = knight.bones;
		this.list = [];
		const cap = ( a, b, r ) => B[ a ] && B[ b ] && this.list.push( { a: B[ a ], b: B[ b ], r, pa: new THREE.Vector3(), pb: new THREE.Vector3() } );
		for ( const s of [ 'l', 'r' ] ) {

			cap( `thigh_${ s }`, `calf_${ s }`, 0.135 );
			cap( `calf_${ s }`, `foot_${ s }`, 0.1 );
			cap( `upperarm_${ s }`, `lowerarm_${ s }`, 0.09 );
			cap( `lowerarm_${ s }`, `hand_${ s }`, 0.075 );

		}

		cap( 'pelvis', 'spine_02', 0.215 );
		cap( 'spine_02', 'neck_01', 0.23 );
		this.boxes = []; // oriented boxes (the shield)

	}

	update() {

		for ( const c of this.list ) {

			c.a.getWorldPosition( c.pa );
			c.b.getWorldPosition( c.pb );

		}

		for ( const b of this.boxes ) {

			b.obj.updateWorldMatrix( true, false );
			b.inv.copy( b.obj.matrixWorld ).invert();

		}

	}

	/** Push a point (radius r) out of every capsule and box. */
	collide( p, r ) {

		for ( const c of this.list ) {

			_d.subVectors( c.pb, c.pa );
			const t = Math.max( 0, Math.min( 1, _a.subVectors( p, c.pa ).dot( _d ) / _d.lengthSq() ) );
			_b.copy( c.pa ).addScaledVector( _d, t );
			_a.subVectors( p, _b );
			const l = _a.length(), m = c.r + r;
			if ( l < m && l > 1e-6 ) p.copy( _b ).addScaledVector( _a, m / l );

		}

		for ( const b of this.boxes ) {

			const l = p.clone().applyMatrix4( b.inv );
			const { min, max } = b;
			if ( l.x > min.x - r && l.x < max.x + r && l.y > min.y - r && l.y < max.y + r && l.z > min.z - r && l.z < max.z + r ) {

				// a shield is thin: out through its nearer face, never round its long edges
				l.z = l.z - min.z < max.z - l.z ? min.z - r : max.z + r;
				p.copy( l.applyMatrix4( b.obj.matrixWorld ) );

			}

		}

		if ( p.y < this.ground + r ) p.y = this.ground + r;

	}

}

// ---------------------------------------------------------------- Verlet chains and cloth
class Verlet {

	constructor( n, { drag = 1, damping = 0.995, radius = 0.01, stiffness = 0 } ) {

		this.p = Array.from( { length: n }, () => new THREE.Vector3() );
		this.q = Array.from( { length: n }, () => new THREE.Vector3() );
		this.invMass = new Float32Array( n ).fill( 1 );
		this.links = []; // [i, j, rest]
		this.bends = []; // [i, k, rest]: second-neighbour links give a rope its stiffness
		this.drag = drag;
		this.damping = damping;
		this.radius = radius;
		this.stiffness = stiffness;
		this.pins = new Map(); // index -> () => world position

	}

	place( i, v ) {

		this.p[ i ].copy( v );
		this.q[ i ].copy( v );

	}

	link( i, j ) {

		this.links.push( [ i, j, this.p[ i ].distanceTo( this.p[ j ] ) ] );

	}

	step( dt, weather, caps, iters = 8 ) {

		const h = Math.min( dt, 1 / 30 );
		const n = this.p.length;
		for ( let i = 0; i < n; i ++ ) {

			if ( this.pins.has( i ) ) continue;
			const p = this.p[ i ], q = this.q[ i ];
			_d.subVectors( p, q ).multiplyScalar( this.damping );
			q.copy( p );
			// quadratic air drag toward the air's velocity: dv = (wind - v) |wind - v| * c / m * dt
			weather.at( p, _w );
			const v = _a.copy( _d ).divideScalar( h );
			const k = this.drag * this.invMass[ i ] * _w.distanceTo( v );
			_w.sub( v ).multiplyScalar( Math.min( 1, k * h ) );
			p.add( _d ).addScaledVector( G, h * h ).addScaledVector( _w, h );

		}

		for ( let it = 0; it < iters; it ++ ) {

			for ( const [ i, f ] of this.pins ) this.p[ i ].copy( f() );
			for ( const [ i, j, r ] of this.links ) this.solve( i, j, r, 1 );
			if ( this.stiffness ) for ( const [ i, j, r ] of this.bends ) this.solve( i, j, r, this.stiffness );
			if ( caps ) for ( let i = 0; i < n; i ++ ) if ( ! this.pins.has( i ) ) caps.collide( this.p[ i ], this.radius );

		}

		for ( const [ i, f ] of this.pins ) {

			this.p[ i ].copy( f() );
			this.q[ i ].copy( this.p[ i ] );

		}

	}

	solve( i, j, rest, k ) {

		const a = this.p[ i ], b = this.p[ j ];
		_d.subVectors( b, a );
		const l = _d.length() || 1e-6;
		const wi = this.pins.has( i ) ? 0 : this.invMass[ i ], wj = this.pins.has( j ) ? 0 : this.invMass[ j ];
		const ws = wi + wj;
		if ( ws === 0 ) return;
		const e = ( l - rest ) / l * k;
		a.addScaledVector( _d, e * wi / ws );
		b.addScaledVector( _d, - e * wj / ws );

	}

}

/** A round tube along a polyline, rebuilt in place every frame. */
class Tube {

	constructor( n, radius, material, radial = 7 ) {

		this.n = n;
		this.radius = radius;
		this.radial = radial;
		const geo = new THREE.BufferGeometry();
		this.pos = new Float32Array( n * radial * 3 );
		this.nrm = new Float32Array( n * radial * 3 );
		geo.setAttribute( 'position', new THREE.BufferAttribute( this.pos, 3 ) );
		geo.setAttribute( 'normal', new THREE.BufferAttribute( this.nrm, 3 ) );
		const uv = new Float32Array( n * radial * 2 );
		for ( let i = 0; i < n; i ++ ) for ( let j = 0; j < radial; j ++ ) uv.set( [ j / radial, i / n * 8 ], ( i * radial + j ) * 2 );
		geo.setAttribute( 'uv', new THREE.BufferAttribute( uv, 2 ) );
		const idx = [];
		for ( let i = 0; i < n - 1; i ++ ) for ( let j = 0; j < radial; j ++ ) {

			const a = i * radial + j, b = i * radial + ( j + 1 ) % radial, c = a + radial, d = b + radial;
			idx.push( a, c, b, b, c, d );

		}

		geo.setIndex( idx );
		this.mesh = new THREE.Mesh( geo, material );
		this.mesh.frustumCulled = false;
		this.mesh.castShadow = true;
		this.mesh.receiveShadow = true;

	}

	update( pts ) {

		const t = new THREE.Vector3(), nPrev = new THREE.Vector3( 0, 1, 0 ), b = new THREE.Vector3(), nn = new THREE.Vector3();
		for ( let i = 0; i < this.n; i ++ ) {

			const p = pts[ i ];
			t.subVectors( pts[ Math.min( this.n - 1, i + 1 ) ], pts[ Math.max( 0, i - 1 ) ] ).normalize();
			// parallel transport: keep the cross-section from twisting
			b.crossVectors( t, nPrev );
			if ( b.lengthSq() < 1e-8 ) b.set( 1, 0, 0 ).cross( t );
			b.normalize();
			nn.crossVectors( b, t ).normalize();
			nPrev.copy( nn );
			const r = this.radius * ( i === this.n - 1 ? 0.75 : 1 );
			for ( let j = 0; j < this.radial; j ++ ) {

				const a = j / this.radial * Math.PI * 2, c = Math.cos( a ), s = Math.sin( a );
				const k = ( i * this.radial + j ) * 3;
				const nx = nn.x * c + b.x * s, ny = nn.y * c + b.y * s, nz = nn.z * c + b.z * s;
				this.nrm[ k ] = nx; this.nrm[ k + 1 ] = ny; this.nrm[ k + 2 ] = nz;
				this.pos[ k ] = p.x + nx * r; this.pos[ k + 1 ] = p.y + ny * r; this.pos[ k + 2 ] = p.z + nz * r;

			}

		}

		this.mesh.geometry.attributes.position.needsUpdate = true;
		this.mesh.geometry.attributes.normal.needsUpdate = true;
		this.mesh.geometry.computeBoundingSphere();

	}

}

// ---------------------------------------------------------------- rigid pendulums on straps
export class Pendulum {

	constructor( obj, pivotWorld, { mass = 1, freq = 2, damp = 0.3, limit = 0.1, area = 0.02, gravity = 0.4 } ) {

		const parent = obj.parent;
		parent.updateMatrixWorld( true );
		const pivot = new THREE.Group();
		pivot.name = obj.name + '_strap';
		pivot.position.copy( parent.worldToLocal( pivotWorld.clone() ) );
		parent.add( pivot );
		pivot.updateMatrixWorld( true );
		pivot.attach( obj );
		this.pivot = pivot;
		this.parent = parent;
		const pq = parent.getWorldQuaternion( new THREE.Quaternion() );
		const c = new THREE.Box3().setFromObject( obj ).getCenter( new THREE.Vector3() );
		this.leverLocal = c.sub( pivotWorld ).applyQuaternion( pq.clone().invert() );
		this.mass = mass;
		this.inertia = mass * Math.max( 0.004, this.leverLocal.lengthSq() ) * 1.3;
		this.k = ( 2 * Math.PI * freq ) ** 2;
		this.c = 2 * damp * 2 * Math.PI * freq;
		this.limit = limit;
		this.area = area;
		this.gravity = gravity; // how much the strap lets gravity re-hang it when the parent tilts
		this.phi = new THREE.Vector3();
		this.omega = new THREE.Vector3();
		this.prevPos = null;
		this.prevVel = new THREE.Vector3();
		this.frames = 0;
		this.maxPhi = 0;
		this.tau0 = this.leverLocal.clone().applyQuaternion( pq ).cross( G ).multiplyScalar( mass );

	}

	update( dt, wind ) {

		if ( dt <= 0 ) return;
		const p = this.pivot.getWorldPosition( new THREE.Vector3() );
		const pq = this.parent.getWorldQuaternion( _q );
		if ( ! this.prevPos || this.frames ++ < 3 ) {

			this.prevPos = p.clone();
			this.prevVel.set( 0, 0, 0 );
			return;

		}

		const vel = p.clone().sub( this.prevPos ).divideScalar( dt );
		const acc = vel.clone().sub( this.prevVel ).divideScalar( dt );
		if ( acc.length() > 80 ) acc.setLength( 80 );
		this.prevPos.copy( p );
		this.prevVel.copy( vel );
		const r = this.leverLocal.clone().applyQuaternion( pq );
		const F = acc.multiplyScalar( - this.mass );
		const rel = wind.clone().sub( vel );
		F.addScaledVector( rel, 0.5 * 1.2 * 1.1 * this.area * rel.length() );
		const tau = r.clone().cross( F );
		tau.add( r.clone().cross( G ).multiplyScalar( this.mass ).sub( this.tau0 ).multiplyScalar( this.gravity ) );
		const n = Math.max( 1, Math.ceil( dt / 0.004 ) ), h = dt / n;
		for ( let i = 0; i < n; i ++ ) {

			const a = tau.clone().divideScalar( this.inertia ).addScaledVector( this.phi, - this.k ).addScaledVector( this.omega, - this.c );
			this.omega.addScaledVector( a, h );
			this.phi.addScaledVector( this.omega, h );
			const l = this.phi.length();
			if ( l > this.limit ) {

				this.phi.multiplyScalar( this.limit / l );
				const nrm = this.phi.clone().normalize();
				const out = this.omega.dot( nrm );
				if ( out > 0 ) this.omega.addScaledVector( nrm, - out * 1.3 );

			}

		}

		this.maxPhi = Math.max( this.maxPhi, this.phi.length() );
		// world-frame rotation vector -> the pivot's local rotation
		const ang = this.phi.length();
		const qw = ang > 1e-7 ? new THREE.Quaternion().setFromAxisAngle( this.phi.clone().divideScalar( ang ), ang ) : new THREE.Quaternion();
		this.pivot.quaternion.copy( pq.clone().invert().multiply( qw ).multiply( pq ) );

	}

	reset() {

		this.frames = 0;

	}

}

// ---------------------------------------------------------------- the gear
export class Gear {

	constructor( knight, meta, scene, weather, mats ) {

		this.knight = knight;
		this.weather = weather;
		this.scene = scene;
		this.mats = mats;
		this.caps = new Capsules( knight );
		this.caps.ground = 0;
		const model = knight.model;
		model.updateMatrixWorld( true );
		this.pelvis = knight.bones.pelvis;
		// surfaces of the harness, for placing gear on it (rigid parts only, not the arms or the shield)
		this.surfaces = [];
		model.traverse( ( o ) => {

			if ( ! o.isMesh || ( o.isSkinnedMesh && o.name !== 'armour' ) ) return;
			let p = o.parent, arm = false;
			while ( p ) {

				if ( /upperarm|lowerarm|hand|shield|shotgun|sword/.test( p.name ) ) arm = true;
				p = p.parent;

			}

			if ( ! arm ) this.surfaces.push( o );

		} );
		this.pendulums = [];
		this.mountWeapons( meta );
		this.strips = [];
		this.rope = null;
		this.chain = null;
		// the sculpted armour carries its own skirt of lames and a cape, and its shield arm
		// and cape leave no room on the hips for a hanging coil, satchel or tabard: only the
		// ammo pouch on the belt stays. The forged harness takes the full kit.
		this.sculpt = !! model.getObjectByName( 'armour' );
		this.buildPouch();
		if ( ! this.sculpt ) {

			this.buildRope();
			this.buildSatchel();
			this.buildTabard();

		}

	}

	/** The outermost harness surface at a height and bearing (0 deg = front, 90 = his left). */
	surfacePoint( y, deg, lift = 0.012 ) {

		const a = THREE.MathUtils.degToRad( deg );
		const dir = new THREE.Vector3( Math.sin( a ), 0, Math.cos( a ) );
		const ray = new THREE.Raycaster( dir.clone().multiplyScalar( 1.2 ).setY( y ), dir.clone().negate(), 0, 1.2 );
		const hit = ray.intersectObjects( this.surfaces, false )[ 0 ];
		const p = hit ? hit.point.clone() : dir.clone().multiplyScalar( 0.2 ).setY( y );
		return p.addScaledVector( dir, lift );

	}

	/** A point carried by the pelvis bone (given in the bind pose), read in world space now. */
	carried( world, bone = this.pelvis ) {

		const local = bone.worldToLocal( world.clone() );
		const out = new THREE.Vector3();
		return () => out.copy( local ).applyMatrix4( bone.matrixWorld );

	}

	mountWeapons( meta ) {

		const find = ( n ) => this.knight.model.getObjectByName( meta.weapons[ n ]?.root || n );
		const sword = find( 'sword' ), holster = find( 'holster' ), shield = find( 'shield' );
		if ( sword ) {

			// the sword swings on its baldric from a point near the guard; tight limit: 12 mm from the plates
			const guard = new THREE.Vector3().setFromMatrixPosition( sword.matrixWorld );
			this.sword = new Pendulum( sword, guard, { mass: 2.6, freq: 2.2, damp: 0.22, limit: 0.05, area: 0.03, gravity: 0.3 } );
			this.pendulums.push( this.sword );

		}

		if ( holster ) {

			// holster and revolver jiggle from the belt loop at the top of the holster
			const top = new THREE.Vector3( 0, 0, - 0.08 ).applyMatrix4( holster.matrixWorld );
			this.holster = new Pendulum( holster, top, { mass: 1.6, freq: 3.2, damp: 0.25, limit: 0.12, area: 0.01, gravity: 0.5 } );
			this.pendulums.push( this.holster );

		}

		if ( shield ) {

			this.shield = shield;
			this.caps.boxes.push( { obj: shield, inv: new THREE.Matrix4(), min: new THREE.Vector3( - 0.31, - 0.46, - 0.16 ), max: new THREE.Vector3( 0.31, 0.34, 0.03 ) } );

		}

	}

	buildRope() {

		// the coil: three loops of 12 mm hemp lashed to the left hip
		const at = this.surfacePoint( 0.98, 95, 0.05 );
		const coil = new THREE.Group();
		const ropeMat = this.mats.rope;
		for ( let i = 0; i < 3; i ++ ) {

			const t = new THREE.Mesh( new THREE.TorusGeometry( 0.11 - i * 0.004, 0.012, 8, 36 ), ropeMat );
			t.rotation.y = Math.PI / 2;
			t.position.set( 0.012 * i, - 0.006 * i, 0.004 * i );
			t.castShadow = true;
			coil.add( t );

		}

		// two lashing straps
		for ( const z of [ - 0.06, 0.06 ] ) {

			const s = new THREE.Mesh( new THREE.BoxGeometry( 0.06, 0.03, 0.012 ), this.mats.leather );
			s.position.set( 0.02, 0.1, z );
			coil.add( s );

		}

		coil.position.copy( at );
		this.knight.model.add( coil );
		this.pelvis.attach( coil );
		this.coil = coil;
		// the free tail: 18 segments of 4 cm from the bottom of the coil
		const start = at.clone().add( new THREE.Vector3( 0.02, - 0.11, 0.02 ) );
		const n = 19;
		const rope = new Verlet( n, { drag: 0.09, damping: 0.992, radius: 0.012, stiffness: 0.08 } );
		for ( let i = 0; i < n; i ++ ) rope.place( i, start.clone().add( new THREE.Vector3( 0.01 * i, - 0.04 * i, 0 ) ) );
		for ( let i = 0; i < n - 1; i ++ ) rope.link( i, i + 1 );
		for ( let i = 0; i < n - 2; i ++ ) rope.bends.push( [ i, i + 2, 0.08 ] );
		rope.pins.set( 0, this.carried( start ) );
		rope.invMass[ n - 1 ] = 0.6; // a whipped, knotted end is a little heavier
		this.rope = rope;
		this.ropeTube = new Tube( n, 0.0095, ropeMat );
		this.scene.add( this.ropeTube.mesh );

	}

	buildSatchel() {

		// a chain of six 35 mm links from a brass buckle on the belt, the satchel on its end
		const anchor = this.surfacePoint( 1.08, 140, 0.02 );
		const n = 7;
		const ch = new Verlet( n, { drag: 0.02, damping: 0.99, radius: 0.012 } );
		for ( let i = 0; i < n; i ++ ) ch.place( i, anchor.clone().add( new THREE.Vector3( 0, - 0.035 * i, 0 ) ) );
		for ( let i = 0; i < n - 1; i ++ ) ch.link( i, i + 1 );
		ch.pins.set( 0, this.carried( anchor ) );
		ch.invMass[ n - 1 ] = 1 / 24; // the satchel: 2.4 kg against a 0.1 kg link
		ch.radius = 0.02;
		this.chain = ch;
		const linkGeo = new THREE.TorusGeometry( 0.013, 0.0032, 6, 14 ).scale( 1, 1.45, 1 );
		this.links = new THREE.InstancedMesh( linkGeo, this.mats.gunmetal, n - 1 );
		this.links.castShadow = true;
		this.links.frustumCulled = false;
		this.scene.add( this.links );
		const bag = new THREE.Group();
		const body = new THREE.Mesh( new RoundedBoxGeometry( 0.26, 0.21, 0.085, 4, 0.03 ), this.mats.leather );
		body.position.y = - 0.105;
		const flap = new THREE.Mesh( new RoundedBoxGeometry( 0.265, 0.12, 0.02, 3, 0.008 ), this.mats.leather );
		flap.position.set( 0, - 0.055, 0.045 );
		flap.rotation.x = - 0.06;
		const buckle = new THREE.Mesh( new THREE.TorusGeometry( 0.016, 0.004, 6, 4 ), this.mats.brass );
		buckle.position.set( 0, - 0.105, 0.058 );
		buckle.rotation.z = Math.PI / 4;
		const strap = new THREE.Mesh( new THREE.BoxGeometry( 0.03, 0.08, 0.006 ), this.mats.leather );
		strap.position.set( 0, - 0.08, 0.057 );
		for ( const m of [ body, flap, buckle, strap ] ) {

			m.castShadow = true;
			bag.add( m );

		}

		this.satchel = bag;
		this.scene.add( bag );

	}

	buildPouch() {

		// an ammo pouch of 12-bore shells at the right front of the belt: weighted, it barely flutters
		const at = this.surfacePoint( 1.08, - 45, 0.03 );
		const pouch = new THREE.Group();
		const box = new THREE.Mesh( new RoundedBoxGeometry( 0.12, 0.13, 0.055, 3, 0.015 ), this.mats.leather );
		box.position.y = - 0.075;
		const lid = new THREE.Mesh( new RoundedBoxGeometry( 0.125, 0.06, 0.06, 3, 0.012 ), this.mats.leather );
		lid.position.y = - 0.02;
		const stud = new THREE.Mesh( new THREE.SphereGeometry( 0.008, 8, 6 ), this.mats.brass );
		stud.position.set( 0, - 0.04, 0.031 );
		for ( const m of [ box, lid, stud ] ) {

			m.castShadow = true;
			pouch.add( m );

		}

		// shells in loops along its side, brass heads up
		for ( let i = 0; i < 4; i ++ ) {

			const s = new THREE.Mesh( new THREE.CylinderGeometry( 0.0099, 0.0099, 0.07, 10 ), this.mats.shell_red );
			s.position.set( 0.066, - 0.06, - 0.02 + i * 0.0001 );
			s.position.z = 0.02 - i * 0.0;
			s.position.x = - 0.045 + i * 0.03;
			s.position.z = 0.034;
			const head = new THREE.Mesh( new THREE.CylinderGeometry( 0.0112, 0.0112, 0.014, 10 ), this.mats.brass );
			head.position.copy( s.position ).add( new THREE.Vector3( 0, 0.04, 0 ) );
			pouch.add( s, head );

		}

		pouch.position.copy( at );
		// face outward along the surface bearing
		pouch.rotation.y = THREE.MathUtils.degToRad( - 45 );
		this.knight.model.add( pouch );
		this.pelvis.attach( pouch );
		this.pouch = new Pendulum( pouch, at, { mass: 1.4, freq: 2.6, damp: 0.35, limit: 0.35, area: 0.012, gravity: 0.9 } );
		this.pendulums.push( this.pouch );

	}

	buildTabard() {

		// tattered strips of the rust-red tabard, front and back, pinned along the belt
		this.strips = [];
		const mat = this.mats.tabard;
		const specs = [];
		for ( const [ deg, len ] of [ [ - 18, 0.46 ], [ 0, 0.52 ], [ 18, 0.42 ] ] ) specs.push( { deg, len } );
		for ( const [ deg, len ] of [ [ 162, 0.5 ], [ 180, 0.56 ], [ 198, 0.44 ] ] ) specs.push( { deg, len } );
		const rows = 9, cols = 3;
		for ( const s of specs ) {

			const w = 0.11;
			const a = THREE.MathUtils.degToRad( s.deg );
			const out = new THREE.Vector3( Math.sin( a ), 0, Math.cos( a ) );
			const side = new THREE.Vector3( Math.cos( a ), 0, - Math.sin( a ) );
			const top = this.surfacePoint( 1.1, s.deg, 0.018 );
			const v = new Verlet( rows * cols, { drag: 0.9, damping: 0.985, radius: 0.012, stiffness: 0.3 } );
			for ( let i = 0; i < rows; i ++ ) for ( let j = 0; j < cols; j ++ ) {

				const p = top.clone().addScaledVector( side, ( j / ( cols - 1 ) - 0.5 ) * w ).add( new THREE.Vector3( 0, - s.len * i / ( rows - 1 ), 0 ) ).addScaledVector( out, 0.03 * i / rows );
				v.place( i * cols + j, p );

			}

			for ( let i = 0; i < rows; i ++ ) for ( let j = 0; j < cols; j ++ ) {

				const k = i * cols + j;
				if ( j < cols - 1 ) v.link( k, k + 1 );
				if ( i < rows - 1 ) v.link( k, k + cols );
				if ( i < rows - 1 && j < cols - 1 ) v.link( k, k + cols + 1 ), v.link( k + 1, k + cols );
				if ( i < rows - 2 ) v.bends.push( [ k, k + 2 * cols, v.p[ k ].distanceTo( v.p[ k + 2 * cols ] ) ] );

			}

			for ( let j = 0; j < cols; j ++ ) v.pins.set( j, this.carried( v.p[ j ].clone() ) );
			const geo = new THREE.BufferGeometry();
			geo.setAttribute( 'position', new THREE.BufferAttribute( new Float32Array( rows * cols * 3 ), 3 ) );
			geo.setAttribute( 'normal', new THREE.BufferAttribute( new Float32Array( rows * cols * 3 ), 3 ) );
			const uv = [];
			for ( let i = 0; i < rows; i ++ ) for ( let j = 0; j < cols; j ++ ) uv.push( j / ( cols - 1 ), 1 - i / ( rows - 1 ) );
			geo.setAttribute( 'uv', new THREE.BufferAttribute( new Float32Array( uv ), 2 ) );
			// a wear colour for the shader: frayed hem darker
			const col = [];
			for ( let i = 0; i < rows; i ++ ) for ( let j = 0; j < cols; j ++ ) col.push( 0, i === rows - 1 ? 0.6 : 0.1, Math.random(), 1 );
			geo.setAttribute( 'color', new THREE.BufferAttribute( new Float32Array( col ), 4 ) );
			const idx = [];
			for ( let i = 0; i < rows - 1; i ++ ) for ( let j = 0; j < cols - 1; j ++ ) {

				// tatters: drop a few cells at the hem so the edge is ragged
				if ( i >= rows - 3 && ( ( i + j + s.deg ) % 3 === 0 ) ) continue;
				const k = i * cols + j;
				idx.push( k, k + cols, k + 1, k + 1, k + cols, k + cols + 1 );

			}

			geo.setIndex( idx );
			const mesh = new THREE.Mesh( geo, mat );
			mesh.frustumCulled = false;
			mesh.castShadow = true;
			mesh.receiveShadow = true;
			this.scene.add( mesh );
			this.strips.push( { v, mesh } );

		}

	}

	reset() {

		// after a teleport: move every free point with the body, no false whip
		this.knight.model.updateMatrixWorld( true );
		for ( const s of [ this.rope, this.chain, ...this.strips.map( ( x ) => x.v ) ].filter( Boolean ) ) {

			const pin = s.pins.get( 0 )();
			const d = pin.clone().sub( s.p[ 0 ] );
			for ( let i = 0; i < s.p.length; i ++ ) {

				s.p[ i ].add( d );
				s.q[ i ].copy( s.p[ i ] );

			}

		}

		for ( const p of this.pendulums ) p.reset();

	}

	update( dt ) {

		if ( dt <= 0 ) return;
		this.caps.ground = this.knight.modelY;
		this.caps.update();
		const w = new THREE.Vector3();
		for ( const p of this.pendulums ) {

			p.pivot.getWorldPosition( _a );
			p.update( dt, this.weather.at( _a, w ).clone() );

		}

		// substeps for the light cloth: stable when the body whips round
		const sub = dt > 1 / 45 ? 2 : 1;
		for ( let k = 0; k < sub; k ++ ) {

			this.rope?.step( dt / sub, this.weather, this.caps, 10 );
			this.chain?.step( dt / sub, this.weather, this.caps, 12 );
			for ( const s of this.strips ) s.v.step( dt / sub, this.weather, this.caps, 6 );

		}

		if ( this.rope ) this.ropeTube.update( this.rope.p );
		if ( this.chain ) this.updateSatchel();
		this.updateStrips();

	}

	updateSatchel() {

		// chain links: each between two points, alternate links turned 90 degrees
		const m = new THREE.Matrix4(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), mid = new THREE.Vector3(), up = new THREE.Vector3( 0, 1, 0 ), d = new THREE.Vector3();
		const P = this.chain.p;
		for ( let i = 0; i < P.length - 1; i ++ ) {

			d.subVectors( P[ i ], P[ i + 1 ] ).normalize();
			q.setFromUnitVectors( up, d );
			q2.setFromAxisAngle( up, i % 2 ? Math.PI / 2 : 0 );
			mid.addVectors( P[ i ], P[ i + 1 ] ).multiplyScalar( 0.5 );
			m.compose( mid, q.multiply( q2 ), new THREE.Vector3( 1, 1, 1 ) );
			this.links.setMatrixAt( i, m );

		}

		this.links.instanceMatrix.needsUpdate = true;
		// the satchel hangs from the last link, its back against the hip
		const end = P[ P.length - 1 ], prev = P[ P.length - 2 ];
		d.subVectors( prev, end ).normalize();
		const face = new THREE.Vector3( end.x - this.knight.position.x, 0, end.z - this.knight.position.z ).normalize();
		const right = new THREE.Vector3().crossVectors( d, face ).normalize();
		const fwd = new THREE.Vector3().crossVectors( right, d );
		m.makeBasis( right, d, fwd ).setPosition( end );
		this.satchel.matrixAutoUpdate = false;
		this.satchel.matrix.copy( m );
		this.satchel.matrixWorldNeedsUpdate = true;

	}

	updateStrips() {

		for ( const s of this.strips ) {

			const a = s.mesh.geometry.attributes.position;
			for ( let i = 0; i < s.v.p.length; i ++ ) a.setXYZ( i, s.v.p[ i ].x, s.v.p[ i ].y, s.v.p[ i ].z );
			a.needsUpdate = true;
			s.mesh.geometry.computeVertexNormals();

		}

	}

	report() {

		return {
			sword: +( this.sword?.maxPhi || 0 ).toFixed( 3 ),
			holster: +( this.holster?.maxPhi || 0 ).toFixed( 3 ),
			pouch: +( this.pouch?.maxPhi || 0 ).toFixed( 3 ),
			ropeTip: this.rope ? this.rope.p.at( - 1 ).toArray().map( ( v ) => +v.toFixed( 2 ) ) : null,
		};

	}

}
