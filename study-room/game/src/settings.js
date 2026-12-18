// Settings: one schema drives the menu, presets, persistence and the
// native bridge (window size, fullscreen, vsync live in the desktop shell).

export const RESOLUTIONS = [ 'window', '1280x720', '1600x900', '1920x1080', '2560x1440', '3440x1440', '3840x2160' ];

export const SCHEMA = [
	// ---- display
	{ key: 'windowMode', tab: 'display', label: 'Window mode', type: 'select', options: [ [ 'windowed', 'Windowed' ], [ 'borderless', 'Borderless fullscreen' ], [ 'fullscreen', 'Fullscreen' ] ], def: 'windowed', native: true },
	{ key: 'resolution', tab: 'display', label: 'Resolution', hint: 'Window size in windowed mode', type: 'select', options: RESOLUTIONS.map( ( r ) => [ r, r === 'window' ? 'Match window' : r.replace( 'x', ' × ' ) ] ), def: 'window', native: true },
	{ key: 'vsync', tab: 'display', label: 'VSync', hint: 'Applies after restarting the app', type: 'toggle', def: true, native: true },
	{ key: 'fpsCap', tab: 'display', label: 'Frame rate limit', type: 'select', options: [ [ 0, 'Unlimited' ], [ 30, '30' ], [ 60, '60' ], [ 120, '120' ], [ 144, '144' ], [ 165, '165' ], [ 240, '240' ] ], def: 0 },
	{ key: 'fov', tab: 'display', label: 'Field of view', hint: 'Horizontal, degrees', type: 'range', min: 60, max: 110, step: 1, def: 75 },
	{ key: 'exposure', tab: 'display', label: 'Brightness', hint: 'Exposure in stops', type: 'range', min: - 2, max: 2, step: 0.1, def: 0 },
	{ key: 'showStats', tab: 'display', label: 'Performance overlay', type: 'toggle', def: true },

	// ---- graphics (raster: what you play in)
	{ key: 'renderer', tab: 'graphics', label: 'Renderer', hint: 'Hybrid path-traces whenever you stop moving', type: 'select', options: [ [ 'hybrid', 'Hybrid (raster + path traced when still)' ], [ 'raster', 'Raster only' ], [ 'path', 'Path traced always' ] ], def: 'hybrid', preset: true },
	{ key: 'renderScale', tab: 'graphics', label: 'Render scale', hint: 'Internal resolution before upscaling', type: 'range', min: 0.5, max: 1.0, step: 0.05, def: 1.0, fmt: ( v ) => `${ Math.round( v * 100 ) }%`, preset: true },
	{ key: 'upscaler', tab: 'graphics', label: 'Upscaling', hint: 'AMD FSR 1 is vendor-neutral and runs on NVIDIA', type: 'select', options: [ [ 'fsr', 'AMD FSR 1 (edge adaptive + sharpen)' ], [ 'bilinear', 'Bilinear' ] ], def: 'fsr', preset: true },
	{ key: 'sharpness', tab: 'graphics', label: 'Upscaler sharpness', type: 'range', min: 0, max: 1, step: 0.05, def: 0.6 },
	{ key: 'dlss', tab: 'graphics', label: 'NVIDIA DLSS', hint: 'Needs a native DirectX/Vulkan build; not available to WebGPU apps', type: 'select', options: [ [ 'off', 'Unavailable' ] ], def: 'off', disabled: true },
	{ key: 'aa', tab: 'graphics', label: 'Anti-aliasing', type: 'select', options: [ [ 'traa', 'TRAA (temporal)' ], [ 'smaa', 'SMAA' ], [ 'fxaa', 'FXAA' ], [ 'off', 'Off' ] ], def: 'traa', preset: true },
	{ key: 'shadows', tab: 'graphics', label: 'Shadow quality', type: 'select', options: [ [ 0, 'Off' ], [ 1024, 'Low' ], [ 2048, 'Medium' ], [ 4096, 'High' ], [ 8192, 'Ultra' ] ], def: 4096, preset: true },
	{ key: 'ssr', tab: 'graphics', label: 'Screen-space reflections', hint: 'Varnished parquet, glass, brass', type: 'toggle', def: true, preset: true },
	{ key: 'ssgi', tab: 'graphics', label: 'Screen-space global illumination', type: 'toggle', def: true, preset: true },
	{ key: 'ao', tab: 'graphics', label: 'Ambient occlusion (GTAO)', type: 'toggle', def: true, preset: true },
	{ key: 'godrays', tab: 'graphics', label: 'Volumetric sun shafts', type: 'toggle', def: true, preset: true },
	{ key: 'bloom', tab: 'graphics', label: 'Bloom', type: 'toggle', def: true },
	{ key: 'hairStrands', tab: 'graphics', label: 'Hair strands', hint: 'Simulated strand hair per character (restart to apply)', type: 'select', options: [ [ 1500, '1 500' ], [ 3000, '3 000' ], [ 6000, '6 000' ], [ 10000, '10 000' ], [ 16000, '16 000' ] ], def: 6000, preset: true },
	{ key: 'textureQuality', tab: 'graphics', label: 'Anisotropic filtering', type: 'select', options: [ [ 1, 'Off' ], [ 4, '4×' ], [ 8, '8×' ], [ 16, '16×' ] ], def: 16, preset: true },

	// ---- path tracing
	{ key: 'ptBounces', tab: 'pathtracing', label: 'Max bounces', type: 'range', min: 2, max: 15, step: 1, def: 8, preset: true },
	{ key: 'ptSamples', tab: 'pathtracing', label: 'Samples per pixel', hint: 'The image stops refining here, then denoises', type: 'select', options: [ [ 64, '64' ], [ 128, '128' ], [ 256, '256' ], [ 512, '512' ], [ 1024, '1024' ], [ 0, 'Unlimited' ] ], def: 256, preset: true },
	{ key: 'ptDenoise', tab: 'pathtracing', label: 'AI denoiser (Intel OIDN)', type: 'toggle', def: true, preset: true },
	{ key: 'ptScale', tab: 'pathtracing', label: 'Path tracing resolution', type: 'range', min: 0.25, max: 1, step: 0.05, def: 0.75, fmt: ( v ) => `${ Math.round( v * 100 ) }%`, preset: true },
	{ key: 'ptUpscale', tab: 'pathtracing', label: 'Path tracing upscaler', type: 'select', options: [ [ 'fsr', 'AMD FSR 1' ], [ 'bilinear', 'Bilinear' ] ], def: 'fsr' },
	{ key: 'ptFog', tab: 'pathtracing', label: 'Dust in the air', hint: 'Physically scattered sunbeams', type: 'toggle', def: true, preset: true },
	{ key: 'ptStillDelay', tab: 'pathtracing', label: 'Hybrid: start after still for', type: 'range', min: 0.1, max: 3, step: 0.1, def: 0.6, fmt: ( v ) => `${ v.toFixed( 1 ) }s` },
	{ key: 'ptFrameBudget', tab: 'pathtracing', label: 'GPU time per frame', type: 'range', min: 8, max: 50, step: 1, def: 16, fmt: ( v ) => `${ v } ms` },

	// ---- controls
	{ key: 'sensitivity', tab: 'controls', label: 'Mouse sensitivity', type: 'range', min: 0.1, max: 3, step: 0.05, def: 1 },
	{ key: 'invertY', tab: 'controls', label: 'Invert Y', type: 'toggle', def: false },
	{ key: 'walkSpeed', tab: 'controls', label: 'Walk speed', type: 'range', min: 0.8, max: 3, step: 0.1, def: 1.6, fmt: ( v ) => `${ v.toFixed( 1 ) } m/s` },
	{ key: 'headBob', tab: 'controls', label: 'Head bob', type: 'toggle', def: true },
	{ key: 'aiLevel', tab: 'controls', label: 'Opponent strength', hint: 'The computer you play chess against', type: 'select', options: [ [ 'easy', 'Easy' ], [ 'medium', 'Medium' ], [ 'hard', 'Hard' ] ], def: 'medium' },
	{ key: 'view', tab: 'controls', label: 'Camera', hint: 'V switches in game', type: 'select', options: [ [ 'third', 'Third person' ], [ 'first', 'First person' ] ], def: 'third' },
];

export const PRESETS = {
	low: { hairStrands: 1500, renderer: 'raster', renderScale: 0.67, upscaler: 'fsr', aa: 'fxaa', shadows: 1024, ssr: false, ssgi: false, ao: false, godrays: false, textureQuality: 4, ptBounces: 3, ptSamples: 64, ptDenoise: true, ptScale: 0.4, ptFog: false },
	medium: { hairStrands: 3000, renderer: 'hybrid', renderScale: 0.8, upscaler: 'fsr', aa: 'smaa', shadows: 2048, ssr: true, ssgi: false, ao: true, godrays: false, textureQuality: 8, ptBounces: 5, ptSamples: 128, ptDenoise: true, ptScale: 0.5, ptFog: false },
	high: { hairStrands: 6000, renderer: 'hybrid', renderScale: 1.0, upscaler: 'fsr', aa: 'traa', shadows: 4096, ssr: true, ssgi: true, ao: true, godrays: true, textureQuality: 16, ptBounces: 8, ptSamples: 256, ptDenoise: true, ptScale: 0.75, ptFog: true },
	ultra: { hairStrands: 16000, renderer: 'hybrid', renderScale: 1.0, upscaler: 'fsr', aa: 'traa', shadows: 8192, ssr: true, ssgi: true, ao: true, godrays: true, textureQuality: 16, ptBounces: 12, ptSamples: 1024, ptDenoise: true, ptScale: 1.0, ptFog: true },
};

const STORE = 'the-study-settings-v1';

export class Settings extends EventTarget {

	constructor() {

		super();
		this.values = Object.fromEntries( SCHEMA.map( ( s ) => [ s.key, s.def ] ) );
		this.preset = 'high';
		try {

			const saved = JSON.parse( localStorage.getItem( STORE ) || 'null' );
			if ( saved ) {

				Object.assign( this.values, saved.values );
				this.preset = saved.preset || 'custom';

			}

		} catch { /* first run */ }

		// the desktop shell owns window state; keep it in sync from its side too
		this.native = globalThis.studyNative || null;

	}

	get( k ) {

		return this.values[ k ];

	}

	set( k, v, { fromPreset = false } = {} ) {

		const spec = SCHEMA.find( ( s ) => s.key === k );
		if ( ! spec || spec.disabled ) return;
		if ( spec.type === 'range' ) v = Number( v );
		if ( spec.type === 'select' && typeof spec.def === 'number' ) v = Number( v );
		if ( this.values[ k ] === v ) return;
		this.values[ k ] = v;
		if ( spec.preset && ! fromPreset ) this.preset = 'custom';
		if ( spec.native && this.native ) this.native.apply( { [ k ]: v } );
		this.save();
		this.dispatchEvent( new CustomEvent( 'change', { detail: { key: k, value: v } } ) );

	}

	applyPreset( name ) {

		if ( ! PRESETS[ name ] ) return;
		for ( const [ k, v ] of Object.entries( PRESETS[ name ] ) ) this.set( k, v, { fromPreset: true } );
		this.preset = name;
		this.save();

	}

	reset() {

		for ( const s of SCHEMA ) this.set( s.key, s.def, { fromPreset: true } );
		this.applyPreset( 'high' );

	}

	save() {

		localStorage.setItem( STORE, JSON.stringify( { values: this.values, preset: this.preset } ) );

	}

	// --------------------------------------------------------------- menu
	mount( root ) {

		const tabs = root.querySelectorAll( '.tab' );
		tabs.forEach( ( t ) => t.addEventListener( 'click', () => {

			tabs.forEach( ( x ) => x.classList.toggle( 'on', x === t ) );
			root.querySelectorAll( '.tab-body' ).forEach( ( b ) => b.classList.toggle( 'hidden', b.id !== `tab-${ t.dataset.tab }` ) );

		} ) );
		const presetSel = root.querySelector( '#preset' );
		presetSel.addEventListener( 'change', () => {

			this.applyPreset( presetSel.value );
			this.render( root );

		} );
		root.querySelector( '#settings-reset' ).addEventListener( 'click', () => {

			this.reset();
			this.render( root );

		} );
		this.render( root );

	}

	render( root ) {

		root.querySelector( '#preset' ).value = this.preset;
		for ( const tab of [ 'display', 'graphics', 'pathtracing', 'controls' ] ) {

			const body = root.querySelector( `#tab-${ tab }` );
			body.innerHTML = '';
			for ( const s of SCHEMA.filter( ( x ) => x.tab === tab ) ) body.appendChild( this.row( s, root ) );

		}

	}

	row( s, root ) {

		const el = document.createElement( 'div' );
		el.className = 'setting' + ( s.disabled ? ' disabled' : '' );
		const name = document.createElement( 'div' );
		name.className = 'name';
		name.textContent = s.label;
		if ( s.hint ) {

			const h = document.createElement( 'small' );
			h.textContent = s.hint;
			name.appendChild( h );

		}

		const val = document.createElement( 'span' );
		val.className = 'val';
		const show = () => {

			const v = this.values[ s.key ];
			val.textContent = s.type === 'range' ? ( s.fmt ? s.fmt( v ) : String( v ) ) : '';

		};

		let input;
		if ( s.type === 'select' ) {

			input = document.createElement( 'select' );
			for ( const [ v, label ] of s.options ) {

				const o = document.createElement( 'option' );
				o.value = v;
				o.textContent = label;
				input.appendChild( o );

			}

			input.value = this.values[ s.key ];
			input.addEventListener( 'change', () => {

				this.set( s.key, input.value );
				root.querySelector( '#preset' ).value = this.preset;

			} );

		} else if ( s.type === 'range' ) {

			input = document.createElement( 'input' );
			input.type = 'range';
			Object.assign( input, { min: s.min, max: s.max, step: s.step } );
			input.value = this.values[ s.key ];
			input.addEventListener( 'input', () => {

				this.set( s.key, input.value );
				show();
				root.querySelector( '#preset' ).value = this.preset;

			} );

		} else {

			input = document.createElement( 'input' );
			input.type = 'checkbox';
			input.checked = !! this.values[ s.key ];
			input.style.minWidth = '0';
			input.addEventListener( 'change', () => {

				this.set( s.key, input.checked );
				root.querySelector( '#preset' ).value = this.preset;

			} );

		}

		input.disabled = !! s.disabled;
		show();
		el.append( name, input, val );
		return el;

	}

}
