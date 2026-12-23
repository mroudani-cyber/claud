shader_type spatial;
render_mode cull_disabled, depth_draw_never, specular_schlick_ggx;
// A windscreen that salt has dried on
global uniform sampler2D noise_map : filter_linear_mipmap_anisotropic, repeat_enable; varying vec3 op;
void vertex() { op = VERTEX; }
void fragment() { float a = texture( noise_map, op.xy * .6 ).b, b = texture( noise_map, op.xy * 3.1 ).a, s = smoothstep( .50, .85, a * .5 + b * .5 + max( 0., .16 - abs( op.y - .75 ) ) ), f = pow( 1. - min( abs( dot( NORMAL, VIEW ) ), 1. ), 5. ); ALBEDO = vec3( .30, .32, .31 ) * ( .3 + s ); ROUGHNESS = .05 + .4 * s; SPECULAR = .6; ALPHA = clamp( .07 + s * .38 + f * .5, 0., 1. ); }
