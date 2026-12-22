// Packs a picture into BC7 (16 bytes for 4 x 4 points) while the game loads, so that whole 4096 scans travel as small files.
// Two of the format's kinds are tried for every block: 6, four channels on one line in 16 steps; 5, three channels on one line and one by itself in 4 steps each.
#pragma once
#include <vector>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <algorithm>
namespace bc7 {
struct Bits { uint64_t v[ 2 ] = { 0, 0 }; int at = 0; inline void put( uint32_t x, int n ) { const int w = at >> 6, s = at & 63; v[ w ] |= (uint64_t) x << s; if ( s + n > 64 ) v[ w + 1 ] |= (uint64_t) x >> ( 64 - s ); at += n; } };
static const int W4[ 16 ] = { 0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64 }, W2[ 4 ] = { 0, 21, 43, 64 };
template<int C> static inline void line( const float P[ 4 ][ 16 ], const int* ch, float* m, float* d, float& lo, float& hi ) {  // the straight line that comes closest to all sixteen points
	for ( int c = 0; c < C; c++ ) { float s = 0; for ( int i = 0; i < 16; i++ ) s += P[ ch[ c ] ][ i ]; m[ c ] = s * .0625f; }
	float M[ 4 ][ 4 ]; for ( int a = 0; a < C; a++ ) for ( int b = a; b < C; b++ ) { float s = 0; const float *x = P[ ch[ a ] ], *y = P[ ch[ b ] ]; for ( int i = 0; i < 16; i++ ) s += ( x[ i ] - m[ a ] ) * ( y[ i ] - m[ b ] ); M[ a ][ b ] = M[ b ][ a ] = s; }
	int k = 0; for ( int a = 1; a < C; a++ ) if ( M[ a ][ a ] > M[ k ][ k ] ) k = a; for ( int c = 0; c < C; c++ ) d[ c ] = M[ k ][ c ] + ( c == k ? 1e-3f : 0.f );
	for ( int it = 0; it < 4; it++ ) { float q[ 4 ], n = 1e-12f; for ( int a = 0; a < C; a++ ) { q[ a ] = 0; for ( int b = 0; b < C; b++ ) q[ a ] += M[ a ][ b ] * d[ b ]; n = std::max( n, std::fabs( q[ a ] ) ); } if ( n < 1e-6f ) break; for ( int a = 0; a < C; a++ ) d[ a ] = q[ a ] / n; }
	float n = 0; for ( int c = 0; c < C; c++ ) n += d[ c ] * d[ c ]; n = 1.f / std::sqrt( std::max( n, 1e-20f ) ); for ( int c = 0; c < C; c++ ) d[ c ] *= n; float T[ 16 ]; for ( int i = 0; i < 16; i++ ) { float t = 0; for ( int c = 0; c < C; c++ ) t += ( P[ ch[ c ] ][ i ] - m[ c ] ) * d[ c ]; T[ i ] = t; }
	lo = hi = T[ 0 ]; for ( int i = 1; i < 16; i++ ) { lo = std::min( lo, T[ i ] ); hi = std::max( hi, T[ i ] ); }
}
static inline int cl( float x, int m ) { const int v = (int) ( x + .5f ); return v < 0 ? 0 : v > m ? m : v; }
template<int C, int N> static inline float fit( const float P[ 4 ][ 16 ], const int* ch, const int E[ 2 ][ 4 ], const int* W, uint8_t* I ) {  // nearest step for each point, and what is lost
	float a[ 4 ], b[ 4 ], n = 0; for ( int c = 0; c < C; c++ ) { a[ c ] = E[ 0 ][ c ]; b[ c ] = E[ 1 ][ c ] - a[ c ]; n += b[ c ] * b[ c ]; } const float k = n > 0 ? 1.f / n : 0.f; float T[ 16 ], err = 0; for ( int i = 0; i < 16; i++ ) { float t = 0; for ( int c = 0; c < C; c++ ) t += ( P[ ch[ c ] ][ i ] - a[ c ] ) * b[ c ]; T[ i ] = t * k; }
	for ( int i = 0; i < 16; i++ ) { const int q = cl( T[ i ] * ( N - 1 ), N - 1 ); I[ i ] = (uint8_t) q; const float w = W[ q ] * ( 1.f / 64 ); for ( int c = 0; c < C; c++ ) { const float e = a[ c ] + b[ c ] * w - P[ ch[ c ] ][ i ]; err += e * e; } } return err;
}
static inline void block( const float P[ 4 ][ 16 ], const float* weigh, uint8_t* out ) {
	static const int all[ 4 ] = { 0, 1, 2, 3 }; float m[ 4 ], d[ 4 ], lo, hi; Bits b; uint8_t I[ 16 ];
	// kind 6: 7 bits a channel and one shared lowest bit for each end
	line<4>( P, all, m, d, lo, hi ); int E[ 2 ][ 4 ], Q[ 2 ][ 4 ], pb[ 2 ]; const float in_ = ( hi - lo ) * .02f; lo += in_; hi -= in_;
	for ( int e = 0; e < 2; e++ ) { float best = 1e30f; for ( int p = 0; p < 2; p++ ) { int q[ 4 ]; float er = 0; for ( int c = 0; c < 4; c++ ) { const float v = m[ c ] + d[ c ] * ( e ? hi : lo ); q[ c ] = cl( ( v - p ) * .5f, 127 ); const float x = q[ c ] * 2 + p - v; er += x * x; } if ( er < best ) { best = er; pb[ e ] = p; for ( int c = 0; c < 4; c++ ) { Q[ e ][ c ] = q[ c ]; E[ e ][ c ] = q[ c ] * 2 + p; } } } }
	float e6 = fit<4, 16>( P, all, E, W4, I );
	// kind 5: whichever channel goes its own way travels alone
	float e5 = 1e30f; int rot = 0; uint8_t J[ 16 ], K[ 16 ]; int F[ 2 ][ 4 ], G[ 2 ][ 4 ];
	if ( e6 > 48.f ) for ( int r = 0; r < 4; r++ ) {
		int ch[ 4 ] = { 0, 1, 2, 3 }; if ( r ) std::swap( ch[ r - 1 ], ch[ 3 ] ); float s0 = P[ ch[ 3 ] ][ 0 ], s1 = s0; for ( int i = 1; i < 16; i++ ) { s0 = std::min( s0, P[ ch[ 3 ] ][ i ] ); s1 = std::max( s1, P[ ch[ 3 ] ][ i ] ); } if ( s1 - s0 < 6.f ) continue;
		float m3[ 4 ], d3[ 4 ], l3, h3; line<3>( P, ch, m3, d3, l3, h3 ); const float t3 = ( h3 - l3 ) * .06f, ts = ( s1 - s0 ) * .06f; int A[ 2 ][ 4 ], B[ 2 ][ 4 ]; for ( int e = 0; e < 2; e++ ) { for ( int c = 0; c < 3; c++ ) { const int q = cl( ( m3[ c ] + d3[ c ] * ( e ? h3 - t3 : l3 + t3 ) ) * ( 127.f / 255 ), 127 ); A[ e ][ c ] = q; B[ e ][ c ] = q << 1 | q >> 6; } A[ e ][ 3 ] = B[ e ][ 3 ] = cl( e ? s1 - ts : s0 + ts, 255 ); }
		uint8_t j[ 16 ], k[ 16 ]; int S[ 2 ][ 4 ] = { { B[ 0 ][ 3 ] }, { B[ 1 ][ 3 ] } }; const float er = fit<3, 4>( P, ch, B, W2, j ) + fit<1, 4>( P, ch + 3, S, W2, k ); if ( er < e5 ) { e5 = er; rot = r; memcpy( J, j, 16 ); memcpy( K, k, 16 ); memcpy( F, A, sizeof F ); } }
	if ( e6 <= e5 ) { if ( I[ 0 ] & 8 ) { for ( int c = 0; c < 4; c++ ) std::swap( Q[ 0 ][ c ], Q[ 1 ][ c ] ); std::swap( pb[ 0 ], pb[ 1 ] ); for ( int i = 0; i < 16; i++ ) I[ i ] = 15 - I[ i ]; } b.put( 64, 7 ); for ( int c = 0; c < 4; c++ ) { b.put( Q[ 0 ][ c ], 7 ); b.put( Q[ 1 ][ c ], 7 ); } b.put( pb[ 0 ], 1 ); b.put( pb[ 1 ], 1 ); b.put( I[ 0 ], 3 ); for ( int i = 1; i < 16; i++ ) b.put( I[ i ], 4 ); }
	else { if ( J[ 0 ] & 2 ) { for ( int c = 0; c < 3; c++ ) std::swap( F[ 0 ][ c ], F[ 1 ][ c ] ); for ( int i = 0; i < 16; i++ ) J[ i ] = 3 - J[ i ]; } if ( K[ 0 ] & 2 ) { std::swap( F[ 0 ][ 3 ], F[ 1 ][ 3 ] ); for ( int i = 0; i < 16; i++ ) K[ i ] = 3 - K[ i ]; }
		b.put( 32, 6 ); b.put( rot, 2 ); for ( int c = 0; c < 3; c++ ) { b.put( F[ 0 ][ c ], 7 ); b.put( F[ 1 ][ c ], 7 ); } b.put( F[ 0 ][ 3 ], 8 ); b.put( F[ 1 ][ 3 ], 8 ); b.put( J[ 0 ], 1 ); for ( int i = 1; i < 16; i++ ) b.put( J[ i ], 2 ); b.put( K[ 0 ], 1 ); for ( int i = 1; i < 16; i++ ) b.put( K[ i ], 2 ); }
	memcpy( out, b.v, 16 ); (void) G; (void) weigh;
}
static void level( const uint8_t* px, int w, int h, uint8_t* out ) {
	const int bw = std::max( 1, w / 4 ), bh = std::max( 1, h / 4 ); for ( int y = 0; y < bh; y++ ) for ( int x = 0; x < bw; x++ ) { alignas( 16 ) float P[ 4 ][ 16 ]; for ( int j = 0; j < 4; j++ ) for ( int i = 0; i < 4; i++ ) { const uint8_t* s = px + ( (size_t) std::min( y * 4 + j, h - 1 ) * w + std::min( x * 4 + i, w - 1 ) ) * 4; for ( int c = 0; c < 4; c++ ) P[ c ][ j * 4 + i ] = s[ c ]; } block( P, nullptr, out + ( (size_t) y * bw + x ) * 16 ); }
}
// half the size: light adds up as light, slopes as slopes; bumps too small to see any more turn into roughness
static std::vector<uint8_t> half( const uint8_t* px, int w, int h, bool slopes ) {
	const int W = std::max( 1, w / 2 ), H = std::max( 1, h / 2 ); std::vector<uint8_t> R( (size_t) W * H * 4 ); for ( int y = 0; y < H; y++ ) for ( int x = 0; x < W; x++ ) {
		const uint8_t *a = px + ( (size_t) std::min( y * 2, h - 1 ) * w + std::min( x * 2, w - 1 ) ) * 4, *b = a + ( w > 1 ? 4 : 0 ), *c = a + ( h > 1 ? (size_t) w * 4 : 0 ), *d = c + ( w > 1 ? 4 : 0 ); uint8_t* o = &R[ ( (size_t) y * W + x ) * 4 ];
		if ( slopes ) { for ( int k = 0; k < 2; k++ ) o[ k ] = ( a[ k ] + b[ k ] + c[ k ] + d[ k ] + 2 ) >> 2; float v = 0; for ( int k = 0; k < 2; k++ ) for ( const uint8_t* q : { a, b, c, d } ) { const float e = ( q[ k ] - o[ k ] ) / 127.5f; v += e * e; } v *= .25f; const float r = ( a[ 2 ] + b[ 2 ] + c[ 2 ] + d[ 2 ] ) / 1020.f, s = std::sqrt( std::sqrt( std::min( r * r * r * r + v * .5f, 1.f ) ) ); o[ 2 ] = (uint8_t) ( s * 255 + .5f ); }
		else for ( int k = 0; k < 3; k++ ) o[ k ] = (uint8_t) ( std::sqrt( ( a[ k ] * a[ k ] + b[ k ] * b[ k ] + c[ k ] * c[ k ] + d[ k ] * d[ k ] ) * .25f ) + .5f ); o[ 3 ] = ( a[ 3 ] + b[ 3 ] + c[ 3 ] + d[ 3 ] + 2 ) >> 2; }
	return R;
}
static size_t room( int w, int h ) { size_t n = 0; for ( ;; ) { n += (size_t) std::max( 1, w / 4 ) * std::max( 1, h / 4 ) * 16; if ( w == 1 && h == 1 ) return n; w = std::max( 1, w / 2 ); h = std::max( 1, h / 2 ); } }
static void pack( const uint8_t* px, int w, int h, bool slopes, uint8_t* out ) { std::vector<uint8_t> cur; const uint8_t* p = px; for ( ;; ) { level( p, w, h, out ); out += (size_t) std::max( 1, w / 4 ) * std::max( 1, h / 4 ) * 16; if ( w == 1 && h == 1 ) return; std::vector<uint8_t> nx = half( p, w, h, slopes ); cur.swap( nx ); p = cur.data(); w = std::max( 1, w / 2 ); h = std::max( 1, h / 2 ); } }
}
