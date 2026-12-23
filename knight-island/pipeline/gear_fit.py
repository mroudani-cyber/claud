# gear_fit.py : measures the armoured body (for every bone: how far the steel stands off it, by height and by direction) and picks points on every piece of gear.
# game/chars/fit.json is what the core keeps gear out of the body with (native/ext.cpp gear_*).
import sys, os, json, numpy as np
H = os.path.dirname( os.path.abspath( __file__ ) ); sys.path.insert( 0, H ); from glb import Glb
C = H + '/../game/chars/'; K = Glb( C + 'knight.glb' ); nm = K.j[ 'nodes' ]; sk = K.j[ 'skins' ][ 0 ]; jn = [ nm[ i ][ 'name' ] for i in sk[ 'joints' ] ]; rest = { n: np.linalg.inv( m ) for n, m in zip( jn, K.acc( sk[ 'inverseBindMatrices' ] ).reshape( -1, 4, 4 ).transpose( 0, 2, 1 ) ) }
SEG = [ ( 'pelvis', 'spine_01' ), ( 'spine_01', 'spine_02' ), ( 'spine_02', 'spine_03' ), ( 'spine_03', 'neck_01' ), ( 'head', None ), ( 'thigh_l', 'calf_l' ), ( 'calf_l', 'foot_l' ), ( 'thigh_r', 'calf_r' ), ( 'calf_r', 'foot_r' ), ( 'upperarm_l', 'lowerarm_l' ), ( 'lowerarm_l', 'hand_l' ), ( 'upperarm_r', 'lowerarm_r' ), ( 'lowerarm_r', 'hand_r' ) ]
NT, NA = 12, 24; P, W = [], []
for n in nm:
	if 'mesh' in n and n[ 'name' ] in ( 'plates', 'shell', 'leather_', 'mail_', 'helm_' ):
		for q in K.j[ 'meshes' ][ n[ 'mesh' ] ][ 'primitives' ]: a = q[ 'attributes' ]; v = K.acc( a[ 'POSITION' ] ); w = K.acc( a[ 'WEIGHTS_0' ] ); P.append( v ); W.append( K.acc( a[ 'JOINTS_0' ] ).astype( int )[ np.arange( len( v ) ), w.argmax( 1 ) ] )
P = np.vstack( P ); W = np.concatenate( W ); R, G = [], []
for a, b in SEG:
	o = rest[ a ][ :3, 3 ]; e = rest[ b ][ :3, 3 ] if b else o + np.array( [ 0, .24, 0 ] ); lo, hi = ( -2.4, 1.1 ) if a == 'pelvis' else ( -.05, 1.05 ); d = e - o; o, e = o + d * lo, o + d * hi; d = e - o; L = np.linalg.norm( d ); d /= L; u = np.array( [ 0, 0, 1. ] ) - d * d[ 2 ]; u /= np.linalg.norm( u ); v = np.cross( d, u )
	own = np.isin( W, [ jn.index( x ) for x in ( [ a, 'neck_01' ] if a == 'spine_03' else [ a ] ) ] ); X = P[ own ] - o; t = X @ d / L * NT - .5; A = np.arctan2( X @ v, X @ u ) / ( 2 * np.pi ) * NA % NA; r = np.hypot( X @ v, X @ u ); T = np.full( ( NT, NA ), np.nan )
	for i in range( NT ):
		for k in range( NA ):
			m = ( abs( t - i ) < .8 ) & ( abs( ( A - k + NA / 2 ) % NA - NA / 2 ) < .8 )
			if m.sum() > 2: T[ i, k ] = np.percentile( r[ m ], 55 )
	for _ in range( 30 ):  # where there is no steel: what stands round about
		if not np.isnan( T ).any(): break
		N = np.stack( [ np.roll( T, 1, 1 ), np.roll( T, -1, 1 ), np.vstack( [ T[ :1 ], T[ :-1 ] ] ), np.vstack( [ T[ 1: ], T[ -1: ] ] ) ] )
		with np.errstate( all='ignore' ): import warnings; warnings.simplefilter( 'ignore' ); T = np.where( np.isnan( T ), np.nanmean( N, 0 ), T )
	T = np.nan_to_num( T ); T = T * .5 + ( np.roll( T, 1, 1 ) + np.roll( T, -1, 1 ) ) * .25; R.append( T ); G.append( np.concatenate( [ o, d, u, [ L ] ] ) ); print( f'{ a:12} length { L:.2f} radius { T.min():.3f} .. { T.max():.3f}' )
out = dict( bones=[ a for a, _ in SEG ], seg=np.concatenate( G ).round( 5 ).tolist(), r=np.stack( R ).ravel().round( 4 ).tolist(), nt=NT, na=NA, gear={} )
def pick( V, n ):  # points spread as far from each other as possible
	c = [ int( np.argmax( np.linalg.norm( V - V.mean( 0 ), axis=1 ) ) ) ]; d = np.linalg.norm( V - V[ c[ 0 ] ], axis=1 )
	while len( c ) < min( n, len( V ) ): c.append( int( d.argmax() ) ); d = np.minimum( d, np.linalg.norm( V - V[ c[ -1 ] ], axis=1 ) )
	return V[ c ]
def pts( a ): V = Glb( C + f'arm_{ a }.glb' ).world(); return V
for a in ( 'sword', 'scabbard', 'holster', 'shotgun', 'revolver', 'axe', 'torch', 'shield' ): V = pts( a ); out[ 'gear' ][ a ] = pick( V, { 'shield': 90, 'shotgun': 80 }.get( a, 56 ) ).round( 4 ).ravel().tolist(); print( a, V.min( 0 ).round( 2 ), V.max( 0 ).round( 2 ) )
json.dump( out, open( C + 'fit.json', 'w' ), separators=( ',', ':' ) ); print( os.path.getsize( C + 'fit.json' ), 'bytes' )
