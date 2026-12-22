# The baked cars and street things (city_things.py) made small for the game:  python3 -I city_things_pack.py <baked folder> <game/city>
#   cars/NN_*.scan, props/NN_*.scan  pictures, read by Scans.stack(); colour's fourth channel: 0 paint that may take another colour, .5 anything, 1 glass; the slopes' fourth: how open, above .5 bare metal
#   things.bin, things.json          the meshes in three weights and what each thing is made of
import sys, os, json, struct, zlib, colorsys, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
SRC, OUT = sys.argv[ 1 ], sys.argv[ 2 ]; ONLY = sys.argv[ 3: ]
# name: what it is made of, kg, stands how in the world (hull, mesh = every face, none), can be knocked about, reach of the three weights
C, P, K = ( 26, 80, 420 ), ( 9, 30, 120 ), ( 14, 45, 260 )
T = { k: ( 'Iron', 1600, 'car', 0, C ) for k in 'taxi cab police volvo wreck jeep hummer c10 pickup jpickup covered'.split() }
T.update( { k: ( 'Iron', 7000, 'car', 0, ( 32, 100, 600 ) ) for k in 'bus townbus boxtruck ambu ambu2 garbage mrap himars'.split() } ); T[ 'heli' ] = ( 'Iron', 6000, 'mesh', 0, ( 45, 130, 700 ) )
for k, m, kg in ( ( 'trashcan', 'Iron', 9 ), ( 'trashcan2', 'Iron', 9 ), ( 'trashbag', 'Cloth', 5 ), ( 'carton', 'Wood', 1.2 ), ( 'tyre', 'Leather', 9 ), ( 'crate', 'Wood', 14 ), ( 'wetfloor', 'Leather', 1.2 ), ( 'barrel', 'Iron', 18 ), ( 'crate2', 'Leather', 2.2 ), ( 'chair', 'Wood', 4 ), ( 'tv', 'Wood', 14 ), ( 'medbox', 'Iron', 3 ), ( 'wchair', 'Wood', 4 ), ( 'jerry', 'Leather', 1.6 ), ( 'rim', 'Iron', 8 ), ( 'truck', 'Iron', 11 ), ( 'mcrate', 'Wood', 24 ), ( 'desk', 'Iron', 42 ), ( 'generator', 'Iron', 55 ), ( 'bodybag', 'Cloth', 70 ), ( 'newsbox', 'Iron', 38 ) ): T[ k ] = ( m, kg, 'hull', 1, P )
for k, m in ( ( 'sofa', 'Cloth' ), ( 'bed', 'Iron' ), ( 'hydrant', 'Iron' ), ( 'hydrant2', 'Iron' ), ( 'aircon', 'Iron' ), ( 'aircon2', 'Iron' ), ( 'floods', 'Iron' ), ( 'jersey', 'Stone' ), ( 'jersey2', 'Stone' ), ( 'box1', 'Iron' ), ( 'box2', 'Iron' ), ( 'mailbox', 'Iron' ), ( 'hedgehog', 'Iron' ), ( 'sandbags', 'Cloth' ), ( 'slab', 'Stone' ), ( 'slab2', 'Stone' ), ( 'brickheap', 'Stone' ), ( 'dumpster', 'Iron' ), ( 'hvac', 'Iron' ), ( 'winac', 'Iron' ) ): T[ k ] = ( m, 300, 'hull', 0, K )
for k, m in ( ( 'escape', 'Iron' ), ( 'bench', 'Wood' ), ( 'awning', 'Cloth' ), ( 'lamp2', 'Iron' ), ( 'signal', 'Iron' ), ( 'cobra', 'Iron' ), ( 'subway', 'Iron' ), ( 'shed', 'Wood' ), ( 'scaffold', 'Iron' ), ( 'booth', 'Iron' ), ( 'shelter', 'Iron' ), ( 'wire', 'Iron' ), ( 'tent', 'Cloth' ), ( 'girder', 'Iron' ), ( 'stairhouse', 'Stone' ), ( 'qsign', 'Iron' ), ( 'rack', 'Iron' ), ( 'tank', 'Wood' ) ): T[ k ] = ( m, 500, 'mesh', 0, ( 22, 70, 420 ) if k in ( 'signal', 'cobra', 'shed', 'scaffold', 'escape', 'awning' ) else ( 40, 140, 900 ) if k in ( 'tank', 'stairhouse' ) else K )
PAINT = dict( c10=( .32, .62, .58 ), jpickup=( .06, .20, .36 ), hummer=( .78, .52, .12 ), pickup=None, boxtruck=None )  # the colour that gives way to others (as seen, 0..1); None: the black paint
names = [ n for n, g in json.load( open( SRC + '/list.json' ) ) if n in T and n != 'lamp2' and os.path.exists( f'{SRC}/{n}_look.jpg' ) ]; grp = lambda n: 'cars' if T[ n ][ 2 ] == 'car' or n == 'heli' else 'props'; layer = {}
for g in ( 'cars', 'props' ): L = [ n for n in names if grp( n ) == g ]; layer.update( { n: i for i, n in enumerate( L ) } ); os.makedirs( f'{OUT}/{g}', exist_ok=True )
def pic( n, k, N, mode='L' ): im = Image.open( f'{SRC}/{n}_{k}.png' ).convert( mode ); return np.asarray( im if im.size == ( N, N ) else im.resize( ( N, N ), Image.LANCZOS ) ).astype( np.float32 ) / 255
def hue( c ): mx, mn = c.max( 2 ), c.min( 2 ); d = mx - mn + 1e-6; r, g, b = c[ ..., 0 ], c[ ..., 1 ], c[ ..., 2 ]; return np.where( mx == r, ( ( g - b ) / d ) % 6, np.where( mx == g, ( b - r ) / d + 2, ( r - g ) / d + 4 ) ) * 60, d / ( mx + 1e-6 )
def sheets( n ):
	g = grp( n ); N = 2048 if g == 'cars' else 1024; H = N // 2; c = pic( n, 'c', N, 'RGB' ); nn = pic( n, 'n', N, 'RGB' ); r = pic( n, 'r', H ); a = pic( n, 'a', H ); m = pic( n, 'm', N ); gl = pic( n, 'g', N ); h, s = hue( c )
	if n == 'taxi': k = np.clip( np.minimum( h - 48, 95 - h ) / 6, 0, 1 ) * np.clip( ( s - .25 ) / .15, 0, 1 ); v = c.max( 2 ); y = np.stack( [ v * 1.12, v * .74, v * .05 ], 2 ); c = c + ( np.clip( y, 0, 1 ) - c ) * k[ ..., None ]
	if n == 'townbus': k = np.clip( np.minimum( h - 165, 215 - h ) / 8, 0, 1 ) * np.clip( ( s - .12 ) / .1, 0, 1 ); gl = np.maximum( gl, k )
	if n in PAINT:
		q = PAINT[ n ]; l = c @ np.array( ( .299, .587, .114 ) )
		if q: rh, rs = hue( np.array( [ [ q ] ], np.float32 ) ); d = np.abs( ( h - rh[ 0, 0 ] + 180 ) % 360 - 180 ); k = np.clip( ( 26 - d ) / 10, 0, 1 ) * np.clip( ( s - rs[ 0, 0 ] * .45 ) / .12, 0, 1 )
		else: R = np.repeat( np.repeat( r, 2, 0 ), 2, 1 ); k = np.clip( ( .16 - l ) / .05, 0, 1 ) * np.clip( ( .5 - R ) / .1, 0, 1 )
		k = k * ( gl < .3 ); ref = np.percentile( l[ k > .8 ], 60 ) if ( k > .8 ).any() else .5; print( n, 'paint', round( float( ( k > .5 ).mean() ), 2 ), round( float( ref ), 2 ) ); v = np.clip( l / max( ref, .02 ), 0, 1.5 ) * .55 if q else .55 + ( l - ref ) * 1.2; c = c * ( 1 - k[ ..., None ] ) + np.clip( v, 0, 1 )[ ..., None ] * k[ ..., None ]
	else: k = np.zeros_like( gl )
	c = c * ( 1 - gl[ ..., None ] * .8 ) if g == 'cars' else c; q8 = lambda x: Image.fromarray( np.clip( x * 255 + .5, 0, 255 ).astype( np.uint8 ) ); half = lambda x: np.asarray( Image.fromarray( x ).resize( ( H, H ), Image.BOX ) ); kind = np.clip( .5 + half( gl.astype( np.float32 ) ) * .5 - half( k.astype( np.float32 ) ) * .5, 0, 1 ); mt = half( m ) * ( half( gl.astype( np.float32 ) ) < .5 ); op = np.where( mt > .5, .56 + .44 * a, .44 * a ); big = 0; i = layer[ n ]
	for t, im, ql in ( ( 'c', q8( c ), 82 ), ( 'x', q8( nn[ ..., 0 ] ), 66 ), ( 'y', q8( nn[ ..., 1 ] ), 66 ), ( 'm', q8( np.concatenate( ( kind, r, op ), 0 ) ), 84 ) ): f = f'{OUT}/{g}/{i:02d}_{t}.scan'; im.save( f, 'webp', quality=ql, method=4 ); big += os.path.getsize( f )
	return n, g, i, round( big / 1e6, 2 )
def thin( V, N, U, I, want ):  # the far weight: points close together within one patch of the picture become one, small parts vanish
	from scipy.sparse import coo_matrix
	from scipy.sparse.csgraph import connected_components
	T = I.reshape( -1, 3 )
	if len( T ) <= want: return V, N, U, I
	e = np.concatenate( ( T[ :, :2 ], T[ :, 1: ] ) ); _, ch = connected_components( coo_matrix( ( np.ones( len( e ) ), ( e[ :, 0 ], e[ :, 1 ] ) ), shape=( len( V ), len( V ) ) ), directed=False ); size = ( V.max( 0 ) - V.min( 0 ) ).max(); lo, hi, best = .004, .25, None
	for _ in range( 11 ):
		h = ( lo * hi ) ** .5 * size; key = np.concatenate( ( np.floor( ( V - V.min( 0 ) ) / h + .37 ), ch[ :, None ] ), 1 ); _, inv = np.unique( key, axis=0, return_inverse=True ); inv = inv.ravel(); m = inv.max() + 1; c = np.stack( [ np.bincount( inv, V[ :, i ], m ) for i in range( 3 ) ], 1 ) / np.bincount( inv )[ :, None ]; d = np.linalg.norm( V - c[ inv ], axis=1 ); o = np.lexsort( ( d, inv ) ); first = o[ np.concatenate( ( [ True ], inv[ o ][ 1: ] != inv[ o ][ :-1 ] ) ) ]
		t = inv[ T ]; t = t[ ( t[ :, 0 ] != t[ :, 1 ] ) & ( t[ :, 1 ] != t[ :, 2 ] ) & ( t[ :, 0 ] != t[ :, 2 ] ) ]; t = t[ np.unique( np.sort( t, 1 ), axis=0, return_index=True )[ 1 ] ]
		if len( t ) > want: lo = h / size
		else: hi = h / size; best = ( first, t )
	f, t = best; u, t2 = np.unique( t, return_inverse=True ); f = f[ u ]; return V[ f ], N[ f ], U[ f ], t2.ravel()
def mesh( n ):
	b = open( f'{SRC}/{n}.glb', 'rb' ).read(); L = struct.unpack( '<I', b[ 12:16 ] )[ 0 ]; j = json.loads( b[ 20:20 + L ] ); d = b[ 28 + L: ]; ty = { 5123: ( np.uint16, 1 ), 5125: ( np.uint32, 1 ), 5126: ( np.float32, 1 ), 5121: ( np.uint8, 1 ) }
	def acc( i ): a = j[ 'accessors' ][ i ]; v = j[ 'bufferViews' ][ a[ 'bufferView' ] ]; w = { 'SCALAR': 1, 'VEC2': 2, 'VEC3': 3 }[ a[ 'type' ] ]; assert 'byteStride' not in v; return np.frombuffer( d, ty[ a[ 'componentType' ] ][ 0 ], a[ 'count' ] * w, v.get( 'byteOffset', 0 ) + a.get( 'byteOffset', 0 ) ).reshape( -1, w )
	out = []
	for k in range( 3 ):
		nd = next( q for q in j[ 'nodes' ] if q[ 'name' ] == f'{n}_L{k}' ); ps = j[ 'meshes' ][ nd[ 'mesh' ] ][ 'primitives' ]; V, N, U, I = [], [], [], []; o = 0
		for p in ps: v = acc( p[ 'attributes' ][ 'POSITION' ] ); V.append( v ); N.append( acc( p[ 'attributes' ][ 'NORMAL' ] ) ); U.append( acc( p[ 'attributes' ][ 'TEXCOORD_0' ] ) ); I.append( acc( p[ 'indices' ] )[ :, 0 ].astype( np.int64 ) + o ); o += len( v )
		V, N, U, I = ( np.concatenate( x ) for x in ( V, N, U, I ) ); V, N, U, I = thin( V, N, U, I, ( 950 if T[ n ][ 1 ] > 5000 else 700 ) if grp( n ) == 'cars' else 220 ) if k == 2 else ( V, N, U, I ); V = V * np.array( nd.get( 'scale', ( 1, 1, 1 ) ) ) + np.array( nd.get( 'translation', ( 0, 0, 0 ) ) ); assert len( V ) < 65536, ( n, len( V ) ); lo, hi = V.min( 0 ), V.max( 0 ); sz = np.maximum( hi - lo, 1e-4 ); I = I.reshape( -1, 3 )[ :, ( 0, 2, 1 ) ].ravel()
		s = np.abs( N ).sum( 1, keepdims=True ) + 1e-9; o_ = N / s; f = o_[ :, 2 ] < 0; e = o_[ :, :2 ].copy(); e[ f ] = ( 1 - np.abs( o_[ f ][ :, ( 1, 0 ) ] ) ) * np.where( o_[ f ][ :, :2 ] < 0, -1, 1 )
		raw = np.round( ( V - lo ) / sz * 65535 ).astype( '<u2' ).tobytes() + np.round( e * 32767 ).astype( '<i2' ).tobytes() + np.round( np.clip( U, 0, 1 ) * 65535 ).astype( '<u2' ).tobytes() + I.astype( '<u2' ).tobytes(); out.append( ( len( V ), len( I ), lo.round( 4 ).tolist(), sz.round( 4 ).tolist(), raw ) )
	return out
if __name__ == '__main__':
	todo = [ n for n in names if not ONLY or n in ONLY ]
	if ONLY != [ 'mesh' ]:
		with ThreadPoolExecutor( 3 ) as ex: tot = sum( x[ 3 ] for x in ex.map( sheets, todo ) if print( *x, flush=True ) is None ); print( 'pictures', round( tot, 1 ), 'MB' )
	blob = b''; info = []
	for n in names:
		w = []
		for nv, ni, lo, sz, raw in mesh( n ): w.append( [ len( blob ), nv, ni, lo, sz ] ); blob += raw + b'\0' * ( -len( raw ) % 4 )
		m, kg, solid, loose, reach = T[ n ]; info.append( dict( name=n, set=grp( n ), layer=layer[ n ], mat=m, kg=kg, solid=solid, loose=loose, reach=reach, mesh=w ) )
	open( OUT + '/things.bin', 'wb' ).write( zlib.compress( blob, 9 ) )
	for g, N in ( ( 'cars', 2048 ), ( 'props', 1024 ) ): json.dump( dict( n=N, layers=[ n for n in names if grp( n ) == g ] ), open( f'{OUT}/{g}/scan.json', 'w' ) )
	json.dump( dict( size=len( blob ), models=info ), open( OUT + '/things.json', 'w' ) ); print( len( names ), 'things, mesh', round( len( blob ) / 1e6, 1 ), '->', round( os.path.getsize( OUT + '/things.bin' ) / 1e6, 1 ), 'MB' )
