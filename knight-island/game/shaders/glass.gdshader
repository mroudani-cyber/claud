shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;
#include "land.gdshaderinc"
// old blown glass: uneven, a little green, dirty toward the edges of its waves; what lies behind it is bent, what lies before it is mirrored
uniform sampler2D screen_tex : hint_screen_texture, repeat_disable, filter_linear_mipmap; uniform highp sampler2D depth_tex : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 tint = vec3( .84, .93, .88 ); uniform float warp = 1.; uniform float size = .16; uniform vec3 glow = vec3( 0. );
uniform bool local = false;  // a lantern carries its waves with it
varying highp vec3 wp; varying vec3 wn; varying vec3 lp;
#include "sunlight.gdshaderinc"
void vertex() { lp = VERTEX; wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; wn = normalize( ( MODEL_MATRIX * vec4( NORMAL, 0. ) ).xyz ); }
float wave( vec2 p ) { return textureLod( noise_map, p, 1.5 ).r * .65 + textureLod( noise_map, p * 2.7 + .4, 1. ).b * .35; }
void fragment() {
	vec3 g = normalize( wn ), a = normalize( abs( g.y ) > .8 ? vec3( 1., 0., 0. ) : cross( vec3( 0., 1., 0. ), g ) ), b = cross( g, a ); vec2 p = vec2( dot( wp, a ), dot( wp, b ) ) / ( size * 22. ); if ( local ) p = vec2( lp.x + lp.z, lp.y ) / ( size * 22. ); float e = .010, h = wave( p ); vec2 s = vec2( wave( p + vec2( e, 0. ) ) - h, wave( p + vec2( 0., e ) ) - h ) / e * .0075 * warp;
	vec3 W = normalize( g - a * s.x - b * s.y ), V = ( INV_VIEW_MATRIX * vec4( VIEW, 0. ) ).xyz; if ( dot( W, V ) < 0. ) W = -W; NORMAL = normalize( ( VIEW_MATRIX * vec4( W, 0. ) ).xyz );
	vec3 into = refract( -V, W, 1. / 1.52 ) + V; vec2 off = ( VIEW_MATRIX * vec4( into, 0. ) ).xy * vec2( 1., -1. ) * .10 / max( length( VERTEX ), .6 ); vec2 uv = clamp( SCREEN_UV + off, vec2( .002 ), vec2( .998 ) );
	highp vec4 q = INV_PROJECTION_MATRIX * vec4( uv * 2. - 1., textureLod( depth_tex, uv, 0. ).r, 1. ); if ( -q.z / q.w < -VERTEX.z ) uv = SCREEN_UV;  // nothing in front of the pane shows in it
	float nv = clamp( dot( W, V ), 0., 1. ), F = .045 + .955 * pow( 1. - nv, 5. ), grime = smoothstep( .45, .85, texture( noise_map, p * 1.3 + .2 ).b ) * .16 + .03; vec3 back = textureLod( screen_tex, uv, .6 + grime * 5. ).rgb;
	ALBEDO = vec3( .30, .28, .22 ) * grime; ROUGHNESS = .045 + grime * .5; SPECULAR = .55; METALLIC = 0.; EMISSION = back * mix( vec3( 1. ), tint, 1. / max( nv, .35 ) * .6 ) * ( 1. - F ) * ( 1. - grime ) + glow; RADIANCE = land_mirror( reflect( -V, W ), .05 ); skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = SPECULAR;
}
