// The clouds as a body of air: where they are, how thick, how high. The dome that is seen and the shadow on the land are both cut from this one thing.
uniform sampler3D shape : filter_linear_mipmap, repeat_enable; uniform sampler3D fine : filter_linear_mipmap, repeat_enable; uniform sampler2D hills : filter_linear, repeat_disable;
uniform highp vec4 deck = vec4( 950., 2000., .25, 0. );   // underside, tops, how much of the sky, rain falling from them
uniform highp vec4 drift = vec4( 0. );                    // how far the wind has carried them x, z; slow change; how far the tops lean
uniform vec2 way = vec2( 1., 0. ); uniform vec3 sunv = vec3( 0., 1., 0. );
const float THICK = .042;  // light lost for each metre of full cloud
vec4 plan( highp vec2 p ) {  // over a place: how full, how tall, how much it rains, how heavy the cloud
	highp vec2 q = p - drift.xy; float a = textureLod( shape, vec3( q / 62400., drift.z ).xzy, 1. ).r, b = textureLod( shape, vec3( q.yx / 20800., drift.z * 3. + .37 ).xzy, 1. ).r;
	vec2 hq = ( p - way * 420. ) / 6000. + .5; float hill = textureLod( hills, hq, 0. ).r;  // air pushed up a mountain makes its own cloud, a little downwind
	float C = deck.z, n = a * .55 + b * .45 - .5, cov = clamp( C * 1.12 - .06 + n * mix( 1.15, .5, C ) + hill * .34 * ( 1. - C * .6 ), 0., 1. ); return vec4( cov, clamp( .28 + cov * .66 + ( b - .5 ) * .55, .22, 1. ), smoothstep( .74, .98, cov + ( a - .5 ) * .25 ) * deck.w, .12 + 1.75 * a * a * ( .4 + b * 1.2 ) );
}
float dense( highp vec3 p, float h, vec4 w, float lod, bool rich ) {
	h -= ( w.w - .4 ) * -.045 * smoothstep( .6, 1., deck.z ) + .03 * smoothstep( .6, 1., deck.z ); if ( deck.z > .6 && h < .3 ) h -= ( textureLod( fine, vec3( ( p.xz - drift.xy ) / 2900., .4 ).xzy, 1. ).r - .45 ) * .16 * smoothstep( .6, 1., deck.z ); if ( w.x <= .01 || h <= 0. || h >= w.y ) return 0.; highp vec3 q = vec3( p.x - drift.x - way.x * drift.w * h, p.y, p.z - drift.y - way.y * drift.w * h );
	float body = textureLod( shape, q / 5200., lod ).r * smoothstep( 0., .07, h ) * ( 1. - smoothstep( w.y * .45, w.y, h ) * .92 ), d = ( body - ( 1. - w.x ) ) / w.x; if ( d <= 0. ) return 0.;
	if ( rich ) { float f = textureLod( fine, q / 880., max( lod - .5, 0. ) ).r * .70 + textureLod( fine, q / 233., max( lod + .5, 0. ) ).r * .30; f = clamp( ( f - .5 ) * 2.1 + .5, 0., 1. ); f = mix( f, 1. - f, clamp( h * 6., 0., 1. ) ) * .72; d = ( d - f * ( 1. - d ) ) * 3.6; }
	return clamp( d * 1.7, 0., 1. ) * mix( .55, 1., clamp( h * 3., 0., 1. ) );
}
