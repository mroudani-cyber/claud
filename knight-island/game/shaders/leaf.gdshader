shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, depth_prepass_alpha;
#include "land.gdshaderinc"
#include "plantmove.gdshaderinc"
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tn : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3( 1. ); uniform float back = .6; uniform float vary = .12; uniform float stiff = 1.; uniform float touch = 0.; uniform float cut = .42; uniform float falls = 0.; uniform float fill = .32; uniform float thin = 0.;
uniform vec2 range = vec2( 0., 1e5 );  // each plant draws itself only between these distances
varying vec3 gn; varying float seed; varying float fade; varying float burnt; varying float vl;
#include "sunlight.gdshaderinc"
void vertex() {
	highp vec3 root = MODEL_MATRIX[ 3 ].xyz; vec4 cu = INSTANCE_CUSTOM; seed = cu.x; burnt = cu.z; float d = distance( root, EYE ); fade = min( smoothstep( range.x - .7, range.x + .7, d ) + step( range.x, .01 ), smoothstep( range.y + .7, range.y - ( touch > 0. ? max( 2., range.y * .2 ) : .7 ), d ) );
	vl = 1.; if ( cu.y > .5 || fade <= .002 ) VERTEX = vec3( 0. ); else {
		highp vec3 w = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; float sc = length( MODEL_MATRIX[ 1 ].xyz ); if ( touch > 0. ) w = root + ( w - root ) * fade;
		w = sway( w, root, COLOR.rgb, sc, stiff ); if ( touch > 0. ) w = brush( w, root, min( COLOR.r * 1.6, 1. ), touch );
		if ( ! IN_SHADOW_PASS ) vl = veil( w, EYE ); VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; gn = normalize( ( VIEW_MATRIX * MODEL_MATRIX * vec4( NORMAL, 0. ) ).xyz );
	}
}
void fragment() {
	vec4 c = texture( tc, UV, -.7 ), n = texture( tn, UV, -.7 ); float a = c.a * ( 1. + max( textureQueryLod( tc, UV ).x - .7, 0. ) * fill );
	float fd = min( touch > 0. ? 1. : fade, vl ); if ( thin > .5 ) { vec3 fn = normalize( cross( dFdx( VERTEX ), dFdy( VERTEX ) ) ); fd *= smoothstep( .06, .26, abs( dot( fn, VIEW ) ) ); }  // a spray seen on edge is not a blade
	 if ( fd < .999 && fract( 52.9829 * fract( dot( FRAGCOORD.xy, vec2( .06711056, .00583715 ) ) ) ) > fd ) discard;
	ALPHA = a; ALPHA_SCISSOR_THRESHOLD = cut; vec3 al = c.rgb * tint * ( 1. + ( seed - .5 ) * 2. * vary ); al = mix( al, al * vec3( 1.25, 1.02, .55 ), clamp( season * ( fract( seed * 7.3 ) * 1.4 - .5 ), 0., .6 ) );
	al = mix( al, vec3( .025, .022, .02 ), burnt ); float ao = COLOR.a; ALBEDO = al * mix( 1., .72, wet ) * mix( .55, 1., ao ); ROUGHNESS = mix( max( n.b, .55 ), .32, wet * .75 ); SPECULAR = mix( .16, .5, wet ) * mix( 1., .10, smoothstep( 2., 15., length( VERTEX ) ) );  // a far crown shades its own gloss
	
	vec3 nm = vec3( n.xy * 2. - 1., 0. ); float close_ = 1. - smoothstep( 1.5, 9., length( VERTEX ) ); nm.xy *= 1. + .9 * close_; nm.z = sqrt( max( 1. - dot( nm.xy, nm.xy ), .05 ) ); vec3 g = normalize( gn ), T = normalize( TANGENT ), B = normalize( BINORMAL ); NORMAL = normalize( T * nm.x + B * nm.y + g * nm.z );
	float vein = clamp( dot( c.rgb, vec3( .3, .59, .11 ) ) / max( dot( textureLod( tc, UV, 4.5 ).rgb, vec3( .3, .59, .11 ) ), .02 ), .45, 1.7 );  // light through a leaf: veins and folds stay dark
	SPECULAR = mix( SPECULAR, max( SPECULAR, .34 ), close_ ); ROUGHNESS *= mix( 1., .82, close_ ); BACKLIGHT = al * mix( 1., vein, close_ ) * back * ( 1. - burnt ) * vec3( 1.05, 1.1, .55 ); AO = mix( .35, 1., ao ); AO_LIGHT_AFFECT = .25; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = SPECULAR; TOWN_AIR
}
