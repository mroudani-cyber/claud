shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "land.gdshaderinc"
// Animals. The scan moves by its own place on the body: fish bend, wings beat, legs scuttle, heads turn.
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D tn : hint_normal, filter_linear_mipmap_anisotropic; uniform int move = 0; // 0 none (rigged), 1 fish, 2 flying, 3 crab, 4 bird on its feet, 5 on the water, 6 frog
uniform vec3 tint = vec3( 1. ); uniform float rough = .8; uniform float gloss = .3; uniform float len = 1.; uniform float root = .1; uniform float dihedral = 0.; uniform float neck = .3; uniform float tips = 0.; uniform float thin = 0.;
instance uniform vec4 act : instance_index( 0 ) = vec4( 0., 0., 0., 0. ); // clock, strength, head turn, head dip
instance uniform float soaked : instance_index( 1 ) = 0.; varying float tip; varying float under;
vec3 rx( vec3 p, float a ) { float c = cos( a ), s = sin( a ); return vec3( p.x, p.y * c - p.z * s, p.y * s + p.z * c ); }
vec3 ry( vec3 p, float a ) { float c = cos( a ), s = sin( a ); return vec3( p.x * c + p.z * s, p.y, -p.x * s + p.z * c ); }
vec3 rz( vec3 p, float a ) { float c = cos( a ), s = sin( a ); return vec3( p.x * c - p.y * s, p.x * s + p.y * c, p.z ); }
vec3 go( vec3 p ) {
	float t = act.x, k = act.y;
	if ( move == 1 ) { float u = .5 - p.z / len; p.x += sin( t * 6.28 - u * 4.6 ) * ( .02 + .16 * u * u ) * k * len; }
	else if ( move == 2 ) { float x = abs( p.x ), s = sign( p.x ), o = max( x - root, 0. ), b = sin( t * 6.28 ), a = -dihedral + mix( .10, b * .75 + .08, k ), fold = o / max( len - root, .01 ); a += ( mix( .05, sin( t * 6.28 - 1.1 ) * .55, k ) ) * fold; vec3 q = vec3( o, p.y, p.z ); q = rz( q, a ); q.z += k * .10 * o * cos( t * 6.28 ); p = vec3( s * ( min( x, root ) + q.x ), q.y - k * b * .05 * len, q.z ); if ( x <= root ) p.y = p.y; }
	else if ( move == 3 ) { float out_ = smoothstep( .32, .5, abs( p.x ) / len ) ; float leg = floor( ( p.z / len + .5 ) * 5. ); p.y += max( sin( t * 6.28 + leg * 2.1 + step( 0., p.x ) * 3.14 ), 0. ) * .10 * k * len * out_; p.x += cos( t * 6.28 + leg * 2.1 + step( 0., p.x ) * 3.14 ) * .05 * k * len * out_; }
	else if ( move == 4 || move == 5 ) { float h = smoothstep( neck, neck + .22 * len, p.y ) * smoothstep( -.1 * len, .12 * len, p.z ); vec3 c = vec3( 0., neck, .10 * len ); vec3 q = p - c; q = ry( q, act.z * h ); q = rx( q, act.w * h ); p = q + c; if ( move == 4 ) { float lg = smoothstep( .16 * len, .02 * len, p.y ); p.z += sin( t * 6.28 + step( 0., p.x ) * 3.14 ) * .10 * k * len * lg; p.y += abs( sin( t * 6.28 ) ) * .018 * k * len * ( 1. - lg ) + max( cos( t * 6.28 + step( 0., p.x ) * 3.14 ), 0. ) * .05 * k * len * lg; p = rz( p, sin( t * 6.28 ) * .05 * k ); } }
	else if ( move == 6 ) { p.z *= 1. + k * .35; p.y *= 1. - k * .15; p.y += .006 * sin( t * 9. ) * step( .02, p.z ) * ( 1. - k ); }
	return p;
}
#include "sunlight.gdshaderinc"
void vertex() { vec3 n = NORMAL, p = VERTEX; tip = abs( p.x ) / max( len, .01 ); if ( move > 0 ) { vec3 b = normalize( cross( n, TANGENT ) ), a = normalize( TANGENT ); float e = len * .012; vec3 g = go( p ), u = go( p + a * e ) - g, v = go( p + b * e ) - g; VERTEX = g; vec3 m = cross( u, v ); float s = dot( cross( a, b ), n ); if ( length( m ) > 1e-9 ) NORMAL = normalize( m ) * sign( s ); } }
void fragment() {
	vec3 c = texture( tc, UV ).rgb * tint, n = texture( tn, UV ).rgb; c = mix( c, vec3( .02 ), tips * smoothstep( .74, .84, tip ) ); if ( thin > 0. ) c = mix( c, vec3( .42, .45, .48 ), thin * smoothstep( .22, .4, tip ) * step( 0., ( INV_VIEW_MATRIX * vec4( NORMAL, 0. ) ).y ) * .8 );
	float w = clamp( soaked, 0., 1. ); ALBEDO = c * mix( 1., .55, w ) * mix( .55, 1., n.b ); NORMAL_MAP = vec3( n.rg, 0. ); NORMAL_MAP_DEPTH = 1.; ROUGHNESS = mix( rough, .25, w ); SPECULAR = mix( gloss, .55, w ); AO = n.b; BACKLIGHT = c * thin * .35; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); spec_ = SPECULAR; TOWN_AIR
}
