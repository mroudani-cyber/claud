shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, alpha_to_coverage;
#include "body.gdshaderinc"
// strand cards: colour runs root to tip, light slides along the strand in two bands
uniform sampler2D tc : filter_linear_mipmap_anisotropic; uniform sampler2D tn : filter_linear_mipmap_anisotropic; uniform vec3 root_color : source_color = vec3( .1, .05, .03 ); uniform vec3 tip_color : source_color = vec3( .2, .1, .05 ); uniform float cut = .34; uniform float brow = 0.; uniform float flutter = 0.;
varying vec3 vn; varying vec3 vt;
varying float skyl;
void vertex() {
	highp vec3 w = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; if ( flutter > 0. ) { float k = COLOR.g * COLOR.g * flutter * clamp( wind.z * .08, .04, 1. ); w += vec3( wind.x, .15, wind.y ) * ( sin( TIME * 6. + COLOR.b * 40. + w.y * 9. ) * .6 + .3 ) * k * .02 + vec3( sin( TIME * 4.1 + COLOR.b * 70. ), 0., cos( TIME * 3.7 + COLOR.b * 50. ) ) * k * .008; VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; }
	wp = w; vn = normalize( ( MODELVIEW_MATRIX * vec4( NORMAL, 0. ) ).xyz ); vt = normalize( ( MODELVIEW_MATRIX * vec4( BINORMAL, 0. ) ).xyz );
}
void fragment() {
	vec4 t = texture( tc, UV ); vec4 n = texture( tn, UV ); vec2 mx = dFdx( UV ) * 1024., my = dFdy( UV ) * 1024.; float mip = max( .5 * log2( max( max( dot( mx, mx ), dot( my, my ) ), 1. ) ), 0. ); float a = t.a * ( UV.x > .75 ? 1. : 1. + mip * .30 ) * smoothstep( 1., .97, UV.y );
	ALPHA = clamp( a, 0., 1. ); ALPHA_SCISSOR_THRESHOLD = cut; ALPHA_ANTIALIASING_EDGE = cut * .8; ALPHA_TEXTURE_COORDINATE = UV * 1024.;
	vec3 N = normalize( vn ); vec3 T = normalize( vt ); N = normalize( N + cross( N, T ) * ( n.x * 2. - 1. ) * .5 ); float w = wetness( vec3( 0., 1., 0. ), UV ); float v = brow > .5 ? .55 : t.r; float len = brow > .5 ? 0. : COLOR.g;
	vec3 c = mix( root_color, tip_color, smoothstep( .1, 1., len ) ) * ( .35 + v * 1.05 ) * ( brow > .5 ? 1. : mix( .46, 1., COLOR.r ) ); c *= mix( 1., .45, w ); ALBEDO = c; NORMAL = N; ROUGHNESS = mix( .46, .28, w ) - v * .06; SPECULAR = .12; AO = mix( .45, 1., v ); AO_LIGHT_AFFECT = .5; BACKLIGHT = c * .5; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); TOWN_AIR
}
float band( vec3 T, vec3 H, float p ) { float d = dot( T, H ); return smoothstep( -1., 0., d ) * pow( max( 1. - d * d, 0. ), p * .5 ); }
void light() {
	float nl = dot( NORMAL, LIGHT ); vec3 T = normalize( vt ), H = normalize( LIGHT + VIEW ); float tl = dot( T, LIGHT ); float kk = sqrt( max( 1. - tl * tl, 0. ) );
	vec3 L = ( LIGHT_COLOR * ( LIGHT_IS_DIRECTIONAL ? skyl : 1. ) ) * ATTENUATION; DIFFUSE_LIGHT += L * ( clamp( nl * .75 + .25, 0., 1. ) * mix( 1., kk, .5 ) + BACKLIGHT * 2.5 * clamp( -nl, 0., 1. ) ) / 3.14159;
	float vis = clamp( nl * 1.4 + .35, 0., 1. ); float g = band( normalize( T + NORMAL * .10 ), H, mix( 150., 60., ROUGHNESS ) ) * .012, g2 = band( normalize( T - NORMAL * .14 ), H, mix( 26., 14., ROUGHNESS ) ) * .16;
	SPECULAR_LIGHT += L * vis * ( vec3( g ) + ALBEDO * g2 * 2. ) ;
}
