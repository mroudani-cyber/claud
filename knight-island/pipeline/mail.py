# Riveted mail, four rings through each: every ring leans, so that at each crossing one wire goes over and the next goes under.
import numpy as np, os
from PIL import Image
from scipy import ndimage as nd
O = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/chars/' ); N = 2048; COL = 8; ROW = 16  # rows must be even
p = N / COL; q = N / ROW; R, w = p * .405, p * .092; lean = .30; g = np.random.default_rng( 4 )
Y, X = np.mgrid[ 0:N, 0:N ].astype( np.float32 ); H = np.full( ( N, N ), -p * .5, np.float32 ); ID = np.zeros( ( N, N ), np.int32 ); T = np.zeros( ( N, N ), np.float32 ); id_ = 0; tone = [ .5 ]; rough = [ .5 ]
for j in range( -2, ROW + 2 ):
	for i in range( -1, COL + 2 ):
		sd = ( j % ROW ) * 100 + i % COL; r = np.random.default_rng( sd ); cx = ( i + .5 * ( j % 2 ) ) * p + r.normal( 0, p * .012 ); cy = j * q + r.normal( 0, p * .012 ); s = 1. if j % 2 else -1.; id_ += 1; tone.append( r.uniform( .82, 1.1 ) ); rough.append( r.uniform( -.06, .08 ) ); K = int( R + w * 2.6 ) + 2
		x0, x1, y0, y1 = max( int( cx ) - K, 0 ), min( int( cx ) + K, N ), max( int( cy ) - K, 0 ), min( int( cy ) + K, N )
		if x1 <= x0 or y1 <= y0: continue
		sl = slice( y0, y1 ), slice( x0, x1 ); dx, dy = X[ sl ] - cx, Y[ sl ] - cy; rd = np.hypot( dx, dy ); an = np.arctan2( dy, dx ); a0 = ( .5 + .22 * s ) * np.pi; riv = np.exp( -( ( np.angle( np.exp( 1j * ( an - a0 ) ) ) * R ) ** 2 ) / ( w * w * 1.7 ) ); ww = w * ( 1 + .45 * riv )  # flattened and riveted shut at one point
		e = ( rd - R ) / ww; z = np.sqrt( np.clip( 1 - e * e, 0, 1 ) ) * w * ( 1 - .25 * riv ) + s * lean * dx; z += .55 * w * np.exp( -( ( np.angle( np.exp( 1j * ( an - a0 ) ) ) * R ) ** 2 + ( rd - R ) ** 2 ) / ( w * w * .30 ) ); m = ( np.abs( e ) < 1 ) & ( z > H[ sl ] )
		H[ sl ][ m ] = z[ m ]; ID[ sl ][ m ] = id_; T[ sl ][ m ] = 1
gap = T < .5; Hs = nd.gaussian_filter( np.where( gap, H * 0 - p * .16, H ), 1.2, mode='wrap' ); gx = ( np.roll( Hs, -1, 1 ) - np.roll( Hs, 1, 1 ) ) / 2; gy = ( np.roll( Hs, -1, 0 ) - np.roll( Hs, 1, 0 ) ) / 2; L = np.sqrt( gx * gx + gy * gy + 1 ); nx, ny = -gx / L, gy / L
ao = np.clip( 1 + ( Hs - nd.gaussian_filter( Hs, p * .11, mode='wrap' ) ) / ( p * .10 ), .12, 1 ); wear = np.clip( ( Hs - nd.gaussian_filter( Hs, p * .3, mode='wrap' ) ) / ( p * .16 ), 0, 1 )
grain = nd.gaussian_filter( g.normal( 0, 1, ( N, N ) ), 2, mode='wrap' ); grain /= grain.std(); c = np.array( tone )[ ID ] * ( .52 + .20 * wear + .025 * grain ) * ( .45 + .55 * ao ); ru = .46 + np.array( rough )[ ID ] - .14 * wear + .03 * grain
col = np.stack( [ c * 1.0, c * .985, c * .965 ], -1 ); rust = np.clip( nd.gaussian_filter( g.normal( 0, 1, ( N, N ) ), 60, mode='wrap' ) * 60 * 3.5 * .5 - .5, 0, 1 ) * ( 1 - ao ); col = col * ( 1 - .5 * rust[ ..., None ] ) + np.array( ( .20, .11, .06 ) ) * .5 * rust[ ..., None ]
col[ gap ] = ( .035, .030, .026 ); ru[ gap ] = .95; ao[ gap ] *= .5
def out( a, n ): Image.fromarray( ( np.clip( a, 0, 1 ) * 255 ).astype( np.uint8 ) ).resize( ( 1024, 1024 ), Image.BOX ).save( O + n )
srgb = np.where( col < .0031, col * 12.92, 1.055 * np.clip( col, .0031, 9 ) ** ( 1 / 2.4 ) - .055 ); out( srgb, 'mail_c.png' ); out( np.stack( [ nx * .5 + .5, ny * .5 + .5, ru, ao ], -1 ), 'mail_n.png' )
