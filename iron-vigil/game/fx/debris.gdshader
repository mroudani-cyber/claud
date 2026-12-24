shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// what a blast carries down a street: chips of glass and stone, sparks, burning paper. Every piece flies its own way from its own numbers, nothing is kept
uniform float t = -1.;            // seconds since the wave came to the wall
uniform vec4 wall = vec4( 32., 0., 4.6, 1.35 );
uniform vec3 burst = vec3( 1. );
uniform float low = -.10;
varying vec4 c; varying vec2 uv;
void vertex() {
	vec4 a = INSTANCE_CUSTOM; float h = fract( a.x * 917.3 + a.w * 31.7 ), g = fract( a.y * 611.9 + a.z * 7.1 ), kind = step( .42, a.w ); float life, u; vec3 p, v; float on = 1.;
	if( kind > .5 ) {  // with the wind, past the shields or over them
		life = .55 + .5 * a.x; float k = t / life - a.y * 1.0; u = fract( k ); on = step( 0., k ) * step( floor( k ), 5. ) * step( a.z, exp( -t * .55 ) * 1.2 ); float sp = mix( 34., 78., a.x ) * exp( -t * .16 ); v = vec3( -sp, ( g - .42 ) * 5., ( h - .5 ) * 5. ); p = vec3( wall.x + 20. * a.x + 6., low + .05 + 4.6 * a.z * a.z + 1.2 * h, ( g * 2. - 1. ) * 7.6 + wall.y ) + v * u * life; v.y -= 5. * u * life; p.y -= 2.5 * u * life * u * life;
		if( p.x < wall.x && abs( p.z - wall.y ) < wall.z && p.y < wall.w + .05 * ( wall.x - p.x ) ) on = 0.; if( p.y < low + .01 ) { p.y = low + .02 + .15 * abs( sin( p.x * 3. ) ); v.y = 0.; } }
	else {  // thrown off the steel
		life = .25 + .65 * a.x; float k = t / life - a.y * .5; u = fract( k ); on = step( 0., k ) * step( a.z, exp( -t * 1.0 ) * 1.3 ); float an = ( h - .5 ) * 2.6; v = vec3( 2.2 - 9. * a.z, 5.5 * cos( an ) * ( .3 + a.x ), 7. * sin( an ) ); float s = u * life; p = vec3( wall.x + .12, low + .1 + 1.25 * g, ( fract( a.w * 53.7 ) * 2. - 1. ) * wall.z + wall.y ) + v * s; p.y -= 4.9 * s * s; v.y -= 9.8 * s; if( p.x < wall.x && p.y < wall.w ) p.y = max( p.y, wall.w + .1 * h ); if( p.y < low + .01 ) on = 0.; }
	vec3 eye = CAMERA_POSITION_WORLD, dir = normalize( v ), side = normalize( cross( dir, eye - p ) ); float dist = length( eye - p ), wide = ( kind > .5 ? .0025 + .008 * a.x * a.x : .0016 ) + dist * .00035, lg = length( v ) * ( kind > .5 ? .010 : .016 );
	vec3 q = p + dir * VERTEX.y * lg + side * VERTEX.x * wide; if( t < 0. || on < .5 ) q = vec3( 0., -500., 0. ); VERTEX = q; NORMAL = vec3( 0., 1., 0. ); uv = UV * 2. - 1.;
	float hot = kind > .5 ? step( .74, h ) : 1.; c = vec4( hot > .5 ? vec3( 1., .46, .14 ) * mix( 9., 1.2, u ) * ( .4 + a.x ) : burst * .10 + vec3( .004 ), hot > .5 ? .0 : .75 ); c *= ( 1. - smoothstep( .75, 1., u ) ) * smoothstep( 0., .04, u ); }
void fragment() { float e = smoothstep( 1., .3, abs( uv.x ) ) * smoothstep( 1., .6, abs( uv.y ) ); ALBEDO = c.rgb * e; ALPHA = c.a * e; }
