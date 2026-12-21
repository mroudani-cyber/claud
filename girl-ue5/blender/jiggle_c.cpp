// flat C door into JiggleCore for Blender: whole tracks in, whole tracks out
#include "../ue/Source/TheStudy/Jiggle/JiggleCore.h"
extern "C" void jiggle_track( int n, const double* anchor, const double* rest, const double* kick, double dt, double hz, double zeta, double max, double gain, int warm, double* out ) {
	jiggle::Params p{ hz, zeta, max, gain }; jiggle::Spring s;
	auto v = []( const double* a, int i ) { return jiggle::V3{ a[ 3 * i ], a[ 3 * i + 1 ], a[ 3 * i + 2 ] }; };
	for ( int k = 0; k <= warm; k ++ ) for ( int i = 0; i < n; i ++ ) { // warm: loops run round so the end meets the start
		if ( kick ) s.kick( v( kick, i ) );
		jiggle::V3 o = s.step( v( anchor, i ), dt, p, rest ? v( rest, i ) : jiggle::V3{} );
		out[ 3 * i ] = o.x; out[ 3 * i + 1 ] = o.y; out[ 3 * i + 2 ] = o.z;
	}
}
