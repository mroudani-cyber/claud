// Godot face of the tested physics core (island/physics/WorldCore.h). Ground plan is x, y = -z.
#include <godot_cpp/classes/image.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/godot.hpp>
#include "../../island/physics/WorldCore.h"
#include <memory>
using namespace godot;
using W = world::World;

class IslandCore : public RefCounted {
	GDCLASS( IslandCore, RefCounted )
	std::unique_ptr<world::WaterField> wf; std::vector<world::Tree> trees; W w; world::Rng rng{ 77123 }; double ox = 0, oy = 0; PackedByteArray px;
public:
	// ---- weather
	void weather( double wind, double dir, double rain, double airC, double sun ) { w.w = { wind, dir, rain, airC, sun }; }
	Dictionary sea( double wind, double fetch ) { auto s = world::seaState( wind, fetch ); Dictionary d; d[ "height" ] = s.height; d[ "period" ] = s.period; d[ "length" ] = s.length; d[ "white" ] = s.white; d[ "spray" ] = world::sprayFlux( wind ); return d; }
	double blown_sand( double wind, double wet ) { return world::blownFlux( world::props( world::Sand ), wind, wet ); }
	double leaf_loss( double wind, double autumn ) { return world::leafLoss( wind, autumn ); }
	double drops( double mmh ) { return world::dropsPerSecond( mmh ); }
	// ---- the patch of water round the player
	void water_setup( int n, double dx, double fade ) { wf = std::make_unique<world::WaterField>( n, n, dx, .55, fade ); px.resize( n * n * 8 ); }
	void water_place( double x, double y, const PackedFloat32Array& depth ) {  // moves the patch by whole cells and keeps the rings where they are in the world
		if ( ! wf ) return;
		const int n = wf->nx, si = (int) std::lround( ( x - ox ) / wf->dx ), sj = (int) std::lround( ( y - oy ) / wf->dx ); ox = x; oy = y;
		auto shift = [ & ]( std::vector<double>& a ) { std::vector<double> b( a.size() ); for ( int j = 0; j < n; j++ ) for ( int i = 0; i < n; i++ ) { const int p = i + si, q = j + sj; if ( p >= 0 && q >= 0 && p < n && q < n ) b[ j * n + i ] = a[ q * n + p ]; } a.swap( b ); };
		if ( si || sj ) { shift( wf->h ); shift( wf->v ); shift( wf->foam ); }
		for ( int k = 0; k < n * n && k < depth.size(); k++ ) { wf->d[ k ] = depth[ k ]; if ( depth[ k ] <= 0 ) wf->h[ k ] = wf->v[ k ] = 0; }
	}
	// ---- the land, so depth is worked out here and not in script
	std::vector<float> lh, lw; int ln = 0; double lsize = 1;
	void land_set( const PackedFloat32Array& h, const PackedFloat32Array& w, int n, double size ) { if ( h.size() < n * n || w.size() < n * n ) return; lh.assign( h.ptr(), h.ptr() + n * n ); lw.assign( w.ptr(), w.ptr() + n * n ); ln = n; lsize = size; }
	double depth_at( double x, double y ) const {
		const double c = lsize / ( ln - 1 ), gx = std::clamp( ( x + lsize * .5 ) / c, 0., ln - 1.001 ), gy = std::clamp( ( y + lsize * .5 ) / c, 0., ln - 1.001 ); const int i = (int) gx, j = (int) gy, o = j * ln + i; const double fx = gx - i, fy = gy - j;
		const double a = lh[ o ], b = lh[ o + 1 ], d = lh[ o + ln ], e = lh[ o + ln + 1 ], h = fx + fy < 1 ? a + ( b - a ) * fx + ( d - a ) * fy : e + ( d - e ) * ( 1 - fx ) + ( b - e ) * ( 1 - fy ); const float f = lw[ ( fy > .5 ? j + 1 : j ) * ln + ( fx > .5 ? i + 1 : i ) ]; return ( f > -100 ? f : 0. ) - h;
	}
	Vector2 water_follow( double x, double y ) {  // centre the patch here; answers its corner
		if ( ! wf || ! ln ) return Vector2(); const int n = wf->nx; const double dx = wf->dx, qx = std::round( ( x - n * dx * .5 ) / dx ) * dx, qy = std::round( ( y - n * dx * .5 ) / dx ) * dx;
		if ( qx == ox && qy == oy ) return Vector2( (real_t) ox, (real_t) oy );
		PackedFloat32Array d; d.resize( n * n ); float* p = d.ptrw(); for ( int j = 0; j < n; j++ ) for ( int i = 0; i < n; i++ ) p[ j * n + i ] = (float) std::clamp( depth_at( qx + ( i + .5 ) * dx, qy + ( j + .5 ) * dx ), 0., 6. ); water_place( qx, qy, d ); return Vector2( (real_t) ox, (real_t) oy );
	}
	Dictionary water_hit( double x, double y, double mass, double speed, double depth ) {
		auto s = world::splash( mass, speed, depth ); if ( wf ) wf->hit( x - ox, y - oy, s );
		Dictionary d; d[ "radius" ] = s.radius; d[ "depth" ] = s.depth; d[ "height" ] = s.height; d[ "drops" ] = s.drops; return d;
	}
	Ref<Image> water_step( double dt ) {  // height, slope x, slope y, foam as half floats
		if ( ! wf ) return Ref<Image>();
		wf->step( dt, &w.w, &rng ); const int n = wf->nx; uint16_t* o = (uint16_t*) px.ptrw(); const double k = .5 / wf->dx; const auto& h = wf->h;
		for ( int j = 0; j < n; j++ ) for ( int i = 0; i < n; i++ ) {
			const int c = j * n + i, l = i ? c - 1 : c, r = i < n - 1 ? c + 1 : c, u = j ? c - n : c, d = j < n - 1 ? c + n : c;
			o[ c * 4 ] = half( h[ c ] ); o[ c * 4 + 1 ] = half( ( h[ r ] - h[ l ] ) * k ); o[ c * 4 + 2 ] = half( ( h[ d ] - h[ u ] ) * k ); o[ c * 4 + 3 ] = half( std::min( wf->foam[ c ], 1. ) );
		}
		return Image::create_from_data( n, n, false, Image::FORMAT_RGBAH, px );
	}
	double water_energy() { return wf ? wf->energy() : 0; }
	static uint16_t half( double v ) { float f = (float) v; uint32_t b; memcpy( &b, &f, 4 ); const uint32_t s = ( b >> 16 ) & 0x8000; const int e = (int) ( ( b >> 23 ) & 255 ) - 112; if ( e <= 0 ) return s; if ( e > 30 ) return s | 0x7bff; return s | ( e << 10 ) | ( ( b >> 13 ) & 1023 ); }
	// ---- the ground round the player remembers: prints in sand and mud, flattened grass, drips. Wraps round like a treadmill.
	enum { GN = 512 }; std::vector<float> gr = std::vector<float>( GN * GN * 3 ); double gdx = .04, gcx = 1e9, gcy = 1e9; PackedByteArray gpx; bool gdirty = true;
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
	Ref<Image> ground_step( double dt, double x, double y, double wash ) {  // wash: how fast wind and rain smooth the prints, 1/s
		const int ci = (int) std::floor( x / gdx ), cj = (int) std::floor( y / gdx ), oi = (int) std::floor( gcx / gdx ), oj = (int) std::floor( gcy / gdx ), H = GN / 2; const bool jump = !( std::abs( x - gcx ) < ( GN - 2 ) * gdx && std::abs( y - gcy ) < ( GN - 2 ) * gdx );
		auto clear = [ & ]( int i, int j ) { float* g = &gr[ ( wrap( j ) * GN + wrap( i ) ) * 3 ]; g[ 0 ] = .5f; g[ 1 ] = g[ 2 ] = 0; };
		if ( jump ) { for ( int k = 0; k < GN * GN; k++ ) { gr[ k * 3 ] = .5f; gr[ k * 3 + 1 ] = gr[ k * 3 + 2 ] = 0; } } else {
			for ( int d = std::min( ci, oi ); d < std::max( ci, oi ); d++ ) for ( int j = 0; j < GN; j++ ) clear( d + H, j );
			for ( int d = std::min( cj, oj ); d < std::max( cj, oj ); d++ ) for ( int i = 0; i < GN; i++ ) clear( i, d + H );
		}
		gcx = x; gcy = y; if ( gpx.size() == 0 ) gpx.resize( GN * GN * 4 );
		const float a = (float) std::exp( -wash * dt ), b = (float) std::exp( -.35 * dt ), c = (float) std::exp( -.05 * dt ); uint8_t* o = gpx.ptrw();
		for ( int k = 0; k < GN * GN; k++ ) { float* g = &gr[ k * 3 ]; g[ 0 ] = .5f + ( g[ 0 ] - .5f ) * a; g[ 1 ] *= b; g[ 2 ] *= c; o[ k * 4 ] = (uint8_t) ( g[ 0 ] * 255 + .5f ); o[ k * 4 + 1 ] = (uint8_t) ( g[ 1 ] * 255 + .5f ); o[ k * 4 + 2 ] = (uint8_t) ( g[ 2 ] * 255 + .5f ); o[ k * 4 + 3 ] = 255; }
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
	int thing_add( int mat, double mass, double size, double x, double y, double z, bool fixed ) { world::Thing t; t.mat = (world::Mat) mat; t.mass = mass; t.size = size; t.x = x; t.y = y; t.z = z; t.fixed = fixed; w.things.push_back( t ); return (int) w.things.size() - 1; }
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
	static void _bind_methods() {
#define M( n, ... ) ClassDB::bind_method( D_METHOD( #n, ##__VA_ARGS__ ), &IslandCore::n )
		M( weather, "wind", "dir", "rain", "air_c", "sun" ); M( sea, "wind", "fetch" ); M( blown_sand, "wind", "wet" ); M( leaf_loss, "wind", "autumn" ); M( drops, "mmh" );
		M( water_setup, "n", "dx", "fade" ); M( water_place, "x", "y", "depth" ); M( water_hit, "x", "y", "mass", "speed", "depth" ); M( water_step, "dt" ); M( land_set, "h", "w", "n", "size" ); M( water_follow, "x", "y" ); M( water_energy );
		M( ground_stamp, "x", "y", "along", "across", "yaw", "print", "press", "wet" ); M( ground_step, "dt", "x", "y", "wash" );
		M( strike, "mat", "mass", "size", "wet", "thick", "bmat", "bmass", "bspeed", "edge", "sharp" );
		M( tree_add, "dia", "height", "crown" ); M( tree_chop, "i", "bmat", "mass", "speed", "edge", "sharp", "dir" ); M( tree_mass, "i" ); M( tree_step, "i", "dt" );
		M( thing_add, "mat", "mass", "size", "x", "y", "z", "fixed" ); M( thing_move, "i", "x", "y", "z" ); M( thing_heat, "i", "joules" ); M( thing, "i" );
		M( animal_add, "x", "y", "nerve", "top" ); M( animal_move, "i", "x", "y" ); M( animal_fear, "i" ); M( noise, "x", "y", "db" ); M( lightning, "x", "y" ); M( world_step, "dt" );
#undef M
	}
};
static void up( ModuleInitializationLevel l ) { if ( l == MODULE_INITIALIZATION_LEVEL_SCENE ) GDREGISTER_CLASS( IslandCore ); }
static void down( ModuleInitializationLevel ) {}
extern "C" GDExtensionBool GDE_EXPORT island_init( GDExtensionInterfaceGetProcAddress g, GDExtensionClassLibraryPtr l, GDExtensionInitialization* i ) { GDExtensionBinding::InitObject o( g, l, i ); o.register_initializer( up ); o.register_terminator( down ); o.set_minimum_library_initialization_level( MODULE_INITIALIZATION_LEVEL_SCENE ); return o.init(); }
