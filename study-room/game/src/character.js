// A playable person: MakeHuman body on a game skeleton, motion-captured
// animation (CMU library, retargeted in Blender), strand hair with physics,
// head look-at, root motion for one-shot moves, and a small state machine:
// idle/walk/run blended by speed, sit down/sit/stand up, and emotes.
import * as THREE from 'three/webgpu';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { Hair } from './hair.js';
import { BodyDynamics } from './body.js';

const LOCO = [ 'idle', 'walk', 'run' ];
export const EMOTE_KEYS = [ 'wave', 'talk', 'laugh', 'shrug', 'stretch', 'think', 'dance', 'salsa', 'jump' ];

export async function loadCharacterAsset( gltfLoader ) {

	const [ gltf, meta ] = await Promise.all( [
		gltfLoader.loadAsync( 'assets/character.glb' ),
		fetch( 'assets/character.json' ).then( ( r ) => r.json() ),
	] );
	// clips: split the Root bone (root motion) from the body tracks
	const clips = {};
	for ( const clip of gltf.animations ) {

		const rootTracks = clip.tracks.filter( ( t ) => t.name.startsWith( 'Root.' ) );
		const body = clip.tracks.filter( ( t ) => ! t.name.startsWith( 'Root.' ) );
		const c = new THREE.AnimationClip( clip.name, clip.duration, body );
		c.optimize();
		clips[ clip.name ] = {
			clip: c,
			info: meta.clips[ clip.name ] || {},
			rootPos: rootTracks.find( ( t ) => t.name.endsWith( '.position' ) ),
			rootRot: rootTracks.find( ( t ) => t.name.endsWith( '.quaternion' ) ),
		};

	}

	tuneMaterials( gltf.scene );
	return { gltf, meta, clips };

}

function tuneMaterials( root ) {

	root.traverse( ( o ) => {

		if ( ! o.isMesh ) return;
		o.castShadow = true;
		o.receiveShadow = true;
		o.frustumCulled = false; // skinned bounds lag the animation
		const m = o.material;
		const n = ( m.name || '' ).toLowerCase();
		if ( /eyebrow|eyelash/.test( n ) ) {

			m.transparent = false;
			m.alphaTest = 0.4;
			m.depthWrite = true;
			o.castShadow = false;

		}

		if ( /body/.test( n ) ) {

			// skin: soft sheen of fine facial hair and a warm subsurface tint
			const p = new THREE.MeshPhysicalMaterial( {
				map: m.map, normalMap: m.normalMap, roughness: 0.5, metalness: 0,
				sheen: 0.35, sheenRoughness: 0.6, sheenColor: new THREE.Color( 0xff9a80 ),
				specularIntensity: 0.55, name: m.name,
			} );
			o.material = p;

		}

		if ( /high-poly/.test( n ) ) {

			o.material = new THREE.MeshPhysicalMaterial( {
				map: m.map, roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.02, name: m.name,
			} );

		}

	} );

}

export class Character {

	constructor( asset, opts = {} ) {

		this.asset = asset;
		this.group = new THREE.Group();
		this.group.name = `character:${ opts.name || '' }`;
		this.model = cloneSkinned( asset.gltf.scene );
		this.group.add( this.model );
		this.mixer = new THREE.AnimationMixer( this.model );
		this.actions = {};
		for ( const [ name, c ] of Object.entries( asset.clips ) ) {

			const a = this.mixer.clipAction( c.clip );
			if ( c.info.kind === 'loop' ) a.setLoop( THREE.LoopRepeat );
			else {

				a.setLoop( THREE.LoopOnce );
				a.clampWhenFinished = true;

			}

			this.actions[ name ] = a;

		}

		for ( const n of LOCO ) {

			const a = this.actions[ n ];
			a.play();
			a.setEffectiveWeight( n === 'idle' ? 1 : 0 );

		}

		this.bones = {};
		this.model.traverse( ( o ) => {

			if ( o.isBone ) this.bones[ o.name ] = o;

		} );
		this.rootRestInv = ( this.bones.Root?.quaternion.clone() ?? new THREE.Quaternion() ).invert();
		// rest pose: every frame starts from it, so procedural layers (look,
		// breathing, flesh and cloth springs, contact pushes) never accumulate on
		// bones a clip does not key
		this.rest = Object.values( this.bones ).map( ( b ) => [ b, b.quaternion.clone(), b.position.clone() ] );
		this.speed = 0;
		this.overlay = null; // { name, action, weight, target, root }
		this.seated = false;
		this.look = { yaw: 0, pitch: 0, wantYaw: 0, wantPitch: 0 };
		this.hair = opts.hairStrands > 0 ? new Hair( this.model, asset.meta.hair, { strands: opts.hairStrands, color: opts.hairColor, length: opts.hairLength } ) : null;
		this.body = new BodyDynamics( this, asset.meta );
		this.group.updateMatrixWorld( true );
		this.eyePosition(); // capture the eye offset from the bind pose
		this.onRootMotion = null; // ( dx, dz, dyaw ) in world space
		this.group.updateMatrixWorld( true );
		this.hair?.reset();

	}

	get hairMesh() {

		return this.hair?.mesh;

	}

	setVisible( v ) {

		this.group.visible = v;
		if ( this.hair ) this.hair.mesh.visible = v && ! this.firstPerson;

	}

	/** First person: you see your own body, with the head (and hair) folded away. */
	setFirstPerson( on ) {

		this.firstPerson = on;
		this.body.setFirstPerson( on );
		if ( this.hair ) this.hair.mesh.visible = this.group.visible && ! on;

	}

	/** Where the eyes are (world), from the animated head. */
	eyePosition( out = new THREE.Vector3() ) {

		const h = this.bones.head;
		if ( ! h ) return this.group.getWorldPosition( out ).setY( 1.6 );
		h.updateWorldMatrix( true, false );
		if ( ! this.eyesLocal ) {

			// between the eyes, in the head's own (unscaled) frame, from the bind pose
			const l = this.bones.eye_l, r = this.bones.eye_r;
			const mid = l && r ? l.getWorldPosition( new THREE.Vector3() ).add( r.getWorldPosition( new THREE.Vector3() ) ).multiplyScalar( 0.5 )
				: new THREE.Vector3( 0, 0.09, 0.08 ).applyMatrix4( h.matrixWorld );
			const inv = new THREE.Matrix4().compose( new THREE.Vector3().setFromMatrixPosition( h.matrixWorld ), h.getWorldQuaternion( new THREE.Quaternion() ), new THREE.Vector3( 1, 1, 1 ) ).invert();
			this.eyesLocal = mid.applyMatrix4( inv );

		}

		const q = h.getWorldQuaternion( new THREE.Quaternion() );
		return out.copy( this.eyesLocal ).applyQuaternion( q ).add( new THREE.Vector3().setFromMatrixPosition( h.matrixWorld ) );

	}

	// ---------------------------------------------------------------- control
	/**
	 * How fast the body travels, and which way relative to where it faces
	 * (radians, 0 ahead, +pi/2 to its left). Strafing twists the hips toward
	 * the step while the chest stays on the view; walking backwards plays the
	 * gait in reverse.
	 */
	setSpeed( s, dir = 0 ) {

		this.speed = s;
		this.moveDir = dir;

	}

	play( name, { fade = 0.35, then = null, root = true } = {} ) {

		const a = this.actions[ name ];
		if ( ! a ) return false;
		if ( this.overlay && this.overlay.name === name && a.isRunning() ) return true;
		const old = this.overlay;
		a.reset();
		a.setEffectiveTimeScale( 1 );
		a.setEffectiveWeight( 0 );
		a.play();
		const c = this.asset.clips[ name ];
		this.overlay = {
			name, action: a, weight: 0, target: 1, fade, then,
			root: root && c.info.kind !== 'loop' && c.rootPos ? { pos: c.rootPos.createInterpolant(), rot: c.rootRot?.createInterpolant(), last: null } : null,
		};
		if ( old && old.action !== a ) {

			old.target = 0;
			this.fading = old;

		}

		return true;

	}

	stopOverlay( fade = 0.3 ) {

		if ( ! this.overlay ) return;
		this.overlay.target = 0;
		this.overlay.fade = fade;
		this.fading = this.overlay;
		this.overlay = null;

	}

	get busy() {

		return !! this.overlay && this.overlay.target > 0 && ! this.seated;

	}

	sit() {

		this.seated = true;
		this.play( 'sit_down', { fade: 0.25, then: 'sit_idle', root: false } );

	}

	/** Already seated: no sitting-down motion (a character found in a chair). */
	sitNow() {

		this.seated = true;
		this.play( 'sit_idle', { fade: 0.05, root: false } );

	}

	stand() {

		this.seated = false;
		this.play( 'stand_up', { fade: 0.2, then: null, root: false } );

	}

	lookAt( yaw, pitch ) {

		this.look.wantYaw = THREE.MathUtils.clamp( yaw, - 1.1, 1.1 );
		this.look.wantPitch = THREE.MathUtils.clamp( pitch, - 0.6, 0.5 );

	}

	// ---------------------------------------------------------------- frame
	update( dt ) {

		// locomotion blend tree on speed
		const s = this.speed;
		const walkV = this.asset.clips.walk?.info.speed || 1.28;
		const runV = this.asset.clips.run?.info.speed || 3.9;
		let wi, ww, wr;
		if ( s < walkV ) {

			const k = THREE.MathUtils.smoothstep( s, 0.05, walkV * 0.7 );
			wi = 1 - k;
			ww = k;
			wr = 0;

		} else {

			const k = THREE.MathUtils.clamp( ( s - walkV ) / ( runV - walkV ), 0, 1 );
			wi = 0;
			ww = 1 - k;
			wr = k;

		}

		// match the cadence to the ground speed so the feet do not slide; a
		// step backwards is the gait run in reverse
		const d = this.moveDir || 0;
		const back = s > 0.05 && Math.abs( d ) > 1.75;
		const sign = back ? - 1 : 1;
		this.actions.walk.setEffectiveTimeScale( sign * THREE.MathUtils.clamp( s / walkV, 0.6, 1.6 ) );
		this.actions.run.setEffectiveTimeScale( sign * THREE.MathUtils.clamp( s / runV, 0.7, 1.3 ) );
		// hips lead into a sidestep (or a backward diagonal), at most ~55 degrees
		let twist = 0;
		if ( s > 0.05 ) twist = back ? Math.atan2( Math.sin( d - Math.PI ), Math.cos( d - Math.PI ) ) : d;
		twist = THREE.MathUtils.clamp( twist, - 0.95, 0.95 ) * Math.min( 1, s / 0.4 );
		this.twist = ( this.twist || 0 ) + ( twist - ( this.twist || 0 ) ) * ( 1 - Math.exp( - dt * 7 ) );

		// overlay (sitting, standing up, emotes)
		let ow = 0;
		for ( const o of [ this.fading, this.overlay ] ) {

			if ( ! o ) continue;
			const step = dt / Math.max( 0.01, o.fade );
			o.weight += Math.sign( o.target - o.weight ) * Math.min( step, Math.abs( o.target - o.weight ) );
			o.action.setEffectiveWeight( o.weight );
			if ( o === this.fading && o.weight <= 0 ) {

				o.action.stop();
				this.fading = null;

			}

		}

		if ( this.overlay ) {

			const o = this.overlay;
			ow = o.weight;
			const a = o.action;
			const dur = a.getClip().duration;
			if ( a.loop === THREE.LoopOnce && a.time >= dur - o.fade - 1e-3 ) {

				if ( o.then ) this.play( o.then, { fade: 0.3, root: false } );
				else if ( ! this.seated ) this.stopOverlay( o.fade );

			}

			if ( o.root && this.onRootMotion ) this.rootMotion( o, a.time );

		}

		if ( this.fading ) ow = Math.max( ow, this.fading.weight * ( this.overlay ? 0 : 1 ) );
		const base = 1 - Math.min( 1, ow );
		this.actions.idle.setEffectiveWeight( wi * base );
		this.actions.walk.setEffectiveWeight( ww * base );
		this.actions.run.setEffectiveWeight( wr * base );

		for ( const [ b, q, p ] of this.rest ) {

			b.quaternion.copy( q );
			b.position.copy( p );

		}

		this.mixer.update( dt );
		this.applyTwist();
		this.applyLook( dt );
		this.group.updateMatrixWorld( true );
		this.body.update( dt );
		this.hair?.update( dt );

	}

	rootMotion( o, t ) {

		const p = o.root.pos.evaluate( t );
		const x = p[ 0 ], z = p[ 2 ];
		let yaw = 0;
		if ( o.root.rot ) {

			// the turn relative to the Root bone's rest orientation, about model up
			const q = new THREE.Quaternion().fromArray( o.root.rot.evaluate( t ) ).multiply( this.rootRestInv );
			yaw = 2 * Math.atan2( q.y, q.w );

		}

		if ( o.root.last ) {

			const [ lx, lz, lyaw ] = o.root.last;
			// the clip's own frame turns with its yaw; express the step in the group's frame
			const c = Math.cos( this.group.rotation.y ), s = Math.sin( this.group.rotation.y );
			const dx = x - lx, dz = z - lz;
			this.onRootMotion( c * dx + s * dz, - s * dx + c * dz, yaw - lyaw );

		}

		o.root.last = [ x, z, yaw ];

	}

	/** Hips toward the step, spine back toward the view (sums to zero at the chest). */
	applyTwist() {

		const t = this.twist || 0;
		if ( Math.abs( t ) < 1e-3 || this.overlay ) return;
		this.group.updateMatrixWorld( true );
		const up = new THREE.Vector3( 0, 1, 0 );
		for ( const [ name, share ] of [ [ 'pelvis', 1 ], [ 'spine_01', - 0.35 ], [ 'spine_02', - 0.35 ], [ 'spine_03', - 0.3 ] ] ) {

			const b = this.bones[ name ];
			if ( ! b ) continue;
			const w = new THREE.Quaternion().setFromAxisAngle( up, t * share );
			const pq = b.parent.getWorldQuaternion( new THREE.Quaternion() );
			b.quaternion.premultiply( pq.clone().invert().multiply( w ).multiply( pq ) );
			b.updateMatrixWorld( true );

		}

	}

	applyLook( dt ) {

		const L = this.look;
		const k = 1 - Math.exp( - dt * 6 );
		L.yaw += ( L.wantYaw - L.yaw ) * k;
		L.pitch += ( L.wantPitch - L.pitch ) * k;
		const neck = this.bones.neck_01, head = this.bones.head;
		if ( ! neck || ! head ) return;
		this.group.updateMatrixWorld( true );
		const up = new THREE.Vector3( 0, 1, 0 );
		const right = new THREE.Vector3( 1, 0, 0 ).applyQuaternion( this.group.quaternion );
		for ( const [ b, share ] of [ [ neck, 0.4 ], [ head, 0.6 ] ] ) {

			const w = new THREE.Quaternion().setFromAxisAngle( up, L.yaw * share )
				.multiply( new THREE.Quaternion().setFromAxisAngle( right, - L.pitch * share ) );
			const pq = b.parent.getWorldQuaternion( new THREE.Quaternion() );
			const local = pq.clone().invert().multiply( w ).multiply( pq );
			b.quaternion.premultiply( local );
			b.updateMatrixWorld( true );

		}

	}

	dispose() {

		this.mixer.stopAllAction();
		this.hair?.dispose();

	}

}
