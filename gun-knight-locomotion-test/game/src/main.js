// Gun-Knight locomotion test: boot, input, camera, the frame loop, HUD.
//
// Modules: Arena, CharacterRig (character.js), ArmorPhysics, WeaponSystem,
// RopeAndGearPhysics (gear.js), WeatherWind, FoleyAudio.
import * as THREE from 'three/webgpu';
import { pass, mrt, output, normalView, builtinAOContext, screenUV, packNormalToRGB, unpackRGBToNormal, sample, velocity, metalness, roughness, diffuseColor, vec2, vec4, blendColor, mix, step as stepN, abs, select } from 'three/tsl';
import { ssgi } from 'three/addons/tsl/display/SSGINode.js';
import { ssr } from 'three/addons/tsl/display/SSRNode.js';
import { traa } from 'three/addons/tsl/display/TRAANode.js';
import { loadGraphics, buildMenu, SHADOW, IN_THREERT } from './graphics.js';
import { ao as gtao } from 'three/addons/tsl/display/GTAONode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import RAPIER from '@dimforge/rapier3d-compat';
import { Arena } from './arena.js';
import { Grass } from './grass.js';
import { Weather, Rain } from './weather.js';
import { Knight, SPEEDS } from './character.js';
import { ArmorPhysics } from './armor.js';
import { Gear } from './gear.js';
import { WeaponSystem } from './weapons.js';
import { Foley } from './foley.js';
import { Hair } from './hair.js';
import { Helm } from './helm.js';
import { BodyCapsules, Cape } from './cloth.js';
import { makeMaterials, applyMaterials } from './materials.js';

const params = new URLSearchParams( location.search );
const state = { screen: 'loading', error: null };
const hooks = { dt: null, frames: 0, manual: false, freeCam: false };
globalThis.__knight = { state, hooks };

const $ = ( id ) => document.getElementById( id );
const status = ( t ) => {

	$( 'loading' ).textContent = t;

};

async function main() {

	// ---------------------------------------------------------------- renderer
	if ( ! navigator.gpu ) throw new Error( 'This test needs WebGPU (Chrome or Edge 113+, with a GPU driver).' );
	const G = loadGraphics( params );
	globalThis.__knight.graphics = G;
	// TRAA resolves its own anti-aliasing from jittered frames: no MSAA under it
	const renderer = new THREE.WebGPURenderer( { antialias: G.aa === 'msaa' } );
	renderer.setPixelRatio( Math.min( 3, Math.min( devicePixelRatio, 2 ) * G.scale ) );
	renderer.setSize( innerWidth, innerHeight );
	renderer.toneMapping = THREE.AgXToneMapping;
	renderer.toneMappingExposure = 0.5; // the physical sky is in real radiance units
	renderer.shadowMap.enabled = true;
	renderer.shadowMap.type = THREE.PCFSoftShadowMap;
	$( 'view' ).appendChild( renderer.domElement );
	await renderer.init();
	const scene = new THREE.Scene();
	const camera = new THREE.PerspectiveCamera( 50, innerWidth / innerHeight, 0.05, 6000 );
	camera.layers.enable( 1 ); // effects layer (smoke, flash, rain)
	const aoCamera = new THREE.PerspectiveCamera();
	const syncAO = () => {

		aoCamera.copy( camera, false );
		aoCamera.layers.set( 0 );

	};
	camera.position.set( 0, 1.7, - 4 );

	status( 'physics…' );
	await RAPIER.init();
	const world = new RAPIER.World( { x: 0, y: - 9.81, z: 0 } );
	const weather = new Weather();
	const foley = new Foley();
	foley.camera = camera;
	const arena = new Arena( renderer, scene, world, RAPIER, weather );
	await arena.loadSky();
	const grass = new Grass( scene, weather, G.grass ?? 70000 );
	const SH = SHADOW[ G.shadows ] || SHADOW.high;
	arena.sun.shadow.mapSize.set( SH.size, SH.size );
	if ( SH.csm ) arena.enableCSM( camera, SH.csm );
	const rain = new Rain( scene, weather, G.rain );

	status( 'loading the knight…' );
	const gltf = await new GLTFLoader().loadAsync( 'assets/knight.glb' );
	const meta = await ( await fetch( 'assets/knight.json' ) ).json();
	const mats = makeMaterials( weather.wetness );
	const missing = applyMaterials( gltf.scene, mats );
	if ( missing.length ) console.warn( 'no runtime material for', missing );
	const knight = new Knight( gltf, meta, { world, RAPIER, weather, foley } );
	scene.add( knight.root );
	const armor = new ArmorPhysics( knight, meta, weather, foley );
	const weapons = new WeaponSystem( knight, meta, scene, world, RAPIER, weather, foley );
	applyMaterials( weapons.gun, mats );
	const gear = new Gear( knight, meta, scene, weather, mats );
	// his own hair under the helm (short, dark), and the helm that comes off
	const hair = meta.hair && G.hair > 0 ? new Hair( knight.model, meta.hair, { strands: G.hair, length: 0.07, color: 0x231710 } ) : null;
	if ( hair ) scene.add( hair.mesh );
	const helm = new Helm( knight, meta, weapons, scene );
	// the body the gear lies on, and the cape that swings round it
	const body = new BodyCapsules( knight.model, meta.capsules );
	const cape = new Cape( knight.model, body, weather );
	weapons.body = body;
	helm.body = body;
	applyMaterials( helm.root, mats );
	knight.teleport( 0, - 3, 0 );
	gear.reset();
	hair?.reset();
	cape.reset();

	// ---------------------------------------------------------------- post, by the graphics settings
	// The beauty pass draws everything. A pre-pass of the solid geometry only (layer 0: the
	// smoke, flash and rain are on layer 1, or each transparent quad would read as a wall)
	// gives depth, packed normals and, as needed, metal/roughness, velocity and albedo for
	// GTAO / SSGI, screen-space reflections and TRAA.
	let pipeline = null;
	try {

		pipeline = new THREE.RenderPipeline( renderer );
		const scenePass = pass( scene, camera );
		const beauty = scenePass.getTextureNode( 'output' );
		const usePT = G.pt && IN_THREERT; // the ThreeRT host traces shadows, AO, bounce light and reflections itself
		const ao = usePT ? 'off' : G.ao, refl = usePT ? 'off' : G.ssr;
		let pre = null, preDepth = null, normalN = null;
		if ( ao !== 'off' || refl !== 'off' || G.aa === 'taa' ) {

			pre = pass( scene, aoCamera );
			const outs = { output: packNormalToRGB( normalView ) };
			if ( refl !== 'off' ) outs.metalrough = vec2( metalness, roughness );
			if ( G.aa === 'taa' ) outs.velocity = velocity;
			if ( ao === 'ssgi' ) outs.albedo = diffuseColor;
			pre.setMRT( mrt( outs ) );
			pre.getTexture( 'output' ).type = THREE.UnsignedByteType;
			if ( outs.metalrough ) pre.getTexture( 'metalrough' ).type = THREE.UnsignedByteType;
			if ( outs.albedo ) pre.getTexture( 'albedo' ).type = THREE.UnsignedByteType;
			preDepth = pre.getTextureNode( 'depth' );
			const nTex = pre.getTextureNode( 'output' );
			normalN = sample( ( uv ) => unpackRGBToNormal( nTex.sample( uv ) ) );

		}

		if ( ao === 'gtao' ) {

			const aoPass = gtao( preDepth, normalN, camera );
			aoPass.radius.value = 0.6;
			aoPass.distanceExponent.value = 1.4;
			aoPass.thickness.value = 0.8;
			scenePass.contextNode = builtinAOContext( aoPass.getTextureNode().sample( screenUV ).r );

		}

		let color = beauty;
		if ( ao === 'ssgi' ) {

			// one bounce of light from what is on screen, and AO, ray-marched in slices
			const gi = ssgi( beauty, preDepth, normalN, camera );
			gi.sliceCount.value = G.aa === 'taa' ? 2 : 3;
			gi.stepCount.value = G.aa === 'taa' ? 10 : 8;
			const albedo = pre.getTextureNode( 'albedo' );
			const lit = beauty.rgb.mul( gi.a ).add( albedo.rgb.mul( gi.rgb ) );
			color = vec4( mix( lit, beauty.rgb, stepN( 0.9999, preDepth.r ) ), beauty.a ); // the sky has no surface to bounce from

		}

		if ( refl !== 'off' ) {

			const mr = pre.getTextureNode( 'metalrough' );
			const r = ssr( beauty, preDepth, normalN, { metalnessNode: mr.r, roughnessNode: mr.g, camera, stochastic: false, reflectNonMetals: refl === 'all' } );
			color = blendColor( color, r );

		}

		// A NaN or Inf from a ray-march (thin poles meet the ground at grazing angles) would
		// spread through TRAA's history and black out the whole frame: any comparison with NaN
		// is false, so such a pixel falls back to the plain beauty pass.
		if ( color !== beauty ) {

			const sum = abs( color.r ).add( abs( color.g ) ).add( abs( color.b ) );
			color = select( sum.lessThan( 1e4 ), color, beauty );

		}

		if ( G.aa === 'taa' ) color = traa( color, scenePass.getTextureNode( 'depth' ), pre.getTextureNode( 'velocity' ), camera );
		if ( G.bloom ) color = color.add( bloom( color, 0.08, 0.3, 3.0 ) ); // only what is really bright: the flash, the sun on wet steel
		pipeline.outputNode = color;

	} catch ( e ) {

		console.warn( 'post pipeline failed, plain render', e );
		pipeline = null;

	}

	const menu = buildMenu( G );
	globalThis.__knight.menu = menu;

	// ---------------------------------------------------------------- input
	const keys = new Set();
	const input = { aim: false, fire: false, guard: false };
	const cam = { yaw: 0, pitch: - 0.12, dist: 3.0, orbit: false, orbitSpeed: 0.35 };
	addEventListener( 'keydown', ( e ) => {

		if ( e.repeat ) return;
		if ( e.code === 'F10' ) {

			e.preventDefault();
			menu.toggle();
			keys.clear();
			return;

		}

		if ( menu.open ) return;
		keys.add( e.code );
		foley.start();
		if ( e.code === 'KeyR' ) weapons.reload();
		if ( e.code === 'KeyE' ) helm.toggle();
		if ( e.code === 'KeyV' ) weapons.styleName = weapons.anim.nextStyle();
		if ( e.code === 'KeyI' ) weapons.idleName = weapons.anim.nextIdle();
		if ( e.code === 'KeyG' ) weather.blast( 2.6, 2.4 );
		if ( e.code === 'KeyT' ) weather.raining = ! weather.raining;
		if ( e.code === 'Digit1' ) weather.speed = Math.max( 0, weather.speed - 2 );
		if ( e.code === 'Digit2' ) weather.speed = Math.min( 24, weather.speed + 2 );
		if ( e.code === 'KeyC' ) knight.walkOnly = ! knight.walkOnly;
		if ( e.code === 'KeyO' ) cam.orbit = ! cam.orbit;
		if ( e.code === 'KeyH' ) document.body.classList.toggle( 'nohud' );
		if ( e.code === 'KeyM' ) foley.enabled = ! foley.enabled;

	} );
	addEventListener( 'keyup', ( e ) => keys.delete( e.code ) );
	const canvas = renderer.domElement;
	canvas.addEventListener( 'contextmenu', ( e ) => e.preventDefault() );
	canvas.addEventListener( 'mousedown', ( e ) => {

		if ( menu.open ) {

			menu.toggle();
			return;

		}

		foley.start();
		$( 'start' ).classList.add( 'hidden' );
		if ( document.pointerLockElement !== canvas ) canvas.requestPointerLock?.();
		if ( e.button === 0 ) weapons.trigger();
		if ( e.button === 2 ) input.aim = true;

	} );
	addEventListener( 'mouseup', ( e ) => {

		if ( e.button === 2 ) input.aim = false;

	} );
	addEventListener( 'mousemove', ( e ) => {

		if ( document.pointerLockElement !== canvas && ! ( e.buttons & 4 ) ) return;
		cam.yaw -= e.movementX * 0.0025;
		cam.pitch = THREE.MathUtils.clamp( cam.pitch - e.movementY * 0.0022, - 1.2, 0.9 );

	} );
	addEventListener( 'wheel', ( e ) => {

		cam.dist = THREE.MathUtils.clamp( cam.dist * ( 1 + Math.sign( e.deltaY ) * 0.1 ), 1.4, 12 );

	} );
	addEventListener( 'resize', () => {

		camera.aspect = innerWidth / innerHeight;
		camera.updateProjectionMatrix();
		renderer.setSize( innerWidth, innerHeight );

	} );

	// ---------------------------------------------------------------- camera
	const camTarget = new THREE.Vector3();
	const camPos = new THREE.Vector3();
	function updateCamera( dt ) {

		if ( cam.orbit ) cam.yaw += cam.orbitSpeed * dt;
		const aim = weapons.blend.aim;
		const dist = THREE.MathUtils.lerp( cam.dist, 1.7, aim );
		const fwd = new THREE.Vector3( Math.sin( cam.yaw ), 0, Math.cos( cam.yaw ) );
		const right = new THREE.Vector3( - fwd.z, 0, fwd.x );
		// always over the right shoulder (dead behind, his back hid the gun, the pump and the
		// flash), and further out when aiming, wide of the big pauldron
		const t = knight.root.position.clone().add( new THREE.Vector3( 0, 1.55 - 0.02 * aim, 0 ) ).addScaledVector( right, 0.42 + 0.36 * aim );
		camTarget.lerp( t, Math.min( 1, dt * 10 ) );
		const dir = new THREE.Vector3( Math.sin( cam.yaw ) * Math.cos( cam.pitch ), Math.sin( cam.pitch ), Math.cos( cam.yaw ) * Math.cos( cam.pitch ) );
		camPos.copy( camTarget ).addScaledVector( dir, - dist );
		camPos.y = Math.max( camPos.y, knight.modelY + 0.25 );
		camera.position.copy( camPos );
		camera.lookAt( camTarget.clone().addScaledVector( dir, 2 ) );
		// recoil shake
		const kick = weapons.recoil.pitch.x * 0.012;
		camera.rotateX( kick );
		camera.updateMatrixWorld();

	}

	// ---------------------------------------------------------------- HUD
	let fps = 60, fpsT = 0, frames = 0, worst = 0;
	function hud( dt ) {

		frames ++;
		fpsT += dt;
		worst = Math.max( worst, dt );
		if ( fpsT > 0.5 ) {

			fps = frames / fpsT;
			$( 'fps' ).textContent = `${ fps.toFixed( 0 ) } fps · worst ${ ( worst * 1000 ).toFixed( 0 ) } ms`;
			frames = 0;
			fpsT = 0;
			worst = 0;

		}

		const w = weather;
		$( 'stats' ).textContent = [
			`speed ${ knight.speed.toFixed( 2 ) } m/s  (${ knight.walkOnly ? 'walk' : keys.has( 'ShiftLeft' ) ? 'sprint' : 'jog' })`,
			`state ${ knight.state }  bank ${ ( knight.bank * 57.3 ).toFixed( 1 ) }°  exertion ${ ( knight.exertion * 100 ).toFixed( 0 ) }%`,
			`wind ${ ( knight.windSpeed || 0 ).toFixed( 1 ) } m/s  gust ${ ( w.gust * 100 ).toFixed( 0 ) }%  ${ w.raining ? 'rain' : 'dry' }  wet ${ ( w.wetness.value * 100 ).toFixed( 0 ) }%`,
			`shotgun ${ weapons.chambered ? '1+' : '0+' }${ weapons.shells }  hold ${ weapons.sling > 0.5 ? 'slung' : weapons.mode }  helm ${ helm.state }`,
			`fire style ${ weapons.styleName || 'Auto' } (V)  idle ${ weapons.anim.idle ? weapons.anim.idle.name : '-' } (I: ${ weapons.idleName || 'Auto' })`,
			`foot slide ${ ( Math.max( knight.slide.l, knight.slide.r ) * 1000 ).toFixed( 0 ) } mm`,
		].join( '\n' );
		$( 'log' ).textContent = knight.events.slice( - 5 ).map( ( [ t, s ] ) => `${ t.toFixed( 1 ) }s  ${ s }` ).join( '\n' );

	}

	// ---------------------------------------------------------------- loop
	const clock = new THREE.Timer();
	function step( dt ) {

		weather.update( dt );
		// movement relative to the camera
		const f = ( keys.has( 'KeyW' ) ? 1 : 0 ) - ( keys.has( 'KeyS' ) ? 1 : 0 );
		const s = ( keys.has( 'KeyD' ) ? 1 : 0 ) - ( keys.has( 'KeyA' ) ? 1 : 0 );
		const fwd = new THREE.Vector3( Math.sin( cam.yaw ), 0, Math.cos( cam.yaw ) );
		const right = new THREE.Vector3( - fwd.z, 0, fwd.x );
		if ( ! hooks.scripted ) {

			knight.input.copy( fwd ).multiplyScalar( f ).addScaledVector( right, s );
			if ( knight.input.lengthSq() > 1 ) knight.input.normalize();
			knight.sprint = keys.has( 'ShiftLeft' ) || keys.has( 'ShiftRight' );
			weapons.aiming = input.aim;
			weapons.guard = keys.has( 'KeyQ' );

		}

		const aiming = weapons.aiming || weapons.blend.aim > 0.5;
		const camDir = new THREE.Vector3();
		camera.getWorldDirection( camDir );
		const aimPoint = camera.position.clone().addScaledVector( camDir, 40 );
		knight.update( dt, aiming && ! hooks.scripted ? Math.atan2( camDir.x, camDir.z ) : hooks.aimYaw ?? null );
		knight.solveFeet( dt );
		const sh = knight.bones.upperarm_r.getWorldPosition( new THREE.Vector3() );
		weapons.aimDir.copy( hooks.aimDir || aimPoint.sub( sh ).normalize() );
		weapons.update( dt, camera );
		helm.update( dt, hair );
		knight.root.updateMatrixWorld( true );
		if ( hair ) {

			// the wind on the hair: the air's speed at the head as a pull (drag on a light strand)
			const hp = knight.bones.head.getWorldPosition( new THREE.Vector3() );
			const wv = weather.at( hp );
			hair.wind.set( wv.x * 1.6, 0, wv.z * 1.6 );
			hair.setViewer( camera, ( camera.fov * Math.PI / 180 ) / innerHeight );
			hair.update( dt );

		}
		armor.update( dt );
		gear.update( dt );
		body.ground = knight.modelY;
		cape.update( dt );
		world.timestep = Math.min( dt, 1 / 30 );
		world.step();
		arena.update( dt, knight.position );
		rain.update( dt, camera );
		foley.update( dt, weather, knight );
		if ( ! hooks.freeCam ) updateCamera( dt );
		else camera.updateMatrixWorld();
		grass.update( camera, knight.position );
		syncAO();

	}

	async function frame() {

		if ( hooks.manual && hooks.frames <= 0 ) return;
		clock.update();
		const real = Math.min( clock.getDelta(), 0.1 );
		const dt = hooks.dt ?? real;
		try {

			step( dt );
			if ( pipeline ) pipeline.render();
			else renderer.render( scene, camera );
			hud( real || dt );

		} catch ( e ) {

			state.error = String( e.stack || e );
			console.error( e );

		}

		if ( hooks.frames > 0 ) hooks.frames --;

	}

	// tests drive frames themselves, at a fixed step
	async function frameOnce() {

		const dt = hooks.dt ?? 1 / 60;
		step( dt );
		if ( pipeline ) pipeline.render();
		else renderer.render( scene, camera );
		hud( dt );

	}

	Object.assign( globalThis.__knight, { frameOnce, getPipeline: () => pipeline, setPipeline: ( p ) => ( pipeline = p ), renderer, scene, camera, world, RAPIER, knight, armor, gear, weapons, helm, body, cape, hair, weather, arena, grass, foley, cam, keys, input, step, updateCamera } );
	renderer.setAnimationLoop( frame );
	$( 'loading' ).classList.add( 'hidden' );
	state.screen = 'play';
	console.log( 'ready', { hinges: armor.hinges.length, bones: Object.keys( knight.bones ).length, speeds: SPEEDS } );

}

main().catch( ( e ) => {

	state.screen = 'fatal';
	state.error = String( e.stack || e );
	console.error( e );
	$( 'loading' ).textContent = 'Could not start: ' + ( e.message || e );

} );
