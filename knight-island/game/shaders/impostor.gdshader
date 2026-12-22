shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, depth_prepass_alpha;
#include "land.gdshaderinc"
// far trees: photographs of the real mesh from eight sides, relit
uniform sampler2D tc : source_color, filter_linear_mipmap, repeat_disable; uniform sampler2D tn : filter_linear_mipmap, repeat_disable;
uniform float row = 0.; uniform float rows = 6.; uniform vec2 card = vec2( 10., 20. ); uniform float near = 45.; uniform float back = .5; uniform vec3 tint = vec3( 1. );
varying float seed; varying float fade; varying vec2 fr; varying float km; varying mat3 rot; varying float frost;
#include "sunlight.gdshaderinc"
void vertex() {
	highp vec3 root = MODEL_MATRIX[ 3 ].xyz; vec3 v = VIEW_MATRIX[ 3 ].xyz; vec3 eye = CAMERA_POSITION_WORLD; float d = distance( root, MAIN_CAM_INV_VIEW_MATRIX[ 3 ].xyz ); fade = smoothstep( near - .7, near + .7, d ); seed = INSTANCE_CUSTOM.x;
	if ( INSTANCE_CUSTOM.y > .5 || fade < .002 ) VERTEX = vec3( 0. ); else {
		vec3 fwd = PROJECTION_MATRIX[ 3 ][ 3 ] > .5 ? INV_VIEW_MATRIX[ 2 ].xyz : normalize( eye - root ); vec2 f = normalize( fwd.xz ); vec3 r = vec3( f.y, 0., -f.x ), X = normalize( MODEL_MATRIX[ 0 ].xyz ); float yaw = atan( -X.z, X.x ), sc = length( MODEL_MATRIX[ 1 ].xyz );
		float a = ( atan( f.x, f.y ) - yaw ) / 6.28318 * 8.; a = a - floor( a / 8. ) * 8.; fr = vec2( floor( a ), mod( floor( a ) + 1., 8. ) ); km = fract( a ); rot = mat3( r, vec3( 0., 1., 0. ), vec3( f.x, 0., f.y ) );
		vec4 c = vec4( UV.y, UV.y, .3, 1. ); vec3 w = root + ( r * ( UV.x - .5 ) * card.x + vec3( 0., 1., 0. ) * ( ( 1. - UV.y ) * card.y - card.y * .02 ) ) * sc; float up = ( 1. - UV.y ); w.xz += wind.xy * min( wind.z * wind.z * .0022, .5 ) * ( .35 + gust( root.xz ) * 1.3 ) * up * up * card.y * .05; if ( PROJECTION_MATRIX[ 3 ][ 3 ] > .5 ) w -= fwd * card.x * sc * .55 * smoothstep( .02, .4, up ); VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz;
	}
}
void fragment() {
	float dz = fract( 52.9829 * fract( dot( FRAGCOORD.xy, vec2( .06711056, .00583715 ) ) ) ); if ( fade < .999 && dz > fade ) discard; float f = dz < smoothstep( .38, .62, km ) ? fr.y : fr.x; vec2 sc_ = 1. / vec2( 8., rows ), gx = dFdx( UV ) * sc_, gy = dFdy( UV ) * sc_, uv = ( vec2( f, row ) + clamp( UV, .004, .996 ) ) * sc_; vec2 px = vec2( textureSize( tc, 0 ) ); float lod = max( 0., .5 * log2( max( dot( gx * px, gx * px ), dot( gy * px, gy * px ) ) ) );
	vec4 c = textureGrad( tc, uv, gx, gy ), n = textureGrad( tn, uv, gx, gy ); float a = c.a; vec3 nl = normalize( n.xyz * 2. - 1. ), ball = vec3( ( UV.x - .5 ) * 1.9, ( .42 - UV.y ) * 1.3, 0. ); ball.z = sqrt( max( .06, 1. - dot( ball, ball ) ) ); vec3 nm = rot * normalize( mix( nl, normalize( ball ), .55 * step( UV.y, .9 ) ) );  // the crown as a soft round mass, with its leaves on top
	 vec3 al = c.rgb / max( c.a, .08 ) * tint * ( 1. + ( seed - .5 ) * .3 ); al = mix( al, al * vec3( 1.25, 1.02, .55 ), clamp( season * ( fract( seed * 7.3 ) * 1.4 - .5 ), 0., .6 ) );
	ALPHA = a * ( 1. + lod * .30 ); ALPHA_SCISSOR_THRESHOLD = .30; ALBEDO = al * mix( 1., .72, wet ); ROUGHNESS = mix( .85, .5, wet ); SPECULAR = mix( .035, .10, wet ); NORMAL = normalize( ( VIEW_MATRIX * vec4( nm, 0. ) ).xyz ); BACKLIGHT = al * back * n.a; AO = mix( .45, 1., n.a ); AO_LIGHT_AFFECT = .2; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = SPECULAR; TOWN_AIR
}
