// FoleyAudio: every sound is synthesised with WebAudio, nothing is sampled.
//
//   steel    inharmonic partials of a struck plate (ratios of a free plate's
//            modes), a sharp click on top, decays 0.08-0.5 s
//   leather  band-passed noise grains: the creak of straps under load
//   boots    a low thump (60-90 Hz, falling pitch) with a gritty noise burst
//            whose colour depends on stone, asphalt or earth
//   wind     looped noise through a resonant band-pass that follows the speed
//   rain     looped high-passed noise, and ticks on the armor
//   guns     a pressure crack, a low boom and a short room tail; pump clacks
import * as THREE from 'three/webgpu';

export class Foley {

	constructor() {

		this.ctx = null;
		this.enabled = true;
		this.listener = new THREE.Vector3();
		this.count = { clink: 0, step: 0, creak: 0, shot: 0 };

	}

	/** Browsers allow audio only after a user gesture. */
	start() {

		if ( this.ctx ) return;
		const AC = globalThis.AudioContext || globalThis.webkitAudioContext;
		if ( ! AC ) return;
		this.ctx = new AC();
		const c = this.ctx;
		this.master = c.createGain();
		this.master.gain.value = 0.8;
		const comp = c.createDynamicsCompressor();
		comp.threshold.value = - 14;
		comp.ratio.value = 4;
		this.master.connect( comp ).connect( c.destination );
		// a short outdoor reflection tail for the gunshots
		this.verb = c.createConvolver();
		this.verb.buffer = this.impulse( 1.6, 2.5 );
		const vg = c.createGain();
		vg.gain.value = 0.35;
		this.verb.connect( vg ).connect( this.master );
		this.noise = this.noiseBuffer( 2 );
		this.ambience();

	}

	noiseBuffer( seconds ) {

		const c = this.ctx, b = c.createBuffer( 1, c.sampleRate * seconds, c.sampleRate );
		const d = b.getChannelData( 0 );
		for ( let i = 0; i < d.length; i ++ ) d[ i ] = Math.random() * 2 - 1;
		return b;

	}

	impulse( seconds, decay ) {

		const c = this.ctx, n = c.sampleRate * seconds, b = c.createBuffer( 2, n, c.sampleRate );
		for ( let ch = 0; ch < 2; ch ++ ) {

			const d = b.getChannelData( ch );
			for ( let i = 0; i < n; i ++ ) d[ i ] = ( Math.random() * 2 - 1 ) * Math.pow( 1 - i / n, decay ) * ( i < n * 0.02 ? 0.3 : 1 );

		}

		return b;

	}

	/** Distance attenuation and a little stereo from a world position. */
	out( pos, gain = 1 ) {

		const c = this.ctx;
		const g = c.createGain();
		let att = 1, pan = 0;
		if ( pos && this.camera ) {

			const d = pos.distanceTo( this.camera.position );
			att = 1 / Math.max( 1, d / 2.5 );
			const local = pos.clone().applyMatrix4( this.camera.matrixWorldInverse );
			pan = THREE.MathUtils.clamp( local.x / Math.max( 1, Math.abs( local.z ) ), - 1, 1 ) * 0.7;

		}

		g.gain.value = gain * att;
		if ( c.createStereoPanner ) {

			const p = c.createStereoPanner();
			p.pan.value = pan;
			g.connect( p ).connect( this.master );

		} else g.connect( this.master );

		return g;

	}

	burst( dest, { dur = 0.1, type = 'bandpass', f = 2000, q = 1, gain = 1, attack = 0.002, at = 0 } ) {

		const c = this.ctx, t = c.currentTime + at;
		const src = c.createBufferSource();
		src.buffer = this.noise;
		src.playbackRate.value = 0.8 + Math.random() * 0.4;
		const flt = c.createBiquadFilter();
		flt.type = type;
		flt.frequency.value = f;
		flt.Q.value = q;
		const g = c.createGain();
		g.gain.setValueAtTime( 0, t );
		g.gain.linearRampToValueAtTime( gain, t + attack );
		g.gain.exponentialRampToValueAtTime( 0.0001, t + dur );
		src.connect( flt ).connect( g ).connect( dest );
		src.start( t, Math.random() * 1.5, dur + 0.05 );

	}

	tone( dest, { f = 440, f1 = null, dur = 0.3, gain = 0.3, type = 'sine', at = 0 } ) {

		const c = this.ctx, t = c.currentTime + at;
		const o = c.createOscillator();
		o.type = type;
		o.frequency.setValueAtTime( f, t );
		if ( f1 ) o.frequency.exponentialRampToValueAtTime( f1, t + dur );
		const g = c.createGain();
		g.gain.setValueAtTime( gain, t );
		g.gain.exponentialRampToValueAtTime( 0.0001, t + dur );
		o.connect( g ).connect( dest );
		o.start( t );
		o.stop( t + dur + 0.02 );

	}

	// ---------------------------------------------------------------- armor and leather
	/** One steel plate striking another. */
	clink( strength = 0.5, pos = null ) {

		this.count.clink ++;
		if ( ! this.ctx || ! this.enabled ) return;
		const now = this.ctx.currentTime;
		if ( now - ( this.lastClink || 0 ) < 0.025 ) return; // a voice limit
		this.lastClink = now;
		const d = this.out( pos, 0.18 + 0.5 * strength );
		const base = 1700 + Math.random() * 1600;
		// modes of a free thin plate: inharmonic ratios
		for ( const [ r, a, dur ] of [ [ 1, 0.5, 0.22 ], [ 2.32, 0.35, 0.14 ], [ 4.25, 0.22, 0.09 ], [ 6.63, 0.12, 0.06 ] ] ) this.tone( d, { f: base * r * ( 0.98 + Math.random() * 0.04 ), dur: dur * ( 0.6 + strength ), gain: a * 0.25 } );
		this.burst( d, { dur: 0.02, type: 'highpass', f: 5000, gain: 0.4 } );

	}

	/** A burst of plates settling: a stop, a stumble, a turn. */
	clatter( strength = 1 ) {

		if ( ! this.ctx ) {

			this.count.clink ++;
			return;

		}

		const n = 3 + Math.round( strength * 4 );
		for ( let i = 0; i < n; i ++ ) setTimeout( () => this.clink( 0.3 + Math.random() * 0.5 * strength ), i * ( 25 + Math.random() * 60 ) );
		this.creak( strength );

	}

	creak( strength = 0.5 ) {

		this.count.creak ++;
		if ( ! this.ctx || ! this.enabled ) return;
		const d = this.out( null, 0.12 * strength );
		const grains = 5 + Math.floor( Math.random() * 6 );
		for ( let i = 0; i < grains; i ++ ) this.burst( d, { dur: 0.018 + Math.random() * 0.02, f: 500 + Math.random() * 700, q: 9, gain: 0.6 + Math.random() * 0.4, at: i * ( 0.012 + Math.random() * 0.02 ) } );

	}

	/** A boot coming down; heavier at speed. */
	step( side, speed, surface = 'stone' ) {

		this.count.step ++;
		if ( ! this.ctx || ! this.enabled ) return;
		const k = Math.min( 1, 0.35 + speed / 5 );
		const d = this.out( null, 0.5 * k );
		this.tone( d, { f: 85 + Math.random() * 15, f1: 45, dur: 0.12, gain: 0.8 } );
		const grit = { stone: [ 2600, 0.9 ], asphalt: [ 1700, 0.7 ], earth: [ 700, 0.5 ] }[ surface ] || [ 1800, 0.7 ];
		this.burst( d, { dur: 0.06 + 0.04 * k, f: grit[ 0 ], q: 0.8, gain: grit[ 1 ] } );
		if ( this.wet > 0.3 ) this.burst( d, { dur: 0.09, type: 'highpass', f: 3500, gain: 0.35 * this.wet, at: 0.01 } ); // splash
		// every footfall shakes the harness: a soft clink and the straps
		if ( Math.random() < 0.5 + speed * 0.1 ) setTimeout( () => this.clink( 0.15 + speed * 0.06 ), 30 + Math.random() * 40 );
		if ( Math.random() < 0.35 ) this.creak( 0.4 + speed * 0.1 );

	}

	// ---------------------------------------------------------------- guns
	shotgun( pos ) {

		this.count.shot ++;
		if ( ! this.ctx || ! this.enabled ) return;
		const d = this.out( null, 1 );
		const v = this.verb;
		this.burst( d, { dur: 0.09, type: 'lowpass', f: 6000, gain: 1.4, attack: 0.0005 } );
		this.burst( v, { dur: 0.25, type: 'lowpass', f: 2500, gain: 1.2, attack: 0.0005 } );
		this.tone( d, { f: 70, f1: 32, dur: 0.35, gain: 1.2 } );
		this.tone( d, { f: 140, f1: 60, dur: 0.12, gain: 0.5, type: 'triangle' } );
		void pos;

	}

	shieldGun( pos ) {

		this.count.shot ++;
		if ( ! this.ctx || ! this.enabled ) return;
		const d = this.out( null, 0.8 );
		this.burst( d, { dur: 0.06, type: 'lowpass', f: 7000, gain: 1.1, attack: 0.0005 } );
		this.burst( this.verb, { dur: 0.18, type: 'lowpass', f: 3000, gain: 0.8 } );
		this.tone( d, { f: 95, f1: 40, dur: 0.22, gain: 0.8 } );
		// the shield rings after the shot
		setTimeout( () => this.clink( 0.9 ), 20 );
		void pos;

	}

	pump( dir ) {

		if ( ! this.ctx || ! this.enabled ) return;
		const d = this.out( null, 0.45 );
		this.burst( d, { dur: 0.035, f: dir === 'back' ? 1800 : 2400, q: 3, gain: 1 } );
		this.burst( d, { dur: 0.05, f: 900, q: 2, gain: 0.6, at: 0.05 } );
		this.tone( d, { f: dir === 'back' ? 3100 : 3600, dur: 0.05, gain: 0.08, at: 0.05 } );

	}

	dryClick() {

		if ( ! this.ctx || ! this.enabled ) return;
		this.burst( this.out( null, 0.3 ), { dur: 0.02, f: 3000, q: 4, gain: 1 } );

	}

	shellIn() {

		if ( ! this.ctx || ! this.enabled ) return;
		const d = this.out( null, 0.3 );
		this.burst( d, { dur: 0.03, f: 1500, q: 3, gain: 1 } );
		this.burst( d, { dur: 0.02, f: 2600, q: 5, gain: 0.7, at: 0.08 } );

	}

	shellBounce( k ) {

		if ( ! this.ctx || ! this.enabled ) return;
		const d = this.out( null, 0.12 * k );
		this.tone( d, { f: 2800 + Math.random() * 1200, dur: 0.07, gain: 0.5 } );
		this.burst( d, { dur: 0.03, f: 1200, q: 1, gain: 0.6 } );

	}

	// ---------------------------------------------------------------- weather beds
	ambience() {

		const c = this.ctx;
		const loop = ( type, f, q ) => {

			const src = c.createBufferSource();
			src.buffer = this.noise;
			src.loop = true;
			const flt = c.createBiquadFilter();
			flt.type = type;
			flt.frequency.value = f;
			flt.Q.value = q;
			const g = c.createGain();
			g.gain.value = 0;
			src.connect( flt ).connect( g ).connect( this.master );
			src.start();
			return { flt, g };

		};

		this.windBed = loop( 'bandpass', 400, 0.8 );
		this.windWhistle = loop( 'bandpass', 900, 12 );
		this.rainBed = loop( 'highpass', 2500, 0.5 );

	}

	update( dt, weather, knight ) {

		this.wet = weather.wetness.value;
		if ( ! this.ctx ) return;
		const s = knight.windSpeed || 0;
		const t = this.ctx.currentTime;
		this.windBed.g.gain.setTargetAtTime( Math.min( 0.5, s * s * 0.002 ), t, 0.2 );
		this.windBed.flt.frequency.setTargetAtTime( 200 + s * 40, t, 0.3 );
		this.windWhistle.g.gain.setTargetAtTime( Math.max( 0, s - 9 ) * 0.01, t, 0.2 );
		this.windWhistle.flt.frequency.setTargetAtTime( 700 + s * 35 + Math.sin( t * 1.7 ) * 80, t, 0.2 );
		this.rainBed.g.gain.setTargetAtTime( weather.rain * 0.18, t, 0.5 );
		// rain ticking on the plates
		if ( weather.rain > 0.2 && Math.random() < weather.rain * dt * 30 ) {

			const d = this.out( null, 0.03 * weather.rain );
			this.tone( d, { f: 3500 + Math.random() * 3000, dur: 0.03, gain: 0.5 } );

		}

	}

}
