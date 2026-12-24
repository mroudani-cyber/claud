shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled, specular_schlick_ggx, diffuse_burley;
// bullet marks: a small sheet on the wall that really has depth
#include "res://sh/room.gdshaderinc"
uniform sampler2DArray hc : source_color, filter_linear_mipmap_anisotropic, repeat_disable; uniform sampler2DArray hn : filter_linear_mipmap_anisotropic, repeat_disable; uniform sampler2DArray ho : filter_linear_mipmap_anisotropic, repeat_disable;
varying flat vec4 a; varying vec3 wp; varying flat vec3 tx; varying flat vec3 ty; varying flat vec3 tz;
void vertex() { a = INSTANCE_CUSTOM; wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; tx = normalize( MODEL_MATRIX[ 0 ].xyz ); ty = normalize( MODEL_MATRIX[ 1 ].xyz ); tz = normalize( MODEL_MATRIX[ 2 ].xyz ); }
void fragment() {
	vec4 c = texture( hc, vec3( UV, a.x ) ); if( c.a * a.y < .004 ) discard; vec3 n = texture( hn, vec3( UV, a.x ) ).xyz * 2. - 1.; vec3 o = texture( ho, vec3( UV, a.x ) ).rgb; vec3 nw = normalize( tx * n.x + ty * n.y + tz * max( n.z, .15 ) ), q = cell( wp + tz * .07 ); vec4 a0 = texture( p0, q ), a1 = texture( p1, q ), a2 = texture( p2, q ); a1.rgb *= lamps( q );
	vec3 e = have > .5 ? lit( a0, a1, a2, nw ) : vec3( .4 ); NORMAL = normalize( ( VIEW_MATRIX * vec4( nw, 0. ) ).xyz ); ALBEDO = c.rgb; METALLIC = o.b; ROUGHNESS = o.g; SPECULAR = .4; vec3 v = normalize( CAMERA_POSITION_WORLD - wp ); vec3 r = have > .5 ? lit( a0, a1, a2, reflect( -v, nw ) ) : vec3( .4 ); EMISSION = ( c.rgb * e * ( 1. - o.b ) + r * o.b * c.rgb ) * o.r; AO = o.r; AO_LIGHT_AFFECT = 1.; ALPHA = c.a * a.y; }
