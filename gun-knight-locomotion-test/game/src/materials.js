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
	texture, normalize, transformNormalToView, normalMap, uv, length,
} from 'three/tsl';

/** Normal perturbed by a procedural height field (Mikkelsen's surface-gradient bump); scale: metres of relief. */
export const bumpNormal = Fn( ( [ h, scale ] ) => {

	const dHdxy = vec2( h.dFdx(), h.dFdy() ).mul( scale );
	// unnormalised: the height is in metres and the pixel footprint must stay in metres too
	const sx = positionView.dFdx();
	const sy = positionView.dFdy();
	const n = normalView;
	const r1 = sy.cross( n );
	const r2 = n.cross( sx );
	const det = sx.dot( r1 ).mul( faceDirection );
	const grad = det.sign().mul( dHdxy.x.mul( r1 ).add( dHdxy.y.mul( r2 ) ) );
	return det.abs().mul( n ).sub( grad ).normalize();

} );

/** The same, on top of a given view-space normal. */
export const bumpOn = Fn( ( [ h, scale, n ] ) => {

	const dHdxy = vec2( h.dFdx(), h.dFdy() ).mul( scale );
	// unnormalised: the height is in metres and the pixel footprint must stay in metres too
	const sx = positionView.dFdx();
	const sy = positionView.dFdy();
	const r1 = sy.cross( n );
	const r2 = n.cross( sx );
	const det = sx.dot( r1 ).mul( faceDirection );
	const grad = det.sign().mul( dHdxy.x.mul( r1 ).add( dHdxy.y.mul( r2 ) ) );
	return det.abs().mul( n ).sub( grad ).normalize();

} );

// ---------------------------------------------------------------- scanned steel
// CC0 scans from ambientCG, packed by tools/pack_textures.py:
//   steel_albedo  R Metal055A (worn steel: polishing swirls and scratches), G Metal046A
//                 (forged steel darkened by heat and oil, mottled), B rust from Metal053C
//   steel_rough   the same three roughness scans
//   normals       Metal055A, Metal046A (OpenGL convention)
// No UVs on forged plate: everything is projected on three axes in the part's own
// space and blended by the normal, so the pattern rides on the plate as it moves.
const loader = new THREE.TextureLoader();
const tex = {};
function scan( name ) {

	if ( ! tex[ name ] ) {

		const t = loader.load( `assets/tex/${ name }.jpg` );
		t.wrapS = t.wrapT = THREE.RepeatWrapping;
		t.colorSpace = THREE.NoColorSpace;
		t.anisotropy = 8;
		tex[ name ] = t;

	}

	return tex[ name ];

}

const triWeights = ( N ) => {

	const w = N.abs().pow( 4 );
	return w.div( w.x.add( w.y ).add( w.z ) );

};

/** Triplanar sample of a data texture (P, N in the part's space; scale in tiles per metre). */
const tri = ( t, P, N, scale ) => {

	const w = triWeights( N );
	const a = texture( t, P.zy.mul( scale ) );
	const b = texture( t, P.xz.mul( scale ) );
	const c = texture( t, P.xy.mul( scale ) );
	return a.mul( w.x ).add( b.mul( w.y ) ).add( c.mul( w.z ) );

};

/** Triplanar normal map, whiteout blend (Golus): returns the normal in the part's space. */
const triNormal = ( t, P, N, scale, strength ) => {

	const w = triWeights( N );
	const un = ( v ) => vec3( v.x.mul( 2 ).sub( 1 ).mul( strength ), v.y.mul( 2 ).sub( 1 ).mul( strength ), v.z.mul( 2 ).sub( 1 ) );
	const tx = un( texture( t, P.zy.mul( scale ) ) );
	const ty = un( texture( t, P.xz.mul( scale ) ) );
	const tz = un( texture( t, P.xy.mul( scale ) ) );
	const nx = vec3( tx.xy.add( N.zy ), tx.z.abs().mul( N.x ) );
	const ny = vec3( ty.xy.add( N.xz ), ty.z.abs().mul( N.y ) );
	const nz = vec3( tz.xy.add( N.xy ), tz.z.abs().mul( N.z ) );
	return normalize( nx.zyx.mul( w.x ).add( ny.xzy.mul( w.y ) ).add( nz.xyz.mul( w.z ) ) );

};

const lin = ( hex ) => new THREE.Color( hex ); // three converts sRGB hex to linear working space

// the blackened, oil-finished steel of the whole harness, sculpt and leg plates alike
const BLACKENED = { base: 0.17, rough: [ 0.42, 0.62 ], dark: 1 };

export function makeMaterials( wetness ) {

	const wear = vertexColor();
	const edge = clamp( wear.r.mul( 1.4 ), 0, 1 );
	const cavity0 = clamp( wear.g.mul( 1.6 ), 0, 1 );
	const cavity = cavity0;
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

	const N0 = attribute( 'normal', 'vec3' );
	const steel = ( { base, rough, dark = 0, scale = 6, cav = null, nrm = null, orm = null, rub = 0.85 } ) => {

		// Forged plate:
		//   - the scanned surface (polishing swirls and scratches on bright steel, the
		//     mottled heat-and-oil darkening on blackened steel);
		//   - shallow hammer dimples from the forging;
		//   - bright steel rubbed through on edges and ridges, grime and rust only in
		//     the seams;
		//   - a water film in the rain.
		const m = new THREE.MeshPhysicalNodeMaterial();
		const cavity = cav || cavity0;
		const off = vec3( seed.mul( 3.7 ), seed.mul( 1.3 ), seed.mul( 5.1 ) ); // each plate its own patch of the scan
		const Q = P.add( off );
		const alb = tri( scan( 'steel_albedo' ), Q, N0, scale );
		const rgh = tri( scan( 'steel_rough' ), Q, N0, scale );
		const bright = alb.r, mott = alb.g;
		const rustTex = tri( scan( 'steel_albedo' ), Q.mul( 0.6 ).add( 0.37 ), N0, scale ).b;
		// hammer marks: overlapping shallow dimples a couple of centimetres across
		const dim = mx_worley_noise_float( Q.mul( 42 ) );
		const dim2 = mx_worley_noise_float( Q.mul( 97 ).add( 4.1 ) );
		const hammer = dim.mul( 0.7 ).add( dim2.mul( 0.3 ) );
		// rust: only where water and dirt sit (cavities, under rims), patchy
		const rust = smoothstep( 0.62, 0.9, rustTex.mul( cavity.mul( 1.15 ).add( 0.12 ) ).add( mx_noise_float( Q.mul( 18 ) ).mul( 0.12 ) ) );
		// steel colour: specular F0 of iron is about 0.53-0.58; heat and oil darken it (dark = 1)
		const f0 = mix( float( base ), float( base * 0.55 ), mott.sub( 0.5 ).mul( dark * 1.2 ) ).mul( mix( float( 0.9 ), float( 1.08 ), bright ) );
		let col = vec3( f0.mul( 0.98 ), f0, f0.mul( 1.02 ) );
		// rubbed bright through the dark finish where hands, straps and blows wear it
		col = mix( col, vec3( 0.52, 0.52, 0.53 ).mul( mix( float( 0.85 ), float( 1.1 ), bright ) ), edge.mul( dark ? rub : 0.35 ) );
		col = mix( col, col.mul( 0.35 ), cavity.mul( 0.7 ) ); // oil and dirt in the seams
		m.colorNode = mix( col, vec3( 0.13, 0.06, 0.028 ).mul( mix( float( 0.7 ), float( 1.2 ), rustTex ) ), rust );
		m.metalnessNode = mix( mix( float( 1 ), float( 0.7 ), cavity.mul( 0.6 ) ), float( 0 ), rust );
		const rScan = mix( rgh.r, rgh.g, float( dark ) );
		let r = float( rough[ 0 ] ).add( rScan.mul( rough[ 1 ] - rough[ 0 ] ).mul( 1.6 ) );
		if ( orm ) r = mix( r, orm, 0.4 );
		r = r.sub( edge.mul( 0.1 ) ).add( cavity.mul( 0.25 ) );
		r = mix( r, float( 0.85 ), rust );
		m.roughnessNode = clamp( mix( r, float( 0.07 ), wet.mul( 0.9 ).mul( rust.oneMinus() ) ), 0.05, 1 );
		// normal: the scan's micro-relief in the part's space, then the hammer dimples on top
		if ( nrm ) {

			// a sculpted surface brings its own relief: the scan and the hammer only as fine grain on it
			m.normalNode = bumpOn( hammer.mul( 0.35 ).add( bright.mul( 0.5 ) ).add( rust.mul( 0.6 ) ), 0.0005, nrm );
			return m;

		}

		const nObj = triNormal( scan( dark ? 'Metal046A_normal' : 'Metal055A_normal' ), Q, N0, scale, 1.5 );
		const nView = transformNormalToView( nObj ).normalize();
		m.normalNode = bumpOn( hammer.mul( 0.9 ).add( rust.mul( 0.6 ) ), 0.0011, nView );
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

	// the sculpted armour: the same blackened steel, with the sculpt's own engraving (its
	// normal map), its baked occlusion as the grime in the recesses, and its roughness map
	const sculpt = ( src ) => {

		// its wear colour (edges, occlusion, seed, and the cloth mask in alpha) was measured on
		// its geometry in Blender: its colour map has baked light in it and is not used
		const nrm = src.normalMap ? normalMap( texture( src.normalMap ) ) : null;
		const m = steel( { ...BLACKENED, scale: 5, nrm, rub: 0.45 } );
		const cloth = smoothstep( 0.35, 0.65, wear.a );
		const f = fabric( [ 0.03, 0.03, 0.033 ], 0.92, false, 650 );   // heavy charcoal wool
		m.colorNode = mix( m.colorNode, f.colorNode, cloth );
		m.metalnessNode = mix( m.metalnessNode, float( 0 ), cloth );
		m.roughnessNode = mix( m.roughnessNode, f.roughnessNode, cloth );
		m.name = 'sculpt';
		return m;

	};

	return {
		_sculpt: sculpt,
		gunmetal: steel( { ...BLACKENED, rub: 0.45 } ),
		steel_bright: steel( { base: 0.55, rough: [ 0.2, 0.38 ] } ),
		blade: steel( { base: 0.57, rough: [ 0.08, 0.18 ], scale: 5 } ),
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

/** The MakeHuman eyes: the ball samples the iris, and the cornea over it samples the pale
 * swatch in the texture's corner; drawn opaque, that swatch hides the iris as a white glare.
 * The cornea is cut away and the ball keeps a wet, glossy finish. */
function eyeMaterial( map ) {

	const m = new THREE.MeshPhysicalNodeMaterial( { roughness: 0.12, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.03 } );
	const t = texture( map );
	m.colorNode = t.rgb;
	m.opacityNode = smoothstep( 0.07, 0.09, length( uv().sub( vec2( 0.93, 0.93 ) ) ) );
	m.alphaTest = 0.5;
	m.envMapIntensity = 0.6;
	return m;

}

/** Every mesh of the knight gets its runtime material by the name Blender gave it. */
export function applyMaterials( root, mats ) {

	const missing = new Set();
	root.traverse( ( o ) => {

		if ( ! o.isMesh ) return;
		const list = Array.isArray( o.material ) ? o.material : [ o.material ];
		const out = list.map( ( m ) => {

			const key = m.name.replace( /\.\d+$/, '' );
			if ( key === 'Human.high-poly' && m.map ) return ( mats._eye ||= eyeMaterial( m.map ) );
			if ( key.startsWith( 'tripo' ) && mats._sculpt ) return ( mats[ key ] ||= mats._sculpt( m ) );
			if ( ! mats[ key ] ) missing.add( key );
			return mats[ key ] || m;

		} );
		o.material = Array.isArray( o.material ) ? out : out[ 0 ];
		// meshes without the baked wear colour read as "no wear", not "all worn"
		const g = o.geometry;
		if ( ! g.attributes.color ) {

			const c = new Float32Array( g.attributes.position.count * 4 );
			for ( let i = 0; i < c.length; i += 4 ) c[ i + 2 ] = 0.5, c[ i + 3 ] = 0; // alpha: the cloth mask of the sculpt (none)
			g.setAttribute( 'color', new THREE.BufferAttribute( c, 4 ) );

		}

		o.castShadow = true;
		o.receiveShadow = true;

	} );
	return [ ...missing ];

}
