# see.py : quick honest pictures while building (own small path tracer in forge.cpp)
from kit import *
import ctypes, cv2
_s = ctypes.CDLL( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), 'forge.so' ) ); _q = lambda a: a.ctypes.data_as( ctypes.c_void_p )
def tri( P, F, col=( .62, .60, .58 ), rough=1., N=None ):  # one thing to look at
	P = np.asarray( P, float ); F = np.asarray( F ); N = smooth( P, F ) if N is None else N; c = np.asarray( col, float ); c = np.broadcast_to( c, ( len( P ), 3 ) ); return P[ F ].reshape( -1, 3 ), N[ F ].reshape( -1, 3 ), np.concatenate( [ c, np.broadcast_to( np.asarray( rough, float ).reshape( -1, 1 ), ( len( P ), 1 ) ) ], 1 )[ F ].reshape( -1, 4 )
def look( things, eye, at, fov=30, w=640, h=800, spp=24, sun=( -.5, .8, .7 ), se=3.6, sr=.12, sky=( .50, .56, .66, .34, .32, .30 ), bg=( .16, .17, .19 ), floor=True, out=None ):
	things = list( things )
	if floor: q = np.array( [ ( -9, 0, -9 ), ( 9, 0, -9 ), ( 9, 0, 9 ), ( -9, 0, 9 ) ], float ); things.append( tri( q, np.array( [ ( 0, 2, 1 ), ( 0, 3, 2 ) ] ), ( .30, .30, .30 ) ) )
	P, N, C = ( np.ascontiguousarray( np.concatenate( [ t[ i ] for t in things ] ), f4 ) for i in range( 3 ) ); cam = np.array( [ *eye, *at, fov ], f4 ); su = np.array( [ *sun, se, sr ], f4 ); sk = np.array( [ *sky, *bg ], f4 ); o = np.zeros( ( h, w, 3 ), f4 )
	_s.look( ctypes.c_int64( len( P ) // 3 ), _q( P ), _q( N ), _q( C ), w, h, _q( cam ), _q( su ), _q( sk ), spp, _q( o ) ); o = o * .9; o = np.clip( ( o * ( 2.51 * o + .03 ) ) / ( o * ( 2.43 * o + .59 ) + .14 ), 0, 1 ) ** ( 1 / 2.2 ); im = ( o[ :, :, ::-1 ] * 255 ).astype( np.uint8 )
	if out: cv2.imwrite( out, im )
	return im
def turn( things, at=( 0, .9, 0 ), dist=4.6, angles=( 0, 40, 90, 180 ), out=None, up=.1, **k ): im = [ look( things, ( at[ 0 ] + dist * np.sin( np.radians( a ) ), at[ 1 ] + up, at[ 2 ] + dist * np.cos( np.radians( a ) ) ), at, sun=( np.sin( np.radians( a - 38 ) ), .9, np.cos( np.radians( a - 38 ) ) ), **k ) for a in angles ]; im = np.hstack( im ); cv2.imwrite( out, im ) if out else None; return im
