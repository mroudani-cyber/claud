# fine.py : the unevenness of smooth things: smudges, hairline scratches, dust. b: normal x, y, roughness ( .5 = as is ), a = 1
from fab import *
n = 1024; r = noise( n, 5, 2, 40, 1.3 ) * .5 + noise( n, 6, 20, 200, 1.1 ) * .25; h = noise( n, 7, 1, 10, 1.6 ) * 1.; sx, sy = slope( h, 1. ); k = .010 / max( 1e-9, np.std( sx ) ); sc = scratches( n, 260, 3, ( 20, 260 ), .05, 1 ) ** 1.5; d = ( white( n, 9 ) > .9993 ).astype( f4 ); d = np.clip( blur( d, .8 ) * 6, 0, 1 )
f = np.zeros( ( n, n ), f4 )  # a few finger marks
g = rng( 4 )
for i in range( 26 ):
	x, y = g.random( 2 ) * n; a = g.uniform( 0, 6.28 ); yy, xx = np.mgrid[ 0:n, 0:n ].astype( f4 ); xx = ( xx - x + n / 2 ) % n - n / 2; yy = ( yy - y + n / 2 ) % n - n / 2; u = xx * np.cos( a ) + yy * np.sin( a ); v = -xx * np.sin( a ) + yy * np.cos( a ); w = np.exp( -( ( u / 26 ) ** 4 + ( v / 18 ) ** 4 ) ); f = np.maximum( f, w * ( .55 + .45 * np.sin( np.hypot( u * .9 + 8, v ) * 1.35 + noise( n, 40 + i % 3, 2, 12, 1.5 ) * 1.2 ) ) * g.uniform( .3, 1 ) )
ro = np.clip( .5 + .075 * r + .13 * sc + .30 * d + .20 * f, 0, 1 ); nx = -sx * k + .0; ny = sy * k; cv2.imwrite( OUT + '/fine_b.png', ( np.dstack( [ ro, ny * .5 + .5, nx * .5 + .5, np.ones( ( n, n ) ) ] ) * 255 + .5 ).clip( 0, 255 ).astype( np.uint8 ) ); print( 'fine', ro.mean(), ro.std() )
