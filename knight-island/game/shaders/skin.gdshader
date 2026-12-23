shader_type spatial;
render_mode cull_back;
#include "body.gdshaderinc"
// skin: light that goes in red and comes out soft, two layers of shine, pores, blush in the cold
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D tn : filter_linear_mipmap_anisotropic; uniform sampler2D td : filter_linear_mipmap, repeat_enable; uniform vec3 tint = vec3( 1. ); uniform float pore = 22.;
varying float ft;
varying float skyl;
void vertex() { wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; ft = wp.y - MODEL_MATRIX[ 3 ].y; }
void fragment() {
	vec3 c = texture( tc, UV ).rgb * tint; vec4 n = texture( tn, UV ); vec4 d = texture( td, UV * pore ); float near_ = 1. - smoothstep( .5, 2.6, length( VERTEX ) ); vec4 d2 = texture( td, UV * pore * 2.7 + .37 ); vec2 b = ( n.xy * 2. - 1. ) * .90 + ( d.xy * 2. - 1. ) * mix( .35, .62, near_ ) + ( d2.xy * 2. - 1. ) * .38 * near_; vec3 N = normalize( TANGENT * b.x + BINORMAL * b.y + NORMAL ); vec3 W = ( INV_VIEW_MATRIX * vec4( N, 0. ) ).xyz; float w = wetness( W, UV ); float md = mud_( ft, wp.xz + wp.y ) * .7;
	c = mix( c, vec3( .075, .052, .032 ), md ); c = mix( c, vec3( .03 ), soak.w * .6 ); vec3 q = beads( wp.xy + wp.z, w ) * smoothstep( 4., 1.5, length( VERTEX ) ); N = normalize( N + ( TANGENT * q.x + BINORMAL * q.y ) * .5 );
	float pit_ = mix( 1., clamp( .72 + d2.b * .55, .7, 1.1 ), near_ ), fuzz = pow( 1. - clamp( dot( N, VIEW ), 0., 1. ), 4. ); c = c * pit_ + vec3( .022, .014, .010 ) * fuzz * near_; ALBEDO = mix( vec3( dot( c, vec3( .3, .59, .11 ) ) ), c, .96 ); ROUGHNESS = clamp( mix( max( n.b, .46 ) * 1.02 * mix( 1., d.b * 2., .3 ), .22, max( w * .6, q.z ) ), .08, 1. ); SPECULAR = .34; NORMAL = N; AO = n.a; AO_LIGHT_AFFECT = .3; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); TOWN_AIR
}
float D_( float a, float h ) { float a2 = a * a; float d = h * h * ( a2 - 1. ) + 1.; return a2 / ( 3.14159 * d * d ); }
void light() {
	float nl = dot( NORMAL, LIGHT ); vec3 wr = vec3( .19, .085, .06 ); vec3 d = clamp( ( nl + wr ) / ( ( 1. + wr ) * ( 1. + wr ) ), 0., 1. ); float sh = clamp( ATTENUATION, 0., 1. ); vec3 bleed = pow( vec3( sh ), vec3( .75, 1., 1.1 ) );
	DIFFUSE_LIGHT += ( LIGHT_COLOR * ( LIGHT_IS_DIRECTIONAL ? skyl : 1. ) ) * d * ( float( LIGHT_IS_DIRECTIONAL ) * bleed + ( 1. - float( LIGHT_IS_DIRECTIONAL ) ) * ATTENUATION ) / 3.14159;
	vec3 H = normalize( LIGHT + VIEW ); float nh = max( dot( NORMAL, H ), 0. ), vh = clamp( dot( VIEW, H ), 0., 1. ), nv = max( dot( NORMAL, VIEW ), .05 ), l = max( nl, 0. ); float F = .028 + .972 * pow( 1. - vh, 5. ); float r = ROUGHNESS; float s = D_( r * r, nh ) * .75 + D_( r * r * .35, nh ) * .25; SPECULAR_LIGHT += ( LIGHT_COLOR * ( LIGHT_IS_DIRECTIONAL ? skyl : 1. ) ) * ATTENUATION * SPECULAR_AMOUNT * 1.6 * s * F * l / ( 4. * mix( nv, 1., r ) * mix( max( l, .05 ), 1., r ) + .001 );
}
