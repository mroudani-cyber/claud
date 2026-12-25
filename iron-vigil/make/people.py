# people.py : whole persons. A body, sewn clothes, head, hands, shoes, things they carry, and what they do -> frames of points for the engine
import sys, time, json
from man import *
from alive import *
from tailor import Worn, upper, trousers, waistband, move, ease_in, eased
Z = lambda c: np.asarray( c, float )
FPS = 30
def smoothkeys( t, ks ):  # ( time, value ) with soft starts and stops
	k = np.array( [ q[ 0 ] for q in ks ], float ); v = np.array( [ q[ 1 ] for q in ks ], float ); i = np.clip( np.searchsorted( k, t, 'right' ) - 1, 0, len( k ) - 2 ) if len( k ) > 1 else np.zeros( len( t ), int )
	if len( k ) == 1: return np.broadcast_to( v[ 0 ], ( len( t ), ) + v.shape[ 1: ] ).copy()
	u = np.clip( ( t - k[ i ] ) / np.maximum( k[ i + 1 ] - k[ i ], 1e-6 ), 0, 1 ); u = u ** 3 * ( 10 - 15 * u + 6 * u * u ); u = u.reshape( ( -1, ) + ( 1, ) * ( v.ndim - 1 ) ); return v[ i ] * ( 1 - u ) + v[ i + 1 ] * u
def slow( t, f, seed ): r = np.random.default_rng( seed ); return sum( r.normal() / k ** .6 * np.sin( 2 * np.pi * f * k * t + r.uniform( 0, 6.28 ) ) for k in ( 1, 1.7, 2.9, 4.3 ) ) / 1.7
def stand( m, sec, ch, seed=0, fps=FPS, loop=False, soft=False ):  # somebody on two feet: weight goes from leg to leg, breath, and what the channels ask for
	T = int( sec * fps ); t = np.arange( T ) / fps; r = np.random.default_rng( seed ); w = np.minimum( 1, np.minimum( t, sec - t ) / 1.2 ) if loop else np.minimum( 1, t / 1.2 ) if soft else np.ones( T ); N = lambda f, k: slow( t, f, seed * 17 + k ) * w; get = lambda n, d=0.: smoothkeys( t, ch[ n ] ) if n in ch else np.full( T, float( d ) ); k = m.S; px = np.clip( .020 * N( .11, 1 ) + r.choice( ( -1, 1 ) ) * .022, -.05, .05 ) * k; br = np.sin( 2 * np.pi * ( .26 if not loop else round( .26 * sec ) / sec ) * t + r.uniform( 0, 6 ) ); G = {}
	body, lean, look_, nod, tilt = get( 'body' ), get( 'lean' ), get( 'look' ), get( 'nod' ), get( 'tilt' ); stp = get( 'back' ); root = np.stack( [ px, m.J[ 'pelvis' ][ 1 ] - .012 * k - .2 * px ** 2 / k - .06 * abs( np.gradient( stp ) ) * fps * .5, .006 * N( .17, 2 ) - stp ], 1 ); roll = -px / k * 70; G[ 'pelvis' ] = rv( 1.5 + 0 * t, body * .25, roll )
	for f, n in ( ( .4, 'belly' ), ( .7, 'waist' ), ( 1., 'chest' ) ): G[ n ] = rv( 1.5 + lean * f + ( .5 * br + .5 * N( .2, 3 ) ) * f, body * ( .25 + .75 * f ) + 1.2 * N( .13, 4 ) * f, roll * ( 1 - 1.5 * f ) )
	hy = body + look_ + 2.0 * N( .23, 5 ); hx = lean * .5 + nod + 1.2 * N( .19, 6 ); G[ 'head' ] = rv( hx, hy, tilt + 1.0 * N( .15, 7 ) ); G[ 'neck' ] = rv( lean * .8 + 4 + hx * .4, body + look_ * .5, tilt * .4 )
	for a, e in ( ( 'l', 1 ), ( 'r', -1 ) ):
		out = r.uniform( 7, 15 ); fx = e * r.uniform( .085, .125 ) * k; fz = r.uniform( -.05, .06 ) * k; q = np.zeros( ( T, 3 ) ); lag = .22 if e > 0 else .55; s1 = np.interp( t - lag, t, stp ); s0 = np.interp( t, t, s1 ); q[ :, 0 ] = fx; q[ :, 1 ] = m.J[ a + 'foot' ][ 1 ] + .05 * np.clip( abs( np.gradient( s0 ) ) * fps, 0, 1 ); q[ :, 2 ] = fz - s0; G[ a + 'foot' ] = rv( 0 * t, 0 * t + e * out ); M = m.place( dict( G, **{ a + 'thigh': np.eye( 3 ), a + 'shank': np.eye( 3 ) } ), root ); hp = m.pos[ a + 'thigh' ]; kn, an = m.limb( hp, q, a + 'foot', a + 'thigh', a + 'shank', G, np.broadcast_to( norm( np.array( ( e * .22, 0, 1. ) ) ), ( T, 3 ) ), T )
		for n0, c0, p, z in ( ( 'thigh', 'shank', hp, kn ), ( 'shank', 'foot', kn, an ) ): r0 = m.J[ a + c0 ] - m.J[ a + n0 ]; fw = np.array( ( e * .2, 0, 1. ) ); G[ a + n0 ] = frame( z - p, np.broadcast_to( fw, ( T, 3 ) ) ) @ frame( r0, np.array( ( 0, 0, 1. ) ) ).T
		G[ a + 'toe' ] = G[ a + 'foot' ]; arm( m, G, a, e, 2 + r.normal( 0, 3 ) + 1.5 * N( .21, 8 + e ), 8 + r.normal( 0, 2 ), 16 + r.normal( 0, 5 ) + 2 * N( .17, 11 + e ), 14, 0, 0 )
		h = ch.get( a + 'h' )
		if h:
			on = smoothkeys( t, [ ( q[ 0 ], q[ 1 ] ) for q in h ] ); M = m.place( G, root ); h0 = m.pos[ a + 'hand' ].copy(); C = m.J[ 'chest' ]; pt = smoothkeys( t, [ ( q[ 0 ], q[ 2 ] ) for q in h ] ) * k; tg = np.einsum( 'tij,tj->ti', M[ 'chest' ][ :, :3, :3 ], pt + C ) + M[ 'chest' ][ :, :3, 3 ]; o = ( on ** 1. )[ :, None ]; wob = np.stack( [ N( .9, 20 + e ), N( 1.1, 23 + e ), N( .8, 26 + e ) ], 1 ) * .0035 * o; H = h0 * ( 1 - o ) + tg * o + wob; H[ :, 2 ] += .09 * ( 4 * on * ( 1 - on ) ) * ( tg[ :, 2 ] < h0[ :, 2 ] + .05 ); g0 = { n: G[ a + n ].copy() for n in ( 'arm', 'fore', 'hand' ) }; reach( m, G, root, a, e, H, ( e * .45, -1., -.35 ) ); ff = smoothkeys( t, [ ( q[ 0 ], q[ 3 ] ) for q in h ] ); pp = smoothkeys( t, [ ( q[ 0 ], q[ 4 ] ) for q in h ] ); hf = G[ a + 'hand' ].copy(); Rh = np.einsum( 'tij,tj->ti', M[ 'chest' ][ :, :3, :3 ], ff ), np.einsum( 'tij,tj->ti', M[ 'chest' ][ :, :3, :3 ], pp ); fo = G[ a + 'fore' ].copy(); reach( m, G, root, a, e, H, ( e * .45, -1., -.35 ), norm( Rh[ 0 ] ), norm( Rh[ 1 ] ) )
			for n, q0 in ( ( 'fore', fo ), ( 'hand', hf ) ): d = Ro.from_matrix( np.swapaxes( q0, 1, 2 ) @ G[ a + n ] ).as_rotvec(); G[ a + n ] = q0 @ Ro.from_rotvec( d * on[ :, None ] ).as_matrix()
			z = np.clip( on * 12, 0, 1 )[ :, None ]
			for n in g0: d = Ro.from_matrix( np.swapaxes( g0[ n ], 1, 2 ) @ G[ a + n ] ).as_rotvec(); G[ a + n ] = g0[ n ] @ Ro.from_rotvec( d * z ).as_matrix()
	M = m.place( G, root ); m.root = root; return M, G, sec, 0.
def cover( m, G, M, ph, T ):  # both hands over the head while running
	for a, e in ( ( 'l', 1 ), ( 'r', -1 ) ): h = lambda p: np.einsum( 'tij,j->ti', M[ 'head' ][ :, :3, :3 ], m.J[ 'head' ] + Z( p ) * m.S ) + M[ 'head' ][ :, :3, 3 ]; d = lambda p: np.einsum( 'tij,j->ti', M[ 'head' ][ :, :3, :3 ], norm( Z( p ) ) ); bob = .02 * np.sin( 4 * np.pi * ph + e )[ :, None ] * np.array( ( 0, 1, 0 ) ); reach( m, G, m.root, a, e, h( ( e * .075, .175, -.02 ) ) + bob, d( ( e * 1., .25, .55 ) ), d( ( -e * .62, .30, -.72 ) ), d( ( -e * .30, -.95, -.10 ) ) )
def strap( m, G, M, ph, T ):  # one hand holds the bag on the shoulder
	h = lambda p: np.einsum( 'tij,j->ti', M[ 'chest' ][ :, :3, :3 ], m.J[ 'chest' ] + Z( p ) * m.S ) + M[ 'chest' ][ :, :3, 3 ]; d = lambda p: np.einsum( 'tij,j->ti', M[ 'chest' ][ :, :3, :3 ], norm( Z( p ) ) ); reach( m, G, m.root, 'l', 1, h( ( .13, .045, .165 ) ) + .008 * np.sin( 4 * np.pi * ph )[ :, None ] * np.array( ( 0, 1, 0 ) ), d( ( .45, -1, .1 ) ), d( ( -.45, .85, -.1 ) ), d( ( .1, -.1, -1. ) ) )
def slump( m, sec, seed, fps=FPS ):  # somebody hurt, on the floor, his back against a wall: one leg out, one knee up, a hand on his side; the breath is short and catches
	T = int( sec * fps ); t = np.arange( T ) / fps; k = m.S; c = lambda n, p=0.: np.sin( 2 * np.pi * n * t / sec + p ); br = c( 3 ) + .35 * c( 6, .8 ); o = np.zeros( T ); G = {}; root = np.stack( [ .004 * c( 1 ), .118 * k + .001 * br, 0 * t ], 1 )
	G[ 'pelvis' ] = rv( -24 + o, 3 + o, 3 + o ); G[ 'belly' ] = rv( -16 + .8 * br, 4 + o, 4 + o ); G[ 'waist' ] = rv( -9 + 1.1 * br, 4 + o, 5 + o ); G[ 'chest' ] = rv( -4 + 1.3 * br, 5 + 1. * c( 1, 1. ), 6 + o )
	hx = 27 + 2.0 * br + 3. * c( 1, 2. ); G[ 'neck' ] = rv( hx * .55, 8 + o, 7 + o ); G[ 'head' ] = rv( hx, 14 + 3. * c( 1, .4 ), 10 + 1. * c( 2 ) )
	for a, e, fx, fz, fy, pitch, yaw, pole in ( ( 'l', 1, .19, .86, .085, -66, 26, ( .25, 1., .1 ) ), ( 'r', -1, -.17, .47, m.J[ 'rfoot' ][ 1 ] / k, 0, -10, ( -.12, 1., .35 ) ) ):
		q = np.tile( np.array( ( fx * k, fy * k, fz * k ) ), ( T, 1 ) ); G[ a + 'foot' ] = rv( pitch + o, yaw + o ); M = m.place( dict( G, **{ a + 'thigh': np.eye( 3 ), a + 'shank': np.eye( 3 ) } ), root ); hp = m.pos[ a + 'thigh' ]; pv = np.broadcast_to( norm( Z( pole ) ), ( T, 3 ) ); kn, an = m.limb( hp, q, a + 'foot', a + 'thigh', a + 'shank', G, pv, T )
		for n0, c0, p, z in ( ( 'thigh', 'shank', hp, kn ), ( 'shank', 'foot', kn, an ) ): r0 = m.J[ a + c0 ] - m.J[ a + n0 ]; G[ a + n0 ] = frame( z - p, pv ) @ frame( r0, np.array( ( 0, 0, 1. ) ) ).T
		G[ a + 'toe' ] = G[ a + 'foot' ]; arm( m, G, a, e, o, 8 + o, 16 + o, 14, 0, 0 )
	M = m.place( G, root ); h = lambda p: np.einsum( 'tij,j->ti', M[ 'waist' ][ :, :3, :3 ], m.J[ 'waist' ] + Z( p ) * k ) + M[ 'waist' ][ :, :3, 3 ]; f = lambda *p: np.tile( norm( Z( p ) ), ( T, 1 ) )
	reach( m, G, root, 'r', -1, h( ( .010, .030, .185 ) ), f( -.9, -.55, -.2 ), f( .93, -.20, .22 ), f( .15, .0, -1. ) ); reach( m, G, root, 'l', 1, np.tile( np.array( ( .34, .075, .20 ) ) * k, ( T, 1 ) ), f( .8, -.1, -.7 ), f( .35, -.12, .93 ), f( 0., -1., -.1 ) )
	M = m.place( G, root ); m.root = root; return M, G, sec, 0.
GRIPS = dict( front=( ( -.253, 1.075, .36 ), ( 0, -.35, .93 ), ( 0, -.93, -.35 ), ( -.40, 1.00, .20 ), ( -.75, -.05, .65 ), ( 0, -1., 0 ) ), rear=( ( .40, 1.05, .37 ), ( .55, -.05, .83 ), ( 0, -1., 0 ), ( .20, 1.03, .40 ), ( .45, -.15, .88 ), ( 0, -1., -.1 ) ) )  # where the hands of the two lie who walk beside the machine: left, right; fingers, palm
def onbike( which ):
	def f( m, G, M, ph, T ):
		q = [ np.tile( Z( x ), ( T, 1 ) ) for x in GRIPS[ which ] ]; reach( m, G, m.root, 'l', 1, q[ 0 ], ( .8, -.6, -.4 ), norm( q[ 1 ] ), norm( q[ 2 ] ) ); reach( m, G, m.root, 'r', -1, q[ 3 ], ( -.8, -.6, -.4 ), norm( q[ 4 ] ), norm( q[ 5 ] ) )
	return f
def back( ph ): return 100 * np.exp( -( ( ph - .5 ) / .17 ) ** 4 )  # a look over the shoulder
def clips( m, sp ):  # what this person can do: name -> ( M, G, root, speed, closed loop, keep each n-th frame )
	o = {}; s = sp[ 'seed' ]; r = np.random.default_rng( s ); ru = RUNNERS[ sp.get( 'runner', s * 7 ) % len( RUNNERS ) ]; wa = WALKERS[ s * 5 % len( WALKERS ) ]
	def add( n, q, loop, step ): M, G, _, v = q; o[ n ] = ( M, G, m.root.copy(), v, loop, step )
	if sp.get( 'hurt' ): add( 'slump', slump( m, 6., s ), True, 2 ); return o
	add( 'run', run( m, ru, seed=s, panic=.55 ), True, 1 ); k = sp.get( 'fear', 'back' ); T = len( m.root ); ph = np.arange( T ) / T
	if k == 'cover': add( 'run2', run( m, ru, seed=s + 50, panic=.9, act=dict( stoop=20, chin=14, arms=cover ), fast=.93 ), True, 1 )
	elif k == 'strap': add( 'run2', run( m, ru, seed=s + 50, panic=.6, act=dict( arms=strap ) ), True, 1 )
	else: add( 'run2', run( m, ru, strides=2, seed=s + 50, panic=.6, act=dict( look=back( ph ) * r.choice( ( -1, 1 ) ) ) ), True, 1 )
	add( 'walk', run( m, wa, seed=s, panic=0., strides=1 ), True, 1 ); y = r.uniform( -22, 22 ); d = r.uniform( 0, .9 ); up = ( .85, .5, 0. ); yh = lambda p: ( p, )
	add( 'stay', stand( m, 7., dict( look=[ ( 0, y ), ( 1.1, y + 34 ), ( 2.6, y + 30 ), ( 3.3, y - 40 ), ( 5.0, y - 34 ), ( 6., y ), ( 7., y ) ], nod=[ ( 0, 0 ), ( 1.2, -5 ), ( 2.6, 3 ), ( 3.4, -7 ), ( 5.2, 2 ), ( 7., 0 ) ], lean=[ ( 0, 3 ), ( 3.4, 6 ), ( 7., 3 ) ], body=[ ( 0, y * .3 ), ( 1.2, y * .3 + 12 ), ( 3.5, y * .3 - 14 ), ( 7., y * .3 ) ] ), seed=s + 3, loop=True ), True, 2 )
	if 'post' in sp:
		f = onbike( sp[ 'post' ] ); add( 'push', run( m, wa, seed=s, panic=0., strides=1, act=dict( arms=f, stoop=9 ) ), True, 1 ); q = stand( m, 5., dict( look=[ ( 0, -14 ), ( 2.4, 4 ), ( 5., -14 ) ], lean=[ ( 0, 11 ) ] ), seed=s + 4, loop=True ); f( m, q[ 1 ], q[ 0 ], None, len( m.root ) ); add( 'hold', ( m.place( q[ 1 ], m.root ), ) + q[ 1: ], True, 2 )
		e = 1 if sp[ 'post' ] == 'front' else -1; h1 = ( ( e * .20, -.02, .40 ), ( e * .10, .95, .30 ), ( -e * .15, .25, -.95 ) ); h2 = ( ( e * .17, .06, .27 ), ( e * .05, .85, -.50 ), ( -e * .15, -.45, -.88 ) ); add( 'guide', stand( m, 4.8, { 'look': [ ( 0, 0 ), ( 2.4, 8 ), ( 4.8, 0 ) ], 'lean': [ ( 0, 4 ) ], ( 'l' if e > 0 else 'r' ) + 'h': [ ( 0, 1, *h1 ), ( .6, 1, *h2 ), ( 1.2, 1, *h1 ), ( 1.8, 1, *h2 ), ( 2.4, 1, *h1 ), ( 3.0, 1, *h2 ), ( 3.6, 1, *h1 ), ( 4.2, 1, *h2 ), ( 4.8, 1, *h1 ) ] }, seed=s + 5, loop=True ), True, 2 )
	see = ( -.040, .035, .350 ); fp = ( .25, .80, .42 ), ( .25, .35, -.85 ); low = ( -.20, -.18, .16 ); pr = ( -.150, -.335, .080 ), ( .42, -.70, .58 ), ( .90, .10, -.30 ); ph_ = [ ( 0, 1, *pr ), ( .95 + d, 1, *pr ), ( 1.9 + d, 1, see, *fp ), ( 4.3 + d, 1, see, *fp ), ( 5.3 + d, 1, ( -.07, .02, .32 ), *fp ) ]; sky = r.uniform( -30, 30 )
	add( 'react', stand( m, 8., dict( look=[ ( 0, y ), ( .8 + d * .5, y ), ( 1.5 + d, -4 ), ( 4.0 + d, -4 ), ( 4.55 + d, sky ), ( 6.4 + d, sky ), ( 7.2 + d, -sky * .8 ) ], nod=[ ( 0, 2 ), ( 1.2 + d, 2 ), ( 1.75 + d, 27 ), ( 4.0 + d, 25 ), ( 4.6 + d, -30 ), ( 6.4 + d, -26 ), ( 7.4 + d, -8 ) ], lean=[ ( 0, 0 ), ( 1.4 + d, 0 ), ( 2 + d, 5 ), ( 4 + d, 5 ), ( 4.7 + d, -6 ), ( 7 + d, -4 ) ], body=[ ( 0, y * .3 ), ( 4.2 + d, 0 ), ( 5. + d, sky * .5 ) ], back=[ ( 0, 0 ), ( 5.6 + d, 0 ), ( 6.3 + d, .22 ), ( 8, .22 ) ], rh=ph_, lh=[ ( 0, 1, ( .150, -.335, .080 ), ( -.42, -.70, .58 ), ( -.90, .10, -.30 ) ), ( 4.7 + d, 1, ( .150, -.335, .080 ), ( -.42, -.70, .58 ), ( -.90, .10, -.30 ) ), ( 5.5 + d, .35, ( .17, -.22, .22 ), ( -.2, .3, .9 ), ( -.8, .1, -.4 ) ) ] ), seed=s, soft=True ), False, 2 ); m.phone_react = 1.75 + d
	pk = lambda e: ( ( e * .150, -.335, .080 ), ( -e * .42, -.70, .58 ), ( -e * .90, .10, -.30 ) ); up_ = lambda e: ( ( e * r.uniform( .10, .17 ), r.uniform( -.14, -.02 ), r.uniform( .27, .33 ) ), ( -e * .30, .42, .86 ), ( -e * .35, .80, -.45 ) ); q1 = r.uniform( 1.0, 1.7 ); q2 = r.uniform( 3.4, 4.0 ); g1, g2 = up_( -1 ), up_( -1 ); rp = pk( -1 ); talks = r.random() < .6
	chat = dict( look=[ ( 0, y ), ( 1.3, y + r.uniform( 10, 24 ) ), ( 2.6, y - 6 ), ( 3.7, y - r.uniform( 8, 24 ) ), ( 5.0, y + 4 ), ( 6.4, y ) ], nod=[ ( 0, 2 ), ( .9, -2 ), ( 1.5, 5 ), ( 2.2, 0 ), ( 3.2, -5 ), ( 3.9, 4 ), ( 5.1, -1 ), ( 6.4, 2 ) ], tilt=[ ( 0, 0 ), ( 1.6, r.uniform( -7, 7 ) ), ( 3.6, r.uniform( -7, 7 ) ), ( 6.4, 0 ) ], lean=[ ( 0, 0 ), ( 1.6, 3 ), ( 3.2, -4 ), ( 4.6, 2 ), ( 6.4, 0 ) ], body=[ ( 0, y * .3 ), ( 2.2, y * .3 + 6 ), ( 4.4, y * .3 - 6 ), ( 6.4, y * .3 ) ], lh=[ ( 0, 1, *pk( 1 ) ) ], rh=[ ( 0, 1, *rp ) ] + ( [ ( q1, 1, *rp ), ( q1 + .55, 1, *g1 ), ( q1 + 1.0, 1, *g1 ), ( q1 + 1.35, 1, *g2 ), ( q2, 1, *g2 ), ( q2 + .75, 1, *rp ) ] if talks else [] ) ); add( 'chat', stand( m, 6.4, chat, seed=s, loop=True ), True, 2 )
	hi = ( -.085, .30, .37 ); fh = ( .30, .93, -.10 ), ( .15, .10, -1. ); add( 'film', stand( m, 5., dict( look=[ ( 0, 0 ) ], nod=[ ( 0, -14 ) ], lean=[ ( 0, -3 ) ], rh=[ ( 0, 1, hi, *fh ) ], lh=[ ( 0, 1, ( .045, .27, .355 ), ( -.45, .75, .15 ), ( -.65, -.15, -.7 ) ) ] if s % 2 else None ), seed=s + 9, loop=True ), True, 2 ); return o
def moved( M, P, W, names ):  # points carried by bones; P is n x 3, or frames x n x 3 when the points also move on their own
	T = len( M[ 'head' ] ); own = P.ndim == 3; nP = P.shape[ -2 ]; o = np.zeros( ( T, nP, 3 ) ); H = np.concatenate( [ P, np.ones( P.shape[ :-1 ] + ( 1, ) ) ], -1 )
	for i, n in enumerate( names ):
		k = W[ :, i ] > .001
		if k.any(): o[ :, k ] += W[ k, i ][ None, :, None ] * ( np.einsum( 'tij,tnj->tni', M[ n ][ :, :3 ], H[ :, k ] ) if own else np.einsum( 'tij,nj->tni', M[ n ][ :, :3 ], H[ k ] ) )
	return o
def jawed( P, jaw ): h = np.array( ( 0, -26., -84. ) ); a = np.radians( 15 * jaw ); y, z = P[ :, 1 ] - h[ 1 ], P[ :, 2 ] - h[ 2 ]; return np.stack( [ P[ :, 0 ], h[ 1 ] + y * np.cos( a ) - z * np.sin( a ), h[ 2 ] + y * np.sin( a ) + z * np.cos( a ) - 1.5 * jaw ], 1 )
def closest( S, P ): d, j = cKDTree( S ).query( P ); return j
def person( sp, only=None, log=print ):
	t0 = time.time(); sex, sd = sp[ 'sex' ], sp[ 'seed' ]; m = Man( sp[ 'H' ], sex, sp.get( 'bulk', 1. ), sd, sp.get( 'belly', 0. ) ); k = m.S; parts = []; bones = m.names; eye = np.array( ( 0, .936 * m.H + SOLE, m.J[ 'head' ][ 2 ] + .092 * k ) ); hs = ( .96 if sex == 'f' else 1.0 ) * ( .5 + .5 * k ); I = lambda n: bones.index( n )
	def W_( n, **q ): w = np.zeros( ( n, len( bones ) ) ); [ w.__setitem__( ( slice( None ), I( b ) ), v ) for b, v in q.items() ]; return w / w.sum( 1, keepdims=True )
	def add( name, mat, P, F, uv, col, W=None, N=None, T=None, rough=None, **x ): col = np.broadcast_to( Z( col ), ( len( P ), 3 ) ); parts.append( dict( name=name, mat=mat, P=P, F=F, uv=uv, C=col, W=W, N=N, T=T, **x ) )
	up = lambda P: P * hs / 1000 + eye; ss = lambda a, b, x: ( lambda u: u * u * ( 3 - 2 * u ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
	def hw( P ): a = ss( -165, -88, P[ :, 1 ] - np.clip( -P[ :, 2 ] - 60, 0, 80 ) * .35 ); b = ss( -225, -165, P[ :, 1 ] ); return W_( len( P ), head=a, neck=( 1 - a ) * b, chest=( 1 - a ) * ( 1 - b ) + 1e-6 )
	hd_ = person_head( sd, sp.get( 'odd', .9 ), sex, sp.get( 'base' ) ); S = hd_[ 2 ]; P, N, F, c = sculpt( S, sex, sp.get( 'age', .3 ), sp.get( 'fat', 0. ), 1.3, sd, open_=GAP, head=hd_ ); q, f = simple( P, F, sp.get( 'fine', 9500 ) ); mi = Mime( S, c.eye, q ); open0 = q; f0_ = f; q = mi.at(); n = smooth( q, f ); uv = uv_of( q ); tx = paint( S, c.eye, sex, sp[ 'tone' ], sp[ 'hair' ], sp.get( 'beard', 0. ), sd, sp.get( 'px', 2048 ), 1., sp.get( 'age', .3 ) ); u = uv[ f, 0 ]; cr = np.ptp( u, 1 ) > .5; fc = f[ cr ]; lo = uv[ fc, 0 ] < .5; ex, inv = np.unique( fc[ lo ], return_inverse=True ); f = f.copy(); fc2 = fc.copy(); fc2[ lo ] = len( q ) + inv; f[ cr ] = fc2; dup = np.concatenate( [ np.arange( len( q ) ), ex ] ); q, n, uv = np.concatenate( [ q, q[ ex ] ] ), np.concatenate( [ n, n[ ex ] ] ), np.concatenate( [ uv, uv[ ex ] + ( 1, 0 ) ] ); add( 'skin', 'face', up( q ), f, uv, 1., hw( q ), n ); parts[ -1 ][ 'tex' ] = tx; parts[ -1 ][ 'rel' ] = relief( c, open0, f0_, uv_of( mi.at() ), paint.more, len( tx ) ); parts[ -1 ][ 'F0' ] = f0_; parts[ -1 ][ 'mime' ] = lambda o: mi.at( **o )[ dup ]
	E, EN, EU, EF = eyes( c.eye, tex=True ); add( 'eyes', 'eye', up( E ), EF, EU, sp.get( 'iris', ( .09, .05, .024 ) ), W_( len( E ), head=1. ), EN )
	def turn_eyes( o ): ey, ex_ = np.radians( o[ 'gx' ] ), np.radians( -o[ 'gaze' ] ); A = R( 'y', np.degrees( ey ) )[ :3, :3 ] @ R( 'x', np.degrees( ex_ ) )[ :3, :3 ]; e0 = np.where( E[ :, :1 ] > 0, c.eye, c.eye * ( -1, 1, 1 ) ); return ( E - e0 ) @ A.T + e0
	parts[ -1 ][ 'mime' ] = turn_eyes; LP, LF, LK, LU = mi.fringe( sex ); add( 'lash', 'hair', up( mi.lash_at( LP, LK ) ), LF, LU, np.clip( Z( sp[ 'hair' ] ) * .22, .003, .05 ), W_( len( LP ), head=1. ), np.tile( ( 0, .3, .95 ), ( len( LP ), 1 ) ) ); parts[ -1 ][ 'mime' ] = lambda o: mi.lash_at( LP, LK, **o )
	for z, ( tp, tn, tf, gum ) in enumerate( teeth( S ) ):
		add( f'teeth{ z }', 'plastic', up( tp ), tf, tp[ :, :2 ] / 1000, np.where( gum[ :, None ], ( .26, .075, .068 ), ( .34, .295, .225 ) ), W_( len( tp ), head=1. ), tn )
		if z: parts[ -1 ][ 'mime' ] = lambda o, tp=tp: jawed( tp, o[ 'jaw' ] )
	carry = [ 'head', 'neck', 'chest' ]  # hair is not kept frame by frame: thirteen points tell how head, neck and chest stand and how long hair swings
	def anchors( Ms, vel=0., fps=FPS, loop=False ):
		Q = np.concatenate( [ np.concatenate( [ m.J[ b_ ][ None ], m.J[ b_ ] + np.eye( 3 ) * .25 ] ) for b_ in carry ] ); X = np.concatenate( [ np.einsum( 'tij,kj->tki', Ms[ b_ ][ :, :3, :3 ], Q[ i * 4:i * 4 + 4 ] ) + Ms[ b_ ][ :, None, :3, 3 ] for i, b_ in enumerate( carry ) ], 1 ); T = len( X ); h = np.einsum( 'tij,j->ti', Ms[ 'head' ][ :, :3, :3 ], eye + ( 0, -.12, -.10 ) ) + Ms[ 'head' ][ :, :3, 3 ]; x = np.zeros( 3 ); u = np.zeros( 3 ); lag = np.zeros( ( T, 3 ) )
		for it in range( 2 if loop else 1 ):
			for f_ in range( T ):
				a_ = h[ ( f_ + 1 ) % T if loop else min( f_ + 1, T - 1 ) ] - 2 * h[ f_ ] + h[ f_ - 1 if loop else max( f_ - 1, 0 ) ]; a_ = np.clip( a_ * fps * fps, -40, 40 ); u = u + ( -a_ * .55 - x * 190 - u * 9 ) / fps; x = x + u / fps; lag[ f_ ] = np.clip( x, -.09, .09 ) + np.array( ( 0, .25, -1. ) ) * min( vel, 5. ) * .016
		return np.concatenate( [ X, lag[ :, None ] + ( 0, eye[ 1 ], 0 ) ], 1 )
	hat = sp.get( 'hat' ); st = sp.get( 'style', 'short' )
	def dress_hair( hat_=None ):
		X, XN, XU, XS, XF, XC = fuzz( c, S, open0, parts[ 0 ][ 'F0' ], st, sd, hat_ ); add( 'fuzz', 'hair', up( X ), XF, XU, np.clip( Z( sp[ 'hair' ] ) * XS[ :, None ], 0, 1 ), W_( len( X ), head=1. ), XN, cov=XC, rig=1, lag=np.zeros( len( X ) ) )
		if st == 'crop': return
		H, HN, HT, HU, HS, HF, HA = groom( c, S, st, sd, hat_ ); fw = hw( H ); fw = fw * 1.; add( 'hair', 'hair', up( H ), HF, HU, np.clip( Z( sp[ 'hair' ] ) * HS[ :, None ], 0, 1 ), fw, HN, HT, rig=1, lag=HA * dict( long=1., bob=.8, tail=.25 ).get( st, 0. ) )
	if not hat and not sp.get( 'hood' ): dress_hair()
	if hat:  # knitted hat, on the shape of the head
		a, b = np.meshgrid( np.linspace( 0, 2 * np.pi, 37 ), np.concatenate( [ np.linspace( 0, .70, 11 ), [ .725, .82, .93, 1. ] ] ) ); el = np.pi / 2 - b * ( np.pi / 2 + .12 + .13 * np.cos( a + np.pi ) ); D = np.stack( [ np.sin( a ) * np.cos( el ), np.sin( el ), np.cos( a ) * np.cos( el ) ], -1 ).reshape( -1, 3 ); O = np.array( ( 0, 36, -80. ) ); t = reach_( c.bare, O, D ); br = b.ravel()
		t = np.maximum( t, 62 ) + 8.5 + 5 * np.exp( -( ( br - .42 ) / .26 ) ** 2 ) + 4.5 * ssm( .70, .725, br ) - 2.5 * ssm( .97, 1., br ) + 1.6 * np.sin( a.ravel() * 5 + sd ) * ( br < .7 ) * np.sin( np.pi * np.clip( br / .7, 0, 1 ) ); from scipy.interpolate import RegularGridInterpolator as RG; ti = RG( ( np.concatenate( [ np.linspace( 0, .70, 11 ), [ .725, .82, .93, 1. ] ] ), np.linspace( 0, 2 * np.pi, 37 ) ), t.reshape( 15, 37 ), bounds_error=False, fill_value=None ); dress_hair( ( O, None, lambda a_, b_: ti( np.stack( [ b_, a_ % ( 2 * np.pi ) ], -1 ) ) ) ); Q = O + D * t[ :, None ]; g = np.arange( 15 * 37 ).reshape( 15, 37 ); A, B_, C_, D_ = ( x.ravel() for x in ( g[ :-1, :-1 ], g[ :-1, 1: ], g[ 1:, :-1 ], g[ 1:, 1: ] ) ); HF = np.concatenate( [ np.stack( [ A, C_, B_ ], 1 ), np.stack( [ B_, C_, D_ ], 1 ) ] ); add( 'hat', 'knit', up( Q ), HF, np.stack( [ a.ravel() * .09, br * .2 ], 1 ), hat, W_( len( Q ), head=1. ) )
	if sp.get( 'bust' ):  # only the head, to look at
		o0 = dict( { k_: 0. for k_ in ( 'blink', 'jaw', 'smile', 'wide', 'round_', 'brow', 'frown', 'squint', 'press', 'gy', 'gx', 'gaze' ) } ); acs = [ o0, dict( o0, smile=.8, squint=.3, jaw=.12 ), dict( o0, jaw=.7, brow=1. ), dict( o0, frown=.9, press=.6 ) ]; fr = {}
		for p in parts:
			if p.get( 'rig' ): continue
			X = np.array( [ up( p[ 'mime' ]( o ) ) if 'mime' in p else p[ 'P' ] for o in acs ] ); Y = np.array( [ smooth( x[ :len( open0 ) ], dup[ p[ 'F' ] ] )[ dup ] for x in X ] ) if p[ 'name' ] == 'skin' else np.array( [ p[ 'N' ] if p[ 'N' ] is not None else smooth( x, p[ 'F' ] ) for x in X ] ); fr[ p[ 'name' ] ] = ( X, Y )
		return dict( spec=sp, parts=parts, bones=bones, eye=eye, rest=[ m.J[ b_ ] for b_ in carry ], clips=dict( still=dict( fr=fr, v=0., loop=False, fps=1., T=4, an=anchors( { b_: np.tile( np.eye( 4 ), ( 4, 1, 1 ) ) for b_ in carry } ) ) ) )
	sk = Z( TONES[ sp[ 'tone' ] ] ); gl = sp.get( 'gloves' )
	for pose, tag in ( ( 'run', 'handA' ), ( 'phone', 'handB' ) ):  # the right hand has a second shape for holding a telephone
		P, N, F, hc = hand( pose, sex, 1.8, .08 if gl else 0 ); q, f = simple( P, F, 1300 ); j = closest( P, q ); q, n = P[ j ], N[ j ]; d0 = np.array( ( np.sin( np.radians( APOSE ) ), -np.cos( np.radians( APOSE ) ), 0 ) ); p0 = np.array( ( -np.cos( np.radians( APOSE ) ), -np.sin( np.radians( APOSE ) ), 0 ) ); B3 = np.stack( [ p0, d0, ( 0, 0, 1. ) ], 0 )
		for a, e in ( ( 'l', 1 ), ( 'r', -1 ) ):
			if tag == 'handB' and a == 'l': continue
			X = ( q * k / 1000 ) @ B3; nn = n @ B3; X = X * ( e, 1, 1 ) + m.J[ a + 'hand' ]; nn = nn * ( e, 1, 1 ); w = ss( -34, 4, q[ :, 1 ] ); t = X[ f ]; ff = f[ :, ::-1 ] if ( np.cross( t[ :, 1 ] - t[ :, 0 ], t[ :, 2 ] - t[ :, 0 ] ) * nn[ f[ :, 0 ] ] ).sum() < 0 else f; tip = np.clip( ( q[ :, 1 ] - 100 ) / 60, 0, 1 )[ :, None ]; cl = sk * ( 1 - tip * ( .02, .16, .16 ) ) if gl is None else Z( gl ); add( tag + a, 'skinplain' if gl is None else 'knit', X, ff, q[ :, 1:3 ] / 1000, np.sqrt( np.clip( np.broadcast_to( cl, ( len( X ), 3 ) ), 0, 1 ) ) ** 2, W_( len( X ), **{ a + 'hand': w + 1e-6, a + 'fore': 1 - w } ), nn )
	p3 = lambda P: ( P * k ) @ B3 * ( -1, 1, 1 ) + m.J[ 'rhand' ]; bx = np.array( [ ( x, y, z ) for x in ( 0, 1 ) for y in ( 0, 1 ) for z in ( 0, 1 ) ], float ); K = Clay(); K.box( ( .032, .118, .012 ), ( .0042, .074, .036 ), .0038 )  # the telephone lies in the fingers
	P, N, F = K.mesh( ( .02, .03, -.04 ), ( .05, .21, .06 ), .0026 ); q, f = simple( P, F, 260 ); add( 'phone', 'plastic', p3( q ), f, q[ :, 1: ], ( .012, .012, .014 ), W_( len( q ), rhand=1. ) ); sc = np.array( [ ( .0366, .118 + a * .070, .012 + b * .033 ) for a, b in ( ( -1, -1 ), ( 1, -1 ), ( 1, 1 ), ( -1, 1 ) ) ] ); X = p3( sc ); f = np.array( [ ( 0, 1, 2 ), ( 0, 2, 3 ) ] ); nr = ( np.array( ( 1., 0, 0 ) ) @ B3 ) * ( -1, 1, 1 ); t = np.cross( X[ 1 ] - X[ 0 ], X[ 2 ] - X[ 0 ] ) @ nr; add( 'lit', 'phonescreen', X, f if t > 0 else f[ :, ::-1 ], np.array( [ ( 0, 1 ), ( 0, 0 ), ( 1, 0 ), ( 1, 1 ) ], float ), 1., W_( 4, rhand=1. ), np.broadcast_to( nr, ( 4, 3 ) ) )
	sh, scol, sole = sp.get( 'shoes', ( 'run', ( .05, .05, .06 ), ( .55, .54, .5 ) ) )
	for nm, P, uv, F in shoe( sh, sex, k if sex == 'm' else k * 1.03 ):
		for a, e in ( ( 'l', 1 ), ( 'r', -1 ) ): X = P * ( e, 1, 1 ) + ( m.J[ a + 'foot' ][ 0 ], 0, m.J[ a + 'foot' ][ 2 ] ); w = ss( m.J[ a + 'toe' ][ 2 ] - .035, m.J[ a + 'toe' ][ 2 ] + .02, X[ :, 2 ] ); add( nm + a, { 'sole': 'rubber', 'upper': sp.get( 'shoemat', 'leather' ), 'lace': 'cotton' }[ nm ], X, F if e > 0 else F[ :, ::-1 ], uv, { 'sole': sole, 'upper': scol, 'lace': np.clip( Z( scol ) * 3 + .12, 0, .7 ) }[ nm ], W_( len( X ), **{ a + 'foot': 1 - w + 1e-6, a + 'toe': w } ) )
	if sp.get( 'scarf' ):  # two turns round the neck and an end hanging down
		r_ = np.random.default_rng( sd + 3 ); t = np.linspace( 0, 2 * np.pi * 2.0, 60 ); rx = ( .092 + .010 * np.sin( t * .5 ) ) * k; pth = np.stack( [ rx * np.sin( t ), m.J[ 'neck' ][ 1 ] + ( .030 + .022 * np.sin( t * .5 ) + .012 * np.sin( t + 1 ) ) * k, .012 * k + rx * np.cos( t ) * 1.02 ], 1 ); X, uu, F_ = rope( pth, .031 * k * ( 1 + .05 * np.sin( np.arange( len( pth ) ) * .83 ) + .04 * np.sin( np.arange( len( pth ) ) * 1.31 ) ) * np.concatenate( [ [ .5 ], np.ones( len( pth ) - 2 ), [ .5 ] ] ), 11 ); c0 = np.repeat( pth, 11, 0 ); X = c0 + ( X - c0 ) * ( 1, .85, 1 ); X += .0022 * np.sin( np.arange( len( X ) ) * 2.4 )[ :, None ] * norm( X - c0 ); y = ss( .02, .10, X[ :, 1 ] - m.J[ 'neck' ][ 1 ] ); add( 'scarf', 'knit', X, F_, uu, sp[ 'scarf' ], W_( len( X ), chest=1 - .6 * y, neck=.6 * y + 1e-6 ) )
	if sp.get( 'pack' ):  # rucksack
		K = Clay(); K.k = .02; cy = m.J[ 'chest' ][ 1 ] - .02 * k; cz = -.255 * k; K.box( ( 0, cy, cz ), ( .145 * k, .215 * k, .072 * k ), .055, k=0 ).box( ( 0, cy - .07 * k, cz - .075 * k ), ( .115 * k, .115 * k, .030 * k ), .028, k=.012 ).bend( ( -.03, cy + .20 * k, cz + .05 ), ( 0, cy + .275 * k, cz + .04 ), ( .03, cy + .20 * k, cz + .05 ), .007, .008, .007, k=.004 ); P, N, F = K.mesh( ( -.2, cy - .3, cz - .16 ), ( .2, cy + .34, cz + .12 ), .008 ); q, f = simple( P, F, 1500 ); j = closest( P, q ); add( 'pack', 'cordura', P[ j ], f, np.stack( [ P[ j ][ :, 0 ] + P[ j ][ :, 2 ], P[ j ][ :, 1 ] ], 1 ), sp[ 'pack' ], W_( len( q ), chest=1. ), N[ j ] )
	# clothes
	kind, col, mat = sp[ 'top' ]; g = ( 1.02 if sex == 'm' else .94 ) * m.bulk ** .5 + .02 * sp.get( 'belly', 0 ); hc = .014; hood = kind in ( 'hoodie', 'parka' )
	cut = dict( hoodie=dict( girth=g + .18, length=.72, sleeve=.675, slw=.46, cuff=.30, off=.008, rib=.20, ribc=.32 ), parka=dict( girth=g + .23, length=.84, sleeve=.645, slw=.50, cuff=.30, off=.018, ribc=.18 ), puffer=dict( girth=g + .27, length=.70, sleeve=.66, slw=.54, cuff=.32, off=.026, rib=.16, ribc=.26, collar=.07 ), jacket=dict( girth=g + .20, length=.70, sleeve=.655, slw=.46, cuff=.30, off=.012, collar=.055 ), coat=dict( girth=g + .24, length=1.04, sleeve=.66, slw=.49, cuff=.32, hem=g + .36, off=.016, collar=.07, open_=.42 ) )[ kind ]; dens, kb = dict( hoodie=( .34, .05 ), parka=( .42, .12 ), puffer=( .30, .30 ), jacket=( .42, .15 ), coat=( .55, .22 ) )[ kind ]
	hip = ( 1.02 if sex == 'm' else 1.06 ) * m.bulk ** .5; low = dict( jeans=dict( hip=hip + .05, knee=.43, hemw=.37, off=.004 ), slim=dict( hip=hip, knee=.375, hemw=.30, off=.003 ), wide=dict( hip=hip + .08, knee=.50, hemw=.46, off=.006 ) )[ sp[ 'legs' ][ 0 ] ]; b = Worn( m, trousers( m, h=.016, **low ), dens=.40, kb=.06, pins=waistband( m ) ); a = Worn( m, upper( m, hood=hood, h=hc if kind != 'coat' else .016, **cut ), dens=dens, kb=kb, drag=.8 ); log( f'  sewn { time.time() - t0:.1f} s' )
	cl = clips( m, sp ); cl = { n: v for n, v in cl.items() if only is None or n in only }; out = {}; hem = a.rest[ :, 1 ].min(); keep = b.rest[ b.Fw ][ :, :, 1 ].max( 1 ) < hem + ( .11 if kind != 'coat' else .30 ); Fb = b.Fw[ keep ]; ub = np.zeros( ( len( b.rest ), 2 ) ); ub[ b.id ] = b.c.uv; ua = np.zeros( ( len( a.rest ), 2 ) ); ua[ a.id ] = a.c.uv
	if sp.get( 'pack' ):  # the sack lies on the back of the coat, the straps on its shoulders
		pk = parts[ -1 ]; assert pk[ 'name' ] == 'pack'; lo_, hi_ = pk[ 'P' ].min( 0 ), pk[ 'P' ].max( 0 ); q = ( abs( a.rest[ :, 0 ] ) < .10 * k ) & ( a.rest[ :, 1 ] > lo_[ 1 ] + .05 ) & ( a.rest[ :, 1 ] < hi_[ 1 ] - .10 ) & ( a.rest[ :, 2 ] < 0 ); zb = np.percentile( a.rest[ q, 2 ], 12 ); pk[ 'P' ] = pk[ 'P' ] + ( 0, 0, zb - hi_[ 2 ] + .006 ); packf = ( zb + .004, lo_[ 1 ], hi_[ 1 ] - .055 * k )
		sy = m.J[ 'larm' ][ 1 ]
		for e in ( 1, -1 ):
			pt = spline( np.array( [ ( e * .070 * k, sy + .02, zb - .018 ), ( e * .078 * k, sy + .085, zb + .03 ), ( e * .090 * k, sy + .125, -.045 ), ( e * .098 * k, sy + .12, .03 ), ( e * .108 * k, sy + .02, .20 ), ( e * .122 * k, sy - .12, .24 ), ( e * .175 * k, sy - .235, .13 ), ( e * .215 * k, sy - .275, 0 ), ( e * .165 * k, sy - .28, zb + .04 ), ( e * .105 * k, sy - .28, zb - .02 ) ] ), 44 ); ax_ = np.stack( [ pt[ :, 0 ] * .55, np.minimum( pt[ :, 1 ], sy - .02 ), np.full( len( pt ), -.02 ) ], 1 ); hit, hw_, on = onto( a.rest, a.Fw, pt, ax_ ); on[ :2 ] = on[ -2: ] = False
			w5 = np.linspace( -1, 1, 5 ); n_ = len( pt ); top_ = np.arange( n_ * 5 ).reshape( n_, 5 ); f_ = np.concatenate( [ np.stack( [ top_[ :-1, :-1 ], top_[ 1:, :-1 ], top_[ :-1, 1: ] ], -1 ).reshape( -1, 3 ), np.stack( [ top_[ :-1, 1: ], top_[ 1:, :-1 ], top_[ 1:, 1: ] ], -1 ).reshape( -1, 3 ) ] ); uu = np.stack( [ np.tile( w5 * .024, n_ ), np.repeat( np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( pt, axis=0 ), axis=1 ) ) ] ), 5 ) ], 1 ); add( f'strap{ e }', 'webbing', np.repeat( pt, 5, 0 ), f_, uu, Z( sp[ 'pack' ] ) * .8, W_( n_ * 5, chest=1. ), ride=( pt, hit, hw_, on, e, w5 ) )
	def split( s, sel=None ): F0 = s.c.F if sel is None else s.c.F[ sel ]; u, f = np.unique( F0, return_inverse=True ); return u, f.reshape( F0.shape )
	ia, fa = split( a ); ib, fb = split( b, keep ); add( 'top', mat, a.rest[ a.id[ ia ] ], fa, a.c.uv[ ia ], col, cloth=0 ); add( 'legs', sp[ 'legs' ][ 2 ], b.rest[ b.id[ ib ] ], fb, b.c.uv[ ib ], sp[ 'legs' ][ 1 ], cloth=1 ); res = {}; trim = trims( m, a, kind, col, sp )
	if sp.get( 'scarf' ):  # both ends lie on the chest, fringe at the bottom
		ny = m.J[ 'neck' ][ 1 ]
		for z, ( x0, x1, ln, n_ ) in enumerate( ( ( -.012, -.050, .40, 40 ), ( .026, .046, .27, 30 ) ) ):
			u = np.linspace( 0, 1, n_ ); pt = np.stack( [ ( x0 + ( x1 - x0 ) * u + .006 * np.sin( u * 7 + sd ) ) * k, ny + ( .022 - ln * u ) * k, np.where( u < .08, .105 * k, .30 ) ], 1 ); hit, hw_, on = onto( a.rest, a.Fw, pt, np.stack( [ pt[ :, 0 ], pt[ :, 1 ], np.full( n_, -.02 ) ], 1 ) ); on &= u >= .08; pt[ ~on, 2 ] = .105 * k
			cn = 17; w5 = np.linspace( -1, 1, cn ); g_ = np.arange( n_ * cn ).reshape( n_, cn ); keep_ = np.ones( ( n_ - 1, cn - 1 ), bool ); keep_[ -4:, 1::2 ] = False; A_, B__, C_, D_ = g_[ :-1, :-1 ][ keep_ ], g_[ :-1, 1: ][ keep_ ], g_[ 1:, :-1 ][ keep_ ], g_[ 1:, 1: ][ keep_ ]; f_ = np.concatenate( [ np.stack( [ A_, C_, B__ ], 1 ), np.stack( [ B__, C_, D_ ], 1 ) ] ); uu = np.stack( [ np.tile( w5 * .038, n_ ), np.repeat( u * ln, cn ) ], 1 )
			th = .0115 * ( 1 - w5 ** 6 ) + .0022 * np.sin( w5 * 7 + z ) - .002; add( f'scarf_end{ z }', 'knit', np.repeat( pt, cn, 0 ), f_, uu, sp[ 'scarf' ], W_( n_ * cn, chest=1. ), ride=( pt, hit, hw_, on, 1, w5, .036, th + .008 * ( z == 0 ), .85 ) )
	for nm, mt, cc, B_n, uvv, F_ in trim: add( nm, mt, np.zeros( ( len( uvv ), 3 ) ), F_, uvv, cc, bind=B_n )
	for n, ( M, G, root, v, loop, step ) in cl.items():
		T = len( root ); A, B_ = ( eased( s, ( move if loop else once )( s, G, root, v ) ) for s in ( a, b ) ); nb = np.array( [ smooth( B_[ f ], b.Fw ) for f in range( T ) ] ); lowv = np.flatnonzero( a.rest[ :, 1 ] < m.J[ 'lthigh' ][ 1 ] + .16 * k )
		for f in range( T ):
			d, j = cKDTree( B_[ f ] ).query( A[ f, lowv ], k=4 ); w = 1 / ( d + 1e-3 ); w /= w.sum( 1, keepdims=True ); p = ( B_[ f ][ j ] * w[ :, :, None ] ).sum( 1 ); nn = norm( ( nb[ f ][ j ] * w[ :, :, None ] ).sum( 1 ) ); s = ( ( A[ f, lowv ] - p ) * nn ).sum( 1 ); near = d[ :, 0 ] < .06; A[ f, lowv ] += nn * ( np.clip( .009 - s, 0, .05 ) * near )[ :, None ]
		if sp.get( 'pack' ):  # the sack presses the cloth flat
			Rc, tc = M[ 'chest' ][ :, :3, :3 ], M[ 'chest' ][ :, :3, 3 ]; Lc = np.einsum( 'tji,tnj->tni', Rc, A - tc[ :, None ] ); u_ = ( 1 - ss( .115 * k, .15 * k, abs( Lc[ :, :, 0 ] ) ) ) * ss( packf[ 1 ] - .02, packf[ 1 ] + .03, Lc[ :, :, 1 ] ) * ( 1 - ss( packf[ 2 ] - .02, packf[ 2 ] + .03, Lc[ :, :, 1 ] ) ); Lc[ :, :, 2 ] += np.clip( packf[ 0 ] + .004 - Lc[ :, :, 2 ], 0, .08 ) * u_; A = np.einsum( 'tij,tnj->tni', Rc, Lc ) + tc[ :, None ]
		Na = np.array( [ smooth( A[ f ], a.Fw ) for f in range( T ) ] )
		if kind == 'puffer': bf = abs( np.sin( np.pi * ua[ :, 1 ] / .068 ) ) ** .55; A = A + Na * ( bf * .015 - .004 )[ None, :, None ]; Na = np.array( [ smooth( A[ f ], a.Fw ) for f in range( T ) ] )
		fr = {}
		for p in parts:
			if p.get( 'rig' ): continue
			if 'bind' in p: I_, w_, of_ = p[ 'bind' ]; X = ( A[ :, I_ ] * w_[ None, :, :, None ] ).sum( 2 ); Y = norm( ( Na[ :, I_ ] * w_[ None, :, :, None ] ).sum( 2 ) ); X = X + Y * of_[ None, :, None ]; Y = np.array( [ smooth( x, p[ 'F' ] ) for x in X ] ); q_ = ( Y * Na[ :, I_[ :, 0 ] ] ).sum(); p[ 'F' ] = p[ 'F' ][ :, ::-1 ] if q_ < 0 else p[ 'F' ]; Y = Y * np.sign( q_ ); fr[ p[ 'name' ] ] = ( X[ ::step ], Y[ ::step ] ); continue
			if 'ride' in p: fr[ p[ 'name' ] ] = tuple( x[ ::step ] for x in ride( p, A, Na, a, M[ 'chest' ], k ) ); continue
			if 'cloth' in p: X = ( A, B_ )[ p[ 'cloth' ] ]; Y = ( Na, nb )[ p[ 'cloth' ] ]; ix = ( a.id[ ia ], b.id[ ib ] )[ p[ 'cloth' ] ]; fr[ p[ 'name' ] ] = ( X[ :, ix ][ ::step ], Y[ :, ix ][ ::step ] ); continue
			if 'mime' in p:
				ac = acts( n, T, FPS, sd, loop ); Pt = np.array( [ up( p[ 'mime' ]( dict( { c_: v_[ f ] for c_, v_ in ac.items() }, gaze=ac[ 'gy' ][ f ] ) ) ) for f in range( 0, T, step ) ] ); Ms = { b_: M[ b_ ][ ::step ] for b_ in bones }; X = moved( Ms, Pt, p[ 'W' ], bones )
				if p[ 'name' ] == 'skin': X = under( X, p[ 'P' ], A[ ::step ], Na[ ::step ], m.J[ 'neck' ][ 1 ] + .075 * k ); g_ = p[ 'F' ]; m_ = dup[ g_ ]; Y = np.array( [ smooth( x[ :len( open0 ) ], m_ )[ dup ] for x in X ] )
				else: Y = moved( { b_: np.concatenate( [ Ms[ b_ ][ :, :3, :3 ], np.zeros( ( len( X ), 3, 1 ) ) ], 2 ) for b_ in bones }, p[ 'N' ], p[ 'W' ], bones )
				fr[ p[ 'name' ] ] = ( X, norm( Y ) ); continue
			X = moved( M, p[ 'P' ], p[ 'W' ], bones ); N0 = p[ 'N' ] if p[ 'N' ] is not None else smooth( p[ 'P' ], p[ 'F' ] ); p[ 'N' ] = N0; Y = moved( { b_: np.concatenate( [ M[ b_ ][ :, :3, :3 ], np.zeros( ( T, 3, 1 ) ) ], 2 ) for b_ in bones }, N0, p[ 'W' ], bones )
			if p.get( 'lag' ) is not None and p[ 'lag' ].max() > 0:  # long hair comes after the head
				lag = p[ 'lag' ]; X2 = X.copy(); x, vel = np.zeros( ( len( lag ), 3 ) ), np.zeros( ( len( lag ), 3 ) )
				for it in range( 2 if loop else 1 ):
					for f in range( T ): acc = ( X[ ( f + 1 ) % T if loop else min( f + 1, T - 1 ) ] - 2 * X[ f ] + X[ f - 1 if loop else max( f - 1, 0 ) ] ) * 900; acc = np.clip( acc, -40, 40 ); vel += ( -acc * .55 - x * 190 - vel * 9 ) / 30; x += vel / 30; X2[ f ] = X[ f ] + np.clip( x, -.09, .09 ) * ( lag ** 1.6 )[ :, None ] + np.array( ( 0, .25, -1. ) ) * ( min( v, 5. ) * .016 * lag ** 1.4 )[ :, None ]
				X = X2
			ph_on = n in ( 'react', 'film' )
			if p[ 'name' ] in ( 'phone', 'lit', 'handBr' ) and not ph_on: X = X * 0 + root[ :, None ]
			if p[ 'name' ] == 'handAr' and ph_on: X = X * 0 + root[ :, None ]
			if kind in ( 'puffer', 'coat', 'parka' ) and p[ 'name' ][ :5 ] in ( 'handA', 'handB' ) and n in ( 'react', 'chat' ):  # what is in a pocket is not seen
				a_ = p[ 'name' ][ -1 ]; hp_ = np.einsum( 'tij,j->ti', M[ a_ + 'hand' ][ :, :3, :3 ], m.J[ a_ + 'hand' ] ) + M[ a_ + 'hand' ][ :, :3, 3 ]; pk_ = np.einsum( 'tij,j->ti', M[ 'chest' ][ :, :3, :3 ], np.array( ( ( 1 if a_ == 'l' else -1 ) * .150, -.335, .080 ) ) * k + m.J[ 'chest' ] ) + M[ 'chest' ][ :, :3, 3 ]; in_ = np.linalg.norm( hp_ - pk_, axis=1 ) < .035; X[ in_ ] = hp_[ in_ ][ :, None ]
			if p[ 'name' ] == 'lit' and n == 'react': X[ np.arange( T ) / FPS < m.phone_react - .9 ] = root[ 0 ]
			fr[ p[ 'name' ] ] = ( X[ ::step ], norm( Y[ ::step ] ) )
		res[ n ] = dict( an=anchors( M, v, FPS, loop )[ ::step ], fr=fr, v=v, loop=loop, fps=FPS / step, T=len( root[ ::step ] ) ); log( f'  { n }: { T } frames, { v:.2f} m/s, { time.time() - t0:.1f} s' )
	return dict( spec=sp, parts=parts, clips=res, bones=bones, eye=eye, rest=[ m.J[ b_ ] for b_ in carry ] )
def onto( P, F, S, C ):  # from the points S towards C: where the line first meets the cloth
	t = P[ F ]; hit, w, ok = np.zeros( ( len( S ), 3 ), int ), np.zeros( ( len( S ), 3 ) ), np.zeros( len( S ), bool )
	for i, ( o, c ) in enumerate( zip( S, C ) ):
		d = c - o; e1, e2 = t[ :, 1 ] - t[ :, 0 ], t[ :, 2 ] - t[ :, 0 ]; h = np.cross( d, e2 ); a = ( e1 * h ).sum( 1 ); a = np.where( abs( a ) < 1e-12, 1e-12, a ); s = o - t[ :, 0 ]; u = ( s * h ).sum( 1 ) / a; q = np.cross( s, e1 ); v = ( q @ d ) / a; r = ( e2 * q ).sum( 1 ) / a; g = ( u >= -1e-6 ) & ( v >= -1e-6 ) & ( u + v <= 1 + 1e-6 ) & ( r > 0 ) & ( r < 1 )
		if g.any(): j = np.flatnonzero( g )[ r[ g ].argmin() ]; hit[ i ] = F[ j ]; w[ i ] = 1 - u[ j ] - v[ j ], u[ j ], v[ j ]; ok[ i ] = True
	return hit, w, ok
def ride( p, A, Na, a, Mc, k ):  # a strap or the end of a scarf: it lies on the cloth as the cloth lies in every single frame, its ends are held
	pt, hit, hw_, on, e, w5, hw, th, sm = ( p[ 'ride' ] + ( .022, np.array( ( -.002, .0045, .006, .0045, -.002 ) ), .6 ) )[ :9 ]; T, n, c = len( A ), len( pt ), len( w5 ); held = np.einsum( 'tij,nj->tni', Mc[ :, :3, :3 ], pt ) + Mc[ :, None, :3, 3 ]; C = np.where( on[ None, :, None ], ( A[ :, hit ] * hw_[ None, :, :, None ] ).sum( 2 ), held ); N = np.where( on[ None, :, None ], ( Na[ :, hit ] * hw_[ None, :, :, None ] ).sum( 2 ), 0 )
	good = np.flatnonzero( on )
	for i in np.flatnonzero( ~on ): j = good[ abs( good - i ).argmin() ]; N[ :, i ] = N[ :, j ]
	for _ in range( 10 ): C[ :, 1:-1 ] = C[ :, 1:-1 ] * ( 1 - sm ) + .5 * sm * ( C[ :, 2: ] + C[ :, :-2 ] ); N[ :, 1:-1 ] = N[ :, 1:-1 ] * .4 + .3 * ( N[ :, 2: ] + N[ :, :-2 ] )
	N = norm( N ); t = norm( np.gradient( C, axis=1 ) ); s = norm( np.cross( t, N ) ); N = norm( np.cross( s, t ) ); X = C[ :, :, None ] + s[ :, :, None ] * ( w5 * hw * k )[ None, None, :, None ] + N[ :, :, None ] * th[ None, None, :, None ]; lay_ = np.maximum( th, -.001 )
	for f in range( T ):  # the cloth never comes through it
		x = X[ f ].reshape( -1, 3 ); d, j = cKDTree( A[ f ] ).query( x, k=3 ); h = ( ( x[ :, None ] - A[ f ][ j ] ) * Na[ f ][ j ] ).sum( 2 ).min( 1 ); up_ = np.where( d[ :, 0 ] < .04, np.clip( np.tile( lay_, n ) - h, 0, .02 ), 0 ).reshape( n, c ); up_ = np.maximum( up_, up_.max( 1, keepdims=True ) * .8 )
		for _ in range( 3 ): up_[ 1:-1 ] = np.maximum( up_[ 1:-1 ], .5 * ( up_[ 2: ] + up_[ :-2 ] ) )
		X[ f ] += N[ f ][ :, None ] * up_[ :, :, None ]
	X = X.reshape( T, -1, 3 ); Y = np.array( [ smooth( x, p[ 'F' ] ) for x in X ] )
	if ( Y * np.repeat( N, c, 1 ) ).sum() < 0: p[ 'F' ] = p[ 'F' ][ :, ::-1 ]; Y = -Y
	return X, Y
def under( X, P, A, Na, top ):  # skin of the throat gives way under the collar
	q = np.flatnonzero( P[ :, 1 ] < top ); w = 1 - ssm( top - .03, top, P[ q, 1 ] )
	for f in range( len( X ) ):
		for _ in range( 2 ): d, j = cKDTree( A[ f ] ).query( X[ f, q ], k=3 ); s = ( ( X[ f, q ][ :, None ] - A[ f ][ j ] ) * Na[ f ][ j ] ).sum( 2 ); s_ = s.max( 1 ); X[ f, q ] -= Na[ f ][ j[ :, 0 ] ] * ( np.clip( s_ + .006, 0, .05 ) * ( d[ :, 0 ] < .055 ) * w )[ :, None ]
	return X
def trims( m, a, kind, col, sp ):  # zip, pockets, buttons, straps: laid on the cloth and carried by its triangles
	c, k, o = a.c, m.S, []; col = Z( col )
	def lay( panel, P, off ):  # points on the pattern -> three cloth points each with shares
		j = c.names.index( panel ); f = c.F[ c.pan[ c.F[ :, 0 ] ] == j ]; t = c.uv[ f ]; P = np.asarray( P, float ); d, q = cKDTree( t.mean( 1 ) ).query( P, k=8 ); bi = np.zeros( ( len( P ), 3 ), int ); bw = np.zeros( ( len( P ), 3 ) ); best = np.full( len( P ), -9. )
		for z in range( 8 ): T = t[ q[ :, z ] ]; v0, v1, v2 = T[ :, 1 ] - T[ :, 0 ], T[ :, 2 ] - T[ :, 0 ], P - T[ :, 0 ]; dn = v0[ :, 0 ] * v1[ :, 1 ] - v1[ :, 0 ] * v0[ :, 1 ]; u = ( v2[ :, 0 ] * v1[ :, 1 ] - v1[ :, 0 ] * v2[ :, 1 ] ) / dn; v = ( v0[ :, 0 ] * v2[ :, 1 ] - v2[ :, 0 ] * v0[ :, 1 ] ) / dn; w = np.stack( [ 1 - u - v, u, v ], 1 ); mi = w.min( 1 ); b = mi > best; best[ b ] = mi[ b ]; bi[ b ] = a.id[ f[ q[ b, z ] ] ]; bw[ b ] = w[ b ]
		return bi, np.clip( bw, -1.5, 2.5 ), np.broadcast_to( np.asarray( off, float ), ( len( P ), ) )
	def grid( n, w ): g = np.arange( n * w ).reshape( n, w ); A, B_, C_, D_ = ( x.ravel() for x in ( g[ :-1, :-1 ], g[ :-1, 1: ], g[ 1:, :-1 ], g[ 1:, 1: ] ) ); return np.concatenate( [ np.stack( [ A, C_, B_ ], 1 ), np.stack( [ B_, C_, D_ ], 1 ) ] )
	def sheet( panel, x0, x1, y0, y1, h, nx=6, ny=7, name='pocket', mat=None, cc=None ):  # a sewn on patch with turned edges
		u, v = np.meshgrid( np.linspace( 0, 1, nx ), np.linspace( 0, 1, ny ) ); u, v = u.ravel(), v.ravel(); ed = np.minimum( np.minimum( u, 1 - u ), np.minimum( v, 1 - v ) ) < 1e-6; P = np.stack( [ x0 + ( x1 - x0 ) * u, y0 + ( y1 - y0 ) * v ], 1 ); o.append( ( name + panel + str( len( o ) ), mat or sp[ 'top' ][ 2 ], col * .97 if cc is None else cc, lay( panel, P, np.where( ed, .0008, h ) ), P + ( .33, .2 ), grid( ny, nx ) ) )
	L = c.uv[ c.pan == c.names.index( 'fl' ) ][ :, 1 ].max(); fd = .070 * k
	if kind in ( 'parka', 'puffer', 'jacket' ):
		y = np.linspace( fd + .012, L - .012, 46 ); dark = np.clip( col * .55 + .004, 0, 1 )
		if kind != 'puffer': sheet( 'fl', .001, .030, fd + .01, L - .01, .0045, 4, 40, 'fly' )
		else: o.append( ( 'zip', 'metalgrey', Z( ( .30, .30, .32 ) ), lay( 'fl', np.stack( [ np.tile( ( .0, .0065 ), 46 ), np.repeat( y, 2 ) ], 1 ), .0085 ), np.stack( [ np.tile( ( .0, .0055 ), 46 ), np.repeat( y, 2 ) ], 1 ), grid( 46, 2 ) ) )
	if kind in ( 'parka', 'jacket', 'coat' ):
		yp = ( .53 if kind != 'coat' else .60 ) * k
		for q, e in ( ( 'fl', 1 ), ( 'fr', -1 ) ):
			if kind != 'coat': sheet( q, e * .075, e * .225, yp, yp + .17 * k, .006 ); sheet( q, e * .072, e * .228, yp - .012, yp + .045, .010, 6, 4, 'flap' )
			else: sheet( q, e * .085, e * .235, yp, yp + .052, .006, 6, 4, 'flap' )
			if kind == 'parka': sheet( q, e * .075, e * .185, .27 * k, .315 * k, .007, 5, 4, 'flap' )
	if kind == 'coat':
		for i in range( 5 ):
			t = np.linspace( 0, 2 * np.pi, 13 )[ :-1 ]; y = fd + .06 + i * .105 * k; P = np.concatenate( [ [ ( .012, y ) ], np.stack( [ .012 + .009 * np.cos( t ), y + .009 * np.sin( t ) ], 1 ), np.stack( [ .012 + .0125 * np.cos( t ), y + .0125 * np.sin( t ) ], 1 ) ] ); f = [ ( 0, 1 + z, 1 + ( z + 1 ) % 12 ) for z in range( 12 ) ] + [ w for z in range( 12 ) for w in ( ( 1 + z, 13 + z, 13 + ( z + 1 ) % 12 ), ( 1 + z, 13 + ( z + 1 ) % 12, 1 + ( z + 1 ) % 12 ) ) ]; o.append( ( f'button{ i }', 'plastic', Z( ( .03, .022, .018 ) ), lay( 'fl', P, np.concatenate( [ [ .0065 ], np.full( 12, .0078 ), np.full( 12, .003 ) ] ) ), P, np.array( f ) ) )
		sheet( 'fl', -.004, .055, fd + .012, L - .012, .004, 5, 46, 'fly' )
	def band( panel, edge, inn, w, h, name='seam', mat=None, cc=None, end=None ):  # a strip along one edge of a piece: stitched seam, hem, cuff
		ix = c.E[ panel + '.' + edge ]; L_ = c.uv[ ix ]; i0 = c.n - 1; mid = c.uv[ c.pan == c.names.index( panel ) ].mean( 0 ); tg = norm( np.gradient( L_, axis=0 ) ); nn = np.stack( [ -tg[ :, 1 ], tg[ :, 0 ] ], 1 ); nn = nn * np.sign( ( ( mid - L_ ) * nn ).sum() ); u = np.array( ( inn, inn + w * .22, inn + w * .78, inn + w ) ); hh = np.array( ( .0004, h, h, .0004 ) ); P = ( L_[ :, None ] + nn[ :, None ] * u[ None, :, None ] ).reshape( -1, 2 ); s_ = np.concatenate( [ [ 0 ], np.cumsum( np.linalg.norm( np.diff( L_, axis=0 ), axis=1 ) ) ] ); o.append( ( name + panel + str( len( o ) ), mat or sp[ 'top' ][ 2 ], col * .93 if cc is None else cc, lay( panel, P, np.tile( hh, len( L_ ) ) ), np.stack( [ np.repeat( s_, 4 ), np.tile( u, len( L_ ) ) ], 1 ) + ( .11, .37 ), grid( len( L_ ), 4 ) ) )
	soft_ = kind in ( 'hoodie', 'puffer' )
	for q in 'lr':
		band( 'f' + q, 'ar', .001, .007, .0022 ); band( 'f' + q, 'sh', .001, .007, .0022 ); band( 'back', 'ar' + q, .001, .007, .0022 ); band( 's' + q, 'uf', .001, .006, .0018 )
		if soft_: band( 's' + q, 'cuff', .001, .052, .0030, 'seam', 'knit' ); band( 'f' + q, 'hem', .001, .052, .0030, 'seam', 'knit' )
		else: band( 's' + q, 'cuff', .001, .026, .0026 ); band( 'f' + q, 'hem', .001, .026, .0026 )
	band( 'back', 'hem', .001, .052 if soft_ else .026, .0030, 'seam', 'knit' if soft_ else None )
	if kind == 'hoodie':
		for q, e in ( ( 'fl', 1 ), ( 'fr', -1 ) ): sheet( q, e * .030, e * .0355, fd + .006, fd + ( .150 if e > 0 else .128 ) * k, .0050, 4, 14, 'cord', 'cotton', np.clip( col * 2.6 + .05, 0, .8 ) )
	if kind == 'hoodie': sheet( 'fl', .004, .150, .44 * k, .62 * k, .004, 6, 7, 'pouch' ); sheet( 'fr', -.004, -.150, .44 * k, .62 * k, .004, 6, 7, 'pouch' )
	return o
def once( s, G, root, v=0. ):  # a garment through a movement that does not repeat
	m = s.m; T = len( root ); a = ease_in( m, G, root ); L = m.place( dict( G ), root ); hold = { n: np.repeat( L[ n ][ :1 ], 20, 0 ) for n in m.names }; pre = { n: np.concatenate( [ a[ n ], hold[ n ] ] ) for n in m.names }; X, V_ = s.go( s.X, s.V, pre, len( pre[ 'head' ] ), out=False, leash=True, sub=18 ); return s.go( X, V_, L, T, leash=True, sub=18 )[ 2 ].astype( float )
def show( q, clip, f, eye, at, fov=24, w=360, h=520, spp=20, sun=( .5, .9, .7 ), se=3.6 ):
	th = []
	for p in q[ 'parts' ]:
		if p[ 'name' ] not in q[ 'clips' ][ clip ][ 'fr' ]: continue
		X, Y = q[ 'clips' ][ clip ][ 'fr' ][ p[ 'name' ] ]; X, Y = X[ f ], Y[ f ]; C = p[ 'C' ]; ro = np.full( len( X ), .8 )
		if p[ 'mat' ] == 'face': t = take( p[ 'tex' ], p[ 'uv' ] % 1 ); C, ro = t[ :, :3 ], t[ :, 3 ]
		if p[ 'mat' ] == 'eye': ro[ : ] = .12
		th.append( tri( X, p[ 'F' ], C, ro, Y ) )
	return look( th, eye, at, fov, w, h, spp, sun=sun, se=se )
CAST = dict(
	brandt=dict( sex='m', seed=61, H=1.78, bulk=.98, age=.6, tone='light', hair=( .075, .060, .048 ), beard=.7, iris=( .07, .09, .10 ), style='short', top=( 'jacket', ( .085, .10, .115 ), 'cotton' ), legs=( 'jeans', ( .22, .22, .25 ), 'denim' ), shoes=( 'run', ( .07, .07, .08 ), ( .35, .35, .33 ) ), hurt=True ),
	anna=dict( sex='f', seed=8, base='small', H=1.69, tone='fair', hair=( .15, .08, .038 ), iris=( .07, .12, .16 ), style='long', top=( 'coat', ( .36, .22, .115 ), 'knit' ), legs=( 'slim', ( .16, .16, .18 ), 'denim' ), shoes=( 'boot', ( .045, .028, .02 ), ( .04, .035, .03 ) ), fear='strap', scarf=( .46, .42, .36 ) ),
	jonas=dict( sex='m', seed=3, H=1.81, tone='light', hair=( .040, .024, .015 ), beard=.5, style='short', top=( 'hoodie', ( .16, .165, .17 ), 'cotton' ), legs=( 'jeans', ( 1, 1, 1 ), 'denim' ), shoes=( 'run', ( .5, .5, .48 ), ( .6, .59, .56 ) ), fear='back', pack=( .03, .04, .055 ), post='rear' ),
	mara=dict( sex='f', seed=14, H=1.64, tone='olive', hair=( .018, .012, .009 ), iris=( .08, .05, .02 ), style='bob', top=( 'puffer', ( .28, .035, .03 ), 'ripstop' ), legs=( 'jeans', ( .62, .66, .7 ), 'denim' ), shoes=( 'run', ( .55, .54, .52 ), ( .6, .58, .55 ) ), fear='cover', hat=( .42, .38, .30 ), post='front' ),
	kofi=dict( sex='m', seed=21, H=1.84, bulk=1.08, tone='dark', hair=( .008, .007, .006 ), beard=.35, iris=( .05, .025, .012 ), style='crop', top=( 'parka', ( .055, .062, .042 ), 'cordura' ), legs=( 'jeans', ( .30, .30, .33 ), 'denim' ), shoes=( 'boot', ( .16, .085, .035 ), ( .05, .045, .04 ) ), fear='back', hood=False ),
	henrik=dict( sex='m', seed=33, H=1.76, bulk=1.16, belly=.8, age=1., fat=1., tone='fair', hair=( .30, .29, .27 ), beard=.25, iris=( .10, .14, .16 ), style='grey', top=( 'coat', ( .035, .037, .045 ), 'knit' ), legs=( 'wide', ( .05, .05, .055 ), 'cotton' ), shoes=( 'flat', ( .015, .013, .012 ), ( .02, .02, .02 ) ), fear='back', scarf=( .10, .03, .03 ) ),
	lena=dict( sex='f', seed=27, H=1.73, tone='light', hair=( .10, .048, .020 ), iris=( .06, .09, .05 ), style='tail', top=( 'jacket', ( .020, .020, .023 ), 'leather' ), legs=( 'slim', ( .7, .75, .85 ), 'denim' ), shoes=( 'high', ( .5, .48, .45 ), ( .58, .56, .52 ) ), fear='strap', scarf=( .05, .09, .13 ) ),
	piotr=dict( sex='m', seed=45, H=1.79, bulk=1.02, tone='light', hair=( .09, .055, .03 ), beard=.8, iris=( .06, .10, .14 ), style='short', top=( 'puffer', ( .022, .030, .055 ), 'ripstop' ), legs=( 'jeans', ( .8, .85, .95 ), 'denim' ), shoes=( 'run', ( .06, .06, .07 ), ( .5, .5, .48 ) ), fear='cover', hat=( .03, .03, .035 ), gloves=( .02, .02, .022 ) ),
	yuki=dict( sex='f', seed=52, H=1.61, bulk=.95, tone='light', hair=( .012, .009, .008 ), iris=( .045, .025, .014 ), style='long', top=( 'jacket', ( .30, .31, .30 ), 'cotton' ), legs=( 'wide', ( .035, .033, .035 ), 'cotton' ), shoes=( 'run', ( .56, .55, .53 ), ( .6, .59, .56 ) ), fear='strap', scarf=( .30, .05, .04 ), pack=( .16, .10, .05 ) ) )
if __name__ == '__main__':
	W = os.environ[ 'W' ]; n = sys.argv[ 1 ]; q = person( CAST[ n ], only=sys.argv[ 2 ].split( ',' ) ); print( 'points', sum( len( p[ 'P' ] ) for p in q[ 'parts' ] ), { p[ 'name' ]: len( p[ 'P' ] ) for p in q[ 'parts' ] } ); rows = []
	for c in q[ 'clips' ]: T = q[ 'clips' ][ c ][ 'T' ]; rows.append( np.hstack( [ show( q, c, int( T * u ), ( 4.6 * np.sin( np.radians( a ) ), 1.25, 4.6 * np.cos( np.radians( a ) ) ), ( 0, .92, 0 ) ) for u, a in ( ( 0, 20 ), ( .2, 20 ), ( .4, 70 ), ( .6, 70 ), ( .8, 200 ) ) ] ) )
	cv2.imwrite( W + f'/pic/p_{ n }.png', np.vstack( rows ) )
