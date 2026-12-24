shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
// chips, splinters, empty cases
#include "res://sh/room.gdshaderinc"
uniform float metal = 0.; uniform float rough = .85; varying vec4 col; varying vec3 wn; varying vec3 wp;
void vertex() { col = INSTANCE_CUSTOM; mat3 m = mat3( MODEL_MATRIX ); wn = normalize( m * NORMAL ); wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; }
void fragment() { vec3 n = normalize( wn ), v = normalize( CAMERA_POSITION_WORLD - wp ); if( dot( n, v ) < 0. ) n = -n; vec3 q = cell( wp + n * .05 ); vec4 a0 = texture( p0, q ), a1 = texture( p1, q ), a2 = texture( p2, q ); a1.rgb *= lamps( q ); vec3 e = have > .5 ? lit( a0, a1, a2, n ) : vec3( .4 ), r = have > .5 ? lit( a0, a1, a2, reflect( -v, n ) ) : vec3( .4 ); ALBEDO = col.rgb; METALLIC = metal; ROUGHNESS = rough; float f = pow( 1. - max( dot( n, v ), 0. ), 5. ); EMISSION = col.rgb * e * ( 1. - metal ) + r * mix( vec3( .04 ), col.rgb, metal ) * ( 1. + f ); }
