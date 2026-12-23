// Real depth in every surface. The eye's ray goes down into the scan's height until it meets something; from there a second ray climbs
// toward the sun, so ridges, stones and scales hide what lies behind them and throw their own shade on it.
global uniform int carve;  // rays' steps at most; 0 leaves things flat
varying float lit_; varying float spec_; varying float skyl;  // sun that reaches the point; plain gloss for light()
void slopes( vec3 P, vec2 uv, vec3 N, out vec3 gu, out vec3 gv ) {  // how a picture runs over the surface, per metre
	vec3 p1 = dFdx( P ), p2 = dFdy( P ), q1 = cross( p2, N ), q2 = cross( N, p1 ); vec2 a = dFdx( uv ), b = dFdy( uv ); float d = dot( p1, q1 ); d = abs( d ) < 1e-12 ? 1e-12 : d; gu = ( q1 * a.x + q2 * b.x ) / d; gv = ( q1 * a.y + q2 * b.y ) / d;
}
vec3 sink( vec3 N, vec3 V ) { float k = dot( N, V ); return ( N * k - V ) / max( k, .20 ); }  // sideways way of the look per metre of depth
vec3 rise( vec3 N, vec3 L ) { float k = dot( N, L ); return ( L - N * k ) / max( k, .16 ); }  // and of the sunlight per metre of height
float reach_( float d, float deep ) { float far = 5. + deep * 420.; return carve > 0 ? 1. - smoothstep( far * .55, far, d ) : 0.; }  // deep things stay deep further out
float carve_one( sampler2D t, vec2 uv, vec2 dx, vec2 dy, vec2 e, vec2 s, float power, out float lit ) {
	float n = max( 5., floor( float( carve ) * power ) ), st = 1. / n, z = 0., was = 1. - textureGrad( t, uv, dx, dy ).a, h = was; lit = 1.;
	for ( int i = 0; i < int( n ); i++ ) { z += st; h = 1. - textureGrad( t, uv + e * z, dx, dy ).a; if ( h <= z ) break; was = h - z; }
	z -= st * clamp( ( z - h ) / max( was + z - h, 1e-4 ), 0., 1. ); vec2 at = uv + e * z; float m = max( 4., floor( n * .5 ) ), dark = 0.;
	for ( int i = 1; i <= int( m ); i++ ) { float q = ( float( i ) - .35 ) / m, y = z * ( 1. - q ); h = 1. - textureGrad( t, at + s * ( z - y ), dx, dy ).a; dark = max( dark, ( y - h - .015 ) / ( z * q + .07 ) ); }
	lit = 1. - clamp( dark * 2.4, 0., 1. ); return z;
}
float carve_many( sampler2DArray t, float layer_, vec2 uv, vec2 dx, vec2 dy, vec2 e, vec2 s, float power, out float lit ) {
	float n = max( 5., floor( float( carve ) * power ) ), st = 1. / n, z = 0., was = 1. - textureGrad( t, vec3( uv, layer_ ), dx, dy ).a, h = was; lit = 1.;
	for ( int i = 0; i < int( n ); i++ ) { z += st; h = 1. - textureGrad( t, vec3( uv + e * z, layer_ ), dx, dy ).a; if ( h <= z ) break; was = h - z; }
	z -= st * clamp( ( z - h ) / max( was + z - h, 1e-4 ), 0., 1. ); vec2 at = uv + e * z; float m = max( 4., floor( n * .5 ) ), dark = 0.;
	for ( int i = 1; i <= int( m ); i++ ) { float q = ( float( i ) - .35 ) / m, y = z * ( 1. - q ); h = 1. - textureGrad( t, vec3( at + s * ( z - y ), layer_ ), dx, dy ).a; dark = max( dark, ( y - h - .015 ) / ( z * q + .07 ) ); }
	lit = 1. - clamp( dark * 2.4, 0., 1. ); return z;
}
vec3 sane( vec3 N, vec3 G ) { float q = dot( N, N ); return q > .5 && q < 2. ? N : G; }  // a sliver of a triangle has no direction: one such point would glare like a lamp
void light() {  // Burley and GGX as the engine has them, with the relief's own shade in the sun
	float nl = dot( NORMAL, LIGHT ), l = clamp( nl, 0., 1. ), nv = clamp( dot( NORMAL, VIEW ), 1e-3, 1. ), r = ROUGHNESS, a = max( r * r, .002 ); vec3 H = normalize( LIGHT + VIEW + 1e-5 ); float nh = clamp( dot( NORMAL, H ), 0., 1. ), lh = clamp( dot( LIGHT, H ), 0., 1. );
	vec3 sun_ = LIGHT_COLOR * ATTENUATION * ( LIGHT_IS_DIRECTIONAL ? lit_ * skyl : .4 + .6 * lit_ ); float f = 2. * lh * lh * r - .5; DIFFUSE_LIGHT += sun_ * l / 3.14159 * ( 1. + f * pow( 1. - nv, 5. ) ) * ( 1. + f * pow( 1. - l, 5. ) );
	float a2 = a * a, d = nh * nh * ( a2 - 1. ) + 1.; vec3 f0 = mix( vec3( .16 * spec_ * spec_ ), ALBEDO, METALLIC ); float f90 = clamp( dot( f0, vec3( 16.5 ) ), 0., 1. ); SPECULAR_LIGHT += min( sun_ * SPECULAR_AMOUNT * l * a2 / ( 3.14159 * d * d ) * .5 / max( mix( 2. * l * nv, l + nv, a ), 1e-3 ) * ( f0 + ( vec3( f90 ) - f0 ) * pow( 1. - lh, 5. ) ), vec3( 48. ) );
}

