shader_type sky;
render_mode use_half_res_pass;
// a grey wet morning: a closed high layer, brighter overhead than at the horizon ( CIE overcast sky ), and under it torn low cloud with real depth, marched. Radiances are the ones the workshop baked with
uniform sampler3D nz : filter_linear_mipmap, repeat_enable;
global uniform float now; global uniform vec3 wb; global uniform float rain;
uniform vec3 zenith = vec3( 1.90, 1.82, 1.66 ); uniform vec3 rim = vec3( 1.62, 1.50, 1.30 );
uniform float cover = .56; uniform float base = 420.; uniform float top = 1250.; uniform vec2 wind = vec2( 11., 4. ); uniform float strike = 0.;
float hh( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float rm( float x, float a, float b, float c, float d ) { return c + clamp( ( x - a ) / ( b - a ), 0., 1. ) * ( d - c ); }
float dens( vec3 p, float lod, out float h ) {
	h = clamp( ( p.y - base ) / ( top - base ), 0., 1. ); vec3 q = p + vec3( wind.x, 0., wind.y ) * ( now + 300. ) + h * h * vec3( 160., 0., 60. );
	float big = textureLod( nz, vec3( q.x, 0., q.z ) / 13000., 0. ).g * .6 + textureLod( nz, vec3( q.z, 900., q.x ) / 5200., 0. ).r * .55, cv = clamp( cover + ( big - .55 ) * .9, 0., 1. ), prof = smoothstep( 0., .12, h ) * smoothstep( 1., .40, h );
	vec4 n = textureLod( nz, q * vec3( 1., 1.5, 1. ) / 2900., lod ); float d = rm( n.r * prof, 1. - cv, 1., 0., 1. ) * cv; if( d <= 0. ) return 0.;
	vec4 f = textureLod( nz, q / 640. + vec3( 0., now * .003, 0. ), lod ); float er = mix( 1. - f.a, f.b * .7 + f.g * .3, clamp( h * 5., 0., 1. ) ); d = rm( d, er * .42, 1., 0., 1. ); vec4 g = textureLod( nz, q / 150., lod ); return clamp( rm( d, ( 1. - g.g ) * .14, 1., 0., 1. ) * 1.7, 0., 1. ) * .020; }
vec3 high_( vec3 d ) {  // the closed layer above
	float up = max( d.y, 0. ); vec2 p = d.xz / ( up + .16 ) * 1.7 + vec2( wind.x, wind.y ) * now * .00022; float n = textureLod( nz, vec3( p * .21, .31 ), 0. ).r * .55 + textureLod( nz, vec3( p * .63 + 3.1, .7 ), 0. ).g * .30 + textureLod( nz, vec3( p * 1.9, .2 ), 0. ).b * .15;
	return mix( rim, zenith, pow( up, .55 ) ) * ( .62 + .74 * smoothstep( .20, .80, n ) ); }
vec3 roofs( vec3 d, vec3 haze, out float a ) {  // the town further off, paler with every row
	float az = atan( d.z, d.x ), el = d.y / max( length( d.xz ), 1e-4 ); a = 0.; for( int r = 0; r < 4; r++ ) { float w = .034 - .006 * float( r ), x = az / w + float( r ) * 17.3, i = floor( x ), f = fract( x ), u = hh( vec2( i, float( r ) ) ), b = hh( vec2( i, float( r ) + 9. ) ), h = ( .026 + .024 * u ) * ( 1. - .18 * float( r ) ) + .012 * float( r ); h += .011 * step( .5, b ) * ( 1. - abs( f * 2. - 1. ) );
		if( fract( b * 7.7 ) > .5 && abs( f - .3 - .4 * u ) < .035 ) h += .006;   // chimneys
		if( b > .965 ) h = max( h, .10 * smoothstep( .16, .0, abs( f - .5 ) ) * ( 1. - 2.6 * abs( f - .5 ) ) + .02 );
		if( el < h ) { a = 1.; float fog = 1. - exp( -( .55 + .75 * float( r ) ) ); vec3 wall = mix( vec3( .20, .16, .12 ), vec3( .13, .125, .12 ), u ) * ( el > h - .010 ? .55 : 1. ); vec2 g = vec2( f * 7., el / .0075 ), q = fract( g ); if( el < h - .012 && q.x > .25 && q.x < .7 && q.y > .25 && q.y < .8 ) wall *= .45; return mix( wall, haze, fog ); } }
	return vec3( 0. ); }
void sky() {
	vec3 d = EYEDIR; float up = d.y; vec3 haze = rim * .92;
	if( AT_HALF_RES_PASS ) {
		vec3 acc = vec3( 0. ); float T = 1.;
		if( up > .02 ) { float t0 = base / up, t1 = min( top / up, base / up + 5200. ); const int N = 34; float dt = ( t1 - t0 ) / float( N ), j = fract( 52.9829189 * fract( dot( FRAGCOORD.xy, vec2( .06711056, .00583715 ) ) ) );
			for( int i = 0; i < N; i++ ) { float t = t0 + ( float( i ) + j ) * dt; vec3 p = d * t; float h, h2; float s = dens( p, t * .00016, h ); if( s < .0002 ) continue;
				float od = 0.; for( int k = 1; k <= 3; k++ ) od += dens( p + vec3( .12, 1., .05 ) * float( k * k ) * 34., 1.4, h2 ) * 34. * float( 2 * k - 1 );   // the light comes down from the bright layer
				vec3 li = zenith * ( .20 + .78 * exp( -od * .55 ) + .24 * exp( -od * .12 ) ) * mix( .60, 1., h ) + rim * .16 + vec3( .7, .8, 1. ) * strike * h;
				float a = 1. - exp( -s * dt ), f = 1. - exp( -t * .00030 ); acc += T * a * mix( li * .86, haze, f ); T *= 1. - a; if( T < .012 ) break; } }
		COLOR = acc; ALPHA = T; }
	else { vec4 h = HALF_RES_COLOR; vec3 c = high_( d ) * h.a + h.rgb; c = mix( c, haze, exp( -max( up, 0. ) * 11. ) ); if( up < 0. ) c = mix( haze, vec3( .22, .20, .17 ), clamp( -up * 9., 0., 1. ) ); float a; vec3 r = roofs( d, haze, a ); if( up > -.02 ) c = mix( c, r, a ); COLOR = c * wb; } }
