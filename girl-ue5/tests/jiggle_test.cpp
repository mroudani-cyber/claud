#include "../ue/Source/TheStudy/Jiggle/JiggleCore.h"
#include <cstdio>
#include <algorithm>
using namespace jiggle;
static int bad = 0;
#define CHECK( c, ... ) do { bool pass_ = ( c ); printf( "%s  ", pass_ ? "ok  " : "FAIL" ); printf( __VA_ARGS__ ); puts( "" ); bad += ! pass_; } while ( 0 )
static double at( double fps, double T, Params p ) { Spring s; s.reset( {} ); s.kick( { 0, 0, .1 } ); double t = 0; V3 o; while ( t < T - 1e-9 ) { o = s.step( {}, 1 / fps, p ); t += 1 / fps; } return s.y.z; }
int main() {
	Params p; p.hz = 2.6; p.zeta = .22; p.max = .05;
	double a = at( 30, .5, p ), b = at( 60, .5, p ), c = at( 240, .5, p );
	CHECK( std::fabs( a - c ) < 1e-9 && std::fabs( b - c ) < 1e-9, "same after a kick at 30/60/240 fps: %.6f %.6f %.6f", a, b, c );
	CHECK( std::fabs( at( 60, 5, p ) ) < 1e-6, "comes to rest: %.2e m after 5 s", at( 60, 5, p ) );
	{ Spring s; s.reset( {} ); int cross = 0; double last = 0; s.kick( { 0, 0, .1 } ); for ( int i = 0; i < 2000; i ++ ) { s.step( {}, .001, p ); if ( last * s.y.z < 0 ) cross ++; last = s.y.z; }
	  double f = cross / 4.0, w = p.hz * std::sqrt( 1 - p.zeta * p.zeta ); CHECK( std::fabs( f - w ) < .3, "rings at its frequency: %.2f Hz, expected %.2f", f, w ); }
	{ Spring s; double m = 0, stepv = 0; V3 lo; for ( int i = 0; i < 2000; i ++ ) { double t = i / 60.; V3 o = s.step( { .3 * std::sin( t * 19 ), 0, .2 * std::cos( t * 31 ) }, 1 / 60., p ); m = std::max( m, o.len() ); stepv = std::max( stepv, ( o - lo ).len() ); lo = o; }
	  CHECK( m <= p.max + 1e-12 && m > .01, "violent shaking stays inside the limit: %.4f of %.4f m", m, p.max ); }
	{ Spring s; bool ok = true; for ( int i = 0; i < 600; i ++ ) { double dt = i % 50 == 0 ? .4 : 1 / 60.; V3 o = s.step( { i * .002, 0, 0 }, dt, p ); ok &= std::isfinite( o.x ) && o.len() <= p.max; } CHECK( ok, "0.4 s hitches do not blow up" ); }
	{ Spring s; s.step( {}, .016, p ); V3 o = s.step( { 50, 0, 0 }, .016, p ); CHECK( o.len() == 0, "teleport does not fling" ); }
	{ Spring s; V3 o; for ( int i = 0; i < 600; i ++ ) o = s.step( { i * .025, 0, 0 }, 1 / 60., p ); CHECK( o.len() < 1e-6, "steady walking speed adds nothing: %.1e", o.len() ); }
	{ Spring s; V3 o; for ( int i = 0; i < 600; i ++ ) o = s.step( {}, 1 / 60., p, { 0, 0, -.004 } ); CHECK( std::fabs( o.z + .004 ) < 2e-5, "sags to the gravity rest: %.5f", o.z ); }
	for ( double q : { -.3, 0., .4 } ) { V3 v = squash( q ); CHECK( std::fabs( v.x * v.y * v.z - 1 ) < 1e-12, "squash %.1f keeps volume", q ); }
	printf( "%d failed\n", bad ); return bad;
}
