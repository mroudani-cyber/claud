shader_type canvas_item;
render_mode unshaded;
// The map table: the real City and the real island, cut out of light. The look is flown over them; every wall and contour comes from the same ground the game is walked on.
global uniform highp sampler2D town_top : filter_nearest, repeat_disable; global uniform highp sampler2D height_map : filter_nearest, repeat_disable;
uniform highp vec3 eye; uniform vec3 cx; uniform vec3 cy; uniform vec3 cz; uniform float tan_ = .4; uniform float aspect = 1.78; uniform vec3 tint = vec3( 1., .62, .28 ); uniform vec3 tint2 = vec3( .35, .62, .75 ); uniform float glitch = 0.; uniform vec4 ring; uniform float far_ = 2600.; uniform float burn = 0.; uniform float lit = 1.;
float land_h( highp vec2 p ) { highp vec2 g = ( p + 635. ) / 1.25; if ( any( lessThan( g, vec2( 0. ) ) ) || any( greaterThanEqual( g, vec2( 1016. ) ) ) ) return -20.; ivec2 i = ivec2( floor( g ) ); vec2 f = g - vec2( i ); return mix( mix( texelFetch( height_map, i, 0 ).r, texelFetch( height_map, i + ivec2( 1, 0 ), 0 ).r, f.x ), mix( texelFetch( height_map, i + ivec2( 0, 1 ), 0 ).r, texelFetch( height_map, i + ivec2( 1, 1 ), 0 ).r, f.x ), f.y ); }
float hh( highp vec2 p ) { if ( p.y < -940. ) { highp vec2 g = ( p - vec2( -1060., -3250. ) ) * .5; if ( any( lessThan( g, vec2( 0. ) ) ) || g.x >= 1024. || g.y >= 1152. ) return 0.; return max( texelFetch( town_top, ivec2( g ), 0 ).r, 0. ); } return max( land_h( p ), 0. ); }
float hash( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * .1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float line( float v, float w, float px ) { float d = abs( fract( v / w - .5 ) - .5 ) * w; return smoothstep( px * 1.4, px * .3, d ); }
void fragment() {
	vec2 uv = UV; float gl = glitch * step( .55, hash( vec2( floor( uv.y * 34. ), floor( TIME * 24. ) ) ) ); uv.x += ( hash( vec2( floor( uv.y * 90. ), floor( TIME * 30. ) ) ) - .5 ) * .16 * gl;
	vec2 s = ( uv * 2. - 1. ) * vec2( aspect, -1. ) * tan_; highp vec3 d = normalize( cx * s.x + cy * s.y - cz ); float px0 = tan_ * 2. * SCREEN_PIXEL_SIZE.y; vec3 c = vec3( .010, .012, .014 ) + tint2 * .012 * ( 1. - UV.y ); float t = 0., was = 0.; bool hit = false;
	if ( d.y < -.004 ) {
		t = max( 0., ( 330. - eye.y ) / d.y ); if ( eye.y < 330. ) t = 1.; was = t; float end = min( -eye.y / d.y, far_ );
		for ( int i = 0; i < 110 && t < end; i++ ) { highp vec3 p = eye + d * t; float gap = p.y - hh( p.xz ); if ( gap < 0. ) { hit = true; break; } was = t; t += clamp( gap * .42 / max( .35, length( d.xz ) ), 1.2 + t * .0022, 60. ); }
		if ( hit ) { float a = was, b = t; for ( int i = 0; i < 6; i++ ) { float m = ( a + b ) * .5; highp vec3 p = eye + d * m; if ( p.y < hh( p.xz ) ) b = m; else a = m; } t = b; } else if ( end < far_ ) { t = end; hit = true; }
	}
	if ( hit ) {
		highp vec3 p = eye + d * t; float px = max( t * px0, .02 ), h = hh( p.xz ), haze = exp( -t / ( far_ * .42 ) ); bool city = p.z < -940. && h > .5; float g; vec3 col;
		if ( h < .06 ) {  // the sea: a net, and slow swell
			float n = max( line( p.x, 100., px * 1.1 ), line( p.z, 100., px * 1.1 ) ); g = .012 + .16 * n; float w = sin( p.x * .06 + TIME * .5 + sin( p.z * .043 - TIME * .3 ) * 2. ); g += .025 * smoothstep( .86, 1., w ) * smoothstep( 6., 1., px ); col = tint2 * g; }
		else if ( city ) {
			bool side = p.y < h - 1.2; float e = 2.2; float rim = 0.; if ( ! side ) { float a = min( min( hh( p.xz + vec2( e, 0. ) ), hh( p.xz - vec2( e, 0. ) ) ), min( hh( p.xz + vec2( 0., e ) ), hh( p.xz - vec2( 0., e ) ) ) ); rim = smoothstep( 1., 6., h - a ); }
			float fl = side ? line( p.y, 3.7, px * .9 ) * smoothstep( 3., .8, px ) : 0.; highp vec2 nq = vec2( hh( p.xz - vec2( 2.6, 0. ) ) - hh( p.xz + vec2( 2.6, 0. ) ), hh( p.xz - vec2( 0., 2.6 ) ) - hh( p.xz + vec2( 0., 2.6 ) ) ); float sun = side ? clamp( dot( normalize( nq + vec2( .001 ) ), normalize( vec2( .8, .6 ) ) ) * .5 + .5, 0., 1. ) : .7; float win = side ? step( .82, hash( floor( vec2( ( p.x + p.z ) / 3.1, p.y / 3.7 ) ) + 7. ) ) * smoothstep( 2.6, .7, px ) : 0.; g = side ? .03 + .15 * sun * sun + .10 * fl + .22 * win * sun + .10 * smoothstep( h - 7., h, p.y ) + .08 * p.y / 160. : .085 + .60 * rim + .07 * h / 160.; col = mix( tint, vec3( 1., .90, .74 ), rim * .5 ) * g; if ( h < 6. && ! side ) col = tint * ( .035 + .10 * line( h, 1., .08 ) ); }
		else { float e = 1.5, sl = length( vec2( hh( p.xz + vec2( e, 0. ) ) - h, hh( p.xz + vec2( 0., e ) ) - h ) ) / e; float ct = line( h, 4., max( px * sl, .05 ) * 1.1 ) * smoothstep( 9., 1., px ), sh = smoothstep( 0., 1.2, h ) * smoothstep( 2.4, .8, h ); g = .035 + .34 * ct + .5 * sh + .02 * sl; col = mix( tint, vec3( 1., .9, .74 ), sh * .4 ) * g; }
		float r = length( p.xz - ring.xy ); float wave = smoothstep( 26. + px * 3., 0., abs( r - ring.z ) ) * ring.w; col += tint * wave * .55; col = mix( col, vec3( 1., .22, .05 ) * ( col.r * 1.6 + .12 ), burn * smoothstep( 900., 0., abs( r - burn * 2600. ) ) ); c = mix( c, col * 1.25, haze );
	}
	c = 1. - exp( -c * 2.3 ); c = mix( c, sqrt( max( c, 0. ) ) * .78, .55 ) * smoothstep( 0., .03, c + .012 ); c *= .90 + .10 * sin( UV.y / SCREEN_PIXEL_SIZE.y * 1.6 ); c += ( hash( UV * 811. + fract( TIME ) * 7. ) - .5 ) * .020; c *= 1. - .55 * dot( UV - .5, UV - .5 ) * 2.; c += gl * vec3( .05, .06, .07 ); COLOR = vec4( max( c, 0. ) * lit, 1. );
}
