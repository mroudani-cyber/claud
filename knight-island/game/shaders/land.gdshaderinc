// The island as every shader sees it: height, water, wind, and what the player's surroundings remember.
#define EYE ( MAIN_CAM_INV_VIEW_MATRIX[ 3 ].xyz )  // where the player looks from, in the shadow pass too; there CAMERA_POSITION_WORLD is the sun
global uniform highp vec4 wind;       // direction x,z; speed m/s; time that runs with the wind
global uniform float wet;
global uniform float rain;
global uniform highp vec3 hero;
global uniform highp vec3 mate;
global uniform highp sampler2D height_map : filter_nearest, repeat_disable;
global uniform highp sampler2D water_map : filter_nearest, repeat_disable;
global uniform sampler2D flow_map : filter_linear, repeat_disable;
global uniform sampler2D shape_map : filter_linear, repeat_disable;
global uniform sampler2D mask_map : filter_linear, repeat_disable;
global uniform highp sampler2D ripple_map : filter_linear, repeat_disable;
global uniform highp vec4 ripple_rect; // corner x,z; size; strength
global uniform sampler2D ground_map : filter_linear, repeat_enable;
global uniform sampler2D noise_map : filter_linear_mipmap, repeat_enable;
global uniform highp vec4 sea;        // height, period, length, white
global uniform highp vec3 sun_dir;
global uniform vec4 sun_color; global uniform float daylight;
global uniform float season;
global uniform sampler2D cloud_map : filter_linear, repeat_disable; global uniform highp vec4 cloud_rect;  // what the clouds let through; corner x,z; 1 / size; strength
// the town across the water: height in two bytes, the kerb line, rubble; who keeps the sun off whom; how much sky is left
global uniform highp sampler2D town_h : filter_nearest, repeat_disable; global uniform highp sampler2D town_sun : filter_linear, repeat_disable; global uniform sampler2D town_sky : filter_linear, repeat_disable; global uniform sampler2D town_veg : filter_linear, repeat_disable;
const highp vec4 TOWN = vec4( -1060., -3250., 2048., 2304. ); const float TOWN_Z = -940.;
bool in_town( highp vec2 p ) { return p.y < TOWN_Z; }
vec3 town_at( highp vec2 p ) {  // ground, metres to the kerb (the pavement positive), rubble
	highp vec2 g = p - TOWN.xy - .5; if ( any( lessThan( g, vec2( 0. ) ) ) || any( greaterThanEqual( g, TOWN.zw - 1. ) ) ) return vec3( -60., 4., 0. ); ivec2 i = ivec2( floor( g ) ); vec2 f = g - vec2( i ); highp vec4 a = texelFetch( town_h, i, 0 ), b = texelFetch( town_h, i + ivec2( 1, 0 ), 0 ), c = texelFetch( town_h, i + ivec2( 0, 1 ), 0 ), d = texelFetch( town_h, i + ivec2( 1, 1 ), 0 );
	highp vec4 q = vec4( a.r, b.r, c.r, d.r ) * 255. * 256. + vec4( a.g, b.g, c.g, d.g ) * 255.; highp vec4 w = vec4( ( 1. - f.x ) * ( 1. - f.y ), f.x * ( 1. - f.y ), ( 1. - f.x ) * f.y, f.x * f.y ); return vec3( dot( q, w ) / 65535. * 32. - 12., dot( vec4( a.b, b.b, c.b, d.b ), w ) * 8. - 4., dot( vec4( a.a, b.a, c.a, d.a ), w ) );
}
float town_height( highp vec2 p ) { vec3 t = town_at( p ); return t.x + .15 * smoothstep( -.10, .10, t.y ); }
global uniform highp sampler2D town_top : filter_nearest, repeat_disable; global uniform vec4 amb_light;
float canyon( highp vec3 w ) {  // share of the sky that is left between the houses
	if ( ! in_town( w.xz ) ) return 1.; highp vec2 q = ( w.xz - TOWN.xy ) / TOWN.zw; if ( any( lessThan( q, vec2( 0. ) ) ) || any( greaterThan( q, vec2( 1. ) ) ) ) return 1.; vec4 v = textureLod( town_sky, q, 0. ); float h = max( w.y - 3., 0. );
	return h < 14. ? mix( v.r, v.g, h / 14. ) : h < 45. ? mix( v.g, v.b, ( h - 14. ) / 31. ) : h < 120. ? mix( v.b, v.a, ( h - 45. ) / 75. ) : mix( v.a, 1., clamp( ( h - 120. ) / 200., 0., 1. ) );
}
vec3 bounce( float left ) { return sun_color.rgb * vec3( 1., .93, .82 ) * amb_light.a * ( .3 + .7 * max( sun_dir.y, 0. ) ) * ( 1. - left ) * .070 + vec3( dot( amb_light.rgb, vec3( .33 ) ) ) * vec3( 1.05, 1., .92 ) * .14 * ( 1. - left ); }  // light handed on from wall to wall
float sq( float x ) { return x * x; }  // pow() of something below nothing is not defined
float hash1( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * .1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
vec2 hash2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( .1031, .1030, .0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.xx + q.yz ) * q.zy ); }
float sunlit( highp vec3 w ) {
	vec2 q = ( w.xz - sun_dir.xz / max( sun_dir.y, .10 ) * w.y - cloud_rect.xy ) * cloud_rect.z; float k = mix( 1., textureLod( cloud_map, clamp( q, .003, .997 ), 0. ).r, cloud_rect.w );
	if ( in_town( w.xz ) ) { highp vec2 e = ( w.xz + normalize( sun_dir.xz + 1e-5 ) * 3.2 - TOWN.xy ) / TOWN.zw; if ( all( greaterThan( e, vec2( 0. ) ) ) && all( lessThan( e, vec2( 1. ) ) ) ) { highp float s = textureLod( town_sun, e, 0. ).r; k *= smoothstep( s - 2., s + 2., w.y ); } }
	return k;
}
global uniform highp sampler2D near_ones : filter_nearest, repeat_disable; global uniform int near_n;
float bodies( highp vec3 w, vec3 n ) {  // feet, legs and trunks standing between this place and the sky
	float o = 1.; for ( int i = 0; i < near_n; i++ ) { highp vec4 b = texelFetch( near_ones, ivec2( i, 0 ), 0 ); vec3 d = b.xyz - w; float l = dot( d, d ), r = b.w * b.w; if ( l > r * 60. ) continue; o *= 1. - min( max( dot( n, d ), 0. ) / sqrt( l + 1e-4 ) * r / ( l + r * .25 ), .82 ); } return o;
}
#define TOWN_AIR { highp vec3 ta_ = ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz; if ( in_town( ta_.xz ) ) { float tl_ = canyon( ta_ ); EMISSION += ALBEDO * ( 1. - METALLIC ) * AO * bounce( tl_ ); AO *= mix( tl_, 1., .12 ); } }  // last line of every surface: what the houses leave of the sky
vec4 opposite( highp vec3 w, vec3 R, int steps ) {  // follows a mirrored look over the roofs of the town: which wall does it meet? a: 1 where there is one
	if ( ! in_town( w.xz ) || steps < 1 ) return vec4( 0. ); float t = 5., was = 0.; bool hit = false;
	for ( int i = 0; i < steps; i++ ) { highp vec3 q = w + R * t; highp vec2 g = ( q.xz - TOWN.xy ) * .5; if ( any( lessThan( g, vec2( 0. ) ) ) || any( greaterThanEqual( g, TOWN.zw * .5 ) ) || q.y > 420. ) break; if ( texelFetch( town_top, ivec2( g ), 0 ).r > q.y ) { hit = true; break; } was = t; t = t * 1.22 + 1.6; }
	if ( ! hit ) return vec4( 0. ); float a = was, b = t; for ( int i = 0; i < 5; i++ ) { float m = ( a + b ) * .5; highp vec3 q = w + R * m; if ( texelFetch( town_top, ivec2( ( q.xz - TOWN.xy ) * .5 ), 0 ).r > q.y ) b = m; else a = m; }
	highp vec3 q = w + R * a; float g = town_at( q.xz ).x; if ( q.y < g + 1. ) return vec4( ( vec3( .055, .058, .045 ) * ( bounce( .5 ) * 4. + amb_light.rgb * .4 + sun_color.rgb * amb_light.a * max( sun_dir.y, 0. ) * sunlit( vec3( q.x, g + 1., q.z ) ) ) ), 1. );
	bool xw = texelFetch( town_top, ivec2( ( vec2( w.x + R.x * b, q.z ) - TOWN.xy ) * .5 ), 0 ).r > q.y; vec3 n = xw ? vec3( -sign( R.x ), 0., 0. ) : vec3( 0., 0., -sign( R.z ) ); highp vec2 u = vec2( xw ? q.z : q.x, q.y - g ); vec2 id = floor( u / vec2( 3.1, 3.7 ) ), f = abs( fract( u / vec2( 3.1, 3.7 ) ) - .5 ); float win = smoothstep( .32, .26, f.x ) * smoothstep( .36, .30, f.y ), h = hash1( floor( q.xz / 34. ) );
	vec3 c = mix( vec3( .30, .27, .22 ), vec3( .24, .15, .11 ), step( .55, h ) ) * ( .75 + .5 * hash1( floor( q.zx / 21. ) ) ); c = mix( c, vec3( .035, .04, .045 ) * ( .6 + hash1( id ) ), win ); float left = canyon( q );
	return vec4( c * ( amb_light.rgb * left + bounce( left ) + sun_color.rgb * amb_light.a * max( dot( n, sun_dir ), 0. ) * sunlit( q + n * 2. ) ), 1. );
}
const float LAND = 1270.0; const float LCELL = 1.25; const int LN = 1017; const float GROUND = 20.48;

vec2 land_uv( vec2 p ) { return ( ( p + LAND * .5 ) / LCELL + .5 ) / float( LN ); }
float grid( sampler2D m, vec2 p ) {
	vec2 g = clamp( ( p + LAND * .5 ) / LCELL, vec2( 0. ), vec2( float( LN ) - 1.001 ) ); ivec2 i = ivec2( floor( g ) ); vec2 f = g - vec2( i );
	float a = texelFetch( m, i, 0 ).r, b = texelFetch( m, i + ivec2( 1, 0 ), 0 ).r, c = texelFetch( m, i + ivec2( 0, 1 ), 0 ).r, d = texelFetch( m, i + ivec2( 1, 1 ), 0 ).r;
	return f.x + f.y < 1. ? a + ( b - a ) * f.x + ( c - a ) * f.y : d + ( c - d ) * ( 1. - f.x ) + ( b - d ) * ( 1. - f.y ); // the same two triangles the physics uses
}
float height_at( highp vec2 p ) { if ( in_town( p ) ) return town_height( p ); return any( greaterThan( abs( p ), vec2( LAND * .5 - 1. ) ) ) ? -60. : grid( height_map, p ); }
float water_at( highp vec2 p ) { return texelFetch( water_map, clamp( ivec2( round( ( p + LAND * .5 ) / LCELL ) ), ivec2( 0 ), ivec2( LN - 1 ) ), 0 ).r; }
// gusts travel over the land with the wind
float gust( vec2 p ) { vec2 q = p - wind.xy * wind.w; return textureLod( noise_map, q * .011, 0. ).a * .65 + textureLod( noise_map, q * .037 + .3, 0. ).a * .35; }

global uniform sampler2D grass_map : filter_linear, repeat_disable;  // what grows here: height /1.3 m, how close, how dry, which kind
global uniform sampler2D town_crack : filter_linear_mipmap_anisotropic, repeat_enable; global uniform sampler2D town_kind : filter_linear, repeat_disable;
const float CRACK = 40.96;  // how near a crack, tone of the plate, where soil gathers first, how high it stands
float loam( vec4 b, float want, float kerb ) { want = min( want, mix( .36, 1., smoothstep( -.5, .8, kerb ) ) ); return b.b * .86 + smoothstep( .45, .92, b.r ) * .34 + exp( -sq( ( kerb + .22 ) / .30 ) ) * .42 * smoothstep( .15, .6, b.b ) - .80 + want; }  // above nothing there is soil, and more of it the higher
vec4 sward( highp vec2 p ) { if ( in_town( p ) ) {  // grass stands where the street itself shows soil: in cracks, along the kerb, in the hollows
		vec4 v = textureLod( town_veg, ( p - TOWN.xy ) / TOWN.zw, 0. ), b = textureLod( town_crack, p / CRACK, 0. ); float kb = town_at( p ).y, d = loam( b, v.g, kb ); v.g = step( .004, v.g ) * smoothstep( -.06, .03, d ); v.r = min( max( v.r, .10 ) * mix( .75, 2., smoothstep( -.02, .42, d ) ), mix( .34, .70, smoothstep( .5, 3.9, kb ) ) * ( .75 + .5 * b.g ) ); return v; }  // on the road it stays below the knee, in the parks it reaches the hip
	return textureLod( grass_map, land_uv( p ), 0. ); }
global uniform float grass_end;  // where the last blade stands
vec3 turf( highp vec2 p, vec4 g, float n ) {  // the colour of a field seen from above; blades and the land under and beyond them share it
	float d = clamp( g.b + ( season - .2 ) * .6 + ( n - .5 ) * .35, 0., 1. ); vec3 c = mix( vec3( .046, .092, .019 ), vec3( .098, .138, .030 ), smoothstep( .0, .45, d ) ); c = mix( c, vec3( .150, .152, .052 ), smoothstep( .50, 1.15, d ) );
	return mix( mix( c, vec3( .070, .108, .034 ), smoothstep( .1, .5, g.a ) ), vec3( .185, .190, .105 ), smoothstep( .55, 1., g.a ) );
}
// ---- moving water. The waves come from the engine (island/physics/Waves.h): three square tiles of real sea, 173, 31 and 5.7 m wide, laid at different angles.
global uniform highp float wtime;     // the clock the waves run by, shared with everything that floats
global uniform highp sampler2DArray wave_a : filter_linear_mipmap, repeat_enable;   // moved sideways x, up, sideways z; foam
global uniform highp sampler2DArray wave_b : filter_linear_mipmap, repeat_enable;   // slope x, slope z, slope squared, squeeze
global uniform highp sampler2D shore_map : filter_linear, repeat_disable;           // metres to the coast line, the sea positive
global uniform highp vec4 swell;      // lake: middle waves, small waves; breakers: height; how white
global uniform highp sampler2D touch_map : filter_linear, repeat_enable;            // how the plants near the hero are bent: x, z, trodden
const float TOUCH = 24.;
vec2 turn( vec2 d, float a ) { float c = cos( a ), s = sin( a ); return vec2( d.x * c - d.y * s, d.x * s + d.y * c ); }
highp vec2 tile_uv( highp vec2 p, int c ) { return c == 0 ? p / 173. : c == 1 ? vec2( p.x * .8138785 - p.y * .5810352, p.x * .5810352 + p.y * .8138785 ) / 31. : vec2( p.x * .5816831 + p.y * .8134155, -p.x * .8134155 + p.y * .5816831 ) / 5.7; }
vec3 sea_gain( float dep ) { return vec3( smoothstep( -.5, 9., dep ), smoothstep( -.3, 2.4, dep ), smoothstep( -.2, .6, dep ) ); }  // the longer the wave, the sooner it feels the bottom
float shore_at( highp vec2 p ) { return textureLod( shore_map, land_uv( p ), 0. ).r; }
// Breakers: they come in one after another, stand up as the bottom rises, fall over and run on as white water. x height, y foam, z phase of the wave
vec3 breaker( highp vec2 p, float d ) {
	if ( d > 62. || d < -30. ) return vec3( 0. ); float nz = textureLod( noise_map, p * .0031, 0. ).a, ph = .36 * sqrt( max( d, 0. ) + .6 ) + wtime / 7.3 + nz * 1.7, n = floor( ph ), f = ph - n, seg = textureLod( noise_map, p * .0057 + n * .371, 0. ).b;
	float broke = smoothstep( 17., 8.5, d + seg * 5. ), w = mix( .24, .055, smoothstep( 26., 11., d ) ), H = swell.z * smoothstep( 58., 14., d ) * smoothstep( -2.5, 7., d ) * mix( .35, 1.25, smoothstep( .2, .8, seg ) ) * mix( 1., .62, broke );
	float up = smoothstep( .30 - w, .30, f ), y = f < .30 ? up * up * ( 1.6 - .6 * up ) : exp( -( f - .30 ) * mix( 6.5, 3.4, broke ) ) * ( 1. - smoothstep( .8, 1., f ) );
	return vec3( H * y, broke * smoothstep( .30 - w * 1.1, .30, f ) * exp( -max( f - .30, 0. ) * 3.3 ) * smoothstep( -3., 3., d ) * mix( .5, 1.25, seg ), f );
}
vec2 swash( highp vec2 p ) {  // x how high the last wave stands on the sand now, y how high it wetted it
	float nz = textureLod( noise_map, p * .0031, 0. ).a, ph = .279 + wtime / 7.3 + nz * 1.7, n = floor( ph ), f = ph - n, a = textureLod( noise_map, p * .0057 + n * .371, 0. ).b, b = textureLod( noise_map, p * .0057 + ( n - 1. ) * .371, 0. ).b; a = swell.z * .55 * mix( .35, 1.25, smoothstep( .2, .8, a ) ); b = swell.z * .55 * mix( .35, 1.25, smoothstep( .2, .8, b ) );
	float now = f < .22 ? b * exp( -( f + .70 ) * 3.4 ) : f < .36 ? mix( b * .045, a, smoothstep( .22, .36, f ) ) : a * exp( -( f - .36 ) * 3.4 ); return vec2( now, max( b * exp( -( f + .64 ) * .8 ), f > .30 ? a * smoothstep( .22, .36, f ) * exp( -max( f - .36, 0. ) * .8 ) : 0. ) ) + .03;
}
vec3 caustic( highp vec3 p, float depth, vec3 g ) {  // the surface above gathers the light: where it is humped the bed is bright
	highp vec2 q = p.xz + sun_dir.xz / max( sun_dir.y, .3 ) * depth * .75; float k = min( depth, 2.6 ), l = -( textureLod( wave_b, vec3( tile_uv( q, 1 ), 1. ), 0. ).a * .55 * g.y + textureLod( wave_b, vec3( tile_uv( q, 2 ), 2. ), depth * .25 ).a * 2.3 * g.z ) * k; vec2 r = ( q - ripple_rect.xy ) / ripple_rect.z;
	if ( ripple_rect.w > 0. && all( greaterThan( r, vec2( .02 ) ) ) && all( lessThan( r, vec2( .98 ) ) ) ) { float e = 1.5 / 256.; vec4 a = textureLod( ripple_map, r + vec2( e, 0. ), 0. ), b = textureLod( ripple_map, r - vec2( e, 0. ), 0. ), c = textureLod( ripple_map, r + vec2( 0., e ), 0. ), d = textureLod( ripple_map, r - vec2( 0., e ), 0. ); l += clamp( -( a.g - b.g + c.b - d.b ) / ( ripple_rect.z * e * 2. ) * .14 * k, -1., 1. ); }
	float f = 1. / max( 1. - l * 1.5, .16 ) - 1.; return vec3( .95, 1., .92 ) * clamp( f, -.45, 3.2 ) * smoothstep( .02, .35, depth ) * exp( -depth * .22 );
}
vec3 touched( highp vec2 root ) { vec2 e = abs( root - hero.xz ); float k = smoothstep( TOUCH * .5 - .5, TOUCH * .5 - 2.5, max( e.x, e.y ) ); return k <= 0. ? vec3( 0. ) : textureLod( touch_map, root / TOUCH, 0. ).rgb * k; }
// What polished metal sees below the sky line: ground, slopes, trees. rgb and how much of it hides the sky.
vec4 land_mirror( vec3 R, float rough ) {
	vec4 at_ = texture( mask_map, land_uv( hero.xz ) ); float wood = at_.r, az = atan( R.x, R.z ) * .955, w = .03 + rough * .9; float edge = .10 + texture( noise_map, vec2( az, .21 ) ).r * .16 + wood * ( .25 + texture( noise_map, vec2( az * 2., R.y * .8 ) ).r * .75 );
	float k = .86 * ( 1. - smoothstep( edge - w, edge + w, R.y ) ), day = daylight; vec3 sun = sun_color.rgb * sun_color.a * max( sun_dir.y, 0. ), amb = vec3( .30, .36, .44 ) * day;
	vec3 g = mix( vec3( .070, .085, .030 ), vec3( .085, .066, .040 ), wood ); g = mix( g, vec3( .17, .12, .09 ), at_.g ); g = mix( g, vec3( .15, .10, .06 ), at_.a ); g = mix( g, vec3( .33, .26, .16 ), at_.b ); vec3 t = vec3( .030, .045, .018 ); vec3 c = mix( g * ( sun * ( 1. - wood * .6 ) + amb ), t * ( sun * .8 + amb ) * 1.3, smoothstep( -.10 - w, .02 + w, R.y ) );
	return vec4( c * mix( 1.35, 2.3, texture( noise_map, R.xz * .7 + .3 ).r ), k );
}
vec4 street_mirror( vec4 m, highp vec3 w, vec3 R, float rough ) {  // steel between houses mirrors houses, and the sky only where there is sky
	if ( ! in_town( w.xz ) ) return m; float tl = canyon( w ), hz = ( 1. - tl ) * .85, soft = .10 + rough * .5, wall = 1. - smoothstep( hz - soft, hz + soft, R.y ), gr = smoothstep( .02, -.20, R.y ); float a = atan( R.x, R.z ) * 2.; vec3 c = mix( vec3( .30, .26, .21 ), vec3( .17, .10, .075 ), smoothstep( .3, .7, .5 + .5 * sin( a * 1.7 + floor( w.x / 9. ) ) ) );
	c *= mix( .45, 1., smoothstep( .15 + rough * .4, .30 + rough * .4, abs( fract( a * 3.1 ) - .5 ) * 2. ) ); vec3 li = amb_light.rgb * ( tl * .75 + .08 ) + bounce( tl ) * 1.6 + sun_color.rgb * amb_light.a * max( sun_dir.y, 0. ) * tl * tl * .25; c = mix( c * li, vec3( .085, .080, .068 ) * li * 1.25, gr ); return mix( m, vec4( c * 2.7, 1. ), wall );
}
