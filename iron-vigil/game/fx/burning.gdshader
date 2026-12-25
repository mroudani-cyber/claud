shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_front, depth_draw_never, depth_test_disabled, shadows_disabled, fog_disabled;
// something burns: flames that lick upwards and break off, and over them the smoke, marched through, bent by the wind, thinner as it spreads. Metres, foot at 0
uniform sampler3D nz : filter_linear_mipmap, repeat_enable; uniform sampler2D depth : hint_depth_texture, filter_nearest;
uniform float high = 22.; uniform float wide = .8; uniform float flame = 2.; uniform vec2 drift = vec2( 5., 1.5 ); uniform vec3 haze = vec3( 1.2 ); uniform float thick = 1.; uniform float seed = 0.; uniform float life = 1.; uniform vec3 lo; uniform vec3 hi; uniform float tint = .10; uniform int steps = 34;
global uniform float now; global uniform vec3 wb;
varying vec3 P; varying float gust;
void vertex() { P = VERTEX; gust = .75 + .25 * sin( now * .7 + seed ); }
vec2 mid( float y ) { float k = y / high; return drift * gust * pow( k, 1.35 ) + vec2( sin( now * .9 + y * .35 + seed ), cos( now * .8 + y * .31 + seed * 2. ) ) * .10 * wide * ( 1. + k * 5. ); }
float wideat( float y ) { return wide * .80 + y * .17 + .5 * sqrt( y * wide ) * .5; }
// lod: log2 of the metres between two looks
float smoke( vec3 p, float lod ) {
	float y = max( p.y, 0. ), r = wideat( y ); vec2 q = p.xz - mid( y ); float d = 1. - length( q ) / r; if( d < -.55 ) return 0.; float t = now + seed * 7.;
	vec3 u = vec3( q.x, p.y * .8, q.y ), up_ = vec3( 0., -t * 2.1, 0. ); float a = textureLod( nz, u * .105 / ( 1. + y * .012 ) + up_ * .105, max( 0., lod + 3.2 ) ).r, b = textureLod( nz, u * .36 / ( 1. + y * .010 ) + up_ * .33 + .37, max( 0., lod + 5. ) ).g, c = textureLod( nz, u * 1.05 / ( 1. + y * .010 ) + up_ * .85 + .71, max( 0., lod + 6.5 ) ).r;
	float k = d + ( a - .5 ) * 1.35 + ( b - .5 ) * .65 + ( c - .5 ) * .30 - .12; return clamp( k * 2.6, 0., 1. ) * smoothstep( flame * .25, flame * .9, p.y ) * ( 1. - smoothstep( high * .50, high * .97, p.y ) ) * pow( wide * .9 / r, 1.05 ) * thick * life; }
float fire( vec3 p ) {
	float t = now + seed * 7., h = p.y / ( flame * life + .001 ); if( h > 1.35 ) return 0.; vec2 q = p.xz - mid( max( p.y, 0. ) ) * .7; vec3 u = vec3( q.x * .55, ( p.y - t * 3.4 ) * .20, q.y * .55 ) / sqrt( wide ); float a = texture( nz, u ).r, b = texture( nz, u * 2.7 + vec3( 0., -t * .28, 0. ) ).g, c = texture( nz, u * 6.1 + vec3( 0., -t * .6, 0. ) ).r;
	float r = length( q ) / ( wide * mix( 1.05, .55, clamp( h, 0., 1. ) ) ); return clamp( ( 1.12 - r - h * .85 + ( a - .5 ) * 1.9 + ( b - .5 ) * 1.1 + ( c - .5 ) * .5 - .12 * h ) * 1.9, 0., 1. ) * smoothstep( -.05, .12, p.y ) * life; }
void fragment() {
	mat4 im = inverse( MODEL_MATRIX ); vec3 ro = ( im * vec4( CAMERA_POSITION_WORLD, 1. ) ).xyz, rd = normalize( P - ro ), iv = 1. / rd, a = ( lo - ro ) * iv, b = ( hi - ro ) * iv, l = min( a, b ), g = max( a, b ); float t0 = max( max( l.x, l.y ), max( l.z, 0. ) ), t1 = min( g.x, min( g.y, g.z ) );
	vec4 v = INV_PROJECTION_MATRIX * vec4( SCREEN_UV * 2. - 1., textureLod( depth, SCREEN_UV, 0. ).r, 1. ); vec3 dw = ( im * INV_VIEW_MATRIX * vec4( v.xyz / v.w, 1. ) ).xyz; t1 = min( t1, dot( dw - ro, rd ) ); if( t1 <= t0 ) discard;
	{   // only where the column can be: its axis bends, so its nearest point is looked for a few times
		float hl = max( length( rd.xz ), .02 ), tc = clamp( dot( mid( high * .5 ) - ro.xz, rd.xz ) / ( hl * hl ), t0, t1 ), half_ = 0.; vec2 m_;
		for( int i = 0; i < 4; i++ ) { float y = clamp( ro.y + rd.y * tc, 0., high ); m_ = mid( y ); tc = clamp( dot( m_ - ro.xz, rd.xz ) / ( hl * hl ), t0, t1 ); }
		half_ = 1.7 * wideat( clamp( ro.y + rd.y * tc + 4. * abs( rd.y ), 0., high ) ) / hl * ( 1. + 1.5 * abs( rd.y ) ); t0 = max( t0, tc - half_ ); t1 = min( t1, tc + half_ ); if( t1 <= t0 ) discard; }
	float st = ( t1 - t0 ) / float( steps ), j = fract( 52.9829189 * fract( dot( FRAGCOORD.xy, vec2( .06711056, .00583715 ) ) ) ), T = 1.; vec3 c = vec3( 0. ), day = haze;
	float sl = log2( max( st, .02 ) );
	for( int i = 0; i < steps; i++ ) {
		vec3 p = ro + rd * ( t0 + ( float( i ) + j ) * st ); float s = smoke( p, sl ), f = p.y < flame * 1.4 ? fire( p ) : 0.; if( s + f < .004 ) continue;
		if( s > .004 ) { float r = wideat( p.y ), sh = smoke( p + vec3( .25, .8, .15 ) * r, sl + 1. ) + .5 * smoke( p + vec3( .5, 1.7, .3 ) * r, sl + 2. ), k = 1. - exp( -s * st * 2.3 ); vec3 e = day * tint * mix( 1.9, .42, clamp( sh * 1.6, 0., 1. ) ) * mix( .8, 1.5, p.y / high ) + vec3( 3.4, 1.05, .20 ) * wb * exp( -max( p.y - flame * .3, 0. ) / ( flame * .55 ) ) * life; c += e * k * T; T *= 1. - k; }
		if( f > .004 ) { float k = 1. - exp( -f * st * 2.0 / sqrt( wide ) ); vec3 e = mix( vec3( 1., .13, .012 ), vec3( 1., .52, .13 ), smoothstep( .1, .95, f ) ) * ( 1.5 + 9. * f * f ); c += e * wb * k * T; T *= 1. - k * .72; }
		if( T < .02 ) break; }
	float A = 1. - T, dist = length( ( MODEL_MATRIX * vec4( ro + rd * t0, 1. ) ).xyz - CAMERA_POSITION_WORLD ), veil = 1. - exp( -dist / 260. ); ALBEDO = mix( c, haze * A, veil ); ALPHA = A; }
