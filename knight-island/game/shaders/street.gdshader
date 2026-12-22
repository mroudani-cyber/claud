shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
#include "relief.gdshaderinc"
// The streets twenty years on: asphalt split by frost and roots, pavements that lift, soil and moss creeping in from the kerb, rubble, puddles.
uniform sampler2DArray colors : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2DArray normals : filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D town_kind : filter_linear, repeat_disable; uniform float full = 1.;
uniform int march = 14;
varying highp vec3 wp; varying highp vec3 at_; varying float open_;
vec4 hC( float L, highp vec2 uv, float s, vec2 gx, vec2 gy, out vec4 n ) { n = textureGrad( normals, vec3( uv / s, L ), gx / s, gy / s ); return textureGrad( colors, vec3( uv / s, L ), gx / s, gy / s ); }
void vertex() { highp vec4 w = MODEL_MATRIX * vec4( VERTEX, 1. ); at_ = town_at( w.xz ); w.y = at_.x + .15 * smoothstep( -.10, .10, at_.y ); if ( at_.x < -20. ) w.y = -60.; wp = w.xyz; VERTEX = ( inverse( MODEL_MATRIX ) * w ).xyz; NORMAL = vec3( 0., 1., 0. ); open_ = canyon( wp + vec3( 0., 1., 0. ) ); }
// cracks: where two plates meet. x how near the crack, y which plate
vec2 plates( vec2 p ) { vec2 g = floor( p ), f = p - g; float a = 9., b = 9., id = 0.; for ( int j = -1; j <= 1; j++ ) for ( int i = -1; i <= 1; i++ ) { vec2 c = vec2( float( i ), float( j ) ), h = hash2( g + c ), r = c + h * .9 - f; float d = dot( r, r ); if ( d < a ) { b = a; a = d; id = h.x; } else b = min( b, d ); } return vec2( sqrt( b ) - sqrt( a ), id ); }
void fragment() {
	highp vec2 p = wp.xz; float dist = length( VERTEX ), near_ = full * ( 1. - smoothstep( 25., 60., dist ) ); vec3 T = town_at( p ); if ( T.x < -20. || ( wp.y < -.02 && ( CAMERA_VISIBLE_LAYERS & 1024u ) == 0u ) ) discard;
	vec3 G; { float e = max( .8, dist * .02 ); float a = town_at( p + vec2( e, 0. ) ).x, b = town_at( p + vec2( 0., e ) ).x; G = normalize( vec3( T.x - a, e, T.x - b ) ); }
	vec4 k = texture( town_kind, ( p - TOWN.xy ) / TOWN.zw ), n1 = texture( noise_map, p * .023 ), n2 = texture( noise_map, p * .11 ), n3 = texture( noise_map, p * .47 ); vec2 dir = normalize( k.ba * 2. - 1. + 1e-4 ); float th = atan( dir.y, dir.x ) * .5; vec2 ax = vec2( cos( th ), sin( th ) ); highp vec2 q = vec2( dot( p, ax ), dot( p, vec2( -ax.y, ax.x ) ) );
	vec2 gx = dFdx( p ), gy = dFdy( p ), qx = vec2( dot( gx, ax ), dot( gx, vec2( -ax.y, ax.x ) ) ), qy = vec2( dot( gy, ax ), dot( gy, vec2( -ax.y, ax.x ) ) ); float fw = max( length( gx ), length( gy ) );
	lit_ = 1.; skyl = sunlit( wp ); spec_ = .4; vec3 V = normalize( CAMERA_POSITION_WORLD - wp ), c, N = G; vec4 r, nn, a; float raised = smoothstep( -.02, .02, T.y ), pave = raised * smoothstep( .3, .55, k.r + ( n3.b - .5 ) * .25 ), rough, ao = 1., pit = 0.; vec2 nx = vec2( 0. );
	// relief first: slabs, stones and broken asphalt stand up out of the ground
	vec2 e = sink( G, V ).xz, s = rise( G, sun_dir ).xz; float setts = step( .5, 1. - raised ) * smoothstep( .60, .64, n1.b + ( n3.b - .5 ) * .08 ); float go = reach_( dist, .05 ) * full, li = 1.; highp vec2 o = vec2( 0. );
	float L = raised > .5 ? 20. : setts > .5 ? 21. : 18., S = L == 20. ? 1.8 : L == 21. ? 1.9 : 3.; highp vec2 uv = L == 20. ? q : p; vec2 dx = L == 20. ? qx : gx, dy = L == 20. ? qy : gy;
	if ( go > .001 ) { vec2 ee = L == 20. ? vec2( dot( e, ax ), dot( e, vec2( -ax.y, ax.x ) ) ) : e, ss = L == 20. ? vec2( dot( s, ax ), dot( s, vec2( -ax.y, ax.x ) ) ) : s; float D = ( L == 18. ? .02 : .035 ) * go; pit = carve_many( colors, L, uv / S, dx / S, dy / S, ee * D / S, ss * D / S, go, li ); lit_ = li; uv += ee * D * pit; o = e * D * pit; ao = 1. - .45 * pit * go; }
	a = hC( L, uv, S, dx, dy, nn ); c = a.rgb; r = vec4( a.a, nn.z, nn.w, 0. ); nx = nn.xy * 2. - 1.;
	if ( raised < .5 ) {  // the roadway: worn and patched, pale where wheels ran, plates of frost-broken asphalt
		vec4 n_, w = hC( 19., p + o, 2., gx, gy, n_ ); float m = smoothstep( .40, .60, n2.b * .5 + n1.a * .5 ); if ( setts < .5 ) { c = mix( c * vec3( .80, .80, .78 ), mix( w.rgb, vec3( dot( w.rgb, vec3( .3, .5, .2 ) ) ), .80 ) * .92, m ); r.xyz = mix( r.xyz, vec3( w.a, n_.zw ), m ); nx = mix( nx, n_.xy * 2. - 1., m ); }
		c *= mix( .72, 1.15, n1.b ); float worn = smoothstep( .2, .9, n3.a ); c *= .85 + .25 * worn; }
	else { float id = hash1( floor( q / 1.8 * 2. ) ); c *= vec3( .92, .98, 1.06 ) * ( .80 + .30 * id ) * mix( .7, 1.1, n2.b ); }
	float grow = 0.;
	if ( near_ > .001 && setts < .5 ) {  // the cracks themselves; things grow out of them
		float bent = ( n3.b - .5 ) * .5; vec2 pl = plates( p * ( raised > .5 ? .55 : .42 ) + bent ), fine_ = plates( p * 1.9 + bent * 1.7 ); float where_ = smoothstep( .38, .66, n2.a * .6 + n1.b * .4 + .12 * T.z ), w = ( .012 + .05 * n3.a * n3.a ), ck = max( smoothstep( w, w * .25, pl.x * 1.6 ), smoothstep( .05, .015, fine_.x ) * smoothstep( .55, .75, where_ ) ) * where_ * near_;
		c = mix( c, vec3( .035, .036, .020 ), ck * .85 ); ao *= 1. - ck * .5; lit_ *= 1. - ck * .5; c *= mix( 1., .82 + .36 * pl.y, where_ * .8 ); nx += ( hash2( vec2( pl.y, 3. ) ) - .5 ) * .30 * where_; grow = smoothstep( .16, .02, pl.x ) * where_; }
	// soil, moss and leaves: thick at the kerb and in the cracks
	float soil = clamp( k.g + grow * .55 + ( n3.b - .5 ) * .5 + exp( -pow( ( T.y + .25 ) / .45, 2. ) ) * .45 * smoothstep( .3, .7, n2.b + .2 ) - .18, 0., 1. ), hgt = r.x * .5 + n3.a * .3; float sm = smoothstep( .28 + hgt * .5, .46 + hgt * .5, soil );
	if ( sm > .002 ) { vec4 nl, l = hC( 23., p, 1.8, gx, gy, nl ); vec4 gm = sward( p ); vec3 mo = mix( vec3( .040, .052, .014 ), vec3( .100, .120, .034 ), n3.b * .6 + l.a * .4 ), dirt = mix( vec3( .085, .062, .040 ) * ( .55 + .9 * l.a ), l.rgb * 1.35, smoothstep( .45, .7, n2.a ) ); float mk = smoothstep( .40, .62, n3.b * .5 + n2.b * .5 ); vec3 gd = mix( dirt, mo, mk ); if ( dist > grass_end * .5 ) gd = mix( gd, turf( p, gm, n2.b ) * .8, smoothstep( grass_end * .5, grass_end, dist ) * smoothstep( .1, .5, gm.g ) * .85 );
		c = mix( c, gd, sm ); r.y = mix( r.y, .95, sm ); nx = mix( nx, nl.xy * 2. - 1., sm ); ao = mix( ao, .6 + .4 * l.a, sm ); lit_ = mix( lit_, 1., sm * .8 ); }
	{ float rb = smoothstep( .25, .60, T.z + ( n2.b - .5 ) * .5 + ( n3.a - .5 ) * .25 ); if ( rb > .002 ) { vec4 na, nb, aa = hC( 15., p, 2., gx, gy, na ), bb = hC( 16., p, 2., gx, gy, nb ); float m = smoothstep( .4, .6, n2.a ); vec3 rc = mix( aa.rgb * .62, bb.rgb * .8, m ) * mix( .55, 1.05, n1.b ); float gr = smoothstep( .52, .70, n3.b * .4 + n2.b * .6 ) * .8; rc = mix( rc, vec3( .065, .080, .025 ) * ( .6 + n3.b ), gr ); c = mix( c, rc, rb ); r.y = mix( r.y, .93, rb ); nx = mix( nx, ( mix( na.xy, nb.xy, m ) * 2. - 1. ) * 1.4, rb ); ao = mix( ao, mix( na.w, nb.w, m ), rb ); } }
	c = mix( c, c * vec3( .42, .40, .36 ), smoothstep( .10, -.05, wp.y ) ); c *= mix( 1., .72, smoothstep( .55, .8, n1.a ) );
	N = normalize( G + vec3( nx.x, 0., nx.y ) * mix( 1., .25, smoothstep( 15., 80., dist ) ) ); rough = r.y; ao *= r.z * .7 + .3;
	float low = smoothstep( .50, .62, 1. - n1.b * .6 - n2.b * .4 + .10 * smoothstep( .8, -.1, abs( T.y + .5 ) ) + .30 * wet ) * smoothstep( .97, .995, G.y ) * ( 1. - T.z ) * ( 1. - raised * .75 ) * ( .25 + .75 * smoothstep( 0., .35, wet ) ), pool_ = low * smoothstep( .62, .30, r.x + sm * .3 ); c = mix( c, c * .38, max( pool_, wet * .45 ) ); rough = mix( mix( rough, .45, wet * .7 ), .035, pool_ ); N = normalize( mix( N, vec3( 0., 1., 0. ), pool_ * .97 ) ); spec_ = mix( spec_, .55, pool_ ); lit_ = mix( lit_, 1., pool_ );
	if ( rain > .01 && pool_ > .3 && dist < 25. ) for ( int j = 0; j < 2; j++ ) { vec2 w = p * ( 4.7 + float( j ) * 1.9 ), id = floor( w ); float tt = TIME * 1.2 + hash1( id ) * 9., f = fract( tt ); vec2 d = fract( w ) - .5 - ( hash2( id + floor( tt ) ) - .5 ) * .5; float l = length( d ); N.xz -= normalize( d + 1e-4 ) * sin( ( l - f * .45 ) * 50. ) * exp( -abs( l - f * .45 ) * 26. ) * ( 1. - f ) * .5 * rain; }
	ALBEDO = clamp( c, 0., .9 ); ROUGHNESS = clamp( rough, .03, 1. ); SPECULAR = spec_; NORMAL = normalize( ( VIEW_MATRIX * vec4( sane( normalize( N ), G ), 0. ) ).xyz ); AO = clamp( ao, 0., 1. ) * mix( open_, 1., .10 ); AO_LIGHT_AFFECT = .12; EMISSION = ALBEDO * ao * bounce( open_ ); if ( pool_ > .02 && march > 0 && dist < 90. ) { vec4 x = opposite( wp + vec3( 0., .3, 0. ), reflect( -V, N ), march ); RADIANCE = vec4( x.rgb, x.a * pool_ ); }
}
