# ground.py : roads, kerbs, rails, lamps, trees, bicycles, benches: everything between the houses
from street import *; from street import _in
def road( k, x0, x1, half=4.6, walk=3.1, mat='asphalt', tram=True, seed=0, den=1. ):  # a street along x, its middle at z = 0. The road is arched, water runs to the kerbs
	r = np.random.default_rng( seed ); L = x1 - x0; n = max( 1, int( round( L / 12. ) ) ); s = L / n; crown = lambda z: -.02 - .10 * ( abs( z ) / half ) ** 1.6
	zs = lambda a, b, m: np.linspace( a, b, m )
	for i in range( n ):
		xa = x0 + i * s; xs = np.linspace( xa, xa + s, 5 ); dip = lambda x, z: .012 * np.sin( x * .7 + z ) * np.sin( x * .23 + 2.1 * z + seed ) - .008 * np.exp( -( ( z % 2.9 - 1.45 ) / .4 ) ** 2 )
		def strip( m, a, b, q, up=0., dn=den ): P = np.array( [ [ ( x, crown( z ) + dip( x, z ) + up, z ) for x in xs ] for z in zs( a, b, q ) ] ); U = np.array( [ [ ( x, z ) for x in xs ] for z in zs( a, b, q ) ] ); k.grid( m, P, U, lm=True, uvr=False, den=dn, tint=None, flip=True )
		t0 = 2.75 if tram else 0.; strip( mat, -half + .34, -t0, 7 ); strip( mat, t0, half - .34, 7 ) if tram else strip( mat, 0, half - .34, 7 )
		for sg in ( -1, 1 ): a, b = sorted( ( sg * ( half - .34 ), sg * half ) ); strip( 'setts', a, b, 2, .001 )
		if tram:  # two tracks of standard gauge in a bed of setts
			strip( 'setts', -t0, t0, 13 )
	if tram:
		for c in ( -1.45, 1.45 ):
			for g in ( -.7175, .7175 ): z = c + g; ins = -np.sign( g ); xs = np.linspace( x0, x1, max( 2, int( L / 3 ) ) + 1 ); y = lambda x, z: crown( z ) + .012 * np.sin( x * .7 + z ) * np.sin( x * .23 + 2.1 * z + seed ) - .008 * np.exp( -( ( z % 2.9 - 1.45 ) / .4 ) ** 2 ); pr = [ ( -.036, .001 ), ( -.034, .007 ), ( .026, .007 ), ( .029, .004 ), ( .030, -.028 ), ( .066, -.028 ), ( .068, .004 ), ( .072, .006 ), ( .084, .005 ), ( .086, .001 ) ]; pr = pr if ins > 0 else [ ( -a, b ) for a, b in pr[ ::-1 ] ]; k.grid( 'rail', np.array( [ [ ( x, y( x, z ) + b, z + a ) for x in xs ] for a, b in pr ] ) )
	for sg in ( -1, 1 ): kerb( k, ( x0, sg * half ), ( x1, sg * half ), r ); pavement( k, x0, x1, *sorted( ( sg * ( half + .16 ), sg * ( half + walk ) ) ), den=den )
	for x in np.arange( x0 + 9, x1 - 2, 23. ): [ drain( k, x + r.uniform( -2, 2 ), sg * ( half - .17 ), crown( half - .17 ) ) for sg in ( -1, 1 ) ]
	for x in np.arange( x0 + 6, x1 - 2, 17. ): manhole( k, x + r.uniform( -4, 4 ), r.choice( ( -1, 1 ) ) * 3.45, crown( 3.45 ) + .004 )
def pavement( k, x0, x1, z0, z1, y=0., den=1., mats=( 'slabs', 'setts' ), strip=.42 ):  # slabs with a band of small stones along the houses and the kerb
	n = max( 1, int( round( ( x1 - x0 ) / 12. ) ) ); s = ( x1 - x0 ) / n; inner = z1 if z0 >= 0 else z0; sg = 1 if z0 >= 0 else -1; za, zb = ( z0, z1 - strip ) if sg > 0 else ( z0 + strip, z1 )
	for i in range( n ):
		for m, a, b in ( ( mats[ 0 ], za, zb ), ( mats[ 1 ], *( ( zb, z1 ) if sg > 0 else ( z0, za ) ) ) ): xa = x0 + i * s; xs = np.linspace( xa, xa + s, 4 ); zz = np.linspace( a, b, 4 ); f = lambda x, z: y + .006 * np.sin( x * 1.1 + z * 2 ) * np.sin( x * .37 + z ) + ( abs( z ) - abs( z0 if sg > 0 else z1 ) ) * .015; k.grid( m, np.array( [ [ ( x, f( x, z ), z ) for x in xs ] for z in zz ] ), np.array( [ [ ( x, z ) for x in xs ] for z in zz ] ), lm=True, uvr=False, den=den, flip=True )
def kerb( k, a, b, r, drop=.13 ):  # granite, stone by stone
	a, b = np.array( a, float ), np.array( b, float ); L = np.linalg.norm( b - a ); d = ( b - a ) / L; ang = np.degrees( np.arctan2( -d[ 1 ], d[ 0 ] ) ); x = 0.; out = 1 if a[ 1 ] > 0 or ( a[ 1 ] == b[ 1 ] and a[ 1 ] > 0 ) else -1
	while x < L - .05:
		l = min( r.uniform( .8, 1.25 ), L - x ); l = L - x if L - x - l < .35 else l; c = a + d * ( x + l / 2 )
		with k.at( T( c[ 0 ], -.045 + r.normal( 0, .002 ), c[ 1 ] ), R( 'y', ang + r.normal( 0, .1 ) ) ): k.box( 'granite', ( 0, -.02, .07 * out ), ( l - .007, .15, .15 ), .014, 2, r.choice( ( 'c8c4bc', 'b8b4ac', 'd0ccc4', 'aaa69e' ) ), 'x', lm=False, skip='-y' )
		x += l
def drain( k, x, z, y ):
	k.box( 'iron', ( x, y - .035, z ), ( .52, .09, .34 ), 0, 0, '0a0a0a', lm=False ); [ k.box( 'iron', ( x, y + .012, z + q ), ( .50, .012, .02 ), .002, 1, '3a3734', lm=False ) for q in ( -.16, .16 ) ]; [ k.box( 'iron', ( x + q, y + .012, z ), ( .020, .014, .32 ), .002, 1, '3a3734', lm=False ) for q in np.linspace( -.24, .24, 12 ) ]
def manhole( k, x, z, y ):
	t = np.linspace( 0, 2 * np.pi, 9 )[ :-1 ]; k.lathe( 'iron', [ ( .36, -.02 ), ( .36, .006 ), ( .33, .006 ), ( .33, .006 ), ( .325, .000 ), ( .32, .006 ), ( .32, .006 ), ( 0, .006 ) ], 28, ( x, y, z ), '34312e' ); [ k.box( 'iron', ( x + a, y + .008, z + b ), ( .055, .008, .022 ) if ( i + j ) % 2 else ( .022, .008, .055 ), .002, 1, '3c3935', lm=False ) for i, a in enumerate( np.arange( -.26, .27, .075 ) ) for j, b in enumerate( np.arange( -.26, .27, .075 ) ) if a * a + b * b < .29 ** 2 ]
def square( k, x0, z0, x1, z1, y=0., den=.7, seed=0, gap=None ):  # setts laid in fields, bands of slabs between, falling a little to its drains
	r = np.random.default_rng( seed ); nx, nz = max( 1, int( round( ( x1 - x0 ) / 8 ) ) ), max( 1, int( round( ( z1 - z0 ) / 8 ) ) ); sx, sz = ( x1 - x0 ) / nx, ( z1 - z0 ) / nz; f = lambda x, z: y - .05 * ( .5 - .5 * np.cos( 2 * np.pi * ( x - x0 ) / ( x1 - x0 ) * 2 ) ) * ( .5 - .5 * np.cos( 2 * np.pi * ( z - z0 ) / ( z1 - z0 ) * 2 ) ) + .008 * np.sin( x * .9 + z * .4 ) * np.sin( z * .8 - x * .3 )
	def piece( m, a, b, c, d, q=5, turn=False, tint=None ): xs, zs = np.linspace( a, b, q if b - a > 2 else 2 ), np.linspace( c, d, q if d - c > 2 else 2 ); P = np.array( [ [ ( x, f( x, z ), z ) for x in xs ] for z in zs ] ); U = np.array( [ [ ( z, x ) if turn else ( x, z ) for x in xs ] for z in zs ] ); k.grid( m, P, U, lm=True, uvr=False, den=den, tint=tint, flip=True )
	b = .9
	for i in range( nx ):
		for j in range( nz ):
			a, c = x0 + i * sx, z0 + j * sz
			if gap and gap( a + sx / 2, c + sz / 2 ): continue
			piece( 'setts', a, a + sx - b, c, c + sz - b, 5, ( i + j ) % 2 ); piece( 'slabs', a + sx - b, a + sx, c, c + sz, 5 ); piece( 'slabs', a, a + sx - b, c + sz - b, c + sz, 5 )
	return f
# ---------------------------------------------------------------- light
def hung_lamp( k, x, z, y=6.6, lm=5200, K=3000, kind='baked', span=None, real=False ):  # a lantern on a wire over the street
	with k.at( T( x, y, z ) ):
		k.cyl( 'metalpaint', ( 0, .19, 0 ), .035, .16, 'y', 8, '3a3c3e' ); k.lathe( 'metalpaint', [ ( .04, .13 ), ( .10, .11 ), ( .26, .035 ), ( .30, -.01 ), ( .30, -.03 ), ( .285, -.03 ), ( .25, .02 ), ( .05, .09 ) ], 22, tint='4a4d50' ); a = np.linspace( 0, np.pi / 2, 6 ); glow( k, 'opal', [ ( .22 * np.sin( q ), -.03 - .10 * np.cos( q ) ) for q in a ], lm * .75 / ( np.pi * np.pi * .22 ** 2 ), K, 18 ); k.light( ( 0, -.10, 0 ), lm, K, .13, kind, ( 0, -1, 0 ), 82, 'out' )
	if span: wire( k, ( x, y + .27, span[ 0 ] ), ( x, y + .27, z ), .15 ); wire( k, ( x, y + .27, z ), ( x, y + .27, span[ 1 ] ), .15 ); [ k.lathe( 'iron', [ ( 0, 0 ), ( .05, 0 ), ( .05, .02 ), ( .015, .03 ), ( .015, .08 ), ( 0, .08 ) ], 8, ( x, y + .27 + .15, span[ q ] ), '3a3a3a', 'z' ) for q in ( 0, 1 ) ]
def wire( k, a, b, sag=.2, r=.005, n=9, tint='1a1a1c', mat='plastic' ): a, b = np.array( a, float ), np.array( b, float ); t = np.linspace( 0, 1, n ); k.tube( mat, [ a + ( b - a ) * q - ( 0, 4 * sag * q * ( 1 - q ), 0 ) for q in t ], r, 4, tint, 1, False )
def post_lamp( k, x, z, lm=3600, K=2900, h=4.3, arms=1, kind='baked' ):  # cast iron with a six sided lantern
	with k.at( T( x, 0, z ) ):
		k.lathe( 'iron', [ ( .20, 0 ), ( .20, .10 ), ( .17, .13 ), ( .15, .16 ), ( .13, .60 ), ( .11, .66 ), ( .13, .70 ), ( .10, .76 ), ( .062, .90 ), ( .050, h * .6 ), ( .042, h - .55 ), ( .06, h - .52 ), ( .04, h - .47 ), ( .035, h - .10 ), ( .08, h - .02 ), ( .10, h ), ( 0, h ) ], 14, tint='1e2422' )
		if arms == 1: spots_ = [ ( 0, h, 0 ) ]
		else: spots_ = [ ( .62 * np.cos( q ), h - .30, .62 * np.sin( q ) ) for q in np.arange( arms ) * 2 * np.pi / arms ]; [ k.tube( 'iron', [ ( 0, h - .75, 0 ), ( p[ 0 ] * .5, h - .85, p[ 2 ] * .5 ), ( p[ 0 ] * .95, h - .62, p[ 2 ] * .95 ), ( p[ 0 ], h - .31, p[ 2 ] ) ], .02, 7, '1e2422', 5 ) for p in spots_ ]
		for p in spots_:
			with k.at( T( *p ) ): k.lathe( 'iron', [ ( .05, 0 ), ( .11, .02 ), ( .11, .05 ), ( .10, .05 ) ], 6, tint='1e2422' ); glow( k, 'opal', [ ( .098, .05 ), ( .165, .46 ) ], lm * .7 / ( np.pi * 2 * np.pi * .13 * .41 ), K, 6 ); k.lathe( 'iron', [ ( .185, .455 ), ( .185, .475 ), ( .15, .50 ), ( .09, .60 ), ( .05, .63 ), ( .05, .68 ), ( .02, .70 ), ( .025, .74 ), ( 0, .77 ) ], 6, tint='1e2422' ); [ k.tube( 'iron', [ ( .105 * np.cos( a ), .05, .105 * np.sin( a ) ), ( .172 * np.cos( a ), .46, .172 * np.sin( a ) ) ], .008, 4, '1e2422', 1 ) for a in np.arange( 6 ) * np.pi / 3 ]; k.light( ( 0, .26, 0 ), lm / len( spots_ ), K, .12, kind, None, 180, 'out' )
# ---------------------------------------------------------------- living things
def tree( k, x, z, h=9., seed=0, leaves=.35, spread=1., tint='6e5c3a', grate=True ):  # a street lime in November: every branch splits as real ones do ( the areas of the twigs add up to the branch )
	r = np.random.default_rng( seed ); tips = []
	def grow( p, d, rad, l, lv ):
		n = 5 if lv < 2 else 4; P = [ p ]; q = d.copy()
		for i in range( n - 1 ): q = norm( q + r.normal( 0, .035 if lv == 0 else .10 + .05 * lv, 3 ) + ( 0, .10 if lv > 0 else 0, 0 ) - ( 0, .06 * max( 0, lv - 2 ), 0 ) ); P.append( P[ -1 ] + q * l / ( n - 1 ) )
		end = rad * ( .72 if lv < 4 else .4 ); k.tube( 'bark', P, np.linspace( rad, end, n ), ( 9, 7, 5, 4, 3, 3 )[ min( lv, 5 ) ], '9a8c78', 1, False )
		if lv >= 3: tips.extend( P[ 1: ] )
		if lv >= 5 or rad < .006: return
		m = 3 if lv == 0 else r.integers( 2, 4 ); a0 = r.uniform( 0, 6.28 ); u = norm( np.cross( q, ( .3, 1, .2 ) ) ); w = np.cross( q, u ); cr = end * ( 1 / m ) ** ( 1 / 2.3 )
		for j in range( m ): a = a0 + j * 2 * np.pi / m + r.normal( 0, .3 ); lean = np.radians( r.uniform( 18, 48 ) if lv else r.uniform( 22, 40 ) ) * spread; dd = q * np.cos( lean ) + ( u * np.cos( a ) + w * np.sin( a ) ) * np.sin( lean ); grow( P[ -1 ], norm( dd ), cr * r.uniform( .85, 1.15 ), l * r.uniform( .62, .85 ), lv + 1 )
		if lv > 0 and lv < 4: i = r.integers( 1, n - 1 ); dd = norm( q + ( u * np.cos( a0 + 2 ) + w * np.sin( a0 + 2 ) ) * 1.1 ); grow( P[ i ], dd, cr * .7, l * .55, lv + 2 )
	grow( np.array( ( x, -.02, z ), float ), np.array( ( r.normal( 0, .02 ), 1., r.normal( 0, .02 ) ) ), .013 * h + .02, h * .33, 0 ); k.lathe( 'bark', [ ( .013 * h * 1.9, -.03 ), ( .013 * h * 1.35, .10 ), ( .013 * h * 1.05, .35 ) ], 11, ( x, 0, z ), '9a8c78' )
	tips = np.array( tips ); m = int( len( tips ) * leaves )
	for i in r.choice( len( tips ), m, replace=False ): p = tips[ i ] + r.normal( 0, .05, 3 ); leaf( k, p, r.uniform( 0, 360 ), r.uniform( -70, 10 ), r.uniform( .07, .11 ), r.uniform( .06, .085 ), .5, r.choice( ( 'a8842c', '8a6a24', 'b89a3a', '6a5a24', '7a4a1c' ) ), n=3 )
	if grate: tree_grate( k, x, z )
	return tips
def tree_grate( k, x, z, s=.75 ):
	k.poly( 'soil', [ ( -s, -s ), ( s, -s ), ( s, s ), ( -s, s ) ], ( x, .004, z ), ( 1, 0, 0 ), ( 0, 0, 1 ), ( 0, 1, 0 ) ); t = np.linspace( 0, 2 * np.pi, 33 )
	for rr_ in ( .30, .42, .54, .66 ): k.tube( 'iron', [ ( x + rr_ * np.cos( a ), .014, z + rr_ * np.sin( a ) ) for a in t ], .012, 4, '34302c', 1, False )
	[ k.box( 'iron', ( x + a, .012, z + b ), ( w, .02, d ), .002, 1, '34302c', lm=False ) for a, b, w, d in ( ( 0, s, 2 * s + .05, .05 ), ( 0, -s, 2 * s + .05, .05 ), ( s, 0, .05, 2 * s ), ( -s, 0, .05, 2 * s ), ( .48, 0, .5, .03 ), ( -.48, 0, .5, .03 ), ( 0, .48, .03, .5 ), ( 0, -.48, .03, .5 ) ) ]
def litter( k, pts, r, n, y=0., f=None ):  # fallen leaves near pts, blown to the edges
	pts = np.asarray( pts, float )
	for _ in range( n ):
		p = pts[ r.integers( len( pts ) ) ] + r.normal( 0, 1.6, 2 ); s = r.uniform( .05, .085 ); a = r.uniform( 0, 6.28 ); c, q = np.cos( a ) * s, np.sin( a ) * s; yy = ( f( *p ) if f else y ) + .004; l = r.uniform( 0, .012, 5 ); t = r.choice( ( '7d5a2a', '94702f', '5a3a20', 'a4853a', '6d4a24', '46301d' ) ); Q = np.array( [ [ ( p[ 0 ] - c * .5 + q * .42 * w, yy + l[ 0 ] * 0, p[ 1 ] - q * .5 - c * .42 * w ), ( p[ 0 ] + q * .5 * w * 0, yy + .001 + l[ 2 ] * .6, p[ 1 ] ), ( p[ 0 ] + c * .6 + q * .12 * w, yy + l[ 3 ], p[ 1 ] + q * .6 - c * .12 * w ) ] for w in ( -1, 1 ) ] ); Q[ :, 1 ] += np.array( [ ( q * .46 * w, 0, -c * .46 * w ) for w in ( -1, 1 ) ] ); k.grid( 'leaf', Q, tint=t )
# ---------------------------------------------------------------- things people use
def bicycle( k, x, z, ang=0, tint='1c2a3a', lean=9, seed=0, y=0. ):  # wheels in the x y plane, front to +x
	r = np.random.default_rng( seed ); ch, st = 'chrome', 'metalpaint'; dark = '141414'
	with k.at( T( x, y, z ), R( 'y', ang ), R( 'x', lean ) ):
		R_ = .345; t = np.linspace( 0, 2 * np.pi, 25 ); W = ( ( -.53, R_ ), ( .56, R_ ) )
		for i, ( a, b ) in enumerate( W ):
			with k.at( T( a, b, 0 ) ):
				k.tube( 'rubber', [ ( R_ * .955 * np.cos( q ), R_ * .955 * np.sin( q ), 0 ) for q in t ], .017, 6, '181818', 1, False ); k.tube( 'metalgrey', [ ( R_ * .895 * np.cos( q ), R_ * .895 * np.sin( q ), 0 ) for q in t ], .010, 4, None, 1, False ); k.cyl( ch, ( 0, 0, 0 ), .018 if i else .03, .10, 'z', 8 ); [ k.tube( ch, [ ( .02 * np.cos( q + .5 * s ), .02 * np.sin( q + .5 * s ), s * .03 ), ( R_ * .89 * np.cos( q ), R_ * .89 * np.sin( q ), 0 ) ], .0012, 3, None, 1, False ) for j, q in enumerate( np.arange( 20 ) * np.pi / 10 ) for s in ( ( -1, 1 )[ j % 2 ], ) ]
				m = np.linspace( ( .25 if i else .02 ), ( 2.5 if i else 3.0 ), 11 ); k.grid( st, np.array( [ [ ( ( R_ + .03 ) * np.cos( q ), ( R_ + .03 - abs( v ) * .25 ) * np.sin( q ), v ) for q in m ] for v in ( -.03, 0, .03 ) ] ), tint=tint ); k.grid( st, np.array( [ [ ( ( R_ + .028 ) * np.cos( q ), ( R_ + .028 - abs( v ) * .25 ) * np.sin( q ), v ) for q in m ] for v in ( -.03, 0, .03 ) ] ), tint=tint, flip=True )
		bb, seat, head, ht = ( -.08, .29, 0 ), ( -.24, .80, 0 ), ( .37, .80, 0 ), ( .33, .93, 0 ); step = r.random() < .5
		for a, b, q in ( ( bb, seat, .016 ), ( bb, head, .018 ), ( ( -.21, .70, 0 ), ( .345, .86, 0 ), .015 ) if not step else ( ( -.14, .47, 0 ), ( .36, .82, 0 ), .017 ), ( head, ht, .019 ) ): k.tube( st, [ a, b ], q, 8, tint, 1 )
		for s in ( -1, 1 ): k.tube( st, [ ( bb[ 0 ], bb[ 1 ], s * .03 ), ( -.53, R_, s * .06 ) ], .010, 6, tint, 1 ); k.tube( st, [ ( -.225, .74, s * .02 ), ( -.53, R_, s * .06 ) ], .008, 6, tint, 1 ); k.tube( st, [ ( .39, .74, s * .03 ), ( .45, .58, s * .05 ), ( .56, R_, s * .055 ) ], .011, 6, tint, 4 ); k.tube( ch, [ ( bb[ 0 ], bb[ 1 ], s * .06 ), ( bb[ 0 ] + s * .15, bb[ 1 ] - .08 * s, s * .075 ) ], .009, 6, None, 1 ); k.box( 'rubber', ( bb[ 0 ] + s * .15, bb[ 1 ] - .08 * s, s * .13 ), ( .09, .022, .09 ), .006, 1, dark, lm=False ); k.tube( ch, [ ( .31, .985, s * .02 ), ( .33, 1.02, s * .12 ), ( .22, 1.03, s * .25 ), ( .10, 1.02, s * .28 ) ], .011, 6, None, 5 ); k.tube( 'rubber', [ ( .18, 1.03, s * .265 ), ( .08, 1.02, s * .285 ) ], .016, 7, dark, 1 )
		k.tube( ch, [ seat, ( -.265, .90, 0 ) ], .012, 6, None, 1 ); k.tube( ch, [ ht, ( .31, .985, 0 ) ], .012, 6, None, 1 ); a = np.linspace( 0, 2 * np.pi, 13 )[ :-1 ]; k.loft( 'leather', [ [ ( -.27 + ( .13 * np.cos( q ) if np.cos( q ) < 0 else .17 * np.cos( q ) ) * f, h_, .085 * np.sin( q ) * ( 1 - .72 * max( 0, np.cos( q ) ) ) * f ) for q in a ] for f, h_ in ( ( .8, .895 ), ( 1, .905 ), ( 1, .93 ), ( .8, .945 ), ( .01, .943 ) ) ], '1c1613' ); k.cyl( 'metalgrey', ( bb[ 0 ], bb[ 1 ], .055 ), .085, .006, 'z', 18 ); k.box( st, ( -.30, .325, .062 ), ( .52, .085, .022 ), .010, 2, tint, lm=False )
		k.lathe( ch, [ ( 0, 0 ), ( .035, .01 ), ( .04, .05 ) ], 10, ( .43, .80, 0 ), None, 'x' ); k.cyl( 'gloss', ( -.90, .52, 0 ), .022, .015, 'x', 8, '7a0c0a' )
		if r.random() < .45: basket_( k, .50, .82 )
		if r.random() < .5: [ k.tube( 'rail', [ ( -.30, .715, s ), ( -.78, .70, s ) ], .006, 4, dark, 1 ) for s in ( -.06, 0, .06 ) ]; [ k.tube( 'rail', [ ( -.70, .70, s * .06 ), ( -.53, R_, s * .07 ) ], .005, 4, dark, 1 ) for s in ( -1, 1 ) ]
def basket_( k, x, y ):
	for q, s in ( ( 0, .78 ), ( .12, .9 ), ( .24, 1. ) ): k.tube( 'rail', [ ( x + a * s, y + q, b * s ) for a, b in roundrect( .30, .38, .04, 3 ) + [ roundrect( .30, .38, .04, 3 )[ 0 ] ] ], .004, 3, '1a1a1a', 1, False )
	[ k.tube( 'rail', [ ( x + a * .78, y, b * .78 ), ( x + a, y + .24, b ) ], .0025, 3, '1a1a1a', 1, False ) for a, b in roundrect( .30, .38, .04, 5 ) ]
def bike_rack( k, x, z, n=5, ang=0, seed=0 ):
	r = np.random.default_rng( seed )
	with k.at( T( x, 0, z ), R( 'y', ang ) ):
		for i in range( n ):
			c = i * .85; k.tube( 'steel', [ ( c, -.05, -.38 ), ( c, .66, -.38 ), ( c, .80, -.24 ), ( c, .80, .24 ), ( c, .66, .38 ), ( c, -.05, .38 ) ], .024, 9, None, 5 )
			if r.random() < .85: bicycle( k, c + .12, r.uniform( -.1, .1 ), 90 if r.random() < .5 else -90, r.choice( ( '1c2a3a', '141414', '5a1a18', '24443a', 'b8b4a8', '3a4a5a', '6a5a2a' ) ), r.uniform( 3, 9 ), int( r.integers( 1e6 ) ) )
def bench( k, x, z, ang=0 ):
	with k.at( T( x, 0, z ), R( 'y', ang ) ):
		for s in ( -.78, .78 ): k.tube( 'iron', [ ( s, 0, .26 ), ( s, .22, .20 ), ( s, .43, .24 ), ( s, .43, -.10 ), ( s, .62, -.17 ), ( s, .86, -.26 ) ], .020, 7, '1e2422', 4 ); k.tube( 'iron', [ ( s, .43, -.06 ), ( s, .2, -.16 ), ( s, 0, -.26 ) ], .020, 7, '1e2422', 4 ); k.tube( 'iron', [ ( s, .44, .22 ), ( s, .64, .22 ), ( s, .66, .10 ), ( s, .64, -.14 ) ], .014, 6, '1e2422', 4 )
		[ k.box( 'oak', ( 0, .455, .21 - i * .078 ), ( 1.8, .032, .062 ), .008, 2, 'b8a080', 'x', lm=False ) for i in range( 5 ) ]
		for y, zz in ( ( .60, -.145 ), ( .70, -.185 ), ( .80, -.225 ) ):
			with k.at( T( 0, y, zz ), R( 'x', -22 ) ): k.box( 'oak', ( 0, 0, 0 ), ( 1.8, .072, .030 ), .008, 2, 'b8a080', 'x', lm=False )
def bin_( k, x, z, tint='24302c' ): k.lathe( 'metalpaint', [ ( .19, 0 ), ( .20, .04 ), ( .215, .72 ), ( .225, .74 ), ( .225, .78 ), ( .19, .80 ), ( .17, .80 ), ( .165, .5 ), ( 0, .5 ) ], 20, ( x, .06, z ), tint ); [ k.box( 'metalpaint', ( x + .222 * np.cos( a ), .46, z + .222 * np.sin( a ) ), ( .012, .60, .012 ), .002, 1, tint, lm=False ) for a in np.arange( 18 ) * np.pi / 9 ]; k.lathe( 'metalpaint', [ ( .23, .96 ), ( .23, .98 ), ( .14, 1.05 ), ( 0, 1.07 ) ], 20, ( x, .06, z ), tint ); [ k.cyl( 'metalpaint', ( x + .20 * np.cos( a ), .93, z + .20 * np.sin( a ) ), .008, .20, 'y', 5, tint ) for a in ( .5, 2.6, 4.7 ) ]
def bollard( k, x, z, y=0. ): k.lathe( 'iron', [ ( .095, 0 ), ( .095, .10 ), ( .075, .14 ), ( .065, .72 ), ( .08, .75 ), ( .08, .79 ), ( .06, .82 ), ( .07, .87 ), ( .05, .93 ), ( 0, .955 ) ], 14, ( x, y, z ), '1e2422' )
def cabinet( k, x, z, ang=0, w=.8, h=1.15 ):
	with k.at( T( x, 0, z ), R( 'y', ang ) ): k.box( 'concrete', ( 0, .05, 0 ), ( w + .06, .12, .40 ), .008, 1, None, lm=False ); k.box( 'metalpaint', ( 0, h / 2 + .10, 0 ), ( w, h, .34 ), .012, 2, '6a7068', lm=False ); k.box( 'metalpaint', ( 0, h + .115, .0 ), ( w + .06, .03, .40 ), .008, 1, '5a6058', lm=False ); k.box( 'metalpaint', ( 0, h / 2 + .10, .172 ), ( .006, h - .1, .004 ), 0, 0, '1a1a1a', lm=False ); k.cyl( 'steel', ( .06, h * .55, .175 ), .014, .012, 'z', 8 ); [ k.pic( 'note_*', .10, .14, at=None ) if 0 else None ]
def adcolumn( k, x, z ):  # a round column with posters
	with k.at( T( x, 0, z ) ):
		k.lathe( 'granite', [ ( .72, 0 ), ( .72, .28 ), ( .66, .34 ) ], 32, tint='8a867e' ); k.lathe( 'metalpaint', [ ( .62, .34 ), ( .62, 2.85 ) ], 32, tint='2c3a34' ); k.lathe( 'copper', [ ( .62, 2.85 ), ( .78, 2.90 ), ( .80, 2.98 ), ( .70, 3.04 ), ( .50, 3.22 ), ( .20, 3.48 ), ( .10, 3.55 ), ( .10, 3.62 ), ( .05, 3.66 ), ( .06, 3.74 ), ( 0, 3.80 ) ], 32 )
		for i in range( 5 ): label_( k, 'photo_*', .625, .55 + ( i % 2 ) * .05, 2.6, 62, i * 72 )
def label_( k, name, r, y0, y1, deg, turn ): x0, a, x1, b = cell( name, k.r ); n = 12; t = np.radians( np.linspace( -deg / 2, deg / 2, n ) + turn ); k.grid( 'print', np.array( [ [ ( r * np.sin( q ), y, r * np.cos( q ) ) for q in t ] for y in ( y0, y1 ) ] ), np.array( [ [ ( x0 + ( x1 - x0 ) * i / ( n - 1 ), v ) for i in range( n ) ] for v in ( b, a ) ] ), uvr=False )
def shelter( k, x, z, ang=0, w=4.2 ):  # tram stop: glass, a bench, a lit board
	with k.at( T( x, 0, z ), R( 'y', ang ) ):
		for a in ( -w / 2, 0, w / 2 ): k.box( 'metalpaint', ( a, 1.25, -.65 ), ( .07, 2.5, .07 ), .006, 1, '2a2d30', lm=False )
		k.box( 'metalpaint', ( 0, 2.52, -.05 ), ( w + .3, .09, 1.55 ), .012, 2, '2a2d30', lm=False ); [ quad( k, 'shop', ( a + .05, .22, -.65 ), ( a + w / 2 - .05, .22, -.65 ), ( a + w / 2 - .05, 2.3, -.65 ), ( a + .05, 2.3, -.65 ) ) for a in ( -w / 2, 0 ) ]; quad( k, 'shop', ( -w / 2, .22, -.6 ), ( -w / 2, .22, .5 ), ( -w / 2, 2.3, .5 ), ( -w / 2, 2.3, -.6 ) ); k.box( 'oak', ( -.4, .46, -.38 ), ( 2.2, .04, .36 ), .008, 2, None, 'x', lm=False ); [ k.box( 'steel', ( a, .23, -.38 ), ( .04, .44, .30 ), .004, 1, lm=False ) for a in ( -1.2, .4 ) ]
		k.box( 'metalpaint', ( w / 2, 1.28, .05 ), ( .14, 2.05, 1.24 ), .012, 2, '2a2d30', lm=False ); x0, a, x1, b = cell( 'photo_*', k.r ); [ quad( k, 'opal', ( w / 2 + s * .073, .42, .05 - s * .54 * -1 ), ( w / 2 + s * .073, .42, .05 + s * .54 * -1 ), ( w / 2 + s * .073, 2.16, .05 + s * .54 * -1 ), ( w / 2 + s * .073, 2.16, .05 - s * .54 * -1 ), 'd8dce0' ) for s in ( -1, 1 ) ]
		for q in k.out[ -2: ]: q[ 'C' ][ :, 3 ] = ( np.log2( 3.2 ) + 4 ) / 16
		[ k.light( ( w / 2 + s * .12, 1.3, .05 ), 700, 5200, .3, 'baked', ( s, 0, 0 ), 88, 'out' ) for s in ( -1, 1 ) ]; k.box( 'opal', ( 0, 2.465, -.1 ), ( w * .7, .02, .10 ), 0, 0, 'e8ecf0', lm=False ); k.out[ -1 ][ 'C' ][ :, 3 ] = ( np.log2( 40. ) + 4 ) / 16; k.light( ( 0, 2.44, -.1 ), 900, 4000, .3, 'baked', ( 0, -1, 0 ), 85, 'out' )
def sign( k, x, z, ang=0, kind='stop', h=2.5 ):
	with k.at( T( x, 0, z ), R( 'y', ang ) ):
		k.cyl( 'zinc', ( 0, h / 2, 0 ), .03, h, 'y', 10 )
		if kind == 'park': k.box( 'enamel', ( 0, h - .3, .035 ), ( .45, .45, .004 ), .001, 1, '16409a', lm=False ); _in( k, T( 0, h - .44, .038 ), letters, 'P', .28, 'enamel', 'eceae4', 'sans', .002 )
		elif kind == 'walk': k.box( 'enamel', ( 0, h - .3, .035 ), ( .5, .5, .004 ), .001, 1, '16409a', lm=False ); k.prism( 'enamel', [ ( -.19, -.5 + h - .0 - h + .02 + .02, ), ( .19, -.46 ), ( 0, -.13 ) ], .010, .001, 1, 'eceae4' ) if 0 else None
		elif kind == 'no': k.lathe( 'enamel', [ ( .30, 0 ), ( .30, .004 ), ( .24, .0045 ), ( .24, .0045 ) ], 28, ( 0, h - .32, .034 ), 'a81c16', 'z' ); k.lathe( 'enamel', [ ( .24, .0044 ), ( 0, .0044 ) ], 28, ( 0, h - .32, .034 ), '1a3c8a', 'z' )
		elif kind == 'street': k.box( 'enamel', ( 0, h - .12, .035 ), ( .95, .2, .006 ), .002, 1, '1c2c4a', lm=False ); _in( k, T( 0, h - .165, .039 ), letters, 'SALTGADE', .10, 'enamel', 'eceae4', 'sans', .002 )
def cafe_table( k, x, z, r, chairs=2 ):
	with k.at( T( x, 0, z ), R( 'y', r.uniform( 0, 90 ) ) ):
		k.cyl( 'marble', ( 0, .73, 0 ), .30, .022, 'y', 24 ); k.lathe( 'iron', [ ( .20, 0 ), ( .20, .015 ), ( .04, .05 ), ( .022, .10 ), ( .02, .66 ), ( .06, .72 ) ], 12, tint=IRON )
		for i in range( chairs ):
			with k.at( R( 'y', i * 360 / chairs + r.uniform( -20, 20 ) ), T( 0, 0, .58 + r.uniform( 0, .2 ) ), R( 'y', 180 + r.uniform( -15, 15 ) ) ): folding_chair( k )
		if r.random() < .7: _in( k, T( .1, .742, .05 ), cup_of, 'dcd8ce' )
		k.lathe( 'glass', [ ( .035, 0 ), ( .04, .07 ) ], 10, ( -.08, .742, -.06 ) ); 
def folding_chair( k, tint='2c4a3c' ):
	for s in ( -.19, .19 ): k.tube( 'rail', [ ( s, 0, .20 ), ( s, .45, -.02 ), ( s, .84, -.20 ) ], .010, 6, IRON, 1 ); k.tube( 'rail', [ ( s * .92, 0, -.22 ), ( s * .92, .45, .18 ) ], .010, 6, IRON, 1 )
	[ k.box( 'woodpaint', ( 0, .455, -.15 + i * .068 ), ( .40, .014, .055 ), .004, 1, tint, 'x', lm=False ) for i in range( 6 ) ]; [ k.box( 'woodpaint', ( 0, y, zz ), ( .40, .06, .014 ), .004, 1, tint, 'x', lm=False ) for y, zz in ( ( .68, -.135 ), ( .78, -.18 ) ) ]
