shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert_wrap, specular_disabled, shadows_disabled;
#include "land.gdshaderinc"
// smoke, dust, spray: soft round billows that fade where they meet things
uniform sampler2D puff : filter_linear_mipmap, repeat_disable; uniform highp sampler2D depth_tex : hint_depth_texture, repeat_disable, filter_nearest; uniform float soft = .35; uniform float lit = 1.; uniform float hot = 0.;
varying vec2 u2; varying float mixk;
#define WRAP
#define NO_SHEEN
#include "sunlight.gdshaderinc"
void vertex() {
	float a = INSTANCE_CUSTOM.x; mat4 m = MODEL_MATRIX; float s = length( m[ 0 ].xyz ); vec3 r = INV_VIEW_MATRIX[ 0 ].xyz, u = INV_VIEW_MATRIX[ 1 ].xyz; float c = cos( a ), n = sin( a ); vec2 q = mat2( vec2( c, n ), vec2( -n, c ) ) * VERTEX.xy; highp vec3 w = m[ 3 ].xyz + ( r * q.x + u * q.y ) * s;
	VERTEX = ( inverse( m ) * vec4( w, 1. ) ).xyz; NORMAL = normalize( ( inverse( m ) * vec4( normalize( INV_VIEW_MATRIX[ 2 ].xyz + vec3( 0., .8, 0. ) ), 0. ) ).xyz ); mixk = INSTANCE_CUSTOM.y;
}
void fragment() {
	vec4 t = texture( puff, UV ); float d = texture( depth_tex, SCREEN_UV ).r; vec4 v = INV_PROJECTION_MATRIX * vec4( SCREEN_UV * 2. - 1., d, 1. ); float gap = VERTEX.z - v.z / v.w; float a = t.a * COLOR.a * clamp( gap / soft, 0., 1. ) * smoothstep( .05, .4, -VERTEX.z );
	ALBEDO = COLOR.rgb * mix( .75, 1.15, t.r ); EMISSION = COLOR.rgb * hot * t.a; ALPHA = a; ROUGHNESS = 1.; BACKLIGHT = COLOR.rgb * .4 * lit; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = 0.;
}
