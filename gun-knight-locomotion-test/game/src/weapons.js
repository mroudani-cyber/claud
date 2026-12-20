// WeaponSystem: the trench shotgun in his right hand, the shield on his left arm.
//
// The shotgun is not glued to a hand. It has its own frame carried by the
// chest:
//   - carried in the right hand, muzzle low;
//   - shouldered when aiming, the barrel over the raised shield;
//   - at the hip beside the shield in guard;
//   - slung on his back when the right hand is needed.
// It has a 6-DOF recoil spring, and the right arm reaches for it with two-bone
// IK.
//
// The shield is strapped to the left forearm at the elbow (the enarme), and
// the left fist is closed on its grip, wrist straight. It hangs at his side,
// and comes up across the chest when he aims or guards.
//
// Firing the shotgun:
//   - trigger pull, hammer fall;
//   - a 1-2 frame muzzle flash with a 4000 K light;
//   - smoke that drifts with the wind;
//   - recoil into gun, arm and body;
//   - then pump back: a spinning brass and red shell flies out of the ejection
//     port onto the ground (Rapier rigid body);
//   - pump forward.
import * as THREE from 'three/webgpu';
import { GunAnimator, IDLES } from './gunanim.js';
import { float, vec2, vec3, uv, smoothstep, length, mix, uniform, mx_noise_float, clamp } from 'three/tsl';
import { twoBoneIK, setWorldQuat, rotateWorld, basisQuat, Spring } from './ik.js';

const ONE = new THREE.Vector3( 1, 1, 1 );
const UP = new THREE.Vector3( 0, 1, 0 );
const K4000 = new THREE.Color( 1.0, 0.81, 0.65 ); // black body at about 4000 K

/** A soft puff of powder smoke, painted once: blurred blobs in a loose cluster, paler on top. */
function puffTexture( seed ) {

	let x = seed;
	const rnd = () => ( x = ( x * 16807 ) % 2147483647 ) / 2147483647;
	const S = 128, c = document.createElement( 'canvas' );
	c.width = c.height = S;
	const g = c.getContext( '2d' );
	g.filter = 'blur(6px)';
	for ( let i = 0; i < 26; i ++ ) {

		const r = S * ( 0.07 + 0.12 * rnd() );
		const a = rnd() * Math.PI * 2, d = S * 0.24 * Math.sqrt( rnd() );
		const px = S / 2 + Math.cos( a ) * d, py = S / 2 + Math.sin( a ) * d;
		const lum = Math.round( 150 + 70 * ( 1 - py / S ) + 20 * rnd() );
		const grd = g.createRadialGradient( px, py, 0, px, py, r );
		grd.addColorStop( 0, `rgba(${ lum },${ lum - 3 },${ lum - 8 },0.6)` );
		grd.addColorStop( 1, `rgba(${ lum },${ lum - 3 },${ lum - 8 },0)` );
		g.fillStyle = grd;
		g.beginPath();
		g.arc( px, py, r, 0, Math.PI * 2 );
		g.fill();

	}

	const t = new THREE.CanvasTexture( c );
	t.colorSpace = THREE.SRGBColorSpace;
	return t;

}

class Smoke {

	constructor( scene, weather, count = 140 ) {

		this.weather = weather;
		const geo = new THREE.PlaneGeometry( 1, 1 );
		// powder smoke: four soft, wispy puffs painted once into textures (overlapping blurred
		// blobs, paler on top), each puff drawn with one of them at its own turn and opacity
		const maps = [ 0, 1, 2, 3 ].map( ( v ) => puffTexture( 11 + v * 7 ) );
		this.pool = [];
		for ( let i = 0; i < count; i ++ ) {

			const mat = new THREE.MeshBasicMaterial( { map: maps[ i % 4 ], transparent: true, depthWrite: false, opacity: 0, fog: true } );
			const m = new THREE.Mesh( geo, mat );
			m.visible = false;
			m.renderOrder = 5;
			m.userData = { life: 0, max: 1, v: new THREE.Vector3(), alpha: 0, size: 0.1, grow: 1, spin: 0, wisp: false };
			m.layers.set( 1 ); // effects layer: kept out of the AO pre-pass (see main.js)
			scene.add( m );
			this.pool.push( m );

		}

		// the barrel goes on smoking after the shot: a thin wisp that curls off the muzzle
		this.wisp = 0;
		this.wispT = 0;

		this.next = 0;

	}

	puff( pos, vel, size = 0.12, life = 2.4, grow = 0.6, wisp = false ) {

		const m = this.pool[ this.next ];
		this.next = ( this.next + 1 ) % this.pool.length;
		m.position.copy( pos );
		Object.assign( m.userData, { life: 0, max: life * ( 0.7 + Math.random() * 0.6 ), alpha: 0.5, size, grow, spin: Math.random() * 6.28, wisp } );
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
			// the blast throws it a metre or two and the air stops it hard; then it hangs and drifts
			u.v.lerp( w, Math.min( 1, dt * ( u.life < 0.35 && ! u.wisp ? 7 : 2.2 ) ) );
			u.v.y += 0.25 * dt;
			m.position.addScaledVector( u.v, dt );
			const t = u.life / u.max;
			const s = u.size * ( 1 + u.grow * u.life * 4 );
			m.scale.setScalar( s );
			u.alpha = ( u.wisp ? 0.45 : 0.85 ) * ( 1 - t ) ** 1.3 * Math.min( 1, u.life * 12 );
			m.quaternion.copy( camera.quaternion );
			m.rotateZ( u.spin + u.life * 0.4 );
			m.material.opacity = u.alpha;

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
		const core = float( 1 ).sub( smoothstep( float( 0 ), float( 0.35 ), r ) );
		const petals = float( 1 ).sub( smoothstep( star.mul( 0.4 ), star, r ) );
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
		this.light = new THREE.PointLight( K4000, 0, 6, 2 );
		this.light.castShadow = false;
		this.group.traverse( ( o ) => o.layers.set( 1 ) );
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
		this.peak = 110 * scale; // a 4000 K burst lighting the ground round him, not blowing it out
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
		// rest-pose local rotations (the wrist is straight on the shield grip)
		this.restQ = {};
		for ( const [ b, , q ] of knight.rest ) this.restQ[ b.name ] = q;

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
		this.sling = 0;         // 0 in the right hand .. 1 slung on his back (right hand free)
		this.slingWant = 0;
		this.pump = 0;          // 0 forward .. 1 fully back
		this.shells = 5;
		this.chambered = true;
		this.seq = null;        // the running action: { kind, t }
		this.flash = new Flash( scene );
		this.smoke = new Smoke( scene, weather );
		this.spent = [];
		this.stats = { shots: 0, ejected: 0 };
		this.anim = new GunAnimator( this, knight );

	}

	// ---------------------------------------------------------------- input
	trigger() {

		if ( this.seq || this.sling > 0.05 ) return false;
		if ( ! this.chambered ) {

			this.foley?.dryClick();
			this.seq = { kind: 'dry', t: 0 };
			return false;

		}

		this.seq = { kind: 'fire', t: 0, fired: false, ejected: false, style: this.anim.pick(), shot: 1 };
		return true;

	}

	reload() {

		if ( this.seq || this.sling > 0.05 ) return;
		if ( this.shells >= 5 ) {

			// the tube is full: he checks the chamber instead, so the key always answers
			const i = IDLES.findIndex( ( d ) => d.name === 'Chamber check' );
			if ( i >= 0 ) this.anim.startIdle( i );
			this.knight.log?.( `tube full (${ this.chambered ? '1+' : '0+' }5): chamber check` );
			return;

		}

		this.seq = { kind: 'reload', t: 0, n: 0 };
		this.knight.log?.( `reload: ${ 5 - this.shells } shell${ 5 - this.shells > 1 ? 's' : '' }` );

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

			// one-handed at the hip beside the raised shield, muzzle forward and low
			dir = fwd.clone().add( new THREE.Vector3( 0, - 0.12, 0 ) ).addScaledVector( left, 0.04 ).normalize();
			p = chest.clone().addScaledVector( left, - 0.3 ).addScaledVector( fwd, 0.18 ).add( new THREE.Vector3( 0, - 0.34, 0 ) );

		} else if ( mode === 'slung' ) {

			// on its sling behind the right shoulder, muzzle down
			dir = new THREE.Vector3( 0, - 1, 0 ).addScaledVector( fwd, - 0.12 ).addScaledVector( left, - 0.1 ).normalize();
			p = chest.clone().addScaledVector( left, - 0.2 ).addScaledVector( fwd, - 0.19 ).add( new THREE.Vector3( 0, - 0.12, 0 ) );

		} else {

			// carried in the right hand: the stock along the forearm, muzzle forward and down
			dir = fwd.clone().add( new THREE.Vector3( 0, - 0.55, 0 ) ).addScaledVector( left, 0.08 ).normalize();
			p = chest.clone().addScaledVector( left, - 0.27 ).addScaledVector( fwd, 0.2 ).add( new THREE.Vector3( 0, - 0.33, 0 ) );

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
		this.anim.update( dt );
		const held = this.anim.holdMode();
		const mode = held || ( this.guard || this.guardHold > 0 ? 'guard' : this.aiming ? 'aim' : 'carry' );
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

		// the style of the shot, the standing idle
		this.anim.apply( p, q );
		// the sling: the gun swings round onto his back and back into the hand
		this.sling += Math.sign( this.slingWant - this.sling ) * Math.min( Math.abs( this.slingWant - this.sling ), dt / 0.55 );
		const sl = this.sling * this.sling * ( 3 - 2 * this.sling );
		if ( sl > 0 ) {

			const f = this.targetFrame( 'slung' );
			// an arc, not a straight line: out to the side first
			const side = new THREE.Vector3( - Math.cos( k.yaw ), 0, Math.sin( k.yaw ) ).multiplyScalar( 0.18 * Math.sin( sl * Math.PI ) );
			p.lerp( f.p, sl ).add( side );
			q.slerp( f.q, sl );

		}

		this.sequences( dt );
		if ( ! this.seq ) this.pump = this.anim.pumpExtra;
		// recoil: spring offsets in the gun's own frame
		const rz = this.recoil.z.step( dt ), rp = this.recoil.pitch.step( dt ), ry = this.recoil.yaw.step( dt ), rr = this.recoil.roll.step( dt );
		const qr = new THREE.Quaternion().setFromEuler( new THREE.Euler( - rp, ry, rr, 'YXZ' ) );
		q.multiply( qr );
		p.add( new THREE.Vector3( 0, 0, - rz ).applyQuaternion( q ) );
		// the gun lies on him, never in him: the stock butt beds on the breastplate, the barrel
		// rides clear of the helm, the shield arm and the legs (the hand holding it excepted)
		if ( this.body ) this.clearBody( p, q );
		this.gunPos.copy( p );
		this.gunQuat.copy( q );
		this.gun.position.copy( p );
		this.gun.quaternion.copy( q );
		this.gun.updateMatrixWorld( true );
		this.animateParts();
		this.solveArms( dt );
		this.flash.update( dt );
		this.smoke.update( dt, camera );
		// after a shot the hot barrel keeps smoking: a thin wisp that thins out over two seconds
		if ( this.wispT > 0 ) {

			this.wispT -= dt;
			this.wispAcc = ( this.wispAcc || 0 ) + dt * 16 * Math.max( 0, this.wispT / 2 );
			const mz = this.muzzle.clone().applyMatrix4( this.gun.matrixWorld );
			while ( this.wispAcc > 1 ) {

				this.wispAcc -= 1;
				this.smoke.puff( mz, new THREE.Vector3( ( Math.random() - 0.5 ) * 0.06, 0.12 + Math.random() * 0.1, ( Math.random() - 0.5 ) * 0.06 ), 0.025 + Math.random() * 0.015, 1.8, 0.35, true );

			}

		}
		this.updateShells();

	}

	sequences( dt ) {

		const s = this.seq;
		if ( s ) {

			s.t += dt;
			if ( s.kind === 'fire' ) {

				const st = s.style || {};
				if ( ! s.fired && ( this.blend[ st.hold || 'aim' ] > ( st.raise || 0.85 ) || s.t > 0.4 ) ) {

					s.fired = true;
					s.firedAt = s.t;
					this.shoot();

				}

				if ( s.fired ) {

					const u = ( s.t - s.firedAt ) * ( st.pumpRate || 1 );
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

					if ( u > 0.62 ) {

						// a double tap: the next shot follows straight on
						this.seq = st.shots > ( s.shot || 1 ) && this.chambered ? { kind: 'fire', t: 0.3, fired: false, ejected: false, style: st, shot: ( s.shot || 1 ) + 1 } : null;

					}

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

	}

	// ---------------------------------------------------------------- shots
	shoot() {

		this.chambered = false;
		this.stats.shots ++;
		const mz = this.muzzle.clone().applyMatrix4( this.gun.matrixWorld );
		this.flash.fire( mz, this.gunQuat, 1 );
		this.wispT = 2;
		this.wispAcc = 0;
		const dir = new THREE.Vector3( 0, 0, 1 ).applyQuaternion( this.gunQuat );
		for ( let i = 0; i < 14; i ++ ) {

			const v = dir.clone().multiplyScalar( 1.5 + Math.random() * 5 ).add( new THREE.Vector3( Math.random() - 0.5, Math.random() - 0.3, Math.random() - 0.5 ).multiplyScalar( 0.8 ) );
			this.smoke.puff( mz.clone().addScaledVector( dir, 0.05 + Math.random() * 0.25 ), v, 0.16 + Math.random() * 0.12, 3.2 );

		}

		// 12-bore from a 3.6 kg gun: about 30 J of free recoil, into the shoulder and down the body
		const aimed = this.blend.aim;
		const st = this.seq?.style || {};
		const kick = st.kick || 1;
		this.recoil.z.v += 1.9 * kick;
		this.recoil.pitch.v += 5.5 * ( 1.2 - 0.4 * aimed ) * kick;
		this.recoil.yaw.v += ( Math.random() - 0.5 ) * 1.2 * ( st.yawKick || 1 ) * kick;
		this.recoil.roll.v += ( Math.random() - 0.5 ) * 0.8 * kick;
		this.knight.impulse( - 1.1 * kick, - 0.25 * kick, - 0.35 * kick );
		this.anim.onShot( st );
		this.foley?.shotgun( mz );
		this.knight.log( 'shotgun fired' );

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

	clearBody( p, q ) {

		if ( ! this.gunSamples ) {

			// the gun's centre line, butt to muzzle, from its own geometry
			this.gun.updateMatrixWorld( true );
			const inv = this.gun.matrixWorld.clone().invert();
			const mn = new THREE.Vector3( 1e9, 1e9, 1e9 ), mx = mn.clone().negate();
			const v = new THREE.Vector3();
			this.gun.traverse( ( o ) => {

				if ( ! o.isMesh || ! o.visible ) return;
				const a = o.geometry.attributes.position;
				for ( let i = 0; i < a.count; i += 5 ) {

					v.fromBufferAttribute( a, i ).applyMatrix4( o.matrixWorld ).applyMatrix4( inv );
					mn.min( v );
					mx.max( v );

				}

			} );
			this.gunSamples = [];
			for ( let t = 0; t <= 1.0001; t += 1 / 16 ) this.gunSamples.push( new THREE.Vector3( ( mn.x + mx.x ) / 2, ( mn.y + mx.y ) / 2, mn.z + ( mx.z - mn.z ) * t ) );

		}

		this.body.update();
		const skip = ( c ) => c.name.startsWith( 'lowerarm_r' ) || c.name.startsWith( 'upperarm_r' );
		const m = new THREE.Matrix4();
		const bore = new THREE.Vector3( 0, 0, 1 ).applyQuaternion( q );
		const total = new THREE.Vector3();
		for ( let it = 0; it < 3; it ++ ) {

			m.compose( p, q, ONE );
			let best = null, bl = 0;
			for ( const s of this.gunSamples ) {

				const w = s.clone().applyMatrix4( m );
				const c = w.clone();
				this.body.collide( c, 0.018, false, skip );
				const d = c.sub( w );
				if ( d.lengthSq() > bl ) {

					bl = d.lengthSq();
					best = d;

				}

			}

			if ( ! best || bl < 1e-8 ) break;
			// in the shoulder the stock slides out along its bore (the aim line holds); elsewhere it
			// just moves out of the way
			const along = this.blend.aim;
			const db = bore.clone().multiplyScalar( best.lengthSq() / Math.max( 1e-4, best.dot( bore ) ) );
			const push = best.dot( bore ) > 0.2 * best.length() ? best.clone().lerp( db.clampLength( 0, 0.12 ), along ) : best;
			p.add( push );
			total.add( push );

		}

		this.bodyPush = total.length();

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
		// (released while the gun swings onto the sling: the helm takes the hand then)
		const hold = 1 - THREE.MathUtils.smoothstep( this.sling, 0.55, 0.9 );
		if ( hold > 0 ) {

			// a real firing grip: the palm on the right side of the stock's wrist, thumb over the top,
			// fingers round under it, and the wrist straight: the hand carries on the line of the
			// forearm. Solve twice: once with a guessed forearm, then with the forearm the arm took.
			const grip = new THREE.Vector3( 0, - 0.012, - 0.05 ).applyMatrix4( g );
			const sh = B.upperarm_r.getWorldPosition( new THREE.Vector3() );
			const pole = new THREE.Vector3( 0, - 1, 0 ).addScaledVector( left, - 0.7 ).addScaledVector( fwd, - 0.15 ).normalize();
			const elbow0 = sh.clone().addScaledVector( pole, 0.26 );
			let f = grip.clone().sub( elbow0 ).normalize();
			for ( let pass = 0; pass < 3; pass ++ ) {

				// the palm faces the gun, square to the hand's line; the hand's line leans a little
				// along the barrel (the index finger reaches forward for the trigger)
				const fh = f.clone().addScaledVector( gz, 0.2 ).normalize();
				const palm = gx.clone().addScaledVector( fh, - gx.dot( fh ) ).normalize();
				const q = this.handQuat( 'r', fh, palm );
				const wrist = grip.clone().addScaledVector( palm, - 0.032 ).addScaledVector( fh, - this.hand.r.len * 0.62 );
				twoBoneIK( B.upperarm_r, B.lowerarm_r, B.hand_r, wrist, pole, q, hold );
				const e = B.lowerarm_r.getWorldPosition( new THREE.Vector3() );
				const h = B.hand_r.getWorldPosition( new THREE.Vector3() );
				f = h.sub( e ).normalize();

			}

			this.curl( 'r', 0.95 * hold );

		}

		// ---- left hand: the fist on the shield's grip, always (the elbow strap holds it on the arm)
		const guard = this.blend.guard;
		const raise = Math.max( guard, this.blend.aim );
		const kick = this.shieldKick.step( dt );
		const chest = B.spine_03.getWorldPosition( new THREE.Vector3() );
		// at his side: the forearm forward at the waist, the shield hanging along the left flank
		const side = chest.clone().addScaledVector( left, 0.25 ).addScaledVector( fwd, 0.27 ).add( new THREE.Vector3( 0, - 0.36, 0 ) );
		// raised: the forearm across the chest pointing to his right, the shield's top edge
		// under the line of the barrel when he aims over it
		const up = chest.clone().addScaledVector( fwd, 0.44 - 0.07 * kick ).addScaledVector( left, - 0.1 ).add( new THREE.Vector3( 0, - 0.12, 0 ) );
		let wrist = side.lerp( up, raise );
		let pole = new THREE.Vector3( 0, - 1, 0 ).addScaledVector( left, 0.5 ).addScaledVector( fwd, - 0.3 ).normalize()
			.lerp( new THREE.Vector3( 0, - 0.3, 0 ).addScaledVector( left, 1 ), raise ).normalize();
		// loading: the hand leaves the grip for the gun's loading port and comes back
		const reach = this.reachPort || 0;
		if ( reach > 0 ) wrist.lerp( new THREE.Vector3( 0, - 0.035, 0.07 ).applyMatrix4( g ).addScaledVector( fwd, - 0.08 ), reach );
		twoBoneIK( B.upperarm_l, B.lowerarm_l, B.hand_l, wrist, pole );
		// the wrist is straight in the grip: the hand keeps its rest pose on the forearm
		B.hand_l.quaternion.copy( this.restQ.hand_l );
		B.hand_l.updateMatrixWorld( true );
		// forearm roll: the shield's face to his left side (at his side) or to the front (raised)
		if ( this.shield ) {

			const want = left.clone().multiplyScalar( 1 - raise ).addScaledVector( fwd, raise + 0.35 ).normalize();
			const sh = B.upperarm_l.getWorldPosition( new THREE.Vector3() );
			const rollTo = () => {

				const el = B.lowerarm_l.getWorldPosition( new THREE.Vector3() );
				const wr = B.hand_l.getWorldPosition( new THREE.Vector3() );
				const axis = wr.clone().sub( el ).normalize();
				const face = new THREE.Vector3( 0, 0, 1 ).applyQuaternion( this.shield.getWorldQuaternion( new THREE.Quaternion() ) );
				const a = face.clone().sub( axis.clone().multiplyScalar( face.dot( axis ) ) ).normalize();
				const b = want.clone().sub( axis.clone().multiplyScalar( want.dot( axis ) ) ).normalize();
				return { axis, wr, ang: Math.atan2( axis.dot( a.clone().cross( b ) ), a.dot( b ) ) };

			};

			// a real arm turns a shield with the forearm (pronation, ~80 degrees) and the rest with the
			// shoulder: the elbow swings round the shoulder-wrist line, the hand stays where it is
			let r = rollTo();
			this.shieldRollWant = r.ang;
			const pro = THREE.MathUtils.clamp( r.ang, - 1.4, 1.4 );
			const rest = THREE.MathUtils.clamp( r.ang - pro, - 1.3, 1.3 );
			if ( Math.abs( rest ) > 0.01 ) {

				const line = r.wr.clone().sub( sh ).normalize();
				const uq = B.upperarm_l.getWorldQuaternion( new THREE.Quaternion() );
				setWorldQuat( B.upperarm_l, new THREE.Quaternion().setFromAxisAngle( line, rest ).multiply( uq ) );
				B.upperarm_l.updateMatrixWorld( true );
				r = rollTo();

			}

			const ang = THREE.MathUtils.clamp( r.ang, - 1.4, 1.4 );
			const lq = B.lowerarm_l.getWorldQuaternion( new THREE.Quaternion() );
			setWorldQuat( B.lowerarm_l, new THREE.Quaternion().setFromAxisAngle( r.axis, ang ).multiply( lq ) );
			B.hand_l.quaternion.copy( this.restQ.hand_l );
			B.hand_l.updateMatrixWorld( true );
			this.shieldRoll = ang + rest;

		}

		this.curl( 'l', 1 - 0.6 * reach );

	}

	/** Close the fingers toward the palm (0 open .. 1 a fist round a grip). */
	curl( s, amount ) {

		if ( amount <= 0.001 ) return;
		const B = this.B;
		const hq = B[ `hand_${ s }` ].getWorldQuaternion( new THREE.Quaternion() );
		const f = this.hand[ s ].f.clone().applyQuaternion( hq );
		const palm = this.hand[ s ].palm.clone().applyQuaternion( hq );
		const axis = f.clone().cross( palm ).normalize();
		const per = [ 1.05, 1.25, 0.85 ];
		for ( const fn of [ 'index', 'middle', 'ring', 'pinky' ] ) {

			for ( let i = 1; i <= 3; i ++ ) {

				const b = B[ `${ fn }_0${ i }_${ s }` ];
				if ( ! b ) continue;
				b.quaternion.copy( this.restQ[ b.name ] );
				b.updateMatrixWorld( true );
				rotateWorld( b, axis, per[ i - 1 ] * amount );

			}

		}

		// the thumb closes across the fingers
		for ( let i = 1; i <= 3; i ++ ) {

			const b = B[ `thumb_0${ i }_${ s }` ];
			if ( ! b ) continue;
			b.quaternion.copy( this.restQ[ b.name ] );
			b.updateMatrixWorld( true );
			rotateWorld( b, f, ( s === 'l' ? - 1 : 1 ) * 0.35 * amount );
			rotateWorld( b, axis, 0.4 * amount );

		}

	}

	report() {

		return { mode: this.mode, shells: this.shells, chambered: this.chambered, pump: +this.pump.toFixed( 2 ), sling: +this.sling.toFixed( 2 ), ...this.stats };

	}

}
