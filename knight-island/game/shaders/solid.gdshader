shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
#include "plantmove.gdshaderinc"
// bark, rock, wood, metal: scanned things. Rain wets them, water stains them, fire chars them.
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tn : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3( 1. ); uniform float gray = 0.; uniform float stiff = 0.; uniform float moss = 0.; uniform float has_col = 0.; uniform float loose = 0.; // loose = single object: custom data comes from the instance uniform
uniform vec2 range = vec2( 0., 1e5 );
instance uniform vec4 state = vec4( .5, 0., 0., 0. ); // seed, hidden, burnt, wet
varying vec4 st; varying float fade; varying highp vec3 wp;
void vertex() {
	highp vec3 root = MODEL_MATRIX[ 3 ].xyz; st = loose > .5 ? state : INSTANCE_CUSTOM; float d = distance( root, CAMERA_POSITION_WORLD ); fade = loose > .5 ? 1. : min( smoothstep( range.x - .7, range.x + .7, d ) + step( range.x, .01 ), smoothstep( range.y + .7, range.y - ( stiff > 0. ? .7 : range.y * .1 ), d ) );
	if ( st.y > .5 || fade <= .002 ) VERTEX = vec3( 0. ); else {
		highp vec3 w = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; if ( stiff > 0. ) { w = sway( w, root, COLOR.rgb, length( MODEL_MATRIX[ 1 ].xyz ), stiff ); VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; } wp = w;
	}
}
void fragment() {
	float fade_ = loose > .5 || IN_SHADOW_PASS ? fade : min( fade, max( veil( wp, CAMERA_POSITION_WORLD ), .12 ) ); if ( fade_ < .999 && fract( 52.9829 * fract( dot( FRAGCOORD.xy, vec2( .06711056, .00583715 ) ) ) ) > fade_ ) discard;
	vec3 c = texture( tc, UV ).rgb; vec4 n = texture( tn, UV ); vec3 nm = vec3( n.xy * 2. - 1., 0. ); nm.z = sqrt( max( 1. - dot( nm.xy, nm.xy ), .05 ) ); vec3 N = normalize( TANGENT * nm.x + BINORMAL * nm.y + NORMAL * nm.z ), W = normalize( ( INV_VIEW_MATRIX * vec4( N, 0. ) ).xyz ); float metal = 1. - n.a, rough = n.b;
	c = mix( vec3( dot( c, vec3( .3, .59, .11 ) ) ), c, 1. - gray ) * tint * ( .9 + st.x * .2 );
	if ( moss > 0. ) { float k = smoothstep( .35, .8, W.y + ( texture( noise_map, wp.xz * .6 + wp.y * .3 ).b - .5 ) * 1.1 ) * moss; vec3 g = mix( vec3( .035, .055, .012 ), vec3( .10, .13, .03 ), texture( noise_map, wp.xz * 2.3 ).b ); c = mix( c, g, k ); rough = mix( rough, .95, k ); }
	float w_ = max( max( wet * mix( .35, 1., smoothstep( -.2, .6, W.y ) ), st.w ), 0. ); vec4 wl = vec4( 0. ); if ( wp.y < .5 ) w_ = max( w_, smoothstep( .45, .15, wp.y ) ); float fr = texelFetch( water_map, clamp( ivec2( round( ( wp.xz + LAND * .5 ) / LCELL ) ), ivec2( 0 ), ivec2( LN - 1 ) ), 0 ).r; if ( fr > -100. ) w_ = max( w_, smoothstep( .22, .05, wp.y - fr ) );
	c = mix( c, vec3( .018, .016, .015 ), st.z * .92 ); ALBEDO = c * mix( 1., .55, w_ * ( 1. - metal ) ); ROUGHNESS = clamp( mix( rough, mix( .30, rough * .7, .3 ), w_ * .85 ), .04, 1. ); METALLIC = metal; SPECULAR = .45; NORMAL = N; if ( metal > .3 ) RADIANCE = land_mirror( ( INV_VIEW_MATRIX * vec4( reflect( -VIEW, N ), 0. ) ).xyz, ROUGHNESS ); float ao = has_col > .5 ? COLOR.a : 1.; AO = ao; AO_LIGHT_AFFECT = .3;
}
