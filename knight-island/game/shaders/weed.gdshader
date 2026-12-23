shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
// What grows under water. It moves with the very waves that pass over it: the water swings to and fro under a swell, less the deeper it is, and takes the plant along; a river lays it down.
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic, repeat_disable; uniform sampler2D tn : filter_linear_mipmap_anisotropic, repeat_disable;
global uniform vec4 boat_at; uniform int kind = 0; uniform vec2 reach = vec2( 14., 55. ); uniform bool afar = false;
varying highp vec3 wp; varying vec3 id; varying vec4 vc; varying float surf_;
#include "sunlight.gdshaderinc"
void vertex() {
	highp vec3 root = MODEL_MATRIX[ 3 ].xyz, w = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; float d = distance( root, EYE ), sd = INSTANCE_CUSTOM.z, near = reach.x * ( .78 + .44 * sd ), last = reach.y * ( .45 + .55 * fract( sd * 7.13 ) ); id = vec3( sd, INSTANCE_CUSTOM.w, INSTANCE_CUSTOM.y ); vc = COLOR; surf_ = INSTANCE_CUSTOM.x; vec3 N = normalize( ( MODEL_MATRIX * vec4( NORMAL, 0. ) ).xyz );
	if ( afar ? ( d < near || d > last ) : d >= near ) { VERTEX = vec3( 0. ); wp = root; } else {
	if ( afar ) w = root + ( w - root ) * smoothstep( last, last * .8, d );
	bool salt = kind < 6; float up = max( w.y - root.y, 0. ), b = clamp( COLOR.r, 0., 1.2 ), dep = INSTANCE_CUSTOM.y, dh = max( dep - up, 0. ), ph = COLOR.b * 6.28 + sd * 40.; vec2 o = vec2( 0. ); float lift = 0.;
	// the water swings here, up where this part of the plant is
	if ( salt ) { vec3 g = sea_gain( dep ); vec3 a = textureLod( wave_a, vec3( tile_uv( root.xz, 0 ), 0. ), 2. ).xyz * g.x, c = textureLod( wave_a, vec3( tile_uv( root.xz, 1 ), 1. ), 1.5 ).xyz * g.y; o = a.xz * exp( -dh * .045 ) * 1.5 + c.xz * exp( -dh * .28 ) * 1.6; lift = a.y + c.y; }
	else { vec3 c = textureLod( wave_a, vec3( tile_uv( root.xz, 1 ), 1. ), 1. ).xyz * swell.x; o = c.xz * exp( -dh * .3 ) * 1.2; lift = c.y; }
	float slow = textureLod( noise_map, root.xz * .006 + wtime * .0035, 0. ).b - .5, slow2 = textureLod( noise_map, root.zx * .006 - wtime * .0030, 0. ).b - .5; o += vec2( slow, slow2 ) * ( .25 + up * .12 );
	o += vec2( sin( wtime * 1.3 + ph + up * 2.1 ), cos( wtime * 1.05 + ph * 1.7 + up * 1.7 ) ) * ( .015 + .012 * up );
	vec2 fl = salt ? vec2( 0. ) : textureLod( flow_map, land_uv( root.xz ), 0. ).xy; float v = length( fl );
	float L = up, lay = v / ( v + .30 ); vec2 off = o * smoothstep( 0., .9, b ) * min( 1., .35 + up ); if ( v > .03 ) { vec2 f = fl / v, s = vec2( -f.y, f.x ); off += f * L * lay * .96 + s * sin( wtime * ( 2.2 + v * 2. ) - up * 4.5 + ph ) * .10 * L * lay; }
	// whoever swims or rows through it pushes it aside
	for ( int k = 0; k < 2; k++ ) { highp vec3 h = ( k == 0 ? hero : mate ) + vec3( 0., .85, 0. ); vec3 q = w + vec3( off.x, 0., off.y ) - h; float l = length( q * vec3( 1., .75, 1. ) ), R = 1.15; if ( l < R ) { float f = 1. - l / R; off += q.xz / max( length( q.xz ), .08 ) * f * R * .85 * smoothstep( 0., .5, b ); } }
	if ( boat_at.w > 0. ) { vec2 q = w.xz + off - boat_at.xy; float s = sin( boat_at.z ), c = cos( boat_at.z ); vec2 e = vec2( q.x * c - q.y * s, q.x * s + q.y * c ); if ( abs( e.x ) < .9 && abs( e.y ) < ( boat_at.w > 1.5 ? 3.4 : 2.6 ) && w.y > surf_ - .4 ) w.y -= .4 * ( 1. - abs( e.x ) / .9 ) * b; }
	float m = length( off ), M = L * .97 + .001; if ( m > M ) { off *= M / m; m = M; } w.xz += off; w.y -= L - sqrt( max( L * L - m * m, 0. ) );
	float lose = COLOR.g * ( .012 + .02 * length( o ) + .03 * min( v, 1.5 ) ); w += N * sin( wtime * ( 2.1 + v * 3. ) + ph * 3. - up * 5. ) * lose;
	// no further than the surface: what is longer drifts along it
	float top = surf_ + lift - .03 - .10 * fract( ph * 3.7 ) * float( kind != 7 ); if ( w.y > top && dep > .3 ) { float more = w.y - top; vec2 f = normalize( vec2( cos( ph ), sin( ph ) ) * .5 + ( v > .03 ? fl / v * 2. : wind.xy * .8 ) + 1e-4 ); w.xz += f * more * .85; w.y = top + .008 * sin( ph * 9. ); N = normalize( mix( N, vec3( 0., 1., 0. ), min( more * 4., .8 ) ) ); }
	wp = w; VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; NORMAL = normalize( ( inverse( MODEL_MATRIX ) * vec4( N, 0. ) ).xyz ); }
}
void fragment() {
	vec4 t = texture( tc, UV ); float far = length( VERTEX ), mip = max( length( dFdx( UV ) ), length( dFdy( UV ) ) ) * 4096.; if ( t.a < mix( .5, .28, clamp( log2( max( mip, 1. ) ) * .25, 0., 1. ) ) ) discard; vec4 n = texture( tn, UV ); float dn = surf_ - wp.y;
	vec3 c = t.rgb; float h = hash1( id.xz * 91.7 ), old = fract( id.x * 5.31 ); if ( kind == 8 ) c = mix( c, c.grr * vec3( .55, 1.15, .28 ), .55 ); if ( kind == 6 ) c *= mix( vec3( 1. ), vec3( 1.35, .9, .7 ), step( .7, old ) * .7 ); if ( kind < 3 || kind == 8 ) c = mix( c, c * vec3( 1.25, .95, .62 ), smoothstep( .6, 1., old ) * .8 ); { float gl = dot( c, vec3( .3, .6, .1 ) ); c = mix( vec3( gl ), c, kind == 5 ? .72 : kind == 4 ? .80 : .84 ); if ( kind >= 1 && kind <= 3 ) c *= vec3( .74, .84, .82 ); if ( kind == 5 ) c *= .62; }  // olive, not orange
	c *= .70 + .44 * h; c *= mix( .50, 1., smoothstep( 0., .45, vc.r ) );
	vec3 dx = dFdx( VERTEX ), dy = dFdy( VERTEX ); vec2 ux = dFdx( UV ), uy = dFdy( UV ); vec3 N0 = normalize( NORMAL ), p1 = cross( dy, N0 ), p2 = cross( N0, dx ), T = p1 * ux.x + p2 * uy.x, B = p1 * ux.y + p2 * uy.y; float k = inversesqrt( max( max( dot( T, T ), dot( B, B ) ), 1e-20 ) ); vec2 s = ( n.xy * 2. - 1. ) * ( FRONT_FACING ? 1. : -1. ) * smoothstep( 14., 3., far ); NORMAL = normalize( N0 + T * k * s.x * 1.1 + B * k * -s.y * 1.1 );
	skyl = sunlit( wp ); if ( dn > .03 ) c *= 1. + skyl * caustic( wp, dn, kind < 6 ? vec3( 1. ) : vec3( 0., swell.x, max( swell.y, .5 ) ) ) * sun_color.a * smoothstep( 0., .35, sun_dir.y );
	ALBEDO = c; ROUGHNESS = dn > 0. ? .42 : .22; SPECULAR = dn > 0. ? .22 : .5; spec_ = SPECULAR; AO = mix( .45, 1., smoothstep( 0., .5, vc.r ) ); BACKLIGHT = c * n.a * vec3( .95, .95, .62 ); TOWN_AIR
}
