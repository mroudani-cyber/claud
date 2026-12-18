// Physics: everything in the study that a body can move, moves.
//
// Rapier rigid bodies at a fixed 120 Hz step. Small things (chess pieces, the
// tea set, books, the clock) are light dynamic bodies; the chairs, ottoman and
// coffee table are heavy dynamic bodies you can shove; cabinets, walls and the
// armchair are static with their exact mesh shape. The player is a capsule
// moved by a character controller that pushes what it walks into with its
// own mass; hands and feet are kinematic spheres that knock small things
// over. Limbs that meet something solid are pushed back (see Character.contact).
// Plants are spring systems that bend away from whatever brushes them.
import * as THREE from 'three/webgpu';
import RAPIER from '@dimforge/rapier3d-compat';

const STEP = 1 / 120;
const PLAYER_MASS = 62;

// collision groups: 16-bit membership << 16 | filter
const G_STATIC = 0x0001, G_HEAVY = 0x0002, G_LIGHT = 0x0004, G_PLAYER = 0x0008, G_LIMB = 0x0010;
const groups = ( member, filter ) => ( member << 16 ) | filter;

// what each thing is made of. mass in kg; damping for soft things
const SPEC = [
	{ re: /^piece_/, mass: 0.045, friction: 0.5, bounce: 0.15 },
	{ re: /^board$/, mass: 0.9, friction: 0.6, bounce: 0.05 },
	{ re: /teapot_01$/, mass: 0.7, friction: 0.5, bounce: 0.1, base: 0.4 },
	{ re: /tea_set_01_/, mass: 0.18, friction: 0.5, bounce: 0.12 },
	{ re: /book_encyclopedia_set_01_book/, mass: 0.55, friction: 0.7, bounce: 0.02 },
	{ re: /pillow/, mass: 0.45, friction: 0.9, bounce: 0, damping: 2.5 },
	{ re: /^mantel_clock_01/, mass: 2.2, friction: 0.6, bounce: 0.05, base: 0.5 },
	{ re: /^brass_candleholders/, mass: 1.6, friction: 0.5, bounce: 0.05, base: 0.8 }, // cast brass foot, light arms
	{ re: /^GreenChair_01/, mass: 9, friction: 0.45, bounce: 0, heavy: true },
	{ re: /^Ottoman_01/, mass: 14, friction: 0.55, bounce: 0, heavy: true },
	{ re: /^gothic_coffee_table/, mass: 17, friction: 0.5, bounce: 0, heavy: true },
];
// fixed, with their exact (triangle mesh) shape
const STATIC = /^(ClassicConsole_01|vintage_cabinet_01|vintage_grandfather_clock_01|ClassicNightstand_01|ArmChair_01|ceramic_vase_03|vintage_oil_lamp|marble_bust_01)/;

export class Physics {

	static async create( scene, meta ) {

		await RAPIER.init();
		return new Physics( scene, meta );

	}

	constructor( scene, meta ) {

		this.scene = scene;
		this.meta = meta;
		this.world = new RAPIER.World( { x: 0, y: - 9.81, z: 0 } );
		this.world.timestep = STEP;
		this.acc = 0;
		this.bodies = []; // { obj, body, scale, light, heavy }
		this.plants = [];
		this.awake = false;
		this.events = []; // impacts this frame, for sound / reactions
		this.buildRoom();

	}

	// ------------------------------------------------------------------ the room
	buildRoom() {

		const W = this.world;
		const b = this.meta.walkBounds;
		// floor and the four walls (the walk bounds stop 15 cm short of the plaster)
		const fixed = W.createRigidBody( RAPIER.RigidBodyDesc.fixed() );
		const box = ( hx, hy, hz, x, y, z ) => W.createCollider( RAPIER.ColliderDesc.cuboid( hx, hy, hz ).setTranslation( x, y, z ).setFriction( 0.7 )
			.setCollisionGroups( groups( G_STATIC, 0xffff ) ), fixed );
		box( 10, 0.5, 10, 0, - 0.5, 0 );
		const x0 = b.min[ 0 ] - 0.15, x1 = b.max[ 0 ] + 0.15, z0 = b.min[ 2 ] - 0.15, z1 = b.max[ 2 ] + 0.15;
		box( 0.5, 2, 6, x0 - 0.5, 2, 0 );
		box( 0.5, 2, 6, x1 + 0.5, 2, 0 );
		box( 6, 2, 0.5, 0, 2, z0 - 0.5 );
		box( 6, 2, 0.5, 0, 2, z1 + 0.5 );

		// walk the room: fixed furniture keeps its exact shape, loose things get a
		// body, and groups (the tea set, the books) are looked into
		this.scene.updateMatrixWorld( true );
		// things that rest inside others move with them: a lid with its pot, a
		// cup in its saucer (their shapes overlap, and would push each other over)
		const pairs = [];
		this.scene.traverse( ( o ) => {

			if ( /_lid$/.test( o.name ) ) pairs.push( [ o, o.name.replace( /_lid$/, '' ) ] );
			if ( /tea_set_01_cup_small/.test( o.name ) ) pairs.push( [ o, 'tea_set_01_saucer_circular_03' ] );

		} );
		for ( const [ o, host ] of pairs ) {

			const h = this.scene.getObjectByName( host );
			if ( h && h !== o ) h.attach( o );

		}

		const visit = ( o ) => {

			if ( o.isLight || o.isCamera ) return;
			const name = o.name || '';
			if ( STATIC.test( name ) ) return this.addStatic( o );
			const spec = SPEC.find( ( s ) => s.re.test( name ) );
			if ( spec ) return this.addDynamic( o, spec );
			for ( const c of o.children.slice() ) visit( c );

		};

		visit( this.scene );

	}

	/** World-space vertices of everything under obj (sampled), plus triangles if wanted. */
	gather( obj, maxPoints = 1500, withIndex = false ) {

		const pts = [];
		const idx = [];
		const v = new THREE.Vector3();
		obj.updateWorldMatrix( true, true );
		obj.traverse( ( m ) => {

			if ( ! m.isMesh || ! m.visible ) return;
			const pos = m.geometry.attributes.position;
			const base = pts.length / 3;
			const step = withIndex ? 1 : Math.max( 1, Math.floor( pos.count / maxPoints ) );
			for ( let i = 0; i < pos.count; i += step ) {

				v.fromBufferAttribute( pos, i ).applyMatrix4( m.matrixWorld );
				pts.push( v.x, v.y, v.z );

			}

			if ( withIndex ) {

				const ix = m.geometry.index;
				if ( ix ) for ( let i = 0; i < ix.count; i ++ ) idx.push( base + ix.getX( i ) );
				else for ( let i = 0; i < pos.count; i ++ ) idx.push( base + i );

			}

		} );
		return { pts: new Float32Array( pts ), idx: new Uint32Array( idx ) };

	}

	addStatic( obj ) {

		const { pts, idx } = this.gather( obj, 0, true );
		if ( ! pts.length ) return;
		const body = this.world.createRigidBody( RAPIER.RigidBodyDesc.fixed() );
		this.world.createCollider( RAPIER.ColliderDesc.trimesh( pts, idx ).setFriction( 0.6 )
			.setCollisionGroups( groups( G_STATIC, 0xffff ) ), body );

	}

	addDynamic( obj, spec ) {

		obj.updateWorldMatrix( true, true );
		const pos = new THREE.Vector3(), quat = new THREE.Quaternion(), scale = new THREE.Vector3();
		obj.matrixWorld.decompose( pos, quat, scale );
		const { pts } = this.gather( obj, spec.heavy ? 2500 : 800 );
		if ( pts.length < 12 ) return;
		// hull points in the body's frame (rotation and translation of the object)
		const inv = new THREE.Matrix4().compose( pos, quat, new THREE.Vector3( 1, 1, 1 ) ).invert();
		const local = new Float32Array( pts.length );
		const v = new THREE.Vector3();
		let lowest = Infinity;
		for ( let i = 0; i < pts.length; i += 3 ) {

			v.set( pts[ i ], pts[ i + 1 ], pts[ i + 2 ] );
			lowest = Math.min( lowest, v.y );
			v.applyMatrix4( inv );
			local.set( [ v.x, v.y, v.z ], i );

		}

		const desc = RAPIER.RigidBodyDesc.dynamic()
			.setTranslation( pos.x, pos.y + 0.001, pos.z ) // a hair above whatever it rests on
			.setRotation( { x: quat.x, y: quat.y, z: quat.z, w: quat.w } )
			.setLinearDamping( spec.damping ?? 0.05 ).setAngularDamping( spec.damping ?? 0.2 )
			.setCcdEnabled( ! spec.heavy )
			// at rest where it was set down; it wakes when something touches it
			.setSleeping( true );
		const body = this.world.createRigidBody( desc );
		let cd = RAPIER.ColliderDesc.convexHull( local );
		if ( ! cd ) {

			const bb = new THREE.Box3().setFromArray( local );
			const c = bb.getCenter( new THREE.Vector3() ), h = bb.getSize( new THREE.Vector3() ).multiplyScalar( 0.5 );
			cd = RAPIER.ColliderDesc.cuboid( Math.max( h.x, 0.005 ), Math.max( h.y, 0.005 ), Math.max( h.z, 0.005 ) ).setTranslation( c.x, c.y, c.z );

		}

		const member = spec.heavy ? G_HEAVY : G_LIGHT;
		const filter = spec.heavy ? ( G_STATIC | G_HEAVY | G_LIGHT | G_PLAYER ) : 0xffff;
		cd.setMass( spec.mass ).setFriction( spec.friction ).setRestitution( spec.bounce ).setCollisionGroups( groups( member, filter ) )
			.setActiveEvents( RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS ).setContactForceEventThreshold( spec.mass * 6 );
		const base = spec.base || 0;
		cd.setMass( spec.mass * ( 1 - base ) );
		const collider = this.world.createCollider( cd, body );
		if ( base ) {

			// where the weight really is: a mass-only ball (it touches nothing) at
			// the foot, so tall things stand up the way the real ones do
			const bb = new THREE.Box3().setFromArray( local );
			const c = bb.getCenter( new THREE.Vector3() );
			this.world.createCollider( RAPIER.ColliderDesc.ball( 0.01 ).setTranslation( c.x, bb.min.y + 0.015, c.z ).setMass( spec.mass * base )
				.setCollisionGroups( 0 ), body );

		}
		this.bodies.push( { obj, body, collider, scale, spec, light: ! spec.heavy, lastV: 0 } );

	}

	/** Let everything settle onto what it rests on before the game starts. */
	settle( seconds = 1.5 ) {

		for ( let i = 0; i < seconds / STEP; i ++ ) this.world.step();
		this.sync( true );

	}

	// ------------------------------------------------------------------ the player
	createPlayer( pos ) {

		const W = this.world;
		this.capR = 0.2;
		this.capHalf = 0.62;
		this.capY = this.capR + this.capHalf + 0.03;
		const body = W.createRigidBody( RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation( pos.x, this.capY, pos.z ) );
		const col = W.createCollider( RAPIER.ColliderDesc.capsule( this.capHalf, this.capR ).setCollisionGroups( groups( G_PLAYER, G_STATIC | G_HEAVY | G_LIGHT ) ), body );
		const cc = W.createCharacterController( 0.01 );
		cc.setApplyImpulsesToDynamicBodies( true );
		cc.setCharacterMass( PLAYER_MASS );
		cc.enableAutostep( 0.06, 0.1, true ); // step over a fallen book
		cc.setSlideEnabled( true );
		this.player = { body, col, cc };
		// hands and feet: kinematic balls that knock light things over
		this.limbs = {};
		for ( const [ name, r ] of [ [ 'hand_l', 0.045 ], [ 'hand_r', 0.045 ], [ 'lowerarm_l', 0.04 ], [ 'lowerarm_r', 0.04 ], [ 'foot_l', 0.05 ], [ 'foot_r', 0.05 ], [ 'calf_l', 0.055 ], [ 'calf_r', 0.055 ] ] ) {

			const lb = W.createRigidBody( RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation( pos.x, 1, pos.z ) );
			W.createCollider( RAPIER.ColliderDesc.ball( r ).setCollisionGroups( groups( G_LIMB, G_LIGHT ) ), lb );
			this.limbs[ name ] = { body: lb, r };

		}

	}

	/**
	 * Move the player by `delta` (world, metres). Slides along what it cannot
	 * pass, shoves what it can. Returns the corrected step and the impacts.
	 */
	movePlayer( pos, delta, dt ) {

		const { body, col, cc } = this.player;
		// the query must use the capsule's own groups, or it collides with our own hands
		cc.computeColliderMovement( col, { x: delta.x, y: 0, z: delta.z }, RAPIER.QueryFilterFlags.EXCLUDE_SENSORS, groups( G_PLAYER, G_STATIC | G_HEAVY | G_LIGHT ) );
		const m = cc.computedMovement();
		const hits = [];
		for ( let i = 0; i < cc.numComputedCollisions(); i ++ ) {

			const c = cc.computedCollision( i );
			if ( ! c || ! c.collider ) continue;
			const n = c.normal1;
			if ( Math.abs( n.y ) > 0.7 ) continue; // floor-like
			const nrm = new THREE.Vector3( n.x, 0, n.z ).normalize();
			// how hard we walked into it: our velocity against its surface
			const into = dt > 0 ? Math.max( 0, - ( delta.x * nrm.x + delta.z * nrm.z ) / dt ) : 0;
			const other = c.collider.parent();
			const mass = other && other.isDynamic() ? other.mass() : Infinity;
			hits.push( { normal: nrm, speed: into, mass, point: new THREE.Vector3( c.witness1?.x ?? pos.x, c.witness1?.y ?? 1, c.witness1?.z ?? pos.z ) } );

		}

		const t = body.translation();
		body.setNextKinematicTranslation( { x: t.x + m.x, y: this.capY, z: t.z + m.z } );
		return { x: m.x, z: m.z, hits };

	}

	/** Snap the player capsule (after a teleport or root motion). */
	placePlayer( pos ) {

		this.player.body.setTranslation( { x: pos.x, y: this.capY, z: pos.z }, true );

	}

	/** Drive the hand and foot spheres from the character's bones. */
	driveLimbs( bones ) {

		const v = new THREE.Vector3();
		for ( const [ name, l ] of Object.entries( this.limbs ) ) {

			const bone = bones[ name ];
			if ( ! bone ) continue;
			bone.getWorldPosition( v );
			l.body.setNextKinematicTranslation( { x: v.x, y: v.y, z: v.z } );

		}

	}

	/**
	 * Where a point of the body would sink into something it cannot move
	 * (furniture, walls): the push that keeps it out, in metres, or null.
	 */
	pushOut( p, radius ) {

		const hit = this.world.projectPoint( { x: p.x, y: p.y, z: p.z }, true, undefined, groups( G_LIMB, G_STATIC | G_HEAVY ) );
		if ( ! hit ) return null;
		const q = new THREE.Vector3( hit.point.x, hit.point.y, hit.point.z );
		const d = p.distanceTo( q );
		if ( hit.isInside ) {

			// inside: push back the way out (toward the nearest surface point, then a little more)
			const out = q.clone().sub( p );
			if ( out.lengthSq() < 1e-10 ) return null;
			return out.normalize().multiplyScalar( d + radius );

		}

		if ( d >= radius ) return null;
		return p.clone().sub( q ).normalize().multiplyScalar( radius - d );

	}

	// ------------------------------------------------------------------ plants
	addPlant( obj, opts = {} ) {

		const p = new Plant( obj, opts );
		this.plants.push( p );
		return p;

	}

	// ------------------------------------------------------------------ frame
	update( dt, touchers = [] ) {

		this.events.length = 0;
		this.acc = Math.min( this.acc + dt, 0.1 );
		let steps = 0;
		while ( this.acc >= STEP ) {

			this.world.step();
			this.acc -= STEP;
			steps ++;

		}

		const moved = steps > 0 && this.sync();
		for ( const p of this.plants ) p.update( dt, touchers );
		return moved;

	}

	sync( force = false ) {

		let moved = false;
		const m = new THREE.Matrix4(), inv = new THREE.Matrix4();
		const p = new THREE.Vector3(), q = new THREE.Quaternion();
		for ( const b of this.bodies ) {

			if ( ! force && b.body.isSleeping() ) continue;
			const t = b.body.translation(), r = b.body.rotation();
			p.set( t.x, t.y, t.z );
			q.set( r.x, r.y, r.z, r.w );
			// a hard knock: report it (sound, a wince if it was you)
			const v = b.body.linvel();
			const speed = Math.hypot( v.x, v.y, v.z );
			if ( b.lastV - speed > 0.8 ) this.events.push( { obj: b.obj, at: p.clone(), strength: ( b.lastV - speed ) * b.spec.mass } );
			b.lastV = speed;
			m.compose( p, q, b.scale );
			const parent = b.obj.parent;
			parent.updateWorldMatrix( true, false );
			inv.copy( parent.matrixWorld ).invert();
			m.premultiply( inv );
			m.decompose( b.obj.position, b.obj.quaternion, b.obj.scale );
			b.obj.updateMatrixWorld( true );
			moved = true;

		}

		return moved;

	}

}

// ---------------------------------------------------------------------- plants
// A plant is a damped spring that bends its leaves away from whatever brushes
// them, more at the tips than near the soil, with a flutter that dies away.
class Plant {

	constructor( obj, { base, height, radius, stiffness = 1.3, damping = 0.18 } = {} ) {

		this.obj = obj;
		obj.updateWorldMatrix( true, true );
		const box = new THREE.Box3().setFromObject( obj );
		this.base = base || new THREE.Vector3( ( box.min.x + box.max.x ) / 2, box.min.y, ( box.min.z + box.max.z ) / 2 );
		this.height = height || box.max.y - box.min.y;
		this.radius = radius || Math.max( box.max.x - box.min.x, box.max.z - box.min.z ) / 2;
		this.omega = 2 * Math.PI * stiffness;
		this.zeta = damping;
		this.tilt = new THREE.Vector2(); // top displacement, metres (x, z)
		this.vel = new THREE.Vector2();
		this.energy = 0;
		this.time = 0;
		this.meshes = [];
		obj.traverse( ( m ) => {

			if ( ! m.isMesh ) return;
			m.geometry = m.geometry.clone();
			const pos = m.geometry.attributes.position;
			pos.setUsage( THREE.DynamicDrawUsage );
			const rest = pos.array.slice();
			// world height of each vertex above the soil, and a phase per leaf
			const w = new THREE.Vector3();
			const h = new Float32Array( pos.count ), ph = new Float32Array( pos.count );
			for ( let i = 0; i < pos.count; i ++ ) {

				w.fromBufferAttribute( pos, i ).applyMatrix4( m.matrixWorld );
				h[ i ] = Math.max( 0, Math.min( 1, ( w.y - this.base.y ) / this.height ) );
				ph[ i ] = ( Math.sin( w.x * 41.3 + w.z * 17.1 ) * 0.5 + Math.sin( w.y * 23.7 ) * 0.5 ) * Math.PI;

			}

			const toLocal = new THREE.Matrix3().setFromMatrix4( m.matrixWorld ).invert();
			this.meshes.push( { mesh: m, pos, rest, h, ph, toLocal } );

		} );

	}

	update( dt, touchers ) {

		this.time += dt;
		// forces from whoever is near: push out of the foliage, drag along with motion
		const force = new THREE.Vector2();
		for ( const t of touchers ) {

			const d = new THREE.Vector2( this.base.x - t.p.x, this.base.z - t.p.z );
			const y = t.p.y - this.base.y;
			if ( y < - 0.1 || y > this.height + 0.15 ) continue;
			const reach = this.radius * ( 0.4 + 0.6 * Math.min( 1, Math.max( 0, y / this.height ) ) ) + t.r;
			const dist = d.length();
			if ( dist > reach ) continue;
			const pen = ( reach - dist ) / reach;
			const dir = dist > 1e-4 ? d.multiplyScalar( 1 / dist ) : new THREE.Vector2( 1, 0 );
			force.addScaledVector( dir, pen * 1.6 );
			force.x += t.v.x * pen * 0.6;
			force.y += t.v.z * pen * 0.6;

		}

		// spring: x'' = w^2 (target - x) - 2 zeta w x'
		const w = this.omega;
		const target = force.clone().multiplyScalar( this.height * 0.35 );
		if ( target.length() > this.height * 0.45 ) target.setLength( this.height * 0.45 );
		const n = Math.max( 1, Math.ceil( dt / 0.008 ) );
		const h = dt / n;
		for ( let i = 0; i < n; i ++ ) {

			const ax = w * w * ( target.x - this.tilt.x ) - 2 * this.zeta * w * this.vel.x;
			const az = w * w * ( target.y - this.tilt.y ) - 2 * this.zeta * w * this.vel.y;
			this.vel.x += ax * h;
			this.vel.y += az * h;
			this.tilt.addScaledVector( this.vel, h );

		}

		// leaves keep fluttering a while after a touch
		this.energy = Math.max( this.energy * Math.exp( - dt * 1.2 ), Math.min( 1, this.vel.length() * 2 + force.length() * 0.5 ) );
		if ( this.tilt.lengthSq() < 1e-8 && this.vel.lengthSq() < 1e-8 && this.energy < 1e-3 ) {

			if ( this.settled ) return;
			this.settled = true;

		} else this.settled = false;
		this.write();

	}

	write() {

		const flutter = this.energy * 0.012;
		const t = this.time;
		const bend = new THREE.Vector3();
		for ( const m of this.meshes ) {

			const a = m.pos.array, r = m.rest;
			for ( let i = 0, j = 0; i < m.h.length; i ++, j += 3 ) {

				const hh = m.h[ i ];
				const k = hh * hh * 1.0; // stems bend more toward the tips
				const fl = flutter * hh * Math.sin( t * 9 + m.ph[ i ] );
				// bend in world, then into the mesh's own frame; a little drop keeps the length
				bend.set( this.tilt.x * k + fl, - ( this.tilt.lengthSq() / Math.max( this.height, 0.1 ) ) * k * 0.5 + fl * 0.4, this.tilt.y * k - fl * 0.6 ).applyMatrix3( m.toLocal );
				a[ j ] = r[ j ] + bend.x;
				a[ j + 1 ] = r[ j + 1 ] + bend.y;
				a[ j + 2 ] = r[ j + 2 ] + bend.z;

			}

			m.pos.needsUpdate = true;
			m.mesh.geometry.computeBoundingSphere();

		}

	}

}
