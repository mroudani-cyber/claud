# The small things: forest floor, camp, garden, shore, and where the animals are.
from kit import *
import wildlife as W
KINDS = set()
def names_in( model ):
	with bpy.data.libraries.load( f'{ RAW }/models/{ model }/{ model }.blend', link=False ) as ( a, b ): return list( a.objects )
def auto( model, lod=1, pick=None, limit=8 ):
	"""every variant of a scanned plant or rock, at the wanted level of detail"""
	n = [ x for x in names_in( model ) if not any( k in x and k not in model for k in ( 'UV', 'geometry_nodes', 'branches', 'leaves', 'collider' ) ) and ( pick is None or pick in x ) ]; l = [ x for x in n if x.endswith( f'LOD{ lod }' ) ] or [ x for x in n if x.endswith( 'LOD0' ) ] or [ x for x in n if 'LOD' not in x ]; KINDS.update( x.split( '_LOD' )[ 0 ] for x in l[ :limit ] ); return asset( model, l[ :limit ], model )
def tint( col, sat=1., value=1., hue=.5 ):
	for m in { s.material for o in col.objects for s in o.material_slots if s.material }:
		nt = m.node_tree
		for p in [ n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED' ]:
			i = p.inputs[ 'Base Color' ]
			if i.is_linked: h_ = nt.nodes.new( 'ShaderNodeHueSaturation' ); h_.inputs[ 'Hue' ].default_value = hue; h_.inputs[ 'Saturation' ].default_value = sat; h_.inputs[ 'Value' ].default_value = value; s = i.links[ 0 ].from_socket; nt.links.new( s, h_.inputs[ 'Color' ] ); nt.links.new( h_.outputs[ 0 ], i )
	return col
_an = {}
def animal( name, at, yaw=0., z=None, s=1., bank=0., pitch=0. ):
	"""a real animal from build/animals: museum scans and artists' models"""
	KINDS.add( name )
	if name not in _an:
		with bpy.data.libraries.load( os.path.dirname( RAW ) + f'/build/animals/{ name }.blend', link=False ) as ( a, b ): b.objects = list( a.objects )
		_an[ name ] = [ o for o in b.objects if o ]
	M = Matrix.Translation( ( at[ 0 ], at[ 1 ], float( ground( *at[ :2 ] ) ) if z is None else z ) ) @ Matrix.Rotation( yaw, 4, 'Z' ) @ Matrix.Rotation( pitch, 4, 'Y' ) @ Matrix.Rotation( bank, 4, 'X' ) @ Matrix.Scale( s, 4 )
	for o in _an[ name ]: q = o.copy(); scene.collection.objects.link( q ); q.matrix_world = M
_p = {}
def prop( model, at, yaw=0., s=1., tilt=( 0, 0 ), z=None, only=None ):
	"""a whole made object, all its parts kept together"""
	KINDS.add( model )
	if model not in _p:
		with bpy.data.libraries.load( f'{ RAW }/models/{ model }/{ model }.blend', link=False ) as ( a, b ): b.objects = [ n for n in a.objects if not only or n in only ]
		tmp = bpy.data.collections.new( model ); [ tmp.objects.link( o ) for o in b.objects if o and o.type == 'MESH' ]; scene.collection.children.link( tmp ); bpy.context.view_layer.update(); L = [ ( o, o.matrix_world.copy() ) for o in tmp.objects ]; lo = np.min( [ np.min( [ m @ Vector( c ) for c in o.bound_box ], 0 ) for o, m in L ], 0 ); hi = np.max( [ np.max( [ m @ Vector( c ) for c in o.bound_box ], 0 ) for o, m in L ], 0 ); scene.collection.children.unlink( tmp ); _p[ model ] = L, Matrix.Translation( ( -( lo[ 0 ] + hi[ 0 ] ) / 2, -( lo[ 1 ] + hi[ 1 ] ) / 2, -lo[ 2 ] ) )
	L, c = _p[ model ]; M = Matrix.Translation( ( at[ 0 ], at[ 1 ], ( float( ground( *at[ :2 ] ) ) if z is None else z ) ) ) @ Matrix.Rotation( yaw, 4, 'Z' ) @ Matrix.Rotation( tilt[ 0 ], 4, 'X' ) @ Matrix.Rotation( tilt[ 1 ], 4, 'Y' ) @ Matrix.Scale( s, 4 )
	for o, m in L: q = o.copy(); q.parent = None; [ q.modifiers.remove( k ) for k in list( q.modifiers ) if k.type in ( 'NODES', 'COLLISION' ) ]; scene.collection.objects.link( q ); q.matrix_world = M @ c @ m
def mushrooms():
	m, nt, o = mat( 'shroom' ); c = nd( nt, 'Attribute', attribute_name='col' ).outputs[ 'Color' ]; finish( nt, o, c, .42, noi( nt, 160 ), .001, extra={ 'Subsurface Weight': .25, 'Subsurface Scale': .004 } ); out = []
	for cap, spots, R, H in ( ( ( .42, .018, .008 ), 1, .055, .10 ), ( ( .30, .15, .055 ), 0, .06, .07 ), ( ( .58, .40, .20 ), 0, .032, .085 ) ):
		for v in range( 2 ):
			pr = [ ( .013, 0 ), ( .011, .03 ), ( .009, H * .7 ), ( .010, H * .95 ), ( R * .96, H * .93 ), ( R, H * .97 ), ( R * .93, H * 1.12 ), ( R * .72, H + R * .48 ), ( R * .4, H + R * .66 ), ( .001, H + R * .72 ) ]; a = np.arange( 24 ) / 24 * 6.2832; V = np.concatenate( [ np.c_[ r * np.cos( a ) + z * .1 * v, r * np.sin( a ), np.full( 24, z ) ] for r, z in pr ] ); F = [ ( k * 24 + q, k * 24 + ( q + 1 ) % 24, ( k + 1 ) * 24 + ( q + 1 ) % 24, ( k + 1 ) * 24 + q ) for k in range( 9 ) for q in range( 24 ) ]; C = np.concatenate( [ np.tile( ( .72, .66, .56 ) if k < 5 else cap, ( 24, 1 ) ) for k in range( 10 ) ] ).astype( float )
			if spots:
				for _ in range( 16 ): q = rng.integers( 144, 240 ); C[ q ] = ( .85, .8, .7 )
			x = mesh( 's', V, F, m ); x.data.attributes.new( 'col', 'FLOAT_COLOR', 'POINT' ).data.foreach_set( 'color', np.c_[ C, np.ones( len( C ) ) ].astype( np.float32 ).ravel() ); out.append( x ); KINDS.add( f'mushroom_{ len( out ) }' )
	return own( out, 'shroom' )
def leaves():
	out = []
	for i, c in enumerate( ( ( .30, .10, .02 ), ( .34, .20, .035 ), ( .16, .075, .03 ), ( .12, .13, .03 ) ) ):
		V = []; F = []
		for k, t in enumerate( np.linspace( 0, 1, 7 ) ):
			w = .34 * math.sin( math.pi * min( t * .9 + .06, 1 ) ) ** .8; V += [ ( t - .5, s * w, .10 * abs( s ) * ( 1 + i * .5 ) + .16 * ( t - .5 ) ** 2 + .03 * math.sin( t * 9 + s ) ) for s in ( -1, 0, 1 ) ]
		F = [ ( k * 3 + j, k * 3 + j + 1, k * 3 + j + 4, k * 3 + j + 3 ) for k in range( 6 ) for j in range( 2 ) ]; out.append( mesh( 'l', V, F, leaf_mat( f'litter{ i }', c, .4, .2, .6 ) ) ); KINDS.add( f'fallen_leaf_{ i }' )
	return own( out, 'litter' )
def forest_floor( cam, tgt, half, ok, far=45 ):
	fo = lambda x, y: ok( x, y ) * mask( 'forest', x, y ); see = lambda p, n=0: ( lambda q: q[ np.hypot( q[ :, 0 ] - cam[ 0 ], q[ :, 1 ] - cam[ 1 ] ) > n ] )( frustum( p, cam, tgt, half, 0, far, 3 ) )
	def lay( name, c, sp, d, s0, s1, sink=0., tilt=.1, near=0, fn=fo ): p = see( scatter( sp, lambda x, y: fn( x, y ) * d, cam=cam, far=far ), near ); s = rng.uniform( s0, s1, len( p ) ); p[ :, 2 ] -= sink * s; len( p ) and instance( name, c, p, s, np.c_[ rng.normal( 0, tilt, ( len( p ), 2 ) ), rng.random( len( p ) ) * 6.28 ] )
	p = see( scatter( .13, lambda x, y: fo( x, y ) * .75, cam=cam, far=16 ) ); p[ :, 2 ] += .008; instance( 'leaf_litter', leaves(), p, rng.uniform( .035, .085, len( p ) ), np.c_[ rng.normal( 0, .4, ( len( p ), 2 ) ), rng.random( len( p ) ) * 6.28 ] )
	lay( 'mushrooms', mushrooms(), .8, .16, .7, 1.7, .01, .12, 1.5 )
	for model, sp, d, s0, s1, sink, near in ( ( 'dry_branches_medium_01', 2.2, .22, .7, 1.3, 0, 2 ), ( 'bark_debris_01', 1.6, .22, .8, 1.5, 0, 2 ), ( 'dead_tree_trunk', 17, .5, .7, 1.1, .05, 6 ), ( 'dead_tree_trunk_02', 15, .5, .7, 1.1, .05, 6 ), ( 'tree_stump_01', 13, .45, .7, 1.2, .04, 5 ), ( 'tree_stump_02', 14, .45, .6, 1.1, .04, 5 ), ( 'root_cluster_01', 9, .35, .8, 1.3, .03, 4 ), ( 'pine_roots', 9, .35, .7, 1.2, .03, 4 ), ( 'moss_01', 1.5, .3, .8, 1.8, .01, 1.5 ), ( 'fir_sapling', 5, .3, .5, 1.3, .02, 4 ), ( 'pine_sapling_small', 5, .3, .5, 1.3, .02, 4 ), ( 'nettle_plant', 2.2, .22, .8, 1.3, .02, 3 ), ( 'weed_plant_02', 1.0, .3, .9, 1.8, .01, 1 ) ): lay( model, tint( auto( model ), .45 if 'root' in model else 1, .8 if 'root' in model else 1.1 ), sp, d, s0, s1, sink, .06, near )
	for model, sp, d, s0, s1 in ( ( 'wild_rooibos_bush', 5, .10, .8, 1.6 ), ( 'flower_ursinia', .9, .10, .8, 1.5 ), ( 'flower_heliophila', 3, .10, .5, .9 ), ( 'shrub_01', 1.6, .15, 1, 2 ), ( 'shrub_03', 1.6, .15, 1, 2 ), ( 'searsia_lucida', 11, .16, .7, 1.2 ) ): lay( model, auto( model ), sp, d, s0, s1, .01, .05, 2.5, lambda x, y: ok( x, y ) * ( 1 - .7 * mask( 'forest', x, y ) ) )
def tent( at, yaw, cloth ):
	V, F = [], []; n, m = 22, 26; KINDS.add( 'tent' )
	for i in range( n + 1 ):
		y = ( i / n - .5 ) * 3.
		for j in range( m + 1 ):
			t = j / m * 2 - 1; s = abs( t ); x = 1.25 * t; z = 1.75 * ( 1 - s ) - .16 * math.sin( s * math.pi ) * ( 1 - .5 * abs( 2 * i / n - 1 ) ) - .06 * ( 1 - ( 2 * i / n - 1 ) ** 2 ) + .012 * math.sin( y * 9 + t * 7 ) * s; V.append( ( x, y, z + .03 ) )
	F = [ ( i * ( m + 1 ) + j, i * ( m + 1 ) + j + 1, ( i + 1 ) * ( m + 1 ) + j + 1, ( i + 1 ) * ( m + 1 ) + j ) for i in range( n ) for j in range( m ) ]; M = Matrix.Translation( ( *at, float( ground( *at ) ) ) ) @ Matrix.Rotation( yaw, 4, 'Z' ); o = mesh( 'tent', V, F, cloth ); o.matrix_world = M; o.modifiers.new( 's', 'SOLIDIFY' ).thickness = .012
	return M
def rods( name, segs, m, r=.03 ):
	H = Heap(); a = np.arange( 10 ) / 10 * 6.2832; KINDS.add( name )
	for p, q, *k in segs: p, q = Vector( p ), Vector( q ); R = ( q - p ).to_track_quat( 'Z', 'Y' ).to_matrix(); rr = k[ 0 ] if k else r; L = ( q - p ).length; H.add( np.array( [ p + R @ Vector( ( rr * ( 1 - .12 * t ) * math.cos( b ), rr * ( 1 - .12 * t ) * math.sin( b ), L * t ) ) for t in ( 0, .5, 1 ) for b in a ] ), [ ( i * 10 + j, i * 10 + ( j + 1 ) % 10, ( i + 1 ) * 10 + ( j + 1 ) % 10, ( i + 1 ) * 10 + j ) for i in range( 2 ) for j in range( 10 ) ] )
	return H.build( name, m )
def boat( at, yaw, wood, z=None, tilt=0. ):
	H = Heap(); KINDS.add( 'rowing_boat' ); L = 4.2; pr = lambda t, k: ( ( t - .5 ) * L + .25 * k * ( 1 if t > .5 else -.4 ) * abs( 2 * t - 1 ) ** 3, ( .78 * math.sin( math.pi * min( t * .86 + .12, 1 ) ) ** .65 ) * ( .35 + .65 * k ** .6 ), .04 + .52 * k + .22 * k * ( 2 * t - 1 ) ** 2 )
	for s in ( 1, -1 ):
		for k in range( 5 ):  # lapped planks
			V = []; n = 24
			for i in range( n + 1 ):
				for kk, o_ in ( ( k / 5, .012 ), ( ( k + 1.12 ) / 5, 0 ), ( ( k + 1.12 ) / 5, -.018 ), ( k / 5, -.006 ) ): x, y, z_ = pr( i / n, min( kk, 1 ) ); V.append( ( x, s * ( y + o_ ), z_ ) )
			H.add( np.array( V ), [ ( i * 4 + j, i * 4 + ( j + 1 ) % 4, ( i + 1 ) * 4 + ( j + 1 ) % 4, ( i + 1 ) * 4 + j ) for i in range( n ) for j in range( 4 ) ] )
	ks = np.linspace( 0, 1, 8 ); tv = [ ( pr( 0, k )[ 0 ] + e_, s * pr( 0, k )[ 1 ], pr( 0, k )[ 2 ] ) for e_ in ( 0, .04 ) for k in ks for s in ( -1, 1 ) ]; H.add( np.array( tv ), [ ( b + i * 2, b + i * 2 + 1, b + i * 2 + 3, b + i * 2 + 2 ) for b in ( 0, 16 ) for i in range( 7 ) ] + [ ( 14, 15, 31, 30 ) ] )  # the flat stern
	for s in ( 1, -1 ):  # gunwale
		R_ = [ pr( i / 24, 1 ) for i in range( 25 ) ]; H.add( np.array( [ ( x, s * ( y + a ), z_ + b ) for x, y, z_ in R_ for a, b in ( ( -.03, -.01 ), ( .035, -.01 ), ( .035, .035 ), ( -.03, .035 ) ) ] ), [ ( i * 4 + j, i * 4 + ( j + 1 ) % 4, ( i + 1 ) * 4 + ( j + 1 ) % 4, ( i + 1 ) * 4 + j ) for i in range( 24 ) for j in range( 4 ) ] )
	for i in range( 5 ): H.add( *block( ( L * .8, .13, .03 ), ( 0, ( i - 2 ) * .13, .06 ), wear=.004 ) )
	for x in ( -1.1, 0, 1.0 ): H.add( *block( ( .24, 1.36 if x == 0 else 1.2, .035 ), ( x, 0, .40 ), wear=.006 ) )
	o = H.build( 'boat', wood ); o.matrix_world = Matrix.Translation( ( *at, float( ground( *at ) ) if z is None else z ) ) @ Matrix.Rotation( yaw, 4, 'Z' ) @ Matrix.Rotation( tilt, 4, 'X' ); return o
def camp( cx, cy, wood ):
	m, nt, o = mat( 'canvas' ); finish( nt, o, mixc( nt, noi( nt, 1.4 ), ( .15, .115, .07, 1 ), ( .31, .25, .165, 1 ) ), .9, noi( nt, 220 ), .002 ); g = lambda x, y, z=0: ( cx + x, cy + y, float( ground( cx + x, cy + y ) ) + z ); T = tent( ( cx - 2.6, cy + 2.4 ), .7, m ); p = lambda *v: T @ Vector( v ); rods( 'tent_poles', [ ( p( s * -.12, e, 1.95 ), p( s * .75, e, 0 ), .028 ) for e in ( -1.52, 1.52 ) for s in ( 1, -1 ) ] + [ ( p( 0, -1.7, 1.79 ), p( 0, 1.7, 1.79 ), .03 ) ], wood ); r_, nt, o = mat( 'rope' ); finish( nt, o, ( .34, .25, .14, 1 ), .9 ); rods( 'guy_ropes', [ ( p( 0, s * 1.6, 1.78 ), p( 0, s * 3.0, .02 ), .008 ) for s in ( 1, -1 ) ], r_ )
	prop( 'stone_fire_pit', ( cx, cy ) ); prop( 'tree_stump_01', ( cx + 1.5, cy + .7 ), .4, .55 ); prop( 'tree_stump_02', ( cx - .5, cy - 1.8 ), 2, .5 ); prop( 'wooden_stool_01', ( cx + .9, cy - 1.4 ), .5 ); prop( 'wine_barrel_01', ( cx + 2.9, cy + 2.3 ), .2 ); prop( 'wooden_crate_01', ( cx + 3.0, cy + 1.2 ), .3 ); prop( 'wooden_bucket_01', ( cx + 2.0, cy - .9 ), 1 ); prop( 'wicker_basket_01', ( cx - 1.7, cy - .9 ), .7 ); prop( 'rusted_spade_01', ( cx + 3.25, cy + 2.7 ), 0, 1, ( -.2, 0 ) ); prop( 'wooden_axe', ( cx + 1.42, cy + .72 ), .6, 1.1, ( .75, 0 ), g( 1.5, .7, .25 )[ 2 ] ); prop( 'treasure_chest', ( cx - 1.1, cy + 2.6 ), .4, .8 )
	top = g( 0, 0, 1.45 ); rods( 'cooking_tripod', [ ( g( 1.0 * math.cos( a ), 1.0 * math.sin( a ) ), ( top[ 0 ] - .12 * math.cos( a ), top[ 1 ] - .12 * math.sin( a ), top[ 2 ] + .15 ), .024 ) for a in ( .3, 2.4, 4.5 ) ] + [ ( top, g( 0, 0, .86 ), .006 ) ], wood ); ir, nt, o = mat( 'iron' ); finish( nt, o, mixc( nt, noi( nt, 30 ), ( .03, .028, .026, 1 ), ( .10, .06, .04, 1 ) ), .55, noi( nt, 60 ), .002, extra={ 'Metallic': .8 } ); a = np.arange( 32 ) / 32 * 6.2832; pr = [ ( .02, 0 ), ( .14, .02 ), ( .19, .10 ), ( .18, .20 ), ( .16, .24 ), ( .18, .26 ), ( .17, .26 ), ( .15, .23 ), ( .17, .10 ), ( .02, .03 ) ]; q = g( 0, 0, .60 ); mesh( 'cauldron', np.concatenate( [ np.c_[ r * np.cos( a ) + q[ 0 ], r * np.sin( a ) + q[ 1 ], np.full( 32, z + q[ 2 ] ) ] for r, z in pr ] ), [ ( k * 32 + j, k * 32 + ( j + 1 ) % 32, ( k + 1 ) * 32 + ( j + 1 ) % 32, ( k + 1 ) * 32 + j ) for k in range( 9 ) for j in range( 32 ) ], ir ); KINDS.add( 'cauldron' )
	logs = []; [ logs.append( ( g( .33 * math.cos( a ), .33 * math.sin( a ), .06 ), g( .03 * math.cos( a ), .03 * math.sin( a ), .30 ), .04 ) ) for a in np.arange( 7 ) * .9 ]; bark = scan_mat( 'bark', 'pine_bark', .8, .02 ); rods( 'firewood', logs, bark ); stack = [ ( g( 3.4 + .0 * j, -1.6 + ( j + ( .5 if k % 2 else 0 ) ) * .17, .09 + k * .145 ), g( 4.25, -1.6 + ( j + ( .5 if k % 2 else 0 ) ) * .17, .09 + k * .145 ), rng.uniform( .07, .088 ) ) for k in range( 5 ) for j in range( 9 - k ) ]; rods( 'log_stack', stack, bark )
	fm, nt, o = mat( 'flame' ); em = nd( nt, 'Emission' ); em.inputs[ 0 ].default_value = ( 1, .30, .05, 1 ); em.inputs[ 1 ].default_value = 14; tr = nd( nt, 'BsdfTransparent' ); mx = nd( nt, 'MixShader' ); nt.links.new( rmp( nt, noi( nt, 9 ), .42, .62 ), mx.inputs[ 0 ] ); nt.links.new( tr.outputs[ 0 ], mx.inputs[ 1 ] ); nt.links.new( em.outputs[ 0 ], mx.inputs[ 2 ] ); nt.links.new( mx.outputs[ 0 ], o.inputs[ 0 ] ); H = Heap()
	for k in range( 16 ):
		a0, r0, hgt = rng.random() * 6.28, rng.uniform( 0, .16 ), rng.uniform( .22, .5 ); V = [ ( *( np.array( g( r0 * math.cos( a0 ), r0 * math.sin( a0 ), .10 ) ) + ( s * .055 * math.sin( math.pi * min( t + .18, 1 ) ) * math.cos( a0 ) + .03 * math.sin( t * 7 + k ), s * .055 * math.sin( math.pi * min( t + .18, 1 ) ) * math.sin( a0 ), t * hgt ) ), ) for t in np.linspace( 0, 1, 7 ) for s in ( -1, 1 ) ]; H.add( np.array( V ), [ ( i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2 ) for i in range( 6 ) ] )
	H.build( 'fire', fm ); KINDS.add( 'campfire' ); l = bpy.data.lights.new( 'fire', 'POINT' ); l.energy = 60; l.color = ( 1, .45, .15 ); l.shadow_soft_size = .15; lo = bpy.data.objects.new( 'fire', l ); scene.collection.objects.link( lo ); lo.location = g( 0, 0, .45 )
def garden( CX, CY, w_, wood ):
	P = lambda x, y: tuple( w_( [ ( x, y, 0 ) ] )[ 0 ][ :2 ] ); G = lambda x, y, z=0.: ( *P( x, y ), float( ground( *P( x, y ) ) ) + z ); seg = []; pts = [ ( x, -8.5 ) for x in np.arange( -8, 8.1, 1.6 ) if abs( x + .4 ) > 1. ] + [ ( 8, y ) for y in np.arange( -7, 5, 1.6 ) ]
	for x, y in pts: seg.append( ( G( x, y, -.2 ), G( x + rng.normal( 0, .04 ), y, 1.05 ), .05 ) )
	for a, b in zip( pts[ :-1 ], pts[ 1: ] ): ( abs( a[ 0 ] - b[ 0 ] ) + abs( a[ 1 ] - b[ 1 ] ) < 2 ) and [ seg.append( ( G( *a, z + rng.normal( 0, .03 ) ), G( *b, z + rng.normal( 0, .03 ) ), .032 ) ) for z in ( .42, .82 ) ]
	rods( 'fence', seg, wood ); prop( 'wooden_picnic_table', P( 4.6, -6 ), .4 ); prop( 'wicker_basket_01', P( 4.6, -6 ), .4, 1, z=G( 4.6, -6 )[ 2 ] + .74 ); prop( 'wine_barrel_01', P( 5.2, -3.2 ), 0 ); prop( 'wooden_bucket_01', P( .9, -3.6 ), .5 ); prop( 'wooden_barrels_01', P( -5.6, -2.2 ), 1, .9 ); prop( 'wooden_axe_02', P( -6.2, -5 ), 1, 1.1, ( .8, 0 ), G( -6.2, -5 )[ 2 ] + .25 ); prop( 'tree_stump_01', P( -6.2, -5 ), 0, .55 ); prop( 'rusted_spade_01', P( -3.8, -3.4 ), 2.5, 1, ( .22, 0 ) ); prop( 'wooden_crate_01', P( 5.6, -4.5 ), .6 ); prop( 'wooden_lantern_01', P( .75, -3.3 ), 0 )
	bark = scan_mat( 'bark2', 'pine_bark', .8, .02 ); rods( 'log_stack', [ ( G( 1.9 + 0 * j, -3.5 - k * 0, .1 + k * .145 ), G( 1.9, -4.3, .1 + k * .145 ), .075 ) if False else ( G( 2.4 + ( j + ( .5 if k % 2 else 0 ) ) * .17, -3.35, .1 + k * .145 ), G( 2.4 + ( j + ( .5 if k % 2 else 0 ) ) * .17, -4.1, .1 + k * .145 ), .075 ) for k in range( 6 ) for j in range( 10 - k ) ], bark )
def butterflies( pos ):
	for i, p in enumerate( pos ): W.stand( W.butterfly( ( ( .05, .20, .75 ), ( .85, .40, .04 ), ( .85, .80, .55 ) )[ i % 3 ] ), p[ :2 ], rng.random() * 6.28, 1.3, rng.normal( 0, .4 ), p[ 2 ] )
def falls_strands( Wt, steep, h ):
	"""the water that leaves the sheet: threads that follow the drop, and spray at the foot"""
	j, i = np.nonzero( steep > .9 )
	if not len( j ): return
	ax = np.linspace( -SIZE / 2, SIZE / 2, N ); Wn = np.where( np.isfinite( Wt ), Wt, h ); gy, gx = np.gradient( Wn, CELL ); n = 5200; k = rng.integers( 0, len( j ), n ); x = ax[ i[ k ] ] + rng.uniform( -.6, .6, n ); y = ax[ j[ k ] ] + rng.uniform( -.6, .6, n ); lift = rng.uniform( .04, .5, n ) ** 1.4; P = []
	for q in range( 8 ): P.append( np.c_[ x, y, samp( Wn, x, y ) + lift * ( 1 + .4 * q ) * .6 + .03 ] ); a, b = samp( gx, x, y ), samp( gy, x, y ); s = np.hypot( a, b ) + 1e-6; st = .24 / np.maximum( s, .5 ) ; x = x - a / s * st + rng.normal( 0, .015, n ); y = y - b / s * st + rng.normal( 0, .015, n )
	m, nt, o = mat( 'fallwater' ); finish( nt, o, ( .82, .88, .90, 1 ), .35, None, extra={ 'Transmission Weight': .35 } ); hc = bpy.data.hair_curves.new( 'falls' ); hc.add_curves( [ 8 ] * n ); hc.attributes[ 'position' ].data.foreach_set( 'vector', np.stack( P, 1 ).astype( np.float32 ).ravel() ); r_ = rng.uniform( .006, .034, n )[ :, None ] * np.array( ( .2, .7, 1, 1, .9, .7, .5, .1 ) ); at = hc.attributes.get( 'radius' ) or hc.attributes.new( 'radius', 'FLOAT', 'POINT' ); at.data.foreach_set( 'value', r_.astype( np.float32 ).ravel() ); hc.materials.append( m ); link( 'falls_threads', hc )
	lo = np.argsort( Wn[ j, i ] )[ : max( 4, len( j ) // 6 ) ]; bx, by = ax[ i[ lo ] ], ax[ j[ lo ] ]; bz = Wn[ j[ lo ], i[ lo ] ].min(); bm = bmesh.new(); bmesh.ops.create_icosphere( bm, subdivisions=1, radius=1 ); me = bpy.data.meshes.new( 'd' ); bm.to_mesh( me ); bm.free(); me.materials.append( m ); d = own( [ link( 'd', me ) ], 'drop' ); n = 9000; k = rng.integers( 0, len( lo ), n ); instance( 'spray', d, np.c_[ bx[ k ] + rng.normal( 0, 1.5, n ), by[ k ] + rng.normal( 0, 1.5, n ), bz + np.abs( rng.normal( 0, 1.1, n ) ) ], rng.uniform( .004, .022, n ) )
	vm, nt, o = mat( 'mist' ); v = nd( nt, 'VolumePrincipled' ); g = nd( nt, 'TexGradient', gradient_type='SPHERICAL' ); nt.links.new( nd( nt, 'TexCoord' ).outputs[ 'Object' ], g.inputs[ 0 ] ); nt.links.new( math_( nt, 'MULTIPLY', math_( nt, 'MULTIPLY', g.outputs[ 1 ], rmp( nt, noi( nt, 1.3 ), .35, .7 ) ), .30 ), v.inputs[ 'Density' ] ); nt.links.new( v.outputs[ 0 ], o.inputs[ 1 ] ); bm = bmesh.new(); bmesh.ops.create_uvsphere( bm, u_segments=20, v_segments=12, radius=1 ); me = bpy.data.meshes.new( 'mist' ); bm.to_mesh( me ); bm.free(); me.materials.append( vm ); o = link( 'mist', me ); o.location = ( bx.mean(), by.mean(), bz + 1.2 ); o.scale = ( 8, 7, 4.5 ); KINDS.update( ( 'waterfall_threads', 'spray', 'mist' ) )
