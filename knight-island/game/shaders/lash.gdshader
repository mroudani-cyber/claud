shader_type spatial;
render_mode cull_disabled, depth_draw_never, specular_disabled;
// brows and lashes: thin enough to blend
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic; uniform vec3 tint : source_color = vec3( .05, .03, .02 ); uniform float amount = .85;
void fragment() { ALBEDO = tint; ROUGHNESS = .8; ALPHA = clamp( texture( tc, UV ).a * amount, 0., 1. ); }
