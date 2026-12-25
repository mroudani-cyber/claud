# clay.py : volumes to sculpt with
from see import *
from see import _s, _q
class Clay:
	def __init__( s ): s.q = []; s.op = 0; s.k = .01; s.mir = 0
	def _( s, kind, v, k, op, mir ): r = np.zeros( 24 ); r[ 0 ] = kind; r[ 1 ] = s.op if op is None else op; r[ 2 ] = s.k if k is None else k; r[ 3 ] = s.mir if mir is None else mir; r[ 4:4 + len( v ) ] = v; s.q.append( r ); return s
	def rot( s, r ): a = np.eye( 3 ) if r is None else np.linalg.multi_dot( [ np.eye( 3 ) ] + [ R( ax, d )[ :3, :3 ] for ax, d in r ] ) if len( r ) else np.eye( 3 ); return a.T.ravel()
	def ball( s, c, r, rot=None, k=None, op=None, mir=None ): r = ( r, ) * 3 if np.isscalar( r ) else r; return s._( 0, [ *c, *r, *s.rot( rot ) ], k, op, mir )
	def cone( s, a, b, r0, r1, k=None, op=None, mir=None ): return s._( 1, [ *a, *b, r0, r1 ], k, op, mir )
	def box( s, c, h, r=.002, rot=None, k=None, op=None, mir=None ): return s._( 2, [ *c, *h, *s.rot( rot ), r ], k, op, mir )
	def bend( s, a, b, c, r0, r1, r2, k=None, op=None, mir=None ): return s._( 3, [ *a, *b, *c, r0, r1, r2 ], k, op, mir )
	def half( s, p, n, k=None, op=2, mir=None ): return s._( 4, [ *p, *n ], k, op, mir )
	def push( s, c, r, h, rot=None, mir=None ): r = ( r, ) * 3 if np.isscalar( r ) else r; return s._( 9, [ *c, *r, *s.rot( rot ), h ], 0, 0, mir )
	def skin( s, T, zc, y0, dy, k=None, op=None ): _s.relief( _q( np.ascontiguousarray( T, f4 ) ), T.size ); return s._( 10, [ zc, y0, dy, T.shape[ 0 ], T.shape[ 1 ] ], k, op, 0 )
	def grid( s, G, lo, h, slot=0, k=None, op=None ): _s.lattice( slot, _q( np.ascontiguousarray( G, f4 ) ), ctypes.c_int64( G.size ) ); return s._( 11, [ *lo, h, G.shape[ 2 ], G.shape[ 1 ], G.shape[ 0 ], slot ], k, op, 0 )  # G[ z, y, x ]
	def arr( s ): return np.ascontiguousarray( np.array( s.q ), f4 )
	def sdf( s, P ): a = s.arr(); P = np.ascontiguousarray( P, f4 ); o = np.zeros( len( P ), f4 ); _s.sdf( len( a ), _q( a ), ctypes.c_int64( len( P ) ), _q( P ), _q( o ) ); return o
	def mesh( s, lo, hi, h ): a = s.arr(); lo = np.asarray( lo, f4 ); n = np.ceil( ( np.asarray( hi ) - lo ) / h ).astype( np.int32 ); c = np.zeros( 2, np.int64 ); _s.sculpt( len( a ), _q( a ), _q( lo ), ctypes.c_float( h ), _q( n ), _q( c ) ); P, N, F = np.zeros( ( c[ 0 ], 3 ), f4 ), np.zeros( ( c[ 0 ], 3 ), f4 ), np.zeros( ( c[ 1 ], 3 ), np.int32 ); _s.sculpt_get( _q( P ), _q( N ), _q( F ) ); return P.astype( float ), N.astype( float ), F
