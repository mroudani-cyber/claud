# What stands in the streets of the city twenty years after: cars where they were left, the army's checkpoints, a field hospital, a crashed helicopter, lamps, signals, sheds, fire escapes, water tanks, rubbish.
#   python3 city_place.py <data folder> <game/city>  ->  things.f32, rows of 12 (see things_set in native/ext.cpp)
import sys, json, math, pickle, os, numpy as np
from shapely.geometry import Polygon
sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) ); from city_frame import ll
D, OUT = sys.argv[ 1 ], sys.argv[ 2 ]; X0, Z0, W, H, GZ = -1060, -2200, 2048, 2304, -1050.; rng = np.random.default_rng( 1946 ); U = rng.random; N_ = rng.normal
INF = json.load( open( OUT + '/things.json' ) )[ 'models' ]; ID = { m[ 'name' ]: i for i, m in enumerate( INF ) }; HALF = { m[ 'name' ]: ( m[ 'mesh' ][ 0 ][ 4 ][ 0 ] / 2, m[ 'mesh' ][ 0 ][ 4 ][ 2 ] / 2, m[ 'mesh' ][ 0 ][ 4 ][ 1 ] ) for m in INF }
mp = np.load( D + '/maps.npz' ); m2 = np.load( D + '/maps2.npz' ); land, own = mp[ 'land' ], mp[ 'own' ]; ker, ygr, rub = m2[ 'kerb' ], m2[ 'y' ], m2[ 'rubble' ]; soft = np.load( D + '/grow.npz' )[ 'soft' ]
seg = pickle.load( open( D + '/seg.pkl', 'rb' ) ); mesh = pickle.load( open( D + '/mesh.pkl', 'rb' ) ); NB = pickle.load( open( D + '/nb.pkl', 'rb' ) )[ 'NB' ]
BRICK, TOWER, OFFICE, GLASS, FLATS, LOW, CIVIC, WORKS = range( 8 ); quiet = lambda x, z: -640 < x < -380 and -1360 < z < -1050
def at( m, x, z ): gx, gz = np.clip( x - X0 - .5, 0, W - 1.01 ), np.clip( z - Z0 - .5, 0, H - 1.01 ); i, j = int( gz ), int( gx ); f, g = gx - j, gz - i; return float( ( m[ i, j ] * ( 1 - f ) + m[ i, j + 1 ] * f ) * ( 1 - g ) + ( m[ i + 1, j ] * ( 1 - f ) + m[ i + 1, j + 1 ] * f ) * g )
kerb = lambda x, z: at( ker, x, z ); inside = lambda x, z: X0 + 6 < x < X0 + W - 6 and Z0 + 6 < z < Z0 + H - 6
house = own >= 0; used = np.zeros_like( house )  # half metres
for k in ( 'broad', 'small' ):
	a = np.fromfile( f'{OUT}/place/{k}.f32', '<f4' ).reshape( -1, 16 ); i, j = ( ( a[ :, 11 ] - GZ - Z0 ) * 2 ).astype( int ), ( ( a[ :, 3 ] - X0 ) * 2 ).astype( int ); ok = ( i > 1 ) & ( j > 1 ) & ( i < H * 2 - 2 ) & ( j < W * 2 - 2 ); [ used.__setitem__( ( i[ ok ] + p, j[ ok ] + q ), True ) for p in ( -1, 0, 1 ) for q in ( -1, 0, 1 ) ]
def cells( x, z, yaw, hw, hl ):
	a, b = np.meshgrid( np.linspace( -hw, hw, max( 2, int( hw * 5 ) ) ), np.linspace( -hl, hl, max( 2, int( hl * 5 ) ) ) ); s, c = math.sin( yaw ), math.cos( yaw ); px = x + a * c + b * s; pz = z - a * s + b * c; return np.clip( ( ( pz - Z0 ) * 2 ).astype( int ), 0, H * 2 - 1 ), np.clip( ( ( px - X0 ) * 2 ).astype( int ), 0, W * 2 - 1 )
R = []; count = {}
def put( n, x, z, yaw=0., y=0., pitch=0., roll=0., s=1., paint=0., age=None, how=0, check=True, walls=True, pad=0. ):
	if n not in ID or not inside( x, z ): return False
	hw, hl, _ = HALF[ n ]
	if check:
		c = cells( x, z, yaw, hw * s + pad, hl * s + pad )
		if used[ c ].any() or walls and house[ c ].any() or not land[ c[ 0 ] // 2, c[ 1 ] // 2 ].all(): return False
		used[ cells( x, z, yaw, hw * s, hl * s ) ] = True
	R.append( ( ID[ n ], x, y, z + GZ, yaw, pitch, roll, s, U(), paint, U() if age is None else age, how ) ); count[ n ] = count.get( n, 0 ) + 1; return True
def noise( x, z, k, sd=0 ):  # broad patches of more and less
	x, z = x / k + sd * 7.3, z / k + sd * 3.1; i, j = math.floor( x ), math.floor( z ); f, g = x - i, z - j; f, g = f * f * ( 3 - 2 * f ), g * g * ( 3 - 2 * g ); h = lambda a, b: ( math.sin( a * 127.1 + b * 311.7 ) * 43758.5453 ) % 1; return ( h( i, j ) * ( 1 - f ) + h( i + 1, j ) * f ) * ( 1 - g ) + ( h( i, j + 1 ) * ( 1 - f ) + h( i + 1, j + 1 ) * f ) * g
def grad( x, z ): e = 1.5; g = np.array( ( kerb( x + e, z ) - kerb( x - e, z ), kerb( x, z + e ) - kerb( x, z - e ) ) ); l = np.linalg.norm( g ); return g / l if l > .4 else None  # away from the road
def to_kerb( x, z, want, near=6. ):  # slide to a given distance from the kerb line
	for _ in range( 6 ):
		k = kerb( x, z ); g = grad( x, z )
		if g is None or abs( want - k ) > near: return None
		x, z = x + g[ 0 ] * ( want - k ), z + g[ 1 ] * ( want - k )
	return ( x, z, g ) if abs( kerb( x, z ) - want ) < .3 else None
face = lambda dx, dz: math.atan2( dx, dz )  # the front of a thing looks along +z
# ---- streets as lines
roads = []; cur = None
for a in seg:
	x0, z0, x1, z1, w, ty, id_, name, lanes, way = a
	if ty != 1 or w < 4.5: cur = None; continue
	if cur and cur[ 'id' ] == id_ and math.hypot( cur[ 'P' ][ -1 ][ 0 ] - x0, cur[ 'P' ][ -1 ][ 1 ] - z0 ) < .5: cur[ 'P' ].append( ( x1, z1 ) )
	else: cur = dict( id=id_, P=[ ( x0, z0 ), ( x1, z1 ) ], w=float( w ), name=name, lanes=lanes, way=way ); roads.append( cur )
def walk( r, step, off=0. ):
	P = np.array( r[ 'P' ], float ); d = np.linalg.norm( np.diff( P, axis=0 ), axis=1 ); s = np.concatenate( ( [ 0 ], np.cumsum( d ) ) ); t = off
	while t < s[ -1 ]: i = min( np.searchsorted( s, t, 'right' ) - 1, len( d ) - 1 ); u = ( P[ i + 1 ] - P[ i ] ) / max( d[ i ], 1e-6 ); yield ( *( P[ i ] + u * ( t - s[ i ] ) ), *u, t, s[ -1 ] ); t += step() if callable( step ) else step
print( 'roads', len( roads ), 'km', round( sum( np.linalg.norm( np.diff( np.array( r[ 'P' ] ), axis=0 ), axis=1 ).sum() for r in roads ) / 1000, 1 ) )
nodes = {}
for r in roads:
	for e, o in ( ( r[ 'P' ][ 0 ], r[ 'P' ][ 1 ] ), ( r[ 'P' ][ -1 ], r[ 'P' ][ -2 ] ) ): k = ( round( e[ 0 ] ), round( e[ 1 ] ) ); v = np.array( o ) - np.array( e ); nodes.setdefault( k, [] ).append( ( v / ( np.linalg.norm( v ) + 1e-9 ), r[ 'w' ] ) )
cross = [ ( k, v ) for k, v in nodes.items() if len( v ) >= 3 and inside( *k ) and at( land.astype( float ), *k ) > .5 ]
def frame( x, z, d ): d = np.array( d, float ); s = np.array( ( -d[ 1 ], d[ 0 ] ) ); return lambda a, b: ( x + d[ 0 ] * a + s[ 0 ] * b, z + d[ 1 ] * a + s[ 1 ] * b )  # a along, b to the right
# ---- the army's checkpoints on the wide streets
posts = []
for r in sorted( roads, key=lambda r: -r[ 'w' ] ):
	for x, z, dx, dz, t, L in walk( r, 12., 14. ):
		if t > L - 14 or r[ 'w' ] < 10. or r[ 'w' ] > 24 or len( posts ) >= 13 or quiet( x, z ) or not inside( x, z ) or not -14 < kerb( x, z ) < -4.4 or any( math.hypot( x - p[ 0 ], z - p[ 1 ] ) < 270 for p in posts ) or at( rub, x, z ) > .2: continue
		posts.append( ( x, z, dx, dz, r[ 'w' ], r[ 'name' ] ) )
for i, ( x, z, dx, dz, w, nm ) in enumerate( posts ):
	F = frame( x, z, ( dx, dz ) ); yaw = face( dx, dz ); hw = w / 2; q = lambda n, a, b, t=0., **k: put( n, *F( a, b ), yaw + t, **k ); gap = rng.integers( 2 ) * 2 - 1
	for row, a0 in enumerate( ( 0., 11. ) ):  # two rows of barriers, one way through each, not opposite each other
		for b in np.arange( -hw - 1.2, hw + 1.3, 2. * HALF[ 'jersey' ][ 0 ] + .12 if HALF[ 'jersey' ][ 0 ] > HALF[ 'jersey' ][ 1 ] else 2. * HALF[ 'jersey' ][ 1 ] + .12 ):
			if abs( b - gap * ( 1 - 2 * row ) * hw * .5 ) > 1.9: q( 'jersey' if U() < .7 else 'jersey2', a0 + N_( 0, .12 ), b, ( 0 if HALF[ 'jersey' ][ 0 ] > HALF[ 'jersey' ][ 1 ] else math.pi / 2 ) + N_( 0, .05 ), pad=-.1 )
	for b in np.linspace( -hw + 1, hw - 1, 5 ): q( 'hedgehog', -9. + N_( 0, .8 ), b + N_( 0, .4 ), U() * 6 )
	for b in np.arange( -hw - 2, hw + 2.1, 4.1 ): q( 'wire', -5.5 + N_( 0, .3 ), b, N_( 0, .08 ), pad=-.1 )
	q( 'mrap', 21., -gap * hw * .45, .5 + N_( 0, .1 ), age=.35 ); q( 'himars', 33., gap * hw * .4, -.15, age=.4 ) if i in ( 0, 3, 7 ) else q( 'jeep' if i % 2 else 'boxtruck', 31., gap * hw * .45, 2.8 )
	for a, b, t in ( ( 3.4, -hw + .9, 0. ), ( 3.4, hw - .9, 0. ), ( 14.5, gap * ( hw - 1.4 ), .5 ), ( 16.5, -gap * ( hw - .8 ), 1.4 ) ): q( 'sandbags', a, b, t + math.pi + N_( 0, .1 ), pad=-.05 )
	for a, b in ( ( 5., -hw - 1.6 ), ( 5., hw + 1.6 ), ( 18., hw + 1.4 ) ): q( 'floods', a, b, math.pi + N_( 0, .5 ) )
	for b in ( -hw - .9, hw + .9 ): q( 'qsign', -2.6, b, math.pi + N_( 0, .12 ) )
	for a in ( 14., 23., 31. ): [ q( 'tent', a + 2, s * ( hw + 4.4 ), rng.integers( 2 ) * math.pi + math.pi / 2 * 0, age=.6, pad=.1 ) for s in ( -1, 1 ) if U() < .6 ]
	for _ in range( 10 ): a, b = U() * 26 + 4, ( U() * 2 - 1 ) * ( hw + 2.5 ); q( ( 'mcrate', 'mcrate', 'barrel', 'jerry', 'crate2', 'medbox', 'generator' )[ rng.integers( 7 ) ], a, b, U() * 6 )
	if i % 2 == 0:
		for k in range( rng.integers( 8, 18 ) ): q( 'bodybag', 37. + ( k // 9 ) * 2.4 + N_( 0, .08 ), -hw + 1.2 + ( k % 9 ) * .95, math.pi / 2 + N_( 0, .06 ) )
print( 'checkpoints', [ ( p[ 5 ], round( p[ 0 ] ), round( p[ 1 ] ) ) for p in posts ] )
# ---- field hospital in the park at City Hall, the helicopter by the Battery
hx, hz = ( float( v ) for v in ll( -74.0070, 40.7122 ) ); print( 'hospital', round( hx ), round( hz + GZ ), 'kerb', round( kerb( hx, hz ), 1 ) )
for i in range( 3 ):
	for j in range( 4 ): put( 'tent', hx - 14 + i * 11 + N_( 0, .3 ), hz - 20 + j * 11 + N_( 0, .3 ), math.pi / 2 * 0 + N_( 0, .03 ), age=.7 )
for i in range( 90 ):
	n = ( 'bodybag', 'bodybag', 'bodybag', 'bed', 'wchair', 'medbox', 'medbox', 'crate2', 'mcrate', 'generator', 'floods', 'truck' )[ rng.integers( 12 ) ]; put( n, hx + N_( 0, 17 ), hz + N_( 0, 19 ), U() * 6 if n != 'bodybag' else round( U() ) * math.pi / 2 + N_( 0, .1 ), how=1 if n == 'floods' else 0 )
for k in range( 40 ): put( 'bodybag', hx + 24 + ( k % 4 ) * 2.3, hz - 14 + ( k // 4 ) * .95, math.pi / 2 * 0 + N_( 0, .05 ) )
from scipy import ndimage as nd
room = nd.distance_transform_edt( ~( house[ ::2, ::2 ] | used[ ::2, ::2 ] | ~land ) ); zz, xx = np.mgrid[ 0:H, 0:W ]; q = np.where( ( zz + Z0 > -420 ) & ( zz + Z0 < -40 ) & ( ker > 3 ) & ( abs( xx + X0 ) < 330 ), room, 0 ); i, j = np.unravel_index( q.argmax(), q.shape ); cx, cz = j + X0 + .5, i + Z0 + .5
print( 'helicopter', round( cx ), round( cz + GZ ), 'room', round( float( q.max() ), 1 ) ); put( 'heli', cx, cz, 2.2, y=-.55, pitch=.10, roll=.24, age=1., how=1, check=False ); used[ cells( cx, cz, 2.2, 3, 8 ) ] = True
for k in range( 14 ): a, d = U() * 6.28, 6 + U() * 12; put( ( 'mcrate', 'barrel', 'jerry', 'bodybag', 'girder' )[ rng.integers( 5 ) ], cx + math.cos( a ) * d, cz + math.sin( a ) * d, U() * 6 )
# ---- subway entrances where the stations are
for lon, lat in ( ( -74.0141, 40.7045 ), ( -74.0130, 40.7031 ), ( -74.0137, 40.7020 ), ( -74.0133, 40.7072 ), ( -74.0138, 40.7078 ), ( -74.0119, 40.7075 ), ( -74.0092, 40.7068 ), ( -74.0110, 40.7064 ), ( -74.0094, 40.7101 ), ( -74.0066, 40.7093 ), ( -74.0112, 40.7106 ), ( -74.0088, 40.7131 ), ( -74.0070, 40.7134 ), ( -74.0093, 40.7155 ), ( -74.0085, 40.7142 ), ( -74.0069, 40.7193 ), ( -74.0062, 40.7228 ), ( -74.0053, 40.7208 ), ( -74.0018, 40.7195 ), ( -73.9998, 40.7181 ), ( -74.0041, 40.7131 ), ( -73.9939, 40.7203 ) ):
	x, z = ( float( v ) for v in ll( lon, lat ) )
	for k in range( 60 ):
		p = to_kerb( x + N_( 0, 4 + k * .5 ), z + N_( 0, 4 + k * .5 ), 1.35, 14. )
		if p and put( 'subway', p[ 0 ], p[ 1 ], face( *p[ 2 ] ) + math.pi * 0, how=1, age=.5 ): break
# ---- houses: sheds over the pavement, scaffolds, fire escapes, awnings, air conditioners
fronts = [ f for f in mesh[ 'fronts' ] ]; rng.shuffle( fronts ); fallen = set( int( v ) for v in mesh[ 'fallen' ] ); lean = set( int( v ) for v in mesh[ 'lean' ] ); nesc = 0
for f in fronts:
	i = int( f[ 0 ] ); b = NB[ i ]; O = np.array( f[ 1:4 ], float ); e = np.array( f[ 4:7 ], float ); n = np.array( f[ 7:10 ], float ); L, vt = float( f[ 10 ] ), float( f[ 11 ] )
	if i in fallen or i in lean or not inside( O[ 0 ], O[ 2 ] ): continue
	yaw = face( n[ 0 ], n[ 2 ] ); y0 = float( b[ 'y0' ] ); nb = max( 1, int( L / b[ 'bay' ] + .5 ) ); bw = L / nb; fl, gr = float( b[ 'fl' ] ), float( b[ 'gr' ] ); spot = lambda u, d: ( O[ 0 ] + e[ 0 ] * u + n[ 0 ] * d, O[ 2 ] + e[ 2 ] * u + n[ 2 ] * d ); shed = False; q_ = quiet( O[ 0 ], O[ 2 ] )
	if vt > 16 and L > 8 and U() < .085 and not q_:  # a shed along the whole front
		w = 2 * HALF[ 'shed' ][ 0 ]; k = int( ( L - .4 ) / w )
		for j in range( k ): x, z = spot( ( L - k * w ) / 2 + ( j + .5 ) * w, HALF[ 'shed' ][ 1 ] + .25 ); shed |= put( 'shed', x, z, yaw, how=1, pad=-.25, walls=False ) if kerb( *spot( ( j + .5 ) * w, 2 * HALF[ 'shed' ][ 1 ] ) ) > .1 else False
		if shed and U() < .6:
			for j in range( int( L / 2.3 ) ):
				for s in range( int( min( vt - 5, 6 + U() * 22 ) / 6 ) ): x, z = spot( 1.3 + j * 2.3, .95 ); put( 'scaffold', x, z, yaw, y=y0 + 3.15 + s * 5.98, how=2, check=False )
	old = b[ 's' ] in ( BRICK, LOW, FLATS, WORKS ) and vt < 34 and b[ 'yr' ] < 1950
	if old and L > 5.2 and vt > gr + fl * 1.8 and U() < .52 and not shed and 'escape' in ID:
		s = fl / 3.6; hw, hl, hh = ( v * s for v in HALF[ 'escape' ] ); cols = [ L / 2 ] if L < 15 else [ L * .27, L * .73 ]; m = int( ( vt - gr - .8 ) / fl )
		for u in cols:
			u = ( min( nb - 1, max( 0, round( u / bw - .5 ) ) ) + .5 ) * bw; x, z = spot( np.clip( u, hw + .1, L - hw - .1 ), hl + .02 )
			for k in range( m ): put( 'escape', x, z, yaw, y=y0 + gr + k * fl + .12 - .95 * s, s=s, how=2, check=False, paint=0, age=.4 + .6 * U() ); nesc += 1
	elif b[ 's' ] in ( BRICK, LOW, FLATS, OFFICE ) and vt < 60:  # air conditioners in the windows
		m = min( int( ( vt - gr - .6 ) / fl ), 9 )
		for k in range( m ):
			for j in range( nb ):
				if U() < ( .14 if b[ 's' ] != OFFICE else .03 ): x, z = spot( ( j + .5 ) * bw + N_( 0, .08 ), .17 ); put( 'winac', x, z, yaw, y=y0 + gr + k * fl + ( 1 - b[ 'wh' ] ) * fl * .56 + .03, how=2, check=False, roll=N_( 0, .02 ), pitch=abs( N_( 0, .04 ) ) )
	if b[ 's' ] in ( BRICK, LOW, FLATS ) and not shed and not q_:
		j = 0
		while j < nb:
			w = max( 1, round( 3.4 / bw ) )
			if j + w <= nb and U() < .20: s = min( 1.25, w * bw / 3.5 ); x, z = spot( ( j + w / 2 ) * bw, HALF[ 'awning' ][ 1 ] * s ); put( 'awning', x, z, yaw, y=y0 + min( gr - 1.55, 2.7 ), s=s, how=2, check=False ); j += w
			j += 1
		for _ in range( rng.integers( 0, 3 ) if U() < .5 else 0 ):  # what was dragged out of the shops
			x, z = spot( U() * L, .5 + abs( N_( 0, .7 ) ) ); put( ( 'carton', 'carton', 'crate2', 'crate', 'chair', 'wchair', 'desk', 'tv', 'truck', 'trashbag', 'sofa', 'wetfloor' )[ rng.integers( 12 ) ], x, z, U() * 6.3, pitch=0 if U() < .6 else math.pi / 2 * ( U() < .5 ) )
	if vt > 9 and U() < .05: x, z = spot( U() * L, HALF[ 'box1' ][ 1 ] + .05 ); put( 'box1' if U() < .5 else 'box2', x, z, yaw, how=1 )
	if vt > 9 and U() < .04 and not q_: x, z = spot( U() * L, HALF[ 'dumpster' ][ 1 ] + .15 ); put( 'dumpster', x, z, yaw + N_( 0, .08 ), how=1 )
# ---- roofs
roof = {}
for i, a, P in mesh[ 'roofs' ]: roof.setdefault( int( i ), [] ).append( ( a, np.array( P ) ) )
for i, L in roof.items():
	b = NB[ i ]
	if i in fallen or i in lean: continue
	L.sort( key=lambda v: -v[ 0 ] ); a, P = L[ 0 ]; pg = Polygon( P[ :, ( 0, 2 ) ] ).buffer( 0 )
	if a < 60 or pg.is_empty: continue
	y = float( P[ :, 1 ].mean() ); h = y - float( b[ 'y0' ] ); inn = pg.buffer( -2.4 ); th = b[ 'c' ]; mn = Polygon( pg.minimum_rotated_rectangle ).exterior.coords; yaw = face( mn[ 1 ][ 0 ] - mn[ 0 ][ 0 ], mn[ 1 ][ 1 ] - mn[ 0 ][ 1 ] ); here = []
	if inn.is_empty: continue
	def roofput( n, **k ):
		lo, hi = np.array( inn.bounds[ :2 ] ), np.array( inn.bounds[ 2: ] ); from shapely.geometry import Point
		for _ in range( 24 ):
			p = lo + ( hi - lo ) * rng.random( 2 ); r = max( HALF[ n ][ :2 ] )
			if inn.contains( Point( p ) ) and all( math.hypot( p[ 0 ] - o[ 0 ], p[ 1 ] - o[ 1 ] ) > r + o[ 2 ] for o in here ): here.append( ( *p, r ) ); return put( n, *p, yaw + rng.integers( 4 ) * math.pi / 2, y=y - .02, how=2, check=False, **k )
	if 16 < h < 130 and b[ 's' ] in ( BRICK, FLATS, OFFICE, TOWER, LOW, WORKS ):
		if U() < ( .62 if b[ 'yr' ] < 1965 else .15 ): roofput( 'tank', s=.9 + .3 * U() )
		if a > 500 and U() < .4: roofput( 'tank', s=.9 + .3 * U() )
	if h > 9 and U() < .65: roofput( 'stairhouse' )
	for _ in range( int( min( 5, a / 260 ) + U() ) ): roofput( 'hvac', s=.7 + .5 * U() )
	for _ in range( int( min( 5, a / 200 ) + U() ) ): roofput( 'aircon' if U() < .5 else 'aircon2' )
# ---- corners: signals; along the kerb: lamps, hydrants, boxes, shelters
for ( x, z ), arms in cross:
	A = sorted( arms, key=lambda a: math.atan2( a[ 0 ][ 1 ], a[ 0 ][ 0 ] ) ); m = len( A ); done = 0
	for i in range( m ):
		d = A[ i ][ 0 ] + A[ ( i + 1 ) % m ][ 0 ]; l = np.linalg.norm( d )
		if l < .3 or done >= 2 or U() < .2: continue
		d /= l; k = next( ( t for t in np.arange( 2, 22, .5 ) if inside( x + d[ 0 ] * t, z + d[ 1 ] * t ) and kerb( x + d[ 0 ] * t, z + d[ 1 ] * t ) > .7 ), None )
		if k is None: continue
		px, pz = x + d[ 0 ] * k, z + d[ 1 ] * k; a = A[ i ][ 0 ]; f = np.array( ( -d[ 0 ], -d[ 1 ] ) ); b = max( ( np.array( ( -a[ 1 ], a[ 0 ] ) ), np.array( ( a[ 1 ], -a[ 0 ] ) ) ), key=lambda v: v @ f ); c = HALF[ 'signal' ][ 1 ] - .35; fell = U() < .10
		if used[ cells( px, pz, 0, .3, .3 ) ].any() or house[ cells( px, pz, 0, .4, .4 ) ].any(): continue
		used[ cells( px, pz, 0, .35, .35 ) ] = True; put( 'signal', px + b[ 0 ] * c, pz + b[ 1 ] * c, face( *b ) + N_( 0, .05 ), how=1, check=False ); done += 1
		for t, n in ( ( 2.2, 'trashcan' if U() < .5 else 'trashcan2' ), ( 3.6, 'mailbox' if U() < .35 else 'newsbox' ), ( 4.3, 'newsbox' ), ( 5., 'newsbox' ), ( 7., 'booth' if U() < .4 else 'rack' ) ):
			p = to_kerb( px + a[ 0 ] * t, pz + a[ 1 ] * t, .75 )
			if p and U() < .62: put( n, p[ 0 ], p[ 1 ], face( *p[ 2 ] ) + ( N_( 0, .08 ) if U() < .85 else U() * 6 ), how=1 )
for r in roads:
	for x, z, dx, dz, t, L in walk( r, 27., 13. + 6 * U() ):
		for s in ( -1, 1 ) if r[ 'w' ] > 11 else ( ( 1, ) if int( t / 27 ) % 2 else ( -1, ) ):
			if not inside( x, z ): continue
			p = to_kerb( x - dz * s * r[ 'w' ] / 2, z + dx * s * r[ 'w' ] / 2, .55, 9. )
			if not p or used[ cells( p[ 0 ], p[ 1 ], 0, .3, .3 ) ].any(): continue
			n = 'cobra'; c = HALF[ 'cobra' ][ 1 ] - .2; yaw = face( -p[ 2 ][ 0 ], -p[ 2 ][ 1 ] ); used[ cells( p[ 0 ], p[ 1 ], 0, .3, .3 ) ] = True
			if U() < .92: put( n, p[ 0 ] - p[ 2 ][ 0 ] * c, p[ 1 ] - p[ 2 ][ 1 ] * c, yaw + N_( 0, .04 ), how=1, check=False, roll=N_( 0, .03 ) )
	if r[ 'w' ] > 10:
		for x, z, dx, dz, t, L in walk( r, 130., 40 * U() + 20 ):
			s = rng.integers( 2 ) * 2 - 1; p = to_kerb( x - dz * s * r[ 'w' ] / 2, z + dx * s * r[ 'w' ] / 2, 1.25, 9. ) if inside( x, z ) else None
			if p: put( 'shelter', p[ 0 ], p[ 1 ], face( -p[ 2 ][ 0 ], -p[ 2 ][ 1 ] ), how=1 )
for h in json.load( open( D + '/hydr.json' ) ):
	x, z = ( float( v ) for v in ll( float( h[ 'longitude' ] ), float( h[ 'latitude' ] ) ) )
	if inside( x, z ) and abs( kerb( x, z ) ) < 6: p = to_kerb( x, z, .5, 8. ); put( 'hydrant' if U() < .4 else 'hydrant2', p[ 0 ], p[ 1 ], face( -p[ 2 ][ 0 ], -p[ 2 ][ 1 ] ) + N_( 0, .2 ), how=1 ) if p else None
# ---- cars: along the kerbs, stuck in the lanes, wrecked on the pavements
KIND = dict( cab=.13, police=.035, volvo=.09, wreck=.12, jeep=.03, hummer=.06, c10=.08, pickup=.10, jpickup=.10, covered=.05, taxi=.13, boxtruck=.05, ambu=.012, ambu2=.02 ); KN = [ k for k in KIND if k in ID ]; KP = np.array( [ KIND[ k ] for k in KN ] ); KP /= KP.sum(); OWN = dict( c10=1, pickup=1, jpickup=1, hummer=1, boxtruck=1 )
def car( x, z, yaw, small=False, **k ):
	n = KN[ rng.choice( len( KN ), p=KP ) ]; n = 'wreck' if small and HALF[ n ][ 1 ] > 3 else n; return put( n, x, z, yaw, paint=.05 + .9 * U() if n in OWN else 0., age=min( 1., .25 + .75 * U() ** .8 ), **k )
for r in roads:
	left = r[ 'way' ] == 'TF'  # which way it ran
	for s in ( -1, 1 ):
		if r[ 'w' ] < 6 and s < 0: continue
		for x, z, dx, dz, t, L in walk( r, lambda: 5.6 + U() * 1.4, 4 * U() ):
			if not inside( x, z ) or quiet( x, z ) or U() > .10 + .62 * noise( x, z, 85. ) ** 1.3: continue
			p = to_kerb( x - dz * s * r[ 'w' ] / 2, z + dx * s * r[ 'w' ] / 2, -1.22, 5. )
			if not p: continue
			g = p[ 2 ]; a = np.array( ( -g[ 1 ], g[ 0 ] ) ); one = r[ 'way' ] in ( 'FT', 'TF' ); go = ( dx, dz ) if not left else ( -dx, -dz ); go = go if one else ( dx * s, dz * s ); a = a if a @ np.array( go ) > 0 else -a; w = U()
			car( *p[ :2 ], face( *a ) + N_( 0, .025 ), pad=.12 ) if w > .10 else car( *p[ :2 ], face( *a ) + rng.choice( ( -1, 1 ) ) * ( .15 + .5 * U() ), pad=.1 )
	lanes = max( 1, int( ( r[ 'w' ] - 4.6 ) / 3.1 ) ); one = r[ 'way' ] in ( 'FT', 'TF' )
	for k in range( lanes ):  # those that never got out
		o = ( k + .5 - lanes / 2 ) * 3.1
		for x, z, dx, dz, t, L in walk( r, lambda: 6. + U() * 5, 6 * U() ):
			jam = noise( x, z, 130., 5 ); p = max( 0., jam - .42 ) * ( 1.5 if r[ 'w' ] > 9.5 else .8 )
			if not inside( x, z ) or quiet( x, z ) or U() > p or kerb( x - dz * o, z + dx * o ) > -1.6: continue
			go = ( dx, dz ) if ( one and not left ) or ( not one and o > 0 ) else ( -dx, -dz ); big = U(); yaw = face( *go ) + ( N_( 0, .06 ) if U() < .8 else N_( 0, .7 ) ); px, pz = x - dz * ( o + N_( 0, .25 ) ), z + dx * ( o + N_( 0, .25 ) )
			if big < .035 and r[ 'w' ] > 9: put( 'bus' if U() < .6 else 'townbus', px, pz, yaw, age=.4 + .6 * U() )
			elif big < .05: put( 'garbage', px, pz, yaw, age=.6 )
			else: car( px, pz, yaw, pad=.15 )
	for x, z, dx, dz, t, L in walk( r, 58., 50 * U() ):  # and those that ran onto the pavement
		if inside( x, z ) and U() < .22 and not quiet( x, z ): s = rng.integers( 2 ) * 2 - 1; p = to_kerb( x - dz * s * r[ 'w' ] / 2, z + dx * s * r[ 'w' ] / 2, .6 + U(), 9. ); car( *p[ :2 ], face( dx * s, dz * s ) + s * ( .3 + .6 * U() ), small=True ) if p else None
# ---- rubble's big pieces, rubbish
i, j = np.nonzero( ( rub > .22 ) & ~house[ ::2, ::2 ] & land ); k = rng.permutation( len( i ) )[ :5200 ]
for a, b in zip( i[ k ], j[ k ] ):
	x, z = b + X0 + U(), a + Z0 + U(); n = ( 'slab', 'slab', 'slab2', 'slab2', 'girder', 'brickheap', 'brickheap' )[ rng.integers( 7 ) ]; put( n, x, z, U() * 6.3, y=-.12 * U(), pitch=N_( 0, .16 ), roll=N_( 0, .16 ), s=.6 + .7 * U(), walls=False )
print( 'rubble field', len( i ) )
for r in roads:
	for x, z, dx, dz, t, L in walk( r, 3.4, 3 * U() ):
		if not inside( x, z ) or quiet( x, z ): continue
		s = rng.integers( 2 ) * 2 - 1; p = to_kerb( x - dz * s * r[ 'w' ] / 2, z + dx * s * r[ 'w' ] / 2, .9 + abs( N_( 0, .6 ) ), 9. ); c = noise( x, z, 24., 9 )
		if not p or c < .52 or U() > .8: continue
		m = 1 + int( U() * 4 * ( c > .7 ) )
		for _ in range( m ): n = ( 'trashbag', 'trashbag', 'trashbag', 'trashbag', 'carton', 'carton', 'tyre', 'crate2', 'jerry', 'rim', 'trashcan', 'trashcan2', 'crate', 'chair', 'wetfloor', 'barrel' )[ rng.integers( 16 ) ]; lie = n in ( 'tyre', 'trashcan', 'trashcan2', 'chair', 'barrel', 'wetfloor' ) and U() < .55; put( n, p[ 0 ] + N_( 0, .5 ), p[ 1 ] + N_( 0, .5 ), U() * 6.3, y=HALF[ n ][ 1 ] if lie else 0., pitch=math.pi / 2 if lie else 0., pad=-.03 )
i, j = np.nonzero( ( soft > .6 ) & ( ker > 3.5 ) & ( ker < 30 ) & land & ~house[ ::2, ::2 ] ) if soft.shape == ker.shape else ( ( np.array( np.nonzero( soft > .6 ) ) * 2 ) )
for a in rng.permutation( len( i ) )[ :420 ]: x, z = j[ a ] + X0 + 1., i[ a ] + Z0 + 1.; g = grad( x, z ); put( 'bench', x, z, face( -g[ 0 ], -g[ 1 ] ) if g is not None else U() * 6, how=1 ) if kerb( x, z ) > 3 else None
A = np.array( R, '<f4' ); A.tofile( OUT + '/things.f32' ); print( len( A ), 'things', round( A.nbytes / 1e6, 2 ), 'MB,', nesc, 'landings' ); print( dict( sorted( count.items(), key=lambda v: -v[ 1 ] ) ) ); print( 'missing', [ n for n in ( 'escape bench winac awning tank signal cobra subway shed scaffold mailbox newsbox booth shelter hedgehog wire sandbags tent slab slab2 girder brickheap hvac stairhouse qsign bodybag dumpster rack' ).split() if n not in ID ] )
