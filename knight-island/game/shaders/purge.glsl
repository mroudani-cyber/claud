#[compute]
#version 450
// One broken pixel (no number at all, or a glare no eye has seen) would be blown up to a black disc with a white ring by the lens blur and the glow. It takes the colour of its neighbours instead.
layout( local_size_x = 8, local_size_y = 8, local_size_z = 1 ) in;
layout( rgba16f, set = 0, binding = 0 ) uniform image2D img;
layout( push_constant, std430 ) uniform P { ivec2 size; vec2 rest; } p;
bool bad( vec4 c ) { uvec3 e = floatBitsToUint( c.rgb ) & 0x7f800000u; return any( equal( e, uvec3( 0x7f800000u ) ) ) || max( abs( c.r ), max( abs( c.g ), abs( c.b ) ) ) > 600.; }
void main() {
	ivec2 q = ivec2( gl_GlobalInvocationID.xy ); if ( any( greaterThanEqual( q, p.size ) ) ) return;
	vec4 c = imageLoad( img, q ); if ( ! bad( c ) ) return;
	vec3 s = vec3( 0. ); float n = 0.;
	for ( int r = 1; r <= 3 && n < 1.; r++ ) for ( int j = -r; j <= r; j++ ) for ( int i = -r; i <= r; i++ ) { vec4 o = imageLoad( img, clamp( q + ivec2( i, j ), ivec2( 0 ), p.size - 1 ) ); if ( ! bad( o ) ) { s += o.rgb; n += 1.; } }
	imageStore( img, q, vec4( n > 0. ? s / n : vec3( 0. ), 1. ) );
}
