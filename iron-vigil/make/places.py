# places.py <place> [rays] [texels per metre] : builds a place, lights it, writes it
import sys, time
from hearth import *
from ground import *
from varen import varen
DAWN = ( ( 1.90, 1.82, 1.66 ), ( 1.62, 1.50, 1.30 ) )   # a wet overcast morning in November at 58 degrees north, twenty minutes to eight: about 550 lux on the street; the lamps still burn
def lampst( x, y, z, lm=5200, K=3300, d=( 0, -1, .25 ), cone=78, size=.09 ): return dict( pos=[ x, y, z ], lumen=lm, color=black( K ).tolist(), size=size, kind='baked', dir=norm( np.array( d, float ) ).tolist(), cone=cone, room='out', shape='ball', out=True )
def vik1( rays, den ):
	from homes import vik; k = Kit( 3 ); t = time.time(); Q, P = vik( k ); print( f'built in { time.time() - t:.1f} s' ); y = 3.1  # second floor: street lamps stand lower and further out
	out = [ lampst( x, 5.4 - y, -7.6, 5200, 3300, ( 0, -1, .35 ), 84 ) for x in ( -4.5, 9.0, 22.5 ) ] + [ lampst( 3.0, 1.2, 24., 2500, 4000, ( 0, -.5, -1 ), 85 ) ]
	k.out.append( dict( R=None, room='out', mat='asphalt', P=np.array( [ ( -40, -y, -30 ), ( 60, -y, -30 ), ( 60, -y, 0 ), ( -40, -y, 0 ), ( -40, -y, 10.4 ), ( 60, -y, 10.4 ), ( 60, -y, 40 ), ( -40, -y, 40 ) ], f4 ), N=np.tile( np.array( ( 0, 1, 0 ), f4 ), ( 8, 1 ) ), T=np.tile( np.array( ( 1, 0, 0, 1 ), f4 ), ( 8, 1 ) ), U=np.zeros( ( 8, 2 ), f4 ), C=np.ones( ( 8, 4 ), f4 ), F=np.array( [ ( 0, 2, 1 ), ( 0, 3, 2 ), ( 4, 6, 5 ), ( 4, 7, 6 ) ], np.int32 ), L=None, dyn=None, lamp=None ) )
	pr = [ ( r.name, ( r.x0, 0, r.z0 ), ( r.x1, r.h, r.z1 ) ) for r in Q.values() ]; return k, dict( outside=out, probes=pr )
def salt14( rays, den ):  # Mission 1: the whole house
	from house import salt; k = Kit( 3 ); t = time.time(); pr = salt( k ); print( f'built in { time.time() - t:.1f} s' ); y = 3.1
	out = [ lampst( x, 3.45, -7.7, 5200, 3000, ( 0, -1, .25 ), 84 ) for x in ( -23.4, -3.9, 15.6, 35.1 ) ] + [ lampst( 3.0, .9, 26., 1600, 3300, ( 0, -.4, -1 ), 85 ) ]; return k, dict( outside=out, probes=pr, sky=DAWN )
def row( rays, den ):  # a stretch of street to look at
	k = Kit( 5 ); k.room = 'out'; x = 0.; r = np.random.default_rng( 4 )
	A = [ ( 9.4, dict( style='brick', floors=4, n=3, num=12, shops=[ 'bakery' ], seed=3, ped=1 ) ), ( 12.6, dict( style='stucco', floors=5, num=14, shops=[ 'books', 'cafe' ], seed=5, bay=3 ) ), ( 8.2, dict( style='modern', floors=5, num=16, shops=[ 'phones' ], seed=7 ) ), ( 11.4, dict( style='stucco', floors=5, num=18, colour='b9785a', shops=[], seed=9, balc=1, ped=0, roof='gable' ) ), ( 12.0, dict( style='plain', floors=5, num=20, shops=[ 'pharmacy', 'barber' ], seed=11 ) ) ]; L = sum( w for w, _ in A )
	for w, s in A: house( k, x, -7.7, 0, w, s ); x += w
	for w, s in [ ( 12., dict( style='stucco', floors=5, num=11, shops=[ 'pub' ], seed=21, colour='c9c2ac', balc=1 ) ), ( 9., dict( style='brick', floors=5, num=13, shops=[ 'flowers' ], seed=22, colour='d8b8a8' ) ), ( 11., dict( style='plain', floors=4, num=15, shops=[ 'grocer' ], seed=23, colour='b8a890' ) ), ( 9.6, dict( style='brick', floors=4, num=17, shops=[ 'wine' ], seed=24, balc=1 ) ), ( 12., dict( style='stucco', floors=4, num=19, shops=[ 'optic', 'toys' ], seed=25, colour='8a9a90' ) ) ]: house( k, x, 7.7, 180, w, s ); x -= w
	road( k, 0, L, seed=3 ); [ hung_lamp( k, q, 0, span=( -7.7, 7.7 ) ) for q in np.arange( 8, L, 19. ) ]; [ wire( k, ( 0, 5.6, z ), ( L, 5.6, z ), .1, .006, 24 ) for z in ( -1.45, 1.45 ) ]; [ tree( k, q, 5.5, 8.5, int( q ) ) for q in ( 16., 27., 38. ) ]; bike_rack( k, 20.5, -5.6, 5, 0, 3 ); bench( k, 31.5, 5.2, 180 ); bin_( k, 33.1, 5.2 ); [ bollard( k, q, -4.95 ) for q in ( 2., 4.2, 6.4 ) ]; cabinet( k, 44., -7.2, 0 ); [ cafe_table( k, 17.6 + i * 1.5, -6.7, r ) for i in range( 3 ) ]; litter( k, [ ( q, 4.4 ) for q in np.arange( 12, 44, 2. ) ] + [ ( q, -4.4 ) for q in np.arange( 8, 44, 6. ) ], r, 260, -.10 )
	return k, dict( probes=[ ( 'out', ( 0, -.1, -7.7 ), ( L, 5.4, 7.7 ) ) ], gap=.8, sky=( ( .010, .011, .014 ), ( .024, .020, .016 ) ) )
def lot( rays, den ):  # cars to look at
	from wheels import car, tram; k = Kit( 5 ); k.room = 'out'
	for i, ( n, c, x, z, a ) in enumerate( ( ( 'hatch', '7a1410', -4.5, 2., 160 ), ( 'sedan', '20282e', .5, 2.4, 172 ), ( 'suv', 'a8acac', 5.6, 2., 20 ), ( 'van', 'd8d8d4', 11., 1.4, 168 ) ) ):
		with k.at( T( x, 0, z ), R( 'y', a ) ): car( k, n, c, i + 3, 3 )
	with k.at( T( 3, 0, -4 ) ): tram( k )
	square( k, -16, -12, 24, 12 ); [ post_lamp( k, x, z, 5000, arms=2 ) for x, z in ( ( -7., -.5 ), ( 3., 5.5 ), ( 14., -.5 ) ) ]
	return k, dict( probes=[ ( 'out', ( -16, -.1, -12 ), ( 24, 5.4, 12 ) ) ], gap=.8, sky=( ( .010, .011, .014 ), ( .024, .020, .016 ) ) )
if __name__ == '__main__':
	av = [ a for a in sys.argv[ 1: ] if a[ 0 ] != '-' ]; n = av[ 0 ]; rays = int( av[ 1 ] ) if len( av ) > 1 else 64; den = float( av[ 2 ] ) if len( av ) > 2 else 40.; k, o = globals()[ n ]( rays, den ); B = bake( k, n, rays, den, **o ); write( k, B, n ); np.savez( os.environ[ 'W' ] + f'/{ n }_lm.npz', im=B[ 'im' ], dr=B[ 'dr' ], ok=B[ 'ok' ] )
