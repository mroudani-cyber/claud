# His wife for the game: her own body and face, medieval gown and boots, hair as strand cards, springs in skirt and hair, animations.
#   blender -b -P wife.py [-- noanim]
import sys, os; sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
from charlib import *; from clips import WIFE
SRC = os.environ.get( 'GIRL', '/tmp/claude-0/s/690573811639/scratchpad/girl/w1.blend' ); bpy.ops.wm.open_mainfile( filepath=SRC ); O = bpy.data.objects; rig = O[ 'Human.rig' ]; rig.data.pose_position = 'REST'; rig.animation_data_clear(); bpy.context.view_layer.update()
print( 'OBJ', [ ( o.name, o.type, len( o.data.vertices ) if o.type == 'MESH' else 0, [ m.name for m in o.data.materials if m ] if o.type == 'MESH' else '' ) for o in O if o.type in ( 'MESH', 'CURVES' ) ] )
find = lambda k: next( ( o for o in O if o.type == 'MESH' and k in o.name ), None ); body, dress, boots, eye, lash, teeth = O[ 'Human' ], find( 'medieval_dress' ), find( 'medieval_boots' ), find( 'high-poly' ), find( 'eyelashes' ), find( 'teeth' ); brow = find( 'eyebrow' )
fine = strands( next( o for o in O if o.type == 'CURVES' ), 60 ); hn = { o.name: strands( o, 9 ) for o in O if o.type == 'CURVES' }; [ print( 'HAIR', k, v.shape, v.min( ( 0, 1 ) ).round( 3 ), v.max( ( 0, 1 ) ).round( 3 ) ) for k, v in hn.items() ]
if body.data.shape_keys: only( [ body ] )
for m in body.modifiers:
	if m.type == 'MASK' and ( 'sweater' in m.name or 'jeans' in m.name ): m.show_viewport = False
	if m.type == 'MASK': print( 'MASK', m.name, m.show_viewport )
keep = [ o for o in ( body, dress, boots, eye, lash, teeth, brow ) if o ]
for o in keep:
	for m in o.modifiers:
		if m.type == 'SUBSURF': m.show_viewport = False
	apply_all( o )
for o in list( O ):
	if o not in keep and o is not rig: bpy.data.objects.remove( o )
def cull( o, f ): bm = bmesh.new(); bm.from_mesh( o.data ); bm.faces.ensure_lookup_table(); bmesh.ops.delete( bm, geom=[ q for q in bm.faces if f( q ) ], context='FACES' ); bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' ); bm.to_mesh( o.data ); bm.free()
D = arr( dress.data.vertices, 'co', 3 )
from mathutils.bvhtree import BVHTree; bv = BVHTree.FromObject( dress, bpy.context.evaluated_depsgraph_get() )
def hidden( q ):  # skin that the gown covers with room to spare
	c = q.calc_center_median(); z = c.z
	if z < .72: return z > .16 and abs( c.x ) < .3
	if z > 1.325: return False
	h = bv.ray_cast( c + q.normal * .001, q.normal, .16 ); return h[ 0 ] is not None and all( bv.ray_cast( v.co + v.normal * .001, v.normal, .16 )[ 0 ] is not None for v in q.verts )
# knitted wool stockings to above the knee, from the shape of her own legs: the gown opens when she runs
hose = body.copy(); hose.data = body.data.copy(); bpy.context.scene.collection.objects.link( hose ); bz = arr( boots.data.vertices, 'co', 3 )[ :, 2 ].max(); print( 'BOOT TOP', bz ); cull( hose, lambda q: not ( bz - .06 < q.calc_center_median().z < .525 ) or abs( q.calc_center_median().x ) > .3 )
hv = arr( hose.data.vertices, 'co', 3 ); hn_ = arr( hose.data.vertices, 'normal', 3 ); hv += hn_ * ( .0045 - .003 * np.clip( ( bz + .02 - hv[ :, 2 ] ) / .06, 0, 1 ) - .003 * np.clip( ( hv[ :, 2 ] - .46 ) / .10, 0, 1 ) )[ :, None ]; hose.data.vertices.foreach_set( 'co', hv.ravel() ); cube_uv( hose, .22 ); print( 'HOSE', len( hose.data.polygons ) )
n0 = len( body.data.polygons ); cull( body, hidden ); print( 'SKIN', n0, len( body.data.polygons ) ); cull( eye, lambda q: q.material_index == 1 )
# gown: outside only a hair larger than the body where they touch
for o, m in ( ( hose, 'hose' ), ( body, 'skin' ), ( dress, 'gown' ), ( boots, 'boots' ), ( eye, 'eye' ), ( lash, 'lash' ), ( teeth, 'teeth' ), ( brow, 'brow' ) ):
	if o: setmat( o, m ); smooth( o, 180 )
# the skirt: from the waist down it hangs on eight chains
V = arr( dress.data.vertices, 'co', 3 ); z0, z1 = .86, .10; H = 8; seg = 5; c0 = np.array( ( 0, -.035 ) ); W0 = np.zeros( ( len( V ), len( dress.vertex_groups ) ), np.float32 )
for v in dress.data.vertices:
	for g in v.groups: W0[ v.index, g.group ] = g.weight
gn = [ g.name for g in dress.vertex_groups ]; arm = W0[ :, [ i for i, n in enumerate( gn ) if any( k in n for k in ( 'arm', 'hand', 'thumb', 'clavicle' ) ) ] ].sum( 1 ); nb = [ [] for _ in V ]
par = np.arange( len( V ) )
def root( i ):
	while par[ i ] != i: par[ i ] = par[ par[ i ] ]; i = par[ i ]
	return i
for e in dress.data.edges: a, b = root( e.vertices[ 0 ] ), root( e.vertices[ 1 ] ); par[ a ] = b
comp = np.array( [ root( i ) for i in range( len( V ) ) ] ); sk = np.zeros( len( V ), bool )
for c in np.unique( comp ):
	s = comp == c; print( 'COMP', int( s.sum() ), V[ s ].min( 0 ).round( 2 ), V[ s ].max( 0 ).round( 2 ), 'arm', arm[ s ].mean().round( 2 ) )
sleeve = ( arm > .35 ) & ( np.abs( V[ :, 0 ] ) > .16 + .1 * np.clip( ( .9 - V[ :, 2 ] ) * 4, 0, 1 ) ) & ( V[ :, 2 ] > .62 ); drop = np.clip( ( z0 - V[ :, 2 ] ) / .10, 0, 1 ) * ( ~sleeve ); drop = drop * drop * ( 3 - 2 * drop )
th = np.arctan2( V[ :, 0 ], -( V[ :, 1 ] - c0[ 1 ] ) ) % ( 2 * np.pi ); zs = np.linspace( z0 - .01, z1, seg + 1 ); BL = []
for c in range( H ):
	a = c / H * 2 * np.pi; pts = []
	for z in zs: s = ( np.abs( ( th - a + np.pi ) % ( 2 * np.pi ) - np.pi ) < .3 ) & ( np.abs( V[ :, 2 ] - max( z, .14 ) ) < .06 ) & ~sleeve; r = np.median( np.hypot( V[ s, 0 ], V[ s, 1 ] - c0[ 1 ] ) ) if s.any() else .2; pts.append( np.array( ( math.sin( a ) * r, c0[ 1 ] - math.cos( a ) * r, z ) ) )
	for j in range( seg ): BL.append( ( f'skirt_{ c }_{ j }', 'pelvis' if j == 0 else f'skirt_{ c }_{ j - 1 }', pts[ j ], pts[ j + 1 ] ) )
add_bones( rig, BL ); Wn = { n: W0[ :, i ] * ( 1 - drop ) for i, n in enumerate( gn ) }
for n in list( Wn ):  # legs never pull the cloth directly: their share goes to the hips
	if n.startswith( ( 'thigh', 'calf', 'foot' ) ): Wn[ 'pelvis' ] = Wn.get( 'pelvis', 0 ) + Wn.pop( n )
u = th / ( 2 * np.pi ) * H; t = np.clip( ( zs[ 0 ] - V[ :, 2 ] ) / ( zs[ 0 ] - zs[ -1 ] ), 0, 1 ) * seg - .5
for c in range( H ):
	wc = np.clip( 1 - np.abs( ( u - c + H / 2 ) % H - H / 2 ), 0, 1 ); wc = wc * wc * ( 3 - 2 * wc )
	for j in range( seg ): Wn[ f'skirt_{ c }_{ j }' ] = wc * np.clip( 1 - np.abs( np.clip( t, 0, seg - 1 ) - j ), 0, 1 ) * drop
dress.vertex_groups.clear(); weights( dress, Wn ); C = np.ones( ( len( V ), 4 ), np.float32 ); C[ :, 1 ] = np.clip( ( z0 - V[ :, 2 ] ) / ( z0 - z1 ), 0, 1 ); dress.data.color_attributes.new( 'Col', 'FLOAT_COLOR', 'POINT' ).data.foreach_set( 'color', C.ravel() )
# ---- hair: wide cards, then fine ones, a few loose; seven chains
hp = np.array( rig.matrix_world @ rig.data.bones[ 'head' ].head_local ); cen = hp + ( 0, -.01, .085 ); V, F, U, N, C, RT_ = [], [], [], [], [], []
kh = max( hn, key=lambda k: hn[ k ].shape[ 0 ] ); others = [ k for k in hn if k != kh ]; print( 'MAIN', kh, others )
r_ = np.random.default_rng( 3 ); on_skin( body, { 'scalp': fine[ r_.permutation( len( fine ) )[ :26000 ], :4 ] }, os.environ.get( 'STROKES', '/tmp/claude-0/s/690573811639/scratchpad/arm' ) + '/wife_strokes.npz' )
def add( R, *a, **k ):
	v, f, u, nn, cc = cards( R, *a, **k ); b = len( V ); V.extend( v ); F.extend( tuple( i + b for i in q ) for q in f ); U.extend( u ); N.extend( nn ); C.extend( cc )
add( hn[ kh ], 420, .010, .024, cen, 1, ( 0, 1, 2 ), 0. ); add( hn[ kh ], 420, .007, .015, cen, 2, ( 3, 4, 5 ), .0035 ); add( hn[ kh ], 120, .006, .012, cen, 3, ( 4, 5 ), .007 )
for k in others: add( hn[ k ], 60 if 'row' in k else 90, .004, .009, cen, 5, ( 4, 5 ), .0005 )
h = build( 'hair_', V, F, U, N, C, 'hair' ); P = np.array( V ); K = 7; ks = 5; top = hp[ 2 ] + .02; low = max( P[ :, 2 ].min(), .9 ); A = np.linspace( -1, 1, K ); BL = []; back = lambda x: np.array( ( math.sin( x * 2.05 ) * .085, hp[ 1 ] + .028 + math.cos( x * 2.05 ) * .062 ) )
ang = np.arctan2( P[ :, 0 ], P[ :, 1 ] - hp[ 1 ] - .028 ) / 2.05; zz = np.linspace( top, low, ks + 1 ); hz = np.clip( ( top + .03 - P[ :, 2 ] ) / .10, 0, 1 ); hz = hz * hz * ( 3 - 2 * hz )
for c in range( K ):
	pts = []
	for z in zz: s = ( np.abs( ang - A[ c ] ) < .2 ) & ( np.abs( P[ :, 2 ] - z ) < .05 ); q = P[ s ].mean( 0 ) if s.sum() > 6 else np.array( ( *back( A[ c ] ), z ) ); pts.append( np.array( ( q[ 0 ], q[ 1 ], z ) ) )
	for j in range( ks ): BL.append( ( f'hair_{ c }_{ j }', 'head' if j == 0 else f'hair_{ c }_{ j - 1 }', pts[ j ], pts[ j + 1 ] ) )
add_bones( rig, BL ); Wh = { 'head': 1 - hz }; u = ( np.clip( ang, -1, 1 ) + 1 ) / 2 * ( K - 1 ); t = np.clip( ( top - P[ :, 2 ] ) / ( top - low ), 0, 1 ) * ks - .5
for c in range( K ):
	for j in range( ks ): Wh[ f'hair_{ c }_{ j }' ] = np.clip( 1 - np.abs( u - c ), 0, 1 ) * np.clip( 1 - np.abs( np.clip( t, 0, ks - 1 ) - j ), 0, 1 ) * hz
weights( h, Wh )
[ rigid( o, 'head' ) for o in ( eye, lash, teeth, brow ) if o ]; parts = [ join( [ o ], n ) for o, n in ( ( hose, 'hose_' ), ( body, 'body_' ), ( dress, 'gown_' ), ( boots, 'boots_' ), ( eye, 'eyes_' ), ( lash, 'lashes_' ), ( teeth, 'teeth_' ), ( brow, 'brow_' ), ( h, 'hair_' ) ) if o ]
for o in parts: skin( o, rig ); print( 'PART', o.name, ntris( o ), [ m.name for m in o.data.materials ] )
rig.name = 'rig'; retarget( rig, WIFE if 'noanim' not in sys.argv else { k: WIFE[ k ] for k in ( 'idle', 'jog' ) }, splay=.06, opt_name='wife' ); rig.data.pose_position = 'POSE'; export( 'wife.glb', [ rig ] + parts ); bpy.ops.wm.save_as_mainfile( filepath=HOME + '/knight-island/pipeline/build/wife.blend' )
