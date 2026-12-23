# The city, third part: maps for ground, growth, direction of the streets, open sky; paint on the roads; trees that took the place over.
#   python3 city_maps.py <data folder>
import sys, os, json, pickle, math, zlib, time, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) ); from city_frame import ll
D = sys.argv[ 1 ]; OUT = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/city'; T0 = time.time()
def say( *a ): print( f'{ time.time() - T0:5.1f}', *a, flush=True )
X0, Z0, W, H, GZ = -1060, -2200, 2048, 2304, -1050.; M = np.load( f'{ D }/maps.npz' ); M2 = np.load( f'{ D }/maps2.npz' ); y, kerb, rubble = M2[ 'y' ], M2[ 'kerb' ], M2[ 'rubble' ]; land, tall, own, pav, dl = M[ 'land' ], M[ 'tall' ], M[ 'own' ], M[ 'pav' ], M[ 'dl' ]; n40, n9, n3 = M[ 'n40' ], M[ 'n9' ], M[ 'n3' ]
ys = np.where( land, y, -9. ); q = nd.distance_transform_edt( ~land ); ys = np.where( land, ys, np.maximum( -9., -5. - q * .25 ) ); foot = nd.zoom( ( own >= 0 ).astype( np.uint8 ), .5, order=0 ) > 0
# height in 16 bits, the kerb line, rubble: one picture the game reads as it is
kerb = nd.gaussian_filter( np.clip( kerb, -4., 4. ).astype( np.float32 ), 2. )  # a kerb is a straight stone: the steps of the grid go, corners get their round
h16 = np.clip( ( ys + 12. ) / 32. * 65535, 0, 65535 ).astype( np.uint16 ); im = np.stack( ( h16 >> 8, h16 & 255, np.clip( kerb / 8. + .5, 0, 1 ) * 255, np.clip( rubble, 0, 1 ) * 255 ), 2 ).astype( np.uint8 ); Image.fromarray( im, 'RGBA' ).save( OUT + '/town_h.png', optimize=False ); say( 'height' )
# ---- open sky from four heights: how deep the canyon is
T4 = tall[ :H * 2, :W * 2 ].reshape( H // 4, 8, W // 4, 8 ).max( ( 1, 3 ) ); g4 = ys.reshape( H // 4, 4, W // 4, 4 ).mean( ( 1, 3 ) ); T4 = np.maximum( T4, g4 ).astype( np.float32 ); vis = np.zeros( ( H // 4, W // 4, 4 ), np.float32 ); lev = ( 1.5, 14., 45., 120. ); ND = 16
for a in range( ND ):
	th = ( a + .5 ) * 2 * math.pi / ND; best = [ np.zeros_like( T4 ) for _ in lev ]
	for d in ( 1.3, 2.4, 3.8, 5.6, 8, 11, 15, 20, 27, 36, 50, 70 ):
		s = nd.shift( T4, ( -math.sin( th ) * d, -math.cos( th ) * d ), order=1, mode='nearest', prefilter=False )
		for i, l in enumerate( lev ): best[ i ] = np.maximum( best[ i ], ( s - g4 - l ) / ( d * 4. ) )
	for i in range( 4 ): vis[ ..., i ] += 1. / ( 1. + np.maximum( best[ i ], 0 ) ** 2 ) / ND   # cos² weighted share of the slice
vis = nd.gaussian_filter( vis, ( .6, .6, 0 ) ); Image.fromarray( ( np.clip( vis, 0, 1 ) * 255 ).astype( np.uint8 ), 'RGBA' ).save( OUT + '/town_sky.map', 'PNG' ); say( 'sky', vis.mean( ( 0, 1 ) ) )
t2 = np.maximum( tall[ :H * 2, :W * 2 ].reshape( H // 2, 4, W // 2, 4 ).max( ( 1, 3 ) ), ys.reshape( H // 2, 2, W // 2, 2 ).mean( ( 1, 3 ) ) ); t16 = np.clip( ( t2 + 12. ) / 560. * 65535, 0, 65535 ).astype( np.uint16 ); Image.fromarray( np.stack( ( t16 >> 8, t16 & 255, t16 * 0 ), 2 ).astype( np.uint8 ) ).save( OUT + '/town_top.map', 'PNG' )
# ---- which way the streets run
L = [ r for r in json.load( open( f'{ D }/line.json' ) ) ]; seg = []
for r in L:
	for l in r[ 'the_geom' ][ 'coordinates' ]:
		x, z = ll( *np.array( l ).T ); w = float( r.get( 'streetwidth' ) or 30 ) * .3048 or 9.; seg += [ ( x[ i ], z[ i ], x[ i + 1 ], z[ i + 1 ], w, int( r.get( 'rw_type' ) or 1 ), r[ 'physicalid' ], r.get( 'full_street_name', '' ), int( float( r.get( 'number_travel_lanes' ) or 1 ) ), r.get( 'trafdir', 'FT' ) ) for i in range( len( x ) - 1 ) ]
P, A = [], []
for s in seg:
	if s[ 5 ] not in ( 1, 2, 3, 10 ): continue
	l = math.hypot( s[ 2 ] - s[ 0 ], s[ 3 ] - s[ 1 ] ); n = max( 2, int( l / 3 ) ); th = math.atan2( s[ 3 ] - s[ 1 ], s[ 2 ] - s[ 0 ] )
	for t in np.linspace( 0, 1, n ): P.append( ( s[ 0 ] + ( s[ 2 ] - s[ 0 ] ) * t, s[ 1 ] + ( s[ 3 ] - s[ 1 ] ) * t ) ); A.append( th )
A = np.array( A ); gx, gz = np.meshgrid( X0 + 1 + np.arange( W // 2 ) * 2., Z0 + 1 + np.arange( H // 2 ) * 2. ); _, k = cKDTree( np.array( P ) ).query( np.stack( ( gx, gz ), 2 ).reshape( -1, 2 ) ); th = A[ k ].reshape( gx.shape )
h2 = lambda a: a.reshape( H // 2, 2, W // 2, 2 ).mean( ( 1, 3 ) )
y2, k2, r2, p2, f2, d2, a40, a9, a3 = [ h2( np.asarray( a, np.float32 ) ) for a in ( ys, kerb, rubble, pav, foot, dl, n40, n9, n3 ) ]; sk = nd.zoom( vis[ ..., 0 ], 2, order=1 ); a40 /= a40.std(); a9 /= a9.std(); a3 /= a3.std()
ss = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
road = ss( .3, -.3, k2 ); walk = ( 1 - road ) * ss( .25, .6, p2 ); soft = ( 1 - road ) * ( 1 - ss( .25, .6, p2 ) ) * ( 1 - f2 )  # yards, parks, lots
kerbside = np.exp( -( ( k2 + .5 ) / .9 ) ** 2 ); sun = ss( .10, .55, sk ); wild = .5 + .22 * a40 + .16 * a9
soil = np.clip( soft * ss( -.1, .5, wild + .25 ) + ( road * .85 + walk * .75 ) * ss( .46, .86, wild + kerbside * .30 + r2 * .15 - .06 * road ) , 0, 1 )
dens = np.clip( soil * 1.0 + ( road + walk ) * ( .16 + .50 * kerbside * ss( .2, .6, wild ) + .30 * ss( .42, .72, wild ) ), 0, 1 ) * ( .35 + .65 * sun ) * ( 1 - f2 ); dens *= 1 - .55 * ss( .3, .9, r2 )
H_ = ( .16 + .50 * soil * ( .4 + .6 * sun ) * ss( .2, .9, wild ) + .12 * np.clip( a3, -1, 1 ) * soil ); dry = np.clip( .24 + .22 * a9 * .6 + .16 * road, 0, 1 ); kind = np.zeros_like( dens )
wet = ss( -.75, -.35, y2 ) * ss( .30, .05, y2 ); reed = wet * ss( .35, .75, wild + .1 * a3 ) * ( 1 - f2 ); dens = np.where( y2 < .02, 0, dens ); dens = np.maximum( dens, reed * .9 ); H_ = np.where( reed > .1, 1.05 + .2 * a3 * .5, H_ ); kind = np.where( reed > .1, .5, 0 ); dens = np.where( ( d2 < 1 ) | ( y2 < -.8 ), 0, dens )
Image.fromarray( ( np.clip( np.stack( ( H_ / 1.3, dens, dry, kind ), 2 ), 0, 1 ) * 255 ).astype( np.uint8 ), 'RGBA' ).save( OUT + '/town_veg.map', 'PNG' )
Image.fromarray( ( np.clip( np.stack( ( nd.gaussian_filter( p2, .5 ), nd.gaussian_filter( soil, .6 ), np.cos( 2 * th ) * .5 + .5, np.sin( 2 * th ) * .5 + .5 ), 2 ), 0, 1 ) * 255 ).astype( np.uint8 ), 'RGBA' ).save( OUT + '/town_kind.map', 'PNG' ); say( 'growth', dens.mean(), soil.mean() )
np.savez( f'{ D }/grow.npz', dens=dens, soil=soil, soft=soft, wild=wild, sun=sun, y2=y2, k2=k2, r2=r2, f2=f2, d2=d2, th=th ); pickle.dump( seg, open( f'{ D }/seg.pkl', 'wb' ) )
at = lambda a, x, z, s=1.: a[ np.clip( ( ( np.asarray( z ) - Z0 ) * s ).astype( int ), 0, a.shape[ 0 ] - 1 ), np.clip( ( ( np.asarray( x ) - X0 ) * s ).astype( int ), 0, a.shape[ 1 ] - 1 ) ]
# ---- what grew: street trees from the census, twenty years older, and everything that sowed itself
rng = np.random.default_rng( 3 ); sets = {}
def put( name, x, z, scale, var, tilt=.05, sink=.05 ):
	x, z = np.asarray( x, float ), np.asarray( z, float ); n = len( x ); a = rng.uniform( 0, 2 * math.pi, n ); s = np.asarray( scale ) * np.ones( n ); tx, tz = rng.normal( 0, tilt, n ), rng.normal( 0, tilt, n ); c, d = np.cos( a ), np.sin( a ); yy = at( ys, x, z ) + .15 * ( at( kerb, x, z ) > 0 ) - sink
	m = np.zeros( ( n, 16 ), np.float32 ); m[ :, 0 ], m[ :, 1 ], m[ :, 2 ], m[ :, 3 ] = c * s, tx * s, d * s, x; m[ :, 4 ], m[ :, 5 ], m[ :, 6 ], m[ :, 7 ] = ( -tx * c + tz * d ) * s, s, ( -tx * d - tz * c ) * s, yy; m[ :, 8 ], m[ :, 9 ], m[ :, 10 ], m[ :, 11 ] = -d * s, tz * s, c * s, z + GZ; m[ :, 12 ] = rng.random( n ); sets.setdefault( name, [] ).append( ( m, np.broadcast_to( var, n ) if np.ndim( var ) else rng.integers( 0, var, n ) ) )
free = lambda x, z, r=1.2: ( at( own, x, z, 2. ) < 0 ) & ( at( own, np.asarray( x ) + r, z, 2. ) < 0 ) & ( at( own, np.asarray( x ) - r, z, 2. ) < 0 ) & ( at( own, x, np.asarray( z ) + r, 2. ) < 0 ) & ( at( own, x, np.asarray( z ) - r, 2. ) < 0 ) & at( land, x, z ) & ( at( ys, x, z ) > -.25 )
t = json.load( open( f'{ D }/trees.json' ) ); lon, lat, dbh = [ np.array( [ float( r.get( k ) or 5 ) for r in t ] ) for k in ( 'longitude', 'latitude', 'tree_dbh' ) ]; x, z = ll( lon, lat ); ok = ( x > X0 + 20 ) & ( x < X0 + W - 20 ) & ( z > Z0 + 40 ) & ( z < -40 ); x, z, dbh = x[ ok ], z[ ok ], dbh[ ok ]; ok = free( x, z, .6 ); x, z, dbh = x[ ok ], z[ ok ], dbh[ ok ]; big = dbh > 7; say( 'street trees', len( x ), big.sum() )
put( 'broad', x[ big ], z[ big ], np.clip( .62 + dbh[ big ] * .016 + rng.normal( 0, .08, big.sum() ), .55, 1.15 ), 2, .07 ); put( 'small', x[ ~big ], z[ ~big ], rng.uniform( .8, 1.5, ( ~big ).sum() ), 2, .08 ); taken = [ np.stack( ( x, z ), 1 ) ]
def sow( name, n, want, gap, sc, var, r=1.2, tilt=.05, keep=True, sink=.05 ):  # thrown anywhere, kept where it can live
	k = n * 14; x, z = rng.uniform( X0 + 10, X0 + W - 10, k ), rng.uniform( Z0 + 20, -20, k ); p = want( x, z ); ok = ( rng.random( k ) < p ) & free( x, z, r ); x, z = x[ ok ], z[ ok ]
	if gap > 0:
		pts = np.stack( ( x, z ), 1 ); old = cKDTree( np.concatenate( taken ) ); ok = old.query( pts )[ 0 ] > gap; pts = pts[ ok ]; keep_ = np.ones( len( pts ), bool )
		for i, j in sorted( cKDTree( pts ).query_pairs( gap ) ):
			if keep_[ i ]: keep_[ j ] = False
		x, z = pts[ keep_ ].T
	x, z = x[ :n ], z[ :n ]; put( name, x, z, rng.uniform( *sc, len( x ) ), var, tilt, sink )
	if keep: taken.append( np.stack( ( x, z ), 1 ) )
	say( name, len( x ) )
so, su, wi, ru, kk = [ lambda x, z, a=a: at( a, x, z, .5 ) for a in ( soil, sun, wild, r2, k2 ) ]; sof = lambda x, z: at( soft, x, z, .5 ); rd = lambda x, z: at( kerb, x, z ) < -.4
sow( 'broad', 900, lambda x, z: sof( x, z ) * ( .15 + .85 * ss( .35, .8, wi( x, z ) ) ), 6.5, ( .6, 1.15 ), 2, 2.5 )
sow( 'small', 2600, lambda x, z: np.maximum( sof( x, z ) * .8, np.maximum( so( x, z ) * .55, rd( x, z ) * .07 ) ) * ( .3 + .7 * su( x, z ) ), 3.2, ( .55, 1.6 ), 2, 1.4, .09 )
sow( 'shrub', 12000, lambda x, z: np.clip( so( x, z ) * .8 + ru( x, z ) * .25 + .05, 0, 1 ) * ( .3 + .7 * su( x, z ) ), 1.5, ( .5, 1.3 ), 4, .8 )
sow( 'fern', 15000, lambda x, z: np.clip( so( x, z ) * .8 + ru( x, z ) * .4 + .03, 0, 1 ), 0, ( .6, 1.3 ), 3, .4, .1, False ); sow( 'nettle', 16000, lambda x, z: np.clip( so( x, z ) + .10, 0, 1 ) * su( x, z ), 0, ( .7, 1.5 ), 2, .4, .1, False )
sow( 'weed', 42000, lambda x, z: np.clip( so( x, z ) + np.exp( -( ( kk( x, z ) + .3 ) / .7 ) ** 2 ) * .6 + .08, 0, 1 ), 0, ( .7, 1.6 ), 2, .3, .1, False ); sow( 'dandelion', 14000, lambda x, z: np.clip( so( x, z ) + .15, 0, 1 ) * su( x, z ), 0, ( .7, 1.3 ), 2, .3, .1, False ); sow( 'tuft', 30000, lambda x, z: np.clip( so( x, z ) + np.exp( -( ( kk( x, z ) + .3 ) / .6 ) ** 2 ) * .7 + .08, 0, 1 ), 0, ( .7, 1.5 ), 2, .3, .1, False )
sow( 'stone', 9000, lambda x, z: np.clip( ru( x, z ) + .02, 0, 1 ), 0, ( .7, 2.4 ), 4, .3, .4, False ); sow( 'branch', 5000, lambda x, z: np.clip( so( x, z ) * .5 + .1, 0, 1 ), 0, ( .7, 1.5 ), 3, .3, .05, False )
# into cells of 40 m: one grid over city and island
var_n = json.load( open( os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/place/place.json' ) )[ 'sets' ]; NC, NR, CX, CZ = 52, 98, -1075., -3275.; out = {}; os.makedirs( OUT + '/place', exist_ok=True )
for n, L_ in sets.items():
	m = np.concatenate( [ a for a, _ in L_ ] ); v = np.concatenate( [ b for _, b in L_ ] ); nv = 1 + max( p[ 1 ] for p in var_n[ n ][ 'parts' ] ); v = v % nv; c = ( ( m[ :, 11 ] - CZ ) // 40 ).astype( int ) * NC + ( ( m[ :, 3 ] - CX ) // 40 ).astype( int ); o = np.lexsort( ( v, c ) ); m, v, c = m[ o ], v[ o ], c[ o ]; key = c * 16 + v; b = np.flatnonzero( np.concatenate( ( [ True ], np.diff( key ) != 0 ) ) ); e = np.append( b[ 1: ], len( key ) )
	out[ n ] = dict( n=len( m ), parts=[ [ int( c[ i ] ), int( v[ i ] ), int( i ), int( j - i ) ] for i, j in zip( b, e ) ] ); m.tofile( f'{ OUT }/place/{ n }.f32' )
json.dump( dict( cell=40., nc=NC, nr=NR, x0=CX, z0=CZ, sets=out ), open( OUT + '/place/place.json', 'w' ) ); say( { k: v[ 'n' ] for k, v in out.items() } )
