// C door for Blender
#include "WorldCore.h"
using namespace world;
extern "C" {
void* wf_new( int nx, int ny, double dx, double c, double fade ) { return new WaterField( nx, ny, dx, c, fade ); }
void wf_free( void* f ) { delete (WaterField*) f; }
void wf_hit( void* f, double x, double y, double mass, double speed, double depth, double* out ) { const Splash s = splash( mass, speed, depth ); ( (WaterField*) f )->hit( x, y, s ); out[ 0 ] = s.radius; out[ 1 ] = s.depth; out[ 2 ] = s.height; out[ 3 ] = s.drops; }
void wf_step( void* f, double dt, double rain, uint64_t* seed ) { Weather w; w.rain = rain; Rng r{ *seed }; ( (WaterField*) f )->step( dt, &w, &r ); *seed = r.s; }
void wf_get( void* f, float* h, float* foam ) { auto& q = *(WaterField*) f; for ( size_t i = 0; i < q.h.size(); i++ ) h[ i ] = (float) q.h[ i ], foam[ i ] = (float) q.foam[ i ]; }
}
