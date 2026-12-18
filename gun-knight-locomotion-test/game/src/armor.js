// ArmorPhysics: the articulated plates (fauld hoops, tassets, pauldron lames)
// swing on their real hinge lines, given in knight.json from the Blender build.
//
// Each lame is a damped torsion spring about its hinge axis, driven by what a
// strap-hung steel plate actually feels: the inertial pseudo-force of its
// hinge accelerating (a step landing, a sudden stop, a snap turn, a recoil), the
// bone's own rotation (centripetal and Euler terms), the change of gravity's
// pull as the bone tilts, and wind drag on its face. The leather straps stop it
// at a limit angle, so it never swings into the body: there it bounces back with
// a clink whose loudness is the impact speed (FoleyAudio plays it).
import * as THREE from 'three/webgpu';

const G = new THREE.Vector3( 0, - 9.81, 0 );
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _r = new THREE.Vector3(), _f = new THREE.Vector3();
const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion();

export class Hinge {

	constructor( obj, followers, hingeWorld, axisWorld, { limit, freq, damp, mass = 0.4, area = 0.02 } ) {

		const bone = obj.parent;
		this.bone = bone;
		bone.updateMatrixWorld( true );
		const pivot = new THREE.Group();
		pivot.name = obj.name + '_hinge';
		pivot.position.copy( bone.worldToLocal( hingeWorld.clone() ) );
		bone.add( pivot );
		pivot.updateMatrixWorld( true );
		for ( const o of [ obj, ...followers ] ) pivot.attach( o );
		this.pivot = pivot;
		this.obj = obj;
		const bq = bone.getWorldQuaternion( new THREE.Quaternion() );
		this.axisLocal = axisWorld.clone().applyQuaternion( bq.clone().invert() ).normalize();
		// lever: hinge to the plate's centroid, in the pivot's (bone-aligned) frame
		const box = new THREE.Box3().setFromObject( obj );
		const c = box.getCenter( new THREE.Vector3() );
		this.leverLocal = c.clone().sub( hingeWorld ).applyQuaternion( bq.clone().invert() );
		this.mass = mass;
		this.area = area;
		this.inertia = mass * Math.max( 0.0025, this.leverLocal.lengthSq() );
		this.k = ( 2 * Math.PI * freq ) ** 2;
		this.c = 2 * damp * 2 * Math.PI * freq;
		this.limit = limit;
		this.theta = 0;
		this.omega = 0;
		this.maxTheta = 0;
		// gravity torque in the bind pose: the straps' preload balances it
		const n0 = axisWorld.clone().normalize();
		const r0 = c.clone().sub( hingeWorld );
		this.tau0 = _r.copy( r0 ).cross( G ).dot( n0 ) * mass;
		this.prevPos = null;
		this.prevVel = new THREE.Vector3();
		this.prevQ = bq.clone();
		this.prevOmega = new THREE.Vector3();
		this.frames = 0;

	}

	/** Forget the motion history (after a teleport): no false impulse. */
	reset() {

		this.frames = 0;

	}

	update( dt, wind, foley ) {

		if ( dt <= 0 ) return;
		const p = this.pivot.getWorldPosition( _v.set( 0, 0, 0 ) ).clone();
		const bq = this.bone.getWorldQuaternion( _q );
		if ( ! this.prevPos ) this.prevPos = p.clone();
		const vel = p.clone().sub( this.prevPos ).divideScalar( dt );
		const acc = vel.clone().sub( this.prevVel ).divideScalar( dt );
		// clamp the finite-difference spikes of teleports and the first frames
		if ( acc.length() > 120 ) acc.setLength( 120 );
		this.prevPos.copy( p );
		this.prevVel.copy( vel );
		// bone angular velocity and acceleration from its rotation change
		_q2.copy( bq ).multiply( this.prevQ.clone().invert() );
		if ( _q2.w < 0 ) _q2.set( - _q2.x, - _q2.y, - _q2.z, - _q2.w );
		const angle = 2 * Math.acos( Math.min( 1, _q2.w ) );
		const s = Math.sqrt( Math.max( 1e-12, 1 - _q2.w * _q2.w ) );
		const omega = new THREE.Vector3( _q2.x / s, _q2.y / s, _q2.z / s ).multiplyScalar( angle / dt );
		if ( angle < 1e-6 ) omega.set( 0, 0, 0 );
		const alpha = omega.clone().sub( this.prevOmega ).divideScalar( dt );
		if ( this.frames ++ < 3 ) {

			// the first frames only fill the history: differences against the bind pose are not motion
			this.prevOmega.copy( omega );
			this.prevQ.copy( bq );
			this.prevVel.set( 0, 0, 0 );
			return;

		}

		if ( alpha.length() > 400 ) alpha.setLength( 400 );
		this.prevOmega.copy( omega );
		this.prevQ.copy( bq );
		const n = this.axisLocal.clone().applyQuaternion( bq );
		const r = this.leverLocal.clone().applyQuaternion( bq );
		// acceleration of the plate's centroid if it were welded to the bone
		const aC = acc.clone().add( alpha.clone().cross( r ) ).add( omega.clone().cross( omega.clone().cross( r ) ) );
		// forces in the bone's frame: gravity minus that acceleration, plus wind drag
		_f.copy( G ).sub( aC ).multiplyScalar( this.mass );
		const rel = wind.clone().sub( vel );
		const face = Math.abs( rel.clone().normalize().dot( n.clone().cross( r ).normalize() ) ) || 0;
		_f.addScaledVector( rel, 0.5 * 1.2 * 1.2 * this.area * rel.length() * face );
		const tau = _w.copy( r ).cross( _f ).dot( n ) - this.tau0;
		// integrate in substeps (stiff springs, any frame rate)
		const steps = Math.max( 1, Math.ceil( dt / 0.003 ) ), h = dt / steps;
		let hit = 0;
		for ( let i = 0; i < steps; i ++ ) {

			const acc2 = tau / this.inertia - this.k * this.theta - this.c * this.omega;
			this.omega += acc2 * h;
			this.theta += this.omega * h;
			if ( Math.abs( this.theta ) > this.limit ) {

				hit = Math.max( hit, Math.abs( this.omega ) );
				this.theta = Math.sign( this.theta ) * this.limit;
				this.omega *= - 0.28; // the strap is not a rigid stop: it gives and bounces back

			}

		}

		this.maxTheta = Math.max( this.maxTheta, Math.abs( this.theta ) );
		this.pivot.quaternion.setFromAxisAngle( this.axisLocal, this.theta );
		if ( hit > 0.8 && foley ) foley.clink( Math.min( 1, hit * Math.sqrt( this.leverLocal.length() ) * 0.25 ), p );

	}

}

export class ArmorPhysics {

	constructor( knight, meta, weather, foley ) {

		this.knight = knight;
		this.weather = weather;
		this.foley = foley;
		this.hinges = [];
		const model = knight.model;
		const byName = ( n ) => model.getObjectByName( n ) || model.getObjectByName( n.replace( /\./g, '' ) );
		model.updateMatrixWorld( true );
		const followers = {};
		for ( const p of meta.parts ) if ( p.follow ) ( followers[ p.follow ] ||= [] ).push( p.name );
		for ( const p of meta.parts ) {

			if ( ! p.hinge ) continue;
			const obj = byName( p.name );
			if ( ! obj ) continue;
			const fol = ( followers[ p.name ] || [] ).map( byName ).filter( Boolean );
			const h = new Hinge( obj, fol, new THREE.Vector3( ...p.hinge ), new THREE.Vector3( ...p.axis ), {
				limit: p.limit, freq: p.freq, damp: p.damp,
				mass: p.name.startsWith( 'pauldron' ) ? 0.55 : p.name.startsWith( 'tasset' ) ? 0.5 : 0.35,
				area: p.name.startsWith( 'tasset' ) ? 0.03 : 0.02,
			} );
			h.name = p.name;
			this.hinges.push( h );

		}

	}

	update( dt ) {

		const w = new THREE.Vector3();
		const at = new THREE.Vector3();
		for ( const h of this.hinges ) {

			h.pivot.getWorldPosition( at );
			this.weather.at( at, w );
			h.update( dt, w.clone(), this.foley );

		}

	}

	reset() {

		for ( const h of this.hinges ) h.reset();

	}

	report() {

		return this.hinges.map( ( h ) => ( { name: h.name, max: +h.maxTheta.toFixed( 3 ), limit: h.limit, now: +h.theta.toFixed( 3 ) } ) );

	}

}
