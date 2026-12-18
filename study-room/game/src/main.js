// The Study: game entry. A single-player walk through a lived-in study, as a
// motion-captured person whose body, hair and clothes move physically, in a
// room where everything light enough to move can be knocked, pushed and
// brushed against.
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { Settings } from './settings.js';
import { StudyRenderer } from './render.js';
import { Character, loadCharacterAsset, EMOTE_KEYS } from './character.js';
import { Physics } from './physics.js';

const $ = ( s ) => document.querySelector( s );
// the loader drops the dots from Blender's names ('Ottoman_01.001' is 'Ottoman_01001'); prefer the parent node
const find = ( n ) => scene.getObjectByName( n.replace( /\./g, '' ) + ( /\.\d{3}$/.test( n ) ? '' : '001' ) ) || scene.getObjectByName( n.replace( /\./g, '' ) );
const native = globalThis.studyNative || null; // present in the desktop app
const settings = new Settings();
const canvas = $( '#view' );

const state = {
	screen: 'loading', // loading | menu | settings | game
	inGame: false,
	seated: null, // a seat from seatInfo
	yaw: 0, pitch: 0,
	pos: new THREE.Vector3(),
	vel: new THREE.Vector3(),
	keys: new Set(),
	photo: false,
	frameTimes: [],
	samples: 0,
	view: 'first', // first | third
	bodyYaw: 0,
	camDist: 2.1,
	bob: 0,
};

let renderer, scene, camera, meta, studio, physics, seatInfo, charAsset, me;

// ============================================================== boot
async function boot() {

	if ( ! navigator.gpu ) return fatal( 'This game needs WebGPU. Use the desktop app, or a current Chrome, Edge or Firefox with an up-to-date graphics driver.' );
	const adapter = await navigator.gpu.requestAdapter( { powerPreference: 'high-performance' } );
	if ( ! adapter ) return fatal( 'No WebGPU adapter was found. Update your graphics driver.' );

	renderer = new THREE.WebGPURenderer( { canvas, antialias: false, powerPreference: 'high-performance', trackTimestamp: true } );
	renderer.setPixelRatio( Math.min( devicePixelRatio, 2 ) );
	renderer.setSize( innerWidth, innerHeight, false );
	renderer.toneMapping = THREE.AgXToneMapping;
	renderer.outputColorSpace = THREE.SRGBColorSpace;
	await renderer.init();
	const info = adapter.info || {};
	$( '#gpu-info' ).textContent = [ info.vendor, info.architecture, info.description ].filter( Boolean ).join( ' · ' ) || 'WebGPU';

	stage( 'Reading the room…', 0.05 );
	meta = await ( await fetch( 'assets/meta.json' ) ).json();

	scene = new THREE.Scene();
	camera = new THREE.PerspectiveCamera( 60, innerWidth / innerHeight, 0.03, 120 );
	camera.layers.enable( 0 );

	const manager = new THREE.LoadingManager();
	const draco = new DRACOLoader( manager ).setDecoderPath( 'draco/' );
	const gltfLoader = new GLTFLoader( manager ).setDRACOLoader( draco );
	globalThis.__gltfLoader = gltfLoader;
	const [ gltf, sky ] = await Promise.all( [
		gltfLoader.loadAsync( 'assets/study_room.glb', ( e ) => e.total && stage( 'Loading the study…', 0.05 + 0.75 * e.loaded / e.total ) ),
		new HDRLoader().loadAsync( `assets/${ meta.environment.file }` ),
	] );
	stage( 'Setting the light…', 0.85 );

	sky.mapping = THREE.EquirectangularReflectionMapping;
	scene.background = sky;
	scene.environment = sky;
	scene.environmentRotation.y = meta.environment.rotationY;
	scene.backgroundRotation.y = meta.environment.rotationY;
	// the HDRI lights the garden and the window view at full strength, but
	// indoors image lighting cannot be occluded by the walls in raster: keep
	// it to the share that really reaches the room through the window
	scene.environmentIntensity = meta.environment.interior ?? 0.01;
	scene.backgroundIntensity = 1.0;
	scene.add( gltf.scene );

	gltf.scene.traverse( ( o ) => {

		if ( ! o.isMesh ) return;
		const glass = /^glass/.test( o.name );
		o.castShadow = ! glass && ! /^shell|garden_ground|reveal/.test( o.name );
		o.receiveShadow = ! glass;
		if ( o.userData.visibleToShadowRays === false || glass ) o.visibleToShadowRays = false;
		if ( glass ) {

			// window panes: thin clear float glass. Almost no body colour; what
			// you see of it is its reflection, strongest at grazing angles
			const m = o.material;
			m.transparent = true;
			m.opacity = 0.06;
			m.depthWrite = false;
			m.roughness = 0.02;
			if ( 'ior' in m ) m.ior = 1.52;
			if ( 'specularIntensity' in m ) m.specularIntensity = 1;
			if ( 'transmission' in m ) m.transmission = 0; // the screen-space refraction pass cuts the panes into blocks

		}

		// a waxed oak floor: a satin sheen, not a wet mirror
		if ( o.material?.name === 'parquet' ) {

			o.material.clearcoat = 0.12;
			o.material.clearcoatRoughness = 0.35;
			o.material.roughness = Math.max( o.material.roughness, 1.15 ); // scales the worn-wax roughness map up

		}

	} );

	// lights: same physical values as the Cycles render
	const sunDir = new THREE.Vector3( ...meta.sun.direction ).normalize();
	const sun = new THREE.DirectionalLight( new THREE.Color( ...meta.sun.color ), meta.sun.intensity );
	const roomCentre = new THREE.Vector3( 0, 1.2, 0 );
	sun.position.copy( roomCentre ).addScaledVector( sunDir, - 9 );
	sun.target.position.copy( roomCentre );
	sun.shadow.camera.left = - 4;
	sun.shadow.camera.right = 4;
	sun.shadow.camera.top = 4;
	sun.shadow.camera.bottom = - 4;
	sun.shadow.camera.near = 1;
	sun.shadow.camera.far = 20;
	sun.shadow.bias = - 0.0004;
	sun.shadow.normalBias = 0.02;
	sun.shadow.radius = 3;
	scene.add( sun, sun.target );
	// raster point lights cast no shadows, so the chandelier's fabric shades
	// would not hold their light back; give them what passes the shade
	const SHADE = 0.3;
	const points = meta.points.map( ( p ) => {

		const l = new THREE.PointLight( new THREE.Color( ...p.color ), p.intensity * ( /chand/.test( p.name ) ? SHADE : 1 ), 0, 2 );
		l.position.set( ...p.position );
		l.name = p.name;
		l.userData.ptIntensity = p.intensity;
		l.radius = p.radius;
		scene.add( l );
		return l;

	} );

	// raster stand-ins for the bounce light Cycles computes: the sunlit patch
	// on the rug glowing back into the room, and the sky through the window
	// (a hemisphere light: diffuse only, so it puts no false highlight on the
	// glass, the varnish or the floor the way point-light fills did)
	const bounce = new THREE.HemisphereLight( 0xcfdcf5, 0x9a6a4c, 0.55 );
	bounce.position.set( 0, 1, 0 );
	const skyFill = new THREE.PointLight( 0xd8e4ff, 0, 0, 2 ); // kept for the renderer's light list, off
	skyFill.position.set( - 1.8, 1.7, - 0.3 );
	bounce.userData.rasterOnly = skyFill.userData.rasterOnly = true;
	scene.add( bounce, skyFill );

	studio = new StudyRenderer( renderer, scene, camera, settings, { sun, points, fill: [ bounce, skyFill ] } );
	studio.baseExposure = meta.exposure;

	// a few things were not where a person would put them
	arrange( points );

	// physics: everything light enough to move, moves
	stage( 'Setting things down…', 0.86 );
	physics = await Physics.create( scene, meta );
	const plant = find( 'anthurium_botany_01' );
	if ( plant ) physics.addPlant( plant, { stiffness: 1.1, damping: 0.16 } );
	for ( const n of [ 'fern_02', 'fern_02001', 'fern_02002' ] ) {

		const f = scene.getObjectByName( n );
		if ( f ) physics.addPlant( f, { stiffness: 1.6, damping: 0.2 } );

	}

	seatInfo = meta.seats.map( ( s ) => {

		const obj = find( s.name );
		const p = new THREE.Vector3( ...s.position );
		// chairs face the low table; remember the facing relative to the chair, so a pushed chair still works
		const table = find( 'gothic_coffee_table' );
		const to = ( table ? table.getWorldPosition( new THREE.Vector3() ) : new THREE.Vector3() ).sub( p ).setY( 0 ).normalize();
		const inv = obj ? obj.getWorldQuaternion( new THREE.Quaternion() ).invert() : new THREE.Quaternion();
		const local = obj ? p.clone().applyMatrix4( obj.matrixWorld.clone().invert() ) : p.clone();
		return { name: s.name, obj, local, facingLocal: to.applyQuaternion( inv ) };

	} );

	// the player: a motion-captured person with simulated hair, flesh and cloth
	stage( 'Waking her up…', 0.9 );
	charAsset = await loadCharacterAsset( globalThis.__gltfLoader );
	me = new Character( charAsset, { name: 'me', hairStrands: settings.get( 'hairStrands' ) } );
	scene.add( me.group );
	if ( me.hairMesh ) scene.add( me.hairMesh );
	me.onRootMotion = ( dx, dz, dyaw ) => {

		const r = physics.movePlayer( state.pos, { x: dx, z: dz }, 1 / 60 );
		state.pos.x += r.x;
		state.pos.z += r.z;
		state.bodyYaw += dyaw;

	};
	state.view = settings.get( 'view' );
	studio.beforeTrace = () => {

		me.hairMesh?.geometry.boundsTree?.refit();
		studio.structureChanged();

	};

	// spawn where the Blender camera stood
	state.pos.set( meta.camera.position[ 0 ], 0, meta.camera.position[ 2 ] );
	const tgt = new THREE.Vector3( ...meta.camera.target );
	state.yaw = Math.atan2( - ( tgt.x - meta.camera.position[ 0 ] ), - ( tgt.z - meta.camera.position[ 2 ] ) );
	state.pitch = - 0.12;
	state.bodyYaw = state.yaw;
	physics.createPlayer( state.pos );
	placeCharacter( 0 );
	me.update( 0 );
	applyFov();
	updateCamera( 0, true );

	stage( 'Compiling shaders…', 0.93 );
	studio.buildPipeline();
	await renderer.compileAsync( scene, camera );

	settings.mount( $( '#settings' ) );
	settings.addEventListener( 'change', ( e ) => {

		if ( e.detail.key === 'fov' ) applyFov();
		if ( e.detail.key === 'view' ) setView( e.detail.value );

	} );
	setView( state.view );
	wireMenu();
	wireInput();
	addEventListener( 'resize', onResize );
	onResize();
	show( 'menu' );
	renderer.setAnimationLoop( frame );

	// build the path tracer in the background so photo mode is ready when wanted
	if ( settings.get( 'renderer' ) !== 'raster' ) startTracer();

}

// ============================================================== the room, tidied
// Placement fixes made at load (the room file is built offline): the books
// stood on the floor inside the cabinet, the anthurium was the size of a
// shrub and went through two walls, and the oil lamp hung off the edge of
// the nightstand.
function arrange( points ) {

	// no chess: the set is put away
	scene.getObjectByName( 'chess_set' )?.removeFromParent();
	scene.updateMatrixWorld( true );
	const box = ( o ) => new THREE.Box3().setFromObject( o );
	// rotate an object about its own centre (world), then put its bottom at y and its centre at x, z
	const put = ( o, q, x, y, z ) => {

		const c = box( o ).getCenter( new THREE.Vector3() );
		const M = new THREE.Matrix4().makeTranslation( - c.x, - c.y, - c.z ).premultiply( new THREE.Matrix4().makeRotationFromQuaternion( q ) );
		const W = o.matrixWorld.clone().premultiply( M );
		const parentInv = o.parent.matrixWorld.clone().invert();
		W.premultiply( parentInv ).decompose( o.position, o.quaternion, o.scale );
		o.updateMatrixWorld( true );
		const b = box( o );
		const bc = b.getCenter( new THREE.Vector3() );
		const d = new THREE.Vector3( x - bc.x, y - b.min.y, z - bc.z );
		o.position.add( d.applyQuaternion( o.parent.getWorldQuaternion( new THREE.Quaternion() ).invert() ) );
		o.updateMatrixWorld( true );

	};

	const Y90 = new THREE.Quaternion().setFromAxisAngle( new THREE.Vector3( 0, 1, 0 ), Math.PI / 2 );
	const FLAT = new THREE.Quaternion().setFromAxisAngle( new THREE.Vector3( 1, 0, 0 ), Math.PI / 2 );
	const books = [];
	scene.getObjectByName( 'book_encyclopedia_set_01' )?.traverse( ( o ) => {

		if ( /_book\d+$/.test( o.name ) ) books.push( o );

	} );
	const console_ = find( 'ClassicConsole_01' );
	const night = find( 'ClassicNightstand_01' );
	const ottoman = find( 'Ottoman_01' );
	if ( books.length && console_ && night && ottoman ) {

		const top = box( console_ ).max.y;
		// a row of spines on the console, between the candlesticks and the clock
		let x = 0.07;
		let i = 0;
		for ( ; i < books.length && x < 0.4; i ++ ) {

			const b = books[ i ];
			put( b, Y90, 0, top + 0.001, - 1.96 );
			const t = box( b ).getSize( new THREE.Vector3() ).x;
			put( b, new THREE.Quaternion(), x + t / 2, top + 0.001, - 1.96 );
			x += t + 0.002;

		}

		// a stack on the nightstand, beside the lamp
		const nt = box( night ).max.y;
		let y = nt + 0.001;
		for ( let k = 0; k < 3 && i < books.length; k ++, i ++ ) {

			const b = books[ i ];
			const turn = new THREE.Quaternion().setFromAxisAngle( new THREE.Vector3( 0, 1, 0 ), ( k - 1 ) * 0.12 ).multiply( FLAT );
			put( b, turn, - 2.2, y, - 0.6 );
			y = box( b ).max.y + 0.001;

		}

		// two left open on the ottoman
		const ot = box( ottoman ).max.y;
		for ( let k = 0; k < 2 && i < books.length; k ++, i ++ ) {

			const b = books[ i ];
			put( b, new THREE.Quaternion().setFromAxisAngle( new THREE.Vector3( 0, 1, 0 ), 0.5 + k * 0.9 ).multiply( FLAT ), - 0.55 + k * 0.22, ot + 0.001, 1.45 - k * 0.12 );

		}

		for ( ; i < books.length; i ++ ) books[ i ].removeFromParent(); // the rest are away on a shelf

	}

	// the anthurium: a real house plant's size, standing in its pot
	const plant = find( 'anthurium_botany_01' );
	const vase = find( 'ceramic_vase_03' );
	if ( plant && vase ) {

		const vb = box( vase );
		const shift = new THREE.Vector3( 0, 0, 0.08 ); // off the back wall
		vase.position.add( shift );
		vase.updateMatrixWorld( true );
		const pb = box( plant );
		const anchor = new THREE.Vector3( ( vb.min.x + vb.max.x ) / 2 + shift.x, pb.min.y, ( vb.min.z + vb.max.z ) / 2 + shift.z );
		const k = 0.5;
		plant.scale.multiplyScalar( k );
		plant.updateMatrixWorld( true );
		const nb = box( plant );
		plant.position.add( new THREE.Vector3( anchor.x - ( nb.min.x + nb.max.x ) / 2, vb.max.y - 0.07 - nb.min.y, anchor.z - ( nb.min.z + nb.max.z ) / 2 ) );
		plant.updateMatrixWorld( true );

	}

	// the oil lamp: back on the nightstand, with its flame
	const lamp = find( 'vintage_oil_lamp' );
	if ( lamp && night ) {

		const lb = box( lamp ).getCenter( new THREE.Vector3() );
		const nb = box( night );
		const d = new THREE.Vector3( ( nb.min.x + nb.max.x ) / 2 + 0.02 - lb.x, 0, nb.min.z + 0.17 - lb.z );
		lamp.position.add( d );
		lamp.updateMatrixWorld( true );
		for ( const l of points ) if ( l.name === 'lamp_flame' ) l.position.add( d );

	}

}

function startTracer() {

	studio.initTracer( ( e ) => {

		if ( e.stage === 'rendering' && e.samples ) state.samples = e.samples.min ?? e.samples.avg ?? state.samples;

	} );

}

function stage( text, f ) {

	$( '#load-stage' ).textContent = text;
	$( '#load-bar' ).style.width = `${ Math.round( f * 100 ) }%`;

}

function fatal( msg ) {

	$( '#fatal-msg' ).textContent = msg;
	show( 'fatal' );

}

function show( name ) {

	state.screen = name;
	for ( const id of [ 'loading', 'menu', 'settings', 'fatal' ] ) $( `#${ id }` ).classList.toggle( 'hidden', id !== name );
	$( '#hud' ).classList.toggle( 'hidden', name !== 'game' );
	if ( name !== 'game' && document.pointerLockElement ) document.exitPointerLock();

}


// ============================================================== menu
function wireMenu() {

	if ( ! native ) $( '#quit-btn' ).classList.add( 'hidden' );
	$( '#menu' ).addEventListener( 'click', ( e ) => {

		const act = e.target.dataset?.act;
		if ( ! act ) return;
		if ( act === 'settings' ) return show( 'settings' );
		if ( act === 'quit' ) return native?.quit();
		if ( act === 'play' ) {

			state.inGame = true;
			$( '#menu [data-act=play]' ).textContent = 'Resume';
			resume();

		}

	} );
	$( '#settings-close' ).addEventListener( 'click', () => show( state.inGame ? 'game' : 'menu' ) );

}

function resume() {

	show( 'game' );
	canvas.requestPointerLock?.();

}

const angleDelta = ( a, b ) => Math.atan2( Math.sin( b - a ), Math.cos( b - a ) );

function setView( v ) {

	state.view = v === 'third' ? 'third' : 'first';
	me.setFirstPerson( state.view === 'first' );

}

// ============================================================== input & movement
function wireInput() {

	addEventListener( 'keydown', ( e ) => {

		if ( state.screen !== 'game' ) {

			if ( e.code === 'Escape' && state.screen === 'settings' ) show( state.inGame ? 'game' : 'menu' );
			return;

		}

		state.keys.add( e.code );
		if ( e.code === 'Escape' ) {

			state.photo = false;
			studio.photoMode = false;
			show( 'menu' );

		}

		if ( e.code === 'KeyE' ) toggleSeat();
		if ( e.code === 'KeyV' ) settings.set( 'view', state.view === 'third' ? 'first' : 'third' );
		if ( e.code === 'KeyG' ) toggleEmotes();
		const digit = /^Digit([1-9])$/.exec( e.code );
		if ( digit && ! state.seated ) emote( EMOTE_KEYS[ Number( digit[ 1 ] ) - 1 ] );
		if ( e.code === 'KeyP' ) togglePhoto();

	} );
	addEventListener( 'keyup', ( e ) => state.keys.delete( e.code ) );
	addEventListener( 'blur', () => state.keys.clear() );
	canvas.addEventListener( 'click', () => {

		if ( state.screen === 'game' && ! document.pointerLockElement ) canvas.requestPointerLock?.();

	} );
	addEventListener( 'mousemove', ( e ) => {

		if ( document.pointerLockElement !== canvas ) return;
		const k = 0.0022 * settings.get( 'sensitivity' );
		state.yaw -= e.movementX * k;
		state.pitch -= e.movementY * k * ( settings.get( 'invertY' ) ? - 1 : 1 );
		state.pitch = Math.max( - 1.5, Math.min( 1.4, state.pitch ) );

	} );
	addEventListener( 'wheel', ( e ) => {

		if ( state.screen === 'game' && state.view === 'third' ) state.camDist = Math.max( 0.9, Math.min( 3.5, state.camDist * ( 1 + Math.sign( e.deltaY ) * 0.1 ) ) );

	} );

}

const _hitDir = new THREE.Vector3();
function move( dt ) {

	if ( state.seated || state.photo ) {

		me.setSpeed( 0 );
		state.vel.set( 0, 0, 0 );
		return false;

	}

	const k = state.keys;
	const f = ( k.has( 'KeyW' ) || k.has( 'ArrowUp' ) ? 1 : 0 ) - ( k.has( 'KeyS' ) || k.has( 'ArrowDown' ) ? 1 : 0 );
	const s = ( k.has( 'KeyD' ) || k.has( 'ArrowRight' ) ? 1 : 0 ) - ( k.has( 'KeyA' ) || k.has( 'ArrowLeft' ) ? 1 : 0 );
	// Shift runs (forwards only, as people do), Ctrl or Alt creeps
	const run = ( k.has( 'ShiftLeft' ) || k.has( 'ShiftRight' ) ) && f > 0;
	const creep = k.has( 'ControlLeft' ) || k.has( 'AltLeft' );
	let speed = settings.get( 'walkSpeed' ) * ( run ? 2.3 : creep ? 0.45 : 1 );
	if ( f < 0 ) speed *= 0.6; // stepping backwards is slower
	if ( ( f || s ) && me.busy ) me.stopOverlay( 0.25 );
	const fwd = new THREE.Vector3( - Math.sin( state.yaw ), 0, - Math.cos( state.yaw ) );
	const right = new THREE.Vector3( - fwd.z, 0, fwd.x );
	const wish = fwd.multiplyScalar( f ).add( right.multiplyScalar( s ) );
	if ( wish.lengthSq() > 0 ) wish.normalize().multiplyScalar( speed );
	// a body speeds up over a couple of steps and stops within one
	state.vel.lerp( wish, 1 - Math.exp( - dt * ( wish.lengthSq() > 0 ? 5 : 8 ) ) );

	const r = physics.movePlayer( state.pos, { x: state.vel.x * dt, z: state.vel.z * dt }, dt );
	state.pos.x += r.x;
	state.pos.z += r.z;
	// what we walked into, and how hard
	for ( const h of r.hits ) {

		const into = h.speed;
		if ( into > 0.25 ) {

			// a low edge (the coffee table at the shins) trips the body forward over
			// it; a tall thing (a cabinet, a wall) stops the chest and rocks it back
			const low = h.point.y < 0.8;
			_hitDir.copy( h.normal ).multiplyScalar( low ? - 1 : 1 );
			const light = h.mass < 30 ? Math.min( 1, h.mass / 30 ) : 1; // a light thing gives way
			me.body.hit( _hitDir, into * ( 0.35 + 0.65 * light ) );

		}

		// stop the part of our velocity that went into it (a heavy thing does not move)
		const vn = state.vel.x * h.normal.x + state.vel.z * h.normal.z;
		if ( vn < 0 ) {

			// a body leans into what it shoves: a chair gives, a table barely does
			const keep = h.mass < Infinity ? Math.min( 0.6, 4 / h.mass ) : 0;
			state.vel.x -= h.normal.x * vn * ( 1 - keep );
			state.vel.z -= h.normal.z * vn * ( 1 - keep );

		}

	}

	const v = state.vel.length();
	const moving = v > 0.05;
	if ( moving ) state.bob += dt * v * 5.2;
	// which way the body faces: the view in first person (hips twist into a
	// sidestep); in third person it turns toward the walk, at a human rate
	if ( state.view === 'first' ) state.bodyYaw += angleDelta( state.bodyYaw, state.yaw ) * ( 1 - Math.exp( - dt * 14 ) );
	else if ( v > 0.2 ) {

		const face = Math.atan2( - state.vel.x, - state.vel.z );
		const d = angleDelta( state.bodyYaw, face );
		state.bodyYaw += Math.sign( d ) * Math.min( Math.abs( d ), dt * 5.5, Math.abs( d ) * ( 1 - Math.exp( - dt * 9 ) ) );

	}

	// direction of travel relative to the body, for the hip twist / backward gait
	const dir = v > 0.05 ? angleDelta( state.bodyYaw, Math.atan2( - state.vel.x, - state.vel.z ) ) : 0;
	me.setSpeed( v, dir );
	return moving;

}

// limbs against what they cannot move: elbows off the table edge, knees off the
// chair, hands off the cabinet doors. Pushes go to the body, which bends the
// joint above (shoulder for the elbow, elbow for the hand, hip for the knee).
const LIMBS = [ [ 'lowerarm_l', 0.05 ], [ 'lowerarm_r', 0.05 ], [ 'hand_l', 0.05 ], [ 'hand_r', 0.05 ], [ 'calf_l', 0.06 ], [ 'calf_r', 0.06 ] ];
const _lp = new THREE.Vector3();
function limbContacts() {

	if ( state.seated ) return;
	for ( const [ name, r ] of LIMBS ) {

		const b = me.bones[ name ];
		if ( ! b ) continue;
		b.getWorldPosition( _lp );
		const push = physics.pushOut( _lp, r );
		if ( push ) me.body.contact( name, push );

	}

}

// who brushes the plants: the body (three spheres up the capsule) and the hands
const touch = { last: {}, list: [] };
function touchers( dt ) {

	const L = touch.list;
	L.length = 0;
	const add = ( key, p, r ) => {

		const prev = touch.last[ key ] || p.clone();
		const v = dt > 0 ? p.clone().sub( prev ).divideScalar( dt ) : new THREE.Vector3();
		touch.last[ key ] = p.clone();
		L.push( { p: p.clone(), r, v } );

	};

	if ( ! me.group.visible && state.view === 'third' ) return L;
	for ( const [ i, y ] of [ 0.35, 0.95, 1.4 ].entries() ) add( 'c' + i, new THREE.Vector3( state.pos.x, y, state.pos.z ), 0.2 );
	for ( const n of [ 'hand_l', 'hand_r', 'foot_l', 'foot_r' ] ) if ( me.bones[ n ] ) add( n, me.bones[ n ].getWorldPosition( new THREE.Vector3() ), 0.06 );
	return L;

}

function updateCamera( dt, snap = false ) {

	const k = snap ? 1 : 1 - Math.exp( - dt * 18 );
	if ( state.view === 'first' ) {

		// your eyes, where your head really is: you see your own body, arms and
		// legs; the head itself is folded away so it does not fill the view
		const eye = me.eyePosition( new THREE.Vector3() );
		// over the chest, not wherever the head has nodded to: eyes sit about
		// 13 cm ahead of the breastbone, so looking down you see your own body
		const chest = ( me.bones.spine_03 || me.bones.pelvis ).getWorldPosition( new THREE.Vector3() );
		const bf = new THREE.Vector3( - Math.sin( state.bodyYaw ), 0, - Math.cos( state.bodyYaw ) );
		const over = new THREE.Vector3( chest.x, 0, chest.z ).addScaledVector( bf, 0.13 );
		const lean = Math.min( 1, Math.max( 0, state.pitch * - 1.2 ) ); // looking down: fully over the chest
		eye.x += ( over.x - eye.x ) * ( 0.5 + 0.5 * lean );
		eye.z += ( over.z - eye.z ) * ( 0.5 + 0.5 * lean );
		if ( snap || ! updateCamera.init ) camera.position.copy( eye );
		else camera.position.lerp( eye, k ); // mocap heads shake; the eyes stabilise the image, as ours do
		updateCamera.init = true;
		camera.rotation.set( state.pitch, state.yaw, 0, 'YXZ' );
		return;

	}

	// third person: orbit behind the shoulder, pulled in by the walls
	const head = new THREE.Vector3( state.pos.x, state.seated ? 1.1 : 1.52, state.pos.z );
	if ( state.seated ) head.copy( me.group.position ).setY( 1.1 );
	const dir = new THREE.Vector3( 0, 0, 1 ).applyEuler( new THREE.Euler( state.pitch, state.yaw, 0, 'YXZ' ) );
	const shoulder = new THREE.Vector3( Math.cos( state.yaw ), 0, - Math.sin( state.yaw ) ).multiplyScalar( 0.32 );
	let dist = state.camDist;
	const b = meta.walkBounds;
	const lo = new THREE.Vector3( b.min[ 0 ] - 0.05, 0.25, b.min[ 2 ] - 0.05 ), hi = new THREE.Vector3( b.max[ 0 ] + 0.05, 2.9, b.max[ 2 ] + 0.05 );
	for ( let i = 0; i < 12; i ++ ) {

		const p = head.clone().add( shoulder ).addScaledVector( dir, dist );
		if ( p.x > lo.x && p.x < hi.x && p.z > lo.z && p.z < hi.z && p.y > lo.y && p.y < hi.y ) break;
		dist *= 0.85;

	}

	const want = head.clone().add( shoulder ).addScaledVector( dir, dist );
	if ( snap ) camera.position.copy( want );
	else camera.position.lerp( want, 1 - Math.exp( - dt * 14 ) );
	camera.rotation.set( state.pitch, state.yaw, 0, 'YXZ' );

}

function applyFov() {

	const h = THREE.MathUtils.degToRad( settings.get( 'fov' ) );
	camera.aspect = innerWidth / innerHeight;
	camera.fov = THREE.MathUtils.radToDeg( 2 * Math.atan( Math.tan( h / 2 ) / camera.aspect ) );
	camera.near = 0.03;
	camera.updateProjectionMatrix();

}

function onResize() {

	renderer.setSize( innerWidth, innerHeight, false );
	applyFov();
	studio.dirty.pipeline = true;

}

// ============================================================== chairs
function seatWorld( s ) {

	const pos = s.obj ? s.local.clone().applyMatrix4( s.obj.matrixWorld ) : s.local.clone();
	const facing = s.obj ? s.facingLocal.clone().applyQuaternion( s.obj.getWorldQuaternion( new THREE.Quaternion() ) ).setY( 0 ).normalize() : s.facingLocal.clone();
	return { pos: pos.setY( 0 ), facing };

}

function nearestSeat() {

	let best = null;
	for ( const s of seatInfo ) {

		const w = seatWorld( s );
		const d = w.pos.distanceTo( new THREE.Vector3( state.pos.x, 0, state.pos.z ) );
		if ( d < 1.3 && ( ! best || d < best.d ) ) best = { s, d };

	}

	return best?.s || null;

}

function toggleSeat() {

	if ( state.seated ) return standUp();
	const s = nearestSeat();
	if ( ! s ) return;
	state.seated = s;
	state.vel.set( 0, 0, 0 );
	me.sit();

}

function standUp() {

	const w = seatWorld( state.seated );
	state.seated = null;
	me.stand();
	// rise where the chair is, then step clear of it
	state.pos.copy( w.pos ).addScaledVector( w.facing, 0.45 );
	physics.placePlayer( state.pos );
	state.bodyYaw = Math.atan2( - w.facing.x, - w.facing.z );

}

// the seated mocap was taken on a higher chair than these
const SEAT_DROP = - 0.07;
function seatPose( dt ) {

	const w = seatWorld( state.seated );
	const g = me.group;
	const want = w.pos.clone().addScaledVector( w.facing, - 0.06 );
	want.y = SEAT_DROP;
	g.position.lerp( want, 1 - Math.exp( - dt * 6 ) );
	const ry = Math.atan2( w.facing.x, w.facing.z );
	g.rotation.y += angleDelta( g.rotation.y, ry ) * ( 1 - Math.exp( - dt * 6 ) );
	state.bodyYaw = g.rotation.y - Math.PI;

}

function flash( text, ms = 2200 ) {

	const p = $( '#prompt' );
	p.textContent = text;
	p.dataset.flash = '1';
	clearTimeout( flash.t );
	flash.t = setTimeout( () => {

		p.textContent = '';
		delete p.dataset.flash;

	}, ms );

}

// ---- motion-captured moves
function emote( name ) {

	if ( ! name || state.seated || ! me.actions[ name ] ) return;
	state.vel.set( 0, 0, 0 );
	me.play( name, { fade: 0.3 } );
	$( '#emotes' ).classList.add( 'hidden' );

}

function toggleEmotes() {

	const panel = $( '#emotes' );
	if ( ! panel.dataset.built ) {

		panel.dataset.built = '1';
		const skip = new Set( [ 'idle', 'walk', 'run', 'sit_down', 'sit_idle', 'stand_up' ] );
		const names = Object.keys( charAsset.clips ).filter( ( n ) => ! skip.has( n ) ).sort();
		for ( const n of names ) {

			const b = document.createElement( 'button' );
			const key = EMOTE_KEYS.indexOf( n );
			b.textContent = ( key >= 0 ? `${ key + 1 }  ` : '' ) + n.replace( /_/g, ' ' );
			b.title = `CMU motion capture, trial ${ charAsset.clips[ n ].info.trial }`;
			b.addEventListener( 'click', () => {

				emote( n );
				canvas.requestPointerLock?.();

			} );
			panel.querySelector( '.list' ).appendChild( b );

		}

	}

	const open = panel.classList.toggle( 'hidden' ) === false;
	if ( open ) document.exitPointerLock?.();
	else canvas.requestPointerLock?.();

}

function togglePhoto() {

	state.photo = ! state.photo;
	studio.photoMode = state.photo;
	if ( state.photo && ! studio.tracer ) startTracer();
	$( '#photo-badge' ).classList.toggle( 'hidden', ! state.photo );
	for ( const id of [ '#crosshair', '#stats', '#prompt' ] ) $( id ).style.visibility = state.photo ? 'hidden' : '';

}

// ============================================================== frame
function placeCharacter( dt ) {

	if ( state.seated ) return seatPose( dt );
	me.group.position.set( state.pos.x, 0, state.pos.z );
	me.group.rotation.y = state.bodyYaw + Math.PI;

}

function updateMe( dt ) {

	placeCharacter( dt );
	me.setVisible( true );
	// head and eyes follow the view; in first person the whole view is the head
	me.lookAt( angleDelta( state.bodyYaw, state.yaw ), state.pitch * 0.8 );
	const pa = THREE.MathUtils.degToRad( camera.fov ) / innerHeight;
	me.hair?.setViewer( camera, pa );
	limbContacts();
	// time stops for the path tracer: it is tracing a still of this pose
	me.update( studio.mode === 'path' ? 0 : dt );

}

let last = performance.now();
let lastDrawn = 0;
const hooks = { frames: globalThis.__studyFrames ?? - 1, dt: 0 }; // test harness: >= 0 renders that many frames then holds; dt > 0 fixes the step
function frame() {

	if ( hooks.frames === 0 ) return;
	if ( hooks.frames > 0 ) hooks.frames --;
	const now = performance.now();
	const cap = settings.get( 'fpsCap' );
	if ( cap && now - lastDrawn < 1000 / cap - 1 ) return;
	lastDrawn = now;
	const dt = hooks.dt || Math.min( 0.05, ( now - last ) / 1000 );
	last = now;

	let moving = false;
	if ( state.screen === 'game' ) {

		moving = move( dt );
		if ( ! state.photo ) {

			const s = state.seated ? null : nearestSeat();
			const p = $( '#prompt' );
			if ( ! p.dataset.flash ) p.textContent = state.seated ? 'E  Stand up' : s ? 'E  Sit down' : '';

		}

	} else if ( state.screen === 'menu' && ! state.inGame ) {

		// slow drift behind the menu
		state.yaw += Math.sin( now / 9000 ) * 0.00025;
		moving = true;

	}

	updateMe( dt );
	physics.driveLimbs( me.bones );
	if ( physics.update( studio.mode === 'path' ? 0 : dt, touchers( dt ) ) ) {

		moving = true;
		studio.transformsChanged();

	}

	// something knocked hard enough to hear: if it was near you, you flinch
	for ( const e of physics.events ) if ( e.strength > 0.6 && e.at.distanceTo( camera.position ) < 1.6 ) me.body.hit( new THREE.Vector3(), 1 + e.strength );
	const prevQ = camera.quaternion.clone();
	const prevP = camera.position.clone();
	if ( ! hooks.freeCam ) updateCamera( dt );
	moving = moving || prevQ.angleTo( camera.quaternion ) > 1e-4 || prevP.distanceToSquared( camera.position ) > 1e-8;
	studio.render( dt, moving );

	// stats
	state.frameTimes.push( dt );
	if ( state.frameTimes.length > 60 ) state.frameTimes.shift();
	if ( settings.get( 'showStats' ) && state.screen === 'game' ) {

		const avg = state.frameTimes.reduce( ( a, b ) => a + b, 0 ) / state.frameTimes.length;
		const size = renderer.getDrawingBufferSize( new THREE.Vector2() );
		$( '#stats' ).textContent = [
			`${ ( 1 / avg ).toFixed( 0 ) } fps  ${ ( avg * 1000 ).toFixed( 1 ) } ms`,
			`${ studio.mode === 'path' ? `path traced · ${ state.samples } spp` : 'raster' }  ${ size.x }×${ size.y }`,
			studio.pipelineError ? `post fx off: ${ studio.pipelineError.slice( 0, 60 ) }` : '',
			studio.tracerError ? `path tracer off: ${ studio.tracerError.slice( 0, 60 ) }` : '',
		].filter( Boolean ).join( '\n' );

	} else $( '#stats' ).textContent = '';
	if ( state.photo ) $( '#spp' ).textContent = `${ state.samples } spp`;

}

// test hooks (used by the automated screenshot audit)
globalThis.__study = { hooks, state, settings, get studio() {

	return studio;

}, get camera() {

	return camera;

}, get physics() {

	return physics;

}, get me() {

	return me;

}, get scene() {

	return scene;

}, show, togglePhoto, resume, toggleSeat, setView, updateCamera };

boot().catch( ( err ) => {

	console.error( err );
	fatal( err.message );

} );
