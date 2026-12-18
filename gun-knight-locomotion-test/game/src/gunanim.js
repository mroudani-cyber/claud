// Gun animation: how he stands with the shotgun and how a shot goes through him.
//
// Ten firing styles and ten standing idles, all procedural, layered on the
// weapon holds (carry / aim / guard) and the body's own posture springs:
//
//   - a style says where the gun is held for the shot (shouldered, snapped up,
//     from the hip, canted, over the shield, pivoting...), how hard the gun
//     jumps (6-DOF recoil), and how the shot goes into the body: the torso
//     rocks back, the right shoulder is driven back, the head snaps, the knees
//     give, and a heavy shot takes a half step. Everything is springs, so the
//     reaction adds onto whatever pose he is in, and recovers on its own.
//   - an idle is a slow change of hold and body while he stands still: low
//     ready, high port, gun on the shoulder, inspecting it, a chamber check,
//     scanning, a relaxed hang, cradled, a weight shift, a neck roll.
//
// The body layer is handed to the Knight (knight.layer), which adds it into
// its posture each frame (spine pitch/twist/roll, head, right shoulder, knee drop).
import * as THREE from 'three/webgpu';
import { Spring } from './ik.js';

const UP = new THREE.Vector3( 0, 1, 0 );
const Z = new THREE.Vector3( 0, 0, 1 );
const smooth = ( x ) => ( x <= 0 ? 0 : x >= 1 ? 1 : x * x * ( 3 - 2 * x ) );

// hold offsets: dp = [forward, left, up] (m); yaw (+ to his left), pitch (+ muzzle up), roll (+ cants the top to his right)
// body (static while the style or idle holds): pitch (+ forward), twist (+ to his left), roll, head pitch (+ down),
// head yaw (+ left), head roll, shoulder (+ the right shoulder forward), crouch (m, negative is down)
// react (impulses at the shot, as spring velocities): same channels
export const FIRE_STYLES = [
	{ name: 'Shouldered', hold: 'aim', kick: 1, react: { pitch: - 1.2, head: - 1.4, shoulder: - 1.6, crouch: - 0.12 } },
	{ name: 'Snap shot', hold: 'aim', raise: 0.55, snapBack: true, kick: 1.1, react: { pitch: - 1.3, head: - 1.6, shoulder: - 1.8, crouch: - 0.1 } },
	{ name: 'Hip fire', hold: 'carry', dp: [ 0.16, 0.06, 0.16 ], pitch: 0.62, kick: 1.35, react: { pitch: - 1.6, twist: 0.7, head: - 0.8, shoulder: - 0.6, crouch: - 0.1 } },
	{ name: 'Braced', hold: 'aim', body: { pitch: 0.13, crouch: - 0.07, head: 0.04 }, kick: 0.7, react: { pitch: - 0.6, head: - 0.7, shoulder: - 1.0, crouch: - 0.06 } },
	{ name: 'Over the shield', hold: 'aim', dp: [ 0, 0, 0.035 ], body: { pitch: 0.08, crouch: - 0.05 }, kick: 0.9, react: { pitch: - 1.0, head: - 1.2, shoulder: - 1.4, crouch: - 0.1 } },
	{ name: 'Canted', hold: 'aim', roll: - 0.55, body: { headRoll: - 0.18 }, kick: 1, yawKick: 2.2, react: { pitch: - 1.1, head: - 1.3, shoulder: - 1.5, roll: 0.5 } },
	{ name: 'Double tap', hold: 'aim', shots: 2, pumpRate: 1.6, kick: 1, react: { pitch: - 1.1, head: - 1.3, shoulder: - 1.5, crouch: - 0.1 } },
	{ name: 'Pivot shot', hold: 'aim', yaw: - 0.42, body: { twist: - 0.42, headYaw: 0.06 }, kick: 1, react: { pitch: - 1.2, head: - 1.3, shoulder: - 1.6, twist: 0.5 } },
	{ name: 'Low shot', hold: 'aim', pitch: - 0.32, body: { pitch: 0.16, head: 0.22, crouch: - 0.04 }, kick: 0.9, react: { pitch: - 1.0, head: - 1.1, shoulder: - 1.3, crouch: - 0.08 } },
	{ name: 'Heavy recoil', hold: 'aim', kick: 1.55, step: true, react: { pitch: - 2.6, head: - 2.2, shoulder: - 2.4, crouch: - 0.32, twist: 0.4 } },
];

export const IDLES = [
	{ name: 'Low ready', dur: 5, pitch: 0.25, body: { head: 0.05 } },
	{ name: 'High port', dur: 5, dp: [ 0.06, 0.13, 0.34 ], yaw: 0.55, pitch: 1.55, roll: - 0.25, body: { shoulder: 0.1 } },
	{ name: 'On the shoulder', dur: 6, dp: [ - 0.02, - 0.03, 0.58 ], pitch: 2.25, roll: 0.15, body: { pitch: - 0.03, headYaw: 0.1 } },
	{ name: 'Inspect', dur: 5, dp: [ 0.14, 0.16, 0.27 ], pitch: 0.85, roll: 1.15, body: { head: 0.36, headYaw: - 0.22, twist: - 0.08 } },
	{ name: 'Chamber check', dur: 4, pitch: 0.4, dp: [ 0.08, 0.06, 0.12 ], roll: 0.35, pump: ( u ) => 0.55 * Math.sin( Math.PI * smooth( ( u - 0.25 ) / 0.45 ) ), body: { head: 0.28, headYaw: - 0.15 } },
	{ name: 'Scan', dur: 7, pitch: 0.3, body: ( u ) => ( { headYaw: 0.62 * Math.sin( u * Math.PI * 2 ), twist: 0.22 * Math.sin( u * Math.PI * 2 - 0.4 ), head: - 0.04 } ) },
	{ name: 'Relaxed hang', dur: 6, dp: [ - 0.03, - 0.02, - 0.11 ], pitch: - 0.35, body: { pitch: - 0.03, head: 0.08, shoulder: - 0.08, crouch: - 0.01 } },
	{ name: 'Cradled', dur: 6, dp: [ 0.1, 0.22, 0.13 ], yaw: 1.05, pitch: 0.6, body: { twist: 0.06, head: 0.06 } },
	{ name: 'Weight shift', dur: 7, pitch: 0.2, body: ( u ) => ( { roll: 0.06 * Math.sin( u * Math.PI * 2 ), crouch: - 0.025 * ( 0.5 - 0.5 * Math.cos( u * Math.PI * 4 ) ), headRoll: - 0.04 * Math.sin( u * Math.PI * 2 ) } ) },
	{ name: 'Neck roll', dur: 5, pitch: 0.2, body: ( u ) => ( { headRoll: 0.28 * Math.sin( u * Math.PI * 2 ), head: 0.12 * Math.sin( u * Math.PI * 4 ), shoulder: 0.1 * Math.sin( u * Math.PI * 2 ) } ) },
];

const CH = [ 'pitch', 'twist', 'roll', 'head', 'headYaw', 'headRoll', 'shoulder', 'crouch' ];

export class GunAnimator {

	constructor( weapons, knight ) {

		this.w = weapons;
		this.k = knight;
		// the body's reaction springs (fast: a shot is over in a third of a second)
		const f = { pitch: 4.2, twist: 3.5, roll: 4, head: 6.5, headYaw: 5, headRoll: 5, shoulder: 6, crouch: 4.5 };
		this.react = {};
		for ( const c of CH ) this.react[ c ] = new Spring( f[ c ], 0.42 );
		this.pose = Object.fromEntries( CH.map( ( c ) => [ c, 0 ] ) );
		this.layer = Object.fromEntries( CH.map( ( c ) => [ c, 0 ] ) );
		knight.layer = this.layer;
		this.styleIndex = - 1; // -1: by hold (aim: shouldered, carry: hip fire, guard: over the shield)
		this.style = null;      // the style of the running shot
		this.styleW = 0;        // its hold, blended in and out
		this.idle = null;
		this.idleIndex = - 1;
		this.idleT = 0;
		this.idleW = 0;
		this.still = 0;
		this.gap = 2.5;
		this.lastIdle = - 1;
		this.forceIdle = null;
		this.pumpExtra = 0;

	}

	/** The style for a new shot. */
	pick() {

		if ( this.styleIndex >= 0 ) return FIRE_STYLES[ this.styleIndex ];
		const w = this.w;
		if ( w.guard ) return FIRE_STYLES[ 4 ];
		if ( w.aiming ) return FIRE_STYLES[ 0 ];
		return FIRE_STYLES[ 2 ];

	}

	nextStyle() {

		this.styleIndex = this.styleIndex >= FIRE_STYLES.length - 1 ? - 1 : this.styleIndex + 1;
		return this.styleIndex < 0 ? 'Auto' : FIRE_STYLES[ this.styleIndex ].name;

	}

	nextIdle() {

		this.forceIdle = this.forceIdle === null ? 0 : this.forceIdle >= IDLES.length - 1 ? null : this.forceIdle + 1;
		if ( this.forceIdle !== null ) this.startIdle( this.forceIdle );
		else this.idle = null;
		return this.forceIdle === null ? 'Auto' : IDLES[ this.forceIdle ].name;

	}

	startIdle( i ) {

		this.idleIndex = i;
		this.idle = IDLES[ i ];
		this.idleT = 0;
		this.lastIdle = i;

	}

	/** The shot went off: the body takes it. */
	onShot( style ) {

		const r = style.react || {};
		const s = 0.85 + Math.random() * 0.3;
		for ( const c of CH ) if ( r[ c ] ) this.react[ c ].v += r[ c ] * s;
		if ( style.step ) this.k.impulse?.( - 1.6, - 0.3, - 0.5 );

	}

	/** Hold mode a running style wants (null: the player's). */
	holdMode() {

		const s = this.w.seq;
		return s && s.kind === 'fire' && s.style ? s.style.hold : null;

	}

	update( dt ) {

		const w = this.w, k = this.k;
		const seq = w.seq;
		// the style of the shot in hand fades in with the shot and out after it
		const firing = seq && seq.kind === 'fire' && seq.style;
		if ( firing ) this.style = seq.style;
		const sw = firing && ! ( seq.style.snapBack && seq.fired && seq.t - seq.firedAt > 0.12 ) ? 1 : 0;
		this.styleW += ( sw - this.styleW ) * Math.min( 1, dt * ( sw ? 10 : 4 ) );
		// idles: only standing still, gun in hand, nothing else going on
		const calm = k.speed < 0.08 && ! w.aiming && ! w.guard && ! seq && w.sling < 0.05 && ( w.helmBusy ? ! w.helmBusy() : true );
		this.still = calm ? this.still + dt : 0;
		if ( this.forceIdle !== null ) {

			if ( calm ) {

				if ( ! this.idle ) this.startIdle( this.forceIdle );
				this.idleT += dt;
				if ( this.idleT > this.idle.dur ) this.idleT = 0;

			}

		} else if ( calm ) {

			if ( this.idle ) {

				this.idleT += dt;
				if ( this.idleT > this.idle.dur ) {

					this.idle = null;
					this.gap = 1.5 + Math.random() * 2;
					this.still = 0;

				}

			} else if ( this.still > this.gap ) {

				let i = Math.floor( Math.random() * IDLES.length );
				if ( i === this.lastIdle ) i = ( i + 1 ) % IDLES.length;
				this.startIdle( i );

			}

		} else this.idle = null;

		const idleOn = this.idle && calm ? smooth( Math.min( this.idleT, this.idle.dur - this.idleT ) / 0.7 ) : 0;
		this.idleW += ( idleOn - this.idleW ) * Math.min( 1, dt * 6 );
		if ( this.idleW < 0.002 && ! this.idle ) this.idleW = 0;
		// body: static pose of the style and the idle, plus the reaction springs
		for ( const c of CH ) this.pose[ c ] = 0;
		const add = ( b, wgt ) => {

			if ( ! b || wgt <= 0 ) return;
			for ( const c of CH ) if ( b[ c ] ) this.pose[ c ] += b[ c ] * wgt;

		};

		if ( this.style ) add( this.style.body, this.styleW );
		if ( this.idle ) add( typeof this.idle.body === 'function' ? this.idle.body( this.idleT / this.idle.dur ) : this.idle.body, this.idleW );
		for ( const c of CH ) {

			const r = this.react[ c ].step( dt );
			this.layer[ c ] = this.pose[ c ] + r * ( c === 'crouch' ? 3 : 2 );

		}

		k.layer = this.layer;
		this.pumpExtra = this.idle && this.idle.pump ? this.idle.pump( this.idleT / this.idle.dur ) * this.idleW : 0;

	}

	/** Shift the blended gun frame by the style's and the idle's holds. */
	apply( p, q ) {

		const k = this.k;
		const fwd = new THREE.Vector3( Math.sin( k.yaw ), 0, Math.cos( k.yaw ) );
		const left = new THREE.Vector3( Math.cos( k.yaw ), 0, - Math.sin( k.yaw ) );
		const one = ( h, wgt ) => {

			if ( ! h || wgt <= 0.001 ) return;
			if ( h.dp ) p.addScaledVector( fwd, h.dp[ 0 ] * wgt ).addScaledVector( left, h.dp[ 1 ] * wgt ).addScaledVector( UP, h.dp[ 2 ] * wgt );
			const rq = new THREE.Quaternion();
			if ( h.yaw ) rq.multiply( new THREE.Quaternion().setFromAxisAngle( UP, h.yaw * wgt ) );
			if ( h.pitch ) rq.multiply( new THREE.Quaternion().setFromAxisAngle( new THREE.Vector3( Math.cos( k.yaw + ( h.yaw || 0 ) * wgt ), 0, - Math.sin( k.yaw + ( h.yaw || 0 ) * wgt ) ), - h.pitch * wgt ) );
			q.premultiply( rq );
			if ( h.roll ) q.multiply( new THREE.Quaternion().setFromAxisAngle( Z, h.roll * wgt ) );

		};

		one( this.style, this.styleW );
		one( this.idle, this.idleW );

	}

	report() {

		return {
			style: this.styleIndex < 0 ? 'Auto' : FIRE_STYLES[ this.styleIndex ].name,
			idle: this.idle ? this.idle.name : null,
			idleW: +this.idleW.toFixed( 2 ),
			layer: Object.fromEntries( CH.map( ( c ) => [ c, +this.layer[ c ].toFixed( 3 ) ] ) ),
		};

	}

}
