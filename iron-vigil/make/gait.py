# gait.py : learns how people run from measurements. Raw data: Fukuchi, Fukuchi and Duarte 2017, "A public dataset of running biomechanics" ( figshare 4543435, CC BY 4.0 ), 28 runners, markers at 150 Hz.
# Kept per runner and speed: one mean stride of 64 steps in time, as turns of each limb against its standing pose, and the path of the pelvis. -> gait.npz
import numpy as np, sys, os, re, json
from scipy.spatial.transform import Rotation as Ro
from concurrent.futures import ProcessPoolExecutor
D = os.environ[ 'W' ] + '/ref/run/'; H = os.path.dirname( os.path.abspath( __file__ ) ); n = 64
def rd( f ):
	L = open( D + f ).read().split( '\n' ); h = [ x.strip() for x in L[ 0 ].split( '\t' ) ]; a = np.array( [ [ float( x ) if x.strip() not in ( '', 'NaN', 'nan' ) else np.nan for x in l.split( '\t' ) ] for l in L[ 1: ] if l.strip() ] ); m = {}
	for i, x in enumerate( h ):
		if x.endswith( 'X' ) and i + 2 < len( h ): p = a[ :, i:i + 3 ] / 1000; m[ x[ :-1 ].replace( '.', '' ).lower() ] = np.stack( [ p[ :, 2 ], p[ :, 1 ], p[ :, 0 ] ], 1 )  # ours: x to the right of the runner, y up, z ahead ... x is flipped below
	return a[ :, 0 ], { k: v * ( -1, 1, 1 ) for k, v in m.items() }  # x: runner's left, y up, z ahead ( right handed )
def fit( A, B ):  # turn that takes the points A ( k x 3 ) to B ( t x k x 3 )
	a = A - A.mean( 0 ); b = B - B.mean( 1, keepdims=True ); U, S, V = np.linalg.svd( np.einsum( 'ki,tkj->tij', a, b ) ); d = np.sign( np.linalg.det( np.einsum( 'tij,tjk->tik', U, V ) ) ); U[ :, :, 2 ] *= d[ :, None ]; return np.einsum( 'tij,tjk->tki', U, V )  # B ~ R A
def one( q ):
	s, sp = q
	try:
		_, st = rd( f'RBDS{ s }static.txt' ); t, m = rd( f'RBDS{ s }runT{ sp }markers.txt' ); st = { k: np.nanmean( v, 0 ) for k, v in st.items() }; seg = dict( pel=[ 'rasis', 'lasis', 'rpsis', 'lpsis', 'riliaccrest', 'liliaccrest' ] )
		for a in 'rl': seg |= { a + 'th': [ f'{ a }thigh{ i }{ j }' for i in ( 'top', 'bottom' ) for j in ( 'lateral', 'medial' ) ], a + 'sh': [ f'{ a }shank{ i }{ j }' for i in ( 'top', 'bottom' ) for j in ( 'lateral', 'medial' ) ], a + 'ft': [ a + 'heeltop', a + 'heelbottom', a + 'heellateral', a + 'mt1', a + 'mt5' ] }
		for k in m: # small gaps
			v = m[ k ]
			for c in range( 3 ): b = np.isnan( v[ :, c ] ); v[ b, c ] = np.interp( np.flatnonzero( b ), np.flatnonzero( ~b ), v[ ~b, c ] ) if b.any() and not b.all() else v[ b, c ]
		R = { k: fit( np.array( [ st[ x ] for x in v ] ), np.stack( [ m[ x ] for x in v ], 1 ) ) for k, v in seg.items() }; pc = np.mean( [ m[ x ] for x in ( 'rasis', 'lasis', 'rpsis', 'lpsis' ) ], 0 ); ps = np.mean( [ st[ x ] for x in ( 'rasis', 'lasis', 'rpsis', 'lpsis' ) ], 0 )
		w = np.linalg.norm( st[ 'rasis' ] - st[ 'lasis' ] ); mid = ( st[ 'rasis' ] + st[ 'lasis' ] ) / 2; leg = np.mean( [ mid[ 1 ] - .30 * w - ( st[ a + 'ankle' ][ 1 ] + st[ a + 'anklemedial' ][ 1 ] ) / 2 for a in 'rl' ] )
		zh = m[ 'rheelbottom' ][ :, 2 ] - pc[ :, 2 ]; fs = 1 / ( t[ 1 ] - t[ 0 ] ); f = np.fft.rfft( zh - zh.mean() ); fr = np.fft.rfftfreq( len( zh ), 1 / fs ); f0 = fr[ np.argmax( abs( f ) * ( ( fr > .9 ) & ( fr < 2.2 ) ) ) ]; T = int( fs / f0 ); from scipy.signal import find_peaks; pk, _ = find_peaks( zh, distance=int( T * .7 ), height=zh.max() * .5 ); g = [ ( a, b ) for a, b in zip( pk[ :-1 ], pk[ 1: ] ) if abs( b - a - T ) < T * .12 ]
		ph = np.arange( n ) / n; rs = lambda v: np.mean( [ np.stack( [ np.interp( a + ph * ( b - a ), np.arange( len( v ) ), v[ :, c ] ) for c in range( v.shape[ 1 ] ) ], 1 ) for a, b in g ], 0 ); o = dict( T=float( np.mean( [ b - a for a, b in g ] ) / fs ), leg=float( leg ), v={ '25': 2.5, '35': 3.5, '45': 4.5 }[ sp ] )
		for k, r in R.items(): M = rs( r.reshape( len( r ), 9 ) ).reshape( n, 3, 3 ); U, S, V = np.linalg.svd( M ); o[ k ] = Ro.from_matrix( U @ V ).as_rotvec()
		p = rs( pc - np.array( ( 0, ps[ 1 ], 0 ) ) ); p[ :, 0 ] -= p[ :, 0 ].mean(); p[ :, 2 ] -= p[ :, 2 ].mean(); o[ 'pos' ] = p / leg; return s + '_' + sp, o
	except Exception as e: return s + '_' + sp, repr( e )
D2 = os.environ[ 'W' ] + '/ref/walk/'  # walking: Fukuchi, Fukuchi and Duarte 2018, figshare 5722711, CC BY 4.0
def stroll( q ):
	global D; D = D2; s, sp = q; from scipy.signal import find_peaks
	try:
		_, st = rd( f'WBDS{ s }static1.txt' ); t, m = rd( f'WBDS{ s }walkT{ sp }mkr.txt' ); st = { k: np.nanmean( v, 0 ) for k, v in st.items() }
		for k in m:
			v = m[ k ]
			for c in range( 3 ): b = np.isnan( v[ :, c ] ); v[ b, c ] = np.interp( np.flatnonzero( b ), np.flatnonzero( ~b ), v[ ~b, c ] ) if b.any() and not b.all() else v[ b, c ]
		pv = [ 'rasis', 'lasis', 'rpsis', 'lpsis' ]; Rp = fit( np.array( [ st[ x ] for x in pv ] ), np.stack( [ m[ x ] for x in pv ], 1 ) ); w = np.linalg.norm( st[ 'rasis' ] - st[ 'lasis' ] ); mid = ( st[ 'rasis' ] + st[ 'lasis' ] ) / 2; c0 = np.mean( [ st[ x ] for x in pv ], 0 ); pc = np.mean( [ m[ x ] for x in pv ], 0 ); sx = np.sign( ( st[ 'lasis' ] - st[ 'rasis' ] )[ 0 ] )
		for a, e in ( ( 'l', sx ), ( 'r', -sx ) ): h = mid + np.array( ( e * .36 * w, -.30 * w, -.19 * w ) ); st[ a + 'hip' ] = h; m[ a + 'hip' ] = pc + np.einsum( 'tij,j->ti', Rp, h - c0 )
		seg = {}
		for a in 'rl': seg |= { a + 'th': [ a + 'hip', a + 'gtr', a + 'knee' ], a + 'sh': [ a + 'knee', a + 'hf', a + 'tt', a + 'ankle' ], a + 'ft': [ a + 'heel', a + 'mt1', a + 'mt5', a + 'ankle' ] }
		R_ = { k: fit( np.array( [ st[ x ] for x in v ] ), np.stack( [ m[ x ] for x in v ], 1 ) ) for k, v in seg.items() }; R_[ 'pel' ] = Rp; leg = np.mean( [ np.linalg.norm( st[ a + 'hip' ] - st[ a + 'knee' ] ) + np.linalg.norm( st[ a + 'knee' ] - st[ a + 'ankle' ] ) for a in 'rl' ] )
		zh = m[ 'rheel' ][ :, 2 ] - pc[ :, 2 ]; dt = ( t[ -1 ] - t[ 0 ] ) / ( len( t ) - 1 ); fs = 1 / dt; f = np.fft.rfft( zh - zh.mean() ); fr = np.fft.rfftfreq( len( zh ), dt ); f0 = fr[ np.argmax( abs( f ) * ( ( fr > .5 ) & ( fr < 1.4 ) ) ) ]; T = int( fs / f0 ); pk, _ = find_peaks( zh, distance=int( T * .7 ), height=zh.max() * .5 ); g = [ ( a, b ) for a, b in zip( pk[ :-1 ], pk[ 1: ] ) if abs( b - a - T ) < T * .12 ]
		hv = np.gradient( m[ 'rmt1' ][ :, 2 ], dt ); lo = m[ 'rmt1' ][ :, 1 ] < np.percentile( m[ 'rmt1' ][ :, 1 ], 25 ); v = -np.median( hv[ lo ] )
		ph = np.arange( n ) / n; rs = lambda x: np.mean( [ np.stack( [ np.interp( a + ph * ( b - a ), np.arange( len( x ) ), x[ :, c ] ) for c in range( x.shape[ 1 ] ) ], 1 ) for a, b in g ], 0 ); o = dict( T=float( np.mean( [ b - a for a, b in g ] ) / fs ), leg=float( leg ), v=float( v ) )
		for k, r in R_.items(): M = rs( r.reshape( len( r ), 9 ) ).reshape( n, 3, 3 ); U, S, V = np.linalg.svd( M ); o[ k ] = Ro.from_matrix( U @ V ).as_rotvec()
		p = rs( pc - np.array( ( 0, c0[ 1 ], 0 ) ) ); p[ :, 0 ] -= p[ :, 0 ].mean(); p[ :, 2 ] -= p[ :, 2 ].mean(); o[ 'pos' ] = p / leg; return 'w' + s + '_' + sp, o
	except Exception as e: return 'w' + s + '_' + sp, repr( e )
if __name__ == '__main__' and 'walk' in sys.argv:
	o = dict( np.load( H + '/gait.npz' ) ); s = sorted( set( x[ 4:6 ] for x in os.listdir( D2 ) if x.endswith( 'mkr.txt' ) ) )
	with ProcessPoolExecutor( 4 ) as ex:
		for k, v in ex.map( stroll, [ ( a, b ) for a in s for b in ( '04', '06' ) ] ):
			if isinstance( v, str ): print( k, v ); continue
			o |= { k + '/' + a: np.asarray( b, np.float32 ) for a, b in v.items() }; d = lambda x: np.degrees( v[ x ] ); print( k, f"T { v[ 'T' ]:.3f} v { v[ 'v' ]:.2f} leg { v[ 'leg' ]:.3f} thigh x { d( 'rth' )[ :, 0 ].min():.0f}..{ d( 'rth' )[ :, 0 ].max():.0f} shank { d( 'rsh' )[ :, 0 ].min():.0f}..{ d( 'rsh' )[ :, 0 ].max():.0f} foot { d( 'rft' )[ :, 0 ].min():.0f}..{ d( 'rft' )[ :, 0 ].max():.0f} up { np.ptp( v[ 'pos' ][ :, 1 ] ) * 100:.1f}" )
	np.savez_compressed( H + '/gait.npz', **o ); sys.exit()
if __name__ == '__main__':
	s = sorted( set( x[ 4:7 ] for x in os.listdir( D ) if re.match( r'RBDS\d{3}static', x ) ) ); q = [ ( a, b ) for a in s for b in ( '35', '45' ) if os.path.exists( D + f'RBDS{ a }runT{ b }markers.txt' ) ]; o = {}
	with ProcessPoolExecutor( 4 ) as ex:
		for k, v in ex.map( one, q ):
			if isinstance( v, str ): print( k, v ); continue
			o |= { k + '/' + a: np.asarray( b, np.float32 ) for a, b in v.items() }
	np.savez_compressed( H + '/gait.npz', **o ); ks = sorted( set( k.split( '/' )[ 0 ] for k in o ) ); print( len( ks ), 'strides kept' )
	for k in ks[ :: 6 ]: d = lambda x: np.degrees( o[ k + '/' + x ] ); print( k, f"T { o[ k + '/T' ]:.3f} leg { o[ k + '/leg' ]:.3f} pelvis up { ( o[ k + '/pos' ][ :, 1 ].min() * o[ k + '/leg' ] * 100 ):.1f}..{ ( o[ k + '/pos' ][ :, 1 ].max() * o[ k + '/leg' ] * 100 ):.1f} cm; thigh x { d( 'rth' )[ :, 0 ].min():.0f}..{ d( 'rth' )[ :, 0 ].max():.0f} shank x { d( 'rsh' )[ :, 0 ].min():.0f}..{ d( 'rsh' )[ :, 0 ].max():.0f} foot x { d( 'rft' )[ :, 0 ].min():.0f}..{ d( 'rft' )[ :, 0 ].max():.0f} pelvis y { d( 'pel' )[ :, 1 ].min():.0f}..{ d( 'pel' )[ :, 1 ].max():.0f}" )
