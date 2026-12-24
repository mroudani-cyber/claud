# things.py : what stands, lies and hangs in homes. Each thing stands on y = 0 with its back at z = 0 and looks towards +z, unless told otherwise.
from soft import *
W_ = 'woodpaint'
def pic_at( k, name, w, h, x, y, z, *m, **kw ):
	with k.at( T( x, y, z ), *m ): k.pic( name, w, h, **kw )
def flat_pic( k, name, w, h, x, y, z, rot=0, **kw ): pic_at( k, name, w, h, x, y, z, R( 'y', rot ), R( 'x', -90 ), **kw )
# ---- small things
def book( k, h, t, d, tint, spine='spine_*' ):  # stands, spine to +z, left edge at 0
	c = np.array( hexc( tint ) ); w = .0022; k.box( 'cardcover', ( t / 2, h / 2, d - w / 2 ), ( t, h, w ), 0, 0, c, uvr=True ); [ k.box( 'cardcover', ( x, h / 2, d / 2 ), ( w, h, d ), 0, 0, c, skip='' ) for x in ( w / 2, t - w / 2 ) ]; k.box( 'paperplain', ( t / 2, h / 2, d / 2 - .002 ), ( t - 2 * w, h - .006, d - .008 ), 0, 0, 'e8dfc8', skip='+z' )
	with k.at( T( t / 2, h / 2, d + .0004 ), R( 'z', -90 ) ): k.pic( spine, h * .96, t * .96 )
def books( k, x0, x1, y, dmax=.22, hmax=.26, seed=0, full=1. ):
	r = np.random.default_rng( seed ); x = x0; pal = [ '702a26', '26364a', 'd8ccb2', '34463a', '1e1e20', 'b08038', '5a4030', '8a9a9c', 'e4e0d6', '4c4058', '7c4a34', '48606a' ]; run = 0
	while x < x1 - .02:
		if run <= 0: run = r.integers( 3, 12 ); h0 = r.uniform( .17, hmax ); d0 = min( h0 * .72, dmax )
		run -= 1
		if r.random() > full: x += r.uniform( .04, .18 ); continue
		t = r.uniform( .012, .042 ); h = min( hmax, h0 * r.uniform( .93, 1.05 ) ); d = min( dmax, d0 * r.uniform( .92, 1.05 ) )
		if x + t > x1: break
		if r.random() < .06 and x + .13 < x1:  # some lie flat
			with k.at( T( x, y, .01 + r.uniform( 0, .02 ) ) ):
				yy = 0
				for _ in range( r.integers( 2, 5 ) ):
					t2 = r.uniform( .012, .032 )
					if yy + t2 > hmax: break
					with k.at( T( 0, yy + t2, 0 ), R( 'z', -90 ) ): book( k, min( .20, x1 - x - .005 ), t2, d * r.uniform( .9, 1 ), pal[ r.integers( len( pal ) ) ] )
					yy += t2
			x += .205; continue
		lean = r.uniform( 3, 9 ) if ( r.random() < .05 and x + t + .05 < x1 ) else 0
		with k.at( T( x + ( h * np.sin( np.radians( lean ) ) if lean else 0 ), y, r.uniform( .004, .03 ) ), R( 'z', lean ) ): book( k, h, t, d, pal[ r.integers( len( pal ) ) ] )
		x += t + ( h * np.sin( np.radians( lean ) ) if lean else 0 ) + r.uniform( .0004, .0015 )
def mug( k, tint='d8d4ca', r=.041, h=.095, ang=0 ):
	k.lathe( 'glaze', [ ( 0, .004 ), ( r * .7, .004 ), ( r * .74, 0 ), ( r * .82, 0 ), ( r * .97, .008 ), ( r, .02 ), ( r, h - .004 ), ( r - .001, h - .001 ), ( r - .0025, h ), ( r - .004, h - .002 ), ( r - .0045, .02 ), ( r * .7, .008 ), ( 0, .007 ) ], 28, tint=tint )
	with k.at( R( 'y', ang ) ): k.tube( 'glaze', [ ( r - .002, h * .82, 0 ), ( r + .020, h * .84, 0 ), ( r + .031, h * .58, 0 ), ( r + .022, h * .30, 0 ), ( r - .002, h * .22, 0 ) ], .0055, 8, tint, 5, flat=1.5 )
def cup_of( k, tint='d8d4ca', what='3a2214', **kw ): mug( k, tint, **kw ); k.lathe( 'liquid', [ ( .0365, .070 ), ( 0, .070 ) ], 24, tint=what )
def plate( k, r=.13, tint='e2dfd6' ): k.lathe( 'glaze', [ ( 0, .003 ), ( r * .55, .003 ), ( r * .56, 0 ), ( r * .60, 0 ), ( r * .66, .006 ), ( r * .97, .021 ), ( r, .0235 ), ( r * .99, .025 ), ( r * .92, .0225 ), ( r * .66, .0105 ), ( r * .55, .0075 ), ( 0, .007 ) ], 40, tint=tint )
def bowl( k, r=.08, h=.06, tint='c8d0cc' ): k.lathe( 'glaze', [ ( 0, .003 ), ( r * .4, .003 ), ( r * .42, 0 ), ( r * .5, 0 ), ( r * .52, .005 ), ( r * .8, h * .42 ), ( r * .95, h * .8 ), ( r, h - .002 ), ( r - .002, h ), ( r - .004, h - .002 ), ( r * .90, h * .78 ), ( r * .74, h * .45 ), ( r * .45, .011 ), ( 0, .008 ) ], 36, tint=tint )
def tumbler( k, r=.036, h=.11 ): k.lathe( 'glass', [ ( 0, 0 ), ( r * .82, 0 ), ( r * .86, .003 ), ( r, h - .001 ), ( r - .001, h ), ( r - .002, h - .001 ), ( r * .82, .012 ), ( 0, .010 ) ], 24 )
def bottle( k, kind='wine_0', gl='1c2a18', h=.30, r=.037, full=True ): k.lathe( 'bottle', [ ( 0, .006 ), ( r * .7, 0 ), ( r * .95, .002 ), ( r, .008 ), ( r, h * .60 ), ( r * .93, h * .66 ), ( r * .5, h * .76 ), ( r * .40, h * .82 ), ( r * .38, h * .94 ), ( r * .46, h * .945 ), ( r * .46, h * .97 ), ( r * .38, h * .975 ), ( r * .37, h ), ( 0, h ) ], 24, tint=gl ); label( k, kind, r + .0004, h * .16, h * .48, 150 )
def label( k, name, r, y0, y1, deg=300, turn=0 ): x0, a, x1, b = cell( name, k.r ); n = 24; t = np.radians( np.linspace( -deg / 2, deg / 2, n ) + turn ); s = -1 if np.linalg.det( k.M[ :3, :3 ] ) < 0 else 1; u = np.linspace( 0, 1, n ) if s > 0 else np.linspace( 1, 0, n ); P = np.stack( [ np.stack( [ r * np.sin( t ), np.full( n, y ), r * np.cos( t ) ], -1 ) for y in ( y1, y0 ) ] ); U = np.stack( [ np.stack( [ x0 + ( x1 - x0 ) * u, np.full( n, v ) ], -1 ) for v in ( a, b ) ] ); k.grid( 'print', P, U, uvr=False, flip=True )
def can( k, name='can_tomato', r=.037, h=.11 ): k.lathe( 'steel', [ ( 0, .003 ), ( r * .92, .003 ), ( r * .95, 0 ), ( r, .001 ), ( r, .004 ), ( r * .985, .006 ), ( r * .985, h - .006 ), ( r, h - .004 ), ( r, h - .001 ), ( r * .96, h ), ( r * .93, h - .004 ), ( 0, h - .004 ) ], 28 ); label( k, name, r, .007, h - .007, 358 )
def packet( k, name, w, h, d, open_=False ): k.box( 'cardcover', ( 0, h / 2, 0 ), ( w, h, d ), .0012, 1, 'cfcac0' ); x = cell( name, k.r ); [ pic_at( k, name, w - .001, h - .001, 0, h / 2, 0, R( 'y', a ), T( 0, 0, d / 2 + .0004 ) ) for a in ( 0, 180 ) ]; [ pic_at( k, name, d - .001, h - .001, 0, h / 2, 0, R( 'y', a ), T( 0, 0, w / 2 + .0004 ), at=[ x[ 0 ], x[ 1 ] + ( x[ 3 ] - x[ 1 ] ) * .4, x[ 0 ] + ( x[ 2 ] - x[ 0 ] ) * .3, x[ 3 ] ] ) for a in ( 90, -90 ) ]
def fruit( k, r=.038, tint='a83a24', dim=.25, sq=.92 ): t = np.linspace( 0, np.pi, 14 ); k.lathe( 'fruit', [ ( r * np.sin( a ) * ( 1 + .06 * np.sin( a ) ), r * sq - r * sq * np.cos( a ) - r * dim * ( np.exp( -( ( np.pi - a ) / .35 ) ** 2 ) - .5 * np.exp( -( a / .3 ) ** 2 ) ) ) for a in t ], 20, tint=tint ); k.tube( 'bark', [ ( 0, r * sq * 2 - r * dim, 0 ), ( .001, r * sq * 2 + .006, 0 ), ( .004, r * sq * 2 + .014, 0 ) ], .0013, 5, '4a3624', 3 )
def banana( k, L=.17 ): t = np.linspace( -1.1, 1.1, 9 ); k.tube( 'fruit', [ ( L * .5 * np.sin( a ), .017 + L * .32 * ( 1 - np.cos( a ) ), 0 ) for a in t ], np.interp( np.linspace( 0, 1, 33 ), [ 0, .06, .14, .5, .88, .96, 1 ], [ .004, .006, .015, .018, .014, .005, .004 ] ), 6, 'c9a02c', 4 )
def paper( k, w=.21, h=.297, name=None, tint='e6e2d8', curl=.004, seed=0 ): r = np.random.default_rng( seed ); u, v = np.meshgrid( np.linspace( -.5, .5, 7 ), np.linspace( -.5, .5, 9 ) ); y = .0006 + curl * ( ( u * 2 ) ** 2 * r.uniform( 0, 1 ) + ( v * 2 ) ** 4 * r.uniform( 0, 1 ) ); P = np.stack( [ u * w, y, v * h ], -1 ); x0, a, x1, b = cell( name, k.r ) if name else ( 0, 0, 1, 1 ); k.grid( 'print' if name else 'paperplain', P, np.stack( [ x0 + ( x1 - x0 ) * ( u + .5 ), a + ( b - a ) * ( v + .5 ) ], -1 ) if name else None, tint=None if name else tint, uvr=name is None, flip=True )
def pot( k, r=.11, h=.12, tint='b8b8ba', lid=True, mat='steel' ):
	k.lathe( mat, [ ( 0, 0 ), ( r * .94, 0 ), ( r * .985, .004 ), ( r, .012 ), ( r, h - .003 ), ( r + .003, h - .001 ), ( r + .003, h + .001 ), ( r - .002, h + .001 ), ( r - .003, h - .004 ), ( r - .003, .012 ), ( r * .9, .004 ), ( 0, .004 ) ], 36, tint=tint )
	for s in ( 1, -1 ): k.tube( 'plastic', [ ( s * r, h * .78, -.032 ), ( s * ( r + .030 ), h * .80, -.026 ), ( s * ( r + .036 ), h * .81, 0 ), ( s * ( r + .030 ), h * .80, .026 ), ( s * r, h * .78, .032 ) ], .0055, 8, '16161a', 5 )
	if lid: k.lathe( mat, [ ( r + .004, h + .001 ), ( r + .004, h + .004 ), ( r * .97, h + .008 ), ( r * .6, h + .022 ), ( .02, h + .028 ), ( .012, h + .029 ), ( .010, h + .034 ), ( .019, h + .040 ), ( .020, h + .047 ), ( .012, h + .052 ), ( 0, h + .053 ) ], 36, tint=tint )
def pan( k, r=.13, ang=20 ):
	k.lathe( 'iron', [ ( 0, 0 ), ( r * .78, 0 ), ( r * .82, .003 ), ( r, .042 ), ( r - .001, .044 ), ( r - .004, .043 ), ( r * .79, .006 ), ( 0, .005 ) ], 40, tint='1c1c1e' )
	with k.at( R( 'y', ang ) ): k.tube( 'iron', [ ( r - .004, .036, 0 ), ( r + .05, .050, 0 ), ( r + .12, .060, 0 ), ( r + .18, .062, 0 ) ], ( .0095 ), 10, '1c1c1e', 5, flat=.6 )
def shoe( k, L=.285, tint='3a2a20', sole='1a1816', mat='leather', high=.075, side=1, laces='d0c8b8' ):  # toe to +z, heel at 0. Rings round the foot from the ground up
	n = 28; t = np.linspace( 0, 2 * np.pi, n, endpoint=False )
	def ring( w, l0, l1, y, sk=0. ): c = np.cos( t ); s = -np.sin( t ); z = l0 + ( l1 - l0 ) * ( .5 + .5 * s ); u = ( z - l0 ) / ( l1 - l0 ); wd = w * ( .76 + .30 * np.exp( -( ( u - .70 ) / .22 ) ** 2 ) - .10 * np.exp( -( ( u - .40 ) / .14 ) ** 2 ) ); return np.stack( [ np.sign( c ) * abs( c ) ** .8 * wd / 2 + side * .012 * ( u - .4 ) ** 2 * 4 * ( u > .4 ), np.broadcast_to( np.asarray( y( u ) if callable( y ) else y, float ), u.shape ), z * 1. ], -1 )
	hl = lambda b: ( lambda u: b + .012 * np.clip( ( u - .75 ) / .25, 0, 1 ) ** 2 ); k.loft( 'rubber', [ ring( .088, .012, L - .016, 0 ), ring( .098, .002, L - .004, 0 ), ring( .102, 0, L, hl( .006 ) ), ring( .102, 0, L, hl( .024 ) ), ring( .094, .006, L - .008, hl( .026 ) ) ], tint=sole ); top = lambda h: ( lambda u: .026 + ( h - .026 ) * ( 1 - np.clip( ( u - .34 ) / .56, 0, 1 ) ** 1.5 * .62 ) )
	k.loft( mat, [ ring( .093, .006, L - .008, hl( .025 ) ), ring( .097, .004, L - .006, top( .040 ) ), ring( .092, .008, L - .022, top( .060 ) ), ring( .078, .014, L - .060, top( high * .95 + .012 ) ), ring( .070, .018, L - .115, lambda u: high + .010 - .010 * u ), ring( .062, .022, L - .122, lambda u: high + .008 - .010 * u ), ring( .058, .026, L - .130, lambda u: .05 + 0 * u ), ring( .02, .05, L - .17, lambda u: .034 + 0 * u ) ], tint=tint )
	for i in range( 5 ): z = L * ( .47 + .055 * i ); y = high + .006 - i * .0082; k.tube( 'linen', [ ( -.022 + i * .001, y - .003, z ), ( -.010, y + .0045, z + .004 ), ( .010, y + .0045, z + .007 ), ( .022 - i * .001, y - .003, z + .010 ) ], .0022, 5, laces, 3, flat=.6 )
def ball( k, r, mat='plastic', tint='b03028', y=None ): t = np.linspace( 0, np.pi, 16 ); k.lathe( mat, [ ( r * np.sin( a ), ( r if y is None else y ) - r * np.cos( a ) ) for a in t ], 28, tint=tint )
def basket( k, r=.2, h=.32, tint='a98452', mat='linen' ):
	for i in range( int( h / .016 ) ): y = i * .016 + .009; q = r * ( .86 + .14 * np.sin( min( 1, y / h ) * np.pi * .55 ) ); a = np.linspace( 0, 2 * np.pi, 41 ); k.tube( mat, np.stack( [ q * np.cos( a ), y + .0012 * np.sin( a * 8 ), q * np.sin( a ) ], 1 ), .0088, 6, tint, 1, caps=False )
	k.lathe( mat, [ ( r * .86, .006 ), ( 0, .006 ) ], 24, tint=tint )
# ---- light. lm: what the bulb gives ( lumen ). The part that leaves through shade or opal glass is a soft ball or disc, the rest comes straight from the bulb and is cut off by the shade
G_ = lambda cd: float( np.clip( ( np.log2( max( cd, 1e-6 ) / 100 ) + 4 ) / 16, 0, 1 ) )  # brightness of a glowing part, cd/m2, packed into one byte ( 6 .. 400 000 )
def glow( k, mat, prof, cd, K, seg=32, c=( 0, 0, 0 ), ax='y', tint=None ): t = black( K ); t = t / t.max() * ( 1 if tint is None else hexc( tint ) / hexc( tint ).max() ); cd = cd / max( float( t @ ( .2126, .7152, .0722 ) ), .05 ); k.lathe( mat, prof, seg, c, tuple( t ), ax ); k.out[ -1 ][ 'C' ][ :, 3 ] = G_( cd )
class lamp:  # everything that goes dark together
	def __init__( s, k, name='' ): s.k = k; s.name = name
	def __enter__( s ): s.old = s.k.lampid; s.k.mark( 'lamp', name=s.name, lights=[] ); s.k.lampid = len( s.k.marks ) - 1; s.n = len( s.k.lights ); return s
	def __exit__( s, *a ): s.k.marks[ s.k.lampid ][ 'lights' ] = list( range( s.n, len( s.k.lights ) ) ); s.k.lampid = s.old
def shade( k, r0, r1, y0, y1, lm, K, tint='e8dcc4', n=36, out=.28 ):  # cloth on a wire: lets 28 % through
	A = np.pi * ( r0 + r1 ) * abs( y1 - y0 ); cd = lm * out / ( np.pi * A ); glow( k, 'shade', [ ( r0, y0 ), ( r1, y1 ) ], cd, K, n, tint=tint ); glow( k, 'shade', [ ( r1 - .0015, y1 ), ( r0 - .0015, y0 ) ], cd * 2.2, K, n, tint=tint ); [ k.tube( 'linen', [ ( r * np.cos( a ), y, r * np.sin( a ) ) for a in np.linspace( 0, 2 * np.pi, 33 ) ], .0032, 5, tint, 1, caps=False ) for r, y in ( ( r0, y0 ), ( r1, y1 ) ) ]; k.light( ( 0, ( y0 + y1 ) / 2, 0 ), lm * out, K - 150, max( r0, r1 ) * 1.04, 'baked' )
def bulb( k, y, lm, K, r=.030, up=True ): s = 1 if up else -1; cd = lm * .9 / ( np.pi * 4 * np.pi * r * r ); q = [ ( .012, 0 ), ( .014, .010 ), ( r * .85, .028 ), ( r, .046 ), ( r * .9, .062 ), ( r * .55, .075 ), ( 0, .080 ) ]; glow( k, 'bulb', q if up else [ ( a, -b ) for a, b in q[ ::-1 ] ], cd, K, 18, ( 0, y, 0 ) ); k.cyl( 'brass', ( 0, y - s * .012, 0 ), .013, .026, seg=14 )
def table_lamp( k, lm=420, K=2500, tint='5a7a78', sh='e6dabf', h=.44, name='', kind='baked' ):
	k.lathe( 'glaze', [ ( 0, 0 ), ( .055, 0 ), ( .060, .004 ), ( .058, .012 ), ( .050, .020 ), ( .072, .075 ), ( .078, .115 ), ( .066, .165 ), ( .030, .205 ), ( .016, .225 ), ( .016, .235 ), ( 0, .235 ) ], 32, tint=tint ); k.cyl( 'brass', ( 0, h - .19, 0 ), .006, .09 )
	with lamp( k, name ): bulb( k, h - .135, lm, K ); shade( k, .135, .085, h - .17, h + .02, lm, K, sh ); k.light( ( 0, h - .085, 0 ), lm * .82, K, .03, kind, name=name )
def floor_lamp( k, lm=900, K=2600, h=1.55, name='', kind='baked' ):
	k.lathe( 'iron', [ ( 0, 0 ), ( .135, 0 ), ( .140, .004 ), ( .138, .014 ), ( .10, .022 ), ( .016, .028 ), ( 0, .028 ) ], 36, tint='26262a' ); k.cyl( 'brass', ( 0, h * .5 - .06, 0 ), .009, h - .12, seg=16 )
	with lamp( k, name ): bulb( k, h - .11, lm, K ); shade( k, .215, .150, h - .20, h + .07, lm, K, 'eadfc8' ); k.light( ( 0, h - .06, 0 ), lm * .82, K, .03, kind, name=name )
	k.tube( 'plastic', [ ( 0, .008, -.13 ), ( .03, .004, -.24 ), ( .16, .004, -.30 ), ( .22, .004, -.36 ) ], .003, 6, '201e1c', 6 )
def pendant( k, y, style='dome', lm=1100, K=2700, tint='2e4a48', drop=.75, kind='key', name='' ):  # hangs from the ceiling at height y
	k.lathe( 'plastic', [ ( 0, y - .034 ), ( .03, y - .032 ), ( .055, y - .022 ), ( .052, y ), ( 0, y ) ], 24, tint='e6e2d8' ); b = y - drop; k.tube( 'linen', [ ( 0, y - .03, 0 ), ( .004, ( y + b ) / 2, .002 ), ( 0, b, 0 ) ], .0032, 6, '2a2826', 4 )
	with lamp( k, name ):
		if style == 'dome': o = [ ( .195, -.150 ), ( .196, -.146 ), ( .190, -.115 ), ( .165, -.070 ), ( .115, -.034 ), ( .055, -.014 ), ( .030, -.010 ), ( .030, .030 ), ( .010, .040 ), ( 0, .040 ) ]; k.lathe( 'enamel', [ ( a, b + c ) for a, c in o ], 48, tint=tint ); k.lathe( 'enamel', [ ( 0, b - .0125 ) ] + [ ( a - .0025, b + c - .002 ) for a, c in o[ :7 ] ][ ::-1 ] + [ ( .195, b - .150 ) ], 48, tint='ece8dc' ); bulb( k, b - .030, lm, K, up=False ); k.light( ( 0, b - .085, 0 ), lm, K, .03, kind, name=name )
		if style == 'globe': t = np.linspace( .12, np.pi, 22 ); R_ = .16; glow( k, 'opal', [ ( R_ * np.sin( a ), b - R_ * .98 + R_ * np.cos( a ) ) for a in t[ ::-1 ] ], lm * .85 / ( np.pi * 4 * np.pi * R_ * R_ ), K, 40 ); k.cyl( 'brass', ( 0, b + .004, 0 ), .030, .03 ); k.light( ( 0, b - R_, 0 ), lm * .85, K, R_ * 1.02, kind, name=name )
		if style == 'drum': shade( k, .24, .24, b - .24, b, lm, K, 'e9e0cd', 48, .22 ); glow( k, 'opal', [ ( 0, b - .232 ), ( .235, b - .232 ) ], lm * .38 / ( np.pi * np.pi * .235 ** 2 ), K, 40 ); k.light( ( 0, b - .13, 0 ), lm * .80, K, .06, kind, name=name ); bulb( k, b - .06, lm, K, up=False ); [ k.tube( 'chrome', [ ( .235 * np.cos( a ), b - .02, .235 * np.sin( a ) ), ( 0, b - .02, 0 ) ], .0022, 6, None, 1 ) for a in ( 0, 2.094, 4.189 ) ]
def ceiling_light( k, y, r=.17, lm=900, K=3000, kind='key', name='' ):
	k.lathe( 'plastic', [ ( r - .01, y - .020 ), ( r + .012, y - .022 ), ( r + .012, y - .022 ), ( r + .012, y ), ( r + .012, y ), ( 0, y ) ], 40, tint='dedad0' ); A = np.pi * r * r * 1.35
	with lamp( k, name ): glow( k, 'opal', [ ( 0, y - .085 ), ( r * .5, y - .080 ), ( r * .85, y - .062 ), ( r, y - .035 ), ( r + .004, y - .022 ) ], lm * .8 / ( np.pi * A ), K, 40 ); k.light( ( 0, y - .095, 0 ), lm * .8, K, r * .55, kind, name=name )
# ---- seats and tables
def sofa( k, w=2.10, tint='5c6a6c', mat='sofa', seed=1, pil=( 'a8553a', 'c9b48a', '3c5450' ) ):
	n = max( 1, round( ( w - .36 ) / .80 ) ); iw = w - .40; k.tint = tuple( hexc( tint ) * .72 ); puff( k, mat, ( 0, .215, .43 ), ( w - .06, .20, .80 ), .02, ( .004, .003, .006 ), 14, .0015, seed ); puff( k, mat, ( 0, .50, .13 ), ( w - .10, .62, .20 ), .05, ( .004, .01, .012 ), 14, .002, seed + 1, f=lambda P: P + np.stack( [ 0 * P[ :, 0 ], 0 * P[ :, 0 ], -( P[ :, 1 ] + .3 ) * .10 ], 1 ) )
	for s in ( 1, -1 ): puff( k, mat, ( s * ( w / 2 - .10 ), .36, .44 ), ( .20, .48, .84 ), .055, ( .008, .010, .006 ), 14, .002, seed + 2 + s, pipe=True )
	cw = iw / n
	for i in range( n ): x = -iw / 2 + cw * ( i + .5 ); puff( k, mat, ( x, .395, .53 ), ( cw - .008, .165, .66 ), .035, ( .004, .022, .012 ), 18, .0035, seed + 7 + i, pipe=True ); puff( k, mat, ( x, .665, .29 ), ( cw - .012, .42, .17 ), .05, ( .004, .012, .034 ), 18, .005, seed + 17 + i, pipe=True, f=lambda P: P + np.stack( [ 0 * P[ :, 0 ], 0 * P[ :, 0 ], -P[ :, 1 ] * .20 ], 1 ) )
	k.tint = ( 1, 1, 1 ); [ k.cyl( 'walnut', ( x, .06, z ), .020, .12, r2=.026, seg=14 ) for x in ( -w / 2 + .1, w / 2 - .1 ) for z in ( .10, .78 ) ]; r = np.random.default_rng( seed )
	for i, t in enumerate( pil ):
		with k.at( T( ( -1 if i % 2 == 0 else 1 ) * ( iw / 2 - .20 - .1 * ( i // 2 ) ), .69 - .02 * i, .45 + .05 * ( i // 2 ) ), R( 'y', ( 12 if i % 2 == 0 else -14 ) + r.uniform( -8, 8 ) ), R( 'x', 68 + r.uniform( -5, 5 ) ), R( 'y', r.uniform( -12, 12 ) ) ): pillow( k, 'linen', .46, .46, .15, seed + i, t )
	k.solid( ( 0, .24, .44 ), ( w, .48, .86 ) ); k.solid( ( 0, .5, .16 ), ( w, .8, .26 ) ); [ k.solid( ( s * ( w / 2 - .10 ), .32, .44 ), ( .20, .60, .86 ) ) for s in ( 1, -1 ) ]
def armchair( k, tint='6b3f26', seed=5, mat='leather' ):
	k.tint = tuple( hexc( tint ) * .80 ); puff( k, mat, ( 0, .22, .42 ), ( .74, .20, .72 ), .03, ( .004, .003, .008 ), 12, .002, seed ); puff( k, mat, ( 0, .395, .47 ), ( .50, .17, .62 ), .045, ( .006, .030, .014 ), 18, .006, seed + 1, pipe=True, wk=22 ); puff( k, mat, ( 0, .66, .17 ), ( .60, .72, .19 ), .075, ( .012, .016, .034 ), 18, .005, seed + 2, pipe=None, wk=20, f=lambda P: P + np.stack( [ 0 * P[ :, 0 ], 0 * P[ :, 0 ], -P[ :, 1 ] * .20 ], 1 ) )
	for s in ( 1, -1 ): puff( k, mat, ( s * .33, .40, .43 ), ( .17, .42, .74 ), .075, ( .010, .012, .010 ), 16, .004, seed + 4 + s, wk=20 )
	k.tint = ( 1, 1, 1 ); [ k.cyl( 'darkwood', ( x, .06, z ), .016, .12, r2=.026, seg=14 ) for x in ( -.30, .30 ) for z in ( .12, .74 ) ]; k.solid( ( 0, .24, .42 ), ( .82, .48, .8 ) ); k.solid( ( 0, .6, .15 ), ( .7, .8, .24 ) )
def chair( k, mat='beech', tint=None, seat=None, style=0 ):  # wooden kitchen chair, seat .45
	if style == 0:
		with k.at( T( 0, .447, .22 ), R( 'x', 90 ) ): k.prism( mat, [ ( x * ( 1 - .06 * ( y > 0 ) ), y ) for x, y in roundrect( .41, .40, .07, 5 ) ], .032, .010, 3, tint )
		for sx in ( 1, -1 ): k.tube( mat, [ ( sx * .155, .435, .355 ), ( sx * .172, .22, .377 ), ( sx * .190, 0, .400 ) ], np.interp( np.linspace( 0, 1, 13 ), [ 0, .35, 1 ], [ .015, .0185, .0115 ] ), 14, tint ); k.tube( mat, [ ( sx * .150, .435, .085 ), ( sx * .165, .22, .055 ), ( sx * .180, 0, .020 ) ], np.interp( np.linspace( 0, 1, 13 ), [ 0, .35, 1 ], [ .015, .0185, .0115 ] ), 14, tint ); k.tube( mat, [ ( sx * .173, .20, .370 ), ( sx * .170, .20, .06 ) ], .009, 10, tint, 1 ); k.tube( mat, [ ( sx * .172, .445, .050 ), ( sx * .178, .66, .012 ), ( sx * .182, .87, -.035 ) ], np.interp( np.linspace( 0, 1, 13 ), [ 0, .5, 1 ], [ .0135, .0125, .0105 ] ), 12, tint )
		k.tube( mat, [ ( -.17, .20, .215 ), ( .17, .20, .215 ) ], .009, 10, tint, 1 ); a = np.linspace( -1, 1, 15 ); top = [ ( .200 * q, .845 + .020 * ( 1 - q * q ), -.034 - .030 * ( 1 - q * q ) ) for q in a ]
		P = np.array( top ); e = np.array( roundrect( .015, .072, .007, 3 ) ); k.grid( mat, np.concatenate( [ np.repeat( P[ :1, None ], len( e ), 1 ), P[ :, None ] + np.stack( [ np.zeros( ( 15, len( e ) ) ), np.tile( e[ :, 1 ], ( 15, 1 ) ), np.tile( -e[ :, 0 ], ( 15, 1 ) ) ], -1 ), np.repeat( P[ -1:, None ], len( e ), 1 ) ] ), tint=tint, close=True )
		for i in range( 5 ): q = ( i - 2 ) / 2; k.tube( mat, [ ( q * .125, .452, .042 - .012 * ( 1 - q * q ) ), ( q * .135, .65, .010 - .02 * ( 1 - q * q ) ), ( q * .145, .845, -.034 - .028 * ( 1 - q * q ) ) ], np.interp( np.linspace( 0, 1, 13 ), [ 0, .4, 1 ], [ .0055, .0075, .005 ] ), 8, tint )
	if style == 1:  # bent steel and ply
		for sx in ( 1, -1 ): k.tube( 'chrome', [ ( sx * .19, .011, .42 ), ( sx * .19, .20, .40 ), ( sx * .19, .425, .39 ), ( sx * .185, .44, .36 ), ( sx * .175, .44, .10 ), ( sx * .172, .50, .045 ), ( sx * .170, .80, -.02 ) ], .0105, 12, None, 6 ); k.tube( 'chrome', [ ( sx * .18, .43, .12 ), ( sx * .19, .20, .03 ), ( sx * .195, .011, -.03 ) ], .0105, 12, None, 5 ); [ k.cyl( 'rubber', ( sx * .192, .007, z ), .014, .014, seg=12 ) for z in ( .42, -.03 ) ]
		u, v = np.meshgrid( np.linspace( -1, 1, 13 ), np.linspace( 0, 1, 13 ) ); P = np.stack( [ u * .205, .452 + .012 * u * u + .008 * ( 1 - v ) ** 3 - .014 * np.sin( v * np.pi ) * ( 1 - u * u ) - .02 * np.clip( v - .85, 0, 1 ) * 4, .05 + v * .38 ], -1 ); k.cloth( mat, P[ ::-1 ], .011, tint ); u, v = np.meshgrid( np.linspace( -1, 1, 13 ), np.linspace( 0, 1, 7 ) ); P = np.stack( [ u * .20, .66 + v * .17, .005 - v * .035 - .035 * ( 1 - u * u ) + .02 ], -1 ); k.cloth( mat, P[ ::-1 ], .010, tint )
	if seat:
		with k.at( T( 0, .485, .22 ) ): pillow( k, 'linen', .39, .38, .055, 3, seat )
	k.solid( ( 0, .23, .21 ), ( .40, .46, .42 ) ); k.solid( ( 0, .66, .0 ), ( .38, .44, .06 ) )
def table( k, w=1.4, d=.8, h=.745, mat='oak', leg=.058, tint=None, ltint=None, lmat=None ):  # middle at 0, 0
	lmat = lmat or mat; k.box( mat, ( 0, h - .0155, 0 ), ( w, .031, d ), .005, 2, tint, 'x', col=True ); [ k.box( lmat, ( 0, h - .075, s * ( d / 2 - .06 ) ), ( w - .16, .085, .02 ), .002, 1, ltint, 'x' ) for s in ( 1, -1 ) ]; [ k.box( lmat, ( s * ( w / 2 - .06 ), h - .075, 0 ), ( .02, .085, d - .16 ), .002, 1, ltint, 'z' ) for s in ( 1, -1 ) ]
	for sx in ( 1, -1 ):
		for sz in ( 1, -1 ): q = leg / 2; c = roundrect( leg, leg, .006, 3 ); y = [ 0, .001, h * .6, h - .032 ]; f = [ .66, .68, .92, 1. ]; k.loft( lmat, [ [ ( 0, 0, 0 ) ] * len( c ) ] + [ [ ( a * g, yy, -b * g ) for a, b in c ] for yy, g in zip( y, f ) ], ltint ) if False else [ k.st.append( k.M ), setattr( k, 'M', k.M @ T( sx * ( w / 2 - .055 ), 0, sz * ( d / 2 - .055 ) ) ), k.loft( lmat, [ [ ( a * g, yy, -b * g ) for a, b in c ] for yy, g in zip( y, f ) ], ltint ), setattr( k, 'M', k.st.pop() ) ]
		[ k.solid( ( sx * ( w / 2 - .055 ), h / 2, sz * ( d / 2 - .055 ) ), ( leg, h, leg ) ) for sz in ( 1, -1 ) ]
def coffee_table( k, w=1.1, d=.58, h=.42, mat='walnut' ): k.box( mat, ( 0, h - .014, 0 ), ( w, .028, d ), .010, 3, None, 'x', col=True ); k.box( mat, ( 0, .15, 0 ), ( w - .14, .016, d - .12 ), .003, 1, None, 'x' ); [ k.tube( mat, [ ( sx * ( w / 2 - .09 ), h - .03, sz * ( d / 2 - .08 ) ), ( sx * ( w / 2 - .05 ), 0, sz * ( d / 2 - .045 ) ) ], np.linspace( .019, .011, 2 ), 14, None, 1 ) for sx in ( 1, -1 ) for sz in ( 1, -1 ) ]
# ---- cases
def panel_door( k, mat, w, h, tint=None, t=.020, fr=.065, knob='brass', side=1, shaker=True, y=0 ):  # a cupboard door, middle bottom at 0, front to +z
	if shaker: [ k.box( mat, ( s * ( w - fr ) / 2, y + h / 2, 0 ), ( fr, h, t ), .0018, 1, tint, 'y', lm=h > .6 ) for s in ( 1, -1 ) ]; [ k.box( mat, ( 0, y + v, 0 ), ( w - 2 * fr + .001, fr, t ), .0012, 1, tint, 'x' ) for v in ( fr / 2, h - fr / 2 ) ]; k.box( mat, ( 0, y + h / 2, -.004 ), ( w - 2 * fr + .004, h - 2 * fr + .004, t - .009 ), .001, 1, tint, 'y' )
	else: k.box( mat, ( 0, y + h / 2, 0 ), ( w, h, t ), .0022, 2, tint, 'y' )
	if knob: x = side * ( w / 2 - fr / 2 - ( 0 if shaker else .012 ) ); yk = y + ( h * .5 if h > 1 else h - fr * .9 if h > .5 else h / 2 ); k.lathe( knob, [ ( .006, 0 ), ( .0055, .010 ), ( .008, .016 ), ( .0135, .022 ), ( .0135, .027 ), ( .008, .031 ), ( 0, .032 ) ], 18, ( x, yk, t / 2 ), ax='z' ) if knob != 'bar' else bar( k, x, yk, t / 2 )
def bar( k, x, y, z, L=.13, vert=True ): e = ( 0, 1 ) if vert else ( 1, 0 ); p = lambda s, o: ( x + e[ 0 ] * s * L / 2, y + e[ 1 ] * s * L / 2, z + o ); k.tube( 'steel', [ p( -1, 0 ), p( -1, .022 ), p( -.93, .028 ), p( .93, .028 ), p( 1, .022 ), p( 1, 0 ) ], .0048, 10, None, 3 )
def wardrobe( k, w=1.5, h=2.05, d=.58, mat=W_, tint='c4c0b2', doors=3, top=True ):
	k.box( mat, ( 0, .04, d / 2 - .01 ), ( w - .04, .08, d - .04 ), .002, 1, tint, 'x' ); k.box( mat, ( 0, .08 + ( h - .11 ) / 2, d / 2 - .012 ), ( w, h - .11, d - .024 ), .002, 1, tint, 'y', col=True ); k.sweep( mat, [ ( 0, 0 ), ( .006, 0 ), ( .010, .010 ), ( .022, .020 ), ( .028, .034 ), ( .028, .034 ), ( .028, .040 ), ( .028, .040 ), ( 0, .040 ) ], [ ( w / 2, h - .032, 0 ), ( w / 2, h - .032, d ), ( -w / 2, h - .032, d ), ( -w / 2, h - .032, 0 ) ], tint=tint ); k.box( mat, ( 0, h + .004, d / 2 ), ( w + .04, .006, d + .02 ), .001, 1, tint, 'x', skip='-y' ); dw = ( w - .006 ) / doors
	for i in range( doors ):
		with k.at( T( -w / 2 + .003 + dw * ( i + .5 ), .085, d ) ): panel_door( k, mat, dw - .004, h - .125, tint, .022, .075, side=1 if i % 2 == 0 else -1 )
def chest( k, w=.9, h=.82, d=.45, rows=3, mat='oak', tint=None, cols=1, knob='brass' ):  # drawers
	k.box( mat, ( 0, .05 + ( h - .05 ) / 2, d / 2 - .012 ), ( w, h - .05, d - .024 ), .003, 1, tint, 'y', col=True ); k.box( mat, ( 0, h + .009, d / 2 ), ( w + .024, .018, d + .012 ), .004, 2, tint, 'x' ); [ k.box( mat, ( s * ( w / 2 - .03 ), .025, z ), ( .045, .05, .045 ), .003, 1, tint, 'y' ) for s in ( 1, -1 ) for z in ( .04, d - .06 ) ]; rh = ( h - .08 ) / rows
	for i in range( rows ):
		for j in range( cols ): dw = ( w - .03 ) / cols; x = -w / 2 + .015 + dw * ( j + .5 ); y = .065 + rh * ( i + .5 ); k.box( mat, ( x, y, d - .012 ), ( dw - .006, rh - .006, .020 ), .003, 2, tint, 'x' ); [ k.lathe( knob, [ ( .006, 0 ), ( .0055, .010 ), ( .0135, .022 ), ( .0135, .027 ), ( .008, .031 ), ( 0, .032 ) ], 16, ( x + s, y, d - .002 ), ax='z' ) for s in ( ( -.25 * dw, .25 * dw ) if dw > .5 else ( 0, ) ) ]
def bookshelf( k, w=.9, h=2.0, d=.28, n=6, mat='oak', tint=None, seed=0, fill=.9, things=True ):
	r = np.random.default_rng( seed ); t = .020; [ k.box( mat, ( s * ( w - t ) / 2, h / 2, d / 2 ), ( t, h, d ), .0015, 1, tint, 'y', lm=True ) for s in ( 1, -1 ) ]; k.box( mat, ( 0, h / 2, .004 ), ( w - 2 * t, h, .006 ), .001, 0, tint, 'y', lm=True ); ys = np.linspace( .06, h - t, n + 1 )
	for i, y in enumerate( ys ): k.box( mat, ( 0, y + t / 2, d / 2 ), ( w - 2 * t, t, d ), .0015, 1, tint, 'x', lm=True )
	k.box( mat, ( 0, .03, d - .02 ), ( w - 2 * t, .06, .016 ), .001, 1, tint, 'x' ); k.solid( ( 0, h / 2, d / 2 ), ( w, h, d ) )
	for i in range( n ):
		y = ys[ i ] + t; H = ys[ i + 1 ] - y; x0, x1 = -w / 2 + t + .004, w / 2 - t - .004; q = r.random()
		if q < fill:
			cut = r.uniform( .45, 1. ) if things else 1; xb = x0 + ( x1 - x0 ) * cut; books( k, x0, xb, y, d - .03, min( .285, H - .015 ), int( seed * 31 + i ), .985 )
			if x1 - xb > .14:
				with k.at( T( ( xb + x1 ) / 2 + .02, y, d * .55 ) ): [ lambda: vase( k, seed + i ), lambda: photo( k, 'photo_*' ), lambda: ( ball( k, .045, 'glaze', '6a7f7c' ) ), lambda: plant( k, 'trail', .30, seed + i, .055 ), lambda: vase( k, seed + i + 1 ) ][ r.integers( 5 ) ]()
		else:
			with k.at( T( -w * .2, y, d * .5 ) ): photo( k, 'photo_*' )
			with k.at( T( w * .2, y, d * .5 ) ): vase( k, seed + i )
def vase( k, seed=0 ): r = np.random.default_rng( seed ); h = r.uniform( .11, .2 ); a = r.uniform( .03, .05 ); p = r.uniform( 0, 6 ); y = np.linspace( 0, 1, 14 ); q = a * ( .72 + .38 * np.sin( y * 3.0 + p * .16 + .2 ) ); k.lathe( 'glaze', [ ( 0, 0 ) ] + [ ( b, c * h ) for b, c in zip( q, y ) ] + [ ( q[ -1 ] - .003, h ), ( q[ -1 ] - .004, h * .9 ), ( q[ -3 ] - .004, h * .8 ), ( 0, h * .7 ) ], 28, tint=[ '46685f', 'c8bca4', '8a4632', '2f4256', 'd8d2c4' ][ r.integers( 5 ) ] )
def photo( k, name='photo_*', w=.13, h=.18, fr='darkwood' ):
	with k.at( T( 0, 0, .02 ), R( 'x', -11 ), T( 0, h / 2 + .012, 0 ) ): frame( k, name, w, h, fr, .012, mat_=.012 ); k.box( 'cardcover', ( 0, -.02, -.030 ), ( .035, h * .75, .003 ), 0, 0, '2a2622' )
def frame( k, name, w, h, mat='oak', fw=.022, tint=None, mat_=.03, d=.016 ):  # a picture, middle at 0, wall behind
	k.sweep( mat, [ ( 0, -d / 2 ), ( fw, -d / 2 ), ( fw, -d / 2 ), ( fw, d / 2 - .002 ), ( fw - .002, d / 2 ), ( .004, d / 2 - .003 ), ( 0, d / 2 - .006 ), ( 0, d / 2 - .006 ), ( 0, -d / 2 ) ], [ ( -w / 2, -h / 2, d / 2 ), ( w / 2, -h / 2, d / 2 ), ( w / 2, h / 2, d / 2 ), ( -w / 2, h / 2, d / 2 ) ][ ::-1 ], closed=True, tint=tint, up=( 0, 0, 1 ) ); k.box( 'paperplain', ( 0, 0, d * .4 ), ( w, h, .004 ), 0, 0, 'e4dfd2', lm=False, skip='-z' ); pic_at( k, name, w - 2 * mat_, h - 2 * mat_, 0, 0, d * .4 + .0026 )
def tv( k, w=1.12, name='tv_news', lm=90 ): h = w * .5625; k.box( 'plastic', ( 0, .07 + h / 2, 0 ), ( w + .012, h + .012, .022 ), .003, 2, '101012' ); k.box( 'plastic', ( 0, .07 + h * .4, -.024 ), ( w * .6, h * .5, .035 ), .01, 2, '141416' ); pic_at( k, name, w, h, 0, .07 + h / 2, .0116, mat='screen' ); [ ( k.tube( 'plastic', [ ( s * w * .32, .07, 0 ), ( s * w * .33, .012, .10 ) ], .006, 8, '101012', 1 ), k.tube( 'plastic', [ ( s * w * .32, .07, 0 ), ( s * w * .33, .012, -.09 ) ], .006, 8, '101012', 1 ) ) for s in ( 1, -1 ) ]; k.light( ( 0, .07 + h / 2, .02 ), lm, 7000, .3, 'area', ( 0, 0, 1 ), 90, shape=[ w * .5, h * .5 ], name='tv' )
def sideboard( k, w=1.8, h=.55, d=.42, mat='oak', tint=None ):
	k.box( mat, ( 0, .14 + ( h - .14 ) / 2, d / 2 ), ( w, h - .14, d ), .004, 2, tint, 'x', col=True ); n = 3; dw = ( w - .05 ) / n; [ k.tube( mat, [ ( sx * ( w / 2 - .16 ), .145, z ), ( sx * ( w / 2 - .12 ), 0, z + ( .02 if z > .2 else -.02 ) ) ], np.array( ( .019, .012 ) ), 14, tint, 1 ) for sx in ( 1, -1 ) for z in ( .07, d - .08 ) ]
	for i in range( n ): k.box( mat, ( -w / 2 + .025 + dw * ( i + .5 ), .14 + ( h - .14 ) / 2, d + .002 ), ( dw - .006, h - .19, .016 ), .002, 2, tint, 'x' ); k.cyl( 'plastic', ( -w / 2 + .025 + dw * ( i + ( .9 if i < 2 else .1 ) ), .14 + ( h - .14 ) / 2, d + .0105 ), .014, .003, 'z', tint='141210' )
# ---- plants
def leaf( k, base, az, el, L, W, droop=.5, tint='2f5a2c', fold=.25, n=8, tip=1., wav=0., mat='leaf' ):  # one leaf from its foot; az, el in degrees
	t = np.linspace( 0, 1, n ); a = np.radians( az ); e = np.radians( el ) - droop * t * 1.6; d = np.stack( [ np.cos( e ) * np.cos( a ), np.sin( e ), np.cos( e ) * np.sin( a ) ], 1 ); P = np.asarray( base ) + np.concatenate( [ [ ( 0, 0, 0 ) ], np.cumsum( d[ :-1 ] * L / ( n - 1 ), 0 ) ] ); s = np.array( ( -np.sin( a ), 0, np.cos( a ) ) ); up = np.cross( s, d ); wd = W / 2 * np.sin( np.pi * np.clip( t, .01, .995 ) ** ( .72 if tip == 1 else tip ) ) ** .8; v = np.linspace( -1, 1, 5 )[ None, :, None ]; Q = P[ :, None ] + v * wd[ :, None, None ] * s + ( abs( v ) * fold * wd[ :, None, None ] + wav * W * np.sin( t * 17 )[ :, None, None ] * v ** 3 ) * up[ :, None ]; U = np.stack( np.meshgrid( np.linspace( 0, W, 5 ), t * L ), -1 ); k.grid( mat, Q, U, tint=tint ); k.grid( mat, Q - up[ :, None ] * .0007, U, tint=tuple( hexc( tint ) * 1.25 ), flip=True )
def planter( k, r, h, tint='b0563a', mat='clay', saucer=True ):
	k.lathe( mat, [ ( 0, .004 ), ( r * .70, .004 ), ( r * .72, 0 ), ( r * .74, .002 ), ( r * .95, h * .80 ), ( r * 1.02, h * .81 ), ( r * 1.04, h * .84 ), ( r * 1.05, h * .985 ), ( r * 1.03, h ), ( r * .97, h ), ( r * .95, h * .97 ), ( r * .92, h * .86 ) ], 32, tint=tint ); k.lathe( 'soil', [ ( r * .93, h * .88 ), ( r * .6, h * .90 ), ( r * .3, h * .885 ), ( 0, h * .895 ) ], 20 )
	if saucer: k.lathe( mat, [ ( 0, 0 ), ( r * .9, 0 ), ( r * 1.04, .016 ), ( r * 1.02, .018 ), ( r * .88, .005 ), ( 0, .005 ) ], 28, tint=tint )
def plant( k, kind='rubber', h=.8, seed=0, pot_=.12, tint=None, pt=None ):
	r = np.random.default_rng( seed ); ph = pot_ * 1.55; planter( k, pot_, ph, pt or [ 'b0563a', 'd4cfc2', '3c4a4a', 'c9a06a' ][ r.integers( 4 ) ], 'clay' if r.random() < .5 else 'glaze' ); y0 = ph * .88
	if kind == 'rubber':  # ficus: big leather leaves round woody stems
		for s in range( 3 ):
			H = h * r.uniform( .7, 1 ); a = r.uniform( 0, 6.28 ); lean = r.uniform( .02, .12 ); p = [ ( np.cos( a ) * ( .02 + lean * t ** 1.5 ), y0 + H * t, np.sin( a ) * ( .02 + lean * t ** 1.5 ) ) for t in np.linspace( 0, 1, 5 ) ]; k.tube( 'bark', p, np.linspace( .008, .004, 21 ), 7, '5a4a38', 5 ); P = spline( np.array( p ), 5 )
			for i in range( int( H / .055 ) ): t = .18 + .82 * i / ( H / .055 ); b = P[ min( len( P ) - 1, int( t * ( len( P ) - 1 ) ) ) ]; az = i * 137.5 + s * 60 + r.uniform( -12, 12 ); L = .20 * r.uniform( .7, 1.1 ); q = np.array( ( np.cos( np.radians( az ) ), .5, np.sin( np.radians( az ) ) ) ); k.tube( 'leaf', [ b, b + q * .03 ], .0022, 5, '4a6a34', 1 ); leaf( k, b + q * .03, az, r.uniform( 20, 60 ) * ( .5 + .5 * t ) + 10, L, L * .46, r.uniform( .35, .75 ), tint or [ '1f4426', '2a5230', '24482a' ][ r.integers( 3 ) ], .22 )
	if kind == 'sword':
		for i in range( 16 ): a = r.uniform( 0, 360 ); q = pot_ * .6 * np.sqrt( r.random() ); leaf( k, ( q * np.cos( i * 2.4 ), y0, q * np.sin( i * 2.4 ) ), a, r.uniform( 78, 89 ), h * r.uniform( .5, 1 ), .050, r.uniform( .0, .10 ), [ '3a5a3a', '4a6a42', '31503a' ][ r.integers( 3 ) ], .55, 10, .55, .03 )
	if kind == 'trail':
		for i in range( 9 ):
			a = i * .7 + r.uniform( -.2, .2 ); q = pot_ * .8; ln = h * r.uniform( .4, 1.1 ); p = np.array( [ ( 0, y0, 0 ), ( np.cos( a ) * q, y0 + .05, np.sin( a ) * q ), ( np.cos( a ) * ( q + .06 ), y0 - .02, np.sin( a ) * ( q + .06 ) ), ( np.cos( a + .2 ) * ( q + .07 ), max( .004, y0 - ln * .5 ), np.sin( a + .2 ) * ( q + .07 ) ), ( np.cos( a + .3 ) * ( q + .06 ), max( .004, y0 - ln ), np.sin( a + .3 ) * ( q + .06 ) ) ] ); k.tube( 'leaf', p, .0017, 5, '5a7a3c', 5 ); P = spline( p, 5 )
			for j in range( 2, len( P ), 1 ): az = np.degrees( a ) + r.uniform( -80, 80 ); L = r.uniform( .045, .08 ); leaf( k, P[ j ], az, r.uniform( -10, 40 ), L, L * .75, r.uniform( .5, 1.1 ), [ '3f7034', '52803a', '356230' ][ r.integers( 3 ) ], .2, 6, .62 )
	if kind == 'arch':  # spider plant
		for i in range( 46 ): a = r.uniform( 0, 360 ); leaf( k, ( r.uniform( -.02, .02 ), y0, r.uniform( -.02, .02 ) ), a, r.uniform( 48, 86 ), h * r.uniform( .6, 1.15 ), .015, r.uniform( .9, 1.5 ), [ '5f8a45', '7a9c58', '4f7a3c' ][ r.integers( 3 ) ], .5, 10, .5 )
	if kind == 'herb':
		for i in range( 26 ): a = r.uniform( 0, 6.28 ); H = h * r.uniform( .5, 1 ); q = np.array( ( np.cos( a ), 0, np.sin( a ) ) ); p = [ q * .01 + ( 0, y0, 0 ), q * .03 + ( 0, y0 + H * .5, 0 ), q * .055 + ( 0, y0 + H, 0 ) ]; k.tube( 'leaf', p, .0011, 4, '5a7a3c', 3 ); [ leaf( k, np.array( p[ 1 ] ) + ( np.array( p[ 2 ] ) - p[ 1 ] ) * u, r.uniform( 0, 360 ), r.uniform( 0, 50 ), .032, .019, .5, [ '4a7a34', '5c8c40' ][ r.integers( 2 ) ], .2, 5 ) for u in np.linspace( .1, 1, 6 ) ]
heavy( globals(), dict(
	book=( lambda h, t, d, *a, **o: h * t * d * 720, 'book' ), mug=( .34, 'ceramic' ), cup_of=( .52, 'ceramic' ), plate=( .48, 'ceramic' ), bowl=( .38, 'ceramic' ), tumbler=( .21, 'glass' ), bottle=( 1.25, 'glass' ), can=( .46, 'metal' ), packet=( lambda n, w, h, d, *a, **o: .04 + w * h * d * 330, 'card' ),
	fruit=( .17, 'fruit' ), pot=( 1.6, 'metal' ), pan=( 1.2, 'metal' ), shoe=( .42, 'leather' ), ball=( .30, 'ceramic' ), basket=( 1.1, 'wicker' ), vase=( .55, 'ceramic' ), photo=( .32, 'picture' ), frame=( lambda n, w, h, *a, **o: .4 + w * h * 5.2, 'picture', 'one', 'hung' ),
	table_lamp=( 1.7, 'lamp', 'parts' ), floor_lamp=( 6.2, 'lamp', 'parts' ), pendant=( 1.4, 'lamp', 'one', 'hang' ), chair=( 4.8, 'wood', 'parts' ), table=( 24., 'wood', 'parts' ), coffee_table=( 15., 'wood', 'parts' ), armchair=( 31., 'cloth', 'parts' ), tv=( 13., 'tv' ), plant=( lambda *a, **o: 40. * ( ( list( a ) + [ None ] * 4 )[ 3 ] or o.get( 'pot_', .12 ) ) ** 1.15, 'plant', 'pot' ) ) )
