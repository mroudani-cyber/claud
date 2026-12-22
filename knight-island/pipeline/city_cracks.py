# How twenty winters broke the streets: one seamless map, 40.96 m wide, a point every centimetre. The street, its relief and every blade of grass read the same map, so weeds stand in the cracks and not beside them.
#   python3 city_cracks.py <out folder>     x: how near a crack (1 in it, 0 at 12 cm) y: tone of the plate or patch m: where soil gathers first / how high the surface stands
import sys, math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
N, M = 4096, 40.96; OUT = sys.argv[ 1 ]; R = np.random.default_rng( 11 )
def fbm( beta, lo=0, hi=9999, seed=0 ):  # seamless noise with chosen grain, made at a quarter of the size
	n = N // 4; r = np.random.default_rng( seed ); f = np.fft.fftfreq( n ) * n; k = np.hypot( *np.meshgrid( f, f ) ); a = np.where( ( k > lo ) & ( k < hi ), np.maximum( k, 1 ) ** -beta, 0 ); v = np.fft.ifft2( np.fft.fft2( r.normal( size=( n, n ) ) ) * a ).real; v = ( v - v.mean() ) / v.std(); return nd.zoom( np.pad( v, 4, 'wrap' ), 4, order=1 )[ 16:-16, 16:-16 ].astype( np.float32 )
flat = lambda v: ( np.argsort( np.argsort( v[ ::4, ::4 ].ravel() ) ).reshape( N // 4, N // 4 ) / ( N // 4 ) ** 2 ).astype( np.float32 ).repeat( 4, 0 ).repeat( 4, 1 )  # even spread 0..1
im = Image.new( 'L', ( N, N ), 0 ); D = ImageDraw.Draw( im ); used = np.zeros( ( 512, 512 ), bool ); px = N / M
def draw( P, w ):
	for ( a, b ), q in zip( zip( P[ :-1 ], P[ 1: ] ), w ):
		for ox in ( -N, 0, N ):
			for oy in ( -N, 0, N ):
				if -99 < a[ 0 ] + ox < N + 99 and -99 < a[ 1 ] + oy < N + 99: D.line( ( a[ 0 ] + ox, a[ 1 ] + oy, b[ 0 ] + ox, b[ 1 ] + oy ), fill=255, width=max( 1, int( q ) ) )
def walk( x, y, a, length, w, depth ):  # a crack looks for its way: straight on the whole, jagged in detail, branching, ending where it meets another
	P, W, a0, st, own = [ ( x, y ) ], [], a, 5., set(); n = int( length * px / st )
	for i in range( n ):
		a0 += R.normal( 0, .035 ); a = a0 + .62 * ( a - a0 ) + R.normal( 0, .38 ); x += math.cos( a ) * st; y += math.sin( a ) * st; P.append( ( x, y ) ); W.append( w * ( .45 + .55 * ( 1 - i / n ) ) * R.uniform( .5, 1.4 ) ); c = ( int( y / 8 ) % 512, int( x / 8 ) % 512 )
		if used[ c ] and c not in own and i > 6: break
		own.add( c ); own.add( ( ( c[ 0 ] + 1 ) % 512, c[ 1 ] ) ); own.add( ( c[ 0 ], ( c[ 1 ] + 1 ) % 512 ) )
		if depth and R.random() < .012: walk( x, y, a0 + R.choice( ( -1, 1 ) ) * R.uniform( .6, 1.5 ), length * R.uniform( .2, .5 ), w * .6, depth - 1 )
	for c in own: used[ c ] = True
	draw( P, W )
# joints cut through the road for pipes and cables, patched with newer asphalt
tone = Image.new( 'L', ( N, N ), 0 ); TD = ImageDraw.Draw( tone ); rects = []
for i in range( 9 ):
	w, h = ( R.uniform( .8, 1.6 ), R.uniform( 3, 9 ) ) if i % 3 else ( R.uniform( 1.5, 3 ), R.uniform( 1.5, 3 ) ); x, y = R.uniform( 0, M, 2 )
	if i % 2: w, h = h, w
	q = [ ( x * px, y * px ), ( ( x + w ) * px, y * px + 3 ), ( ( x + w ) * px - 3, ( y + h ) * px ), ( x * px + 2, ( y + h ) * px ) ]; rects.append( q )
	for ox in ( -N, 0, N ):
		for oy in ( -N, 0, N ): TD.polygon( [ ( a + ox, b + oy ) for a, b in q ], fill=int( R.uniform( 90, 255 ) ) )
	for a, b in zip( q, q[ 1: ] + q[ :1 ] ): draw( [ ( a[ 0 ] + ( b[ 0 ] - a[ 0 ] ) * t + R.normal( 0, .8 ), a[ 1 ] + ( b[ 1 ] - a[ 1 ] ) * t + R.normal( 0, .8 ) ) for t in np.linspace( 0, 1, 40 ) ], [ 2 ] * 39 )
for i in range( 34 ): walk( R.uniform( 0, N ), R.uniform( 0, N ), R.choice( ( 0, math.pi / 2, .8 ) ) + R.normal( 0, .25 ), R.uniform( 6, 26 ), R.uniform( 2, 5.5 ), 2 )
for i in range( 60 ): walk( R.uniform( 0, N ), R.uniform( 0, N ), R.uniform( 0, 6.28 ), R.uniform( 1, 6 ), R.uniform( 1, 2.6 ), 1 )
lines = np.asarray( im ) > 0; ridge = fbm( 1.6, 2, 40, 1 ); zone = np.clip( ( flat( ridge + .8 * nd.zoom( np.pad( nd.gaussian_filter( lines[ ::8, ::8 ].astype( np.float32 ), 14, mode='wrap' ), 1, 'wrap' ), 8, order=1 )[ 8:-8, 8:-8 ] * 30 ) - .74 ) / .05, 0, 1 )  # crocodile skin where the ground gave way
wx, wy = fbm( 1.3, 8, 400, 2 ), fbm( 1.3, 8, 400, 3 ); yy, xx = np.mgrid[ 0:N:2, 0:N:2 ].astype( np.float32 ); C = R.uniform( 0, M, ( 9000, 2 ) ); T = cKDTree( C, boxsize=M ); Q = np.stack( ( ( xx / px + wx[ ::2, ::2 ] * .055 ) % M, ( yy / px + wy[ ::2, ::2 ] * .055 ) % M ), -1 ); Q[ Q >= M ] = 0; d, idx = T.query( Q.reshape( -1, 2 ), 2, workers=4 ); near = ( d[ :, 1 ] - d[ :, 0 ] ).reshape( N // 2, N // 2 ).repeat( 2, 0 ).repeat( 2, 1 ); cell = R.random( len( C ) )[ idx[ :, 0 ] ].reshape( N // 2, N // 2 ).repeat( 2, 0 ).repeat( 2, 1 )
wide = .5 + .5 * flat( fbm( 1.4, 1, 60, 4 ) ); croc = ( near < .022 * wide ) & ( zone > .5 ); allc = lines | croc; pad = 64
dist = nd.distance_transform_edt( ~np.pad( allc, pad, 'wrap' ) )[ pad:-pad, pad:-pad ].astype( np.float32 ) / px; crumb = fbm( .9, 60, 500, 5 )
close = np.clip( 1 - ( dist + crumb * .006 * ( dist > 0 ) ) / .12, 0, 1 )
lab, k = nd.label( ~allc[ ::4, ::4 ] ); shade = R.uniform( .35, .75, k + 1 )[ lab ].repeat( 4, 0 ).repeat( 4, 1 ); shade[ allc ] = .4; shade = shade * .5 + .25 + .5 * ( zone * ( cell - .5 ) ) * .6; pat = np.asarray( tone ) / 255.; shade = np.where( pat > 0, .06 + pat * .22, np.clip( shade, .30, 1 ) )
dens = nd.gaussian_filter( ( close[ ::4, ::4 ] > .55 ).astype( np.float32 ), 7, mode='wrap' ); dens = dens.repeat( 4, 0 ).repeat( 4, 1 ); soil = flat( nd.gaussian_filter( fbm( 1.35, 1, 300, 6 ), 1.5, mode='wrap' ) + dens / dens.std() * .75 + zone * .7 )
pit = np.clip( ( flat( fbm( 1.9, 3, 60, 7 ) + zone * 1.1 ) - .955 ) / .03, 0, 1 ); high = np.clip( .72 + zone * ( cell - .5 ) * .30 + crumb * .012 - close ** 3 * .45 - nd.gaussian_filter( pit, 3 ) * .45 + ( pat > 0 ) * .05, 0, 1 )
q = lambda a: Image.fromarray( ( np.clip( a, 0, 1 ) * 255 + .5 ).astype( np.uint8 ) ); q( close ).save( OUT + '/crack_x.scan', 'webp', quality=80, method=4 ); q( shade ).save( OUT + '/crack_y.scan', 'webp', quality=70, method=4 ); q( np.concatenate( ( soil[ ::2, ::2 ], high[ ::2, ::2 ] ), 0 ) ).save( OUT + '/crack_m.scan', 'webp', quality=85, method=4 )
if len( sys.argv ) > 2: Image.fromarray( np.hstack( [ ( np.clip( a[ :2048:2, :2048:2 ], 0, 1 ) * 255 ).astype( np.uint8 ) for a in ( close, shade, soil, high ) ] ) ).save( sys.argv[ 2 ] )
