shader_type sky;
render_mode use_half_res_pass;
// a real sky at night: a layer of cloud with depth, marched, lit from above by the moon and from below by the city, and by lightning inside it. Shapes after Schneider ( Nubis )
uniform sampler3D nz : filter_linear_mipmap, repeat_enable;
uniform sampler2D moont : source_color, filter_linear_mipmap;
global uniform float now;
global uniform float grid;
uniform float cover = .62;      // how much of the sky is closed
uniform float base = 900.;      // metres
uniform float top = 2600.;
uniform vec2 wind = vec2( 14., 5. );
uniform vec3 moon_dir = vec3( .25, .42, -.87 );
uniform vec3 moon_col = vec3( .020, .023, .030 );
uniform vec3 city = vec3( .016, .0125, .0088 );   // what the lamps send up
uniform vec3 sun_dir = vec3( 0., -1., 0. );
uniform vec3 sun_col = vec3( 0. );
uniform vec4 bolt = vec4( 0. );     // where, how strong
uniform float moon_size = .0046;
uniform float shift = 0.;
uniform float town = 0.;         // how strongly the far roofs stand there
global uniform vec4 cut;
float hh( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
vec4 roofs( vec3 d ) {  // three rows of houses, church towers, cranes of the harbour, against the glow
	float az = atan( d.z, d.x ), el = d.y / max( length( d.xz ), 1e-4 ); vec4 o = vec4( 0. ); for( int r = 0; r < 3; r++ ) { float w = .030 - .007 * float( r ), x = az / w + float( r ) * 17.3, i = floor( x ), f = fract( x ), a = hh( vec2( i, float( r ) ) ), b = hh( vec2( i, float( r ) + 9. ) ), h = ( .030 + .026 * a ) * ( 1. - .22 * float( r ) ) + .016 * float( r ); h += .012 * step( .6, b ) * ( 1. - abs( f * 2. - 1. ) ); if( b > .955 ) h = max( h, .13 * smoothstep( .16, .0, abs( f - .5 ) ) * ( 1. - 2.6 * abs( f - .5 ) ) + .02 );
		if( el < h ) { vec2 g = vec2( f * 7., el / .0075 ); vec2 c = floor( g ), q = fract( g ); float on = step( .80, hh( c + i * 3.7 + float( r ) * 5. ) ) * step( .22, q.x ) * step( q.x, .72 ) * step( .25, q.y ) * step( q.y, .8 ) * step( el, h - .008 ) * step( .004, el ); float far = 900. + 900. * float( r ), pw = grid * smoothstep( 0., max( cut.y, .01 ), dot( vec2( cos( az ), sin( az ) ) * far, cut.xz ) - cut.w ); return vec4( vec3( .0016, .0018, .0022 ) * ( 1. + .8 * float( r ) ) + city * .10 * float( r ) * grid + vec3( 1., .70, .38 ) * .10 * on * pw * ( .4 + hh( c * 1.7 + i ) ), 1. ); } }
	return o; }
float rm( float x, float a, float b, float c, float d ) { return c + clamp( ( x - a ) / ( b - a ), 0., 1. ) * ( d - c ); }
float dens( vec3 p, float lod, out float h ) {
	h = clamp( ( p.y - base ) / ( top - base ), 0., 1. ); vec3 q = p + vec3( wind.x, 0., wind.y ) * ( now + shift ) + h * h * vec3( 260., 0., 90. );
	float big = textureLod( nz, vec3( q.x, 0., q.z ) / 21000., 0. ).g * .6 + textureLod( nz, vec3( q.z, 900., q.x ) / 9000., 0. ).r * .55; float cv = clamp( cover + ( big - .55 ) * 1.05, 0., 1. );
	float type = clamp( big * 1.4 - .25, 0., 1. ), prof = smoothstep( 0., .10, h ) * smoothstep( 1., mix( .28, .55, type ), h ); vec4 n = textureLod( nz, q / 4300., lod ); float d = rm( n.r * prof, 1. - cv, 1., 0., 1. ) * cv; if( d <= 0. ) return 0.;
	vec4 f = textureLod( nz, q / 920. + vec3( 0., now * .0022, 0. ), lod ); float er = mix( 1. - f.a, f.b * .7 + f.g * .3, clamp( h * 5., 0., 1. ) ); d = rm( d, er * .36, 1., 0., 1. ); vec4 g = textureLod( nz, q / 210., lod ); d = rm( d, ( 1. - g.g ) * .10, 1., 0., 1. ); return clamp( d * 1.7, 0., 1. ) * .055; }
float hg( float c, float g ) { float k = 1. + g * g - 2. * g * c; return ( 1. - g * g ) / ( 12.566 * k * sqrt( k ) ); }
vec3 stars( vec3 d ) { vec3 p = d * 220.; vec3 i = floor( p ), f = fract( p ) - .5; float h = fract( sin( dot( i, vec3( 12.99, 78.23, 37.72 ) ) ) * 43758.5 ); return vec3( .9, .95, 1. ) * smoothstep( .10, .0, length( f ) ) * step( .994, h ) * .05 * fract( h * 977. ); }
void sky() {
	vec3 d = EYEDIR; float up = d.y; vec3 col = mix( vec3( .0016, .0019, .0030 ), city * .30 * grid + vec3( .0010 ), exp( -max( up, 0. ) * 5. ) ); vec4 cl = vec4( 0., 0., 0., 1. );
	if( AT_HALF_RES_PASS ) {
		if( up > .015 ) {
			vec3 o = vec3( POSITION.x, POSITION.y, POSITION.z ); float t0 = ( base - o.y ) / up, t1 = ( top - o.y ) / up; t1 = min( t1, t0 + 9000. ); const int N = 44; float dt = ( t1 - t0 ) / float( N ); float j = fract( 52.9829189 * fract( dot( FRAGCOORD.xy, vec2( .06711056, .00583715 ) ) ) ); vec3 L = normalize( moon_dir ), acc = vec3( 0. ); float T = 1.; float cm = dot( d, L ), pm = mix( hg( cm, .75 ), hg( cm, -.25 ), .45 ), ps = mix( hg( dot( d, sun_dir ), .75 ), hg( dot( d, sun_dir ), -.25 ), .45 );
			for( int i = 0; i < N; i++ ) { float t = t0 + ( float( i ) + .5 + ( j - .5 ) * .6 ) * dt; vec3 p = o + d * t; float h; float s = dens( p, t * .00012, h ); if( s < .0002 ) continue;
				float od = 0., h2; for( int k = 1; k <= 4; k++ ) od += dens( p + L * ( float( k * k ) * 38. ), 1.5, h2 ) * 38. * float( 2 * k - 1 ); vec3 li = moon_col * 12. * pm * ( exp( -od ) + .30 * exp( -od * .24 ) * ( 1. - exp( -od * 2. ) ) );
				if( sun_col.r > 0. ) { float o2 = 0.; for( int k = 1; k <= 4; k++ ) o2 += dens( p + sun_dir * ( float( k * k ) * 38. ), 1.5, h2 ) * 38. * float( 2 * k - 1 ); li += sun_col * 12. * ps * ( exp( -o2 ) + .30 * exp( -o2 * .24 ) ); }
				li += city * grid * ( .25 + .75 * exp( -h * 5.5 ) ) * ( .55 + .45 * clamp( s * 22., 0., 1. ) ) * exp( -length( p.xz ) * .00009 ) + moon_col * .16 * h; if( bolt.w > 0. ) { float r = length( p - bolt.xyz ); li += vec3( .72, .80, 1. ) * bolt.w * pow( max( 0., 1. - r / 4200. ), 4. ) * .9; }
				float a = 1. - exp( -s * dt ); acc += T * a * li; T *= 1. - a; if( T < .012 ) break; }
			float fog = exp( -t0 * .000075 ); acc = mix( ( 1. - T ) * ( city * .30 * grid + vec3( .0010 ) ), acc, fog ); COLOR = acc; ALPHA = T; }
		else { COLOR = vec3( 0. ); ALPHA = 1.; } }
	else {
		vec3 m = normalize( moon_dir ), x = normalize( cross( vec3( 0., 1., 0. ), m ) ), y = cross( m, x ); vec2 q = vec2( dot( d, x ), dot( d, y ) ) / moon_size; float r = length( q ); col += up > 0. ? stars( d ) : vec3( 0. );
		if( r < 1. && dot( d, m ) > 0. ) { vec3 n = vec3( q, sqrt( 1. - r * r ) ); vec2 uv = vec2( .5 + atan( n.x, n.z ) / 6.28318, .5 - asin( n.y ) / 3.14159 ); vec3 s = texture( moont, uv ).rgb; col = vec3( 1., .97, .92 ) * s.b * 1.6 * smoothstep( 1., .94, r ); } col += vec3( .010, .011, .013 ) * exp( -max( 0., r - 1. ) * .35 ) * .8;
		vec4 h = HALF_RES_COLOR; COLOR = col * h.a + h.rgb; if( up <= .015 ) COLOR = mix( city * .26 * grid + vec3( .0008 ), vec3( .0006, .0007, .0009 ), clamp( -up * 8., 0., 1. ) ); if( town > 0. && up > -.02 ) { vec4 t = roofs( d ); COLOR = mix( COLOR, t.rgb + sun_col * .012, t.a * town ); } } }
