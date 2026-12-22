shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;
#include "land.gdshaderinc"
uniform bool salt = true;
uniform int steps = 20; uniform vec4 churn = vec4( 0. );
uniform sampler2D waves : filter_linear_mipmap_anisotropic, repeat_enable;
uniform highp sampler2D depth_tex : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D screen_tex : hint_screen_texture, repeat_disable, filter_linear_mipmap;
varying highp vec3 wp; varying vec3 wn; varying float calm; varying float steepv; varying highp float crest;
void vertex() {
	highp vec4 w = MODEL_MATRIX * vec4( VERTEX, 1. ); wn = vec3( 0., 1., 0. ); steepv = COLOR.r; crest = 0.;
	if ( salt ) {
		w.y = 0.; float h = height_at( w.xz ), dep = max( -h, 0. ); calm = smoothstep( .1, 7., dep ) * .92 + .08; float far = length( w.xz - CAMERA_POSITION_WORLD.xz ); calm *= 1. - smoothstep( 500., 2600., far ) * .85; vec3 o; sea_wave( w.xz, TIME, calm, o, wn ); crest = o.y / max( sea.x, .05 );
		w.xyz += o; w.y += run_up( w.xz, TIME ) * ( 1. - smoothstep( .5, 3., dep ) );
	} else calm = 1.;
	vec2 q = ( w.xz - ripple_rect.xy ) / ripple_rect.z; if ( ripple_rect.w > 0. && all( greaterThan( q, vec2( 0. ) ) ) && all( lessThan( q, vec2( 1. ) ) ) ) w.y += textureLod( ripple_map, q, 0. ).r * smoothstep( 0., .08, min( min( q.x, q.y ), min( 1. - q.x, 1. - q.y ) ) );
	wp = w.xyz; VERTEX = ( inverse( MODEL_MATRIX ) * w ).xyz; wn = normalize( wn ); NORMAL = vec3( 0., 1., 0. );
}
vec3 view_at( vec2 uv, float d, mat4 ip ) { vec4 v = ip * vec4( uv * 2. - 1., d, 1. ); return v.xyz / v.w; }
void fragment() {
	float dist = length( VERTEX ); vec2 p = wp.xz; vec4 fl = salt ? vec4( 0. ) : texture( flow_map, land_uv( p ) ); float lake = salt ? 0. : clamp( fl.a, 0., 1. ), fast = length( fl.xy ), falls = salt ? 0. : smoothstep( .55, 1.1, steepv );
	// small waves: wind over sea and lake, the current down the river
	float gu = gust( p ), chop = salt ? 1. : lake; vec2 wd = normalize( wind.xy + 1e-4 ), n = vec2( 0. ); float amp = clamp( .10 + wind.z * .035, .08, .75 ) * mix( .55, 1.25, gu ), t = TIME;
	if ( chop > .01 ) { float s = .5 + wind.z * .06; vec2 a = texture( waves, p * .115 - wd * t * .055 * s ).xy * 2. - 1., b = texture( waves, turn( p, .7 ) * .29 - wd * t * .11 * s + .4 ).xy * 2. - 1., c = texture( waves, turn( p, -.5 ) * .023 - wd * t * .017 * s ).xy * 2. - 1.; n += ( a + b * .7 + c * .8 ) * amp * chop * ( salt ? 1. : .42 ); }
	if ( ! salt && fast > .01 ) { float per = 1.4; vec2 sum = vec2( 0. ); for ( int k = 0; k < 2; k++ ) { float ph = fract( t / per + float( k ) * .5 ), w = 1. - abs( ph * 2. - 1. ); vec2 q = p - fl.xy * ph * per; sum += ( ( texture( waves, q * .21 + float( k ) * .37 ).xy + texture( waves, q * .63 + float( k ) * .11 ).xy * .7 ) * 2. - 1.7 ) * w; } n += sum * clamp( fast * .42, .06, .95 ) * ( 1. - lake ); }
	float foam = 0.; vec2 q = ( p - ripple_rect.xy ) / ripple_rect.z;
	if ( ripple_rect.w > 0. && all( greaterThan( q, vec2( 0. ) ) ) && all( lessThan( q, vec2( 1. ) ) ) ) { float ed = smoothstep( 0., .08, min( min( q.x, q.y ), min( 1. - q.x, 1. - q.y ) ) ); vec4 r = texture( ripple_map, q ); n -= r.yz * ed * 1.7; foam += r.a * ed * .62; }
	if ( rain > .01 && dist < 60. ) for ( int k = 0; k < 3; k++ ) {  // rings of the rain beyond the simulated patch
		vec2 c = p * ( 1.5 + float( k ) * .8 ) + float( k ) * 5.3, id = floor( c ), h2 = hash2( id + floor( t * 1.1 + hash1( id ) * 9. ) * 3.1 ); float a = fract( t * 1.1 + hash1( id ) * 9. ); vec2 d = fract( c ) - .5 - ( h2 - .5 ) * .5; float l = length( d ), wv = sin( ( l - a * .42 ) * 55. ) * exp( -abs( l - a * .42 ) * 24. ) * ( 1. - a ); n += normalize( d + 1e-4 ) * wv * step( h2.x, rain * 1.4 ) * .45 * ( 1. - dist / 60. );
	}
	n *= mix( 1., .35, smoothstep( 60., 900., dist ) ); vec3 N = normalize( wn + vec3( n.x, 0., n.y ) ), V = normalize( ( INV_VIEW_MATRIX * vec4( VIEW, 0. ) ).xyz ); bool below = ! FRONT_FACING; if ( dot( N, V ) < .02 ) N = normalize( N + V * ( .03 - dot( N, V ) ) );
	vec3 vn = normalize( ( VIEW_MATRIX * vec4( N, 0. ) ).xyz );
	// how much water the eye looks through, and what lies behind it, bent
	highp float dz = texture( depth_tex, SCREEN_UV ).r; vec3 bv = view_at( SCREEN_UV, dz, INV_PROJECTION_MATRIX ); float thick = max( length( bv ) - dist, 0. ); vec2 off = n * .055 * clamp( thick * .7, 0., 1. ) / max( 1., dist * .12 ), uv2 = SCREEN_UV + off; highp float dz2 = texture( depth_tex, uv2 ).r; vec3 bv2 = view_at( uv2, dz2, INV_PROJECTION_MATRIX ); if ( length( bv2 ) < dist ) { uv2 = SCREEN_UV; bv2 = bv; } thick = dz2 <= 0. ? 60. : max( length( bv2 ) - dist, 0. );
	vec3 floor_w = ( INV_VIEW_MATRIX * vec4( bv, 1. ) ).xyz; float down = salt ? max( wp.y - floor_w.y, 0. ) : min( max( wp.y - height_at( p ), 0. ), thick );  // a river runs downhill, so its depth is asked of the bed, not of the view
	vec3 behind = textureLod( screen_tex, uv2, 0. ).rgb; vec3 absorb = salt ? vec3( .42, .092, .068 ) : vec3( .62, .30, .46 ), sun_l = sun_color.rgb * sun_color.a * max( sun_dir.y, .05 );
	vec3 deep = salt ? vec3( .008, .052, .066 ) : mix( vec3( .030, .044, .018 ), vec3( .022, .042, .020 ), lake ); float light = .25 * daylight + .75 * clamp( sun_color.a * max( sun_dir.y, 0. ) * 1.6, 0., 1.2 );
	vec3 T = exp( -absorb * thick * ( salt ? .55 : .62 ) ); float back = pow( max( dot( V, -normalize( sun_dir * vec3( 1., .15, 1. ) ) ), 0. ), 3. ) * clamp( crest * 1.6, 0., 1. ) * sun_color.a; vec3 body = deep * light * 1.7 + vec3( .02, .17, .14 ) * back * ( salt ? 1. : 0. );
	vec3 col = behind * T + body * ( 1. - T );
	// foam: shallows, whitecaps, white water
	float fn = texture( noise_map, p * .31 - fl.xy * 0. + wd * t * .02 ).r, fn2 = texture( noise_map, p * 1.07 + n * .1 ).r, F = 0.;
	if ( salt ) { float sw = sin( down * 9. - t * 1.05 + texture( noise_map, p * .02 ).a * 9. ), shore = smoothstep( .95, .0, down ) * smoothstep( -.1, .9, sw ) * .9 + smoothstep( .13, .0, down ) * .9; F = shore * smoothstep( .25, .75, fn ) * 1.25 + smoothstep( .62 - sea.w * 6., 1.05, crest * .9 + fn * .35 ) * clamp( sea.w * 26., 0., 1. ) * fn2; }
	else { F = smoothstep( .06, .0, down ) * .22 * fn2 * ( .3 + fast ); if ( fast > .9 ) { vec2 q2 = p - fl.xy * fract( t * .5 ) * 2., q3 = p - fl.xy * fract( t * .5 + .5 ) * 2.; float w = abs( fract( t * .5 ) * 2. - 1. ); F += smoothstep( .9, 2.6, fast ) * smoothstep( .42, .8, mix( texture( noise_map, q2 * .4 ).r, texture( noise_map, q3 * .4 + .2 ).r, w ) ) * .8; } }
	float strand = 1., hem = 1.;
	vec3 ng = normalize( cross( dFdx( wp ), dFdy( wp ) ) + vec3( 0., 1e-9, 0. ) ); float stp = salt ? 0. : 1. - smoothstep( .45, .8, abs( ng.y ) );
	if ( max( falls, stp ) > .01 ) {  // falling water: long torn strands, denser and whiter the further it has dropped
		vec2 fd = normalize( ng.xz * sign( ng.y + 1e-4 ) + 1e-4 ); float u = dot( p, vec2( -fd.y, fd.x ) ), y = wp.y; float a = texture( noise_map, vec2( u * .23, y * .021 + t * .34 ) ).r, b = texture( noise_map, vec2( u * .61 + .3, y * .034 + t * .47 ) ).b, c = texture( noise_map, vec2( u * 1.9, y * .10 + t * .95 ) ).r; strand = smoothstep( .26, .78, a * .5 + b * .35 + c * .25 );
		{ vec2 g = ( p + LAND * .5 ) / LCELL; float k = 0.; for ( int i = 0; i < 9; i++ ) k += step( -90., texelFetch( water_map, clamp( ivec2( floor( g + .5 + ( vec2( float( i % 3 ), float( i / 3 ) ) - 1. ) * 1.1 + ( vec2( a, b ) - .5 ) * 1.2 ) ), ivec2( 0 ), ivec2( LN - 1 ) ), 0 ).r ); hem = mix( 1., smoothstep( .62, 1., k / 9. ), max( falls, stp ) ); }  // the sheet thins out to its sides
		F = mix( F, .16 + strand * .72, falls * max( stp, .0 ) ) * hem; col = mix( behind, col, hem ); n = mix( n, vec2( -fd.y, fd.x ) * ( a - b ) * 1.6 + fd * ( c - .5 ), falls ); N = normalize( wn + vec3( n.x, 0., n.y ) ); vn = normalize( ( VIEW_MATRIX * vec4( N, 0. ) ).xyz );
	}
	if ( ! salt && churn.w > 0. ) {  // where the sheet lands the pool boils, and the froth drifts off in ragged rafts
		vec2 g = p - churn.xy; float l = length( g * vec2( .72, 1. ) ), k = smoothstep( churn.w, 0., l ); if ( k > .001 ) { vec2 o = normalize( g + 1e-3 ); float f1 = fract( t * .22 ), f2 = fract( t * .22 + .5 ), w = abs( f1 * 2. - 1. ); float a = mix( texture( noise_map, ( p - o * f1 * 3. ) * .34 ).r, texture( noise_map, ( p - o * f2 * 3. ) * .34 + .4 ).r, w ), b = mix( texture( noise_map, ( p - o * f1 * 3. ) * 1.1 ).b, texture( noise_map, ( p - o * f2 * 3. ) * 1.1 + .2 ).b, w ); k *= 1. - stp; F = max( F, smoothstep( 1.02 - k * 1.05, 1.30 - k * .75, a * .65 + b * .55 ) * .92 ); n += ( vec2( a, b ) - .5 ) * 1.4 * k; N = normalize( wn + vec3( n.x, 0., n.y ) ); vn = normalize( ( VIEW_MATRIX * vec4( N, 0. ) ).xyz ); }
	}
	F = clamp( F + foam * smoothstep( .1, .7, fn2 + foam * .5 ), 0., 1. );
	// mirror: march the picture we already have; the sky fills the rest
	float fres = ( .02 + .98 * pow( 1. - max( dot( N, V ), 0. ), 5. ) ) * hem, hit = 0.; vec3 seen = vec3( 0. );
	if ( ! below && steps > 0 && F < .9 ) {
		vec3 flatN = normalize( ( VIEW_MATRIX * vec4( normalize( mix( wn, N, .45 ) ), 0. ) ).xyz ), R = reflect( normalize( VERTEX ), flatN ); float len = 1.5 + dist * .10; vec3 s = VERTEX; float prev = 0., jit = fract( 52.98 * fract( dot( FRAGCOORD.xy, vec2( .0671, .00584 ) ) ) );
		if ( R.z < .55 ) for ( int k = 0; k < steps; k++ ) {
			float a = len * ( k == 0 ? .4 + jit * .6 : 1. ); s += R * a; vec4 c = PROJECTION_MATRIX * vec4( s, 1. ); if ( c.w <= 0. ) break; vec2 u = c.xy / c.w * .5 + .5; if ( any( lessThan( u, vec2( 0. ) ) ) || any( greaterThan( u, vec2( 1. ) ) ) ) break;
			highp float d = textureLod( depth_tex, u, 0. ).r; if ( d > 0. ) { vec3 g = view_at( u, d, INV_PROJECTION_MATRIX ); float gap = g.z - s.z; if ( gap > 0. && gap < a * 2.2 + 1.5 ) { vec3 lo = s - R * a, hi = s; for ( int j = 0; j < 4; j++ ) { vec3 mid = ( lo + hi ) * .5; vec4 mc = PROJECTION_MATRIX * vec4( mid, 1. ); vec2 mu = mc.xy / mc.w * .5 + .5; float md = view_at( mu, textureLod( depth_tex, mu, 0. ).r, INV_PROJECTION_MATRIX ).z; if ( md > mid.z ) hi = mid; else lo = mid; u = mu; }
				vec2 ed = smoothstep( vec2( 0. ), vec2( .10 ), u ) * smoothstep( vec2( 0. ), vec2( .10 ), 1. - u ); hit = ed.x * ed.y; seen = textureLod( screen_tex, u, 0. ).rgb; break; } }
			len *= 1.28;
		}
	}
	if ( ! below && ! salt ) {  // hills and trees round the water, where the sky would otherwise shine through them
		vec3 Rw = reflect( -V, N ); float up = Rw.y - .16 - texture( noise_map, vec2( atan( Rw.x, Rw.z ) * .5, .3 ) ).r * .22, k = ( 1. - smoothstep( -.05, .06, up ) ) * ( 1. - hit ) * .85; seen = mix( seen, vec3( .040, .052, .022 ) * ( .25 + sun_l * 1.1 ), k / max( k + hit, 1e-3 ) * step( 1e-3, k ) ); hit = max( hit, k );
	}
	float rough = mix( .035, .16, clamp( wind.z * .03, 0., 1. ) ) + smoothstep( 40., 900., dist ) * .16;
	if ( below ) { ALBEDO = vec3( 0. ); EMISSION = mix( behind * .9, deep * light * 2., smoothstep( 0., .6, 1. - abs( dot( N, V ) ) ) ); ROUGHNESS = .1; SPECULAR = .2; }
	else { vec3 lit = mix( vec3( .78, .82, .84 ), mix( vec3( .20, .27, .28 ), vec3( .62, .68, .70 ), strand ), falls ); ALBEDO = lit * F; EMISSION = col * ( 1. - F ) * ( 1. - fres ) + seen * hit * fres * ( 1. - F ); ROUGHNESS = mix( rough, .75, F ); SPECULAR = .5 * ( 1. - hit ) * ( 1. - F * .7 ) * .82 * hem; }
	NORMAL = vn; ALPHA = smoothstep( 0., .05, thick + F * .05 ) * mix( 1., smoothstep( .0, .3, strand + .12 ), falls );
}
