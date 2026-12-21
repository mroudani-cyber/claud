# The island's land and fresh water. Writes build/terrain.npz (height, water, masks) and
# an Unreal-ready 16-bit heightmap. x east, y north, metres, sea level 0.
import numpy as np, subprocess, os
from scipy import ndimage as ni
from scipy.interpolate import splprep, splev, make_interp_spline
from scipy.spatial import cKDTree
H = os.path.dirname( os.path.abspath( __file__ ) ); B = H + '/build'; os.makedirs( B, exist_ok=True )
N, SIZE = 1017, 1270.; CELL = SIZE / ( N - 1 ); ax = np.linspace( -SIZE / 2, SIZE / 2, N ); X, Y = np.meshgrid( ax, ax ); rng = np.random.default_rng( 11 )
ss = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
def noise( scale, oct=5, seed=0, ridge=False ):
	r = np.random.default_rng( 100 + seed ); out = 0; amp = 1; tot = 0
	for o in range( oct ):
		s = scale / 2 ** o; n = int( SIZE / s ) + 5; g = r.standard_normal( ( n, n ) ); u = ( X + SIZE / 2 ) / s + 1.5; v = ( Y + SIZE / 2 ) / s + 1.5
		k = ni.map_coordinates( g, [ v, u ], order=3 ) * .8; k = ( 1 - np.abs( k ) * 1.6 ) if ridge else k; out = out + k * amp; tot += amp; amp *= .5
	return out / tot
# ------------------------------------------------ outline: a bay in the south-east, a headland west
th = np.arctan2( Y, X ); rad = np.hypot( X * .92, Y * 1.02 ) + noise( 260, 5, 1 ) * 75
coast = 455 + 45 * np.cos( 2 * th - .8 ) - 95 * np.exp( - ( ( th + .85 ) / .28 ) ** 2 ) + 40 * np.exp( - ( ( np.abs( th ) - np.pi ) / .3 ) ** 2 )
inl = coast - rad  # metres inland
cliffy = ss( 40, 260, Y + noise( 200, 3, 2 ) * 80 )  # the north coast is cliffs, the south is beach
beach = np.where( inl > 0, inl * .055 + ss( 25, 130, inl ) * 9, inl * .11 )
cliff = np.where( inl > 0, ss( -4, 26, inl + noise( 40, 4, 3 ) * 10 ) * 24 + inl * .05, inl * .45 )
h = beach * ( 1 - cliffy ) + cliff * cliffy
hills = ( noise( 210, 5, 4 ) * 13 + 5 ) * ss( 60, 200, inl )
pk = np.array( ( -40, 235 ) ); dp = np.hypot( ( X - pk[ 0 ] ) / 1.25, Y - pk[ 1 ] ); mount = np.exp( - ( dp / 125 ) ** 1.7 ) * ( 150 + 95 * noise( 150, 6, 5, True ) ) + np.exp( - ( np.hypot( X - 170, Y - 190 ) / 90 ) ** 2 ) * ( 45 + 50 * noise( 110, 6, 6, True ) )
h = h + hills + mount * ss( 20, 110, inl ) + noise( 24, 4, 7 ) * 1.1 * ss( 10, 60, inl )
# ------------------------------------------------ flat ground where people built
PLACES = { 'temple': ( -82, -60, 30, 8.2 ), 'cottage': ( 118, 48, 26, 21.5 ), 'camp': ( 30, -150, 20, 7.6 ) }
h0 = h.copy(); h0.astype( np.float32 ).tofile( B + '/in.f32' ); subprocess.check_call( [ 'g++', '-O2', H + '/erode.cpp', '-o', B + '/erode' ] ); subprocess.check_call( [ B + '/erode', B + '/in.f32', B + '/out.f32', str( N ), '260000', str( CELL ) ] )
h = np.fromfile( B + '/out.f32', np.float32 ).reshape( N, N ).astype( float )
# ------------------------------------------------ river: spring -> falls -> forest -> lake -> bay
K = np.array( [ ( 62, 176 ), ( 78, 142 ), ( 70, 112 ), ( 84, 84 ), ( 78, 52 ), ( 60, 26 ), ( 28, 6 ), ( 4, -22 ), ( -8, -58 ), ( 20, -92 ), ( 62, -108 ), ( 104, -134 ), ( 140, -176 ), ( 190, -222 ), ( 262, -300 ), ( 330, -400 ) ], float )
tck, _ = splprep( K.T, s=0 ); R = np.array( splev( np.linspace( 0, 1, 1600 ), tck ) ).T; S = np.append( 0, np.cumsum( np.linalg.norm( np.diff( R, axis=0 ), axis=1 ) ) )
at = lambda i: S[ np.argmin( np.linalg.norm( R - K[ i ], axis=1 ) ) ]
LAKE = ( -4, -44, 47, 6.0 )
lv = np.array( [ ( 0, 62 ), ( at( 1 ), 57 ), ( at( 2 ) - 5, 54.2 ), ( at( 2 ) + 3, 35 ), ( at( 3 ), 31.5 ), ( at( 4 ), 23 ), ( at( 5 ), 15.5 ), ( at( 6 ), 8.2 ), ( at( 6 ) + 22, 6.0 ), ( at( 9 ), 6.0 ), ( at( 10 ), 4.6 ), ( at( 11 ), 2.6 ), ( at( 12 ), .7 ), ( at( 13 ), 0. ), ( at( 14 ), 0. ), ( S[ -1 ], 0. ) ] )
from scipy.interpolate import PchipInterpolator
WL = PchipInterpolator( lv[ :, 0 ], lv[ :, 1 ] )( S ); assert ( np.diff( WL ) <= 1e-9 ).all(), 'water would run uphill'
wid = np.interp( S, [ 0, at( 2 ), at( 2 ) + 14, at( 4 ), at( 6 ), at( 10 ), at( 12 ), S[ -1 ] ], [ 3, 4.5, 9, 6, 8, 9, 13, 30 ] )
d, j = cKDTree( R ).query( np.stack( [ X.ravel(), Y.ravel() ], 1 ) ); d = d.reshape( N, N ); j = j.reshape( N, N )
wob = noise( 18, 3, 9 ) * 2.2; w = wid[ j ]; lev = WL[ j ]
valley = ss( 0, 1, ( d + wob - w ) / ( 38 + 1.5 * np.clip( h - lev, 0, 45 ) * ( 1 - .75 * ss( 95, 125, Y ) ) ) ); bank = lev + .35 + np.minimum( d - w, 40 ) * .03
h = np.where( d > w, bank * ( 1 - valley ) + h * valley, h ); bed = lev - ( .45 + .11 * w ) * ( 1 - np.clip( ( d + wob * .4 ) / ( w * 1.15 ), 0, 1 ) ** 2 ); h = np.where( d + wob * .4 < w * 1.15, np.minimum( bed, bank ), h )
# the lake
lx, ly, lr, lz = LAKE; dl = np.hypot( X - lx, ( Y - ly ) * 1.12 ) + noise( 45, 4, 12 ) * 9; bowl = lz - 3.4 * ( 1 - ss( .35, 1.0, dl / lr ) ) + .5 * ss( .98, 1.12, dl / lr )
k = ss( 1., 2.5, dl / lr ); h = np.where( dl < lr * 2.5, np.where( dl < lr, np.minimum( bowl, h + 9 ), ( lz + .5 + ( dl - lr ) * .035 ) * ( 1 - k ) + h * k ), h )
hw = np.where( d + wob * .4 < w * 1.15, np.minimum( h, bed ), h ); h = np.where( dl < lr * 1.2, np.minimum( h, np.maximum( hw, -9 ) ), h )
for n, ( px, py, pr, pz ) in PLACES.items():
	q = np.hypot( X - px, Y - py ) + noise( 30, 3, 13 ) * 4; t = ss( pr * .72, pr * 2.1, q ); keep = ( d < w * 1.6 ) | ( dl < lr * 1.03 ); h = np.where( keep, h, pz * ( 1 - t ) + h * t )
# the river bed has the last word, so nothing dams it
cut = d + wob * .4 < w * 1.1; h = np.where( cut & ( dl > lr * .9 ), np.minimum( h, bed ), h )
# water surface height, NaN where there is none
W = np.full( ( N, N ), np.nan ); riv = ( d < w * 1.5 ) & ( S[ j ] < at( 13 ) ); W[ riv ] = lev[ riv ]; W[ dl < lr * 1.12 ] = lz; wet = np.isfinite( W ) & ( W > h - .25 )
# ------------------------------------------------ the footpath: beach camp -> temple -> bridge -> cottage
P = np.array( [ ( 60, -330 ), ( 66, -268 ), ( 44, -205 ), ( 30, -150 ), ( -20, -128 ), ( -66, -112 ), ( -92, -92 ), ( -118, -40 ), ( -88, 12 ), ( -34, 40 ), ( 14, 44 ), ( 50, 36 ), ( 80, 40 ), ( 108, 38 ) ], float ); pt, _ = splprep( P.T, s=0 ); PR = np.array( splev( np.linspace( 0, 1, 1200 ), pt ) ).T
dpth, jp = cKDTree( PR ).query( np.stack( [ X.ravel(), Y.ravel() ], 1 ) ); dpth = dpth.reshape( N, N ); jp = jp.reshape( N, N ); pz = ni.map_coordinates( ni.gaussian_filter( h, 4 ), [ ( PR[ :, 1 ] + SIZE / 2 ) / CELL, ( PR[ :, 0 ] + SIZE / 2 ) / CELL ], order=1 ); pz = ni.gaussian_filter1d( pz, 25 )
t = ss( 1.3, 6, dpth ); h = np.where( wet | ( d < w * 1.3 ), h, pz[ jp ] * ( 1 - t ) + h * t )
gy, gx = np.gradient( ni.gaussian_filter( h, .7 ), CELL ); slope = np.degrees( np.arctan( np.hypot( gx, gy ) ) )
dw = ni.distance_transform_edt( ~ ( wet | ( h < 0 ) ) ) * CELL
M = {}; M[ 'rock' ] = ss( 36, 47, slope + noise( 12, 3, 21 ) * 6 ); M[ 'sand' ] = ( 1 - ss( 1.6, 3.4, h + noise( 20, 3, 22 ) * .8 ) ) * ( 1 - M[ 'rock' ] ) * ( inl < 120 ); M[ 'path' ] = ( 1 - ss( .9, 2.0, dpth + noise( 5, 3, 23 ) * .8 ) ) * ~ wet
M[ 'mud' ] = np.maximum( 1 - ss( .2, 2.2, dw ), 0 ) * ( h > .3 ) * ( M[ 'sand' ] < .5 )
M[ 'forest' ] = ss( -.02, .22, noise( 120, 4, 24 ) + .12 ) * ( 1 - M[ 'rock' ] ) * ss( 3.4, 6, h ) * ss( 3, 9, dw ) * ss( 3, 8, dpth ) * ( 1 - ss( 95, 135, h ) )
for n, ( px, py, pr, _ ) in PLACES.items(): M[ 'forest' ] *= ss( pr * .8, pr * 1.5, np.hypot( X - px, Y - py ) )
M[ 'forest' ] *= ss( 0, 40, np.hypot( X + 60, Y + 150 ) - 30 )  # a meadow south of the temple
np.savez_compressed( B + '/terrain.npz', h=h.astype( np.float32 ), W=np.where( wet, W, np.nan ).astype( np.float32 ), slope=slope.astype( np.float32 ), dw=dw.astype( np.float32 ), river=np.c_[ R, WL, wid, S ], path=np.c_[ PR, pz ], size=SIZE, lake=LAKE, flow_i=j.astype( np.int32 ), **{ 'm_' + k: v.astype( np.float32 ) for k, v in M.items() } )
from PIL import Image
lo, hi = -60., 260.; Image.fromarray( np.flipud( np.clip( ( h - lo ) / ( hi - lo ) * 65535, 0, 65535 ).astype( np.uint16 ) ) ).save( B + '/island_height_1017.png' )
for k, v in M.items(): Image.fromarray( np.flipud( ( np.clip( v, 0, 1 ) * 255 ).astype( np.uint8 ) ) ).save( f'{ B }/mask_{ k }.png' )
land = h > 0; print( f'land { land.sum() * CELL ** 2 / 1e6:.2f} km2, peak { h.max():.0f} m, falls { WL[ np.searchsorted( S, at( 2 ) - 5 ) ] - WL[ np.searchsorted( S, at( 2 ) + 3 ) ]:.0f} m, river { S[ -1 ]:.0f} m, holes where water floats: { int( ( wet & ( W > h + 8 ) ).sum() ) }' )
# picture of the map
sh = np.clip( ( - gx * .6 + gy * .5 + .8 ) / np.sqrt( gx ** 2 + gy ** 2 + 1 ), 0, 1.3 ); C = np.zeros( ( N, N, 3 ) ) + ( .36, .47, .2 )
for k, c in ( ( 'forest', ( .14, .27, .1 ) ), ( 'rock', ( .47, .44, .4 ) ), ( 'sand', ( .85, .77, .58 ) ), ( 'path', ( .66, .53, .36 ) ) ): C = C * ( 1 - M[ k ][ ..., None ] ) + np.array( c ) * M[ k ][ ..., None ]
C *= sh[ ..., None ]; C[ wet ] = ( .16, .42, .5 ); sea = h < 0; dd = np.exp( h / 9 )[ ..., None ]; C[ sea ] = ( np.array( ( .05, .2, .33 ) ) * ( 1 - dd ) + np.array( ( .3, .62, .62 ) ) * dd )[ sea ]
Image.fromarray( ( np.flipud( np.clip( C, 0, 1 ) ) * 255 ).astype( np.uint8 ) ).save( B + '/map.png' )
