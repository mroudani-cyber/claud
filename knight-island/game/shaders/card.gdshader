shader_type spatial;
render_mode unshaded, blend_mul, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
// The dark under cars, slabs and heaps, where the sky does not come in.
varying vec2 at; varying flat vec2 hf; varying float far;
void vertex() { hf = INSTANCE_CUSTOM.xy; at = VERTEX.xz * ( hf + .7 ); vec4 v = MODELVIEW_MATRIX * vec4( VERTEX + vec3( 0., .035, 0. ), 1. ); far = length( v.xyz ); v.xyz *= .994; POSITION = PROJECTION_MATRIX * v; }
void fragment() { vec2 d = max( abs( at ) - hf * .80, 0. ); float e = min( hf.x, hf.y ); float a = 1. - smoothstep( 0., .45 + e * .28, length( d ) ); ALBEDO = vec3( 1. - a * a * .74 * smoothstep( 140., 100., far ) ); }
