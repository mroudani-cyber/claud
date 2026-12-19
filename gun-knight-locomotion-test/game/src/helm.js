// Taking the helm off, and putting it back on (E).
//
// The close helm is rigid steel that rides the head bone. To take it off he:
//   1. slings the shotgun onto his back (the right hand is needed);
//   2. (a helm with a separate visor: reaches up and pushes it open first)
//   3. takes the helm by its right side and lifts it up and forward over his
//      face, ducking his head a little;
//   4. brings it down and hangs it on the hook at his right hip;
//   5. takes the shotgun back into his hand.
// Putting it on plays the same moves backwards.
//
// The helm drives the right hand, not the other way round: the helm's path is
// keyed, and two-bone IK puts the hand where the helm is held. The hair
// inside follows from its own physics. The helm's inner shell is a
// constraint on the strands, so the hair is carried up with the helm until
// the rim passes, then falls and settles.
import * as THREE from 'three/webgpu';
import { twoBoneIK, rotateWorld, basisQuat } from './ik.js';

const _m = new THREE.Matrix4(), _v = new THREE.Vector3(), _q = new THREE.Quaternion();
const sstep = ( a, b, x ) => {

	const t = Math.min( 1, Math.max( 0, ( x - a ) / ( b - a ) ) );
	return t * t * ( 3 - 2 * t );

};

// timeline (seconds) of taking it off
const T = { sling: [ 0, 0.55 ], reachVisor: [ 0.5, 0.95 ], openVisor: [ 0.95, 1.35 ], toGrip: [ 1.35, 1.7 ], lift: [ 1.7, 2.55 ], toBelt: [ 2.55, 3.3 ], release: [ 3.3, 3.65 ], regrab: [ 3.35, 3.9 ] };
const END = 3.95;

export class Helm {

	constructor( knight, meta, weapons, scene ) {

		this.k = knight;
		this.w = weapons;
		const B = knight.bones;
		this.B = B;
		const model = knight.model;
		model.updateMatrixWorld( true );
		const head = B.head, pelvis = B.pelvis;
		const headW = head.matrixWorld.clone();
		const headInv = headW.clone().invert();
		const headRot = new THREE.Quaternion().setFromRotationMatrix( headW );
		const toHead = headRot.clone().invert();
		// the knight's own axes at rest, in head space: model +Z is forward, +X his left
		const mq = model.getWorldQuaternion( new THREE.Quaternion() );
		this.upL = new THREE.Vector3( 0, 1, 0 ).applyQuaternion( mq ).applyQuaternion( toHead ).normalize();
		this.fwdL = new THREE.Vector3( 0, 0, 1 ).applyQuaternion( mq ).applyQuaternion( toHead ).normalize();
		this.leftL = new THREE.Vector3( 1, 0, 0 ).applyQuaternion( mq ).applyQuaternion( toHead ).normalize();

		// ---- gather the helm's parts into one rigid root in head space
		this.root = new THREE.Group();
		this.root.name = 'helm_root';
		this.root.matrixAutoUpdate = false;
		scene.add( this.root );
		this.visor = new THREE.Group();
		this.root.add( this.visor );
		const helmParts = meta.parts.filter( ( p ) => p.helm );
		const visorInfo = helmParts.find( ( p ) => p.pivot );
		// the pivot is in model (bind) space: to world through the model, then to head space
		const pivotL = new THREE.Vector3( ...( visorInfo?.pivot || [ 0, 0, 0 ] ) ).applyMatrix4( model.matrixWorld ).applyMatrix4( headInv );
		this.visor.position.copy( pivotL );
		this.visorAxis = new THREE.Vector3( ...( visorInfo?.pivotAxis || [ 1, 0, 0 ] ) ).applyQuaternion( mq ).applyQuaternion( toHead ).normalize();
		this.visorOpen = visorInfo?.pivotOpen ?? - 1.3;
		this.parts = [];
		const box = new THREE.Box3();
		const vbox = new THREE.Box3();
		for ( const p of helmParts ) {

			const o = model.getObjectByName( p.name );
			if ( ! o ) continue;
			const isVisor = p.name === 'helm_visor' || p.follow === 'helm_visor';
			const off = headInv.clone().multiply( o.matrixWorld );
			o.removeFromParent();
			if ( isVisor ) {

				off.premultiply( _m.makeTranslation( - pivotL.x, - pivotL.y, - pivotL.z ) );
				this.visor.add( o );

			} else this.root.add( o );
			off.decompose( o.position, o.quaternion, o.scale );
			o.updateMatrix();
			this.parts.push( o );
			// bounds of the shell in head space (the axes of the knight)
			if ( o.isMesh && ( p.name === 'helm' || p.name === 'helm_visor' ) ) {

				const pos = o.geometry.attributes.position;
				const m = isVisor ? _m.makeTranslation( pivotL.x, pivotL.y, pivotL.z ).multiply( o.matrix ) : o.matrix;
				for ( let i = 0; i < pos.count; i += 3 ) {

					_v.fromBufferAttribute( pos, i ).applyMatrix4( m );
					const c = new THREE.Vector3( _v.dot( this.leftL ), _v.dot( this.upL ), _v.dot( this.fwdL ) );
					box.expandByPoint( c );
					if ( isVisor ) vbox.expandByPoint( c );

				}

			}

		}

		this.found = this.parts.length;
		this.hasVisor = ! vbox.isEmpty();
		const ctr = box.getCenter( new THREE.Vector3() ), size = box.getSize( new THREE.Vector3() );
		const fromK = ( c ) => this.leftL.clone().multiplyScalar( c.x ).addScaledVector( this.upL, c.y ).addScaledVector( this.fwdL, c.z );
		// where the right hand takes it: the right side of the skull, a little below the brow
		this.gripL = fromK( new THREE.Vector3( box.min.x + 0.005, ctr.y + size.y * 0.05, ctr.z - size.z * 0.05 ) );
		// the visor is pushed up from the lower edge of its front
		// (a one-piece helm: the hand goes straight to the grip)
		this.visorTipL = this.hasVisor ? fromK( new THREE.Vector3( vbox.min.x * 0.4, vbox.min.y + 0.03, vbox.max.z ) ).sub( pivotL ) : this.gripL.clone().sub( pivotL );
		if ( ! this.hasVisor ) this.visorOpen = 0;
		// his hair and its cap are hidden while the closed helm is on (they would only show
		// as strands through the crown); they come out as it lifts
		this.cap = model.getObjectByName( 'hair_cap' );
		this.face = model.getObjectByName( 'head_skin' );
		// the inner shell (for the hair): an ellipsoid inside the steel, open at the neck
		const inner = size.clone().multiplyScalar( 0.5 ).subScalar( 0.018 );
		const E = new THREE.Matrix4().makeBasis( this.leftL.clone().multiplyScalar( inner.x ), this.upL.clone().multiplyScalar( inner.y ), this.fwdL.clone().multiplyScalar( inner.z ) );
		E.setPosition( fromK( ctr ).addScaledVector( this.upL, 0.01 ) );
		this.innerE = E;
		this.hairHelm = { inv: new THREE.Matrix4(), fwd: new THREE.Matrix4(), bottom: - 0.45 };

		// ---- the hook at the right hip, in pelvis space: the helm hangs there crown up, tilted out
		const pelW = pelvis.matrixWorld.clone();
		const pelInv = pelW.clone().invert();
		const left = new THREE.Vector3( 1, 0, 0 ).applyQuaternion( mq );
		const fwd = new THREE.Vector3( 0, 0, 1 ).applyQuaternion( mq );
		const up = new THREE.Vector3( 0, 1, 0 ).applyQuaternion( mq );
		const hip = pelvis.getWorldPosition( new THREE.Vector3() ).addScaledVector( left, - 0.29 ).addScaledVector( fwd, 0.04 ).addScaledVector( up, - 0.12 );
		const worn = headW.clone();
		const centreW = fromK( ctr ).applyMatrix4( headW );
		const tilt = new THREE.Matrix4().makeRotationAxis( fwd, 0.35 ).multiply( new THREE.Matrix4().makeRotationAxis( up, - 0.5 ) );
		const hung = new THREE.Matrix4().makeTranslation( hip.x, hip.y, hip.z ).multiply( tilt ).multiply( new THREE.Matrix4().makeTranslation( - centreW.x, - centreW.y, - centreW.z ) ).multiply( worn );
		this.beltL = pelInv.multiply( hung );

		this.state = 'on';   // on | removing | off | donning
		this.t = 0;
		this.visorAngle = 0;
		this.place( 0 );

	}

	toggle() {

		if ( this.state === 'on' ) this.state = 'removing';
		else if ( this.state === 'off' ) this.state = 'donning';
		else return false;
		this.k.log( this.state === 'removing' ? 'helm off' : 'helm on' );
		return true;

	}

	get off() {

		return this.state !== 'on';

	}

	/** The helm's world matrix for a time on the take-off timeline. */
	frameAt( t, out ) {

		const B = this.B;
		const head = B.head.matrixWorld;
		const u = sstep( T.lift[ 0 ], T.lift[ 1 ], t );
		const b = sstep( T.toBelt[ 0 ], T.toBelt[ 1 ], t );
		// lifted: up and forward over the face, tipping back a little
		const lift = new THREE.Matrix4().makeTranslation( ...this.upL.clone().multiplyScalar( 0.2 * u ).addScaledVector( this.fwdL, 0.1 * u + 0.05 * Math.sin( u * Math.PI ) ).toArray() )
			.multiply( new THREE.Matrix4().makeRotationAxis( this.leftL, - 0.3 * u ) );
		const a = head.clone().multiply( lift );
		if ( b <= 0 ) return out.copy( a );
		const c = B.pelvis.matrixWorld.clone().multiply( this.beltL );
		// interpolate position and rotation, with an arc out to the side on the way down
		const pa = new THREE.Vector3(), qa = new THREE.Quaternion(), sa = new THREE.Vector3();
		const pc = new THREE.Vector3(), qc = new THREE.Quaternion(), sc = new THREE.Vector3();
		a.decompose( pa, qa, sa );
		c.decompose( pc, qc, sc );
		const yaw = this.k.yaw;
		const right = new THREE.Vector3( - Math.cos( yaw ), 0, Math.sin( yaw ) );
		const fwd = new THREE.Vector3( Math.sin( yaw ), 0, Math.cos( yaw ) );
		pa.lerp( pc, b ).addScaledVector( right, 0.16 * Math.sin( b * Math.PI ) ).addScaledVector( fwd, 0.12 * Math.sin( b * Math.PI ) );
		qa.slerp( qc, b );
		return out.compose( pa, qa, sa.lerp( sc, b ) );

	}

	place( t ) {

		this.frameAt( t, this.root.matrix );
		this.root.matrixWorld.copy( this.root.matrix );
		this.visor.quaternion.setFromAxisAngle( this.visorAxis, this.visorAngle );
		this.visor.updateMatrix();
		for ( const c of this.root.children ) c.updateMatrixWorld( true );

	}

	update( dt, hair ) {

		const s = this.state;
		if ( s === 'removing' ) this.t = Math.min( END, this.t + dt );
		else if ( s === 'donning' ) this.t = Math.max( 0, this.t - dt );
		if ( s === 'removing' && this.t >= END ) this.state = 'off';
		if ( s === 'donning' && this.t <= 0 ) this.state = 'on';
		const t = this.t;
		const moving = this.state === 'removing' || this.state === 'donning';
		// the gun goes onto the sling for the whole move, and comes back once the helm is placed
		this.w.slingWant = moving && t < T.regrab[ 0 ] + 0.05 ? 1 : 0;
		this.visorAngle = this.visorOpen * sstep( T.openVisor[ 0 ], T.openVisor[ 1 ], t );
		// the head ducks into the lift
		const duck = 0.22 * Math.sin( Math.PI * sstep( T.toGrip[ 0 ], T.lift[ 1 ], t ) );
		if ( duck > 1e-3 ) {

			const yaw = this.k.yaw;
			rotateWorld( this.B.head, new THREE.Vector3( Math.cos( yaw ), 0, - Math.sin( yaw ) ), duck );

		}

		this.place( t );
		const hide = t < T.lift[ 0 ] + 0.12;
		if ( this.cap ) this.cap.visible = ! hide;
		if ( this.face ) this.face.visible = ! hide;
		if ( hair ) hair.mesh.visible = ! hide;
		// the right hand: on the visor, then on the helm, then back to the gun
		if ( t > 0 && t < END ) this.hand( t );
		// the hair: inside the helm's shell wherever the helm is (not at all once it hangs at the hip)
		if ( hair ) {

			if ( t < T.toBelt[ 0 ] + 0.25 ) {

				const M = this.root.matrixWorld.clone().multiply( this.innerE );
				this.hairHelm.fwd.copy( M );
				this.hairHelm.inv.copy( M ).invert();
				hair.helm = this.hairHelm;

			} else hair.helm = null;

		}

	}

	hand( t ) {

		const B = this.B, w = this.w;
		const reachIn = sstep( T.reachVisor[ 0 ], T.reachVisor[ 1 ], t );
		const weight = Math.min( reachIn, 1 - sstep( T.release[ 0 ], T.release[ 1 ], t ) );
		if ( weight <= 0 ) return;
		const root = this.root.matrixWorld;
		const rq = new THREE.Quaternion().setFromRotationMatrix( root );
		// the visor's lower edge, as it swings
		const tip = this.visorTipL.clone().applyMatrix4( this.visor.matrix ).applyMatrix4( root );
		const grip = this.gripL.clone().applyMatrix4( root );
		const g = sstep( T.toGrip[ 0 ], T.toGrip[ 1 ], t );
		const target = tip.lerp( grip, g );
		// palm: up under the visor edge, then flat against the helm's side
		const palmW = this.upL.clone().applyQuaternion( rq ).lerp( this.leftL.clone().applyQuaternion( rq ), g ).normalize();
		const fingersW = this.fwdL.clone().applyQuaternion( rq ).multiplyScalar( 0.4 ).addScaledVector( this.upL.clone().applyQuaternion( rq ), 0.7 * g ).addScaledVector( this.leftL.clone().applyQuaternion( rq ), 0.5 * ( 1 - g ) ).normalize();
		const hd = w.hand.r;
		const q = basisQuat( hd.f, hd.palm, fingersW, palmW );
		const wrist = target.clone().addScaledVector( palmW, - 0.035 ).addScaledVector( fingersW, - hd.len * 0.65 );
		const yaw = this.k.yaw;
		const left = new THREE.Vector3( Math.cos( yaw ), 0, - Math.sin( yaw ) );
		const pole = new THREE.Vector3( 0, - 0.6, 0 ).addScaledVector( left, - 1 ).normalize();
		twoBoneIK( B.upperarm_r, B.lowerarm_r, B.hand_r, wrist, pole, q, weight );
		w.curl( 'r', weight * ( 0.25 + 0.5 * g ) );

	}

	report() {

		return { state: this.state, t: +this.t.toFixed( 2 ), parts: this.found };

	}

}
