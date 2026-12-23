shader_type spatial;
render_mode cull_disabled;
#include "body.gdshaderinc"
// teeth and gums: ivory that lets light in, wet all over, dark toward the throat
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic;
varying float skyl;
void vertex() { wp = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; }
void fragment() {
	vec3 c = texture( tc, UV ).rgb; float hi = max( c.r, max( c.g, c.b ) ), lo = min( c.r, min( c.g, c.b ) ), gum = smoothstep( .16, .42, ( hi - lo ) / max( hi, .02 ) ), l = sqrt( max( dot( c, vec3( .33 ) ), 0. ) ), in_ = COLOR.r;
	vec3 tooth = mix( vec3( .42, .28, .17 ), vec3( .74, .60, .42 ), smoothstep( .25, .85, l ) ), flesh = mix( vec3( .17, .035, .035 ), vec3( .40, .15, .14 ), smoothstep( .15, .6, l ) ); ALBEDO = mix( tooth, flesh, gum ) * in_;
	if ( !FRONT_FACING ) ALBEDO *= .3; ROUGHNESS = mix( .24, .34, gum ); SPECULAR = .16 * in_; AO = in_ * .45; AO_LIGHT_AFFECT = .5; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); TOWN_AIR
#if CURRENT_RENDERER == RENDERER_FORWARD_PLUS
	SSS_STRENGTH = .25;
#endif
}
