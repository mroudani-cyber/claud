shader_type spatial;
#include "land.gdshaderinc"
// the cut face of a tree: rings, a darker heart, bark at the rim
uniform float seed = 0.; varying vec3 lp;
#include "sunlight.gdshaderinc"
void vertex() { lp = VERTEX; }
void fragment() { float l = length( lp.xz ) * 2., n = texture( noise_map, lp.xz * .8 + seed ).r - .5, r = l + n * .10; float k = .5 + .5 * sin( r * 62. + n * 5. ); vec3 c = mix( vec3( .56, .38, .20 ), vec3( .70, .53, .32 ), k ) * mix( .68, 1., smoothstep( .1, .5, r ) ); c *= mix( 1., .62, step( .97, sin( atan( lp.z, lp.x ) * 5. + n * 9. ) ) * smoothstep( .1, .7, l ) ); c = mix( c, vec3( .09, .06, .04 ), smoothstep( .90, .94, l + n * .05 ) ); ALBEDO = c * mix( 1., .6, wet ); ROUGHNESS = mix( .85, .4, wet ); SPECULAR = .3; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = SPECULAR; }
