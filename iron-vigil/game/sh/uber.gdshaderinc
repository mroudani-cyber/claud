// uber.gdshaderinc : one shader for everything built. Switches: LM light map | VL light in the corners | PV light from the room's lattice ( moving things )
//  KIND_*: SOLID PRINT SCREEN GLOW LEAF LACE GLASS FROST WINDOW MIRROR
global uniform float grid;   // the city's electricity, 0 .. 1
global uniform vec4 flash;   // light from outside x this ( lightning )
uniform sampler2D tr : filter_linear_mipmap_anisotropic, repeat_enable;  // face: relief, openness, pores
uniform sampler2D ta : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D tb : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float m = 1.;        // metres per sheet
uniform vec3 mul = vec3( 1. );
uniform vec3 mean = vec3( 1. );   // > 0: the sheet only gives its pattern, the colour is mul
uniform vec2 rg = vec2( 1., 0. );
uniform float rough = -1.;   // smooth stuff: roughness, tb is the sheet 'fine'
uniform float metal = 0.;
uniform float f0 = .04;
uniform float sheen = 0.;
uniform float thru = 0.;
uniform float bump = 1.;
uniform float worn = 1.;
uniform float skin_ = 0.; uniform float etch_ = 1.;   // metres across the sheet of ornament ( in tr: relief, gold, black )
global uniform vec3 town;      // where the town's own corner lies
global uniform float wet;     // how wet the open ground is, 0 .. 1
global uniform float rain;    // drops falling now, 0 .. 1
global uniform vec4 cut;      // a front of darkness: x, z of its way ; what lies behind w has no power ( y: how sharp )
uniform float open = 0.;     // 1: under the sky
uniform float skye = .0044;  // light the open sky gave when this was baked
instance uniform float own : instance_index( 0 ) = 1.;   // the room's own lamps, 0 .. 1
#ifdef LM
uniform sampler2DArray lc : filter_linear, repeat_disable;
uniform sampler2DArray ld : filter_linear, repeat_disable;
#endif
#ifdef VL
varying vec4 v0; varying vec4 v1; varying vec4 v2; varying float v3;
#endif
#ifdef PV
uniform sampler3D p0 : filter_linear, repeat_disable; uniform sampler3D p1 : filter_linear, repeat_disable; uniform sampler3D p2 : filter_linear, repeat_disable; uniform vec3 plo; uniform vec3 phi; uniform vec3 pn; uniform sampler3D pr : filter_nearest, repeat_disable, hint_default_black; global uniform sampler2D power;
#endif
#ifdef KIND_FROST
uniform sampler2D scr : hint_screen_texture, repeat_disable, filter_linear_mipmap;
#endif
global uniform vec4 gap;      // a piece blown out of the bridge: from x to y along it, z: how much ( 0: whole )
global uniform float now;
global uniform vec3 wb;      // what the eye takes for white
global uniform float therm;   // 1: seen by its heat
varying vec3 wp;
#ifdef FOLK
uniform sampler2D vp : filter_nearest, repeat_disable; uniform sampler2D vn : filter_nearest, repeat_disable; uniform float frames = 1.; uniform float fps = 30.; uniform int count = 1; uniform float looped = 1.; uniform float dye = 0.; varying flat vec4 who;
uniform vec3 org = vec3( 0. ); uniform int anchor = 0; uniform vec3 rest0; uniform vec3 rest1; uniform vec3 rest2;
ivec2 cell( int f, int i ) { int k = f * count + i; return ivec2( k % 4096, k / 4096 ); }
#ifdef RIG
#ifdef LIVE
instance uniform vec3 coat : instance_index( 2 ) = vec3( 1. );  // another army's paint
instance uniform int row : instance_index( 1 ) = 0;   // whose joints: one line of the sheet `vp` for every body, written anew each frame
varying float edge; varying flat vec3 gx; varying flat vec3 gy; varying flat vec3 gz; varying flat vec3 g0;
#endif
mat4 bone( int b, int A, int B, float k ) { mat4 r; for( int i = 0; i < 3; i++ ) r[ i ] = mix( texelFetch( vp, ivec2( b * 3 + i, A ), 0 ), texelFetch( vp, ivec2( b * 3 + i, B ), 0 ), k ); r[ 3 ] = vec4( 0., 0., 0., 1. ); return r; }  // rows of the turn and shift, frame A towards frame B
#endif
vec3 dyed( vec3 c ) { if( dye < .5 || dye > 6.5 || who.z < .004 ) return c; float k = who.z * 61.7 + dye * 3.1, a = ( fract( k ) - .5 ) * 5.6 * step( .25, fract( k * 3.7 ) ), v = mix( .30, 1.35, pow( fract( k * 7.3 ), 1.4 ) ); float Y = dot( c, vec3( .299, .587, .114 ) ), I = dot( c, vec3( .596, -.274, -.322 ) ), Q = dot( c, vec3( .211, -.523, .312 ) ); float sa = mix( .22, .62, fract( k * 11.3 ) ) * ( fract( k * 5.9 ) > .9 ? 1.5 : 1. ); float I2 = ( I * cos( a ) - Q * sin( a ) ) * sa, Q2 = ( I * sin( a ) + Q * cos( a ) ) * sa;   // what people wear in November: hardly ever loud
	 return clamp( vec3( Y + .956 * I2 + .621 * Q2, Y - .272 * I2 - .647 * Q2, Y - 1.106 * I2 + 1.703 * Q2 ) * v, .004, .85 ); }
#endif
float geo( vec3 r, vec3 N ) { float l = length( r ); vec3 d = l > 1e-4 ? r / l : vec3( 0., 1., 0. ); float q = .5 * ( 1. + dot( d, N ) ), p = 1. + 2. * l, a = ( 1. - l ) / ( 1. + l ); return a + ( 1. - a ) * ( p + 1. ) * pow( max( q, 1e-4 ), p ); }
vec3 lay( vec3 e, vec3 r, vec3 N, vec3 n ) { return e * clamp( geo( r, N ) / max( geo( r, n ), .06 ), 0., 4. ); }
float h31( vec3 p ) { p = fract( p * .1031 ); p += dot( p, p.zyx + 31.32 ); return fract( ( p.x + p.y ) * p.z ); }
float n3( vec3 p ) { vec3 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( mix( h31( i ), h31( i + vec3( 1, 0, 0 ) ), f.x ), mix( h31( i + vec3( 0, 1, 0 ) ), h31( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( h31( i + vec3( 0, 0, 1 ) ), h31( i + vec3( 1, 0, 1 ) ), f.x ), mix( h31( i + vec3( 0, 1, 1 ) ), h31( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
vec2 drops( vec2 p ) {  // rings of rain on still water : slope
	vec2 s = vec2( 0. ); for( int i = 0; i < 3; i++ ) { vec2 q = p * ( 3.1 + float( i ) * .9 ) + float( i ) * 7.3, c = floor( q ); float h = h31( vec3( c, float( i ) ) ), t = now * ( .9 + .5 * h ) + h * 17., k = floor( t ); vec2 o = vec2( h31( vec3( c, k + 3.1 ) ), h31( vec3( c, k + 9.7 ) ) ) * .7 + .15, d = fract( q ) - o; float r = length( d ), f = fract( t ), w = ( r - f * .42 ) * 46.; s += d / max( r, .02 ) * sin( w ) * exp( -w * w * .09 ) * ( 1. - f ) * smoothstep( .5, .32, max( abs( fract( q.x ) - .5 ), abs( fract( q.y ) - .5 ) ) ) * step( h31( vec3( c, k ) ), rain ); } return s; }
uniform vec3 blo = vec3( -60., -.05, -7.7 ); uniform vec3 bhi = vec3( 300., 17., 7.7 );
#ifdef OPENAIR
// what stands around a person in the open, for things that mirror: wet ground, house fronts with their windows, the lit clouds, the lamps. Nothing is drawn twice, it is worked out from the light that lies there
vec3 lies( vec3 p, vec3 n, float pw ) { vec3 q = clamp( ( p - plo ) / ( phi - plo ), 0., 1. ) * ( pn - 1. ) / pn + .5 / pn; vec4 a0 = texture( p0, q ), a1 = texture( p1, q ), a2 = texture( p2, q ); return ( a0.rgb * flash.rgb + ( a1.rgb + a2.rgb ) * pw ) * geo( vec3( a0.a, a1.a, a2.a ), n ); }
vec3 around( vec3 p, vec3 d, float ro, float pw, vec3 lit ) {
	float s = .015 + ro * .9; vec3 iv = 1. / ( abs( d ) + 1e-4 ); float tx = ( d.x > 0. ? bhi.x - p.x : p.x - blo.x ) * iv.x, tz = ( d.z > 0. ? bhi.z - p.z : p.z - blo.z ) * iv.z, tw = max( .2, min( tx, tz ) ), tg = max( .02, p.y - blo.y ) / max( -d.y, 1e-3 );
	vec3 sky = flash.rgb * skye * .3183 * ( .45 + 1.1 * n3( d / ( .30 + abs( d.y ) ) * 2.1 + 3. ) ) * ( 1. + 1.2 * exp( -4. * max( d.y, 0. ) ) ) + vec3( .0030, .0022, .0014 ) * grid * exp( -3. * max( d.y, 0. ) );
	vec3 hw = p + d * tw; vec3 nw = tx < tz ? vec3( -sign( d.x ), 0., 0. ) : vec3( 0., 0., -sign( d.z ) ); float u = tx < tz ? hw.z : hw.x; vec2 wn_ = vec2( u / 1.62, hw.y / 3.05 ), f = fract( wn_ ), c = floor( wn_ ); float blur = clamp( s * tw / 1.6, .02, .5 ), in_ = smoothstep( .27 - blur, .27 + blur, f.x ) * smoothstep( .73 + blur, .73 - blur, f.x ) * smoothstep( .24 - blur, .24 + blur, f.y ) * smoothstep( .80 + blur, .80 - blur, f.y ), on = step( .66, h31( vec3( c, sign( d.z ) * 3. + 7. ) ) );
	vec3 wall = lies( vec3( hw.x, min( hw.y, phi.y ), hw.z ), nw, pw ) * exp( -max( 0., hw.y - phi.y ) * .13 ) * vec3( .27, .22, .18 ); wall = mix( wall, vec3( .010 ) + vec3( .34, .22, .12 ) * on * pw, in_ * .9 );
	vec3 hg = p + d * min( tg, 60. ); vec3 floor_ = lies( hg, vec3( 0., 1., 0. ), pw ) * .10 + sky * .10;
	float top = bhi.y > 0. ? smoothstep( -s - .02, s + .02, d.y * tw - ( bhi.y - p.y ) + .0 ) : 1.; if( bhi.y > 0. ) top = smoothstep( bhi.y - ( .8 + s * tw * .6 ), bhi.y + ( .8 + s * tw * .6 ), hw.y ); vec3 c1 = mix( wall, sky, top ); return mix( c1, floor_, tg < tw ? smoothstep( .0, .05 + s * .5, -d.y ) : 0. ) + lit; }
#endif
#ifdef KIND_PANE
float sbox( vec2 p, vec2 b ) { vec2 d = abs( p ) - b; return max( d.x, d.y ); }
vec3 home( vec2 q, vec2 wh, vec3 d, vec4 w ) {  // a room behind the glass: q on the pane, wh its size, d the look ( z inwards ), w on, hue, seed, curtain
	float s = w.b, s2 = fract( s * 47.3 + w.g * 13.7 ), s3 = fract( s * 91.7 + w.g * 5.3 ), rw = 3.0 + 1.6 * s2, cx = wh.x * .5 + ( s3 - .5 ) * ( rw - wh.x - .4 ), y0 = wh.y > 2.6 ? -.05 : -.78, y1 = wh.y + .28, dp = 3.6 + 1.8 * s; vec3 lo = vec3( cx - rw * .5, y0, 0. ), hi = vec3( cx + rw * .5, y1, dp ), o = vec3( q, 0. ), iv = 1. / ( abs( d ) + 1e-5 ) * sign( d + 1e-6 ), t3 = max( ( lo - o ) * iv, ( hi - o ) * iv ); float t = min( t3.x, min( t3.y, t3.z ) ); vec3 p = o + d * t, n;
	vec3 wall = mix( mix( vec3( .60, .54, .44 ), vec3( .50, .54, .48 ), step( .4, s2 ) ), mix( vec3( .62, .60, .56 ), vec3( .46, .34, .28 ), step( .85, s3 ) ), step( .7, s2 ) ), c = wall; vec3 lamp = vec3( cx + ( s2 - .5 ) * .8, y1 - .72 - .2 * s3, dp * .52 );
	if( t == t3.z ) {
		n = vec3( 0., 0., -1. ); vec2 u = vec2( p.x - cx, p.y - y0 ); if( s3 > .38 ) { float x0 = ( s - .5 ) * ( rw - 1.6 ); vec2 v = u - vec2( x0, 1.0 ); if( sbox( v, vec2( .75, 1.0 ) ) < 0. ) { float ro = floor( u.y / .34 ), bx = floor( v.x / .05 + ro * 3.7 ); float h = h31( vec3( bx, ro, s * 91. ) ); c = fract( u.y / .34 ) < .08 ? vec3( .20, .12, .07 ) : ( fract( u.y / .34 ) < .55 + .35 * h ? mix( vec3( .22, .08, .06 ), mix( vec3( .10, .16, .22 ), vec3( .50, .46, .36 ), step( .6, fract( h * 7. ) ) ), step( .35, h ) ) * .9 : vec3( .05 ) ); } } else { vec2 v = u - vec2( ( s - .5 ) * 1.2, 1.55 ); float f = sbox( v, vec2( .45, .32 ) ); if( f < 0. ) c = f > -.03 ? vec3( .06, .05, .04 ) : mix( vec3( .20, .26, .28 ), vec3( .5, .36, .2 ), n3( vec3( v * 4., s * 30. ) ) ); }
		if( sbox( u - vec2( rw * .5 - .7, 1.0 ), vec2( .42, 1.02 ) ) < 0. && s2 > .5 ) c = vec3( .56, .54, .49 ) * ( .8 + .2 * step( .06, abs( sbox( u - vec2( rw * .5 - .7, 1.0 ), vec2( .27, .8 ) ) ) ) );
	} else if( t == t3.y ) { n = vec3( 0., d.y > 0. ? -1. : 1., 0. ); c = d.y > 0. ? vec3( .66, .65, .61 ) : vec3( .26, .16, .085 ) * ( .75 + .5 * h31( vec3( floor( p.x / .12 ), 1., s ) ) ); }
	else n = vec3( d.x > 0. ? -1. : 1., 0., 0. );
	if( p.y - y0 < .9 && n.y == 0. && h31( vec3( floor( p.x * 1.1 ), floor( p.z ), s ) ) > .45 ) c *= vec3( .34, .30, .28 );
	vec3 L = lamp - p; float l2 = dot( L, L ); vec3 K = mix( vec3( 1., .62, .30 ), vec3( 1., .80, .60 ), w.g ), e = K * ( .9 * max( 0., dot( n, L ) / sqrt( l2 ) ) / ( l2 + .15 ) + .16 ) * .42; vec3 col = c * e;
	vec3 sp = lamp - o; float b = dot( sp, d ), sr = .13 + .1 * s3; if( b > 0. && b * b - dot( sp, sp ) + sr * sr > 0. && b < t ) col = K * mix( 2.2, 1.2, s3 );
	if( w.g > .93 ) col = c * vec3( .10, .16, .26 ) * ( .6 + .8 * n3( vec3( now * 3.1, s * 50., 0. ) ) ) / ( 1. + dot( p - vec3( cx, y0 + .8, dp - .5 ), p - vec3( cx, y0 + .8, dp - .5 ) ) * .6 );
	vec2 z = q + d.xy / max( d.z, .05 ) * .22; float px = z.x - wh.x * ( .28 + .44 * s2 ), pl = 9.;   // what stands on the sill
	if( s3 < .62 ) { pl = sbox( vec2( px, z.y - .09 ), vec2( .075 + .02 * z.y, .09 ) ); for( int i = 0; i < 7; i++ ) { float a = ( float( i ) - 3. ) * .34 + s; vec2 v = vec2( px, z.y - .18 ); float r = length( v ), g = abs( atan( v.x, v.y ) - a ); pl = min( pl, max( g * r - .022 * sin( 3.1 * clamp( r / ( .16 + .22 * fract( s * float( i + 3 ) * 3.3 ) ), 0., 1. ) ), r - .4 ) ); } } if( pl < 0. ) col = vec3( .012, .018, .010 ) + col * .04;
	vec2 cu = q + d.xy / max( d.z, .05 ) * .10; float ct = w.a, fo = .72 + .28 * sin( cu.x * 58. + 3. * sin( cu.x * 11. + s * 9. ) ) , fd = .82 + .18 * sin( cu.x * 31. + s * 40. ); vec3 g = K * .10;
	if( ct > .2 && ct < .4 ) { float e2 = min( cu.x, wh.x - cu.x ), wd = wh.x * ( .14 + .10 * s ) + .03 * sin( cu.y * 3. + s * 20. ); if( e2 < wd ) col = mix( col, mix( vec3( .55, .48, .36 ), vec3( .34, .16, .12 ), step( .55, s2 ) ) * g * fo * 1.7, .94 ); }
	else if( ct >= .4 && ct < .6 ) col = mix( col, K * .16 * fd * ( .8 + .4 * smoothstep( 0., wh.y, cu.y ) ), .62 );
	else if( ct >= .6 && ct < .8 ) { float yb = wh.y * ( .15 + .7 * s2 ); if( cu.y > yb ) col = K * vec3( .30, .27, .22 ) * ( .7 + .3 * exp( -length( cu - vec2( wh.x * .5, wh.y * .6 ) ) ) ) * ( cu.y < yb + .03 ? .4 : 1. ); }
	else if( ct >= .8 ) col = mix( vec3( .5, .42, .3 ), vec3( .35, .2, .16 ), s2 ) * g * fo * ( .35 + smoothstep( .05, .0, abs( cu.x - wh.x * .5 ) ) * 1.4 );
	return col * w.r * .42 + vec3( .0009, .0010, .0013 ) * c; }
#endif
#ifdef CLOTH
uniform sampler2D sag : filter_linear, repeat_disable; uniform vec4 torn[ 12 ]; uniform vec2 sheet = vec2( 1. ); varying vec2 on;
vec3 bent( vec2 u ) { vec2 s = vec2( 12., 10. ), p = u * s, i = floor( p ), f = p - i; f = f * f * ( 3. - 2. * f ); return texture( sag, ( i + f + .5 ) / vec2( 13., 11. ) ).xyz; }
#endif
void vertex() {
#ifdef CLOTH
	on = UV2; vec3 b0 = bent( UV2 ), bx = bent( UV2 + vec2( .04, 0. ) ) - b0, by = bent( UV2 + vec2( 0., .05 ) ) - b0; vec3 tu = normalize( cross( vec3( 0., 1., 0. ), NORMAL ) + 1e-5 ), dn = vec3( 0., -1., 0. ) * sheet.y * .05 + by; vec3 n1 = NORMAL - vec3( 0., 1., 0. ) * dot( by, NORMAL ) / ( sheet.y * .05 ) * -1.; VERTEX += b0; NORMAL = normalize( n1 );
#endif
#ifdef FOLK
	who = INSTANCE_CUSTOM; int vi = int( UV2.x + .5 ), fn = int( frames ); float f = ( now * ( who.y > 0. ? who.y : 1. ) + who.x ) * fps; f = looped > .5 ? mod( f, frames ) : clamp( f < 0. ? abs( mod( -f * .55, fps * 1.7 ) - fps * .85 ) : f, 0., frames - 1.001 ); int fA = min( int( f ), fn - 1 ), fB = looped > .5 ? ( fA + 1 ) % fn : min( fA + 1, fn - 1 ); float fa = fract( f );
#ifdef RIG
	
#ifdef LIVE
	fA = row; fB = row; fa = 0.; edge = clamp( fract( UV2.x + .0001 ) / .45, 0., 1. ); { mat4 G_ = bone( 0, row, row, 0. ); gx = vec3( G_[ 0 ].x, G_[ 1 ].x, G_[ 2 ].x ); gy = vec3( G_[ 0 ].y, G_[ 1 ].y, G_[ 2 ].y ); gz = vec3( G_[ 0 ].z, G_[ 1 ].z, G_[ 2 ].z ); g0 = vec3( G_[ 0 ].w, G_[ 1 ].w, G_[ 2 ].w ); }
#endif
	ivec2 bi = ivec2( vi, int( floor( UV2.y ) ) ); float bw = fract( UV2.y ) * 1.002; mat4 X = bone( bi.x, fA, fB, fa ); if( bw > .004 ) X = X * ( 1. - bw ) + bone( bi.y, fA, fB, fa ) * bw;
	VERTEX = ( vec4( VERTEX, 1. ) * X ).xyz; NORMAL = normalize( ( vec4( NORMAL, 0. ) * X ).xyz );
#elif defined( HRIG )
	{ float wh = floor( UV2.x ) / 1000., wn_ = fract( UV2.x ) * 1.001, w3[ 3 ] = { wh, wn_, max( 0., 1. - wh - wn_ ) }; vec3 rs[ 3 ] = { rest0, rest1, rest2 }, P_ = vec3( 0. ), N_ = vec3( 0. ), ax[ 4 ];
	for( int b_ = 0; b_ < 3; b_++ ) if( w3[ b_ ] > .002 ) { for( int j = 0; j < 4; j++ ) ax[ j ] = mix( texelFetch( vp, cell( fA, anchor + b_ * 4 + j ), 0 ).xyz, texelFetch( vp, cell( fB, anchor + b_ * 4 + j ), 0 ).xyz, fa ); mat3 R_ = mat3( normalize( ax[ 1 ] - ax[ 0 ] ), normalize( ax[ 2 ] - ax[ 0 ] ), normalize( ax[ 3 ] - ax[ 0 ] ) ); P_ += w3[ b_ ] * ( ax[ 0 ] + R_ * ( VERTEX - rs[ b_ ] ) ); N_ += w3[ b_ ] * ( R_ * NORMAL ); }
	VERTEX = P_ + org + mix( texelFetch( vp, cell( fA, anchor + 12 ), 0 ).xyz, texelFetch( vp, cell( fB, anchor + 12 ), 0 ).xyz, fa ) * pow( UV2.y, 1.5 ); NORMAL = normalize( N_ ); }
#else
	VERTEX = org + mix( texelFetch( vp, cell( fA, vi ), 0 ).xyz, texelFetch( vp, cell( fB, vi ), 0 ).xyz, fa ); NORMAL = normalize( mix( texelFetch( vn, cell( fA, vi ), 0 ).xyz, texelFetch( vn, cell( fB, vi ), 0 ).xyz, fa ) * 2. - 1. );
#endif
#endif
	wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz;
#ifdef VL
	v0 = CUSTOM0; v1 = CUSTOM1; v2 = CUSTOM2; v3 = CUSTOM3.x;
#endif
}
void fragment() {
#if !defined( FOLK ) && !defined( WHEELS )
	if( gap.z > 0. && wp.y < 6. && abs( wp.z ) < 11. ) { float e_ = 1.3 * sin( wp.z * 1.7 ) + .7 * sin( wp.z * 4.3 + 1. ) + .35 * sin( wp.z * 11. ) + .5 * sin( wp.y * 5. ); if( wp.x > gap.x + e_ && wp.x < gap.y + e_ * .8 ) discard; }
#endif
#ifdef CLOTH
	for( int i = 0; i < 12; i++ ) if( torn[ i ].z > 0. ) { vec2 q = ( on - torn[ i ].xy ) * sheet; float a = atan( q.y, q.x ), r = torn[ i ].z * ( 1. + .35 * sin( a * 3. + torn[ i ].w ) + .2 * sin( a * 7. + torn[ i ].w * 3. ) ); if( length( q ) < r ) discard; }
#endif
	vec3 tint = COLOR.rgb * COLOR.rgb; vec3 n0 = normalize( NORMAL );
#ifdef CLOTH
	if( !FRONT_FACING ) n0 = -n0;
#endif
	 float sh = 1.; vec3 tx = TANGENT, ty = BINORMAL;
#ifdef KIND_HAIR
	if( !FRONT_FACING ) n0 = -n0;  // a lock is lit by where it lies on the head, whichever side of it is seen
#endif
#ifdef FOLK
	tint = dyed( tint ); vec3 dx = dFdx( VERTEX ), dy = dFdy( VERTEX );
#ifndef KIND_HAIR
	{ vec3 g_ = cross( dx, dy ); if( dot( n0, g_ ) * dot( g_, VIEW ) < 0. ) n0 = -n0; }   // cloth has two sides, and light falls on the one that is seen
#endif
	 vec2 ux = dFdx( UV ), uy = dFdy( UV ); vec3 t1 = dx * uy.y - dy * ux.y, b1 = dy * ux.x - dx * uy.x; float dd = sign( ux.x * uy.y - uy.x * ux.y ); t1 = t1 * dd - n0 * dot( n0, t1 * dd ); b1 = b1 * dd - n0 * dot( n0, b1 * dd ); tx = dot( t1, t1 ) > 1e-20 ? normalize( t1 ) : vec3( 1., 0., 0. ); ty = dot( b1, b1 ) > 1e-20 ? -normalize( b1 ) : cross( n0, tx );
#endif
	vec4 a = vec4( 1. ), b = vec4( .5, .5, .5, 1. ); vec3 alb = mul * tint; float ro = .5; vec3 nt = vec3( 0., 0., 1. );
#if defined( KIND_PRINT ) || defined( KIND_SCREEN )
	a = texture( ta, UV ); alb = a.rgb * mul * tint; ro = rough;
#elif defined( KIND_FACE )
	a = texture( ta, UV ); alb = a.rgb; ro = a.a; vec4 rl = texture( tr, UV ), po = texture( tb, UV * vec2( .41, .384 ) / .022 ); nt.xy = ( rl.rg * 2. - 1. ) + ( po.rg * 2. - 1. ) * rl.a * .85; nt.xy /= max( 1., length( nt.xy ) / .96 ); b.a = rl.b; alb *= mix( vec3( 1. ), vec3( .80, .66, .60 ), ( 1. - po.b ) * rl.a ); ro = clamp( ro * .72 + .20 + ( .5 - po.b ) * .12 * rl.a, .36, 1. );
#elif defined( KIND_EYE )
	float er = length( UV ), fw = max( fwidth( er ), .004 ), an = atan( UV.y, UV.x ), ir = clamp( ( er - .15 ) / .31, 0., 1. ), fib = n3( vec3( cos( an ) * 9., sin( an ) * 9., er * 5. ) ) * .8 + n3( vec3( cos( an ) * 31., sin( an ) * 31., er * 3. ) ) * .7; vec3 iris = tint * ( .30 + 1.0 * fib ) * mix( 1.15, .60, ir ) + vec3( .012, .007, .003 ) * smoothstep( .5, .0, ir ); iris *= smoothstep( .48, .41, er ); vec3 wh = vec3( .245, .205, .185 ) * mix( vec3( 1. ), vec3( .95, .72, .68 ), smoothstep( .55, .98, abs( UV.x ) ) * ( .5 + .8 * n3( vec3( UV * 16., 1. ) ) ) );
	alb = mix( iris, wh, smoothstep( .467 - fw - .02, .467 + fw + .02, er ) ); alb = mix( vec3( .003 ), alb, smoothstep( .205 - fw, .205 + fw, er ) ); alb *= mix( 1., .20, smoothstep( -.04, .42, UV.y ) ) * mix( 1., .55, smoothstep( -.18, -.5, UV.y ) ) * mix( 1., .5, smoothstep( .55, .95, abs( UV.x ) ) ); ro = .035;
#elif defined( KIND_HAIR )
	a = texture( ta, UV ); float la = a.a * ( 1. + max( 0., textureQueryLod( ta, UV ).x ) * .30 ); alb = tint * a.r * 1.55; ro = .46 - .10 * a.r;
	if( UV.x > 18. ) {  // lashes, hair by hair on a strip
		float lo = step( 21.5, UV.x ), t = UV.x - 20. - 2. * lo, x = t * mix( 44., 24., lo ), id = floor( x ), aa = max( fwidth( x ), .001 ), u = UV.y, w = .27 * ( 1. - u ) + .03, c0 = .5 + ( h31( vec3( id, 3., lo ) ) - .5 ) * .5 * u; la = clamp( ( w - abs( x - id - c0 ) ) / aa + .5, 0., 1. ) * step( u, .62 + .38 * h31( vec3( id, 7., lo ) ) ); la = mix( la, 2. * w * ( 1. - u ), smoothstep( .35, .9, aa ) ); alb = tint; ro = .5; }
	else if( UV.x > 11. ) {  // short straight hair in layers, combed away from the crown
		vec2 p = UV - vec2( 14., 8. ); float r_ = length( p ), ph = atan( p.y, p.x ) + .05 * n3( vec3( p * 9., 2. ) ), k1 = n3( vec3( ph * 150., r_ * 7., COLOR.a * 1.4 ) ), k2 = n3( vec3( ph * 330. + 40., r_ * 12., 3. + COLOR.a ) ), r2 = mix( k1 * .55 + k2 * .55, .5, smoothstep( .6, 2., length( fwidth( p ) ) * 60. ) ); la = step( 1. - COLOR.a, r2 ) * step( .03, COLOR.a ); alb = tint * ( .45 + 1.1 * r2 ); ro = .55; }
	else if( UV.x > 4. ) {  // short hair in layers: curls that thin out towards the outside
		vec2 p = UV * 100. / 1.9; vec2 wq = vec2( n3( vec3( p * .45, 1. ) ), n3( vec3( p * .45, 5. ) ) ) * 3.4; float r0 = 1. - abs( 2. * n3( vec3( p + wq, COLOR.a * 1.4 ) ) - 1. ), r1 = 1. - abs( 2. * n3( vec3( p * 2.3 + wq, 7. + COLOR.a * 2. ) ) - 1. ), fa = smoothstep( .8, 2.2, length( fwidth( p ) ) ), r2 = mix( r0 * r0 * r0 * .6 + r1 * r1 * r1 * .45, .42, fa * .8 ); la = step( 1. - COLOR.a, r2 ) * step( .03, COLOR.a ); alb = tint * ( .40 + 1.2 * r2 ); ro = .75; }
#elif defined( KIND_PANE )
	ro = .02;
#elif defined( SMOOTH )
	b = texture( tb, UV / .4 ); ro = clamp( rough + ( b.b - .5 ) * .35 * ( .25 + rough ), .015, 1. ); nt.xy = ( b.rg * 2. - 1. ) * .6 * ( metal > .5 && rough < .05 ? .06 : 1. );
#else
	a = texture( ta, UV / m ); b = texture( tb, UV / m ); alb = a.rgb / mean * mul * tint; ro = clamp( b.b * rg.x + rg.y, .02, 1. ); nt.xy = ( b.rg * 2. - 1. ) * bump;
#endif
#ifdef KIND_ETCH
	float bk_; { vec4 et = texture( tr, UV / etch_ ); vec2 er_ = et.rg * 2. - 1.; er_ *= step( .012, length( er_ ) ); bk_ = et.a; float hi_ = smoothstep( .35, .8, n3( vec3( UV * 60., 3. ) ) * .6 + n3( vec3( UV * 340., 9. ) ) * .5 ), gd = et.b * ( 1. - .75 * hi_ * smoothstep( .1, .5, length( er_ ) + .25 ) );
	alb = mix( alb, vec3( .86, .60, .27 ) * ( .72 + .4 * a.g ), gd ); ro = mix( ro, .30 + ( ro - .35 ) * .5, gd ); alb *= mix( 1., .055, bk_ * ( 1. - gd * .7 ) ); ro = mix( ro, .72, bk_ * .8 ); nt.xy = nt.xy * ( 1. - .5 * gd ) + er_ * bump; nt.xy /= max( 1., length( nt.xy ) / .97 ); }
#endif
#if defined( LIVE ) && defined( GUN )
	// worn where hands and slings reach: along edges that stand out. How sharp an edge is: how fast the normal turns per metre
	vec3 dN1 = dFdx( n0 ), dN2 = dFdy( n0 ); float bend = max( dot( dN1, dx ) / max( dot( dx, dx ), 1e-10 ), dot( dN2, dy ) / max( dot( dy, dy ), 1e-10 ) ), ed_ = smoothstep( 260., 1100., bend ) * smoothstep( .15, .6, COLOR.a );
	float wr_ = smoothstep( .50, .95, ed_ * ( .80 + ( n3( vec3( UV * 210., 1. ) ) - .5 ) * .9 + ( n3( vec3( UV * 33., 5. ) ) - .5 ) * 1.1 ) ) * worn, oil_ = n3( vec3( UV * 26., 8. ) ) * .6 + n3( vec3( UV * 90., 3. ) ) * .4; float mt_ = metal;
	{ vec2 u1 = vec2( UV.x * .92 + UV.y * .39, UV.y * .92 - UV.x * .39 ), u2 = vec2( UV.x * .77 - UV.y * .64, UV.y * .77 + UV.x * .64 ); float area_ = smoothstep( .50, .78, n3( vec3( UV * 24., 11. ) ) ); wr_ = max( wr_, area_ * .55 * max( smoothstep( .89, .95, n3( vec3( u1.x * 22., u1.y * 1500., 4. ) ) ), smoothstep( .90, .96, n3( vec3( u2.x * 1300., u2.y * 30., 7. ) ) ) ) * worn ); }   // scratches
	if( skin_ > .5 ) { mt_ = wr_ * .9; alb = mix( vec3( .050, .052, .056 ) * ( .45 + .55 * clamp( tint / .0115, 0., 3.4 ) ), vec3( .50, .50, .51 ), wr_ ); ro = mix( .30 + ro * .30 - .10 * smoothstep( .45, .75, oil_ ), .30, wr_ ); alb += vec3( .020, .018, .015 ) * smoothstep( .55, .15, COLOR.a ) * smoothstep( .35, .7, oil_ ); }
	else if( metal > .5 ) { alb = mix( alb, vec3( .52, .52, .53 ), wr_ * .8 ); ro = mix( ro, .28, wr_ ); } else if( rough < 0. ) alb = mix( alb, alb * 1.9 + .012, wr_ * .5 );
#endif
	nt.z = sqrt( max( 0., 1. - dot( nt.xy, nt.xy ) ) );
	vec3 N = normalize( tx * nt.x + ty * nt.y + n0 * nt.z );
	mat3 iv = mat3( INV_VIEW_MATRIX ); vec3 wn = iv * N, wn0 = iv * n0; vec3 e = vec3( 0. ); float pw = grid * smoothstep( 0., max( cut.y, .01 ), dot( vec2( wp.x, wp.z ), cut.xz ) - cut.w ), o1 = own * pw;
#ifdef LM
	vec4 d1 = texture( ld, vec3( UV2, 1. ) ); sh = texture( ld, vec3( UV2, 0. ) ).a;
	e = lay( texture( lc, vec3( UV2, 0. ) ).rgb * flash.rgb, texture( ld, vec3( UV2, 0. ) ).rgb * 2. - 1., wn, wn0 ) + lay( texture( lc, vec3( UV2, 1. ) ).rgb * o1, d1.rgb * 2. - 1., wn, wn0 ) + lay( texture( lc, vec3( UV2, 2. ) ).rgb * pw, texture( ld, vec3( UV2, 2. ) ).rgb * 2. - 1., wn, wn0 );
#endif
#ifdef VL
	vec3 r = vec3( v0.a, v1.a, v2.a ); sh = v3; e = lay( v0.rgb * flash.rgb + v1.rgb * o1 + v2.rgb * pw, r, wn, wn0 );
#endif
#ifdef PV
	vec3 q = clamp( ( wp + wn0 * .07 - plo ) / ( phi - plo ), 0., 1. ) * ( pn - 1. ) / pn + .5 / pn; vec4 a0 = texture( p0, q ), a1 = texture( p1, q ), a2 = texture( p2, q ); a1.rgb *= texelFetch( power, ivec2( int( texture( pr, q ).r * 255. + .5 ), 0 ), 0 ).r; vec3 r = vec3( a0.a, a1.a, a2.a ); e = ( a0.rgb * flash.rgb + a1.rgb * o1 + a2.rgb * pw ) * geo( r, wn );
#endif
	float ndv = clamp( dot( N, VIEW ), 0., 1. );
#ifdef KIND_FACE
	e *= pow( vec3( b.a ), vec3( .75, 1., 1.1 ) );
#endif
#if ( defined( FOLK ) && !defined( KIND_HAIR ) || defined( WHEELS ) ) && !defined( KIND_GLOW )
	float oc = mix( .10, 1., COLOR.a ); e *= oc; sh = oc;
#else
	float oc = 1.;
#endif
#ifdef KIND_SOLID
	// dirt gathers where things meet
	float gr = smoothstep( .52, .12, sh ) * ( .35 + .65 * n3( wp * 9. ) ) * ( 1. - metal ); alb *= mix( vec3( 1. ), vec3( .66, .60, .52 ), gr * .55 ); ro = mix( ro, min( 1., ro + .15 ), gr );
#endif
	float sf0 = f0;
	if( VIEWPORT_SIZE.x == 256. && VIEWPORT_SIZE.y == 256. ) ro = max( ro, .75 );   // a room is being taken for its reflections: the glare on a worktop belongs to where one stands, not to the worktop
#if defined( KIND_SOLID ) && ( defined( LM ) || defined( VL ) )
	if( open > .5 && wet > .001 ) {  // water darkens what soaks it up, fills the low places and lies as a mirror
#ifdef LM
		float se = dot( texture( lc, vec3( UV2, 0. ) ).rgb, vec3( .33 ) );
#else
		float se = dot( v0.rgb, vec3( .33 ) );
#endif
		float up = clamp( wn0.y, 0., 1. ), vis = smoothstep( .10, .42, se * 3.14159 / skye ) * wet, hi = 0.;
#ifndef SMOOTH
		hi = a.a;
#endif
		float w1 = vis * mix( .45 + .45 * smoothstep( .35, .75, n3( wp * vec3( 1.7, .35, 1.7 ) ) ), 1., up ), por = smoothstep( .25, .75, ro ) * ( 1. - metal ), big = n3( vec3( wp.xz * .23, 3. ) ) * .62 + n3( vec3( wp.xz * .81, 7. ) ) * .38, fw_ = length( fwidth( wp.xz ) ), low_ = wp.y - town.y - ( abs( wp.z - town.z ) < 4.62 && wp.x > town.x && wp.x < town.x + 118. ? -.088 : -.029 ), deep = ( big - .5 ) * .085 - ( abs( low_ ) < .3 ? low_ : .012 ) - ( mix( hi, .5, smoothstep( .006, .03, fw_ ) ) - .5 ) * .014, ed_ = .004 + .03 * fw_, pud = smoothstep( .985, 1., wn0.y ) * smoothstep( -ed_, ed_, deep ) * smoothstep( .3, .8, wet ) * vis;
		alb *= mix( vec3( 1. ), mix( vec3( .52 ), alb * .5 + .36, .3 ), w1 * por ); ro = mix( ro, mix( .34, .14, up ) + ro * .12, w1 * .92 ); alb *= mix( 1., .62, pud ); ro = mix( ro, .025 + .05 * smoothstep( .004, .016, fw_ ), pud ); sf0 = mix( sf0, .021, pud ); vec3 wnn = wn; vec2 dr = up > .8 && length( VERTEX ) < 34. && fw_ < .016 ? drops( wp.xz ) * .16 * smoothstep( .016, .004, fw_ ) : vec2( 0. ); wnn = normalize( mix( wnn, wn0, pud * .97 ) + vec3( dr.x, 0., dr.y ) * pud ); N = normalize( mat3( VIEW_MATRIX ) * wnn ); ndv = clamp( dot( N, VIEW ), 0., 1. );
	}
#endif
	alb += sheen * ( 1. - alb ) * pow( 1. - ndv, 4. );
	float so = clamp( pow( ndv + sh, exp2( -16. * ro - 1. ) ) - 1. + sh, 0., 1. ); so = mix( 1., so, .85 );
#if defined( LIVE ) && !defined( GUN )
	if( coat.x < .99 ) { float ch_ = smoothstep( .35, .8, n3( wp * 3. ) * .4 + ro ); alb = mix( alb * .25 + coat * .05, alb, 0. ) ; ro = clamp( ro + .22, .3, .9 ); }
#endif
	ALBEDO = alb; METALLIC = metal;
#if defined( LIVE ) && defined( GUN )
	METALLIC = mt_; if( skin_ > .5 ) sf0 = .065;
#endif
	 ROUGHNESS = ro; SPECULAR = sqrt( sf0 / .16 ) * so * mix( 1., b.a, .5 ); NORMAL = N; AO = b.a; AO_LIGHT_AFFECT = .25;
#if defined( LM ) || defined( VL ) || defined( PV )
	IRRADIANCE = vec4( e * wb, 1. );
#endif
#if defined( OPENAIR ) && !defined( KIND_HAIR )
	{ vec3 wv = iv * VIEW, rr = reflect( -wv, normalize( iv * N ) ); float al2 = max( ro * ro, .003 ); vec3 ax = r; float dl = length( ax ); vec3 ld_ = dl > 1e-3 ? ax / dl : vec3( 0., 1., 0. ); float ex = clamp( .5 / ( al2 * al2 ), 1., 700. ), sp = pow( max( dot( rr, ld_ ), 0. ), ex ) * ( ex + 1. ) * .5;
		vec3 lit = ( a1.rgb * o1 + a2.rgb * pw ) * smoothstep( .25, .85, dl ) * sp * .55; RADIANCE = vec4( around( wp, rr, ro, pw, min( lit, vec3( 6. ) ) ) * mix( oc * oc, 1., .12 ) * wb, 1. ); }
#endif
#ifdef KIND_FACE
	AO = b.a; AO_LIGHT_AFFECT = .5; SSS_STRENGTH = .30;
#endif
#ifdef KIND_HAIR
	ALPHA = la; ALPHA_SCISSOR_THRESHOLD = .38; TANGENT = ty; BINORMAL = tx; ANISOTROPY = UV.x > 4. ? 0. : .75; if( UV.x > 4. ) SPECULAR *= .35; BACKLIGHT = alb * .5; SPECULAR *= mix( .35, 1., COLOR.a ) * ( UV.x > 4. ? 1. : .42 );
#endif
#ifdef KIND_PANE
	{ vec2 nn = floor( UV * .5 ), wh = nn / 20., q = ( UV - nn * 2. ) * wh; vec3 V = -VIEW; vec3 d = vec3( dot( V, tx ), dot( V, normalize( cross( n0, tx ) ) ), -dot( V, n0 ) ); float F = .04 + .96 * pow( 1. - ndv, 5. ); ALBEDO = vec3( .004 ); EMISSION = home( q, wh, normalize( d ), vec4( tint, COLOR.a ) ) * ( 1. - F ) * vec3( .86, .90, .87 ) * o1; ROUGHNESS = .018; SPECULAR = .5; NORMAL = normalize( n0 + ( tx * ( n3( vec3( wp.xy * 1.3, wp.z * 1.3 ) ) - .5 ) + ty * ( n3( vec3( wp.zy * 1.1, 9. ) ) - .5 ) ) * .012 ); }
#endif
#ifdef KIND_SCREEN
	ALBEDO = vec3( .015 ); EMISSION = a.rgb * 2.2 * o1 * mix( vec3( 1. ), wb, .5 );
#endif
#ifdef FOLK
#define LAMP 1.
#else
#define LAMP o1
#endif
#ifdef KIND_GLOW
	float g = COLOR.a; ALBEDO = mul; EMISSION = g < .004 ? vec3( 0. ) : tint * exp2( g * 16. - 4. ) * LAMP;
	EMISSION *= mix( .72, 1.08, ndv ) * wb;
	if( VIEWPORT_SIZE.x == 256. && VIEWPORT_SIZE.y == 256. ) EMISSION *= min( 1., 1.6 / max( .001, max( EMISSION.r, max( EMISSION.g, EMISSION.b ) ) ) );   // a lamp a thousand times brighter than the room would be strewn over it when the picture is blurred; its glint is added apart
#endif
#ifdef KIND_LEAF
	BACKLIGHT = alb * thru * 2.; vec3 bk = vec3( 0. );
#endif
#ifdef KIND_LACE
	vec2 u = UV / .042; vec2 c = fract( u ) - .5; float ring = abs( length( c ) - .27 ); vec2 w = abs( fract( UV / .0021 ) - .5 ); float net = max( smoothstep( .30, .42, w.x ), smoothstep( .30, .42, w.y ) ); float fl = max( smoothstep( .10, .06, ring ), smoothstep( .12, .08, length( c ) ) ); float hem = step( fract( UV.y / 5. ), .0 ); float far = clamp( length( VERTEX ) * .25, 0., 1. ); ALPHA = max( mix( net, .42, far ), fl * .92 );
#endif
#ifdef KIND_FROST
	{ vec2 g = ( vec2( n3( wp * 210. ), n3( wp * 210. + 9. ) ) - .5 ) * .035; vec3 s_ = vec3( 0. ); for( int i = 0; i < 8; i++ ) { float t = float( i ) * 2.4; s_ += textureLod( scr, SCREEN_UV + g + vec2( cos( t ), sin( t ) ) * ( .008 + .006 * float( i ) ) , 4.5 ).rgb; } ALBEDO = vec3( .10, .105, .10 ); EMISSION = s_ / 8. * .62; ROUGHNESS = .42; METALLIC = 0.; SPECULAR = .5; }
#endif
#ifdef KIND_GLASS
	float fr = f0 + ( 1. - f0 ) * pow( 1. - ndv, 5. ); ALPHA = clamp( fr + ( 1. - min( mul.r * tint.r, mul.g * tint.g ) ) * .8 + .03, 0., 1. ); ALBEDO = alb * .3;
#endif
	if( therm > .5 ) { float q = .15 + .05 * n3( wp * .7 ) + .04 * ( 1. - wn0.y );
#if defined( LM ) || defined( VL ) || defined( PV )
		IRRADIANCE = vec4( 0., 0., 0., 1. );
#endif
#if defined( KIND_PANE )
		q = .24 + .16 * tint.r;
#elif defined( KIND_GLOW )
		q = COLOR.a > .01 ? .62 : .2;
#elif defined( FOLK )
#if defined( KIND_FACE ) || defined( KIND_EYE )
		q = .98;
#elif defined( KIND_HAIR )
		q = .62;
#else
		q = dye > 6.5 ? .30 + .07 * n3( wp * 5. ) : .74 + .10 * n3( wp * 6. ) + .16 * step( 1.5, dye ) * step( dye, 2.5 );
#endif
#endif
		ALBEDO = vec3( 0. ); METALLIC = 0.; SPECULAR = 0.; ROUGHNESS = 1.; EMISSION = vec3( q * ( .82 + .18 * ndv ) ); }
}
