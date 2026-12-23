shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;
#include "land.gdshaderinc"
global uniform vec4 boat_at;
// kind 0: the sea. 1: river and lake near the eye, a fine net that really moves. 2: river and lake further off.
uniform int kind = 0; uniform int steps = 20; uniform vec4 churn = vec4( 0. ); uniform highp vec4 net = vec4( 0., 0., 0., 0. );  // middle of the near net, half its width
uniform sampler2D foam_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform highp sampler2D depth_tex : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D screen_tex : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D mirror_tex : filter_linear, repeat_disable; uniform highp vec4 mirror = vec4( 0. ); uniform int taps = 2;  // the island seen from under the surface: height of that surface, in use, how much wider than the view
varying highp vec3 wp; varying highp vec2 rp; varying vec3 gain; varying float steepv; varying float crest; varying float miss; varying vec2 brk; varying float level;
const float PER = 1.25;
float fresh_level( highp vec2 p, out float none ) {
	highp vec2 g = clamp( ( p + LAND * .5 ) / LCELL, vec2( 0. ), vec2( float( LN ) - 1.001 ) ); ivec2 i = ivec2( floor( g ) ); vec2 f = g - vec2( i ); float s = 0., w = 0.;
	for ( int k = 0; k < 4; k++ ) { ivec2 o = ivec2( k & 1, k >> 1 ); float v = texelFetch( water_map, i + o, 0 ).r, u = ( o.x == 1 ? f.x : 1. - f.x ) * ( o.y == 1 ? f.y : 1. - f.y ); if ( v > -100. ) { s += v * u; w += u; } } none = w > .02 ? 0. : 1.; return w > .02 ? s / w : height_at( p );
}
float in_pool( highp vec2 p, out vec2 q ) { q = ( p - ripple_rect.xy ) / ripple_rect.z; vec2 e = min( q, 1. - q ); return ripple_rect.w > 0. ? smoothstep( 0., .07, min( e.x, e.y ) ) : 0.; }
float squall( highp vec2 p ) { return mix( .55, 1.35, gust( p ) ); }  // gusts darken and roughen the water in patches that run with the wind
#include "sunlight.gdshaderinc"
void vertex() {
	highp vec4 w = MODEL_MATRIX * vec4( VERTEX, 1. ); float gap = UV.x; miss = 0.; steepv = 0.; crest = 0.; brk = vec2( 0. ); rp = w.xz; level = 0.; float cat = squall( w.xz ); vec2 pq; float pk = in_pool( w.xz, pq );
	if ( kind == 0 ) {
		float dep = -height_at( w.xz ), d = shore_at( w.xz ); if ( any( greaterThan( abs( w.xz ), vec2( LAND * .5 - 4. ) ) ) ) { if ( ! in_town( w.xz ) ) dep = 60.; d = 90.; } gain = sea_gain( dep ) * vec3( 1., mix( .8, 1.15, cat ), cat ); w.y = 0.; vec3 o = vec3( 0. ); float far = distance( w.xz, CAMERA_POSITION_WORLD.xz );
		if ( far < 2400. ) { o += textureLod( wave_a, vec3( tile_uv( w.xz, 0 ), 0. ), max( log2( gap / 1.35 ), 0. ) ).xyz * gain.x; if ( gap < 6. ) o += textureLod( wave_a, vec3( tile_uv( w.xz, 1 ), 1. ), max( log2( gap / .242 ), 0. ) ).xyz * gain.y; if ( gap < 1. ) o += textureLod( wave_a, vec3( tile_uv( w.xz, 2 ), 2. ), max( log2( gap / .0445 ), 0. ) ).xyz * gain.z; }
		vec3 b = breaker( w.xz, d ); crest = ( o.y + b.x * .8 ) / max( sea.x, .25 ); w.xyz += o; w.y += b.x; w.y = mix( w.y, max( w.y * .3, 0. ) + swash( w.xz ).x, smoothstep( 5., -1., d ) ); brk = vec2( b.x, b.y );
	} else {
		if ( kind == 1 ) { level = fresh_level( w.xz, miss ); w.y = level; steepv = textureLod( flow_map, land_uv( w.xz ), 0. ).b; } else { steepv = COLOR.r; level = w.y; }
		vec4 fl = textureLod( flow_map, land_uv( w.xz ), 0. ); float dep = w.y - height_at( w.xz ), fast = length( fl.xy ), calm = 1. - smoothstep( .25, .6, steepv ); gain = vec3( 0., swell.x * smoothstep( .1, 1.6, dep ) * clamp( fl.a, 0., 1. ) * mix( .7, 1.2, cat ), mix( clamp( .35 + fast * .75, 0., 1.5 ), swell.y * cat, clamp( fl.a, 0., 1. ) ) * smoothstep( -.02, .35, dep ) ) * calm;
		if ( kind == 1 ) { vec2 a = abs( w.xz - net.xy ); float near_ = 1. - smoothstep( net.z * .66, net.z * .92, max( a.x, a.y ) ); vec3 o = vec3( 0. );
			if ( gain.y > .01 ) o += textureLod( wave_a, vec3( tile_uv( w.xz, 1 ), 1. ), max( log2( gap / .242 ), 0. ) ).xyz * gain.y;
			for ( int k = 0; k < 2; k++ ) { float ph = fract( wtime / PER + float( k ) * .5 ); o += textureLod( wave_a, vec3( tile_uv( w.xz - fl.xy * ( ph - .5 ) * PER, 2 ), 2. ), max( log2( gap / .0445 ), 0. ) ).xyz * gain.z * ( 1. - abs( ph * 2. - 1. ) ); } w.xyz += o * near_; crest = o.y * 6.; }
	}
	if ( pk > 0. && gap < 1.4 ) w.y += textureLod( ripple_map, pq, 0. ).r * pk;
	wp = w.xyz; VERTEX = ( inverse( MODEL_MATRIX ) * w ).xyz; NORMAL = vec3( 0., 1., 0. );
}
vec3 view_at( vec2 uv, float d, mat4 ip ) { vec4 v = ip * vec4( uv * 2. - 1., d, 1. ); return v.xyz / v.w; }
float lace( highp vec2 p, float cover, vec2 drift, float s ) {  // torn foam that covers this much of the water, carried along without smearing
	if ( cover < .004 ) return 0.; float t = wtime * .31, a = fract( t ), b = fract( t + .5 ), w = abs( a * 2. - 1. ); vec4 A = texture( foam_tex, ( p - drift * a * 3.2 ) * s ), B = texture( foam_tex, ( p - drift * b * 3.2 ) * s + .37 ); vec2 q = mix( A.rg, B.rg, w ); float v = q.x * .74 + q.y * .26, th = 1. - cover; return smoothstep( th - .06, th + .22, v + cover * .12 ) * mix( .55, 1., cover );
}
void fragment() {
	if ( boat_at.w > 0. ) { vec2 b = wp.xz - boat_at.xy; float bs = sin( boat_at.z ), bc = cos( boat_at.z ); b = vec2( b.x * bc - b.y * bs, b.x * bs + b.y * bc ); bool big = boat_at.w > 1.5; float bt = b.y / ( big ? 3.17 : 2.35 ); if ( abs( bt ) < 1. && abs( b.x ) < ( big ? .86 : .70 ) * ( bt > 0. ? pow( 1. - pow( bt, 2.7 ), .6 ) : 1. - pow( -bt, 3.2 ) * .46 ) ) discard; }  // no sea inside the skiff
	if ( miss > 0. ) discard; if ( kind == 2 ) { vec2 a = abs( rp - net.xy ); if ( max( a.x, a.y ) < net.z - 2.6 ) discard; }
	bool salt = kind == 0; float dist = length( VERTEX ); highp vec2 p = wp.xz; vec4 fl = salt ? vec4( 0. ) : texture( flow_map, land_uv( p ) ); float lake = salt ? 0. : clamp( fl.a, 0., 1. ), fast = length( fl.xy ), falls = salt ? 0. : smoothstep( .55, 1.1, steepv );
	// the slope of the water: every wave in the engine's three tiles, and the pool of moving water round the hero
	vec2 sl = vec2( 0. ); float var = .00012 + .00002 * wind.z, white = 0.; vec4 e;
	if ( salt ) { e = texture( wave_b, vec3( tile_uv( rp, 0 ), 0. ) ); sl += e.xy * gain.x; var += max( e.z - dot( e.xy, e.xy ), 0. ) * gain.x * gain.x; white += texture( wave_a, vec3( tile_uv( rp, 0 ), 0. ) ).a * gain.x; }
	if ( gain.y > .01 ) { e = texture( wave_b, vec3( tile_uv( rp, 1 ), 1. ) ); sl += e.xy * gain.y; var += max( e.z - dot( e.xy, e.xy ), 0. ) * gain.y * gain.y; white += texture( wave_a, vec3( tile_uv( rp, 1 ), 1. ) ).a * gain.y * .8; }
	if ( salt || fast < .05 ) { e = texture( wave_b, vec3( tile_uv( rp, 2 ), 2. ) ); sl += e.xy * gain.z; var += max( e.z - dot( e.xy, e.xy ), 0. ) * gain.z * gain.z; }
	else for ( int k = 0; k < 2; k++ ) { float ph = fract( wtime / PER + float( k ) * .5 ), w = 1. - abs( ph * 2. - 1. ); e = texture( wave_b, vec3( tile_uv( rp - fl.xy * ( ph - .5 ) * PER, 2 ), 2. ) ); sl += e.xy * gain.z * w; var += max( e.z - dot( e.xy, e.xy ), 0. ) * gain.z * gain.z * w; }
	{ float nr = smoothstep( 46., 5., dist ) * gain.z; if ( nr > .02 ) { highp vec2 g = rp - wind.xy * wtime * .10; vec2 a = texture( wave_b, vec3( tile_uv( g * 3.1, 2 ), 2. ) ).xy, b = texture( wave_b, vec3( tile_uv( vec2( g.y, -g.x ) * 6.7 + 1.7, 2 ), 2. ) ).xy; sl += ( a * .52 + vec2( -b.y, b.x ) * .34 ) * nr; } }  // cat's paws and the finest wrinkles
	if ( salt && brk.x + brk.y > .002 ) { float d = shore_at( rp ), h1 = breaker( rp, d + .25 ).x, h0 = breaker( rp, d - .25 ).x; vec2 g = vec2( shore_at( rp + vec2( 2., 0. ) ) - shore_at( rp - vec2( 2., 0. ) ), shore_at( rp + vec2( 0., 2. ) ) - shore_at( rp - vec2( 0., 2. ) ) ); sl += normalize( g + 1e-4 ) * clamp( ( h1 - h0 ) * 2., -1.1, 1.1 ); }
	vec2 q; float foam = 0., pk = in_pool( p, q ); if ( pk > 0. ) { vec4 r = texture( ripple_map, q ); sl += r.yz * pk; foam = r.a * pk; }
	if ( rain > .01 && dist < 60. ) for ( int k = 0; k < 3; k++ ) {  // rings of the rain
		vec2 c = p * ( 1.7 + float( k ) * .9 ) + float( k ) * 5.3, id = floor( c ), h2 = hash2( id + floor( wtime * 1.1 + hash1( id ) * 9. ) * 3.1 ); float a = fract( wtime * 1.1 + hash1( id ) * 9. ); vec2 d = fract( c ) - .5 - ( h2 - .5 ) * .5; float l = length( d ), wv = sin( ( l - a * .42 ) * 55. ) * exp( -abs( l - a * .42 ) * 24. ) * ( 1. - a ); sl -= normalize( d + 1e-4 ) * wv * step( h2.x, rain * 1.4 ) * .40 * ( 1. - dist / 60. ); }
	vec3 ng = normalize( cross( dFdx( wp ), dFdy( wp ) ) + vec3( 0., 1e-9, 0. ) ); float stp = salt ? 0. : 1. - smoothstep( .45, .8, abs( ng.y ) ); vec2 n = -sl;
	vec3 N = normalize( vec3( n.x, 1., n.y ) ), V = normalize( ( INV_VIEW_MATRIX * vec4( VIEW, 0. ) ).xyz ); bool below = ! FRONT_FACING; float sig = sqrt( var ); if ( ! below && dot( N, V ) < .03 ) N = normalize( N + V * ( .04 - dot( N, V ) ) );
	vec3 vn = normalize( ( VIEW_MATRIX * vec4( N, 0. ) ).xyz );
	// how much water the eye looks through, and what lies behind it, bent
	highp float dz = texture( depth_tex, SCREEN_UV ).r; vec3 bv = view_at( SCREEN_UV, dz, INV_PROJECTION_MATRIX ); float thick = max( length( bv ) - dist, 0. ); vec2 off = n * vec2( 1., -1. ) * .10 * clamp( thick * .8, 0., 1. ) / max( 1., dist * .16 ), uv2 = SCREEN_UV + off; highp float dz2 = texture( depth_tex, uv2 ).r; vec3 bv2 = view_at( uv2, dz2, INV_PROJECTION_MATRIX ); if ( length( bv2 ) < dist ) { uv2 = SCREEN_UV; bv2 = bv; } thick = dz2 <= 0. ? 60. : max( length( bv2 ) - dist, 0. );
	vec3 floor_w = ( INV_VIEW_MATRIX * vec4( bv, 1. ) ).xyz; float down = salt ? max( wp.y - floor_w.y, 0. ) : min( max( wp.y - height_at( p ), 0. ), thick );  // a river runs downhill, so its depth is asked of the bed, not of the view
	float open_ = sunlit( wp ); vec3 behind = textureLod( screen_tex, uv2, 0. ).rgb, absorb = salt ? vec3( .42, .092, .068 ) : vec3( .62, .30, .46 ), sun_l = sun_color.rgb * sun_color.a * max( sun_dir.y, .05 ) * open_;
	vec3 deep = salt ? vec3( .008, .052, .066 ) : mix( vec3( .030, .044, .018 ), vec3( .020, .046, .026 ), lake ); float light = .25 * daylight + .75 * clamp( sun_color.a * max( sun_dir.y, 0. ) * 1.6, 0., 1.2 ) * open_;
	float churned = clamp( foam * .55 + brk.y * .5 + white * .4, 0., 1. ); absorb *= 1. + churned * 2.; deep = mix( deep, salt ? vec3( .07, .20, .20 ) : vec3( .10, .14, .09 ), churned * .6 );  // air beaten into it makes it milky
	vec3 T = exp( -absorb * thick * ( salt ? .55 : .62 ) ); vec3 toL = normalize( vec3( sun_dir.x, sun_dir.y * .3, sun_dir.z ) ); float back = pow( max( dot( V, -toL ), 0. ), 2.5 ) * smoothstep( .1, 1.3, crest + brk.x * 1.4 ) + .16 * smoothstep( .3, 1.6, crest + brk.x * 1.6 ) * max( dot( vec3( n.x, 0., n.y ), V ), 0. ); vec3 body = deep * light * 1.7 + ( salt ? vec3( .03, .24, .19 ) : vec3( .05, .10, .035 ) ) * back * sun_color.rgb * sun_color.a * open_;  // light through the thin top of a wave
	vec3 col = behind * T + body * ( 1. - T );
	// white water
	float F = 0.; vec2 drift = salt ? wind.xy * .25 : fl.xy + wind.xy * .10 * lake;
	if ( salt ) { float edge_ = smoothstep( .16, .0, down ) * smoothstep( 8., -1., shore_at( rp ) ); F = lace( rp, clamp( white * 1.1 + brk.y * 1.05, 0., 1. ), drift, .16 ); F = max( F, lace( rp, edge_ * .85, vec2( .1 ), .45 ) ); }
	else { float run = smoothstep( .75, 2.6, fast ) * ( 1. - lake ), edge_ = smoothstep( .09, .0, down ) * ( .22 + .3 * min( fast, 1. ) + .25 * smoothstep( 6., 14., wind.z ) * lake ); F = lace( p, clamp( run * .85 + edge_ + white * .9, 0., .95 ), drift, .33 ); }
	F = max( F, lace( p, clamp( foam * 1.15, 0., 1. ), drift, .52 ) );
	float strand = 1., hem = 1.;
	if ( max( falls, stp ) > .01 ) {  // falling water: long torn strands, denser and whiter the further it has dropped
		vec2 fd = normalize( ng.xz * sign( ng.y + 1e-4 ) + 1e-4 ); float u = dot( p, vec2( -fd.y, fd.x ) ), y = wp.y, t = wtime; float a = texture( noise_map, vec2( u * .23, y * .021 + t * .34 ) ).r, b = texture( noise_map, vec2( u * .61 + .3, y * .034 + t * .47 ) ).b, c = texture( foam_tex, vec2( y * .06 + t * .62, u * .31 ) ).a; strand = smoothstep( .26, .78, a * .5 + b * .35 + c * .28 );
		{ vec2 g = ( p + LAND * .5 ) / LCELL; float k = 0.; for ( int i = 0; i < 9; i++ ) k += step( -90., texelFetch( water_map, clamp( ivec2( floor( g + .5 + ( vec2( float( i % 3 ), float( i / 3 ) ) - 1. ) * 1.1 + ( vec2( a, b ) - .5 ) * 1.2 ) ), ivec2( 0 ), ivec2( LN - 1 ) ), 0 ).r ); hem = mix( 1., smoothstep( .62, 1., k / 9. ), max( falls, stp ) ); }  // the sheet thins out to its sides
		F = mix( F, .16 + strand * .72, falls * max( stp, .0 ) ) * hem; col = mix( behind, col, hem ); n = mix( n, vec2( -fd.y, fd.x ) * ( a - b ) * 1.6 + fd * ( c - .5 ), falls ); N = normalize( vec3( n.x, 1., n.y ) ); vn = normalize( ( VIEW_MATRIX * vec4( N, 0. ) ).xyz );
	}
	if ( ! salt && churn.w > 0. ) {  // where the sheet lands the pool boils, and the froth drifts off in ragged rafts
		vec2 g = p - churn.xy; float l = length( g * vec2( .72, 1. ) ), k = smoothstep( churn.w, 0., l ) * ( 1. - stp ); if ( k > .001 ) { vec2 o = normalize( g + 1e-3 ); F = max( F, lace( p, clamp( k * 1.25, 0., 1. ), o, .20 ) ); vec4 r = texture( foam_tex, p * .11 - o * wtime * .11 ); n += ( r.bg - .5 ) * 1.1 * k; N = normalize( vec3( n.x, 1., n.y ) ); vn = normalize( ( VIEW_MATRIX * vec4( N, 0. ) ).xyz ); }
	}
	F = clamp( F, 0., 1. );
	// mirror: march the picture we already have; the sky fills the rest. A rough sea mirrors less at a low angle
	float fres = ( .02 + .98 * pow( 1. - clamp( dot( N, V ), 0., 1. ), 5. * exp( -2.69 * sig ) ) / ( 1. + 22.7 * pow( sig, 1.5 ) ) ) * hem, hit = 0.; vec3 seen = vec3( 0. );
	float glass = 0.; if ( ! below && mirror.y > .5 && F < .97 ) glass = smoothstep( 1.3, .5, abs( ( salt ? 0. : level ) - mirror.x ) ) * ( 1. - falls );
	if ( glass > .001 ) {  // the mirrored island, bent by every wave, and drawn long where small waves tilt the surface towards you and away
		vec2 vh = normalize( V.xz + 1e-5 ); float D = clamp( dist * .55, 1.2, 45. ), tot = 0., sp = min( sig * 1.5, .22 ); vec3 Nm = normalize( mix( vec3( 0., 1., 0. ), N, mix( 1., .55, smoothstep( 20., 200., dist ) ) ) );
		for ( int k = -taps; k <= taps; k++ ) { float o = taps > 0 ? float( k ) / float( taps ) : 0., w = exp( -o * o * 1.6 ); vec3 R = reflect( -V, normalize( Nm + vec3( vh.x, 0., vh.y ) * o * sp ) ); R.y = max( R.y, .012 ); vec4 c = PROJECTION_MATRIX * ( VIEW_MATRIX * vec4( wp + vec3( R.x, -R.y, R.z ) * D, 1. ) ); vec2 u = c.xy / max( c.w, .01 ) * .5 / mirror.z + .5; u.y = 1. - u.y; seen += min( textureLod( mirror_tex, clamp( u, vec2( .002 ), vec2( .998 ) ), 0. ).rgb, vec3( 14. ) ) * w; tot += w; }
		seen /= tot; hit = glass;
	}
	if ( ! below && steps > 0 && F < .9 && glass < .5 ) {
		vec3 flatN = normalize( ( VIEW_MATRIX * vec4( normalize( mix( vec3( 0., 1., 0. ), N, .6 ) ), 0. ) ).xyz ), R = reflect( normalize( VERTEX ), flatN ); float len = 1.5 + dist * .10; vec3 s = VERTEX; float jit = fract( 52.98 * fract( dot( FRAGCOORD.xy, vec2( .0671, .00584 ) ) ) );
		if ( R.z < .55 ) for ( int k = 0; k < steps; k++ ) {
			float a = len * ( k == 0 ? .4 + jit * .6 : 1. ); s += R * a; vec4 c = PROJECTION_MATRIX * vec4( s, 1. ); if ( c.w <= 0. ) break; vec2 u = c.xy / c.w * .5 + .5; if ( any( lessThan( u, vec2( 0. ) ) ) || any( greaterThan( u, vec2( 1. ) ) ) ) break;
			highp float d = textureLod( depth_tex, u, 0. ).r; if ( d > 0. ) { vec3 g = view_at( u, d, INV_PROJECTION_MATRIX ); float gap = g.z - s.z; if ( gap > 0. && gap < a * 2.2 + 1.5 ) { vec3 lo = s - R * a, hi = s; for ( int j = 0; j < 4; j++ ) { vec3 mid = ( lo + hi ) * .5; vec4 mc = PROJECTION_MATRIX * vec4( mid, 1. ); vec2 mu = mc.xy / mc.w * .5 + .5; float md = view_at( mu, textureLod( depth_tex, mu, 0. ).r, INV_PROJECTION_MATRIX ).z; if ( md > mid.z ) hi = mid; else lo = mid; u = mu; }
				vec2 ed = smoothstep( vec2( 0. ), vec2( .10 ), u ) * smoothstep( vec2( 0. ), vec2( .10 ), 1. - u ); hit = ed.x * ed.y; seen = textureLod( screen_tex, u, 0. ).rgb; break; } }
			len *= 1.28;
		}
	}
	if ( ! below && ! salt && glass < .5 ) {  // hills and trees round the water, where the sky would otherwise shine through them
		vec3 Rw = reflect( -V, N ); float up = Rw.y - .16 - texture( noise_map, vec2( atan( Rw.x, Rw.z ) * .5, .3 ) ).r * .22, k = ( 1. - smoothstep( -.05, .06, up ) ) * ( 1. - hit ) * .85; seen = mix( seen, vec3( .040, .052, .022 ) * ( .25 + sun_l * 1.1 ), k / max( k + hit, 1e-3 ) * step( 1e-3, k ) ); hit = max( hit, k );
	}
	float rough = clamp( pow( var * 1.15, .25 ), .05, .55 );
	if ( below ) { ALBEDO = vec3( 0. ); EMISSION = mix( behind * .9, deep * light * 2., smoothstep( 0., .6, 1. - abs( dot( N, V ) ) ) ); ROUGHNESS = .1; SPECULAR = .2; }
	else { vec3 lit = mix( vec3( .80, .84, .85 ), mix( vec3( .20, .27, .28 ), vec3( .62, .68, .70 ), strand ), falls ); ALBEDO = lit * F; EMISSION = col * ( 1. - F ) * ( 1. - fres ) + seen * hit * fres * ( 1. - F ); ROUGHNESS = mix( rough, .75, F ); RADIANCE = vec4( 0., 0., 0., hit * ( 1. - F ) ); SPECULAR = .5 * ( 1. - F * .7 ) * mix( .9, .62, smoothstep( .05, .25, sig ) ) * hem; }
	NORMAL = vn; ALPHA = smoothstep( 0., .05, thick + F * .05 ) * mix( 1., smoothstep( .0, .3, strand + .12 ), falls ); skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = SPECULAR;
}
