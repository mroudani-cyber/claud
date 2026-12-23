shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
#include "plantmove.gdshaderinc"
#include "relief.gdshaderinc"
// bark, rock, wood, metal: scanned things. Rain wets them, water stains them, fire chars them.
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tn : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3( 1. ); uniform float gray = 0.; uniform float stiff = 0.; uniform float moss = 0.; uniform float has_col = 0.; uniform float loose = 0.; // loose = single object: custom data comes from the instance uniform
uniform float deep = .010;  // metres from the highest point of the scan to the lowest
uniform float puff = 0.;  // 1: a fine sleeve whose every point is moved to the height of its bark
uniform sampler2DArray gc : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2DArray gn : filter_linear_mipmap_anisotropic, repeat_enable; uniform vec4 grain = vec4( 0. );  // fine stone over a big rock: strength, metres per picture, which scan, a wider second one
uniform vec2 range = vec2( 0., 1e5 );
instance uniform vec4 state = vec4( .5, 0., 0., 0. ); // seed, hidden, burnt, wet
varying vec4 st; varying float fade; varying highp vec3 wp;
void vertex() {
	highp vec3 root = MODEL_MATRIX[ 3 ].xyz; st = loose > .5 ? state : INSTANCE_CUSTOM; float d = distance( root, EYE ); fade = loose > .5 ? 1. : min( smoothstep( range.x - .7, range.x + .7, d ) + step( range.x, .01 ), smoothstep( range.y + .7, range.y - ( stiff > 0. ? .7 : range.y * .1 ), d ) );
	if ( st.y > .5 || fade <= .002 ) VERTEX = vec3( 0. ); else {
		if ( puff > .5 ) { float h = textureLod( tc, UV, 3.6 ).a * .7 + textureLod( tc, UV, 5. ).a * .3, k = 1. - smoothstep( .05, .35, COLOR.r ); VERTEX += NORMAL * ( ( .004 + h * deep * 1.35 * smoothstep( 9., 6., distance( ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz, EYE ) ) ) * k / length( MODEL_MATRIX[ 1 ].xyz ) ); }
		highp vec3 w = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; if ( stiff > 0. ) { w = sway( w, root, COLOR.rgb, length( MODEL_MATRIX[ 1 ].xyz ), stiff ); VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; } wp = w;
	}
}
// stone laid on from three sides: how much lighter or darker (x), how high (y); bends the normal, and finds its own shade
vec2 stone( highp vec3 p, vec3 g, float per, float k, float power, inout vec3 bend, inout float shade ) {
	vec3 w = pow( abs( g ), vec3( 5. ) ); w /= w.x + w.y + w.z; vec2 o = vec2( 0. ); highp vec3 q = p / per;
	for ( int i = 0; i < 3; i++ ) {
		float a = i == 0 ? w.x : i == 1 ? w.y : w.z; if ( a < .07 ) continue;
		highp vec2 u = i == 0 ? vec2( q.z, -q.y ) : i == 1 ? q.xz : vec2( q.x, -q.y ); vec2 dx = dFdx( u ), dy = dFdy( u ); vec4 c = textureGrad( gc, vec3( u, k ), dx, dy ); vec2 n = textureGrad( gn, vec3( u, k ), dx, dy ).xy * 2. - 1.;
		vec3 even = textureLod( gc, vec3( u, k ), 6.5 ).rgb; o += a * vec2( dot( c.rgb, vec3( .3, .59, .11 ) ) / max( dot( even, vec3( .3, .59, .11 ) ), .02 ), c.a ); bend += a * power * ( i == 0 ? vec3( 0., n.y, n.x ) : i == 1 ? vec3( n.x, 0., -n.y ) : vec3( n.x, n.y, 0. ) );
		if ( a > .4 && carve > 0 ) { vec3 s = sun_dir - g * dot( sun_dir, g ); vec2 t = ( i == 0 ? vec2( s.z, -s.y ) : i == 1 ? s.xz : vec2( s.x, -s.y ) ) * .016; float h = 0.; for ( int j = 1; j < 4; j++ ) h = max( h, textureGrad( gc, vec3( u + t * float( j ), k ), dx, dy ).a - c.a - .07 * float( j ) ); shade *= 1. - clamp( h * 2.6, 0., .75 ) * power; }
	}
	return o;
}
void fragment() {
	float fade_ = loose > .5 || IN_SHADOW_PASS ? fade : min( fade, max( veil( wp, CAMERA_POSITION_WORLD ), .12 ) ); if ( fade_ < .999 && fract( 52.9829 * fract( dot( FRAGCOORD.xy, vec2( .06711056, .00583715 ) ) ) ) > fade_ ) discard;
	vec2 uv = UV, dx = dFdx( UV ), dy = dFdy( UV ); lit_ = 1.; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); float pit = 0., go = reach_( length( VERTEX ), deep ), D = deep * go * ( puff > .5 ? .40 : 1. );
	if ( D > .0006 ) { vec3 gu, gv, G = normalize( NORMAL ); slopes( VERTEX, UV, G, gu, gv ); if ( stiff > 0. ) D *= min( 1.25 / max( max( length( gu ), length( gv ) ), .01 ), 1. );  // finer bark on a thinner limb is shallower too
		vec3 a = sink( G, VIEW ) * D, b = rise( G, ( VIEW_MATRIX * vec4( sun_dir, 0. ) ).xyz ) * D; vec2 e = vec2( dot( gu, a ), dot( gv, a ) ); pit = carve_one( tc, UV, dx, dy, e, vec2( dot( gu, b ), dot( gv, b ) ), go * mix( 1.25, .7, abs( dot( G, VIEW ) ) ), lit_ ); uv += e * pit; pit *= go; }
	vec4 c4 = textureGrad( tc, uv, dx, dy ); vec3 c = c4.rgb; float low = ( 1. - c4.a ) * ( 1. - c4.a ) * smoothstep( .002, .012, deep ); c *= mix( 1., .42, low ); vec4 n = textureGrad( tn, uv, dx, dy ); vec3 nm = vec3( n.xy * 2. - 1., 0. ); nm.z = sqrt( max( 1. - dot( nm.xy, nm.xy ), .05 ) ); vec3 N = sane( normalize( TANGENT * nm.x + BINORMAL * nm.y + NORMAL * nm.z ), normalize( NORMAL ) ), W = normalize( ( INV_VIEW_MATRIX * vec4( N, 0. ) ).xyz ); float metal = 1. - n.a, rough = n.b;
	if ( grain.x > 0. ) {
		float dv = length( VERTEX ), k1 = grain.x * ( 1. - smoothstep( grain.y * 9., grain.y * 24., dv ) ), k2 = grain.w > 0. ? grain.x * ( 1. - smoothstep( grain.w * 12., grain.w * 34., dv ) ) : 0.; vec3 b = vec3( 0. ), g0 = W;
		if ( k2 > .01 ) { vec2 o = stone( wp, g0, grain.w, 4., k2 * .9, b, lit_ ); c *= mix( 1., clamp( o.x, .3, 1.9 ), k2 * .8 ); low = max( low, ( 1. - o.y ) * ( 1. - o.y ) * k2 * .7 ); c *= mix( 1., .60, ( 1. - o.y ) * ( 1. - o.y ) * k2 ); }
		if ( k1 > .01 ) { vec2 o = stone( wp + 3.7, g0, grain.y, grain.z, k1, b, lit_ ); c *= mix( 1., clamp( o.x, .35, 1.8 ), k1 * .75 ); low = max( low, ( 1. - o.y ) * ( 1. - o.y ) * k1 * .6 ); }
		W = normalize( W + b ); N = normalize( ( VIEW_MATRIX * vec4( W, 0. ) ).xyz );
	}
	c = mix( vec3( dot( c, vec3( .3, .59, .11 ) ) ), c, 1. - gray ) * tint * ( .9 + st.x * .2 );
	if ( moss > 0. ) { float k = smoothstep( .35, .8, W.y + ( texture( noise_map, wp.xz * .6 + wp.y * .3 ).b - .5 ) * 1.1 ) * moss; vec3 g = mix( vec3( .035, .055, .012 ), vec3( .10, .13, .03 ), texture( noise_map, wp.xz * 2.3 ).b ); c = mix( c, g, k ); rough = mix( rough, .95, k ); }
	float w_ = max( max( wet * mix( .35, 1., smoothstep( -.2, .6, W.y ) ), st.w ), 0. ); vec4 wl = vec4( 0. ); if ( wp.y < .5 ) w_ = max( w_, smoothstep( .45, .15, wp.y ) ); float fr = texelFetch( water_map, clamp( ivec2( round( ( wp.xz + LAND * .5 ) / LCELL ) ), ivec2( 0 ), ivec2( LN - 1 ) ), 0 ).r; if ( fr > -100. ) w_ = max( w_, smoothstep( .22, .05, wp.y - fr ) );
	c = mix( c, vec3( .018, .016, .015 ), st.z * .92 ); ALBEDO = c * mix( 1., .55, w_ * ( 1. - metal ) ); ROUGHNESS = clamp( mix( rough, mix( .30, rough * .7, .3 ), w_ * .85 ), .04, 1. ); METALLIC = metal; SPECULAR = .45; spec_ = .45; NORMAL = N; if ( metal > .3 ) RADIANCE = street_mirror( land_mirror( ( INV_VIEW_MATRIX * vec4( reflect( -VIEW, N ), 0. ) ).xyz, ROUGHNESS ), wp, ( INV_VIEW_MATRIX * vec4( reflect( -VIEW, N ), 0. ) ).xyz, ROUGHNESS ); float ao = has_col > .5 ? COLOR.a : 1.; AO = ao * ( 1. - .7 * max( pit * pit, low ) ); AO_LIGHT_AFFECT = .3; TOWN_AIR
}
