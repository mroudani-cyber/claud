shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
#include "relief.gdshaderinc"
uniform sampler2DArray colors : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normals : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float detail = 1.0;  // 0 phone, 1 full
varying highp vec3 wp;
uniform vec4 fine = vec4( 0., 0., 0., 0. );  // the raised patch round the hero: middle, half width, 1 = this is it
float beach_( vec4 mk, float y ) { return max( mk.b, smoothstep( 1.6, .5, y ) ); }  // where only sand could lie, and sand lies no steeper than 34 degrees
// which scan rules a spot: layer, how wide it lies, how deep it goes, how sure; side = it hangs on a cliff
float rule( vec2 p, float y, vec4 mk, float hollow, float steep, float rk, out float sz, out float deep, out bool side ) {
	float bank_ = hollow * step( .3, y + 100. * step( mk.b, .4 ) ), sand_ = max( smoothstep( .15, .85, mk.b ), smoothstep( .6, .2, y ) * ( 1. - mk.g ) ), k = 0., sure = 1.; sz = 2.6; deep = .075; side = false;
	if ( rk > .5 ) { sure = ( rk - .5 ) * 2.; side = steep > .30; k = side ? 4. : 5.; sz = side ? 7. : 5.; deep = side ? .42 : .20; }
	else if ( sand_ > .5 ) { sure = ( sand_ - .5 ) * 2.; k = 3.; sz = 1.35; deep = .022; }
	else if ( max( mk.a, bank_ * .9 ) > .5 ) { sure = ( max( mk.a, bank_ * .9 ) - .5 ) * 2.; k = 6.; sz = mk.a > .5 ? 2.2 : 1.9; deep = .085; }
	else if ( mk.r > .45 ) { sure = clamp( ( mk.r - .45 ) * 3., 0., 1. ); k = 2.; sz = 2.4; deep = .085; }
	deep *= smoothstep( 0., .5, sure ); return k;
}
void vertex() {
	vec4 w = MODEL_MATRIX * vec4( VERTEX.x, 0., VERTEX.z, 1. ); NORMAL = vec3( 0., 1., 0. ); TANGENT = vec3( 1., 0., 0. ); BINORMAL = vec3( 0., 0., 1. ); vec2 c = abs( w.xz - fine.xy ); float edge = max( c.x, c.y );
	if ( in_town( w.xz ) ) { w.y = -90.; wp = w.xyz; } else  // the streets have a skin of their own
	if ( fine.w > .5 ) {
		w.y = height_at( w.xz ); wp = w.xyz; vec2 luv = land_uv( w.xz ); vec4 mk = textureLod( mask_map, luv, 0. ), sh = textureLod( shape_map, luv, 0. ); vec3 b = vec3( sh.r * 2. - 1., 0., sh.g * 2. - 1. ); b.y = sqrt( max( .02, 1. - dot( b.xz, b.xz ) ) ); float steep = 1. - b.y, sz, deep; bool side;
		float k = rule( w.xz, w.y, mk, sh.a, steep, max( mk.g, smoothstep( .28 - .14 * beach_( mk, wp.y ), .42 - .20 * beach_( mk, wp.y ), steep ) ), sz, deep, side ), fall = smoothstep( fine.z - 1.5, fine.z - 5., edge );
		if ( ! side ) { vec2 uv = w.xz; if ( k == 6. && mk.a <= .5 ) uv += .3 * sz; float cell = max( length( c ) * .020, .02 ), h = textureLod( colors, vec3( uv / sz, k ), max( log2( cell * 2048. / sz ) - .8, 0. ) ).a; w.xyz += b * ( h - .60 ) * deep * 1.15 * fall; }
	} else {
		ivec2 i = clamp( ivec2( round( ( w.xz + LAND * .5 ) / LCELL ) ), ivec2( 0 ), ivec2( LN - 1 ) ); w.y = texelFetch( height_map, i, 0 ).r + VERTEX.y; wp = w.xyz; if ( edge < fine.z - 1.3 ) w.y -= 1.5;  // makes room for the patch
	}
	VERTEX = ( inverse( MODEL_MATRIX ) * w ).xyz;
}
vec3 vn( vec2 p ) {  // soft noise with its slope
	vec2 i = floor( p ), f = p - i, u = f * f * f * ( f * ( f * 6. - 15. ) + 10. ), du = 30. * f * f * ( f * ( f - 2. ) + 1. ); float a = hash1( i ), b = hash1( i + vec2( 1., 0. ) ), c = hash1( i + vec2( 0., 1. ) ), d = hash1( i + 1. ), k = a - b - c + d;
	return vec3( a + ( b - a ) * u.x + ( c - a ) * u.y + k * u.x * u.y, du * ( vec2( b - a, c - a ) + k * u.yx ) );
}
vec4 blown( vec2 p, vec2 dx, vec2 dy, float dry ) {  // sand the wind has laid: ripples that fork and die out, over soft hollows. xy slope, z height 0..1, w how rippled
	const vec2 D = vec2( .37, .93 ); vec3 a = vn( p * .47 ), b = vn( p * 1.7 + 7.3 ), c = vn( p * .19 + 3.1 ), e = vn( p * .83 + 11. ); float ph = dot( p, D ) * 46. + a.x * 21. + b.x * 4.6; vec2 g = D * 46. + a.yz * .47 * 21. + b.yz * 1.7 * 4.6;
	float s = ph + .55 * sin( ph ), w = max( abs( dot( g, dx ) ), abs( dot( g, dy ) ) ), k = dry * smoothstep( .28, .62, c.x * .6 + e.x * .4 ) * ( 1. - smoothstep( 1.1, 2.6, w ) );
	return vec4( g * cos( s ) * ( 1. + .55 * cos( ph ) ) * .0042 * k + e.yz * .83 * .085 + c.yz * .19 * .30, .5 + .5 * sin( s ), k );
}
struct Mat { vec3 c; float h; vec2 n; float r; float o; };
Mat lay( vec2 uv, float k, vec2 dx, vec2 dy ) { vec4 a = textureGrad( colors, vec3( uv, k ), dx, dy ), b = textureGrad( normals, vec3( uv, k ), dx, dy ); return Mat( a.rgb, a.a, b.xy * 2. - 1., b.z, b.w ); }
void mixin( inout Mat a, Mat b, float w, float sharp ) { if ( w <= .001 ) return; float d = clamp( ( w * 2. - 1. ) + ( b.h - a.h ) * sharp * ( 1. - abs( w * 2. - 1. ) ) * 2.4, -1., 1. ), k = smoothstep( -.22, .22, d ); a.c = mix( a.c, b.c, k ); a.h = mix( a.h, b.h, k ); a.n = mix( a.n, b.n, k ); a.r = mix( a.r, b.r, k ); a.o = mix( a.o, b.o, k ); }
void fragment() {
	if ( ( CAMERA_VISIBLE_LAYERS & 1024u ) == 0u && wp.y < max( -.02, texelFetch( water_map, clamp( ivec2( round( ( wp.xz + LAND * .5 ) / LCELL ) ), ivec2( 0 ), ivec2( LN - 1 ) ), 0 ).r - .02 ) ) discard;  // what lies under water is not mirrored by it
	vec2 p = wp.xz, luv = land_uv( p ); vec4 mk = texture( mask_map, luv ), sh = texture( shape_map, luv ); vec3 big = vec3( sh.r * 2. - 1., 0., sh.g * 2. - 1. ); big.y = sqrt( max( .02, 1. - dot( big.xz, big.xz ) ) ); { vec3 gn = cross( dFdy( wp ), dFdx( wp ) ); gn = normalize( gn + vec3( 0., 1e-9, 0. ) ) * ( gn.y < 0. ? -1. : 1. ); big = normalize( mix( big, gn, smoothstep( .12, .40, big.y - gn.y ) ) ); }  // a cliff inside one cell shows its own face
	vec2 dx = dFdx( p ), dy = dFdy( p ); vec3 wdx = dFdx( wp ), wdy = dFdy( wp ); float n1 = texture( noise_map, p * .021 ).b, n2 = texture( noise_map, p * .0043 + .37 ).a, dist = length( VERTEX );
	float steep = 1. - big.y, rk = max( mk.g, smoothstep( .28 - .14 * beach_( mk, wp.y ), .42 - .20 * beach_( mk, wp.y ), steep ) ); lit_ = 1.; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = .3; float pit = 0.; highp vec3 wq = wp;
	{	// relief: the scan that rules here is carved, and carries the others along
		float sz, deep; bool side; float k = rule( p, wp.y, mk, sh.a, steep, rk, sz, deep, side ); if ( fine.w > .5 ) deep *= mix( 1., .45, smoothstep( 11., 4., dist ) );  // what the mesh already raises need not be dug twice
		float go = reach_( dist, deep ); deep *= go;
		if ( deep > .001 ) {
			vec3 V = normalize( CAMERA_POSITION_WORLD - wp ), a = sink( big, V ) * deep, b = rise( big, sun_dir ) * deep; bool zy = abs( big.x ) > abs( big.z ); vec2 uv, gx, gy, e, s; 
			if ( side ) { uv = zy ? wp.zy : wp.xy; gx = zy ? wdx.zy : wdx.xy; gy = zy ? wdy.zy : wdy.xy; e = zy ? a.zy : a.xy; s = zy ? b.zy : b.xy; uv.y = -uv.y; gx.y = -gx.y; gy.y = -gy.y; e.y = -e.y; s.y = -s.y; } else { uv = p; gx = dx; gy = dy; e = a.xz; s = b.xz; }
			if ( k == 6. && mk.a <= .5 ) uv += .3 * sz; float z = carve_many( colors, k, uv / sz, gx / sz, gy / sz, e / sz, s / sz, go * mix( 1.25, .7, abs( dot( big, V ) ) ), lit_ ); wq += a * z; p = wq.xz; pit = z * go;
		}
	}
	mat2 r1 = mat2( vec2( .8, .6 ), vec2( -.6, .8 ) ); float patch_ = smoothstep( .40, .60, n1 );
	// grassland: two scans, and two sizes of each so the repeat never shows
	Mat m = lay( p / 2.6, 0., dx / 2.6, dy / 2.6 ), g2 = lay( r1 * p / 9., 1., r1 * dx / 9., r1 * dy / 9. );
	mixin( m, g2, patch_ * .75, 1. ); float far = smoothstep( 14., 60., dist ); vec3 wide = textureGrad( colors, vec3( r1 * p / 13., 0. ), r1 * dx / 13., r1 * dy / 13. ).rgb; m.c = mix( m.c, wide, .35 + .3 * far );
	vec4 gm = texture( grass_map, luv ); vec3 tf = turf( p, gm, n1 ); float lush = smoothstep( .05, .6, gm.g ), g_ = dot( m.c, vec3( .3, .55, .15 ) ) / .19, stand = smoothstep( .25, .7, gm.g ) * step( .5, grass_end ) * ( 1. - smoothstep( grass_end * .06, grass_end * .32, dist ) );
	float fur = texture( noise_map, p * .9 ).b * .5 + texture( noise_map, p * .27 + .4 ).b * .5; vec3 field = tf * mix( .72, 1.28, smoothstep( .25, .75, fur ) ) * mix( 1., g_, .35 );  // seen from afar the field is its own blades
	m.c = mix( mix( vec3( g_ * .19 ), m.c, .5 ) * vec3( .56, .60, .32 ), field, max( lush * ( 1. - stand ), .45 ) ); m.c = mix( m.c, mix( tf, vec3( .125, .096, .052 ), .50 ) * clamp( g_ * g_ * .75, .45, 1.5 ) * .95, stand );  // between the blades: thatch and shade
	m.r = mix( m.r, .95, lush * .6 ); m.n *= mix( 1., .6, lush );
	if ( mk.r > .02 ) { Mat f = lay( p / 2.4, 2., dx / 2.4, dy / 2.4 ); f.c *= vec3( .56, .48, .37 ); mixin( m, f, smoothstep( .12, .75, mk.r ) * mix( 1., .10, lush * ( 1. - stand ) ), 1. ); }
	if ( mk.a > .02 ) { Mat q = lay( p / 2.2, 6., dx / 2.2, dy / 2.2 ); q.c *= vec3( 1.02, .92, .8 ); mixin( m, q, mk.a * mix( .62, 1., n1 ), 1. ); }
	float wl = texelFetch( water_map, clamp( ivec2( round( ( p + LAND * .5 ) / LCELL ) ), ivec2( 0 ), ivec2( LN - 1 ) ), 0 ).r, bank = sh.a * step( .3, wp.y + 100. * step( mk.b, .4 ) );
	if ( bank > .3 && mk.b < .6 ) { Mat q = lay( p / 1.9 + .3, 6., dx / 1.9, dy / 1.9 ); q.c *= .72; mixin( m, q, smoothstep( .55, .98, bank + ( n1 - .5 ) * .35 ), 1. ); }
	if ( mk.b > .02 || wp.y < .6 ) {
		Mat s = lay( p / 1.35, 3., dx / 1.35, dy / 1.35 ), s2 = lay( r1 * p / 3.3, 3., r1 * dx / 3.3, r1 * dy / 3.3 ); s.c = mix( s.c, s2.c, .45 ); s.n = s.n * .5 + s2.n * .5; s.c *= vec3( 1.06, .98, .86 ) * mix( .86, 1.1, n1 );
		vec4 bl = blown( p, dx, dy, smoothstep( .9, 1.6, wp.y ) ); s.n -= bl.xy * 1.15; s.c *= mix( 1., mix( .80, 1.10, bl.z ), bl.w ) * mix( .90, 1.06, vn( p * .33 + 5. ).x ); s.h = mix( s.h, s.h * .6 + bl.z * .4, bl.w );  // coarse dark grains gather in the troughs
		mixin( m, s, max( smoothstep( .15, .85, mk.b ), smoothstep( .6, .2, wp.y ) * ( 1. - mk.g ) ), .8 );
	}
	vec3 N = big;
	if ( rk > .02 ) {  // rock faces take the scan from the side they face
		vec3 a = pow( abs( big ), vec3( 5. ) ); a /= a.x + a.y + a.z; vec3 q = wq; vec2 u = a.x > a.z ? q.zy : q.xy, du = a.x > a.z ? wdx.zy : wdx.xy, dv = a.x > a.z ? wdy.zy : wdy.xy; u.y = -u.y; du.y = -du.y; dv.y = -dv.y;
		Mat r = lay( u / 7., 4., du / 7., dv / 7. ), t = lay( p / 5., 5., dx / 5., dy / 5. ); vec3 wide_r = textureGrad( colors, vec3( u / 31., 4. ), du / 31., dv / 31. ).rgb; r.c = mix( r.c, wide_r, .4 ) * vec3( .92, .9, .88 ); t.c *= .8; mixin( r, t, smoothstep( .42, .62, a.y + ( n1 - .5 ) * .3 ), 1. );
		float gl = dot( r.c, vec3( .3, .6, .1 ) ); r.c = mix( vec3( gl ), r.c, .62 ) * .78; r.n *= 1.5; mixin( m, r, rk, 1. );
	}
	{ float low = 1. - m.h; m.c *= mix( 1., .55, low * low * smoothstep( 60., 10., dist ) ); }
	{ float sh_ = stand * ( 1. - rk ); float gl = dot( m.c, vec3( .3, .6, .1 ) ); m.c = mix( m.c, mix( m.c, tf * gl * 7., .30 ) * .62, sh_ ); }  // under a stand of grass little light is left
	// what lies under water
	bool salt = wp.y < 1.1 && wl < -100. && shore_at( p ) > -26.; vec2 sw = salt ? swash( p ) : vec2( 0. ); float surf = salt ? sw.x * step( shore_at( p ), 6. ) : wl, under = surf - wp.y; float damp = salt ? smoothstep( -.10 - .10 * n1, .03, sw.y - wp.y ) : smoothstep( -.42 - .25 * n1, .02, under ) * step( -90., surf ); float sheen = salt ? smoothstep( -.02, .05, sw.y - wp.y ) * smoothstep( .10, -.02, under ) * mk.b : 0.;  // the film a wave leaves on the sand
	if ( ! salt && ( wl < -100. || big.y < .38 ) ) { damp = 0.; under = -1.; }
	if ( under > .02 && surf > -90. ) { m.c *= 1. + skyl * caustic( wp, under, salt ? vec3( 1. ) : vec3( 0., swell.x, max( swell.y, .5 ) ) ) * sun_color.a * smoothstep( 0., .35, sun_dir.y ); m.c = mix( m.c, m.c * vec3( .45, .55, .38 ), clamp( under * .5, 0., .75 ) ); }
	// what the ground remembers: prints, drips
	vec2 e = abs( p - hero.xz ); if ( max( e.x, e.y ) < GROUND * .5 - .3 ) {
		vec2 gu = p / GROUND; float s_ = 1. / 512.; vec4 g = texture( ground_map, gu ); float gx = texture( ground_map, gu + vec2( s_, 0. ) ).r - texture( ground_map, gu - vec2( s_, 0. ) ).r, gz = texture( ground_map, gu + vec2( 0., s_ ) ).r - texture( ground_map, gu - vec2( 0., s_ ) ).r;
		float soft = max( max( mk.b, mk.a * .5 ), damp * .8 ) * ( 1. - rk ); soft = max( soft, wet * .45 * ( 1. - rk ) ); m.n += vec2( gx, gz ) * -3.2 * soft; m.c *= 1. - ( .5 - g.r ) * .75 * soft; damp = max( damp, g.b * .8 );
	}
	// rain: soaks in, darkens, and stands in the hollows
	float flat_ = smoothstep( .93, .995, big.y ), pud = smoothstep( .42, .30, m.h + ( n1 - .5 ) * .5 - wet * .22 ) * flat_ * smoothstep( .45, .95, wet ) * ( 1. - mk.b * .8 ) * ( 1. - rk ); float w_ = max( wet * .85, damp );
	m.c *= mix( 1., mix( .52, .74, m.r * 0. + rk ), w_ ); m.r = mix( m.r, mix( .42, .26, flat_ * ( .4 + rk ) ), w_ * .85 );
	pud = max( pud, sheen * .85 );
	vec2 rp = vec2( 0. ); if ( pud > .01 && rain > .01 && detail > .5 && dist < 40. ) { for ( int k = 0; k < 2; k++ ) { vec2 c = p * ( 2.4 + float( k ) ) + float( k ) * 7.7, id = floor( c ), h2 = hash2( id ); float t = fract( TIME * .9 + h2.x * 7. ); vec2 d = fract( c ) - .5 - ( h2 - .5 ) * .5; float l = length( d ), wv = sin( ( l - t * .45 ) * 60. ) * exp( -abs( l - t * .45 ) * 26. ) * ( 1. - t ); rp += normalize( d + 1e-4 ) * wv * step( h2.y, .3 + rain ) * .5; } }
	m.c = mix( m.c, m.c * .45, pud ); m.r = mix( m.r, .03, pud ); m.n = mix( m.n, rp, pud );
	float fadeN = mix( 1., .35, smoothstep( 30., 220., dist ) ); N = normalize( big + vec3( m.n.x, 0., m.n.y ) * 1.25 * fadeN * ( 1. - pud * .8 ) );
	ALBEDO = m.c; ROUGHNESS = clamp( m.r, .03, 1. ); SPECULAR = mix( .16, .5, w_ ); spec_ = SPECULAR; NORMAL = normalize( ( VIEW_MATRIX * vec4( N, 0. ) ).xyz ); AO = sh.b * mix( 1., smoothstep( .05, .6, m.o ), .75 ) * ( 1. - .55 * pit ) * bodies( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz, vec3( 0., 1., 0. ) ); AO_LIGHT_AFFECT = .35;
}
