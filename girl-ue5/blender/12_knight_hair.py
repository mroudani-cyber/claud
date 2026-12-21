# The knight, step 2: swept-back hair, a short beard and eyebrows, all real strands.
#   blender -b in.blend -P blender/12_knight_hair.py -- out.blend
import bpy, sys, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
OUT = sys.argv[ sys.argv.index( '--' ) + 1 ]; rng = np.random.default_rng( 3 )
body = bpy.data.objects[ 'Human' ]; rig = next( o for o in bpy.data.objects if o.type == 'ARMATURE' ); rig.data.pose_position = 'REST'
e = body.evaluated_get( bpy.context.evaluated_depsgraph_get() ); me = e.to_mesh(); me.calc_loop_triangles()
V = np.array( [ v.co for v in me.vertices ] ); T = np.array( [ t.vertices for t in me.loop_triangles ] ); tree = BVHTree.FromPolygons( V.tolist(), T.tolist() )
def grp( n ): i = body.vertex_groups[ n ].index; return np.array( [ next( ( g.weight for g in v.groups if g.group == i ), 0. ) for v in me.vertices ] )
head = V[ :, 2 ] > V[ :, 2 ].max() - .32; T = T[ head[ T ].all( 1 ) ]
P0 = V[ T[ :, 0 ] ]; E1 = V[ T[ :, 1 ] ] - P0; E2 = V[ T[ :, 2 ] ] - P0; Nn = np.cross( E1, E2 ); A = np.linalg.norm( Nn, axis=1 ); Nn /= A[ :, None ] + 1e-15
ss = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
def scatter( n, tri_w, dens ):
	p = A * tri_w; t = rng.choice( len( T ), n, p=p / p.sum() ); r = rng.random( ( n, 2 ) ); f = r.sum( 1 ) > 1; r[ f ] = 1 - r[ f ]
	P = P0[ t ] + E1[ t ] * r[ :, :1 ] + E2[ t ] * r[ :, 1: ]; k = rng.random( n ) < dens( P ); return P[ k ], Nn[ t ][ k ]
norm = lambda d: d / ( np.linalg.norm( d, axis=1 )[ :, None ] + 1e-12 )
def grow( R, N, L, NP, want, lift, bend=.35, collide=True ):
	X = np.zeros( ( len( R ), NP, 3 ) ); X[ :, 0 ] = R; ds = ( L / ( NP - 1 ) )[ :, None ]; d = norm( N * .6 + want( R ) * .6 )
	for k in range( 1, NP ):
		p = X[ :, k - 1 ]; d = norm( d * ( 1 - bend ) + want( p ) * bend ); q = p + d * ds; off = np.minimum( lift, .0006 + k * ds[ :, 0 ] * .5 )
		if collide:
			for i in range( len( q ) ):
				loc, no, _, dist = tree.find_nearest( q[ i ] ); s = ( Vector( q[ i ] ) - loc ).dot( no )
				if s < off[ i ]: q[ i ] = loc + no * float( off[ i ] )
				elif s > off[ i ] * 1.3: q[ i ] = Vector( q[ i ] ).lerp( loc + no * float( off[ i ] * 1.3 ), .6 )
			d = norm( q - p )
		X[ :, k ] = p + norm( q - p ) * ds
	return X
from mathutils.kdtree import KDTree
def fill( R, gR, G, rand, clump ):
	t = KDTree( len( gR ) ); [ t.insert( c, i ) for i, c in enumerate( gR ) ]; t.balance(); NP = G.shape[ 1 ]; u = np.linspace( 0, 1, NP ); X = np.zeros( ( len( R ), NP, 3 ) )
	for i, r in enumerate( R ):
		f = t.find_n( r, 3 ); w = np.array( [ 1 / ( d + 2e-4 ) for _, _, d in f ] ); w /= w.sum(); ids = [ j for _, j, _ in f ]
		x = r + np.einsum( 'g,gkc->kc', w, G[ ids ] - G[ ids ][ :, :1 ] ); c = clump * ss( .1, 1, u )[ :, None ]; X[ i ] = x * ( 1 - c ) + G[ ids[ 0 ] ] * c
	L = np.linalg.norm( X[ :, -1 ] - X[ :, 0 ], axis=1 )[ :, None, None ]
	return X + ( rng.normal( 0, 1, ( len( R ), 1, 3 ) ) * u[ None, :, None ] ** 1.5 + np.sin( u * 7 + rng.random( ( len( R ), 1 ) ) * 6 )[ :, :, None ] * rng.normal( 0, .35, ( len( R ), 1, 3 ) ) * u[ None, :, None ] ) * rand * L

# ---------------------------------------------------------------- landmarks
lips = V[ grp( 'lips' ) > .5 ]; ears = V[ ( grp( 'ears' ) > .5 ) ]; sc = grp( 'scalp' ); top = V[ :, 2 ].max()
Lc = lips.mean( 0 ); Ltop, Lbot, Lw = lips[ :, 2 ].max(), lips[ :, 2 ].min(), np.abs( lips[ :, 0 ] ).max(); Ec = np.array( ( np.abs( ears[ :, 0 ] ).mean(), ears[ :, 1 ].mean(), ears[ :, 2 ].mean() ) ); Ebot, Efront = ears[ :, 2 ].min(), ears[ :, 1 ].min()
f = ( np.abs( V[ :, 0 ] ) < .012 ) & ( V[ :, 1 ] < lips[ :, 1 ].min() + .025 ) & ( V[ :, 2 ] < Lbot ) & ( V[ :, 2 ] > Lbot - .06 ); chin = V[ f ][ :, 2 ].min()
print( 'LANDMARKS lips', Lc.round( 3 ), 'w', round( Lw, 3 ), 'ear', Ec.round( 3 ), 'chin', round( float( chin ), 3 ), 'top', round( float( top ), 3 ) )
Ly = lips[ :, 1 ].min()

# ---------------------------------------------------------------- hair
tw = ( sc[ T ] > .5 ).all( 1 ).astype( float ); lo = V[ sc > .5 ].min( 0 ); hi = V[ sc > .5 ].max( 0 )
def dens_h( P ): return ss( lo[ 1 ] - .002, lo[ 1 ] + .012, P[ :, 1 ] )
def want_h( p ):
	h = top - p[ :, 2 ]; side = np.sign( p[ :, 0 ] + .012 ); low = ss( .03, .12, h )
	return norm( np.stack( [ side * .35 * ( 1 - low ), np.full( len( p ), 1. ) * ( 1 - .55 * low ), -.12 - 1.1 * low ], 1 ) )
def len_h( R ): return ( .085 - .05 * ss( .04, .14, top - R[ :, 2 ] ) )
gR, gN = scatter( 1500, tw, dens_h ); G = grow( gR, gN, len_h( gR ) * rng.uniform( .85, 1.1, len( gR ) ), 14, want_h, .006 + .011 * ( 1 - ss( .02, .1, top - gR[ :, 2 ] ) ) + rng.random( len( gR ) ) * .003 )
R, N = scatter( 42000, tw, dens_h ); hair = fill( R, gR, G, .07, .5 )

# ---------------------------------------------------------------- beard: jaw, chin, moustache; thins up the cheek and down the neck
def dens_b( P ):
	x = np.abs( P[ :, 0 ] ); y, z = P[ :, 1 ], P[ :, 2 ]; a = np.clip( ( y - Ly ) / ( Efront - Ly ), 0, 1.1 )
	up = np.interp( a, ( 0, .12, .3, .6, .9, 1.1 ), ( Lbot - .004, Lbot - .002, Lc[ 2 ] - .004, Lc[ 2 ] + .006, Ebot + .01, Ebot + .045 ) )
	jaw = 1 - ss( up - .008, up + .006, z ); neck = ss( chin - .03, chin + .002, z + .02 * a ); back = 1 - ss( Efront - .004, Efront + .006, y )
	soul = 1 - .75 * ( ( x > .009 ) & ( x < Lw * .8 ) & ( z > Lbot - .010 ) )
	mo = ( z > Ltop - .001 ) * ( 1 - ss( Ltop + .009, Ltop + .013, z - .1 * ( .018 - x ) * 0 ) ) * ( 1 - ss( Lw * .95, Lw * 1.12, x ) ) * ( y < Ly + .035 ) * ss( .0008, .004, x )
	cor = ( x > Lw * .98 ) * ( 1 - ss( Lw * 1.2, Lw * 1.4, x ) ) * ( z < Ltop + .008 ) * ( z > chin ) * ( y < Ly + .045 )
	return np.maximum.reduce( [ jaw * neck * back * soul, mo * .9, cor * .85 ] )
lp = grp( 'lips' ); bw = ( ( lp[ T ] < .3 ).all( 1 ) & ( V[ T ][ :, :, 1 ].max( 1 ) < Efront + .012 ) & ( V[ T ][ :, :, 2 ].max( 1 ) < Ebot + .06 ) & ( V[ T ][ :, :, 2 ].min( 1 ) > chin - .05 ) & ( V[ T ][ :, :, 1 ].min( 1 ) > V[ :, 1 ].min() - 1 ) ).astype( float )
bw *= ~ ( ( np.abs( V[ T ].mean( 1 )[ :, 0 ] ) < Lw * .9 ) & ( V[ T ].mean( 1 )[ :, 1 ] > Ly + .016 ) & ( V[ T ].mean( 1 )[ :, 2 ] > Lbot - .004 ) )  # not inside the mouth
def want_b( p ): return norm( np.stack( [ np.sign( p[ :, 0 ] ) * .25, np.full( len( p ), .1 ), np.full( len( p ), -1. ) ], 1 ) )
R, N = scatter( 60000, bw, dens_b ); beard = grow( R, N, rng.uniform( .003, .0085, len( R ) ), 5, want_b, .0035, .3, False ); beard += rng.normal( 0, .0005, ( len( R ), 1, 3 ) ) * np.linspace( 0, 1, 5 )[ None, :, None ]

# ---------------------------------------------------------------- eyebrows follow the painted brow's own card
br = next( o for o in bpy.data.objects if 'eyebrow' in o.name.lower() ); bm = br.evaluated_get( bpy.context.evaluated_depsgraph_get() ).to_mesh(); C = np.array( [ v.co for v in bm.vertices ] ); brow = []
for s in ( -1, 1 ):
	c = C[ C[ :, 0 ] * s > 0 ]; xs = np.abs( c[ :, 0 ] ); lo_, hi_ = xs.min() + .002, xs.max() - .003; n = 900; u = rng.random( n ) ** .9; x = lo_ + ( hi_ - lo_ ) * u
	bins = np.linspace( lo_, hi_, 7 ); mz = [ c[ np.abs( xs - b ) < .007 ][ :, 2 ].mean() for b in bins ]; z = np.interp( x, bins, mz ) - .0015 + rng.normal( 0, 1, n ) * ( .0032 * ( 1 - .65 * u ) )
	for i in range( n ):
		loc, no, _, _ = tree.ray_cast( Vector( ( s * x[ i ], -1, z[ i ] ) ), Vector( ( 0, 1, 0 ) ) )
		if loc is None: continue
		d = Vector( ( s, .15, .75 * ( 1 - u[ i ] ) ** 1.5 - .25 * u[ i ] ) ); d = ( d - no * d.dot( no ) ).normalized(); L = rng.uniform( .005, .009 ) * ( 1 - .35 * u[ i ] )
		brow.append( [ loc + d * L * t + no * ( .0012 * np.sin( t * 2.6 ) - .0002 ) for t in np.linspace( 0, 1, 5 ) ] )
brow = np.array( brow ); bpy.data.objects.remove( br, do_unlink=True )

m = bpy.data.materials.new( 'KnightHair' ); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o_ = nt.nodes.new( 'ShaderNodeOutputMaterial' ); h = nt.nodes.new( 'ShaderNodeBsdfHairPrincipled' ); h.parametrization = 'MELANIN'
i_ = nt.nodes.new( 'ShaderNodeHairInfo' ); nt.links.new( i_.outputs[ 'Random' ], h.inputs[ 'Random' ] ); nt.links.new( h.outputs[ 0 ], o_.inputs[ 0 ] )
for k, v in { 'Melanin': .78, 'Melanin Redness': .55, 'Roughness': .32, 'Radial Roughness': .4, 'Random Color': .4 }.items(): h.inputs[ k ].default_value = v
b = rig.data.bones[ 'head' ]
for name, X, r in ( ( 'Hair', hair, .00005 ), ( 'Beard', beard, .000055 ), ( 'Brows', brow, .00005 ) ):
	n, k = X.shape[ :2 ]; hc = bpy.data.hair_curves.new( name ); hc.add_curves( [ k ] * n ); hc.attributes[ 'position' ].data.foreach_set( 'vector', X.astype( np.float32 ).ravel() )
	at = hc.attributes.get( 'radius' ) or hc.attributes.new( 'radius', 'FLOAT', 'POINT' ); at.data.foreach_set( 'value', np.tile( r * ( 1 - .8 * np.linspace( 0, 1, k ) ** 3 ), n ).astype( np.float32 ) ); hc.materials.append( m )
	ho = bpy.data.objects.new( name, hc ); bpy.context.scene.collection.objects.link( ho ); ho.parent = rig; ho.parent_type = 'BONE'; ho.parent_bone = 'head'; ho.matrix_parent_inverse = ( rig.matrix_world @ b.matrix_local @ Matrix.Translation( ( 0, b.length, 0 ) ) ).inverted(); print( 'STRANDS', name, n )
rig.data.pose_position = 'POSE'; bpy.ops.wm.save_as_mainfile( filepath=OUT )
