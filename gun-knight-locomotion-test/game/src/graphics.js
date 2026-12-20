// Graphics settings: presets from Low to Ultra, plus hardware path tracing when the game
// runs inside ThreeRT's native host. Saved between runs; the menu opens with F10 or the
// Graphics button. Most settings rebuild the renderer, so applying them reloads the game.
//
//   Low      no AO, plain shadow map, 75 % resolution, fewer hair strands and raindrops
//   Medium   GTAO ambient occlusion, cascaded soft shadows, bloom
//   High     + screen-space reflections on metal, temporal anti-aliasing (TRAA), 2K cascades
//   Ultra    + screen-space global illumination (SSGI: one bounce of light and AO, ray-marched
//            against the depth buffer), stochastic GGX reflections on every surface, 4K
//            cascades, full resolution with supersampling
//   Path     every light and bounce traced on ray-tracing hardware (ThreeRT hybrid host only;
//            Chromium, and so the Electron build, has no access to ray-tracing cores)

export const IN_THREERT = typeof globalThis.__threertGpuCanvas !== 'undefined' || typeof globalThis.__THREERT_HYBRID_OPTIONS__ !== 'undefined';

export const PRESETS = {
	low: { scale: 0.75, shadows: 'low', ao: 'off', ssr: 'off', aa: 'msaa', bloom: true, hair: 2500, rain: 5000, grass: 20000, pt: false },
	medium: { scale: 1, shadows: 'medium', ao: 'gtao', ssr: 'off', aa: 'msaa', bloom: true, hair: 6000, rain: 14000, grass: 40000, pt: false },
	high: { scale: 1, shadows: 'high', ao: 'gtao', ssr: 'metal', aa: 'taa', bloom: true, hair: 9000, rain: 18000, grass: 70000, pt: false },
	ultra: { scale: 1.25, shadows: 'ultra', ao: 'ssgi', ssr: 'metal', aa: 'taa', bloom: true, hair: 12000, rain: 24000, grass: 110000, pt: false },
	path: { scale: 1, shadows: 'high', ao: 'gtao', ssr: 'off', aa: 'taa', bloom: true, hair: 12000, rain: 24000, grass: 70000, pt: true },
};

const LABELS = {
	preset: [ 'Preset', { low: 'Low', medium: 'Medium', high: 'High', ultra: 'Ultra', path: 'Path traced (RT hardware)', custom: 'Custom' } ],
	scale: [ 'Resolution', { 0.5: '50 %', 0.75: '75 %', 1: '100 %', 1.25: '125 % (supersampled)', 1.5: '150 % (supersampled)' } ],
	shadows: [ 'Shadows', { low: 'Low: one 1K map', medium: 'Medium: 3 soft cascades, 1K', high: 'High: 3 soft cascades, 2K', ultra: 'Ultra: 4 soft cascades, 4K' } ],
	ao: [ 'Ambient light', { off: 'Off', gtao: 'GTAO ambient occlusion', ssgi: 'SSGI: ray-marched bounce light + AO' } ],
	ssr: [ 'Reflections', { off: 'Environment only', metal: 'Screen-space, on metal', all: 'Screen-space, all surfaces (with AO only)' } ],
	aa: [ 'Anti-aliasing', { msaa: 'MSAA 4x', taa: 'Temporal (TRAA)' } ],
	bloom: [ 'Bloom', { true: 'On', false: 'Off' } ],
	hair: [ 'Hair strands', { 0: 'Off', 2500: '2 500', 6000: '6 000', 9000: '9 000', 12000: '12 000' } ],
	grass: [ 'Grass clumps', { 0: 'Off', 20000: '20 000', 40000: '40 000', 70000: '70 000', 110000: '110 000' } ],
	rain: [ 'Raindrops', { 5000: '5 000', 14000: '14 000', 18000: '18 000', 24000: '24 000' } ],
};

const KEY = 'gunknight.graphics.v1';

/** The saved settings (High by default), with URL parameters for tests on top. */
export function loadGraphics( params ) {

	let g;
	try {

		g = JSON.parse( localStorage.getItem( KEY ) || 'null' );

	} catch {

		g = null;

	}

	if ( ! g || ! g.preset ) g = IN_THREERT ? { preset: 'path', ...PRESETS.path } : { preset: 'high', ...PRESETS.high };
	// path tracing only exists in the ThreeRT host: elsewhere it falls back to High
	if ( g.pt && ! IN_THREERT ) g = { ...g, ...PRESETS.high, preset: 'high', ptWanted: true };
	if ( params ) {

		if ( params.has( 'gq' ) && PRESETS[ params.get( 'gq' ) ] ) g = { preset: params.get( 'gq' ), ...PRESETS[ params.get( 'gq' ) ] };
		if ( params.get( 'ao' ) === '0' ) g.ao = 'off';
		if ( params.get( 'bloom' ) === '0' ) g.bloom = false;
		if ( params.get( 'csm' ) === '0' ) g.shadows = 'low';
		if ( params.has( 'strands' ) ) g.hair = + params.get( 'strands' );
		if ( params.get( 'hair' ) === '0' ) g.hair = 0;
		if ( params.get( 'lowfx' ) === '1' ) g.rain = 5000;
		if ( params.has( 'grass' ) ) g.grass = + params.get( 'grass' );
		for ( const k of [ 'ao', 'ssr', 'aa' ] ) if ( params.has( 'g' + k ) ) g[ k ] = params.get( 'g' + k ); // gao=ssgi, gssr=off, gaa=msaa

	}

	// Global illumination with reflections on every surface and TAA renders a black frame on
	// this three.js release (every other mix is fine): with GI, reflections stay on metal.
	if ( g.ao === 'ssgi' && g.ssr === 'all' ) g.ssr = 'metal';

	return g;

}

export function saveGraphics( g ) {

	try {

		localStorage.setItem( KEY, JSON.stringify( g ) );

	} catch { /* the ThreeRT host has no persistent storage: the choice lasts this session */ }

}

/** The settings panel. `current` is what the game is running with. */
export function buildMenu( current, { fps } = {} ) {

	const el = document.createElement( 'div' );
	el.id = 'gfx';
	el.className = 'hidden';
	const g = { ...current };
	const row = ( key ) => {

		const [ name, opts ] = LABELS[ key ];
		const sel = Object.entries( opts ).map( ( [ v, t ] ) => {

			const disabled = key === 'preset' && v === 'path' && ! IN_THREERT;
			return `<option value="${ v }"${ String( g[ key ] ) === v ? ' selected' : '' }${ disabled ? ' disabled' : '' }>${ t }${ disabled ? ' (ThreeRT build only)' : '' }</option>`;

		} ).join( '' );
		return `<label><span>${ name }</span><select data-k="${ key }">${ sel }</select></label>`;

	};

	el.innerHTML = `
		<h2>Graphics</h2>
		${ row( 'preset' ) }
		<div class="sep"></div>
		${ [ 'scale', 'shadows', 'ao', 'ssr', 'aa', 'bloom', 'hair', 'grass', 'rain' ].map( row ).join( '' ) }
		<p class="note" id="gfx-note"></p>
		<div class="btns"><button data-a="apply">Apply (reloads)</button><button data-a="close">Close</button></div>`;
	const note = () => {

		const n = el.querySelector( '#gfx-note' );
		n.textContent = IN_THREERT
			? 'Running in the ThreeRT host: hardware ray-traced shadows, AO, bounce light and reflections are available.'
			: 'Path tracing needs the ThreeRT build (a native host with hardware ray queries; RTX, RDNA2+ or Apple M-series). This build runs in Chromium, which cannot reach ray-tracing hardware: Ultra uses ray-marched global illumination and reflections instead.' + ( current.ptWanted ? ' Path tracing was selected, so High is used.' : '' );

	};

	note();
	el.addEventListener( 'change', ( e ) => {

		const k = e.target.dataset.k;
		if ( ! k ) return;
		let v = e.target.value;
		if ( k === 'preset' ) {

			if ( PRESETS[ v ] ) Object.assign( g, PRESETS[ v ] );
			g.preset = v;
			for ( const s of el.querySelectorAll( 'select' ) ) s.value = String( g[ s.dataset.k ] );
			return;

		}

		if ( k === 'scale' || k === 'hair' || k === 'rain' || k === 'grass' ) v = + v;
		if ( k === 'bloom' ) v = v === 'true';
		g[ k ] = v;
		if ( g.ao === 'ssgi' && g.ssr === 'all' ) {

			g.ssr = k === 'ssr' ? 'all' : 'metal';
			if ( k === 'ssr' ) g.ao = 'gtao';
			for ( const s of el.querySelectorAll( 'select' ) ) s.value = String( g[ s.dataset.k ] );

		}

		g.preset = 'custom';
		el.querySelector( '[data-k="preset"]' ).value = 'custom';

	} );
	el.addEventListener( 'click', ( e ) => {

		const a = e.target.dataset.a;
		if ( a === 'apply' ) {

			saveGraphics( g );
			location.reload();

		}

		if ( a === 'close' ) el.classList.add( 'hidden' );

	} );
	document.body.appendChild( el );
	const btn = document.createElement( 'button' );
	btn.id = 'gfx-btn';
	btn.textContent = 'Graphics (F10)';
	btn.addEventListener( 'click', ( e ) => {

		e.stopPropagation();
		toggle();

	} );
	document.body.appendChild( btn );
	const toggle = () => {

		el.classList.toggle( 'hidden' );
		if ( ! el.classList.contains( 'hidden' ) && document.pointerLockElement ) document.exitPointerLock();

	};

	return { el, toggle, get open() {

		return ! el.classList.contains( 'hidden' );

	} };

}

export const SHADOW = {
	low: { size: 1024, csm: 0 },
	medium: { size: 1024, csm: 3 },
	high: { size: 2048, csm: 3 },
	ultra: { size: 4096, csm: 4 },
};
