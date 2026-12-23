shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
#include "relief.gdshaderinc"
#include "city_layers.gdshaderinc"
// The streets twenty years on: asphalt split by frost and roots, pavements that lift, soil and moss creeping in from the kerb, rubble, puddles.
uniform sampler2DArray colors : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2DArray normals : filter_linear_mipmap_anisotropic, repeat_enable; uniform float full = 1.;
uniform int march = 14;
varying highp vec3 wp; varying float open_;
void vertex() { highp vec4 w = MODEL_MATRIX * vec4( VERTEX, 1. ); vec3 at_ = town_at( w.xz ); w.y = at_.x + .15 * smoothstep( -.10, .10, at_.y ); if ( at_.x < -20. ) w.y = -60.; wp = w.xyz; VERTEX = ( inverse( MODEL_MATRIX ) * w ).xyz; NORMAL = vec3( 0., 1., 0. ); open_ = canyon( wp + vec3( 0., 1., 0. ) ); }
// a scan laid down twice at chance places and blended where the higher one wins, so that its repeat is never seen. c: colour, height; n: slopes, roughness, shade
void lay( float L, highp vec2 uv, vec2 gx, vec2 gy, float pick, out vec4 c, out vec4 n ) {
	float s = SZ[ int( L ) ], i = floor( pick ), f = pick - i; vec2 o1 = hash2( vec2( i, L ) ), o2 = hash2( vec2( i + 1., L ) ); uv /= s; gx /= s; gy /= s; vec4 a = textureGrad( colors, vec3( uv + o1, L ), gx, gy ), b = textureGrad( colors, vec3( uv + o2, L ), gx, gy ); f = smoothstep( .38, .62, f + ( b.a - a.a ) * .16 ); c = mix( a, b, f ); n = mix( textureGrad( normals, vec3( uv + o1, L ), gx, gy ), textureGrad( normals, vec3( uv + o2, L ), gx, gy ), f );
}
void over( inout vec3 c, inout vec4 r, inout vec2 nx, vec4 a, vec4 n, float m ) { c = mix( c, a.rgb, m ); r = mix( r, vec4( a.a, n.zw, 0. ), m ); nx = mix( nx, n.xy * 2. - 1., m ); }
void fragment() {
	highp vec2 p = wp.xz; float dist = length( VERTEX ), near_ = full * ( 1. - smoothstep( 25., 60., dist ) ); vec3 T = town_at( p ); if ( T.x < -20. || ( wp.y < -.02 && ( CAMERA_VISIBLE_LAYERS & 1024u ) == 0u ) ) discard;
	vec3 G; { float e = max( .8, dist * .02 ); float a = town_at( p + vec2( e, 0. ) ).x, b = town_at( p + vec2( 0., e ) ).x; G = normalize( vec3( T.x - a, e, T.x - b ) ); }
	vec2 tu = ( p - TOWN.xy ) / TOWN.zw; vec4 k = texture( town_kind, tu ), vg = texture( town_veg, tu ), n1 = texture( noise_map, p * .023 ), n2 = texture( noise_map, p * .11 ), n3 = texture( noise_map, p * .47 ); vec2 gx = dFdx( p ), gy = dFdy( p );
	lit_ = 1.; skyl = sunlit( wp ); spec_ = .42; vec3 V = normalize( CAMERA_POSITION_WORLD - wp ), c, N = G; vec4 r, a, nn; vec2 nx; float raised = step( .0, T.y ), ao = 1., rough, li = 1.;
	// the whole road first: plates that sank, holes, open cracks have true depth
	vec2 e = sink( G, V ).xz, s = rise( G, sun_dir ).xz; float go = reach_( dist, .08 ) * full; highp vec2 o = vec2( 0. );
	if ( go > .001 ) { float D = .085 * go * ( 1. - .85 * smoothstep( -.14, .0, loam( texture( town_crack, p / CRACK ), vg.g, T.y ) ) ), z = carve_one( town_crack, p / CRACK, gx / CRACK, gy / CRACK, e * D / CRACK, s * D / CRACK, go, li ); lit_ *= li; o = e * D * z; }
	p += o; vec4 b = textureGrad( town_crack, p / CRACK, gx / CRACK, gy / CRACK ); float crack = smoothstep( .74, .93, b.r ), crumb = smoothstep( .30, .70, b.r ) * ( 1. - crack ), px = max( length( gx ), length( gy ) );
	// what lies here: roadway, old setts, or flagstones of poured concrete, five feet square
	float th = floor( atan( k.a * 2. - 1., k.b * 2. - 1. ) * .5 * 10.18592 + .5 ) / 10.18592; vec2 ax = vec2( cos( th ), sin( th ) ), ay = vec2( -ax.y, ax.x ); highp vec2 q = vec2( dot( p, ax ), dot( p, ay ) ); float setts = ( 1. - raised ) * smoothstep( .60, .64, n1.b + ( n3.b - .5 ) * .08 );
	float L = raised > .5 ? 17. : setts > .5 ? 21. : 18., pick = n1.a * 9. + n2.b * 1.5; vec2 fi = floor( q / 1.52 ), ff = q - ( fi + .5 ) * 1.52, fh = hash2( fi ); float joint = .76 - max( abs( ff.x ), abs( ff.y ) );
	if ( go > .001 ) { float D = ( L == 21. ? .040 : .014 ) * go, S = SZ[ int( L ) ], z; float i = floor( pick + .5 ); vec2 of = hash2( vec2( i, L ) ); z = carve_many( colors, L, p / S + of, gx / S, gy / S, e * D / S, s * D / S, go * .8, li ); lit_ *= li; p += e * D * z; ao = 1. - .35 * z * go; }
	lay( L, p, gx, gy, pick, a, nn ); c = a.rgb; r = vec4( a.a, nn.zw, 0. ); nx = nn.xy * 2. - 1.;
	if ( raised < .5 ) {
		if ( setts < .5 ) { vec4 w, nw; lay( 19., p, gx, gy, pick + 3.3, w, nw ); float m = smoothstep( .40, .60, n2.b * .45 + n1.b * .45 + .1 + ( w.a - a.a ) * .25 ) * smoothstep( .27, .33, b.g ); over( c, r, nx, w, nw, m ); }  // pale where wheels wore it down to the stones
		c *= mix( .52, 1.10, smoothstep( .05, .62, b.g ) ) * mix( .78, 1.12, n1.b ); c *= mix( 1., .62, smoothstep( .60, .74, n2.a * .7 + n3.b * .3 ) * .8 );  // newer patches, oil
	} else {
		vec4 w, nw; lay( 9., p, gx, gy, pick + 5.1, w, nw ); over( c, r, nx, w, nw, smoothstep( .35, .65, fh.x * .5 + n2.b * .5 ) * .7 ); c *= .72 + .42 * fh.y; nx += ( fh - .5 ) * .16 * near_; float gap = smoothstep( .012 + px, .004, joint + ( n3.b - .5 ) * .012 ) * ( 1. - smoothstep( .02, .08, px ) ); c = mix( c, vec3( .050, .046, .034 ) * ( .5 + n3.b ), .85 * gap ); lit_ *= 1. - .7 * gap; ao *= 1. - .5 * gap;
		c *= mix( 1., .60, smoothstep( .10, .0, joint ) * smoothstep( .45, .65, n3.b ) ); if ( near_ > .01 ) { vec2 gc = floor( p * 3.1 ), gh = hash2( gc ), gd = ( fract( p * 3.1 ) - .2 - gh * .6 ) / 3.1; c *= 1. - .55 * near_ * step( gh.x * gh.y, .10 ) * smoothstep( .022, .014, length( gd ) ); }  // gum trodden black
		float kb = smoothstep( .17, .16, T.y ); if ( kb > .0 ) { vec4 g, ng; lay( 7., q, vec2( dot( gx, ax ), dot( gx, ay ) ), vec2( dot( gy, ax ), dot( gy, ay ) ), 2., g, ng ); g.rgb *= 1.35 * ( .8 + .4 * n3.b ); over( c, r, nx, g, ng, kb ); } }  // the kerb is one long stone
	// cracks: dark and deep, their edges crumbled to gravel; tar was poured in some
	c = mix( c, c * ( 1.15 + .5 * n3.a ), crumb * .5 ); c = mix( c, vec3( .022, .020, .015 ), crack * .92 ); lit_ *= 1. - crack * .7; ao *= 1. - .65 * crack;
	// moss first, then soil with leaves and roots in it, deepest in the hollows
	float d = loam( b, vg.g, T.y ) + ( r.x - .5 ) * -.10 + ( n3.b - .5 ) * .07; if ( raised > .5 ) d += .16 * smoothstep( .05, .0, joint ) * smoothstep( .3, .6, n2.b );
	float ms = smoothstep( -.34, -.12, d + ( n2.b - .5 ) * .35 ); if ( ms > .002 ) { vec4 m, nm; lay( 20., p, gx, gy, pick + 1.7, m, nm ); m.rgb *= mix( .8, 1.5, n3.b ); float f = ms * smoothstep( .75, .35, r.x + .25 - ms * .5 ); c = mix( c, m.rgb, f * .86 ); r.y = mix( r.y, .96, f ); nx = mix( nx, nx * .5 + nm.xy * 2. - 1., f ); }
	float so = smoothstep( -.09, .0, d ); if ( so > .002 ) {
		vec4 m, nm, t, nt, l, nl; lay( 22., p, gx, gy, pick + 2.9, m, nm ); lay( 25., p, gx, gy, pick + 4.2, t, nt ); lay( 23., p, gx, gy, pick + 6.4, l, nl ); l.rgb *= vec3( .74, .82, .84 ); float tf = smoothstep( .04, .22, d + ( t.a - m.a ) * .10 ) * smoothstep( .02, .1, vg.g ), lf = smoothstep( .54, .64, n2.a * .55 + n1.a * .45 + ( l.a - .5 ) * .16 + .12 * smoothstep( .6, .0, abs( T.y + .3 ) ) ) * .9;
		m.rgb = mix( m.rgb * 1.3, t.rgb * vec3( .74, .98, .66 ), tf ); nm = mix( nm, nt, tf ); m.a = mix( m.a, t.a, tf ); m.rgb = mix( m.rgb, l.rgb, lf ); nm = mix( nm, nl, lf ); if ( dist > grass_end * .45 ) m.rgb = mix( m.rgb, turf( p, vg, n2.b ) * ( .55 + .5 * n3.b ), smoothstep( grass_end * .45, grass_end, dist ) * smoothstep( .0, .1, d ) * .9 );
		over( c, r, nx, m, nm, so ); ao = mix( ao, 1., so * .8 ); lit_ = mix( lit_, 1., so * .7 ); }
	{ float rb = smoothstep( .25, .60, T.z + ( n2.b - .5 ) * .5 + ( n3.a - .5 ) * .25 ); if ( rb > .002 ) { vec4 aa, na, bb, nb; lay( 15., p, gx, gy, pick + 7.7, aa, na ); lay( 16., p, gx, gy, pick + 8.3, bb, nb ); float m = smoothstep( .4, .6, n2.a + ( bb.a - aa.a ) * .3 ); aa = mix( aa, bb, m ); aa.rgb *= mix( .55, 1.1, n1.b ); vec4 mo, nmo; lay( 20., p, gx, gy, pick, mo, nmo ); aa.rgb = mix( aa.rgb, mo.rgb * 1.2, smoothstep( .52, .70, n3.b * .4 + n2.b * .6 ) * .75 ); na = mix( na, nb, m ); over( c, r, nx, aa, na, rb ); ao = mix( ao, 1., rb ); } }
	c = mix( c, c * vec3( .42, .40, .36 ), smoothstep( .10, -.05, wp.y ) );
	N = normalize( G + vec3( nx.x, 0., nx.y ) * mix( 1.15, .25, smoothstep( 15., 80., dist ) ) ); rough = r.y; ao *= r.z * .75 + .25;
	float low = smoothstep( .50, .62, 1. - n1.b * .6 - n2.b * .4 + .10 * smoothstep( .8, -.1, abs( T.y + .5 ) ) + .30 * wet ) * smoothstep( .97, .995, G.y ) * ( 1. - T.z ) * ( 1. - raised * .75 ) * ( .25 + .75 * smoothstep( 0., .35, wet ) ), pool_ = low * smoothstep( .72, .58, b.a + r.x * .12 - low * .10 + so * .25 ); c = mix( c, c * .38, max( pool_, wet * .45 ) ); rough = mix( mix( rough, .45, wet * .7 ), .035, pool_ ); N = normalize( mix( N, vec3( 0., 1., 0. ), pool_ * .97 ) ); spec_ = mix( spec_, .55, pool_ ); lit_ = mix( lit_, 1., pool_ );
	if ( rain > .01 && pool_ > .3 && dist < 25. ) for ( int j = 0; j < 2; j++ ) { vec2 w = wp.xz * ( 4.7 + float( j ) * 1.9 ), id = floor( w ); float tt = TIME * 1.2 + hash1( id ) * 9., f = fract( tt ); vec2 d_ = fract( w ) - .5 - ( hash2( id + floor( tt ) ) - .5 ) * .5; float l = length( d_ ); N.xz -= normalize( d_ + 1e-4 ) * sin( ( l - f * .45 ) * 50. ) * exp( -abs( l - f * .45 ) * 26. ) * ( 1. - f ) * .5 * rain; }
	ALBEDO = clamp( c, 0., .9 ); ROUGHNESS = clamp( rough, .03, 1. ); SPECULAR = spec_; NORMAL = normalize( ( VIEW_MATRIX * vec4( sane( normalize( N ), G ), 0. ) ).xyz ); AO = clamp( ao, 0., 1. ) * mix( open_, 1., .10 ) * bodies( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz, vec3( 0., 1., 0. ) ); AO_LIGHT_AFFECT = .12; EMISSION = ALBEDO * ao * bounce( open_ ); if ( pool_ > .02 && march > 0 && dist < 90. ) { vec4 x = opposite( wp + vec3( 0., .3, 0. ), reflect( -V, N ), march ); RADIANCE = vec4( x.rgb, x.a * pool_ ); }
}
