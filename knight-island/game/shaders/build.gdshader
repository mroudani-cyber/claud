shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
#include "relief.gdshaderinc"
// masonry, plaster, timber and roof tiles: scans laid on from the side a face looks to
uniform sampler2DArray colors : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normals : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float layer = 0.; uniform float size = 2.; uniform vec3 tint = vec3( 1. ); uniform float moss = 0.; uniform float grime = .5; uniform bool local = false; uniform float second = -1.; uniform float relief = 1.; uniform float deep = .04;
varying highp vec3 wp; varying vec3 wn; varying vec3 lp; varying vec3 ln; varying float seed;
void vertex() { highp vec4 w = MODEL_MATRIX * vec4( VERTEX, 1. ); wp = w.xyz; wn = normalize( ( MODEL_MATRIX * vec4( NORMAL, 0. ) ).xyz ); seed = hash1( MODEL_MATRIX[ 3 ].xz * 3.1 ); lp = local ? VERTEX * length( MODEL_MATRIX[ 1 ].xyz ) + seed * 7. : wp; ln = local ? NORMAL : wn; }
void lay( float L, vec3 q, vec3 dx, vec3 dy, vec3 a, float s, out vec3 c, out vec4 r, out vec3 d ) {
	vec2 u[ 3 ] = vec2[]( q.zy, q.xz, q.xy ); c = vec3( 0. ); r = vec4( 0. ); d = vec3( 0. );
	for ( int k = 0; k < 3; k++ ) { float w = a[ k ]; if ( w < .02 ) continue; vec2 uv = u[ k ] / s, gx = ( k == 0 ? dx.zy : k == 1 ? dx.xz : dx.xy ) / s, gy = ( k == 0 ? dy.zy : k == 1 ? dy.xz : dy.xy ) / s; if ( k != 1 ) { uv.y = -uv.y; gx.y = -gx.y; gy.y = -gy.y; } vec4 cc = textureGrad( colors, vec3( uv, L ), gx, gy ), nn = textureGrad( normals, vec3( uv, L ), gx, gy ); c += cc.rgb * w; r += vec4( cc.a, nn.z, nn.w, 0. ) * w; vec2 t = nn.xy * 2. - 1.; d += ( k == 0 ? vec3( 0., t.y, t.x ) : k == 1 ? vec3( t.x, 0., t.y ) : vec3( t.x, t.y, 0. ) ) * w; }
}
void fragment() {
	vec3 a = pow( abs( normalize( ln ) ), vec3( 6. ) ); a /= a.x + a.y + a.z; vec3 c, d, q = lp, ex = dFdx( lp ), ey = dFdy( lp ); vec4 r; lit_ = 1.; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); float pit = 0., go = reach_( length( VERTEX ), deep ), top = max( a.x, max( a.y, a.z ) ), D = deep * go * smoothstep( .5, .85, top );
	if ( D > .001 ) { vec3 G = normalize( wn ), V = normalize( CAMERA_POSITION_WORLD - wp ), m = sink( G, V ) * D, b = rise( G, sun_dir ) * D; if ( local ) { mat3 R = mat3( normalize( MODEL_MATRIX[ 0 ].xyz ), normalize( MODEL_MATRIX[ 1 ].xyz ), normalize( MODEL_MATRIX[ 2 ].xyz ) ); m = m * R; b = b * R; }
		vec2 f = vec2( 1., -1. ); bool X = a.x == top, Y = a.y == top; vec2 uv = X ? lp.zy * f : Y ? lp.xz : lp.xy * f, gx = X ? ex.zy * f : Y ? ex.xz : ex.xy * f, gy = X ? ey.zy * f : Y ? ey.xz : ey.xy * f, e = X ? m.zy * f : Y ? m.xz : m.xy * f, s = X ? b.zy * f : Y ? b.xz : b.xy * f; pit = carve_many( colors, layer, uv / size, gx / size, gy / size, e / size, s / size, go * mix( 1.25, .7, abs( dot( G, V ) ) ), lit_ ); q += m * pit; pit *= go; }
	lay( layer, q, ex, ey, a, size, c, r, d ); float n1 = texture( noise_map, vec2( wp.x + wp.z, wp.y ) * .09 ).b, n2 = texture( noise_map, wp.xz * .23 + wp.y * .17 ).a;
	if ( second >= 0. ) { vec3 c2, d2; vec4 r2; lay( second, q, ex, ey, a, size * 1.3, c2, r2, d2 ); float k = smoothstep( .52, .60, n2 + ( r.x - .5 ) * .2 ); c = mix( c, c2, k ); r = mix( r, r2, k ); d = mix( d, d2, k ); }
	{ float low = 1. - r.x; c *= mix( 1., .50, low * low * smoothstep( .01, .04, deep ) ); }  // little light finds the bottom of a joint
	vec3 N = normalize( wn + ( local ? ( MODEL_MATRIX * vec4( d, 0. ) ).xyz : d ) * relief ); c *= tint * ( .86 + .28 * ( local ? seed : n1 ) ); float g = height_at( wp.xz ), up = wp.y - g;
	c *= mix( 1., .62, grime * ( smoothstep( 1.1, 0., up ) * .8 + smoothstep( .45, .7, n1 ) * smoothstep( .3, -.5, wn.y ) * .5 ) ); float m = moss * smoothstep( .38, .75, N.y * .55 + n2 * .75 + smoothstep( 1.4, 0., up ) * .3 - .18 ); vec3 mc = mix( vec3( .030, .048, .010 ), vec3( .105, .135, .030 ), texture( noise_map, lp.xz * 1.7 + lp.y ).b ); c = mix( c, mc, m ); r.y = mix( r.y, .96, m );
	float w_ = wet * mix( .3, 1., smoothstep( -.1, .5, wn.y ) ); ALBEDO = c * mix( 1., .56, w_ ); ROUGHNESS = clamp( mix( r.y, .30, w_ * .8 ), .05, 1. ); SPECULAR = .42; spec_ = .42; NORMAL = normalize( ( VIEW_MATRIX * vec4( N, 0. ) ).xyz ); AO = ( smoothstep( .0, .55, r.z ) * .8 + .2 ) * ( 1. - .6 * pit ); AO_LIGHT_AFFECT = .35; TOWN_AIR
}
