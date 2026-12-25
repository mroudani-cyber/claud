# sky.py : what clouds are made of ( after Schneider, Nubis 2015-2023: Perlin-Worley shapes, curls, wisps ), and the two globes of the film.   python3 sky.py noise|earth|moon
import sys, os, numpy as np, cv2; HERE = os.path.dirname( os.path.abspath( __file__ ) ); OUT = HERE + '/../game/sky'; os.makedirs( OUT, exist_ok=True ); f4 = np.float32
def worley( n, c, seed ):  # distance to the nearest of c^3 points, joining at the edges; 1 at a point, 0 far off
	r = np.random.default_rng( seed ); from scipy.spatial import cKDTree; g = np.stack( np.meshgrid( *[ np.arange( c ) ] * 3, indexing='ij' ), -1 ).reshape( -1, 3 ); p = ( g + r.random( g.shape ) ) / c; q = np.stack( np.meshgrid( *[ ( np.arange( n ) + .5 ) / n ] * 3, indexing='ij' ), -1 ).reshape( -1, 3 ); d, _ = cKDTree( p % 1., boxsize=1. ).query( q, workers=2 ); return np.clip( 1 - d.reshape( n, n, n ) * c / 1.05, 0, 1 ).astype( f4 )
def perlin( n, c, seed ):  # gradient noise that joins at the edges
	r = np.random.default_rng( seed ); G = r.normal( size=( c, c, c, 3 ) ); G /= np.linalg.norm( G, axis=-1, keepdims=True ); x = ( np.arange( n ) + .5 ) / n * c; i = x.astype( int ); f = x - i; u = f * f * f * ( f * ( f * 6 - 15 ) + 10 ); out = 0
	for a in ( 0, 1 ):
		for b in ( 0, 1 ):
			for d in ( 0, 1 ): g = G[ np.ix_( ( i + a ) % c, ( i + b ) % c, ( i + d ) % c ) ]; dot = g[ ..., 0 ] * ( f - a )[ :, None, None ] + g[ ..., 1 ] * ( f - b )[ None, :, None ] + g[ ..., 2 ] * ( f - d )[ None, None, : ]; out = out + dot * ( u if a else 1 - u )[ :, None, None ] * ( u if b else 1 - u )[ None, :, None ] * ( u if d else 1 - u )[ None, None, : ]
	return out.astype( f4 )
rm = lambda x, a, b, c, d: c + ( np.clip( x, min( a, b ), max( a, b ) ) - a ) / ( b - a ) * ( d - c )
def noise( n=96 ):
	P = sum( perlin( n, 4 << o, 10 + o ) * .5 ** o for o in range( 4 ) ); P = ( P - P.min() ) / ( P.max() - P.min() ); W = [ worley( n, c, 30 + c ) for c in ( 4, 8, 16, 32 ) ]; w0 = W[ 0 ] * .625 + W[ 1 ] * .25 + W[ 2 ] * .125; w1 = W[ 1 ] * .625 + W[ 2 ] * .25 + W[ 3 ] * .125; w2 = W[ 2 ] * .7 + W[ 3 ] * .3
	pw = np.clip( rm( P, 0, 1, 0, 1 ) * .5 + w0 * .62, 0, 1 ); pw = ( pw - np.percentile( pw, 1 ) ) / ( np.percentile( pw, 99 ) - np.percentile( pw, 1 ) ); wisp = np.abs( sum( perlin( n, 8 << o, 50 + o ) * .5 ** o for o in range( 3 ) ) ); wisp = 1 - np.clip( wisp / np.percentile( wisp, 97 ), 0, 1 )
	a = np.stack( [ pw, w1, w2, wisp ], -1 ); a = ( np.clip( a, 0, 1 ) * 255 + .5 ).astype( np.uint8 ); a_ = [ a ]; f_ = a.astype( np.float32 )
	while len( f_ ) > 1: m_ = len( f_ ) // 2; f_ = f_[ :m_ * 2, :m_ * 2, :m_ * 2 ].reshape( m_, 2, m_, 2, m_, 2, 4 ).mean( ( 1, 3, 5 ) ); a_.append( np.round( f_ ).astype( np.uint8 ) )   # ever smaller, for looking from afar
	open( OUT + '/noise.bin', 'wb' ).write( b''.join( x.tobytes() for x in a_ ) ); print( 'noise', a.shape, a.reshape( -1, 4 ).mean( 0 ) )
def shp( path ):  # polygons and lines of a shape file ( Natural Earth, public domain )
	import zipfile, struct; z = zipfile.ZipFile( path ); b = z.read( [ q for q in z.namelist() if q.endswith( '.shp' ) ][ 0 ] ); o = 100; out = []
	while o < len( b ):
		l = struct.unpack( '>i', b[ o + 4:o + 8 ] )[ 0 ] * 2; r = b[ o + 8:o + 8 + l ]; o += 8 + l; t = struct.unpack( '<i', r[ :4 ] )[ 0 ]
		if t == 1: out.append( np.frombuffer( r[ 4:20 ], '<f8' )[ None ] ); continue
		if t not in ( 3, 5 ): continue
		n, m = struct.unpack( '<ii', r[ 36:44 ] ); i = np.frombuffer( r[ 44:44 + 4 * n ], '<i4' ); p = np.frombuffer( r[ 44 + 4 * n:44 + 4 * n + 16 * m ], '<f8' ).reshape( -1, 2 ); out += [ p[ a:e ] for a, e in zip( i, list( i[ 1: ] ) + [ m ] ) ]
	return out
def dbf( path, want ):
	import zipfile, struct; z = zipfile.ZipFile( path ); b = z.read( [ q for q in z.namelist() if q.endswith( '.dbf' ) ][ 0 ] ); n, h, l = struct.unpack( '<IHH', b[ 4:12 ] ); o = 32; f = {}; at = 1
	while b[ o ] != 13: nm = b[ o:o + 11 ].split( b'\0' )[ 0 ].decode(); f[ nm ] = ( at, b[ o + 16 ] ); at += b[ o + 16 ]; o += 32
	return { w: [ b[ h + i * l + f[ w ][ 0 ]:h + i * l + f[ w ][ 0 ] + f[ w ][ 1 ] ].decode( 'utf8', 'replace' ).strip() for i in range( n ) ] for w in want }
def earth( W=4096 ):  # land from measured coasts, borders, and light where people live
	H = W // 2; g = os.environ[ 'W' ] + '/ref/geo/'; px = lambda p: np.stack( [ ( p[ :, 0 ] + 180 ) / 360 * W, ( 90 - p[ :, 1 ] ) / 180 * H ], 1 ); land = np.zeros( ( H, W ), np.uint8 ); big = [ ( px( p ) * 16 ).round().astype( np.int32 ) for p in shp( g + 'ne_50m_land.zip' ) ]; cv2.fillPoly( land, big, 255, cv2.LINE_AA, 4 ); coast = np.zeros_like( land ); cv2.polylines( coast, big, True, 255, 1, cv2.LINE_AA, 4 ); coast[ :, :2 ] = coast[ :, -2: ] = 0; bord = np.zeros_like( land ); cv2.polylines( bord, [ ( px( p ) * 16 ).round().astype( np.int32 ) for p in shp( g + 'ne_50m_admin_0_boundary_lines_land.zip' ) ], False, 255, 1, cv2.LINE_AA, 4 )
	P = np.concatenate( shp( g + 'ne_10m_populated_places_simple.zip' ) ); d = dbf( g + 'ne_10m_populated_places_simple.zip', [ 'pop_max' ] ); pop = np.array( [ float( x or 0 ) for x in d[ 'pop_max' ] ] )[ :len( P ) ]; q = px( P ); L = np.zeros( ( H, W ), f4 ); r = np.random.default_rng( 3 )
	for ( x, y ), n in zip( q, np.maximum( pop, 3000 ) ):  # a city: a bright middle, suburbs, roads out to the next towns
		R = 2.2 * ( n / 1e6 ) ** .42 + .35; k = int( 60 * ( n / 1e6 ) ** .62 ) + 5; a = r.uniform( 0, 6.283, k ); s = R * np.abs( r.standard_t( 2.2, k ) ).clip( 0, 9 ) * .8; c = 1 / max( .25, np.cos( np.radians( 90 - y / H * 180 ) ) ); xi = ( x + s * np.cos( a ) * c ).astype( int ) % W; yi = np.clip( y + s * np.sin( a ), 0, H - 1 ).astype( int ); np.add.at( L, ( yi, xi ), .10 + .25 * ( n / 1e7 ) ** .3 )
	from scipy.spatial import cKDTree; big_ = pop > 90000; Q = q[ big_ ]; t = cKDTree( Q ); D, J = t.query( Q, k=5 )
	for i in range( len( Q ) ):
		for e, j in zip( D[ i, 1: ], J[ i, 1: ] ):
			if e < 48: m = max( 2, int( e * 1.3 ) ); u = np.linspace( 0, 1, m )[ :, None ]; w = Q[ i ] * ( 1 - u ) + Q[ j ] * u + np.sin( u * np.pi ) * r.normal( 0, e * .06, 2 ); on = r.random( m ) < .55; np.add.at( L, ( np.clip( w[ on, 1 ], 0, H - 1 ).astype( int ), w[ on, 0 ].astype( int ) % W ), .07 )
	L *= land / 255.; L = L * .75 + cv2.GaussianBlur( L, ( 0, 0 ), 1.3 ) * .8 + cv2.GaussianBlur( L, ( 0, 0 ), 5 ) * .35; L = 1 - np.exp( -L * 1.5 ); cv2.imwrite( OUT + '/earth.png', np.stack( [ bord, np.maximum( land // 2, 0 ) + coast // 2, ( L * 255 ).astype( np.uint8 ) ], -1 ) ); print( 'earth', L.mean() )  # r light, g land + coast, b borders
def moon( W=4096 ):  # heights measured by the laser on LRO, brightness by its camera ( NASA, public domain ); the smallest craters are ours
	g = os.environ[ 'W' ] + '/ref/geo/'; H = W // 2; h = cv2.imread( g + 'ldem_16_uint.tif', -1 ).astype( f4 ) * .5 - 10000; h = cv2.resize( h, ( W, H ), interpolation=cv2.INTER_AREA ); c = cv2.imread( g + ( 'lroc_color_4k.tif' if os.path.getsize( g + 'lroc_color_4k.tif' ) > 1e6 else 'lroc_color_2k.jpg' ), -1 ).astype( f4 ); c = c[ ..., :3 ].mean( -1 ) if c.ndim == 3 else c; c = cv2.resize( c, ( W, H ), interpolation=cv2.INTER_AREA ); c /= np.percentile( c, 99.7 ); r = np.random.default_rng( 9 ); lat = ( .5 - ( np.arange( H ) + .5 ) / H ) * np.pi; cl = np.maximum( np.cos( lat ), .05 ); km = 2 * np.pi * 1737.4 / W
	n = 60000; y = np.arccos( 1 - 2 * r.random( n ) ) / np.pi * H; x = r.random( n ) * W; R = np.minimum( 1.1 * ( 1 - r.random( n ) ) ** ( -1 / 2.1 ), 7. )
	for a, b, q in zip( x, y, R ):
		k = cl[ min( H - 1, int( b ) ) ]; rx = int( q * 1.9 / k ) + 1; ry = int( q * 1.9 ) + 1
		if rx > 60: continue
		yy = np.arange( max( 0, int( b ) - ry ), min( H, int( b ) + ry + 1 ) ); xx = np.arange( int( a ) - rx, int( a ) + rx + 1 ); d = np.hypot( ( xx[ None ] + .5 - a ) * k, yy[ :, None ] + .5 - b ) / q; z = np.where( d < 1, d * d * 1.25 - 1, .25 * np.exp( -( d - 1 ) * 4.5 ) ) * ( d < 1.9 ); h[ np.ix_( yy, xx % W ) ] += z * q * km * 1000 * .13
	gx = ( np.roll( h, -1, 1 ) - np.roll( h, 1, 1 ) ) / ( 2 * km * 1000 * cl[ :, None ] ); gy = np.gradient( h, axis=0 ) / ( km * 1000 ); e = lambda v: np.clip( v * .9 + .5, 0, 1 ) * 255; cv2.imwrite( OUT + '/moon.png', np.dstack( [ np.clip( c, 0, 1 ) * 255, e( gy ), e( gx ) ] ).astype( np.uint8 ) ); hh = ( h - h.min() ) / ( h.max() - h.min() ); cv2.imwrite( OUT + '/moonh.png', ( cv2.resize( hh, ( W // 2, H // 2 ), interpolation=cv2.INTER_AREA ) * 65535 ).astype( np.uint16 ) ); print( 'moon', h.min(), h.max() )  # r slope east, g slope south, b brightness
if __name__ == '__main__': [ globals()[ a ]() for a in sys.argv[ 1: ] ]
