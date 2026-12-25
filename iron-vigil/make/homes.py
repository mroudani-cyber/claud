# homes.py : who lives at Salt Street 14
from flat import *
def plan( extra=True, kit_open=False ):  # a flat on the left of the stairs. Returns the holes
	z4, z5, z6, z7 = 4.78, 4.90, 6.30, 6.42; h = dict(
		living=Hole( 'z', z4, z5, 3.30, 4.14, 0, 2.06, room='hall', into='-', hinge='r', open=88, style='glass', room2='living' ), bed=Hole( 'z', z4, z5, 5.02, 5.86, 0, 2.06, room='hall', into='-', hinge='l', open=62, room2='bed' ), small=Hole( 'z', z6, z7, 1.24, 2.02, 0, 2.06, room='hall', into='+', hinge='l', open=25, room2='small' ), bath=Hole( 'z', z6, z7, 2.98, 3.72, 0, 2.06, room='hall', into='+', hinge='r', open=70, room2='bath' ),
		kitchen=Hole( 'z', z6, z7, 6.36, 7.20, 0, 2.06, room='hall', into='+', hinge='l', open=84, style='glass', room2='kitchen' ), entry=Hole( 'x', 7.55, 7.80, 5.14, 6.06, 0, 2.10, room='stair', into='-', hinge='r', open=0, style='panel4', lock=True, room2='hall', thr='oak' ),
		w1=Hole( 'z', 0, .40, 1.00, 2.10, .74, 1.62, 'win' ), w2=Hole( 'z', 0, .40, 2.95, 4.05, .74, 1.62, 'win' ), w3=Hole( 'z', 0, .40, 5.58, 6.68, .74, 1.62, 'win' ), wk=Hole( 'z', 10.0, 10.4, 5.25, 6.55, 1.04, 1.32, 'win' ), wb=Hole( 'z', 10.0, 10.4, 3.0, 3.56, 1.42, .86, 'win' ), ws=Hole( 'z', 10.0, 10.4, .92, 1.80, .80, 1.50, 'win' ) )
	if extra: h[ 'extra' ] = Hole( 'x', 7.55, 7.80, 3.55, 4.37, 0, 2.06, room='bed', into='+', hinge='l', open=40, room2='extra' ); h[ 'w4' ] = Hole( 'z', 0, .40, 8.65, 9.75, .74, 1.62, 'win' )
	return h
def rooms( ex=True, **o ):  # o: living=dict( wall=.., wt=.. ) and so on
	q = dict( living=( .40, .40, 4.60, 4.78 ), bed=( 4.72, .40, 7.55, 4.78 ), hall=( .40, 4.90, 7.55, 6.30 ), small=( .40, 6.42, 2.31, 10.0 ), bath=( 2.43, 6.42, 4.13, 10.0 ), kitchen=( 4.25, 6.42, 7.55, 10.0 ) )
	if ex: q[ 'extra' ] = ( 7.80, .40, 10.60, 4.75 )
	return { n: Room( n, *v, **o.get( n, {} ) ) for n, v in q.items() }
def vik( k ):  # Mads and Julie Vik, Astrid ( 5 ) and Emil ( 8 months ). Somebody is always awake here
	P = plan(); hs = list( P.values() ); T_ = dict( S='plaster', N='plaster', W='paper_vine', E='plaster' )
	Q = rooms( living=dict( floor='parquet', wall=T_, wt=dict( { '*': 'b9bfae' }, W='f0ece0' ) ), bed=dict( floor='parquet', wall=dict( { '*': 'plaster' }, N='paper_stripe' ), wt=dict( { '*': 'c6bfae' }, N='ece8dc' ) ), extra=dict( floor='floorboards', wt='d8d2be', dado=( 'plaster', 1.05, '7f9a9c', 'dcd8cc' ) ), hall=dict( floor='parquet', wt='c9c0a8' ), small=dict( floor='floorboards', wt='bdb8ac' ), bath=dict( floor='tile_check', wall='plaster', wt='d2d4cc', dado=( 'tile_white', 2.0, None ), skirt=0, cornice=False ), kitchen=dict( floor='tile_cement', wt='dad6c8', dado=dict( N=( 'tile_metro', 1.45, None ) ) ) )
	for r in Q.values(): shell( k, r, hs )
	doors( k, hs ); r = np.random.default_rng( 8 )
	win( k, P[ 'w1' ], 'living', cur=( '8a5a44', .42, .20 ), seed=1, swing={ 0: 62 } ); win( k, P[ 'w2' ], 'living', cur=( '8a5a44', .20, .42 ), seed=2 ); win( k, P[ 'w3' ], 'bed', cur=( '4d5b66', .55, .50 ), seed=3 ); win( k, P[ 'w4' ], 'extra', cur=( 'c79a4a', .36 ), seed=4 ); win( k, P[ 'wk' ], 'kitchen', '-', bars=( 1, 1 ), rad=False, lace=True, seed=5 ); win( k, P[ 'wb' ], 'bath', '-', bars=( 0, 1 ), rad=False ); win( k, P[ 'ws' ], 'small', '-', cur=( 'a8a496', .30 ), seed=6 )
	L = Q[ 'living' ]; k.room = 'living'
	with k.at( T( .40, 0, 2.62 ), R( 'y', 90 ) ): sofa( k, 2.10, '54666a', seed=3 )
	with k.at( T( 2.52, 0, 1.14 ), R( 'y', 9 ), T( 0, 0, -.42 ) ): armchair( k, '6b3f26' )
	with k.at( T( 2.35, 0, 2.62 ), R( 'y', 2 ) ): rug( k, 2.3, 1.7, '6f3a34' )
	with k.at( T( 1.86, .010, 2.62 ), R( 'y', 88 ) ):
		coffee_table( k ); flat_pic( k, 'mag_0', .21, .28, -.30, .4214, .06, 14 ); k.box( 'paperplain', ( -.30, .4204, .06 ), ( .001, .001, .001 ), 0, 0 ); flat_pic( k, 'mag_1', .21, .28, -.24, .4222, -.02, -8 )
		with k.at( T( .22, .42, -.12 ) ): cup_of( k, 'c8785a', ang=40 )
		with k.at( T( .08, .42, .14 ), R( 'y', 30 ) ): k.box( 'plastic', ( 0, .009, 0 ), ( .048, .018, .175 ), .006, 3, '18181a' ); [ k.box( 'rubber', ( x, .0185, z ), ( .008, .003, .008 ), .001, 1, '5a5a5e' ) for x in ( -.013, 0, .013 ) for z in np.linspace( -.07, .05, 8 ) ]
		with k.at( T( .40, .42, .08 ) ): bowl( k, .11, .07, '46605e' ); [ ( k.st.append( k.M ), setattr( k, 'M', k.M @ T( .045 * np.cos( a ), .012 + .0 * i, .045 * np.sin( a ) ) ), fruit( k, .036, c ), setattr( k, 'M', k.st.pop() ) ) for i, ( a, c ) in enumerate( ( ( 0, 'a83a24' ), ( 2.1, 'c8781e' ), ( 4.2, 'c8781e' ) ) ) ]
		with k.at( T( -.05, .158, .02 ) ): [ k.box( 'cardcover', ( .0 + i * .006, .008 + i * .016, 0 ), ( .24, .015, .17 ), .001, 0, c ) for i, c in enumerate( ( '3a4a5a', 'b08a4a', '7a3a34' ) ) ]
	with k.at( T( 4.60, 0, 2.0 ), R( 'y', -90 ) ):
		sideboard( k )
		with k.at( T( 0, .5435, .20 ) ): tv( k, 1.12 )
		with k.at( T( -.72, .55, .18 ) ): plant( k, 'arch', .30, 4, .075, pt='d4cfc2' )
		with k.at( T( .74, .55, .22 ) ): photo( k, 'photo_0', .18, .13, 'oak' )
		k.box( 'plastic', ( .60, .565, .30 ), ( .20, .030, .14 ), .006, 2, '141416' ); [ glow( k, 'bulb', [ ( .0022, 0 ), ( 0, .001 ) ], 600, 3000, 8, ( .53 + i * .018, .565, .3702 ), 'z', '30c050' ) for i in range( 3 ) ]
	with k.at( T( 1.55, 0, 4.78 ), R( 'y', 180 ) ): bookshelf( k, 1.0, 2.1, .28, 6, 'oak', seed=4 )
	with k.at( T( 2.62, 0, 4.78 ), R( 'y', 180 ) ): bookshelf( k, 1.0, 2.1, .28, 6, 'oak', seed=9 )
	with k.at( T( .74, 0, 4.36 ) ): floor_lamp( k, 800, kind='key' )
	with k.at( T( 4.22, 0, .82 ) ): plant( k, 'rubber', 1.15, 3, .16, pt='3c4a4a' )
	with k.at( T( .40, 1.62, 2.62 ), R( 'y', 90 ) ): frame( k, 'paint_sea', .82, .62, 'oak', .03 )
	with k.at( T( .40, 1.70, 1.72 ), R( 'y', 90 ) ): frame( k, 'paint_cut', .36, .50, 'darkwood', .016 )
	with k.at( T( .40, 1.70, 3.52 ), R( 'y', 90 ) ): frame( k, 'paint_plate', .36, .50, 'darkwood', .016 )
	with k.at( T( 4.60, 1.66, 3.0 ), R( 'y', -90 ) ): frame( k, 'paint_birch', .40, .54, 'oak', .02 )
	with k.at( T( 2.45, 0, 2.55 ) ): pendant( k, H, 'drum', 900, 2850, drop=.42, kind='baked', name='living' )
	with k.at( T( 2.95, .010, 2.2 ) ): blocks( k, 3, 20 )
	with k.at( T( 2.72, .012, 3.05 ), R( 'y', -30 ), R( 'x', -12 ) ): bear( k )
	with k.at( T( 3.15, 0, 1.35 ), R( 'y', 40 ) ): paper( k, name='kid_1', w=.297, h=.21, seed=2 )
	with k.at( T( 3.05, .001, 1.62 ), R( 'y', -15 ) ): paper( k, name='kid_3', w=.297, h=.21, seed=3 )
	for i, c in enumerate( ( 'b8322a', '2a5a9a', '2f7a44', 'd8a028' ) ):
		with k.at( T( 3.0 + .05 * i, .005, 1.42 + .03 * ( i % 2 ) ), R( 'y', i * 47 ) ): k.cyl( 'plastic', ( 0, 0, 0 ), .0045, .085, 'x', 8, c )
	k.room = 'kitchen'
	with k.at( T( 7.55, 0, 10.0 ), R( 'y', 180 ) ):
		tc = '66776c'; k.mark( 'kitchen' )
		with k.at( T( .32, 0, .02 ) ): fridge( k )
		base_unit( k, .94, .56, 'drawers', tint=tc ); base_unit( k, 1.65, .86, tint=tc ); base_unit( k, 2.38, .60, tint=tc, knob=None ); bar( k, 2.38, .78, .585, .40, False ); base_unit( k, 2.99, .60, 'oven', tint=tc ); worktop( k, .66, 3.30, .62, .876, 'oak', [ ( 1.65, .315, .52, .40 ) ] ); basin( k, 'steel', .50, .38, .17, .876, z=.315, x=1.65 ); mixer( k, 1.65, .876, .07 ); hob( k, 2.99, .876, .31 ); hood( k, 2.99, top=H )
		wall_unit( k, .84, .32, tint=tc ); wall_unit( k, 2.50, .34, tint=tc ); wall_unit( k, .32, .62, 1.92, .60, .56, tint=tc, n=2 )
		with k.at( T( 2.86, .882, .20 ) ): pot( k, .105, .11 )
		with k.at( T( 3.14, .882, .42 ) ): pan( k, .11, 200 )
		with k.at( T( 2.18, .876, .30 ) ): rack( k )
		with k.at( T( .80, .876, .16 ) ): kettle( k )
		with k.at( T( 1.10, .876, .18 ), R( 'y', 8 ) ): toaster( k )
		with k.at( T( 2.56, .876, .14 ) ): knives( k )
		with k.at( T( 1.0, .876, .44 ), R( 'y', 12 ) ): board( k ); k.lathe( 'bread', [ ( 0, .022 ), ( .05, .022 ), ( .062, .035 ), ( .058, .075 ), ( .035, .096 ), ( 0, .10 ) ], 24, ( .06, 0, 0 ) )
		for i, ( n, w, h, d ) in enumerate( ( ( 'box_oats', .15, .21, .06 ), ( 'box_tea', .10, .125, .06 ), ( 'soap_1', 0, 0, 0 ) ) ):
			with k.at( T( 1.34 + i * .02, .876, .10 ) if n == 'soap_1' else T( .18 + i * .17, 2.52, .30 ), R( 'y', 6 * i ) ): soap( k, n, 'e8d8c8' ) if n == 'soap_1' else packet( k, n, w, h, d )
		towel( k, 2.99, .72, .612, .34, .60, 'b0523e', seed=1, off=.02 )
	with k.at( T( 5.35, 0, 7.55 ), R( 'y', 90 ) ):
		table( k, 1.35, .80, mat='oak', ltint='d6d2c6', lmat=W_ )
		with k.at( T( -.38, .745, .12 ) ): plate( k ); k.box( 'bread', ( .03, .022, .02 ), ( .09, .014, .10 ), .005, 2 )
		with k.at( T( -.18, .745, -.18 ) ): cup_of( k, '5a7a86' )
		with k.at( T( .30, .745, .18 ), R( 'y', 25 ) ): bowl( k, .075, .055, 'c8a24a' )
		with k.at( T( .42, .745, -.14 ), R( 'y', -20 ) ): packet( k, 'milk', .072, .235, .072 )
		with k.at( T( .12, .745, -.22 ), R( 'y', 15 ) ): packet( k, 'box_flakes', .19, .29, .065 )
		with k.at( T( .02, .7462, .10 ), R( 'y', 96 ) ): paper( k, .36, .51, 'news_0', curl=.010, seed=4 )
		with k.at( T( .06, .745, -.02 ) ): tumbler( k )
	for x, z, a, st in ( ( 5.0, 6.62, 4, None ), ( 5.62, 6.55, -12, None ), ( 4.98, 8.42, 176, None ), ( 5.78, 8.62, 205, 'a8553a' ) ):
		with k.at( T( x, 0, z ), R( 'y', a ) ): chair( k, 'beech', None, st )
	with k.at( T( 6.1, 0, 8.95 ) ): ceiling_light( k, H, .15, 950, 3000, kind='baked', name='kitchen' )
	with k.at( T( 5.35, 0, 7.55 ) ): pendant( k, H, 'dome', 1100, 2700, '2e4a48', .92, name='kitchen' )
	with k.at( T( 4.25, 1.75, 7.55 ), R( 'y', 90 ) ): k.lathe( 'plastic', [ ( .15, 0 ), ( .152, .012 ), ( .148, .034 ), ( .140, .036 ), ( .138, .022 ) ], 48, tint='1a1a1c', ax='z' ); k.M, m_ = k.M @ T( 0, 0, .021 ), k.M; k.disc( 'clock', .280 ); k.M = m_
	with k.at( T( 7.55, 1.42, 8.3 ), R( 'y', -90 ) ): k.pic( 'calendar', .24, .305 ) if False else pic_at( k, 'calendar', .24, .305, 0, 0, .002 ); pic_at( k, 'kid_1', .28, .21, .42, .1, .002, R( 'z', -3 ) ); pic_at( k, 'note_3', .09, .09, .02, -.24, .002, R( 'z', 4 ) )
	with k.at( T( 5.9, 1.04, 9.79 ) ):
		for x, kd, hh, sd in ( ( -.42, 'herb', .20, 2 ), ( .36, 'herb', .16, 5 ) ):
			with k.at( T( x, 0, 0 ) ): plant( k, kd, hh, sd, .062 )
	k.room = 'hall'
	with k.at( T( 5.72, 0, 6.30 ), R( 'y', 180 ) ):
		k.box( 'oak', ( 0, 1.72, .012 ), ( 1.05, .11, .022 ), .004, 2, None, 'x' )
		for i, ( t, L_, m ) in enumerate( ( ( '2b3440', 1.02, 'sofa' ), ( '7a2f28', .60, 'cordura' ), ( '6b6252', .98, 'sofa' ), ( 'c79a2e', .56, 'cordura' ) ) ):
			x = -.40 + i * .265; k.tube( 'brass', [ ( x, 1.71, .022 ), ( x, 1.70, .06 ), ( x, 1.72, .085 ), ( x, 1.745, .088 ) ], .0055, 10, None, 5 )
			with k.at( T( x, 1.71, .055 ) ): coat( k, t, L_, i, m, .80 if L_ > .7 else .62, L_ > .7 )
		k.box( 'oak', ( 0, .22, .17 ), ( 1.05, .022, .32 ), .003, 2, None, 'x', lm=True ); k.box( 'oak', ( 0, .43, .17 ), ( 1.05, .028, .34 ), .004, 2, None, 'x', lm=True, col=True ); [ k.box( 'oak', ( s * .505, .21, .17 ), ( .028, .42, .32 ), .003, 2, None, 'y' ) for s in ( 1, -1 ) ]
		for x, y, l, t, s, m, a in ( ( -.38, .231, .29, '2e2218', 1, 'leather', 0 ), ( -.27, .231, .29, '2e2218', -1, 'leather', 3 ), ( -.02, .231, .25, 'b8b2a6', 1, 'linen', -2 ), ( .08, .231, .25, 'b8b2a6', -1, 'linen', 2 ), ( .32, .231, .17, 'a83a34', 1, 'plastic', 5 ), ( .40, .231, .17, 'a83a34', -1, 'plastic', -4 ), ( -.30, 0, .30, '4a4238', 1, 'leather', 8 ), ( -.17, 0, .30, '4a4238', -1, 'leather', -3 ), ( .20, 0, .24, '26303a', 1, 'cordura', 12 ), ( .38, 0, .24, '26303a', -1, 'cordura', -25 ) ):
			with k.at( T( x, y, .02 ), R( 'y', a ) ): shoe( k, l, t, 'e2ded4' if m in ( 'linen', 'cordura' ) else '1a1816', m, side=s )
	with k.at( T( .40, 0, 5.60 ), R( 'y', 90 ) ): chest( k, .80, .80, .34, 3, 'oak' ); pic = None
	with k.at( T( .56, .818, 5.42 ) ): table_lamp( k, 420, 2500, '8a4a34', h=.40, kind='key' )
	with k.at( T( .56, .818, 5.80 ) ): bowl( k, .07, .04, '3c5450' ); k.tube( 'brass', [ ( .02, .02, 0 ), ( .0, .03, .02 ), ( -.02, .022, 0 ), ( 0, .02, -.02 ), ( .02, .02, 0 ) ], .0012, 6, None, 5 )
	with k.at( T( .40, 1.55, 5.60 ), R( 'y', 90 ) ): k.lathe( 'mirror', [ ( 0, .012 ), ( .27, .012 ) ][ ::-1 ], 64, ax='z' ); k.lathe( 'brass', [ ( .285, 0 ), ( .285, .016 ), ( .280, .020 ), ( .272, .020 ), ( .270, .012 ) ], 64, ax='z' )
	with k.at( T( 3.7, 0, 5.60 ) ): ceiling_light( k, H, lm=1000, kind='baked', name='hall' )
	with k.at( T( 5.0, 0, 5.62 ) ): k.box( 'carpet', ( 0, .004, 0 ), ( 2.6, .008, .72 ), .003, 2, '4d5a58', 'x', lm=True )
	with k.at( T( 7.55, 1.42, 4.99 ), R( 'y', -90 ) ): k.box( 'plastic', ( .02, 0, .018 ), ( .085, .22, .036 ), .008, 3, 'dedad0' ); k.tube( 'plastic', [ ( -.0, -.10, .03 ), ( -.02, -.18, .04 ), ( .02, -.26, .03 ), ( .04, -.12, .03 ) ], .003, 6, 'dedad0', 8 )
	for x, z, a in ( ( 4.40, 4.90, 0 ), ( 7.32, 6.30, 180 ), ( 2.86, 6.30, 180 ) ):
		with k.at( T( x, 1.08, z ), R( 'y', a ) ): switch( k, 1 )
	with k.at( T( 2.35, 0, 4.90 ) ): frame_row( k )
	k.room = 'living'
	for x, y, z, a in ( ( 4.26, 1.08, 4.78, 180 ), ( 4.60, .30, 1.0, -90 ), ( .40, .30, 4.1, 90 ) ):
		with k.at( T( x, y, z ), R( 'y', a ) ): switch( k ) if y > 1 else socket( k )
	k.room = 'bed'
	with k.at( T( 5.30, 0, 2.20 ), R( 'y', 0 ), T( 0, 0, 0 ) ): pass
	with k.at( T( 4.72, 0, 2.18 ), R( 'y', 90 ) ): bed( k, 1.6, 2.0, 'oak', cover='7d8c8a', seed=6 )
	for z, on in ( ( 1.02, True ), ( 3.34, False ) ):
		with k.at( T( 4.72, 0, z ), R( 'y', 90 ) ):
			chest( k, .44, .46, .36, 2, 'oak' )
			with k.at( T( 0, .478, .17 ) ): table_lamp( k, 260 if on else 0.001, 2400, 'c8bca4', h=.36, kind='key' if on else 'baked' ) if on else ( mug( k, '6a7a8a' ) )
	with k.at( T( 7.55, 0, 1.62 ), R( 'y', -90 ) ): wardrobe( k, 1.55, 2.12, .58, W_, 'bfbaa9', 3 )
	with k.at( T( 6.60, 0, 4.12 ) ): clothes( k, 3, '44566a' )
	with k.at( T( 6.05, 0, 3.55 ), R( 'y', 40 ) ): clothes( k, 5, 'b0a48c', w=.4, h=.55 )
	with k.at( T( 6.3, 0, 2.3 ) ): pendant( k, H, 'globe', 700, 2800, drop=.35, kind='baked', name='bed' )
	with k.at( T( 4.72, 1.52, 2.18 ), R( 'y', 90 ) ):
		for n, x, w, h in ( ( 'paint_plate', -.42, .34, .46 ), ( 'paint_birch', 0, .34, .46 ), ( 'paint_cut', .42, .34, .46 ) ):
			with k.at( T( x, 0, 0 ) ): frame( k, n, w, h, 'oak', .014 )
	k.room = 'extra'
	with k.at( T( 10.60, 0, 1.55 ), R( 'y', -90 ) ): bed( k, .90, 1.75, W_, 'd8d2c0', cover='c26a4a', seed=16, pil=1, back=.5, head=.80 )
	with k.at( T( 8.30, 0, 4.75 ), R( 'y', 180 ) ): bookshelf( k, .85, 1.25, .28, 3, W_, 'd8d2c0', seed=21, fill=.7 )
	with k.at( T( 9.2, .0104, 2.75 ) ): blocks( k, 9, 12 )
	with k.at( T( 9.2, 0, 2.7 ) ): rug( k, 1.5, 1.2, '3f6a72' )
	with k.at( T( 10.60, 0, 2.92 ), R( 'y', -90 ) ): chest( k, .5, .5, .38, 2, W_, 'd8d2c0' )
	with k.at( T( 10.41, .518, 2.92 ) ): table_lamp( k, 90, 2200, 'c8a24a', h=.32, kind='key' )
	with k.at( T( 7.80, 1.5, 2.1 ), R( 'y', 90 ) ): [ pic_at( k, n, .28, .21, x, y, .002, R( 'z', a ) ) for n, x, y, a in ( ( 'kid_0', -.35, .08, 2 ), ( 'kid_1', 0, .02, -3 ), ( 'kid_2', .34, .10, 1 ), ( 'kid_3', .05, .32, 4 ) ) ]
	with k.at( T( 9.2, 0, 2.4 ) ): pendant( k, H, 'drum', 650, 2850, drop=.45, kind='baked', name='extra' )
	with k.at( T( 9.72, 0, 4.75 ), R( 'y', 180 ) ):
		chest( k, .86, .78, .42, 3, W_, 'd8d2c0' )
		with k.at( T( -.24, .801, .20 ) ): ball( k, .085, 'plastic', '3f6a9a' )
		with k.at( T( .26, .801, .20 ), R( 'y', 14 ) ): basket( k, .13, .16 )
	with k.at( T( 9.72, 1.62, 4.75 ), R( 'y', 180 ) ): frame( k, 'poster_lantern', .42, .58, 'oak', .014 )
	with k.at( T( 10.60, 1.62, 1.35 ), R( 'y', -90 ) ): frame( k, 'paint_sea', .48, .36, W_, .016, 'd8d2c0' )
	with k.at( T( 8.25, 0, 1.0 ) ): basket( k, .21, .34 )
	k.room = 'bath'
	with k.at( T( 3.28, 0, 10.0 ), R( 'y', 180 ) ): bathtub( k )
	k.tube( 'chrome', [ ( 2.43, 2.05, 9.24 ), ( 4.13, 2.05, 9.24 ) ], .011, 12, None, 1 )
	with k.at( T( 0, 0, 9.20 ), R( 'y', 180 ), T( -3.28, 0, 0 ) ): curtain( k, 'curtain', 1.7, 1.86, -.82, .08, 'c8cfca', 31, 110, 52, 2.03, z=-.04, amp=.040, folds=8, calm=True )
	with k.at( T( 2.43, 0, 8.55 ), R( 'y', 90 ) ): toilet( k ); k.box( 'plastic', ( .30, .15, .12 ), ( .10, .30, .10 ), .02, 3, 'd8d6ce' )
	with k.at( T( 2.43, .72, 9.08 ), R( 'y', 90 ) ): roll( k )
	with k.at( T( 2.43, 0, 7.55 ), R( 'y', 90 ) ):
		washbasin( k ); mirror_cabinet( k )
		with k.at( T( -.20, .84, .10 ) ): soap( k, 'soap_0' )
		with k.at( T( .22, .84, .09 ) ): tumbler( k, .034, .10 ); [ k.tube( 'plastic', [ ( .008 * s, .01, 0 ), ( .02 * s, .19, .01 * s ) ], .004, 8, c, 1 ) for s, c in ( ( 1, 'b8322a' ), ( -1, '2a7a9a' ) ) ]
	with k.at( T( 4.13, 0, 7.90 ), R( 'y', -90 ) ): washer( k )
	with k.at( T( 3.83, .85, 7.92 ) ): packet( k, 'wash_0', .17, .24, .09 )
	with k.at( T( 3.88, 0, 7.20 ) ): basket( k, .19, .46 ); clothes_in( k )
	with k.at( T( 4.13, 0, 8.72 ), R( 'y', -90 ) ): rail( k, .56, 1.25 ); towel( k, .05, 1.25, .06, .40, .78, '9a5a48', seed=4, off=.03 )
	with k.at( T( 3.28, .0, 8.75 ) ): k.box( 'carpet', ( 0, .009, 0 ), ( .72, .018, .46 ), .007, 3, 'b8b2a2', 'x', lm=True )
	with k.at( T( 3.28, 0, 8.0 ) ): ceiling_light( k, H, .13, 700, 3000, name='bath' )
	k.room = 'small'
	with k.at( T( .40, 0, 8.2 ), R( 'y', 90 ) ):
		with k.at( T( 0, 0, .33 ) ): table( k, 1.3, .62, .74, 'beech' )
		with k.at( T( -.1, .74, .22 ) ): k.box( 'metalgrey', ( 0, .008, .10 ), ( .33, .015, .23 ), .004, 3, lm=False ); k.box( 'plastic', ( 0, .0162, .09 ), ( .28, .001, .11 ), 0, 0, '141416' )
		with k.at( T( -.1, .755, .205 ), R( 'x', -18 ) ): k.box( 'metalgrey', ( 0, .11, -.004 ), ( .33, .22, .006 ), .003, 2, lm=False ); pic_at( k, 'mag_1', .30, .19, 0, .112, -.0008, mat='screenoff' )
		with k.at( T( .42, .74, .16 ) ): table_lamp( k, .001, 2700, '3a3a3e', h=.40 )
	with k.at( T( 1.55, 0, 8.25 ), R( 'y', -100 ), T( 0, 0, -.2 ) ): chair( k, 'beech', style=1 )
	with k.at( T( 1.62, 0, 6.42 ) ): pass
	with k.at( T( 2.31, 0, 9.0 ), R( 'y', -90 ) ): bookshelf( k, .9, 2.0, .28, 6, W_, 'c8c4b8', seed=41, fill=.8 )
	for i, ( x, z, a, w, h, d ) in enumerate( ( ( .72, 9.65, 4, .48, .36, .36 ), ( .74, 9.62, -7, .40, .30, .32 ), ( .70, 7.0, 10, .42, .32, .34 ) ) ):
		with k.at( T( x, .36 if i == 1 else 0, z ), R( 'y', a ) ): k.box( 'cardboard', ( 0, h / 2, 0 ), ( w, h, d ), .003, 2, None, lm=True, col=True ); k.box( 'plastic', ( 0, h + .0006, 0 ), ( w * .98, .0012, .05 ), 0, 0, 'a8885a' )
	with k.at( T( 1.35, 0, 8.2 ) ): pendant( k, H, 'globe', 380, 2800, drop=.3, kind='baked', name='small' )
	with k.at( T( .40, 1.62, 7.55 ), R( 'y', 90 ) ): frame( k, 'paint_hills', .52, .38, 'darkwood', .016 )
	with k.at( T( .40, 1.60, 8.62 ), R( 'y', 90 ) ): frame( k, 'poster_peace', .34, .48, 'darkwood', .014 )
	with k.at( T( 2.31, 1.62, 7.35 ), R( 'y', -90 ) ): frame( k, 'photo_1', .30, .40, 'oak', .014 )
	return Q, P
def clothes_in( k ):
	with k.at( T( 0, .36, 0 ), S( .62, .9, .62 ) ): clothes( k, 11, 'a8b0b4' )
	with k.at( T( .02, .42, .03 ), R( 'y', 70 ), S( .55, .8, .55 ) ): clothes( k, 12, '7a3a40' )
def frame_row( k ):
	for x, n, w, h in ( ( -.9, 'photo_0', .24, .18 ), ( -.55, 'photo_1', .18, .24 ), ( -.22, 'photo_2', .18, .24 ), ( .12, 'paint_hills', .30, .22 ) ):
		with k.at( T( x, 1.60, 0 ) ): frame( k, n, w, h, 'darkwood', .012, mat_=.02 )
