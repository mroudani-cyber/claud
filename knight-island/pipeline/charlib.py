# What both characters need: joining parts by material onto one skeleton, spring chains, hair cards from groomed strands, and animation transfer.
import bpy, bmesh, math, os, sys, glob, numpy as np
from mathutils import Vector, Matrix, Quaternion
HOME = os.path.abspath( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../..' ) ); OUT = HOME + '/knight-island/game/chars/'
UAL = os.environ.get( 'UAL', '/tmp/claude-0/s/690573811639/scratchpad/ual' )
arr = lambda c, a, k, t=np.float32: ( lambda v: ( c.foreach_get( a, v ), v.reshape( -1, k ) if k > 1 else v )[ 1 ] )( np.empty( len( c ) * k, t ) )
def only( objs ): bpy.ops.object.select_all( action='DESELECT' ); [ o.select_set( True ) for o in objs ]; bpy.context.view_layer.objects.active = objs[ 0 ]
def apply_all( o ):  # modifiers except the armature, then the object's own placement
	for m in list( o.modifiers ):
		if m.type == 'ARMATURE': o.modifiers.remove( m )
	dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object( o.evaluated_get( dg ), preserve_all_data_layers=True, depsgraph=dg ); mw = o.matrix_world.copy(); o.modifiers.clear(); o.data = me; o.parent = None; me.transform( mw ); o.matrix_world = Matrix()
	if mw.determinant() < 0: me.flip_normals()
	return o
def rigid( o, bone ): o.vertex_groups.clear(); g = o.vertex_groups.new( name=bone ); g.add( range( len( o.data.vertices ) ), 1., 'REPLACE' ); return o
def ntris( o ): return sum( len( p.vertices ) - 2 for p in o.data.polygons )
def dec( o, target ):
	n = ntris( o )
	if n > target: only( [ o ] ); m = o.modifiers.new( 'd', 'DECIMATE' ); m.ratio = target / n; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply( modifier='d' )
	return o
def cube_uv( o, size=1. ):  # real-world sized texture coordinates from the side each face looks to
	me = o.data; [ me.uv_layers.remove( l ) for l in list( me.uv_layers ) ]; V = arr( me.vertices, 'co', 3 ); vi = arr( me.loops, 'vertex_index', 1, np.int32 ); N = arr( me.polygons, 'normal', 3 ); ls = arr( me.polygons, 'loop_total', 1, np.int32 ); L = np.repeat( np.arange( len( N ) ), ls ); a = np.abs( N ).argmax( 1 )[ L ]; P = V[ vi ] / size
	uv = np.where( ( a == 0 )[ :, None ], P[ :, [ 1, 2 ] ], np.where( ( a == 1 )[ :, None ], P[ :, [ 0, 2 ] ], P[ :, [ 0, 1 ] ] ) ); me.uv_layers.new( name='uv0' ).data.foreach_set( 'uv', uv.astype( np.float32 ).ravel() )
def setmat( o, n ): m = bpy.data.materials.get( n ) or bpy.data.materials.new( n ); o.data.materials.clear(); o.data.materials.append( m ); o.data.polygons.foreach_set( 'material_index', np.zeros( len( o.data.polygons ), np.int32 ) )
def smooth( o, ang=38 ): only( [ o ] ); bpy.ops.object.shade_smooth(); o.data.set_sharp_from_angle( angle=math.radians( ang ) )
def join( objs, name ):
	for o in objs:
		if o.data.uv_layers: [ o.data.uv_layers.remove( l ) for l in list( o.data.uv_layers )[ 1: ] ]; o.data.uv_layers[ 0 ].name = 'uv0'
		for c in list( o.data.color_attributes ):
			if c.name != 'Col': o.data.color_attributes.remove( c )
		if 'Col' not in o.data.color_attributes: a = o.data.color_attributes.new( 'Col', 'BYTE_COLOR', 'POINT' ); a.data.foreach_set( 'color', np.ones( len( o.data.vertices ) * 4, np.float32 ) )
	only( objs ); len( objs ) > 1 and bpy.ops.object.join(); o = objs[ 0 ]; o.name = o.data.name = name; o.data.color_attributes.active_color = o.data.color_attributes[ 'Col' ]; return o
def skin( o, rig, n=4 ):  # to the skeleton: only real bones, four at most, weights that add up
	ok = { b.name for b in rig.data.bones }; [ o.vertex_groups.remove( g ) for g in list( o.vertex_groups ) if g.name not in ok ]; only( [ o ] ); bpy.ops.object.vertex_group_limit_total( limit=n ); bpy.ops.object.vertex_group_normalize_all( lock_active=False )
	bare = [ v.index for v in o.data.vertices if not any( g.weight > 0 for g in v.groups ) ]
	if bare: print( 'BARE', o.name, len( bare ) ); g = o.vertex_groups.get( 'spine_03' ) or o.vertex_groups.new( name='spine_03' ); g.add( bare, 1., 'REPLACE' )
	o.parent = rig; m = o.modifiers.new( 'Armature', 'ARMATURE' ); m.object = rig
def add_bones( rig, L ):  # (name, parent, head, tail)
	only( [ rig ] ); bpy.ops.object.mode_set( mode='EDIT' ); E = rig.data.edit_bones; I = rig.matrix_world.inverted()
	for n, p, h, t in L: b = E.new( n ); b.head = I @ Vector( h ); b.tail = I @ Vector( t ); b.parent = E[ p ]; b.use_connect = False
	bpy.ops.object.mode_set( mode='OBJECT' )
def weights( o, W ):  # {group: array}
	for k, w in W.items():
		g = o.vertex_groups.get( k ) or o.vertex_groups.new( name=k )
		for i in np.nonzero( w > .003 )[ 0 ]: g.add( [ int( i ) ], float( w[ i ] ), 'REPLACE' )
# ------------------------------------------------------------------ hair
def strands( o, k=10 ):  # curves object -> n x k x 3, evenly resampled, in the world
	c = o.data; P = arr( c.attributes[ 'position' ].data, 'vector', 3 ); M = np.array( o.matrix_world ); P = P @ M[ :3, :3 ].T + M[ :3, 3 ]; s = arr( c.curves, 'first_point_index', 1, np.int32 ); l = arr( c.curves, 'points_length', 1, np.int32 ); t = np.linspace( 0, 1, k ); R = np.empty( ( len( s ), k, 3 ), np.float32 )
	for n in np.unique( l ): i = np.nonzero( l == n )[ 0 ]; x = t * ( n - 1 ); a = np.minimum( x.astype( int ), n - 2 ); f = ( x - a )[ None, :, None ]; Q = P[ s[ i ][ :, None ] + np.arange( n ) ]; R[ i ] = Q[ :, a ] * ( 1 - f ) + Q[ :, a + 1 ] * f
	return R
def cards( R, n, wmin, wmax, center, seed=1, strips=( 0, 1, 2, 3 ), lift=0., keep=None, gain=2.6 ):
	r = np.random.default_rng( seed ); k = R.shape[ 1 ]; F = np.concatenate( [ R[ :, 0 ], R[ :, k // 2 ] * .8, R[ :, -1 ] * .45 ], 1 ); near = lambda C: np.concatenate( [ ( ( F[ i:i + 4000, None ] - C[ None ] ) ** 2 ).sum( 2 ).argmin( 1 ) for i in range( 0, len( F ), 4000 ) ] ); C = F[ r.choice( len( F ), n, replace=False ) ]
	F = F.astype( np.float32 )
	for _ in range( 3 ): lab = near( C ); cnt = np.bincount( lab, minlength=n ); C = np.stack( [ np.bincount( lab, F[ :, j ], n ) / np.maximum( cnt, 1 ) for j in range( F.shape[ 1 ] ) ], 1 )
	V, FA, UV, NO, CO = [], [], [], [], []; mid = np.asarray( center )
	for c in range( n ):
		if cnt[ c ] < 3: continue
		Q = R[ lab == c ]; g = Q[ np.linalg.norm( F[ lab == c ] - C[ c ], axis=1 ).argmin() ] * .5 + Q.mean( 0 ) * .5; T = np.gradient( g, axis=0 ); T /= np.linalg.norm( T, axis=1, keepdims=True ) + 1e-9; o = g - mid; o /= np.linalg.norm( o, axis=1, keepdims=True ) + 1e-9; o = o - T * ( o * T ).sum( 1, keepdims=True ); o /= np.linalg.norm( o, axis=1, keepdims=True ) + 1e-9
		for _ in range( 2 ): o[ 1:-1 ] = ( o[ :-2 ] + 2 * o[ 1:-1 ] + o[ 2: ] ) / 4; o /= np.linalg.norm( o, axis=1, keepdims=True ) + 1e-9
		s = np.cross( T, o ); sp = np.abs( ( ( Q - g ) * s ).sum( 2 ) ).mean( 0 ); w = np.clip( np.maximum( sp, sp.mean() * .7 ) * gain, wmin, wmax ) * .5; st = strips[ r.integers( len( strips ) ) ]; fl = r.random() < .5; b = len( V ); tint = r.uniform( .8, 1.15 ); d = lift + r.uniform( 0, .002 )
		for i in range( k ):
			for j, x in enumerate( ( -1, 0, 1 ) ): V.append( g[ i ] + s[ i ] * x * w[ i ] + o[ i ] * ( d - abs( x ) * w[ i ] * .28 ) ); q = o[ i ] + s[ i ] * x * .45; NO.append( q / np.linalg.norm( q ) ); u = ( j * .5 if not fl else 1 - j * .5 ) * .94 + .03; UV.append( ( ( st + u ) / 8, 1 - i / ( k - 1 ) ) ); CO.append( ( tint, i / ( k - 1 ), r.random() * 0 + ( c * .618 ) % 1, 1 ) )
		for i in range( k - 1 ):
			for j in range( 2 ): a = b + i * 3 + j; FA.append( ( a, a + 1, a + 4, a + 3 ) )
	return V, FA, UV, NO, CO
def on_skin( body, sets, f ):  # where every groomed strand lies on the skin, as strokes in texture space: {kind: strands}
	from mathutils.bvhtree import BVHTree; me = body.data; me.calc_loop_triangles(); V = arr( me.vertices, 'co', 3 ); uv = arr( me.uv_layers[ 0 ].data, 'uv', 2 ); lt = arr( me.loop_triangles, 'loops', 3, np.int32 ); tv = arr( me.loop_triangles, 'vertices', 3, np.int32 ); bv = BVHTree.FromPolygons( V.tolist(), tv.tolist() ); out = {}
	for k, R in sets.items():
		n, m = R.shape[ :2 ]; Q = np.full( ( n * m, 2 ), np.nan, np.float32 )
		for i, p in enumerate( R.reshape( -1, 3 ) ):
			h = bv.find_nearest( p.tolist(), .03 )
			if h[ 0 ] is None: continue
			a, b, c = V[ tv[ h[ 2 ] ] ]; q = np.array( h[ 0 ] ); u, v, w = b - a, c - a, q - a; d00, d01, d11, d20, d21 = u @ u, u @ v, v @ v, w @ u, w @ v; dn = d00 * d11 - d01 * d01 + 1e-20; y = ( d11 * d20 - d01 * d21 ) / dn; z = ( d00 * d21 - d01 * d20 ) / dn; Q[ i ] = uv[ lt[ h[ 2 ] ] ].T @ np.array( ( 1 - y - z, y, z ) )
		out[ k ] = Q.reshape( n, m, 2 )
	np.savez( f, **out ); print( 'STROKES', { k: v.shape for k, v in out.items() } )
def build( name, V, F, UV, NO=None, CO=None, mat='x' ):
	me = bpy.data.meshes.new( name ); me.from_pydata( [ tuple( map( float, v ) ) for v in V ], [], F ); vi = arr( me.loops, 'vertex_index', 1, np.int32 ); me.uv_layers.new( name='uv0' ).data.foreach_set( 'uv', np.array( UV, np.float32 )[ vi ].ravel() ); me.polygons.foreach_set( 'use_smooth', [ True ] * len( F ) ); a = me.color_attributes.new( 'Col', 'FLOAT_COLOR', 'POINT' ); a.data.foreach_set( 'color', ( np.array( CO, np.float32 ) if CO is not None else np.ones( ( len( V ), 4 ), np.float32 ) ).ravel() ); me.color_attributes.active_color = a
	if NO is not None: me.normals_split_custom_set( np.array( NO )[ vi ].tolist() )
	o = bpy.data.objects.new( name, me ); bpy.context.scene.collection.objects.link( o ); setmat( o, mat ); return o
# ------------------------------------------------------------------ animation transfer
F_ = [ 'index', 'middle', 'ring', 'pinky', 'thumb' ]
def frame( d, s ): d = d / np.linalg.norm( d ); s = s - d * ( s @ d ); s = s / np.linalg.norm( s ); return np.stack( [ d, s, np.cross( d, s ) ], 1 )
def rest_frames( rig, nm ):
	B = rig.data.bones; H = lambda b: np.array( rig.matrix_world @ B[ nm( b ) ].head_local ); T = lambda b: np.array( rig.matrix_world @ B[ nm( b ) ].tail_local ); R = {}
	for s in 'lr':
		up, lo, ha = H( f'upperarm_{ s }' ), H( f'lowerarm_{ s }' ), H( f'hand_{ s }' ); u = lo - up; l = ha - lo; u /= np.linalg.norm( u ); l /= np.linalg.norm( l ); h = np.cross( u, l )
		if np.linalg.norm( h ) < .12: h = np.cross( u, u + np.array( ( 0, -.5, 0 ) ) )
		R[ f'upperarm_{ s }' ] = frame( u, h ); R[ f'lowerarm_{ s }' ] = frame( l, h ); k = [ H( f'{ f }_01_{ s }' ) for f in F_[ :4 ] ]; pd = np.mean( k, 0 ) - ha; pn = np.cross( k[ 0 ] - k[ 3 ], pd ) * ( 1 if s == 'l' else -1 ); R[ f'hand_{ s }' ] = frame( pd, pn )
		for f in F_[ :4 ]:
			for i in ( 1, 2, 3 ): b = f'{ f }_0{ i }_{ s }'; e = H( f'{ f }_0{ i + 1 }_{ s }' ) if i < 3 else None; d = ( e - H( b ) ) if e is not None else H( b ) - H( f'{ f }_02_{ s }' ); R[ b ] = frame( d, pn )
		for i in ( 1, 2, 3 ): b = f'thumb_0{ i }_{ s }'; d = ( H( f'thumb_0{ i + 1 }_{ s }' ) - H( b ) ) if i < 3 else H( b ) - H( f'thumb_02_{ s }' ); R[ b ] = frame( d, pn )
		th, ca, fo, ba = ( H( f'{ b }_{ s }' ) for b in ( 'thigh', 'calf', 'foot', 'ball' ) ); toe = ( ba - fo ) * ( 1, 1, 0 ); R[ f'thigh_{ s }' ] = frame( ca - th, toe ); R[ f'calf_{ s }' ] = frame( fo - ca, toe ); R[ f'foot_{ s }' ] = frame( toe, np.array( ( 0, 0, 1. ) ) ); R[ f'ball_{ s }' ] = frame( toe, np.array( ( 0, 0, 1. ) ) )
	return R
def slerp( a, q, t ): return Quaternion().slerp( q, t )
def retarget( rig, clips, splay=0., fps=30, opt_name='x' ):
	"""clips: {new name: (source clip, options)}; every bone turns in the world by what the source bone turned, after lining the two rest poses up"""
	sc = bpy.context.scene; have = set( bpy.data.objects ); src = {}; info = {}
	for a in list( bpy.data.actions ): bpy.data.actions.remove( a )
	for f in sorted( glob.glob( UAL + '/**/UAL?_Standard.glb', recursive=True ) ):
		a0 = set( bpy.data.actions ); o0 = set( bpy.data.objects ); bpy.ops.import_scene.gltf( filepath=f ); arm = next( o for o in set( bpy.data.objects ) - o0 if o.type == 'ARMATURE' )
		for a in set( bpy.data.actions ) - a0: src.setdefault( a.name.split( '.' )[ 0 ], ( arm, a ) )
	N = lambda b: 'Head' if b == 'head' else 'root' if b == 'Root' else b; names = [ b.name for b in rig.data.bones ]; order = names; par = { b.name: b.parent.name if b.parent else None for b in rig.data.bones }; mw = np.array( rig.matrix_world )[ :3, :3 ]; RT = { b.name: np.array( ( rig.matrix_world @ b.matrix_local ).to_3x3().normalized() ) for b in rig.data.bones }; PT = { b.name: np.array( rig.matrix_world @ b.head_local ) for b in rig.data.bones }; ft = rest_frames( rig, lambda b: b ); made = []
	arm = next( iter( src.values() ) )[ 0 ]; SB = { b.name for b in arm.data.bones }; RS = { b.name: np.array( ( arm.matrix_world @ b.matrix_local ).to_3x3().normalized() ) for b in arm.data.bones }; PS = np.array( arm.matrix_world @ arm.data.bones[ 'pelvis' ].head_local ); fs = rest_frames( arm, N ); A = { b: fs[ b ] @ ft[ b ].T for b in ft if b in names }; ratio = PT[ 'pelvis' ][ 2 ] / PS[ 2 ]; rig.animation_data_create(); print( 'RATIO', round( ratio, 3 ) )
	for new, ( cl, opt ) in clips.items():
		if cl not in src: print( 'NO CLIP', cl ); continue
		ar, act = src[ cl ]; ar.animation_data_create(); ar.animation_data.action = act
		if hasattr( ar.animation_data, 'action_slot' ) and act.slots: ar.animation_data.action_slot = act.slots[ 0 ]
		for t in ar.animation_data.nla_tracks: t.mute = True
		f0, f1 = act.frame_range; sfps = sc.render.fps; f0 += opt.get( 'from', 0 ) * sfps; f1 = min( f1, act.frame_range[ 0 ] + opt[ 'to' ] * sfps ) if 'to' in opt else f1; n = max( 2, int( round( ( f1 - f0 ) / sfps * fps ) ) + 1 ); cyc = opt.get( 'cycle' ); xf = np.linspace( f0, f1, n )
		if cyc:  # one second long, left heel strikes at zero; its real length and ground speed go to the side file
			m_ = 60; tr = []
			for i in range( m_ ): f = f0 + ( f1 - f0 ) * i / m_; sc.frame_set( int( f ), subframe=f - int( f ) ); tr.append( [ np.array( ar.matrix_world @ ar.pose.bones[ b ].head ) for b in ( 'ball_l', 'ball_r', 'foot_l', 'foot_r', 'pelvis' ) ] )
			tr = np.array( tr ); T_ = ( f1 - f0 ) / sfps; fw = -( tr[ :, :4, 1 ] - tr[ :, 4:, 1 ] ); vz = ( np.roll( fw, -1, 0 ) - np.roll( fw, 1, 0 ) ) / ( 2 * T_ / m_ ); low = tr[ :, :2, 2 ] < tr[ :, :2, 2 ].min( 0 ) + .02; sp = abs( float( np.median( vz[ :, :2 ][ low ] ) ) ) * ratio; k0 = int( fw[ :, 2 ].argmax() ); rk = ( int( fw[ :, 3 ].argmax() ) - k0 ) % m_ / m_; info[ new ] = { 'length': round( T_, 3 ), 'speed': round( float( sp ), 3 ), 'right': round( rk, 3 ) }; n = 31; xf = f0 + ( k0 / m_ + np.linspace( 0, 1, n ) ) % 1. * ( f1 - f0 ); print( 'CYCLE', new, info[ new ] )
		Q = { b: np.empty( ( n, 4 ) ) for b in names }; L = np.empty( ( n, 3 ) )
		for i in range( n ):
			f = float( xf[ i ] ); sc.frame_set( int( f ), subframe=f - int( f ) ); W = {}
			for b in order:
				s = N( b ); p = par[ b ]
				if s in SB and b != 'Root':
					D = np.array( ( ar.matrix_world @ ar.pose.bones[ s ].matrix ).to_3x3().normalized() ) @ RS[ s ].T
					if b.startswith( 'clavicle' ): D = np.array( Quaternion().slerp( Matrix( D ).to_quaternion(), .45 ).to_matrix() )
					W[ b ] = D @ A.get( b, np.eye( 3 ) ) @ RT[ b ]
				else: W[ b ] = ( W[ p ] @ RT[ p ].T @ RT[ b ] ) if p else RT[ b ]
			for s_ in 'lr':  # arms clear of the armour; forearm shares the wrist's turn
				if splay:
					sg = 1 if s_ == 'l' else -1; u = W[ f'upperarm_{ s_ }' ] @ RT[ f'upperarm_{ s_ }' ].T @ ft[ f'upperarm_{ s_ }' ][ :, 0 ]; k = max( 0., -u[ 2 ] ) ** 2; pf = W[ 'spine_03' ] @ RT[ 'spine_03' ].T @ np.array( ( 0, -1., 0 ) ); r = np.array( Matrix.Rotation( -sg * splay * k * -1., 3, Vector( pf ) ) )
					for b in names:
						q = b
						while q and q != f'upperarm_{ s_ }': q = par[ q ]
						if q: W[ b ] = r @ W[ b ]
				lo, ha = f'lowerarm_{ s_ }', f'hand_{ s_ }'; ax = W[ lo ] @ RT[ lo ].T @ ft[ lo ][ :, 0 ]; rel = Matrix( W[ ha ] @ RT[ ha ].T @ ( W[ lo ] @ RT[ lo ].T ).T ).to_quaternion(); v = np.array( ( rel.x, rel.y, rel.z ) ) @ ax; tw = 2 * math.atan2( v, rel.w ); tw = ( tw + math.pi ) % ( 2 * math.pi ) - math.pi; W[ lo ] = np.array( Matrix.Rotation( tw * .55, 3, Vector( ax ) ) ) @ W[ lo ]
			for b in names:
				p = par[ b ]; loc = ( W[ p ].T @ W[ b ] ) if p else W[ b ]; rl = ( RT[ p ].T @ RT[ b ] ) if p else RT[ b ]; q = Matrix( rl.T @ loc ).to_quaternion(); q = np.array( q )
				if i and q @ Q[ b ][ i - 1 ] < 0: q = -q
				Q[ b ][ i ] = q
			d = ( np.array( ar.matrix_world @ ar.pose.bones[ 'pelvis' ].head ) - PS ) * ratio
			if opt.get( 'flat' ): d[ :2 ] *= opt[ 'flat' ] if opt[ 'flat' ] is not True else 0
			L[ i ] = RT[ 'pelvis' ].T @ d / np.linalg.norm( mw[ :, 0 ] )
		if opt.get( 'loop' ):  # last frame meets the first
			for b in names:
				if Q[ b ][ 0 ] @ Q[ b ][ -1 ] < 0: Q[ b ][ -1 ] *= -1
				Q[ b ][ -1 ] = Q[ b ][ 0 ]
			L[ -1 ] = L[ 0 ]
		if opt.get( 'reverse' ): Q = { b: q[ ::-1 ].copy() for b, q in Q.items() }; L = L[ ::-1 ].copy()
		ac = bpy.data.actions.new( new ); ac.use_fake_user = True; made.append( new ); rig.animation_data.action = ac; sl = ac.slots.new( id_type='OBJECT', name=rig.name ); rig.animation_data.action_slot = sl; st = ac.layers.new( 'l' ).strips.new( type='KEYFRAME' ); cb = st.channelbag( sl, ensure=True ); T = np.arange( n, dtype=np.float32 ) * sc.render.fps / fps
		def curve( path, i, v ): c = cb.fcurves.new( path, index=i ); c.keyframe_points.add( n ); c.keyframe_points.foreach_set( 'co', np.stack( [ T, v.astype( np.float32 ) ], 1 ).ravel() ); c.keyframe_points.foreach_set( 'interpolation', [ 1 ] * n ); c.update()
		for b in names:
			if N( b ) not in SB or b == 'Root': continue
			for j in range( 4 ): curve( f'pose.bones["{ b }"].rotation_quaternion', j, Q[ b ][ :, j ] )
		for j in range( 3 ): curve( 'pose.bones["pelvis"].location', j, L[ :, j ] )
	for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
	rig.animation_data.action = None
	for o in set( bpy.data.objects ) - have: bpy.data.objects.remove( o )
	for a in list( bpy.data.actions ):
		if a.name not in made: bpy.data.actions.remove( a )
	for b in rig.pose.bones: b.matrix_basis = Matrix()
	print( 'CLIPS', len( made ) ); import json; json.dump( info, open( OUT + opt_name + '.json', 'w' ) ); return made
def export( f, objs, anim=True ):
	only( objs ); bpy.ops.export_scene.gltf( filepath=OUT + f, use_selection=True, export_materials='EXPORT', export_image_format='NONE', export_vertex_color='ACTIVE', export_yup=True, export_skins=True, export_def_bones=False, export_animations=anim, export_animation_mode='ACTIONS', export_force_sampling=False, export_optimize_animation_size=True, export_morph=False, export_rest_position_armature=True )
	print( 'WROTE', f, os.path.getsize( OUT + f ) // 1024, 'KB', sum( ntris( o ) for o in objs if o.type == 'MESH' ), 'tris' )
