// room.gdshaderinc : light for small moving things from the room's lattice
global uniform vec4 flash; global uniform float now; global uniform vec3 wb;
uniform sampler3D p0 : filter_linear, repeat_disable; uniform sampler3D p1 : filter_linear, repeat_disable; uniform sampler3D p2 : filter_linear, repeat_disable; uniform vec3 plo; uniform vec3 phi = vec3( 1. ); uniform vec3 pn = vec3( 1. ); global uniform float grid; uniform sampler3D pr : filter_nearest, repeat_disable, hint_default_black; global uniform sampler2D power; uniform float have = 0.;
float geo_( vec3 r, vec3 n ) { float l = length( r ); if( l < 1e-4 ) return 1.; l = min( l, .98 ); float q = .5 * ( 1. + dot( r / length( r ), n ) ), p = 1. + 2. * l, a = ( 1. - l ) / ( 1. + l ); return a + ( 1. - a ) * ( p + 1. ) * pow( max( q, 0. ), p ); }
vec3 cell( vec3 w ) { return clamp( ( w - plo ) / ( phi - plo ), 0., 1. ) * ( pn - 1. ) / pn + .5 / pn; }
float lamps( vec3 q ) { return texelFetch( power, ivec2( int( texture( pr, q ).r * 255. + .5 ), 0 ), 0 ).r; }
vec3 lit( vec4 a0, vec4 a1, vec4 a2, vec3 n ) { return wb * ( a0.rgb * flash.rgb + ( a1.rgb + a2.rgb ) * grid ) * geo_( vec3( a0.a, a1.a, a2.a ), n ); }
