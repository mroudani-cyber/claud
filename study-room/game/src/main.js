// The Study: game entry.
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { Settings } from './settings.js';
import { StudyRenderer } from './render.js';
import { ChessBoard } from './board.js';
import { Character, loadCharacterAsset, EMOTE_KEYS } from './character.js';

const $ = ( s ) => document.querySelector( s );
const native = globalThis.studyNative || null; // present in the desktop app
const settings = new Settings();
const canvas = $( '#view' );
const overlay = $( '#overlay' );

const state = {
	screen: 'loading', // loading | menu | settings | game
	inGame: false,
	seated: null, // 'w' | 'b'
	selected: null,
	yaw: 0, pitch: 0,
	pos: new THREE.Vector3(),
	vel: new THREE.Vector3(),
	keys: new Set(),
	bob: 0,
	photo: false,
	rivalSeat: 'b', // the computer waits in this chair while you walk about
	thinking: false,
	frameTimes: [],
	samples: 0,
	view: 'third', // third | first
	bodyYaw: 0,
	camDist: 2.1,
};

let renderer, scene, camera, meta, studio, board, seatInfo, charAsset, me, rival, engine;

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

			const m = o.material;
			m.transparent = true;
			m.opacity = 0.12;
			m.depthWrite = false;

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
		l.userData.ptIntensity = p.intensity;
		l.radius = p.radius;
		scene.add( l );
		return l;

	} );

	// raster stand-ins for the bounce light Cycles computes: the sunlit patch
	// on the rug glowing back into the room, and the sky through the window
	const bounce = new THREE.PointLight( 0xffb08a, 3.0, 0, 2 );
	bounce.position.set( - 0.3, 0.5, - 0.1 );
	const skyFill = new THREE.PointLight( 0xd8e4ff, 2.4, 0, 2 );
	skyFill.position.set( - 1.8, 1.7, - 0.3 );
	bounce.userData.rasterOnly = skyFill.userData.rasterOnly = true;
	scene.add( bounce, skyFill );

	studio = new StudyRenderer( renderer, scene, camera, settings, { sun, points, fill: [ bounce, skyFill ] } );
	studio.baseExposure = meta.exposure;

	// chess
	const chessRoot = scene.getObjectByName( 'chess_set' ) || scene;
	board = new ChessBoard( chessRoot );
	board.onTransforms = () => studio.transformsChanged();
	board.onStructureChange = () => studio.structureChanged();
	seatInfo = meta.seats.map( ( s ) => {

		const p = new THREE.Vector3( ...s.position );
		const side = p.clone().sub( board.centre ).dot( board.forward ) < 0 ? 'w' : 'b';
		return { ...s, pos: p, color: side };

	} );

	// the player: a motion-captured person with simulated hair
	stage( 'Dressing the players…', 0.88 );
	charAsset = await loadCharacterAsset( globalThis.__gltfLoader );
	me = new Character( charAsset, { name: 'me', hairStrands: settings.get( 'hairStrands' ) } );
	scene.add( me.group );
	if ( me.hairMesh ) scene.add( me.hairMesh );
	me.onRootMotion = ( dx, dz, dyaw ) => {

		state.pos.x += dx;
		state.pos.z += dz;
		state.bodyYaw += dyaw;
		collideBody();

	};
	state.view = settings.get( 'view' );
	// your opponent, already at the board: darker, longer hair
	rival = new Character( charAsset, { name: 'opponent', hairStrands: Math.min( 6000, settings.get( 'hairStrands' ) ), hairColor: 0x1c130d, hairLength: 0.5 } );
	scene.add( rival.group );
	if ( rival.hairMesh ) scene.add( rival.hairMesh );
	rival.sitNow();
	studio.beforeTrace = () => {

		for ( const ch of [ me, rival ] ) ch.hairMesh?.geometry.boundsTree?.refit();
		studio.structureChanged();

	};

	// the computer's chess, thinking in its own thread
	engine = new Worker( 'engine.js', { type: 'module' } );
	engine.onmessage = onEngineMove;
	engine.onerror = ( e ) => {

		console.error( e );
		state.thinking = false;
		flash( 'The computer could not move.' );

	};
	restoreGame();

	// spawn where the Blender camera stood
	state.pos.set( meta.camera.position[ 0 ], 0, meta.camera.position[ 2 ] );
	const tgt = new THREE.Vector3( ...meta.camera.target );
	state.yaw = Math.atan2( - ( tgt.x - meta.camera.position[ 0 ] ), - ( tgt.z - meta.camera.position[ 2 ] ) );
	state.pitch = - 0.12;
	state.bodyYaw = state.yaw;
	placeCharacter( me, 0 );
	applyFov();
	updateCamera( 0 );

	stage( 'Compiling shaders…', 0.92 );
	studio.buildPipeline();
	await renderer.compileAsync( scene, camera );

	settings.mount( $( '#settings' ) );
	settings.addEventListener( 'change', ( e ) => {

		if ( e.detail.key === 'fov' ) applyFov();

	} );
	wireMenu();
	wireInput();
	addEventListener( 'resize', onResize );
	onResize();
	show( 'menu' );
	renderer.setAnimationLoop( frame );

	// build the path tracer in the background so photo mode is ready when wanted
	if ( settings.get( 'renderer' ) !== 'raster' ) startTracer();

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

		if ( act === 'new' ) {

			newGame();
			state.inGame = true;
			resume();

		}

	} );
	$( '#settings-close' ).addEventListener( 'click', () => show( state.inGame ? 'game' : 'menu' ) );
	$( '#promo' ).addEventListener( 'click', ( e ) => {

		if ( e.target.dataset.p && state.pendingPromo ) {

			const p = state.pendingPromo;
			const mv = board.legalTargets( p.from ).find( ( m ) => m.to === p.to && m.promotion === e.target.dataset.p );
			deselect();
			if ( mv ) playMove( mv );

		}

	} );
	settings.addEventListener( 'change', ( e ) => {

		if ( e.detail.key === 'aiLevel' ) {

			updateStatus();
			maybeComputerMove();

		}

	} );

}

function resume() {

	show( 'game' );
	if ( ! state.seated ) canvas.requestPointerLock?.();

}

// ============================================================== the opponent
const other = ( c ) => ( c === 'w' ? 'b' : 'w' );
const rivalColor = () => ( state.seated ? other( state.seated ) : state.rivalSeat );

function updateRival( dt ) {

	const color = rivalColor();
	const seat = seatInfo.find( ( s ) => s.color === color );
	const g = rival.group;
	if ( rival.chair !== color ) {

		// change chairs between frames: you never see the walk round the table
		rival.chair = color;
		state.rivalSeat = color;
		const toBoard = board.centre.clone().sub( seat.pos ).setY( 0 ).normalize();
		g.position.copy( seat.pos ).addScaledVector( toBoard, - 0.06 ).setY( SEAT_DROP );
		g.rotation.y = Math.atan2( toBoard.x, toBoard.z );
		g.updateMatrixWorld( true );
		rival.sitNow();
		rival.hair?.reset();

	}

	seatPose( rival, seat, dt );
	const t = performance.now() / 1000;
	if ( state.thinking ) {

		// studies the board, eyes moving over it
		rival.lookAt( Math.sin( t * 0.7 ) * 0.25, - 0.5 + Math.sin( t * 0.43 ) * 0.06 );

	} else if ( state.inGame && ! state.photo ) {

		// otherwise watches you, now and then glancing back at the board
		const head = g.position.clone().setY( 1.25 );
		const d = camera.position.clone().sub( head );
		const glance = Math.sin( t * 0.21 ) > 0.55;
		const yaw = angleDelta( g.rotation.y - Math.PI, Math.atan2( - d.x, - d.z ) );
		const pitch = Math.atan2( d.y, Math.hypot( d.x, d.z ) );
		if ( glance || Math.abs( yaw ) > 1.3 ) rival.lookAt( 0, - 0.45 );
		else rival.lookAt( yaw, pitch );

	}

	const pa = THREE.MathUtils.degToRad( camera.fov ) / innerHeight;
	rival.hair?.setViewer( camera, pa );
	rival.update( studio.mode === 'path' ? 0 : dt );

}

// ---- the game itself
const SAVE = 'the-study-game-v1';

function saveGame() {

	try {

		localStorage.setItem( SAVE, JSON.stringify( board.chess.history( { verbose: true } ).map( ( m ) => ( { from: m.from, to: m.to, promotion: m.promotion, flags: m.flags } ) ) ) );

	} catch { /* private mode */ }

}

function restoreGame() {

	try {

		const h = JSON.parse( localStorage.getItem( SAVE ) || 'null' );
		if ( Array.isArray( h ) && h.length ) board.loadHistory( h );

	} catch {

		board.reset( false );

	}

	updateStatus();

}

function newGame() {

	deselect();
	state.thinking = false;
	state.engineId = ( state.engineId || 0 ) + 1; // drop any answer still coming
	board.reset( true );
	saveGame();
	updateStatus();
	flash( 'New game.' );
	maybeComputerMove();

}

function playMove( mv ) {

	deselect();
	board.applyMove( mv );
	saveGame();
	updateStatus();
	if ( board.chess.isGameOver() ) gameOver();
	else maybeComputerMove();

}

function gameOver() {

	const c = board.chess;
	let text = board.status();
	if ( c.isCheckmate() ) text = c.turn() === state.seated ? 'Checkmate. The computer wins.' : state.seated ? 'Checkmate. You win!' : text;
	flash( `${ text }  Shift+R for a new game.`, 6000 );

}

// the computer moves when it is its turn and you are sitting across from it
function maybeComputerMove() {

	if ( ! state.seated || state.thinking ) return;
	const c = board.chess;
	if ( c.isGameOver() || c.turn() !== rivalColor() ) return;
	state.thinking = true;
	state.engineId = ( state.engineId || 0 ) + 1;
	state.thinkStart = performance.now();
	updateStatus();
	engine.postMessage( { id: state.engineId, fen: c.fen(), level: settings.get( 'aiLevel' ) } );

}

function onEngineMove( e ) {

	const { id, move, error } = e.data;
	if ( id !== state.engineId ) return;
	if ( error || ! move ) {

		state.thinking = false;
		if ( error ) flash( `The computer could not move: ${ error }` );
		return;

	}

	// a person takes a moment, even when the answer is obvious
	const wait = Math.max( 0, 900 - ( performance.now() - state.thinkStart ) );
	setTimeout( () => {

		if ( id !== state.engineId ) return;
		state.thinking = false;
		const c = board.chess;
		if ( c.turn() !== rivalColor() ) return updateStatus();
		const mv = board.legalTargets( move.from ).find( ( m ) => m.to === move.to && ( ! m.promotion || m.promotion === ( move.promotion || 'q' ) ) );
		if ( mv ) playMove( mv );
		else updateStatus();

	}, wait );

}

// stand a character on the floor at the player's spot, facing its body yaw
function placeCharacter( ch, dt ) {

	ch.group.position.set( state.pos.x, 0, state.pos.z );
	ch.group.rotation.y = state.bodyYaw + Math.PI;

}

// sit a character in a chair, facing the board
function seatPose( ch, seat, dt ) {

	const g = ch.group;
	const toBoard = board.centre.clone().sub( seat.pos ).setY( 0 ).normalize();
	const want = seat.pos.clone().addScaledVector( toBoard, - 0.06 );
	want.y = SEAT_DROP;
	g.position.lerp( want, 1 - Math.exp( - dt * 6 ) );
	const ry = Math.atan2( toBoard.x, toBoard.z );
	g.rotation.y += angleDelta( g.rotation.y, ry ) * ( 1 - Math.exp( - dt * 6 ) );
	ch.lookAt( 0, - 0.45 );

}

// the seated mocap was taken on a higher chair than these
const SEAT_DROP = - 0.07;

const angleDelta = ( a, b ) => Math.atan2( Math.sin( b - a ), Math.cos( b - a ) );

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
		if ( e.code === 'KeyV' ) {

			state.view = state.view === 'third' ? 'first' : 'third';
			settings.set?.( 'view', state.view );

		}

		if ( e.code === 'KeyG' ) toggleEmotes();
		const digit = /^Digit([1-9])$/.exec( e.code );
		if ( digit && ! state.seated ) emote( EMOTE_KEYS[ Number( digit[ 1 ] ) - 1 ] );
		if ( e.code === 'KeyP' ) togglePhoto();
		if ( e.code === 'KeyR' && e.shiftKey && ( state.seated || nearestSeat() ) ) newGame();

	} );
	addEventListener( 'keyup', ( e ) => state.keys.delete( e.code ) );
	addEventListener( 'blur', () => state.keys.clear() );
	canvas.addEventListener( 'click', ( e ) => {

		if ( state.screen !== 'game' ) return;
		if ( state.seated ) return pickSquare( e );
		if ( ! document.pointerLockElement ) canvas.requestPointerLock?.();

	} );
	addEventListener( 'mousemove', ( e ) => {

		if ( document.pointerLockElement !== canvas ) {

			if ( state.seated ) state.mouse = [ e.clientX / innerWidth - 0.5, e.clientY / innerHeight - 0.5 ];
			return;

		}

		const k = 0.0022 * settings.get( 'sensitivity' );
		state.yaw -= e.movementX * k;
		state.pitch -= e.movementY * k * ( settings.get( 'invertY' ) ? - 1 : 1 );
		state.pitch = Math.max( - 1.45, Math.min( 1.45, state.pitch ) );

	} );

}

function move( dt ) {

	if ( state.seated || state.photo ) {

		me.setSpeed( 0 );
		return false;

	}

	const k = state.keys;
	const f = ( k.has( 'KeyW' ) || k.has( 'ArrowUp' ) ? 1 : 0 ) - ( k.has( 'KeyS' ) || k.has( 'ArrowDown' ) ? 1 : 0 );
	const s = ( k.has( 'KeyD' ) || k.has( 'ArrowRight' ) ? 1 : 0 ) - ( k.has( 'KeyA' ) || k.has( 'ArrowLeft' ) ? 1 : 0 );
	// Shift runs, Ctrl or Alt creeps
	const run = k.has( 'ShiftLeft' ) || k.has( 'ShiftRight' );
	const creep = k.has( 'ControlLeft' ) || k.has( 'AltLeft' );
	const speed = settings.get( 'walkSpeed' ) * ( run ? 2.3 : creep ? 0.45 : 1 );
	if ( ( f || s ) && me.busy ) me.stopOverlay( 0.25 );
	const fwd = new THREE.Vector3( - Math.sin( state.yaw ), 0, - Math.cos( state.yaw ) );
	const right = new THREE.Vector3( - fwd.z, 0, fwd.x );
	const wish = fwd.multiplyScalar( f ).add( right.multiplyScalar( s ) );
	if ( wish.lengthSq() > 0 ) wish.normalize().multiplyScalar( speed );
	// a body accelerates and stops over a step or two, not instantly
	state.vel.lerp( wish, 1 - Math.exp( - dt * ( wish.lengthSq() > 0 ? 7 : 9 ) ) );
	const step = state.vel.clone().multiplyScalar( dt );
	for ( const axis of [ 'x', 'z' ] ) {

		state.pos[ axis ] += step[ axis ];
		if ( collideBody() ) state.vel[ axis ] *= 0.2;

	}

	const v = state.vel.length();
	const moving = v > 0.05;
	if ( moving ) state.bob += dt * v * 5.2;
	// the body turns toward where it walks (third person) or where you look (first)
	if ( state.view === 'first' ) state.bodyYaw = state.yaw;
	else if ( v > 0.2 ) {

		const face = Math.atan2( - state.vel.x, - state.vel.z );
		state.bodyYaw += angleDelta( state.bodyYaw, face ) * ( 1 - Math.exp( - dt * 10 ) );

	}

	me.setSpeed( v );
	return moving;

}

// keep the player's 24 cm body inside the room and out of the furniture
function collideBody() {

	const R = 0.24;
	const b = meta.walkBounds;
	let hit = false;
	const cx = Math.max( b.min[ 0 ] + R - 0.15, Math.min( b.max[ 0 ] - R + 0.15, state.pos.x ) );
	const cz = Math.max( b.min[ 2 ] + R - 0.15, Math.min( b.max[ 2 ] - R + 0.15, state.pos.z ) );
	if ( cx !== state.pos.x || cz !== state.pos.z ) hit = true;
	state.pos.x = cx;
	state.pos.z = cz;
	for ( const c of meta.colliders ) {

		if ( c.min[ 1 ] > 1.2 ) continue;
		const x0 = c.min[ 0 ] - R, x1 = c.max[ 0 ] + R, z0 = c.min[ 2 ] - R, z1 = c.max[ 2 ] + R;
		if ( state.pos.x > x0 && state.pos.x < x1 && state.pos.z > z0 && state.pos.z < z1 ) {

			// push out along the shallowest side
			const d = [ state.pos.x - x0, x1 - state.pos.x, state.pos.z - z0, z1 - state.pos.z ];
			const m = d.indexOf( Math.min( ...d ) );
			if ( m === 0 ) state.pos.x = x0;
			else if ( m === 1 ) state.pos.x = x1;
			else if ( m === 2 ) state.pos.z = z0;
			else state.pos.z = z1;
			hit = true;

		}

	}

	return hit;

}

function updateCamera( dt ) {

	if ( state.seated && state.view === 'first' || state.seated && state.chessView !== false ) {

		const seat = seatInfo.find( ( s ) => s.color === state.seated );
		const toBoard = board.centre.clone().sub( seat.pos ).setY( 0 ).normalize();
		// the chairs are deep and the table low: lean in over it, as a player does
		const eye = seat.pos.clone().addScaledVector( toBoard, 0.45 ).setY( board.surfaceY + 0.78 );
		camera.position.lerp( eye, 1 - Math.exp( - dt * 8 ) );
		const m = state.mouse || [ 0, 0 ];
		const look = board.centre.clone().add( new THREE.Vector3( 0, 0.02, 0 ) );
		const side = new THREE.Vector3( - toBoard.z, 0, toBoard.x );
		look.addScaledVector( side, m[ 0 ] * 0.35 ).addScaledVector( toBoard, - m[ 1 ] * 0.25 );
		const q = new THREE.Quaternion().setFromRotationMatrix( new THREE.Matrix4().lookAt( camera.position, look, camera.up ) );
		camera.quaternion.slerp( q, 1 - Math.exp( - dt * 8 ) );
		return;

	}

	if ( state.view === 'first' ) {

		const bob = settings.get( 'headBob' ) ? Math.sin( state.bob ) * 0.018 * Math.min( 1, state.vel.length() ) : 0;
		camera.position.set( state.pos.x, 1.62 + bob, state.pos.z );
		camera.rotation.set( state.pitch, state.yaw, 0, 'YXZ' );
		return;

	}

	// third person: orbit behind the shoulder, pulled in by the walls
	const head = new THREE.Vector3( state.pos.x, 1.52, state.pos.z );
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
	camera.position.lerp( want, 1 - Math.exp( - dt * 14 ) );
	camera.rotation.set( state.pitch, state.yaw, 0, 'YXZ' );

}

function applyFov() {

	const h = THREE.MathUtils.degToRad( settings.get( 'fov' ) );
	camera.aspect = innerWidth / innerHeight;
	camera.fov = THREE.MathUtils.radToDeg( 2 * Math.atan( Math.tan( h / 2 ) / camera.aspect ) );
	camera.updateProjectionMatrix();

}

function onResize() {

	renderer.setSize( innerWidth, innerHeight, false );
	applyFov();
	studio.dirty.pipeline = true;

}

// ============================================================== seats & chess
function nearestSeat() {

	let best = null;
	for ( const s of seatInfo ) {

		const d = s.pos.distanceTo( new THREE.Vector3( state.pos.x, 0, state.pos.z ) );
		if ( d < 1.4 && ( ! best || d < best.d ) ) best = { ...s, d };

	}

	return best;

}

function toggleSeat() {

	if ( state.seated ) return standUp();
	const s = nearestSeat();
	if ( ! s ) return;
	state.seated = s.color;
	me.sit();
	document.exitPointerLock?.();
	updateStatus();
	// sitting down takes a second; then the computer plays if it is White
	setTimeout( maybeComputerMove, 1200 );

}

function standUp() {

	const seat = seatInfo.find( ( s ) => s.color === state.seated );
	state.seated = null;
	deselect();
	me.stand();
	if ( seat ) {

		// rise where the chair is, then step clear of it
		const away = seat.pos.clone().sub( board.centre ).setY( 0 ).normalize();
		state.pos.copy( seat.pos ).addScaledVector( away, 0.3 );
		collideBody();
		const d = board.centre.clone().sub( state.pos );
		state.yaw = Math.atan2( - d.x, - d.z );
		state.bodyYaw = state.yaw;
		state.pitch = - 0.35;

	}

	updateStatus();
	if ( state.screen === 'game' ) canvas.requestPointerLock?.();

}

function pickSquare( e ) {

	const ray = new THREE.Raycaster();
	ray.setFromCamera( new THREE.Vector2( e.clientX / innerWidth * 2 - 1, - e.clientY / innerHeight * 2 + 1 ), camera );
	const plane = new THREE.Plane( new THREE.Vector3( 0, 1, 0 ), - board.surfaceY );
	const hit = ray.ray.intersectPlane( plane, new THREE.Vector3() );
	const sq = hit && board.squareAt( hit );
	if ( ! sq ) return deselect();
	const turn = board.chess.turn();
	const mine = turn === state.seated && ! state.thinking;
	const piece = board.pieceOn( sq );
	if ( state.selected ) {

		const mv = board.legalTargets( state.selected ).find( ( m ) => m.to === sq );
		if ( mv ) {

			if ( mv.flags.includes( 'p' ) ) {

				state.pendingPromo = { from: mv.from, to: mv.to };
				$( '#promo' ).classList.remove( 'hidden' );

			} else playMove( mv );
			return;

		}

	}

	if ( piece && piece.color === turn && mine ) select( sq );
	else deselect();

}

function select( sq ) {

	deselect();
	state.selected = sq;
	board.lift( board.pieceOn( sq ), true );

}

function deselect() {

	if ( state.selected ) board.lift( board.pieceOn( state.selected ), false );
	state.selected = null;
	state.pendingPromo = null;
	$( '#promo' ).classList.add( 'hidden' );

}

function drawHints() {

	overlay.querySelectorAll( '.dot' ).forEach( ( d ) => d.remove() );
	if ( ! state.selected || state.screen !== 'game' || state.photo ) return;
	const put = ( sq, cls ) => {

		const v = board.squarePos( sq ).project( camera );
		const d = document.createElement( 'div' );
		d.className = `dot ${ cls }`;
		d.style.left = `${ ( v.x * 0.5 + 0.5 ) * innerWidth }px`;
		d.style.top = `${ ( - v.y * 0.5 + 0.5 ) * innerHeight }px`;
		overlay.appendChild( d );

	};

	put( state.selected, 'sel' );
	for ( const m of board.legalTargets( state.selected ) ) put( m.to, m.captured ? 'capture' : '' );

}

function updateStatus( text ) {

	const level = { easy: 'easy', medium: 'medium', hard: 'hard' }[ settings.get( 'aiLevel' ) ] || 'medium';
	const who = ( c ) => {

		if ( c === state.seated ) return 'you';
		if ( c === rivalColor() ) return state.seated ? `computer (${ level })` : 'computer, waiting';
		return 'empty chair';

	};

	const turn = board.chess.turn();
	const thinking = state.thinking ? '   ·   thinking…' : '';
	$( '#chess-status' ).textContent = `${ text || board.status() }${ thinking }   ·   White: ${ who( 'w' ) }   Black: ${ who( 'b' ) }`;
	$( '#chess-status' ).classList.toggle( 'your-turn', !! state.seated && turn === state.seated && ! board.chess.isGameOver() );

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
	else if ( ! state.seated ) canvas.requestPointerLock?.();

}

function togglePhoto() {

	state.photo = ! state.photo;
	studio.photoMode = state.photo;
	if ( state.photo && ! studio.tracer ) startTracer();
	$( '#photo-badge' ).classList.toggle( 'hidden', ! state.photo );
	for ( const id of [ '#crosshair', '#chess-status', '#stats' ] ) $( id ).style.visibility = state.photo ? 'hidden' : '';

}

// ============================================================== frame
function updateMe( dt ) {

	const seat = state.seated && seatInfo.find( ( s ) => s.color === state.seated );
	if ( seat ) seatPose( me, seat, dt );
	else placeCharacter( me, dt );
	// hidden when the camera is inside the head
	me.setVisible( state.view === 'third' && ! seat );
	if ( ! seat ) me.lookAt( angleDelta( state.bodyYaw, state.yaw ), state.pitch * 0.8 );
	const pa = THREE.MathUtils.degToRad( camera.fov ) / innerHeight;
	me.hair?.setViewer( camera, pa );
	// time stops for the path tracer: it is tracing a still of this pose
	me.update( studio.mode === 'path' ? 0 : dt );

}

let last = performance.now();
let lastDrawn = 0;
const hooks = { frames: globalThis.__studyFrames ?? - 1 }; // test harness: >= 0 renders that many frames then holds
function frame() {

	if ( hooks.frames === 0 ) return;
	if ( hooks.frames > 0 ) hooks.frames --;
	const now = performance.now();
	const cap = settings.get( 'fpsCap' );
	if ( cap && now - lastDrawn < 1000 / cap - 1 ) return;
	lastDrawn = now;
	const dt = Math.min( 0.05, ( now - last ) / 1000 );
	last = now;

	let moving = false;
	if ( state.screen === 'game' ) {

		moving = move( dt );
		const prevQ = camera.quaternion.clone();
		const prevP = camera.position.clone();
		updateCamera( dt );
		moving = moving || prevQ.angleTo( camera.quaternion ) > 1e-4 || prevP.distanceToSquared( camera.position ) > 1e-8;
		// prompts
		if ( ! state.seated && ! state.photo ) {

			const s = nearestSeat();
			const p = $( '#prompt' );
			if ( ! p.dataset.flash ) p.textContent = s ? `E  Sit and play ${ s.color === 'w' ? 'White' : 'Black' } against the computer` : '';

		} else if ( state.seated && ! $( '#prompt' ).dataset.flash ) {

			const yours = board.chess.turn() === state.seated;
			$( '#prompt' ).textContent = state.selected ? '' : state.thinking ? 'The computer is thinking…' : yours ? 'Your move: click a piece · E to stand · Shift+R new game' : 'E to stand · Shift+R new game';

		}

	} else if ( state.screen === 'menu' ) {

		// slow drift behind the menu
		camera.rotation.y += Math.sin( now / 9000 ) * 0.00025;
		moving = true;

	}

	if ( board.update( dt ) ) moving = true;
	updateMe( dt );
	updateRival( dt );
	studio.render( dt, moving );
	drawHints();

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

}, get board() {

	return board;

}, get camera() {

	return camera;

}, get rival() {

	return rival;

}, show, togglePhoto, resume, newGame, playMove, toggleSeat };

boot().catch( ( err ) => {

	console.error( err );
	fatal( err.message );

} );
