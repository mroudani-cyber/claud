// Secondary motion ("jiggle") for flesh, cloth and every prop. No engine types, so
// Blender (through ctypes), the unit tests and Unreal all run this same code.
//
// Each mass hangs on a damped spring from an anchor that the animation or the
// rigid body moves. Between two frames the spring is solved in closed form, so
// the motion is the same at 30, 60 or 240 fps and cannot blow up on a hitch.
#pragma once
#include <cmath>

namespace jiggle {

struct V3 {
	double x = 0, y = 0, z = 0;
	V3 operator+( const V3& b ) const { return { x + b.x, y + b.y, z + b.z }; }
	V3 operator-( const V3& b ) const { return { x - b.x, y - b.y, z - b.z }; }
	V3 operator*( double s ) const { return { x * s, y * s, z * s }; }
	double len() const { return std::sqrt( x * x + y * y + z * z ); }
};

struct Params {
	double hz = 3;       // natural frequency
	double zeta = 0.25;  // damping ratio, below 1 (0.1 rings, 0.6 is nearly dead)
	double max = 0.02;   // largest offset the caller will ever see, metres
	double gain = 1;     // share of the anchor's motion that is felt
};

// a point mass on a spring: soft tissue, cloth panels, tilt of an object's top
struct Spring {
	V3 y, dy;            // offset from the anchor and its rate
	V3 anchor, vel;
	bool live = false;

	void reset( V3 a ) { y = dy = vel = {}; anchor = a; live = true; }

	// anchor: world position now; rest: where the mass would settle (gravity in a turned pose)
	V3 step( V3 a, double dt, const Params& p, V3 rest = {} ) {
		if ( ! live ) reset( a );
		if ( dt <= 0 ) return out( p );
		const V3 v = ( a - anchor ) * ( 1 / dt );
		// a jump of metres in one frame is a teleport, not a shove
		if ( ( a - anchor ).len() > 0.75 ) { reset( a ); return {}; }
		dy = dy - ( v - vel ) * p.gain;
		anchor = a; vel = v;
		const double w = 2 * 3.14159265358979323846 * p.hz, z = p.zeta < 0.98 ? p.zeta : 0.98;
		const double wd = w * std::sqrt( 1 - z * z ), e = std::exp( - z * w * dt ), c = std::cos( wd * dt ), s = std::sin( wd * dt );
		const V3 q = y - rest;
		const V3 b = ( dy + q * ( z * w ) ) * ( 1 / wd );
		const V3 q1 = ( q * c + b * s ) * e;
		dy = ( ( b * wd - q * ( z * w ) ) * c - ( q * wd + b * ( z * w ) ) * s ) * e;
		y = q1 + rest;
		const double l = y.len(), cap = 3 * p.max;
		if ( l > cap ) { y = y * ( cap / l ); dy = dy * 0.5; }
		return out( p );
	}

	void kick( V3 dv ) { dy = dy + dv; }

	// soft limit: linear for small swings, never beyond max
	V3 out( const Params& p ) const {
		const double l = y.len();
		return l < 1e-12 ? V3{} : y * ( p.max * std::tanh( l / p.max ) / l );
	}
};

// squash along one axis, bulge across it, same volume
inline V3 squash( double s ) {
	const double k = s < -0.6 ? 0.4 : s > 1 ? 2 : 1 + s;
	const double side = 1 / std::sqrt( k );
	return { side, side, k };
}

}
