// How the island answers back. No engine types: the tests, Blender (ctypes) and Unreal
// all run this same code. SI units, z up.
//
// Nothing here is scripted per object. A thing is a material, a size, and a state (heat,
// wetness, damage). An action is energy, momentum, heat, water, wind, charge or sound.
// What happens comes from the two together, so any object meets any action.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace world {
constexpr double PI = 3.14159265358979, G = 9.81, RHO_AIR = 1.225, RHO_WATER = 1000;

struct Rng { uint64_t s = 1; double u() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return ( s >> 11 ) * 0x1.0p-53; } };

// ------------------------------------------------------------ materials
enum Mat { Water, Sand, Soil, Mud, Grass, Leaf, Wood, Bark, Stone, Marble, ClayTile, Plaster, Iron, Steel, Brass, Gold, Glass, Cloth, Rope, Leather, Flesh, Fur, Feather, Bone, Shell, Mushroom, Ash, MatCount };
struct Props {
	const char* name;
	double rho;       // density, kg/m3
	double cut;       // energy to remove or open a volume, J/m3
	double crack;     // impact energy per area before it shatters, J/m2 (0: does not shatter)
	double bounce;    // restitution
	double mu;        // dry friction
	double ignite;    // ignition temperature, C (0: does not burn)
	double cp;        // heat capacity, J/kgK
	double fuel;      // heat released, J/kg
	double drink;     // water it can hold, share of its own weight
	double grain;     // loose grain size, m (0: solid)
	double conduct;   // 0..1, how well it carries lightning
	double ring;      // 0..1, how much of a blow turns to ringing sound
};
inline const Props& props( Mat m ) {
	static const Props T[ MatCount ] = {
		{ "water", 1000, 0, 0, 0, .02, 0, 4186, 0, 0, 0, .8, .05 }, { "sand", 1600, 2e5, 0, .05, .6, 0, 830, 0, .25, .00025, .2, .02 }, { "soil", 1400, 6e5, 0, .08, .6, 0, 1000, 0, .35, .0006, .3, .03 }, { "mud", 1700, 1e5, 0, 0, .25, 0, 2500, 0, .1, 0, .5, .01 },
		{ "grass", 300, 4e5, 0, .05, .45, 260, 1800, 1.5e7, .7, 0, .2, .01 }, { "leaf", 350, 2e5, 0, .05, .4, 250, 1900, 1.6e7, .5, 0, .2, .01 }, { "wood", 520, 1.5e6, 0, .35, .45, 300, 1700, 1.7e7, .6, 0, .15, .35 }, { "bark", 450, 9e5, 0, .25, .55, 290, 1700, 1.8e7, .5, 0, .15, .15 },
		{ "stone", 2650, 6e7, 9000, .45, .65, 0, 800, 0, .02, 0, .05, .3 }, { "marble", 2700, 4e7, 6000, .5, .5, 0, 880, 0, .005, 0, .05, .4 }, { "clay tile", 1900, 1e7, 900, .3, .6, 0, 850, 0, .12, 0, .05, .5 }, { "plaster", 1200, 5e6, 700, .15, .6, 0, 900, 0, .3, 0, .05, .1 },
		{ "iron", 7800, 1.5e9, 0, .5, .4, 0, 450, 0, 0, 0, 1, .8 }, { "steel", 7850, 3e9, 0, .6, .35, 0, 470, 0, 0, 0, 1, .9 }, { "brass", 8500, 1.2e9, 0, .55, .35, 0, 380, 0, 0, 0, 1, 1 }, { "gold", 19300, 4e8, 0, .35, .4, 0, 129, 0, 0, 0, 1, .6 }, { "glass", 2500, 3e7, 250, .5, .3, 0, 840, 0, 0, 0, .02, .8 },
		{ "cloth", 400, 3e6, 0, .05, .5, 250, 1400, 1.6e7, 1.5, 0, .2, .01 }, { "rope", 700, 8e6, 0, .1, .6, 240, 1500, 1.7e7, .8, 0, .2, .01 }, { "leather", 900, 1.2e7, 0, .15, .5, 350, 1500, 1.9e7, .4, 0, .2, .04 }, { "flesh", 1050, 3e6, 0, .1, .5, 0, 3500, 0, 0, 0, .6, .02 },
		{ "fur", 120, 1e6, 0, .1, .4, 230, 1300, 2e7, 1.2, 0, .2, 0 }, { "feather", 50, 5e5, 0, .05, .4, 230, 1300, 2e7, .1, 0, .1, 0 }, { "bone", 1900, 4e7, 4000, .4, .4, 0, 1300, 0, .1, 0, .2, .3 }, { "shell", 2700, 3e7, 600, .4, .4, 0, 900, 0, .01, 0, .05, .5 }, { "mushroom", 500, 1e5, 0, .05, .5, 0, 3800, 0, .1, 0, .4, 0 }, { "ash", 500, 5e4, 0, 0, .3, 0, 900, 0, 1, .00005, .1, 0 },
	};
	return T[ m ];
}

// ------------------------------------------------------------ weather
struct Weather { double wind = 3, dir = 0, rain = 0, airC = 18, sun = 1; };  // m/s at 10 m, heading, mm/h, C, 0..1

// wind near the ground is slower (log profile), and rough ground drags it more
inline double windAt( double u10, double z, double z0 = .03 ) { return z <= z0 ? 0 : u10 * std::log( z / z0 ) / std::log( 10 / z0 ); }
inline double shearSpeed( double u10, double z0 = .03 ) { return .4 * u10 / std::log( 10 / z0 ); }

struct Sea { double height, period, length, white; };  // significant height, peak period, wave length, share of whitecaps
inline Sea seaState( double u10, double fetch = 1e9 ) {
	if ( u10 < .1 ) return { 0, 0, 0, 0 };
	const double full = .0246 * u10 * u10, x = G * fetch / ( u10 * u10 ), young = .0016 * std::sqrt( x ) * u10 * u10 / G;  // open sea; or a short lake
	const double h = std::min( full, young ), t = h < full ? .286 * std::cbrt( x ) * u10 / G : .729 * u10;
	return { h, t, G * t * t / ( 2 * PI ), std::min( 1., 3.84e-6 * std::pow( u10, 3.41 ) ) };
}
// water torn off the crests, kg per m2 per s; nothing until the crests break
inline double sprayFlux( double u10 ) { return u10 < 11 ? 0 : 2e-6 * std::pow( u10 - 11, 3 ); }

// Bagnold: wind lifts a grain once the shear beats its weight; damp grains stick together
inline double liftShear( const Props& p, double wet ) { return p.grain <= 0 ? 1e9 : .1 * std::sqrt( ( 2650 - RHO_AIR ) / RHO_AIR * G * p.grain ) * ( 1 + 12 * std::min( wet, 1. ) ); }
inline double blownFlux( const Props& p, double u10, double wet ) {  // kg per metre of front per s
	const double u = shearSpeed( u10, .001 ), t = liftShear( p, wet ); return u <= t ? 0 : 1.8 * std::sqrt( p.grain / .00025 ) * RHO_AIR / G * u * u * u * ( 1 - t * t / ( u * u ) ) * ( 1 + t / u );
}
// share of a tree's leaves torn off each second. Autumn leaves let go sooner.
inline double leafLoss( double u, double autumn = 0 ) { const double hold = .30 * ( 1 - .8 * autumn ), pull = .5 * RHO_AIR * u * u * .004 * .25; return pull <= hold * .35 ? 0 : std::min( .5, .02 * std::pow( pull / hold, 4 ) ); }

// ------------------------------------------------------------ rain
inline double dropSpeed( double d ) { return std::max( 0., 9.65 - 10.3 * std::exp( -600 * d ) ); }  // Atlas
inline double dropSize( double mmh, double u ) { const double L = 4100 * std::pow( std::max( mmh, .01 ), -.21 ); return std::min( .006, .0005 - std::log( 1 - u * .9999 ) / L ); }  // Marshall-Palmer
inline double dropsPerSecond( double mmh ) { if ( mmh <= 0 ) return 0; const double L = 4100 * std::pow( mmh, -.21 ), d3 = 1.25e-10 + 7.5e-7 / L + 3e-3 / ( L * L ) + 6 / ( L * L * L ); return mmh / 3.6e6 / ( PI / 6 * d3 ); }  // per m2, keeps the rain amount exact

// ------------------------------------------------------------ anything meets water
struct Splash { double radius, depth, height; int drops; };
// The hole a body opens holds a share of its energy: E = pi/4 rho g R^4. One law from a raindrop to a
// boulder; very fast things spend more of theirs deep down, out of reach of the surface.
inline Splash splash( double mass, double speed, double depth = 1e9 ) {
	const double e = .3 / ( 1 + speed / 100 ) * .5 * mass * speed * speed, r = std::pow( 4 * e / ( PI * RHO_WATER * G ), .25 ), we = RHO_WATER * speed * speed * std::max( r, 1e-4 ) / .072;
	return { r, std::min( r * .5, depth * .8 ), std::min( 5 * r, .12 * speed * speed / ( 2 * G ) ), we < 60 ? 0 : (int) std::min( 400., .9 * std::sqrt( we ) * std::min( 1., r / .03 ) ) };
}
inline double rippleSpeed( double len ) { const double k = 2 * PI / len; return std::sqrt( G / k + .072 / RHO_WATER * k ); }

// a patch of water around the player: height field, banks reflect, open edges swallow
struct WaterField {
	int nx, ny; double dx, c, fade, t = 0; std::vector<double> h, v, d, foam;
	WaterField( int nx, int ny, double dx, double c = .45, double fade = .5 ) : nx( nx ), ny( ny ), dx( dx ), c( c ), fade( fade ), h( nx * ny ), v( nx * ny ), d( nx * ny, 1. ), foam( nx * ny ) {}
	bool wet( int i, int j ) const { return i >= 0 && j >= 0 && i < nx && j < ny && d[ j * nx + i ] > 0; }
	// put a splash in: a bowl with a raised rim that keeps the volume of water exactly
	void hit( double x, double y, const Splash& s ) {
		const double r = std::max( s.radius, 1.3 * dx ), a = s.depth * std::pow( s.radius / r, 2 ); const int R = (int) std::ceil( 3 * r / dx ), ci = (int) std::floor( x / dx ), cj = (int) std::floor( y / dx ); double sum = 0, w = 0; std::vector<std::pair<int, double>> cells;
		for ( int j = cj - R; j <= cj + R; j++ ) for ( int i = ci - R; i <= ci + R; i++ ) if ( wet( i, j ) ) { const double q = ( std::pow( ( i + .5 ) * dx - x, 2 ) + std::pow( ( j + .5 ) * dx - y, 2 ) ) / ( r * r ), z = -a * ( 1 - q ) * std::exp( -q ), g = std::exp( -q ); h[ j * nx + i ] += z; sum += z; w += g; cells.push_back( { j * nx + i, g } ); const double churn = std::clamp( ( s.radius - .03 ) / .12, 0., 1. ); foam[ j * nx + i ] = std::min( 1., foam[ j * nx + i ] + churn * g ); }  // only a hole wide enough to trap air turns white
		
		if ( w > 0 ) for ( auto& k : cells ) h[ k.first ] -= sum * k.second / w;
	}
	void rain( const Weather& w, double dt, Rng& r ) {
		const double want = dropsPerSecond( w.rain ) * nx * ny * dx * dx * dt; int n = (int) want + ( r.u() < want - (int) want );
		const int cap = std::min( n, 4000 );  // a downpour is thousands of rings a second; past this they merge anyway
		for ( int k = 0; k < cap; k++ ) { const double s = dropSize( w.rain, r.u() ); hit( r.u() * nx * dx, r.u() * ny * dx, splash( RHO_WATER * PI / 6 * s * s * s, dropSpeed( s ) ) ); }
	}
	void step( double dt, const Weather* w = nullptr, Rng* r = nullptr ) {
		if ( dt <= 0 ) return;
		dt = std::min( dt, .25 ); if ( w && r ) rain( *w, dt, *r );
		const int n = std::max( 1, (int) std::ceil( dt * c / ( .5 * dx ) ) ); const double s = dt / n, k = c * c / ( dx * dx ) * s, f = std::exp( -fade * s );
		for ( int q = 0; q < n; q++ ) {
			for ( int j = 0; j < ny; j++ ) for ( int i = 0; i < nx; i++ ) { const int o = j * nx + i; if ( d[ o ] <= 0 ) continue; const double z = h[ o ]; auto at = [ & ]( int a, int b ) { return a < 0 || b < 0 || a >= nx || b >= ny ? z * .5 : d[ b * nx + a ] <= 0 ? z : h[ b * nx + a ]; }; v[ o ] = ( v[ o ] + k * ( at( i - 1, j ) + at( i + 1, j ) + at( i, j - 1 ) + at( i, j + 1 ) - 4 * z ) ) * f; }
			for ( size_t o = 0; o < h.size(); o++ ) if ( d[ o ] > 0 ) h[ o ] = std::max( h[ o ] + v[ o ] * s, -d[ o ] );
		}
		const double ff = std::exp( -1.2 * dt ); for ( auto& x : foam ) x *= ff; t += dt;
	}
	double energy() const { double e = 0; for ( int j = 0; j < ny; j++ ) for ( int i = 0; i < nx; i++ ) { const int o = j * nx + i; e += v[ o ] * v[ o ]; if ( i + 1 < nx && wet( i, j ) && wet( i + 1, j ) ) e += std::pow( c * ( h[ o + 1 ] - h[ o ] ) / dx, 2 ); if ( j + 1 < ny && wet( i, j ) && wet( i, j + 1 ) ) e += std::pow( c * ( h[ o + nx ] - h[ o ] ) / dx, 2 ); } return e; }
	double volume() const { double s = 0; for ( double x : h ) s += x; return s * dx * dx; }
};

// ------------------------------------------------------------ things, and what a blow does to them
struct Thing { Mat mat = Wood; double mass = 1, size = .3, x = 0, y = 0, z = 0, tempC = 18, wet = 0, damage = 0, fuel = 1; bool burning = false, broken = false, fixed = false; double vx = 0, vy = 0, vz = 0; };
enum Outcome { Nothing, Rests, Slides, Bounces, Rings, Dents, Embeds, Pierces, Cuts, Shatters, Splashes, Puffs, Sticks };
struct Blow { double mass, speed, edge, sharp; Mat mat; };  // edge: contact width, m; sharp: 0 blunt .. 1 razor
struct Result { Outcome out; double depth, bounce, loud; int bits; };  // depth m, speed after, sound dB at 1 m, pieces thrown

inline Result strike( Thing& t, const Blow& b, double thick = 0 ) {
	const Props& p = props( t.mat ), & q = props( b.mat ); const double e = .5 * b.mass * b.speed * b.speed, area = PI / 4 * b.edge * b.edge, reach = thick > 0 ? thick : t.size;
	const double loud = 40 + 10 * std::log10( 1 + 1e4 * e * ( .02 + std::max( p.ring, q.ring ) ) );
	if ( e < 1e-6 ) return { Nothing, 0, 0, 0, 0 };
	if ( t.mat == Water ) { const Splash s = splash( b.mass, b.speed ); return { Splashes, s.depth, 0, loud, s.drops }; }
	if ( p.crack > 0 && e / std::max( t.size * t.size, 1e-4 ) * ( 1 + 2 * b.sharp ) > p.crack && q.cut > .2 * p.cut ) { t.damage = 1; t.broken = true; return { Shatters, reach, b.speed * .2, loud + 6, (int) std::min( 200., 6 + e / ( p.crack * t.size * t.size ) * 8 ) }; }
	const bool harder = q.cut > p.cut * 1.5; const double soft = 1 - .35 * std::min( t.wet, 1. ) * ( p.drink > .2 );  // soaked wood, earth and cloth give more easily
	const double depth = harder ? e * ( .25 + .75 * b.sharp ) / ( p.cut * soft * std::max( area, 1e-8 ) ) : 0;
	if ( p.grain > 0 ) { t.damage += depth * area; return { t.wet > .5 ? Sticks : Puffs, std::min( depth, reach ), b.speed * p.bounce, loud - 8, (int) std::min( 300., e * 3 + 3 ) }; }
	if ( depth > reach ) { t.damage = std::min( 1., t.damage + area / ( t.size * t.size ) ); return { Pierces, reach, b.speed * std::sqrt( std::max( 0., 1 - reach / depth ) ), loud, 8 }; }
	if ( depth > .4 * b.edge && depth > .001 ) { t.damage = std::min( 1., t.damage + depth * area / ( t.size * t.size * t.size ) ); return { b.sharp > .5 && b.edge > .03 ? Cuts : Embeds, depth, 0, loud, 4 }; }
	const double r = std::sqrt( p.bounce * q.bounce ) * ( 1 - .5 * std::min( t.wet, 1. ) * ( p.drink > .2 ) );
	if ( harder && e / area > 2e4 ) { t.damage = std::min( 1., t.damage + .02 ); return { std::max( p.ring, q.ring ) > .6 ? Rings : Dents, depth, b.speed * r, loud, 0 }; }
	return { std::max( p.ring, q.ring ) > .6 && b.speed > 1 ? Rings : b.speed * r > .4 ? Bounces : Rests, 0, b.speed * r, loud, 0 };
}
inline double grip( const Thing& t ) { const double w = std::min( t.wet, 1. ); return props( t.mat ).mu * ( 1 - .45 * w ); }

// ------------------------------------------------------------ a tree you can fell
struct Tree {
	double dia = .32, height = 15, crown = 3, lean = .02, leanDir = 0, leaves = 1, rho = 780; Mat mat = Wood;  // green timber is heavy with water
	double cut = 0, cutDir = 0, angle = 0, rate = 0, fallDir = 0; bool falling = false, down = false; double owed = 0, hitSpeed = 0, hitEnergy = 0;
	double mass() const { return rho * PI / 12 * dia * dia * height * 1.35; }  // cone, with branches
	double chord( double x ) const { const double r = dia / 2; return 2 * std::sqrt( std::max( 0., r * r - ( r - x ) * ( r - x ) ) ); }
	// a blow takes a chip; the wedge widens as it deepens, so the middle is slow going
	void chop( const Blow& b, double dir ) {
		if ( falling || down ) return;
		const double e = .5 * b.mass * b.speed * b.speed * ( b.sharp > .3 ? 1 : .15 ); double vol = e / ( props( mat ).cut * ( rho / 780 ) * ( b.sharp > .3 ? 1 : 4 ) );
		if ( cut <= 0 ) cutDir = dir;
		if ( b.edge < .03 ) {  // a bullet drills a hole; later ones increasingly meet wood already gone
			const double deep = std::min( dia, vol / std::max( PI / 4 * b.edge * b.edge, 1e-9 ) ); cut = std::min( dia, cut + dia * 1.3 * b.edge * deep / ( PI / 4 * dia * dia ) * ( 1 - .7 * cut / dia ) ); return;
		}
		owed += vol;  // small blows add up to the next sliver
		while ( cut < dia ) { const double x = std::max( cut, .002 ), dv = std::max( chord( x ), .005 ) * std::max( .8 * x, .004 ) * .0005; if ( owed < dv ) break; owed -= dv; cut += .0005; }
	}
	double windMoment( double u10 ) const { const double u = windAt( u10, height * .6, .3 ), stream = u < 11 ? 1 : std::sqrt( 11 / u ); return 2.2 * .5 * RHO_AIR * .5 * crown * height * .6 * ( .25 + .75 * leaves ) * u * u * stream * height * .6; }  // gusts double the load; crowns fold in strong wind
	double strain( double u10 ) const {  // bending stress over strength at the cut
		const double left = std::max( dia - cut, 1e-4 ), s = cut <= 0 ? PI * dia * dia * dia / 32 : ( .8 * dia * left * left / 6 ), m = windMoment( u10 ) + mass() * G * ( height * .35 * std::sin( lean + angle ) + cut * .5 ); return m / s / 5.5e7;
	}
	bool step( double dt, const Weather& w ) {  // true in the step it lands
		leaves *= std::exp( -leafLoss( windAt( w.wind, height * .7, .3 ) ) * dt );
		if ( down ) return false;
		if ( ! falling ) { if ( strain( w.wind ) < 1 ) return false; falling = true; angle = std::max( lean, .055 ); rate = .10; fallDir = cut > dia * .1 && windMoment( w.wind ) < mass() * G * height * .35 * std::sin( angle ) ? cutDir : windMoment( w.wind ) > mass() * G * height * .35 * std::sin( lean ) ? w.dir : leanDir; }
		const int n = std::max( 1, (int) std::ceil( dt / .002 ) ); const double s = dt / n, I = mass() * height * height * .14, tip = height * .8;
		for ( int k = 0; k < n; k++ ) {
			const double hinge = angle < .35 && cut > dia * .5 ? .5 * std::pow( std::max( dia - cut, 0. ), 2 ) * dia * 1.2e7 * ( 1 - angle / .35 ) : 0, drag = std::min( 1., dia / .25 ) * .5 * RHO_AIR * .7 * crown * height * .5 * leaves * std::pow( rate * tip, 2 ) * tip, push = std::max( windMoment( w.wind ) * std::cos( w.dir - fallDir ), -.6 * mass() * G * height * .35 * std::sin( angle ) ) * std::cos( angle );
			rate = std::max( 0., rate + ( mass() * G * height * .35 * std::sin( angle ) + push - hinge - drag ) / I * s ); if ( rate <= 0 && angle < .35 ) rate = .02; angle += rate * s;
			if ( angle >= PI / 2 ) { angle = PI / 2; hitSpeed = rate * height; hitEnergy = .5 * I * rate * rate; rate = 0; down = true; leaves *= .6; return true; }
		}
		return false;
	}
};

// ------------------------------------------------------------ the living world: everything touches everything
enum What { Ignited, Drowned, Soaked, Dried, Broke, Blown, Struck, Fled, Charred };
struct Event { What what; int who; double amount; };
struct Animal { double x = 0, y = 0, nerve = 45, fear = 0, vx = 0, vy = 0, top = 12, hearing = 1; bool flying = false; };  // nerve: dB that makes it look up

struct World {
	Weather w; std::vector<Thing> things; std::vector<Animal> animals; std::vector<Event> events; Rng rng{ 88172645463325252ull }; double time = 0;
	static double heard( double dbAt1m, double dist, double wind ) { return dbAt1m - 20 * std::log10( std::max( dist, 1. ) ) - .01 * dist - std::max( 0., wind - 5 ) * .8; }  // wind hides footsteps
	void noise( double x, double y, double db ) { for ( size_t i = 0; i < animals.size(); i++ ) { auto& a = animals[ i ]; const double dx = a.x - x, dy = a.y - y, d = std::hypot( dx, dy ), over = ( heard( db, d, w.wind ) * a.hearing - a.nerve ) / 30; if ( over <= 0 ) continue; const bool calm = a.fear < .5; a.fear = std::min( 1., a.fear + over ); if ( a.fear >= .5 ) { const double k = a.top * a.fear / std::max( d, .1 ); a.vx = dx * k; a.vy = dy * k; if ( calm ) events.push_back( { Fled, (int) i, a.fear } ); } } }
	Result hit( int i, const Blow& b ) { auto r = strike( things[ i ], b ); noise( things[ i ].x, things[ i ].y, r.loud ); if ( things[ i ].broken ) events.push_back( { Broke, i, r.depth } ); return r; }
	void heat( Thing& t, double joules ) {  // water boils off before anything can catch fire
		const double water = t.wet * props( t.mat ).drink * t.mass, room = std::max( 0., 100 - t.tempC ) * t.mass * props( t.mat ).cp; if ( water > 0 && joules > room ) { t.tempC = std::max( t.tempC, 100. ); joules -= room; const double off = std::min( water, joules / 2.26e6 ); joules -= off * 2.26e6; t.wet = std::max( 0., t.wet - off / std::max( props( t.mat ).drink * t.mass, 1e-9 ) ); } t.tempC += joules / ( t.mass * props( t.mat ).cp );
	}
	void lightning( double x, double y ) {
		int best = -1; double score = 0; for ( size_t i = 0; i < things.size(); i++ ) { auto& t = things[ i ]; const double d = std::hypot( t.x - x, t.y - y ), s = ( t.z + t.size ) * ( .3 + props( t.mat ).conduct ) / ( 1 + d * .1 ); if ( s > score ) score = s, best = (int) i; }
		if ( best < 0 ) return;
		auto& t = things[ best ]; events.push_back( { Struck, best, 1 } ); heat( t, 5e6 * ( 1 - .9 * props( t.mat ).conduct ) ); noise( x, y, 165 );
	}
	void step( double dt ) {
		if ( dt <= 0 ) return;
		dt = std::min( dt, .25 ); time += dt;
		for ( size_t i = 0; i < things.size(); i++ ) {
			auto& t = things[ i ]; const Props& p = props( t.mat ); const double area = t.size * t.size, u = windAt( w.wind, std::max( t.z, .3 ) );
			if ( p.drink > 0 ) { const double was = t.wet, full = p.drink * t.mass; t.wet = std::clamp( t.wet + ( w.rain / 3600 * area - ( 2e-5 + 1e-5 * u ) * ( .3 + w.sun ) * std::max( 0., t.tempC + 5 ) / 25 * area * ( t.wet > 0 ) ) * dt / std::max( full, 1e-6 ), 0., 1. ); if ( was < .8 && t.wet >= .8 ) events.push_back( { Soaked, (int) i, t.wet } ); if ( was > .05 && t.wet <= .05 ) events.push_back( { Dried, (int) i, 0 } ); }
			if ( ! t.burning ) heat( t, ( w.airC - t.tempC ) * ( 8 + 4 * u ) * area * 3 * std::min( dt, .25 * t.mass * p.cp / ( ( 8 + 4 * u ) * area * 3 ) ) );
			if ( p.ignite > 0 && ! t.burning && t.fuel > .02 && t.tempC > p.ignite && t.wet < .3 ) { t.burning = true; events.push_back( { Ignited, (int) i, t.tempC } ); }
			if ( t.burning ) {
				t.tempC = std::max( t.tempC, 700. ); t.fuel -= .012 * area * 6 * ( 1 + .08 * u ) / t.mass * dt; const double drown = w.rain / 3600 * area * 2.26e6, make = .012 * area * 6 * p.fuel;  // rain must carry off a good part of the fire's own heat
				if ( t.fuel <= .02 ) { t.burning = false; t.broken = true; t.mat = Ash; events.push_back( { Charred, (int) i, 0 } ); } else if ( t.wet >= .6 || drown > .015 * make ) { t.burning = false; t.tempC = 90; t.wet = std::max( t.wet, .6 ); events.push_back( { Drowned, (int) i, 0 } ); }
				for ( size_t k = 0; t.burning && k < things.size(); k++ ) if ( k != i ) {  // flames lean with the wind and reach what lies downwind
					auto& o = things[ k ]; const double dx = o.x - t.x, dy = o.y - t.y, far = std::max( std::sqrt( dx * dx + dy * dy + std::pow( o.z - t.z, 2 ) ), .01 ), d = std::max( far - .5 * ( t.size + o.size ), .2 ); if ( far > 12 ) continue; const double along = ( dx * std::cos( w.dir ) + dy * std::sin( w.dir ) ) / far, lean = std::exp( .16 * std::min( u, 20. ) * along ); if ( ! o.burning ) heat( o, .3 * make * lean / ( 4 * PI * d * d ) * o.size * o.size * dt );
				}
			}
			if ( ! t.fixed ) {  // wind pushes; the thing moves only when that beats its grip
				const double push = .5 * RHO_AIR * u * u * area, hold = grip( t ) * t.mass * ( 1 + t.wet * p.drink ) * G; if ( push > hold ) { const bool still = std::hypot( t.vx, t.vy ) < .1; const double a = ( push - hold ) / t.mass; t.vx += std::cos( w.dir ) * a * dt; t.vy += std::sin( w.dir ) * a * dt; const double s = std::hypot( t.vx, t.vy ); if ( s > u ) { t.vx *= u / s; t.vy *= u / s; } if ( still ) events.push_back( { Blown, (int) i, push } ); } else { const double s = std::hypot( t.vx, t.vy ), k = s > 0 ? std::max( 0., 1 - grip( t ) * G * dt / s ) : 0; t.vx *= k; t.vy *= k; }
				t.x += t.vx * dt; t.y += t.vy * dt;
			}
		}
		for ( auto& t : things ) if ( t.burning ) for ( auto& a : animals ) { const double dx = a.x - t.x, dy = a.y - t.y, d = std::hypot( dx, dy ); if ( d < 25 ) { a.fear = 1; a.vx = dx / std::max( d, .1 ) * a.top; a.vy = dy / std::max( d, .1 ) * a.top; } }
		for ( auto& a : animals ) { a.x += a.vx * dt; a.y += a.vy * dt; a.fear = std::max( 0., a.fear - .08 * dt ); if ( a.fear < .3 ) { const double k = std::exp( -1.5 * dt ); a.vx *= k; a.vy *= k; } }
	}
};
}  // namespace world
