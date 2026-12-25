# street.py : houses, shops, lamps, rails and all that stands in a street of Varenholm. A house front lies in x ( 0 .. w ), y up, the street at +z
from flat import *
STONE, SAND, WHITE, IRON, OAKD = 'b9b4a8', 'b59f7d', 'd9d5ca', '1b1d1f', '3a2a1c'
# ---------------------------------------------------------------- letters
FONTS = dict( sans='truetype/liberation/LiberationSans-Bold.ttf', nar='opentype/inter/InterDisplay-Bold.otf', serif='truetype/liberation/LiberationSerif-Bold.ttf', ser='truetype/liberation/LiberationSerif-Regular.ttf', it='truetype/liberation/LiberationSerif-Italic.ttf', inter='opentype/inter/InterDisplay-Medium.otf', heavy='opentype/inter/InterDisplay-Black.otf', thin='opentype/inter/InterDisplay-Light.otf' ); _f = {}; _g = {}
def glyph( font, ch ):  # outlines ( outer, [ holes ] ) and how far to move on, in heights of a capital
	if ( font, ch ) in _g: return _g[ font, ch ]
	from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
	if font not in _f: t = TTFont( '/usr/share/fonts/' + FONTS[ font ] ); _f[ font ] = ( t, t.getGlyphSet(), t.getBestCmap(), getattr( t[ 'OS/2' ], 'sCapHeight', 0 ) or t[ 'head' ].unitsPerEm * .72 )
	t, gs, cm, cap = _f[ font ]; n = cm.get( ord( ch ), '.notdef' ); pen = DecomposingRecordingPen( gs ); gs[ n ].draw( pen ); C, cur = [], []
	for op, a in pen.value:
		if op == 'moveTo': cur = [ a[ 0 ] ]
		elif op == 'lineTo': cur.append( a[ 0 ] )
		elif op == 'qCurveTo':
			p = list( a )
			for i in range( len( p ) - 1 ):
				c = p[ i ]; e = p[ i + 1 ] if i == len( p ) - 2 else ( ( p[ i ][ 0 ] + p[ i + 1 ][ 0 ] ) / 2, ( p[ i ][ 1 ] + p[ i + 1 ][ 1 ] ) / 2 ); b = cur[ -1 ]; cur += [ tuple( ( 1 - q ) ** 2 * b[ j ] + 2 * q * ( 1 - q ) * c[ j ] + q * q * e[ j ] for j in ( 0, 1 ) ) for q in ( .34, .67, 1 ) ]
		elif op == 'curveTo': b = cur[ -1 ]; c, d, e = a; cur += [ tuple( ( 1 - q ) ** 3 * b[ j ] + 3 * q * ( 1 - q ) ** 2 * c[ j ] + 3 * q * q * ( 1 - q ) * d[ j ] + q ** 3 * e[ j ] for j in ( 0, 1 ) ) for q in ( .25, .5, .75, 1 ) ]
		elif op in ( 'closePath', 'endPath' ): q = [ p for i, p in enumerate( cur ) if np.hypot( p[ 0 ] - cur[ i - 1 ][ 0 ], p[ 1 ] - cur[ i - 1 ][ 1 ] ) > .5 ]; C += [ np.array( q, float ) / cap ] if len( q ) > 2 else []
	A = [ area( c ) for c in C ]; inside = lambda p, q: sum( ( ( q[ i ][ 1 ] > p[ 1 ] ) != ( q[ i - 1 ][ 1 ] > p[ 1 ] ) ) and p[ 0 ] < ( q[ i - 1 ][ 0 ] - q[ i ][ 0 ] ) * ( p[ 1 ] - q[ i ][ 1 ] ) / ( q[ i - 1 ][ 1 ] - q[ i ][ 1 ] ) + q[ i ][ 0 ] for i in range( len( q ) ) ) % 2; dep = [ sum( inside( c[ 0 ], d ) for j, d in enumerate( C ) if j != i ) for i, c in enumerate( C ) ]; out = [ ( c if A[ i ] > 0 else c[ ::-1 ], [ ( h[ ::-1 ] if A[ j ] > 0 else h ) for j, h in enumerate( C ) if dep[ j ] == dep[ i ] + 1 and inside( h[ 0 ], c ) ] ) for i, c in enumerate( C ) if dep[ i ] % 2 == 0 ]; _g[ font, ch ] = ( out, gs[ n ].width / cap ); return _g[ font, ch ]
def bridge( o, holes ):  # one outline out of a ring and its holes
	for h in sorted( holes, key=lambda h: -h[ :, 0 ].max() ): D = np.linalg.norm( o[ :, None ] - h[ None ], axis=-1 ); _, q, c = np.unique( np.round( o * 1e6 ), axis=0, return_inverse=True, return_counts=True ); D = D + 1e3 * ( c[ q.ravel() ] > 1 )[ :, None ]; i, j = np.unravel_index( D.argmin(), D.shape ); o = np.concatenate( [ o[ :i + 1 ], h[ j: ], h[ :j + 1 ], o[ i: ] ] )
	return o
def width( s, h, font='sans', sp=.06 ): return sum( glyph( font, c )[ 1 ] + sp for c in s ) * h - sp * h
def letters( k, s, h, mat='metalpaint', tint='d8d2c4', font='sans', d=.03, sp=.06, mid=True, lit=0., face=None ):  # s standing on y = 0, h: height of a capital; lit: glows, cd/m2
	x = -width( s, h, font, sp ) / 2 if mid else 0.
	for c in s:
		G, w = glyph( font, c )
		for o, hs in G:
			for q in [ o ] + hs: q = q * h; n = len( q ); r = np.arange( n + 1 ) % n; P = np.stack( [ np.column_stack( [ q[ r ] + ( x, 0 ), np.full( n + 1, z ) ] ) for z in ( d, 0 ) ] ); k.grid( mat, P, tint=tint, flip=True )
			q = bridge( o, hs ) * h + ( x, 0 )
			if lit: cc = np.clip( ( np.log2( max( lit / 100., 1e-3 ) ) + 4 ) / 16, .01, 1 ); k.poly( 'opal', q, ( 0, 0, d ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), face or tint ); k.out[ -1 ][ 'C' ][ :, 3 ] = cc
			else: k.poly( mat, q, ( 0, 0, d ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), face or tint )
		x += ( w + sp ) * h
# ---------------------------------------------------------------- parts of a front
def quad( k, mat, a, b, c, d, tint=None, lm=False, den=1. ):  # four corners, seen with a b c d going round to the left
	a, b, c, d = ( np.array( p, float ) for p in ( a, b, c, d ) ); x = norm( b - a ); n = norm( np.cross( b - a, d - a ) ); y = np.cross( n, x ); q = [ ( ( p - a ) @ x, ( p - a ) @ y ) for p in ( a, b, c, d ) ]; k.poly( mat, q, a, x, y, n, tint, lm, den=den )
def bars( k, mat, tint, L, z, t=.05, r=0. ):  # L: ( x0, y0, x1, y1 ) laths in the plane z, t thick
	for x0, y0, x1, y1 in L: k.box( mat, ( ( x0 + x1 ) / 2, ( y0 + y1 ) / 2, z - t / 2 ), ( x1 - x0, y1 - y0, t ), r, 1 if r else 0, tint, 'x' if x1 - x0 > y1 - y0 else 'y', lm=False, skip='-z' )
class Lives:  # who is at home behind the windows of a house
	def __init__( s, r, on=.55 ): s.r = r; s.on = on; s.seed = r.random()
	def pane( s, off=None ): r = s.r; o = r.random() < s.on if off is None else not off; return ( float( r.uniform( .35, 1. ) if o else r.uniform( 0, .03 ) ), float( r.random() ), float( r.random() ), float( r.choice( ( .1, .3, .5, .7, .9 ), p=( .30, .30, .16, .16, .08 ) ) ) )
def pane( k, x0, y0, x1, y1, z, who, X0, Y0, W_, H_ ):  # glass with a room behind it: u, v count from the window's lower left corner, all in metres
	q = np.array( [ ( x0, y0 ), ( x1, y0 ), ( x1, y1 ), ( x0, y1 ) ] ); k.poly( 'pane', q, ( 0, 0, z ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), None, U=np.stack( [ ( q[ :, 0 ] - X0 ) / W_, ( q[ :, 1 ] - Y0 ) / H_ ], 1 ) + np.array( ( np.floor( W_ * 20 ), np.floor( H_ * 20 ) ) ) * 2, uvr=False ); k.out[ -1 ][ 'C' ][ : ] = who
def window_( k, x, y, w, h, who, st='T', d=.16, fr='e4e1d8', wall=( 'stucco', None ), fine=False, sill='granite', st_=STONE, mat='woodpaint' ):  # x its left edge
	m, t = wall; X = x + w; Y = y + h; r = .003 if fine else 0.
	quad( k, m, ( x, y, 0 ), ( x, y, -d ), ( x, Y, -d ), ( x, Y, 0 ), t ); quad( k, m, ( X, y, -d ), ( X, y, 0 ), ( X, Y, 0 ), ( X, Y, -d ), t ); quad( k, m, ( x, Y, -d ), ( X, Y, -d ), ( X, Y, 0 ), ( x, Y, 0 ), t ); quad( k, m, ( x, y, 0 ), ( X, y, 0 ), ( X, y, -d ), ( x, y, -d ), t )
	if sill: k.box( sill, ( x + w / 2, y - .02, .02 ), ( w + .12, .05, .12 ), .004, 1, st_, 'x', lm=False )
	z = -d + .055; f = .055; g = .042; L = [ ( x, y, x + f, Y ), ( X - f, y, X, Y ), ( x + f, Y - f, X - f, Y ), ( x + f, y, X - f, y + f + .015 ) ]; bars( k, mat, fr, L, z, .07, r ); a, b, c, e = x + f, y + f + .015, X - f, Y - f; panes = []; S = []
	def leaf( a, b, c, e, nx=1, ny=1 ):  # one sash and its glazing bars
		o = .003   # it lies a little over the frame: no light through the joint
		S.extend( [ ( a - o, b - o, a + g, e + o ), ( c - g, b - o, c + o, e + o ), ( a + g, e - g, c - g, e + o ), ( a + g, b - o, c - g, b + g + .01 ) ] ); i, j, u, v = a + g, b + g + .01, c - g, e - g; S.extend( [ ( i + ( u - i ) * q / nx - .011, j, i + ( u - i ) * q / nx + .011, v ) for q in range( 1, nx ) ] + [ ( i, j + ( v - j ) * q / ny - .011, u, j + ( v - j ) * q / ny + .011 ) for q in range( 1, ny ) ] ); panes.append( ( i, j, u, v ) )
	if st == 'T': T_ = b + ( e - b ) * .70; bars( k, mat, fr, [ ( a, T_ - .03, c, T_ + .03 ), ( ( a + c ) / 2 - .028, b, ( a + c ) / 2 + .028, T_ - .03 ) ], z + .004, .07, r ); mi = ( a + c ) / 2; leaf( a, b, mi - .028, T_ - .03 ); leaf( mi + .028, b, c, T_ - .03 ); leaf( a, T_ + .03, c, e, 2 )
	elif st == 'X': T_ = b + ( e - b ) * .66; mi = ( a + c ) / 2; bars( k, mat, fr, [ ( a, T_ - .035, c, T_ + .035 ), ( mi - .035, b, mi + .035, e ) ], z + .006, .07, r ); [ leaf( p, q, u, v, 1, 2 if q == b else 1 ) for p, q, u, v in ( ( a, b, mi - .035, T_ - .035 ), ( mi + .035, b, c, T_ - .035 ), ( a, T_ + .035, mi - .035, e ), ( mi + .035, T_ + .035, c, e ) ) ]
	elif st == '6': mi = ( a + c ) / 2; bars( k, mat, fr, [ ( mi - .025, b, mi + .025, e ) ], z + .004, .07, r ); leaf( a, b, mi - .025, e, 1, 3 ); leaf( mi + .025, b, c, e, 1, 3 )
	elif st == 'sash': T_ = ( b + e ) / 2; leaf( a, b, c, T_ + .02, 1, 1 ); leaf( a, T_ - .02, c, e, 1, 1 )
	elif st == 'tilt': u = a + ( c - a ) * .36; bars( k, mat, fr, [ ( u - .03, b, u + .03, e ) ], z + .004, .07, r ); leaf( a, b, u - .03, e ); leaf( u + .03, b, c, e )
	else: leaf( a, b, c, e )
	with k.small( 2 ): bars( k, mat, fr, S, z - .008, .05, r )
	for p in panes: pane( k, *p, z - .034, who, x, y, w, h )
ARCHI = [ ( 0, 0 ), ( 0, .045 ), ( 0, .045 ), ( .030, .045 ), ( .034, .055 ), ( .075, .055 ), ( .080, .070 ), ( .080, .070 ), ( .115, .070 ), ( .115, .070 ), ( .115, 0 ) ]
def surround( k, x, y, w, h, mat, tint, s=1. ):
	with k.small( 2 ): k.sweep( mat, [ ( a * s, b * s ) for a, b in ARCHI ], [ ( x + w, y, 0 ), ( x + w, y + h, 0 ), ( x, y + h, 0 ), ( x, y, 0 ) ], tint=tint, up=( 0, 0, 1 ) )
HOODP = [ ( 0, 0 ), ( .05, 0 ), ( .05, 0 ), ( .055, .02 ), ( .075, .045 ), ( .12, .055 ), ( .12, .055 ), ( .12, .10 ), ( .12, .10 ), ( .135, .12 ), ( .15, .135 ), ( .15, .135 ), ( .15, .155 ), ( .15, .155 ), ( 0, .175 ) ]  # ( out, up ) of a small cornice
def cornice( k, x0, x1, y, mat, tint, s=1., prof=HOODP, back=True ):  # runs along the front and turns back into the wall at both ends
	p = [ ( x1, y, -.02 if back else 0 ), ( x1, y, 0 ), ( x0, y, 0 ), ( x0, y, -.02 if back else 0 ) ]; k.sweep( mat, [ ( a * s, b * s ) for a, b in prof ], [ ( x1, y, 0 ), ( x0, y, 0 ) ], tint=tint ); 
	for x, sg in ( ( x0, -1 ), ( x1, 1 ) ): q = np.array( [ ( a * s, b * s ) for i, ( a, b ) in enumerate( prof ) if i == 0 or prof[ i - 1 ] != ( a, b ) ] ); k.poly( mat, q, ( x, y, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), ( sg, 0, 0 ), tint )
def console( k, x, y, mat, tint, w=.12, h=.26, d=.13 ):  # a scrolled bracket under a cornice, its top at y
	a = np.linspace( 0, 1, 12 ); q = [ ( 0, -h ), ( 0, 0 ), ( d, 0 ) ] + [ ( d * ( 1 - t * .86 ) + .018 * np.sin( t * 2 * np.pi ), -h * t ) for t in a[ 1: ] ]
	with k.at( T( x, y, 0 ), R( 'y', -90 ) ), k.small( 2 ): k.prism( mat, np.array( q ), w, .006, 1, tint )
def pediment( k, x0, x1, y, mat, tint, kind=0, rise=.34, d=.15 ):
	w = x1 - x0; m = ( x0 + x1 ) / 2
	if kind == 0: q = [ ( x0, y ), ( x1, y ), ( m, y + rise ) ]; top = [ ( x1 + .02, y, 0 ), ( m, y + rise, 0 ), ( x0 - .02, y, 0 ) ]
	else: a = np.linspace( 0, 1, 15 ); q = [ ( x1 - w * t, y + rise * .85 * np.sin( np.pi * t ) ) for t in a ][ ::1 ]; top = [ ( *p, 0 ) for p in q ]
	k.poly( mat, q, ( 0, 0, .05 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), tint ); k.sweep( mat, [ ( 0, 0 ), ( 0, d * .7 ), ( 0, d * .7 ), ( .03, d * .75 ), ( .05, d ), ( .05, d ), ( .085, d ), ( .085, d ), ( .10, 0 ) ], top, tint=tint, up=( 0, 0, 1 ) )
def keystone( k, x, y, mat, tint, h=.34, w=.17, d=.07 ):
	with k.at( T( x, y, 0 ) ), k.small( 2 ): k.prism( mat, [ ( -w * .40, 0 ), ( w * .40, 0 ), ( w * .62, h ), ( -w * .62, h ) ], d * 2, .010, 2, tint )
def dentils( k, x0, x1, y, mat, tint, w=.10, h=.13, d=.09, gap=.115 ): n = int( ( x1 - x0 - w ) / ( w + gap ) ); s = ( x1 - x0 - w ) / n; [ k.box( mat, ( x0 + w / 2 + i * s, y + h / 2, d / 2 ), ( w, h, d ), 0, 0, tint, lm=False, skip='-z' ) for i in range( n + 1 ) ]
def quoins( k, x, y0, y1, side, mat, tint, h=.32 ): n = int( round( ( y1 - y0 ) / h ) ); hh = ( y1 - y0 ) / n; [ k.box( mat, ( x + side * ( .24 if i % 2 else .16 ) / 1, y0 + ( i + .5 ) * hh, .015 ), ( .48 if i % 2 else .32, hh - .012, .05 ), .008, 1 if i < 8 else 0, tint, lm=False, skip='-z' ) for i in range( n ) ]
def railing( k, pts, h=1.0, mat='rail', tint=IRON, gap=.115, deco=0, y=0. ):  # iron round a balcony, pts ( x, z )
	P = [ np.array( ( a, 0, b ), float ) for a, b in pts ]
	for yy, t in ( ( y + h, .022 ), ( y + .09, .012 ) ): k.tube( mat, [ p + ( 0, yy, 0 ) for p in P ], t, 6, tint, 1 )
	for a, b in zip( P[ :-1 ], P[ 1: ] ):
		l = np.linalg.norm( b - a ); n = max( 1, int( l / gap ) )
		for i in range( n + 1 ):
			p = a + ( b - a ) * i / n; k.cyl( mat, p + ( 0, y + h / 2 + .04, 0 ), .007 if 0 < i < n else .015, h - .08, 'y', 4 if 0 < i < n else 6, tint, .001 )
			if deco and i < n and i % 2 == 0:
				c = a + ( b - a ) * ( i + .5 ) / n; e = ( b - a ) / l; t = np.linspace( 0, 2 * np.pi, 9 )
				for cy, rr_ in ( ( y + h - .10, gap * .36 ), ( y + .20, gap * .36 ) ): k.tube( mat, [ c + e * ( rr_ * np.cos( q ) ) + np.array( ( 0, cy + rr_ * np.sin( q ), 0 ) ) for q in t ], .005, 3, tint, 1, False )
def balcony( k, x0, x1, y, d=.95, deco=1, tint=IRON, slab='granite', st_=STONE ):
	k.box( slab, ( ( x0 + x1 ) / 2, y - .08, d / 2 ), ( x1 - x0, .16, d ), .012, 2, st_, 'x', lm=False, skip='-z' ); railing( k, [ ( x0 + .06, 0 ), ( x0 + .06, d - .06 ), ( x1 - .06, d - .06 ), ( x1 - .06, 0 ) ], 1.0, 'rail', tint, .115, deco, y ); [ console( k, x, y - .16, slab, st_, .16, .42, d * .72 ) for x in ( x0 + .22, x1 - .22 ) ]
	r = k.r
	if r.random() < .6: x = r.uniform( x0 + .3, x1 - .3 ); k.box( 'clay', ( x, y + .78, d + .03 ), ( .62, .17, .17 ), .012, 1, None, 'x', lm=False ); [ leaf( k, ( x + r.uniform( -.28, .28 ), y + .86, d + .03 + r.uniform( -.05, .05 ) ), r.uniform( 0, 360 ), r.uniform( 20, 85 ), r.uniform( .08, .2 ), r.uniform( .015, .035 ), .8, r.choice( ( '3a4a26', '5a4a28', '46552c' ) ), n=4 ) for _ in range( 26 ) ]
def gutter( k, x0, x1, y, z, pipe=None, tint=None ):  # half round, hung before the eaves, with a pipe to the ground
	a = np.linspace( 0, np.pi, 7 ); k.sweep( 'zinc', [ ( .06 - .06 * np.cos( t ), -.06 * np.sin( t ) ) for t in a ][ ::-1 ] + [ ( 0, .01 ) ], [ ( x1, y, z ), ( x0, y, z ) ], tint=tint )
	if pipe is not None: x = pipe; k.tube( 'zinc', [ ( x, y - .05, z + .06 ), ( x, y - .16, z + .06 ), ( x, y - .52, .075 ), ( x, y - .70, .075 ), ( x, 1.6, .075 ) ], .045, 10, tint, 1, False ); k.tube( 'iron', [ ( x, 1.62, .078 ), ( x, .22, .078 ), ( x, .10, .16 ) ], .052, 10, '26282a', 1, False ); [ k.cyl( 'zinc', ( x, yy, .075 ), .050, .03, 'y', 10, tint ) for yy in np.arange( 2.4, y - .8, 2.2 ) ]
def dormer( k, x, y, z, w, h, who, fr, mat='zinc', tint=None, dp=1.7, st='T' ):  # stands out of a roof
	with k.at( T( x, y, z ) ):
		window_( k, -w / 2, .0, w, h, who, st, .07, fr, ( mat, tint ), False, None ); [ k.box( mat, ( s * ( w / 2 + .06 ), h / 2, .0 ), ( .12, h + .06, .05 ), 0, 0, tint, lm=False, skip='-z' ) for s in ( -1, 1 ) ]; W = w / 2 + .12
		quad( k, mat, ( -W, 0, -dp ), ( -W, 0, .02 ), ( -W, h, .02 ), ( -W, h, -dp ), tint ); quad( k, mat, ( W, 0, .02 ), ( W, 0, -dp ), ( W, h, -dp ), ( W, h, .02 ), tint ); a = np.linspace( -1, 1, 9 ); rise = lambda t: .20 * ( 1 - t * t ); k.grid( mat, np.stack( [ np.array( [ ( t * ( W + .06 ), h + rise( t ), zz ) for t in a ] ) for zz in ( -dp, .12 ) ] ), tint=tint ); q = [ ( t * ( W + .06 ), h + rise( t ) ) for t in a[ ::-1 ] ] + [ ( -W - .06, h - .06 ), ( W + .06, h - .06 ) ]; k.poly( mat, q, ( 0, 0, .12 ), ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ), tint ); quad( k, mat, ( -W - .06, h - .06, 0 ), ( W + .06, h - .06, 0 ), ( W + .06, h - .06, .12 ), ( -W - .06, h - .06, .12 ), tint )
def chimney( k, x, y, z, h=1.5, w=.7, n=3 ):
	k.box( 'brick', ( x, y + h / 2, z ), ( w, h, .5 ), 0, 0, None, 'x', lm=False ); k.box( 'concrete', ( x, y + h + .04, z ), ( w + .12, .09, .62 ), 0, 0, '9a958c', lm=False ); [ k.lathe( 'clay', [ ( .10, 0 ), ( .085, .30 ), ( .10, .32 ), ( .10, .36 ), ( .08, .36 ), ( .08, .1 ) ], 10, ( x + ( i - ( n - 1 ) / 2 ) * .21, y + h + .08, z ) ) for i in range( n ) ]
def antenna( k, x, y, z, h=1.8 ): k.cyl( 'zinc', ( x, y + h / 2, z ), .018, h, 'y', 5 ); [ k.cyl( 'zinc', ( x, y + h - .1 - i * .02, z - .5 + i * .16 ), .005, .55 - i * .04, 'x', 3 ) for i in range( 7 ) ]; k.cyl( 'zinc', ( x, y + h - .12, z ), .009, 1.1, 'z', 4 )
def dish( k, x, y, z, ang=30 ):
	with k.at( T( x, y, z ), R( 'y', ang ), R( 'x', 60 ) ): t = np.linspace( 0, 1, 6 ); k.lathe( 'enamel', [ ( .30 * a, .12 * a * a ) for a in t ] + [ ( .30, .125 ) ] + [ ( .30 * a, .12 * a * a + .006 ) for a in t[ ::-1 ] ], 18, tint='b8b8b4' ); k.tube( 'zinc', [ ( .29, .12, 0 ), ( 0, .34, 0 ) ], .008, 4, None, 1 ); k.cyl( 'plastic', ( 0, .34, 0 ), .03, .07, 'y', 8, 'c8c6c0' )
def roof( k, w, dp, y, kind='mansard', mat='slate', tint=None, xs=(), who=None, fr='e4e1d8', party=.18, out=.30, pitch=48, dw=1.05 ):  # returns height of the ridge. The front wall ends at y
	if kind == 'flat':
		k.box( 'stucco', ( w / 2, y + .45, -.16 ), ( w, .9, .32 ), .012, 1, tint, lm=False ); k.box( 'zinc', ( w / 2, y + .92, -.16 ), ( w, .04, .40 ), 0, 0, lm=False ); quad( k, 'bitumen', ( 0, y + .3, -.3 ), ( w, y + .3, -.3 ), ( w, y + .3, -dp ), ( 0, y + .3, -dp ), lm=True, den=.3 ); r = k.r; [ k.box( 'metalpaint', ( r.uniform( 1.5, w - 1.5 ), y + .7, -r.uniform( 2, dp - 2 ) ), ( r.uniform( .8, 1.8 ), .8, r.uniform( .8, 1.4 ) ), .01, 1, '8a8d8e', lm=False ) for _ in range( 3 ) ]; return y + .9
	if kind == 'mansard': a = np.radians( 72 ); h1 = 2.75; z1 = -.15 - h1 / np.tan( a ); h2 = 1.5; zr = -dp / 2; S = [ ( out - .1, y ), ( z1, y + h1 ), ( zr, y + h1 + h2 ), ( -dp - z1, y + h1 ), ( -dp - .2, y ) ]
	else: h1 = ( dp / 2 + out ) * np.tan( np.radians( pitch ) ); S = [ ( out, y - .02 ), ( -dp / 2, y + h1 ), ( -dp - out, y - .02 ) ]
	for ( za, ya ), ( zb, yb ) in zip( S[ :-1 ], S[ 1: ] ): quad( k, mat, ( 0, ya, za ), ( w, ya, za ), ( w, yb, zb ), ( 0, yb, zb ), tint, True, .4 )
	yr = max( p[ 1 ] for p in S ); zr = [ p for p in S if p[ 1 ] == yr ][ 0 ][ 0 ]; k.tube( 'zinc' if mat != 'pantile' else 'clay', [ ( 0, yr + .01, zr ), ( w, yr + .01, zr ) ], .09, 8, None, 1 )
	for s, x in ( ( -1, .0 ), ( 1, w ) ): q = np.array( [ ( z, yy ) for z, yy in S ] ); k.poly( 'brick', q if s > 0 else q, ( x, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), ( s, 0, 0 ), 'b8a898' ); [ k.box( 'zinc', ( x - s * party / 2, 0, 0 ), ( .01, .01, .01 ), 0, 0 ) for _ in () ]
	for a_, b_ in zip( S[ :-1 ], S[ 1: ] ):  # fire walls stand up through the roof
		for x in ( party / 2, w - party / 2 ): p, q = np.array( ( x, a_[ 1 ], a_[ 0 ] ) ), np.array( ( x, b_[ 1 ], b_[ 0 ] ) ); u = norm( q - p ); n = np.cross( ( 1, 0, 0 ), u ); n = n if n[ 1 ] > 0 else -n; c = ( p + q ) / 2 + n * .08; m = np.eye( 4 ); m[ :3, 0 ] = 1, 0, 0; m[ :3, 1 ] = n; m[ :3, 2 ] = np.cross( ( 1, 0, 0 ), n ); m[ :3, 3 ] = c; k.st.append( k.M ); k.M = k.M @ m; k.box( 'zinc', ( 0, 0, 0 ), ( party, .20, float( np.linalg.norm( q - p ) ) ), 0, 0, lm=False, skip='-y' ); k.M = k.st.pop()
	for x in xs:
		if kind == 'mansard': dormer( k, x, y + .55, -.02, dw, 1.35, who.pane(), fr )
		else: t = .30; dormer( k, x, y + h1 * t - .15, out - ( dp / 2 + out ) * t + .15, dw, 1.15, who.pane(), fr, dp=1.4 )
	r = k.r; [ chimney( k, x, yr - .5, zr + r.uniform( -.8, .8 ), r.uniform( 1.3, 1.8 ), .7 + .2 * ( i % 2 ), 3 ) for i, x in enumerate( ( .55, w - .55 ) ) if r.random() < .75 ]
	if r.random() < .7: antenna( k, r.uniform( 1.5, w - 1.5 ), yr - .1, zr )
	if r.random() < .35: dish( k, r.uniform( 1.5, w - 1.5 ), yr - .2, zr + .9 )
	return yr
# ---------------------------------------------------------------- the ground floor
def portal( k, x, w, h, num, mat, tint, leaf_='2f3a34', st_=STONE, lit=True, glass=True, steps=1, bells=8 ):  # a street door, x its middle; the hole in the wall is w x h
	d = .34; quad( k, mat, ( x - w / 2, 0, 0 ), ( x - w / 2, 0, -d ), ( x - w / 2, h, -d ), ( x - w / 2, h, 0 ), tint ); quad( k, mat, ( x + w / 2, 0, -d ), ( x + w / 2, 0, 0 ), ( x + w / 2, h, 0 ), ( x + w / 2, h, -d ), tint ); quad( k, mat, ( x - w / 2, h, -d ), ( x + w / 2, h, -d ), ( x + w / 2, h, 0 ), ( x - w / 2, h, 0 ), tint )
	surround( k, x - w / 2, 0, w, h, 'granite', st_, 1.35 ); keystone( k, x, h - .06, 'granite', st_, .42, .24, .11 ); cornice( k, x - w / 2 - .22, x + w / 2 + .22, h + .30, 'granite', st_, 1.15 )
	for i in range( steps ): k.box( 'granite', ( x, .075 + .15 * i, -.05 + ( steps - 1 - i ) * .30 / 2 ), ( w + .10 - .0 * i, .15, .62 + ( steps - 1 - i ) * .30 ), .012, 2, 'a8a49c', 'x', lm=False )
	y0 = .15 * steps; H_ = 2.25; bars( k, 'woodpaint', leaf_, [ ( x - w / 2, y0, x - w / 2 + .07, h ), ( x + w / 2 - .07, y0, x + w / 2, h ), ( x - w / 2 + .07, h - .07, x + w / 2 - .07, h ), ( x - w / 2 + .07, y0 + H_, x + w / 2 - .07, y0 + H_ + .09 ) ], -d + .10, .10, .005 ); pane( k, x - w / 2 + .07, y0 + H_ + .09, x + w / 2 - .07, h - .07, -d + .02, ( .55, .5, .3, .1 ), x - w / 2, 0, w, h ); lw = ( w - .14 ) / 2
	for s in ( -1, 1 ):
		c = x + s * lw / 2
		with k.at( T( c, y0, -d + .05 ) ):
			k.box( 'woodpaint', ( 0, H_ / 2, -.03 ), ( lw - .006, H_ - .01, .05 ), .004, 1, leaf_, 'y', lm=False, skip='-z' ); k.box( 'woodpaint', ( 0, .42, .004 ), ( lw - .20, .56, .022 ), .012, 2, leaf_, 'y', lm=False, skip='-z' ); k.sweep( 'woodpaint', [ ( 0, 0 ), ( .004, .016 ), ( .016, .020 ), ( .026, .012 ), ( .030, 0 ) ], [ ( lw / 2 - .08, .12, -.004 ), ( lw / 2 - .08, .74, -.004 ), ( -lw / 2 + .08, .74, -.004 ), ( -lw / 2 + .08, .12, -.004 ) ], True, leaf_, ( 0, 0, 1 ) ); k.box( 'brass', ( 0, .06, -.002 ), ( lw - .05, .10, .008 ), .001, 1, '8a7440', lm=False )
			if glass: pane( k, -lw / 2 + .11, .90, lw / 2 - .11, H_ - .14, .0, ( .55, .5, .3, .1 ), -lw / 2 if s < 0 else -lw * 1.5, -y0, w, h ); k.sweep( 'woodpaint', [ ( 0, 0 ), ( .004, .018 ), ( .018, .022 ), ( .030, .010 ), ( .034, 0 ) ], [ ( lw / 2 - .10, .89, -.004 ), ( lw / 2 - .10, H_ - .13, -.004 ), ( -lw / 2 + .10, H_ - .13, -.004 ), ( -lw / 2 + .10, .89, -.004 ) ], True, leaf_, ( 0, 0, 1 ) ); [ k.cyl( 'rail', ( q, 1.5, .012 ), .007, H_ - 1.05, 'y', 5, IRON ) for q in np.linspace( -lw / 2 + .16, lw / 2 - .16, 5 ) ]
			k.tube( 'brass', [ ( -s * ( lw / 2 - .055 ), 1.02, .0 ), ( -s * ( lw / 2 - .055 ), 1.02, .055 ), ( -s * ( lw / 2 - .055 ), 1.42, .055 ), ( -s * ( lw / 2 - .055 ), 1.42, 0 ) ], .011, 8, None, 1 )
	with k.at( T( x + w / 2 + .34, 1.45, .0 ) ):
		k.box( 'steel', ( 0, 0, .010 ), ( .17, .10 + bells * .021, .02 ), .004, 1, 'b0b0ac', lm=False ); [ k.cyl( 'chrome', ( .055, .02 + ( i - bells / 2 ) * .021, .022 ), .006, .008, 'z', 8 ) for i in range( bells ) ]; [ k.box( 'paperplain', ( -.025, .02 + ( i - bells / 2 ) * .021, .0205 ), ( .09, .013, .001 ), 0, 0, 'd8d4c6', lm=False ) for i in range( bells ) ]
	with k.at( T( x - w / 2 - .36, 2.45, .0 ) ): k.box( 'enamel', ( 0, 0, .008 ), ( .26, .20, .012 ), .004, 1, '1c2c4a', lm=False ); k.st.append( k.M ); k.M = k.M @ T( 0, -.05, .014 ); letters( k, str( num ), .10, 'enamel', 'e8e6de', 'sans', .002 ); k.M = k.st.pop()
	if lit: wall_lamp( k, x, h + .72, 420 )
def wall_lamp( k, x, y, lm=420, K=2700 ):
	k.tube( 'iron', [ ( x, y - .1, 0 ), ( x, y - .1, .06 ), ( x, y + .16, .14 ), ( x, y + .20, .26 ), ( x, y + .10, .32 ) ], .011, 7, IRON, 4 ); k.lathe( 'iron', [ ( .015, .10 ), ( .035, .06 ), ( .13, .0 ), ( .135, -.01 ), ( .12, -.005 ), ( .03, .045 ) ], 16, ( x, y, .32 ), IRON ); glow( k, 'opal', [ ( 0, -.105 ), ( .04, -.095 ), ( .065, -.055 ), ( .06, -.01 ), ( .03, .02 ) ], lm * .8 / ( np.pi * 4 * np.pi * .06 ** 2 ), K, 12, ( x, y, .32 ) ); k.light( ( x, y - .06, .32 ), lm, K, .06, 'baked', ( 0, -1, .1 ), 110, 'out' )
SHOPS = {  # sign, colours, letters, what lies in the window
	'bakery': ( 'BAGERI NORDAHL', '24342c', 'd8c08a', 'serif', 'bread' ), 'books': ( 'Lunds Boghandel', '3a1a1c', 'd9c89c', 'ser', 'books' ), 'cafe': ( 'KORN & KAFFE', '1b1c1e', 'e6e0d0', 'inter', 'cafe' ), 'pharmacy': ( 'APOTEK', 'e2e4e2', '1f7a48', 'sans', 'jars' ), 'wine': ( 'VINBAR 21', '2a1a20', 'cfa870', 'thin', 'wine' ), 'grocer': ( 'NÆRKØB', 'b8401c', 'f0ece0', 'heavy', 'goods' ), 'optic': ( 'OPTIK HOLM', '20303c', 'e8e8e4', 'inter', 'small' ), 'flowers': ( 'Blomster', '5a6a50', 'efe8d8', 'it', 'plants' ), 'barber': ( 'FRISØR', '17181a', 'd84a30', 'nar', 'small' ), 'phones': ( 'MOBIL+', 'd8dadc', '1a4a9a', 'heavy', 'screens' ), 'bank': ( 'SPAREKASSEN', '15304a', 'dfe4e8', 'sans', 'office' ), 'antik': ( 'ANTIKVITETER', '2c2418', 'c8a868', 'serif', 'antik' ), 'hotel': ( 'HOTEL SOLHAVN', '1a1714', 'e8c890', 'thin', 'lobby' ), 'pub': ( 'DEN GLADE LAKS', '18281e', 'd8b868', 'serif', 'wine' ), 'bikes': ( 'CYKLER', 'c8a020', '141414', 'nar', 'bikes' ), 'toys': ( 'LEGETØJ', '204a72', 'f0d050', 'heavy', 'toys' ) }
def goods( k, kind, w, d, y ):  # laid out behind the glass, x -w/2 .. w/2, z 0 ( glass ) .. -d, on a deck at height y
	r = k.r; k.box( 'woodpaint' if kind not in ( 'bread', 'wine', 'antik' ) else 'oak', ( 0, y - .02, -d / 2 ), ( w, .04, d ), .003, 1, 'cfc8ba' if kind not in ( 'bread', 'wine', 'antik' ) else None, 'x', lm=False ); k.box( 'woodpaint', ( 0, y / 2, -.03 ), ( w, y, .04 ), 0, 0, '3a3630', lm=False )
	if kind == 'bread':
		for x in np.arange( -w / 2 + .3, w / 2 - .2, .46 ):
			with k.at( T( x, y, -d * .45 ) ): k.lathe( 'linen', [ ( 0, .004 ), ( .16, 0 ), ( .175, .01 ), ( .20, .115 ), ( .205, .125 ), ( .195, .125 ), ( .165, .02 ), ( 0, .015 ) ], 16, tint='a07a48' )
			for _ in range( 5 ):
				with k.at( T( x + r.uniform( -.09, .09 ), y + .10 + r.uniform( 0, .05 ), -d * .45 + r.uniform( -.09, .09 ) ), R( 'y', r.uniform( 0, 180 ) ), S( 1, .62, 1.7 ) ): k.lathe( 'bread', [ ( .055 * np.sin( a ), .055 - .055 * np.cos( a ) ) for a in np.linspace( 0, np.pi, 7 ) ], 10, tint='d8a870' )
	elif kind == 'books':
		for i, x in enumerate( np.arange( -w / 2 + .2, w / 2 - .15, .26 ) ):
			with k.at( T( x, y + .0, -d * .5 + .12 * ( i % 2 ) ), R( 'x', -16 ) ): k.box( 'cardcover', ( 0, .13, 0 ), ( .165, .24, .024 ), .001, 1, r.choice( ( '7a2a24', '24405c', 'c8b080', '3c5a40', 'a8501c', '202428', 'd8d2c4' ) ), lm=False ); pic_at( k, 'photo_*', .15, .20, 0, .14, .0127 )
		for q in range( 3 ): yy = 1.0 + q * .34; k.box( 'oak', ( 0, yy, -d - .5 ), ( w, .022, .24 ), .002, 1, None, 'x', lm=False ); books( k, -w / 2 + .02, w / 2 - .02, yy + .011, seed=int( r.integers( 1000 ) ), full=.9 ) if 0 else [ k.box( 'cardcover', ( x, yy + .13, -d - .5 ), ( .034, r.uniform( .19, .26 ), .17 ), 0, 0, r.choice( ( '6a2a24', '24384c', 'a89060', '3c5040', '8a4a20', '2a2c30', 'b8b2a4' ) ), lm=False ) for x in np.arange( -w / 2 + .04, w / 2 - .04, .037 ) ]
	elif kind in ( 'wine', 'jars', 'goods', 'antik', 'small' ):
		n = int( w / ( .16 if kind != 'small' else .34 ) )
		for i in range( n ):
			x = -w / 2 + ( i + .5 ) * w / n
			with k.at( T( x, y, -d * r.uniform( .3, .65 ) ) ):
				if kind == 'wine': k.lathe( 'bottle', [ ( 0, 0 ), ( .036, .001 ), ( .037, .008 ), ( .037, .18 ), ( .030, .21 ), ( .014, .235 ), ( .013, .29 ), ( .015, .295 ), ( 0, .298 ) ], 12, tint=r.choice( ( '1c2a18', '2a1c10', '30382a' ) ) ); k.lathe( 'paperplain', [ ( .0375, .06 ), ( .0375, .14 ) ], 12, tint=r.choice( ( 'd8d0ba', '2a2420', 'a83a2a' ) ) )
				elif kind == 'jars': h = r.uniform( .1, .2 ); k.lathe( 'glaze', [ ( 0, 0 ), ( .045, 0 ), ( .05, .01 ), ( .05, h ), ( .04, h + .02 ), ( .04, h + .03 ), ( .046, h + .035 ), ( .03, h + .06 ), ( 0, h + .065 ) ], 12, tint=r.choice( ( 'e4e2da', '3a5a7a', 'c8d4cc', '3a2a1a' ) ) )
				elif kind == 'goods': s = r.uniform( .8, 1.2 ); k.box( 'cardcover', ( 0, .12 * s, 0 ), ( .11, .24 * s, .07 ), .002, 1, r.choice( ( 'b8301c', 'd8a020', '2a5a9a', '3a7a3c', 'd8d4c8', '6a2a5a' ) ), lm=False )
				elif kind == 'antik': vase( k, int( r.integers( 99 ) ) ) if i % 3 else ball( k, .06, 'brass', None )
				else: k.box( 'acryl' if 0 else 'enamel', ( 0, .15, 0 ), ( .16, .30, .16 ), .004, 1, 'c8c8c4', lm=False ); k.box( 'chrome', ( 0, .33, 0 ), ( .11, .05, .04 ), .012, 2, lm=False )
	elif kind == 'plants': [ plant_( k, x, y, -d * r.uniform( .3, .7 ), r ) for x in np.arange( -w / 2 + .2, w / 2 - .1, .36 ) ]
	elif kind == 'screens':
		for x in np.arange( -w / 2 + .4, w / 2 - .3, .8 ): k.box( 'plastic', ( x, y + .32, -d * .5 ), ( .66, .40, .02 ), .004, 1, '101012', lm=False ); pic_at( k, 'tv_news' if r.random() < .6 else 'photo_*', .64, .37, x, y + .32, -d * .5 + .0105, mat='screen' if 0 else 'screen' )
	elif kind == 'toys': [ ( k.box( 'gloss', ( x, y + s / 2, -d * .5 ), ( s, s, s ), .006, 2, r.choice( ( 'c83a28', '2a5ab0', 'e0b020', '3a9048' ) ), lm=False ) if i % 2 else _in( k, T( x, y, -d * .4 ), ball, .08, 'gloss', r.choice( ( 'c83a28', '2a5ab0', 'e0b020' ) ) ) ) for i, x in enumerate( np.arange( -w / 2 + .2, w / 2 - .1, .27 ) ) for s in ( r.uniform( .08, .2 ), ) ]
	elif kind in ( 'cafe', 'lobby' ):
		for x in np.arange( -w / 2 + .55, w / 2 - .3, 1.15 ):
			with k.at( T( x, 0, -1.0 ) ): k.cyl( 'oak', ( 0, .735, 0 ), .32, .03, 'y', 24 ); k.cyl( 'iron', ( 0, .37, 0 ), .022, .72, 'y', 8, IRON ); k.cyl( 'iron', ( 0, .012, 0 ), .20, .02, 'y', 18, IRON ); [ _in( k, T( s * .12, .75, .05 ), mug ) for s in ( -1, 1 ) ]
			for s in ( -1, 1 ):
				with k.at( T( x + s * .02, 0, -1.0 + s * .62 ), R( 'y', 0 if s < 0 else 180 ) ): chair( k )
def _in( k, m, f, *a, **o ):
	with k.at( m ): f( k, *a, **o )
def plant_( k, x, y, z, r, s=1. ):
	with k.at( T( x, y, z ) ):
		h = r.uniform( .10, .2 ) * s; k.lathe( 'clay' if r.random() < .5 else 'glaze', [ ( 0, 0 ), ( h * .55, 0 ), ( h * .75, h ), ( h * .80, h ), ( h * .80, h * 1.1 ), ( h * .70, h * 1.1 ), ( h * .66, h * .9 ), ( 0, h * .9 ) ], 14, tint=r.choice( ( 'd8d4c8', '4a5a5c', 'a86a4a' ) ) ); g = r.choice( ( '2f4a24', '41582c', '5a6a38', '7a2a30' ) ); [ leaf( k, ( 0, h, 0 ), r.uniform( 0, 360 ), r.uniform( 30, 88 ), r.uniform( .16, .38 ) * s, r.uniform( .02, .06 ) * s, r.uniform( .3, 1.1 ), g, n=5 ) for _ in range( 18 ) ]
def shop( k, x0, w, h, name, plinth=.42, door=None, style=0, depth=4.2, awn=None, on=True ):  # x0 its left edge, the hole is w x h
	s, body, lt, font, what = SHOPS[ name ]; r = k.r; d = .22; mat = 'woodpaint' if style == 0 else 'metalpaint'; X = x0 + w; m = x0 + w / 2; door = ( r.choice( ( 0, 1, 2 ) ) if door is None else door ); dw = 1.05; fas = .52; H_ = h - fas; dx = { 0: x0 + dw / 2 + .10, 1: m, 2: X - dw / 2 - .10 }[ int( door ) ]
	# the room
	D = depth; wl = r.choice( ( '8a6a4a', '4a5a50', '9a8a70', '5a5048', '7a4a3a', '98a09a' ) ); quad( k, 'plaster', ( x0, 0, -D ), ( X, 0, -D ), ( X, h, -D ), ( x0, h, -D ), wl, True, .5 ); quad( k, 'plaster', ( x0, 0, -.1 ), ( x0, 0, -D ), ( x0, h, -D ), ( x0, h, -.1 ), wl, True, .5 ); quad( k, 'plaster', ( X, 0, -D ), ( X, 0, -.1 ), ( X, h, -.1 ), ( X, h, -D ), wl, True, .5 ); quad( k, r.choice( ( 'oak', 'terrazzo', 'tile_check' ) ), ( x0, .03, -.1 ), ( X, .03, -.1 ), ( X, .03, -D ), ( x0, .03, -D ), None, True, .5 ); quad( k, 'ceiling', ( x0, h, -D ), ( X, h, -D ), ( X, h, -.1 ), ( x0, h, -.1 ), 'dcd8d0', True, .4 )
	if on:
		n = max( 2, int( w / 1.6 ) )
		for i in range( n ):
			for zz in ( -.75, -2.6 ): x = x0 + ( i + .5 ) * w / n; glow( k, 'opal', [ ( 0, -.02 ), ( .055, -.02 ), ( .06, 0 ) ], 9000 if zz > -1 else 6000, 3000, 12, ( x, h - .01, zz ) ); k.light( ( x, h - .05, zz ), 430 if zz > -1 else 420, 3000, .05, 'baked', ( 0, -1, .12 ), 74, 'out' )
	with k.small( 2 ):
		for q in range( 5 ):  # shelves along the back
			yy = .55 + q * .46; k.box( 'oak', ( m, yy, -D + .16 ), ( w * .86, .03, .30 ), 0, 0, None, 'x', lm=False ); n = int( w * .86 / .17 ); fam = [ ( 'b86a3a', 'c8b88a', '4a6a6a' ), ( '8a3a2a', 'd8d2c4', '3a4a5a' ), ( 'c8a040', '5a6a3a', 'e0dcd0' ), ( '2a3a50', 'a8a49c', 'b84a30' ) ][ int( r.integers( 4 ) ) ]; hh = r.uniform( .16, .32 ); [ k.box( 'cardcover', ( m - w * .43 + ( i + .5 ) * w * .86 / n, yy + hh * z_ / 2 + .015, -D + .17 ), ( .13, hh * z_, .16 ), 0, 0, fam[ int( r.integers( 3 ) ) ], lm=False, skip='-z' ) for i in range( n ) for z_ in [ r.uniform( .75, 1.1 ) ] if r.random() < .88 ]
		[ k.box( 'oak', ( m + s_ * w * .43, 1.5, -D + .16 ), ( .04, 2.9, .32 ), 0, 0, None, 'y', lm=False ) for s_ in ( -1, 0, 1 ) ]
	k.box( 'oak', ( m + ( .5 if door < 2 else -.5 ), .50, -D + 1.35 ), ( min( 2.2, w * .5 ), 1.0, .6 ), .01, 2, None, 'x', lm=False )
	# the front: pilasters, sill, glass, door
	z = -d; frt = body; bars( k, mat, frt, [ ( x0, 0, x0 + .10, H_ ), ( X - .10, 0, X, H_ ), ( x0, H_, X, H_ + .06 ) ], z + .12, .14, .004 ); cells_ = []; a = x0 + .10; seg = [ ( x0 + .10, dx - dw / 2 ), ( dx + dw / 2, X - .10 ) ]
	for a, b in seg:
		if b - a < .25: continue
		quad( k, 'granite' if style else mat, ( a, 0, z + .10 ), ( b, 0, z + .10 ), ( b, plinth, z + .10 ), ( a, plinth, z + .10 ), '6a6864' if style else frt ); n = max( 1, int( round( ( b - a ) / 1.7 ) ) )
		if not style: [ k.box( mat, ( a + ( i + .5 ) * ( b - a ) / n, plinth / 2 + .02, z + .10 ), ( ( b - a ) / n - .16, plinth - .16, .024 ), .010, 2, frt, 'x', lm=False, skip='-z' ) for i in range( n ) ]
		k.box( mat, ( ( a + b ) / 2, plinth + .03, z + .10 ), ( b - a, .06, .18 ), .008, 2, frt, 'x', lm=False ); [ bars( k, mat, frt, [ ( a + i * ( b - a ) / n - .028, plinth + .06, a + i * ( b - a ) / n + .028, H_ ) ], z + .08, .08, .004 ) for i in range( 0, n + 1 ) ]; quad( k, 'shop', ( a, plinth + .06, z + .03 ), ( b, plinth + .06, z + .03 ), ( b, H_, z + .03 ), ( a, H_, z + .03 ) )
		if b - a > .7:
			with k.small(): _in( k, T( ( a + b ) / 2, 0, z - .02 ), goods, what, b - a - .08, .55, plinth + .02 )
	bars( k, mat, frt, [ ( dx - dw / 2, 0, dx - dw / 2 + .06, H_ ), ( dx + dw / 2 - .06, 0, dx + dw / 2, H_ ), ( dx - dw / 2, 2.22, dx + dw / 2, 2.30 ) ], z + .10, .10, .004 ); L = dw - .13; bars( k, mat, frt, [ ( dx - L / 2, .02, dx - L / 2 + .09, 2.2 ), ( dx + L / 2 - .09, .02, dx + L / 2, 2.2 ), ( dx - L / 2 + .09, .02, dx + L / 2 - .09, .30 ), ( dx - L / 2 + .09, 2.09, dx + L / 2 - .09, 2.2 ) ], z + .05, .045, .004 ); quad( k, 'shop', ( dx - L / 2 + .09, .30, z + .03 ), ( dx + L / 2 - .09, .30, z + .03 ), ( dx + L / 2 - .09, 2.09, z + .03 ), ( dx - L / 2 + .09, 2.09, z + .03 ) ); quad( k, 'shop', ( dx - dw / 2 + .06, 2.30, z + .03 ), ( dx + dw / 2 - .06, 2.30, z + .03 ), ( dx + dw / 2 - .06, H_, z + .03 ), ( dx - dw / 2 + .06, H_, z + .03 ) ); k.tube( 'steel', [ ( dx + L / 2 - .045, .95, z + .05 ), ( dx + L / 2 - .045, .95, z + .10 ), ( dx + L / 2 - .045, 1.45, z + .10 ), ( dx + L / 2 - .045, 1.45, z + .05 ) ], .012, 8, None, 1 ); k.box( 'granite', ( dx, .04, -.04 ), ( dw + .04, .09, .36 ), .008, 1, '98948c', 'x', lm=False ); _in( k, T( dx - .22, 1.55, z + .034 ), lambda k: k.pic( 'note_0', .12, .17 ) )
	# sign board
	k.box( mat, ( m, H_ + fas / 2 + .02, -.02 ), ( w, fas - .06, .16 ), .008, 2, body, 'x', lm=False, skip='-z' ); cornice( k, x0, X, h - .05, mat, body, .75 ); H = min( .27, ( w - .8 ) / max( width( s, 1, font, .10 ), .1 ) ); lit = style == 1 or r.random() < .35
	with k.at( T( m, H_ + .09 + ( .30 - H ) / 2 * .9, .065 ) ): letters( k, s, H, 'brass' if name in ( 'pub', 'antik' ) else 'metalpaint', lt, font, .035, .10, lit=900 if lit and on else 0. )
	if lit and on: k.light( ( m, H_ + .24, .16 ), 160, 3500, .1, 'baked', ( 0, 0, 1 ), 88, 'out' )
	elif on: [ ( k.tube( 'iron', [ ( x, h + .02, .0 ), ( x, h + .10, .16 ), ( x, h + .06, .40 ), ( x, h - .02, .44 ) ], .008, 5, IRON, 3 ), k.lathe( 'iron', [ ( .02, .07 ), ( .035, .05 ), ( .07, .0 ), ( .066, .002 ), ( .03, .045 ) ], 10, ( x, h - .06, .44 ), IRON ), k.light( ( x, h - .06, .43 ), 190, 2700, .03, 'baked', ( 0, -.9, -.45 ), 60, 'out' ) ) for x in np.linspace( x0 + w * .2, X - w * .2, max( 2, int( w / 1.8 ) ) ) ]
	if awn is None: awn = r.random() < .45 and what not in ( 'office', 'screens' )
	if awn: awning( k, x0 + .1, X - .1, H_ + .10, 1.25, body if lt == 'x' else r.choice( ( '6a2622', '24443a', 'c8c0a8', '2a3a50' ) ) )
def awning( k, x0, x1, y, d, tint, drop=.55 ):  # cloth between a roller and a front bar; sags a little between its arms
	n = max( 8, int( ( x1 - x0 ) * 6 ) ); u = np.linspace( 0, 1, n ); v = np.linspace( 0, 1, 7 ); sag = lambda a, b: -.035 * np.sin( np.pi * b ) - .006 * np.sin( a * ( x1 - x0 ) * 9 ) * b; P = np.array( [ [ ( x0 + a * ( x1 - x0 ), y - drop * b + sag( a, b ), .08 + d * b ) for a in u ] for b in v ] ); st = np.array( [ [ ( a * ( x1 - x0 ), b * 1.4 ) for a in u ] for b in v ] ); k.grid( 'ripstop', P, st, tint=tint ); k.grid( 'ripstop', P - ( 0, .003, 0 ), st, tint=tint, flip=True ); f = P[ -1 ]; sc = np.array( [ .16 + .035 * abs( np.sin( a * ( x1 - x0 ) * np.pi / .30 ) ) for a in u ] ); w = np.array( [ .015 * np.sin( a * ( x1 - x0 ) * 7 ) for a in u ] ); Q = np.stack( [ f, f + np.stack( [ 0 * sc, -sc, w ], 1 ) ] ); k.grid( 'ripstop', Q, tint=tint ); k.grid( 'ripstop', Q - ( 0, 0, .003 ), tint=tint, flip=True ); k.tube( 'rail', [ f[ 0 ], f[ -1 ] ], .018, 6, 'b0b0ac', 1 ); k.cyl( 'metalpaint', ( ( x0 + x1 ) / 2, y + .02, .09 ), .065, x1 - x0, 'x', 10, 'c8c4b8' ); [ k.tube( 'rail', [ ( x, y - .5, .02 ), ( x, y - drop * .55 - .12, d * .55 ), ( x, y - drop, .08 + d ) ], .012, 5, 'b0b0ac', 1 ) for x in ( x0 + .12, x1 - .12 ) ]
def basement( k, x, w, wall ): k.box( 'granite', ( x, .30, .0 ), ( w + .16, .36, .06 ), .01, 1, '8a867e', lm=False ); quad( k, 'pane', ( x - w / 2, .18, .034 ), ( x + w / 2, .18, .034 ), ( x + w / 2, .42, .034 ), ( x - w / 2, .42, .034 ) ); k.out[ -1 ][ 'C' ][ : ] = ( .02, .5, .5, .9 ); [ k.cyl( 'rail', ( x - w / 2 + i * w / 6, .30, .045 ), .008, .24, 'y', 5, IRON ) for i in range( 7 ) ]
# ---------------------------------------------------------------- houses
def house( k, x0, z0, ang, w, spec ):  # spec: style floors ground colour num shops seed on
	r = np.random.default_rng( spec.get( 'seed', 1 ) ); old = k.r; k.r = r; k.no = spec.get( 'no', '' )
	with k.at( T( x0, 0, z0 ), R( 'y', ang ) ): top = STYLES[ spec[ 'style' ] ]( k, w, spec, r )
	k.r = old; return top
def axes( w, n, m=.0 ): return [ m + ( w - 2 * m ) * ( i + .5 ) / n for i in range( n ) ]
def ground( k, w, h, s, r, wall_, mat_top, who, plinth=( 'granite', '7c7a75', .62 ), ax=None, ww=1.15 ):  # shops, a door and windows along the foot of the house; returns holes
	parts = s.get( 'shops', [] ); num = s.get( 'num', 1 ); holes = []; x = .55; do = s.get( 'door', 'l' ); P = []; dw = 1.42; dh = h - .75; free = w - 1.1 - ( dw + .9 )
	if s.get( 'gate' ):  # a way through the house, wide enough for a lorry
		gw, gh = s[ 'gate' ]; side = ( w - gw ) / 2; holes.append( ( side, gw, 0, gh ) ); P += [ ( 'win', side / 2 ), ( 'win', w - side / 2 ) ]; do = '-'; parts = []
	elif do == 'l': P.append( ( 'door', x + .35 + dw / 2 ) ); x += dw + .95
	if s.get( 'gate' ): pass
	elif parts:
		sw = free / len( parts )
		for q in parts: P.append( ( 'shop', x, sw - .45, q ) ); x += sw
	else:
		n = max( 1, int( free / 1.75 ) ); P += [ ( 'win', x + ( i + .5 ) * free / n ) for i in range( n ) ]; x += free
	if do == 'r': P.append( ( 'door', x + .45 + dw / 2 ) )
	for p in P:
		if p[ 0 ] == 'door': holes.append( ( p[ 1 ] - dw / 2, dw, 0, dh ) )
		if p[ 0 ] == 'shop': holes.append( ( p[ 1 ], p[ 2 ], 0, h - .42 ) )
		if p[ 0 ] == 'win': holes.append( ( p[ 1 ] - ww / 2, ww, 1.05, h - 1.75 ) )
	yield holes
	on = s.get( 'on', .55 ) > 0
	for p in P:
		if p[ 0 ] == 'door': portal( k, p[ 1 ], dw, dh, num, *wall_, leaf_=r.choice( ( '2f3a34', '3a2018', '20303f', '5a2a24', '2c2c2c', '4a3a28' ) ), lit=on )
		if p[ 0 ] == 'shop': shop( k, p[ 1 ], p[ 2 ], h - .42, p[ 3 ], style=s.get( 'shopstyle', 0 ), on=on )
		if p[ 0 ] == 'win': window_( k, p[ 1 ] - ww / 2, 1.05, ww, h - 1.75, who.pane(), 'T', .18, s.get( 'fr', 'e4e1d8' ), wall_, True )
	if plinth: hs = sorted( ( a, a + b ) for a, b, y, e in holes if y < .5 ); e = 0.; [ None for _ in () ]
	if plinth:
		for a, b in hs + [ ( w, w ) ]:
			if a - e > .06:
				a2 = a - ( .17 if a < w and any( abs( q[ 1 ] - dw / 2 - a ) < .01 for q in P if q[ 0 ] == 'door' ) else 0 ); e2 = e + ( .17 if e > 0 and any( abs( q[ 1 ] + dw / 2 - e ) < .01 for q in P if q[ 0 ] == 'door' ) else 0 )
				if a2 - e2 > .05: k.box( plinth[ 0 ], ( ( a2 + e2 ) / 2, plinth[ 2 ] / 2, .025 ), ( a2 - e2, plinth[ 2 ], .07 ), .010, 2, plinth[ 1 ], 'x', lm=False, skip='-z' )
			e = b
		for p in P:
			if p[ 0 ] == 'win' and r.random() < .6: basement( _sh( k ), p[ 1 ], .8, wall_ )
def _sh( k ): return k
def side_walls( k, w, dp, top, mat='brick', tint='b8a898', gate=None ):  # fire walls and the back, seen from yards and from the air. k.no: sides that belong to the other front of a corner house
	no = getattr( k, 'no', '' )
	if 'l' not in no: quad( k, mat, ( 0, 0, -dp ), ( 0, 0, 0 ), ( 0, top, 0 ), ( 0, top, -dp ), tint )
	if 'r' not in no: quad( k, mat, ( w, 0, 0 ), ( w, 0, -dp ), ( w, top, -dp ), ( w, top, 0 ), tint )
	if not gate: quad( k, mat, ( w, 0, -dp ), ( 0, 0, -dp ), ( 0, top, -dp ), ( w, top, -dp ), tint )
	else:  # the back with its opening, the passage: plastered walls, a vault of beams, granite at the foot against the wheels
		gw, gh = gate; a, b = ( w - gw ) / 2, ( w + gw ) / 2; quad( k, mat, ( a, 0, -dp ), ( 0, 0, -dp ), ( 0, gh, -dp ), ( a, gh, -dp ), tint ); quad( k, mat, ( w, 0, -dp ), ( b, 0, -dp ), ( b, gh, -dp ), ( w, gh, -dp ), tint ); quad( k, mat, ( w, gh, -dp ), ( 0, gh, -dp ), ( 0, top, -dp ), ( w, top, -dp ), tint )
		quad( k, 'stucco', ( a, 0, 0 ), ( a, 0, -dp ), ( a, gh, -dp ), ( a, gh, 0 ), 'b8ae9c' ); quad( k, 'stucco', ( b, 0, -dp ), ( b, 0, 0 ), ( b, gh, 0 ), ( b, gh, -dp ), 'b8ae9c' ); quad( k, 'stucco', ( a, gh, 0 ), ( a, gh, -dp ), ( b, gh, -dp ), ( b, gh, 0 ), 'c8c0b0' )
		for z in np.arange( 1.2, dp, 2.15 ): k.box( 'iron', ( w / 2, gh - .13, -z ), ( gw, .26, .22 ), .006, 1, '3a3a38', 'x', lm=False )
		for x in ( a + .16, b - .16 ): k.box( 'granite', ( x, .22, -dp / 2 ), ( .32, .44, dp + .1 ), .03, 2, '8a867c', 'z', lm=False )
		for x in ( a - .22, b + .22 ): k.box( 'granite', ( x, gh / 2, .03 ), ( .44, gh, .16 ), .02, 2, 'c2b69c', 'y', lm=False, skip='-z' )
		k.box( 'granite', ( w / 2, gh + .24, .04 ), ( gw + 1.1, .48, .20 ), .02, 2, 'c2b69c', 'x', lm=False, skip='-z' ); keystone( k, w / 2, gh + .02, 'granite', 'c2b69c', .7 )
def brick_house( k, w, s, r ):  # 1880s: red brick with bands of pale stone, three windows in a row, every floor a little lower
	fl = s.get( 'floors', 4 ); n = s.get( 'n', max( 2, int( w / 2.6 ) ) ); col = s.get( 'colour', 'f0e0d8' ); st_ = s.get( 'stone', 'c2b69c' ); who = Lives( r, s.get( 'on', .55 ) ); hs = [ 4.1 if not s.get( 'gate' ) else 5.9 ] + [ 3.55, 3.35, 3.1, 2.9, 2.8 ][ :fl - 1 ]; fr = s.get( 'fr', 'dcd8cc' ); W = ( 'brick', col ); H_ = sum( hs ); dp = 11.; g = ground( k, w, hs[ 0 ], s, r, W, None, who ); holes = next( g ); ax = axes( w, n, .25 ); y = hs[ 0 ]; ws = 1.18; wins = []
	for i, h in enumerate( hs[ 1: ] ): wh = h - 1.22; wins += [ ( x, y + .78, ws, wh, i ) for x in ax ]; y += h
	wall( k, 'brick', col, w, H_, holes + [ ( x - a / 2, a, yy, b ) for x, yy, a, b, i in wins ], uv0=( r.uniform( 0, 2 ), 0 ) ); [ None for _ in g ]
	for x, yy, a, b, i in wins:
		window_( k, x - a / 2, yy, a, b, who.pane(), 'X' if i < 2 else 'T', .20, fr, W, False, 'granite', st_ ); k.box( 'granite', ( x, yy + b + .14, .012 ), ( a + .34, .28, .05 ), .008, 1, st_, 'x', lm=False, skip='-z' ); keystone( k, x, yy + b - .02, 'granite', st_, .38 )
		if i < 2: [ k.box( 'granite', ( x + q * ( a / 2 + .08 ), yy + b * t, .008 ), ( .17, .24, .04 ), .006, 1, st_, lm=False, skip='-z' ) for q in ( -1, 1 ) for t in ( .02, .34, .66 ) ]
		if i == 0 and s.get( 'ped', 0 ): cornice( k, x - a / 2 - .2, x + a / 2 + .2, yy + b + .34, 'granite', st_, .9 )
	y = 0
	for i, h in enumerate( hs ):
		y += h
		if i < len( hs ) - 1: cornice( k, 0, w, y - ( .20 if i else .12 ), 'granite', st_, .9 if i else 1.5 )
	quoins( k, 0, .7, H_ - .4, 1, 'granite', st_ ); quoins( k, w, .7, H_ - .4, -1, 'granite', st_ )
	with k.small( 2 ): dentils( k, .06, w - .06, H_ - .30, 'granite', st_ )
	if 1: cornice( k, 0, w, H_ - .16, 'granite', st_, 2.3 ); gutter( k, .0, w, H_ + .27, .28, .16 if s.get( 'door', 'l' ) == 'r' else w - .16 ); side_walls( k, w, dp, H_ + .2, gate=s.get( 'gate' ) )
	if s.get( 'balc' ): x = ax[ n // 2 ]; balcony( k, x - 1.15, x + 1.15, hs[ 0 ] + .72, .9 )
	return roof( k, w, dp, H_ + .2, s.get( 'roof', 'mansard' ), s.get( 'rmat', 'slate' ), None, ax[ ::1 ] if n < 5 else ax[ ::2 ], who, fr )
def stucco_house( k, w, s, r ):  # 1890s: grooved ground floor, hoods over the tall windows, a bay or balconies in the middle, brackets under the eaves
	fl = s.get( 'floors', 5 ); n = s.get( 'n', max( 3, int( w / 2.35 ) ) ); col = s.get( 'colour', 'd9c7a4' ); st_ = s.get( 'stone', 'e6e0d0' ); who = Lives( r, s.get( 'on', .55 ) ); hs = [ 4.3 ] + [ 3.7, 3.5, 3.3, 3.1, 2.9 ][ :fl - 1 ]; fr = s.get( 'fr', 'e8e4da' ); H_ = sum( hs ); dp = 12.; base = s.get( 'base', 'b8ac94' ); W = ( 'stucco', col ); g = ground( k, w, hs[ 0 ], s, r, ( 'stucco', base ), None, who ); holes = next( g ); c = wall( k, 'stucco', base, w, H_, holes, 0., hs[ 0 ] ); y = hs[ 0 ]; ax = axes( w, n, .3 ); wins = []; ws = 1.16; bay = s.get( 'bay' )
	for i, h in enumerate( hs[ 1: ] ): wh = h - 1.12; wins += [ ( x, y + .70, ws, wh, i, j ) for j, x in enumerate( ax ) if not ( bay and j == n // 2 and 0 < i + 1 <= bay ) ]; y += h
	bw = 2.5; bh = [ ( ax[ n // 2 ] - bw / 2 + .1, bw - .2, hs[ 0 ] + .3, sum( hs[ 1:bay + 1 ] ) - .4 ) ] if bay else []; wall( k, 'stucco', col, w, H_, [ ( x - a / 2, a, yy, b ) for x, yy, a, b, i, j in wins ] + bh, hs[ 0 ], H_, 0., c, ( r.uniform( 0, 2 ), 0 ) ); [ None for _ in g ]
	for yy in np.arange( .95, hs[ 0 ] - .5, .42 ):  # grooves
		e = 0.
		for a, b in sorted( ( p, p + q ) for p, q, y0, hh in holes if y0 < yy < y0 + hh ) + [ ( w, w ) ]:
			if a - e > .05: k.box( 'stucco', ( ( a + e ) / 2, yy + .20, .012 ), ( a - e - .0, .385, .05 ), .014, 2, base, 'x', lm=False, skip='-z' )
			e = b
	for x, yy, a, b, i, j in wins:
		window_( k, x - a / 2, yy, a, b, who.pane(), s.get( 'win', 'T' ), .16, fr, W, False, 'zinc', None ); surround( k, x - a / 2, yy, a, b, 'stucco', st_ )
		if i == 0: cornice( k, x - a / 2 - .22, x + a / 2 + .22, yy + b + .30, 'stucco', st_, 1. ); [ console( k, x + q * ( a / 2 + .06 ), yy + b + .30, 'stucco', st_, .10, .28 ) for q in ( -1, 1 ) ]; pediment( k, x - a / 2 - .20, x + a / 2 + .20, yy + b + .47, 'stucco', st_, j % 2 ) if s.get( 'ped', 1 ) else None
		elif i == 1: cornice( k, x - a / 2 - .18, x + a / 2 + .18, yy + b + .17, 'stucco', st_, .8 )
		else: keystone( k, x, yy + b - .01, 'stucco', st_, .26, .13, .09 )
		if s.get( 'balc' ) and i in ( 0, 1, 2 ) and j in ( 0, n - 1 ): balcony( k, x - .98, x + .98, yy - .06, .8, 1 )
	cornice( k, 0, w, hs[ 0 ] - .10, 'stucco', st_, 1.6 ); cornice( k, 0, w, hs[ 0 ] + hs[ 1 ] - .05, 'stucco', st_, .9 )
	if bay:  # an oriel over some floors, on scrolled feet
		x = ax[ n // 2 ]; y0 = hs[ 0 ] + .12; y1 = hs[ 0 ] + sum( hs[ 1:bay + 1 ] ) - .1; p = .85; c1, c2 = .72, bw / 2
		F = [ ( ( -c2, 0 ), ( -c1, p ) ), ( ( -c1, p ), ( c1, p ) ), ( ( c1, p ), ( c2, 0 ) ) ]; yy = y0
		for i in range( bay ):
			h = hs[ i + 1 ]
			for ( xa, za ), ( xb, zb ) in F:
				l = np.hypot( xb - xa, zb - za ); a = np.degrees( np.arctan2( -( zb - za ), xb - xa ) )
				with k.at( T( x + xa, yy, za ), R( 'y', a ) ): q = l - .30; wall( k, 'stucco', col, l, h, [ ( .15, q, .62, h - 1.10 ) ] ); window_( k, .15, .62, q, h - 1.10, who.pane(), 'T' if q > 1 else 'sash', .10, fr, W, False, 'zinc', None ); cornice( k, 0, l, h - .16, 'stucco', st_, .8, back=False ); k.box( 'stucco', ( l / 2, .30, .01 ), ( l - .26, .36, .03 ), .010, 1, st_, lm=False, skip='-z' )
			yy += h
		out = [ ( x + c2 + .05, 0 ), ( x + c1 + .04, p + .06 ), ( x - c1 - .04, p + .06 ), ( x - c2 - .05, 0 ) ]; k.poly( 'zinc', [ ( a, b ) for a, b in out ], ( 0, yy + .02, 0 ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ) ); a = np.linspace( 0, 1, 7 ); k.grid( 'stucco', np.array( [ [ ( x + ( u - x ) * ( .25 + .75 * np.sin( t * np.pi / 2 ) ), y0 - .75 * ( 1 - t ) ** 1.3, v * np.sin( t * np.pi / 2 ) ) for u, v in out ] for t in a ] ), tint=st_, flip=True ); railing( k, [ ( u, v ) for u, v in out ][ ::-1 ], .9, y=yy, deco=1 )
	cornice( k, 0, w, H_ - .62, 'stucco', st_, .7 ); [ console( k, x, H_ - .02, 'stucco', st_, .13, .42, .36 ) for x in np.linspace( .2, w - .2, max( 4, int( w / .75 ) ) ) ]; cornice( k, 0, w, H_ - .05, 'stucco', st_, 2.9 ); gutter( k, 0, w, H_ + .49, .36, w - .14 if s.get( 'door', 'l' ) == 'l' else .14 ); side_walls( k, w, dp, H_ + .42 )
	return roof( k, w, dp, H_ + .42, s.get( 'roof', 'mansard' ), s.get( 'rmat', 'pantile' ), None, ax if n < 5 else ax[ ::2 ], who, fr )
def plain_house( k, w, s, r ):  # 1930s: smooth walls, wide windows round the corner of a stair, thin balconies
	fl = s.get( 'floors', 5 ); col = s.get( 'colour', 'cfc8b6' ); who = Lives( r, s.get( 'on', .55 ) ); hs = [ 4.0 ] + [ 3.0 ] * ( fl - 1 ); H_ = sum( hs ); dp = 11.; fr = s.get( 'fr', '4a4a48' ); W = ( s.get( 'mat', 'stucco' ), col ); g = ground( k, w, hs[ 0 ], s, r, W, None, who, ( 'terrazzo', '6a6a68', .5 ) ); holes = next( g ); wins = []; y = hs[ 0 ]; sx = w * .5; m = max( 1, int( ( w / 2 - 1.2 ) / 2.6 ) )
	for i, h in enumerate( hs[ 1: ] ): wins += [ ( x, y + .86, 2.05, 1.5, i ) for x in [ .5 + ( q + .5 ) * ( w / 2 - 1.3 ) / m for q in range( m ) ] + [ w - .5 - ( q + .5 ) * ( w / 2 - 1.3 ) / m for q in range( m ) ] ]; y += h
	strip = ( sx - .55, 1.1, hs[ 0 ] + .4, H_ - hs[ 0 ] - 1.2 ); wall( k, W[ 0 ], col, w, H_, holes + [ ( x - a / 2, a, yy, b ) for x, yy, a, b, i in wins ] + [ strip ], uv0=( r.uniform( 0, 2 ), 0 ) ); [ None for _ in g ]
	for x, yy, a, b, i in wins:
		window_( k, x - a / 2, yy, a, b, who.pane(), 'tilt', .14, fr, W, False, 'zinc', None, 'metalpaint' )
	q = who.pane( False ); window_( k, *( strip[ 0 ], strip[ 2 ], strip[ 1 ], strip[ 3 ] ), ( .5, .45, .3, .1 ), 'one', .10, fr, W, False, 'zinc', None, 'metalpaint' ); [ bars( k, 'metalpaint', fr, [ ( strip[ 0 ], yy, strip[ 0 ] + 1.1, yy + .06 ) ], -.02, .06 ) for yy in np.arange( strip[ 2 ] + .8, strip[ 2 ] + strip[ 3 ], .8 ) ]
	for i in range( 1, fl ):
		yy = sum( hs[ :i ] ) + .55; side = 1 if s.get( 'bside', 1 ) > 0 else -1; x = wins[ 0 ][ 0 ] if side > 0 else wins[ m ][ 0 ]; t = np.linspace( 0, np.pi / 2, 7 ); d = 1.05; a, b = x - 1.45, x + 1.45; out = [ ( a, 0 ) ] + [ ( a + .5 - .5 * np.cos( q ), d - .5 + .5 * np.sin( q ) ) for q in t ] + [ ( b - .5 + .5 * np.sin( q ), d - .5 + .5 * np.cos( q ) ) for q in t ] + [ ( b, 0 ) ]
		if not s.get( 'balc', 1 ): break
		P = np.array( [ [ ( u, y_, v ) for u, v in out ] for y_ in ( yy - .14, yy ) ] ); k.grid( 'stucco', P, tint=col ); k.poly( 'concrete', out[ ::-1 ], ( 0, yy, 0 ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ), '8a867e' ); k.poly( 'stucco', out, ( 0, yy - .14, 0 ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, -1, 0 ), col ); [ k.tube( 'rail', [ ( u * .985 + x * .015, yy + z, v * .97 ) for u, v in out ], .013 if z < .9 else .02, 5, 'b8b8b4', 1 ) for z in ( .18, .36, .54, .72, .98 ) ]
	k.box( 'stucco', ( w / 2, H_ - .08, .10 ), ( w, .16, .24 ), .01, 1, col, lm=False, skip='-z' ); gutter( k, 0, w, H_ - .02, .22, .12 if s.get( 'door', 'l' ) == 'r' else w - .12 ); side_walls( k, w, dp, H_ ); return roof( k, w, dp, H_, s.get( 'roof', 'flat' ), s.get( 'rmat', 'pantile' ), col, [], who, fr )
def modern_house( k, w, s, r ):  # 2020s infill: long dark bricks, deep windows as tall as the floor, one of them glows
	fl = s.get( 'floors', 5 ); who = Lives( r, s.get( 'on', .6 ) ); hs = [ 4.4 ] + [ 3.25 ] * ( fl - 1 ); H_ = sum( hs ); dp = 12.; W = ( 'clinker', s.get( 'colour', 'ffffff' ) ); fr = '2a2826'; s = dict( s, shopstyle=1, fr=fr ); n = max( 2, int( w / 2.5 ) ); g = ground( k, w, hs[ 0 ], s, r, W, None, who, None ); holes = next( g ); y = hs[ 0 ]; wins = []; step = w / n
	for i, h in enumerate( hs[ 1: ] ): wins += [ ( step * ( q + .5 ) + ( .28 if ( i + q ) % 2 else -.28 ), y + .32, 1.25 if ( i + q ) % 3 else 1.55, h - .72, i ) for q in range( n ) ]; y += h
	wall( k, 'clinker', W[ 1 ], w, H_, holes + [ ( x - a / 2, a, yy, b ) for x, yy, a, b, i in wins ], uv0=( r.uniform( 0, 2 ), 0 ) ); [ None for _ in g ]
	for x, yy, a, b, i in wins: window_( k, x - a / 2, yy, a, b, who.pane(), 'one' if a < 1.4 else 'tilt', .32, fr, W, False, 'zinc', '4a4a4a', 'metalpaint' ); quad( k, 'shop', ( x - a / 2 + .03, yy + .10, -.05 ), ( x + a / 2 - .03, yy + .10, -.05 ), ( x + a / 2 - .03, yy + 1.0, -.05 ), ( x - a / 2 + .03, yy + 1.0, -.05 ) ); k.box( 'steel', ( x, yy + 1.0, -.05 ), ( a - .03, .03, .03 ), .003, 1, lm=False )
	k.box( 'zinc', ( w / 2, H_ + .03, -.1 ), ( w, .06, .5 ), .004, 1, '4a4a4a', lm=False ); k.box( 'metalpaint', ( w / 2, hs[ 0 ] - .16, .02 ), ( w, .24, .08 ), .004, 1, '2a2826', lm=False, skip='-z' ); side_walls( k, w, dp, H_, 'clinker', None ); top = roof( k, w, dp, H_ - .3, 'flat', None, '3a3836', [], who, fr )
	return top
STYLES = dict( brick=brick_house, stucco=stucco_house, plain=plain_house, modern=modern_house )
