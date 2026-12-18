// WeaponSystem: the trench shotgun in both hands, the gun in the shield.
//
// The shotgun is not glued to a hand. It has its own frame carried by the
// chest (low-ready while moving, shouldered when aiming, one-handed at the hip
// behind the raised shield), a 6-DOF recoil spring, and both arms reach for it
// with two-bone IK: right hand on the wrist of the stock, left hand on the
// forend, which really slides when he works the pump.
//
// Firing the shotgun:   trigger pull, hammer fall, a 1-2 frame muzzle flash with
//                       a 4000 K light, smoke that drifts with the wind, recoil
//                       into gun, arms and body; then pump back, a spinning brass
//                       and red shell flies out of the ejection port onto the
//                       ground (Rapier rigid body), pump forward.
// Firing the shield:    the port shutter slides up, the concealed barrel fires
//                       through the port, smoke vents from the slot, the breech
//                       kicks back, and the recoil drives his arm and body back.
import * as THREE from 'three/webgpu';
import { float, vec3, uv, smoothstep, length, mix, uniform } from 'three/tsl';
import { twoBoneIK, setWorldQuat, basisQuat, Spring } from './ik.js';

const UP = new THREE.Vector3( 0, 1, 0 );
const K4000 = new THREE.Color( 1.0, 0.81, 0.65 ); // black body at about 4000 K

class Smoke {

	constructor( scene, weather, count = 140 ) {

		this.weather = weather;
		const geo = new THREE.PlaneGeometry( 1, 1 );
		const mat = new THREE.MeshBasicNodeMaterial( { transparent: true, depthWrite: false } );
		const d = length( uv().sub( 0.5 ) ).mul( 2 );
		this.alpha = uniform( 1 );
		mat.colorNode = vec3( 0.62, 0.6, 0.57 );
		mat.opacityNode = smoothstep( float( 1 ), float( 0.15 ), d ).mul( 0.5 );
		this.pool = [];
		for ( let i = 0; i < count; i ++ ) {

			const m = new THREE.Mesh( geo, mat.clone() );
			m.material.opacityNode = smoothstep( float( 1 ), float( 0.15 ), d ).mul( uniform( 0 ).onObjectUpdate( () => m.userData.alpha ?? 0 ) );
			m.visible = false;
			m.renderOrder = 5;
			m.userData = { life: 0, max: 1, v: new THREE.Vector3(), alpha: 0, size: 0.1, grow: 1 };
			scene.add( m );
			this.pool.push( m );

		}

		this.next = 0;

	}

	puff( pos, vel, size = 0.12, life = 2.4, grow = 0.6 ) {

		const m = this.pool[ this.next ];
		this.next = ( this.next + 1 ) % this.pool.length;
		m.position.copy( pos );
		Object.assign( m.userData, { life: 0, max: life * ( 0.7 + Math.random() * 0.6 ), alpha: 0.5, size, grow } );
		m.userData.v.copy( vel );
		m.visible = true;

	}

	update( dt, camera ) {

		const w = new THREE.Vector3();
		for ( const m of this.pool ) {

			if ( ! m.visible ) continue;
			const u = m.userData;
			u.life += dt;
			if ( u.life > u.max ) {

				m.visible = false;
				continue;

			}

			// smoke takes the air's velocity within a fraction of a second, and rises a little
			this.weather.at( m.position, w );
			u.v.lerp( w, Math.min( 1, dt * 2.2 ) );
			u.v.y += 0.25 * dt;
			m.position.addScaledVector( u.v, dt );
			const t = u.life / u.max;
			const s = u.size * ( 1 + u.grow * u.life * 4 );
			m.scale.setScalar( s );
			u.alpha = 0.45 * ( 1 - t ) * Math.min( 1, u.life * 12 );
			m.quaternion.copy( camera.quaternion );

		}

	}

}

class Flash {

	constructor( scene ) {

		const geo = new THREE.PlaneGeometry( 1, 1 );
		const mat = new THREE.MeshBasicNodeMaterial( { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending } );
		const p = uv().sub( 0.5 ).mul( 2 );
		const r = length( p );
		// a hot core and a ragged star of flame
		const a = p.y.atan( p.x );
		const star = a.mul( 7 ).sin().abs().mul( 0.35 ).add( 0.3 );
		const core = smoothstep( float( 0.35 ), float( 0 ), r );
		const petals = smoothstep( star, star.mul( 0.4 ), r );
		mat.colorNode = mix( vec3( 3.5, 1.4, 0.35 ), vec3( 9, 7, 4.5 ), core ).mul( petals.add( core ) );
		mat.opacityNode = petals.add( core ).clamp( 0, 1 );
		this.side = new THREE.Mesh( geo, mat );
		this.side2 = new THREE.Mesh( geo, mat );
		this.front = new THREE.Mesh( geo, mat );
		this.group = new THREE.Group();
		this.side.rotation.y = Math.PI / 2;
		this.side.scale.set( 0.5, 0.22, 1 );
		this.side.position.z = 0.2;
		this.side2.rotation.set( 0, Math.PI / 2, Math.PI / 2 );
		this.side2.scale.set( 0.5, 0.22, 1 );
		this.side2.position.z = 0.2;
		this.front.scale.setScalar( 0.24 );
		this.group.add( this.side, this.side2, this.front );
		this.group.visible = false;
		this.light = new THREE.PointLight( K4000, 0, 9, 2 );
		this.light.castShadow = false;
		scene.add( this.group, this.light );
		this.frames = 0;
		this.lightT = 0;

	}

	fire( pos, quat, scale = 1 ) {

		this.group.position.copy( pos );
		this.group.quaternion.copy( quat );
		this.group.scale.setScalar( scale * ( 0.85 + Math.random() * 0.3 ) );
		this.front.rotation.z = Math.random() * Math.PI;
		this.group.visible = true;
		this.frames = Math.random() < 0.5 ? 1 : 2; // 1-2 frames, as on film
		this.light.position.copy( pos );
		this.lightT = 0.06;
		this.peak = 900 * scale;
		this.light.intensity = this.peak;

	}

	update( dt ) {

		if ( this.frames > 0 ) this.frames --;
		else this.group.visible = false;
		this.lightT -= dt;
		this.light.intensity = this.lightT > 0 ? this.peak * Math.max( 0, this.lightT / 0.06 ) ** 2 : 0;

	}

}

export class WeaponSystem {

	constructor( knight, meta, scene, world, RAPIER, weather, foley ) {

		this.knight = knight;
		this.meta = meta;
		this.scene = scene;
		this.world = world;
		this.RAPIER = RAPIER;
		this.weather = weather;
		this.foley = foley;
		const model = knight.model;
		const get = ( n ) => model.getObjectByName( n );
		const B = knight.bones;
		this.B = B;
		// --- the shotgun leaves the skeleton: its frame is ours to drive
		const sg = get( meta.weapons.shotgun.root );
		this.gun = sg;
		scene.add( sg );
		sg.position.set( 0, 0, 0 );
		sg.quaternion.identity();
		this.part = {};
		for ( const [ k, w ] of Object.entries( meta.weapons ) ) for ( const p of w.parts ) {

			const o = get( p.node ) || scene.getObjectByName( p.node );
			if ( o ) this.part[ `${ k }/${ p.part }` ] = { obj: o, rest: o.position.clone(), restQ: o.quaternion.clone(), moves: p.moves };

		}

		this.muzzle = new THREE.Vector3( ...meta.weapons.shotgun.muzzle );
		this.ejection = new THREE.Vector3( ...meta.weapons.shotgun.ejection );
		const tmpl = this.part[ 'shotgun/19_shell_template' ]?.obj;
		if ( tmpl ) tmpl.visible = false;
		this.shellTemplate = tmpl;
		this.shield = get( meta.weapons.shield.root );
		this.shieldPort = new THREE.Vector3( ...meta.weapons.shield.port );

		// --- hand frames at rest: finger direction and palm normal in each hand bone's space
		model.updateMatrixWorld( true );
		this.hand = {};
		for ( const s of [ 'l', 'r' ] ) {

			const hp = B[ `hand_${ s }` ].getWorldPosition( new THREE.Vector3() );
			const mid = B[ `middle_01_${ s }` ].getWorldPosition( new THREE.Vector3() );
			const ix = B[ `index_01_${ s }` ].getWorldPosition( new THREE.Vector3() );
			const pk = B[ `pinky_01_${ s }` ].getWorldPosition( new THREE.Vector3() );
			const f = mid.clone().sub( hp ).normalize();
			let palm = ix.clone().sub( pk ).cross( f ).normalize();
			if ( s === 'l' ) palm.negate();
			const inv = B[ `hand_${ s }` ].getWorldQuaternion( new THREE.Quaternion() ).invert();
			this.hand[ s ] = { f: f.applyQuaternion( inv ), palm: palm.applyQuaternion( inv ), len: mid.distanceTo( hp ) };

		}

		// --- state
		this.mode = 'carry';    // carry | aim | guard
		this.blend = { carry: 1, aim: 0, guard: 0 };
		this.aimDir = new THREE.Vector3( 0, 0, 1 );
		this.gunPos = new THREE.Vector3();
		this.gunQuat = new THREE.Quaternion();
		this.recoil = { z: new Spring( 7, 0.32 ), pitch: new Spring( 6, 0.3 ), yaw: new Spring( 5, 0.4 ), roll: new Spring( 6, 0.4 ) };
		this.shieldKick = new Spring( 5, 0.35 );
		this.pump = 0;          // 0 forward .. 1 fully back
		this.shells = 5;
		this.chambered = true;
		this.seq = null;        // the running action: { kind, t }
		this.shieldSeq = null;
		this.flash = new Flash( scene );
		this.portFlash = new Flash( scene );
		this.smoke = new Smoke( scene, weather );
		this.spent = [];
		this.stats = { shots: 0, shieldShots: 0, ejected: 0 };

	}

	// ---------------------------------------------------------------- input
	trigger() {

		if ( this.seq ) return false;
		if ( ! this.chambered ) {

			this.foley?.dryClick();
			this.seq = { kind: 'dry', t: 0 };
			return false;

		}

		this.seq = { kind: 'fire', t: 0, fired: false, ejected: false };
		return true;

	}

	fireShield() {

		if ( this.shieldSeq ) return false;
		this.shieldSeq = { t: 0, fired: false };
		this.guardHold = Math.max( this.guardHold || 0, 1.2 );
		return true;

	}

	reload() {

		if ( this.seq || this.shells >= 5 ) return;
		this.seq = { kind: 'reload', t: 0, n: 0 };

	}

	// ---------------------------------------------------------------- frames
	/** Where the gun wants to be for each hold, from the chest and the aim. */
	targetFrame( mode, out = { p: new THREE.Vector3(), q: new THREE.Quaternion() } ) {

		const k = this.knight, B = this.B;
		const yaw = k.yaw;
		const fwd = new THREE.Vector3( Math.sin( yaw ), 0, Math.cos( yaw ) );
		const left = new THREE.Vector3( Math.cos( yaw ), 0, - Math.sin( yaw ) );
		const chest = B.spine_03.getWorldPosition( new THREE.Vector3() );
		let dir, p;
		if ( mode === 'aim' ) {

			// stock in the shoulder pocket, sights in front of the right eye
			dir = this.aimDir.clone().normalize();
			const sh = B.upperarm_r.getWorldPosition( new THREE.Vector3() );
			const pocket = sh.addScaledVector( left, 0.09 ).addScaledVector( fwd, 0.02 ).add( new THREE.Vector3( 0, 0.03, 0 ) );
			p = pocket.addScaledVector( dir, 0.315 ).add( new THREE.Vector3( 0, 0.045, 0 ) );

		} else if ( mode === 'guard' ) {

			// one-handed at the hip behind the shield, muzzle forward and low
			dir = fwd.clone().add( new THREE.Vector3( 0, - 0.12, 0 ) ).addScaledVector( left, 0.06 ).normalize();
			p = chest.clone().addScaledVector( left, - 0.26 ).addScaledVector( fwd, 0.22 ).add( new THREE.Vector3( 0, - 0.36, 0 ) );

		} else {

			// low ready: muzzle forward and down, across the body
			dir = fwd.clone().add( new THREE.Vector3( 0, - 0.42, 0 ) ).addScaledVector( left, 0.22 ).normalize();
			p = chest.clone().addScaledVector( left, - 0.2 ).addScaledVector( fwd, 0.3 ).add( new THREE.Vector3( 0, - 0.24, 0 ) );

		}

		// gun frame: +Z along the barrel, +Y up (the gun stays upright)
		const z = dir;
		const x = new THREE.Vector3().crossVectors( UP, z ).normalize(); // gun's left... three: x = up x z
		const y = new THREE.Vector3().crossVectors( z, x );
		out.q.setFromRotationMatrix( new THREE.Matrix4().makeBasis( x, y, z ) );
		out.p.copy( p );
		return out;

	}

	update( dt, camera ) {

		const k = this.knight;
		// hold mode: guard while the shield is up, aim while aiming, carry otherwise
		this.guardHold = Math.max( 0, ( this.guardHold || 0 ) - dt );
		const mode = this.guard || this.guardHold > 0 ? 'guard' : this.aiming || ( this.seq?.kind === 'fire' && this.seq.t < 0.25 ) ? 'aim' : 'carry';
		this.mode = mode;
		const rate = mode === 'aim' ? 9 : 6;
		for ( const m of [ 'carry', 'aim', 'guard' ] ) this.blend[ m ] += ( ( m === mode ? 1 : 0 ) - this.blend[ m ] ) * Math.min( 1, dt * rate );
		const sum = this.blend.carry + this.blend.aim + this.blend.guard;
		// blend the three frames
		const fr = [ 'carry', 'aim', 'guard' ].map( ( m ) => [ this.blend[ m ] / sum, this.targetFrame( m ) ] );
		const p = new THREE.Vector3(), q = fr[ 0 ][ 1 ].q.clone();
		let acc = fr[ 0 ][ 0 ];
		for ( const [ w, f ] of fr ) p.addScaledVector( f.p, w );
		for ( let i = 1; i < fr.length; i ++ ) {

			acc += fr[ i ][ 0 ];
			if ( acc > 0 ) q.slerp( fr[ i ][ 1 ].q, fr[ i ][ 0 ] / acc );

		}

		this.sequences( dt );
		// recoil: spring offsets in the gun's own frame
		const rz = this.recoil.z.step( dt ), rp = this.recoil.pitch.step( dt ), ry = this.recoil.yaw.step( dt ), rr = this.recoil.roll.step( dt );
		const qr = new THREE.Quaternion().setFromEuler( new THREE.Euler( - rp, ry, rr, 'YXZ' ) );
		q.multiply( qr );
		p.add( new THREE.Vector3( 0, 0, - rz ).applyQuaternion( q ) );
		this.gunPos.copy( p );
		this.gunQuat.copy( q );
		this.gun.position.copy( p );
		this.gun.quaternion.copy( q );
		this.gun.updateMatrixWorld( true );
		this.animateParts();
		this.solveArms( dt );
		this.flash.update( dt );
		this.portFlash.update( dt );
		this.smoke.update( dt, camera );
		this.updateShells();

	}

	sequences( dt ) {

		const s = this.seq;
		if ( s ) {

			s.t += dt;
			if ( s.kind === 'fire' ) {

				if ( ! s.fired && s.t > ( this.blend.aim > 0.8 ? 0.0 : 0.12 ) ) {

					s.fired = true;
					s.firedAt = s.t;
					this.shoot();

				}

				if ( s.fired ) {

					const u = s.t - s.firedAt;
					// pump: back 0.28-0.4 s after the shot, forward by 0.55
					this.pump = u < 0.28 ? 0 : u < 0.4 ? ( u - 0.28 ) / 0.12 : u < 0.46 ? 1 : u < 0.56 ? 1 - ( u - 0.46 ) / 0.1 : 0;
					if ( u > 0.28 && ! s.backSound ) {

						s.backSound = true;
						this.foley?.pump( 'back' );

					}

					if ( u > 0.36 && ! s.ejected ) {

						s.ejected = true;
						this.eject();

					}

					if ( u > 0.5 && ! s.fwdSound ) {

						s.fwdSound = true;
						this.foley?.pump( 'forward' );
						if ( this.shells > 0 ) {

							this.shells --;
							this.chambered = true;

						}

					}

					if ( u > 0.62 ) this.seq = null;

				}

			} else if ( s.kind === 'dry' ) {

				if ( s.t > 0.25 ) this.seq = null;

			} else if ( s.kind === 'reload' ) {

				// one shell every 0.55 s: left hand to the loading port and back
				const per = 0.55;
				const i = Math.floor( s.t / per );
				if ( i > s.n ) {

					s.n = i;
					if ( this.shells < 5 ) {

						this.shells ++;
						this.foley?.shellIn();

					}

					if ( this.shells >= 5 ) {

						if ( ! this.chambered ) {

							this.chambered = true;
							this.shells --;
							this.foley?.pump( 'back' );

						}

						this.seq = null;

					}

				}

				if ( this.seq ) this.reachPort = Math.sin( ( s.t % per ) / per * Math.PI );
				else this.reachPort = 0;

			}

		}

		const sh = this.shieldSeq;
		if ( sh ) {

			sh.t += dt;
			this.guardHold = Math.max( this.guardHold, 0.3 );
			if ( ! sh.fired && sh.t > 0.22 && this.blend.guard > 0.85 ) {

				sh.fired = true;
				sh.firedAt = sh.t;
				this.shootShield();

			}

			if ( sh.fired && sh.t - sh.firedAt > 0.8 ) this.shieldSeq = null;
			if ( ! sh.fired && sh.t > 2 ) this.shieldSeq = null;

		}

	}

	animateParts() {

		const set = ( key, amount ) => {

			const p = this.part[ key ];
			if ( ! p || ! p.moves ) return;
			const m = p.moves;
			const ax = new THREE.Vector3( ...m.axis ).normalize();
			if ( m.type === 'slide' ) p.obj.position.copy( p.rest ).addScaledVector( ax, m.travel * amount );
			else p.obj.quaternion.copy( p.restQ ).multiply( new THREE.Quaternion().setFromAxisAngle( ax, m.angle * amount ) );

		};

		const s = this.seq;
		const trig = s?.kind === 'fire' && s.fired && s.t - s.firedAt < 0.15 ? 1 : s?.kind === 'dry' ? 1 : 0;
		set( 'shotgun/09_trigger', trig );
		// the exposed hammer: cocked by the bolt going back, falls on the shot
		this.hammer = this.pump > 0.5 ? 1 : s?.kind === 'fire' && s.fired ? 0 : this.chambered ? 1 : 0;
		set( 'shotgun/08_hammer', this.hammer );
		set( 'shotgun/05_forend', this.pump );
		set( 'shotgun/07_bolt', this.pump );
		const sh = this.shieldSeq;
		const t = sh ? sh.t : 0;
		const shutter = sh ? Math.min( 1, t / 0.12 ) * ( sh.fired ? Math.max( 0, 1 - Math.max( 0, t - sh.firedAt - 0.45 ) / 0.2 ) : 1 ) : 0;
		set( 'shield/06_port_shutter', shutter );
		set( 'shield/14_grip_trigger', sh && sh.t > 0.18 && ( ! sh.fired || t - sh.firedAt < 0.2 ) ? 1 : 0 );
		const breech = sh?.fired ? Math.max( 0, 1 - ( t - sh.firedAt ) / 0.25 ) : 0;
		set( 'shield/09_breech_block', breech );

	}

	// ---------------------------------------------------------------- shots
	shoot() {

		this.chambered = false;
		this.stats.shots ++;
		const mz = this.muzzle.clone().applyMatrix4( this.gun.matrixWorld );
		this.flash.fire( mz, this.gunQuat, 1 );
		const dir = new THREE.Vector3( 0, 0, 1 ).applyQuaternion( this.gunQuat );
		for ( let i = 0; i < 14; i ++ ) {

			const v = dir.clone().multiplyScalar( 1.5 + Math.random() * 5 ).add( new THREE.Vector3( Math.random() - 0.5, Math.random() - 0.3, Math.random() - 0.5 ).multiplyScalar( 0.8 ) );
			this.smoke.puff( mz.clone().addScaledVector( dir, 0.05 + Math.random() * 0.25 ), v, 0.06 + Math.random() * 0.06, 2.6 );

		}

		// 12-bore from a 3.6 kg gun: about 30 J of free recoil, into the shoulder and down the body
		const aimed = this.blend.aim;
		this.recoil.z.v += 1.9;
		this.recoil.pitch.v += 5.5 * ( 1.2 - 0.4 * aimed );
		this.recoil.yaw.v += ( Math.random() - 0.5 ) * 1.2;
		this.recoil.roll.v += ( Math.random() - 0.5 ) * 0.8;
		this.knight.impulse( - 1.1, - 0.25, - 0.35 );
		this.foley?.shotgun( mz );
		this.knight.log( 'shotgun fired' );

	}

	shootShield() {

		this.stats.shieldShots ++;
		const sh = this.shield;
		sh.updateMatrixWorld( true );
		const port = this.shieldPort.clone().applyMatrix4( sh.matrixWorld );
		const q = sh.getWorldQuaternion( new THREE.Quaternion() );
		const dir = new THREE.Vector3( 0, 0, 1 ).applyQuaternion( q );
		const up = new THREE.Vector3( 0, 1, 0 ).applyQuaternion( q );
		const across = new THREE.Vector3( 1, 0, 0 ).applyQuaternion( q );
		this.portFlash.fire( port.clone().addScaledVector( dir, 0.02 ), q, 0.7 );
		// smoke venting from the port slot: a jet forward, then wisps curling off its edges
		for ( let i = 0; i < 12; i ++ ) this.smoke.puff( port.clone().addScaledVector( dir, 0.04 + Math.random() * 0.2 ), dir.clone().multiplyScalar( 1 + Math.random() * 3.5 ).addScaledVector( across, ( Math.random() - 0.5 ) * 0.8 ), 0.05 + Math.random() * 0.04, 2.2 );
		for ( let i = 0; i < 8; i ++ ) {

			const e = across.clone().multiplyScalar( ( Math.random() - 0.5 ) * 0.08 ).addScaledVector( up, ( Math.random() > 0.5 ? 1 : - 1 ) * 0.04 );
			this.smoke.puff( port.clone().add( e ), up.clone().multiplyScalar( e.dot( up ) > 0 ? 0.6 : - 0.2 ).addScaledVector( dir, 0.3 ), 0.035, 2.8, 0.9 );

		}

		// the shield gun kicks straight back into the forearm
		this.shieldKick.v += 1.4;
		this.knight.impulse( - 0.7, 0.5, 0.9 );
		this.foley?.shieldGun( port );
		this.knight.log( 'shield gun fired' );

	}

	eject() {

		if ( ! this.shellTemplate ) return;
		this.stats.ejected ++;
		const R = this.RAPIER;
		const pos = this.ejection.clone().applyMatrix4( this.gun.matrixWorld );
		const q = this.gunQuat;
		const right = new THREE.Vector3( - 1, 0, 0 ).applyQuaternion( q ); // the ejection port is on his right
		const v = right.multiplyScalar( 2.2 + Math.random() * 0.8 ).add( new THREE.Vector3( 0, 1.6 + Math.random() * 0.6, 0 ) ).addScaledVector( new THREE.Vector3( 0, 0, - 1 ).applyQuaternion( q ), 0.6 );
		const mesh = this.shellTemplate.clone();
		mesh.visible = true;
		mesh.position.copy( pos );
		mesh.quaternion.copy( q );
		mesh.castShadow = true;
		this.scene.add( mesh );
		const body = this.world.createRigidBody( R.RigidBodyDesc.dynamic().setTranslation( pos.x, pos.y, pos.z ).setRotation( q ).setLinvel( v.x, v.y, v.z )
			.setAngvel( { x: ( Math.random() - 0.5 ) * 30, y: 18 + Math.random() * 20, z: ( Math.random() - 0.5 ) * 30 } ).setCcdEnabled( true ) );
		// a 70 mm 12-bore hull lying along the gun's z
		const col = R.ColliderDesc.cylinder( 0.035, 0.0105 ).setRotation( new THREE.Quaternion().setFromAxisAngle( new THREE.Vector3( 1, 0, 0 ), Math.PI / 2 ) )
			.setDensity( 400 ).setRestitution( 0.35 ).setFriction( 0.6 ).setCollisionGroups( 0x0004fffe );
		this.world.createCollider( col, body );
		this.spent.push( { mesh, body, lastV: v.length(), bounced: 0 } );
		if ( this.spent.length > 30 ) {

			const old = this.spent.shift();
			this.scene.remove( old.mesh );
			this.world.removeRigidBody( old.body );

		}

	}

	updateShells() {

		for ( const s of this.spent ) {

			const t = s.body.translation(), r = s.body.rotation();
			s.mesh.position.set( t.x, t.y, t.z );
			s.mesh.quaternion.set( r.x, r.y, r.z, r.w );
			const v = s.body.linvel();
			const sp = Math.hypot( v.x, v.y, v.z );
			if ( s.lastV - sp > 0.8 && s.bounced < 4 ) {

				s.bounced ++;
				this.foley?.shellBounce( Math.min( 1, ( s.lastV - sp ) / 4 ) );

			}

			s.lastV = sp;

		}

	}

	// ---------------------------------------------------------------- arms
	handQuat( s, fingersW, palmW ) {

		return basisQuat( this.hand[ s ].f, this.hand[ s ].palm, fingersW, palmW );

	}

	solveArms( dt ) {

		const B = this.B, k = this.knight;
		const g = this.gun.matrixWorld;
		const gq = this.gunQuat;
		const gx = new THREE.Vector3( 1, 0, 0 ).applyQuaternion( gq ); // gun's left side (three: +x)
		const gy = new THREE.Vector3( 0, 1, 0 ).applyQuaternion( gq );
		const gz = new THREE.Vector3( 0, 0, 1 ).applyQuaternion( gq );
		const yaw = k.yaw;
		const fwd = new THREE.Vector3( Math.sin( yaw ), 0, Math.cos( yaw ) );
		const left = new THREE.Vector3( Math.cos( yaw ), 0, - Math.sin( yaw ) );
		// ---- right hand on the wrist of the stock, palm against its right side, fingers round under it
		{

			const grip = new THREE.Vector3( 0, - 0.005, - 0.045 ).applyMatrix4( g );
			const palm = gx.clone().multiplyScalar( 1 ).addScaledVector( gy, 0.25 ).normalize(); // toward the gun (its +x is his left)
			const fingers = gy.clone().multiplyScalar( - 0.85 ).addScaledVector( gz, 0.45 ).addScaledVector( gx, 0.25 ).normalize();
			const q = this.handQuat( 'r', fingers, palm );
			const wrist = grip.clone().addScaledVector( palm, - 0.04 ).addScaledVector( fingers, - this.hand.r.len * 0.75 );
			const pole = new THREE.Vector3( 0, - 1, 0 ).addScaledVector( left, - 0.6 ).addScaledVector( fwd, - 0.3 ).normalize();
			twoBoneIK( B.upperarm_r, B.lowerarm_r, B.hand_r, wrist, pole, q );

		}

		// ---- left hand: on the forend, or holding the shield up across the chest
		const guard = this.blend.guard;
		const kick = this.shieldKick.step( dt );
		{

			const pump = new THREE.Vector3( 0, 0.001, 0.33 - 0.095 * this.pump ).applyMatrix4( g );
			const port = new THREE.Vector3( 0, - 0.035, 0.07 ).applyMatrix4( g );
			const reach = this.reachPort || 0;
			const hold = pump.clone().lerp( port, reach );
			const palmG = gy.clone().multiplyScalar( 0.75 ).addScaledVector( gx, - 0.65 ).normalize(); // under and from his left
			const fingersG = gx.clone().multiplyScalar( - 0.55 ).addScaledVector( gz, 0.55 ).addScaledVector( gy, 0.35 ).normalize();
			let wrist = hold.clone().addScaledVector( palmG, - 0.035 ).addScaledVector( fingersG, - this.hand.l.len * 0.7 );
			let q = this.handQuat( 'l', fingersG, palmG );
			let pole = new THREE.Vector3( 0, - 1, 0 ).addScaledVector( left, 0.4 ).normalize();
			if ( guard > 0.01 ) {

				// guard: forearm across the chest pointing to his right, shield face forward
				const chest = B.spine_03.getWorldPosition( new THREE.Vector3() );
				const gw = chest.clone().addScaledVector( fwd, 0.42 - 0.07 * kick ).addScaledVector( left, - 0.12 ).add( new THREE.Vector3( 0, - 0.1, 0 ) );
				const gqHand = this.handQuat( 'l', left.clone().negate().addScaledVector( fwd, 0.2 ).normalize(), fwd );
				wrist = wrist.lerp( gw, guard );
				q = q.slerp( gqHand, guard );
				pole = pole.lerp( new THREE.Vector3( 0, - 0.3, 0 ).addScaledVector( left, 1 ), guard ).normalize();

			}

			twoBoneIK( B.upperarm_l, B.lowerarm_l, B.hand_l, wrist, pole, q );
			// forearm roll: turn the shield's face to his left side (carrying) or to the front (guard)
			if ( this.shield ) {

				const want = left.clone().multiplyScalar( 1 - guard ).addScaledVector( fwd, guard + 0.3 ).normalize();
				const el = B.lowerarm_l.getWorldPosition( new THREE.Vector3() );
				const wr = B.hand_l.getWorldPosition( new THREE.Vector3() );
				const axis = wr.clone().sub( el ).normalize();
				const face = new THREE.Vector3( 0, 0, 1 ).applyQuaternion( this.shield.getWorldQuaternion( new THREE.Quaternion() ) );
				const a = face.clone().sub( axis.clone().multiplyScalar( face.dot( axis ) ) ).normalize();
				const b = want.clone().sub( axis.clone().multiplyScalar( want.dot( axis ) ) ).normalize();
				let ang = Math.atan2( axis.dot( a.clone().cross( b ) ), a.dot( b ) );
				ang = THREE.MathUtils.clamp( ang, - 1.4, 1.4 ); // the forearm only pronates so far
				const hq = B.hand_l.getWorldQuaternion( new THREE.Quaternion() );
				const lq = B.lowerarm_l.getWorldQuaternion( new THREE.Quaternion() );
				setWorldQuat( B.lowerarm_l, new THREE.Quaternion().setFromAxisAngle( axis, ang ).multiply( lq ) );
				setWorldQuat( B.hand_l, hq );
				this.shieldRoll = ang;

			}

		}

	}

	report() {

		return { mode: this.mode, shells: this.shells, chambered: this.chambered, pump: +this.pump.toFixed( 2 ), ...this.stats };

	}

}
