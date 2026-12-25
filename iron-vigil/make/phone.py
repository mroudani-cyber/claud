# phone.py <folder> : the same game packed for a telephone. The house keeps all it has; of the town only what can be seen from the house is kept, by size and distance; numbers are cut to the digits that matter; all is squeezed ( see game/src/raw.gd )
import numpy as np, json, sys, os, zstandard, concurrent.futures as cf
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/'; HOUSE = np.array( ( ( 51.9, 7.7 ), ( 70.3, 18.2 ) ) )
def squeeze( raw, f ):
	os.makedirs( os.path.dirname( f ), exist_ok=True ); z = zstandard.ZstdCompressor( level=19 ).compress( raw ); open( f, 'wb' ).write( len( raw ).to_bytes( 8, 'little' ) + z ); print( os.path.basename( f ), round( len( raw ) / 1e6, 1 ), '->', round( len( z ) / 1e6, 1 ), 'MB', flush=True )
def half( u ): u = np.frombuffer( u, np.uint16 ).astype( np.uint32 ); return np.where( u & 0x7C00 == 0x7C00, u, u + 8 & 0xFFF0 ).astype( np.uint16 ).tobytes()   # six binary digits of light are more than any eye tells apart
def grid( u, k ): return ( np.round( np.frombuffer( u, np.float32 ) * k ) / k ).astype( np.float32 ).tobytes()
def tint( u ): a = np.frombuffer( u, np.float32 ).reshape( -1, 4 ).copy(); a[ :, :3 ] = np.round( a[ :, :3 ] * 256 ) / 256; a[ :, 3 ] = np.round( a[ :, 3 ] * 1024 ) / 1024; return a.tobytes()
FINE = dict( P=lambda u: grid( u, 4096 ), N=lambda u: grid( u, 256 ), T=lambda u: grid( u, 128 ), U=lambda u: grid( u, 4096 ), L=lambda u: grid( u, 65536 ), G=lambda u: grid( u, 65536 ), C=tint, c0=half, c1=half, c2=half )
WIDE = dict( P=12, N=12, T=16, U=8, L=8, G=8, C=16, c0=8, c1=8, c2=8, c3=4 )
def place( name, out, thin ):
	j = json.load( open( f'{ HERE }world/{ name }.json' ) ); b = np.memmap( f'{ HERE }world/{ name }.bin', np.uint8, 'r' ); lj = json.load( open( f'{ HERE }world/{ name }.lod.json' ) ); lb = np.memmap( f'{ HERE }world/{ name }.lod', np.uint8, 'r' ); B = bytearray(); LB = bytearray(); cut = lambda r: b[ r[ 0 ]:r[ 0 ] + r[ 1 ] ].tobytes()
	def put( u ):
		while len( B ) % 16: B.append( 0 )
		o = len( B ); B.extend( u ); return [ o, len( u ) ]
	j[ 'lm' ][ 'c' ] = [ put( half( cut( r ) ) ) for r in j[ 'lm' ][ 'c' ] ]; j[ 'lm' ][ 'd' ] = [ put( ( np.frombuffer( cut( r ), np.uint8 ) & 0xFC | 2 ).tobytes() ) for r in j[ 'lm' ][ 'd' ] ]
	for g in j[ 'probes' ]: g[ 'c' ] = [ put( half( cut( r ) ) ) for r in g[ 'c' ] ]
	S, L, was, now = [], [], 0, 0
	for s, ls in zip( j[ 'surf' ], lj ):
		D = { k: cut( s[ k ] ) for k in WIDE if k in s }; F = np.frombuffer( cut( s[ 'F' ] ), np.int32 ).reshape( -1, 3 ); ls = [ ( e, np.frombuffer( lb[ o:o + n ].tobytes(), np.int32 ).reshape( -1, 3 ) ) for e, o, n in ls ]; was += len( F )
		if thin and s[ 'room' ] == 'out':
			P = np.frombuffer( D[ 'P' ], np.float32 ).reshape( -1, 3 ); far = lambda q: np.linalg.norm( np.maximum( np.maximum( HOUSE[ 0 ] - q[ :, [ 0, 2 ] ], q[ :, [ 0, 2 ] ] - HOUSE[ 1 ] ), 0 ), axis=1 ); _, w = np.unique( np.round( P * 2000 ).astype( np.int32 ), axis=0, return_inverse=True ); w = w.ravel(); G = w[ F ]; n = w.max() + 1; _, c = connected_components( coo_matrix( ( np.ones( len( G ) * 2, np.int8 ), ( np.r_[ G[ :, 0 ], G[ :, 1 ] ], np.r_[ G[ :, 1 ], G[ :, 2 ] ] ) ), ( n, n ) ), directed=False ); c = c[ w ]; m = c.max() + 1
			lo, hi, d = np.full( ( m, 3 ), 1e9 ), np.full( ( m, 3 ), -1e9 ), np.full( m, 1e9 ); np.minimum.at( lo, c, P ); np.maximum.at( hi, c, P ); np.minimum.at( d, c, far( P ) ); x = np.sort( hi - lo, 1 ); size = np.maximum( x[ :, 1 ], x[ :, 2 ] * .10 ); keep = size > .0018 * np.maximum( d, 6. ); f_ = int( s.get( 'fine', 0 ) )
			if f_: keep &= d < ( 34. if f_ == 1 else 78. )
			keep = keep[ c ]; F = F[ keep[ F[ :, 0 ] ] ]; ls = [ ( e, q[ keep[ q ].all( 1 ) ] ) for e, q in ls ]
			if not len( F ): F = np.zeros( ( 0, 3 ), np.int32 ); continue_ = True
			else: continue_ = False
			if continue_: S.append( None ); continue
			u = np.unique( F ); to = np.full( len( P ), -1, np.int32 ); to[ u ] = np.arange( len( u ) ); F = to[ F ]; ls = [ ( e, to[ q ] ) for e, q in ls ]; ls = [ ( e, q[ ( q >= 0 ).all( 1 ) ] ) for e, q in ls ]; D = { k: np.frombuffer( v, np.uint8 ).reshape( -1, WIDE[ k ] )[ u ].tobytes() for k, v in D.items() }; s[ 'n' ] = len( u ); s[ 'tris' ] = len( F )
		for k, v in D.items(): s[ k ] = put( FINE[ k ]( v ) if k in FINE else v )
		s[ 'F' ] = put( F.astype( np.int32 ).tobytes() ); now += len( F ); o = []
		for e, q in ls:
			if len( q ) and len( q ) < len( F ): o.append( [ e, len( LB ), q.size * 4 ] ); LB.extend( q.astype( np.int32 ).tobytes() )
		S.append( s ); L.append( o )
	if thin: j[ 'surf' ] = [ s for s in S if s ]; j[ 'things' ] = []
	json.dump( j, open( f'{ out }/world/{ name }.json', 'w' ), separators=( ',', ':' ) ); json.dump( L, open( f'{ out }/world/{ name }.lod.json', 'w' ), separators=( ',', ':' ) ); print( name, was, '->', now, 'triangles', len( j[ 'surf' ] ), 'surfaces', flush=True )
	squeeze( bytes( B ), f'{ out }/world/{ name }.bin.z' ); squeeze( bytes( LB ), f'{ out }/world/{ name }.lod.z' )
	if not thin: json.dump( json.load( open( f'{ HERE }world/{ name }.air.json' ) ), open( f'{ out }/world/{ name }.air.json', 'w' ) ); a = open( f'{ HERE }world/{ name }.air', 'rb' ).read(); n = json.load( open( f'{ HERE }world/{ name }.air.json' ) )[ 'n' ]; k = n[ 0 ] * n[ 1 ] * n[ 2 ] * 24; squeeze( half( a[ :k ] ) + a[ k: ], f'{ out }/world/{ name }.air.z' )
def plain( f, out ): squeeze( open( HERE + f, 'rb' ).read(), f'{ out }/{ f }.z' )
if __name__ == '__main__':
	O = sys.argv[ 1 ]; [ os.makedirs( f'{ O }/{ d }', exist_ok=True ) for d in ( 'world', 'folk', 'sky' ) ]
	with cf.ProcessPoolExecutor( 4 ) as ex:
		J = [ ex.submit( place, 'varen', O, True ), ex.submit( place, 'salt14', O, False ) ] + [ ex.submit( plain, f, O ) for f in ( 'folk/vigil.bin', 'folk/vigil.cling', 'folk/brandt.bin', 'folk/rifle.bin', 'folk/pistol.bin', 'folk/pores.bin', 'folk/strands.bin', 'sky/noise.bin' ) ]
		for x in J: x.result()
