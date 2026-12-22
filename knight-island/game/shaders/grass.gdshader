shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, skip_vertex_transform;
#include "land.gdshaderinc"
// Everything that stands thick on the ground. UV = across, along; UV2 = root in the tile. kind 0 blades, 1 stalks with ears, 2 low leaves, 3 flowers (COLOR: is head, how far out, is heart)
uniform int kind = 0; uniform float tile = 4.; uniform vec2 range = vec2( 0., 20. ); uniform float wide = .010; uniform float edge = 2.; uniform vec4 stay = vec4( 0., 1., 1., 1. );  // from full at x metres to share z at y metres, the rest grown wider to match
varying vec3 tone; varying float along; varying vec3 up_; varying float across; varying float heart; varying float afar; varying float shade;
vec3 flower_of( float s, out float size, out float cup, out vec3 mid ) {  // daisy, buttercup, poppy, cornflower, clover, violet
	mid = vec3( .62, .40, .03 ); cup = .12; if ( s < .30 ) { size = .021; return vec3( .74, .73, .69 ); } if ( s < .50 ) { size = .014; cup = .75; return vec3( .74, .52, .02 ); } if ( s < .64 ) { size = .036; cup = .55; mid = vec3( .02, .015, .02 ); return vec3( .52, .016, .010 ); }
	if ( s < .78 ) { size = .022; cup = .35; mid = vec3( .10, .05, .30 ); return vec3( .09, .14, .62 ); } if ( s < .90 ) { size = .014; cup = 1.3; mid = vec3( .55, .30, .42 ); return vec3( .52, .17, .34 ); } size = .015; cup = .3; mid = vec3( .6, .5, .1 ); return vec3( .28, .10, .52 );
}
void vertex() {
	highp vec2 tl = MODEL_MATRIX[ 3 ].xz; vec2 in_ = UV2, out_ = kind == 3 ? vec2( 0. ) : COLOR.gb * 2. - 1.; float th = hash1( tl * .731 + 3.3 );  // the same patch laid down turned and mirrored, eight ways
	if ( fract( th * 2. ) > .5 ) { in_ = in_.yx; out_ = out_.yx; } if ( fract( th * 4. ) > .5 ) { in_.x = tile - in_.x; out_.x = -out_.x; } if ( th > .5 ) { in_.y = tile - in_.y; out_.y = -out_.y; }
	highp vec2 root = tl + in_; vec4 rnd = vec4( hash2( root ), hash2( root.yx + 3.7 ) ); float d = distance( root, CAMERA_POSITION_WORLD.xz ), de = d + ( rnd.w - .5 ) * edge; along = UV.y; across = UV.x; heart = 0.; afar = 0.; vec4 gm = textureLod( grass_map, land_uv( root ), 0. );
	float thin_ = mix( 1., stay.z, smoothstep( stay.x, stay.y, d ) ), n = textureLod( noise_map, root * .021, 0. ).b, patchy = textureLod( noise_map, root * .19, 0. ).b, D = gm.g; bool gone = de < range.x || de > range.y;
	if ( kind == 0 ) gone = gone || rnd.x > D * thin_ * ( gm.a > .3 ? mix( .45, 1., smoothstep( .35, .6, patchy ) ) : 1. );
	else if ( kind == 1 ) { float tall = smoothstep( .42, .62, gm.r ) * ( 1. - smoothstep( .1, .3, gm.a ) ) + step( .35, gm.a ) * step( gm.a, .65 ) * .26 + smoothstep( .8, 1., gm.a ) * .4; gone = gone || rnd.x > D * tall * mix( .25, 1.1, smoothstep( .3, .65, patchy ) ) + .02 * step( .3, D ); }
	else if ( kind == 2 ) gone = gone || rnd.x > D * ( 1. - smoothstep( .1, .4, gm.a ) ) * mix( .45, 1., smoothstep( .28, .62, patchy ) );
	else { float fz = textureLod( noise_map, root * .031 + .61, 0. ).b; gone = gone || rnd.x > D * ( 1. - smoothstep( .05, .3, gm.a ) ) * smoothstep( .46, .66, fz ) * mix( .3, 1., smoothstep( .4, .6, patchy ) ) * ( 1. - smoothstep( .7, .95, gm.b ) * .7 ); }
	if ( gone ) { VERTEX = vec3( 0., 0., 9. ); NORMAL = vec3( 0., 0., 1. ); tone = vec3( 0. ); up_ = NORMAL; shade = 1.; } else {
		vec2 sh = textureLod( shape_map, land_uv( root ), 0. ).rg * 2. - 1.; vec3 gn = vec3( sh.x, 0., sh.y ); gn.y = sqrt( max( .02, 1. - dot( sh, sh ) ) ); float y = height_at( root ), t = UV.y;
		// tufts: blades that grow together lean out from one middle, and share their size
		float low = 0., cl = kind == 3 ? rnd.x : COLOR.r;
		float a = rnd.y * 6.2832; vec2 dir = normalize( vec2( cos( a ), sin( a ) ) * .8 + out_ * 1.5 + 1e-4 ), side = vec2( -dir.y, dir.x ); float H = gm.r * 1.3 * mix( .62, 1.28, rnd.z ) * mix( .72, 1.25, cl ) * mix( .8, 1.15, patchy ), W = wide / thin_ * mix( .7, 1.35, rnd.x / max( D, .1 ) ), lean = mix( .35, 2.1, pow( fract( rnd.w * 7.13 ), 1.4 ) ) * mix( .75, 1.2, cl ), tilt = mix( .04, .80, fract( rnd.w * 23.7 ) ), lim = 2.9;
		if ( kind == 0 ) { H *= mix( 1., .82, step( .82, rnd.z ) ); W *= mix( .75, 1.25, smoothstep( .15, .8, gm.r ) ) * ( gm.a > .3 && gm.a < .7 ? 1.7 : 1. ); if ( gm.a > .3 && gm.a < .7 ) { lean *= .42; tilt *= .45; } }
		else if ( kind == 1 ) { H = max( gm.r * 1.3 * mix( 1.05, 1.42, rnd.z ), .30 ); lean *= .34; tilt *= .5; W *= gm.a > .35 && gm.a < .65 ? 1.9 : 1.; }
		else if ( kind == 2 ) { H = mix( .05, .13, rnd.z ) * mix( .8, 1.5, gm.r ); lean = mix( .7, 1.5, rnd.y ); tilt = mix( .3, 1.1, rnd.w ); W *= mix( .7, 1.3, rnd.z ); }
		else { H = clamp( gm.r * 1.3 * mix( .8, 1.2, rnd.z ), .10, .75 ); lean *= .30; tilt *= .45; }
		vec4 mem = vec4( .5, 0., 0., 1. ); vec2 e = abs( root - hero.xz ), tb = vec2( 0. ); if ( max( e.x, e.y ) < GROUND * .5 - .3 ) mem = textureLod( ground_map, root / GROUND, 0. ); vec3 tq = touched( root ); tb = tq.xy; mem.g = max( mem.g, min( tq.z * .75, 1. ) );
		float cut = mem.a; H *= mix( .09 / max( H, .09 ), 1., cut );  // shorn stalks
		// wind runs over the field in waves; a leg, a paw, a blast pushes; both add up in one bend
		float gu = gust( root ), v = wind.z, loose = kind == 2 ? .25 : clamp( H * 2.2, .3, 1.3 ), beat = sin( TIME * ( 2.4 + rnd.x * 2.2 ) / ( .55 + H * .6 ) + root.x * 1.7 + root.y * 1.3 ); vec2 bend = dir * lean + wind.xy * min( v * v * .0085 + v * .010, 1.6 ) * loose * mix( .5, 1.5, rnd.z ) * ( .10 + gu * gu * 2.6 ) * ( 1. + .32 * beat ) + vec2( -wind.y, wind.x ) * sin( TIME * 1.9 + root.x + rnd.z * 6. ) * .010 * v * loose;
		float press = mem.g; low = smoothstep( .15, 1., tq.z / 1.5 ) * mix( .80, 1., rnd.x );  // trodden: it lies from the root, the way the foot went
		dir = normalize( mix( dir, tb / max( length( tb ), .01 ) + dir * .35, low ) + 1e-4 ); tilt = mix( tilt, 1.40, low ); bend = mix( bend, dir * .5, press * .6 ); tb *= 1. - low * .85; bend *= 1. - low * .75; bend += tb * ( kind == 2 ? .6 : 1.15 ); H *= 1. - press * .15; bend *= 1. + rain * .5 + wet * .25;
		float B = length( bend ); vec2 bd = bend / max( B, 1e-3 ); B = min( B, lim ); float ang = B * t * .82; highp vec3 p = vec3( root.x, y - .015, root.y ); float k = B * .82; p.y += H * ( B < .05 ? t : sin( ang ) / k ); p.y = mix( y - .015, p.y, cos( tilt ) ); p.xz += bd * H * ( B < .05 ? 0. : ( 1. - cos( ang ) ) / k ) + dir * H * t * sin( tilt ); p.y = max( p.y, y + .012 * t );
		vec3 view = p - CAMERA_POSITION_WORLD; vec2 s2 = normalize( vec2( -view.z, view.x ) + 1e-5 ); side = normalize( mix( side, s2 * ( dot( side, s2 ) < 0. ? -1. : 1. ), kind == 2 ? .0 : mix( .35, .9, smoothstep( 4., 20., d ) ) ) + 1e-5 ); vec3 T = normalize( vec3( bd.x * sin( ang ) + dir.x * sin( tilt ), cos( ang ) * cos( tilt ), bd.y * sin( ang ) + dir.y * sin( tilt ) ) );
		if ( kind == 0 ) W *= ( 1. - t * t * .9 ) * mix( 1., .55, 1. - cut ); if ( kind == 1 && t > .6 ) W *= gm.a > .35 && gm.a < .65 ? 1.6 : 1.2; if ( kind == 3 ) W = .0016 * ( 1. + d * .12 );
		vec3 Nh = vec3( 0. ); vec3 fc = vec3( 0. ), fm = vec3( 0. );
		if ( kind == 3 && COLOR.r > .5 ) { float size, cup, sp = clamp( textureLod( noise_map, root * .012 + .27, 0. ).b * 1.6 - .3 + ( rnd.w - .5 ) * .30, 0., .999 ); fc = flower_of( sp, size, cup, fm ); size *= mix( .8, 1.2, rnd.z ) * ( 1. + d * .035 ); vec3 u = normalize( mix( T, vec3( 0., 1., 0. ), .35 ) + vec3( rnd.x - .5, 0., rnd.y - .5 ) * .5 ), r = normalize( cross( u, vec3( .31, .1, .95 ) ) ), f = cross( r, u ); float o = COLOR.g; p += ( r * VERTEX.x + f * VERTEX.z ) * size * ( 1. - .28 * cup * o ) + u * size * cup * o * o; Nh = normalize( u + ( r * VERTEX.x + f * VERTEX.z ) * -.4 * cup ); }
		else p.xz += side * UV.x * W;
		vec3 N = normalize( cross( vec3( side.x, 0., side.y ), T ) ); if ( dot( N, view ) > 0. ) N = -N; N = normalize( mix( N + vec3( side.x, 0., side.y ) * UV.x * .6, gn, mix( .45, .95, smoothstep( 5., 60., d ) ) ) );
		float far_ = smoothstep( 8., 60., d ); afar = smoothstep( 15., 70., d ); vec3 base = turf( root, gm, n ) * 1.22; base *= mix( mix( .74, 1.34, rnd.x / max( D, .1 ) ) * mix( .82, 1.18, cl ), 1.04, far_ * .8 ); float dead = step( mix( .97, .72, gm.b ), rnd.w ); base = mix( base, vec3( .30, .245, .125 ) * mix( .7, 1.1, rnd.z ), dead * mix( .75, .25, far_ ) );
		shade = mix( mix( .26, 1.32, smoothstep( 0., .85, t ) ), 1.02, far_ * .85 ) * ( 1. + ( gu - .42 ) * min( v * .045, .45 ) * t ) * mix( 1., .82, press ); shade = mix( shade, .40 + .14 * t, low * .92 );  // leaning tops catch the sky: the wind can be seen crossing the field
		if ( kind == 1 && t > .6 ) { base = mix( vec3( .33, .27, .15 ), vec3( .27, .17, .16 ), step( .55, cl ) ) * mix( .75, 1.2, rnd.z ); if ( gm.a > .35 && gm.a < .65 ) base = vec3( .115, .068, .036 ); shade = mix( 1., 1.05, far_ ); } if ( kind == 1 && t <= .6 ) base = mix( base, vec3( .20, .19, .08 ), .4 );
		if ( kind == 2 ) base = turf( root, vec4( gm.r, gm.g, gm.b * .4, 0. ), n ) * 1.25 * mix( vec3( .85, 1.02, .9 ), vec3( 1.2, 1.15, .8 ), rnd.w ) * mix( .8, 1.15, cl ); if ( kind == 3 ) { if ( COLOR.r > .5 ) { base = mix( fc * mix( .72, 1.05, COLOR.g ), fm, COLOR.b ); N = Nh; heart = 1.; shade = 1.; } else base = vec3( .06, .10, .025 ); }
		base = mix( base, base * vec3( 1.08, .98, .80 ), low ); tone = base; up_ = ( VIEW_MATRIX * vec4( N, 0. ) ).xyz; NORMAL = up_; VERTEX = ( VIEW_MATRIX * vec4( p, 1. ) ).xyz;
	}
}
void fragment() {
	float rib = kind == 0 ? mix( .80, 1.06, smoothstep( .0, .35, abs( across ) ) ) : kind == 2 ? mix( 1.25, .95, smoothstep( .0, .2, abs( across ) ) ) : 1.; vec3 c = tone * shade * mix( rib, 1., afar ) * mix( 1., .86, afar ); ALBEDO = c * mix( 1., .72, wet ); ROUGHNESS = mix( heart > .5 ? .8 : .58, .28, wet ); SPECULAR = mix( .16, .5, wet ) * mix( 1., .3, afar ); NORMAL = normalize( up_ ); BACKLIGHT = c * ( heart > .5 ? vec3( .7 ) : vec3( .95, 1.05, .40 ) * ( .25 + along * .6 ) ) * mix( 1., .25, afar ); AO = heart > .5 ? 1. : mix( mix( .30, .85, afar ), 1., along ); AO_LIGHT_AFFECT = .35;
}
