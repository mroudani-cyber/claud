// CharacterRig: the knight's body. 115 kg of man and steel, so he gathers speed
// slowly, banks 5-10 degrees into turns, compresses his knees when he stops,
// and when the floor or the weather asks too much of his balance (a 180 snap
// turn at speed, a sudden stop, catching a toe on a curb, a gust, a recoil) he
// stumbles and recovers.
//
// Layers, in order, every frame:
//   1. mocap locomotion: idle / walk / jog / run blended by speed, phase-locked
//      so their footfalls line up, played at the rate that matches the ground
//      speed; one-shot stop / stumble / turn clips on top
//   2. posture springs: lean into acceleration and into the wind, bank, recoil
//      and stumble impulses, breathing (0.22-0.6 Hz with exertion), idle sway
//   3. (weapons: arm IK to the shotgun and shield, run by WeaponSystem)
//   4. feet: ground raycasts, pelvis drop, two-bone leg IK, and foot locking so
//      a planted foot never slides
import * as THREE from 'three/webgpu';
import { setWorldQuat, rotateWorld, twoBoneIK, Spring } from './ik.js';

const UP = new THREE.Vector3( 0, 1, 0 );
const MASS = 115;

export const SPEEDS = { walk: 1.25, jog: 3.0, run: 4.7 };

export class Knight {

	constructor( gltf, meta, { world, RAPIER, weather, foley } ) {

		this.meta = meta;
		this.world = world;
		this.RAPIER = RAPIER;
		this.weather = weather;
		this.foley = foley;
		this.root = new THREE.Group();
		this.root.name = 'knight-root';
		this.model = gltf.scene;
		this.root.add( this.model );
		this.bones = {};
		this.model.traverse( ( o ) => {

			if ( o.isBone ) this.bones[ o.name ] = o;

		} );
		this.rest = Object.values( this.bones ).map( ( b ) => [ b, b.position.clone(), b.quaternion.clone(), b.scale.clone() ] );
		this.model.updateMatrixWorld( true );
		const B = this.bones;
		const wp = ( n ) => B[ n ].getWorldPosition( new THREE.Vector3() );
		this.restPelvis = wp( 'pelvis' );
		this.ankle = { l: wp( 'foot_l' ).y, r: wp( 'foot_r' ).y };
		this.legLen = wp( 'thigh_l' ).distanceTo( wp( 'calf_l' ) ) + wp( 'calf_l' ).distanceTo( wp( 'foot_l' ) );

		this.setupAnimation( gltf.animations );
		this.setupController();

		// locomotion state
		this.position = new THREE.Vector3( 0, 0, 0 );
		this.velocity = new THREE.Vector3();
		this.yaw = 0;
		this.yawRate = 0;
		this.speed = 0;
		this.input = new THREE.Vector3(); // desired move direction (world, length 0..1)
		this.sprint = false;
		this.walkOnly = false;
		this.state = 'move'; // move | brake (snap turn or sudden stop) | stumble
		this.stateTime = 0;
		this.phase = 0;
		this.exertion = 0;   // 0..1, builds while sprinting, drives breathing rate and depth
		this.breath = 0;
		this.time = 0;
		this.events = [];    // [time, text] for the HUD and the audits
		this.groundY = 0;
		this.modelY = 0;
		this.pelvisDrop = 0;
		this.knee = new Spring( 2.2, 0.45 ); // knee compression (pelvis drop), metres
		// posture springs, radians: pitch (+ forward), roll (+ to his right), yaw
		this.pitch = new Spring( 2.0, 0.42 );
		this.roll = new Spring( 2.4, 0.5 );
		this.twist = new Spring( 2.6, 0.45 );
		this.bank = 0;
		this.windLean = new THREE.Vector2();
		this.feet = {
			l: { lock: null, w: 0, contact: false, was: false, target: new THREE.Vector3(), ground: 0, normal: new THREE.Vector3( 0, 1, 0 ) },
			r: { lock: null, w: 0, contact: false, was: false, target: new THREE.Vector3(), ground: 0, normal: new THREE.Vector3( 0, 1, 0 ) },
		};
		this.slide = { l: 0, r: 0, max: 0 }; // audit: how far planted feet moved (m)
		this.prevAccel = new THREE.Vector3();
		this.prevVel = new THREE.Vector3();
		this.accel = new THREE.Vector3();

	}

	// ---------------------------------------------------------------- animation
	setupAnimation( animations ) {

		this.mixer = new THREE.AnimationMixer( this.model );
		this.actions = {};
		const clips = this.meta.clips;
		for ( const clip of animations ) {

			const name = Object.keys( clips ).find( ( k ) => clip.name === k || clip.name.startsWith( k + '_' ) || clip.name.endsWith( '|' + k ) ) || clip.name;
			const info = clips[ name ];
			if ( info && info.kind === 'once' ) this.stripRootMotion( clip );
			const a = this.mixer.clipAction( clip );
			a.play();
			a.setEffectiveWeight( 0 );
			a.paused = true; // we drive every action's time ourselves
			this.actions[ name ] = a;

		}

		this.loops = [ 'idle', 'walk', 'jog', 'run' ].filter( ( k ) => this.actions[ k ] );
		// phase offsets: shift each loop so its left footfall lands at phase 0
		this.offset = {};
		for ( const k of [ 'walk', 'jog', 'run' ] ) this.offset[ k ] = this.findFootfall( k );
		this.overlays = { stop: 0, stumble: 0, turn90: 0, look_around: 0 };
		this.overlayTime = { stop: 0, stumble: 0, turn90: 0, look_around: 0 };

	}

	/** One-shot clips moved the man across the capture room; the controller moves him here. */
	stripRootMotion( clip ) {

		const tr = clip.tracks.find( ( t ) => t.name === 'pelvis.position' );
		if ( ! tr ) return;
		const pelvis = this.bones.pelvis;
		const pq = pelvis.parent.getWorldQuaternion( new THREE.Quaternion() );
		const up = UP.clone().applyQuaternion( pq.invert() ); // world up in the pelvis' parent space
		const s = pelvis.parent.getWorldScale( new THREE.Vector3() ).x || 1;
		const v = tr.values;
		const v0 = new THREE.Vector3( v[ 0 ], v[ 1 ], v[ 2 ] );
		const p = new THREE.Vector3();
		for ( let i = 0; i < v.length; i += 3 ) {

			p.set( v[ i ], v[ i + 1 ], v[ i + 2 ] ).sub( v0 );
			const h = p.dot( up );
			p.copy( v0 ).addScaledVector( up, h );
			v[ i ] = p.x; v[ i + 1 ] = p.y; v[ i + 2 ] = p.z;

		}

		void s;

	}

	findFootfall( name ) {

		const a = this.actions[ name ];
		if ( ! a ) return 0;
		const d = a.getClip().duration;
		let best = 0, bestY = Infinity;
		const foot = this.bones.foot_l, v = new THREE.Vector3();
		for ( const o of this.loops ) this.actions[ o ].setEffectiveWeight( 0 );
		a.setEffectiveWeight( 1 );
		for ( let i = 0; i < 48; i ++ ) {

			this.resetPose();
			a.time = d * i / 48;
			this.mixer.update( 0 );
			this.model.updateMatrixWorld( true );
			foot.getWorldPosition( v );
			if ( v.y < bestY ) bestY = v.y, best = i / 48;

		}

		a.setEffectiveWeight( 0 );
		this.resetPose();
		return best;

	}

	resetPose() {

		for ( const [ b, p, q, s ] of this.rest ) {

			b.position.copy( p );
			b.quaternion.copy( q );
			b.scale.copy( s );

		}

	}

	// ---------------------------------------------------------------- physics body
	setupController() {

		const R = this.RAPIER;
		this.halfHeight = 0.6;
		this.radius = 0.32; // pauldrons and tassets make him wide
		this.body = this.world.createRigidBody( R.RigidBodyDesc.kinematicPositionBased().setTranslation( 0, this.halfHeight + this.radius + 0.02, 0 ) );
		this.collider = this.world.createCollider( R.ColliderDesc.capsule( this.halfHeight, this.radius ).setCollisionGroups( 0x0001ffff ), this.body );
		this.ctrl = this.world.createCharacterController( 0.02 );
		this.ctrl.enableAutostep( 0.22, 0.18, false );
		this.ctrl.enableSnapToGround( 0.35 );
		this.ctrl.setMaxSlopeClimbAngle( THREE.MathUtils.degToRad( 42 ) );
		this.ctrl.setMinSlopeSlideAngle( THREE.MathUtils.degToRad( 50 ) );
		this.ctrl.setApplyImpulsesToDynamicBodies( true );
		this.ctrl.setCharacterMass( MASS );
		this.vy = 0;

	}

	teleport( x, z, yaw = 0 ) {

		this.body.setTranslation( { x, y: this.halfHeight + this.radius + 0.02, z }, true );
		this.body.setNextKinematicTranslation( { x, y: this.halfHeight + this.radius + 0.02, z } );
		this.position.set( x, 0, z );
		this.modelY = 0;
		this.velocity.set( 0, 0, 0 );
		this.speed = 0;
		this.yaw = yaw;
		for ( const f of Object.values( this.feet ) ) f.lock = null;

	}

	log( text ) {

		this.events.push( [ this.time, text ] );
		if ( this.events.length > 40 ) this.events.shift();

	}

	/** A shove to the posture: recoil, a gust, a stumble. Radians per second. */
	impulse( pitch = 0, roll = 0, yaw = 0 ) {

		this.pitch.v += pitch;
		this.roll.v += roll;
		this.twist.v += yaw;

	}

	stumble( strength = 1, why = 'stumble' ) {

		if ( this.state === 'stumble' && this.stateTime < 0.4 ) return;
		this.state = 'stumble';
		this.stateTime = 0;
		this.stumbleStrength = Math.min( 1, strength );
		this.overlayTime.stumble = 0.35; // skip the clip's lead-in
		this.impulse( 2.6 * strength, ( Math.random() - 0.5 ) * 2 * strength, ( Math.random() - 0.5 ) * 1.2 * strength );
		this.knee.v -= 0.5 * strength;
		this.foley?.clatter( 0.8 + 0.4 * strength );
		this.log( why );

	}

	// ---------------------------------------------------------------- update
	update( dt, aimYaw = null ) {

		this.time += dt;
		this.stateTime += dt;
		this.locomotion( dt, aimYaw );
		this.animate( dt );
		this.posture( dt );

	}

	locomotion( dt, aimYaw ) {

		const inp = this.input;
		const want = Math.min( 1, inp.length() );
		const dir = want > 0.01 ? inp.clone().setY( 0 ).normalize() : null;
		const maxSpeed = this.walkOnly ? SPEEDS.walk : this.sprint ? SPEEDS.run : SPEEDS.jog;
		const target = dir ? dir.clone().multiplyScalar( maxSpeed * want ) : new THREE.Vector3();
		const speed = this.velocity.length();
		const fwd = new THREE.Vector3( Math.sin( this.yaw ), 0, Math.cos( this.yaw ) );

		// --- heavy-body events
		if ( this.state === 'move' ) {

			if ( dir && speed > 2.6 && fwd.dot( dir ) < - 0.5 ) {

				// 180 degree snap turn at a run: plant, brake hard, the steel keeps going
				this.state = 'brake';
				this.stateTime = 0;
				this.brakeKind = 'turn';
				this.impulse( 3.2, 0.8 * Math.sign( fwd.x * dir.z - fwd.z * dir.x || 1 ), 0 );
				this.overlayTime.stop = 0.2;
				this.knee.v -= 0.45;
				this.foley?.clatter( 1.2 );
				this.log( 'snap turn 180: brake + stumble' );

			} else if ( ! dir && speed > 3.2 ) {

				this.state = 'brake';
				this.stateTime = 0;
				this.brakeKind = 'stop';
				this.impulse( 2.4, 0, 0 );
				this.overlayTime.stop = 0.15;
				this.knee.v -= 0.4;
				this.foley?.clatter( 1.0 );
				this.log( 'sudden stop' );

			}

		}

		let accel = 4.2, decel = 6.5;
		if ( this.state === 'brake' ) {

			decel = 9.5;
			const done = speed < 0.6 || this.stateTime > 1.6;
			if ( this.brakeKind === 'turn' && this.stateTime > 0.25 && ! this.turnStumbled ) {

				this.turnStumbled = true;
				this.stumble( 0.85, 'stumble on the snap turn, recovering' );
				this.state = 'brake';
				this.stateTime = 0.25;

			}

			if ( done ) {

				this.state = 'move';
				this.turnStumbled = false;
				if ( this.brakeKind === 'stop' ) this.log( 'stopped, settling' );

			}

		} else if ( this.state === 'stumble' ) {

			accel = 1.2;
			if ( this.stateTime > 1.1 ) {

				this.state = 'move';
				this.log( 'recovered' );

			}

		}

		// --- momentum: limited acceleration toward the wanted velocity
		const brakeOnly = this.state === 'brake';
		const goal = brakeOnly ? new THREE.Vector3() : target;
		const dv = goal.clone().sub( this.velocity );
		const along = speed > 0.01 ? dv.dot( this.velocity ) / speed : 0;
		const lim = ( along < 0 ? decel : accel ) * dt;
		if ( dv.length() > lim ) dv.setLength( lim );
		this.velocity.add( dv );
		// a heavy man cannot sidestep at a run: bleed the sideways part through the turn rate
		this.speed = this.velocity.length();

		// --- facing: toward the velocity (or the aim when aiming), slower at speed
		let wantYaw = this.yaw;
		if ( aimYaw !== null ) wantYaw = aimYaw;
		else if ( this.speed > 0.15 ) wantYaw = Math.atan2( this.velocity.x, this.velocity.z );
		else if ( dir ) wantYaw = Math.atan2( dir.x, dir.z );
		let d = wantYaw - this.yaw;
		d = Math.atan2( Math.sin( d ), Math.cos( d ) );
		const turnRate = THREE.MathUtils.lerp( 7.5, 3.2, Math.min( 1, this.speed / SPEEDS.run ) ) * ( this.state === 'brake' ? 0.35 : 1 );
		const step = THREE.MathUtils.clamp( d, - turnRate * dt, turnRate * dt );
		this.yaw += step;
		this.yawRate = THREE.MathUtils.lerp( this.yawRate, step / Math.max( dt, 1e-4 ), Math.min( 1, dt * 8 ) );
		// when not aiming, the velocity follows the body around: momentum is kept, direction turns
		if ( aimYaw === null && this.speed > 0.5 && this.state === 'move' ) {

			const vy = Math.atan2( this.velocity.x, this.velocity.z );
			let e = this.yaw - vy;
			e = Math.atan2( Math.sin( e ), Math.cos( e ) );
			const k = Math.min( 1, dt * 6 );
			const ny = vy + e * k;
			this.velocity.set( Math.sin( ny ) * this.speed, 0, Math.cos( ny ) * this.speed );

		}

		// --- body acceleration (for posture, armor and gear inertia)
		this.accel.subVectors( this.velocity, this.prevVel ).divideScalar( Math.max( dt, 1e-4 ) );
		this.prevVel.copy( this.velocity );

		// --- move the capsule
		const R = this.RAPIER;
		this.vy = this.grounded ? - 0.5 : this.vy - 9.81 * dt;
		const move = { x: this.velocity.x * dt, y: this.vy * dt, z: this.velocity.z * dt };
		this.ctrl.computeColliderMovement( this.collider, move, R.QueryFilterFlags.EXCLUDE_SENSORS, 0x00010001 );
		const m = this.ctrl.computedMovement();
		this.grounded = this.ctrl.computedGrounded();
		const t = this.body.translation();
		const ny = t.y + m.y;
		const stepUp = ( t.y + m.y ) - t.y;
		this.body.setNextKinematicTranslation( { x: t.x + m.x, y: ny, z: t.z + m.z } );
		// blocked by a wall: lose that part of the momentum
		if ( dt > 0 ) {

			const ax = m.x / dt, az = m.z / dt;
			if ( Math.hypot( ax, az ) < this.speed * 0.5 && this.speed > 1 ) {

				this.velocity.set( ax, 0, az );
				this.impulse( 1.5, 0, 0 );

			}

		}

		// toe caught on a step edge at speed: the autostep lifted him more than a stride would
		if ( this.grounded && stepUp > 0.07 && this.speed > 2.4 && this.state === 'move' ) this.stumble( 0.7, 'toe caught on a step edge' );
		this.position.set( t.x + m.x, ny - ( this.halfHeight + this.radius + 0.02 ), t.z + m.z );
		// the visual body rises smoothly onto steps (the capsule snaps)
		this.modelY += ( this.position.y - this.modelY ) * Math.min( 1, dt * 14 );
		if ( Math.abs( this.position.y - this.modelY ) > 0.4 ) this.modelY = this.position.y;

		// --- wind: posture lean into it, and a stagger when a strong gust hits
		const wv = this.weather.at( new THREE.Vector3( this.position.x, 1.3, this.position.z ) );
		const ws = Math.hypot( wv.x, wv.z );
		const rel = new THREE.Vector2( wv.x, wv.z );
		// drag on a 0.75 m2 armored man: F = 0.5 rho Cd A v^2
		const drag = 0.5 * 1.2 * 1.1 * 0.75 * ws * ws;
		const lean = Math.min( 0.16, drag / ( MASS * 9.81 ) * 1.6 );
		const fx = Math.sin( this.yaw ), fz = Math.cos( this.yaw );
		const windFwd = ws > 0.01 ? ( rel.x * fx + rel.y * fz ) / ws : 0, windSide = ws > 0.01 ? ( rel.x * fz - rel.y * fx ) / ws : 0;
		this.windLean.set( - windFwd * lean, - windSide * lean );
		this.lastGustWind = this.lastGustWind ?? ws;
		if ( ws > 14 && ws - this.lastGustWind > 3 && this.state === 'move' && this.time - ( this.lastStagger || - 9 ) > 3 ) {

			this.lastStagger = this.time;
			this.stumble( 0.45, 'staggered by a gust' );
			this.impulse( windFwd * 1.4, windSide * 1.4, 0 );

		}

		this.lastGustWind += ( ws - this.lastGustWind ) * Math.min( 1, dt * 3 );
		this.windSpeed = ws;
		// exertion: builds when running, recovers at rest
		const e = this.speed > SPEEDS.jog + 0.4 ? 0.09 : this.speed > 1.6 ? 0.02 : - 0.05;
		this.exertion = THREE.MathUtils.clamp( this.exertion + e * dt, 0, 1 );

	}

	animate( dt ) {

		const s = this.speed;
		const A = this.actions;
		const clips = this.meta.clips;
		const w = { idle: 0, walk: 0, jog: 0, run: 0 };
		const W = SPEEDS.walk, J = SPEEDS.jog, Rn = SPEEDS.run;
		if ( s < 0.08 ) w.idle = 1;
		else if ( s < W ) { const t = s / W; w.idle = 1 - Math.min( 1, t * 2.5 ); w.walk = 1 - w.idle; }
		else if ( s < 2.2 ) { const t = ( s - W ) / ( 2.2 - W ); w.walk = 1 - t; w.jog = t; }
		else if ( s < J ) w.jog = 1;
		else { const t = Math.min( 1, ( s - J ) / ( Rn - J ) ); w.jog = 1 - t; w.run = t; }
		// cycle length (metres per stride pair) blended across the moving clips
		let len = 0, tw = 0;
		for ( const k of [ 'walk', 'jog', 'run' ] ) if ( w[ k ] > 0 && clips[ k ] ) {

			len += w[ k ] * clips[ k ].speed * clips[ k ].duration;
			tw += w[ k ];

		}

		if ( tw > 0 ) this.phase = ( this.phase + s / ( len / tw ) * dt ) % 1;
		this.weights = w;

		// one-shot overlays: their weight envelopes follow the state machine
		const env = this.overlays;
		const brake = this.state === 'brake';
		env.stop += ( ( brake ? 0.75 : 0 ) - env.stop ) * Math.min( 1, dt * ( brake ? 10 : 3 ) );
		const st = this.state === 'stumble' ? 0.55 * ( this.stumbleStrength || 1 ) * Math.min( 1, this.stateTime * 6 ) * Math.max( 0, 1 - this.stateTime / 1.2 ) : 0;
		env.stumble += ( st - env.stumble ) * Math.min( 1, dt * 12 );
		// idle fidget: after a while standing, he looks around
		this.idleTime = s < 0.1 && this.state === 'move' ? ( this.idleTime || 0 ) + dt : 0;
		// the 'look_around' clip is a crouch-and-search (the pelvis drops 40 cm, the head to the
		// knees): blended over the standing idle it sank him into a squat with the gun and shield
		// still posed for standing. The standing variety comes from the gun idles (gunanim.js).
		const look = 0;
		if ( this.idleTime > 7 + ( clips.look_around?.duration || 5 ) + 6 ) this.idleTime = 0;
		env.look_around += ( look - env.look_around ) * Math.min( 1, dt * 1.5 );
		const over = env.stop + env.stumble + env.look_around;
		const base = Math.max( 0, 1 - over );

		this.resetPose();
		for ( const k of this.loops ) {

			const a = A[ k ];
			a.setEffectiveWeight( w[ k ] * base );
			const d = a.getClip().duration;
			if ( k === 'idle' ) a.time = ( this.time % d );
			else a.time = ( ( this.phase + this.offset[ k ] ) % 1 ) * d;

		}

		for ( const k of [ 'stop', 'stumble', 'look_around' ] ) {

			const a = A[ k ];
			if ( ! a ) continue;
			const d = a.getClip().duration;
			if ( env[ k ] > 0.01 ) this.overlayTime[ k ] = Math.min( d - 0.01, this.overlayTime[ k ] + dt * ( k === 'stop' ? 1.4 : 1 ) );
			else this.overlayTime[ k ] = k === 'look_around' ? 0 : this.overlayTime[ k ];
			a.time = this.overlayTime[ k ];
			a.setEffectiveWeight( env[ k ] );

		}

		this.mixer.update( 0 );

		// place the model: position, heading, bank into the turn
		const bankTarget = THREE.MathUtils.clamp( - this.yawRate * this.speed * 0.045, - 0.17, 0.17 ); // up to ~10 degrees
		this.bank += ( bankTarget - this.bank ) * Math.min( 1, dt * 5 );
		this.root.position.set( this.position.x, this.modelY, this.position.z );
		this.root.rotation.set( 0, this.yaw, 0 );
		this.model.rotation.set( 0, 0, this.bank );
		this.root.updateMatrixWorld( true );

	}

	posture( dt ) {

		const B = this.bones;
		// targets: lean into acceleration (the feet must get ahead of a stopping body), into the wind
		const fx = Math.sin( this.yaw ), fz = Math.cos( this.yaw );
		const aF = this.accel.x * fx + this.accel.z * fz;
		const aS = this.accel.x * fz - this.accel.z * fx;
		this.pitch.target = THREE.MathUtils.clamp( aF * 0.022, - 0.2, 0.2 ) + this.windLean.x + this.speed * 0.025;
		this.roll.target = THREE.MathUtils.clamp( - aS * 0.012, - 0.1, 0.1 ) + this.windLean.y;
		this.twist.target = 0;
		const p = this.pitch.step( dt ), r = this.roll.step( dt ), y = this.twist.step( dt );
		// knee compression: deceleration and landing push the pelvis down
		this.knee.target = - Math.min( 0.06, Math.max( 0, - aF ) * 0.006 ) - ( this.state === 'brake' ? 0.04 : 0 );
		const kneeDrop = this.knee.step( dt );
		this.pelvisDrop = Math.min( 0, kneeDrop );

		// breathing: 0.25 Hz at rest, up to 0.6 Hz after a sprint; deeper with exertion
		const rate = 0.25 + 0.35 * this.exertion;
		this.breath += dt * rate * Math.PI * 2;
		const br = Math.sin( this.breath );
		const depth = 0.012 + 0.03 * this.exertion;
		// postural sway at ~0.1 Hz when standing
		const still = Math.max( 0, 1 - this.speed * 2 );
		const sway = Math.sin( this.time * 0.11 * Math.PI * 2 ) * 0.012 * still;

		const right = new THREE.Vector3( - fz, 0, fx ).negate(); // his right is -X in model space (he faces +Z, left is +X)
		const fwdW = new THREE.Vector3( fx, 0, fz );
		const side = new THREE.Vector3().crossVectors( UP, fwdW ); // +X in model space: his left
		// pitch about the axis to his left (positive pitch leans forward)
		const spread = [ [ 'spine_01', 0.3 ], [ 'spine_02', 0.3 ], [ 'spine_03', 0.4 ] ];
		for ( const [ n, k ] of spread ) {

			B[ n ].parent.updateMatrixWorld( true );
			rotateWorld( B[ n ], side, p * k );
			rotateWorld( B[ n ], fwdW, r * k );
			rotateWorld( B[ n ], UP, y * k );

		}

		// the gun's layer: a shot through the shoulder, a style's stance, an idle's look round
		const L = this.layer;
		if ( L ) {

			for ( const [ n, k ] of spread ) {

				rotateWorld( B[ n ], side, L.pitch * k );
				rotateWorld( B[ n ], UP, L.twist * k );
				rotateWorld( B[ n ], fwdW, L.roll * k );

			}

			rotateWorld( B.clavicle_r, UP, - L.shoulder * 0.8 );
			rotateWorld( B.neck_01, side, L.head * 0.6 );
			rotateWorld( B.head, side, L.head * 0.4 );
			rotateWorld( B.neck_01, UP, L.headYaw * 0.5 );
			rotateWorld( B.head, UP, L.headYaw * 0.5 );
			rotateWorld( B.head, fwdW, L.headRoll );
			this.pelvisDrop += L.crouch;

		}

		// breathing lifts the chest and the shoulders
		rotateWorld( B.spine_03, side, - br * depth );
		for ( const s of [ 'l', 'r' ] ) rotateWorld( B[ `clavicle_${ s }` ], fwdW, ( s === 'l' ? 1 : - 1 ) * br * depth * 0.6 );
		// the head keeps the horizon: undo most of the posture tilt
		rotateWorld( B.neck_01, side, - p * 0.5 + br * depth * 0.5 );
		rotateWorld( B.neck_01, fwdW, - ( r + this.bank ) * 0.6 );
		B.pelvis.position.y += 0;
		this.swayOffset = sway;
		void right;

	}

	/** Feet on the ground: called after the arms are posed (the pelvis drop moves the whole body). */
	solveFeet( dt ) {

		const B = this.bones;
		const R = this.RAPIER;
		const pel = B.pelvis;
		// pelvis: knee compression, sway, and dropping to reach a lower foothold
		const hits = {};
		for ( const s of [ 'l', 'r' ] ) {

			const foot = B[ `foot_${ s }` ].getWorldPosition( new THREE.Vector3() );
			const ray = new R.Ray( { x: foot.x, y: foot.y + 0.6, z: foot.z }, { x: 0, y: - 1, z: 0 } );
			const hit = this.world.castRayAndGetNormal( ray, 1.6, true, R.QueryFilterFlags.EXCLUDE_DYNAMIC, undefined, this.collider );
			const g = hit ? foot.y + 0.6 - hit.timeOfImpact : this.modelY;
			hits[ s ] = { g, n: hit ? new THREE.Vector3( hit.normal.x, hit.normal.y, hit.normal.z ) : UP.clone() };

		}

		const dl = hits.l.g - this.modelY, dr = hits.r.g - this.modelY;
		const drop = Math.min( 0, Math.min( dl, dr ) ) + this.pelvisDrop;
		this.dropS = ( this.dropS ?? 0 ) + ( drop - ( this.dropS ?? 0 ) ) * Math.min( 1, dt * 12 );
		const side = new THREE.Vector3( Math.cos( this.yaw ), 0, - Math.sin( this.yaw ) );
		pel.parent.updateMatrixWorld( true );
		const wpos = pel.getWorldPosition( new THREE.Vector3() ).add( new THREE.Vector3( 0, this.dropS, 0 ) ).addScaledVector( side, this.swayOffset || 0 );
		const local = pel.parent.worldToLocal( wpos.clone() );
		pel.position.copy( local );
		pel.updateMatrixWorld( true );

		for ( const s of [ 'l', 'r' ] ) {

			const f = this.feet[ s ];
			const thigh = B[ `thigh_${ s }` ], calf = B[ `calf_${ s }` ], foot = B[ `foot_${ s }` ];
			const fp = foot.getWorldPosition( new THREE.Vector3() );
			const fq = foot.getWorldQuaternion( new THREE.Quaternion() );
			const animH = fp.y - this.modelY - this.dropS; // foot height in the animation, above its ground
			const ground = hits[ s ].g;
			// contact: the foot is down in the animation
			f.contact = animH < this.ankle[ s ] + 0.035 && this.state !== 'stumble';
			const target = fp.clone();
			target.y = ground + Math.max( animH, this.ankle[ s ] * 0.92 );
			if ( f.contact ) {

				if ( ! f.lock ) {

					f.lock = target.clone();
					f.lockTime = this.time;
					if ( this.speed > 0.3 ) this.foley?.step( s, this.speed, this.surfaceAt( fp ) );

				}

				// a locked foot stays put; let go if the body has left it too far behind
				if ( f.lock.distanceTo( target ) > 0.28 ) f.lock = null;
				f.w = Math.min( 1, f.w + dt * 20 );

			} else {

				if ( f.lock ) {

					this.slide[ s ] = 0;
					f.lock = null;

				}

				f.w = Math.max( 0, f.w - dt * 8 );

			}

			if ( f.lock ) target.x = THREE.MathUtils.lerp( target.x, f.lock.x, f.w ), target.z = THREE.MathUtils.lerp( target.z, f.lock.z, f.w );
			f.target.copy( target );
			// align the sole to the ground normal while planted (ramps)
			let q = fq;
			if ( f.contact ) {

				const align = new THREE.Quaternion().setFromUnitVectors( UP, hits[ s ].n );
				q = align.multiply( fq );

			}

			const pole = new THREE.Vector3( Math.sin( this.yaw ), 0, Math.cos( this.yaw ) );
			twoBoneIK( thigh, calf, foot, target, pole, q );
			// audit: planted-foot sliding
			if ( f.contact && f.lock && f.lockTime < this.time - 0.03 ) {

				const now = foot.getWorldPosition( new THREE.Vector3() );
				const d = Math.hypot( now.x - f.lock.x, now.z - f.lock.z );
				this.slide[ s ] = d;
				this.slide.max = Math.max( this.slide.max, d );

			}

		}

	}

	surfaceAt( p ) {

		if ( Math.max( Math.abs( p.x ), Math.abs( p.z ) ) < 13 ) return 'stone';
		if ( p.x > - 3.5 && p.x < 3.5 && p.z > 13 && p.z < 70 ) return 'asphalt';
		return p.y > 0.05 ? 'stone' : 'earth';

	}

}
