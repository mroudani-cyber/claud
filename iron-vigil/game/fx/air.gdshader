shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled;
// the air of the place: mist that glows where lamps stand in it ( light from the same lattice that lights people ), and the front of dust that comes down the street
uniform sampler2D depth_t : hint_depth_texture, filter_nearest;
uniform sampler3D nz : filter_linear_mipmap, repeat_enable;
uniform sampler3D s0 : filter_linear, repeat_disable; uniform sampler3D l0 : filter_linear, repeat_disable; uniform vec3 lo0; uniform vec3 hi0; uniform vec3 n0;
uniform sampler3D s1 : filter_linear, repeat_disable; uniform sampler3D l1 : filter_linear, repeat_disable; uniform vec3 lo1; uniform vec3 hi1; uniform vec3 n1;
uniform sampler3D s2 : filter_linear, repeat_disable; uniform sampler3D l2 : filter_linear, repeat_disable; uniform vec3 lo2; uniform vec3 hi2; uniform vec3 n2;
global uniform float now; global uniform float grid; global uniform vec4 flash; global uniform vec4 cut;
uniform float mist = .0045;      // 1 / m
uniform float front = 1000.;     // x of the dust's foremost edge: it comes from the river ( +x )
uniform float thick = .55;       // 1 / m inside
uniform float high = 20.;
uniform vec3 dust_col = vec3( .42, .36, .29 );
uniform vec3 burst = vec3( 0. ); // light of the strike, from +x
uniform float reach = 90.;
uniform vec4 wall = vec4( 0., 0., 0., 0. );   // x of the shields, middle z, half their width, height: what is behind them is spared
varying vec3 wdir;
void vertex() { POSITION = vec4( VERTEX.xy, 1., 1. ); }
vec3 cell3( vec3 p, vec3 lo, vec3 hi, vec3 n ) { return clamp( ( p - lo ) / ( hi - lo ), 0., 1. ) * ( n - 1. ) / n + .5 / n; }
vec3 lamps( vec3 p, out float up ) {
	vec3 s, l; up = 0.; float pw = grid * smoothstep( 0., max( cut.y, .01 ), dot( p.xz, cut.xz ) - cut.w );
	if( p.x < lo1.x ) { vec3 q = cell3( p, lo0, hi0, n0 ); s = textureLod( s0, q, 0. ).rgb; l = textureLod( l0, q, 0. ).rgb; up = max( 0., p.y - hi0.y ); }
	else if( p.x < hi1.x + 7. ) { vec3 q = cell3( p, lo1, hi1, n1 ); s = textureLod( s1, q, 0. ).rgb; l = textureLod( l1, q, 0. ).rgb; up = max( 0., p.y - hi1.y ); }
	else { vec3 q = cell3( p, lo2, hi2, n2 ); s = textureLod( s2, q, 0. ).rgb; l = textureLod( l2, q, 0. ).rgb; up = max( 0., p.y - hi2.y ); }
	return s * flash.rgb + l * pw * exp( -up * .16 ); }
float dust( vec3 p, float lod, out float edge ) {
	float d = p.x - front; edge = 0.; if( d < -9. ) return 0.; float h = mix( high * .30, high, smoothstep( -2., 34., d ) ); vec3 q = p + vec3( now * 7.5, -now * 1.6, 0. );
	vec4 a = textureLod( nz, q / 34. + vec3( 0., now * .02, 0. ), lod ); vec4 b = textureLod( nz, q / 9.5 - vec3( 0., now * .05, 0. ), lod ); float bil = a.g * .62 + b.g * .30 + b.b * .14; float f = d + ( bil - .5 ) * 13. - 3. * smoothstep( .0, 1., p.y / high ) * ( 1. - p.y / high ) * 4.; float e = smoothstep( 0., 3.4, f ) * smoothstep( h, h * .55, p.y + ( bil - .5 ) * 12. );
	if( wall.w > 0. ) { float b0 = wall.x - p.x; e *= 1. - .93 * smoothstep( -.05, .15, b0 ) * smoothstep( 9., 1.5, b0 ) * smoothstep( wall.w + .10 * b0 + .15, wall.w - .25 + .02 * b0, p.y ) * smoothstep( wall.z + .3, wall.z - .3, abs( p.z - wall.y ) ); }
	edge = e; return e * mix( .55, 1., b.r ); }
void fragment() {
	float z = textureLod( depth_t, SCREEN_UV, 0. ).r; vec4 v = INV_PROJECTION_MATRIX * vec4( SCREEN_UV * 2. - 1., z, 1. ); v.xyz /= v.w; vec3 e = ( INV_VIEW_MATRIX * vec4( 0., 0., 0., 1. ) ).xyz, d = ( INV_VIEW_MATRIX * vec4( normalize( v.xyz ), 0. ) ).xyz; float len = z <= 0. ? 1e5 : length( v.xyz ); float far = min( len, reach );
	float j = fract( 52.9829189 * fract( dot( FRAGCOORD.xy, vec2( .06711056, .00583715 ) ) ) ); vec3 acc = vec3( 0. ); float T = 1.;
	const int N = 26; float t0 = .05;
	for( int i = 0; i < N; i++ ) { float u = ( float( i ) + j ) / float( N ), t = far * u * u + .05, u1 = ( float( i ) + 1. + j ) / float( N ), t1 = min( far * u1 * u1 + .05, far ), dt = max( 0., t1 - t ); if( t > far ) break; vec3 p = e + d * t; float hh = exp( -max( 0., p.y ) * .055 ); float up; vec3 L = lamps( p, up ); float s = mist * hh * ( .65 + .7 * textureLod( nz, p / 26. + vec3( now * .01, 0., now * .006 ), 0. ).r ); float a = 1. - exp( -s * dt ); acc += T * a * L; T *= 1. - a; }
	// the dust gets its own, even steps
	if( front < 500. && T > .01 ) { float a0 = 0., a1 = far; if( abs( d.x ) > 1e-4 ) { float x = ( front - 9. - e.x ) / d.x; if( d.x > 0. ) a0 = max( a0, x ); else a1 = min( a1, x ); } else if( e.x < front - 9. ) a1 = 0.; a1 = min( a1, a0 + 46. );
		if( a1 > a0 ) { const int M = 30; float dt = ( a1 - a0 ) / float( M ); for( int i = 0; i < M; i++ ) { vec3 p = e + d * ( a0 + ( float( i ) + j ) * dt ); float ed; float s = dust( p, 0., ed ); if( s < .002 ) continue; s *= thick; float up; vec3 L = lamps( p, up ) * exp( -max( 0., p.x - front ) * .10 ); float o = 0., e2; for( int k = 1; k <= 3; k++ ) o += dust( p + vec3( -1., .75, 0. ) * float( k ) * 1.5, 1., e2 ) * 1.5; float o2 = 0.; o2 = dust( p + vec3( 0., 3.0, 0. ), 1., e2 ) * 3.; vec3 c = dust_col * ( L * ( .35 + .65 * exp( -o * .55 ) ) * 1.5 + flash.rgb * .0012 * exp( -o2 * .6 ) + burst * ( .25 + .75 * exp( -o * .35 ) ) ); float a = 1. - exp( -s * dt ); acc += T * a * c; T *= 1. - a; if( T < .01 ) break; } } }
	ALBEDO = acc; ALPHA = 1. - T; }
