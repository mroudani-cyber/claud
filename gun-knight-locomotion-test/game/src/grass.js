// Grass: GPU-instanced clumps of blades on the open ground round the plaza.
//
// The clumps live in a 36 m square tile that wraps round the camera: each instance keeps
// its place modulo the tile, so wherever the knight goes he stands in the same density
// of grass and nothing is ever re-uploaded. Per clump, in the vertex shader:
//  - masked off the plaza, the lane and the ramp/stair block, thinned into bare patches;
//  - faded out towards the tile edge (the scanned forest floor carries on beyond);
//  - bent by the wind field's direction and gusts, each blade on its own phase;
//  - pushed aside and pressed down round the knight's feet.
import * as THREE from 'three/webgpu';
import {
	Fn, float, vec2, vec3, uniform, instancedBufferAttribute, positionLocal, uv, mix, smoothstep,
	abs, max, min, floor, sin, cos, length, normalize, mx_noise_float, time, transformNormalToView, step,
} from 'three/tsl';
import { LAYOUT } from './arena.js';

const TILE = 36;

/** One clump: `blades` tapered blades, `segs` segments each; uv.y = height along the blade. */
function clumpGeometry( blades = 6, segs = 4, seed = 7 ) {

	let s = seed;
	const rnd = () => ( s = ( s * 16807 ) % 2147483647 ) / 2147483647;
	const pos = [], uvs = [], idx = [];
	for ( let b = 0; b < blades; b ++ ) {

		const a = rnd() * Math.PI * 2;
		const r = rnd() * 0.06;
		const ox = Math.cos( a ) * r, oz = Math.sin( a ) * r;
		const h = 0.32 + rnd() * 0.38;
		const w = 0.016 + rnd() * 0.012;
		const face = rnd() * Math.PI;
		const fx = Math.cos( face ), fz = Math.sin( face );
		const lean = 0.08 + rnd() * 0.18; // each blade leans out a little and arches
		const lx = Math.cos( a ) * lean, lz = Math.sin( a ) * lean;
		const base = pos.length / 3;
		for ( let i = 0; i <= segs; i ++ ) {

			const t = i / segs;
			const hw = w * ( 1 - t * t ) * ( i === segs ? 0 : 1 );
			const cx = ox + lx * t * t, cz = oz + lz * t * t, cy = h * t * ( 1 - 0.15 * t );
			pos.push( cx - fx * hw, cy, cz - fz * hw, cx + fx * hw, cy, cz + fz * hw );
			uvs.push( 0, t, 1, t );
			if ( i < segs ) {

				const k = base + i * 2;
				idx.push( k, k + 1, k + 2, k + 1, k + 3, k + 2 );

			}

		}

	}

	const g = new THREE.BufferGeometry();
	g.setAttribute( 'position', new THREE.Float32BufferAttribute( pos, 3 ) );
	g.setAttribute( 'uv', new THREE.Float32BufferAttribute( uvs, 2 ) );
	g.setAttribute( 'normal', new THREE.Float32BufferAttribute( new Float32Array( pos.length ).fill( 0 ).map( ( _, i ) => ( i % 3 === 1 ? 1 : 0 ) ), 3 ) );
	g.setIndex( idx );
	return g;

}

export class Grass {

	constructor( scene, weather, count = 70000 ) {

		this.weather = weather;
		this.count = count;
		this.uCam = uniform( new THREE.Vector2() );
		this.uKnight = uniform( new THREE.Vector2( 1e4, 1e4 ) );
		this.uWind = uniform( new THREE.Vector3( 0, 0, 0 ) ); // toward, scaled by strength
		if ( ! count ) return;

		const geo = new THREE.InstancedBufferGeometry().copy( clumpGeometry() );
		geo.instanceCount = count;
		const offs = new Float32Array( count * 3 );
		let s = 12345;
		const rnd = () => ( s = ( s * 16807 ) % 2147483647 ) / 2147483647;
		// jittered grid: even cover, no clumping of clumps
		const n = Math.ceil( Math.sqrt( count ) ), cell = TILE / n;
		for ( let i = 0; i < count; i ++ ) {

			const gx = i % n, gz = Math.floor( i / n );
			offs[ i * 3 ] = - TILE / 2 + ( gx + rnd() ) * cell;
			offs[ i * 3 + 1 ] = - TILE / 2 + ( gz + rnd() ) * cell;
			offs[ i * 3 + 2 ] = rnd();

		}

		const inst = instancedBufferAttribute( new THREE.InstancedBufferAttribute( offs, 3 ) );
		const m = new THREE.MeshStandardNodeMaterial( { side: THREE.DoubleSide } );
		const L = LAYOUT;
		const wet = weather.wetness;

		const place = Fn( () => {

			const off = inst.xy, r = inst.z;
			// wrap into the tile centred on the camera
			const base = off.add( floor( this.uCam.sub( off ).div( TILE ).add( 0.5 ) ).mul( TILE ) );
			// no grass on the plaza, the lane or the ramp and stair block
			const ax = abs( base.x ), az = abs( base.y );
			const plaza = step( max( ax, az ), L.plaza + 0.6 );
			const lane = step( abs( base.x.sub( ( L.lane.x0 + L.lane.x1 ) / 2 ) ), ( L.lane.x1 - L.lane.x0 ) / 2 + 0.4 ).mul( step( L.lane.z0 - 0.5, base.y ) ).mul( step( base.y, L.lane.z1 + 0.5 ) );
			const block = step( abs( base.x.add( 20 ) ), 3.6 ).mul( step( base.y, 12 ) ).mul( step( - 28, base.y ) );
			const keep = float( 1 ).sub( max( plaza, max( lane, block ) ) );
			// bare patches and thick tussocks
			const patch = mx_noise_float( vec3( base.mul( 0.18 ), 3 ) );
			const dens = smoothstep( - 0.6, - 0.2, patch );
			const thin = step( r, dens.mul( 0.7 ).add( 0.3 ) );
			// fade out at the tile edge, where the next copy would pop in
			const d = length( base.sub( this.uCam ) );
			const fade = smoothstep( TILE / 2, TILE / 2 - 9, d ).mul( smoothstep( TILE / 2, TILE / 2 - 9, d ) );
			const tall = mix( float( 0.55 ), float( 1.25 ), r.mul( r ) ).mul( smoothstep( - 0.1, 0.4, patch ).mul( 0.5 ).add( 0.75 ) );
			const sc = keep.mul( thin ).mul( fade ).mul( tall );

			// turn the clump about its own axis
			const a = r.mul( 6.2832 * 7 );
			const ca = cos( a ), sa = sin( a );
			const lp = positionLocal;
			const local = vec3( lp.x.mul( ca ).sub( lp.z.mul( sa ) ), lp.y, lp.x.mul( sa ).add( lp.z.mul( ca ) ) ).mul( sc );
			const t = uv().y;
			const t2 = t.mul( t );

			// wind: a steady lean plus a travelling wave, each blade a little out of phase
			const ph = time.mul( 2.1 ).add( base.x.mul( 0.35 ) ).add( base.y.mul( 0.27 ) ).add( r.mul( 6 ) );
			const wave = sin( ph ).mul( 0.5 ).add( sin( ph.mul( 2.7 ).add( 1.3 ) ).mul( 0.2 ) ).add( 0.7 );
			const bend = vec2( this.uWind.x, this.uWind.z ).mul( wave ).mul( t2 ).mul( sc );

			// knight: blades within 70 cm lie away from his legs and down
			const toK = base.sub( this.uKnight );
			const dk = length( toK );
			const push = smoothstep( 0.75, 0.15, dk );
			const away = normalize( toK.add( vec2( 0.0001, 0 ) ) ).mul( push ).mul( 0.35 ).mul( t2 ).mul( sc );

			const b = bend.add( away );
			const drop = min( b.dot( b ).mul( 1.4 ), local.y.mul( 0.7 ) ).add( local.y.mul( push ).mul( 0.35 ) );
			return vec3( base.x.add( local.x ).add( b.x ), local.y.sub( drop ), base.y.add( local.z ).add( b.y ) );

		} );

		m.positionNode = place();
		const r = inst.z;
		const t = uv().y;
		// root in shade, mid green, tips paler and drier; some clumps straw-coloured
		const green = mix( vec3( 0.05, 0.075, 0.02 ), vec3( 0.17, 0.24, 0.06 ), smoothstep( 0, 0.5, t ) );
		const tip = mix( green, vec3( 0.32, 0.34, 0.12 ), smoothstep( 0.55, 1, t ) );
		const dry = mix( tip, tip.mul( vec3( 1.5, 1.2, 0.8 ) ), smoothstep( 0.7, 0.95, r ) );
		m.colorNode = dry.mul( mix( float( 1 ), float( 0.7 ), wet ) );
		m.roughnessNode = mix( float( 0.6 ), float( 0.25 ), wet );
		m.metalnessNode = float( 0 );
		m.aoNode = mix( float( 0.25 ), float( 1 ), smoothstep( 0, 0.6, t ) );
		// lit as a canopy: the normal leans up, so a blade edge-on to the sun is not black
		m.normalNode = transformNormalToView( normalize( vec3( sin( r.mul( 40 ) ).mul( 0.35 ), 1, cos( r.mul( 40 ) ).mul( 0.35 ) ) ) );

		const mesh = new THREE.Mesh( geo, m );
		mesh.frustumCulled = false;
		mesh.receiveShadow = true;
		mesh.name = 'grass';
		scene.add( mesh );
		this.mesh = mesh;

	}

	update( camera, knightPos ) {

		if ( ! this.mesh ) return;
		this.uCam.value.set( camera.position.x, camera.position.z );
		this.uKnight.value.set( knightPos.x, knightPos.z );
		const w = this.weather;
		const sp = w.speed * ( 1 + w.gust );
		const k = Math.min( 0.45, sp * 0.03 );
		this.uWind.value.set( Math.sin( w.direction ) * k, 0, Math.cos( w.direction ) * k );

	}

}
