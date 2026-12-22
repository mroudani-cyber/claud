# The city, second part: walls, roofs, cornices, holes torn by shells, fallen houses, two towers that lean on their neighbours, rubble, craters.
#   python3 city_mesh.py <data folder>
import sys, os, json, pickle, math, zlib, struct, time, numpy as np
from PIL import Image, ImageDraw
import mapbox_earcut as earcut
from scipy import ndimage as nd
from shapely.geometry import Polygon, box
D = sys.argv[ 1 ]; OUT = os.path.dirname( os.path.abspath( __file__ ) ) + '/../game/city'; T0 = time.time()
def say( *a ): print( f'{ time.time() - T0:5.1f}', *a, flush=True )
X0, Z0, W, H, GZ = -1060, -2200, 2048, 2304, -1050.; BRICK, TOWER, OFFICE, GLASS, FLATS, LOW, CIVIC, WORKS = range( 8 )
FRONT, YARD, BLANK, ROOF, TORN, ROOM, FLOOR, TRIM = range( 8 )
NB = pickle.load( open( f'{ D }/nb.pkl', 'rb' ) )[ 'NB' ]; M = np.load( f'{ D }/maps.npz' ); y, kerb, land, tall, own, n9, n3, n40 = ( M[ k ].copy() for k in ( 'y', 'kerb', 'land', 'tall', 'own', 'n9', 'n3', 'n40' ) ); rng = np.random.default_rng( 11 )
at2 = lambda a, x, z: a[ np.clip( ( ( np.asarray( z ) - Z0 ) * 2 ).astype( int ), 0, H * 2 - 1 ), np.clip( ( ( np.asarray( x ) - X0 ) * 2 ).astype( int ), 0, W * 2 - 1 ) ]
at1 = lambda a, x, z: a[ np.clip( ( np.asarray( z ) - Z0 ).astype( int ), 0, H - 1 ), np.clip( ( np.asarray( x ) - X0 ).astype( int ), 0, W - 1 ) ]
_N = np.random.default_rng( 5 ).random( ( 32, 32, 32 ) ).astype( np.float32 )
def noise( p, s ): p = np.asarray( p, float ) / s; return nd.map_coordinates( _N, p.reshape( -1, 3 ).T, order=1, mode='grid-wrap' ).reshape( p.shape[ :-1 ] ) * 2. - 1.
quiet = lambda x, z: -640 < x < -380 and -1360 < z < -1050   # the memorial ground is left in peace
zz, xx = np.mgrid[ 0:H, 0:W ]; wx, wz = ( xx + X0 + .5 ).astype( np.float32 ), ( zz + Z0 + .5 ).astype( np.float32 ); rubble = np.zeros( ( H, W ), np.float32 )
def patch( cx, cz, r ): a, b, c, d = int( max( 0, cz - Z0 - r ) ), int( min( H, cz - Z0 + r + 1 ) ), int( max( 0, cx - X0 - r ) ), int( min( W, cx - X0 + r + 1 ) ); return slice( a, b ), slice( c, d )
# ---- who fell, who leans, who was hit
def far( L, c, d ): return all( ( c[ 0 ] - p[ 0 ] ) ** 2 + ( c[ 1 ] - p[ 1 ] ) ** 2 > d * d for p in L )
area = [ sum( Polygon( q[ 1 ][ :, :2 ] ).area for q in b[ 'Q' ] if q[ 0 ] == 'G' and len( q[ 1 ] ) > 2 ) for b in NB ]; roadnear = lambda b, d: at1( kerb, *np.array( [ ( b[ 'c' ][ 0 ] + math.cos( a ) * r, b[ 'c' ][ 1 ] + math.sin( a ) * r ) for a in np.arange( 0, 6.3, .4 ) for r in ( 8, 16, d ) ] ).T ).min() < -1
order = rng.permutation( len( NB ) ); fallen, holes, lean = [], {}, {}; F = []
for i in order:
	b = NB[ i ]; x, z = b[ 'c' ]
	if b[ 'h' ] < 60 or b[ 's' ] == CIVIC or area[ i ] > 2600 or area[ i ] < 350 or quiet( x, z ) or not far( [ NB[ j ][ 'c' ] for j in lean ], ( x, z ), 350 ) or len( lean ) >= 4 or b[ 'y0' ] < .2: continue
	for a in rng.permutation( 24 ) * math.pi / 12:
		d = np.arange( 0, 90, .5 ); px, pz = x + math.cos( a ) * d, z + math.sin( a ) * d; o = at2( own, px, pz ); t = at2( tall, px, pz ); e = np.argmax( o != i ); w = np.argmax( ( o != i ) & ( o >= 0 ) & ( t > b[ 'y0' ] + b[ 'h' ] * .36 ) & ( d > d[ e ] ) )
		if w == 0: continue
		gap = d[ w ] - d[ e ]; h = min( t[ w ] - b[ 'y0' ], b[ 'h' ] * .9 )
		if gap < 9 or not ( 7 < math.degrees( math.atan2( gap, h ) ) < 15 ): continue
		if at1( kerb, x + math.cos( a ) * ( d[ e ] + gap / 2 ), z + math.sin( a ) * ( d[ e ] + gap / 2 ) ) > 0: continue
		lean[ i ] = ( a, math.atan2( gap + .8, h ), d[ e ] ); break
say( 'leaning', [ ( NB[ i ][ 'c' ], round( NB[ i ][ 'h' ] ), round( math.degrees( v[ 1 ] ), 1 ) ) for i, v in lean.items() ] )
for i in order:
	b = NB[ i ]; c = b[ 'c' ]
	if i in lean or not 11 < b[ 'h' ] < 90 or b[ 's' ] == CIVIC or area[ i ] < 160 or area[ i ] > 3500 or quiet( *c ) or not far( F, c, 165 ) or not far( [ NB[ j ][ 'c' ] for j in lean ], c, 90 ) or not roadnear( b, 24 ): continue
	F.append( c ); fallen.append( i )
say( 'fallen', len( fallen ) ); hit = []
cr = []   # craters: x, z, radius
for _ in range( 6000 ):
	x, z = rng.uniform( X0 + 60, X0 + W - 60 ), rng.uniform( -2090, -120 )
	if at1( kerb, x, z ) < -2.5 and at1( land, x, z ) and at1( y, x, z ) > .4 and far( [ c[ :2 ] for c in cr ], ( x, z ), 150 ) and not quiet( x, z ) and len( cr ) < 34: cr.append( ( x, z, rng.uniform( 4., 9.5 ) ) )
for x, z, r in cr:
	s = patch( x, z, r * 3 ); d = np.hypot( wx[ s ] - x, wz[ s ] - z ) / r * ( 1 + n3[ s ] * .05 + n9[ s ] * .06 ); y[ s ] += np.where( d < 1, -r * .34 * ( 1 - d * d ) ** .8, 0 ) + r * .09 * np.exp( -( ( d - 1.12 ) / .22 ) ** 2 ); rubble[ s ] = np.maximum( rubble[ s ], np.clip( 1.9 - d, 0, 1 ) ); kerb[ s ] = np.where( d < 1.25, np.minimum( kerb[ s ], -.6 ), kerb[ s ] )
# a street that fell into the tunnel under it: Church Street, 90 metres of it stand open and full of water
tr = [ ( -262., -1330. ), ( -258., -1236. ) ]; a, b_ = np.array( tr[ 0 ] ), np.array( tr[ 1 ] ); s = patch( -260, -1283, 70 ); t = np.clip( ( ( wx[ s ] - a[ 0 ] ) * ( b_ - a )[ 0 ] + ( wz[ s ] - a[ 1 ] ) * ( b_ - a )[ 1 ] ) / ( ( b_ - a ) ** 2 ).sum(), 0, 1 ); d = np.hypot( wx[ s ] - a[ 0 ] - t * ( b_ - a )[ 0 ], wz[ s ] - a[ 1 ] - t * ( b_ - a )[ 1 ] ) + n3[ s ] * .7
k = np.clip( ( 6.2 - d ) / 1.6, 0, 1 ); y[ s ] = y[ s ] * ( 1 - k ) + ( -2.4 + n3[ s ] * .35 ) * k; rubble[ s ] = np.maximum( rubble[ s ], np.clip( ( 9. - d ) / 3., 0, 1 ) ); kerb[ s ] = np.where( d < 7.5, np.minimum( kerb[ s ], -.6 ), kerb[ s ] )
for i in fallen + list( lean ):
	b = NB[ i ]; x, z = b[ 'c' ]; hgt = min( 8.5, 1.8 + b[ 'h' ] * .10 ) if i in fallen else 3.5; r = 60; s = patch( x, z, r ); im = Image.new( 'L', ( s[ 1 ].stop - s[ 1 ].start, s[ 0 ].stop - s[ 0 ].start ), 0 )
	for q in b[ 'Q' ]:
		if q[ 0 ] == 'G': ImageDraw.Draw( im ).polygon( list( zip( q[ 1 ][ :, 0 ] - X0 - s[ 1 ].start, q[ 1 ][ :, 1 ] - Z0 - s[ 0 ].start ) ), fill=255 )
	f = np.asarray( im ) > 0; other = ( own[ ::2, ::2 ][ s ] >= 0 ) & ~f; m = np.where( f, nd.distance_transform_edt( f ), -nd.distance_transform_edt( ~f ) ); m = np.where( nd.binary_dilation( other, iterations=1 ), np.minimum( m, -3. ), m ) if i in fallen else m
	k = np.clip( ( m + 11. ) / 17., 0, 1 ); k = k * k * ( 3 - 2 * k ); add = hgt * k * ( 1 + .22 * n9[ s ] ) + k * n3[ s ] * .34; y[ s ] += np.where( k > 0, np.maximum( add, 0 ), 0 ); rubble[ s ] = np.maximum( rubble[ s ], np.clip( k * 3., 0, 1 ) ); kerb[ s ] = np.where( ( k > .05 ) & ( k < .35 ), kerb[ s ], kerb[ s ] )
# ---- where everything goes
class Tile:
	def __init__( s ): s.v, s.i, s.n, s.hard = [], [], 0, []
	def add( s, p, nrm, uv, uv2, tri, solid=True ):  # points, one normal or many, wall metres, ( length, id + kind ), triangles
		p = np.asarray( p, np.float32 ); tri = np.asarray( tri, np.int64 ).reshape( -1, 3 ); k = len( p ); nrm = np.broadcast_to( np.asarray( nrm, np.float32 ), ( k, 3 ) )
		if not len( tri ): return
		a, b, c = p[ tri[ :, 0 ] ], p[ tri[ :, 1 ] ], p[ tri[ :, 2 ] ]; f = np.einsum( 'ij,ij->i', np.cross( b - a, c - a ), nrm[ tri[ :, 0 ] ] ) > 0; tri = np.where( f[ :, None ], tri[ :, ( 0, 2, 1 ) ], tri )
		s.v.append( np.concatenate( ( p, nrm, np.broadcast_to( np.asarray( uv, np.float32 ), ( k, 2 ) ), np.broadcast_to( np.asarray( uv2, np.float32 ), ( k, 2 ) ) ), 1 ) ); s.i.append( tri + s.n ); s.n += k
		if solid: s.hard.append( p[ tri ] )
tiles = {}; TS = 128
def tile( c ): return tiles.setdefault( ( int( ( c[ 0 ] - X0 ) // TS ), int( ( c[ 1 ] - Z0 ) // TS ) ), Tile() )
G = lambda p: np.stack( ( p[ :, 0 ], p[ :, 2 ], p[ :, 1 ] ), 1 )   # x, z, height -> x, height, z
def tri2( pts, holes=() ):
	r = [ len( pts ) ]; a = [ pts ]
	for h in holes: a.append( h ); r.append( r[ -1 ] + len( h ) )
	a = np.concatenate( a ).astype( np.float64 ); return a, earcut.triangulate_float64( a, np.array( r, np.uint32 ) ).reshape( -1, 3 )
def rects( m ):  # few big rectangles instead of many cells: r0, r1, c0, c1
	out = []; open_ = {}
	for r in range( m.shape[ 0 ] + 1 ):
		row = m[ r ] if r < m.shape[ 0 ] else np.zeros( m.shape[ 1 ], bool ); e = np.flatnonzero( np.diff( np.concatenate( ( [ 0 ], row.astype( np.int8 ), [ 0 ] ) ) ) ); now = { ( int( a ), int( b ) ) for a, b in zip( e[ ::2 ], e[ 1::2 ] ) }
		for k in [ k for k in open_ if k not in now ]: out.append( ( open_.pop( k ), r, *k ) )
		for k in now: open_.setdefault( k, r )
	return out
QT = np.array( ( ( 0, 1, 2 ), ( 0, 2, 3 ) ) )
def quads( T, O, eu, ev, R, nrm, uv0, uv2, solid=True ):  # R: u0 u1 v0 v1 in metres on the plane O + u eu + v ev
	R = np.asarray( R, float ).reshape( -1, 4 )
	if not len( R ): return
	uv = np.stack( ( R[ :, ( 0, 1, 1, 0 ) ], R[ :, ( 2, 2, 3, 3 ) ] ), 2 ).reshape( -1, 2 ); T.add( np.asarray( O ) + uv[ :, :1 ] * eu + uv[ :, 1: ] * ev, nrm, uv + uv0, uv2, ( QT[ None ] + np.arange( len( R ) )[ :, None, None ] * 4 ).reshape( -1, 3 ), solid )
def box_( T, c, sx, sy, sz, R, id_, kind, solid=True ):  # a block lying anywhere
	for ax in range( 3 ):
		for sg in ( -1, 1 ):
			n = np.zeros( 3 ); n[ ax ] = sg; u = np.roll( np.array( ( 1., 0, 0 ) ), ( ax + 1 ) % 3 ); v = np.cross( n, u ); h = np.array( ( sx, sy, sz ) ) / 2; e = np.array( [ n * h + a * u * h + b * v * h for a, b in ( ( -1, -1 ), ( 1, -1 ), ( 1, 1 ), ( -1, 1 ) ) ] ); T.add( c + e @ R.T, R @ n, np.array( ( ( 0, 0 ), ( 1, 0 ), ( 1, 1 ), ( 0, 1 ) ) ) * 2., ( 0, id_ + 4096 * kind ), QT, solid )
def spin( r, tilt ): a, b, c = r.uniform( 0, 6.28 ), r.normal( 0, tilt ), r.normal( 0, tilt ); ca, sa, cb, sb, cc, sc = math.cos( a ), math.sin( a ), math.cos( b ), math.sin( b ), math.cos( c ), math.sin( c ); return np.array( ( ( ca, 0, sa ), ( 0, 1, 0 ), ( -sa, 0, ca ) ) ) @ np.array( ( ( 1, 0, 0 ), ( 0, cb, -sb ), ( 0, sb, cb ) ) ) @ np.array( ( ( cc, -sc, 0 ), ( sc, cc, 0 ), ( 0, 0, 1 ) ) )
# a wall with pieces missing: cells of a wall .4 thick, its broken edge drawn
CU, CV, TH = .5, .4, .42
def torn( T, O, eu, n, poly_uv, L, v0, id_, kind, gone, area_ ):
	u0, v0_, u1, v1 = area_; nu, nv = max( 1, round( ( u1 - u0 ) / CU ) ), max( 1, round( ( v1 - v0_ ) / CV ) ); du, dv = ( u1 - u0 ) / nu, ( v1 - v0_ ) / nv; up = np.array( ( 0, 1., 0 ) )
	im = Image.new( 'L', ( nu, nv ), 0 ); ImageDraw.Draw( im ).polygon( [ ( ( a - u0 ) / du - .5, ( b - v0_ ) / dv - .5 ) for a, b in poly_uv ], fill=1 ); m = np.asarray( im ) > 0
	if m.mean() > .97: m = np.ones_like( m )
	uu, vv = np.meshgrid( u0 + ( np.arange( nu ) + .5 ) * du, v0_ + ( np.arange( nv ) + .5 ) * dv ); p = O + uu[ ..., None ] * eu + vv[ ..., None ] * up; s = m & ~gone( p ); s = nd.binary_opening( s, iterations=1 ) | ( s & nd.binary_erosion( m, iterations=1 ) & nd.binary_dilation( nd.binary_opening( s, iterations=1 ), iterations=1 ) )
	R = [ ( u0 + c0 * du, u0 + c1 * du, v0_ + r0 * dv, v0_ + r1 * dv ) for r0, r1, c0, c1 in rects( s ) ]; quads( T, O, eu, up, R, n, ( 0, v0 ), ( L, id_ + 4096 * kind ) ); quads( T, O - n * TH, eu, up, R, -n, ( 0, v0 ), ( L, id_ + 4096 * ROOM ) )
	hole = m & ~s; e2 = ( 0, id_ + 4096 * TORN ); pad = np.pad( hole, 1 ); q = np.pad( s, 1 )
	for sh, ax in ( ( 1, 1 ), ( -1, 1 ), ( 1, 0 ), ( -1, 0 ) ):
		k = q & np.roll( pad, sh, ax ); k = k[ 1:-1, 1:-1 ]   # solid here, open on the side sh points from
		if ax == 1:
			R = [ ( -TH, 0, v0_ + r0 * dv, v0_ + r1 * dv, c ) for r0, r1, c0, c1 in rects( k ) for c in range( c0, c1 ) ]
			for a, b, c, d, ci in R: x = u0 + ( ci + ( 0 if sh == 1 else 1 ) ) * du; quads( T, O + eu * x, n, up, ( a, b, c, d ), -eu * sh, ( 0, 0 ), e2, False )
		else:
			for r0, r1, c0, c1 in rects( k.T ):
				for ci in range( c0, c1 ): y_ = v0_ + ( ci + ( 0 if sh == 1 else 1 ) ) * dv; quads( T, O + up * y_, eu, n, ( u0 + r0 * du, u0 + r1 * du, -TH, 0 ), np.array( ( 0, -sh, 0. ) ), ( 0, 0 ), e2, False )
# what stands behind a hole: floors, ceilings, posts, the walls of the rooms further in
def insides( T, b, id_, gone, cx, cz, rad, y0, y1, r ):
	s = .8; n = int( rad * 2 / s ); gx, gz = np.meshgrid( cx - rad + ( np.arange( n ) + .5 ) * s, cz - rad + ( np.arange( n ) + .5 ) * s ); d = np.hypot( gx - cx, gz - cz ); f = ( at2( own, gx, gz ) == id_ ) & ( d < rad ); ft_ = ( at2( own, gx, gz ) == id_ ) & ( at2( tall, gx, gz ) > y0 + 2 ); fe = nd.binary_erosion( ft_, iterations=1, border_value=1 )
	k0 = max( 0, math.floor( ( y0 - b[ 'y0' ] - b[ 'gr' ] ) / b[ 'fl' ] ) ); k1 = min( b[ 'n' ], math.ceil( ( y1 - b[ 'y0' ] - b[ 'gr' ] ) / b[ 'fl' ] ) ); X, Y, Z = np.eye( 3 ); O = np.array( ( cx - rad, 0, cz - rad ) ); X1 = np.array( ( 1., 0, 0 ) ); Z1 = np.array( ( 0, 0, 1. ) ); f0 = f & fe
	for k in range( k0, k1 + 1 ):
		yf = b[ 'y0' ] + b[ 'gr' ] + k * b[ 'fl' ]; top = at2( tall, gx, gz ) >= yf - .5; p = np.stack( ( gx, np.full_like( gx, yf ), gz ), 2 ); s0 = f0 & top & ~gone( p, 1.0 + .25 * noise( p, 4. ) )
		R = [ ( c0 * s, c1 * s, r0 * s, r1 * s ) for r0, r1, c0, c1 in rects( s0 ) ]; quads( T, O + Y * yf, X1, Z1, R, Y, ( cx, cz ), ( 0, id_ + 4096 * FLOOR ) ); quads( T, O + Y * ( yf - .32 ), X1, Z1, R, -Y, ( cx, cz ), ( 0, id_ + 4096 * ROOM ) )
		o = f0 & top & ~s0; q = np.pad( s0, 1 ); pp = np.pad( o, 1 )
		for sh, ax in ( ( 1, 1 ), ( -1, 1 ), ( 1, 0 ), ( -1, 0 ) ):
			kk = ( q & np.roll( pp, sh, ax ) )[ 1:-1, 1:-1 ]; idx = np.argwhere( kk )
			for rr, cc in idx:
				if ax == 1: quads( T, O + X1 * ( cc + ( sh == -1 ) ) * s + Y * yf, Z1, Y, ( rr * s, rr * s + s, -.32, 0 ), -X1 * sh, ( 0, 0 ), ( 0, id_ + 4096 * TORN ), False )
				else: quads( T, O + Z1 * ( rr + ( sh == -1 ) ) * s + Y * yf, X1, Y, ( cc * s, cc * s + s, -.32, 0 ), -Z1 * sh, ( 0, 0 ), ( 0, id_ + 4096 * TORN ), False )
				if r.random() < .22:  # bars that stick out of the broken floor
					l = r.uniform( .3, 1.3 ); w = .022; dd = ( -X1 if ax == 1 else -Z1 ) * sh; a = np.array( ( gx[ rr, cc ], yf - .16, gz[ rr, cc ] ) ) + dd * s * .5; sd = np.array( ( dd[ 2 ], 0, dd[ 0 ] ) ); e = a + dd * l + sd * r.normal( 0, .15 ) - Y * r.uniform( .0, .55 ) * l
					for q_, nn in ( ( sd, Y ), ( Y, sd ) ): T.add( np.array( ( a - q_ * w, a + q_ * w, e + q_ * w, e - q_ * w ) ), nn, ( 0, 0 ), ( 1, id_ + 4096 * TORN ), np.concatenate( ( QT, QT[ :, ::-1 ] ) ), False ) if False else T.v.append( np.concatenate( ( np.array( ( a - q_ * w, a + q_ * w, e + q_ * w, e - q_ * w ) ), np.broadcast_to( nn, ( 4, 3 ) ), np.zeros( ( 4, 2 ) ), np.broadcast_to( ( 1., id_ + 4096. * TORN ), ( 4, 2 ) ) ), 1 ).astype( np.float32 ) ) or T.i.append( np.array( ( ( 0, 1, 2 ), ( 0, 2, 3 ), ( 2, 1, 0 ), ( 3, 2, 0 ) ) ) + T.n ) or setattr( T, 'n', T.n + 4 )
		if k == k1: break
		reg = f0 & top; q = np.pad( reg, 1 ); inn = np.pad( ft_ & ~reg & nd.binary_erosion( ft_, iterations=2, border_value=1 ), 1 ); h = b[ 'fl' ] - .32
		for sh, ax in ( ( 1, 1 ), ( -1, 1 ), ( 1, 0 ), ( -1, 0 ) ):
			kk = ( q & np.roll( inn, sh, ax ) )[ 1:-1, 1:-1 ]
			for r0, r1, c0, c1 in rects( kk if ax == 0 else kk.T ):
				for l in range( r0, r1 ):
					at = ( l + ( sh == -1 ) ) * s
					if ax == 1: quads( T, O + X1 * at + Y * yf, Z1, Y, ( c0 * s, c1 * s, 0, h ), X1 * sh, ( 0, k * 7.3 ), ( ( c1 - c0 ) * s, id_ + 4096 * ROOM ) )
					else: quads( T, O + Z1 * at + Y * yf, X1, Y, ( c0 * s, c1 * s, 0, h ), Z1 * sh, ( 0, k * 7.3 ), ( ( c1 - c0 ) * s, id_ + 4096 * ROOM ) )
		for ix in range( 3, n, 7 ):
			for iz in range( 3, n, 7 ):
				if s0[ iz, ix ]: box_( T, np.array( ( gx[ iz, ix ], yf + h / 2, gz[ iz, ix ] ) ), .5, h, .5, np.eye( 3 ), id_, TORN )
# mouldings: a profile run along the top of a wall
CORN = { BRICK: [ ( 0, -1.0 ), ( .10, -.95 ), ( .12, -.62 ), ( .34, -.50 ), ( .38, -.22 ), ( .78, -.10 ), ( .82, .08 ), ( 0, .22 ) ], LOW: [ ( 0, -.7 ), ( .08, -.66 ), ( .10, -.42 ), ( .30, -.30 ), ( .50, -.10 ), ( .52, .06 ), ( 0, .16 ) ], TOWER: [ ( 0, -1.2 ), ( .14, -1.1 ), ( .18, -.6 ), ( .5, -.4 ), ( .58, .0 ), ( 0, .2 ) ], CIVIC: [ ( 0, -1.5 ), ( .16, -1.4 ), ( .18, -.8 ), ( .55, -.6 ), ( .6, -.3 ), ( 1.05, -.1 ), ( 1.1, .15 ), ( 0, .35 ) ], WORKS: [ ( 0, -.3 ), ( .08, -.28 ), ( .1, 0 ), ( 0, .05 ) ] }
BAND = [ ( 0, -.35 ), ( .09, -.31 ), ( .11, -.12 ), ( .22, -.04 ), ( .22, .06 ), ( 0, .14 ) ]
def moulding( T, O, eu, n, L, yy, prof, id_, v ):
	P = np.array( prof ); up = np.array( ( 0, 1., 0 ) )
	for a, b in zip( P[ :-1 ], P[ 1: ] ):
		d = b - a; nn = n * d[ 1 ] - up * d[ 0 ]; nn /= np.linalg.norm( nn ); ea, eb = a[ 0 ], b[ 0 ]; pa, pb = O + up * ( yy + a[ 1 ] ) + n * ea, O + up * ( yy + b[ 1 ] ) + n * eb
		T.add( np.array( ( pa - eu * ea, pa + eu * ( L + ea ), pb + eu * ( L + eb ), pb - eu * eb ) ), nn, np.array( ( ( 0, v + a[ 1 ] ), ( L, v + a[ 1 ] ), ( L, v + b[ 1 ] ), ( 0, v + b[ 1 ] ) ) ), ( L, id_ + 4096 * TRIM ), QT, False )
	for x0, s in ( ( 0, -1 ), ( L, 1 ) ): e = P; q = O + eu * x0 + up * ( yy + e[ :, 1: ] ) + n * e[ :, :1 ] + eu * s * e[ :, :1 ]; _, t = tri2( P ); T.add( q, eu * s, P, ( L, id_ + 4096 * TRIM ), t, False )
walls = 0; dropped = 0; spots = []; fronts = []; roofs = []
up = np.array( ( 0, 1., 0 ) ); want_holes = 0
for i, b in enumerate( NB ):
	T = tile( b[ 'c' ] ); T = Tile() if i in lean else T; f_ = i in fallen; gone = None; r = np.random.default_rng( 50 + i ); y0 = b[ 'y0' ]; hs = []; own_top = b[ 'top' ]
	if f_:
		cut = r.uniform( .3, 1.6 ) * b[ 'fl' ] + b[ 'gr' ] * .5; tilt = r.uniform( -.22, .22, 2 )
		gone = lambda p, k=None: p[ ..., 1 ] > y0 + cut + ( p[ ..., 0 ] - b[ 'c' ][ 0 ] ) * tilt[ 0 ] + ( p[ ..., 2 ] - b[ 'c' ][ 1 ] ) * tilt[ 1 ] + 3.6 * noise( p, 5.5 ) + 1.2 * noise( p, 1.7 )
	W_ = []
	for k, v, hl in b[ 'Q' ]:
		if k == 'R' or ( k == 'G' and False ):
			p = G( v ); q = [ v[ :, :2 ] ] + [ h[ :, :2 ] for h in hl ]; a, t = tri2( q[ 0 ], q[ 1: ] ); P3 = np.concatenate( [ p ] + [ G( h ) for h in hl ] ); nn = np.cross( np.roll( p, -1, 0 ) - p[ 0 ], p - p[ 0 ] ).sum( 0 ); l = np.linalg.norm( nn ); nn = nn / l * np.sign( nn[ 1 ] or 1 ) if l > 1e-6 else up
			if f_: continue
			W_.append( ( 'R', P3, nn, a, t ) ); roofs.append( ( i, float( Polygon( v[ :, :2 ] ).buffer( 0 ).area ), P3 ) ) if nn[ 1 ] > .98 and i not in lean else None
		elif k == 'W':
			p = G( v ); nn = np.zeros( 3 )
			for a, c in zip( p, np.roll( p, -1, 0 ) ): nn += np.cross( a - p[ 0 ], c - p[ 0 ] )
			nn[ 1 ] = 0; l = np.linalg.norm( nn )
			if l < 1e-4: continue
			nn /= l; mid = p.mean( 0 ); o1, o2 = at2( own, mid[ 0 ] + nn[ 0 ] * .8, mid[ 2 ] + nn[ 2 ] * .8 ), at2( own, mid[ 0 ] - nn[ 0 ] * .8, mid[ 2 ] - nn[ 2 ] * .8 ); t1, t2 = at2( tall, mid[ 0 ] + nn[ 0 ] * .8, mid[ 2 ] + nn[ 2 ] * .8 ), at2( tall, mid[ 0 ] - nn[ 0 ] * .8, mid[ 2 ] - nn[ 2 ] * .8 )
			eu = np.cross( up, nn ); w = ( p - p[ 0 ] ) @ eu; O = p[ 0 ] + eu * w.min(); O[ 1 ] = y0; u = w - w.min(); vv = p[ :, 1 ] - y0; L = u.max(); vt = vv.max(); vb = vv.min()
			if L < .12 or vt - vb < .15: continue
			nb = [ float( at2( tall, *( O + eu * L * q + nn * .9 )[ [ 0, 2 ] ] ) ) for q in ( .2, .5, .8 ) ]; no = [ int( at2( own, *( O + eu * L * q + nn * .9 )[ [ 0, 2 ] ] ) ) for q in ( .2, .5, .8 ) ]; hid = min( nb ) - y0
			if hid > vt - .3 and i not in lean and not any( j in lean or j in fallen for j in no ): dropped += 1; continue
			W_.append( ( 'W', p, nn, eu, O, u, vv, L, vb, vt, hid, no, hl ) )
	# a hole in a wall that looks onto a street
	if not f_ and i not in lean and b[ 'h' ] > 20 and b[ 'n' ] > 2 and not quiet( *b[ 'c' ] ) and b[ 's' ] != CIVIC:
		cand = [ w for w in W_ if w[ 0 ] == 'W' and w[ 7 ] > 9 and w[ 9 ] - w[ 8 ] > 14 and at1( kerb, *( w[ 4 ] + w[ 3 ] * w[ 7 ] / 2 + w[ 2 ] * 7. )[ [ 0, 2 ] ] ) < 0 and w[ 10 ] < 3 ]
		if cand and r.random() < .30 and far( hit, b[ 'c' ], 62 ):
			w = cand[ r.integers( len( cand ) ) ]; hit.append( b[ 'c' ] ); ru, rv = r.uniform( 4.5, min( 12., 3.5 + w[ 7 ] * .4 ) ), r.uniform( 4.5, 13. ); uu = r.uniform( .1, .9 ) * w[ 7 ]; hh = np.clip( r.uniform( .1, .95 ) * w[ 9 ] if r.random() < .6 else r.uniform( 6, 30 ), 5, w[ 9 ] ); C = w[ 4 ] + w[ 3 ] * uu + up * hh; rd = r.uniform( 4., 8. ); n_, e_ = w[ 2 ], w[ 3 ]
			def gone( p, k=1., C=C, n_=n_, e_=e_, ru=ru, rv=rv, rd=rd ): q = p - C; return np.sqrt( ( q @ e_ / ru ) ** 2 + ( q[ ..., 1 ] / rv ) ** 2 + ( q @ n_ / rd ) ** 2 ) + .26 * noise( p, 2.9 ) + .12 * noise( p, 1.1 ) < k
			hs = [ C, ru, rv, rd ]
	for w in W_:
		if w[ 0 ] == 'R':
			_, p, nn, a, t = w
			if hs:   # the roof over a hole: cut in cells as well
				c = p[ t ].mean( 1 )
				if ( gone( p[ t ].mean( 1 ), 1.6 ) ).any() and p[ :, 1 ].ptp() < .5 if hasattr( p, 'ptp' ) else ( gone( c, 1.6 ).any() and np.ptp( p[ :, 1 ] ) < .5 ):
					P2 = Polygon( a ).buffer( 0 ); C = hs[ 0 ]; R_ = box( C[ 0 ] - hs[ 1 ] * 1.5, C[ 2 ] - hs[ 1 ] * 1.5, C[ 0 ] + hs[ 1 ] * 1.5, C[ 2 ] + hs[ 1 ] * 1.5 ); rest = P2.difference( R_ ); In = P2.intersection( R_ )
					for g in getattr( rest, 'geoms', [ rest ] ):
						if g.geom_type == 'Polygon' and g.area > .01: a2, t2 = tri2( np.array( g.exterior.coords )[ :-1 ], [ np.array( h.coords )[ :-1 ] for h in g.interiors ] ); T.add( np.stack( ( a2[ :, 0 ], np.full( len( a2 ), p[ 0, 1 ] ), a2[ :, 1 ] ), 1 ), up, a2, ( 0, i + 4096 * ROOF ), t2, False )
					if In.area > .1:
						x0, z0, x1, z1 = In.bounds; nx, nz = max( 1, round( ( x1 - x0 ) / .6 ) ), max( 1, round( ( z1 - z0 ) / .6 ) ); im = Image.new( 'L', ( nx, nz ), 0 )
						for g in getattr( In, 'geoms', [ In ] ):
							if g.geom_type == 'Polygon': ImageDraw.Draw( im ).polygon( [ ( ( a_ - x0 ) / ( x1 - x0 ) * nx - .5, ( b_ - z0 ) / ( z1 - z0 ) * nz - .5 ) for a_, b_ in g.exterior.coords ], fill=1 )
						m = np.asarray( im ) > 0; gx, gz = np.meshgrid( x0 + ( np.arange( nx ) + .5 ) / nx * ( x1 - x0 ), z0 + ( np.arange( nz ) + .5 ) / nz * ( z1 - z0 ) ); m = m & ~gone( np.stack( ( gx, np.full_like( gx, p[ 0, 1 ] ), gz ), 2 ) ); R = [ ( c0 / nx * ( x1 - x0 ), c1 / nx * ( x1 - x0 ), r0 / nz * ( z1 - z0 ), r1 / nz * ( z1 - z0 ) ) for r0, r1, c0, c1 in rects( m ) ]
						quads( T, np.array( ( x0, p[ 0, 1 ], z0 ) ), np.array( ( 1., 0, 0 ) ), np.array( ( 0, 0, 1. ) ), R, up, ( x0, z0 ), ( 0, i + 4096 * ROOF ), False ); quads( T, np.array( ( x0, p[ 0, 1 ] - .3, z0 ) ), np.array( ( 1., 0, 0 ) ), np.array( ( 0, 0, 1. ) ), R, -up, ( x0, z0 ), ( 0, i + 4096 * TORN ), False )
					continue
			T.add( p, nn, a, ( 0, i + 4096 * ROOF ), t, False ); continue
		_, p, nn, eu, O, u, vv, L, vb, vt, hid, no, hl = w; walls += 1; e = O + eu * L / 2; d8 = min( float( at1( kerb, *( e + nn * q )[ [ 0, 2 ] ] ) ) for q in ( 3., 6., 9., 13. ) ); front = d8 < 0 and vb < 1.5 and max( no ) < 0; kind = FRONT if front else YARD if max( no ) < 0 or hid < vb + .5 else BLANK
		if front: fronts.append( ( i, *O, *eu, *nn, L, vt ) )
		uv = np.stack( ( u, vv ), 1 ); id2 = ( L, i + 4096 * kind )
		if f_ or ( hs and gone( O + np.linspace( 0, 1, 24 )[ :, None, None ] * eu * L + ( vb + np.linspace( 0, 1, 40 )[ None, :, None ] * ( vt - vb ) ) * up ).any() ):
			PP = Polygon( uv ).buffer( 0 )
			if f_: ar = ( 0., vb, L, min( vt, cut + 9. ) )
			else: cu, cv = ( hs[ 0 ] - O ) @ eu, hs[ 0 ][ 1 ] - y0; q = max( hs[ 1 ], hs[ 3 ] ) * 1.45; ar = ( max( 0., cu - q ), max( vb, cv - hs[ 2 ] * 1.45 ), min( L, cu + q ), min( vt, cv + hs[ 2 ] * 1.45 ) )
			if ar[ 2 ] - ar[ 0 ] > .3 and ar[ 3 ] - ar[ 1 ] > .3:
				torn( T, O, eu, nn, uv, L, 0., i, kind, gone, ar )
				if f_: continue
				rest = PP.difference( box( *ar ) )
				for g in getattr( rest, 'geoms', [ rest ] ):
					if g.geom_type == 'Polygon' and g.area > .01: a2, t2 = tri2( np.array( g.exterior.coords )[ :-1 ], [ np.array( h.coords )[ :-1 ] for h in g.interiors ] ); T.add( O + a2[ :, :1 ] * eu + a2[ :, 1: ] * up, nn, a2, id2, t2 )
			else: a, t = tri2( uv ); T.add( p, nn, uv, id2, t )
		else: a, t = tri2( uv ); T.add( p, nn, uv, id2, t )
		# parapet and mouldings where the wall ends in the sky
		hor = ( np.abs( vv - vt ) < .05 ).sum() >= 2; above = max( float( at2( tall, *( O + eu * L * q - nn * .9 )[ [ 0, 2 ] ] ) ) for q in ( .25, .5, .75 ) ) - y0
		clear = not hs or not gone( O + np.linspace( 0, 1, 24 )[ :, None ] * eu * L + up * vt ).any()
		if hor and L > 1.5 and vt > 4 and above < vt + 1.2 and not f_ and clear:
			ph = .5 if b[ 's' ] == GLASS else .95; quads( T, O + up * vt, eu, up, ( 0, L, 0, ph ), nn, ( 0, vt ), ( L, i + 4096 * BLANK ), False ); quads( T, O + up * vt - nn * .35, eu, up, ( 0, L, 0, ph ), -nn, ( 0, vt ), ( L, i + 4096 * BLANK ), False ); quads( T, O + up * ( vt + ph ), eu, -nn, ( 0, L, 0, .35 ), up, ( 0, vt ), ( L, i + 4096 * TRIM ), False )
			if b[ 's' ] in CORN and ( kind == FRONT or b[ 's' ] in ( TOWER, CIVIC ) and vt - hid > 6 ) and L > 2.5: moulding( T, O, eu, nn, L, vt + ( .5 if b[ 's' ] != WORKS else ph ), CORN[ b[ 's' ] ], i, vt )
		if front and b[ 's' ] in ( BRICK, TOWER, CIVIC, LOW ) and vt > b[ 'gr' ] + 2.5 and L > 2.5 and clear: moulding( T, O, eu, nn, L, b[ 'gr' ] - .1, BAND, i, b[ 'gr' ] )
		if b[ 's' ] in ( TOWER, CIVIC ) and kind != BLANK and L > 5 and clear:
			for kf in range( 3, b[ 'n' ] - 1, 9 ):
				vk = b[ 'gr' ] + kf * b[ 'fl' ] - .1
				if vb + 1 < vk < vt - 3: moulding( T, O, eu, nn, L, vk, BAND, i, vk )
	if hs: C, ru, rv, rd = hs; insides( T, b, i, gone, C[ 0 ] - n_[ 0 ] * 3., C[ 2 ] - n_[ 2 ] * 3., max( ru, rd ) + 7., C[ 1 ] - rv * 1.1, min( C[ 1 ] + rv * 1.1, b[ 'top' ] - .6 ), r )
	if f_:
		x0, x1, z0, z1 = [ f( q[ 1 ][ :, j ] for q in b[ 'Q' ] if q[ 0 ] == 'G' ) for j, f in () ] if False else ( min( q[ 1 ][ :, 0 ].min() for q in b[ 'Q' ] if q[ 0 ] == 'G' ), max( q[ 1 ][ :, 0 ].max() for q in b[ 'Q' ] if q[ 0 ] == 'G' ), min( q[ 1 ][ :, 1 ].min() for q in b[ 'Q' ] if q[ 0 ] == 'G' ), max( q[ 1 ][ :, 1 ].max() for q in b[ 'Q' ] if q[ 0 ] == 'G' ) )
		for _ in range( int( 6 + area[ i ] / 45 ) ):  # floors that came down in one piece
			x, z = r.uniform( x0 - 3, x1 + 3 ), r.uniform( z0 - 3, z1 + 3 ); g = float( at1( y, x, z ) ); box_( T, np.array( ( x, g + r.uniform( -.1, .6 ), z ) ), r.uniform( 2., 7.5 ), r.uniform( .22, .36 ), r.uniform( 1.5, 5. ), spin( r, .30 ), i, TORN )
	if i in lean:  # the whole tower turns about the foot it stands on
		a, an, e = lean[ i ]; ax = np.array( ( math.sin( a ), 0, -math.cos( a ) ) ); piv = np.array( ( b[ 'c' ][ 0 ] + math.cos( a ) * e, y0 - 1.5, b[ 'c' ][ 1 ] + math.sin( a ) * e ) ); K = np.array( ( ( 0, -ax[ 2 ], ax[ 1 ] ), ( ax[ 2 ], 0, -ax[ 0 ] ), ( -ax[ 1 ], ax[ 0 ], 0 ) ) ); R = np.eye( 3 ) + math.sin( an ) * K + ( 1 - math.cos( an ) ) * K @ K; t = R @ up
		if t[ 0 ] * math.cos( a ) + t[ 2 ] * math.sin( a ) < 0: R = R.T
		g = tile( b[ 'c' ] ); mv = lambda p: ( ( p - piv ) @ R.T + piv ).astype( np.float32 ); vs = [ np.concatenate( ( mv( v[ :, :3 ] ), v[ :, 3:6 ] @ R.T, v[ :, 6: ] ), 1 ).astype( np.float32 ) for v in T.v ]; g.v += vs; g.i += [ q + g.n for q in T.i ]; g.n += T.n; g.hard += [ mv( h.reshape( -1, 3 ) ).reshape( -1, 3, 3 ) for h in T.hard ]
say( 'walls', walls, 'hidden', dropped, 'holes', len( hit ) )
# ---- write
blob = []; head = []; pos = 0; tot = 0
def put( a ):
	global pos; b = a.tobytes(); blob.append( b ); o = pos; pos += len( b ); return [ o, len( b ) ]
for ( tx, tz ), T in sorted( tiles.items() ):
	if not T.n: continue
	v = np.concatenate( T.v ).astype( np.float32 ); ix = np.concatenate( T.i ).astype( np.int32 ); o = np.array( ( X0 + ( tx + .5 ) * TS, 0, Z0 + ( tz + .5 ) * TS ), np.float32 ); v[ :, :3 ] -= o; hard = np.concatenate( T.hard ).astype( np.float32 ) if T.hard else np.zeros( ( 0, 3, 3 ), np.float32 ); g = at1( y, hard[ :, 0, 0 ], hard[ :, 0, 2 ] ); hard = hard[ hard[ :, :, 1 ].min( 1 ) < g + 26. ] - o; tot += len( ix )
	head.append( dict( at=[ float( o[ 0 ] ), float( o[ 2 ] + GZ ) ], n=len( v ), v=put( v[ :, :3 ] ), nn=put( v[ :, 3:6 ] ), uv=put( v[ :, 6:8 ] ), uv2=put( v[ :, 8:10 ] ), i=put( ix ), hard=put( hard ), lo=[ float( x ) for x in v[ :, :3 ].min( 0 ) ], hi=[ float( x ) for x in v[ :, :3 ].max( 0 ) ] ) )
raw = b''.join( blob ); z = zlib.compress( raw, 9 ); open( OUT + '/walls.bin', 'wb' ).write( struct.pack( '<Q', len( raw ) ) + z ); say( 'tiles', len( head ), 'triangles', tot, 'bytes', len( raw ), '->', len( z ) )
# ---- what the shader has to know of each house: 6 texels of 4
B6 = np.zeros( ( len( NB ), 6, 4 ), np.float32 )
for i, b in enumerate( NB ): B6[ i ] = ( ( b[ 's' ], b[ 'fl' ], b[ 'gr' ], b[ 'h' ] ), ( b[ 'bay' ], b[ 'ww' ], b[ 'wh' ], b[ 'dp' ] ), ( b[ 'm' ], b[ 'k' ], b[ 'pr' ], b[ 'seed' ] ), ( *b[ 'tint' ], b[ 'ruin' ] ), ( b[ 'mx' ], b[ 'my' ], b[ 'fr' ], b[ 'gl' ] ), ( b[ 'y0' ], b[ 'n' ], i in fallen, i in lean ) )
open( OUT + '/houses.bin', 'wb' ).write( B6.tobytes() )
json.dump( dict( houses=len( NB ), size=len( raw ), tiles=head, x0=X0, z0=Z0 + GZ, w=W, h=H ), open( OUT + '/city.json', 'w' ) )
np.savez( f'{ D }/maps2.npz', y=y, kerb=kerb, rubble=rubble ); pickle.dump( dict( fronts=fronts, roofs=roofs, fallen=fallen, lean=lean, cr=cr, hit=hit ), open( f'{ D }/mesh.pkl', 'wb' ) ); say( 'done' )
