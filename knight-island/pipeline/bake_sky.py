# The air over the island, worked out once: how sunlight scatters through 100 km of it, for every height of the sun. And the lumpy volumes the clouds are cut from.
# python3 bake_sky.py <game/sky>
import numpy as np, json, sys
from scipy.spatial import cKDTree
OUT = sys.argv[ 1 ]; Rg = 6371e3; Rt = 6471e3; HR = 8000.; HM = 1200.
bR = np.array( [ 5.802e-6, 13.558e-6, 33.1e-6 ] ); bM = 5.2e-6; bMe = bM * 1.11; bO = np.array( [ .650e-6, 1.881e-6, .085e-6 ] )
def dens( h ): h = np.maximum( h, 0. ); return np.exp( -h / HR ), np.exp( -h / HM ), np.maximum( 0., 1. - np.abs( h - 25e3 ) / 15e3 )
def ext( h ): r, m, o = dens( h ); return r[ ..., None ] * bR + m[ ..., None ] * bMe + o[ ..., None ] * bO
def top( r, mu ): return -r * mu + np.sqrt( np.maximum( r * r * ( mu * mu - 1. ) + Rt * Rt, 0. ) )
# transmittance to space by height and angle
NH, NM = 128, 512; hs = ( np.linspace( 0, 1, NH ) ** 2 ) * 100e3; mus = np.linspace( -.22, 1., NM ); H, M = np.meshgrid( hs, mus, indexing = 'ij' ); r = Rg + H; L = top( r, M ); od = np.zeros( H.shape + ( 3, ) ); n = 60
for i in range( n ): t = L * ( i + .5 ) / n; od += ext( np.sqrt( r * r + t * t + 2 * r * t * M ) - Rg ) * ( L / n )[ ..., None ]
TR = np.exp( -od ); TR[ ( M < 0 ) & ( r * r * ( M * M - 1 ) + Rg * Rg > 0 ) ] = 0.
def trans( h, mu ):
	a = np.clip( np.sqrt( np.clip( h, 0, 100e3 ) / 100e3 ) * ( NH - 1 ), 0, NH - 1.001 ); b = np.clip( ( mu + .22 ) / 1.22 * ( NM - 1 ), 0, NM - 1.001 ); i, j = a.astype( int ), b.astype( int ); f, g = ( a - i )[ ..., None ], ( b - j )[ ..., None ]
	return ( TR[ i, j ] * ( 1 - f ) + TR[ i + 1, j ] * f ) * ( 1 - g ) + ( TR[ i, j + 1 ] * ( 1 - f ) + TR[ i + 1, j + 1 ] * f ) * g
# light that has bounced more than once
KH, KS = 24, 48; mh = np.linspace( 0, 1, KH ) ** 2 * 60e3; ms = np.linspace( -.25, 1., KS ); u = ( np.arange( 96 ) + .5 ) / 96; cz = 1 - 2 * u; ph = np.arange( 96 ) * 2.39996; sz = np.sqrt( 1 - cz * cz ); D = np.stack( [ sz * np.cos( ph ), cz, sz * np.sin( ph ) ], 1 ); PSI = np.zeros( ( KH, KS, 3 ) )
for a in range( KH ):
	r0 = Rg + mh[ a ]; mu = D[ :, 1 ]; b2 = r0 * r0 * ( mu * mu - 1 ) + Rg * Rg; hit = ( mu < 0 ) & ( b2 > 0 ); L = np.where( hit, -r0 * mu - np.sqrt( np.maximum( b2, 0 ) ), top( r0, mu ) ); n = 28; t = ( np.arange( n ) + .5 ) / n
	P = np.array( [ 0, r0, 0 ] ) + D[ :, None ] * ( L[ :, None ] * t )[ ..., None ]; rr = np.linalg.norm( P, axis = 2 ); h = rr - Rg; dt = L[ :, None ] / n; e = ext( h ); T = np.exp( -np.cumsum( e * dt[ ..., None ], 1 ) + e * dt[ ..., None ] * .5 ); dr, dm, _ = dens( h ); sc = dr[ ..., None ] * bR + dm[ ..., None ] * bM; F = ( T * sc * dt[ ..., None ] ).sum( 1 ).mean( 0 )
	for b in range( KS ):
		s = np.array( [ np.sqrt( max( 1 - ms[ b ] ** 2, 0 ) ), ms[ b ], 0 ] ); m = ( P @ s ) / rr; L2 = ( T * sc * trans( h, m ) * dt[ ..., None ] ).sum( 1 ) / ( 4 * np.pi )
		L2 += np.where( hit[ :, None ], T[ :, -1 ] * trans( np.zeros( len( D ) ), m[ :, -1 ] ) * np.maximum( m[ :, -1 ], 0 )[ :, None ] * .12 / np.pi, 0 ); PSI[ a, b ] = L2.mean( 0 ) / ( 1 - F )
def psi( h, mu ):
	a = np.clip( np.sqrt( np.clip( h, 0, 60e3 ) / 60e3 ) * ( KH - 1 ), 0, KH - 1.001 ); b = np.clip( ( mu + .25 ) / 1.25 * ( KS - 1 ), 0, KS - 1.001 ); i, j = a.astype( int ), b.astype( int ); f, g = ( a - i )[ ..., None ], ( b - j )[ ..., None ]
	return ( PSI[ i, j ] * ( 1 - f ) + PSI[ i + 1, j ] * f ) * ( 1 - g ) + ( PSI[ i, j + 1 ] * ( 1 - f ) + PSI[ i + 1, j + 1 ] * f ) * g
# the table: height of the look, turned from the sun, height of the sun
NE, NA, NS = 64, 32, 49; el = ( np.arange( NE ) / ( NE - 1 ) ) ** 2 * np.pi / 2; az = np.arange( NA ) / ( NA - 1 ) * np.pi; sun = -14. + np.arange( NS ) * 1.5
E, A = np.meshgrid( el, az, indexing = 'ij' ); V = np.stack( [ np.cos( E ) * np.cos( A ), np.sin( E ), np.cos( E ) * np.sin( A ) ], 2 ); r0 = Rg + 40.; L = top( r0, V[ ..., 1 ] ); n = 56; tt = ( np.arange( n + 1 ) / n ) ** 2; t = ( tt[ 1: ] + tt[ :-1 ] ) / 2; w = tt[ 1: ] - tt[ :-1 ]
P = np.array( [ 0, r0, 0 ] ) + V[ :, :, None ] * ( L[ ..., None ] * t )[ ..., None ]; rr = np.linalg.norm( P, axis = 3 ); h = rr - Rg; dt = ( L[ ..., None ] * w )[ ..., None ]; e = ext( h ); T = np.exp( -np.cumsum( e * dt, 2 ) + e * dt * .5 ); dr, dm, _ = dens( h )
RA = np.zeros( ( NS, NA, NE, 3 ) ); MI = np.zeros_like( RA ); info = []
for k in range( NS ):
	s = np.array( [ np.cos( np.radians( sun[ k ] ) ), np.sin( np.radians( sun[ k ] ) ), 0 ] ); m = ( P @ s ) / rr; S = trans( h, m ); c = V @ s; pr = 3 / ( 16 * np.pi ) * ( 1 + c * c ); q = psi( h, m )
	ray = ( T * dr[ ..., None ] * bR * S * dt ).sum( 2 ) * pr[ ..., None ] + ( T * ( dr[ ..., None ] * bR + dm[ ..., None ] * bM ) * q * dt ).sum( 2 ); mie = ( T * dm[ ..., None ] * bM * S * dt ).sum( 2 ); RA[ k ] = ray.transpose( 1, 0, 2 ); MI[ k ] = mie.transpose( 1, 0, 2 )
	g = .76; hg = ( 1 - g * g ) / ( 4 * np.pi * ( 1 + g * g - 2 * g * c ) ** 1.5 ); full = ray + mie * hg[ ..., None ]; wt = np.sin( E ) * np.cos( E ) * np.gradient( el )[ :, None ]; amb = ( full * wt[ ..., None ] ).sum( ( 0, 1 ) ) / wt.sum()
	info.append( dict( el = float( sun[ k ] ), sun = [ float( x ) for x in trans( np.array( [ 40. ] ), np.array( [ s[ 1 ] ] ) )[ 0 ] ], sun_up = [ float( x ) for x in trans( np.array( [ 2000. ] ), np.array( [ s[ 1 ] ] ) )[ 0 ] ], sun_high = [ float( x ) for x in trans( np.array( [ 8000. ] ), np.array( [ s[ 1 ] ] ) )[ 0 ] ], amb = [ float( x ) for x in amb ], horizon = [ float( x ) for x in full[ 2:10 ].mean( ( 0, 1 ) ) ], zenith = [ float( x ) for x in full[ -12: ].mean( ( 0, 1 ) ) ] ) )
def lum( c ): return .2126 * c[ 0 ] + .7152 * c[ 1 ] + .0722 * c[ 2 ]
gain = np.array( [ 1. / lum( i[ 'amb' ] ) for i in info ] )  # each height of the sun stored at the same brightness; the game says how bright
def half( A ): return np.concatenate( [ A, np.ones( A.shape[ :-1 ] + ( 1, ) ) ], -1 ).astype( '<f2' ).tobytes()
open( OUT + '/air.vol', 'wb' ).write( half( RA * gain[ :, None, None, None ] ) ); open( OUT + '/haze.vol', 'wb' ).write( half( MI * gain[ :, None, None, None ] ) )
for i, g in zip( info, gain ):
	for k in ( 'amb', 'horizon', 'zenith' ): i[ k ] = [ round( x * float( g ), 4 ) for x in i[ k ] ]
	for k in ( 'sun', 'sun_up', 'sun_high' ): i[ k ] = [ round( x, 4 ) for x in i[ k ] ]
json.dump( info, open( OUT + '/air.json', 'w' ) )
for i in info[ ::6 ]: print( i )
# ---- clouds: a lumpy field that repeats, every value equally common, so that "a third of the sky" means a third
rng = np.random.default_rng( 7 )
def worley( N, f, seed ):
	q = np.random.default_rng( seed ); c = np.stack( np.meshgrid( *[ np.arange( f ) ] * 3, indexing = 'ij' ), -1 ).reshape( -1, 3 ); p = ( c + q.random( c.shape ) ) / f; g = ( np.arange( N ) + .5 ) / N; G = np.stack( np.meshgrid( g, g, g, indexing = 'ij' ), -1 ).reshape( -1, 3 )
	d = cKDTree( p, boxsize = 1. ).query( G, workers = -1 )[ 0 ].reshape( N, N, N ); return 1. - np.clip( d * f / 1.1, 0, 1 )
def perlin( N, f, seed ):
	q = np.random.default_rng( seed ); g = q.normal( size = ( f, f, f, 3 ) ); g /= np.linalg.norm( g, axis = -1, keepdims = True ); x = np.arange( N ) / N * f; i = x.astype( int ); t = x - i; s = t * t * t * ( t * ( t * 6 - 15 ) + 10 ); out = 0
	for a in ( 0, 1 ):
		for b in ( 0, 1 ):
			for c in ( 0, 1 ):
				G = g[ np.ix_( ( i + a ) % f, ( i + b ) % f, ( i + c ) % f ) ]; d = G[ ..., 0 ] * ( t - a )[ :, None, None ] + G[ ..., 1 ] * ( t - b )[ None, :, None ] + G[ ..., 2 ] * ( t - c )[ None, None, : ]
				out = out + d * np.abs( 1 - a - s )[ :, None, None ] * np.abs( 1 - b - s )[ None, :, None ] * np.abs( 1 - c - s )[ None, None, : ]
	return out
def flat( A ): o = np.argsort( np.argsort( A.ravel(), kind = 'stable' ), kind = 'stable' ); return ( o.reshape( A.shape ) + .5 ) / A.size
def write( A, name ):
	b = b''; N = A.shape[ 0 ]
	while True:
		b += ( np.clip( A, 0, 1 ) * 255 + .5 ).astype( np.uint8 ).tobytes()
		if N == 1: break
		A = A.reshape( N // 2, 2, N // 2, 2, N // 2, 2 ).mean( ( 1, 3, 5 ) ); N //= 2
	open( OUT + '/' + name, 'wb' ).write( b )
N = 128; pf = sum( perlin( N, f, 10 + f ) * a for f, a in ( ( 4, 1. ), ( 8, .5 ), ( 16, .25 ), ( 32, .12 ) ) ); pf = flat( pf ); w = worley( N, 4, 1 ) * .55 + worley( N, 9, 2 ) * .29 + worley( N, 18, 3 ) * .16; w = ( w - w.min() ) / ( w.max() - w.min() ); pw = pf * .42 + w * .58
write( flat( pw ), 'shape.vol' ); N = 64; w = worley( N, 3, 4 ) * .52 + worley( N, 6, 5 ) * .30 + worley( N, 12, 6 ) * .18; write( ( w - w.min() ) / ( w.max() - w.min() ), 'fine.vol' )
