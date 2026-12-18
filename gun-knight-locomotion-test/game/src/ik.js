// Small skeleton helpers: world-space bone rotation and an analytic two-bone IK.
import * as THREE from 'three/webgpu';

const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _p = new THREE.Quaternion();
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
const _ab = new THREE.Vector3(), _ac = new THREE.Vector3(), _at = new THREE.Vector3(), _ba = new THREE.Vector3(), _bc = new THREE.Vector3();
const _ax0 = new THREE.Vector3(), _ax1 = new THREE.Vector3();
const _r0 = new THREE.Quaternion(), _r1 = new THREE.Quaternion(), _r2 = new THREE.Quaternion();
const _qa = new THREE.Quaternion(), _qb = new THREE.Quaternion();

export function worldQuat( o, out = new THREE.Quaternion() ) {

	return o.getWorldQuaternion( out );

}

/** Set a bone's world rotation (its parent's world matrix must be current). */
export function setWorldQuat( bone, q ) {

	bone.parent.getWorldQuaternion( _p );
	bone.quaternion.copy( _p.invert().multiply( q ) );
	bone.updateMatrixWorld( true );

}

/** Rotate a bone by an angle about a world-space axis. */
export function rotateWorld( bone, axis, angle ) {

	if ( Math.abs( angle ) < 1e-6 ) return;
	bone.getWorldQuaternion( _q );
	_q2.setFromAxisAngle( axis, angle );
	setWorldQuat( bone, _q2.multiply( _q ) );

}

const clampAcos = ( x ) => Math.acos( Math.min( 1, Math.max( - 1, x ) ) );

/**
 * Two-bone IK (upper -> lower -> end) to a world target, keeping the bend plane
 * unless it collapses, then bending toward `pole` (a world direction).
 * The end bone keeps its world rotation unless endQuat is given.
 */
export function twoBoneIK( upper, lower, end, target, pole, endQuat = null, weight = 1 ) {

	if ( weight <= 0 ) return;
	upper.getWorldPosition( _a );
	lower.getWorldPosition( _b );
	end.getWorldPosition( _c );
	const keepEnd = endQuat ? _qb.copy( endQuat ) : end.getWorldQuaternion( _qb );
	const t = _at.copy( target );
	if ( weight < 1 ) t.copy( _c ).lerp( target, weight );
	const lab = _ab.subVectors( _b, _a ).length();
	const lcb = _bc.subVectors( _c, _b ).length();
	const lat = Math.min( Math.max( t.clone().sub( _a ).length(), 0.01 ), lab + lcb - 1e-3 );
	_ac.subVectors( _c, _a );
	const acn = _ac.clone().normalize();
	const abn = _ab.clone().normalize();
	const atn = t.clone().sub( _a ).normalize();
	_ba.subVectors( _a, _b ).normalize();
	const bcn = _bc.clone().normalize();
	const ac_ab_0 = clampAcos( acn.dot( abn ) );
	const ba_bc_0 = clampAcos( _ba.dot( bcn ) );
	const ac_at_0 = clampAcos( acn.dot( atn ) );
	const ac_ab_1 = clampAcos( ( lcb * lcb - lab * lab - lat * lat ) / ( - 2 * lab * lat ) );
	const ba_bc_1 = clampAcos( ( lat * lat - lab * lab - lcb * lcb ) / ( - 2 * lab * lcb ) );
	_ax0.crossVectors( _ac, _ab );
	if ( _ax0.lengthSq() < 1e-8 || ( pole && ba_bc_0 > 3.05 ) ) _ax0.crossVectors( _ac, pole || new THREE.Vector3( 0, 0, 1 ) );
	_ax0.normalize();
	_ax1.crossVectors( _ac, t.clone().sub( _a ) );
	if ( _ax1.lengthSq() < 1e-10 ) _ax1.copy( _ax0 );
	_ax1.normalize();
	_r0.setFromAxisAngle( _ax0, ac_ab_1 - ac_ab_0 );
	_r1.setFromAxisAngle( _ax0, ba_bc_1 - ba_bc_0 );
	_r2.setFromAxisAngle( _ax1, ac_at_0 );
	upper.getWorldQuaternion( _qa );
	lower.getWorldQuaternion( _q );
	setWorldQuat( upper, _r2.clone().multiply( _r0 ).multiply( _qa ) );
	setWorldQuat( lower, _r2.clone().multiply( _r1 ).multiply( _r0 ).multiply( _q ) );
	setWorldQuat( end, keepEnd );

}

/** World rotation that maps a bone's rest-space finger/palm axes onto world directions. */
export function basisQuat( localFwd, localSide, worldFwd, worldSide, out = new THREE.Quaternion() ) {

	const m1 = new THREE.Matrix4(), m2 = new THREE.Matrix4();
	const f1 = localFwd.clone().normalize(), s1 = localSide.clone().sub( f1.clone().multiplyScalar( localSide.dot( f1 ) ) ).normalize();
	const f2 = worldFwd.clone().normalize(), s2 = worldSide.clone().sub( f2.clone().multiplyScalar( worldSide.dot( f2 ) ) ).normalize();
	m1.makeBasis( f1, s1, f1.clone().cross( s1 ) );
	m2.makeBasis( f2, s2, f2.clone().cross( s2 ) );
	const q1 = new THREE.Quaternion().setFromRotationMatrix( m1 );
	const q2 = new THREE.Quaternion().setFromRotationMatrix( m2 );
	return out.copy( q2.multiply( q1.invert() ) );

}

/** A critically damped-ish spring on a scalar (or each component of a vector). */
export class Spring {

	constructor( freq = 3, damp = 0.5, value = 0 ) {

		this.k = ( 2 * Math.PI * freq ) ** 2;
		this.c = 2 * damp * 2 * Math.PI * freq;
		this.x = value;
		this.v = 0;
		this.target = value;

	}

	step( dt ) {

		// semi-implicit Euler in substeps: stable at any frame rate
		const n = Math.max( 1, Math.ceil( dt / 0.004 ) ), h = dt / n;
		for ( let i = 0; i < n; i ++ ) {

			this.v += ( - this.k * ( this.x - this.target ) - this.c * this.v ) * h;
			this.x += this.v * h;

		}

		return this.x;

	}

}
