shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
// falling rain: many thin quads in a box that travels with the eye. Real drops: 1-4 mm, 5-9 m/s, smeared by the shutter; they shine by what light stands behind them
global uniform float now; global uniform float rain;
uniform vec3 eye; uniform vec3 blow = vec3( 1.6, 0., .7 ); uniform float shutter = .014; uniform float bright = 1.; uniform vec3 box = vec3( 16., 12., 16. );
uniform sampler3D p0 : filter_linear, repeat_disable; uniform sampler3D p1 : filter_linear, repeat_disable; uniform sampler3D p2 : filter_linear, repeat_disable; uniform vec3 plo; uniform vec3 phi; uniform vec3 pn; uniform float lit = 0.; uniform vec3 dry0 = vec3( 0. ); uniform vec3 dry1 = vec3( 0. );   // a box no drop gets into
global uniform float grid; global uniform vec4 flash;
varying vec3 L; varying float fade;
void vertex() {
	vec4 s = INSTANCE_CUSTOM; float v = 5.6 + 3.2 * s.w; vec3 w = vec3( blow.x, -v, blow.z ), p = s.xyz * box + w * now; p = mod( p - eye + box * .5, box ) - box * .5 + eye; vec3 ax = normalize( w ), to = normalize( CAMERA_POSITION_WORLD - p ), sd = normalize( cross( ax, to ) ); float ln = v * shutter + .004, wd = .0011 + .0012 * s.w; float dist = length( CAMERA_POSITION_WORLD - p ); wd = max( wd, dist * .00055 );
	VERTEX = p + ax * VERTEX.y * ln + sd * VERTEX.x * wd; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4( VERTEX, 1. ); fade = step( fract( s.w * 91.7 ), rain ) * smoothstep( .25, .9, dist ) * smoothstep( box.x * .5, box.x * .3, dist ) * min( 1., ( .0011 + .0012 * s.w ) / wd * 1.3 );
	if( all( greaterThan( p, dry0 ) ) && all( lessThan( p, dry1 ) ) ) fade = 0.;
	vec3 q = clamp( ( p - plo ) / ( phi - plo ), 0., 1. ) * ( pn - 1. ) / pn + .5 / pn; L = lit > .5 ? textureLod( p0, q, 0. ).rgb * flash.rgb + ( textureLod( p1, q, 0. ).rgb + textureLod( p2, q, 0. ).rgb ) * grid : vec3( .01 ); }
void fragment() { float e = 1. - abs( UV.x * 2. - 1. ); ALBEDO = L * bright * 1.5 * e * sin( UV.y * 3.14159 ) * fade; }
