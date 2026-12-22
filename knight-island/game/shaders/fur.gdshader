shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled, depth_prepass_alpha, shadows_disabled;
#include "land.gdshaderinc"
// one of a stack of shells: hairs as columns that thin toward the tip, laid back along the coat
uniform sampler2D tc : source_color, filter_linear_mipmap; uniform float shell = .5; uniform float depth_ = .016; uniform float lie = .8; uniform float dens = 300.; uniform vec3 tint = vec3( 1. ); instance uniform float soaked : instance_index( 1 ) = 0.; varying vec3 rp;
#define WRAP
#define NO_SHEEN
#include "sunlight.gdshaderinc"
void vertex() { rp = VERTEX; vec3 c = textureLod( tc, UV, 3. ).rgb; float s = shell; VERTEX += ( NORMAL + vec3( 0., -.55, -.9 ) * lie * s ) * depth_ * s * mix( 1., .35, soaked ); }
void fragment() { vec2 u = UV * dens, i = floor( u ), f = fract( u ) - .5; vec2 h = hash2( i ); f += ( h - .5 ) * .5; float hair = h.x * .7 + .3, r = ( .62 - shell * .5 ) * ( 1. - shell / hair * .4 ); if ( shell > hair || length( f ) > r ) discard; vec3 c = textureLod( tc, UV + ( h - .5 ) * .004, 1. ).rgb * tint; ALBEDO = c * mix( .45, 1.18, shell ) * mix( .85, 1.15, h.y ) * mix( 1., .5, soaked ); ROUGHNESS = 1.; BACKLIGHT = c * .5 * shell; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = 0.; }
