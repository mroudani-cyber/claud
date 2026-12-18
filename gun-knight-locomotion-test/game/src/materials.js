// Runtime PBR materials for the knight, his kit and the arena, written in TSL.
//
// Every knight mesh carries a 'wear' vertex colour baked in Blender:
//   R  convexity: edges and ridges, where use polishes the steel bright
//   G  cavity: hollows and seams, where oil, dust and grime collect
//   B  a random value per part, so no two plates weather alike
// The shaders add procedural micro-scratches, pitting, leather cracks and the
// quilting of the gambeson, and the shared wetness uniform (rain) darkens
// porous materials by 40 % and slicks steel down to roughness 0.06.
import * as THREE from 'three/webgpu';
import {
	Fn, float, vec2, vec3, vec4, mix, clamp, smoothstep, abs, max, min, sin, fract, floor, dot, pow,
	positionLocal, positionWorld, positionView, normalView, vertexColor, faceDirection,
	mx_noise_float, mx_fractal_noise_float, mx_worley_noise_float, uniform, attribute,
} from 'three/tsl';

/** Normal perturbed by a procedural height field (Mikkelsen's surface-gradient bump). */
export const bumpNormal = Fn( ( [ h, scale ] ) => {

	const dHdxy = vec2( h.dFdx(), h.dFdy() ).mul( scale );
	const sx = positionView.dFdx().normalize();
	const sy = positionView.dFdy().normalize();
	const n = normalView;
	const r1 = sy.cross( n );
	const r2 = n.cross( sx );
	const det = sx.dot( r1 ).mul( faceDirection );
	const grad = det.sign().mul( dHdxy.x.mul( r1 ).add( dHdxy.y.mul( r2 ) ) );
	return det.abs().mul( n ).sub( grad ).normalize();

} );

const lin = ( hex ) => new THREE.Color( hex ); // three converts sRGB hex to linear working space

export function makeMaterials( wetness ) {

	const wear = vertexColor();
	const edge = clamp( wear.r.mul( 1.4 ), 0, 1 );
	const cavity = clamp( wear.g.mul( 1.6 ), 0, 1 );
	const seed = wear.b;
	// the rest-pose position attribute, not positionLocal: skinning moves that, and the
	// patterns would swim over the cloth as the limbs bend
	const P = attribute( 'position', 'vec3' );
	const wet = wetness;

	// micro-scratches: fine streaks stretched along one direction, rotated per part
	const scratches = Fn( ( [ p, scale ] ) => {

		const a = seed.mul( 6.283 );
		const q = vec2( p.x.mul( a.cos() ).add( p.z.mul( a.sin() ) ), p.y.add( p.x.mul( 0.3 ) ) );
		const n = mx_noise_float( vec3( q.x.mul( scale ), q.y.mul( float( scale ).mul( 0.04 ) ), seed.mul( 40 ) ) );
		return smoothstep( 0.42, 0.62, abs( n ) );

	} );

	const steel = ( { base, rough, aniso = 0.45, blue = 0 } ) => {

		const m = new THREE.MeshPhysicalNodeMaterial();
		const broad = mx_fractal_noise_float( P.mul( 7 ).add( seed.mul( 13 ) ), 3, 2, 0.5 ).mul( 0.5 ).add( 0.5 );
		const pits = smoothstep( 0.72, 0.9, mx_noise_float( P.mul( 160 ).add( seed.mul( 7 ) ) ).mul( 0.5 ).add( 0.5 ) );
		const scr = scratches( P, 900 );
		// oil-rubbed steel: dark, a little warm in the hollows, bright where edges are worn
		const c0 = vec3( base[ 0 ], base[ 1 ], base[ 2 ] ).mul( mix( float( 0.82 ), float( 1.12 ), broad ) );
		let col = mix( c0, vec3( 0.42, 0.42, 0.43 ), edge.mul( 0.65 ).add( scr.mul( 0.08 ) ) );
		col = mix( col, vec3( 0.05, 0.042, 0.035 ), cavity.mul( 0.75 ).add( pits.mul( 0.4 ) ) );
		if ( blue ) col = mix( col, col.mul( vec3( 0.85, 0.95, 1.15 ) ), blue );
		m.colorNode = col;
		m.metalnessNode = mix( float( 1 ), float( 0.55 ), cavity.mul( 0.6 ) ); // grime in the seams is not metal
		let r = float( rough[ 0 ] ).add( float( rough[ 1 ] - rough[ 0 ] ).mul( broad ) );
		r = r.sub( edge.mul( 0.12 ) ).add( scr.mul( 0.1 ) ).add( cavity.mul( 0.3 ) );
		// rain: a water film over the steel
		m.roughnessNode = clamp( mix( r, float( 0.06 ), wet.mul( 0.92 ) ), 0.04, 1 );
		void aniso; // anisotropy needs UV tangents, which the plates do not have: the brushed look is in the scratches
		m.normalNode = bumpNormal( pits.mul( - 0.6 ).add( broad.mul( 0.3 ) ), 0.0018 );
		return m;

	};

	const brass = () => {

		const m = new THREE.MeshPhysicalNodeMaterial();
		const broad = mx_fractal_noise_float( P.mul( 11 ).add( seed.mul( 5 ) ), 3, 2, 0.5 ).mul( 0.5 ).add( 0.5 );
		let col = mix( vec3( 0.48, 0.33, 0.13 ), vec3( 0.62, 0.46, 0.22 ), edge );
		col = mix( col, vec3( 0.13, 0.12, 0.06 ), cavity.mul( 0.8 ).add( broad.mul( 0.25 ) ) ); // tarnish
		m.colorNode = col;
		m.metalnessNode = float( 1 );
		m.roughnessNode = clamp( mix( float( 0.32 ).add( cavity.mul( 0.3 ) ).sub( edge.mul( 0.1 ) ), float( 0.08 ), wet.mul( 0.85 ) ), 0.05, 1 );
		return m;

	};

	const leather = ( tone = [ 0.055, 0.03, 0.017 ] ) => {

		const m = new THREE.MeshPhysicalNodeMaterial();
		// cracked grain: worley cells, deepest across the hollows where it flexes
		const cell = mx_worley_noise_float( P.mul( 140 ).add( seed.mul( 3 ) ) );
		const cracks = smoothstep( 0.0, 0.12, cell ).oneMinus().mul( mix( float( 0.35 ), float( 1 ), cavity ) );
		const grain = mx_fractal_noise_float( P.mul( 420 ), 2, 2, 0.5 ).mul( 0.5 ).add( 0.5 );
		let col = vec3( tone[ 0 ], tone[ 1 ], tone[ 2 ] ).mul( mix( float( 0.75 ), float( 1.25 ), grain ) );
		col = mix( col, col.mul( 1.9 ).add( vec3( 0.03, 0.02, 0.01 ) ), edge.mul( 0.5 ) ); // scuffed, lighter edges
		col = mix( col, col.mul( 0.35 ), cracks.mul( 0.7 ) );
		m.colorNode = col.mul( mix( float( 1 ), float( 0.6 ), wet ) ); // wet leather: 40 % darker
		m.metalnessNode = float( 0 );
		m.roughnessNode = clamp( mix( float( 0.55 ).add( cracks.mul( 0.2 ) ).sub( edge.mul( 0.1 ) ), float( 0.22 ), wet ), 0.1, 1 );
		m.sheen = 0.15;
		m.normalNode = bumpNormal( cracks.mul( - 1 ).add( grain.mul( 0.3 ) ), 0.0012 );
		return m;

	};

	const fabric = ( tone, rough = 0.88, quilt = false, weave = 900 ) => {

		const m = new THREE.MeshPhysicalNodeMaterial();
		// micro-weave: two crossing sine gratings
		const w = sin( P.x.add( P.z ).mul( weave ) ).mul( sin( P.y.sub( P.z.mul( 0.5 ) ).mul( weave ) ) ).mul( 0.5 ).add( 0.5 );
		let h = w.mul( 0.25 );
		let col = vec3( tone[ 0 ], tone[ 1 ], tone[ 2 ] );
		if ( quilt ) {

			// diamond quilting of the gambeson: stitched channels every 6 cm
			const d1 = abs( fract( P.y.add( P.x ).mul( 12 ) ).sub( 0.5 ) );
			const d2 = abs( fract( P.y.sub( P.x ).mul( 12 ) ).sub( 0.5 ) );
			const ch = min( d1, d2 );
			const puff = smoothstep( 0.0, 0.22, ch );
			h = h.add( puff );
			col = col.mul( mix( float( 0.55 ), float( 1.05 ), puff ) );

		}

		const dirt = mx_fractal_noise_float( P.mul( 5 ), 3, 2, 0.5 ).mul( 0.5 ).add( 0.5 );
		col = col.mul( mix( float( 0.8 ), float( 1.15 ), dirt ) ).mul( mix( float( 0.9 ), float( 1.1 ), w ) );
		m.colorNode = col.mul( mix( float( 1 ), float( 0.6 ), wet ) );
		m.metalnessNode = float( 0 );
		m.roughnessNode = clamp( mix( float( rough ), float( rough * 0.7 ), wet ), 0.2, 1 );
		m.sheen = 0.4;
		m.sheenRoughness = 0.6;
		m.sheenColor = new THREE.Color( tone[ 0 ] * 3, tone[ 1 ] * 3, tone[ 2 ] * 3 );
		m.normalNode = bumpNormal( h, quilt ? 0.006 : 0.0015 );
		return m;

	};

	const mail = () => {

		const m = new THREE.MeshPhysicalNodeMaterial();
		// riveted rings: a dense cell pattern, each ring a raised torus
		const q = P.mul( 110 );
		const cell = mx_worley_noise_float( q );
		const ring = smoothstep( 0.25, 0.4, cell ).mul( smoothstep( 0.75, 0.55, cell ) );
		m.colorNode = mix( vec3( 0.06, 0.055, 0.05 ), vec3( 0.32, 0.32, 0.33 ), ring.mul( mix( float( 0.6 ), float( 1 ), edge ) ) );
		m.metalnessNode = mix( float( 0.4 ), float( 1 ), ring );
		m.roughnessNode = mix( mix( float( 0.75 ), float( 0.38 ), ring ), float( 0.1 ), wet.mul( 0.8 ) );
		m.normalNode = bumpNormal( ring, 0.004 );
		return m;

	};

	const wood = () => {

		const m = new THREE.MeshPhysicalNodeMaterial();
		// walnut: long grain along the stock, oil finish
		const g = mx_noise_float( vec3( P.x.mul( 60 ), P.y.mul( 60 ), P.z.mul( 4 ) ) ).mul( 0.5 ).add( 0.5 );
		const fig = sin( P.x.mul( 300 ).add( g.mul( 9 ) ) ).mul( 0.5 ).add( 0.5 );
		let col = mix( vec3( 0.06, 0.028, 0.012 ), vec3( 0.15, 0.075, 0.032 ), fig.mul( 0.6 ).add( g.mul( 0.4 ) ) );
		col = mix( col, col.mul( 1.6 ), edge.mul( 0.4 ) );
		m.colorNode = col.mul( mix( float( 1 ), float( 0.75 ), wet ) );
		m.roughnessNode = mix( float( 0.42 ), float( 0.18 ), wet );
		m.clearcoat = 0.25;
		m.clearcoatRoughness = 0.4;
		m.normalNode = bumpNormal( fig, 0.0006 );
		return m;

	};

	const paint = ( tone ) => {

		// painted steel, the paint chipped off the edges and scratched through to the metal
		const m = new THREE.MeshPhysicalNodeMaterial();
		const n = mx_fractal_noise_float( P.mul( 26 ).add( seed.mul( 9 ) ), 4, 2, 0.5 ).mul( 0.5 ).add( 0.5 );
		const chip = smoothstep( 0.55, 0.6, edge.mul( 0.8 ).add( n.mul( 0.55 ) ) );
		const scr = scratches( P, 500 );
		const bare = max( chip, scr.mul( 0.5 ) );
		let col = vec3( tone[ 0 ], tone[ 1 ], tone[ 2 ] ).mul( mix( float( 0.8 ), float( 1.1 ), n ) );
		col = mix( col, vec3( 0.04, 0.03, 0.025 ), cavity.mul( 0.6 ) );
		m.colorNode = mix( col.mul( mix( float( 1 ), float( 0.75 ), wet ) ), vec3( 0.3, 0.3, 0.31 ), bare );
		m.metalnessNode = bare;
		m.roughnessNode = clamp( mix( mix( float( 0.62 ), float( 0.35 ), bare ), float( 0.08 ), wet.mul( 0.85 ) ), 0.05, 1 );
		m.normalNode = bumpNormal( chip.mul( - 1 ), 0.0015 );
		return m;

	};

	const simple = ( hex, metal, rough ) => {

		const m = new THREE.MeshPhysicalNodeMaterial( { color: lin( hex ), metalness: metal } );
		m.roughnessNode = mix( float( rough ), float( Math.min( rough, 0.08 ) ), wet.mul( 0.8 ) );
		return m;

	};

	return {
		gunmetal: steel( { base: [ 0.115, 0.118, 0.123 ], rough: [ 0.28, 0.45 ] } ),
		steel_bright: steel( { base: [ 0.36, 0.365, 0.37 ], rough: [ 0.2, 0.3 ], aniso: 0.3 } ),
		blade: steel( { base: [ 0.56, 0.565, 0.57 ], rough: [ 0.12, 0.2 ], aniso: 0.7 } ),
		mail: mail(),
		brass: brass(),
		leather: leather(),
		walnut: wood(),
		gambeson: fabric( [ 0.028, 0.028, 0.031 ], 0.85, true ),
		cloth_dark: fabric( [ 0.022, 0.02, 0.019 ], 0.9 ),
		tabard: fabric( [ 0.16, 0.035, 0.022 ], 0.88, false, 700 ),
		rope: fabric( [ 0.2, 0.15, 0.085 ], 0.92, false, 380 ),
		paint_blue: paint( [ 0.07, 0.1, 0.13 ] ),
		paint_red: paint( [ 0.2, 0.045, 0.025 ] ),
		shell_red: simple( 0x6a1810, 0, 0.5 ),
		bore: simple( 0x050505, 1, 0.6 ),
	};

}

/** Every mesh of the knight gets its runtime material by the name Blender gave it. */
export function applyMaterials( root, mats ) {

	const missing = new Set();
	root.traverse( ( o ) => {

		if ( ! o.isMesh ) return;
		const list = Array.isArray( o.material ) ? o.material : [ o.material ];
		const out = list.map( ( m ) => {

			const key = m.name.replace( /\.\d+$/, '' );
			if ( ! mats[ key ] ) missing.add( key );
			return mats[ key ] || m;

		} );
		o.material = Array.isArray( o.material ) ? out : out[ 0 ];
		// meshes without the baked wear colour read as "no wear", not "all worn"
		const g = o.geometry;
		if ( ! g.attributes.color ) {

			const c = new Float32Array( g.attributes.position.count * 4 );
			for ( let i = 0; i < c.length; i += 4 ) c[ i + 2 ] = 0.5, c[ i + 3 ] = 1;
			g.setAttribute( 'color', new THREE.BufferAttribute( c, 4 ) );

		}

		o.castShadow = true;
		o.receiveShadow = true;

	} );
	return [ ...missing ];

}
