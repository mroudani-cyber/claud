shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
// Ivy on the walls near the eye: every leaf is there, hangs from its stalk, trembles in the wind and lets the sun through. UV: the leaf's own plan, UV2: chance and age, COLOR: which way it hangs, how deep it sits.
varying vec3 gn; varying vec2 ch; varying float deep; uniform float reach = 30.;
#include "sunlight.gdshaderinc"
void vertex() {
	highp vec3 o = MODEL_MATRIX[ 3 ].xyz; float d = distance( o, EYE ), k = smoothstep( reach, reach * .78, d + INSTANCE_CUSTOM.x * 3. ); highp vec3 w = ( MODEL_MATRIX * vec4( VERTEX * k, 1. ) ).xyz; ch = fract( UV2 + INSTANCE_CUSTOM.xy ); deep = COLOR.a;
	float g = gust( w.xz ), a = wind.z * ( .3 + g ) * COLOR.a, t = TIME * ( 5. + 3. * ch.x ) + ch.y * 20.; vec3 n = normalize( MODEL_MATRIX[ 2 ].xyz ); w += ( n * ( .5 + .5 * sin( t ) ) + normalize( MODEL_MATRIX[ 0 ].xyz ) * sin( t * .73 + 1. ) * .6 ) * COLOR.r * a * .0045;
	VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; gn = normalize( ( VIEW_MATRIX * MODEL_MATRIX * vec4( NORMAL, 0. ) ).xyz ); if ( k <= .001 ) VERTEX = vec3( 0. );
}
void fragment() {
	vec2 p = UV; float vein = 0., px = length( fwidth( p ) ); for ( int i = 0; i < 5; i++ ) { float a = ( float( i ) - 2. ) * .82; vec2 d = vec2( sin( a ), cos( a ) ); float t = max( dot( p, d ), 0. ), q = abs( p.x * d.y - p.y * d.x ); vein = max( vein, smoothstep( .030 + px, .006, q + t * .012 ) * smoothstep( 1.25, .1, t ) ); }
	float side = abs( fract( ( length( p ) + abs( p.x ) * .4 ) * 7. ) - .5 ) * 2., fine = smoothstep( .12 + px * 6., .0, 1. - side ) * .35 * smoothstep( .3, .05, px * 6. ); vec3 c = mix( vec3( .022, .050, .014 ), vec3( .070, .125, .030 ), ch.x * ch.x ); c = mix( c, vec3( .135, .150, .035 ), smoothstep( .95, .985, ch.y ) ); c = mix( c, vec3( .125, .050, .022 ), smoothstep( .990, .996, ch.y ) ); c *= .82 + .3 * texture( noise_map, p * .7 + ch ).b; c = mix( c, c * 1.5 + vec3( .02, .03, .012 ), max( vein * .38, fine ) ); c *= mix( .85, 1.05, smoothstep( 1.1, .5, length( p ) ) );
	vec3 N = normalize( FRONT_FACING ? gn : -gn ); ALBEDO = c * mix( 1., .7, wet ) * ( FRONT_FACING ? 1. : 1.25 ); float sky_ = canyon( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); ROUGHNESS = mix( .62 + .2 * ch.x, .28, wet * .8 ); SPECULAR = mix( .16, .4, wet ) * ( .15 + .85 * sky_ ) * deep; NORMAL = N; AO = mix( .22, 1., deep ); AO_LIGHT_AFFECT = .5; BACKLIGHT = c * vec3( 1.2, 1.25, .45 ) * .8 * ( 1. - vein * .6 ); skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = SPECULAR; TOWN_AIR
}
