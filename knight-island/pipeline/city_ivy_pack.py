# the three bakes of city_ivy.py -> pictures in the shape of the other scans.   python3 city_ivy_pack.py <bakes> <out folder>
import sys, cv2, numpy as np, OpenEXR, Imath
I, O = sys.argv[ 1: ]; F = Imath.PixelType( Imath.PixelType.FLOAT )
def rd( n ): f = OpenEXR.InputFile( f'{ I }/{ n }.exr' ); H = f.header(); d = H[ 'dataWindow' ]; return np.dstack( [ np.frombuffer( f.channel( k, F ), np.float32 ).reshape( d.max.y + 1, d.max.x + 1 ) for k in 'RGB' ] )
col, sh, ao = rd( 'colour' ), rd( 'shape' ), rd( 'shade' )[ ..., 0 ]; z = sh[ ..., 2 ] / 4; bare = z < .003; print( 'colour', col.mean( ( 0, 1 ) ), 'height', z.min(), z.max(), 'bare', bare.mean(), 'shade', ao.mean() )
sv = lambda a, n: cv2.imwrite( f'{ O }/ivy_{ n }.jpg', ( np.clip( a, 0, 1 ) * 255 ).astype( np.uint8 )[ ..., ::-1 ] if a.ndim == 3 else ( np.clip( a, 0, 1 ) * 255 ).astype( np.uint8 ), ( cv2.IMWRITE_JPEG_QUALITY, 96 ) )
sv( np.clip( col, 0, 1 ) ** ( 1 / 2.2 ), 'c' ); n = sh[ ..., :2 ]; sv( np.dstack( ( n, np.sqrt( np.clip( 1 - ( ( n * 2 - 1 ) ** 2 ).sum( 2 ), 0, 1 ) ) * .5 + .5 ) ), 'n' ); sv( np.where( bare, 0, .12 + .88 * np.clip( z / np.percentile( z, 99.6 ), 0, 1 ) ), 'h' ); sv( ao, 'a' ); sv( np.where( bare, .95, .46 + .2 * ( 1 - ao ) ), 'r' )
