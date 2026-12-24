shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
// a line of light with the same breadth on the picture however far it is. VERTEX a point, NORMAL the way on, UV ( share along, side ), UV2 ( when it starts, how fast ), COLOR its light
uniform float t = 0.; uniform float wide = 1.6; uniform float tail = .35; uniform float power = 1.; uniform float whole = 0.; uniform vec2 px = vec2( 1920., 1080. ); uniform float back = 0.;
varying float s; varying float side; varying float head;
void vertex() {
	vec4 a = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4( VERTEX, 1. ), b = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4( VERTEX + NORMAL * .01, 1. ); vec2 d = b.xy / b.w - a.xy / a.w; d.x *= px.x / px.y; d = length( d ) > 1e-9 ? normalize( d ) : vec2( 1., 0. ); vec2 n = vec2( -d.y, d.x ); n.x *= px.y / px.x;
	a.xy += n * UV.y * wide * 2. / px.y * a.w * ( px.y / 1080. ); POSITION = a; s = UV.x; side = UV.y; head = ( t - UV2.x ) * UV2.y; }
void fragment() {
	float x = head - s; if( ( x < 0. || head <= 0. ) && whole < .5 ) discard; float f = whole > .5 ? 1. : exp( -x / tail ) * ( 1. - back ) + back; float e = exp( -side * side * 5. ); ALBEDO = COLOR.rgb * f * e * power * ( whole > .5 ? 1. : 1. + 6. * exp( -x * 60. ) * step( head, 1.04 ) ); ALPHA = 1.; }
