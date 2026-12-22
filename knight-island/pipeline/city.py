# The city: Lower Manhattan as the city's own open data has it (3D building model, lots, roadbeds, pavements, trees, hydrants), twenty years after the war.
#   python3 city.py <data folder>      writes game/city/*
# Data: NYC Open Data / DoITT 3-D Building Model, MapPLUTO, Planimetrics (roadbed, sidewalk), street centerline, 2015 tree census.
import sys, os, json, pickle, math, zlib, struct, time, numpy as np
from PIL import Image, ImageDraw
import mapbox_earcut as earcut
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) ); from city_frame import ft, ll
D = sys.argv[ 1 ]; OUT = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/city'; os.makedirs( OUT, exist_ok=True ); rng = np.random.default_rng( 7 ); T0 = time.time()
def say( *a ): print( f'{ time.time() - T0:5.1f}', *a, flush=True )
J = lambda n: json.load( open( f'{ D }/{ n }.json' ) )
# ---- the map: metres in the city's frame, corner X0 Z0, one cell a metre
X0, Z0, W, H = -1060, -2200, 2048, 2304; GZ = -1050.; DROP = 2.2; FT = .3048006; CUT = -2125.   # GZ: where the frame lies in the game; DROP: how far the sea has risen
def poly( im, x, z, v, s ): ImageDraw.Draw( im ).polygon( list( zip( ( np.asarray( x ) - X0 ) * s, ( np.asarray( z ) - Z0 ) * s ) ), fill=v )
SS = 4; road = Image.new( 'L', ( W * SS, H * SS ), 0 ); walk = Image.new( 'L', ( W * SS, H * SS ), 0 ); high = []
for f, im in ( ( 'walk', walk ), ( 'road', road ) ):
	for r in J( f ):
		for pl in r[ 'the_geom' ][ 'coordinates' ]:
			a = np.array( pl[ 0 ] ); x, z = ll( a[ :, 0 ], a[ :, 1 ] )
			if f == 'road' and r.get( 'sub_code' ) == '350010': high.append( np.stack( ( x, z ), 1 ) ); continue   # bridges and ramps stand over the rest
			poly( im, x, z, 255, SS )
			for h in pl[ 1: ]: a = np.array( h ); poly( im, *ll( a[ :, 0 ], a[ :, 1 ] ), 0, SS )
road = np.asarray( road ) > 0; walk = np.asarray( walk ) > 0; say( 'streets', road.mean(), walk.mean(), 'raised', len( high ) )
B = []; pts = []
for bin_, P in pickle.load( open( f'{ D }/b12.pkl', 'rb' ) ):
	g = [ p for p in P if p[ 0 ] == 'G' ]
	if not g: continue
	c = np.concatenate( [ p[ 1 ] for p in g ] ); x, z = ft( c[ :, 0 ], c[ :, 1 ] ); cx, cz = ( x.min() + x.max() ) / 2, ( z.min() + z.max() ) / 2
	Q = [ ( k, np.stack( ( *ft( v[ :, 0 ], v[ :, 1 ] ), v[ :, 2 ] * FT - DROP ), 1 ), [ np.stack( ( *ft( h[ :, 0 ], h[ :, 1 ] ), h[ :, 2 ] * FT - DROP ), 1 ) for h in hs ] ) for k, v, hs in P ]
	y0 = min( q[ 1 ][ :, 2 ].min() for q in Q if q[ 0 ] == 'G' ); top = max( q[ 1 ][ :, 2 ].max() for q in Q ); B.append( dict( bin=bin_, Q=Q, c=( cx, cz ), y0=y0, top=top ) )
say( 'buildings read', len( B ) )
# ---- which are ours: on this shore, south of the cut
def inside( x, z ): return X0 + 12 < x < X0 + W - 6 and CUT - 46 * math.sin( x * .011 ) - 25 * math.sin( x * .031 + 1. ) < z < -60 and z < -860 + ( 850 - x ) * 1.5 + 200
shore = J( 'line' )
NB = [ b for b in B if inside( *b[ 'c' ] ) ]
land = np.zeros( ( H, W ), bool ); im = Image.new( 'L', ( W, H ), 0 )
for b in NB:
	for q in b[ 'Q' ]:
		if q[ 0 ] == 'G': poly( im, q[ 1 ][ :, 0 ], q[ 1 ][ :, 1 ], 255, 1 )
foot1 = np.asarray( im ) > 0; land = foot1 | walk[ 2::4, 2::4 ] | road[ 2::4, 2::4 ]
land = nd.binary_fill_holes( nd.binary_closing( np.pad( land, 60 ), iterations=26 )[ 60:-60, 60:-60 ] ); lab, n = nd.label( land ); big = np.argmax( nd.sum( land, lab, range( 1, n + 1 ) ) ) + 1; land = lab == big
zz, xx = np.mgrid[ 0:H, 0:W ]; wx, wz = xx + X0 + .5, zz + Z0 + .5; edge = CUT - 46 * np.sin( wx * .011 ) - 25 * np.sin( wx * .031 + 1. ); land &= wz > edge - 6.
NB = [ b for b in NB if land[ min( H - 1, max( 0, int( b[ 'c' ][ 1 ] - Z0 ) ) ), min( W - 1, max( 0, int( b[ 'c' ][ 0 ] - X0 ) ) ) ] ]; say( 'ours', len( NB ), 'land', land.sum() / 1e6, 'km2' )
# ---- how high the ground is
P = np.array( [ b[ 'c' ] for b in NB ] ); V = np.array( [ b[ 'y0' ] for b in NB ] ); md = np.array( [ np.median( V[ np.argsort( ( ( P - p ) ** 2 ).sum( 1 ) )[ :7 ] ] ) for p in P ] ); V = np.clip( V, md - 1.2, md + 1.2 )
s = 8; gx, gz = np.meshgrid( np.arange( X0, X0 + W + s, s ), np.arange( Z0, Z0 + H + s, s ) ); I = LinearNDInterpolator( P, V )( gx, gz ); Nn = NearestNDInterpolator( P, V )( gx, gz ); I = np.where( np.isnan( I ), Nn, I ); I = nd.gaussian_filter( I, 3.2 )
base = nd.zoom( I, s, order=1 )[ :H, :W ]; base = nd.gaussian_filter( base, 5 )
dl = nd.distance_transform_edt( land ); ds = nd.distance_transform_edt( ~land ); noise = lambda sc, seed: ( lambda a: ( a - a.mean() ) / a.std() )( nd.gaussian_filter( np.random.default_rng( seed ).standard_normal( ( H, W ) ).astype( np.float32 ), sc, mode='wrap' ) )
n40, n9, n3 = noise( 40, 1 ), noise( 9, 2 ), noise( 2.6, 3 ); y = base + n40 * .22 + n9 * .05; y = np.maximum( y, .15 + n40 * .35 )   # the lowest streets stand in water here and there
north = np.clip( ( wz - edge ) / 70., 0., 1. ); y = y * north + ( 1. - north ) * ( -1.6 + n9 * 1.3 + n3 * .35 )
say( 'ground', y[ land ].min(), y[ land ].max(), 'flooded share', ( y[ land ] < 0 ).mean() )
# kerbs: how far to the edge of the roadway, the pavement and the blocks positive
raised = ~road; sd = nd.distance_transform_edt( raised ) - nd.distance_transform_edt( ~raised ); sd = nd.gaussian_filter( sd / SS, 1.5 ); kerb = sd.reshape( H, SS, W, SS ).mean( ( 1, 3 ) ).astype( np.float32 ); del sd
pav = nd.gaussian_filter( walk.reshape( H, SS, W, SS ).mean( ( 1, 3 ) ).astype( np.float32 ), .7 ); roadm = road.reshape( H, SS, W, SS ).mean( ( 1, 3 ) )
say( 'kerbs' )
# ---- how tall everything is, two cells a metre: who hides whom
tall = Image.new( 'F', ( W * 2, H * 2 ), -99. )
for b in sorted( NB, key=lambda b: b[ 'top' ] ):
	for k, v, hs in sorted( [ q for q in b[ 'Q' ] if q[ 0 ] == 'R' ], key=lambda q: q[ 1 ][ :, 2 ].mean() ): poly( tall, v[ :, 0 ], v[ :, 1 ], float( v[ :, 2 ].mean() ), 2 )
tall = np.asarray( tall ).copy(); own = Image.new( 'I', ( W * 2, H * 2 ), -1 )
for i, b in enumerate( NB ):
	for q in b[ 'Q' ]:
		if q[ 0 ] == 'G': poly( own, q[ 1 ][ :, 0 ], q[ 1 ][ :, 1 ], i, 2 )
own = np.asarray( own ); at2 = lambda a, x, z: a[ np.clip( ( ( np.asarray( z ) - Z0 ) * 2 ).astype( int ), 0, H * 2 - 1 ), np.clip( ( ( np.asarray( x ) - X0 ) * 2 ).astype( int ), 0, W * 2 - 1 ) ]
at1 = lambda a, x, z: a[ np.clip( ( np.asarray( z ) - Z0 ).astype( int ), 0, H - 1 ), np.clip( ( np.asarray( x ) - X0 ).astype( int ), 0, W - 1 ) ]
# ---- what each house is
lots = { str( int( float( r[ 'bbl' ] ) ) ): r for r in J( 'pluto' ) if r.get( 'bbl' ) }; foot = { int( r[ 'bin' ] ): r for r in J( 'foot' ) if r.get( 'bin' ) }
BRICK, TOWER, OFFICE, GLASS, FLATS, LOW, CIVIC, WORKS = range( 8 )
def style( b ):
	f = foot.get( b[ 'bin' ], {} ); l = lots.get( str( f.get( 'mappluto_bbl', '' ) ).split( '.' )[ 0 ], {} ); c = l.get( 'bldgclass', '' ) or 'C7'; yr = int( float( f.get( 'construction_year' ) or l.get( 'yearbuilt' ) or 1910 ) ) or 1910; h = b[ 'top' ] - b[ 'y0' ]
	if yr < 1700: yr = 1910
	if c[ 0 ] in 'EFGUT' : s = WORKS if h < 45 else OFFICE
	elif c[ 0 ] in 'YZMWIJP' and yr < 1945 and h < 60: s = CIVIC
	elif yr >= 1982: s = GLASS if h > 42 else ( FLATS if c[ 0 ] in 'CDRS' else OFFICE )
	elif yr >= 1946: s = FLATS if c[ 0 ] in 'CDRSABN' else OFFICE
	elif h > 52: s = TOWER
	elif h > 17: s = BRICK
	else: s = LOW
	return s, yr, c, h
#  layers of the wall scans, see city_tex.py
L = { n: i for i, n in enumerate( 'red clean brown tan buff dark lime granite panel stained tile plaster broken shutter roof rubble debris bare'.split() ) }
def dress( i, b ):
	s, yr, c, h = style( b ); r = np.random.default_rng( 1000 + b[ 'bin' ] % 100000 + i ); u = r.random; pick = lambda *a: a[ int( u() * len( a ) ) ]; t = lambda *k: tuple( np.clip( np.array( k ) * ( .92 + .16 * u() ), 0, 2 ) )
	if s == BRICK: fl, gr, bay, ww, wh, dp, mx, my = 3.7 + .5 * u(), 4.6 + .8 * u(), 2.3 + .7 * u(), .50 + .14 * u(), .60 + .08 * u(), .26, 1, 2; m, k = pick( ( 'red', 'lime' ), ( 'brown', 'lime' ), ( 'tan', 'lime' ), ( 'plaster', 'plaster' ), ( 'lime', 'lime' ), ( 'clean', 'granite' ), ( 'dark', 'lime' ), ( 'buff', 'lime' ) ); pr = .10
	elif s == TOWER: fl, gr, bay, ww, wh, dp, mx, my = 3.6 + .3 * u(), 6.5 + 2. * u(), 2.2 + .7 * u(), .50 + .10 * u(), .56 + .08 * u(), .30, 1, 2; m, k = pick( ( 'lime', 'granite' ), ( 'lime', 'lime' ), ( 'tan', 'lime' ), ( 'buff', 'lime' ), ( 'brown', 'lime' ), ( 'lime', 'granite' ) ); pr = .34
	elif s == OFFICE: fl, gr, bay, ww, wh, dp, mx, my = 3.7 + .2 * u(), 5.5 + 1.5 * u(), 1.5 + 1.6 * u(), .74 + .14 * u(), .56 + .16 * u(), pick( .08, .32, .45 ), 1, 1; m, k = pick( ( 'panel', 'granite' ), ( 'stained', 'granite' ), ( 'tile', 'granite' ), ( 'lime', 'granite' ), ( 'dark', 'dark' ) ); pr = pick( .0, .22, .3 )
	elif s == GLASS: fl, gr, bay, ww, wh, dp, mx, my = 3.9 + .3 * u(), 7. + 3. * u(), 1.5 + .2 * u(), .955, .72 + .2 * u(), .05, 1, 1; m, k = pick( ( 'tile', 'granite' ), ( 'granite', 'granite' ), ( 'panel', 'granite' ) ); pr = .0
	elif s == FLATS: fl, gr, bay, ww, wh, dp, mx, my = 2.8 + .15 * u(), 3.6 + .8 * u(), 2.7 + .8 * u(), .56 + .14 * u(), .50 + .06 * u(), .14, 2, 1; m, k = pick( ( 'clean', 'granite' ), ( 'brown', 'granite' ), ( 'red', 'granite' ), ( 'tan', 'lime' ), ( 'buff', 'granite' ) ); pr = .0
	elif s == LOW: fl, gr, bay, ww, wh, dp, mx, my = 3.1 + .4 * u(), 3.9 + .5 * u(), 2.0 + .5 * u(), .46 + .08 * u(), .58 + .06 * u(), .20, 1, 2; m, k = pick( ( 'red', 'lime' ), ( 'clean', 'plaster' ), ( 'plaster', 'plaster' ), ( 'brown', 'lime' ), ( 'dark', 'lime' ), ( 'red', 'plaster' ) ); pr = .0
	elif s == CIVIC: fl, gr, bay, ww, wh, dp, mx, my = 5.0 + .8 * u(), 5.6 + 1. * u(), 3.4 + .8 * u(), .42 + .06 * u(), .62 + .06 * u(), .5, 1, 3; m, k = pick( ( 'lime', 'lime' ), ( 'lime', 'granite' ), ( 'tan', 'lime' ) ); pr = .5
	else: fl, gr, bay, ww, wh, dp, mx, my = 3.6 + .6 * u(), 4.6 + 1. * u(), 3.6 + 1. * u(), .78, .5 + .1 * u(), .25, 3, 2; m, k = pick( ( 'stained', 'stained' ), ( 'brown', 'stained' ), ( 'panel', 'stained' ) ); pr = .15
	n = max( 1, round( ( h - gr - .9 ) / fl ) ) if h > gr + fl * .8 else 0
	if n: fl = ( h - gr - .9 ) / n
	tint = t( 1., 1., 1. ) if m in ( 'plaster', ) and u() < .4 else t( *pick( ( .98, .95, .9 ), ( .92, .9, .86 ), ( 1., 1., 1. ), ( .85, .83, .8 ) ) )
	if m == 'plaster': tint = t( *pick( ( .95, .93, .86 ), ( .70, .78, .76 ), ( .86, .74, .62 ), ( .62, .66, .70 ), ( .92, .90, .84 ) ) )
	return dict( s=s, yr=yr, cls=c, h=h, fl=fl, gr=gr if n else h, n=n, bay=bay, ww=ww, wh=wh, dp=dp, mx=mx, my=my, m=L[ m ], k=L[ k ], pr=pr, tint=tint, seed=u(), fr=pick( .05, .08, .35, .5 ) if s != GLASS else pick( .06, .12, .3 ), gl=.35 + .5 * u(), ruin=u() )
for i, b in enumerate( NB ): b.update( dress( i, b ) ); b[ 'i' ] = i
say( 'styles', np.bincount( [ b[ 's' ] for b in NB ], minlength=8 ) )
pickle.dump( dict( NB=NB ), open( f'{ D }/nb.pkl', 'wb' ) ); np.savez( f'{ D }/maps.npz', y=y.astype( np.float32 ), kerb=kerb, pav=pav, roadm=roadm, land=land, tall=tall.astype( np.float32 ), own=own, dl=dl.astype( np.float32 ), foot1=foot1, n40=n40, n9=n9, n3=n3 ); pickle.dump( high, open( f'{ D }/high.pkl', 'wb' ) ); say( 'saved' )
