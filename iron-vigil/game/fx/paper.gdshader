shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D ta : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D tn : hint_normal, filter_linear_mipmap_anisotropic; uniform float dark = 0.;
void fragment() { vec2 u = ( UV - .5 ) * vec2( 14.2 / 11., 9.6 / 6.875 ) + .5; if( u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1. ) u = vec2( .008 + abs( fract( u.x * 7. ) - .5 ) * .10, .60 + abs( fract( u.y * 3. ) - .5 ) * .30 ); vec3 c = textureGrad( ta, u, dFdx( UV ) * 1.3, dFdy( UV ) * 1.3 ).rgb; ALBEDO = c * ( 1. - dark ); NORMAL_MAP = textureGrad( tn, u, dFdx( UV ) * 1.3, dFdy( UV ) * 1.3 ).rgb; NORMAL_MAP_DEPTH = 1.6; ROUGHNESS = .86; SPECULAR = .32 * ( 1. - dark ); BACKLIGHT = c * .06 * ( 1. - dark ); }
