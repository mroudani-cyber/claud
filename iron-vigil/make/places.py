# places.py <place> [rays] [texels per metre] : builds a place, lights it, writes it
import sys, time
from hearth import *
def lampst( x, y, z, lm=5200, K=3300, d=( 0, -1, .25 ), cone=78, size=.09 ): return dict( pos=[ x, y, z ], lumen=lm, color=black( K ).tolist(), size=size, kind='baked', dir=norm( np.array( d, float ) ).tolist(), cone=cone, room='out', shape='ball', out=True )
def vik1( rays, den ):
	from homes import vik; k = Kit( 3 ); t = time.time(); Q, P = vik( k ); print( f'built in { time.time() - t:.1f} s' ); y = 3.1  # second floor: street lamps stand lower and further out
	out = [ lampst( x, 5.4 - y, -7.6, 5200, 3300, ( 0, -1, .35 ), 84 ) for x in ( -4.5, 9.0, 22.5 ) ] + [ lampst( 3.0, 1.2, 24., 2500, 4000, ( 0, -.5, -1 ), 85 ) ]
	k.out.append( dict( R=None, room='out', mat='asphalt', P=np.array( [ ( -40, -y, -30 ), ( 60, -y, -30 ), ( 60, -y, 0 ), ( -40, -y, 0 ), ( -40, -y, 10.4 ), ( 60, -y, 10.4 ), ( 60, -y, 40 ), ( -40, -y, 40 ) ], f4 ), N=np.tile( np.array( ( 0, 1, 0 ), f4 ), ( 8, 1 ) ), T=np.tile( np.array( ( 1, 0, 0, 1 ), f4 ), ( 8, 1 ) ), U=np.zeros( ( 8, 2 ), f4 ), C=np.ones( ( 8, 4 ), f4 ), F=np.array( [ ( 0, 2, 1 ), ( 0, 3, 2 ), ( 4, 6, 5 ), ( 4, 7, 6 ) ], np.int32 ), L=None, dyn=None, lamp=None ) )
	pr = [ ( r.name, ( r.x0, 0, r.z0 ), ( r.x1, r.h, r.z1 ) ) for r in Q.values() ]; return k, dict( outside=out, probes=pr )
if __name__ == '__main__':
	av = [ a for a in sys.argv[ 1: ] if a[ 0 ] != '-' ]; n = av[ 0 ]; rays = int( av[ 1 ] ) if len( av ) > 1 else 64; den = float( av[ 2 ] ) if len( av ) > 2 else 40.; k, o = globals()[ n ]( rays, den ); B = bake( k, n, rays, den, **o ); write( k, B, n ); np.savez( os.environ[ 'W' ] + f'/{ n }_lm.npz', im=B[ 'im' ], dr=B[ 'dr' ], ok=B[ 'ok' ] )
