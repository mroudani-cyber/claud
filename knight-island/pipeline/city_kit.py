# Street and roof pieces of the city, modelled here part by part. city_things.py calls build( name ) and bakes what comes out.
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Euler
R = np.random.default_rng( 5 ); OBS = []; MATS = {}
def mat( n, col, col2=None, rough=.6, metal=0., scale=3., bias=.5, soft=.12, streak=False, glass=False ):  # two tones that meet along a ragged line: paint and rust, wood and grey wood
	if n in MATS: return MATS[ n ]
	m = bpy.data.materials.new( n ); m.use_nodes = True; nt = m.node_tree; b = next( x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED' ); N, L = nt.nodes.new, nt.links.new; b.inputs[ 'Roughness' ].default_value = rough; b.inputs[ 'Metallic' ].default_value = metal
	g = N( 'ShaderNodeNewGeometry' ); mp = N( 'ShaderNodeMapping' ); mp.inputs[ 'Scale' ].default_value = ( 1, 1, .12 ) if streak else ( 1, 1, 1 ); L( g.outputs[ 'Position' ], mp.inputs[ 0 ] ); t = N( 'ShaderNodeTexNoise' ); t.inputs[ 'Scale' ].default_value = scale; t.inputs[ 'Detail' ].default_value = 8.; t.inputs[ 'Roughness' ].default_value = .65; L( mp.outputs[ 0 ], t.inputs[ 0 ] )
	r = N( 'ShaderNodeValToRGB' ); r.color_ramp.elements[ 0 ].position = max( 0, bias - soft ); r.color_ramp.elements[ 1 ].position = min( 1, bias + soft ); c2 = col2 or [ x * .6 for x in col ]; r.color_ramp.elements[ 0 ].color = ( *c2, 1 ); r.color_ramp.elements[ 1 ].color = ( *col, 1 ); L( t.outputs[ 0 ], r.inputs[ 0 ] )
	f = N( 'ShaderNodeTexNoise' ); f.inputs[ 'Scale' ].default_value = scale * 9; h = N( 'ShaderNodeHueSaturation' ); ma = N( 'ShaderNodeMath' ); ma.operation = 'MULTIPLY_ADD'; ma.inputs[ 1 ].default_value = .7; ma.inputs[ 2 ].default_value = .65; L( f.outputs[ 0 ], ma.inputs[ 0 ] ); L( ma.outputs[ 0 ], h.inputs[ 'Value' ] ); L( r.outputs[ 0 ], h.inputs[ 'Color' ] ); L( h.outputs[ 0 ], b.inputs[ 'Base Color' ] )
	if glass: m.name = 'glass ' + n
	MATS[ n ] = m; return m
RUST = ( .115, .052, .024 ); steel = lambda: mat( 'steel', ( .20, .20, .19 ), RUST, .7, .3, 2.5, .50 ); rust = lambda: mat( 'rust', ( .17, .075, .032 ), ( .07, .035, .02 ), .9, .2, 4. ); wood = lambda: mat( 'wood', ( .22, .175, .13 ), ( .085, .065, .05 ), .92, 0, 5., .5, .25, True ); ply = lambda: mat( 'ply', ( .30, .22, .13 ), ( .11, .085, .06 ), .92, 0, 2.2, .5, .2 ); conc = lambda: mat( 'conc', ( .36, .35, .32 ), ( .17, .165, .145 ), .93, 0, 2.6, .48, .2 ); black = lambda: mat( 'black', ( .02, .02, .02 ), None, .7 )
paint = lambda n, c, w=.42: mat( n, c, RUST, .5, .1, 2.6, w, .05 )
def put( V, F, m, smooth=False, x=None ):
	me = bpy.data.meshes.new( 'p' ); me.from_pydata( [ tuple( v ) for v in V ], [], [ tuple( f ) for f in F ] ); me.update()
	if x is not None: me.transform( x )
	me.materials.append( m ); me.polygons.foreach_set( 'use_smooth', [ smooth ] * len( me.polygons ) ); o = bpy.data.objects.new( 'p', me ); bpy.context.scene.collection.objects.link( o ); OBS.append( o ); return o
def box( c, s, m, rot=( 0, 0, 0 ), b=0., jit=0. ):
	h = np.array( s ) / 2; V = np.array( [ ( x, y, z ) for x in ( -1, 1 ) for y in ( -1, 1 ) for z in ( -1, 1 ) ], float ) * h
	if jit: V += R.normal( 0, jit, V.shape )
	o = put( V, [ ( 0, 1, 3, 2 ), ( 4, 6, 7, 5 ), ( 0, 4, 5, 1 ), ( 2, 3, 7, 6 ), ( 0, 2, 6, 4 ), ( 1, 5, 7, 3 ) ], m, False, Matrix.Translation( Vector( c ) ) @ Euler( rot ).to_matrix().to_4x4() )
	if b: q = o.modifiers.new( 'b', 'BEVEL' ); q.width = b; q.segments = 1
	return o
def tube( P, r, m, n=8, close=False, caps=True ):
	P = np.array( P, float ); D = np.gradient( P, axis=0 ) if len( P ) > 2 else np.repeat( ( P[ 1 ] - P[ 0 ] )[ None ], 2, 0 ); D /= np.maximum( np.linalg.norm( D, axis=1, keepdims=True ), 1e-9 ); u = np.cross( D[ 0 ], ( 0, 0, 1 ) if abs( D[ 0 ][ 2 ] ) < .9 else ( 1, 0, 0 ) ); u /= np.linalg.norm( u ); V = []; r = np.broadcast_to( r, len( P ) )
	for p, d, rr in zip( P, D, r ): u = u - d * u.dot( d ); u /= max( np.linalg.norm( u ), 1e-9 ); w = np.cross( d, u ); V += [ p + ( u * math.cos( a ) + w * math.sin( a ) ) * rr for a in np.arange( n ) * 2 * math.pi / n ]
	F = [ ( i * n + j, i * n + ( j + 1 ) % n, ( i + 1 ) * n + ( j + 1 ) % n, ( i + 1 ) * n + j ) for i in range( len( P ) - 1 ) for j in range( n ) ]
	if caps: F += [ tuple( range( n - 1, -1, -1 ) ), tuple( range( ( len( P ) - 1 ) * n, len( P ) * n ) ) ]
	return put( V, F, m, True )
cyl = lambda a, b, r, m, n=12, r2=None: tube( [ a, b ], [ r, r if r2 is None else r2 ], m, n )
def beam( a, b, w, h, m ):  # an I beam from a to b
	a, b = Vector( a ), Vector( b ); L_ = ( b - a ).length; q = ( b - a ).to_track_quat( 'X', 'Z' ).to_euler(); M = Matrix.Translation( ( a + b ) / 2 ) @ q.to_matrix().to_4x4()
	for z, s in ( ( h / 2 - .008, ( L_, w, .016 ) ), ( -h / 2 + .008, ( L_, w, .016 ) ), ( 0, ( L_, .012, h - .03 ) ) ): o = box( ( 0, 0, z ), s, m ); o.data.transform( M )
def text( s, size, at, rot, m, d=.004 ):
	c = bpy.data.curves.new( 't', 'FONT' ); c.body = s; c.size = size; c.extrude = d; c.align_x = 'CENTER'; c.align_y = 'CENTER'; o = bpy.data.objects.new( 't', c ); bpy.context.scene.collection.objects.link( o ); me = bpy.data.meshes.new_from_object( o ); bpy.data.objects.remove( o ); me.transform( Matrix.Translation( Vector( at ) ) @ Euler( rot ).to_matrix().to_4x4() ); me.materials.clear(); me.materials.append( m ); q = bpy.data.objects.new( 't', me ); bpy.context.scene.collection.objects.link( q ); OBS.append( q )
def cloth( nx, ny, f, m, thick=0. ):
	V = [ f( i / nx, j / ny ) for j in range( ny + 1 ) for i in range( nx + 1 ) ]; F = [ ( j * ( nx + 1 ) + i, j * ( nx + 1 ) + i + 1, ( j + 1 ) * ( nx + 1 ) + i + 1, ( j + 1 ) * ( nx + 1 ) + i ) for j in range( ny ) for i in range( nx ) ]; o = put( V, F, m, True ); q = o.modifiers.new( 's', 'SOLIDIFY' ); q.thickness = thick or .012; return o
def bag( c, s, yaw, m, sag=.0 ):
	n, k = 10, 6; V, F = [], []
	for j in range( k + 1 ):
		t = j / k * math.pi
		for i in range( n ): a = i / n * 2 * math.pi; e = lambda v, p: math.copysign( abs( v ) ** p, v ); V.append( ( e( math.cos( a ), .55 ) * math.sin( t ) ** .5 * s[ 0 ] / 2, e( math.sin( a ), .6 ) * math.sin( t ) ** .5 * s[ 1 ] / 2, -e( math.cos( t ), .8 ) * s[ 2 ] / 2 ) )
	V = np.array( V ); V += R.normal( 0, .008, V.shape ); F = [ ( j * n + i, j * n + ( i + 1 ) % n, ( j + 1 ) * n + ( i + 1 ) % n, ( j + 1 ) * n + i ) for j in range( k ) for i in range( n ) ]; return put( V, F, m, True, Matrix.Translation( Vector( c ) ) @ Euler( ( R.normal( 0, .06 ), R.normal( 0, .05 ), yaw ) ).to_matrix().to_4x4() )
def tank():
	s, w = steel(), wood(); r0 = 1.75
	for x in ( -1.25, 1.25 ):
		for y in ( -1.25, 1.25 ): beam( ( x, y, 0 ), ( x, y, 3. ), .16, .16, s ); box( ( x, y, .02 ), ( .4, .4, .04 ), s )
	for z in ( .9, 2.95 ):
		for q in ( -1.25, 1.25 ): beam( ( -1.35, q, z ), ( 1.35, q, z ), .10, .14, s ); beam( ( q, -1.35, z ), ( q, 1.35, z ), .10, .14, s )
	for q in ( -1.25, 1.25 ):
		for a, b in ( ( -1.25, 1.25 ), ( 1.25, -1.25 ) ): cyl( ( a, q, .95 ), ( b, q, 2.9 ), .014, s, 6 ); cyl( ( q, a, .95 ), ( q, b, 2.9 ), .014, s, 6 )
	for x in np.linspace( -1.7, 1.7, 9 ): box( ( x, 0, 3.12 ), ( .14, 3.7, .2 ), w )
	n = 40
	for i in range( n ): a = i / n * 2 * math.pi; rr = r0 + R.normal( 0, .008 ); box( ( math.cos( a ) * rr, math.sin( a ) * rr, 5.05 + R.normal( 0, .015 ) ), ( .07, 2 * math.pi * r0 / n * .985, 3.62 ), w, ( 0, 0, a ) )
	for z in ( 3.45, 3.8, 4.15, 4.55, 5., 5.5, 6.05, 6.55 ): tube( [ ( math.cos( a ) * ( r0 + .05 ), math.sin( a ) * ( r0 + .05 ), z ) for a in np.linspace( 0, 2 * math.pi, 41 ) ], .016, rust(), 5 )
	tar = mat( 'tar', ( .10, .095, .09 ), ( .045, .045, .042 ), .95 )
	for i in range( 16 ): a, b = i / 16 * 2 * math.pi, ( i + 1.03 ) / 16 * 2 * math.pi; q = r0 + .22; h = R.normal( 0, .012 ); put( [ ( math.cos( a ) * q, math.sin( a ) * q, 6.78 + h ), ( math.cos( b ) * q, math.sin( b ) * q, 6.78 + h ), ( 0, 0, 8.0 ) ], [ ( 0, 1, 2 ) ], tar )
	box( ( .75, 0, 7.55 ), ( .55, .6, .08 ), tar, ( 0, .56, 0 ) ); cyl( ( 0, 0, 0 ), ( 0, 0, 3.1 ), .14, rust() )
	for y in ( -.2, .2 ): cyl( ( r0 + .28, y, .2 ), ( r0 + .28, y, 7. ), .018, s, 6 )
	for z in np.arange( .4, 7., .32 ): cyl( ( r0 + .28, -.2, z ), ( r0 + .28, .2, z ), .011, s, 5 )
def head( c, yaw, y_ ):
	X = Matrix.Translation( Vector( c ) ) @ Matrix.Rotation( yaw, 4, 'Z' ); k = len( OBS ); box( ( 0, 0, 0 ), ( .34, .22, 1.02 ), y_, b=.02 )
	for i, col in enumerate( ( ( .10, .012, .01 ), ( .13, .075, .01 ), ( .01, .07, .035 ) ) ):
		z = .33 - i * .33; cyl( ( 0, -.105, z ), ( 0, -.122, z ), .105, mat( 'lens%d' % i, col, None, .12 ), 14 ); V = [ ( math.cos( a ) * .12, -.11 - d, z + math.sin( a ) * .12 - d * .08 ) for d in ( 0, .2 ) for a in np.linspace( -.35, math.pi + .35, 13 ) ]; put( V, [ ( i_, i_ + 1, i_ + 14, i_ + 13 ) for i_ in range( 12 ) ], y_, True ).modifiers.new( 's', 'SOLIDIFY' ).thickness = .008
	for o in OBS[ k: ]: o.data.transform( X )
def signal():
	g, y_ = paint( 'grey', ( .22, .235, .22 ), .36 ), paint( 'yellow', ( .55, .33, .025 ), .34 ); cyl( ( 0, 0, 0 ), ( 0, 0, .5 ), .19, g, 8, .15 ); cyl( ( 0, 0, .5 ), ( 0, 0, 6. ), .10, g, 8, .075 ); tube( [ ( 0, 0, 5.4 ), ( 0, -1., 5.75 ), ( 0, -2.6, 5.95 ), ( 0, -4.6, 6. ) ], [ .06, .052, .046, .04 ], g, 8 ); cyl( ( 0, 0, 6. ), ( 0, -2.6, 5.98 ), .012, g, 5 )
	head( ( 0, -4.4, 5.42 ), math.pi / 2, y_ ); head( ( 0, -.02, 3.6 ), math.pi / 2, y_ ); head( ( .02, .26, 3.6 ), math.pi, y_ ); box( ( .02, -.28, 2.6 ), ( .24, .42, .42 ), y_, b=.02 ); box( ( .145, -.28, 2.6 ), ( .01, .34, .34 ), black() ); box( ( 0, .17, 1.2 ), ( .16, .1, .3 ), g )
	box( ( 0, -2.1, 5.55 ), ( .02, 1.5, .34 ), paint( 'green', ( .015, .16, .06 ), .33 ) ); box( ( .16, .0, 3.0 ), ( .012, .9, .3 ), black() ); text( 'ONE WAY', .17, ( .17, .05, 2.99 ), ( math.pi / 2, 0, math.pi / 2 ), mat( 'white', ( .6, .6, .56 ), ( .3, .27, .22 ), .5 ) )
def cobra(): 
	g = paint( 'alu', ( .34, .35, .34 ), .33 ); cyl( ( 0, 0, 0 ), ( 0, 0, .9 ), .17, g, 8, .15 ); cyl( ( 0, 0, .9 ), ( 0, 0, 8.4 ), .10, g, 8, .065 ); tube( [ ( 0, 0, 8.0 ), ( 0, -.5, 8.55 ), ( 0, -1.4, 8.95 ), ( 0, -2.5, 9.05 ) ], .035, g, 6 ); cyl( ( 0, 0, 7.4 ), ( 0, -1.2, 8.85 ), .012, g, 5 )
	V = []; n = 10
	for t, w, h in ( ( 0, .05, .05 ), ( .12, .10, .08 ), ( .35, .16, .11 ), ( .62, .15, .10 ), ( .78, .05, .05 ) ): V += [ ( math.cos( a ) * w, -2.45 - t, 9.05 + math.sin( a ) * h * ( .5 if math.sin( a ) < 0 else 1 ) ) for a in np.arange( n ) * 2 * math.pi / n ]
	put( V, [ ( i * n + j, i * n + ( j + 1 ) % n, ( i + 1 ) * n + ( j + 1 ) % n, ( i + 1 ) * n + j ) for i in range( 4 ) for j in range( n ) ] + [ tuple( range( 4 * n, 5 * n ) ) ], g, True ); box( ( 0, -2.84, 9.0 ), ( .2, .3, .05 ), mat( 'lampglass', ( .35, .33, .25 ), None, .2 ) ); box( ( 0, .165, .5 ), ( .14, .02, .35 ), black() )
def subway():
	g, c = paint( 'subgreen', ( .018, .105, .05 ), .36 ), mat( 'granite', ( .30, .29, .28 ), ( .15, .15, .14 ), .8 ); L_, W_ = 5.2, 1.9
	for y in ( -W_ / 2, W_ / 2 ): box( ( 0, y, .1 ), ( L_, .2, .24 ), c, b=.02 )
	box( ( L_ / 2, 0, .1 ), ( .2, W_, .24 ), c, b=.02 )
	def rail( a, b ):
		a, b = np.array( a ), np.array( b ); k = np.linalg.norm( b - a )
		for z in ( .32, 1.18 ): tube( [ ( *a, z ), ( *b, z ) ], .022, g, 6 )
		for i in range( int( k / .125 ) + 1 ): p = a + ( b - a ) * i * .125 / k; cyl( ( *p, .3 ), ( *p, 1.2 ), .009, g, 4 )
		for i in range( int( k / 1.3 ) + 1 ): p = a + ( b - a ) * min( 1, i * 1.3 / k ); cyl( ( *p, .2 ), ( *p, 1.28 ), .032, g, 8 )
	rail( ( -L_ / 2, -W_ / 2 ), ( L_ / 2, -W_ / 2 ) ); rail( ( -L_ / 2, W_ / 2 ), ( L_ / 2, W_ / 2 ) ); rail( ( L_ / 2, -W_ / 2 ), ( L_ / 2, W_ / 2 ) )
	for y in ( -W_ / 2, W_ / 2 ):
		cyl( ( -L_ / 2, y, 0 ), ( -L_ / 2, y, 2.55 ), .055, g, 10 ); V = [ ( math.cos( a ) * math.sin( t ) * .2 - L_ / 2, math.sin( a ) * math.sin( t ) * .2 + y, 2.72 - math.cos( t ) * .2 ) for t in np.linspace( .05, 3.09, 9 ) for a in np.arange( 14 ) * math.pi / 7 ]; put( V, [ ( i * 14 + j, i * 14 + ( j + 1 ) % 14, ( i + 1 ) * 14 + ( j + 1 ) % 14, ( i + 1 ) * 14 + j ) for i in range( 8 ) for j in range( 14 ) ], mat( 'globe', ( .10, .30, .16 ) if y > 0 else ( .42, .42, .36 ), ( .12, .12, .09 ), .25 ), True )
	box( ( -L_ / 2, 0, 2.18 ), ( .06, W_, .42 ), black() ); text( 'SUBWAY', .26, ( -L_ / 2 - .035, 0, 2.18 ), ( math.pi / 2, 0, -math.pi / 2 ), mat( 'white', ( .6, .6, .56 ), ( .3, .27, .22 ), .5 ) )
	for i in range( 13 ): x = -L_ / 2 + .25 + i * .4; box( ( x, R.normal( 0, .05 ), .30 + R.random() * .05 ), ( .36, W_ + R.uniform( -.3, .25 ), .035 ), ply() if i % 3 else wood(), ( R.normal( 0, .03 ), R.normal( 0, .03 ), R.normal( 0, .05 ) ) ) if i not in ( 4, 9 ) else None
	box( ( 0, 0, .05 ), ( L_ - .2, W_ - .2, .04 ), black() )
def shed():
	s, g = steel(), paint( 'shedgreen', ( .022, .10, .065 ), .38 ); D = 2.6
	for x in ( -1.5, 1.5 ):
		for y in ( -D / 2, D / 2 ): cyl( ( x, y, 0 ), ( x, y, 2.7 ), .045, s, 8 ); box( ( x, y, .02 ), ( .25, .25, .04 ), wood() )
	for y in ( -D / 2, D / 2 ): beam( ( -1.55, y, 2.8 ), ( 1.55, y, 2.8 ), .1, .2, s )
	for a, b in ( ( ( -1.5, -D / 2, .5 ), ( 1.5, -D / 2, 2.5 ) ), ( ( 1.5, -D / 2, .5 ), ( -1.5, -D / 2, 2.5 ) ) ): cyl( a, b, .02, s, 6 )
	for x in np.linspace( -1.4, 1.4, 6 ): box( ( x, 0, 2.95 ), ( .09, D + .2, .12 ), wood() )
	for i in range( 10 ): box( ( -1.35 + i * .3, 0, 3.03 ), ( .285, D + .2, .04 ), wood(), ( 0, R.normal( 0, .01 ), R.normal( 0, .01 ) ) ) if i != 6 else None
	for x, h in ( ( -.77, 1.05 ), ( .77, 1.0 ) ): box( ( x, -D / 2 - .06, 3.0 + h / 2 ), ( 1.5, .03, h ), g, ( R.normal( 0, .04 ), R.normal( 0, .015 ), 0 ) )
	for x in ( -1.45, 0, 1.45 ): box( ( x, -D / 2 - .02, 3.5 ), ( .09, .05, 1.1 ), wood() )
def scaffold():
	s = steel()
	for z0 in ( 0, 2., 4. ):
		for x in ( -1.05, 1.05 ):
			for y in ( -.6, .6 ): cyl( ( x, y, z0 ), ( x, y, z0 + 2.02 ), .024, s, 6 )
			for z in ( .4, 1.1, 1.85 ): cyl( ( x, -.6, z0 + z ), ( x, .6, z0 + z ), .018, s, 6 )
		for y in ( -.6, .6 ): cyl( ( -1.05, y, z0 + .3 ), ( 1.05, y, z0 + 1.7 ), .012, s, 5 ); cyl( ( 1.05, y, z0 + .3 ), ( -1.05, y, z0 + 1.7 ), .012, s, 5 )
		for i in range( 4 ): box( ( 0, -.42 + i * .28, z0 + 1.92 ), ( 2.3, .25, .045 ), wood(), ( R.normal( 0, .01 ), R.normal( 0, .012 ), R.normal( 0, .02 ) ) )
	net = mat( 'net', ( .05, .16, .09 ), ( .13, .15, .11 ), .95 ); cloth( 14, 18, lambda u, v: ( -1.1 + 2.2 * u * ( 1 - .25 * ( 1 - v ) * math.sin( v * 9 ) ** 2 ), -.66 - .10 * math.sin( u * 9 + v * 5 ) * ( 1 - v * .5 ) - .1 * ( 1 - v ), 1.4 + 4.55 * v + .25 * math.sin( u * 13 ) * ( 1 - v ) ), net )
def mailbox():
	b = paint( 'blue', ( .025, .065, .22 ), .37 ); V = []; prof = [ ( -.26, .28 ), ( -.26, 1.0 ) ] + [ ( -.26 * math.cos( a ), 1.0 + .26 * math.sin( a ) ) for a in np.linspace( .3, math.pi - .3, 9 ) ] + [ ( .26, 1.0 ), ( .26, .28 ) ]; n = len( prof )
	for x in ( -.27, .27 ): V += [ ( x, p[ 0 ], p[ 1 ] ) for p in prof ]
	put( V, [ ( i, ( i + 1 ) % n, n + ( i + 1 ) % n, n + i )[ ::-1 ] for i in range( n ) ] + [ tuple( range( n ) ), tuple( range( 2 * n - 1, n - 1, -1 ) ) ], b, False )
	for x in ( -.22, .22 ):
		for y in ( -.21, .21 ): box( ( x, y, .14 ), ( .05, .05, .3 ), b )
	box( ( 0, -.262, 1.06 ), ( .42, .02, .10 ), black() ); box( ( 0, -.27, .62 ), ( .3, .012, .22 ), mat( 'white', ( .6, .6, .56 ), ( .3, .27, .22 ), .5 ) )
def newsbox():
	c = paint( 'red', ( .34, .03, .02 ), .40 ); box( ( 0, 0, .62 ), ( .46, .42, .78 ), c, b=.02 ); box( ( 0, 0, .12 ), ( .1, .1, .24 ), steel() ); box( ( 0, 0, .02 ), ( .42, .38, .03 ), steel() ); box( ( 0, -.215, .72 ), ( .36, .012, .4 ), mat( 'pane', ( .06, .07, .07 ), ( .16, .15, .13 ), .15, glass=True ) ); box( ( .1, -.05, 1.06 ), ( .14, .16, .12 ), steel() )
def booth():
	s = steel()
	for x in ( -.42, .42 ): box( ( x, .1, 1.1 ), ( .04, .78, 2.1 ), mat( 'pane', ( .06, .07, .07 ), ( .16, .15, .13 ), .15, glass=True ) ); box( ( x, -.3, 1.15 ), ( .06, .05, 2.3 ), s ); box( ( x, .5, 1.15 ), ( .06, .05, 2.3 ), s )
	box( ( 0, .5, 1.3 ), ( .84, .04, 1.4 ), s ); box( ( 0, .1, 2.3 ), ( .95, .9, .22 ), paint( 'blue2', ( .03, .10, .20 ), .4 ) ); box( ( 0, .36, 1.35 ), ( .28, .2, .5 ), black(), b=.02 ); box( ( 0, .30, .9 ), ( .7, .35, .03 ), s ); tube( [ ( .1, .25, 1.4 ), ( .16, .14, 1.05 ), ( .12, .10, .72 ), ( .1, .12, .60 ) ], .009, s, 5 ); box( ( .1, .12, .52 ), ( .05, .06, .2 ), black(), ( .3, .2, 0 ), .01 )
def shelter():
	s = steel(); gl = mat( 'pane', ( .06, .07, .07 ), ( .16, .15, .13 ), .15, glass=True )
	for x in ( -1.9, 0, 1.9 ): box( ( x, .6, 1.25 ), ( .08, .08, 2.5 ), s )
	for x in ( -1.9, 1.9 ): box( ( x, -.35, 1.25 ), ( .08, .08, 2.5 ), s ); box( ( x, .12, 1.25 ), ( .015, .85, 1.9 ), gl )
	for x in ( -.95, .95 ): box( ( x, .6, 1.3 ), ( 1.75, .015, 1.9 ), gl )
	box( ( 0, .1, 2.55 ), ( 4.1, 1.5, .12 ), s, ( .05, 0, 0 ) ); box( ( -.4, .3, .48 ), ( 2.2, .36, .05 ), wood() ); [ box( ( x, .3, .24 ), ( .05, .3, .48 ), s ) for x in ( -1.3, .5 ) ]; box( ( 1.95, .1, 1.3 ), ( .12, .9, 1.7 ), black() )
def hedgehog():
	s = rust()
	for e in ( ( .62, .62, 0 ), ( -.62, .62, 2.1 ), ( 0, .85, 4.2 ) ): d = Euler( e ).to_matrix() @ Vector( ( .85, 0, 0 ) ); beam( Vector( ( 0, 0, .62 ) ) - d, Vector( ( 0, 0, .62 ) ) + d, .13, .16, s )
def wire():
	s = mat( 'wire', ( .24, .23, .22 ), RUST, .6, .5 ); n = 700; t = np.arange( n ) / n; a = t * 2 * math.pi * 22; r = .42 + .03 * np.sin( a * .37 ); tube( np.stack( ( -2 + 4 * t + .1 * np.sin( a * 1.0 ), np.cos( a ) * r, .42 + np.sin( a ) * r * ( 1 + .05 * np.sin( t * 40 ) ) ), 1 ), .0055, s, 3 )
	for i in range( 0, n, 5 ): p = np.array( ( -2 + 4 * t[ i ] + .1 * math.sin( a[ i ] ), math.cos( a[ i ] ) * r[ i ], .42 + math.sin( a[ i ] ) * r[ i ] ) ); d = R.normal( 0, 1, 3 ); d /= np.linalg.norm( d ); put( [ p - d * .035, p + d * .035, p + np.cross( d, ( .3, .5, .8 ) ) * .008 ], [ ( 0, 1, 2 ), ( 2, 1, 0 ) ], s )
	for x in ( -2, 2 ): cyl( ( x, 0, 0 ), ( x, 0, 1.15 ), .02, rust(), 6 )
def sandbags():
	m = [ mat( 'jute%d' % i, c, [ x * .5 for x in c ], .95, 0, 6. ) for i, c in enumerate( ( ( .27, .215, .135 ), ( .22, .185, .12 ), ( .25, .22, .16 ) ) ) ]
	for k in range( 6 ):
		for i in range( 6 ):
			for y in ( ( -.16, .16 ) if k < 3 else ( 0, ) ): x = -1.42 + i * .54 + ( .27 if k % 2 else 0 ); bag( ( x + R.normal( 0, .02 ), y + R.normal( 0, .02 ), .08 + k * .145 ), ( .60, .36, .19 ), R.normal( 0, .09 ), m[ R.integers( 3 ) ] ) if not ( k == 5 and i in ( 0, 4 ) ) else None
def tent():
	m = mat( 'canvas', ( .095, .105, .055 ), ( .05, .055, .032 ), .95, 0, 1.6, .5, .25 ); L_, W_, h, e = 7., 4.6, 3., 1.7
	def f( u, v ):
		y = ( v * 2 - 1 ); s = abs( y ); x = ( u - .5 ) * L_; sag = .10 * ( math.sin( u * math.pi * 4 ) ** 2 ); k = .62; z = h - ( h - e ) * s / k - sag if s < k else e * ( 1 - ( s - k ) / ( 1 - k ) ); yy = math.copysign( W_ / 2 * min( 1, s / k ) + ( .06 * math.sin( u * 40 ) * max( 0, s - k ) * 3 ), y ); return ( x, yy, max( z, 0 ) )
	cloth( 28, 24, f, m )
	for x, open_ in ( ( -L_ / 2, True ), ( L_ / 2, False ) ):
		for sg in ( -1, 1 ):
			cloth( 8, 6, lambda u, v: ( x + ( .25 * math.sin( u * 7 ) * ( .5 if open_ else .15 ) ), sg * ( W_ / 2 * ( 1 - u * ( .45 if open_ else 1. ) ) ), ( e + ( h - e ) * ( u * ( .45 if open_ else 1. ) ) ) * v ), m )
	for x in ( -L_ / 2, 0, L_ / 2 ): cyl( ( x, 0, 0 ), ( x, 0, h + .1 ), .035, wood(), 6 )
	for x in np.linspace( -L_ / 2, L_ / 2, 5 ):
		for sg in ( -1, 1 ): cyl( ( x, sg * W_ / 2, e ), ( x, sg * ( W_ / 2 + 1.1 ), .02 ), .008, wood(), 4 )
def slab( seed, L_, W_ ):
	rr = np.random.default_rng( seed ); c = conc(); n = 13; A = np.sort( rr.uniform( 0, 2 * math.pi, n ) ); ed = [ ( math.cos( a ) * L_ / 2 * rr.uniform( .72, 1.08 ), math.sin( a ) * W_ / 2 * rr.uniform( .72, 1.08 ) ) for a in A ]; T = .22; V = []; rings = ( ( .0, 1. ), ( .35, 1.04 ), ( .7, .97 ), ( 1., 1.0 ) )
	for h, k in rings: V += [ ( x * k + rr.normal( 0, .03 ), y * k + rr.normal( 0, .03 ), h * T + rr.normal( 0, .008 ) ) for x, y in ed ]
	F = [ ( i * n + j, i * n + ( j + 1 ) % n, ( i + 1 ) * n + ( j + 1 ) % n, ( i + 1 ) * n + j ) for i in range( 3 ) for j in range( n ) ] + [ tuple( range( n - 1, -1, -1 ) ), tuple( range( 3 * n, 4 * n ) ) ]; put( V, F, c )
	for i in range( 9 ):
		y = -W_ / 2 * .8 + i * W_ * .2; x = L_ / 2 * .7; q = [ ( x, y, T * .5 ) ]
		for k in range( 5 ): p = q[ -1 ]; q.append( ( p[ 0 ] + .16, p[ 1 ] + rr.normal( 0, .05 ), p[ 2 ] + rr.normal( .02, .07 ) ) )
		tube( q, .009, rust(), 5 )
	for i in range( 14 ): a = rr.uniform( 0, 6.28 ); r = rr.uniform( .5, .72 ); s = rr.uniform( .08, .3 ); box( ( math.cos( a ) * L_ * r, math.sin( a ) * W_ * r, s * .3 ), ( s, s * rr.uniform( .5, 1 ), s * rr.uniform( .4, .9 ) ), c, tuple( rr.uniform( -.5, .5, 3 ) ), 0, s * .10 )
def girder():
	s = rust(); P = [ Vector( ( -2.6, 0, .12 ) ), Vector( ( -.9, .05, .2 ) ), Vector( ( .6, .25, .5 ) ), Vector( ( 2.1, .8, 1.15 ) ) ]
	for a, b in zip( P, P[ 1: ] ): beam( a, b, .2, .32, s )
	beam( ( -1.6, -1.1, .14 ), ( .3, 1.3, .75 ), .14, .22, s )
def brickheap():
	m = [ mat( 'br%d' % i, c, [ x * .55 for x in c ], .93, 0, 8. ) for i, c in enumerate( ( ( .24, .085, .05 ), ( .19, .075, .05 ), ( .28, .13, .085 ), ( .33, .31, .28 ) ) ) ]
	for i in range( 330 ): a = R.uniform( 0, 6.28 ); r = R.random() ** .7 * 1.35; h = max( 0, .62 * ( 1 - ( r / 1.35 ) ** 1.3 ) ) * R.uniform( .55, 1 ); box( ( math.cos( a ) * r, math.sin( a ) * r * .8, h + .03 ), ( .2, .095, .06 ) if i % 7 else ( .3, .22, .16 ), m[ R.integers( 4 ) if i % 7 else 3 ], tuple( R.uniform( -.9, .9, 3 ) + np.array( ( 0, 0, R.uniform( 0, 6 ) ) ) ), 0, .006 )
def hvac():
	g = mat( 'galv', ( .32, .33, .33 ), ( .15, .12, .09 ), .55, .4, 2., .42 ); box( ( 0, 0, .95 ), ( 3.2, 1.8, 1.4 ), g, b=.02 ); [ box( ( x, y, .12 ), ( .12, .12, .25 ), steel() ) for x in ( -1.4, 1.4 ) for y in ( -.75, .75 ) ]
	for x in ( -.8, .8 ): tube( [ ( x + math.cos( a ) * .55, math.sin( a ) * .55, 1.7 ) for a in np.linspace( 0, 2 * math.pi, 25 ) ], .05, g, 6 ); cyl( ( x, 0, 1.62 ), ( x, 0, 1.64 ), .55, black(), 20 ); [ box( ( x + math.cos( a ) * .27, math.sin( a ) * .27, 1.69 ), ( .5, .16, .012 ), g, ( .3, 0, a ) ) for a in ( .3, 1.87, 3.44, 5.01 ) ]
	for z in np.arange( .5, 1.55, .09 ): box( ( 0, -.915, z ), ( 2.7, .04, .05 ), g, ( .5, 0, 0 ) )
	tube( [ ( 1.6, 0, 1. ), ( 2.3, 0, 1. ), ( 2.7, 0, .9 ), ( 2.8, 0, .5 ), ( 2.8, 0, 0 ) ], .3, g, 10 )
def stairhouse():
	b = mat( 'brick', ( .26, .11, .07 ), ( .13, .07, .05 ), .93, 0, 1.4 ); box( ( 0, 0, 1.45 ), ( 3., 4., 2.9 ), b ); box( ( 0, 0, 2.97 ), ( 3.3, 4.3, .14 ), mat( 'tar', ( .10, .095, .09 ), ( .045, .045, .042 ), .95 ) ); box( ( 0, -2.02, 1.08 ), ( 1., .06, 2.1 ), paint( 'doorgrey', ( .17, .18, .18 ), .45 ) ); box( ( 0, -2.0, 1.1 ), ( 1.16, .05, 2.24 ), steel() ); [ cyl( ( x, 1.2, 2.9 ), ( x, 1.2, 4.0 ), .12, steel(), 8 ) for x in ( -.7, .5 ) ]; cyl( ( 1.1, -1.4, 3. ), ( 1.1, -1.4, 6.6 ), .025, steel(), 6 ); [ cyl( ( 1.1 - .7, -1.4, z ), ( 1.1 + .7, -1.4, z ), .01, steel(), 4 ) for z in ( 5.2, 5.6, 6., 6.4 ) ]
def qsign():
	w = mat( 'white', ( .6, .6, .56 ), ( .3, .27, .22 ), .5 ); r = mat( 'signred', ( .40, .02, .015 ), ( .2, .05, .03 ), .5 )
	for x in ( -.8, .8 ): box( ( x, .04, 1.05 ), ( .07, .07, 2.1 ), wood() )
	box( ( 0, 0, 1.45 ), ( 1.9, .03, 1.15 ), w ); box( ( 0, -.02, 1.83 ), ( 1.9, .012, .36 ), r ); q = ( math.pi / 2, 0, 0 ); text( 'WARNING', .30, ( 0, -.028, 1.83 ), q, w ); k = black(); text( 'QUARANTINE ZONE', .185, ( 0, -.018, 1.50 ), q, k ); text( 'INFECTED AREA', .185, ( 0, -.018, 1.27 ), q, k ); text( 'DO NOT ENTER', .185, ( 0, -.018, 1.04 ), q, r )
def bodybag():
	m = mat( 'bag', ( .022, .024, .024 ), ( .055, .05, .04 ), .5 ); V, F = [], []; n = 14; W_ = ( .10, .16, .20, .30, .33, .30, .26, .20, .14, .15, .08 ); H_ = ( .10, .22, .24, .22, .26, .24, .22, .16, .13, .22, .08 )
	for i, ( w, h ) in enumerate( zip( W_, H_ ) ): V += [ ( ( i / 10 - .5 ) * 1.95, math.cos( a ) * w * ( 1 + .05 * math.sin( a * 5 + i ) ), max( .005, h / 2 + math.sin( a ) * h / 2 + R.normal( 0, .008 ) ) ) for a in np.arange( n ) * 2 * math.pi / n ]
	F = [ ( i * n + j, i * n + ( j + 1 ) % n, ( i + 1 ) * n + ( j + 1 ) % n, ( i + 1 ) * n + j ) for i in range( 10 ) for j in range( n ) ] + [ tuple( range( n - 1, -1, -1 ) ), tuple( range( 10 * n, 11 * n ) ) ]; put( V, F, m, True ); box( ( 0, 0, .25 ), ( 1.6, .012, .012 ), steel() )
def dumpster():
	g = paint( 'dgreen', ( .02, .11, .06 ), .42 ); W_, D, H_ = 1.9, 1.15, 1.2
	for y, a in ( ( -D / 2, .08 ), ( D / 2, 0 ) ): box( ( 0, y, .75 ), ( W_, .03, H_ - .1 ), g, ( a, 0, 0 ) )
	for x in ( -W_ / 2, W_ / 2 ): box( ( x, 0, .75 ), ( .03, D, H_ - .1 ), g )
	box( ( 0, 0, .22 ), ( W_, D, .04 ), g ); [ box( ( x, -D / 2 - .03, .75 ), ( .06, .05, H_ - .15 ), g, ( .08, 0, 0 ) ) for x in ( -.6, 0, .6 ) ]; [ box( ( x, 0, 1.02 ), ( .14, D * .9, .1 ), g ) for x in ( -W_ / 2 - .07, W_ / 2 + .07 ) ]; k = black(); box( ( -.48, .02, 1.34 ), ( .94, D + .1, .03 ), k, ( .02, 0, 0 ) ); box( ( .48, .55, 1.72 ), ( .94, .04, D * .8 ), k, ( .35, 0, 0 ) ); [ cyl( ( x, y - .03, .08 ), ( x, y + .03, .08 ), .08, k, 10 ) for x in ( -.8, .8 ) for y in ( -.45, .45 ) ]
	for i in range( 12 ): bag( ( R.uniform( -.75, .75 ), R.uniform( -.4, .4 ), R.uniform( .5, 1.15 ) ), ( .5, .42, .38 ), R.uniform( 0, 3 ), mat( 'binbag', ( .02, .02, .022 ), ( .05, .05, .05 ), .35 ) if i % 4 else ply() )
def rack():  # a bent parking sign and meter
	s = steel(); tube( [ ( 0, 0, 0 ), ( .02, 0, 1. ), ( .10, .03, 2. ), ( .22, .06, 2.7 ) ], .03, s, 6 ); w = mat( 'white', ( .6, .6, .56 ), ( .3, .27, .22 ), .5 ); box( ( .17, .0, 2.4 ), ( .32, .012, .46 ), w, ( 0, .16, 0 ) ); text( 'NO\nSTANDING', .065, ( .17, -.012, 2.44 ), ( math.pi / 2, .16, 0 ), mat( 'signred', ( .40, .02, .015 ), ( .2, .05, .03 ), .5 ) ); cyl( ( .5, 0, 0 ), ( .5, 0, 1.1 ), .03, s, 8 ); box( ( .5, 0, 1.28 ), ( .17, .12, .34 ), black(), ( 0, .08, 0 ), .03 )
def escape():  # one storey of an iron fire escape: landing, rail and the steep flight up to the next
	m = paint( 'ironblack', ( .028, .028, .026 ), .46 ); W_, D, H_ = 3.6, 1.05, 3.6
	for i in range( 13 ): box( ( 0, -.06 - i * .08, 0 ), ( W_, .035, .012 ), m )
	for x in ( -W_ / 2, -W_ / 6, W_ / 6, W_ / 2 ): box( ( x, -D / 2, -.03 ), ( .05, D, .05 ), m ); cyl( ( x, -D + .05, -.05 ), ( x, 0, -.95 ), .016, m, 6 )
	for z in ( .32, .95 ): tube( [ ( -W_ / 2, 0, z ), ( -W_ / 2, -D, z ), ( W_ / 2, -D, z ), ( W_ / 2, 0, z ) ], .014, m, 5 )
	for x in np.linspace( -W_ / 2, W_ / 2, 28 ): cyl( ( x, -D, 0 ), ( x, -D, .95 ), .008, m, 4 )
	for y in np.linspace( -D, 0, 8 ): [ cyl( ( x, y, 0 ), ( x, y, .95 ), .008, m, 4 ) for x in ( -W_ / 2, W_ / 2 ) ]
	a, b = np.array( ( -1.45, -.62, .0 ) ), np.array( ( .95, -.62, H_ ) )
	for y in ( -.24, .24 ): o = np.array( ( 0, y, 0 ) ); cyl( a + o, b + o, .028, m, 5 ); cyl( a + o + ( 0, 0, .85 ), b + o + ( 0, 0, .85 ), .013, m, 5 ); [ cyl( a + ( b - a ) * t + o, a + ( b - a ) * t + o + ( 0, 0, .85 ), .009, m, 4 ) for t in np.linspace( .04, .96, 6 ) ]
	for t in np.linspace( .04, .97, 15 ): p = a + ( b - a ) * t; box( tuple( p ), ( .16, .46, .014 ), m )
def bench():
	i, w = paint( 'ironblack', ( .028, .028, .026 ), .46 ), wood()
	for x in ( -.95, 0, .95 ): tube( [ ( x, -.24, 0 ), ( x, -.26, .42 ), ( x, .16, .40 ), ( x, .30, .86 ) ], .022, i, 6 ); cyl( ( x, .14, .40 ), ( x, .26, 0 ), .022, i, 6 ); tube( [ ( x, -.26 + .13 * math.cos( t ), .56 + .13 * math.sin( t ) ) for t in np.linspace( 0, 6.28, 13 ) ], .012, i, 5 )
	for k in range( 4 ): box( ( 0, -.20 + k * .11, .44 ), ( 2.1, .085, .032 ), w, ( 0, 0, R.normal( 0, .004 ) ) )
	for k in range( 3 ): box( ( 0, .20 + k * .035, .56 + k * .12 ), ( 2.1, .028, .09 ), w, ( -.29, 0, 0 ) ) if k != 1 else box( ( -.3, .235, .68 ), ( 1.4, .028, .09 ), w, ( -.29, .03, 0 ) )
def winac():
	g = mat( 'acbeige', ( .38, .35, .28 ), ( .17, .11, .06 ), .6, .1, 4., .42 ); box( ( 0, -.18, .2 ), ( .62, .5, .4 ), g, b=.015 )
	for z in np.arange( .06, .36, .035 ): box( ( 0, -.435, z ), ( .54, .012, .016 ), black() )
	for x in ( -.312, .312 ): [ box( ( x, -.18, z ), ( .008, .34, .014 ), black() ) for z in np.arange( .10, .32, .045 ) ]
	box( ( 0, .0, -.02 ), ( .8, .1, .04 ), steel() ); [ box( ( x, .0, .2 ), ( .16, .02, .4 ), ply() ) for x in ( -.39, .39 ) ]
def awning():  # canvas over a shop, faded in stripes, torn by twenty winters
	a, b, s = mat( 'cana', ( .16, .035, .03 ), ( .075, .03, .025 ), .95, 0, 1.4, .5, .3 ), mat( 'canb', ( .33, .30, .24 ), ( .16, .145, .11 ), .95, 0, 1.4, .5, .3 ), steel(); W_, D, H_ = 3.4, 1.15, .95
	for i in range( 10 ):
		x0 = -W_ / 2 + i * W_ / 10; gone = R.random() < .25; end = R.uniform( .25, .75 ) if gone else 1.
		cloth( 3, 8, lambda u, v: ( x0 + u * W_ / 10, -D * v * end, H_ * ( 1 - v * end ) - .10 * math.sin( v * end * math.pi ) * ( .6 + .4 * math.sin( i * 2.1 ) ) + ( .03 * math.sin( u * 9 + i ) if gone else 0 ) ), a if i % 2 else b, .006 )
		if not gone: cloth( 2, 2, lambda u, v: ( x0 + u * W_ / 10, -D - .02 * v * math.sin( i ), -.24 * v * ( .7 + .3 * math.sin( u * 3.14 ) ) ), a if i % 2 else b, .006 )
	tube( [ ( -W_ / 2, 0, 0 ), ( -W_ / 2, -D, 0 ), ( W_ / 2, -D, 0 ), ( W_ / 2, 0, 0 ) ], .016, s, 6 ); [ cyl( ( x, 0, H_ ), ( x, -D, 0 ), .012, s, 5 ) for x in ( -W_ / 2, 0, W_ / 2 ) ]
KIT = dict( escape=( escape, 3600 ), bench=( bench, 900 ), winac=( winac, 420 ), awning=( awning, 1500 ), tank=( tank, 9000 ), signal=( signal, 3600 ), cobra=( cobra, 1200 ), subway=( subway, 5200 ), shed=( shed, 1500 ), scaffold=( scaffold, 2400 ), mailbox=( mailbox, 500 ), newsbox=( newsbox, 300 ), booth=( booth, 500 ), shelter=( shelter, 600 ), hedgehog=( hedgehog, 400 ), wire=( wire, 4600 ), sandbags=( sandbags, 7000 ), tent=( tent, 3200 ), slab=( lambda: slab( 3, 2.6, 1.9 ), 1400 ), slab2=( lambda: slab( 8, 3.6, 2.2 ), 1400 ), girder=( girder, 400 ), brickheap=( brickheap, 4000 ), hvac=( hvac, 2200 ), stairhouse=( stairhouse, 600 ), qsign=( qsign, 2600 ), bodybag=( bodybag, 500 ), dumpster=( dumpster, 3200 ), rack=( rack, 1100 ) )
def build( n ): KIT[ n ][ 0 ](); return OBS
