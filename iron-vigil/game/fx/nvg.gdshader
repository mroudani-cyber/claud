shader_type canvas_item;
// what the image tubes show: white phosphor, light gathered by a factor of thousands, so the grains of light themselves are seen; bright lamps grow a halo of fixed size; four round pictures that overlap
uniform sampler2D scr : hint_screen_texture, filter_linear_mipmap, repeat_disable; uniform float t = 0.; uniform float on = 0.; uniform float slide = 0.; uniform float dark = 1.; uniform float asp = 1.778;
float h2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * .1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float lum( vec3 c ) { return dot( c, vec3( .34, .48, .18 ) ); }   // the cathode sees red and beyond better than blue
float ring( vec2 p, float x, float r, float s ) { return 1. - smoothstep( r - s, r, length( p - vec2( x, 0. ) ) ); }
void fragment() {
	vec2 u = SCREEN_UV; vec2 p = ( u - .5 ) * vec2( asp, 1. ); vec3 c0 = texture( scr, u ).rgb; p.y += ( 1. - slide ) * 1.9;
	float a = ring( p, -.20, .60, .035 ), b = ring( p, .20, .60, .035 ), l = ring( p, -.52, .60, .05 ), r = ring( p, .52, .60, .05 ); float in_ = max( a, b ), all_ = max( in_, max( l, r ) * .94 );
	vec2 q = u - .5; float r2 = dot( p, p ); vec2 v = .5 + q * ( .985 + .02 * r2 );
	float s = lum( texture( scr, v ).rgb ), g = lum( textureLod( scr, v, 1.6 ).rgb ); float halo = 0.;
	for( int i = 0; i < 12; i++ ) { float an = float( i ) * .5236; vec2 d = vec2( cos( an ) / asp, sin( an ) ) * ( i % 2 == 0 ? .021 : .011 ); halo += max( 0., lum( textureLod( scr, v + d, 3. ).rgb ) - .62 ); }
	s = mix( s, g, .35 ); s += halo / 12. * 1.1; s = pow( max( s, 0. ), .82 ) * 1.10;
	vec2 px = vec2( 1080. * asp, 1080. ); float f = floor( t * 30. ); vec2 gp = floor( v * px / 1.7 ); float n1 = h2( gp + f * 17.3 ), n2 = h2( floor( v * px / 3.1 ) + f * 7.7 );
	float ph = mix( .06, .30, dark ); s *= 1. + ( n1 - .5 ) * ph * 1.6; s += step( .9985 - .0022 * dark, n2 ) * ( .10 + .25 * n1 ) * dark; s += .012 + .02 * dark * n1;
	float seam = 1. - .045 * ( smoothstep( .03, .0, abs( length( p + vec2( .20, 0. ) ) - .585 ) ) + smoothstep( .03, .0, abs( length( p - vec2( .20, 0. ) ) - .585 ) ) );
	s = clamp( s * seam, 0., 1.15 ) * all_; vec3 ph_c = mix( vec3( .50, .78, .80 ), vec3( .90, 1., .985 ), smoothstep( 0., .8, s ) ); vec3 c = s * ph_c * on;
	float cover = smoothstep( .0, .02, slide ); COLOR = vec4( mix( c0, c, cover * max( all_, smoothstep( 1.15, .95, length( p * vec2( .62, 1. ) ) ) ) ), 1. ); }
