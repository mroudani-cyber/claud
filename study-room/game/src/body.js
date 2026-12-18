// Body dynamics: what a living body does on top of the motion capture.
//
// - Flesh and cloth as damped spring bones: breasts, glutes, and six skirt
//   panels that swing with the stride and are pushed out by the thighs.
// - Posture: lean into turns and against acceleration, breathe at 0.25 Hz.
// - Contact: a knock to the body twists the torso away from it; an elbow or
//   hand that meets furniture is pushed back, harder the faster it came.
// - Face: blinks (12–18 a minute), eye saccades and gaze, an expression for
//   each motion-captured move, a wince when hurt, the mouth moving in talk.
import * as THREE from 'three/webgpu';

const UP = new THREE.Vector3( 0, 1, 0 );
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion();

// spring bones: length (m), natural frequency (Hz), damping ratio, how far they may swing, gravity share
const SPRINGS = {
	breast: { len: 0.17, hz: 2.4, zeta: 0.22, max: 0.2, grav: 0.25 },
	glute: { len: 0.09, hz: 2.8, zeta: 0.3, max: 0.16, grav: 0.2 },
	skirt: { len: 0.31, hz: 1.5, zeta: 0.32, max: 0.95, grav: 1.0 },
};

// faces for the motion-captured moves (expression unit: weight)
const FACES = {
	laugh: { 'mouth-corner-puller': 0.95, 'eye-left-slit': 0.55, 'eye-right-slit': 0.55, 'mouth-open': 0.4, 'eyebrows-left-up': 0.25, 'eyebrows-right-up': 0.25 },
	wave: { 'mouth-corner-puller': 0.6, 'eyebrows-left-up': 0.35, 'eyebrows-right-up': 0.35 },
	talk: { 'mouth-corner-puller': 0.25, 'eyebrows-left-inner-up': 0.2, 'eyebrows-right-inner-up': 0.2 },
	shrug: { 'eyebrows-left-up': 0.75, 'eyebrows-right-up': 0.75, 'mouth-depression': 0.4, 'mouth-pursing': 0.2 },
	think: { 'eyebrows-left-down': 0.35, 'eyebrows-right-inner-up': 0.3, 'mouth-pursing': 0.35, 'eye-left-slit': 0.2 },
	yawn: { 'mouth-open': 1.0, 'eye-left-closure': 0.7, 'eye-right-closure': 0.7, 'eyebrows-left-up': 0.45, 'eyebrows-right-up': 0.45 },
	stretch: { 'eye-left-closure': 0.45, 'eye-right-closure': 0.45, 'mouth-open': 0.25, 'mouth-corner-puller': 0.2 },
	dance: { 'mouth-corner-puller': 0.7, 'eye-left-slit': 0.2, 'eye-right-slit': 0.2 },
	salsa: { 'mouth-corner-puller': 0.75, 'eyebrows-left-up': 0.2, 'eyebrows-right-up': 0.2 },
	jump: { 'eyebrows-left-up': 0.5, 'eyebrows-right-up': 0.5, 'mouth-open': 0.3 },
	jumping_jacks: { 'mouth-open': 0.3, 'eyebrows-left-inner-up': 0.3, 'eyebrows-right-inner-up': 0.3 },
	backflip: { 'eyebrows-left-up': 0.6, 'eyebrows-right-up': 0.6, 'mouth-compression': 0.5 },
	cartwheel: { 'mouth-corner-puller': 0.5, 'eyebrows-left-up': 0.4, 'eyebrows-right-up': 0.4 },
	boxing: { 'eyebrows-left-down': 0.8, 'eyebrows-right-down': 0.8, 'mouth-compression': 0.6, 'nose-left-elevation': 0.3, 'nose-right-elevation': 0.3 },
	kick: { 'eyebrows-left-down': 0.7, 'eyebrows-right-down': 0.7, 'mouth-compression': 0.6 },
	drink: { 'mouth-pursing': 0.5, 'eye-left-slit': 0.3, 'eye-right-slit': 0.3 },
	phone: { 'mouth-corner-puller': 0.3, 'eyebrows-left-up': 0.2 },
	sneak: { 'eyebrows-left-inner-up': 0.4, 'eyebrows-right-inner-up': 0.4, 'mouth-compression': 0.3 },
	limp: { 'eyebrows-left-inner-up': 0.6, 'eyebrows-right-inner-up': 0.6, 'eye-left-slit': 0.35, 'eye-right-slit': 0.35, 'mouth-depression': 0.3 },
	look_around: { 'eyebrows-left-up': 0.3, 'eyebrows-right-up': 0.3 },
	tai_chi: { 'eye-left-slit': 0.4, 'eye-right-slit': 0.4 },
	yoga: { 'eye-left-closure': 0.85, 'eye-right-closure': 0.85 },
	run: { 'mouth-open': 0.22, 'eyebrows-left-inner-up': 0.25, 'eyebrows-right-inner-up': 0.25 },
	wince: { 'eye-left-closure': 0.75, 'eye-right-closure': 0.75, 'eyebrows-left-down': 0.65, 'eyebrows-right-down': 0.65, 'mouth-compression': 0.55, 'nose-left-elevation': 0.45, 'nose-right-elevation': 0.45 },
	idle: { 'mouth-corner-puller': 0.12 },
};
const TALKY = new Set( [ 'talk', 'laugh', 'phone' ] );

export class BodyDynamics {

	constructor( ch, meta ) {

		this.ch = ch;
		this.b = ch.bones;
		this.time = 0;
		this.fp = false;
		const sec = meta.secondary || {};
		this.springs = [];
		for ( const kind of [ 'breast', 'glute', 'skirt' ] ) {

			for ( const name of sec[ kind ] || [] ) {

				const bone = this.b[ name ];
				if ( bone ) this.springs.push( { kind, bone, cfg: SPRINGS[ kind ], p: new THREE.Vector3(), v: new THREE.Vector3(), init: false } );

			}

		}

		this.eyes = ( sec.eyes || [] ).map( ( n ) => this.b[ n ] ).filter( Boolean );
		// legs the skirt rests on
		this.legs = [ [ 'thigh_l', 'calf_l' ], [ 'thigh_r', 'calf_r' ] ].map( ( [ a, b ] ) => [ this.b[ a ], this.b[ b ] ] ).filter( ( x ) => x[ 0 ] && x[ 1 ] );
		// morph targets on the face, brows and lashes
		this.morphs = [];
		ch.model.traverse( ( o ) => {

			if ( o.isMesh && o.morphTargetDictionary && Object.keys( o.morphTargetDictionary ).length ) this.morphs.push( o );

		} );
		this.face = {}; // current weights
		this.blink = { next: 1 + Math.random() * 3, t: - 1 };
		this.saccade = { next: 0.5, x: 0, y: 0, tx: 0, ty: 0 };
		this.wince = 0;
		// torso knocks: a 2D spring (lean about x and z, radians)
		this.lean = new THREE.Vector2();
		this.leanV = new THREE.Vector2();
		// limbs pushed by what they touch: per bone, a smoothed world offset
		this.push = {};
		this.pushWant = {};
		this.lastPos = new THREE.Vector3();
		this.lastYaw = 0;
		this.vel = new THREE.Vector3();
		this.acc = new THREE.Vector3();
		this.yawRate = 0;

	}

	reset() {

		for ( const s of this.springs ) s.init = false;
		this.lean.set( 0, 0 );
		this.leanV.set( 0, 0 );

	}

	// ------------------------------------------------------------------ events
	/** A knock to the body. dir: world direction it pushes us; speed m/s. */
	hit( dir, speed ) {

		const k = Math.min( 1, speed / 2.5 );
		this.leanV.x += dir.x * k * 3.2;
		this.leanV.y += dir.z * k * 3.2;
		if ( speed > 0.9 ) this.wince = Math.max( this.wince, Math.min( 1, ( speed - 0.6 ) / 1.6 ) );

	}

	/** Something solid pushes this bone's end (world metres), for this frame. */
	contact( boneName, offset ) {

		const w = this.pushWant[ boneName ] || ( this.pushWant[ boneName ] = new THREE.Vector3() );
		w.add( offset );

	}

	setFirstPerson( on ) {

		this.fp = on;

	}

	// ------------------------------------------------------------------ frame
	update( dt ) {

		if ( dt <= 0 ) {

			this.applyFace();
			return;

		}

		this.time += dt;
		const g = this.ch.group;
		// body motion (for lean)
		const pos = g.position;
		if ( this.lastPos.distanceToSquared( pos ) > 0.25 ) this.reset();
		const v = _v.copy( pos ).sub( this.lastPos ).divideScalar( dt );
		this.acc.lerp( _w.copy( v ).sub( this.vel ).divideScalar( dt ), 1 - Math.exp( - dt * 8 ) );
		this.vel.lerp( v, 1 - Math.exp( - dt * 12 ) );
		this.lastPos.copy( pos );
		const dyaw = Math.atan2( Math.sin( g.rotation.y - this.lastYaw ), Math.cos( g.rotation.y - this.lastYaw ) );
		this.yawRate = THREE.MathUtils.lerp( this.yawRate, dyaw / dt, 1 - Math.exp( - dt * 10 ) );
		this.lastYaw = g.rotation.y;

		this.posture( dt );
		this.limbs( dt );
		g.updateMatrixWorld( true );
		this.secondary( dt );
		this.gaze( dt );
		this.expressions( dt );
		this.applyFace();
		if ( ! this.fp && this.b.head && this.b.head.scale.x < 0.5 ) this.b.head.scale.setScalar( 1 );
		if ( this.fp && this.b.head ) {

			// first person: the camera sits in the head; fold it away (face, eyes, brows, scalp go with it)
			this.b.head.scale.setScalar( 0.001 );
			this.b.head.updateMatrixWorld( true );

		}

	}

	/** Rotate a bone by a world-space rotation (on top of its animated pose). */
	rotateWorld( bone, qWorld ) {

		const pq = bone.parent.getWorldQuaternion( _q2 );
		const local = _q.copy( pq ).invert().multiply( qWorld ).multiply( pq );
		bone.quaternion.premultiply( local );
		bone.updateMatrixWorld( true );

	}

	posture( dt ) {

		const g = this.ch.group;
		const b = this.b;
		const fwd = _v.set( Math.sin( g.rotation.y ), 0, Math.cos( g.rotation.y ) ); // model faces +Z
		const right = _w.set( fwd.z, 0, - fwd.x );
		const speed = Math.hypot( this.vel.x, this.vel.z );
		// lean into turns (centripetal) and against acceleration, 5–12 degrees at most
		const roll = THREE.MathUtils.clamp( - this.yawRate * speed * 0.055, - 0.2, 0.2 );
		const accF = THREE.MathUtils.clamp( this.acc.dot( fwd ) * 0.025, - 0.12, 0.12 );
		// knocks: spring back upright (about 1.6 Hz, lightly damped)
		const w = 2 * Math.PI * 1.6;
		this.leanV.x += ( - w * w * this.lean.x - 2 * 0.35 * w * this.leanV.x ) * dt;
		this.leanV.y += ( - w * w * this.lean.y - 2 * 0.35 * w * this.leanV.y ) * dt;
		this.lean.addScaledVector( this.leanV, dt );
		if ( this.lean.length() > 0.35 ) this.lean.setLength( 0.35 );
		const breath = Math.sin( this.time * 2 * Math.PI * 0.25 );
		const sp1 = b.spine_01, sp2 = b.spine_02, sp3 = b.spine_03;
		if ( sp1 && sp2 && sp3 ) {

			const fw = fwd.clone(), rt = right.clone();
			// a lean is a rotation about the axis across it: push along +X tilts about -Z ...
			const knockAxis = new THREE.Vector3( this.lean.y, 0, - this.lean.x );
			const knockAngle = knockAxis.length();
			const qk = knockAngle > 1e-5 ? new THREE.Quaternion().setFromAxisAngle( knockAxis.normalize(), knockAngle * 0.5 ) : new THREE.Quaternion();
			const q1 = new THREE.Quaternion().setFromAxisAngle( fw, roll * 0.5 ).multiply( new THREE.Quaternion().setFromAxisAngle( rt, accF * 0.6 ) ).multiply( qk );
			this.rotateWorld( sp1, q1 );
			const q2 = new THREE.Quaternion().setFromAxisAngle( fw, roll * 0.5 ).multiply( new THREE.Quaternion().setFromAxisAngle( rt, accF * 0.4 ) ).multiply( qk );
			this.rotateWorld( sp2, q2 );
			// breathing: the chest lifts and the shoulders follow
			this.rotateWorld( sp3, new THREE.Quaternion().setFromAxisAngle( rt, - breath * 0.018 ) );
			for ( const c of [ b.clavicle_l, b.clavicle_r ] ) if ( c ) this.rotateWorld( c, new THREE.Quaternion().setFromAxisAngle( fw, ( c === b.clavicle_l ? 1 : - 1 ) * breath * 0.012 ) );

		}

	}

	limbs( dt ) {

		// pushes ease in and out over ~60 ms, like flesh meeting wood
		for ( const name of new Set( [ ...Object.keys( this.push ), ...Object.keys( this.pushWant ) ] ) ) {

			const want = this.pushWant[ name ] || new THREE.Vector3();
			const cur = this.push[ name ] || ( this.push[ name ] = new THREE.Vector3() );
			cur.lerp( want, 1 - Math.exp( - dt * ( want.lengthSq() > cur.lengthSq() ? 25 : 8 ) ) );
			want.set( 0, 0, 0 );
			if ( cur.lengthSq() < 1e-8 ) continue;
			// move the bone's end by rotating its parent joint: elbow -> shoulder, hand -> elbow
			const joint = { lowerarm_l: 'upperarm_l', lowerarm_r: 'upperarm_r', hand_l: 'lowerarm_l', hand_r: 'lowerarm_r', calf_l: 'thigh_l', calf_r: 'thigh_r' }[ name ];
			const pivot = this.b[ joint ], end = this.b[ name ];
			if ( ! pivot || ! end ) continue;
			const a = pivot.getWorldPosition( new THREE.Vector3() );
			const e = end.getWorldPosition( new THREE.Vector3() );
			const arm = e.clone().sub( a );
			const target = arm.clone().add( cur );
			const q = new THREE.Quaternion().setFromUnitVectors( arm.normalize(), target.normalize() );
			const ang = 2 * Math.acos( Math.min( 1, Math.abs( q.w ) ) );
			if ( ang > 0.7 ) q.slerp( new THREE.Quaternion(), 1 - 0.7 / ang );
			this.rotateWorld( pivot, q );

		}

	}

	secondary( dt ) {

		const n = Math.max( 1, Math.ceil( dt / ( 1 / 120 ) ) );
		const h = dt / n;
		const head = new THREE.Vector3(), tail = new THREE.Vector3(), bq = new THREE.Quaternion();
		const legSeg = this.legs.map( ( [ t, c ] ) => [ t.getWorldPosition( new THREE.Vector3() ), c.getWorldPosition( new THREE.Vector3() ) ] );
		for ( const s of this.springs ) {

			const { bone, cfg } = s;
			bone.updateMatrixWorld( true );
			head.setFromMatrixPosition( bone.matrixWorld );
			bone.getWorldQuaternion( bq );
			const scale = bone.matrixWorld.getMaxScaleOnAxis();
			const len = cfg.len * ( s.kind === 'skirt' ? 1 : 1 );
			tail.set( 0, len / Math.max( scale, 1e-6 ), 0 ).applyMatrix4( bone.matrixWorld ); // where the animation puts the tip
			if ( ! s.init ) {

				s.p.copy( tail );
				s.v.set( 0, 0, 0 );
				s.init = true;

			}

			const w = 2 * Math.PI * cfg.hz;
			for ( let i = 0; i < n; i ++ ) {

				// pulled toward the animated tip, damped, with a share of gravity
				_v.copy( tail ).sub( s.p ).multiplyScalar( w * w );
				_v.addScaledVector( s.v, - 2 * cfg.zeta * w );
				_v.y -= 9.81 * cfg.grav * 0.12;
				s.v.addScaledVector( _v, h );
				s.p.addScaledVector( s.v, h );

			}

			// keep the length, and the swing within reach
			const d = _v.copy( s.p ).sub( head );
			const rest = _w.copy( tail ).sub( head ).normalize();
			d.normalize();
			const ang = Math.acos( THREE.MathUtils.clamp( d.dot( rest ), - 1, 1 ) );
			if ( ang > cfg.max ) {

				const axis = new THREE.Vector3().crossVectors( rest, d ).normalize();
				if ( axis.lengthSq() > 0.5 ) d.copy( rest ).applyAxisAngle( axis, cfg.max );

			}

			s.p.copy( head ).addScaledVector( d, len );
			// skirt panels cannot pass through the legs
			if ( s.kind === 'skirt' ) {

				for ( const [ a, b ] of legSeg ) {

					const r = 0.095;
					const ab = _w.copy( b ).sub( a );
					const t = THREE.MathUtils.clamp( new THREE.Vector3().copy( s.p ).sub( a ).dot( ab ) / ab.lengthSq(), 0, 1 );
					const c = a.clone().addScaledVector( ab, t );
					const off = s.p.clone().sub( c );
					const dist = off.length();
					if ( dist < r && dist > 1e-5 ) {

						s.p.copy( c ).addScaledVector( off, r / dist );
						// lose the velocity into the leg
						const nrm = off.normalize();
						const vn = s.v.dot( nrm );
						if ( vn < 0 ) s.v.addScaledVector( nrm, - vn );

					}

				}

				s.p.copy( head ).addScaledVector( _v.copy( s.p ).sub( head ).normalize(), len );

			}

			// turn the bone so its tip points at the particle
			const q = new THREE.Quaternion().setFromUnitVectors( rest, _v.copy( s.p ).sub( head ).normalize() );
			this.rotateWorld( bone, q );

		}

	}

	gaze( dt ) {

		const S = this.saccade;
		S.next -= dt;
		if ( S.next <= 0 ) {

			// small, quick jumps of the eyes between points of interest
			S.tx = ( Math.random() - 0.5 ) * 0.16;
			S.ty = ( Math.random() - 0.5 ) * 0.08;
			S.next = 0.4 + Math.random() * 2.2;

		}

		const k = 1 - Math.exp( - dt * 35 ); // saccades are fast
		S.x += ( S.tx - S.x ) * k;
		S.y += ( S.ty - S.y ) * k;
		const L = this.ch.look;
		const yaw = THREE.MathUtils.clamp( L.wantYaw - L.yaw + S.x, - 0.35, 0.35 );
		const pitch = THREE.MathUtils.clamp( L.wantPitch - L.pitch + S.y - this.blinkAmount() * 0.08, - 0.25, 0.25 );
		const g = this.ch.group;
		const right = new THREE.Vector3( 1, 0, 0 ).applyQuaternion( g.quaternion );
		for ( const e of this.eyes ) {

			const q = new THREE.Quaternion().setFromAxisAngle( UP, yaw ).multiply( new THREE.Quaternion().setFromAxisAngle( right, - pitch ) );
			this.rotateWorld( e, q );

		}

	}

	blinkAmount() {

		const B = this.blink;
		if ( B.t < 0 ) return 0;
		const t = B.t / 0.17; // a blink takes about 170 ms
		return t < 0.35 ? t / 0.35 : Math.max( 0, 1 - ( t - 0.35 ) / 0.65 );

	}

	expressions( dt ) {

		const B = this.blink;
		B.next -= dt;
		if ( B.t >= 0 ) {

			B.t += dt;
			if ( B.t > 0.17 ) B.t = - 1;

		} else if ( B.next <= 0 || Math.abs( this.yawRate ) > 3 && Math.random() < dt * 4 ) {

			B.t = 0;
			B.next = 2.2 + Math.random() * 3.8; // 12–18 a minute on average
			if ( Math.random() < 0.15 ) B.next = 0.25; // sometimes a double blink

		}

		// what the face wants now: the move being played, running, or rest
		const o = this.ch.overlay;
		const speed = Math.hypot( this.vel.x, this.vel.z );
		let preset = FACES.idle;
		let pw = 1;
		if ( o && FACES[ o.name ] ) {

			preset = FACES[ o.name ];
			pw = o.weight;

		} else if ( speed > 2.2 ) preset = FACES.run;
		const want = {};
		for ( const [ k, v ] of Object.entries( FACES.idle ) ) want[ k ] = v * ( 1 - pw );
		for ( const [ k, v ] of Object.entries( preset ) ) want[ k ] = Math.max( want[ k ] || 0, v * pw );
		// talking and laughing move the mouth
		if ( o && TALKY.has( o.name ) ) {

			const t = this.time;
			const syl = Math.max( 0, Math.sin( t * 11 ) * 0.5 + Math.sin( t * 6.3 + 1 ) * 0.4 );
			want[ 'mouth-open' ] = Math.max( want[ 'mouth-open' ] || 0, syl * 0.45 * o.weight );

		}

		// a wince when hurt, fading over half a second
		this.wince = Math.max( 0, this.wince - dt * 1.8 );
		if ( this.wince > 0 ) for ( const [ k, v ] of Object.entries( FACES.wince ) ) want[ k ] = Math.max( want[ k ] || 0, v * this.wince );
		const blink = this.blinkAmount();
		want[ 'eye-left-closure' ] = Math.max( want[ 'eye-left-closure' ] || 0, blink );
		want[ 'eye-right-closure' ] = Math.max( want[ 'eye-right-closure' ] || 0, blink );
		// muscles move quickly but not instantly; the eyelids are fastest
		const all = new Set( [ ...Object.keys( want ), ...Object.keys( this.face ) ] );
		for ( const k of all ) {

			const target = want[ k ] || 0;
			const rate = /eye-.*closure/.test( k ) ? 60 : 9;
			const cur = this.face[ k ] || 0;
			this.face[ k ] = cur + ( target - cur ) * ( 1 - Math.exp( - dt * rate ) );

		}

	}

	applyFace() {

		for ( const m of this.morphs ) {

			const dict = m.morphTargetDictionary, inf = m.morphTargetInfluences;
			for ( const [ k, v ] of Object.entries( this.face ) ) {

				const i = dict[ k ];
				if ( i !== undefined ) inf[ i ] = v;

			}

		}

	}

}
