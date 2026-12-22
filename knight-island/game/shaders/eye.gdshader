shader_type spatial;
render_mode cull_back;
#include "body.gdshaderinc"
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic; varying vec3 mn;
void vertex() { wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; }
void fragment() { vec3 c = texture( tc, UV ).rgb; float iris = smoothstep( .10, .30, max( max( c.r, c.g ), c.b ) - min( min( c.r, c.g ), c.b ) ); float up = ( INV_VIEW_MATRIX * vec4( NORMAL, 0. ) ).y; float lid = smoothstep( .75, .05, up ); ALBEDO = c * mix( .62, .85, iris ) * mix( .3, 1., lid ); ROUGHNESS = .07; SPECULAR = .5; AO = mix( .4, 1., lid ); AO_LIGHT_AFFECT = .5; }
