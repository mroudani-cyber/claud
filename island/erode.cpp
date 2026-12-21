// droplet erosion on a square height grid: erode in.f32 out.f32 N droplets
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
int main( int c, char** v ) {
	int N = atoi( v[ 3 ] ), D = atoi( v[ 4 ] ); double cell = atof( v[ 5 ] ); std::vector<float> h( N * N ); FILE* f = fopen( v[ 1 ], "rb" ); if ( ! f || fread( h.data(), 4, N * N, f ) != size_t( N * N ) ) return 1; fclose( f );
	std::mt19937 r( 5 ); std::uniform_real_distribution<float> U( 2, N - 4 );
	for ( auto& x : h ) x /= cell;
	const int R = 3; std::vector<std::pair<int, float>> br; float ws = 0;
	for ( int y = - R; y <= R; y ++ ) for ( int x = - R; x <= R; x ++ ) { float w = R - std::sqrt( float( x * x + y * y ) ); if ( w > 0 ) { br.push_back( { y * N + x, w } ); ws += w; } } for ( auto& b : br ) b.second /= ws;
	auto G = [ & ]( float x, float y, float& gx, float& gy ) { int i = x, j = y; float u = x - i, w = y - j; float a = h[ j * N + i ], b = h[ j * N + i + 1 ], p = h[ ( j + 1 ) * N + i ], q = h[ ( j + 1 ) * N + i + 1 ]; gx = ( b - a ) * ( 1 - w ) + ( q - p ) * w; gy = ( p - a ) * ( 1 - u ) + ( q - b ) * u; return a * ( 1 - u ) * ( 1 - w ) + b * u * ( 1 - w ) + p * ( 1 - u ) * w + q * u * w; };
	for ( int d = 0; d < D; d ++ ) { float x = U( r ), y = U( r ), dx = 0, dy = 0, s = 1, w = 1, sed = 0, gx, gy; float z = G( x, y, gx, gy ); if ( z < 0 ) continue;
		for ( int k = 0; k < 90; k ++ ) { dx = dx * .1f - gx * .9f; dy = dy * .1f - gy * .9f; float l = std::sqrt( dx * dx + dy * dy ); if ( l < 1e-6f ) break; dx /= l; dy /= l; int id = int( y ) * N + int( x ); float u = x - int( x ), t = y - int( y ); x += dx; y += dy; if ( x < R + 1 || y < R + 1 || x > N - R - 3 || y > N - R - 3 ) break;
			float nz = G( x, y, gx, gy ), dh = nz - z, cap = std::max( - dh, .01f ) * s * w * 4; if ( z * cell < .3 ) break;
			if ( sed > cap || dh > 0 ) { float a = dh > 0 ? std::min( dh, sed ) : ( sed - cap ) * .3f; sed -= a; h[ id ] += a * ( 1 - u ) * ( 1 - t ); h[ id + 1 ] += a * u * ( 1 - t ); h[ id + N ] += a * ( 1 - u ) * t; h[ id + N + 1 ] += a * u * t; }
			else { float a = std::min( ( cap - sed ) * .3f, - dh ); for ( auto& b : br ) h[ id + b.first ] -= a * b.second; sed += a; }
			s = std::sqrt( std::max( 0.f, s * s - dh * 4 ) ); w *= .985f; z = nz; } }
	for ( auto& x : h ) x *= cell; f = fopen( v[ 2 ], "wb" ); fwrite( h.data(), 4, N * N, f ); fclose( f );
}
