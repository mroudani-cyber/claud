# weed_tex.py <out dir> : one 4096 x 2048 sheet with everything that grows under water: colour + shape (weed_c.png), relief (weed_n.png), and how much light it lets through (alpha of the relief)
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
from concurrent.futures import ProcessPoolExecutor
R = np.random.default_rng
def fbm( h, w, f, o, seed, asp = 1., gain = .55 ):
    r = R( seed ); out = np.zeros( ( h, w ), np.float32 ); a = 1.; s = 0.
    for k in range( o ):
        n = max( 2, int( f * 2 ** k ) ), max( 2, int( f * 2 ** k * w / h * asp ) ); g = r.random( n ).astype( np.float32 ); im = Image.fromarray( g ).resize( ( w, h ), Image.BICUBIC ); out += np.asarray( im ) * a; s += a; a *= gain
    return out / s
def mix( a, b, t ): t = np.asarray( t )[ ..., None ] if np.ndim( t ) == 2 else t; return a * ( 1 - t ) + b * t
def sm( a, b, x ): t = np.clip( ( x - a ) / ( b - a ), 0, 1 ); return t * t * ( 3 - 2 * t )
def C( *c ): return np.array( c, np.float32 ) / 255
def cells( h, w, n, seed, asp = 1. ):  # distance to nearest and second nearest of scattered points
    from scipy.spatial import cKDTree
    r = R( seed ); m = int( n * n * asp ); p = r.random( ( m, 2 ) ) * [ h, w ]; y, x = np.mgrid[ 0:h, 0:w ]; d, i = cKDTree( p ).query( np.stack( [ y, x ], -1 ).reshape( -1, 2 ), k = 2 ); return d[ :, 0 ].reshape( h, w ), d[ :, 1 ].reshape( h, w ), i[ :, 0 ].reshape( h, w )
def lace( h, w, seed, amount, size = 7 ):  # sea mat: white honeycomb crusts that grow in round patches on old fronds
    r = R( seed ); m = np.zeros( ( h, w ), np.float32 ); y, x = np.mgrid[ 0:h, 0:w ]
    for _ in range( amount ): cy, cx, q = r.random() * h, r.random() * w, r.uniform( 18, 70 ); a = np.arctan2( y - cy, x - cx ); m = np.maximum( m, sm( q, q - 5, np.hypot( y - cy, x - cx ) * ( 1 + .07 * np.sin( a * 3 + cy ) + .04 * np.sin( a * 5 + cx ) + .03 * np.sin( a * 9 + cy * 3 ) ) ) )
    a, b, _ = cells( h, w, max( h, w ) / size, seed + 1, w / h ); return m * ( .55 + .45 * sm( 1.6, .3, b - a ) ), m
def eel( h, w ):  # v 0 at the root
    v = np.linspace( 1, 0, h, dtype = np.float32 )[ :, None ]; u = np.linspace( -1, 1, w, dtype = np.float32 )[ None ]; n = fbm( h, w, 3, 6, 1 ); f = fbm( h, w, 24, 5, 2, 9. ); vein = sum( np.exp( -( ( u - c ) / .035 ) ** 2 ) for c in ( -.72, -.44, -.18, .18, .44, .72 ) ) + 1.2 * np.exp( -( u / .05 ) ** 2 ); fine = np.abs( np.sin( u * 95 ) ) ** 3; sept = ( np.abs( np.sin( v * 420 + np.sin( u * 40 ) * .5 ) ) > .985 ) * .5
    c = mix( np.broadcast_to( C( 56, 82, 30 ), ( h, w, 3 ) ), C( 92, 112, 44 ), f ); c = mix( c, C( 132, 148, 70 ), np.clip( vein * .22 + fine * .10 + sept * .18, 0, 1 ) ); c = mix( c, C( 176, 178, 130 ), sm( .14, 0, v + 0 * u ) * .8 ); old = sm( .62, 1.02, v + ( n - .5 ) * .55 ); c = mix( c, C( 104, 74, 34 ), old * .85 ); c = mix( c, C( 48, 34, 18 ), sm( .55, .70, fbm( h, w, 30, 4, 5 ) ) * old * .8 )
    sp, m = lace( h, w, 9, 14 ); sp2 = sm( .73, .80, fbm( h, w, 70, 3, 11, 1.4 ) ) * sm( .1, .7, v + 0 * u ); c = mix( c, C( 186, 184, 166 ), np.clip( sp * .55 * sm( .3, .8, v + 0 * u ), 0, 1 ) ); c = mix( c, C( 118, 92, 58 ), sp2 * .7 ); hgt = vein * .5 + fine * .12 + sp * .5 + sp2 * .5 + sept * .2 - np.abs( u ) ** 6 * .6
    wide = 1 - sm( .955, 1.0, v ) * .75; a = ( np.abs( u ) < wide * ( .97 - .05 * sm( .6, .9, fbm( h, 1, 40, 3, 8 ) ) ) ).astype( np.float32 ); return c * ( 1 - .25 * np.abs( u )[ ..., None ] ** 4 ), a, hgt * 2.2, np.clip( .75 - vein * .12 - sp * .4 - old * .2, 0, 1 )
def kelp( h, w ):  # sugar kelp: a smooth belt down the middle, dimples in rows beside it, a frill at the edge
    v = np.linspace( 1, 0, h, dtype = np.float32 )[ :, None ]; u = np.linspace( -1, 1, w, dtype = np.float32 )[ None ]; n = fbm( h, w, 4, 7, 21 ); wa = ( fbm( h, w, 5, 4, 22 ) - .5 ) * .10; U = u + wa; au = np.abs( U ); band = sm( .56, .34, au ); rows = np.zeros( ( h, w ), np.float32 )
    for s in ( -1, 1 ):
        for q, col in enumerate( ( .20, .37 ) ): y = v * 34 + ( .5 if q else 0 ) + s * .13 + ( fbm( h, 1, 20, 2, 30 + q ) - .5 ) * .7; k = np.abs( y - np.round( y ) ); rows += np.exp( -( ( U * s - col ) / .075 ) ** 2 ) * np.cos( np.clip( k * 2 * np.pi, 0, np.pi ) )
    fr = fbm( h, w, 26, 4, 24, .45 ); frill = sm( .52, .95, au ) * ( fr - .5 ) * 3.2; fine = fbm( h, w, 90, 4, 25 )
    c = mix( np.broadcast_to( C( 96, 70, 22 ), ( h, w, 3 ) ), C( 148, 108, 34 ), sm( .3, .9, au + 0 * v ) ); c = mix( c, C( 66, 48, 18 ), band * .45 ); c = mix( c, C( 172, 132, 50 ), np.clip( rows * .30 + frill * .16, 0, .6 ) ); c = mix( c, C( 58, 42, 16 ), np.clip( -rows * .35 - frill * .18, 0, .6 ) ); c *= .82 + .36 * n[ ..., None ]; c *= .92 + .16 * fine[ ..., None ]
    old = sm( .70, 1.0, v + ( n - .5 ) * .6 ); c = mix( c, C( 176, 158, 104 ), old * .6 ); la, m = lace( h, w, 27, 20, 8 ); la = la * sm( .15, .6, v + 0 * u ); c = mix( c, C( 206, 204, 190 ), la * .75 ); e = 1. - .10 * fbm( h, 1, 30, 5, 28 ) - .05 * fbm( h, 1, 120, 3, 29 ) ; tip = sm( 1.0, .86, v ) ** .6; base = .16 + .84 * sm( 0., .09, v ) ** .7
    a = ( np.abs( u ) < e * ( .15 + .85 * tip ) * base ).astype( np.float32 ); hole = sm( .80, .81, fbm( h, w, 16, 4, 33 ) + old * .12 ) ; a *= 1 - hole; return c, a, rows * 5. + frill * 4. + fine * .9 + la * 1.2, np.clip( .55 + .3 * sm( .5, 1., au ) - la * .4 + rows * .06, 0, 1 )
def blade( h, w ):  # giant kelp: narrow, deeply wrinkled, toothed
    v = np.linspace( 1, 0, h, dtype = np.float32 )[ :, None ]; u = np.linspace( -1, 1, w, dtype = np.float32 )[ None ]; prof = np.clip( sm( 0., .22, v ) * ( 1 - v ** 2.6 ), 0, 1 ) ** .75 * .93 + .02; t = np.abs( np.mod( v * 46, 1. ) - .5 ); a = np.abs( u ) < prof * ( 1 - .05 * t ); teeth = ( t > .42 ) & ( np.abs( u ) < prof + .045 ); a = ( a | teeth ).astype( np.float32 )
    wr = fbm( h, w, 9, 5, 41, 2.6 ); wr2 = 1 - np.abs( fbm( h, w, 7, 4, 42, 3.2 ) * 2 - 1 ) * 2.4; n = fbm( h, w, 3, 5, 43 ); c = mix( np.broadcast_to( C( 112, 84, 22 ), ( h, w, 3 ) ), C( 158, 122, 40 ), wr ); c = mix( c, C( 70, 50, 14 ), np.clip( wr2, 0, 1 ) * .45 ); c = mix( c, C( 186, 156, 74 ), sm( .75, 1., v + ( n - .5 ) * .4 + 0 * u ) * .7 ); la, _ = lace( h, w, 44, 7 ); c = mix( c, C( 208, 206, 194 ), la * .7 ); return c, a, wr2 * 3.4 + wr * 3 + la, np.clip( .72 - la * .4, 0, 1 )
def tree( S, seed, depth, w0, l0, spread, shrink, wk ):  # forks again and again, flat: list of ( x0, y0, x1, y1, w0, w1, level )
    r = R( seed ); out = []; go = [ ( .5 * S, .985 * S, -np.pi / 2, w0, l0, 0 ) ]
    while go:
        x, y, a, w, l, d = go.pop(); n = 4; 
        for k in range( n ): a += r.normal( 0, .05 ); X = x + np.cos( a ) * l / n; Y = y + np.sin( a ) * l / n; out.append( ( x, y, X, Y, w * ( 1 - .06 * k ), w * ( 1 - .06 * ( k + 1 ) ), d ) ); x, y = X, Y
        if d < depth and .03 * S < x < .97 * S and y > .04 * S:
            for s in ( -1, 1 ): go.append( ( x, y, a + s * spread * r.uniform( .7, 1.25 ), w * wk, l * shrink * r.uniform( .75, 1.15 ), d + 1 ) )
    return out
def strip( S, T, q = 2 ):  # shape of the branches, distance to their middle over half width, level
    H = S * q; im = Image.new( 'L', ( H, H ) ); mid = Image.new( 'L', ( H, H ) ); lv = Image.new( 'L', ( H, H ) ); d, m, g = ImageDraw.Draw( im ), ImageDraw.Draw( mid ), ImageDraw.Draw( lv )
    for x0, y0, x1, y1, a, b, l in sorted( T, key = lambda t: -t[ 6 ] ):
        x0, y0, x1, y1, a, b = [ t * q for t in ( x0, y0, x1, y1, a, b ) ]; L = np.hypot( x1 - x0, y1 - y0 ) + 1e-6; nx, ny = -( y1 - y0 ) / L, ( x1 - x0 ) / L; P = [ ( x0 + nx * a, y0 + ny * a ), ( x1 + nx * b, y1 + ny * b ), ( x1 - nx * b, y1 - ny * b ), ( x0 - nx * a, y0 - ny * a ) ]
        d.polygon( P, 255 ); d.ellipse( ( x1 - b, y1 - b, x1 + b, y1 + b ), 255 ); g.polygon( P, 30 + l * 25 ); g.ellipse( ( x1 - b, y1 - b, x1 + b, y1 + b ), 30 + l * 25 ); m.line( ( x0, y0, x1, y1 ), 255, int( max( 2, a * .34 ) ) )
    f = lambda i: np.asarray( i.resize( ( S, S ), Image.BOX ), np.float32 ) / 255; return f( im ), f( mid ), f( lv )
def wrack( S ):
    T = tree( S, 3, 6, 30, 210, .36, .84, .91 ); a, mid, lv = strip( S, T ); r = R( 5 ); y, x = np.mgrid[ 0:S, 0:S ].astype( np.float32 ); bl = np.zeros( ( S, S ), np.float32 ); tip = np.zeros( ( S, S ), np.float32 ); top = max( t[ 6 ] for t in T )
    for i, t in enumerate( T ):
        X0, Y0, X1, Y1, w0, w1, l = t; L = np.hypot( X1 - X0, Y1 - Y0 ) + 1e-6; dx, dy = ( X1 - X0 ) / L, ( Y1 - Y0 ) / L
        def spot( cx, cy, ra, rb, into ): qx = ( x - cx ) * dx + ( y - cy ) * dy; qy = -( x - cx ) * dy + ( y - cy ) * dx; np.maximum( into, np.sqrt( np.clip( 1 - ( qx / ra ) ** 2 - ( qy / rb ) ** 2, 0, 1 ) ), out = into )
        if 1 <= l < top and i % 4 == 1 and r.random() < .75:
            for s in ( -1, 1 ): spot( ( X0 + X1 ) / 2 - dy * s * w0 * .58, ( Y0 + Y1 ) / 2 + dx * s * w0 * .58, w0 * .80, w0 * .54, bl )
        if l == top and i % 4 == 3: spot( X1, Y1, w0 * 1.5, w0 * .85, tip )
    a = np.maximum( a, np.maximum( bl > .02, tip > .02 ) ); n = fbm( S, S, 6, 6, 52 ); fi = fbm( S, S, 80, 3, 53 ); c = mix( np.broadcast_to( C( 62, 54, 18 ), ( S, S, 3 ) ), C( 112, 96, 34 ), np.clip( lv * 1.1 + n * .5 - .3, 0, 1 ) ); c = mix( c, C( 44, 36, 14 ), gf( mid, 1.5 ) * .6 ); c = mix( c, C( 146, 126, 46 ), bl * .75 ); c = mix( c, C( 172, 146, 52 ), tip * .8 ); d1, _, _ = cells( S, S, 110, 54 ); wart = np.exp( -( d1 / 2.2 ) ** 2 ) * ( tip > .05 ); c = mix( c, C( 96, 76, 24 ), wart * .7 ); c *= .88 + .24 * fi[ ..., None ]
    return c, a, gf( mid, 2.5 ) * 6 + bl * 20 + tip * 16 + wart * 2 + fi, np.clip( .30 + tip * .4 + bl * .3 - mid * .2, 0, 1 )
def red( S ):
    T = tree( S, 11, 8, 17, 175, .36, .83, .86 ) + tree( S, 15, 7, 15, 190, .5, .80, .86 ); a, mid, lv = strip( S, T ); n = fbm( S, S, 5, 6, 61 ); c = mix( np.broadcast_to( C( 82, 14, 26 ), ( S, S, 3 ) ), C( 168, 52, 62 ), np.clip( lv * 1.15 + n * .3 - .35, 0, 1 ) ); c = mix( c, C( 60, 10, 24 ), gf( mid, 1. ) * .35 ); c *= .85 + .3 * fbm( S, S, 60, 3, 62 )[ ..., None ]; return c, a, gf( a, 3 ) * 9 + mid * 2, np.clip( .55 + lv * .4, 0, 1 )
def ulva( S ):
    y, x = np.mgrid[ 0:S, 0:S ].astype( np.float32 ) / S - .5; t = np.arctan2( y, x ); r = np.hypot( x, y ); P = R( 71 ).random( 12 ) * 6.28; rim = .43 + sum( np.sin( t * k + P[ i ] ) * q for i, ( k, q ) in enumerate( ( ( 2, .03 ), ( 3, .03 ), ( 5, .022 ), ( 9, .014 ), ( 17, .010 ), ( 31, .006 ) ) ) ); n = fbm( S, S, 5, 7, 72 ); cr = 1 - np.abs( fbm( S, S, 7, 5, 73 ) * 2 - 1 ) * 2.2; a = ( r < rim ) & ( fbm( S, S, 14, 4, 74 ) + .25 * r < .80 )
    c = mix( np.broadcast_to( C( 70, 122, 22 ), ( S, S, 3 ) ), C( 128, 176, 44 ), n ); c = mix( c, C( 44, 84, 16 ), np.clip( cr, 0, 1 ) * .5 ); c = mix( c, C( 170, 186, 90 ), sm( .035, 0., rim - r ) * .6 ); return c, a.astype( np.float32 ), cr * 6 + n * 5, np.clip( .95 - cr * .15, 0, 1 )
def foil( S ):  # milfoil: feathers in whorls round a stem; the sheet repeats upward
    q = 4; H = S * q; im = Image.new( 'L', ( H, H ) ); lv = Image.new( 'L', ( H, H ) ); d, g = ImageDraw.Draw( im ), ImageDraw.Draw( lv ); r = R( 81 )
    for k in range( 7 ):
        for s, reach in ( ( -1, 1. ), ( 1, 1. ), ( -1, .55 ), ( 1, .55 ) ):
            y0 = ( k + .5 + ( .12 if reach < 1 else 0 ) ) / 7 * H; x0 = H / 2; L = H * .46 * reach * r.uniform( .85, 1.05 ); up = r.uniform( .30, .62 ); sh = int( 150 + 90 * reach + r.integers( -20, 20 ) )
            pt = lambda t: ( x0 + s * L * t, y0 - L * up * t ** 1.5 )
            for yy in ( 0, -H, H ):
                for i in range( 22 ):
                    a, b = pt( i / 22 ), pt( ( i + 1 ) / 22 ); d.line( ( a[ 0 ], a[ 1 ] + yy, b[ 0 ], b[ 1 ] + yy ), 255, int( 11 * ( 1 - i / 30 ) ) ); g.line( ( a[ 0 ], a[ 1 ] + yy, b[ 0 ], b[ 1 ] + yy ), sh, int( 11 * ( 1 - i / 30 ) ) )
                    if i < 2: continue
                    ll = H * .062 * np.sin( np.pi * min( 1., i / 22 * .8 + .22 ) ) * ( .7 + .5 * reach )
                    for z in ( -1, 1 ): ex, ey = a[ 0 ] + s * ll * .75, a[ 1 ] + z * ll - ll * .15; d.line( ( a[ 0 ], a[ 1 ] + yy, ex, ey + yy ), 255, 6 ); g.line( ( a[ 0 ], a[ 1 ] + yy, ex, ey + yy ), sh - 26, 6 )
    d.rectangle( ( H / 2 - 13, 0, H / 2 + 13, H ), 255 ); g.rectangle( ( H / 2 - 13, 0, H / 2 + 13, H ), 90 ); a = np.asarray( im.resize( ( S, S ), Image.BOX ), np.float32 ) / 255; l = np.asarray( lv.resize( ( S, S ), Image.BOX ), np.float32 ) / 255 / np.maximum( a, .2 ); c = mix( np.broadcast_to( C( 40, 58, 16 ), ( S, S, 3 ) ), C( 122, 150, 46 ), np.clip( l * 1.1 - .25, 0, 1 ) ); return c, np.clip( a * 1.5, 0, 1 ), a * 5, np.full( ( S, S ), .8, np.float32 )
def pond( h, w ):  # leaf of the broad pondweed: veins that leave the foot and meet at the tip
    v = np.linspace( 1, 0, h, dtype = np.float32 )[ :, None ]; u = np.linspace( -1, 1, w, dtype = np.float32 )[ None ]; prof = np.clip( np.sin( np.pi * np.clip( v * .97 + .015, 0, 1 ) ** .85 ), 0, 1 ) ** .62 * .95; k = u / np.maximum( prof, .02 ); vein = sum( np.exp( -( ( k - c ) / .028 ) ** 2 ) for c in ( -.78, -.55, -.33, -.15, .15, .33, .55, .78 ) ) + 1.6 * np.exp( -( u / .035 ) ** 2 ); cross = sm( .93, 1., np.sin( v * 150 + k * k * 9 ) ) * .4; n = fbm( h, w, 5, 6, 91 )
    c = mix( np.broadcast_to( C( 74, 92, 30 ), ( h, w, 3 ) ), C( 122, 106, 44 ), n ); c = mix( c, C( 150, 150, 84 ), np.clip( vein * .4 + cross * .3, 0, 1 ) ); c = mix( c, C( 86, 52, 26 ), sm( .75, 1., np.abs( k ) ) * .5 + sm( .62, .75, fbm( h, w, 14, 4, 92 ) ) * .4 ); return c, ( np.abs( u ) < prof ).astype( np.float32 ), vein * 2.4 + cross + n, np.clip( .75 - vein * .15, 0, 1 )
def stipe( h, w ):
    u = np.linspace( -1, 1, w, dtype = np.float32 )[ None ]; f = fbm( h, w, 5, 6, 95, 14. ); n = fbm( h, w, 5, 5, 96 ); c = mix( np.broadcast_to( C( 74, 52, 18 ), ( h, w, 3 ) ), C( 126, 96, 38 ), f * .7 + n * .4 ); return c, np.ones( ( h, w ), np.float32 ), f * 4 + n * 3 + 0 * u, np.full( ( h, w ), .25, np.float32 )
def bulb( S ):  # gas bladder, wrapped round a ball
    n = fbm( S, S, 6, 6, 97 ); f = fbm( S, S, 6, 4, 98, 8. ); return mix( mix( np.broadcast_to( C( 132, 102, 30 ), ( S, S, 3 ) ), C( 176, 142, 58 ), n ), C( 92, 68, 20 ), f * .5 ), np.ones( ( S, S ), np.float32 ), n * 3 + f * 3, np.full( ( S, S ), .7, np.float32 )
BOX = dict( eel = ( 0, 0, 256, 2048 ), kelp = ( 256, 0, 768, 2048 ), blade = ( 1024, 0, 384, 1024 ), foil = ( 1408, 0, 640, 640 ), pond = ( 1024, 1024, 320, 640 ), stipe = ( 1344, 1024, 128, 1024 ), bulb = ( 1472, 1024, 320, 320 ), wrack = ( 2048, 0, 1024, 1024 ), red = ( 3072, 0, 1024, 1024 ), ulva = ( 2048, 1024, 1024, 1024 ) )
def one( k ):
    x, y, w, h = BOX[ k ]; f = globals()[ k ]; p = 8 if k not in ( 'foil', 'stipe' ) else 0; q = 4  # empty rim, so that small versions of the sheet do not run into each other
    c, a, z, t = f( h, w ) if k in ( 'eel', 'kelp', 'blade', 'pond', 'stipe' ) else f( w ); z = gf( z.astype( np.float32 ), .7 ); gy, gx = np.gradient( z ); N = np.stack( [ -gx, gy, np.full_like( gx, 1. ) ], -1 ); N /= np.linalg.norm( N, axis = -1, keepdims = True )
    a = a.copy(); a[ :q ] *= k in ( 'foil', 'stipe', 'bulb' ); m = a < .4
    if m.any(): i = edt( m, return_distances = False, return_indices = True ); c = c[ tuple( i ) ]; N = N[ tuple( i ) ]  # colour runs on under the cut-out edge
    soft = gf( a, .8 ) if k != 'foil' else a; return k, np.dstack( [ np.clip( c, 0, 1 ), soft ] ), np.dstack( [ N * .5 + .5, np.clip( t, 0, 1 ) ] )
if __name__ == '__main__':
    A = np.zeros( ( 2048, 4096, 4 ), np.float32 ); B = np.zeros_like( A ); B[ ..., :3 ] = [ .5, .5, 1 ]; A[ ..., :3 ] = C( 90, 80, 30 )
    with ProcessPoolExecutor( 4 ) as ex:
        for k, c, n in ex.map( one, BOX ): x, y, w, h = BOX[ k ]; A[ y:y + h, x:x + w ] = c[ :h, :w ]; B[ y:y + h, x:x + w ] = n[ :h, :w ]
    for f, m in ( ( 'weed_c', A ), ( 'weed_n', B ) ): Image.fromarray( ( np.clip( m, 0, 1 ) * 255 + .5 ).astype( np.uint8 ), 'RGBA' ).save( sys.argv[ 1 ] + '/' + f + '.png', compress_level = 4 )
