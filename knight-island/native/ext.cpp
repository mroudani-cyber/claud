#include <queue>
#include <map>
#include <array>
// Godot face of the tested physics core (island/physics/WorldCore.h). Ground plan is x, y = -z.
#include "bc7.h"
#include <godot_cpp/classes/image.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/godot.hpp>
#include "../../island/physics/WorldCore.h"
#include "../../island/physics/Waves.h"
#include <godot_cpp/variant/packed_vector2_array.hpp>
#include <godot_cpp/variant/packed_color_array.hpp>
#include <memory>
#include <unordered_map>
using namespace godot;
using W = world::World;

class IslandCore : public RefCounted {
	GDCLASS( IslandCore, RefCounted )
	std::vector<world::Tree> trees; W w; world::Rng rng{ 77123 };
public:
	// ---- weather
	void weather( double wind, double dir, double rain, double airC, double sun ) { w.w = { wind, dir, rain, airC, sun }; }
	Dictionary sea( double wind, double fetch ) { auto s = world::seaState( wind, fetch ); Dictionary d; d[ "height" ] = s.height; d[ "period" ] = s.period; d[ "length" ] = s.length; d[ "white" ] = s.white; d[ "spray" ] = world::sprayFlux( wind ); return d; }
	double blown_sand( double wind, double wet ) { return world::blownFlux( world::props( world::Sand ), wind, wet ); }
	double leaf_loss( double wind, double autumn ) { return world::leafLoss( wind, autumn ); }
	double drops( double mmh ) { return world::dropsPerSecond( mmh ); }
	// ---- the land, so depth is worked out here and not in script
	std::vector<float> lh, lw; int ln = 0; double lsize = 1;
	void land_set( const PackedFloat32Array& h, const PackedFloat32Array& w, int n, double size ) { if ( h.size() < n * n || w.size() < n * n ) return; lh.assign( h.ptr(), h.ptr() + n * n ); lw.assign( w.ptr(), w.ptr() + n * n ); ln = n; lsize = size; }
	double depth_at( double x, double y ) const {
		const double c = lsize / ( ln - 1 ), gx = std::clamp( ( x + lsize * .5 ) / c, 0., ln - 1.001 ), gy = std::clamp( ( y + lsize * .5 ) / c, 0., ln - 1.001 ); const int i = (int) gx, j = (int) gy, o = j * ln + i; const double fx = gx - i, fy = gy - j;
		const double a = lh[ o ], b = lh[ o + 1 ], d = lh[ o + ln ], e = lh[ o + ln + 1 ], h = fx + fy < 1 ? a + ( b - a ) * fx + ( d - a ) * fy : e + ( d - e ) * ( 1 - fx ) + ( b - e ) * ( 1 - fy ); const float f = lw[ ( fy > .5 ? j + 1 : j ) * ln + ( fx > .5 ? i + 1 : i ) ]; return ( f > -100 ? f : 0. ) - h;
	}
	// ---- moving water and moving grass. Work runs on a worker thread; what the game asks for in between waits in a queue, and what it reads is the last finished step
	struct Hit { float x, z, r, d, churn; }; struct Push { int kind; float x, z, r, a, b, c; };
	std::unique_ptr<waves::Ocean> oc; std::unique_ptr<waves::Pool> po; std::unique_ptr<waves::Meadow> me; std::vector<Hit> hits, hits_; std::vector<waves::Body> legs, legs_; std::vector<Push> push, push_; std::vector<float> fh[ 3 ], fx_[ 3 ], fz_[ 3 ], ph; std::vector<float> flow, sd; float pox = 0, poz = 0, set_u = -9, set_d = 0, set_h = 0, ask[ 5 ] = { 4, .3f, .2f, 10, .4f }; double clock = 0, pen = 0; PackedByteArray wpx[ 6 ], ppx, mpx;
	void fields_setup( int pn, double pdx, int mn, double mdx ) { oc = std::make_unique<waves::Ocean>(); po = std::make_unique<waves::Pool>( pn, (float) pdx ); me = std::make_unique<waves::Meadow>( mn, (float) mdx ); ph.assign( pn * pn, 0 ); for ( int c = 0; c < 3; c++ ) for ( auto* v : { &fh[ c ], &fx_[ c ], &fz_[ c ] } ) v->assign( waves::Fft::NN, 0 ); }
	void flow_set( const PackedByteArray& b ) { flow.resize( ln * ln * 4 ); const uint16_t* q = (const uint16_t*) b.ptr(); for ( int i = 0; i < ln * ln * 4 && i * 2 + 1 < b.size(); i++ ) flow[ i ] = unhalf( q[ i ] ); }
	static float unhalf( uint16_t w ) { const float e = ( w & 0x7c00 ) ? std::ldexp( 1.f + ( w & 1023 ) / 1024.f, ( ( w >> 10 ) & 31 ) - 15 ) : 0.f; return w & 0x8000 ? -e : e; }
	void water_wind( double u, double dir, double height, double length, double swell ) { ask[ 0 ] = (float) u; ask[ 1 ] = (float) dir; ask[ 2 ] = (float) height; ask[ 3 ] = (float) length; ask[ 4 ] = (float) swell; }
	void water_body( int id, double x, double z, double r, double sub, double vx, double vz ) { legs.push_back( { id, (float) x, (float) z, (float) r, (float) sub, (float) vx, (float) vz } ); }
	Dictionary water_hit( double x, double z, double mass, double speed, double depth ) { auto s = world::splash( mass, speed, depth ); if ( hits.size() < 400 ) hits.push_back( { (float) x, (float) z, (float) s.radius, (float) s.depth, (float) std::clamp( ( s.radius - .03 ) / .14, 0., 1. ) } ); Dictionary d; d[ "radius" ] = s.radius; d[ "depth" ] = s.depth; d[ "height" ] = s.height; d[ "drops" ] = s.drops; return d; }
	void grass_body( double x, double z, double r, double ux, double uz, double weight ) { push.push_back( { 0, (float) x, (float) z, (float) r, (float) ux, (float) uz, (float) weight } ); }
	void grass_blast( double x, double z, double r, double power, double ux, double uz ) { push.push_back( { 1, (float) x, (float) z, (float) r, (float) power, (float) ux, (float) uz } ); }
	void fields_swap() { hits_.swap( hits ); hits.clear(); legs_.swap( legs ); legs.clear(); push_.swap( push ); push.clear(); }  // main thread, before the work starts
	void fields_work( double dt, double x, double z, double rain, double rise ) {  // worker thread
		if ( ! oc || ! ln ) return; const float turn = std::remainder( ask[ 1 ] - set_d, 6.2831853f );
		if ( std::fabs( ask[ 0 ] - set_u ) > .25f || std::fabs( turn ) > .04f || std::fabs( ask[ 2 ] - set_h ) > .03f ) { const bool first = set_u < 0; set_u = first ? ask[ 0 ] : set_u + std::clamp( ask[ 0 ] - set_u, -.6f, .6f ); set_d = first ? ask[ 1 ] : set_d + std::clamp( turn, -.08f, .08f ); set_h = first ? ask[ 2 ] : set_h + std::clamp( ask[ 2 ] - set_h, -.05f, .05f ); oc->set( std::max( set_u, 1.f ), set_d, set_h, ask[ 3 ], ask[ 4 ] ); }
		oc->step( (float) dt );
		waves::Pool& P = *po; const int n = P.n; const double dx = P.dx, qx = std::round( ( x - n * dx * .5 ) / dx ) * dx, qz = std::round( ( z - n * dx * .5 ) / dx ) * dx;
		if ( std::fabs( qx - P.ox ) > dx * .5 || std::fabs( qz - P.oz ) > dx * .5 || ! placed ) { P.move( (float) qx, (float) qz ); placed = true; const double c = lsize / ( ln - 1 ); for ( int j = 0; j < n; j++ ) for ( int i = 0; i < n; i++ ) { const double X = qx + ( i + .5 ) * dx, Z = qz + ( j + .5 ) * dx; P.d[ j * n + i ] = (float) std::min( depth_at( X, Z ), 6. ); if ( flow.size() ) { const int o = std::clamp( (int) std::lround( ( Z + lsize * .5 ) / c ), 0, ln - 1 ) * ln + std::clamp( (int) std::lround( ( X + lsize * .5 ) / c ), 0, ln - 1 ); P.fx[ j * n + i ] = flow[ o * 4 ]; P.fz[ j * n + i ] = flow[ o * 4 + 1 ]; } } }
		for ( auto& h : hits_ ) P.hit( h.x, h.z, h.r, h.d, h.churn );
		P.step( (float) dt, legs_, (float) rain );
		me->centre( (float) x, (float) z ); for ( auto& q : push_ ) if ( q.kind == 0 ) me->body( q.x, q.z, q.r, q.a, q.b, q.c ); else me->blast( q.x, q.z, q.r, q.a, q.b, q.c ); me->step( (float) dt, (float) rise );
		for ( int c = 0; c < 3; c++ ) for ( int k = 0; k < 2; k++ ) { auto& v = k ? oc->b[ c ] : oc->a[ c ]; auto& p = wpx[ c * 2 + k ]; if ( p.size() != (int64_t) v.size() * 2 ) p.resize( v.size() * 2 ); memcpy( p.ptrw(), v.data(), v.size() * 2 ); }
		if ( ppx.size() != (int64_t) P.out.size() * 2 ) ppx.resize( P.out.size() * 2 ); memcpy( ppx.ptrw(), P.out.data(), P.out.size() * 2 ); if ( mpx.size() != (int64_t) me->out.size() * 2 ) mpx.resize( me->out.size() * 2 ); memcpy( mpx.ptrw(), me->out.data(), me->out.size() * 2 );
	}
	bool placed = false;
	Array fields_take() {  // main thread, once the work is done: pictures for the shaders, and copies to ask heights of
		Array a; if ( ! oc || wpx[ 0 ].size() == 0 ) return a;
		for ( int c = 0; c < 3; c++ ) { fh[ c ] = oc->t[ c ].h; fx_[ c ] = oc->t[ c ].dx; fz_[ c ] = oc->t[ c ].dz; } ph = po->h; pox = po->ox; poz = po->oz; pen = po->energy();
		const int N = waves::Fft::N; for ( int k = 0; k < 6; k++ ) a.append( Image::create_from_data( N, N, true, Image::FORMAT_RGBAH, wpx[ k ] ) );
		a.append( Image::create_from_data( po->n, po->n, false, Image::FORMAT_RGBAH, ppx ) ); a.append( Image::create_from_data( me->n, me->n, false, Image::FORMAT_RGBAH, mpx ) ); a.append( Vector2( pox, poz ) ); return a;
	}
	double water_energy() { return pen; }
	float pool_at( float x, float z ) const { if ( ! po ) return 0; const int n = po->n; const float dx = po->dx, gx = ( x - pox ) / dx - .5f, gz = ( z - poz ) / dx - .5f; if ( gx < 0 || gz < 0 || gx >= n - 1 || gz >= n - 1 ) return 0; const int i = (int) gx, j = (int) gz; const float u = gx - i, v = gz - j; const float* q = &ph[ j * n + i ]; return ( q[ 0 ] * ( 1 - u ) + q[ 1 ] * u ) * ( 1 - v ) + ( q[ n ] * ( 1 - u ) + q[ n + 1 ] * u ) * v; }
	float wave_( float x, float z, const float s[ 3 ] ) const {  // the drawn surface over this very point
		if ( ! oc ) return 0; const int N = waves::Fft::N; float px = x, pz = z, H = 0;
		for ( int it = 0; it < 4; it++ ) { float X = 0, Z = 0; H = 0; for ( int c = 0; c < 3; c++ ) { if ( s[ c ] < .01f ) continue; const auto& q = oc->t[ c ]; const float cr = std::cos( q.rot ), sr = std::sin( q.rot ); float u = ( px * cr - pz * sr ) / q.len * N - .5f, v = ( px * sr + pz * cr ) / q.len * N - .5f; const float fu = std::floor( u ), fv = std::floor( v ); u -= fu; v -= fv; const int i = ( (int) fu ) & ( N - 1 ), j = ( (int) fv ) & ( N - 1 ), i1 = ( i + 1 ) & ( N - 1 ), j1 = ( j + 1 ) & ( N - 1 );
			auto g = [ & ]( const std::vector<float>& f ) { return ( f[ j * N + i ] * ( 1 - u ) + f[ j * N + i1 ] * u ) * ( 1 - v ) + ( f[ j1 * N + i ] * ( 1 - u ) + f[ j1 * N + i1 ] * u ) * v; }; X += g( fx_[ c ] ) * s[ c ]; Z += g( fz_[ c ] ) * s[ c ]; H += g( fh[ c ] ) * s[ c ]; } if ( it < 3 ) { px = x - X; pz = z - Z; } } return H; }
	double wave( double x, double z, double a, double b, double c ) const { const float s[ 3 ] = { (float) a, (float) b, (float) c }; return wave_( (float) x, (float) z, s ) + pool_at( (float) x, (float) z ); }
	// ---- how high the water stands at a point, with everything that moves it: the shader and this must say the same
	std::vector<uint8_t> nz; double tm = 0, lk1 = .2, lk2 = .8, brk = .4, wx = 1, wz = 0, wrun = 0;
	void noise_set( const PackedByteArray& b ) { nz.assign( b.ptr(), b.ptr() + b.size() ); }
	void sea_look( double t, double a, double b, double h, double dx, double dz, double run ) { tm = t; lk1 = a; lk2 = b; brk = h; wx = dx; wz = dz; wrun = run; }
	float noise_( double u, double v, int ch ) const { const int N = 512; if ( nz.size() < N * N * 4 ) return .5f; u = u * N - .5; v = v * N - .5; const double fu = std::floor( u ), fv = std::floor( v ); const float a = (float) ( u - fu ), b = (float) ( v - fv ); const int i = ( (int) fu ) & ( N - 1 ), j = ( (int) fv ) & ( N - 1 ), i1 = ( i + 1 ) & ( N - 1 ), j1 = ( j + 1 ) & ( N - 1 ); auto g = [ & ]( int x, int y ) { return (float) nz[ ( y * N + x ) * 4 + ch ]; }; return ( ( g( i, j ) * ( 1 - a ) + g( i1, j ) * a ) * ( 1 - b ) + ( g( i, j1 ) * ( 1 - a ) + g( i1, j1 ) * a ) * b ) / 255.f; }
	static double sm( double a, double b, double x ) { const double t = std::clamp( ( x - a ) / ( b - a ), 0., 1. ); return t * t * ( 3 - 2 * t ); }
	static double mx( double a, double b, double t ) { return a + ( b - a ) * t; }
	double gust( double x, double z ) const { const double X = x - wx * wrun, Z = z - wz * wrun; return noise_( X * .011, Z * .011, 3 ) * .65 + noise_( X * .037 + .3, Z * .037 + .3, 3 ) * .35; }
	double breaker_( double x, double z, double d ) const { if ( d > 62 || d < -30 ) return 0; const double q = noise_( x * .0031, z * .0031, 3 ), ph = .36 * std::sqrt( std::max( d, 0. ) + .6 ) + tm / 7.3 + q * 1.7, n = std::floor( ph ), f = ph - n, seg = noise_( x * .0057 + n * .371, z * .0057 + n * .371, 2 ), broke = sm( 17, 8.5, d + seg * 5 ), w = mx( .24, .055, sm( 26, 11, d ) ), H = brk * sm( 58, 14, d ) * sm( -2.5, 7, d ) * mx( .35, 1.25, sm( .2, .8, seg ) ) * mx( 1, .62, broke ), up = sm( .30 - w, .30, f ); return H * ( f < .30 ? up * up * ( 1.6 - .6 * up ) : std::exp( -( f - .30 ) * mx( 6.5, 3.4, broke ) ) * ( 1 - sm( .8, 1, f ) ) ); }
	double swash_( double x, double z ) const { const double q = noise_( x * .0031, z * .0031, 3 ), ph = .279 + tm / 7.3 + q * 1.7, n = std::floor( ph ), f = ph - n; auto A = [ & ]( double n ) { return brk * .55 * mx( .35, 1.25, sm( .2, .8, noise_( x * .0057 + n * .371, z * .0057 + n * .371, 2 ) ) ); }; const double a = A( n ), b = A( n - 1 ); return ( f < .22 ? b * std::exp( -( f + .70 ) * 3.4 ) : f < .36 ? mx( b * .045, a, sm( .22, .36, f ) ) : a * std::exp( -( f - .36 ) * 3.4 ) ) + .03; }
	double water_level( double x, double z ) const { return level_( x, z ) + pool_at( (float) x, (float) z ); }
	double water_calm( double x, double z ) const { return level_( x, z ); }  // without the rings and wakes of what swims there: what a swimmer or a hull floats on, or it would climb its own wave
	double level_( double x, double z ) const {
		if ( z < TZ ) { const double g = town_height( x, z ); if ( g > 1.1 ) return -999; const double dep = -g, cat = mx( .55, 1.35, gust( x, z ) ); const float a[ 3 ] = { (float) sm( -.5, 9, dep ), (float) ( sm( -.3, 2.4, dep ) * mx( .8, 1.15, cat ) ), (float) ( sm( -.2, .6, dep ) * cat ) }; return wave_( (float) x, (float) z, a ); }
		if ( ! ln ) return -999; const double c = lsize / ( ln - 1 ), gx = std::clamp( ( x + lsize * .5 ) / c, 0., ln - 1.001 ), gy = std::clamp( ( z + lsize * .5 ) / c, 0., ln - 1.001 ); const int i = (int) gx, j = (int) gy; const double u = gx - i, v = gy - j; double s = 0, w = 0; for ( int k = 0; k < 4; k++ ) { const double q = lw[ ( j + ( k >> 1 ) ) * ln + i + ( k & 1 ) ], t = ( k & 1 ? u : 1 - u ) * ( k >> 1 ? v : 1 - v ); if ( q > -100 ) { s += q * t; w += t; } }
		const double g = ground_at( x, z );
		if ( w > .02 ) { s /= w; const double dep = s - g, cat = mx( .55, 1.35, gust( x, z ) ); const int o = ( ( v > .5 ? j + 1 : j ) * ln + ( u > .5 ? i + 1 : i ) ); const double lake = flow.size() ? flow[ o * 4 + 3 ] : 0, fast = flow.size() ? std::hypot( flow[ o * 4 ], flow[ o * 4 + 1 ] ) : 0; if ( flow.size() && flow[ o * 4 + 2 ] > .5 ) return s; const float a[ 3 ] = { 0, (float) ( lk1 * sm( .1, 1.6, dep ) * lake * mx( .7, 1.2, cat ) ), (float) ( mx( .35 + fast * .75, lk2 * cat, lake ) * sm( -.02, .35, dep ) * lake ) }; return s + wave_( (float) x, (float) z, a ); }
		if ( g > 1.1 ) return -999; const double d = shore_at( x, z ), dep = -g, cat = mx( .55, 1.35, gust( x, z ) ); if ( d < -26 ) return -999; const float a[ 3 ] = { (float) sm( -.5, 9, dep ), (float) ( sm( -.3, 2.4, dep ) * mx( .8, 1.15, cat ) ), (float) ( sm( -.2, .6, dep ) * cat ) }; double y = wave_( (float) x, (float) z, a ) + breaker_( x, z, d ); y = mx( y, std::max( y * .3, 0. ) + swash_( x, z ), sm( 5, -1, d ) ); return y;
	}
	double ground_at( double x, double y ) const { if ( y < TZ ) return town_height( x, y ); const double c = lsize / ( ln - 1 ), gx = std::clamp( ( x + lsize * .5 ) / c, 0., ln - 1.001 ), gy = std::clamp( ( y + lsize * .5 ) / c, 0., ln - 1.001 ); const int i = (int) gx, j = (int) gy, o = j * ln + i; const double fx = gx - i, fy = gy - j, a = lh[ o ], b = lh[ o + 1 ], d = lh[ o + ln ], e = lh[ o + ln + 1 ]; return fx + fy < 1 ? a + ( b - a ) * fx + ( d - a ) * fy : e + ( d - e ) * ( 1 - fx ) + ( b - e ) * ( 1 - fy ); }
	bool fresh_near( double x, double z, double r ) const { const double c = lsize / ( ln - 1 ); const int i0 = std::max( 0, (int) ( ( x - r + lsize * .5 ) / c ) ), i1 = std::min( ln - 1, (int) ( ( x + r + lsize * .5 ) / c ) ), j0 = std::max( 0, (int) ( ( z - r + lsize * .5 ) / c ) ), j1 = std::min( ln - 1, (int) ( ( z + r + lsize * .5 ) / c ) ); for ( int j = j0; j <= j1; j += 2 ) for ( int i = i0; i <= i1; i += 2 ) if ( lw[ j * ln + i ] > -100 ) return true; return false; }
	Vector2 mirror_level( double x, double y, double z, double fx, double fz, double half, double was ) const {  // which stretch of water fills most of the view: its height, and how much of it there is
		if ( ! ln ) return Vector2( 0, 0 ); const double c = lsize / ( ln - 1 ), L = std::hypot( fx, fz ), az = std::atan2( fx, fz ); double lv[ 48 ], wt[ 48 ]; int n = 0; static const double R[] = { 1.5, 3, 5, 8, 12, 17, 24, 33, 46, 64, 90, 125, 175, 250, 360, 600 };
		if ( L < .3 ) half = 3.1416; for ( double r : R ) for ( int k = -6; k <= 6; k++ ) { const double a = az + half * k / 6, X = x + std::sin( a ) * r, Z = z + std::cos( a ) * r; double l = -999; if ( Z < TZ ) l = town_height( X, Z ) < -.05 ? 0 : -999; else if ( std::fabs( X ) > lsize * .5 - 3 || std::fabs( Z ) > lsize * .5 - 3 ) l = 0; else { const int o = (int) std::lround( ( Z + lsize * .5 ) / c ) * ln + (int) std::lround( ( X + lsize * .5 ) / c ); if ( lw[ o ] > -100 ) l = lw[ o ]; else if ( lh[ o ] < 0 ) l = 0; } if ( l < -100 || l > y ) continue;
			const double w = ( std::fabs( l - was ) < .4 ? 1.5 : 1. ) / 208 * ( 1 + 2 / ( 1 + r * .1 ) ); int i = 0; for ( ; i < n; i++ ) if ( std::fabs( lv[ i ] - l ) < .35 ) break; if ( i == n ) { if ( n == 48 ) continue; lv[ n ] = l; wt[ n++ ] = 0; } wt[ i ] += w; }
		int b = -1; for ( int i = 0; i < n; i++ ) if ( b < 0 || wt[ i ] > wt[ b ] ) b = i; return b < 0 ? Vector2( 0, 0 ) : Vector2( lv[ b ], wt[ b ] ); }
	// ---- what grows where: R height of the sward /1.3 m, G how close it stands, B how dry, A what it is (0 grass, .5 reeds, 1 marram). The shaders draw by it and the game plants by it
	std::vector<uint8_t> veg, rk_;
	// ---- what grows under water. 0 eelgrass, 1 kelp, 2 tall kelp, 3 wrack, 4 red weed, 5 sea lettuce; in fresh water 6 milfoil, 7 pondweed, 8 tape grass. Rows of 16 as a MultiMesh wants them; the last four: surface, depth, own number, how lush
	double weed_want( int kind, double x, double z, double dep, double ny, double rock, double lake, double fast ) const {
		const double a = noise_( x * .0191 + .13, z * .0191 + .57, 2 ), b = noise_( x * .061 + .31, z * .061 + .77, 2 ), c = noise_( x * .011 + .7, z * .011 + .2, 3 ), e = noise_( x * .043 + .11 * kind, z * .043 + .37 * kind, 2 );
		switch ( kind ) {
			case 0: return sm( .55, 1.1, dep ) * sm( 8.5, 5.5, dep ) * ( 1 - sm( .15, .45, rock ) ) * sm( .47, .53, a * .72 + b * .28 ) * sm( .72, .9, ny );
			case 1: return sm( 1.2, 2.2, dep ) * sm( 14, 9, dep ) * sm( .25, .6, rock ) * ( .25 + .75 * sm( .40, .56, e ) );
			case 2: return sm( 4.2, 5.6, dep ) * sm( 22, 17, dep ) * std::max( sm( .2, .5, rock ), sm( .60, .68, a ) * .5 ) * sm( .44, .52, c * .6 + e * .4 );
			case 3: return sm( .02, .15, dep ) * sm( 2.4, 1.5, dep ) * sm( .25, .55, rock );
			case 4: return sm( .9, 1.7, dep ) * sm( 13, 8, dep ) * sm( .25, .55, rock ) * sm( .46, .56, e );
			case 5: return sm( .12, .4, dep ) * sm( 5, 3, dep ) * ( .06 + .94 * sm( .2, .5, rock ) ) * sm( .48, .58, e );
			case 6: return sm( .45, .85, dep ) * sm( 5.5, 3.5, dep ) * sm( .3, .6, lake ) * sm( .47, .55, e * .6 + b * .4 );
			case 7: return sm( .45, .8, dep ) * sm( 2.7, 2.1, dep ) * sm( .3, .6, lake ) * sm( .51, .58, e * .6 + a * .4 );
			case 8: return sm( .22, .5, dep ) * sm( 4, 2.6, dep ) * sm( 2.6, 1.6, fast ) * sm( .43, .52, e * .5 + b * .5 );
		}
		return 0;
	}
	PackedFloat32Array weed_cell( int kind, double x0, double z0, double size, double step ) const {
		PackedFloat32Array R; const int n = (int) std::ceil( size / step ); const bool sweet = kind >= 6; const double c0 = lsize / ( ln - 1 ); std::vector<float> o; auto h = []( int64_t a, int64_t b, int64_t c ) { uint64_t v = (uint64_t) a * 0x9E3779B97F4A7C15ull ^ (uint64_t) b * 0xC2B2AE3D27D4EB4Full ^ (uint64_t) c * 0x165667B19E3779F9ull; v ^= v >> 31; v *= 0xD6E8FEB86659FD93ull; v ^= v >> 32; return (double) ( v & 0xFFFFFF ) / 16777216.; };
		for ( int j = 0; j < n; j++ ) for ( int i = 0; i < n; i++ ) {
			const int64_t I = (int64_t) std::floor( x0 / step + .5 ) + i, J = (int64_t) std::floor( z0 / step + .5 ) + j; const double x = ( I + h( I, J, kind ) ) * step, z = ( J + h( I, J, kind + 20 ) ) * step; double surf = 0, rock = 0, lake = 0, fast = 0; const double g = ground_at( x, z );
			if ( z < TZ ) { if ( sweet || g > -.1 || th.empty() ) continue; rock = std::max( sm( .5, 1.6, std::max( town_height( x + 1.6, z ), town_height( x, z + 1.6 ) ) - g ), sm( .5, 1.6, std::max( town_height( x - 1.6, z ), town_height( x, z - 1.6 ) ) - g ) ); rock = std::max( rock, sm( .62, .7, noise_( x * .03, z * .03, 2 ) ) * .8 ); }  // rubble under the quays
			else {
				if ( std::abs( x ) > lsize * .5 - 4 || std::abs( z ) > lsize * .5 - 4 ) continue; const int q = std::clamp( (int) std::lround( ( z + lsize * .5 ) / c0 ), 0, ln - 1 ) * ln + std::clamp( (int) std::lround( ( x + lsize * .5 ) / c0 ), 0, ln - 1 ); const bool wet = lw[ q ] > -100; if ( wet != sweet ) continue;
				if ( sweet ) { surf = lw[ q ]; if ( flow.size() ) { if ( flow[ q * 4 + 2 ] > .4 ) continue; lake = flow[ q * 4 + 3 ]; fast = std::hypot( flow[ q * 4 ], flow[ q * 4 + 1 ] ); } } else if ( shore_at( x, z ) < -20 ) continue; rock = rk_.empty() ? 0 : rk_[ q ] / 255.;
			}
			const double dep = surf - g; if ( dep < .05 ) continue; const double nx = ground_at( x - .5, z ) - ground_at( x + .5, z ), nz_ = ground_at( x, z - .5 ) - ground_at( x, z + .5 ); Vector3 N( (float) nx, 1.f, (float) nz_ ); N.normalize(); const double w = weed_want( kind, x, z, dep, N.y, rock, lake, fast ); const double r = h( I, J, kind + 40 ); if ( r >= w ) continue;
			const double r2 = h( I, J, kind + 60 ), yaw = h( I, J, kind + 80 ) * 6.28318, lush = std::clamp( ( w - r ) * 1.4 + .25, 0., 1. ); double sc = ( .70 + .55 * r2 ) * ( .72 + .28 * lush ), sy = sc; const float cling = kind == 3 || kind == 4 || kind == 5 ? .85f : .25f;
			if ( kind == 0 ) sy = std::min( sc * 1.05, dep * .8 ); if ( kind == 1 ) sc = sy = std::min( sc * 1.15, dep * .75 ); if ( kind == 2 ) { sy = std::clamp( ( dep + .8 + 2.2 * r2 ) / 8., .3, 3. ); sc = .8 + .4 * r2; } if ( kind == 3 ) sc = sy = std::min( sc * 1.15, dep * 1.4 + .35 ); if ( kind == 6 ) sy = std::min( sc * 1.5, dep * .92 ); if ( kind == 7 ) { sy = ( dep + .02 ) / 1.5; sc = .85 + .4 * r2; } if ( kind == 8 ) { sy = sc * 1.35; sc *= 1.1; }
			Vector3 Y = ( Vector3( 0, 1, 0 ) * ( 1 - cling ) + N * cling ).normalized(), X = Vector3( (float) std::cos( yaw ), 0, (float) std::sin( yaw ) ); X = ( X - Y * X.dot( Y ) ).normalized(); Vector3 Z = X.cross( Y ); X *= (float) sc; Z *= (float) sc; Y *= (float) sy;
			const float q[ 16 ] = { X.x, Y.x, Z.x, (float) x, X.y, Y.y, Z.y, (float) ( g - .015 ), X.z, Y.z, Z.z, (float) z, (float) surf, (float) dep, (float) h( I, J, kind + 100 ), (float) lush }; o.insert( o.end(), q, q + 16 );
		}
		R.resize( o.size() ); if ( ! o.empty() ) memcpy( R.ptrw(), o.data(), o.size() * 4 ); return R;
	}
	Ref<Image> veg_image( const PackedByteArray& masks, const PackedByteArray& shape ) {
		const double c = lsize / ( ln - 1 ); veg.assign( ln * ln * 4, 0 ); const uint8_t *M = masks.ptr(), *S = shape.ptr(); rk_.resize( ln * ln ); for ( int i = 0; i < ln * ln; i++ ) rk_[ i ] = M[ i * 4 + 1 ];
		std::vector<float> fl( ln * ln, 99.f ), lv( ln * ln, -999.f ), pt( ln * ln, 0.f ); { const int R = 5; for ( int j = 0; j < ln; j++ ) for ( int i = 0; i < ln; i++ ) { const int o = j * ln + i; const bool wet = lw[ o ] > -100, way = M[ o * 4 + 3 ] > 40; if ( ! wet && ! way ) continue; for ( int y = std::max( 0, j - R ); y <= std::min( ln - 1, j + R ); y++ ) for ( int x = std::max( 0, i - R ); x <= std::min( ln - 1, i + R ); x++ ) { const float d = (float) ( std::hypot( x - i, y - j ) * c ); const int q = y * ln + x; if ( wet && d < fl[ q ] ) { fl[ q ] = d; lv[ q ] = (float) lw[ o ]; } if ( way ) pt[ q ] = std::max( pt[ q ], 1 - d / 4.f ); } } }
		for ( int j = 0; j < ln; j++ ) for ( int i = 0; i < ln; i++ ) {
			const int o = j * ln + i; const double x = i * c - lsize * .5, z = j * c - lsize * .5, y = lh[ o ], wood = M[ o * 4 ] / 255., rock = M[ o * 4 + 1 ] / 255., sand = M[ o * 4 + 2 ] / 255., path = M[ o * 4 + 3 ] / 255., nx = S[ o * 4 ] / 127.5 - 1, nz_ = S[ o * 4 + 1 ] / 127.5 - 1, ny = std::sqrt( std::max( .02, 1 - nx * nx - nz_ * nz_ ) );
			const double a = noise_( x * .0043 + .37, z * .0043 + .37, 3 ), b = noise_( x * .013 + .11, z * .013 + .71, 2 ), e = noise_( x * .041 + .5, z * .041 + .2, 2 ), d2 = noise_( x * .0071 + .8, z * .0071 + .1, 3 );
			double H = .30 + .16 * ( b - .5 ) * 2, D = 1, dry = std::clamp( .20 + ( a - .5 ) * 1.2 + ( e - .5 ) * .35, 0., 1. ), K = 0; const double tall = sm( .52, .66, b * .6 + d2 * .4 ), low = sm( .44, .32, b * .6 + d2 * .4 ); H = mx( H, .86 + .22 * e, tall ); H = mx( H, .15, low * .9 ); dry += tall * .15;
			H = mx( H, .20 + .12 * e, wood ); D *= mx( 1, .62 + .3 * sm( .35, .6, e ), wood ); dry = mx( dry, .12, wood * .9 );  // shade: short, soft, dark
			const double hi = sm( 55, 130, y ); H *= mx( 1, .62, hi ); dry = std::min( 1., dry + hi * .08 ); const double st = sm( .86, .62, ny ); H *= mx( 1, .7, st ); D *= mx( 1, .75, st ) * sm( .42, .56, ny );
			D *= 1 - sm( .38, .80, rock + ( e - .5 ) * .5 ); D *= 1 - sm( .15, .5, path + ( e - .5 ) * .3 ) * .96; H = mx( H, .11, std::clamp( pt[ o ] * 1.4, 0., 1. ) ); D *= sm( .7, 1.6, y );
			if ( sand > .06 ) { const double g = sm( .47, .60, b * .5 + e * .5 ) * sm( 1.5, 2.6, y ) * ( 1 - sm( .2, .6, rock ) ); const double k = sm( .06, .4, sand ); D *= mx( 1, g * .85, k ); H = mx( H, .55 + .3 * e, k ); K = k; dry = mx( dry, .55, k ); }
			if ( fl[ o ] < 7 ) { const double up = y - lv[ o ], n = noise_( x * .021 + .6, z * .021 + .3, 2 ), fast = flow.size() ? std::hypot( flow[ o * 4 ], flow[ o * 4 + 1 ] ) : 0; const double r = sm( .47, .57, n ) * sm( -.75, -.35, up ) * sm( .75, .25, up ) * sm( 1.1, .4, fast ) * sm( .7, .9, ny ) * ( 1 - sm( .3, .6, rock ) );
				if ( up < .04 ) { D = 0; } if ( r > .02 ) { K = mx( K, .5, r ); D = std::max( D, r * .95 ); H = mx( H, 1.0 + .3 * e, r ); dry = mx( dry, .25, r ); } else dry *= mx( .5, 1, std::clamp( ( fl[ o ] - 1 ) / 5., 0., 1. ) ); }
			else if ( y < 0 ) D = 0;
			uint8_t* q = &veg[ o * 4 ]; q[ 0 ] = (uint8_t) std::clamp( H / 1.3 * 255, 0., 255. ); q[ 1 ] = (uint8_t) std::clamp( D * 255, 0., 255. ); q[ 2 ] = (uint8_t) std::clamp( dry * 255, 0., 255. ); q[ 3 ] = (uint8_t) std::clamp( K * 255, 0., 255. );
		}
		PackedByteArray p; p.resize( veg.size() ); memcpy( p.ptrw(), veg.data(), veg.size() ); return Image::create_from_data( ln, ln, false, Image::FORMAT_RGBA8, p );
	}
	// ---- the town over the water: its own ground, one cell a metre, asked wherever z lies north of TZ
	enum { TZ = -940 }; std::vector<float> th; std::vector<uint8_t> tkb, tveg; std::vector<float> ttop; int tw = 0, tn = 0; double tx0 = 0, tz0 = 0;
	void town_set( const PackedByteArray& ground, int w, int n, double x0, double z0, const PackedByteArray& vegs, const PackedByteArray& top, int top_ch ) {
		tw = w; tn = n; tx0 = x0; tz0 = z0; th.resize( w * n ); tkb.resize( w * n ); const uint8_t* g = ground.ptr(); for ( int i = 0; i < w * n; i++ ) { th[ i ] = ( g[ i * 4 ] * 256 + g[ i * 4 + 1 ] ) / 65535.f * 32 - 12; tkb[ i ] = g[ i * 4 + 2 ]; } tveg.assign( vegs.ptr(), vegs.ptr() + vegs.size() );
		const int m = w / 2 * ( n / 2 ); ttop.resize( m ); const uint8_t* t = top.ptr(); for ( int i = 0; i < m; i++ ) ttop[ i ] = ( t[ i * top_ch ] * 256 + t[ i * top_ch + 1 ] ) / 65535.f * 560 - 12;
	}
	double town_height( double x, double z ) const {
		if ( th.empty() ) return -60; const double gx = x - tx0 - .5, gz = z - tz0 - .5; if ( gx < 0 || gz < 0 || gx >= tw - 1 || gz >= tn - 1 ) return -60; const int i = (int) gx, j = (int) gz, o = j * tw + i; const double u = gx - i, v = gz - j;
		const double h = ( th[ o ] * ( 1 - u ) + th[ o + 1 ] * u ) * ( 1 - v ) + ( th[ o + tw ] * ( 1 - u ) + th[ o + tw + 1 ] * u ) * v, k = ( ( tkb[ o ] * ( 1 - u ) + tkb[ o + 1 ] * u ) * ( 1 - v ) + ( tkb[ o + tw ] * ( 1 - u ) + tkb[ o + tw + 1 ] * u ) * v ) / 255 * 8 - 4; const double q = std::clamp( ( k + .10 ) / .20, 0., 1. ); return h + .15 * q * q * ( 3 - 2 * q );
	}
	double town_kerb( double x, double z ) const { if ( th.empty() ) return 4; const int i = std::clamp( (int) ( x - tx0 ), 0, tw - 1 ), j = std::clamp( (int) ( z - tz0 ), 0, tn - 1 ); return tkb[ j * tw + i ] / 255. * 8 - 4; }
	PackedFloat32Array town_field() const { PackedFloat32Array r; r.resize( tw * tn ); float* p = r.ptrw(); for ( int j = 0; j < tn; j++ ) for ( int i = 0; i < tw; i++ ) { const double k = tkb[ j * tw + i ] / 255. * 8 - 4, q = std::clamp( ( k + .10 ) / .20, 0., 1. ); p[ j * tw + i ] = (float) ( th[ j * tw + i ] + .15 * q ); } return r; }
	Ref<Image> town_tops() const { const int w = tw / 2, n = tn / 2; PackedByteArray b; b.resize( w * n * 2 ); uint16_t* o = (uint16_t*) b.ptrw(); for ( int i = 0; i < w * n; i++ ) o[ i ] = waves::half( ttop[ i ] ); return Image::create_from_data( w, n, false, Image::FORMAT_RH, b ); }
	// how high the shade of the houses reaches over every place: one pass away from the sun
	Ref<Image> town_shade( const Vector3& sun ) const {
		const int w = tw / 2, n = tn / 2; std::vector<float> S( w * n, -99.f ); const double l = std::hypot( sun.x, sun.z ), el = sun.y / std::max( l, 1e-4 ); PackedByteArray b; b.resize( w * n * 2 ); uint16_t* o = (uint16_t*) b.ptrw();
		if ( sun.y > .01 && ! ttop.empty() ) {
			const double dx = sun.x / l, dz = sun.z / l; const bool along = std::abs( dx ) > std::abs( dz ); const double m = along ? std::abs( dx ) : std::abs( dz ), side = ( along ? dz : dx ) / m; const float drop = (float) ( 2. / m * el ); const int st = ( along ? dx : dz ) > 0 ? 1 : -1, A = along ? w : n, B = along ? n : w;
			for ( int q = 1; q < A; q++ ) { const int a = st > 0 ? A - 1 - q : q, p = a + st; for ( int c = 0; c < B; c++ ) {
				const double g = c + side; const int k = (int) std::floor( g ); if ( k < 0 || k + 1 >= B ) continue; const float f = (float) ( g - k ); const int o0 = along ? k * w + p : p * w + k, o1 = along ? o0 + w : o0 + 1; const float v0 = std::max( S[ o0 ], ttop[ o0 ] ), v1 = std::max( S[ o1 ], ttop[ o1 ] ); S[ along ? c * w + a : a * w + c ] = v0 * ( 1 - f ) + v1 * f - drop; } }
		} else if ( sun.y <= .01 ) std::fill( S.begin(), S.end(), 900.f );
		for ( int i = 0; i < w * n; i++ ) o[ i ] = waves::half( S[ i ] ); return Image::create_from_data( w, n, false, Image::FORMAT_RH, b );
	}
	std::vector<uint8_t> tsky; int skw = 0, skn = 0;
	void town_sky_set( const PackedByteArray& b, int w, int n ) { tsky.assign( b.ptr(), b.ptr() + b.size() ); skw = w; skn = n; }
	float canyon( double x, double y, double z ) const { if ( tsky.empty() ) return 1; const double gx = ( x - tx0 ) / tw * skw - .5, gz = ( z - tz0 ) / tn * skn - .5; const int i = std::clamp( (int) std::floor( gx ), 0, skw - 2 ), j = std::clamp( (int) std::floor( gz ), 0, skn - 2 ); const float u = (float) std::clamp( gx - i, 0., 1. ), v = (float) std::clamp( gz - j, 0., 1. ), h = (float) std::max( y - 3., 0. ); auto at = [ & ]( int c ) { const uint8_t* o = &tsky[ ( j * skw + i ) * 4 + c ]; return ( ( o[ 0 ] * ( 1 - u ) + o[ 4 ] * u ) * ( 1 - v ) + ( o[ skw * 4 ] * ( 1 - u ) + o[ skw * 4 + 4 ] * u ) * v ) / 255.f; }; auto mx_ = []( float a, float b, float t ) { return a + ( b - a ) * t; };
		return h < 14 ? mx_( at( 0 ), at( 1 ), h / 14 ) : h < 45 ? mx_( at( 1 ), at( 2 ), ( h - 14 ) / 31 ) : h < 120 ? mx_( at( 2 ), at( 3 ), ( h - 45 ) / 75 ) : mx_( at( 3 ), 1, std::clamp( ( h - 120 ) / 200, 0.f, 1.f ) ); }
	static float fr( float x ) { return x - std::floor( x ); }
	static float h1( float x, float y ) { float a = fr( x * .1031f ), b = fr( y * .1031f ), c = a; const float d = a * ( b + 33.33f ) + b * ( c + 33.33f ) + c * ( a + 33.33f ); a += d; b += d; c += d; return fr( ( a + b ) * c ); }
	// where the walls round the eye wear ivy: the same rule as in facade.gdshader, answered as places for sprays of real leaves
	PackedFloat32Array ivy_spots( const PackedVector3Array& V, const PackedVector2Array& U, const PackedVector2Array& U2, const PackedInt32Array& I, const PackedFloat32Array& houses, const Vector3& at, const Vector3& eye, double r, double step ) const {
		PackedFloat32Array R; std::vector<float> out; const Vector3 e = eye - at; const float st = (float) step; auto ss = []( float a, float b, float x ) { const float t = std::clamp( ( x - a ) / ( b - a ), 0.f, 1.f ); return t * t * ( 3 - 2 * t ); }; const float* H = houses.ptr();
		for ( int64_t t = 0; t + 2 < I.size(); t += 3 ) {
			const int a = I[ t ], b = I[ t + 1 ], c = I[ t + 2 ]; const Vector2 q2 = U2[ a ]; const int kind = (int) std::floor( q2.y / 4096 + .0001 ); if ( kind > 2 ) continue; const int id = (int) std::floor( q2.y - kind * 4096 + .5 ); const float* h = H + id * 24; if ( kind == 2 && h[ 15 ] <= .3f ) continue; if ( h1( (float) id, 8.1f ) < .35f && h[ 15 ] < .5f ) continue;
			const Vector3 p0 = V[ a ], d1 = V[ b ] - p0, d2 = V[ c ] - p0; Vector3 n = d2.cross( d1 ); const double ar = n.length(); if ( ar < .02 ) continue; n /= ar; const double off = ( e - p0 ).dot( n ); if ( off < 0 || off > r ) continue;  // seen from in front only
			const Vector2 u0 = U[ a ], e1 = U[ b ] - u0, e2 = U[ c ] - u0; const double det = e1.x * e2.y - e1.y * e2.x; if ( std::abs( det ) < 1e-6 ) continue; const Vector3 pu = ( d1 * e2.y - d2 * e1.y ) / det, pv = ( d2 * e1.x - d1 * e2.x ) / det; const Vector3 rel = e - p0; const double ue = u0.x + rel.dot( pu ) / std::max( (double) pu.length_squared(), 1e-6 ), ve = u0.y + rel.dot( pv ) / std::max( (double) pv.length_squared(), 1e-6 ), rr = std::sqrt( std::max( 0., r * r - off * off ) );
			const double lu = std::max( std::min( { (double) u0.x, (double) U[ b ].x, (double) U[ c ].x } ), ue - rr ), hu = std::min( std::max( { (double) u0.x, (double) U[ b ].x, (double) U[ c ].x } ), ue + rr ), lv = std::max( std::min( { (double) u0.y, (double) U[ b ].y, (double) U[ c ].y } ), ve - rr ), hv = std::min( std::max( { (double) u0.y, (double) U[ b ].y, (double) U[ c ].y } ), ve + rr ); if ( lu >= hu || lv >= hv ) continue;
			const float hs = std::floor( h1( (float) id, 3.7f ) * 97 ); const bool on = h1( (float) id, 8.1f ) >= .35f; Vector3 up = pv.normalized(), sd = up.cross( n );
			for ( int j = (int) std::floor( lv / st ); j <= (int) std::ceil( hv / st ); j++ ) for ( int i = (int) std::floor( lu / st ); i <= (int) std::ceil( hu / st ); i++ ) {
				const float ra = h1( i + hs * 3.1f, j + 7.7f ), rb = h1( j + 3.3f, i + hs * 1.7f ), rc = h1( i + .5f * j, hs + 9.1f ); const float u = ( i + ra ) * st, v = ( j + rb ) * st; const double x = u - u0.x, y = v - u0.y, s = ( x * e2.y - y * e2.x ) / det, w = ( y * e1.x - x * e1.y ) / det; if ( s < 0 || w < 0 || s + w > 1 ) continue;
				const Vector3 p = p0 + d1 * s + d2 * w; const double dd = p.distance_to( e ); if ( dd > r ) continue; const Vector3 g = p + at + n * 6; const float open = canyon( g.x, g.y, g.z ), fine = noise_( u * .13 + hs, v * .13 + hs, 2 );
				float k = 0; if ( on ) { const float reach = 26 * std::pow( noise_( u * .012 + id * .37, .3, 2 ), 1.6f ) * ( .4f + open ), tong = noise_( u * .05 + id * .1, v * .022 + id * .1, 2 ) * 8 + fine * 4; k = 1 - ss( -.6f, .6f, v + tong - reach - 1 ); } const float hang = 1 - ss( -.5f, .3f, ( h[ 3 ] - v ) + noise_( u * .07 + 3, id * .3, 2 ) * 7 - ( h[ 15 ] >= .6f ? 6.5f : 0.f ) ); k = std::max( k, hang > .1f ? hang : 0.f ); if ( v > h[ 3 ] + 1.2f || k < .30f + .3f * rc ) continue;
				const float sc = ( .72f + .5f * rc ) * ( .55f + .45f * std::min( k * 1.3f, 1.f ) ), an = ( ra - .5f ) * 1.1f, ca = std::cos( an ) * sc, sa = std::sin( an ) * sc; const Vector3 X = sd * ca + up * sa, Y = up * ca - sd * sa, Z = n * sc, o = p + at; const float row[ 16 ] = { (float) X.x, (float) Y.x, (float) Z.x, (float) o.x, (float) X.y, (float) Y.y, (float) Z.y, (float) o.y, (float) X.z, (float) Y.z, (float) Z.z, (float) o.z, ra, rb, open, (float) dd }; out.insert( out.end(), row, row + 16 ); } }
		R.resize( out.size() ); if ( ! out.empty() ) memcpy( R.ptrw(), out.data(), out.size() * 4 ); return R;
	}
	PackedByteArray scan_pack( const PackedByteArray& a, const PackedByteArray& b, const PackedByteArray& m, int n, int skip ) const {  // a, b: colour (rgb, nothing) or the two slopes; m: height, roughness, shade above each other at half the size. Out: BC7 with every smaller size
		const int h = n / 2; const bool two = b.size() > 0, sl = two && m.size() > (int64_t) h * h * 2; const int first = sl ? 1 : 0; std::vector<uint8_t> P( (size_t) n * n * 4 ); const uint8_t *A = a.ptr(), *B = b.ptr(), *M = m.ptr(); auto at = [ & ]( int plane, int x, int y ) { const float fx = x * .5f - .25f, fy = y * .5f - .25f; const int x0 = (int) std::floor( fx ), y0 = (int) std::floor( fy ); const int u = (int) ( ( fx - x0 ) * 16 ), v = (int) ( ( fy - y0 ) * 16 ), q = h - 1; const uint8_t* s = M + (size_t) plane * h * h; const uint8_t *r0 = s + (size_t) ( y0 & q ) * h, *r1 = s + (size_t) ( ( y0 + 1 ) & q ) * h; return ( uint8_t ) ( ( ( r0[ x0 & q ] * ( 16 - u ) + r0[ ( x0 + 1 ) & q ] * u ) * ( 16 - v ) + ( r1[ x0 & q ] * ( 16 - u ) + r1[ ( x0 + 1 ) & q ] * u ) * v + 128 ) >> 8 ); };
		for ( int y = 0; y < n; y++ ) for ( int x = 0; x < n; x++ ) { const size_t i = (size_t) y * n + x; uint8_t* o = &P[ i * 4 ]; if ( two ) { o[ 0 ] = A[ i ]; o[ 1 ] = B[ i ]; o[ 2 ] = at( first, x, y ); o[ 3 ] = std::max<int>( at( first + 1, x, y ), 1 ); } else { o[ 0 ] = A[ i * 3 ]; o[ 1 ] = A[ i * 3 + 1 ]; o[ 2 ] = A[ i * 3 + 2 ]; o[ 3 ] = at( 0, x, y ); } }
		for ( ; skip > 0 && n > 4; skip--, n /= 2 ) { std::vector<uint8_t> q = bc7::half( P.data(), n, n, sl ); P.swap( q ); } PackedByteArray R; R.resize( bc7::room( n, n ) ); bc7::pack( P.data(), n, n, sl, R.ptrw() ); return R;
	}
	PackedVector2Array tiles_at( const PackedVector2Array& P, double S, int kind ) const {  // lowest and highest ground in each tile, or nothing where nothing grows
		PackedVector2Array R; R.resize( P.size() ); const double c = lsize / ( ln - 1 ); for ( int64_t t = 0; t < P.size(); t++ ) { const Vector2 p = P[ t ]; if ( p.y < TZ ) {
				float lo = 1e9f, hi = -1e9f; bool any = false; const int a0 = std::max( 0, (int) std::floor( ( p.x - tx0 ) / 2 ) ), a1 = std::min( tw / 2 - 1, (int) std::ceil( ( p.x + S - tx0 ) / 2 ) ), b0 = std::max( 0, (int) std::floor( ( p.y - tz0 ) / 2 ) ), b1 = std::min( tn / 2 - 1, (int) std::ceil( ( p.y + S - tz0 ) / 2 ) );
				if ( ! tveg.empty() ) for ( int j = b0; j <= b1; j++ ) for ( int i = a0; i <= a1; i++ ) { const int o = j * ( tw / 2 ) + i; const float y = th[ std::min( j * 2 + 1, tn - 1 ) * tw + std::min( i * 2 + 1, tw - 1 ) ]; lo = std::min( lo, y ); hi = std::max( hi, y + .2f ); any |= tveg[ o * 4 + 1 ] > 8 && ( kind != 1 || tveg[ o * 4 ] > 76 ); } R.set( t, any ? Vector2( lo, hi ) : Vector2( 1, 0 ) ); continue; } const int i0 = (int) std::floor( ( p.x + lsize * .5 ) / c ), i1 = (int) std::ceil( ( p.x + S + lsize * .5 ) / c ), j0 = (int) std::floor( ( p.y + lsize * .5 ) / c ), j1 = (int) std::ceil( ( p.y + S + lsize * .5 ) / c ); float lo = 1e9f, hi = -1e9f; bool any = false;
			for ( int j = std::max( j0, 0 ); j <= std::min( j1, ln - 1 ); j++ ) for ( int i = std::max( i0, 0 ); i <= std::min( i1, ln - 1 ); i++ ) { const int o = j * ln + i; lo = std::min( lo, (float) lh[ o ] ); hi = std::max( hi, (float) lh[ o ] ); any |= veg[ o * 4 + 1 ] > 8 && ( kind != 1 || veg[ o * 4 ] > 76 ); } R.set( t, any ? Vector2( lo, hi ) : Vector2( 1, 0 ) ); } return R; }
	Color veg_at( double x, double z ) const { if ( z < TZ && ! tveg.empty() ) { const int i = (int) ( ( x - tx0 ) / 2 ), j = (int) ( ( z - tz0 ) / 2 ); if ( i < 0 || j < 0 || i >= tw / 2 || j >= tn / 2 ) return Color( 0, 0, 0, 0 ); const uint8_t* q = &tveg[ ( j * ( tw / 2 ) + i ) * 4 ]; return Color( q[ 0 ] / 255.f * 1.3f, q[ 1 ] / 255.f, q[ 2 ] / 255.f, q[ 3 ] / 255.f ); } if ( veg.empty() ) return Color( 0, 0, 0, 0 ); const double c = lsize / ( ln - 1 ); const int o = std::clamp( (int) std::lround( ( z + lsize * .5 ) / c ), 0, ln - 1 ) * ln + std::clamp( (int) std::lround( ( x + lsize * .5 ) / c ), 0, ln - 1 ); return Color( veg[ o * 4 ] / 255.f * 1.3f, veg[ o * 4 + 1 ] / 255.f, veg[ o * 4 + 2 ] / 255.f, veg[ o * 4 + 3 ] / 255.f ); }
	// a patch of blades: every blade the same few points, told apart by where it is rooted. kind 0 blade, 1 stalk with an ear, 2 low leaf, 3 flower
	Array grass_tile( double size, int count, int seg, int kind ) {
		const bool rich = kind == 5; if ( rich ) kind = 3;  // the same flowers in the same places, with every petal its own curved sheet
		PackedVector3Array V; PackedVector2Array U, U2; PackedColorArray C; PackedInt32Array I; world::Rng g{ 7717u + (unsigned) kind * 97u + (unsigned) count }; for ( int i = 0; i < 20; i++ ) g.u();
		auto put = [ & ]( const Vector3& p, float x, float t, const Vector2& r, float a = 0, float b = 0, float d = 0 ) { V.append( p ); U.append( Vector2( x, t ) ); U2.append( r ); C.append( Color( a, b, d, 1 ) ); return (int) V.size() - 1; }; auto tri = [ & ]( int a, int b, int d ) { I.append( a ); I.append( b ); I.append( d ); };
		// where they root: tufts of every size thrown down anywhere, and single plants between them. No lattice, so no rows from any side; the far edge joins the near one
		struct Root { float x, z, r, ox, oz; }; std::vector<Root> roots; const int N = count; const double share = kind == 0 ? .56 : kind == 3 ? .45 : .35; auto wrap_ = [ & ]( double v ) { v = std::fmod( v, size ); return (float) ( v < 0 ? v + size : v ); };
		while ( (int) roots.size() < (int) ( N * share ) ) { const double X = g.u() * size, Z = g.u() * size, R = .035 + .24 * std::pow( g.u(), 2.2 ), cl = g.u(), q = .5 + g.u() * .5, sq = g.u() * 3.1416; const int m = std::max( 1, (int) ( R * R * 3.1416 * ( N / ( size * size ) ) * ( 1.3 + 2.2 * g.u() ) ) ); for ( int i = 0; i < m && (int) roots.size() < N; i++ ) { const double A = g.u() * 6.2832, d = R * std::sqrt( -.55 * std::log( std::max( g.u(), 1e-4 ) ) ), u = std::cos( A ) * d, v = std::sin( A ) * d * q, x = u * std::cos( sq ) - v * std::sin( sq ), z = u * std::sin( sq ) + v * std::cos( sq ); roots.push_back( { wrap_( X + x ), wrap_( Z + z ), (float) cl, (float) std::clamp( x / .3, -1., 1. ), (float) std::clamp( z / .3, -1., 1. ) } ); } }
		while ( (int) roots.size() < N ) { double bx = 0, bz = 0, bd = -1; for ( int t = 0; t < 3; t++ ) { const double x = g.u() * size, z = g.u() * size; double d = 1e9; for ( int q = std::max( 0, (int) roots.size() - 60 ); q < (int) roots.size(); q++ ) d = std::min( d, std::hypot( roots[ q ].x - x, roots[ q ].z - z ) ); if ( d > bd ) { bd = d; bx = x; bz = z; } } roots.push_back( { (float) bx, (float) bz, (float) g.u(), 0, 0 } ); }
		for ( int a = N - 1; a > 0; a-- ) std::swap( roots[ a ], roots[ (int) ( g.u() * ( a + .999 ) ) % ( a + 1 ) ] );
		for ( const Root& R_ : roots ) { const Vector2 r( R_.x, R_.z ); const Vector3 at( r.x, .4f, r.y ); int l = -1, m = -1; const int S = kind == 3 ? 3 : seg; const float ca = R_.r, cb = R_.ox * .5f + .5f, cc = R_.oz * .5f + .5f;
			for ( int y = 0; y <= S; y++ ) { const float t = (float) y / S; float w = 1; if ( kind == 1 ) { const float e = ( t - .62f ) / .38f; w = e < 0 ? .42f : ( std::sin( std::min( e * 1.12f, 1.f ) * 3.1416f ) * 2.7f * ( y & 1 ? 1.f : .42f ) + .3f ) * ( 1 - .6f * e ); } if ( kind == 2 ) w = std::sin( ( .06f + t * .94f ) * 3.1416f );
				if ( y == S && kind != 3 ) { const int q = put( at, 0, 1, r, ca, cb, cc ); tri( l, m, q ); } else { const int p = kind == 3 ? put( at, -w, t, r ) : put( at, -w, t, r, ca, cb, cc ), q = kind == 3 ? put( at, w, t, r ) : put( at, w, t, r, ca, cb, cc ); if ( y ) { tri( l, m, p ); tri( m, q, p ); } l = p; m = q; } }
			if ( rich ) {  // place in the petal instead of a point: which one, across, along
				static const float al[ 4 ] = { 0, .42f, .80f, 1 }; for ( int q = 0; q < seg; q++ ) { int k[ 12 ]; for ( int y = 0; y < 4; y++ ) for ( int x = 0; x < 3; x++ ) k[ y * 3 + x ] = put( Vector3( q, x - 1.f, al[ y ] ), 0, 1, r, 1, 0, 0 ); for ( int y = 0; y < 3; y++ ) for ( int x = 0; x < 2; x++ ) { const int o = y * 3 + x; tri( k[ o ], k[ o + 1 ], k[ o + 3 ] ); tri( k[ o + 1 ], k[ o + 4 ], k[ o + 3 ] ); } }
				int d[ 3 ][ 9 ]; for ( int y = 0; y < 3; y++ ) for ( int x = 0; x < 9; x++ ) d[ y ][ x ] = put( Vector3( x * .7853982f, y * .5f, 0 ), 0, 1, r, 1, 1, 1 ); for ( int y = 0; y < 2; y++ ) for ( int x = 0; x < 8; x++ ) { tri( d[ y ][ x ], d[ y ][ x + 1 ], d[ y + 1 ][ x ] ); if ( y == 0 ) tri( d[ y ][ x + 1 ], d[ y + 1 ][ x + 1 ], d[ y + 1 ][ x ] ); }
			} else
			if ( kind == 3 ) { const int mid = put( Vector3( 0, 0, 0 ), 0, 1, r, 1, 0, 1 ); const int P = seg; for ( int q = 0; q < P; q++ ) { const float A = 6.2832f * q / P, h = 3.1416f / P; auto at_ = [ & ]( float ang, float rad ) { return Vector3( std::cos( ang ) * rad, 0, std::sin( ang ) * rad ); }; const int c0 = put( at_( A - h * .55f, .30f ), 0, 1, r, 1, .3f, 0 ), c1 = put( at_( A + h * .55f, .30f ), 0, 1, r, 1, .3f, 0 ), e0 = put( at_( A - h * .8f, .82f ), 0, 1, r, 1, .82f, 0 ), e1 = put( at_( A + h * .8f, .82f ), 0, 1, r, 1, .82f, 0 ), tip = put( at_( A, 1.f ), 0, 1, r, 1, 1, 0 ); tri( mid, c0, c1 ); tri( c0, e0, c1 ); tri( c1, e0, e1 ); tri( e0, tip, e1 ); } }
		}
		Array A; A.resize( 13 ); A[ 0 ] = V; A[ 4 ] = U; A[ 5 ] = U2; A[ 3 ] = C; A[ 12 ] = I; return A;
	}
	Ref<Image> shore_image() { std::vector<float> h( lh.begin(), lh.end() ); sd = waves::shore( h, ln, (float) ( lsize / ( ln - 1 ) ), 90 ); PackedByteArray b; b.resize( ln * ln * 2 ); uint16_t* w = (uint16_t*) b.ptrw(); for ( int i = 0; i < ln * ln; i++ ) w[ i ] = waves::half( sd[ i ] ); return Image::create_from_data( ln, ln, false, Image::FORMAT_RH, b ); }
	double shore_at( double x, double z ) const { if ( sd.empty() ) return 90; const double c = lsize / ( ln - 1 ), gx = std::clamp( ( x + lsize * .5 ) / c, 0., ln - 1.001 ), gy = std::clamp( ( z + lsize * .5 ) / c, 0., ln - 1.001 ); const int i = (int) gx, j = (int) gy, o = j * ln + i; const double u = gx - i, v = gy - j; return ( sd[ o ] * ( 1 - u ) + sd[ o + 1 ] * u ) * ( 1 - v ) + ( sd[ o + ln ] * ( 1 - u ) + sd[ o + ln + 1 ] * u ) * v; }
	static uint16_t half( double v ) { return waves::half( (float) v ); }
	// ---- the ground round the player remembers: prints in sand and mud, flattened grass, drips. Wraps round like a treadmill.
	enum { GN = 512 }; std::vector<float> gr = std::vector<float>( GN * GN * 3 ), gcut = std::vector<float>( GN * GN ); double gdx = .04, gcx = 1e9, gcy = 1e9; PackedByteArray gpx; bool gdirty = true;
	static int wrap( int a ) { return ( ( a % GN ) + GN ) % GN; }
	void ground_stamp( double x, double y, double along, double across, double yaw, double print, double press, double wet ) {
		const double c = std::cos( yaw ), s = std::sin( yaw ), R = std::max( along, across ) * 1.35; const int i0 = (int) std::floor( ( x - R ) / gdx ), i1 = (int) std::ceil( ( x + R ) / gdx ), j0 = (int) std::floor( ( y - R ) / gdx ), j1 = (int) std::ceil( ( y + R ) / gdx );
		if ( i1 - i0 > GN / 2 ) return;
		for ( int j = j0; j <= j1; j++ ) for ( int i = i0; i <= i1; i++ ) {
			const double dx = ( i + .5 ) * gdx - x, dy = ( j + .5 ) * gdx - y, u = ( dx * c + dy * s ) / along, v = ( -dx * s + dy * c ) / across, q = std::sqrt( u * u + v * v ); if ( q > 1.35 ) continue;
			const double in = std::clamp( ( 1.08 - q ) / .16, 0., 1. ), rim = std::exp( -std::pow( ( q - 1.16 ) / .1, 2 ) ); float* g = &gr[ ( wrap( j ) * GN + wrap( i ) ) * 3 ];
			if ( print > 0 ) g[ 0 ] = (float) std::clamp( std::min( (double) g[ 0 ], in > 0 ? .5 - .5 * in * print : 1. ) + .16 * rim * print * ( 1 - in ), 0., 1. );
			g[ 1 ] = (float) std::max( (double) g[ 1 ], press * std::clamp( 1.35 - q, 0., 1. ) ); g[ 2 ] = (float) std::max( (double) g[ 2 ], wet * in );
		}
		gdirty = true;
	}
	int ground_cut( double x0, double y0, double x1, double y1, double r, double to ) {  // a blade went through here: stalks end at this part of their height; answers how many cells were shorn
		const double L = std::hypot( x1 - x0, y1 - y0 ); const int m = std::max( 1, (int) ( L / ( r * .5 ) ) ), R = (int) std::ceil( r / gdx ); int k = 0; for ( int q = 0; q <= m; q++ ) { const double x = x0 + ( x1 - x0 ) * q / m, y = y0 + ( y1 - y0 ) * q / m; if ( std::fabs( x - gcx ) > GN * gdx * .48 || std::fabs( y - gcy ) > GN * gdx * .48 ) continue; const int ci = (int) std::floor( x / gdx ), cj = (int) std::floor( y / gdx ); for ( int j = -R; j <= R; j++ ) for ( int i = -R; i <= R; i++ ) if ( i * i + j * j <= R * R ) { float& g = gcut[ wrap( cj + j ) * GN + wrap( ci + i ) ]; const float t = (float) ( 1 - to ); if ( g < t - .02f ) { g = t; k++; } } } return k; }
	Ref<Image> ground_step( double dt, double x, double y, double wash ) {  // wash: how fast wind and rain smooth the prints, 1/s
		const int ci = (int) std::floor( x / gdx ), cj = (int) std::floor( y / gdx ), oi = (int) std::floor( gcx / gdx ), oj = (int) std::floor( gcy / gdx ), H = GN / 2; const bool jump = !( std::abs( x - gcx ) < ( GN - 2 ) * gdx && std::abs( y - gcy ) < ( GN - 2 ) * gdx );
		auto clear = [ & ]( int i, int j ) { float* g = &gr[ ( wrap( j ) * GN + wrap( i ) ) * 3 ]; g[ 0 ] = .5f; g[ 1 ] = g[ 2 ] = 0; gcut[ wrap( j ) * GN + wrap( i ) ] = 0; };
		if ( jump ) { for ( int k = 0; k < GN * GN; k++ ) { gr[ k * 3 ] = .5f; gr[ k * 3 + 1 ] = gr[ k * 3 + 2 ] = 0; gcut[ k ] = 0; } } else {
			for ( int d = std::min( ci, oi ); d < std::max( ci, oi ); d++ ) for ( int j = 0; j < GN; j++ ) clear( d + H, j );
			for ( int d = std::min( cj, oj ); d < std::max( cj, oj ); d++ ) for ( int i = 0; i < GN; i++ ) clear( i, d + H );
		}
		gcx = x; gcy = y; if ( gpx.size() == 0 ) gpx.resize( GN * GN * 4 );
		const float a = (float) std::exp( -wash * dt ), b = (float) std::exp( -.35 * dt ), c = (float) std::exp( -.05 * dt ), e4 = (float) std::exp( -.004 * dt ); uint8_t* o = gpx.ptrw();
		for ( int k = 0; k < GN * GN; k++ ) { float* g = &gr[ k * 3 ]; g[ 0 ] = .5f + ( g[ 0 ] - .5f ) * a; g[ 1 ] *= b; g[ 2 ] *= c; o[ k * 4 ] = (uint8_t) ( g[ 0 ] * 255 + .5f ); o[ k * 4 + 1 ] = (uint8_t) ( g[ 1 ] * 255 + .5f ); o[ k * 4 + 2 ] = (uint8_t) ( g[ 2 ] * 255 + .5f ); gcut[ k ] *= e4; o[ k * 4 + 3 ] = (uint8_t) ( ( 1 - gcut[ k ] ) * 255 + .5f ); }
		return Image::create_from_data( GN, GN, false, Image::FORMAT_RGBA8, gpx );
	}
	// ---- a blow on anything: material, mass, size, wetness; then the thing that hits
	Dictionary strike( int mat, double mass, double size, double wet, double thick, int bmat, double bmass, double bspeed, double edge, double sharp ) {
		world::Thing t; t.mat = (world::Mat) mat; t.mass = mass; t.size = size; t.wet = wet; auto r = world::strike( t, { bmass, bspeed, edge, sharp, (world::Mat) bmat }, thick );
		Dictionary d; d[ "out" ] = (int) r.out; d[ "depth" ] = r.depth; d[ "bounce" ] = r.bounce; d[ "loud" ] = r.loud; d[ "bits" ] = r.bits; d[ "broken" ] = t.broken; d[ "damage" ] = t.damage; return d;
	}
	// ---- trees
	int tree_add( double dia, double height, double crown ) { world::Tree t; t.dia = dia; t.height = height; t.crown = crown; trees.push_back( t ); return (int) trees.size() - 1; }
	double tree_chop( int i, int bmat, double mass, double speed, double edge, double sharp, double dir ) { if ( i < 0 || i >= (int) trees.size() ) return 0; trees[ i ].chop( { mass, speed, edge, sharp, (world::Mat) bmat }, dir ); return trees[ i ].cut / trees[ i ].dia; }
	double tree_mass( int i ) { return i >= 0 && i < (int) trees.size() ? trees[ i ].mass() : 0; }
	Array tree_step( int i, double dt ) {  // 0 standing 1 falling 2 landed now 3 down; angle; heading; leaves; energy
		Array a; if ( i < 0 || i >= (int) trees.size() ) return a;
		auto& t = trees[ i ]; const bool was = t.down, land = t.step( dt, w.w ); a.append( land ? 2 : was ? 3 : t.falling ? 1 : 0 ); a.append( t.angle ); a.append( t.fallDir ); a.append( t.leaves ); a.append( t.hitEnergy ); return a;
	}
	// ---- things that warm, soak, burn and blow away; animals that hear
	int thing_add( int mat, double mass, double size, double x, double y, double z, bool fixed ) { world::Thing t; t.mat = (world::Mat) mat; t.mass = mass; t.size = size; t.x = x; t.y = y; t.z = z; t.fixed = fixed; if ( ! spare.empty() ) { const int i = spare.back(); spare.pop_back(); w.things[ i ] = t; return i; } w.things.push_back( t ); return (int) w.things.size() - 1; }
	std::vector<int> spare; void thing_drop( int i ) { if ( i < 0 || i >= (int) w.things.size() ) return; w.things[ i ].x = w.things[ i ].y = 9e6; w.things[ i ].fixed = true; spare.push_back( i ); }  // its number can be used again
	void thing_move( int i, double x, double y, double z ) { if ( i >= 0 && i < (int) w.things.size() ) { w.things[ i ].x = x; w.things[ i ].y = y; w.things[ i ].z = z; } }
	void thing_heat( int i, double joules ) { if ( i >= 0 && i < (int) w.things.size() ) w.heat( w.things[ i ], joules ); }
	Array thing( int i ) { Array a; if ( i < 0 || i >= (int) w.things.size() ) return a; auto& t = w.things[ i ]; a.append( t.tempC ); a.append( t.wet ); a.append( t.fuel ); a.append( t.burning ); a.append( t.broken ); return a; }
	int animal_add( double x, double y, double nerve, double top ) { world::Animal a; a.x = x; a.y = y; a.nerve = nerve; a.top = top; w.animals.push_back( a ); return (int) w.animals.size() - 1; }
	void animal_move( int i, double x, double y ) { if ( i >= 0 && i < (int) w.animals.size() ) { w.animals[ i ].x = x; w.animals[ i ].y = y; } }
	double animal_fear( int i ) { return i >= 0 && i < (int) w.animals.size() ? w.animals[ i ].fear : 0; }
	void noise( double x, double y, double db ) { w.noise( x, y, db ); }
	void lightning( double x, double y ) { w.lightning( x, y ); }
	Array world_step( double dt ) { w.step( dt ); Array a; for ( auto& e : w.events ) { Array b; b.append( (int) e.what ); b.append( e.who ); b.append( e.amount ); a.append( b ); } w.events.clear(); return a; }
protected:
	// ---- a skin fine enough to be worked in relief: the part of a mesh below `top`, its edges halved until none is longer than `edge`.
	// Whether an edge is halved depends on that edge alone, so neighbours always agree and no crack opens.
	Array dense( Array in, double top, double edge ) {
		const PackedVector3Array V = in[ 0 ], N = in[ 1 ]; const PackedFloat32Array T = in[ 2 ]; const PackedColorArray C = in[ 3 ]; const PackedVector2Array U = in[ 4 ]; const PackedInt32Array I = in[ 12 ];
		struct P { Vector3 v, n; float t[ 4 ]; Color c; Vector2 u; }; std::vector<P> A( V.size() ); const bool ht = T.size() == V.size() * 4, hc = C.size() == V.size(), hu = U.size() == V.size();
		for ( int i = 0; i < V.size(); i++ ) { P& p = A[ i ]; p.v = V[ i ]; p.n = N[ i ]; for ( int k = 0; k < 4; k++ ) p.t[ k ] = ht ? T[ i * 4 + k ] : float( k == 0 || k == 3 ); p.c = hc ? C[ i ] : Color( 0, 0, 0, 1 ); p.u = hu ? U[ i ] : Vector2(); }
		std::vector<int> F; const int n = I.size() ? I.size() : V.size(); for ( int i = 0; i + 2 < n; i += 3 ) { int k[ 3 ]; for ( int j = 0; j < 3; j++ ) k[ j ] = I.size() ? I[ i + j ] : i + j; if ( std::min( { A[ k[ 0 ] ].v.y, A[ k[ 1 ] ].v.y, A[ k[ 2 ] ].v.y } ) < top ) F.insert( F.end(), k, k + 3 ); }
		for ( int pass = 0; pass < 9; pass++ ) {
			std::unordered_map<uint64_t, int> M; std::vector<int> G; G.reserve( F.size() * 2 ); bool any = false;
			auto mid = [ & ]( int a, int b ) -> int { if ( A[ a ].v.distance_to( A[ b ].v ) <= edge ) return -1; const uint64_t key = ( uint64_t( std::min( a, b ) ) << 32 ) | uint32_t( std::max( a, b ) ); auto it = M.find( key ); if ( it != M.end() ) return it->second;
				const P x = A[ a ], y = A[ b ]; P m; m.v = ( x.v + y.v ) * .5f; m.n = ( x.n + y.n ).normalized(); for ( int k = 0; k < 4; k++ ) m.t[ k ] = k == 3 ? x.t[ 3 ] : ( x.t[ k ] + y.t[ k ] ) * .5f; m.c = x.c.lerp( y.c, .5f ); m.u = ( x.u + y.u ) * .5f; A.push_back( m ); any = true; return M[ key ] = int( A.size() ) - 1; };
			for ( size_t i = 0; i < F.size(); i += 3 ) {
				int a = F[ i ], b = F[ i + 1 ], c = F[ i + 2 ], x = mid( a, b ), y = mid( b, c ), z = mid( c, a ); auto t = [ & ]( int p, int q, int r ) { G.push_back( p ); G.push_back( q ); G.push_back( r ); }; const int k = ( x >= 0 ) + ( y >= 0 ) + ( z >= 0 );
				if ( k == 0 ) t( a, b, c ); else if ( k == 3 ) { t( a, x, z ); t( x, b, y ); t( z, y, c ); t( x, y, z ); }
				else { while ( ! ( k == 1 ? x >= 0 : z < 0 ) ) { int q = a; a = b; b = c; c = q; q = x; x = y; y = z; z = q; } if ( k == 1 ) { t( a, x, c ); t( x, b, c ); } else { t( x, b, y ); t( a, x, y ); t( a, y, c ); } }
			}
			F.swap( G ); if ( ! any || F.size() > 900000 ) break;
		}
		PackedVector3Array v, no; PackedFloat32Array ta; PackedColorArray co; PackedVector2Array uv; PackedInt32Array ix; const int m = int( A.size() ); v.resize( m ); no.resize( m ); ta.resize( m * 4 ); co.resize( m ); uv.resize( m ); ix.resize( F.size() );
		for ( int i = 0; i < m; i++ ) { v[ i ] = A[ i ].v; no[ i ] = A[ i ].n; for ( int k = 0; k < 4; k++ ) ta[ i * 4 + k ] = A[ i ].t[ k ]; co[ i ] = A[ i ].c; uv[ i ] = A[ i ].u; } memcpy( ix.ptrw(), F.data(), F.size() * 4 );
		Array o; o.resize( 13 ); o[ 0 ] = v; o[ 1 ] = no; o[ 2 ] = ta; o[ 3 ] = co; o[ 4 ] = uv; o[ 12 ] = ix; return o;
	}
	// ---- hard things of the town: cars, lamps, crates. Rows of 12: model, x, y, z, yaw, pitch, roll, scale, chance, paint, how old, how it stands (0 laid on the ground as it slopes, 1 upright on it, 2 at the height given)
	struct Thing { int m; bool hid; Vector3 o; float T[ 16 ]; }; std::vector<Thing> stuff; int kinds_ = 0;
	void things_set( const PackedFloat32Array& r, const PackedFloat32Array& dims ) {  // dims: half width, half length of every model
		const int n = r.size() / 12; kinds_ = dims.size() / 2; stuff.resize( n ); const float* q = r.ptr();
		for ( int i = 0; i < n; i++, q += 12 ) {
			Thing& t = stuff[ i ]; t.m = (int) q[ 0 ]; t.hid = false; Vector3 o( q[ 1 ], q[ 2 ], q[ 3 ] ); const double cy = std::cos( q[ 4 ] ), sy = std::sin( q[ 4 ] ), s = q[ 7 ]; Vector3 X( cy, 0, -sy ), Z( sy, 0, cy ), Y( 0, 1, 0 );
			if ( q[ 11 ] < 1.5f ) {
				if ( q[ 11 ] < .5f ) {  // four corners on the ground
					const double w = std::max( dims[ t.m * 2 ] * s * .8, .08 ), l = std::max( dims[ t.m * 2 + 1 ] * s * .66, .08 ); auto h = [ & ]( double a, double b ) { const Vector3 p = o + X * a + Z * b; return ground_at( p.x, p.z ); }; const double a = h( -w, -l ), b = h( w, -l ), c = h( -w, l ), d = h( w, l );
					o.y += ( a + b + c + d ) * .25; X.y = std::clamp( ( b + d - a - c ) / ( 4 * w ), -.6, .6 ); Z.y = std::clamp( ( c + d - a - b ) / ( 4 * l ), -.6, .6 ); X.normalize(); Y = Z.cross( X ).normalized(); Z = X.cross( Y ).normalized();
				} else o.y += ground_at( o.x, o.z );
			}
			Basis B; B.set_column( 0, X ); B.set_column( 1, Y ); B.set_column( 2, Z ); B = B * Basis::from_euler( Vector3( q[ 5 ], 0, q[ 6 ] ) ); put_( t, Transform3D( B.scaled_local( Vector3( s, s, s ) ), o ) ); t.T[ 12 ] = q[ 8 ]; t.T[ 13 ] = 0; t.T[ 14 ] = q[ 9 ]; t.T[ 15 ] = q[ 10 ];
		}
	}
	void put_( Thing& t, const Transform3D& x ) { t.o = x.origin; for ( int r = 0; r < 3; r++ ) { for ( int c = 0; c < 3; c++ ) t.T[ r * 4 + c ] = x.basis.rows[ r ][ c ]; t.T[ r * 4 + 3 ] = x.origin[ r ]; } }
	Array things_near( const Vector3& e, const PackedFloat32Array& reach ) const {  // for every model three lists: near, middle, far
		std::vector<std::vector<float>> L( kinds_ * 3 ); for ( const Thing& t : stuff ) { if ( t.hid ) continue; const float* r = reach.ptr() + t.m * 3; const double dx = t.o.x - e.x, dz = t.o.z - e.z; if ( std::abs( dx ) > r[ 2 ] || std::abs( dz ) > r[ 2 ] ) continue; const double d = t.o.distance_to( e ) / std::max( 1.f, t.T[ 5 ] ); const int k = d < r[ 0 ] ? 0 : d < r[ 1 ] ? 1 : d < r[ 2 ] ? 2 : 3; if ( k < 3 ) { auto& v = L[ t.m * 3 + k ]; v.insert( v.end(), t.T, t.T + 16 ); } }
		Array A; A.resize( L.size() ); for ( size_t i = 0; i < L.size(); i++ ) { PackedFloat32Array p; p.resize( L[ i ].size() ); if ( ! L[ i ].empty() ) memcpy( p.ptrw(), L[ i ].data(), L[ i ].size() * 4 ); A[ i ] = p; } return A;
	}
	PackedInt32Array things_round( const Vector3& p, double r ) const { PackedInt32Array R; for ( size_t i = 0; i < stuff.size(); i++ ) { const Thing& t = stuff[ i ]; if ( ! t.hid && std::abs( t.o.x - p.x ) < r && std::abs( t.o.z - p.z ) < r && std::abs( t.o.y - p.y ) < r + 6 ) R.push_back( i ); } return R; }
	// ---- the way to the hero from everywhere round him: one cell a metre, houses, cars and drops shut. Worked out beside the picture, taken over when done
	std::vector<uint8_t> hstop; std::vector<float> hdim, hdist, hnew; double hx0 = 0, hz0 = 0, nx0 = 0, nz0 = 0; enum { HN = 200 };
	void horde_solid( const PackedByteArray& kinds, const PackedFloat32Array& dims ) { hstop.assign( kinds.ptr(), kinds.ptr() + kinds.size() ); hdim.assign( dims.ptr(), dims.ptr() + dims.size() ); }
	void horde_work( const Vector3& hero ) {
		const int N = HN; nx0 = std::floor( hero.x ) - N / 2; nz0 = std::floor( hero.z ) - N / 2; std::vector<float> h( N * N ), cost( N * N, 1.f ); std::vector<uint8_t> shut( N * N, 0 );
		for ( int j = 0; j < N; j++ ) for ( int i = 0; i < N; i++ ) { const double x = nx0 + i + .5, z = nz0 + j + .5; h[ j * N + i ] = (float) ground_at( x, z ); if ( h[ j * N + i ] < -.35f ) shut[ j * N + i ] = 1;
			if ( z < TZ && ! ttop.empty() ) { for ( int q = 0; q < 4; q++ ) { const int a = std::clamp( (int) ( ( x + ( q & 1 ? .7 : -.7 ) - tx0 ) / 2 ), 0, tw / 2 - 1 ), b = std::clamp( (int) ( ( z + ( q & 2 ? .7 : -.7 ) - tz0 ) / 2 ), 0, tn / 2 - 1 ); if ( ttop[ b * ( tw / 2 ) + a ] > h[ j * N + i ] + 1.5f ) shut[ j * N + i ] = 1; } } }
		for ( int j = 0; j < N - 1; j++ ) for ( int i = 0; i < N - 1; i++ ) if ( std::abs( h[ j * N + i ] - h[ j * N + i + 1 ] ) > 1.2f || std::abs( h[ j * N + i ] - h[ j * N + N + i ] ) > 1.2f ) shut[ j * N + i ] = 1;
		for ( const Thing& t : stuff ) {
			if ( t.hid || t.m >= (int) hstop.size() || ! hstop[ t.m ] ) continue; if ( std::abs( t.o.x - hero.x ) > N / 2 + 6 || std::abs( t.o.z - hero.z ) > N / 2 + 6 ) continue; if ( t.o.y > ground_at( t.o.x, t.o.z ) + 1.6 ) continue;
			const double s = std::max( .2f, t.T[ 5 ] ), w = hdim[ t.m * 2 ] * s + .25, l = hdim[ t.m * 2 + 1 ] * s + .25; Vector3 X( t.T[ 0 ], 0, t.T[ 8 ] ), Z( t.T[ 2 ], 0, t.T[ 10 ] ); X.normalize(); Z.normalize();
			for ( double a = -w; a <= w; a += .5 ) for ( double b = -l; b <= l; b += .5 ) { const Vector3 p = t.o + X * a + Z * b; const int i = (int) std::floor( p.x - nx0 ), j = (int) std::floor( p.z - nz0 ); if ( i >= 0 && j >= 0 && i < N && j < N ) shut[ j * N + i ] = 1; }
		}
		for ( int j = 1; j < N - 1; j++ ) for ( int i = 1; i < N - 1; i++ ) { int c = 0; for ( int b = -1; b <= 1; b++ ) for ( int a = -1; a <= 1; a++ ) c += shut[ ( j + b ) * N + i + a ]; if ( c ) cost[ j * N + i ] = 1.f + .35f * c; }
		hnew.assign( N * N, 1e9f ); typedef std::pair<float, int> E; std::priority_queue<E, std::vector<E>, std::greater<E>> Q; const int s0 = N / 2 * N + N / 2; for ( int b = -1; b <= 1; b++ ) for ( int a = -1; a <= 1; a++ ) { hnew[ s0 + b * N + a ] = (float) std::hypot( a, b ); Q.push( { hnew[ s0 + b * N + a ], s0 + b * N + a } ); }
		while ( ! Q.empty() ) { const E e = Q.top(); Q.pop(); if ( e.first > hnew[ e.second ] ) continue; const int i = e.second % N, j = e.second / N; for ( int b = -1; b <= 1; b++ ) for ( int a = -1; a <= 1; a++ ) { const int x = i + a, y = j + b; if ( ( ! a && ! b ) || x < 0 || y < 0 || x >= N || y >= N ) continue; const int o = y * N + x; if ( shut[ o ] || ( a && b && ( shut[ j * N + x ] || shut[ y * N + i ] ) ) ) continue; const float d = e.first + ( a && b ? 1.414f : 1.f ) * cost[ o ]; if ( d < hnew[ o ] ) { hnew[ o ] = d; Q.push( { d, o } ); } } }
	}
	void horde_take() { hdist.swap( hnew ); hx0 = nx0; hz0 = nz0; }
	Vector3 horde_way( double x, double z ) const {  // where to go from here (x, z) and how far it is on foot (y); y < 0: no way known
		const int N = HN; int i = (int) std::floor( x - hx0 ), j = (int) std::floor( z - hz0 ); if ( hdist.empty() || i < 4 || j < 4 || i >= N - 4 || j >= N - 4 ) return Vector3( 0, -1, 0 );
		const float here = hdist[ j * N + i ]; if ( here >= 1e8f ) {  // inside a wall's edge: out by the nearest door
			float b0 = 1e9f; int bi = 0, bj = 0; for ( int b = -4; b <= 4; b++ ) for ( int a = -4; a <= 4; a++ ) { const float d = hdist[ ( j + b ) * N + i + a ] + 6 * (float) std::hypot( a, b ); if ( d < b0 ) { b0 = d; bi = a; bj = b; } } if ( b0 >= 1e8f ) return Vector3( 0, -1, 0 ); const double l = std::hypot( bi, bj ); return Vector3( bi / l, b0, bj / l ); }
		for ( int s = 0; s < 3; s++ ) { float b0 = hdist[ j * N + i ]; int bi = 0, bj = 0; for ( int b = -1; b <= 1; b++ ) for ( int a = -1; a <= 1; a++ ) { if ( ! a && ! b ) continue; const int p = i + a, q = j + b; if ( p < 1 || q < 1 || p >= N - 1 || q >= N - 1 ) continue; const float d = hdist[ q * N + p ]; if ( d >= b0 || ( a && b && ( hdist[ j * N + p ] >= 1e8f || hdist[ q * N + i ] >= 1e8f ) ) ) continue; b0 = d; bi = a; bj = b; } if ( ! bi && ! bj ) break; i += bi; j += bj; }
		const double gx = hx0 + i + .5 - x, gz = hz0 + j + .5 - z, l = std::hypot( gx, gz ); return l < .05 ? Vector3( 0, here, 0 ) : Vector3( gx / l, here, gz / l );
	}
	bool horde_open( double x, double z ) const { const int N = HN, i = (int) std::floor( x - hx0 ), j = (int) std::floor( z - hz0 ); return ! hdist.empty() && i >= 0 && j >= 0 && i < N && j < N && hdist[ j * N + i ] < 1e8f; }
	PackedFloat32Array things_cards( const Vector3& e, double reach, const PackedByteArray& kinds ) const {  // where the sky does not come in under things: a dark card for each
		PackedFloat32Array R; for ( const Thing& t : stuff ) { if ( t.hid || t.m >= kinds.size() || ! kinds[ t.m ] || std::abs( t.o.x - e.x ) > reach || std::abs( t.o.z - e.z ) > reach || t.o.y > ground_at( t.o.x, t.o.z ) + .5 ) continue;
			const double s = t.T[ 5 ] > .2 ? std::sqrt( t.T[ 1 ] * t.T[ 1 ] + t.T[ 5 ] * t.T[ 5 ] + t.T[ 9 ] * t.T[ 9 ] ) : 1, w = hdim[ t.m * 2 ] * s, l = hdim[ t.m * 2 + 1 ] * s, W = ( w + .7 ) / s, D = ( l + .7 ) / s; const float* T = t.T; const float q[ 16 ] = { (float) ( T[ 0 ] * W ), T[ 1 ], (float) ( T[ 2 ] * D ), T[ 3 ], (float) ( T[ 4 ] * W ), T[ 5 ], (float) ( T[ 6 ] * D ), T[ 7 ], (float) ( T[ 8 ] * W ), T[ 9 ], (float) ( T[ 10 ] * D ), T[ 11 ], (float) w, (float) l, 0, 0 }; const int at = R.size(); R.resize( at + 16 ); memcpy( R.ptrw() + at, q, 64 ); }
		return R;
	}
	int things_kind( int i ) const { return stuff[ i ].m; }
	Transform3D things_at( int i ) const { const float* T = stuff[ i ].T; return Transform3D( Basis( T[ 0 ], T[ 1 ], T[ 2 ], T[ 4 ], T[ 5 ], T[ 6 ], T[ 8 ], T[ 9 ], T[ 10 ] ), stuff[ i ].o ); }
	void things_put( int i, const Transform3D& x ) { put_( stuff[ i ], x ); }
	void things_hide( int i, bool h ) { stuff[ i ].hid = h; }
	void things_mark( int i, int slot, float v ) { stuff[ i ].T[ 12 + slot ] = v; }
	float things_tell( int i, int slot ) const { return stuff[ i ].T[ 12 + slot ]; }
	Array mesh_open( const PackedByteArray& b, int64_t at, int nv, int ni, const Vector3& lo, const Vector3& size ) const {  // places in 16 bits, normals folded onto a square, picture places in 16 bits
		const uint8_t* p = b.ptr() + at; PackedVector3Array V, N; PackedVector2Array U; PackedInt32Array I; V.resize( nv ); N.resize( nv ); U.resize( nv ); I.resize( ni ); Vector3 *v = V.ptrw(), *n = N.ptrw(); Vector2* u = U.ptrw(); int32_t* x = I.ptrw(); const uint16_t* q = (const uint16_t*) p; const int16_t* o = (const int16_t*) ( q + nv * 3 ); const uint16_t* t = (const uint16_t*) ( o + nv * 2 ); const uint16_t* f = t + nv * 2;
		for ( int i = 0; i < nv; i++ ) { v[ i ] = lo + Vector3( q[ i * 3 ], q[ i * 3 + 1 ], q[ i * 3 + 2 ] ) / 65535. * size; double a = o[ i * 2 ] / 32767., c = o[ i * 2 + 1 ] / 32767., z = 1 - std::abs( a ) - std::abs( c ); if ( z < 0 ) { const double k = ( 1 - std::abs( c ) ) * ( a < 0 ? -1 : 1 ); c = ( 1 - std::abs( a ) ) * ( c < 0 ? -1 : 1 ); a = k; } n[ i ] = Vector3( a, c, z ).normalized(); u[ i ] = Vector2( t[ i * 2 ] / 65535., t[ i * 2 + 1 ] / 65535. ); }
		for ( int i = 0; i < ni; i++ ) x[ i ] = f[ i ]; Array A; A.push_back( V ); A.push_back( N ); A.push_back( U ); A.push_back( I ); return A;
	}
	// ---- gear on a body. The body: per bone a sleeve whose radius goes by height and direction (pipeline/gear_fit.py). Gear is pushed out of it, sliding and turning about its hold
	struct Sleeve { Vector3 o, d, u, v; double L; Transform3D x, back; Vector3 ow, dw; double rm = 0; }; std::vector<Sleeve> slv; std::vector<float> slr; int snt = 0, sna = 0; std::vector<std::vector<Vector3>> gear;
	void gear_body( const PackedFloat32Array& seg, const PackedFloat32Array& r, int nt, int na ) { slv.clear(); gear.clear(); for ( int i = 0; i + 9 < seg.size(); i += 10 ) { Sleeve q; q.o = Vector3( seg[ i ], seg[ i + 1 ], seg[ i + 2 ] ); q.d = Vector3( seg[ i + 3 ], seg[ i + 4 ], seg[ i + 5 ] ); q.u = Vector3( seg[ i + 6 ], seg[ i + 7 ], seg[ i + 8 ] ); q.v = q.d.cross( q.u ); q.L = seg[ i + 9 ]; slv.push_back( q ); } slr.assign( r.ptr(), r.ptr() + r.size() ); snt = nt; sna = na; for ( size_t k = 0; k < slv.size(); k++ ) { float m = 0; for ( int i = 0; i < nt * na; i++ ) m = std::max( m, slr[ k * nt * na + i ] ); slv[ k ].rm = ( m + .06 ) * ( m + .06 ); } }
	int gear_item( const PackedFloat32Array& p ) { std::vector<Vector3> V; for ( int i = 0; i + 2 < p.size(); i += 3 ) V.push_back( Vector3( p[ i ], p[ i + 1 ], p[ i + 2 ] ) ); gear.push_back( V ); return (int) gear.size() - 1; }
	void gear_pose( const Array& a ) { for ( int i = 0; i < (int) slv.size() && i < a.size(); i++ ) { slv[ i ].x = a[ i ]; slv[ i ].x.basis.orthonormalize(); slv[ i ].back = slv[ i ].x.inverse(); slv[ i ].ow = slv[ i ].x.xform( slv[ i ].o ); slv[ i ].dw = slv[ i ].x.basis.xform( slv[ i ].d ); } }  // where each bone has carried its part of the resting body
	double in_sleeve( int k, const Vector3& w, Vector3& n ) const {
		const Sleeve& s = slv[ k ]; { const Vector3 e = w - s.ow; const double y = e.dot( s.dw ); if ( y < 0 || y > s.L || e.length_squared() - y * y > s.rm ) return -1; } const Vector3 q = s.back.xform( w ) - s.o; const double t = q.dot( s.d ) / s.L; if ( t < 0 || t > 1 ) return -1; const double a = q.dot( s.u ), b = q.dot( s.v ), r = std::sqrt( a * a + b * b ); if ( r > .5 ) return -1;
		double y = std::min( std::max( t * snt - .5, 0. ), snt - 1.001 ), g = std::atan2( b, a ) / 6.283185307 * sna; if ( g < 0 ) g += sna; int i = (int) y, j = (int) g; const double fy = y - i, fg = g - j; j %= sna; const int j2 = ( j + 1 ) % sna; const float* R = &slr[ k * snt * sna ];
		const double e = ( R[ i * sna + j ] * ( 1 - fg ) + R[ i * sna + j2 ] * fg ) * ( 1 - fy ) + ( R[ ( i + 1 ) * sna + j ] * ( 1 - fg ) + R[ ( i + 1 ) * sna + j2 ] * fg ) * fy; const double cap = std::min( 1., std::min( t, 1 - t ) / .06 ); if ( r < 1e-4 ) { n = s.x.basis.xform( s.u ); return e; }
		n = s.x.basis.xform( ( s.u * a + s.v * b ) / r ); return e * cap - r;
	}
	Transform3D gear_fit( int id, const Transform3D& at, int64_t mask, const Vector3& hold, double move, double turn, double off, double most ) const {
		if ( id < 0 || id >= (int) gear.size() ) return at; Transform3D x = at; double spun = 0;
		for ( int it = 0; it < 24; it++ ) {
			double best = .0015; Vector3 bn, bp; for ( const Vector3& p : gear[ id ] ) { const Vector3 w = x.xform( p ); for ( int k = 0; k < (int) slv.size(); k++ ) if ( mask >> k & 1 ) { Vector3 n; const double d = in_sleeve( k, w, n ) + off; if ( d > best ) { best = d; bn = n; bp = w; } } }
			if ( best <= .0015 ) break; const Vector3 c = x.xform( hold ), r = bp - c, t = r.cross( bn ); const double wr = spun < most ? turn : 0, den = move + wr * t.length_squared(); if ( den < 1e-6 ) break; const double l = std::min( best, .06 ) / den; Vector3 sp = t * ( wr * l ); double an = sp.length(); 
			if ( an > 1e-6 ) { const Basis b( sp / an, std::min( an, .35 ) ); spun += an; x = Transform3D( b * x.basis, c + b.xform( x.origin - c ) ); }
			x.origin += bn * ( move * l );
		}
		return x;
	}
	double gear_deep( int id, const Transform3D& x, int64_t mask ) const { double best = 0; for ( const Vector3& p : gear[ id ] ) for ( int k = 0; k < (int) slv.size(); k++ ) if ( mask >> k & 1 ) { Vector3 n; best = std::max( best, in_sleeve( k, x.xform( p ), n ) ); } return best; }
	// ---- cloth. Every corner of the mesh is a point of its own: it hangs, swings, catches the wind and lies on the armour (the sleeves above) and on what hangs from the belt
	struct Cloth { std::vector<Vector3> x, was, rest, to, last; std::vector<float> im; std::vector<int> map; struct E { int a, b; float L, k; }; std::vector<E> e; std::vector<int> tri, tie; std::vector<float> rope; std::vector<int> bi; std::vector<float> bw; PackedVector2Array uv; Transform3D X; bool fresh = true; double face = 1; }; std::vector<Cloth> cloths;
	int cloth_new( const PackedVector3Array& V, const PackedInt32Array& I, const PackedInt32Array& B, const PackedFloat32Array& W, const PackedVector2Array& UV, const PackedFloat32Array& pin, const PackedVector3Array& Nr, double bend ) {
		Cloth c; std::map<std::array<int,3>,int> at; const int per = B.size() / V.size(); for ( int i = 0; i < V.size(); i++ ) { const Vector3 v = V[ i ]; const std::array<int,3> k = { (int) std::lround( v.x * 5000 ), (int) std::lround( v.y * 5000 ), (int) std::lround( v.z * 5000 ) }; auto f = at.find( k ); if ( f == at.end() ) { const int n = (int) c.x.size(); at[ k ] = n; c.map.push_back( n ); c.x.push_back( v ); c.im.push_back( pin[ i ] > .5f ? 0.f : 1.f ); for ( int j = 0; j < 4; j++ ) { c.bi.push_back( j < per ? B[ i * per + j ] : 0 ); c.bw.push_back( j < per ? W[ i * per + j ] : 0.f ); } } else c.map.push_back( f->second ); }
		c.rest = c.was = c.to = c.last = c.x; c.uv = UV; std::map<std::pair<int,int>,int> seen; for ( int t = 0; t + 2 < I.size(); t += 3 ) { int q[ 3 ] = { c.map[ I[ t ] ], c.map[ I[ t + 1 ] ], c.map[ I[ t + 2 ] ] }; c.tri.push_back( I[ t ] ); c.tri.push_back( I[ t + 1 ] ); c.tri.push_back( I[ t + 2 ] ); for ( int j = 0; j < 3; j++ ) { const int a = q[ j ], b = q[ ( j + 1 ) % 3 ], o = q[ ( j + 2 ) % 3 ]; if ( a == b ) continue; const auto k = std::make_pair( std::min( a, b ), std::max( a, b ) ); auto f = seen.find( k ); if ( f == seen.end() ) { seen[ k ] = o; c.e.push_back( { a, b, (float) ( c.x[ a ] - c.x[ b ] ).length(), 1.f } ); } else if ( f->second != o ) c.e.push_back( { f->second, o, (float) ( c.x[ f->second ] - c.x[ o ] ).length(), (float) bend } ); } }
		c.tie.assign( c.x.size(), -1 ); c.rope.assign( c.x.size(), 0 ); for ( size_t i = 0; i < c.x.size(); i++ ) if ( c.im[ i ] > 0 ) { double best = 1e9; for ( size_t j = 0; j < c.x.size(); j++ ) if ( c.im[ j ] == 0 ) { const double d = ( c.x[ i ] - c.x[ j ] ).length(); if ( d < best ) { best = d; c.tie[ i ] = (int) j; c.rope[ i ] = d * 1.03; } } }
		{ double q = 0; for ( size_t t = 0; t < c.tri.size(); t += 3 ) q += ( V[ c.tri[ t + 2 ] ] - V[ c.tri[ t ] ] ).cross( V[ c.tri[ t + 1 ] ] - V[ c.tri[ t ] ] ).dot( Nr[ c.tri[ t ] ] ); c.face = q < 0 ? -1 : 1; }
		cloths.push_back( c ); return (int) cloths.size() - 1;
	}
	// skins: every bone's way from its rest; caps: from, to, how wide, 0 = lies under the cloth / 1 = lies on it. carry: how much of the body's own way the cloth simply goes along
	Array cloth_step( int id, const Transform3D& X, const Array& skins, const Vector3& wind, const Vector3& move, double weight, double thick, int64_t mask, double off, const PackedFloat32Array& caps, double carry, double floor_, double dt ) {
		Cloth& c = cloths[ id ]; const int N = (int) c.x.size(); std::vector<Transform3D> S( skins.size() ); for ( int i = 0; i < (int) S.size(); i++ ) S[ i ] = skins[ i ]; c.last = c.to; for ( int i = 0; i < N; i++ ) { Vector3 p; double s = 0; for ( int j = 0; j < 4; j++ ) { const float w = c.bw[ i * 4 + j ]; if ( w > .001f ) { p += S[ c.bi[ i * 4 + j ] ].xform( c.rest[ i ] ) * w; s += w; } } c.to[ i ] = s > 0 ? p / s : c.rest[ i ]; }
		const Transform3D rel = X.affine_inverse() * c.X; if ( c.fresh || rel.origin.length() > 1.5 || dt > .5 ) { c.x = c.was = c.last = c.to; c.fresh = false; }
		else { const Quaternion rq = rel.basis.get_rotation_quaternion(); const double gone = rel.origin.length(), could = move.length() * std::min( dt, .05 ) * 1.15 + .012, lag = ( 1 - carry ) * ( gone > could ? could / gone : 1. ); const Basis rb( Quaternion().slerp( rq, lag ) ); const Vector3 ro = rel.origin * lag; for ( int i = 0; i < N; i++ ) if ( c.im[ i ] > 0 ) { c.x[ i ] = rb.xform( c.x[ i ] ) + ro; c.was[ i ] = rb.xform( c.was[ i ] ) + ro; } }
		c.X = X; const Basis back = X.basis.orthonormalized().transposed(); const Vector3 grav = back.xform( Vector3( 0, -9.8 * weight, 0 ) ); Vector3 air = back.xform( wind - move * .55 ); { const double l = air.length(); if ( l > 9 ) air *= 9 / l; }
		const int subs = std::min( 5, std::max( 1, (int) std::ceil( dt * 110 ) ) ); const double h = std::min( dt, .05 ) / subs; std::vector<Vector3> nrm( N ); const int T = (int) c.tri.size();
		for ( int sb = 1; sb <= subs; sb++ ) {
			std::fill( nrm.begin(), nrm.end(), Vector3() ); for ( int t = 0; t < T; t += 3 ) { const int a = c.map[ c.tri[ t ] ], b = c.map[ c.tri[ t + 1 ] ], d = c.map[ c.tri[ t + 2 ] ]; const Vector3 n = ( c.x[ b ] - c.x[ a ] ).cross( c.x[ d ] - c.x[ a ] ); nrm[ a ] += n; nrm[ b ] += n; nrm[ d ] += n; }
			const double f = (double) sb / subs, keep = std::exp( -thick * h ); for ( int i = 0; i < N; i++ ) {
				if ( c.im[ i ] == 0 ) { c.was[ i ] = c.x[ i ]; c.x[ i ] = c.last[ i ].lerp( c.to[ i ], f ); continue; }
				const Vector3 v = c.x[ i ] - c.was[ i ]; const double nl = nrm[ i ].length(); Vector3 acc = grav; if ( nl > 1e-9 ) { const Vector3 n = nrm[ i ] / nl; const Vector3 w = air - v / std::max( h, 1e-4 ) * .5; const double k = n.dot( w ); acc += n * std::min( std::max( k * std::abs( k ) * .085, -4.5 ), 4.5 ); } c.was[ i ] = c.x[ i ]; Vector3 st = v * keep; const double sl = st.length(); if ( sl > .09 ) st *= .09 / sl; c.x[ i ] += st + acc * h * h;
			}
			for ( int it = 0; it < 7; it++ ) { for ( const auto& e : c.e ) { const float wa = c.im[ e.a ], wb = c.im[ e.b ]; if ( wa + wb == 0 ) continue; Vector3 d = c.x[ e.b ] - c.x[ e.a ]; const double l = d.length(); if ( l < 1e-7 ) continue; const double q = ( l - e.L ) / l * e.k / ( wa + wb ); c.x[ e.a ] += d * ( q * wa ); c.x[ e.b ] -= d * ( q * wb ); } }
			for ( int i = 0; i < N; i++ ) if ( c.im[ i ] > 0 && c.tie[ i ] >= 0 ) { const Vector3 d = c.x[ i ] - c.x[ c.tie[ i ] ]; const double l = d.length(); if ( l > c.rope[ i ] ) c.x[ i ] = c.x[ c.tie[ i ] ] + d * ( c.rope[ i ] / l ); }
			for ( int q = 0; q + 7 < caps.size(); q += 8 ) { const Vector3 a( caps[ q ], caps[ q + 1 ], caps[ q + 2 ] ), b( caps[ q + 3 ], caps[ q + 4 ], caps[ q + 5 ] ), ab = b - a; const double r = caps[ q + 6 ], L2 = std::max( (double) ab.length_squared(), 1e-6 ); const bool on = caps[ q + 7 ] > .5;
				for ( int i = 0; i < N; i++ ) if ( c.im[ i ] > 0 ) { const Vector3 w = a + ab * std::min( std::max( (double) ( c.x[ i ] - a ).dot( ab ) / L2, 0. ), 1. ); Vector3 u( w.x, 0, w.z ); const double ul = u.length(); if ( ul < .02 ) continue; u /= ul; const Vector3 d = c.x[ i ] - w; const double al = d.dot( u ), la = ( d - u * al ).length(); if ( la >= r || std::abs( al ) > .16 ) continue; if ( on ) { if ( al > -.022 ) c.x[ i ] += u * std::max( -.022 - al, -.02 ); } else { const double need = std::sqrt( r * r - la * la ); if ( al < need ) c.x[ i ] += u * std::min( need - al, .02 ); } } }
			for ( int i = 0; i < N; i++ ) if ( c.im[ i ] > 0 ) for ( int k = 0; k < (int) slv.size(); k++ ) if ( mask >> k & 1 ) { Vector3 n; const double d = in_sleeve( k, c.x[ i ], n ) + off; if ( d > 0 && d < .5 + off && d - off > -.9 ) { c.x[ i ] += n * d; c.was[ i ] = c.was[ i ].lerp( c.x[ i ], .35 ); } }
			for ( int i = 0; i < N; i++ ) if ( c.im[ i ] > 0 && c.x[ i ].y < floor_ ) { c.x[ i ].y = floor_; c.was[ i ] = c.was[ i ].lerp( c.x[ i ], .5 ); }
		}
		const int M = (int) c.map.size(); PackedVector3Array V, G; PackedFloat32Array A; V.resize( M ); G.resize( M ); A.resize( M * 4 ); std::fill( nrm.begin(), nrm.end(), Vector3() ); std::vector<Vector3> tan( N ); for ( int t = 0; t < T; t += 3 ) { const int ia = c.tri[ t ], ib = c.tri[ t + 1 ], ic = c.tri[ t + 2 ], a = c.map[ ia ], b = c.map[ ib ], d = c.map[ ic ]; const Vector3 e1 = c.x[ b ] - c.x[ a ], e2 = c.x[ d ] - c.x[ a ], n = e2.cross( e1 ); nrm[ a ] += n; nrm[ b ] += n; nrm[ d ] += n; const Vector2 u1 = c.uv[ ib ] - c.uv[ ia ], u2 = c.uv[ ic ] - c.uv[ ia ]; const double q = u1.x * u2.y - u2.x * u1.y; if ( std::abs( q ) > 1e-12 ) { const Vector3 tg = ( e1 * u2.y - e2 * u1.y ) * ( q < 0 ? -1 : 1 ); tan[ a ] += tg; tan[ b ] += tg; tan[ d ] += tg; } }
		Vector3 *v = V.ptrw(), *g = G.ptrw(); float* w = A.ptrw(); for ( int i = 0; i < M; i++ ) { const int k = c.map[ i ]; v[ i ] = c.x[ k ]; const Vector3 n = nrm[ k ].normalized() * c.face; g[ i ] = n; Vector3 t = ( tan[ k ] - n * n.dot( tan[ k ] ) ).normalized(); if ( t.length_squared() < .5 ) t = n.cross( Vector3( 0, 1, 0 ) ).normalized(); w[ i * 4 ] = t.x; w[ i * 4 + 1 ] = t.y; w[ i * 4 + 2 ] = t.z; w[ i * 4 + 3 ] = 1; } Array R; R.push_back( V ); R.push_back( G ); R.push_back( A ); return R;
	}
	double cloth_reach( int id, const Vector3& p, const Vector3& out, double r ) const { double best = -1; for ( const Vector3& q : cloths[ id ].x ) { const Vector3 d = q - p; const double al = d.dot( out ); if ( ( d - out * al ).length() < r ) best = std::max( best, al ); } return best; }  // how far it stands out here
	double cloth_deep( int id, int64_t mask ) const { double best = -1; for ( size_t i = 0; i < cloths[ id ].x.size(); i++ ) if ( cloths[ id ].im[ i ] > 0 ) for ( int k = 0; k < (int) slv.size(); k++ ) if ( mask >> k & 1 ) { Vector3 n; best = std::max( best, in_sleeve( k, cloths[ id ].x[ i ], n ) ); } return best; }
	static void _bind_methods() {
#define M( n, ... ) ClassDB::bind_method( D_METHOD( #n, ##__VA_ARGS__ ), &IslandCore::n )
		M( dense, "arrays", "top", "edge" );
		M( cloth_new, "verts", "tris", "bones", "weights", "uv", "pin", "normals", "bend" ); M( cloth_step, "id", "at", "skins", "wind", "move", "weight", "thick", "mask", "off", "caps", "carry", "floor", "dt" ); M( cloth_reach, "id", "p", "out", "r" ); M( cloth_deep, "id", "mask" );
		M( gear_body, "seg", "r", "nt", "na" ); M( gear_item, "points" ); M( gear_pose, "bones" ); M( gear_fit, "id", "at", "mask", "hold", "move", "turn", "off", "most" ); M( gear_deep, "id", "at", "mask" );
		M( weather, "wind", "dir", "rain", "air_c", "sun" ); M( sea, "wind", "fetch" ); M( blown_sand, "wind", "wet" ); M( leaf_loss, "wind", "autumn" ); M( drops, "mmh" );
		M( things_cards, "eye", "reach", "kinds" ); M( horde_solid, "kinds", "dims" ); M( horde_work, "hero" ); M( horde_take ); M( horde_way, "x", "z" ); M( horde_open, "x", "z" ); M( land_set, "h", "w", "n", "size" ); M( town_set, "ground", "w", "n", "x0", "z0", "vegs", "top", "top_ch" ); M( town_height, "x", "z" ); M( town_kerb, "x", "z" ); M( town_field ); M( town_tops ); M( town_shade, "sun" ); M( flow_set, "f16" ); M( fields_setup, "pool_n", "pool_dx", "meadow_n", "meadow_dx" ); M( water_wind, "u", "dir", "height", "length", "swell" ); M( water_body, "id", "x", "z", "r", "sub", "vx", "vz" ); M( water_hit, "x", "z", "mass", "speed", "depth" );
		M( grass_body, "x", "z", "r", "ux", "uz", "weight" ); M( grass_blast, "x", "z", "r", "power", "ux", "uz" ); M( fields_swap ); M( fields_work, "dt", "x", "z", "rain", "rise" ); M( fields_take ); M( water_energy ); M( wave, "x", "z", "a", "b", "c" ); M( shore_image ); M( veg_image, "masks", "shape" ); M( veg_at, "x", "z" ); M( weed_cell, "kind", "x0", "z0", "size", "step" ); M( tiles_at, "corners", "size", "kind" ); M( scan_pack, "a", "b", "m", "n", "skip" ); M( things_set, "rows", "dims" ); M( things_near, "eye", "reach" ); M( things_round, "p", "r" ); M( things_kind, "i" ); M( things_at, "i" ); M( things_put, "i", "x" ); M( things_hide, "i", "h" ); M( things_mark, "i", "slot", "v" ); M( things_tell, "i", "slot" ); M( mesh_open, "b", "at", "nv", "ni", "lo", "size" ); M( town_sky_set, "rgba", "w", "n" ); M( ivy_spots, "v", "uv", "uv2", "index", "houses", "at", "eye", "r", "step" ); M( grass_tile, "size", "count", "seg", "kind" ); M( mirror_level, "x", "y", "z", "fx", "fz", "half", "was" ); M( noise_set, "rgba" ); M( sea_look, "t", "lake1", "lake2", "breaker", "dx", "dz", "run" ); M( water_level, "x", "z" ); M( water_calm, "x", "z" ); M( fresh_near, "x", "z", "r" ); M( gust, "x", "z" ); M( shore_at, "x", "z" );
		M( ground_stamp, "x", "y", "along", "across", "yaw", "print", "press", "wet" ); M( ground_step, "dt", "x", "y", "wash" ); M( ground_cut, "x0", "y0", "x1", "y1", "r", "to" );
		M( strike, "mat", "mass", "size", "wet", "thick", "bmat", "bmass", "bspeed", "edge", "sharp" );
		M( tree_add, "dia", "height", "crown" ); M( tree_chop, "i", "bmat", "mass", "speed", "edge", "sharp", "dir" ); M( tree_mass, "i" ); M( tree_step, "i", "dt" );
		M( thing_add, "mat", "mass", "size", "x", "y", "z", "fixed" ); M( thing_move, "i", "x", "y", "z" ); M( thing_heat, "i", "joules" ); M( thing_drop, "i" ); M( thing, "i" );
		M( animal_add, "x", "y", "nerve", "top" ); M( animal_move, "i", "x", "y" ); M( animal_fear, "i" ); M( noise, "x", "y", "db" ); M( lightning, "x", "y" ); M( world_step, "dt" );
#undef M
	}
};
static void up( ModuleInitializationLevel l ) { if ( l == MODULE_INITIALIZATION_LEVEL_SCENE ) GDREGISTER_CLASS( IslandCore ); }
static void down( ModuleInitializationLevel ) {}
extern "C" GDExtensionBool GDE_EXPORT island_init( GDExtensionInterfaceGetProcAddress g, GDExtensionClassLibraryPtr l, GDExtensionInitialization* i ) { GDExtensionBinding::InitObject o( g, l, i ); o.register_initializer( up ); o.register_terminator( down ); o.set_minimum_library_initialization_level( MODULE_INITIALIZATION_LEVEL_SCENE ); return o.init(); }
