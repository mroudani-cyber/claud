// puff.cpp : smoke that really flows. Air in a box: carried along, kept from piling up, whirls kept alive. Seen from ahead and lit from six sides
#include <vector>
#include <cmath>
#include <cstring>
#include <algorithm>
#include <random>
typedef float f; typedef std::vector<f> V;
struct Box { int n; V u, v, w, d, t; };
static inline int I( int n, int x, int y, int z ) { return ( z * n + y ) * n + x; }
static f at( const V& a, int n, f x, f y, f z ) { x = std::clamp( x, .5f, n - 1.5f ); y = std::clamp( y, .5f, n - 1.5f ); z = std::clamp( z, .5f, n - 1.5f ); int i = (int)x, j = (int)y, k = (int)z; f a_ = x - i, b = y - j, c = z - k; const f* p = &a[ I( n, i, j, k ) ]; int Y = n, Z = n * n; auto l = []( f p, f q, f t ) { return p + ( q - p ) * t; }; return l( l( l( p[ 0 ], p[ 1 ], a_ ), l( p[ Y ], p[ Y + 1 ], a_ ), b ), l( l( p[ Z ], p[ Z + 1 ], a_ ), l( p[ Z + Y ], p[ Z + Y + 1 ], a_ ), b ), c ); }
static void carry( V& a, const Box& B, f dt, bool sharp ) {
	int n = B.n; V o( a.size(), 0 ), bk;
	auto adv = [&]( const V& s, V& r, f h ) {
		#pragma omp parallel for
		for( int z = 1; z < n - 1; z++ ) for( int y = 1; y < n - 1; y++ ) for( int x = 1; x < n - 1; x++ ) { int i = I( n, x, y, z ); f mx = x - .5f * h * B.u[ i ], my = y - .5f * h * B.v[ i ], mz = z - .5f * h * B.w[ i ]; r[ i ] = at( s, n, x - h * at( B.u, n, mx, my, mz ), y - h * at( B.v, n, mx, my, mz ), z - h * at( B.w, n, mx, my, mz ) ); } };
	adv( a, o, dt );
	if( sharp ) { bk.assign( a.size(), 0 ); adv( o, bk, -dt );
		#pragma omp parallel for
		for( int z = 1; z < n - 1; z++ ) for( int y = 1; y < n - 1; y++ ) for( int x = 1; x < n - 1; x++ ) { int i = I( n, x, y, z ); f q = o[ i ] + .5f * ( a[ i ] - bk[ i ] ); f px = x - dt * B.u[ i ], py = y - dt * B.v[ i ], pz = z - dt * B.w[ i ]; int X = std::clamp( (int)px, 0, n - 2 ), Y = std::clamp( (int)py, 0, n - 2 ), Z = std::clamp( (int)pz, 0, n - 2 ); f lo = 1e9, hi = -1e9; for( int c = 0; c < 8; c++ ) { f s = a[ I( n, X + ( c & 1 ), Y + ( c >> 1 & 1 ), Z + ( c >> 2 ) ) ]; lo = std::min( lo, s ); hi = std::max( hi, s ); } a[ i ] = std::clamp( q, lo, hi ); } }
	else a.swap( o );
}
static void still( Box& B, V& p, int it, const V& gas ) {  // no air is made or lost
	int n = B.n; V dv( B.u.size(), 0 ); f om = 1.75f;
	#pragma omp parallel for
	for( int z = 1; z < n - 1; z++ ) for( int y = 1; y < n - 1; y++ ) for( int x = 1; x < n - 1; x++ ) { int i = I( n, x, y, z ); dv[ i ] = .5f * ( B.u[ i + 1 ] - B.u[ i - 1 ] + B.v[ i + n ] - B.v[ i - n ] + B.w[ i + n * n ] - B.w[ i - n * n ] ) - gas[ i ]; }
	for( int k = 0; k < it; k++ ) for( int c = 0; c < 2; c++ )
		#pragma omp parallel for
		for( int z = 1; z < n - 1; z++ ) for( int y = 1; y < n - 1; y++ ) for( int x = 1 + ( ( z + y + c ) & 1 ); x < n - 1; x += 2 ) { int i = I( n, x, y, z ); f q = ( p[ i - 1 ] + p[ i + 1 ] + p[ i - n ] + p[ i + n ] + p[ i - n * n ] + p[ i + n * n ] - dv[ i ] ) / 6; p[ i ] += om * ( q - p[ i ] ); }
	#pragma omp parallel for
	for( int z = 1; z < n - 1; z++ ) for( int y = 1; y < n - 1; y++ ) for( int x = 1; x < n - 1; x++ ) { int i = I( n, x, y, z ); B.u[ i ] -= .5f * ( p[ i + 1 ] - p[ i - 1 ] ); B.v[ i ] -= .5f * ( p[ i + n ] - p[ i - n ] ); B.w[ i ] -= .5f * ( p[ i + n * n ] - p[ i - n * n ] ); }
}
static void whirl( Box& B, f dt, f eps ) {
	int n = B.n, N = n * n; V cx( B.u.size(), 0 ), cy = cx, cz = cx, m = cx;
	#pragma omp parallel for
	for( int z = 1; z < n - 1; z++ ) for( int y = 1; y < n - 1; y++ ) for( int x = 1; x < n - 1; x++ ) { int i = I( n, x, y, z ); cx[ i ] = .5f * ( B.w[ i + n ] - B.w[ i - n ] - B.v[ i + N ] + B.v[ i - N ] ); cy[ i ] = .5f * ( B.u[ i + N ] - B.u[ i - N ] - B.w[ i + 1 ] + B.w[ i - 1 ] ); cz[ i ] = .5f * ( B.v[ i + 1 ] - B.v[ i - 1 ] - B.u[ i + n ] + B.u[ i - n ] ); m[ i ] = std::sqrt( cx[ i ] * cx[ i ] + cy[ i ] * cy[ i ] + cz[ i ] * cz[ i ] ); }
	#pragma omp parallel for
	for( int z = 2; z < n - 2; z++ ) for( int y = 2; y < n - 2; y++ ) for( int x = 2; x < n - 2; x++ ) { int i = I( n, x, y, z ); f a = m[ i + 1 ] - m[ i - 1 ], b = m[ i + n ] - m[ i - n ], c = m[ i + N ] - m[ i - N ], l = std::sqrt( a * a + b * b + c * c ) + 1e-5f; a /= l; b /= l; c /= l; f k = eps * dt * std::min( 1.f, B.d[ i ] * 4 + .1f ); B.u[ i ] += k * ( b * cz[ i ] - c * cy[ i ] ); B.v[ i ] += k * ( c * cx[ i ] - a * cz[ i ] ); B.w[ i ] += k * ( a * cy[ i ] - b * cx[ i ] ); }
}
// kind 0: a jet out of a muzzle ( along +x ), 1: dust knocked out of a wall ( from the left side, a flat burst ), 2: a thread of smoke rising from a hot barrel, 3: a big rolling burst. out: frames x n x n x 8 ( +x -x +y -y ahead behind alpha heat )
extern "C" void puff( int kind, int n, int frames, int sub, int seed, f sigma, f* out ) {
	Box B; B.n = n; size_t N = (size_t)n * n * n; B.u.assign( N, 0 ); B.v = B.w = B.d = B.t = B.u; V p( N, 0 ), gas( N, 0 ); std::mt19937 r( seed ); std::uniform_real_distribution<f> U( -1, 1 ); f c = n * .5f; f ph[ 24 ]; for( f& x : ph ) x = U( r ) * 3.14159f;
	auto rough = [&]( f x, f y, f z, int s ) { f a = 0, w = 1, q = 9.f / n; for( int o = 0; o < 4; o++ ) { a += w * std::sin( x * q + ph[ ( s + o * 3 ) % 24 ] + 1.7f * std::sin( y * q * 1.3f + ph[ ( s + o * 3 + 1 ) % 24 ] ) ) * std::sin( z * q * 1.1f + ph[ ( s + o * 3 + 2 ) % 24 ] + 1.3f * std::sin( x * q * .9f ) ); w *= .6f; q *= 2.03f; } return a; };
	for( int fr = 0; fr < frames; fr++ ) {
		for( int s = 0; s < sub; s++ ) {
			f dt = 1.f / sub; f T = fr + s * dt; std::fill( gas.begin(), gas.end(), 0.f );
			#pragma omp parallel for
			for( int z = 1; z < n - 1; z++ ) for( int y = 1; y < n - 1; y++ ) for( int x = 1; x < n - 1; x++ ) {
				int i = I( n, x, y, z ); f X = ( x - c ) / n, Y = ( y - c ) / n, Z = ( z - c ) / n, src = 0, vx = 0, vy = 0, vz = 0, h = 0;
				if( kind == 0 && T < 3.f ) { f a = X + .40f, q = std::sqrt( Y * Y + Z * Z ), w = .030f + .30f * std::max( 0.f, a ); if( a > 0 && a < .16f && q < w ) { src = ( 1 - q / w ) * ( 1.3f + .8f * rough( x, y, z, 1 ) ); f sp = n * .34f * std::exp( -T * .8f ); gas[ i ] = .5f * std::exp( -T ); vx = sp; vy = sp * Y / ( q + .02f ) * .22f + sp * .20f * rough( x, y, z, 4 ); vz = sp * Z / ( q + .02f ) * .22f + sp * .20f * rough( x, y, z, 7 ); h = 1; } }
				if( kind == 1 && T < 2.f ) { f a = X + .42f, q = std::sqrt( Y * Y + Z * Z ); if( a > 0 && a < .07f && q < .10f ) { src = 1.6f * std::max( 0.f, 1 + 1.4f * rough( x * 1.7f, y * 1.7f, z * 1.7f, 2 ) ); gas[ i ] = .9f * std::exp( -T * .8f ); f sp = n * .30f * std::exp( -T * .9f ) * ( 1 + .9f * rough( x, y, z, 5 ) ); vx = sp * ( 1 - q * 5 ); vy = sp * Y * 11; vz = sp * Z * 11; } }
				if( kind == 2 ) { f a = Y + .44f, q = std::sqrt( X * X + Z * Z ); if( std::fabs( a ) < .025f && q < .022f ) { src = .8f; h = 1; vy = n * .020f; vx = n * .006f * std::sin( T * .23f + ph[ 3 ] ) + n * .002f * std::sin( T * .61f ); vz = n * .006f * std::sin( T * .19f + ph[ 5 ] ); } }
				if( kind == 3 && T < 5.f ) { f q = std::sqrt( X * X + ( Y + .30f ) * ( Y + .30f ) + Z * Z ); if( q < .11f ) { src = 1.5f * std::max( 0.f, 1 + rough( x, y, z, 2 ) ); gas[ i ] = .75f * std::exp( -T * .45f ); f sp = n * .16f * std::exp( -T * .5f ) * ( 1 + .8f * rough( x, y, z, 5 ) ); vx = sp * X * 9; vy = sp * std::max( .1f, ( Y + .30f ) * 9 + .5f ); vz = sp * Z * 9; h = 1; } }
				if( src > 0 ) { f k = std::min( 1.f, dt * 1.6f ); B.d[ i ] = std::max( B.d[ i ], src ); B.t[ i ] = std::max( B.t[ i ], h ); B.u[ i ] += ( vx - B.u[ i ] ) * k; B.v[ i ] += ( vy - B.v[ i ] ) * k; B.w[ i ] += ( vz - B.w[ i ] ) * k; }
				f up = ( kind == 2 ? .10f : kind == 3 ? .13f : kind == 0 ? .035f : -.002f ) * n / 96.f; B.v[ i ] += up * B.t[ i ] * dt - ( kind == 1 ? .012f * B.d[ i ] * dt : 0 ); f drag = kind == 2 ? .003f : .020f; B.u[ i ] *= 1 - drag * dt; B.v[ i ] *= 1 - drag * dt; B.w[ i ] *= 1 - drag * dt; }
			whirl( B, dt, ( kind == 2 ? .12f : .30f ) * std::exp( -T * .045f ) ); still( B, p, 30, gas ); Box C = B; carry( B.u, C, dt, true ); carry( B.v, C, dt, true ); carry( B.w, C, dt, true ); carry( B.d, C, dt, s % 2 == 0 ); carry( B.t, C, dt, false ); f fade = kind == 2 ? .985f : .975f, cool = kind == 2 ? .985f : .94f; for( size_t i = 0; i < N; i++ ) { B.d[ i ] *= std::pow( fade, dt ); B.t[ i ] *= std::pow( cool, dt ); }
		}
		// light from six sides: how much of it is left at every place, then what the eye gets
		V L[ 6 ]; for( V& l : L ) l.assign( N, 1 ); f k = sigma / n;
		#pragma omp parallel for
		for( int a = 0; a < n; a++ ) for( int b = 0; b < n; b++ ) { f s[ 6 ] = { 0 }; for( int q = 0; q < n; q++ ) { int e = n - 1 - q; int i; i = I( n, e, a, b ); s[ 0 ] += B.d[ i ] * k; L[ 0 ][ i ] = s[ 0 ]; i = I( n, q, a, b ); s[ 1 ] += B.d[ i ] * k; L[ 1 ][ i ] = s[ 1 ]; i = I( n, a, e, b ); s[ 2 ] += B.d[ i ] * k; L[ 2 ][ i ] = s[ 2 ]; i = I( n, a, q, b ); s[ 3 ] += B.d[ i ] * k; L[ 3 ][ i ] = s[ 3 ]; i = I( n, a, b, e ); s[ 4 ] += B.d[ i ] * k; L[ 4 ][ i ] = s[ 4 ]; i = I( n, a, b, q ); s[ 5 ] += B.d[ i ] * k; L[ 5 ][ i ] = s[ 5 ]; } }
		#pragma omp parallel for
		for( int y = 0; y < n; y++ ) for( int x = 0; x < n; x++ ) { f T = 1, o[ 8 ] = { 0 }; for( int z = n - 1; z >= 0; z-- ) { int i = I( n, x, y, z ); f a = 1 - std::exp( -B.d[ i ] * k ); if( a < 1e-6f ) continue; for( int l = 0; l < 6; l++ ) { f tau = L[ l ][ i ]; o[ l ] += T * a * ( .62f * std::exp( -tau ) + .38f * std::exp( -tau * .30f ) ); } o[ 7 ] += T * a * B.t[ i ]; T *= 1 - a; } o[ 6 ] = 1 - T; f* q = out + ( ( (size_t)fr * n + ( n - 1 - y ) ) * n + x ) * 8; for( int l = 0; l < 8; l++ ) q[ l ] = l == 6 ? o[ 6 ] : o[ l ] / std::max( o[ 6 ], 1e-4f ); }
	}
}
