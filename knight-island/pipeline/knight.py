# The knight, rebuilt for the game from the sculpted harness: whole gauntlets on both hands, new head, new cape on springs, animations.
#   blender -b -P knight.py [-- noanim]
import sys, os; sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
from charlib import *; from clips import KNIGHT
W = HOME + '/gun-knight-locomotion-test/build/knight.blend'; HEAD = os.environ.get( 'KHEAD', '/tmp/claude-0/s/690573811639/scratchpad/kn/k2.blend' )
bpy.ops.wm.open_mainfile( filepath=W ); O = bpy.data.objects; rig = O[ 'knight_rig' ]; rig.data.pose_position = 'REST'; rig.animation_data_clear(); bpy.context.view_layer.update()
bones = { o.name: o.parent_bone for o in O if o.type == 'MESH' and o.parent and o.parent_type == 'BONE' }; drop = ( 'shotgun', 'revolver', 'holster', 'sword', 'cape', 'enarme', 'knight_body', 'head_skin', 'hair_cap', 'Human.', 'helm_liner' )
P = {}
for o in [ o for o in O if o.type == 'MESH' and not o.name.startswith( drop ) ]:
	n = o.name; b = bones.get( n ); apply_all( o ); P[ n ] = rigid( o, b ) if b else o
for o in list( O ):
	if o.name not in P and o is not rig: bpy.data.objects.remove( o )
# ---- the sculpted shell: its left fist and fused shield go; the far side of both cuffs is covered by gauntlets
a = P[ 'armour' ]; G = { g.index: g.name for g in a.vertex_groups }; dom = np.array( [ G[ max( v.groups, key=lambda g: g.weight ).group ] if v.groups else '' for v in a.data.vertices ] ); V = arr( a.data.vertices, 'co', 3 )
src = a.copy(); src.data = a.data.copy(); src.name = 'arm_copy'; bpy.context.scene.collection.objects.link( src ); bad = np.isin( dom, ( 'hand_l', 'lowerarm_l', 'hand_r' ) )
def swap( o ):  # left names for right ones and back
	for g in o.vertex_groups:
		if g.name[ -2: ] in ( '_l', '_r' ): g.name = '~' + g.name[ :-1 ] + ( 'l' if g.name[ -1 ] == 'r' else 'r' )
	for g in o.vertex_groups:
		if g.name[ 0 ] == '~': g.name = g.name[ 1: ]
bm = bmesh.new(); bm.from_mesh( src.data ); bm.verts.ensure_lookup_table(); own = dom == 'lowerarm_r'; bmesh.ops.delete( bm, geom=[ f for f in bm.faces if not any( own[ v.index ] for v in f.verts ) or any( dom[ v.index ] == 'hand_r' for v in f.verts ) ], context='FACES' ); bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' ); bm.to_mesh( src.data ); bm.free(); src.data.transform( Matrix.Scale( -1, 4, ( 1, 0, 0 ) ) ); src.data.flip_normals(); swap( src )
bm = bmesh.new(); bm.from_mesh( a.data ); bm.verts.ensure_lookup_table(); bmesh.ops.delete( bm, geom=[ bm.verts[ i ] for i in np.nonzero( bad )[ 0 ] ], context='VERTS' )
seen = set(); junk = []  # crumbs left by the cut
for v in bm.verts:
	if v in seen: continue
	st, g = [ v ], []; seen.add( v )
	while st:
		x = st.pop(); g.append( x )
		for e in x.link_edges:
			y = e.other_vert( x )
			if y not in seen: seen.add( y ); st.append( y )
	if len( g ) < 120: junk += g
bmesh.ops.delete( bm, geom=junk, context='VERTS' ); bm.to_mesh( a.data ); bm.free(); only( [ a, src ] ); bpy.ops.object.join(); a = bpy.context.view_layer.objects.active; P[ 'armour' ] = a
def elbows( o ):  # one smooth hand-over from upper arm to forearm: plates bend together instead of tearing
	V = arr( o.data.vertices, 'co', 3 ); gi = { g.name: g.index for g in o.vertex_groups }; H = lambda b: np.array( rig.matrix_world @ rig.data.bones[ b ].head_local )
	names = { g.index: g.name for g in o.vertex_groups }; webs = []
	for q in 'lr':  # what hangs around the elbow belongs to the arm, not to the ribs or hips
		u, e, h = H( 'upperarm_' + q ), H( 'lowerarm_' + q ), H( 'hand_' + q )
		def seg( p, a, b ): d = b - a; k = np.clip( ( ( p - a ) @ d ) / ( d @ d ), 0, 1 ); return np.linalg.norm( p - a - k[ :, None ] * d, axis=1 ), k
		( d1, k1 ), ( d2, k2 ) = seg( V, u, e ), seg( V, e, h ); near = ( np.minimum( d1, d2 ) < .17 ) & ( np.abs( V[ :, 0 ] ) > .285 ) & ( V[ :, 0 ] * ( 1 if q == 'l' else -1 ) > 0 ) & ( ( k1 > .45 ) | ( d2 < d1 ) )
		if o.name.startswith( 'armour' ):  # the sculpt is one skin: cut where the arm had grown onto the body
			dm = np.array( [ names[ max( v.groups, key=lambda g: g.weight ).group ] if v.groups else '' for v in o.data.vertices ] ); body_v = ~near & np.isin( dm, ( 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'thigh_l', 'thigh_r' ) ) & ( V[ :, 2 ] < 1.40 ); webs += [ f.index for f in o.data.polygons if any( near[ i ] for i in f.vertices ) and any( body_v[ i ] for i in f.vertices ) ]
		for i in np.nonzero( near )[ 0 ]:
			v = o.data.vertices[ i ]; bad_ = [ g.group for g in v.groups if names[ g.group ] not in ( 'upperarm_' + q, 'lowerarm_' + q, 'hand_' + q ) ]; have_ = sum( g.weight for g in v.groups if g.group not in bad_ )
			for b in bad_: o.vertex_groups[ b ].remove( [ int( i ) ] )
			if have_ < .05: o.vertex_groups[ gi[ 'upperarm_' + q ] ].add( [ int( i ) ], 1., 'REPLACE' )
	for q in 'lr':
		u, e, h = H( 'upperarm_' + q ), H( 'lowerarm_' + q ), H( 'hand_' + q ); ax = ( e - u ) / np.linalg.norm( e - u ) + ( h - e ) / np.linalg.norm( h - e ); ax /= np.linalg.norm( ax ); gu, gl = o.vertex_groups[ gi[ 'upperarm_' + q ] ], o.vertex_groups[ gi[ 'lowerarm_' + q ] ]
		for v in o.data.vertices:
			w = { g.group: g.weight for g in v.groups }; tot = w.get( gu.index, 0 ) + w.get( gl.index, 0 )
			if tot < .2 or np.linalg.norm( V[ v.index ] - e ) > .32: continue
			t = np.clip( ( ( V[ v.index ] - e ) @ ax + .055 ) / .11, 0, 1 ); t = t * t * ( 3 - 2 * t ); gu.add( [ v.index ], float( tot * ( 1 - t ) ), 'REPLACE' ); gl.add( [ v.index ], float( tot * t ), 'REPLACE' )
	if webs: bm = bmesh.new(); bm.from_mesh( o.data ); bm.faces.ensure_lookup_table(); bmesh.ops.delete( bm, geom=[ bm.faces[ i ] for i in set( webs ) ], context='FACES' ); bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' ); bm.to_mesh( o.data ); bm.free(); print( 'WEBS', len( set( webs ) ) )
a.name = 'armour'; elbows( a ); elbows( P[ 'mail_hauberk' ] ) if 'mail_hauberk' in P else None
print( 'CUT', int( bad.sum() ), 'crumbs', len( junk ) )
hi = []
for n in ( 'armour', 'helm' ): q = P[ n ].copy(); q.data = P[ n ].data.copy(); q.name = 'hi_' + n; q.vertex_groups.clear(); hi.append( q )
bpy.data.libraries.write( HOME + '/knight-island/pipeline/build/knight_hi.blend', set( hi ) ); [ bpy.data.objects.remove( q ) for q in hi ]; dec( a, 34000 )
# ---- the left gauntlet: the right one mirrored
for n in [ n for n in P if n.startswith( ( 'gauntlet_', 'finger_', 'glove_r' ) ) ]:
	o = P[ n ]; q = o.copy(); q.data = o.data.copy(); q.name = n.replace( '_r', '_l' ); bpy.context.scene.collection.objects.link( q ); q.data.transform( Matrix.Scale( -1, 4, ( 1, 0, 0 ) ) ); q.data.flip_normals()
	swap( q )
	P[ q.name ] = q
for ms in [ P[ n ] for n in P if n.startswith( 'mail_' ) ]:  # the collar lies on the neck instead of standing up around the helmet
	for v in ms.data.vertices:
		if v.co.z > 1.585: r = math.hypot( v.co.x, v.co.y + .012 ); k = min( 1, max( .076, .110 - ( v.co.z - 1.585 ) * .6 ) / max( r, 1e-4 ) ); v.co.x *= k; v.co.y = ( v.co.y + .012 ) * k - .012; v.co.z = 1.60 + ( v.co.z - 1.60 ) * .30 if v.co.z > 1.60 else v.co.z
BUD = { 'cuisse': 2600, 'greave': 3400, 'poleyn': 1800, 'sabaton': 700, 'finger': 240, 'gauntlet_cuff': 1600, 'gauntlet_lame': 420, 'boot_shaft': 700, 'boot': 1300, 'glove': 2400, 'helm': 13000, 'mail_hauberk': 6000 }
for n, o in P.items():
	k = next( ( k for k in BUD if n.startswith( k ) ), None )
	if k: dec( o, int( BUD[ k ] * ( .35 if n.endswith( '_trim' ) else 1 ) ) )
def group( name, names, mat, uv=None, ang=40 ):
	Q = [ P[ n ] for n in names ]
	for o in Q:
		if uv: cube_uv( o, uv )
		if ang: smooth( o, ang )
		setmat( o, mat )
	return join( Q, name )
sel = lambda *k: [ n for n in P if n.startswith( k ) ]; parts = []
a = P[ 'armour' ]; bm = bmesh.new(); bm.from_mesh( a.data ); near = [ q for q in bm.faces if abs( q.calc_center_median().x ) < .16 and q.calc_center_median().y < -.05 and .80 < q.calc_center_median().z < 1.0 ]; bmesh.ops.bisect_plane( bm, geom=near + list( { e for q in near for e in q.edges } ) + list( { v for q in near for v in q.verts } ), plane_co=( 0, 0, .885 ), plane_no=( 0, 0, 1 ) ); bm.to_mesh( a.data ); bm.free(); C = np.array( [ q.center for q in a.data.polygons ] ); f = ( np.abs( C[ :, 0 ] ) < .135 ) & ( C[ :, 2 ] < .885 ) & ( C[ :, 1 ] < -.06 ) & ( np.abs( C[ :, 0 ] ) < .095 + ( .93 - C[ :, 2 ] ) * .10 ); print( 'FLAP', int( f.sum() ), C[ f ].min( 0 ).round( 2 ), C[ f ].max( 0 ).round( 2 ) )
fl = a.copy(); fl.data = a.data.copy(); bpy.context.scene.collection.objects.link( fl )
for o, kill in ( ( fl, ~f ), ( a, f ) ): bm = bmesh.new(); bm.from_mesh( o.data ); bm.faces.ensure_lookup_table(); bmesh.ops.delete( bm, geom=[ bm.faces[ i ] for i in np.nonzero( kill )[ 0 ] ], context='FACES' ); bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' ); bm.to_mesh( o.data ); bm.free()
P[ 'flap' ] = fl; parts.append( group( 'flap_', [ 'flap' ], 'tabard', .45, 60 ) ); parts.append( group( 'shell', [ 'armour' ], 'armour', ang=60 ) ); parts.append( group( 'helm_', [ 'helm' ], 'armour', ang=60 ) )
parts.append( group( 'plates', [ n for n in sel( 'cuisse', 'greave', 'poleyn', 'sabaton', 'gauntlet', 'finger' ) if not n.endswith( '_trim' ) ], 'steel', .5 ) ); parts.append( group( 'trims', [ n for n in P if n.endswith( '_trim' ) ], 'brass', .5 ) )
parts.append( group( 'mail_', sel( 'mail_' ), 'mail', .08, 80 ) ); parts.append( group( 'leather_', sel( 'boot', 'glove', 'baldric' ), 'leather', .6 ) ); parts.append( group( 'hose', [ 'arming_hose' ], 'cloth', .3, 80 ) )
# ---- head, hair, beard
have = set( O )
with bpy.data.libraries.load( HEAD ) as ( s, d ): d.objects = list( s.objects )
new = [ o for o in d.objects if o ]; [ bpy.context.scene.collection.objects.link( o ) for o in new ]; hr = next( o for o in new if o.type == 'ARMATURE' ); hr.data.pose_position = 'REST'; bpy.context.view_layer.update(); hp = np.array( hr.matrix_world @ hr.data.bones[ 'head' ].head_local ); kp = np.array( rig.matrix_world @ rig.data.bones[ 'head' ].head_local ); hn = {}
for o in new:
	if o.type == 'CURVES': hn[ o.name ] = strands( o, 8 ); print( 'HAIR', o.name, hn[ o.name ].shape, hn[ o.name ].min( ( 0, 1 ) ), hn[ o.name ].max( ( 0, 1 ) ) )
body = next( o for o in new if o.type == 'MESH' and o.name.startswith( 'Human' ) and len( o.data.vertices ) > 15000 ); eye = next( o for o in new if 'high-poly' in o.name ); lash = next( o for o in new if 'eyelashes' in o.name ); teeth = next( o for o in new if 'teeth' in o.name )
for o in ( body, eye, lash, teeth ):
	for m in o.modifiers:
		if m.type == 'SUBSURF': m.show_viewport = False
	apply_all( o )
bm = bmesh.new(); bm.from_mesh( body.data ); bmesh.ops.delete( bm, geom=[ v for v in bm.verts if v.co.z < hp[ 2 ] - .135 or abs( v.co.x ) > .16 ], context='VERTS' ); bm.to_mesh( body.data ); bm.free(); sc = .97; X = lambda p: ( p - hp ) * sc + kp
M = Matrix.Translation( Vector( kp ) ) @ Matrix.Scale( sc, 4 ) @ Matrix.Translation( -Vector( hp ) ); neck = [ 'neck_01', 'head', 'spine_03' ]
for o in ( body, eye, lash, teeth ): o.data.transform( M )
for o in ( eye, lash, teeth ): rigid( o, 'head' )
[ body.vertex_groups.remove( g ) for g in list( body.vertex_groups ) if g.name not in neck ]
body.data.materials.clear(); setmat( body, 'skin' ); body_ = body; eye_idx = arr( eye.data.polygons, 'material_index', 1, np.int32 ); bm = bmesh.new(); bm.from_mesh( eye.data ); bm.faces.ensure_lookup_table(); bmesh.ops.delete( bm, geom=[ f for f in bm.faces if f.material_index == 1 ], context='FACES' ); bm.to_mesh( eye.data ); bm.free(); setmat( eye, 'eye' ); setmat( lash, 'lash' ); setmat( teeth, 'teeth' ); smooth( body, 180 ); smooth( eye, 180 ); hd = [ join( [ body ], 'head_' ), join( [ eye ], 'eyes_' ), join( [ lash ], 'lashes_' ), join( [ teeth ], 'teeth_' ) ]
r_ = np.random.default_rng( 3 ); on_skin( body_, { 'scalp': X( hn[ 'Hair' ][ r_.permutation( len( hn[ 'Hair' ] ) )[ :15000 ], :3 ] ), 'beard': X( hn[ 'Beard' ][ :, :5 ] ), 'brow': X( hn[ 'Brows' ][ :, :7 ] ) }, os.environ.get( 'STROKES', '/tmp/claude-0/s/690573811639/scratchpad/arm' ) + '/knight_strokes.npz' )
c = kp + ( 0, -.02, .09 ); V, F, U, N, C = [], [], [], [], []
for k, n, w0, w1, st, lift, seed in ( ( 'Hair', 420, .010, .022, ( 0, 1, 2 ), .0, 1 ), ( 'Hair', 420, .007, .015, ( 3, 4, 5 ), .003, 2 ) ):
	v, f, u, nn, cc = cards( X( hn[ k ] ), n, w0, w1, c, seed, st, lift ); b = len( V ); V += v; F += [ tuple( i + b for i in q ) for q in f ]; U += u; N += nn; C += cc
h = build( 'hair_', V, F, U, N, C, 'hair' ); rigid( h, 'head' ); hd.append( h ); parts += hd
for o in list( O ):
	if o not in have and o not in hd: bpy.data.objects.remove( o )
# ---- the cape: wool, hung from the shoulders on five spring chains
nx, ny, ch, seg = 24, 26, 5, 6; top, bot = 1.475, .40; V, F, U = [], [], []; Z = lambda t: top + ( bot - top ) * t
def cp( u, t ): a = ( u - .5 ) * 2; w = .235 + .20 * t ** .8; y = .118 + .06 * math.sin( min( t * 3, 1 ) * 1.57 ) + .10 * t - ( .10 - .02 * t ) * a * a; f = math.sin( u * math.pi * 9 + .6 ) * ( .004 + .024 * t ); return np.array( ( a * w + math.cos( u * 28 ) * .006 * t, y + f, Z( t ) - .035 * a * a * ( 1 - t ) + .02 * math.cos( u * 19 ) * t * t ) )
for j in range( ny + 1 ):
	for i in range( nx + 1 ): V.append( cp( i / nx, j / ny ) ); U.append( ( i / nx * 1.7, j / ny * 2.2 ) )
for j in range( ny ):
	for i in range( nx ): q = j * ( nx + 1 ) + i; F.append( ( q, q + nx + 1, q + nx + 2, q + 1 ) )
C = np.ones( ( len( V ), 4 ), np.float32 ); T = np.repeat( np.arange( ny + 1 ) / ny, nx + 1 ); Ux = np.tile( np.arange( nx + 1 ) / nx, ny + 1 ); C[ :, 0 ] = 1; C[ :, 1 ] = T; C[ :, 2 ] = ( ( T > .955 ) | ( Ux < .03 ) | ( Ux > .97 ) )
cape = build( 'cape_', V, F, U, None, C, 'cape' ); BL = []; js = np.linspace( .04, 1, seg + 1 )
for c_ in range( ch ):
	u = c_ / ( ch - 1 ) * .84 + .08; pts = [ cp( u, t ) for t in js ]; pts = [ np.array( ( p[ 0 ], p[ 1 ], p[ 2 ] ) ) for p in pts ]
	for j in range( seg ): BL.append( ( f'cape_{ c_ }_{ j }', 'spine_03' if j == 0 else f'cape_{ c_ }_{ j - 1 }', pts[ j ], pts[ j + 1 ] ) )
add_bones( rig, BL ); Wt = { 'spine_03': np.clip( 1 - T / .07, 0, 1 ) }; cu = np.clip( ( Ux - .08 ) / .84, 0, 1 ) * ( ch - 1 ); tj = np.clip( ( T - .04 ) / .96, 0, 1 ) * seg - .5
for c_ in range( ch ):
	wc = np.clip( 1 - np.abs( cu - c_ ), 0, 1 )
	for j in range( seg ): wj = np.clip( 1 - np.abs( np.clip( tj, 0, seg - 1 ) - j ), 0, 1 ); Wt[ f'cape_{ c_ }_{ j }' ] = wc * wj * ( 1 - Wt[ 'spine_03' ] )
weights( cape, Wt ); parts.append( cape )
# ---- the skirt of the surcoat: from hip to hip round the back, over the mail, moving as the mail under it moves
mail = next( o for o in parts if o.name == 'mail_' ); pl = next( o for o in parts if o.name == 'plates' ); A = np.concatenate( [ arr( o.data.vertices, 'co', 3 ) for o in ( mail, pl ) ] ); mv = arr( mail.data.vertices, 'co', 3 ); gn = { g.index: g.name for g in mail.vertex_groups }
nx, ny = 44, 9; zt, zb = .985, .60; cy = .02; R = np.zeros( ( ny + 1, nx + 1 ) ); th = np.linspace( -math.radians( 128 ), math.radians( 128 ), nx + 1 )
for j in range( ny + 1 ):
	z = zt + ( zb - zt ) * j / ny; Q = A[ np.abs( A[ :, 2 ] - z ) < .03 ]; q = Q[ np.abs( Q[ :, 0 ] ) < .30 ]; an = np.arctan2( q[ :, 0 ], q[ :, 1 ] - cy ); rr = np.hypot( q[ :, 0 ], q[ :, 1 ] - cy )
	for i in range( nx + 1 ): d = np.abs( ( an - th[ i ] + np.pi ) % ( 2 * np.pi ) - np.pi ); m = d < .12; R[ j, i ] = rr[ m ].max() if m.any() else 0
	for i in range( nx + 1 ):
		if R[ j, i ] == 0: k = np.nonzero( R[ j ] )[ 0 ]; R[ j, i ] = R[ j, k[ np.abs( k - i ).argmin() ] ]
R = np.minimum( np.maximum.accumulate( R, 0 ), .245 )
for _ in range( 3 ): R[ :, 1:-1 ] = np.maximum( R[ :, 1:-1 ], ( R[ :, :-2 ] + R[ :, 2: ] ) / 2 )  # cloth spans the hollows
V, F, U = [], [], []
for j in range( ny + 1 ):
	for i in range( nx + 1 ): t = j / ny; r = R[ j, i ] + .013 + .012 * t + .012 * t * math.sin( th[ i ] * 13 + .7 * math.sin( th[ i ] * 5 ) ); V.append( ( math.sin( th[ i ] ) * r, cy + math.cos( th[ i ] ) * r, zt + ( zb - zt ) * t + .015 * math.sin( th[ i ] * 3 ) * t ) ); U.append( ( th[ i ] * .22 / .45, t * ( zt - zb ) / .45 ) )
for j in range( ny ):
	for i in range( nx ): q = j * ( nx + 1 ) + i; F.append( ( q, q + nx + 1, q + nx + 2, q + 1 ) )
C = np.ones( ( len( V ), 4 ), np.float32 ); T = np.repeat( np.arange( ny + 1 ) / ny, nx + 1 ); C[ :, 1 ] = 0; C[ :, 2 ] = T > .93; sk_ = build( 'skirt_', V, [ q[ ::-1 ] for q in F ], U, None, C, 'tabard' ); names = [ 'pelvis', 'spine_01', 'thigh_l', 'thigh_r' ]; Wm = np.zeros( ( len( mv ), 4 ) )
for v in mail.data.vertices:
	for g in v.groups:
		if gn[ g.group ] in names: Wm[ v.index, names.index( gn[ g.group ] ) ] = g.weight
W4 = np.zeros( ( len( V ), 4 ) )
for i, v in enumerate( np.array( V ) ): d = np.linalg.norm( mv - v, axis=1 ); k = np.argsort( d )[ :6 ]; W4[ i ] = Wm[ k ].mean( 0 )
W4 = W4.reshape( ny + 1, nx + 1, 4 )
for _ in range( 6 ): W4[ :, 1:-1 ] = ( W4[ :, :-2 ] + W4[ :, 2: ] + W4[ :, 1:-1 ] ) / 3; W4[ 1:-1 ] = ( W4[ :-2 ] + W4[ 2: ] + W4[ 1:-1 ] ) / 3
W4 = W4.reshape( -1, 4 ); W4 /= np.maximum( W4.sum( 1, keepdims=True ), 1e-6 ); weights( sk_, { n: W4[ :, k ] for k, n in enumerate( names ) } ); parts.append( sk_ ); print( 'SKIRT', R[ 0 ].round( 2 )[ ::6 ], R[ -1 ].round( 2 )[ ::6 ], W4.mean( 0 ).round( 2 ) )
for o in parts: skin( o, rig ); print( 'PART', o.name, ntris( o ), [ m.name for m in o.data.materials ] )
def unweb( o, lim=2.1 ):  # move the arms; skin that has to stretch between arm and body was never two parts: cut it
	rig.data.pose_position = 'POSE'; me = o.data; ed = np.empty( len( me.edges ) * 2, np.int32 ); me.edges.foreach_get( 'vertices', ed ); ed = ed.reshape( -1, 2 ); V = arr( me.vertices, 'co', 3 ); L0 = np.linalg.norm( V[ ed[ :, 0 ] ] - V[ ed[ :, 1 ] ], axis=1 ); worst = np.ones( len( ed ) ); H = lambda b: rig.matrix_world @ rig.data.bones[ b ].head_local
	for q, sg in ( ( 'l', 1 ), ( 'r', -1 ) ):
		hx = ( H( 'lowerarm_' + q ) - H( 'upperarm_' + q ) ).cross( H( 'hand_' + q ) - H( 'lowerarm_' + q ) ).normalized()
		for b, ax, an in ( ( 'upperarm_' + q, Vector( ( 1, 0, 0 ) ), -75 ), ( 'upperarm_' + q, Vector( ( 0, 1, 0 ) ), -45 * sg ), ( 'upperarm_' + q, Vector( ( 0, 0, 1 ) ), -50 * sg ), ( 'lowerarm_' + q, hx, 80 ), ( 'lowerarm_' + q, hx, -35 ) ):
			pb = rig.pose.bones[ b ]; c = H( b ); pb.matrix = rig.matrix_world.inverted() @ Matrix.Translation( c ) @ Matrix.Rotation( math.radians( an ), 4, ax ) @ Matrix.Translation( -c ) @ rig.matrix_world @ rig.data.bones[ b ].matrix_local; bpy.context.view_layer.update(); ev = o.evaluated_get( bpy.context.evaluated_depsgraph_get() ); D = arr( ev.data.vertices, 'co', 3 ); L = np.linalg.norm( D[ ed[ :, 0 ] ] - D[ ed[ :, 1 ] ], axis=1 ); worst = np.maximum( worst, np.where( L > .016, L / np.maximum( L0, .004 ), 1 ) ); pb.matrix_basis = Matrix()
	bad = { tuple( sorted( e ) ) for e in ed[ worst > lim ].tolist() }; bm = bmesh.new(); bm.from_mesh( me ); bm.verts.ensure_lookup_table(); fs = { f for e in bm.edges if tuple( sorted( ( e.verts[ 0 ].index, e.verts[ 1 ].index ) ) ) in bad for f in e.link_faces }; bmesh.ops.delete( bm, geom=list( fs ), context='FACES' ); bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' ); seen = set(); el_ = [ H( 'lowerarm_l' ), H( 'lowerarm_r' ) ]; junk = []
	for v in bm.verts:  # scraps left around the elbows
		if v in seen: continue
		st, g = [ v ], []; seen.add( v )
		while st:
			x = st.pop(); g.append( x )
			for e in x.link_edges:
				y = e.other_vert( x )
				if y not in seen: seen.add( y ); st.append( y )
		if len( g ) < 400 and min( min( ( x.co - c ).length for x in g ) for c in el_ ) < .24: junk += g
	for v in bm.verts:  # whatever stands far off the arm around the elbow
		if v in junk: continue
		for q in 'lr':
			e_, u_, h_ = H( 'lowerarm_' + q ), H( 'upperarm_' + q ), H( 'hand_' + q )
			if ( v.co - e_ ).length > .22 or v.co.x * e_.x < 0 or abs( v.co.x ) < .27: continue
			far = min( ( v.co - a_ - ( b_ - a_ ) * min( 1, max( 0, ( v.co - a_ ).dot( b_ - a_ ) / ( b_ - a_ ).length_squared ) ) ).length for a_, b_ in ( ( u_, e_ ), ( e_, h_ ) ) )
			if far > .102: junk.append( v )
	bmesh.ops.delete( bm, geom=list( set( junk ) ), context='VERTS' ); print( 'SCRAPS', len( junk ) ); bm.to_mesh( me ); bm.free(); rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); print( 'UNWEB', o.name, len( fs ) )
for o in parts:
	if o.name in ( 'shell', 'mail_' ): [ unweb( o, l ) for l in ( 1.9, 1.6, 1.5 ) ] if o.name == 'shell' else None
rig.name = 'rig'; made = retarget( rig, KNIGHT if 'noanim' not in sys.argv else { k: KNIGHT[ k ] for k in ( 'idle', 'jog' ) }, splay=.16, opt_name='knight' ); rig.data.pose_position = 'POSE'
export( 'knight.glb', [ rig ] + parts ); bpy.ops.wm.save_as_mainfile( filepath=HOME + '/knight-island/pipeline/build/knight.blend' )
