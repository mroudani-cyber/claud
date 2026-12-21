# Assembles the island and renders one view.
#   blender -b -P blender/build_island.py -- view out.png WxH spp
import bpy, sys, os, math, time, numpy as np
sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
from kit import *
import extras as E
view, out, res, spp = sys.argv[ sys.argv.index( '--' ) + 1: ][ :4 ]; res = [ int( x ) for x in res.split( 'x' ) ]; t0 = time.time()
for o in list( bpy.data.objects ): bpy.data.objects.remove( o, do_unlink=True )
TX, TY, TZ = -78., -60., 8.2; CX, CY, CZ = 118., 48., 21.5; lx, ly, lr, lz = Z[ 'lake' ]
# camera x,y,height above ground, target, lens, sun azimuth/elevation tweak
V = { 'temple': ( ( -29, -34, 1.15 ), ( -72, -57, 12.0 ), 27 ), 'cottage': ( ( 101, 33, 1.7 ), ( 117, 47.5, 24.0 ), 25 ), 'falls': ( ( 90, 74, 2.2 ), ( 71, 114, 44 ), 26 ), 'aerial': ( ( 330, -560, 250 ), ( 5, 10, 25 ), 30 ), 'beach': ( ( -190, -352, 1.9 ), ( -60, -300, 8 ), 26 ), 'forest': None, 'camp': ( ( 23.6, -157.5, 1.55 ), ( 29.6, -148.6, 8.7 ), 28 ), 'path': ( ( -76, -116, 1.7 ), ( -100, -70, 11.5 ), 28 ) }
if view == 'forest':  # the thickest wood on gentle ground
	k_ = np.ones( 15 ) / 15; bl = lambda A: np.apply_along_axis( np.convolve, 0, np.apply_along_axis( np.convolve, 1, A, k_, 'same' ), k_, 'same' ); sc_ = bl( Z[ 'm_forest' ] ) - .04 * bl( Z[ 'slope' ] ) - 2 * ( h < 7 ) - 1 * ( Z[ 'dw' ] < 14 ); j_, i_ = np.unravel_index( sc_.argmax(), sc_.shape ); fx, fy = i_ * CELL - SIZE / 2, j_ * CELL - SIZE / 2; V[ 'forest' ] = ( ( fx - 7, fy - 8, 1.45 ), ( fx, fy, float( ground( fx, fy ) ) + 1.7 ), 26 ); print( 'forest at', fx, fy )
if view == 'beach':  # the widest gentle sand; look along the waterline
	k_ = np.ones( 21 ) / 21; bl = lambda A: np.apply_along_axis( np.convolve, 0, np.apply_along_axis( np.convolve, 1, A, k_, 'same' ), k_, 'same' ); sc_ = bl( Z[ 'm_sand' ] * ( Z[ 'slope' ] < 12 ) * ( h > -1 ) * ( h < 6 ) ) - 3 * ( ( h < .6 ) | ( h > 1.3 ) ) - 3 * ( Z[ 'slope' ] > 10 ); sc_[ :60 ] = sc_[ -60: ] = -9; sc_[ :, :60 ] = sc_[ :, -60: ] = -9; j_, i_ = np.unravel_index( sc_.argmax(), sc_.shape ); fx, fy = i_ * CELL - SIZE / 2, j_ * CELL - SIZE / 2; gy_, gx_ = np.gradient( bl( h ), CELL ); up_ = np.array( ( gx_[ j_, i_ ], gy_[ j_, i_ ] ) ); up_ /= np.linalg.norm( up_ ); al_ = np.array( ( -up_[ 1 ], up_[ 0 ] ) ); t_ = np.array( ( fx, fy ) ) + al_ * 30 - up_ * 9; V[ 'beach' ] = ( ( fx, fy, 1.7 ), ( *t_, 1.2 ), 25 ); print( 'beach at', fx, fy, 'land rises', up_ )
V = V[ view ]
cx, cy, ch = V[ 0 ]; cz = max( float( ground( cx, cy ) ), float( np.nan_to_num( samp( np.nan_to_num( W, nan=-9 ), cx, cy ), nan=0 ) ), 0 ) + ch if view != 'aerial' else ch; cam = ( cx, cy, cz ); tgt = V[ 1 ]; far_view = view == 'aerial'
half = 18 / V[ 2 ] * 1.05
# ================================================ land
m, nt, o = mat( 'land' ); P = nd( nt, 'NewGeometry' ).outputs[ 'Position' ]
A = scan( nt, 'leafy_grass', 2.6 ); A2 = scan( nt, 'aerial_grass_rock', 9. ); F_ = scan( nt, 'forrest_ground_01', 2.4 ); Sd = scan( nt, 'coast_sand_01', 1.15 ); fine_ = noi( nt, 900., P, 2 ); lump = noi( nt, 1.6, P, 3 ); Sd = [ mixc( nt, 1., Sd[ 0 ], nd_rgb( nt, math_( nt, 'MULTIPLY', rmp( nt, fine_, .3, .7, .78, 1.12 ), rmp( nt, lump, .3, .7, .88, 1.06 ) ) ), 'MULTIPLY' ), Sd[ 1 ], math_( nt, 'ADD', math_( nt, 'MULTIPLY', Sd[ 2 ], .16 ), math_( nt, 'ADD', math_( nt, 'MULTIPLY', fine_, .035 ), math_( nt, 'MULTIPLY', lump, .30 ) ) ) ]; Dm = scan( nt, 'damp_sand', 1.3 ); Dm[ 2 ] = math_( nt, 'MULTIPLY', Dm[ 2 ], .25 ); wob = nd( nt, 'VectorMath', operation='ADD' ); ns_ = nd( nt, 'TexNoise' ); ns_.inputs[ 'Scale' ].default_value = .05; nt.links.new( P, ns_.inputs[ 0 ] ); sv_ = nd( nt, 'VectorMath', operation='SCALE' ); sv_.inputs[ 'Scale' ].default_value = 7; nt.links.new( ns_.outputs[ 'Color' ], sv_.inputs[ 0 ] ); nt.links.new( P, wob.inputs[ 0 ] ); nt.links.new( sv_.outputs[ 0 ], wob.inputs[ 1 ] ); Rk = scan( nt, 'cliff_side', 11., wob.outputs[ 0 ], .5 ); Rj = scan( nt, 'cliff_side', 43., wob.outputs[ 0 ], .5 ); jj_ = rmp( nt, noi( nt, .09, P, 5 ), .4, .6 ); Rk = [ mixc( nt, jj_, Rk[ 0 ], Rj[ 0 ] ), mixf( nt, jj_, Rk[ 1 ], Rj[ 1 ] ), mixf( nt, jj_, Rk[ 2 ], Rj[ 2 ] ) ]; R2 = scan( nt, 'mossy_rock', 4. ); Pt = scan( nt, 'brown_mud_rocks_01', 2.2 )
big = noi( nt, .035, P, 6 ); mid = noi( nt, .35, P, 5 ); mx3 = lambda f, a, b: [ mixc( nt, f, a[ 0 ], b[ 0 ] ), mixf( nt, f, a[ 1 ], b[ 1 ] ), mixf( nt, f, a[ 2 ], b[ 2 ] ) ]
G_ = mx3( rmp( nt, mid, .42, .62 ), A, A2 ); F_[ 0 ] = mixc( nt, 1., F_[ 0 ], ( .55, .47, .36, 1 ), 'MULTIPLY' ); G_[ 0 ] = mixc( nt, 1., G_[ 0 ], mixc( nt, rmp( nt, big, .35, .65 ), ( .50, .74, .26, 1 ), ( .80, .88, .36, 1 ) ), 'MULTIPLY' )
C = mx3( rmp( nt, attr( nt, 'forest' ), .2, .7 ), G_, F_ ); hs_ = nd( nt, 'HueSaturation' ); hs_.inputs[ 'Saturation' ].default_value = .42; hs_.inputs[ 'Value' ].default_value = .62; nt.links.new( Rk[ 0 ], hs_.inputs[ 'Color' ] ); Rk[ 0 ] = hs_.outputs[ 0 ]; rk = mx3( rmp( nt, mid, .44, .6 ), Rk, R2 ); C = mx3( attr( nt, 'rock' ), C, rk ); C = mx3( attr( nt, 'sand' ), C, Sd ); wetk = attr( nt, 'wetk' ); C = mx3( math_( nt, 'MULTIPLY', wetk, .8 ), C, Dm )
C = mx3( math_( nt, 'MULTIPLY', attr( nt, 'path' ), rmp( nt, mid, .3, .5, .55, 1 ) ), C, Pt ); C[ 1 ] = mixf( nt, wetk, C[ 1 ], .22 ); C[ 0 ] = mixc( nt, 1., C[ 0 ], nd_rgb( nt, rmp( nt, big, .3, .7, .8, 1.1 ) ), 'MULTIPLY' )
finish( nt, o, *C[ :2 ], C[ 2 ], .09, .3 )
ax = np.linspace( -SIZE / 2, SIZE / 2, N ); X, Y = np.meshgrid( ax, ax ); I = np.arange( N * N ).reshape( N, N ); quad = lambda I: np.stack( [ I[ :-1, :-1 ], I[ :-1, 1: ], I[ 1:, 1: ], I[ 1:, :-1 ] ], -1 )
wetk = np.clip( 1 - Z[ 'dw' ] / 1.6, 0, 1 ) * ( h > -.2 ) + np.clip( 1 - np.abs( h - .1 ) / .55, 0, 1 ); hh = h.copy()
rs = np.random.default_rng( 2 ); q = Z[ 'm_rock' ]; 
for k_, a_ in ( ( 3, 1.5 ), ( 7, 2.2 ), ( 17, 3.2 ) ):  # broken rock faces
	g_ = rs.standard_normal( ( N // k_ + 3, N // k_ + 3 ) ); jj, ii = np.meshgrid( np.arange( N ) / k_, np.arange( N ) / k_, indexing='ij' ); a0, b0 = jj.astype( int ), ii.astype( int ); fu, fv = jj - a0, ii - b0; n_ = ( g_[ a0, b0 ] * ( 1 - fu ) * ( 1 - fv ) + g_[ a0 + 1, b0 ] * fu * ( 1 - fv ) + g_[ a0, b0 + 1 ] * ( 1 - fu ) * fv + g_[ a0 + 1, b0 + 1 ] * fu * fv ); hh += np.clip( q * 1.6 - .6, 0, 1 ) * ( 1 - np.clip( Z[ 'm_forest' ] * 2, 0, 1 ) ) * ( .4 - np.abs( n_ ) ) * a_ * ( .3 if k_ == 3 else .7 )
land = mesh( 'land', np.c_[ X.ravel(), Y.ravel(), hh.ravel() ], quad( I ).reshape( -1, 4 ), m, True, { k: Z[ 'm_' + k ] for k in ( 'forest', 'rock', 'sand', 'path' ) } | { 'wetk': np.clip( wetk, 0, 1 ) } )
# ================================================ water: the sea, and the river that falls into the lake
sea_m = water_mat( 'sea', ( ( .11, .55, 1.8 ), ( .5, .16, 1.5 ), ( 2.4, .035, 1.3 ) ), ( .008, .05, .075 ), ( .045, .15, .14 ), 3.2, .5 ); n2 = 260; a2 = np.sign( np.linspace( -1, 1, n2 ) ) * np.abs( np.linspace( -1, 1, n2 ) ) ** 1.0 * SIZE / 2; X2, Y2 = np.meshgrid( ax[ ::2 ], ax[ ::2 ] ); I2 = np.arange( X2.size ).reshape( X2.shape ); hs = h[ ::2, ::2 ]; keep = ( hs[ :-1, :-1 ] < 1 ) | ( hs[ 1:, 1: ] < 1 )
mesh( 'sea', np.c_[ X2.ravel(), Y2.ravel(), np.zeros( X2.size ) ], quad( I2 )[ keep ], sea_m, True, { 'depth': np.maximum( -hs, 0 ), 'steep': np.zeros( X2.size ) } )
e, f = SIZE / 2, 60000.; Vv = [ ( -e, -e ), ( e, -e ), ( e, e ), ( -e, e ), ( -f, -f ), ( f, -f ), ( f, f ), ( -f, f ) ]; mesh( 'sea_far', [ ( x, y, 0 ) for x, y in Vv ], [ ( 4, 5, 1, 0 ), ( 5, 6, 2, 1 ), ( 6, 7, 3, 2 ), ( 7, 4, 0, 3 ) ], sea_m, True, { 'depth': [ 40 ] * 8, 'steep': [ 0 ] * 8 } )
riv_m = water_mat( 'river', ( ( .9, .018, 2.2 ), ( 3.5, .010, 1.6 ), ( 11, .003, 1.2 ) ), ( .012, .035, .022 ), ( .09, .13, .07 ), 1.3, .03 )
wet = np.isfinite( W ); from_np = np.nan_to_num( W, nan=-99. ); gy, gx = np.gradient( np.where( wet, W, 0 ), CELL ); steep = np.where( wet, np.clip( np.hypot( gx, gy ), 0, 2 ), 0 )
er = wet[ :-1, :-1 ] & wet[ 1:, 1: ] & wet[ :-1, 1: ] & wet[ 1:, :-1 ]; sidew = np.zeros_like( wet ); inner = wet.copy(); inner[ 1:-1, 1:-1 ] = wet[ 1:-1, 1:-1 ] & wet[ :-2, 1:-1 ] & wet[ 2:, 1:-1 ] & wet[ 1:-1, :-2 ] & wet[ 1:-1, 2: ]; steep = steep * inner
Wj = np.where( wet, W, 0 ) + steep * rs.normal( 0, .10, W.shape ) * ( steep > .4 ); used = np.unique( quad( I )[ er ] ); re = np.zeros( N * N, int ); re[ used ] = np.arange( len( used ) )
mesh( 'river', np.c_[ X.ravel(), Y.ravel(), Wj.ravel() ][ used ], re[ quad( I )[ er ] ], riv_m, True, { 'depth': np.maximum( Wj - h, 0 ).ravel()[ used ], 'steep': steep.ravel()[ used ] } )
print( 'land+water', round( time.time() - t0, 1 ) )
near_t = math.hypot( cx - TX, cy - TY ) < 190; near_c = math.hypot( cx - CX, cy - CY ) < 170
# ================================================ the temple: six by nine Doric, long fallen in
stone = scan_mat( 'temple_stone', 'mossy_sandstone', 2.2, .05, ( 1.12, 1.0, .9 ), .5 ); T = Heap(); tops = []; nx, ny, sp = 6, 9, 2.35; hx, hy = ( nx - 1 ) * sp / 2, ( ny - 1 ) * sp / 2; HC = 5.4; g0 = TZ - .15
for lv, ext in enumerate( ( 1.75, 1.35, .95 ) ):  # three steps
	z0 = g0 + lv * .36; ex, ey = hx + ext, hy + ext
	for sx in ( -1, 1 ):
		for k in range( int( ey * 2 / 1.5 ) ): rng.random() > ( .04 + .03 * lv ) and T.add( *block( ( .9, 1.46, .37 ), ( TX + sx * ( ex - .45 ), TY - ey + 1.5 * k + .85, z0 + .18 + rng.normal( 0, .008 ) ), rng.normal( 0, .008 ), chip=.05 ) )
	for sy in ( -1, 1 ):
		for k in range( int( ex * 2 / 1.5 ) ): rng.random() > .05 and T.add( *block( ( 1.46, .9, .37 ), ( TX - ex + 1.5 * k + .85, TY + sy * ( ey - .45 ), z0 + .18 ), rng.normal( 0, .008 ), chip=.05 ) )
fz = g0 + 1.08
for i in range( int( 2 * hx + 1 ) ):
	for j in range( int( 2 * hy + 1 ) ): rng.random() > .1 and T.add( *block( ( 1.0, 1.0, .3 ), ( TX - hx + i, TY - hy + j, fz - .15 + rng.normal( 0, .012 ) ), 0, rng.normal( 0, .008, 2 ), .02 ) )
full = lambda i, j: not ( ( i == nx - 1 and j in ( 4, 5 ) ) or ( i == 0 and j in ( 2, 3, 6 ) ) or ( j == 0 and i in ( 2, 3 ) ) )  # which columns still stand whole
cols = [ ( i, j ) for i in range( nx ) for j in range( ny ) if i in ( 0, nx - 1 ) or j in ( 0, ny - 1 ) ]; cxy = lambda i, j: ( TX - hx + i * sp, TY - hy + j * sp )
for i, j in cols:
	x, y = cxy( i, j ); ok = full( i, j ); H_ = HC if ok else rng.uniform( .8, 3.2 ); T.add( *column( H_, .56, .44, ( x, y, fz ), not ok ) )
	if ok:
		a = np.arange( 48 ) / 48 * 2 * np.pi; pr = [ ( .45, 0 ), ( .47, .05 ), ( .60, .2 ), ( .68, .30 ), ( .66, .34 ) ]; Vc = np.concatenate( [ np.c_[ r * np.cos( a ), r * np.sin( a ), np.full( 48, z ) ] for r, z in pr ] ) + ( x, y, fz + HC - .02 ); Fc = [ ( k * 48 + q, k * 48 + ( q + 1 ) % 48, ( k + 1 ) * 48 + ( q + 1 ) % 48, ( k + 1 ) * 48 + q ) for k in range( 4 ) for q in range( 48 ) ]; T.add( Vc, Fc ); T.add( *block( ( 1.42, 1.42, .28 ), ( x, y, fz + HC + .45 ), rng.normal( 0, .02 ), cuts=5, chip=.09 ) )
za = fz + HC + .59
def span( a, b ):
	( x0, y0 ), ( x1, y1 ) = cxy( *a ), cxy( *b ); mx, my = ( x0 + x1 ) / 2, ( y0 + y1 ) / 2; al = x0 == x1; L = sp + .02; S = lambda w, l, hh: ( w, l, hh ) if al else ( l, w, hh ); out_ = np.array( ( np.sign( x0 - TX ), 0 ) if al else ( 0, np.sign( y0 - TY ) ) )
	T.add( *block( S( 1.02, L, .72 ), ( mx, my, za + .36 ), cuts=9, chip=.12 ) ); T.add( *block( S( 1.12, L, .10 ), ( mx, my, za + .77 ), wear=.02 ) ); T.add( *block( S( .96, L, .66 ), ( mx, my, za + 1.14 ), cuts=9, chip=.10 ) )
	for u in ( -.5, 0., .5 ):  # triglyphs
		for q in ( -.14, 0, .14 ): c_ = np.array( ( mx, my ) ) + out_ * .5 + ( np.array( ( 0, 1 ) ) if al else np.array( ( 1, 0 ) ) ) * ( u * sp + q ); T.add( *block( S( .10, .105, .62 ), ( *c_, za + 1.14 ), wear=.02 ) )
	T.add( *block( S( 1.62, L, .24 ), ( mx + out_[ 0 ] * .22, my + out_[ 1 ] * .22, za + 1.60 ), cuts=9, chip=.12 ) )
ring = [ ( ( nx - 1, j ), ( nx - 1, j + 1 ) ) for j in range( ny - 1 ) ] + [ ( ( 0, j ), ( 0, j + 1 ) ) for j in range( ny - 1 ) ] + [ ( ( i, 0 ), ( i + 1, 0 ) ) for i in range( nx - 1 ) ] + [ ( ( i, ny - 1 ), ( i + 1, ny - 1 ) ) for i in range( nx - 1 ) ]
for a, b in ring: full( *a ) and full( *b ) and span( a, b )
zp = za + 1.74  # pediments: the north one nearly whole, the south one a fragment
for sy, keepx in ( ( 1, lambda x: x < hx * .55 ), ( -1, lambda x: x > hx * .35 ) ):
	y = TY + sy * hy
	for k in range( 14 ):
		x = -hx - .4 + ( k + .5 ) * ( 2 * hx + .8 ) / 14; H_ = ( hx + .8 - abs( x ) ) * .30
		if not keepx( x ): continue
		w_ = ( 2 * hx + .8 ) / 14; n_ = max( 1, int( H_ / .5 ) ); [ T.add( *block( ( w_, .5, H_ / n_ ), ( TX + x, y, zp + ( q + .5 ) * H_ / n_ ), wear=.03, chip=.06 ) ) for q in range( n_ ) ]
		T.add( *block( ( w_ * 1.06, 1.5, .2 ), ( TX + x, y + sy * .15, zp + H_ + .1 ), 0, ( 0, math.atan( .30 ) * np.sign( x ) ), .03, chip=.08 ) )
for k in range( 95 ):  # what came down
	a = rng.random() * 6.283; r = rng.uniform( .3, 1.35 ); x, y = TX + math.cos( a ) * hx * r * 1.1, TY + math.sin( a ) * hy * r * 1.05; ins = abs( x - TX ) < hx + .6 and abs( y - TY ) < hy + .6; z = fz if ins else float( ground( x, y ) ); s = rng.uniform( .25, 1.15, 3 ) * ( 1.1, 1.2, .7 )
	T.add( *block( s, ( x, y, z + s[ 2 ] * .32 ), rng.random() * 6.3, rng.normal( 0, .28, 2 ), .06, chip=.16 ) )
for k in range( 5 ):  # fallen drums
	x, y = TX + rng.uniform( -4, 8 ), TY + rng.uniform( -11, 11 ); z = fz if abs( x - TX ) < hx + .5 and abs( y - TY ) < hy + .5 else float( ground( x, y ) ); T.add( *column( rng.uniform( .9, 1.5 ), .54, .5, ( x, y, z + .48 ), True, tilt=Matrix.Rotation( math.pi / 2 + rng.normal( 0, .06 ), 4, 'X' ).to_3x3().to_4x4() @ Matrix.Rotation( rng.random() * 3, 4, 'Z' ) ) )
temple = T.build( 'temple', stone ) if near_t or far_view else None; print( 'temple', round( time.time() - t0, 1 ) )
# ================================================ the cottage
plaster = scan_mat( 'plaster', 'worn_mossy_plasterwall', 2.6, .05, ( 1.18, 1.12, 1.0 ) ); fstone = scan_mat( 'fieldstone', 'old_stone_wall', 2.0, .08, None, .35 ); wood = scan_mat( 'wood', 'dark_wooden_planks', 1.3, .02, ( 1.2, 1.05, .9 ) ); tile = scan_mat( 'tile', 'clay_roof_tiles_02', 3.0, .02, ( .72, .62, .55 ), .42 )
if near_c or far_view:
	yaw = -.38; Rm = Matrix.Rotation( yaw, 3, 'Z' ); w2, d2, wh = 4.6, 3.0, 3.0; pitch = math.radians( 47 ); w_ = lambda p: np.asarray( p ) @ np.array( Rm ).T + ( CX, CY, CZ ); W_, S_, D_ = Heap(), Heap(), Heap()
	OP = [ ( -1, 0, -2.6, 1.3, 1.2, .95 ), ( -1, 0, -.35, 0, 1.15, 2.1 ), ( -1, 0, 2.3, 1.3, 1.2, .95 ), ( 1, 0, .8, 1.3, 1.1, .95 ), ( 0, 1, 0, 1.3, 1., .95 ), ( 0, 1, 0, 3.7, .7, .8 ) ]  # openings: side y, side x, along, sill, width, height
	def wall( n_, L, top, place, ops ):  # a wall as a fine grid with the openings left out and their reveals built
		st = .1; us = np.arange( -L, L + st / 2, st ); vs = np.arange( -.5, top.max() + st, st ); q = lambda u: np.interp( u, np.linspace( -L, L, len( top ) ), top ); V_, F2, id_ = [], [], {}
		for i in range( len( us ) - 1 ):
			for j in range( len( vs ) - 1 ):
				u, v = us[ i ] + st / 2, vs[ j ] + st / 2
				if v > q( u ) + .02 or any( abs( u - a ) < b / 2 and s < v < s + c for a, s, b, c in ops ): continue
				for o_ in ( 0., -.42 ):
					f4 = []
					for di, dj in ( ( 0, 0 ), ( 1, 0 ), ( 1, 1 ), ( 0, 1 ) ):
						key = ( i + di, j + dj, o_ )
						if key not in id_: uu = us[ i + di ]; vv = min( vs[ j + dj ], q( np.clip( uu, -L, L ) ) + .05 ); id_[ key ] = len( V_ ); b_ = .05 * noise.noise( Vector( ( uu * .6, vv * .6, n_ * 9 ) ) ) + .02 * noise.noise( Vector( ( uu * 3, vv * 3, n_ * 9 ) ) ); V_.append( place( uu, vv, o_ + b_ ) )
						f4.append( id_[ key ] )
					F2.append( f4 )
		W_.add( w_( V_ ), F2 )
		for a, s, b, c in ops:  # reveals, lintel and frame
			for u, v, su, sv in ( ( a - b / 2, s + c / 2, .07, c ), ( a + b / 2, s + c / 2, .07, c ), ( a, s + c + .06, b + .5, .2 ), ( a, s - .03, b + .24, .1 ) ):
				if s == 0 and sv == .1: continue
				Bv, Bf = block( ( su, .46, sv ), ( 0, 0, 0 ), wear=.015 ); D_.add( w_( [ place( u + p[ 0 ], v + p[ 2 ], -.2 + p[ 1 ] ) for p in Bv ] ), Bf )
			if s == 0:
				for k in range( 6 ): Bv, Bf = block( ( b / 6 - .008, .06, c - .02 ), ( 0, 0, 0 ), wear=.008 ); D_.add( w_( [ place( a - b / 2 + ( k + .5 ) * b / 6 + p[ 0 ], c / 2 + p[ 2 ], -.22 + p[ 1 ] ) for p in Bv ] ), Bf )
			else:
				for su, sv, u, v in ( ( .045, c, a, s + c / 2 ), ( b, .045, a, s + c * .5 ), ( .06, c, a - b / 2 + .06, s + c / 2 ), ( .06, c, a + b / 2 - .06, s + c / 2 ), ( b, .06, a, s + c - .05 ), ( b, .06, a, s + .06 ) ): Bv, Bf = block( ( su, .05, sv ), ( 0, 0, 0 ), wear=.006 ); D_.add( w_( [ place( u + p[ 0 ], v + p[ 2 ], -.2 + p[ 1 ] ) for p in Bv ] ), Bf )
				glass.append( w_( [ place( a + x * b / 2, s + c / 2 + y * c / 2, -.21 ) for x, y in ( ( -1, -1 ), ( 1, -1 ), ( 1, 1 ), ( -1, 1 ) ) ] ) )
				if s < 2:
					for sg in ( -1, 1 ): Bv, Bf = block( ( b / 2, .045, c + .06 ), ( 0, 0, 0 ), wear=.01 ); D_.add( w_( [ place( a + sg * ( b * .77 ) + p[ 0 ], s + c / 2 + p[ 2 ], .06 + p[ 1 ] + abs( p[ 0 ] + sg * b / 4 ) * .12 ) for p in Bv ] ), Bf )  # shutters
	glass = []; gab = lambda: np.array( [ wh, wh + d2 * math.tan( pitch ), wh ] ); o_ = lambda a, b: [ x[ 2: ] for x in OP if x[ 0 ] == a and x[ 1 ] == b ]
	wall( 1, w2, np.array( [ wh, wh ] ), lambda u, v, o: ( u, -d2 - o, v ), o_( -1, 0 ) ); wall( 2, w2, np.array( [ wh, wh ] ), lambda u, v, o: ( -u, d2 + o, v ), o_( 1, 0 ) ); wall( 3, d2, gab(), lambda u, v, o: ( w2 + o, u, v ), o_( 0, 1 ) ); wall( 4, d2, gab(), lambda u, v, o: ( -w2 - o, -u, v ), [] )
	for sx in ( -1, 1 ):  # corner stones
		for sy in ( -1, 1 ): [ S_.add( *( lambda b: ( w_( b[ 0 ] ), b[ 1 ] ) )( block( ( .62 if k % 2 else .4, .4 if k % 2 else .62, .30 ), ( sx * ( w2 - .13 ), sy * ( d2 - .13 ), .1 + k * .31 ), 0, wear=.05, chip=.05 ) ) ) for k in range( 10 ) ]
	for k in range( 14 ): S_.add( *( lambda b: ( w_( b[ 0 ] ), b[ 1 ] ) )( block( ( 1.15 - .012 * k, .85, .42 ), ( -w2 + .35, .15, wh - .6 + k * .41 ), rng.normal( 0, .02 ), wear=.05, chip=.08 ) ) )
	S_.add( *( lambda b: ( w_( b[ 0 ] ), b[ 1 ] ) )( block( ( 1.35, 1.05, .16 ), ( -w2 + .35, .15, wh + 5.2 ), wear=.03 ) ) )
	for k in ( -1, 1 ): S_.add( *( lambda b: ( w_( b[ 0 ] ), b[ 1 ] ) )( block( ( 1.7, .7, .18 ), ( -.35, -d2 - .5, -.02 ), wear=.04 ) ) )
	for sg in ( -1, 1 ):  # rafters and boards under the tiles
		c_, s_ = math.cos( pitch ), math.sin( pitch ); L = d2 / c_ + .55
		for x in np.arange( -w2 - .3, w2 + .35, .72 ): Bv, Bf = block( ( .09, L, .13 ), ( 0, 0, 0 ), wear=.01 ); D_.add( w_( [ ( x + p[ 0 ], sg * ( L / 2 + p[ 1 ] ) * c_, wh + d2 * math.tan( pitch ) + .05 - ( L / 2 + p[ 1 ] ) * s_ + p[ 2 ] ) for p in Bv ] ), Bf )
		Bv, Bf = block( ( 2 * w2 + .7, L, .04 ), ( 0, 0, 0 ), wear=.01 ); D_.add( w_( [ ( p[ 0 ], sg * ( L / 2 + p[ 1 ] ) * c_, wh + d2 * math.tan( pitch ) + .15 - ( L / 2 + p[ 1 ] ) * s_ + p[ 2 ] ) for p in Bv ] ), Bf )
	cott = [ W_.build( 'cottage_walls', plaster ), S_.build( 'cottage_stone', fstone ) ]; D_.build( 'cottage_wood', wood )
	gm, nt, o = mat( 'glass' ); finish( nt, o, ( .02, .025, .025, 1 ), .06, None, spec=.8 ); mesh( 'glass', np.concatenate( glass ), np.arange( len( glass ) * 4 ).reshape( -1, 4 ), gm )
	a = np.linspace( -1, 1, 9 ); prof = np.c_[ a * .115, .035 * np.cos( a * 1.5 ) ]; tv = [ ( x * ( 1 - .1 * v ), -.2 + .4 * v, z + .012 * ( 1 - v ) ) for v in ( 0, .5, 1 ) for x, z in prof ] + [ ( x * ( 1 - .1 * v ), -.2 + .4 * v, z + .012 * ( 1 - v ) - .014 ) for v in ( 0, .5, 1 ) for x, z in prof * ( .92, 1 ) ]
	q = lambda b, i, j: b + i * 9 + j; tf = [ ( q( b, i, j ), q( b, i, j + 1 ), q( b, i + 1, j + 1 ), q( b, i + 1, j ) ) for b in ( 0, 27 ) for i in range( 2 ) for j in range( 8 ) ] + [ ( j, j + 1, 28 + j, 27 + j ) for j in range( 8 ) ]; tc = own( [ mesh( 't', tv, tf, tile ) ], 'rooftile' ); TP, TR, TS = [], [], []
	for sg in ( -1, 1 ):
		L = d2 / math.cos( pitch ) + .6
		for r in range( int( L / .27 ) + 1 ):
			for x in np.arange( -w2 - .38, w2 + .4, .205 ):
				if rng.random() < .012: continue
				l = L - r * .27 - .1; sag = -.07 * math.cos( x / w2 * 1.4 ) * math.sin( l / L * 3 ) + .03 * noise.noise( Vector( ( x, r * .3, sg * 5 ) ) ); p = ( x + ( .1 if r % 2 else 0 ) + rng.normal( 0, .006 ), sg * l * math.cos( pitch ), wh + d2 * math.tan( pitch ) + .22 + sag - l * math.sin( pitch ) ); TP.append( w_( [ p ] )[ 0 ] )
				M_ = Rm @ ( Matrix.Rotation( math.pi if sg > 0 else 0, 3, 'Z' ) @ Matrix.Rotation( pitch - .05 + rng.normal( 0, .015 ), 3, 'X' ) @ Matrix.Rotation( rng.normal( 0, .04 ), 3, 'Z' ) ); TR.append( M_.to_euler() )
	for x in np.arange( -w2 - .35, w2 + .4, .3 ): TP.append( w_( [ ( x, 0, wh + d2 * math.tan( pitch ) + .28 ) ] )[ 0 ] ); TR.append( ( Rm @ Matrix.Rotation( math.pi / 2, 3, 'Z' ) @ Matrix.Rotation( .05, 3, 'X' ) ).to_euler() )
	instance( 'tiles', tc, TP, 1.12, TR ); print( 'cottage', round( time.time() - t0, 1 ) )
# ================================================ stone bridge where the path meets the river
PR = Z[ 'path' ]; RV = Z[ 'river' ]; d_ = np.linalg.norm( PR[ :, None, :2 ] - RV[ None, ::4, :2 ], axis=2 ); d_[ PR[ :, 0 ] < 45 ] = 99; i_, j_ = np.unravel_index( d_.argmin(), d_.shape ); bx, by = PR[ i_, :2 ]; rv = RV[ j_ * 4 ]; dr = RV[ min( j_ * 4 + 6, len( RV ) - 1 ), :2 ] - rv[ :2 ]; dr /= np.linalg.norm( dr ); cr = np.array( ( dr[ 1 ], -dr[ 0 ] ) ); cr *= np.sign( cr @ ( PR[ min( i_ + 20, len( PR ) - 1 ), :2 ] - PR[ max( i_ - 20, 0 ), :2 ] ) ) or 1; Bh = Heap(); hw = rv[ 3 ] + 1.4; zw = rv[ 2 ]
def bp( u, v, z ): return np.array( ( bx + cr[ 0 ] * u + dr[ 0 ] * v, by + cr[ 1 ] * u + dr[ 1 ] * v, z ) )
yawb = math.atan2( cr[ 1 ], cr[ 0 ] ); arch = lambda u: zw - .3 + 2.5 * math.sqrt( max( 0, 1 - ( u / hw ) ** 2 ) ); deck = lambda u: zw + 3.0 - .9 * ( abs( u ) / ( hw + 3 ) ) ** 2
for sv in np.linspace( -1.35, 1.35, 5 ):
	for a_ in np.linspace( 0, math.pi, 25 )[ : ]: Bh.add( *block( ( .5, .7, .45 ), bp( math.cos( a_ ) * ( hw + .2 ), sv, zw - .3 + 2.7 * math.sin( a_ ) ), yawb, ( 0, - ( a_ - math.pi / 2 ) * 1.0 ), .04, chip=.04 ) )
for u in np.arange( -hw - 3.4, hw + 3.5, .62 ):
	for sv in ( -1.45, 1.45 ):
		z_ = ( arch( u ) if abs( u ) < hw else zw - 1 ) + .4
		while z_ < deck( u ) + .55: Bh.add( *block( ( .6, .42, .34 ), bp( u + rng.normal( 0, .03 ), sv, z_ ), yawb, wear=.05, chip=.05 ) ); z_ += .33
	for sv in np.arange( -1.1, 1.2, .55 ): Bh.add( *block( ( .6, .54, .3 ), bp( u, sv, deck( u ) - .15 + rng.normal( 0, .015 ) ), yawb, wear=.05 ) )
bridge = Bh.build( 'bridge', fstone )
# ================================================ jetty on the south beach
if view in ( 'beach', 'aerial' ):
	pier = asset( 'modular_wooden_pier', [ 'modular_wooden_pier_section_01', 'modular_wooden_pier_section_02', 'modular_wooden_pier_section_03' ], 'pier' ); sx = -135; sy = next( y for y in np.arange( -200, -480, -1 ) if ground( sx, y ) < .7 ); instance( 'jetty', pier, [ ( sx, sy - k * 3.3, 1.5 ) for k in range( 9 ) ], 1, np.zeros( ( 9, 3 ) ), [ 1 + k % 2 for k in range( 9 ) ] )
# ================================================ ivy
if near_t and not far_view or near_c and not far_view:
	im = leaf_mat( 'ivy', ( .055, .115, .022 ), .3, .3, .38 ); ic = own( [ leaf_mesh( 'l', im ) for _ in range( 1 ) ], 'ivyleaf' )
	if near_t:
		st = [ ( *( np.array( cxy( i, j ) ) + rng.normal( 0, .5, 2 ) ), fz + rng.uniform( 0, .4 ) ) for i, j in cols if rng.random() < .62 for _ in range( 6 ) ]; Lp, Ln = ivy( [ temple ], st, 'i', 150 ); L2, N2 = ivy( [ temple ], [ ( *( np.array( cxy( nx - 1, j ) ) + ( .8, rng.uniform( -1, 1 ) ) ), za + rng.uniform( .8, 1.9 ) ) for j in ( 0, 1, 2, 3, 6, 7, 8 ) for _ in range( 16 ) ], 'i', 60, up=-.35 ); Lp, Ln = np.r_[ Lp, L2 ], np.r_[ Ln, N2 ]; instance( 'ivy_temple', ic, Lp, rng.uniform( .09, .19, len( Lp ) ), face_rot( Ln ) )
	if near_c:
		st = [ w_( [ ( rng.choice( ( -w2 - .3, w2 + .1 ) ) + rng.normal( 0, .5 ), rng.uniform( -d2, d2 ), .1 ) ] )[ 0 ] for _ in range( 70 ) ] + [ w_( [ ( rng.uniform( 2.9, 4.6 ), -d2 - .1, .1 ) ] )[ 0 ] for _ in range( 26 ) ]; Lp, Ln = ivy( cott, st, 'i', 130 ); instance( 'ivy_cottage', ic, Lp, rng.uniform( .08, .16, len( Lp ) ), face_rot( Ln ) )
	print( 'ivy', round( time.time() - t0, 1 ) )
# ================================================ rocks
moss_r = asset( 'rock_moss_set_01', [ f'rock_moss_set_01_rock0{ k }' for k in range( 1, 7 ) ], 'mossrock' ); small_r = asset( 'rock_moss_set_02', [ 'rock_moss_set_02_rock07', 'rock_moss_set_02_rock08', 'rock_moss_set_02_rock09', 'rock_moss_set_02_rock10', 'rock_moss_set_02_rock11' ], 'smallrock' ); bould = asset( 'namaqualand_boulder_04', [ 'namaqualand_boulder_04_LOD2' ], 'boulder' )
E.tint( bould, .35, .85 ); E.tint( moss_r, .6, .9 ); E.tint( small_r, .5, .95 )
dwf = lambda x, y: samp( Z[ 'dw' ], x, y ); far_off = lambda x, y: ( np.hypot( x - TX, y - TY ) > 15 ) & ( np.hypot( x - CX, y - CY ) > 8 )
def put( name, col, p, s0, s1, sink=.25, tilt=.25, pw=1.6 ): s = s0 + ( s1 - s0 ) * rng.random( len( p ) ) ** pw; p = p.copy(); p[ :, 2 ] -= sink * s; instance( name, col, p, s, np.c_[ rng.normal( 0, tilt, ( len( p ), 2 ) ), rng.random( len( p ) ) * 6.28 ] )
put( 'rocks_shore', moss_r, scatter( 3.2, lambda x, y: ( dwf( x, y ) < 3 ) * ( ground( x, y ) > .5 ) * ( samp( Z[ 'slope' ], x, y ) < 35 ) * .16 * far_off( x, y ) + ( samp( Z[ 'slope' ], x, y ) < 27 ) * mask( 'rock', x, y ) * .05 ), .25, 1.3, .3 )
put( 'boulders', bould, scatter( 9, lambda x, y: ( samp( Z[ 'slope' ], x, y ) < 27 ) * mask( 'rock', x, y ) * .4 + ( np.abs( ground( x, y ) ) < 1.2 ) * .03 + .01 * far_off( x, y ) ), .5, 2.6, .35 )
if not far_view: put( 'rocks_small', small_r, frustum( scatter( .8, lambda x, y: ( dwf( x, y ) < 2.5 ) * .30 * ( ground( x, y ) > -1.5 ) + mask( 'path', x, y ) * .02 + .006, cam=cam, far=70 ), cam, tgt, half, far=70 ), .06, .42, .2 )
# ================================================ trees
f1 = asset( 'fir_tree_01', [ 'fir_tree_01_a_LOD1', 'fir_tree_01_b_LOD1', 'fir_tree_01_c_LOD1' ], 'firfar' ); sap = asset( 'fir_sapling_medium', [ f'fir_sapling_medium_{ c }_LOD1' for c in 'abc' ], 'sapling' )
dens = lambda x, y: mask( 'forest', x, y ) * .85 + ( mask( 'rock', x, y ) < .3 ) * ( ground( x, y ) > 6 ) * ( ground( x, y ) < 120 ) * ( dwf( x, y ) > 4 ) * ( mask( 'path', x, y ) < .05 ) * .02
clear = lambda x, y: ( np.hypot( x - TX, y - TY ) > 21 ) & ( np.hypot( x - CX, y - CY ) > 13 )
pts = scatter( 5.6, lambda x, y: dens( x, y ) * clear( x, y ) ); dist = np.hypot( pts[ :, 0 ] - cx, pts[ :, 1 ] - cy ); pts = pts[ dist > 7 ]; dist = dist[ dist > 7 ]; conif = samp( Z[ 'm_forest' ], pts[ :, 0 ], pts[ :, 1 ] ) * rng.random( len( pts ) ) > .24; nearr = dist < 60
inview = lambda p, n=0, f=1e9: frustum( p, cam, tgt, half, n, f, 26 ); u = rng.uniform
if far_view: fc = f1
else: fc = asset( 'fir_tree_01', [ 'fir_tree_01_c_LOD0', 'fir_tree_01_b_LOD1' ], 'firnear' )
q = pts[ conif & nearr ]; q = q if far_view else inview( q ); put( 'firs_near', fc, q, .75, 1.35, .3, .03, 1. ); q = pts[ conif & ~ nearr ]; put( 'firs_far', f1, q if far_view else inview( q ), .7, 1.4, .3, .03, 1. )
br = asset( 'jacaranda_tree', [ 'jacaranda_tree_LOD1' ], 'broad' ); b2 = asset( 'tree_small_02', [ 'tree_small_02_LOD1' ], 'broadsmall' ); q = pts[ ~ conif ]; q = q if far_view else inview( q ); s_ = rng.random( len( q ) ) < .4; put( 'broad', br, q[ s_ ], .42, .72, .5, .02, 1. ); put( 'broadsmall', b2, q[ ~ s_ ], 1.3, 2.4, .1, .03, 1. )
if near_c and not far_view: instance( 'garden_tree', br, [ ( CX + 10, CY + 9, ground( CX + 10, CY + 9 ) - .2 ), ( CX - 8, CY + 12, ground( CX - 8, CY + 12 ) - .2 ) ], .55 )
if near_t and not far_view: instance( 'temple_tree', br, [ ( TX - 14, TY + 14, ground( TX - 14, TY + 14 ) - .2 ), ( TX - 17, TY - 6, ground( TX - 17, TY - 6 ) - .2 ) ], .6 )
q = scatter( 4.6, lambda x, y: ( mask( 'forest', x, y ) * .10 + .012 ) * ( ground( x, y ) > 4 ) * clear( x, y ) * ( mask( 'path', x, y ) < .05 ) * ( dwf( x, y ) > 2 ) * ( mask( 'rock', x, y ) < .6 ) ); q = q[ np.hypot( q[ :, 0 ] - cx, q[ :, 1 ] - cy ) > 5 ]; put( 'saplings', sap, q if far_view else inview( q ), .35, 1.0, .05, .04, 1. )
# ================================================ undergrowth, thick near the camera
if not far_view:
	gm1 = asset( 'grass_medium_01', [ f'grass_medium_01_{ k }_LOD1' for k in ( 'mid_a', 'mid_b', 'mid_c', 'tall_a', 'tall_b', 'tall_c', 'small_a', 'small_b' ) ], 'grass1' ); gm2 = asset( 'grass_medium_02', [ f'grass_medium_02_{ k }' for k in 'abcde' ], 'grass2' ); shr = asset( 'shrub_02', [ f'shrub_02_{ k }_LOD1' for k in 'abcd' ], 'shrub' ); fern = asset( 'fern_02', [ f'fern_02_{ k }' for k in 'abcd' ], 'fern' )
	ok = lambda x, y: ( ground( x, y ) > np.where( mask( 'sand', x, y ) > .3, 9, .6 ) ) * ( mask( 'rock', x, y ) < .55 ) * ( mask( 'path', x, y ) < .35 ) * ( dwf( x, y ) > .15 ) * ~ ( ( np.abs( x - TX ) < hx + 1.8 ) & ( np.abs( y - TY ) < hy + 1.8 ) ) * ( ( np.hypot( x - CX, y - CY ) > 5.6 ) )
	op = lambda x, y: ok( x, y ) * ( 1 - .8 * mask( 'forest', x, y ) )
	for nm, c, sp_, d_, n_, f_, s0, s1 in ( ( 'g_a', gm1, .11, 1., 0, 9, .9, 1.9 ), ( 'g_b', gm1, .20, 1., 9, 28, 1.2, 2.4 ), ( 'g_c', gm2, .42, .8, 0, 45, .5, 1.3 ), ( 'g_d', gm2, .75, .9, 28, 110, 1.0, 1.9 ) ):
		q = frustum( scatter( sp_, lambda x, y: op( x, y ) * d_, cam=cam, near=.5 if n_ == 0 else n_, far=f_ ), cam, tgt, half, max( n_ - 3, 0 ), f_, 2 ); d0 = np.hypot( q[ :, 0 ] - cx, q[ :, 1 ] - cy ); put( nm, c, q[ d0 > 1.1 ], s0, s1, .02, .12, 1. )
	put( 'ferns', fern, frustum( scatter( 1.1, lambda x, y: ok( x, y ) * ( mask( 'forest', x, y ) * .35 + .015 ), cam=cam, near=2, far=70 ), cam, tgt, half, 0, 70 ), .7, 1.7, .03, .1, 1. ); put( 'shrubs', shr, frustum( scatter( 2.6, lambda x, y: ok( x, y ) * ( mask( 'forest', x, y ) * .22 + .05 ), cam=cam, near=4, far=120 ), cam, tgt, half, 0, 120 ), .6, 1.5, .05, .06, 1. )
	fl = [ ( 'dandelion_01', [ f'dandelion_01_{ k }_LOD1' for k in 'abc' ], 1.4 ), ( 'celandine_01', [ f'celandine_01_{ k }_LOD1' for k in 'abcd' ], 1.3 ), ( 'flower_gazania', [ f'flower_gazania_{ k }_LOD1' for k in 'efgh' ], 1.3 ), ( 'periwinkle_plant', [ f'periwinkle_plant_0{ k }_LOD2' for k in ( 1, 2, 3 ) ], 1.2 ) ]
	for a, ns, s_ in fl:
		c = asset( a, ns, a ); sd = rng.random( 2 ) * 50; patch = lambda x, y: np.clip( np.sin( x * .33 + sd[ 0 ] ) * np.sin( y * .29 + sd[ 1 ] ) + np.sin( x * .11 + y * .17 + sd[ 0 ] ) * .4 - .25, 0, 1 ); put( a, c, frustum( scatter( .42, lambda x, y: op( x, y ) * patch( x, y ) * .5, cam=cam, near=1.2, far=60 ), cam, tgt, half, 0, 60 ), s_ * .8, s_ * 1.5, .01, .1, 1. )
	lit = scatter( .5, lambda x, y: ok( x, y ) * mask( 'forest', x, y ) * .02, cam=cam, near=3, far=50 ); put( 'stones', small_r, lit, .04, .16 )
	for c_ in ( gm1, gm2, fern, shr ): E.tint( c_, 1.05, 1.5 )
	E.forest_floor( cam, tgt, half, ok )
	# ---- things people left, and the animals
	fw = np.array( ( tgt[ 0 ] - cx, tgt[ 1 ] - cy ), float ); fw /= np.linalg.norm( fw ); sd_ = np.array( ( fw[ 1 ], -fw[ 0 ] ) ); at = lambda d, s: tuple( np.array( ( cx, cy ) ) + fw * d + sd_ * s ); va = math.atan2( fw[ 1 ], fw[ 0 ] ); gz = lambda p, z=0: ( *p, float( ground( *p ) ) + z )
	an = E.animal
	if view == 'forest': an( 'doe', at( 7.6, 1.5 ), va + 2.3 ); an( 'doe', at( 11.5, -1.8 ), va - 1.7, s=.94 ); an( 'pheasant', at( 4.4, -1.35 ), va + 1.9 ); an( 'owl', at( 3.6, 1.5 ), va + 2.6 )
	if view == 'temple':
		for d, s, a in ( ( 5.6, .9, 1.9 ), ( 7.2, 2.0, 1.5 ), ( 9.0, -.6, 2.3 ), ( 14, -4, -1.2 ), ( 16, -3, -1.5 ) ): an( 'pintail', at( d, s ), va + a, lz - .045 )
		an( 'doe', at( 30.5, -5 ), va + 1.3 ); an( 'doe', at( 32, -2.6 ), va - 1.9, s=.95 ); an( 'buzzard', ( TX + hx, TY - hy + 2 * sp ), va + 2.4, za + 1.7 ); an( 'raven', ( TX + hx * .2, TY + hy ), va + 1.8, zp + 1.55 ); an( 'kingfisher', at( 2.6, -.75 ), va + .9, lz + .02, 1.3 )
	if view == 'cottage': E.garden( CX, CY, w_, wood ); an( 'pheasant', at( 5.2, 1.5 ), va + 1.7 ); an( 'pheasant', at( 7.4, 2.8 ), va - 1.4, s=.9 ); p_ = w_( [ ( 2.4, -8.5, 0 ) ] )[ 0 ]; an( 'raven', p_[ :2 ], va + 1.6, float( ground( *p_[ :2 ] ) ) + .84, .8 )
	if view == 'camp': E.camp( 30, -150, wood ); an( 'wolf', at( 15, -4.6 ), va - 1.9 )
	if view == 'beach':
		an( 'boat_venus', at( 9, -3.0 ), va + 2.5, float( ground( *at( 9, -3.0 ) ) ) - .16, 1, .22 ); E.prop( 'treasure_chest', at( 7, 2.2 ), va + 2.6, .8, ( .06, .05 ), z=float( ground( *at( 7, 2.2 ) ) ) - .07 ); E.prop( 'wine_barrel_01', at( 9, 3.8 ), .6, 1, ( 1.5, 0 ), z=float( ground( *at( 9, 3.8 ) ) ) + .22 ); E.prop( 'dead_tree_trunk', at( 13, 1 ), 1.1, .7 ); [ E.prop( 'lambis_shell', at( 2.4 + .5 * k, rng.uniform( -1.4, 1.4 ) ), k, 1.3 ) for k in range( 7 ) ]
		for d, s, a in ( ( 2.5, -.55, 2.2 ), ( 3.4, .75, .7 ), ( 5.2, -1.2, -2 ) ): an( 'bluecrab', at( d, s ), va + a )
		for d, s, a in ( ( 4.6, .55, 2.5 ), ( 6.2, -.5, 1.1 ), ( 14, -2.2, 2.0 ) ): an( 'gull', at( d, s ), va + a )
		for d, s, z, a, b in ( ( 6.5, -2.9, 3.1, 1.2, .25 ), ( 11, .8, 4.6, 1.9, -.2 ), ( 16, -7, 5.6, .9, .35 ), ( 24, 3, 8, 2.4, .1 ) ): an( 'gull2', at( d, s ), va + a, z, 1, b, -.08 )
	if view == 'falls':
		cl_ = E.tint( asset( 'coastal_cliff_02', [ 'coastal_cliff_02_LOD3' ], 'cliff' ), .5, .8 ); fx, fy = 71., 114.; j_, i_ = np.nonzero( steep > .9 ); d_ = np.hypot( ax[ i_ ] - fx, ax[ j_ ] - fy ) < 40; fx, fy = ax[ i_[ d_ ] ].mean(), ax[ j_[ d_ ] ].mean(); a_ = va - math.pi / 2; P_ = [ ( fx + sd_[ 0 ] * s + fw[ 0 ] * b, fy + sd_[ 1 ] * s + fw[ 1 ] * b ) for s, b in ( ( -25, 1 ), ( 25, 2 ), ( -30, 9 ) ) ]; instance( 'cliffs', cl_, [ ( *p, min( float( ground( p[ 0 ] + sd_[ 0 ] * q, p[ 1 ] + sd_[ 1 ] * q ) ) for q in ( -14, -7, 0, 7, 14 ) ) - 2 ) for p in P_ ], [ .95, 1.0, 1.3 ], [ ( 0, 0, a_ + r_ ) for r_ in ( .25, -.3, .1 ) ] )
		n_ = 20; s_ = rng.normal( 0, 1, n_ ); k_ = rng.integers( 0, d_.sum(), n_ ); instance( 'falls_rocks', moss_r, [ ( ax[ i_[ d_ ][ k ] ] + rng.normal( 0, 1.6 ), ax[ j_[ d_ ][ k ] ] + rng.normal( 0, 1.6 ), float( samp( hh, ax[ i_[ d_ ][ k ] ], ax[ j_[ d_ ][ k ] ] ) ) - .1 ) for k in k_ ], rng.uniform( .6, 1.7, n_ ), rng.random( ( n_, 3 ) ) * ( 1, 1, 6.28 ) )
		E.falls_strands( W, steep, h ); an( 'doe', at( 13, 7 ), va + 2.6 ); an( 'eagle', at( 7, 3.4 ), va + 2.4 ); [ an( ( 'trout', 'trout2', 'carp' )[ k % 3 ], at( 3.2 + k * .8, rng.uniform( -1.4, 1.4 ) ), rng.random() * 6, float( np.nan_to_num( samp( np.nan_to_num( W, nan=0 ), *at( 4 + k, 0 ) ) ) ) - .22 ) for k in range( 6 ) ]
	print( 'kinds of extra thing', len( E.KINDS ) )
# ================================================ lilies on the lake
if near_t and not far_view:
	pm = leaf_mat( 'pad', ( .075, .14, .03 ), .3, .2, .28 ); pads = own( [ leaf_mesh( 'p', pm, 'pad' ) ], 'pad' ); fm, nt, o = mat( 'petal' ); c = attr( nt, 'tip' ); finish( nt, o, mixc( nt, c, ( .75, .45, .5, 1 ), ( .62, .10, .28, 1 ) ), .5, None, extra={ 'Subsurface Weight': .3, 'Subsurface Scale': .01 } ); ym, nt, o = mat( 'stamen' ); finish( nt, o, ( .8, .45, .04, 1 ), .6 ); fls = []
	for op_ in ( .5, .75, .95 ):
		Vf, Ff, tip = [], [], []
		for r_, ( n_, el, L ) in enumerate( ( ( 9, .25 / op_, 1. ), ( 8, .7 / op_ ** .5, .85 ), ( 6, 1.1 / op_ ** .3, .65 ) ) ):
			for k in range( n_ ):
				a = ( k + r_ * .5 ) / n_ * 6.283; b = len( Vf )
				for t_ in np.linspace( 0, 1, 5 ):
					wd = .17 * math.sin( math.pi * min( t_ * .85 + .12, 1 ) ) * L; e_ = min( el + t_ * .35, 1.5 ); r0 = .05 + t_ * L * .5 * math.cos( e_ ); z_ = .02 + t_ * L * .5 * math.sin( e_ )
					for s_, dz in ( ( -1, .02 ), ( 0, 0 ), ( 1, .02 ) ): Vf.append( ( r0 * math.cos( a ) - s_ * wd * math.sin( a ), r0 * math.sin( a ) + s_ * wd * math.cos( a ), z_ + dz * abs( s_ ) ) ); tip.append( t_ )
				Ff += [ ( b + i * 3 + j, b + i * 3 + j + 1, b + i * 3 + j + 4, b + i * 3 + j + 3 ) for i in range( 4 ) for j in range( 2 ) ]
		f_ = mesh( 'f', Vf, Ff, fm, True, { 'tip': tip } ); f_.data.materials.append( ym ); fls.append( f_ )
	flc = own( fls, 'lily' ); lake = lambda x, y: ( np.hypot( x - lx, y - ly ) < lr * 1.05 ) * ( samp( np.nan_to_num( W, nan=-9 ), x, y ) - ground( x, y ) > .12 )
	cl = lambda x, y: np.clip( np.sin( x * .21 + 1 ) * np.sin( y * .27 + 2 ) + .45 * np.sin( x * .7 + y * .5 ) + .22 - .5 * ( np.hypot( x - lx - 6, y - ly - 6 ) < 12 ), 0, 1 ) ; q = scatter( .42, lambda x, y: lake( x, y ) * cl( x, y ) * .8, cam=( lx, ly ), far=lr * 1.1 ); q[ :, 2 ] = lz + .012 + rng.random( len( q ) ) * .012; keep = []; cellk = {}
	sz = rng.uniform( .28, .62, len( q ) )
	for i, p in enumerate( q ):  # pads do not lie through each other
		k = ( int( p[ 0 ] / .62 ), int( p[ 1 ] / .62 ) ); near_ = [ j for a in ( -1, 0, 1 ) for b in ( -1, 0, 1 ) for j in cellk.get( ( k[ 0 ] + a, k[ 1 ] + b ), () ) ]
		if all( ( p[ 0 ] - q[ j, 0 ] ) ** 2 + ( p[ 1 ] - q[ j, 1 ] ) ** 2 > ( ( sz[ i ] + sz[ j ] ) * .46 ) ** 2 for j in near_ ): keep.append( i ); cellk.setdefault( k, [] ).append( i )
	q, sz = q[ keep ], sz[ keep ]; instance( 'pads', pads, q, sz, np.c_[ rng.normal( 0, .025, ( len( q ), 2 ) ), rng.random( len( q ) ) * 6.28 ] ); f_ = rng.random( len( q ) ) < .24; instance( 'lilies', flc, q[ f_ ] + ( .06, .05, .02 ), rng.uniform( .2, .32, f_.sum() ) )
print( 'plants', round( time.time() - t0, 1 ), 's; instances', sum( TOTAL.values() ), TOTAL )
# ================================================ sky, camera, render
w = bpy.data.worlds.new( 'w' ); scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes[ 'Background' ]; e = nt.nodes.new( 'ShaderNodeTexEnvironment' ); e.image = bpy.data.images.load( f'{ RAW }/hdri/kloofendal_48d_partly_cloudy_puresky.hdr' ); mp = nt.nodes.new( 'ShaderNodeMapping' ); tc = nt.nodes.new( 'ShaderNodeTexCoord' ); nt.links.new( tc.outputs[ 'Generated' ], mp.inputs[ 0 ] ); nt.links.new( mp.outputs[ 0 ], e.inputs[ 0 ] ); nt.links.new( e.outputs[ 0 ], bg.inputs[ 0 ] ); bg.inputs[ 1 ].default_value = .55
# find the sun in the sky picture, turn the sky so it rakes across the view from the side
px = np.empty( len( e.image.pixels ), np.float32 ); e.image.pixels.foreach_get( px ); iw, ih = e.image.size; L = px.reshape( ih, iw, 4 )[ :, :, :3 ].sum( 2 ); sj, si = np.unravel_index( L.argmax(), L.shape ); su = ( si + .5 ) / iw; az = ( .5 - su ) * 2 * math.pi; vdir = math.atan2( tgt[ 1 ] - cy, tgt[ 0 ] - cx ); want = vdir + math.radians( { 'temple': -118, 'cottage': 150, 'falls': 125, 'aerial': 120, 'beach': 75, 'forest': 150, 'camp': 100, 'path': 100 }[ view ] )
rz = az - want; mp.inputs[ 2 ].default_value = ( 0, 0, rz )
sel = math.radians( ( sj + .5 ) / ih * 180 - 90 ); sl = bpy.data.lights.new( 'sun', 'SUN' ); sl.energy = 4.2; sl.angle = .012; sl.color = ( 1, .9, .76 ); so = bpy.data.objects.new( 'sun', sl ); scene.collection.objects.link( so ); sel = min( sel, math.radians( 40 ) ); so.rotation_euler = Vector( ( math.cos( want ) * math.cos( sel ), math.sin( want ) * math.cos( sel ), math.sin( sel ) ) ).to_track_quat( 'Z', 'Y' ).to_euler(); print( 'sun elevation in sky', round( math.degrees( ( sj + .5 ) / ih * math.pi - math.pi / 2 ), 1 ) )
cd = bpy.data.cameras.new( 'c' ); cd.lens = V[ 2 ]; cd.clip_end = 200000; cd.clip_start = .05; co = bpy.data.objects.new( 'c', cd ); scene.collection.objects.link( co ); co.location = cam; co.rotation_euler = ( Vector( tgt ) - Vector( cam ) ).to_track_quat( '-Z', 'Y' ).to_euler(); scene.camera = co
if not far_view: cd.dof.use_dof = True; cd.dof.focus_distance = ( Vector( tgt ) - Vector( cam ) ).length; cd.dof.aperture_fstop = 4
r = scene.render; r.engine = 'CYCLES'; c = scene.cycles; c.samples = int( spp ); c.use_denoising = True; c.max_bounces = 7; c.transparent_max_bounces = 24; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False; r.resolution_x, r.resolution_y = res; scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'; scene.view_settings.exposure = .85 if not far_view else .45
if view == 'forest': r.use_simplify = True; c.texture_limit_render = '1024'
if spp == '0': print( 'BUILD OK', view, round( time.time() - t0 ), 's' ); sys.exit( 0 )
# distance haze goes on the linear image, then the film look
bpy.context.view_layer.use_pass_z = True; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.filepath = out + '.exr'; bpy.ops.render.render( write_still=True )
import OpenImageIO as oiio
im = oiio.ImageInput.open( out + '.exr' ); names, sheets, k = [], [], 0
while im.seek_subimage( k, 0 ):  # Blender writes each pass as its own part
	sp_ = im.spec(); pt = sp_.getattribute( 'name' ) or ''; a = im.read_image( k, 0, 0, sp_.nchannels, 'float' ); sheets.append( a.reshape( sp_.height, sp_.width, -1 ) ); names += [ f'{ pt }.{ n }' for n in sp_.channelnames ]; k += 1
im.close(); px = np.concatenate( sheets, 2 ); print( 'passes', names )
ch_ = lambda s: next( i for i, n in enumerate( names ) if n.endswith( s ) ); rgb = px[ :, :, [ ch_( 'Combined.R' ), ch_( 'Combined.G' ), ch_( 'Combined.B' ) ] ]; zc = [ i for i, n in enumerate( names ) if 'Depth' in n or n.endswith( '.Z' ) ][ 0 ]; dz = px[ :, :, zc ]; pd = np.pad( dz, 2, mode='edge' ); dz = np.median( [ pd[ 2 + a : pd.shape[ 0 ] - 2 + a, 2 + b : pd.shape[ 1 ] - 2 + b ] for a in ( -1, 0, 1 ) for b in ( -1, 0, 1 ) ], 0 )  # leaf edges let single samples through to the sky
fog = 1 - np.exp( -np.maximum( dz - 12, 0 ) / ( 9000 if far_view else 900 ) ); hh_, ww_ = dz.shape; v_ = ( .5 - ( np.arange( hh_ ) + .5 ) / hh_ ) * hh_ / ww_ * 36 / V[ 2 ]; el_ = math.asin( max( -1, min( 1, ( tgt[ 2 ] - cz ) / ( Vector( tgt ) - Vector( cam ) ).length ) ) ) + np.arctan( v_ ); fog = np.where( dz > 1e6, np.exp( -np.clip( el_, 0, 9 ) / .055 )[ :, None ], fog )[ :, :, None ] * .8;  # haze lies on the horizon, on sky and sea alike
rgb = rgb * ( 1 - fog ) + np.array( ( .50, .58, .68 ) ) * fog
bi = bpy.data.images.new( 'f', rgb.shape[ 1 ], rgb.shape[ 0 ], float_buffer=True ); bi.pixels.foreach_set( np.flipud( np.dstack( [ rgb, np.ones( rgb.shape[ :2 ] ) ] ) ).astype( np.float32 ).ravel() ); r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'PNG'; bi.save_render( out, scene=scene ); os.remove( out + '.exr' ); print( 'DONE', view, round( time.time() - t0 ), 's' )
