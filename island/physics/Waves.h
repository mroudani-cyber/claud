// Moving water and moving grass, as fields. No engine in here: island/physics/waves_test.cpp proves each part.
//  Ocean  a sea from its measured spectrum (JONSWAP with spreading, plus old swell), three tiles of different size, by FFT
//  Pool   the water round the player: true deep-water dispersion (waves of a metre outrun waves of a hand), bodies that push it aside, currents, foam
//  Meadow every stalk round the player as a damped spring that is pushed, hit by blasts, stays trodden for a while and gets up again
//  Shore  how far each place is from the coast line
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <random>
#include <vector>
namespace waves {
constexpr float TAU_ = 6.28318530718f, G_ = 9.81f;
inline uint16_t half( float v ) { v = v > 60000.f ? 60000.f : v < -60000.f ? -60000.f : v; uint32_t b; memcpy( &b, &v, 4 ); const uint32_t e = b & 0x7fffffffu, m = e < 0x38800000u ? 0u : ( e - 0x38000000u ) >> 13; return (uint16_t) ( ( ( b >> 16 ) & 0x8000u ) | m ); }

struct Fft {  // N x N, radix 2, whole rows at a time so the compiler can use the wide registers
	enum { N = 128, NN = N * N }; float wr[ N ], wi[ N ]; std::vector<float> tr, ti;
	Fft() : tr( NN ), ti( NN ) { for ( int i = 0; i < N; i++ ) { wr[ i ] = std::cos( TAU_ * i / N ); wi[ i ] = std::sin( TAU_ * i / N ); } }
	void pass( float* re, float* im ) {
		float *ar = re, *ai = im, *br = tr.data(), *bi = ti.data();
		for ( int n = N, s = 1; n > 1; n /= 2, s *= 2 ) {
			const int m = n / 2;
			for ( int p = 0; p < m; p++ ) { const float c = wr[ p * s ], d = wi[ p * s ];
				for ( int q = 0; q < s; q++ ) { const float *xr = ar + ( q + s * p ) * N, *xi = ai + ( q + s * p ) * N, *yr = ar + ( q + s * ( p + m ) ) * N, *yi = ai + ( q + s * ( p + m ) ) * N; float *ur = br + ( q + s * 2 * p ) * N, *ui = bi + ( q + s * 2 * p ) * N, *vr = br + ( q + s * ( 2 * p + 1 ) ) * N, *vi = bi + ( q + s * ( 2 * p + 1 ) ) * N;
#pragma GCC ivdep
					for ( int i = 0; i < N; i++ ) { const float r = xr[ i ] - yr[ i ], j = xi[ i ] - yi[ i ]; ur[ i ] = xr[ i ] + yr[ i ]; ui[ i ] = xi[ i ] + yi[ i ]; vr[ i ] = r * c - j * d; vi[ i ] = r * d + j * c; } } }
			std::swap( ar, br ); std::swap( ai, bi );
		}
		if ( ar != re ) { memcpy( re, ar, NN * 4 ); memcpy( im, ai, NN * 4 ); }
	}
	static void turn( float* a ) { for ( int J = 0; J < N; J += 16 ) for ( int I = J; I < N; I += 16 ) for ( int j = J; j < J + 16; j++ ) for ( int i = I == J ? j + 1 : I; i < I + 16; i++ ) std::swap( a[ j * N + i ], a[ i * N + j ] ); }
	void inverse( float* re, float* im ) { pass( re, im ); turn( re ); turn( im ); pass( re, im ); turn( re ); turn( im ); }
};

struct Ocean {
	enum { N = Fft::N, NN = Fft::NN, C = 3, LEVELS = 8, TEXELS = 21845 };
	struct Tile { float len, rot, kmin, kmax; std::vector<float> gr, gi, kx, kz, ik, w, ph, ar, ai, h0r, h0i, foam; std::vector<float> h, dx, dz; };  // tile width m, its turn, the band of waves it carries
	Tile t[ C ]; Fft fft; float wind = -1, dir = 0, hs = 0, peak = 0, swell = 0, chop = 1.15f; std::vector<uint16_t> a[ C ], b[ C ]; std::vector<float> F[ 8 ], mip;
	Ocean() {
		const float L[ C ] = { 173.f, 31.f, 5.7f }, R[ C ] = { 0.f, .62f, -.95f }; std::mt19937 g( 4711 ); std::normal_distribution<float> n( 0, 1 );
		for ( auto& f : F ) f.resize( NN );
		mip.resize( TEXELS * 4 );
		for ( int c = 0; c < C; c++ ) {
			Tile& q = t[ c ]; q.len = L[ c ]; q.rot = R[ c ]; q.kmin = c ? TAU_ / L[ c ] * 3.6f : 0; q.kmax = c < C - 1 ? TAU_ / L[ c + 1 ] * 3.6f : 1e9f;
			for ( auto* v : { &q.gr, &q.gi, &q.kx, &q.kz, &q.ik, &q.w, &q.ph, &q.ar, &q.ai, &q.h0r, &q.h0i, &q.foam, &q.h, &q.dx, &q.dz } ) v->assign( NN, 0.f );
			a[ c ].assign( TEXELS * 4, 0 ); b[ c ].assign( TEXELS * 4, 0 );
			for ( int j = 0; j < N; j++ ) for ( int i = 0; i < N; i++ ) { const int o = j * N + i; const float x = TAU_ / q.len * ( i < N / 2 ? i : i - N ), z = TAU_ / q.len * ( j < N / 2 ? j : j - N ), k = std::hypot( x, z ); q.gr[ o ] = n( g ); q.gi[ o ] = n( g ); q.kx[ o ] = x; q.kz[ o ] = z; q.ik[ o ] = k > 1e-6f ? 1 / k : 0; q.w[ o ] = std::sqrt( G_ * k + 7.4e-5f * k * k * k ); }
		}
	}
	// energy per square of wave number at (kx, kz): the wind sea, and swell that came from far away
	float energy( float kx, float kz ) const {
		const float k = std::hypot( kx, kz ), w = std::sqrt( G_ * k ), wp = std::sqrt( G_ * TAU_ / std::max( peak, .5f ) ), r = w / wp, th = std::atan2( kz, kx ) - dir, sg = r < 1 ? .07f : .09f;
		const float S = .0081f * G_ * G_ / ( w * w * w * w * w ) * std::exp( -1.25f / ( r * r * r * r ) ) * std::pow( 3.3f, std::exp( -.5f * ( r - 1 ) * ( r - 1 ) / ( sg * sg ) ) );
		const float s = r < 1 ? 12 * std::pow( r, 4.f ) + 1.5f : std::max( 2.2f, 12 * std::pow( r, -1.5f ) ), c = std::max( std::cos( th * .5f ), 0.f ), D = std::pow( c, 2 * s ) * std::sqrt( ( s + .5f ) / 3.14159f ) * .55f + .010f;  // spreads more the shorter the wave; a little always runs back
		return S * D * .5f * std::sqrt( G_ / k ) / k * std::exp( -k * k * 2e-5f );
	}
	void set( float u, float direction, float height, float length, float swell_ ) {
		wind = u; dir = direction; hs = height; peak = length; swell = swell_; double m = 0, ms = 0; const float ks = TAU_ / 62.f, sd = 2.4f;  // swell keeps its own direction
		std::vector<float> E[ C ], W[ C ];
		for ( int c = 0; c < C; c++ ) { Tile& q = t[ c ]; const float dk = TAU_ / q.len; E[ c ].assign( NN, 0 ); W[ c ].assign( NN, 0 ); const float cr = std::cos( q.rot ), sr = std::sin( q.rot );
			for ( int o = 0; o < NN; o++ ) { if ( q.ik[ o ] <= 0 || o % N == N / 2 || o / N == N / 2 ) continue; const float k = 1 / q.ik[ o ]; if ( k < q.kmin || k >= q.kmax ) continue; const float X = q.kx[ o ] * cr + q.kz[ o ] * sr, Z = -q.kx[ o ] * sr + q.kz[ o ] * cr;
				E[ c ][ o ] = energy( X, Z ) * dk * dk; m += E[ c ][ o ]; const float a_ = std::remainder( std::atan2( Z, X ) - sd, TAU_ ), e = std::exp( -.5f * ( k - ks ) * ( k - ks ) / ( .028f * .028f ) - a_ * a_ * 9 ); W[ c ][ o ] = e; ms += e; } }
		const double want = std::pow( hs * .25, 2 ), g = m > 0 ? want / m : 0, gs = ms > 0 ? std::pow( swell * .25, 2 ) / ms : 0;
		for ( int c = 0; c < C; c++ ) for ( int o = 0; o < NN; o++ ) { const float A = (float) std::sqrt( .25 * ( E[ c ][ o ] * g + W[ c ][ o ] * gs ) ); t[ c ].ar[ o ] = A * t[ c ].gr[ o ]; t[ c ].ai[ o ] = A * t[ c ].gi[ o ]; }
	}
	static void sincos( const float* p, float* s, float* c ) { for ( int o = 0; o < NN; o++ ) { const float x = p[ o ], q = x * x; s[ o ] = x * ( .99999660f + q * ( -.16664824f + q * ( .00830629f + q * ( -.00018363f + q * 1.9e-6f ) ) ) ); const float y = ( x < 0 ? -x : x ) - 1.57079633f, r = y * y; c[ o ] = -y * ( .99999660f + r * ( -.16664824f + r * ( .00830629f - r * .00018363f ) ) ); } }
	void step( float dt ) {
		dt = std::min( dt, .2f );
		for ( int c = 0; c < C; c++ ) {
			Tile& q = t[ c ]; float *P = q.ph.data(), *S = F[ 0 ].data(), *K = F[ 1 ].data(); const float* w = q.w.data();
			for ( int o = 0; o < NN; o++ ) { float p = P[ o ] + w[ o ] * dt; p -= TAU_ * std::floor( p / TAU_ + .5f ); P[ o ] = p; }
			sincos( P, S, K ); float *hr = q.h0r.data(), *hi = q.h0i.data();
			for ( int j = 0; j < N; j++ ) for ( int i = 0; i < N; i++ ) { const int o = j * N + i, m = ( ( N - j ) % N ) * N + ( N - i ) % N; const float a_ = q.ar[ o ], b_ = q.ai[ o ], e = q.ar[ m ], f = -q.ai[ m ], s = S[ o ], k = K[ o ]; hr[ o ] = a_ * k + b_ * s + e * k - f * s; hi[ o ] = b_ * k - a_ * s + f * k + e * s; }  // travels along k
			float *r1 = F[ 0 ].data(), *i1 = F[ 1 ].data(), *r2 = F[ 2 ].data(), *i2 = F[ 3 ].data(), *r3 = F[ 4 ].data(), *i3 = F[ 5 ].data(), *r4 = F[ 6 ].data(), *i4 = F[ 7 ].data(); const float *kx = q.kx.data(), *kz = q.kz.data(), *ik = q.ik.data();
			for ( int o = 0; o < NN; o++ ) { const float R = hr[ o ], I = hi[ o ], x = kx[ o ], z = kz[ o ], u = ik[ o ];
				const float g1 = 1 - x * u, g3 = z - x * x * u, g4 = -z * z * u, y4 = -x * z * u, zu = z * u; r1[ o ] = R * g1; i1[ o ] = I * g1;  // h + i Dx
				r2[ o ] = -I * zu - R * x; i2[ o ] = R * zu - I * x;  // Dz + i Sx
				r3[ o ] = -I * g3; i3[ o ] = R * g3;  // Sz + i Dxx
				r4[ o ] = R * g4 - I * y4; i4[ o ] = I * g4 + R * y4; }  // Dzz + i Dxz
			fft.inverse( r1, i1 ); fft.inverse( r2, i2 ); fft.inverse( r3, i3 ); fft.inverse( r4, i4 );
			const float L = chop, cr = std::cos( q.rot ), sr = std::sin( q.rot ), keep = std::exp( -dt * ( c == 0 ? .22f : c == 1 ? .55f : 1.2f ) ), jt = c == 0 ? .76f : c == 1 ? .74f : .66f; float *A = mip.data();
			for ( int o = 0; o < NN; o++ ) { const float J = ( 1 + L * i3[ o ] ) * ( 1 + L * r4[ o ] ) - L * L * i4[ o ] * i4[ o ]; float f = q.foam[ o ] * keep; const float add = ( jt - J ) * 5.f; f = add > f ? add : f; q.foam[ o ] = f > 1 ? 1 : f; const float X = i1[ o ] * L, Z = r2[ o ] * L; q.h[ o ] = r1[ o ]; q.dx[ o ] = X * cr + Z * sr; q.dz[ o ] = -X * sr + Z * cr; }
			for ( int o = 0; o < NN; o++ ) { A[ o * 4 ] = q.dx[ o ]; A[ o * 4 + 1 ] = q.h[ o ]; A[ o * 4 + 2 ] = q.dz[ o ]; A[ o * 4 + 3 ] = q.foam[ o ]; } pack( a[ c ] );
			for ( int o = 0; o < NN; o++ ) { const float x = i2[ o ] / std::max( 1 + L * i3[ o ], .45f ), z = r3[ o ] / std::max( 1 + L * r4[ o ], .45f ); A[ o * 4 ] = x * cr + z * sr; A[ o * 4 + 1 ] = -x * sr + z * cr; A[ o * 4 + 2 ] = x * x + z * z; A[ o * 4 + 3 ] = i3[ o ] + r4[ o ]; } pack( b[ c ] );
		}
	}
	void pack( std::vector<uint16_t>& out ) {  // smaller and smaller copies, so far water is calm by averaging and not by luck
		float* A = mip.data(); int o = 0; for ( int n = N; n > 1; n /= 2 ) { const int p = o + n * n, m = n / 2; const float* s = A + o * 4; float* d = A + p * 4; for ( int j = 0; j < m; j++ ) for ( int i = 0; i < m; i++ ) for ( int k = 0; k < 4; k++ ) d[ ( j * m + i ) * 4 + k ] = .25f * ( s[ ( j * 2 * n + i * 2 ) * 4 + k ] + s[ ( j * 2 * n + i * 2 + 1 ) * 4 + k ] + s[ ( ( j * 2 + 1 ) * n + i * 2 ) * 4 + k ] + s[ ( ( j * 2 + 1 ) * n + i * 2 + 1 ) * 4 + k ] ); o = p; }
		uint16_t* w = out.data(); for ( int i = 0; i < TEXELS * 4; i++ ) w[ i ] = half( A[ i ] );
	}
	void read( float x, float z, const float s[ C ], float& X, float& H, float& Z ) const {
		X = H = Z = 0; for ( int c = 0; c < C; c++ ) { if ( s[ c ] <= 0 ) continue; const Tile& q = t[ c ]; const float cr = std::cos( q.rot ), sr = std::sin( q.rot ); float u = ( x * cr - z * sr ) / q.len * N - .5f, v = ( x * sr + z * cr ) / q.len * N - .5f; const float fu = std::floor( u ), fv = std::floor( v ); u -= fu; v -= fv; const int i = ( (int) fu ) & ( N - 1 ), j = ( (int) fv ) & ( N - 1 ), i1 = ( i + 1 ) & ( N - 1 ), j1 = ( j + 1 ) & ( N - 1 );
			auto g = [ & ]( const std::vector<float>& f ) { return ( f[ j * N + i ] * ( 1 - u ) + f[ j * N + i1 ] * u ) * ( 1 - v ) + ( f[ j1 * N + i ] * ( 1 - u ) + f[ j1 * N + i1 ] * u ) * v; }; X += g( q.dx ) * s[ c ]; H += g( q.h ) * s[ c ]; Z += g( q.dz ) * s[ c ]; }
	}
	float height( float x, float z, const float s[ C ] ) const { float px = x, pz = z, X, H, Z; for ( int i = 0; i < 3; i++ ) { read( px, pz, s, X, H, Z ); px = x - X; pz = z - Z; } read( px, pz, s, X, H, Z ); return H; }
};

struct Body { int id; float x, z, r, sub, vx, vz; };  // a leg, a trunk, a hull: radius, how deep it reaches below the surface

struct Pool {
	int n; float dx, ox = 0, oz = 0, left = 0; std::vector<float> h, p, foam, d, fx, fz, a, b, pad; std::vector<Body> was; std::vector<uint16_t> out; std::mt19937 rng{ 99 };
	Pool( int n, float dx ) : n( n ), dx( dx ), h( n * n ), p( n * n ), foam( n * n ), d( n * n, 1.f ), fx( n * n ), fz( n * n ), a( n * n ), b( n * n ), pad( ( n + 12 ) * ( n + 12 ) ), out( n * n * 4 ) {}
	float u() { return ( rng() & 0xffffff ) / 16777216.f; }
	void move( float x, float z ) {  // keep every ring where it is in the world
		const int si = (int) std::lround( ( x - ox ) / dx ), sj = (int) std::lround( ( z - oz ) / dx ); ox = x; oz = z; if ( ! si && ! sj ) return;
		for ( auto* f : { &h, &p, &foam } ) { std::fill( a.begin(), a.end(), 0.f ); for ( int j = 0; j < n; j++ ) { const int q = j + sj; if ( q < 0 || q >= n ) continue; const int i0 = std::max( 0, -si ), i1 = std::min( n, n - si ); if ( i1 > i0 ) memcpy( &a[ j * n + i0 ], &( *f )[ q * n + i0 + si ], ( i1 - i0 ) * 4 ); } f->swap( a ); }
	}
	void conv() {  // the square root of minus the Laplacian: what makes long waves run ahead of short ones
		static const float W[ 7 ][ 7 ] = { { 2.044240f, -.241707f, -.033006f, .002982f, -.005811f, -.000455f, -.003165f }, { -.241707f, -.137020f, -.011579f, .000975f, -.005664f, -.000077f, -.003380f }, { -.033006f, -.011579f, .004303f, -.004258f, -.004012f, .000580f, -.003549f }, { .002982f, .000975f, -.004258f, -.005059f, -.001016f, .000546f, -.003726f }, { -.005811f, -.005664f, -.004012f, -.001016f, -.000083f, -.000418f, -.003751f }, { -.000455f, -.000077f, .000580f, .000546f, -.000418f, .000174f, -.002684f }, { -.003165f, -.003380f, -.003549f, -.003726f, -.003751f, -.002684f, -.008131f } };
		const int m = n + 12; std::fill( pad.begin(), pad.end(), 0.f ); for ( int j = 0; j < n; j++ ) memcpy( &pad[ ( j + 6 ) * m + 6 ], &h[ j * n ], n * 4 );
		std::vector<float> row( m ); float* R = row.data();
		for ( int j = 0; j < n; j++ ) {
			float* o = &a[ j * n ]; std::fill( o, o + n, 0.f );
			for ( int q = 0; q < 7; q++ ) {
				const float *s = &pad[ ( j + 6 - q ) * m ], *t = &pad[ ( j + 6 + q ) * m ]; if ( q ) for ( int i = 0; i < m; i++ ) R[ i ] = s[ i ] + t[ i ]; else memcpy( R, s, m * 4 );
				const float* w = W[ q ]; for ( int i = 0; i < n; i++ ) { const float* c = R + i + 6; o[ i ] += w[ 0 ] * c[ 0 ] + w[ 1 ] * ( c[ -1 ] + c[ 1 ] ) + w[ 2 ] * ( c[ -2 ] + c[ 2 ] ) + w[ 3 ] * ( c[ -3 ] + c[ 3 ] ) + w[ 4 ] * ( c[ -4 ] + c[ 4 ] ) + w[ 5 ] * ( c[ -5 ] + c[ 5 ] ) + w[ 6 ] * ( c[ -6 ] + c[ 6 ] ); }
			}
		}
	}
	void press( const Body& q, float sign ) {  // the hollow a body makes; put in at the new place, taken out at the old one
		const float v2 = q.vx * q.vx + q.vz * q.vz, head = v2 / ( 2 * G_ ) * .55f, lim = q.r * .27f, deep = lim * ( 1 - std::exp( -head / lim ) ) * ( 1 - std::exp( -q.sub / std::max( q.r, .02f ) ) ),  // the pressure of water that meets it: v2/2g, and nothing for one that stands still
			  r = std::max( q.r * 1.25f, dx * 1.6f ), gx = ( q.x - ox ) / dx, gz = ( q.z - oz ) / dx, R = r / dx; const int i0 = std::max( 0, (int) ( gx - R ) ), i1 = std::min( n - 1, (int) ( gx + R + 1 ) ), j0 = std::max( 0, (int) ( gz - R ) ), j1 = std::min( n - 1, (int) ( gz + R + 1 ) );
		for ( int j = j0; j <= j1; j++ ) for ( int i = i0; i <= i1; i++ ) { const float e = ( ( i + .5f - gx ) * ( i + .5f - gx ) + ( j + .5f - gz ) * ( j + .5f - gz ) ) / ( R * R ); if ( e < 1 && d[ j * n + i ] > 0 ) { const float s = ( 1 - e ) * ( 1 - e ) * deep * sign; h[ j * n + i ] -= s; p[ j * n + i ] -= s; } }  // moved, not thrown: a hollow that also gives the water a push pumps itself up
	}
	void bodies( const std::vector<Body>& L, float dt ) {
		for ( const Body& q : L ) {
			if ( q.x < ox - 1 || q.z < oz - 1 || q.x > ox + n * dx + 1 || q.z > oz + n * dx + 1 ) continue;
			Body o = q; o.sub = 0; bool had = false; for ( auto& w : was ) if ( w.id == q.id ) { if ( std::hypot( w.x - q.x, w.z - q.z ) < 1.f ) o = w; had = true; w = q; break; }
			if ( ! had ) was.push_back( q );
			if ( o.sub <= 0 && q.sub <= 0 ) continue;
			press( o, -1 ); press( q, 1 );
			const float v = std::hypot( q.vx, q.vz ), k = std::min( ( v - .9f ) * .30f, .7f ) * std::min( q.sub / .12f, 1.f ) * std::min( q.r / .16f, 1.f ); if ( k <= 0 ) continue;  // fast legs drag air under: white water behind them
			const float gx = ( q.x - ox ) / dx, gz = ( q.z - oz ) / dx, R = q.r * 1.5f / dx + 1.2f; const int c = (int) R + 1; for ( int j = (int) gz - c; j <= (int) gz + c; j++ ) for ( int i = (int) gx - c; i <= (int) gx + c; i++ ) { if ( i < 0 || j < 0 || i >= n || j >= n ) continue; const float e = std::hypot( i + .5f - gx, j + .5f - gz ) / R; if ( e < 1 ) { float& f = foam[ j * n + i ]; f = std::max( f, std::min( .62f, f + k * ( 1 - e ) * dt * 5 * ( .4f + 1.2f * u() ) ) ); } }
		}
	}
	void hit( float x, float z, float radius, float depth, float churn ) {  // something fell in: a bowl with a rim, and the volume kept
		const float r = std::max( radius, 1.25f * dx ), A = std::min( depth * std::pow( radius / r, 2.f ), .45f ), gx = ( x - ox ) / dx, gz = ( z - oz ) / dx, R = 3 * r / dx; if ( gx < 1 || gz < 1 || gx > n - 1 || gz > n - 1 ) return;
		const int c = (int) R + 1; float sum = 0, w = 0; const int j0 = std::max( 0, (int) gz - c ), j1 = std::min( n - 1, (int) gz + c ), i0 = std::max( 0, (int) gx - c ), i1 = std::min( n - 1, (int) gx + c );
		for ( int k = 0; k < 2; k++ ) for ( int j = j0; j <= j1; j++ ) for ( int i = i0; i <= i1; i++ ) { const int o = j * n + i; if ( d[ o ] <= 0 ) continue; const float e = ( ( i + .5f - gx ) * ( i + .5f - gx ) + ( j + .5f - gz ) * ( j + .5f - gz ) ) * dx * dx / ( r * r ), g = std::exp( -e ); if ( ! k ) { const float s = -A * ( 1 - e ) * g; h[ o ] += s; p[ o ] += s; sum += s; w += g; foam[ o ] = std::min( 1.f, foam[ o ] + churn * g ); } else if ( w > 0 ) { h[ o ] -= sum * g / w; p[ o ] -= sum * g / w; } }
	}
	void drift( float dt ) {  // a river carries its rings and its foam along
		for ( auto* f : { &h, &p, &foam } ) { memcpy( a.data(), f->data(), n * n * 4 ); for ( int j = 2; j < n - 3; j++ ) for ( int i = 2; i < n - 3; i++ ) { const int o = j * n + i; const float X = fx[ o ], Z = fz[ o ]; if ( X * X + Z * Z < .0036f ) continue; const float gx = std::min( std::max( i - X * dt / dx, 1.f ), n - 3.f ), gz = std::min( std::max( j - Z * dt / dx, 1.f ), n - 3.f ); const int q = (int) gx, r = (int) gz; const float s = gx - q, t = gz - r; auto cub = [ ]( float A, float B, float C, float D, float s ) { return B + .5f * s * ( C - A + s * ( 2 * A - 5 * B + 4 * C - D + s * ( 3 * ( B - C ) + D - A ) ) ); }; float c[ 4 ]; for ( int y = 0; y < 4; y++ ) { const float* e = &a[ ( r - 1 + y ) * n + q - 1 ]; c[ y ] = cub( e[ 0 ], e[ 1 ], e[ 2 ], e[ 3 ], s ); } ( *f )[ o ] = cub( c[ 0 ], c[ 1 ], c[ 2 ], c[ 3 ], t ); } }
	}
	void step( float dt, const std::vector<Body>& L, float rain ) {
		dt = std::min( dt, .1f ); const int m = std::max( 1, (int) std::ceil( dt / .0167f ) ); const float s = dt / m; std::vector<Body> K = L;
		for ( int q = 0; q < m; q++ ) {
			for ( size_t i = 0; i < L.size(); i++ ) { K[ i ].x = L[ i ].x - L[ i ].vx * s * ( m - 1 - q ); K[ i ].z = L[ i ].z - L[ i ].vz * s * ( m - 1 - q ); } bodies( K, s );
			for ( float w = rain * 260 * s * 6; w > 0; w -= 1 ) if ( u() < w ) hit( ox + u() * n * dx, oz + u() * n * dx, .02f + .02f * u(), .05f, 0 );
			conv(); const float al = .28f * s, k0 = G_ / dx * s * s / ( 1 + al ), k1 = ( 2 - al ) / ( 1 + al ), k2 = 1 / ( 1 + al );
			for ( int j = 0; j < n; j++ ) { const int ej = std::min( j, n - 1 - j ); for ( int i = 0; i < n; i++ ) { const int o = j * n + i, e = std::min( ej, std::min( i, n - 1 - i ) ); const float D = d[ o ]; if ( D <= 0 ) { b[ o ] = 0; h[ o ] = 0; continue; }
				const float sh = 7 * D, th = sh > 3 ? 1.f : sh / ( 1 + .34f * sh ); float v = h[ o ] * k1 - p[ o ] * k2 - a[ o ] * k0 * std::min( th, 1.f ); if ( e < 10 ) v *= .80f + .02f * e;
				const float cap = std::min( .42f, .15f + D * .6f ), g = v < 0 ? -v : v; if ( g > cap * .6f ) { const float c = cap * .6f + ( cap * .4f ) * std::tanh( ( g - cap * .6f ) / ( cap * .4f ) ); v = v < 0 ? -c : c; }
				const float bend = a[ o ] < 0 ? 0 : a[ o ]; if ( bend > .16f ) foam[ o ] = std::min( 1.f, foam[ o ] + ( bend - .16f ) * s * 20 );  // a crest that leans too far breaks
				b[ o ] = v; } }
			p.swap( h ); h.swap( b );
			// surface tension and grit: take the grid's own noise out
			for ( int j = 1; j < n - 1; j++ ) for ( int i = 1; i < n - 1; i++ ) { const int o = j * n + i; b[ o ] = .25f * ( h[ o - 1 ] + h[ o + 1 ] + h[ o - n ] + h[ o + n ] ) - h[ o ]; } for ( int j = 1; j < n - 1; j++ ) for ( int i = 1; i < n - 1; i++ ) { const int o = j * n + i; if ( d[ o ] > 0 ) h[ o ] += b[ o ] * .012f; }
			const float ff = std::exp( -.85f * s ); for ( auto& f : foam ) f *= ff;
		}
		drift( dt ); left += dt;
		if ( left > .05f ) { left = 0; for ( int j = 1; j < n - 1; j++ ) for ( int i = 1; i < n - 1; i++ ) { const int o = j * n + i; b[ o ] = .25f * ( foam[ o - 1 ] + foam[ o + 1 ] + foam[ o - n ] + foam[ o + n ] ); } for ( int j = 1; j < n - 1; j++ ) for ( int i = 1; i < n - 1; i++ ) { const int o = j * n + i; foam[ o ] += ( b[ o ] - foam[ o ] ) * .06f; } }
		const float q = .5f / dx; for ( int j = 0; j < n; j++ ) for ( int i = 0; i < n; i++ ) { const int c = j * n + i, l = i ? c - 1 : c, r = i < n - 1 ? c + 1 : c, t = j ? c - n : c, w = j < n - 1 ? c + n : c; out[ c * 4 ] = half( h[ c ] ); out[ c * 4 + 1 ] = half( ( h[ r ] - h[ l ] ) * q ); out[ c * 4 + 2 ] = half( ( h[ w ] - h[ t ] ) * q ); out[ c * 4 + 3 ] = half( foam[ c ] ); }
	}
	float at( float x, float z ) const { const float gx = ( x - ox ) / dx - .5f, gz = ( z - oz ) / dx - .5f; if ( gx < 0 || gz < 0 || gx >= n - 1 || gz >= n - 1 ) return 0; const int i = (int) gx, j = (int) gz; const float u = gx - i, v = gz - j; const float* q = &h[ j * n + i ]; return ( q[ 0 ] * ( 1 - u ) + q[ 1 ] * u ) * ( 1 - v ) + ( q[ n ] * ( 1 - u ) + q[ n + 1 ] * u ) * v; }
	double energy() const { double e = 0; for ( size_t i = 0; i < h.size(); i++ ) e += h[ i ] * h[ i ]; return e; }
};

struct Meadow {  // wraps round like a treadmill; index = world cell mod n
	int n; float dx, cx = 1e9f, cz = 1e9f; std::vector<float> bx, bz, vx, vz, px, pz; std::vector<uint16_t> out;
	Meadow( int n, float dx ) : n( n ), dx( dx ), bx( n * n ), bz( n * n ), vx( n * n ), vz( n * n ), px( n * n ), pz( n * n ), out( n * n * 4 ) {}
	int wrap( int a ) const { return ( ( a % n ) + n ) % n; }
	void centre( float x, float z ) {
		const int ci = (int) std::floor( x / dx ), cj = (int) std::floor( z / dx ), oi = (int) std::floor( cx / dx ), oj = (int) std::floor( cz / dx ), H = n / 2; const bool jump = ! ( std::fabs( x - cx ) < ( n - 2 ) * dx && std::fabs( z - cz ) < ( n - 2 ) * dx );
		auto clear = [ & ]( int i, int j ) { const int o = wrap( j ) * n + wrap( i ); bx[ o ] = bz[ o ] = vx[ o ] = vz[ o ] = px[ o ] = pz[ o ] = 0; };
		if ( jump ) for ( auto* f : { &bx, &bz, &vx, &vz, &px, &pz } ) std::fill( f->begin(), f->end(), 0.f );
		else { for ( int d = std::min( ci, oi ); d < std::max( ci, oi ); d++ ) for ( int j = 0; j < n; j++ ) clear( d + H, j ); for ( int d = std::min( cj, oj ); d < std::max( cj, oj ); d++ ) for ( int i = 0; i < n; i++ ) clear( i, d + H ); }
		cx = x; cz = z;
	}
	bool in( float x, float z, float r ) const { return std::fabs( x - cx ) < n * dx * .5f - r - dx && std::fabs( z - cz ) < n * dx * .5f - r - dx; }
	template<class T> void disc( float x, float z, float r, T f ) { if ( ! in( x, z, std::min( r, n * dx * .3f ) ) ) return; const int i0 = (int) std::floor( ( x - r ) / dx ), i1 = (int) std::ceil( ( x + r ) / dx ), j0 = (int) std::floor( ( z - r ) / dx ), j1 = (int) std::ceil( ( z + r ) / dx ); for ( int j = j0; j <= j1; j++ ) for ( int i = i0; i <= i1; i++ ) { const float X = ( i + .5f ) * dx, Z = ( j + .5f ) * dx, l = std::hypot( X - x, Z - z ); if ( l < r && std::fabs( X - cx ) < n * dx * .5f && std::fabs( Z - cz ) < n * dx * .5f ) f( wrap( j ) * n + wrap( i ), ( X - x ) / std::max( l, .02f ), ( Z - z ) / std::max( l, .02f ), l / r ); } }
	void body( float x, float z, float r, float ux, float uz, float weight ) {  // legs part the stalks and lay some of them down
		const float v = std::hypot( ux, uz ), k = 1 / std::max( v, 1.f ); disc( x, z, r, [ & ]( int o, float X, float Z, float q ) { const float f = ( 1 - q * q ), s = f * 1.9f; const float tx = ( X * .8f + ux * k * .55f ) * s, tz = ( Z * .8f + uz * k * .55f ) * s; const float w = std::min( 1.f, f * 1.8f ); vx[ o ] += ( tx - bx[ o ] ) * w * 6; vz[ o ] += ( tz - bz[ o ] ) * w * 6; bx[ o ] += ( tx - bx[ o ] ) * w * .5f; bz[ o ] += ( tz - bz[ o ] ) * w * .5f; if ( q < .85f ) { const float hold = std::min( 1.f, weight * 1.6f ) * std::min( 1.f, ( .85f - q ) * 2.5f ), lx = X * .7f + ux * k * 1.25f, lz = Z * .7f + uz * k * 1.25f; if ( v > .3f ) { px[ o ] += ( lx - px[ o ] ) * hold; pz[ o ] += ( lz - pz[ o ] ) * hold; } } } );
	}
	void blast( float x, float z, float r, float power, float ux, float uz ) { disc( x, z, r, [ & ]( int o, float X, float Z, float q ) { const float f = ( 1 - q ) * power; vx[ o ] += X * f + ux * f; vz[ o ] += Z * f + uz * f; } ); }
	void step( float dt, float rise ) {
		dt = std::min( dt, .1f ); const int m = std::max( 1, (int) std::ceil( dt / .02f ) ); const float s = dt / m, K = 74, c = std::exp( -3.1f * s ), r = std::exp( -rise * s );
		for ( int q = 0; q < m; q++ ) for ( int o = 0; o < n * n; o++ ) { px[ o ] *= r; pz[ o ] *= r; vx[ o ] = ( vx[ o ] - K * ( bx[ o ] - px[ o ] ) * s ) * c; vz[ o ] = ( vz[ o ] - K * ( bz[ o ] - pz[ o ] ) * s ) * c; float X = bx[ o ] + vx[ o ] * s, Z = bz[ o ] + vz[ o ] * s; const float l = X * X + Z * Z, g = l > 5.3f ? 2.3f / std::sqrt( l ) : 1.f; bx[ o ] = X * g; bz[ o ] = Z * g; }
		for ( int o = 0; o < n * n; o++ ) { out[ o * 4 ] = half( bx[ o ] ); out[ o * 4 + 1 ] = half( bz[ o ] ); out[ o * 4 + 2 ] = half( std::sqrt( px[ o ] * px[ o ] + pz[ o ] * pz[ o ] ) ); out[ o * 4 + 3 ] = half( std::fabs( vx[ o ] ) + std::fabs( vz[ o ] ) ); }
	}
};

// signed distance to the line where the ground meets the sea, m; the sea is positive. Smoothed, so breakers come in long lines.
inline std::vector<float> shore( const std::vector<float>& h, int n, float cell, float far_ ) {
	std::vector<float> D( n * n ); const float big = 1e12f;
	auto edt = [ & ]( bool sea ) { std::vector<float> f( n * n ); for ( int o = 0; o < n * n; o++ ) f[ o ] = ( h[ o ] < 0 ) == sea ? big : 0; std::vector<float> a( n ), z( n + 1 ); std::vector<int> v( n );
		auto line = [ & ]( int o, int st ) { for ( int i = 0; i < n; i++ ) a[ i ] = f[ o + i * st ]; int k = 0; v[ 0 ] = 0; z[ 0 ] = -1e20f; z[ 1 ] = 1e20f; for ( int q = 1; q < n; q++ ) { float s; for ( ;; ) { const int r = v[ k ]; s = ( ( a[ q ] + (float) q * q ) - ( a[ r ] + (float) r * r ) ) / ( 2.f * ( q - r ) ); if ( s <= z[ k ] && k > 0 ) k--; else break; } if ( s <= z[ k ] ) { v[ k ] = q; z[ k + 1 ] = 1e20f; } else { k++; v[ k ] = q; z[ k ] = s; z[ k + 1 ] = 1e20f; } } k = 0; for ( int q = 0; q < n; q++ ) { while ( z[ k + 1 ] < q ) k++; const float t = (float) ( q - v[ k ] ); f[ o + q * st ] = t * t + a[ v[ k ] ]; } };
		for ( int i = 0; i < n; i++ ) line( i, n ); for ( int j = 0; j < n; j++ ) line( j * n, 1 ); return f; };
	const auto A = edt( true ), B = edt( false ); for ( int o = 0; o < n * n; o++ ) D[ o ] = std::max( -far_, std::min( far_, ( h[ o ] < 0 ? std::sqrt( std::min( A[ o ], 1e9f ) ) : -std::sqrt( std::min( B[ o ], 1e9f ) ) ) * cell ) );
	std::vector<float> E( n * n ); for ( int q = 0; q < 3; q++ ) { const int R = 4; for ( int j = 0; j < n; j++ ) { float s = 0; for ( int i = -R; i <= R; i++ ) s += D[ j * n + std::clamp( i, 0, n - 1 ) ]; for ( int i = 0; i < n; i++ ) { E[ j * n + i ] = s / ( 2 * R + 1 ); s += D[ j * n + std::min( i + R + 1, n - 1 ) ] - D[ j * n + std::max( i - R, 0 ) ]; } } for ( int i = 0; i < n; i++ ) { float s = 0; for ( int j = -R; j <= R; j++ ) s += E[ std::clamp( j, 0, n - 1 ) * n + i ]; for ( int j = 0; j < n; j++ ) { D[ j * n + i ] = s / ( 2 * R + 1 ); s += E[ std::min( j + R + 1, n - 1 ) * n + i ] - E[ std::max( j - R, 0 ) * n + i ]; } } }
	return D;
}
}  // namespace waves
