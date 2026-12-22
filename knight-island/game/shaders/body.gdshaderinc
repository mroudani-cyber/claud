#include "land.gdshaderinc"
// What the weather leaves on a body: rain from above, the line the water reached, mud from the feet up, soot.
instance uniform vec4 soak = vec4( 0., -99., 0., 0. ); // rain wet, waterline height (world), mud, soot
varying highp vec3 wp;
float wetness( vec3 W, vec2 uv ) { float line = smoothstep( .10, -.06, wp.y - soak.y + ( texture( noise_map, wp.xz * 1.7 ).b - .5 ) * .12 ); return clamp( max( soak.x * mix( .5, 1., smoothstep( -.3, .7, W.y ) ), line ), 0., 1. ); }
// drops standing and running on hard surfaces
vec3 beads( highp vec2 p, float amount ) { vec2 g = p * 90.; vec2 i = floor( g ), f = fract( g ) - .5; vec2 h = hash2( i ); vec2 d = f - ( h - .5 ) * .6; float r = .12 + .22 * h.x; float on = step( h.y, amount * .75 ); float k = smoothstep( r, r * .5, length( d ) ) * on; return vec3( d / r * k, k ); }
float mud_( highp float foot, vec2 q ) { return soak.z * smoothstep( .62, .02, foot + ( texture( noise_map, q * 1.9 ).b - .5 ) * .7 ); }
