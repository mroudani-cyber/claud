# puffs.py : pictures of smoke and dust over time, from puff.cpp -> game/fx/<name>_a.png ( +x -x +y opacity ) and _b.png ( -y ahead behind heat )
import numpy as np, ctypes, sys, os, cv2, time
H = os.path.dirname( os.path.abspath( __file__ ) ); L = ctypes.CDLL( H + '/puff.so' ); OUT = H + '/../game/fx/tex/'; os.makedirs( OUT, exist_ok=True )
def run( kind, n, fr, sub, seed, sigma ): o = np.zeros( ( fr, n, n, 8 ), np.float32 ); L.puff( kind, n, fr, sub, seed, ctypes.c_float( sigma ), o.ctypes.data_as( ctypes.c_void_p ) ); return o
def sheet( name, o, cols=8, size=128 ):
	T = len( o ); rows = T // cols; al = o[ ..., 6 ].max( 0 ); n = o.shape[ 1 ]; ys, xs = np.nonzero( al > .025 ); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; q = min( n, int( max( y1 - y0, x1 - x0 ) * 1.06 ) ); cx = int( np.clip( ( x0 + x1 ) / 2 - q / 2, 0, n - q ) ); cy = int( np.clip( ( y0 + y1 ) / 2 - q / 2, 0, n - q ) ); print( name, 'uses', q / n, 'from', cx / n, cy / n ); o = o[ :, cy:cy + q, cx:cx + q ]; o = np.array( [ np.dstack( [ cv2.resize( f[ :, :, i:i + 4 ], ( size, size ), interpolation=cv2.INTER_AREA ) for i in ( 0, 4 ) ] ) for f in o ] ); e = np.minimum( 1, np.minimum( np.arange( size ), size - 1 - np.arange( size ) ) / 6. ); o[ ..., 6 ] *= ( e[ None, :, None ] * e[ None, None, :, ] )
	im = np.zeros( ( rows * size, cols * size, 8 ), np.float32 )
	for i in range( T ): im[ i // cols * size:( i // cols + 1 ) * size, i % cols * size:( i % cols + 1 ) * size ] = o[ i ]
	im = np.clip( im, 0, 1 ); a = im[ :, :, [ 0, 1, 2, 6 ] ]; b = im[ :, :, [ 3, 4, 5, 7 ] ]; w = lambda q, f: cv2.imwrite( OUT + f, ( q[ :, :, [ 2, 1, 0, 3 ] ] * 255 + .5 ).astype( np.uint8 ) ); w( a, name + '_a.png' ); w( b, name + '_b.png' ); return im
if __name__ == '__main__':
	n = int( os.environ.get( 'N', 96 ) ); P = dict( jet=( 0, 1.0, 7, 26. ), dust=( 1, 1., 3, 34. ), thread=( 2, 1., 5, 30. ), burst=( 3, 1., 9, 40. ) )
	for k in sys.argv[ 1: ]:
		t = time.time(); q = P[ k ]; o = run( q[ 0 ], n, 64, 3, q[ 2 ], q[ 3 ] ); im = sheet( k, o ); print( k, round( time.time() - t, 1 ), 's, alpha', o[ ..., 6 ].max( ( 1, 2 ) )[ ::8 ].round( 2 ) )
		if 'W' in os.environ: v = ( im[ :, :, [ 5, 5, 5 ] ] * .25 + im[ :, :, [ 2, 2, 2 ] ] * ( 1., .9, .8 ) * .6 + im[ :, :, [ 0, 0, 0 ] ] * ( .3, .5, .9 ) * .4 ); a = im[ :, :, 6:7 ]; cv2.imwrite( os.environ[ 'W' ] + f'/pic/puff_{ k }.png', np.clip( ( v * a + .10 * ( 1 - a ) ) ** ( 1 / 2.2 ) * 255, 0, 255 ) )
