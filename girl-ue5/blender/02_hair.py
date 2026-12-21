# Step 2: strand hair. A side part, combed off the face, falling behind the shoulders.
#   blender -b in.blend -P blender/02_hair.py -- out.blend [strands]
# Guides are grown step by step along a comb field and pushed out of the head,
# ears, neck and sweater, so no strand crosses the face or enters the body.
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

argv = sys.argv[ sys.argv.index( '--' ) + 1: ]
OUT = argv[ 0 ]; COUNT = int( argv[ 1 ] ) if len( argv ) > 1 else 60000
NP, GUIDES = 34, 2600
rng = np.random.default_rng( 7 )
body = bpy.data.objects[ 'Human' ]; rig = next( o for o in bpy.data.objects if o.type == 'ARMATURE' )
rig.data.pose_position = 'REST'
dg = bpy.context.evaluated_depsgraph_get()
def mesh_of( o ):
	e = o.evaluated_get( dg ); m = e.to_mesh(); m.calc_loop_triangles()
	V = np.array( [ v.co for v in m.vertices ] ); T = np.array( [ t.vertices for t in m.loop_triangles ] ); return V, T
bv, bt = mesh_of( body ); sv, st = mesh_of( next( o for o in bpy.data.objects if 'sweater' in o.name ) )
tree = BVHTree.FromPolygons( np.concatenate( [ bv, sv ] ).tolist(), np.concatenate( [ bt, st + len( bv ) ] ).tolist() )

# ---------------------------------------------------------------- where hair grows
gi = body.vertex_groups[ 'scalp' ].index
em = body.evaluated_get( dg ).to_mesh()
w = np.array( [ next( ( g.weight for g in v.groups if g.group == gi ), 0. ) for v in em.vertices ] )
tri = bt[ ( w[ bt ] > .5 ).all( 1 ) ]
P0 = bv[ tri[ :, 0 ] ]; E1 = bv[ tri[ :, 1 ] ] - P0; E2 = bv[ tri[ :, 2 ] ] - P0
nrm = np.cross( E1, E2 ); area = np.linalg.norm( nrm, axis=1 ) / 2; nrm /= 2 * area[ :, None ] + 1e-15
sc = bv[ np.unique( tri ) ]; lo, hi = sc.min( 0 ), sc.max( 0 ); mid = ( lo + hi ) / 2
print( 'SCALP', len( tri ), 'tris', round( area.sum() * 1e4, 1 ), 'cm2, box', lo.round( 3 ), hi.round( 3 ) )
def roots( n ):
	t = rng.choice( len( tri ), n, p=area / area.sum() ); r = rng.random( ( n, 2 ) ); f = r.sum( 1 ) > 1; r[ f ] = 1 - r[ f ]
	return P0[ t ] + E1[ t ] * r[ :, :1 ] + E2[ t ] * r[ :, 1: ], nrm[ t ]

# ---------------------------------------------------------------- comb field
TOP, FRONT, BACK = hi[ 2 ], lo[ 1 ], hi[ 1 ]
def part_x( y ): return .024 - .02 * np.clip( ( y - FRONT ) / ( BACK - FRONT ), 0, 1 )
def side_of( p ): return np.where( p[ :, 0 ] > part_x( p[ :, 1 ] ), 1., -1. )
ss = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )

def grow( R, Nn, side, L, lift ):
	n = len( R ); pts = np.zeros( ( n, NP, 3 ) ); pts[ :, 0 ] = R; ds = L / ( NP - 1 )
	cr = 1 - ss( mid[ 1 ] + .005, BACK - .015, R[ :, 1 ] ); d = Nn * .55 + np.stack( [ side * .5 * cr, np.full( n, .5 ), np.zeros( n ) ], 1 ); d /= np.linalg.norm( d, axis=1 )[ :, None ]
	for k in range( 1, NP ):
		p = pts[ :, k - 1 ]; h = TOP - p[ :, 2 ]
		front = 1 - ss( FRONT + .03, mid[ 1 ] + .01, p[ :, 1 ] )
		on_top = 1 - ss( .02, .10, h )
		below = ss( .13, .2, h ); crown = 1 - ss( mid[ 1 ] + .005, BACK - .015, R[ :, 1 ] )  # the part ends at the crown
		# across from the part and back on the crown; back past the temples; then down
		want = np.stack( [ side * crown * ( .9 * on_top + .05 * ( 1 - on_top ) ), .35 + 1.5 * front * ( 1 - .5 * on_top ), -.15 - 1.4 * ( 1 - on_top ) ], 1 )
		want[ :, 0 ] *= 1 - below; want[ :, 1 ] = want[ :, 1 ] * ( 1 - below ) + .12 * below
		want /= np.linalg.norm( want, axis=1 )[ :, None ]
		d = d * .62 + want * .38; d /= np.linalg.norm( d, axis=1 )[ :, None ]
		q = p + d * ds[ :, None ]; off = .0015 + lift * ss( 0, .3, k / NP )
		for i in range( n ):
			loc, no, _, dist = tree.find_nearest( q[ i ] )
			if loc is None: continue
			s = ( Vector( q[ i ] ) - loc ).dot( no )
			if s < off[ i ] and dist < .05: q[ i ] = loc + no * float( off[ i ] )
			elif h[ i ] < .17:  # hair lies on the skull: weight pulls a strand that has lifted off back onto its layer
				q[ i ] = Vector( q[ i ] ).lerp( loc + no * float( off[ i ] ), .75 * float( 1 - ss( .09, .17, h[ i ] ) ) )
		dd = q - p; ln = np.linalg.norm( dd, axis=1 )[ :, None ] + 1e-9
		d = d * .5 + dd / ln * .5; d /= np.linalg.norm( d, axis=1 )[ :, None ]
		pts[ :, k ] = p + dd / ln * ds[ :, None ]
	for _ in range( 3 ): pts[ :, 2:-1 ] = pts[ :, 1:-2 ] * .25 + pts[ :, 2:-1 ] * .5 + pts[ :, 3: ] * .25
	return pts

gR, gN = roots( GUIDES ); gS = side_of( gR )
layer = 1 - ss( 0, .15, TOP - gR[ :, 2 ] )
gL = .40 + .05 * layer + rng.normal( 0, .012, GUIDES ) - .05 * ( 1 - ss( FRONT, FRONT + .05, gR[ :, 1 ] ) )
G = grow( gR, gN, gS, gL, .006 + .019 * layer + rng.random( GUIDES ) * .007 )

# ---------------------------------------------------------------- strands between the guides
R, Nn = roots( COUNT ); S = side_of( R )
trees = {}
for s in ( -1., 1. ):
	idx = np.where( gS == s )[ 0 ]; t = KDTree( len( idx ) ); [ t.insert( gR[ i ], int( i ) ) for i in idx ]; t.balance(); trees[ s ] = t
t = KDTree( GUIDES ); [ t.insert( gR[ i ], i ) for i in range( GUIDES ) ]; t.balance(); trees[ 0. ] = t
S = np.where( R[ :, 1 ] > mid[ 1 ] + .02, 0., S )
X = np.zeros( ( COUNT, NP, 3 ) ); near = np.zeros( COUNT, int )
for i in range( COUNT ):
	f = trees[ S[ i ] ].find_n( R[ i ], 4 ); ww = np.array( [ 1 / ( d + 2e-4 ) for _, _, d in f ] ); ww /= ww.sum(); ids = [ j for _, j, _ in f ]
	X[ i ] = R[ i ] + np.einsum( 'g,gkc->kc', ww, G[ ids ] - G[ ids ][ :, :1 ] ); near[ i ] = ids[ 0 ]
T = np.linspace( 0, 1, NP )
# locks: strands gather toward their nearest guide, tighter at the ends
cl = ( ss( .08, .9, T ) * .6 )[ None, :, None ] * ( .55 + .45 * rng.random( ( COUNT, 1, 1 ) ) )
X = X * ( 1 - cl ) + G[ near ] * cl
# loose wave shared by a lock, and a little of its own per strand
ph = rng.random( GUIDES ) * 6.28; am = .007 + .008 * rng.random( GUIDES ); fr = 1.5 + .8 * rng.random( GUIDES )
a = ph[ near ][ :, None ] + T[ None ] * 6.28 * fr[ near ][ :, None ]; amp = am[ near ][ :, None ] * ss( .2, .75, T )[ None ]
X[ :, :, 0 ] += np.cos( a ) * amp; X[ :, :, 1 ] += np.sin( a ) * amp * .8
own = rng.normal( 0, 1, ( COUNT, 2, 3 ) ); fly = np.where( rng.random( COUNT ) < .05, 3.2, 1. )[ :, None, None ]
X += ( np.sin( T * 9 + own[ :, :1, 0:1 ] * 3 )[ :, 0, :, None ] * own[ :, None, 0 ] * .0011 + T[ None, :, None ] ** 2 * own[ :, None, 1 ] * .003 ) * fly * ss( .04, .4, T )[ None, :, None ]
# last word: nothing inside the body, nothing in front of the face
fix = 0
for i in range( COUNT ):
	for k in range( 2, NP ):
		p = X[ i, k ]; loc, no, _, dist = tree.find_nearest( p )
		if dist < .02 and ( Vector( p ) - loc ).dot( no ) < .0012: X[ i, k ] = loc + no * .0014; fix += 1
face = ( X[ :, :, 1 ] < FRONT + .012 ) & ( np.abs( X[ :, :, 0 ] ) < .055 ) & ( X[ :, :, 2 ] < lo[ 2 ] + .13 )
drop = face.any( 1 ); X = X[ ~ drop ]
print( 'HAIR', len( X ), 'strands; pushed out', fix, 'points; over the face, removed', int( drop.sum() ) )

for o in [ o for o in bpy.data.objects if o.type == 'CURVES' ]: bpy.data.objects.remove( o, do_unlink=True )
hc = bpy.data.hair_curves.new( 'Hair' ); hc.add_curves( [ NP ] * len( X ) )
hc.attributes[ 'position' ].data.foreach_set( 'vector', X.astype( np.float32 ).ravel() )
rad = np.tile( .00005 * ( 1 - .75 * T ** 4 ), len( X ) ); at = hc.attributes.get( 'radius' ) or hc.attributes.new( 'radius', 'FLOAT', 'POINT' ); at.data.foreach_set( 'value', rad.astype( np.float32 ) )
ho = bpy.data.objects.new( 'Hair', hc ); bpy.context.scene.collection.objects.link( ho )
ho.parent = rig; ho.parent_type = 'BONE'; ho.parent_bone = 'head'; b = rig.data.bones[ 'head' ]
from mathutils import Matrix
ho.matrix_parent_inverse = ( rig.matrix_world @ b.matrix_local @ Matrix.Translation( ( 0, b.length, 0 ) ) ).inverted()
m = bpy.data.materials.new( 'Hair' ); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new( 'ShaderNodeOutputMaterial' ); h = nt.nodes.new( 'ShaderNodeBsdfHairPrincipled' ); h.parametrization = 'MELANIN'
info = nt.nodes.new( 'ShaderNodeHairInfo' ); nt.links.new( info.outputs[ 'Random' ], h.inputs[ 'Random' ] )
for k, v in { 'Melanin': .8, 'Melanin Redness': .5, 'Roughness': .24, 'Radial Roughness': .34, 'Coat': .0, 'Random Color': .28, 'Random Roughness': .2 }.items():
	if k in h.inputs: h.inputs[ k ].default_value = v
nt.links.new( h.outputs[ 0 ], out.inputs[ 0 ] ); hc.materials.append( m )
bpy.context.scene.render.hair_type = 'STRIP' if False else bpy.context.scene.render.hair_type
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile( filepath=OUT )
