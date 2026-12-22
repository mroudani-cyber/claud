shader_type canvas_item;
render_mode unshaded, blend_disabled;
#include "clouds.gdshaderinc"
#include "heaven.gdshaderinc"
// The clouds seen from where you stand, a strip at a time: every texel is a look through the air, stopped where cloud gets in the way.
uniform vec2 size = vec2( 2048., 512. ); uniform highp vec3 eye; uniform vec3 beam = vec3( 3.3 ); uniform vec3 beam_high = vec3( 3.3 ); uniform vec3 above = vec3( .6 ); uniform vec3 below = vec3( .1 ); uniform vec3 haze = vec3( .5 ); uniform float murk = 0.; uniform int steps = 72; uniform float seed = 0.; uniform float veil_ = .4; uniform sampler2D streaks : filter_linear_mipmap, repeat_enable;
const float R = 2.4e6;  // the world a little smaller than it is, so that the clouds come down to the sea
float shell( float s, float dh ) { dh = max( dh, 20. ); float c = 2. * R * dh + dh * dh; return c / ( R * s + sqrt( R * R * s * s + c ) ); }
float hg( float c, float g ) { return ( 1. - g * g ) / ( 12.566 * pow( 1. + g * g - 2. * g * c, 1.5 ) ); }
highp vec3 on( vec3 d, float t, float tall, out float h ) { highp vec3 p = eye + d * t; p.y += t * t * ( 1. - d.y * d.y ) / ( 2. * R ); h = ( p.y - deck.x ) / tall; return p; }
void fragment() {
	vec2 uv = FRAGCOORD.xy / size; float az = uv.x * TAU, e = pow( clamp( uv.y, 0., 1. ), 1.8182 ) * 1.5707963; vec3 d = vec3( cos( e ) * cos( az ), sin( e ), cos( e ) * sin( az ) ); float mu = dot( d, sunv ), T = 1.; vec3 L = vec3( 0. ); highp float far_ = 0.; float got = 0.;
	float t0 = shell( d.y, deck.x - eye.y ), t1 = min( shell( d.y, deck.y - eye.y ), t0 + 15000. ), tall = deck.y - deck.x; float jit = fract( 52.9829 * fract( dot( FRAGCOORD.xy + seed * 5.588, vec2( .06711056, .00583715 ) ) ) );
	float ph[ 3 ]; float g_ = 1.; for ( int k = 0; k < 3; k++ ) { ph[ k ] = mix( hg( mu, .80 * g_ ), hg( mu, -.25 * g_ ), .34 ); g_ *= .52; }
	// rain seen from the side: grey curtains under the dark parts
	float wetT = 1.; if ( deck.w > .02 ) { float a = 900., b = min( t0, 26000. ), dt = ( b - a ) / 14.; if ( dt > 0. ) for ( int i = 0; i < 14; i++ ) { highp vec3 p = eye + d * ( a + dt * ( float( i ) + jit ) ); float r = plan( p.xz + way * ( deck.x - p.y ) * .35 ).z, str = textureLod( fine, vec3( ( p.xz - drift.xy ) / 1500., p.y / 9000. ).xzy, 1. ).r; wetT *= exp( -dt * r * mix( .25, 1.5, str ) * .00016 ); } }
	if ( t0 < 60000. ) {
		float len = t1 - t0, small = max( max( len / float( steps ) * .95, 34. ), t0 * .0075 ), t = t0 + small * jit * .8, was = t0, st = small; bool in_ = false;
		for ( int i = 0; i < steps; i++ ) {
			if ( t > t1 || T < .012 ) break; float lod = max( log2( t * .0016 / 40. ) + .5, 0. ), h; highp vec3 p = on( d, t, tall, h ); vec4 w = plan( p.xz ); float c = dense( p, h, w, lod, false ); bool close_ = c > 0.; if ( close_ ) c = dense( p, h, w, lod, true );
			if ( c <= .004 ) { was = t; t += small * ( close_ ? .55 : 1.7 ); in_ = false; continue; }
			if ( ! in_ ) { in_ = true; float lo = was, hi = t; for ( int k = 0; k < 4; k++ ) { float m = ( lo + hi ) * .5, hm; highp vec3 q = on( d, m, tall, hm ); if ( dense( q, hm, w, lod, true ) > .004 ) { hi = m; p = q; h = hm; } else lo = m; } t = hi; st = max( 13., t * .0032 ); p = on( d, t + st * .5, tall, h ); c = max( dense( p, h, w, lod, true ), .02 ); }  // the skin of the cloud, found exactly
			float s = c * THICK, tau = 0., ls = 34., go = 0.; for ( int j = 0; j < 5; j++ ) { go += ls; highp vec3 q = p + sunv * ( go - ls * .5 ); tau += dense( q, h + sunv.y * ( go - ls * .5 ) / tall, w, lod + float( j ) * .5, j < 3 ) * ls * THICK; ls *= 2.; }
			float sun_ = 0., a = 1., b = 1.; for ( int k = 0; k < 3; k++ ) { sun_ += a * ph[ k ] * exp( -tau * b ); a *= .52; b *= .34; }
			float over = THICK * tall * max( w.y - h, 0. ) * w.x * mix( .42, w.w, smoothstep( .7, 1., deck.z ) ), thru = 1. / ( 1. + .19 * over ); vec3 J = above * thru * ( .55 + .45 * h ) * mix( 1.15, .75, c ) + beam * max( sunv.y, .03 ) * .40 * thru * ( 1. - exp( -over * .12 ) ) + below * ( 1. - h ) * .7;
			float Ts = exp( -s * st ); vec3 S = beam * 3.14159 * 1.9 * sun_ + J; L += T * S * ( 1. - Ts ); far_ += T * ( 1. - Ts ) * t; got += T * ( 1. - Ts ); T *= Ts; was = t; t += st; st = min( st * 1.4, small );
		}
	}
	float A = 1. - T; if ( A < .004 ) { A = 0.; T = 1.; L = vec3( 0. ); } if ( got > 0. ) { float D = far_ / got, clear_ = exp( -D / mix( 26000., 9000., murk ) ); vec3 a = mix( heaven( d ), haze, murk ); L = L * clear_ + a * A * ( 1. - clear_ ); float gone = smoothstep( 60000., 30000., D ); L *= gone; A *= gone; }
	// high ice: torn streaks and small ripples far above, lit long after the low clouds are dark
	float th = shell( d.y, 7600. - eye.y ); if ( th < 90000. && veil_ > .01 ) {
		highp vec2 p = eye.xz + d.xz * th - drift.xy * 1.6; vec2 u = vec2( dot( p, way ), dot( p, vec2( -way.y, way.x ) ) ); vec2 bend = vec2( textureLod( shape, vec3( p / 90000., .3 ).xzy, 3. ).r, textureLod( shape, vec3( p.yx / 80000., .7 ).xzy, 3. ).r ) - .5; u += bend * vec2( 9000., 3800. );
		float px = log2( max( th * .0026, 1. ) ); float n = textureLod( streaks, u / vec2( 52000., 15000. ), max( px - 4.4, 0. ) ).r * .56 + textureLod( streaks, u / vec2( 24000., 5600. ) + .3, max( px - 3.4, 0. ) ).r * .30 + textureLod( streaks, u / vec2( 9000., 1900. ) + .7, max( px - 1.9, 0. ) ).b * .14, big = textureLod( shape, vec3( p / 88000., drift.z + .6 ).xzy, 1. ).r;
		float rip = textureLod( fine, vec3( u / vec2( 9400., 6100. ), .21 ).xzy, 0. ).r * .65 + textureLod( fine, vec3( u / vec2( 3900., 2700. ), .6 ).xzy, 0. ).r * .35, k = smoothstep( .36, .84, n ) * smoothstep( 1. - veil_ * 1.15, 1.35 - veil_ * .8, big ) * .55; k = max( k, smoothstep( .42, .78, rip ) * smoothstep( .70, .97, textureLod( shape, vec3( p / 60000., drift.z + .15 ).xzy, 2. ).r + ( rip - .5 ) * .2 ) * veil_ * .75 ); k *= exp( -th / 60000. ) * smoothstep( .01, .10, d.y );
		vec3 c = beam_high * 3.14159 * ( hg( mu, .62 ) * .8 + hg( mu, -.1 ) * 1.5 ) + above * .8; L += T * c * k; A = 1. - ( 1. - A ) * ( 1. - k );
	}
	if ( wetT < .999 ) { vec3 c = haze * .62; L = L * wetT + c * ( 1. - wetT ); A = 1. - ( 1. - A ) * wetT; }
	COLOR = vec4( min( L, vec3( 60. ) ), A );
}
