shader_type canvas_item;
render_mode unshaded, blend_disabled;
#include "clouds.gdshaderinc"
// How much sun reaches each place at sea level: the same clouds, looked at from the sun.
uniform highp vec4 rect; uniform float size = 256.;
void fragment() {
	highp vec2 g = rect.xy + FRAGCOORD.xy / size * rect.z; float y = max( sunv.y, .10 ), tall = deck.y - deck.x, tau = 0.; vec2 s = sunv.xz / y; const int N = 14;
	for ( int i = 0; i < N; i++ ) { float h = ( float( i ) + .5 ) / float( N ); highp vec3 p = vec3( 0., deck.x + h * tall, 0. ); p.xz = g + s * p.y; tau += dense( p, h, plan( p.xz ), .7, false ); }
	COLOR = vec4( vec3( exp( -tau * tall / float( N ) / y * THICK * .16 ) ), 1. );
}
