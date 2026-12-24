shader_type canvas_item;
// what the picture was taken with: 0 the film's own camera, 1 a phone, 2 a watching camera, 3 a car's camera, 4 heat seen from the air
uniform sampler2D scr : hint_screen_texture, filter_linear, repeat_disable;
uniform int kind = 0; uniform float t = 0.; uniform vec2 px = vec2( 1920., 1080. ); uniform vec2 turn = vec2( 0. );   // how fast the camera turns, screens per second
uniform float grain = .035; uniform float vig = .35; uniform float fade = 0.; uniform float white = 0.; uniform float brk = 0.; uniform vec4 frame = vec4( 0., 0., 1., 1. );
float h2( vec2 p ) { return fract( sin( dot( p, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); }
float gauss( vec2 p ) { return ( h2( p ) + h2( p + 7.1 ) + h2( p + 13.7 ) ) / 1.5 - 1.; }
vec3 g( vec2 u ) { return texture( scr, frame.xy + clamp( u, vec2( .001 ), vec2( .999 ) ) * frame.zw ).rgb; }
vec3 heat( float x ) { return x < .5 ? vec3( x * 1.15 ) : mix( vec3( .575 ), vec3( 1. ), ( x - .5 ) * 2. ); }
void fragment() {
	vec2 u = ( SCREEN_UV - frame.xy ) / frame.zw; vec2 q = u - .5; float f = floor( t * 24. ); vec3 c; if( u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1. ) { COLOR = vec4( texture( scr, SCREEN_UV ).rgb, 1. ); }
	else {
	if( kind == 1 ) {  // rows are read one after the other: a turning phone bends the walls; strong sharpening; blocks where the coder gives up
		u += turn * ( u.y - .5 ) * .028; float r2 = dot( q, q ); vec2 o = 1.4 / px; vec3 m = g( u ); vec3 bl = ( g( u + vec2( o.x, 0. ) ) + g( u - vec2( o.x, 0. ) ) + g( u + vec2( 0., o.y ) ) + g( u - vec2( 0., o.y ) ) ) * .25; c = m + ( m - bl ) * .45; float mv = clamp( length( turn ) * .35, 0., 1. ); vec2 b = floor( u * px / 12. ); vec3 bk = g( ( b + .5 ) * 12. / px ); c = mix( c, mix( c, bk, .5 ), mv * step( .55, h2( b + f ) ) ); float l = dot( c, vec3( .3, .59, .11 ) ); c = mix( vec3( l ), c, 1.10 ); c = c * 1.04 + .008; c += gauss( u * px + f ) * grain * ( 1.6 - l ) * .9; c *= 1. - r2 * .35; }
	else if( kind == 2 ) {  // cheap glass, wide, little colour, few pixels
		float r2 = dot( q, q ); vec2 w = .5 + q * ( .86 + .42 * r2 ); vec2 lo = px / 2.2; vec2 s = ( floor( w * lo ) + .5 ) / lo; c = g( mix( s, w, .35 ) ); float l = dot( c, vec3( .3, .59, .11 ) ); c = mix( vec3( l ) * vec3( .92, 1.02, .96 ), c, .38 ); c = pow( c, vec3( .86 ) ) * 1.08; vec2 b = floor( u * px / 16. ); c += ( h2( b + floor( t * 8. ) ) - .5 ) * .018; c += gauss( u * lo + floor( t * 12. ) ) * .055; c *= .97 + .03 * sin( u.y * px.y * 1.57 ); c *= 1. - r2 * 1.1; }
	else if( kind == 3 ) { float r2 = dot( q, q ); vec2 w = .5 + q * ( .84 + .36 * r2 ); u = w; c = vec3( g( u + q * .0022 ).r, g( u ).g, g( u - q * .0022 ).b ); vec3 n1 = ( g( u + vec2( 1.5 / px.x, 0. ) ) + g( u - vec2( 1.5 / px.x, 0. ) ) ) * .5; c += ( c - n1 ) * .6; c = mix( vec3( dot( c, vec3( .3, .59, .11 ) ) ), c, .88 ) * vec3( .97, 1.01, 1.03 ); c += gauss( u * px * .6 + f ) * .035; c *= 1. - r2 * .9; }
	else if( kind == 4 ) { vec2 lo = px / 2.; c = g( ( floor( u * lo ) + .5 ) / lo ); float x = dot( c, vec3( .34 ) ); x += gauss( floor( u * lo ) + f ) * .030 + ( h2( vec2( floor( u.x * lo.x ), 3. ) ) - .5 ) * .022; c = heat( clamp( x, 0., 1. ) ) * vec3( .96, 1., .97 ); c *= 1. - dot( q, q ) * .5; }
	else { float r2 = dot( q, q ); vec2 ca = q * r2 * .0042; c = vec3( g( u + ca ).r, g( u ).g, g( u - ca ).b ); c += gauss( floor( u * px ) + f ) * grain * ( .35 + .65 * smoothstep( .7, .1, dot( c, vec3( .33 ) ) ) ) * .8; c *= 1. - vig * smoothstep( .1, .75, r2 * 1.35 ); }
	if( brk > 0. ) {  // the coder has lost its place: blocks stand still, slide, grow coarse
		vec2 mb = floor( u * px / 16. ); float ro_ = floor( mb.y / 2. ), f6 = floor( t * 9. ), r1 = h2( vec2( ro_, f6 ) ); if( r1 < brk * .62 ) { float st = h2( vec2( ro_, f6 + 5. ) ), len_ = .25 + .7 * h2( vec2( ro_, f6 + 8. ) ); if( u.x > st - .3 && u.x < st + len_ ) { vec2 sz = 16. / px; vec2 v = ( mb + .5 ) * sz + vec2( ( h2( vec2( ro_, f6 + 2. ) ) - .5 ) * .12, 0. ); vec3 bc = g( v ); c = mix( g( v + ( fract( u * px / 16. ) - .5 ) * sz * .35 ), bc, .6 ) * ( .92 + .16 * h2( mb + f6 ) ); } } }
	if( brk > 8. ) { float l = floor( u.y * 40. + t * 3. ); if( h2( vec2( l, f ) ) < brk * .5 ) { c = g( vec2( fract( u.x + ( h2( vec2( l, f + 3. ) ) - .5 ) * .3 * brk ), u.y ) ) ; } c = mix( c, vec3( h2( floor( u * px / 3. ) + f ) ) * .5, brk * step( .86, h2( vec2( floor( u.y * 9. ), f + 9. ) ) ) ); }
	c = mix( c, vec3( 1., .985, .96 ), white ); c *= 1. - fade; COLOR = vec4( c, 1. ); } }
