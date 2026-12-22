shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled;
uniform float power = 0.; uniform float seed = 0.;
void fragment() { vec2 q = UV * 2. - 1.; float a = atan( q.y, q.x ), l = length( q ), s = .5 + .5 * sin( a * 5. + seed * 6.3 ) * sin( a * 3. + seed * 17. ), r = mix( .32, 1., s * s ); float f = smoothstep( r, 0., l ); ALBEDO = mix( vec3( 1., .32, .05 ), vec3( 1., .88, .62 ), smoothstep( .3, .9, f ) ) * f * f * power * 7.; ALPHA = 1.; }
