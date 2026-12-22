// The island as every shader sees it: height, water, wind, and what the player's surroundings remember.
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
global uniform vec4 sun_color;
global uniform float season;
const float LAND = 1270.0; const float LCELL = 1.25; const int LN = 1017; const float GROUND = 20.48;

vec2 land_uv( vec2 p ) { return ( ( p + LAND * .5 ) / LCELL + .5 ) / float( LN ); }
float grid( sampler2D m, vec2 p ) {
	vec2 g = clamp( ( p + LAND * .5 ) / LCELL, vec2( 0. ), vec2( float( LN ) - 1.001 ) ); ivec2 i = ivec2( floor( g ) ); vec2 f = g - vec2( i );
	float a = texelFetch( m, i, 0 ).r, b = texelFetch( m, i + ivec2( 1, 0 ), 0 ).r, c = texelFetch( m, i + ivec2( 0, 1 ), 0 ).r, d = texelFetch( m, i + ivec2( 1, 1 ), 0 ).r;
	return f.x + f.y < 1. ? a + ( b - a ) * f.x + ( c - a ) * f.y : d + ( c - d ) * ( 1. - f.x ) + ( b - d ) * ( 1. - f.y ); // the same two triangles the physics uses
}
float height_at( vec2 p ) { return any( greaterThan( abs( p ), vec2( LAND * .5 - 1. ) ) ) ? -60. : grid( height_map, p ); }
float water_at( highp vec2 p ) { return texelFetch( water_map, clamp( ivec2( round( ( p + LAND * .5 ) / LCELL ) ), ivec2( 0 ), ivec2( LN - 1 ) ), 0 ).r; }
float hash1( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * .1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
vec2 hash2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( .1031, .1030, .0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.xx + q.yz ) * q.zy ); }
// gusts travel over the land with the wind
float gust( vec2 p ) { vec2 q = p - wind.xy * wind.w; return textureLod( noise_map, q * .011, 0. ).a * .65 + textureLod( noise_map, q * .037 + .3, 0. ).a * .35; }

// ---- the sea surface: four trains of Gerstner waves scaled by the sea state, dying in the shallows
void wave_( vec2 p, vec2 d, float len, float amp, float steep, float t, inout vec3 o, inout vec3 n ) {
	float k = 6.28318 / len, w = sqrt( 9.81 * k ), ph = k * dot( d, p ) - w * t, s = sin( ph ), c = cos( ph ), q = steep;
	o += vec3( d.x * q * amp * c, amp * s, d.y * q * amp * c ); n += vec3( -d.x * k * amp * c, -q * k * amp * s, -d.y * k * amp * c );
}
vec2 turn( vec2 d, float a ) { float c = cos( a ), s = sin( a ); return vec2( d.x * c - d.y * s, d.x * s + d.y * c ); }
void sea_wave( vec2 p, float t, float calm, out vec3 o, out vec3 n ) {
	o = vec3( 0. ); n = vec3( 0., 1., 0. ); vec2 d = normalize( wind.xy + vec2( 1e-4, 0. ) ); float A = sea.x * .5 * calm, L = max( sea.z, 6. );
	wave_( p, turn( d, .10 ), L, A * .55, .75, t, o, n ); wave_( p, turn( d, -.42 ), L * .61, A * .36, .75, t, o, n ); wave_( p, turn( d, .71 ), L * .37, A * .24, .7, t, o, n ); wave_( p, turn( d, -1.1 ), L * .21, A * .15, .6, t, o, n );
}
float run_up( vec2 p, float t ) { float k = texture( noise_map, p * .013 ).a; return .16 * sin( t * .72 + k * 9. ) * ( .5 + sea.x ) + .05; }  // the swash on the sand

vec3 caustic( vec3 p, float depth ) { vec2 q = p.xz * .22; float a = textureLod( noise_map, q + wind.xy * TIME * .012, 0. ).g, b = textureLod( noise_map, q * 1.31 - vec2( TIME * .017, .4 ), 0. ).g; return vec3( min( a, b ) * 3.4 * exp( -depth * .35 ) * smoothstep( .02, .4, depth ) ); }
// What polished metal sees below the sky line: ground, slopes, trees. rgb and how much of it hides the sky.
vec4 land_mirror( vec3 R, float rough ) {
	vec4 at_ = texture( mask_map, land_uv( hero.xz ) ); float wood = at_.r, az = atan( R.x, R.z ) * .955, w = .03 + rough * .9; float edge = .10 + texture( noise_map, vec2( az, .21 ) ).r * .16 + wood * ( .25 + texture( noise_map, vec2( az * 2., R.y * .8 ) ).r * .75 );
	float k = .86 * ( 1. - smoothstep( edge - w, edge + w, R.y ) ), day = clamp( sun_dir.y * 3. + .12, .015, 1. ); vec3 sun = sun_color.rgb * sun_color.a * max( sun_dir.y, 0. ), amb = vec3( .30, .36, .44 ) * day;
	vec3 g = mix( vec3( .070, .085, .030 ), vec3( .085, .066, .040 ), wood ); g = mix( g, vec3( .17, .12, .09 ), at_.g ); g = mix( g, vec3( .15, .10, .06 ), at_.a ); g = mix( g, vec3( .33, .26, .16 ), at_.b ); vec3 t = vec3( .030, .045, .018 ); vec3 c = mix( g * ( sun * ( 1. - wood * .6 ) + amb ), t * ( sun * .8 + amb ) * 1.3, smoothstep( -.10 - w, .02 + w, R.y ) );
	return vec4( c * mix( 1.35, 2.3, texture( noise_map, R.xz * .7 + .3 ).r ), k );
}
