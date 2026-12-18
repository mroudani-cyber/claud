# The sculpted armour (assets/raw/knight_upper_tripo.glb): a single fused shell from
# the helm down to mid-thigh, with a cape, a sword in the right fist and a plain
# shield in the left. This module fits it to our man and makes it his.
#
#   prep : blender -b build/knight_base.blend -P tools/blender/tripo.py -- prep
#          import, align to the man, weld the UV seams, cut the sword off, decimate;
#          saved as build/tripo_prep.blend (slow, run once)
#   dress: from build_knight.py, tripo.dress( arm ) poses the man's arms into the
#          sculpt, takes his skin weights, unposes the shell into his rest pose, and
#          splits the helm (and its visor) off as rigid parts on the head.
import bpy, bmesh, os, sys, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname( os.path.abspath( __file__ ) )
ROOT = os.path.abspath( os.path.join( HERE, '..', '..' ) )
RAW = os.path.join( ROOT, 'assets', 'raw', 'knight_upper_tripo.glb' )
PREP = os.path.join( ROOT, 'build', 'tripo_prep.blend' )

SCALE = 1.33
HELM_C = Vector( ( 0.005, 0.035, 0.345 ) )   # the helm's centre, in the sculpt's own units (facing +X)
# the sword blade and guard, cut along the blade's own frame (centre, length, width, thickness axes)
BLADE = ( ( -0.64362, -0.21899, 0.7818 ), ( -0.39622, -0.76829, -0.50273 ), ( -0.11084, 0.58357, -0.80447 ), ( 0.91144, -0.26302, -0.31638 ) )
BLADE_CUT = ( -0.24, 0.1, 0.018 )            # from (along the length), half width, half thickness
TRIS = 180000
SHIELD_FRAME = None


def np_co( ob ):
	n = len( ob.data.vertices )
	co = np.empty( n * 3 )
	ob.data.vertices.foreach_get( 'co', co )
	co = co.reshape( -1, 3 )
	M = np.array( ob.matrix_world )
	return co @ M[ :3, :3 ].T + M[ :3, 3 ]


def head_centre( body ):
	W = { g.index: g.name for g in body.vertex_groups }
	P = np.array( [ list( body.matrix_world @ v.co ) for v in body.data.vertices if any( W[ g.group ] == 'head' and g.weight > 0.5 for g in v.groups ) ] )
	return Vector( ( P.min( 0 ) + P.max( 0 ) ) / 2 )


def prep():
	body = bpy.data.objects[ 'knight_body' ]
	rig = body.parent
	rig.data.pose_position = 'REST'
	bpy.context.view_layer.update()
	hc = head_centre( body )
	bpy.ops.import_scene.gltf( filepath=RAW )
	ob = [ x for x in bpy.context.selected_objects if x.type == 'MESH' ][ 0 ]
	ob.name = 'tripo'
	ob.data.name = 'tripo'
	R = Matrix.Rotation( -math.pi / 2, 4, 'Z' )
	ob.matrix_world = Matrix.Translation( hc ) @ R @ Matrix.Scale( SCALE, 4 ) @ Matrix.Translation( -HELM_C ) @ ob.matrix_world
	ob.parent = None
	bpy.context.view_layer.objects.active = ob
	bpy.ops.object.select_all( action='DESELECT' )
	ob.select_set( True )
	bpy.ops.object.transform_apply( location=True, rotation=True, scale=True )
	for x in list( bpy.data.objects ):
		if x.type == 'EMPTY':
			bpy.data.objects.remove( x )
	# weld the seams the glTF split, then cut the blade away
	bm = bmesh.new()
	bm.from_mesh( ob.data )
	bmesh.ops.remove_doubles( bm, verts=bm.verts, dist=2e-5 )
	c, e1, e2, e3 = ( np.array( v ) for v in BLADE )
	a0, wd, th = BLADE_CUT
	cut = []
	for v in bm.verts:
		d = np.array( v.co ) - c
		if d @ e1 > a0 and abs( d @ e2 ) < wd and abs( d @ e3 ) < th:
			cut.append( v )
	print( 'blade verts', len( cut ) )
	bmesh.ops.delete( bm, geom=cut, context='VERTS' )
	bm.to_mesh( ob.data )
	bm.free()
	tris = sum( len( p.vertices ) - 2 for p in ob.data.polygons )
	mod = ob.modifiers.new( 'dec', 'DECIMATE' )
	mod.ratio = min( 1.0, TRIS / tris )
	bpy.ops.object.modifier_apply( modifier='dec' )
	print( 'tris', tris, '->', sum( len( p.vertices ) - 2 for p in ob.data.polygons ) )
	# keep only the sculpt in the prep file
	for x in list( bpy.data.objects ):
		if x != ob:
			bpy.data.objects.remove( x )
	bpy.ops.wm.save_as_mainfile( filepath=PREP )



# ---------------------------------------------------------------- dressing
def body_weights( body, names ):
	"""Dense (verts x bones) weight matrix of the body."""
	col = { n: i for i, n in enumerate( names ) }
	gi = { g.index: col.get( g.name ) for g in body.vertex_groups }
	W = np.zeros( ( len( body.data.vertices ), len( names ) ), np.float32 )
	for v in body.data.vertices:
		for g in v.groups:
			j = gi.get( g.group )
			if j is not None:
				W[ v.index, j ] = g.weight
	s = W.sum( 1, keepdims=True )
	return W / np.maximum( s, 1e-6 )


def evaluated_co( ob ):
	dg = bpy.context.evaluated_depsgraph_get()
	e = ob.evaluated_get( dg )
	me = e.to_mesh()
	co = np.empty( len( me.vertices ) * 3 )
	me.vertices.foreach_get( 'co', co )
	nr = np.empty( len( me.vertices ) * 3 )
	me.vertices.foreach_get( 'normal', nr )
	e.to_mesh_clear()
	M = np.array( ob.matrix_world )
	return co.reshape( -1, 3 ) @ M[ :3, :3 ].T + M[ :3, 3 ], nr.reshape( -1, 3 ) @ M[ :3, :3 ].T


def mesh_bvh( co, polys ):
	return BVHTree.FromPolygons( [ Vector( p ) for p in co ], polys )


def fit_arms( rig, body, bvh, Wb, names ):
	"""Pose the man's arms into the sculpt's: coordinate descent on each joint's rotation,
	pulling every arm vertex of his skin inside the armour."""
	pb = rig.pose.bones
	for b in pb:
		b.rotation_mode = 'QUATERNION'
	rig.data.pose_position = 'POSE'
	idx = { n: i for i, n in enumerate( names ) }
	out = {}
	for s in ( 'l', 'r' ):
		joints = [ f'upperarm_{s}', f'lowerarm_{s}', f'hand_{s}' ]
		w = sum( Wb[ :, idx[ j ] ] for j in joints )
		sel = np.where( w > 0.6 )[ 0 ][ ::4 ]
		x = np.zeros( 9 )

		def apply( x ):
			for k, j in enumerate( joints ):
				r = Vector( x[ 3 * k: 3 * k + 3 ] )
				pb[ j ].rotation_quaternion = Quaternion( r.normalized(), r.length ) if r.length > 1e-9 else Quaternion()
			bpy.context.view_layer.update()

		def cost( x ):
			apply( x )
			co, _ = evaluated_co( body )
			c = 0.0
			for i in sel:
				loc, nrm, _, d = bvh.find_nearest( Vector( co[ i ] ) )
				sd = ( Vector( co[ i ] ) - loc ).dot( nrm )
				c += max( 0.0, sd + 0.006 ) ** 2
			return c / len( sel ) + 2e-5 * float( x @ x )

		best = cost( x )
		print( 'arm', s, 'start', round( best * 1e4, 3 ) )
		for step in ( 0.24, 0.12, 0.06, 0.03, 0.015 ):
			for _ in range( 4 ):
				moved = False
				for k in range( 9 ):
					for sg in ( 1, -1 ):
						y = x.copy()
						y[ k ] += sg * step
						c = cost( y )
						if c < best:
							best, x, moved = c, y, True
							break
				if not moved:
					break
		apply( x )
		print( 'arm', s, 'fit', round( best * 1e4, 3 ), np.round( x, 3 ) )
		out[ s ] = x.tolist()
	return out


def skin_matrices( rig, names ):
	"""World-space skinning matrix of every bone (pose @ rest^-1)."""
	RW = rig.matrix_world
	RWi = RW.inverted()
	return np.array( [ np.array( RW @ rig.pose.bones[ n ].matrix @ rig.data.bones[ n ].matrix_local.inverted() @ RWi ) for n in names ] )


def dress( arm ):
	"""Put the sculpt on the man. Returns (armour, helm, visor) objects; meta goes into arm.parts."""
	B = arm.body
	body, rig = B.ob, arm.rig
	with bpy.data.libraries.load( PREP ) as ( src, dst ):
		dst.objects = [ 'tripo' ]
	ob = dst.objects[ 0 ]
	arm.coll.objects.link( ob )
	ob.name = 'armour'
	me = ob.data
	names = [ b.name for b in rig.data.bones if b.use_deform ] or [ b.name for b in rig.data.bones ]
	Wb = body_weights( body, names )
	idx = { n: i for i, n in enumerate( names ) }
	S = np_co( ob )
	polys = [ tuple( p.vertices ) for p in me.polygons ]
	bvh = mesh_bvh( S, polys )
	# 1. his arms into the sculpt's arms
	pose = fit_arms( rig, body, bvh, Wb, names )
	# 2. his skin weights, from the nearest point of his posed body
	co, nrm = evaluated_co( body )
	bpolys = [ tuple( p.vertices ) for p in body.data.polygons ]
	bb = mesh_bvh( co, bpolys )
	n = len( S )
	W = np.zeros( ( n, len( names ) ), np.float32 )
	dist = np.zeros( n )
	back = np.zeros( n )
	for i in range( n ):
		p = Vector( S[ i ] )
		loc, nr, fi, d = bb.find_nearest( p )
		vs = bpolys[ fi ]
		q = np.array( loc )
		iw = 1.0 / ( np.linalg.norm( co[ list( vs ) ] - q, axis=1 ) + 1e-4 )
		iw /= iw.sum()
		W[ i ] = iw @ Wb[ list( vs ) ]
		dist[ i ] = d
		back[ i ] = nr.y
	# the fingers of a fist that never opens: they ride on the hand
	for s in ( 'l', 'r' ):
		h = idx[ f'hand_{s}' ]
		for nm, j in idx.items():
			if nm.endswith( f'_{s}' ) and nm.split( '_' )[ 0 ] in ( 'thumb', 'index', 'middle', 'ring', 'pinky' ):
				W[ :, h ] += W[ :, j ]
				W[ :, j ] = 0
	# the shield: whatever stands well off the left hand or forearm is held rigid in the fist
	rigid = np.zeros( n, bool )
	guard = ( dist > 0.03 ) & ( W[ :, idx[ 'hand_r' ] ] + W[ :, idx[ 'lowerarm_r' ] ] > 0.5 )
	for s in ( 'l', ):
		hand = W[ :, idx[ f'hand_{s}' ] ] + W[ :, idx[ f'lowerarm_{s}' ] ]
		m = ( dist > 0.045 ) & ( hand > 0.5 )
		W[ m ] = 0
		W[ m, idx[ f'hand_{s}' ] ] = 1
		rigid |= m
		print( 'held off the', s, 'hand:', int( m.sum() ) )
	z = S[ :, 2 ]
	# the cape: off his back, it hangs from the upper back down to the pelvis
	cape = ( dist > 0.035 ) & ( back > 0.3 ) & ( z < 1.42 )
	t = np.clip( ( z - 0.8 ) / ( 1.4 - 0.8 ), 0, 1 )[ cape ]
	W[ cape ] = 0
	W[ cape, idx[ 'spine_03' ] ] = t
	W[ cape, idx[ 'pelvis' ] ] = 1 - t
	print( 'cape', int( cape.sum() ) )
	# the skirt of lames: below the hips it hangs from the pelvis, the thighs only push it
	hip = B.head( 'thigh_l' )[ 2 ]
	thigh = W[ :, idx[ 'thigh_l' ] ] + W[ :, idx[ 'thigh_r' ] ]
	m = ( z < hip + 0.02 ) & ( thigh > 0 )
	f = 0.55 * thigh[ m ]
	for s in ( 'l', 'r' ):
		W[ m, idx[ f'thigh_{s}' ] ] *= 0.45
	W[ m, idx[ 'pelvis' ] ] += f
	# smooth over the shell's own edges (not across the held shield's rigid weights)
	ev = np.empty( len( me.edges ) * 2, int )
	me.edges.foreach_get( 'vertices', ev )
	ev = ev.reshape( -1, 2 )
	for _ in range( 4 ):
		acc = np.zeros_like( W )
		cnt = np.zeros( n )
		np.add.at( acc, ev[ :, 0 ], W[ ev[ :, 1 ] ] )
		np.add.at( acc, ev[ :, 1 ], W[ ev[ :, 0 ] ] )
		np.add.at( cnt, ev[ :, 0 ], 1 )
		np.add.at( cnt, ev[ :, 1 ], 1 )
		Wn = 0.5 * W + 0.5 * acc / np.maximum( cnt, 1 )[ :, None ]
		W = np.where( rigid[ :, None ], W, Wn )
	# four influences, normalised
	top = np.argsort( -W, axis=1 )[ :, :4 ]
	W4 = np.take_along_axis( W, top, 1 )
	W4 /= np.maximum( W4.sum( 1, keepdims=True ), 1e-6 )
	# 3. unpose: v_rest = (sum w M)^-1 v_posed
	Ms = skin_matrices( rig, names )
	Mv = np.einsum( 'nk,nkij->nij', W4, Ms[ top ] )
	Sh = np.concatenate( [ S, np.ones( ( n, 1 ) ) ], 1 )
	R = np.einsum( 'nij,nj->ni', np.linalg.inv( Mv ), Sh )[ :, :3 ]
	for b in rig.pose.bones:
		b.rotation_quaternion = Quaternion()
		b.location = ( 0, 0, 0 )
	rig.data.pose_position = 'REST'
	bpy.context.view_layer.update()
	# the shield's frame at rest (centre of its face, +z out of the face, +y toward the elbow)
	Q = R[ rigid ]
	c = Q.mean( 0 )
	_, _, Vt = np.linalg.svd( Q - c, full_matrices=False )
	el = np.array( B.head( 'lowerarm_l' ) )
	wr = np.array( B.head( 'hand_l' ) )
	nz = Vt[ 2 ] if Vt[ 2 ] @ ( c - wr ) > 0 else -Vt[ 2 ]
	ny = Vt[ 0 ] if Vt[ 0 ] @ ( el - wr ) > 0 else -Vt[ 0 ]
	ny = ny - nz * ( ny @ nz )
	ny /= np.linalg.norm( ny )
	nx = np.cross( ny, nz )
	face = c + nz * np.max( ( Q - c ) @ nz )
	global SHIELD_FRAME
	SHIELD_FRAME = Matrix( [ [ nx[ 0 ], ny[ 0 ], nz[ 0 ], face[ 0 ] ], [ nx[ 1 ], ny[ 1 ], nz[ 1 ], face[ 1 ] ], [ nx[ 2 ], ny[ 2 ], nz[ 2 ], face[ 2 ] ], [ 0, 0, 0, 1 ] ] )
	ext = ( Q - c ) @ np.stack( [ nx, ny, nz ], 1 )
	print( 'shield size', np.round( ext.max( 0 ) - ext.min( 0 ), 3 ) )
	Mi = np.array( ob.matrix_world.inverted() )
	me.vertices.foreach_set( 'co', ( R @ Mi[ :3, :3 ].T + Mi[ :3, 3 ] ).ravel() )
	me.update()
	# 4. groups and armature
	ob.vertex_groups.clear()
	groups = [ ob.vertex_groups.new( name=nm ) for nm in names ]
	for i in range( n ):
		for k in range( 4 ):
			if W4[ i, k ] > 1e-4:
				groups[ top[ i, k ] ].add( [ i ], float( W4[ i, k ] ), 'REPLACE' )
	ob.parent = rig
	ob.matrix_parent_inverse = rig.matrix_world.inverted()
	mod = ob.modifiers.new( 'arm', 'ARMATURE' )
	mod.object = rig
	for p in me.polygons:
		p.use_smooth = True
	# the sword's guard, left in the right fist
	bm = bmesh.new()
	bm.from_mesh( me )
	bm.verts.ensure_lookup_table()
	bmesh.ops.delete( bm, geom=[ bm.verts[ i ] for i in np.where( guard )[ 0 ] ], context='VERTS' )
	bm.to_mesh( me )
	bm.free()
	print( 'guard verts cut', int( guard.sum() ) )
	arm.parts.append( { 'name': ob.name, 'skinned': True, 'mat': 'sculpt' } )
	return ob, pose


def split( ob, mask, name ):
	"""Move the faces whose vertices are all in mask (by index) into a new object."""
	me = ob.data
	keep = set( np.where( mask )[ 0 ].tolist() )
	bm = bmesh.new()
	bm.from_mesh( me )
	out = bm.copy()
	bmesh.ops.delete( bm, geom=[ f for f in bm.faces if all( v.index in keep for v in f.verts ) ], context='FACES' )
	bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' )
	bm.to_mesh( me )
	bm.free()
	bmesh.ops.delete( out, geom=[ f for f in out.faces if not all( v.index in keep for v in f.verts ) ], context='FACES' )
	bmesh.ops.delete( out, geom=[ v for v in out.verts if not v.link_faces ], context='VERTS' )
	m2 = bpy.data.meshes.new( name )
	out.to_mesh( m2 )
	out.free()
	o2 = bpy.data.objects.new( name, m2 )
	for c in ob.users_collection:
		c.objects.link( o2 )
	o2.matrix_world = ob.matrix_world.copy()
	for mt in me.materials:
		m2.materials.append( mt )
	return o2


def world_co( ob ):
	return np_co( ob )


def helm( arm, ob ):
	"""Lift the helm off the shell (everything riding the head bone above the gorget),
	fit it round his skull, and hang it rigid on the head bone."""
	B = arm.body
	rig = arm.rig
	gi = ob.vertex_groups[ 'head' ].index
	hw = np.array( [ next( ( g.weight for g in v.groups if g.group == gi ), 0.0 ) for v in ob.data.vertices ] )
	S = world_co( ob )
	neck = B.head( 'head' )
	m = ( hw > 0.5 ) & ( S[ :, 2 ] > neck[ 2 ] - 0.1 )
	h = split( ob, m, 'helm' )
	h.vertex_groups.clear()
	print( 'helm faces', len( h.data.polygons ) )
	# fit: his skull inside the shell, with a few millimetres of padding
	P = world_co( h )
	bvh = mesh_bvh( P, [ tuple( p.vertices ) for p in h.data.polygons ] )
	w = B.w( 'head' )
	hz = B.P[ :, 2 ]
	head = B.P[ ( w > 0.6 ) & ( hz > neck[ 2 ] + 0.02 ) ][ ::3 ]
	c = ( P.min( 0 ) + P.max( 0 ) ) / 2

	def pen( dy, dz, k ):
		q = ( head - c - np.array( [ 0, dy, dz ] ) ) / k + c
		t = 0.0
		for p in q:
			loc, nr, _, d = bvh.find_nearest( Vector( p ) )
			if loc is None:
				continue
			t += max( 0.0, ( Vector( p ) - loc ).dot( nr ) + 0.014 ) ** 2
		return t / len( q )

	best = ( pen( 0, 0, 1 ), 0.0, 0.0, 1.0 )
	print( 'helm pen start', round( best[ 0 ] * 1e4, 3 ) )
	for dy in np.linspace( -0.02, 0.03, 6 ):
		for dz in np.linspace( -0.01, 0.04, 6 ):
			for k in ( 1.0, 1.05, 1.1, 1.15, 1.2 ):
				e = pen( dy, dz, k ) + 0.002 * ( k - 1 ) ** 2 + 0.01 * ( dy * dy + dz * dz )
				if e < best[ 0 ]:
					best = ( e, dy, dz, k )
	_, dy, dz, k = best
	print( 'helm fit', np.round( best, 4 ) )
	out = 0
	for p in ( head - c - np.array( [ 0, dy, dz ] ) ) / k + c:
		loc, nr, _, d = bvh.find_nearest( Vector( p ) )
		out += ( Vector( p ) - loc ).dot( nr ) > -0.008
	print( 'helm: head points within 8 mm of the shell or out', out, '/', len( head ) )
	P = ( P - c ) * k + c + np.array( [ 0, dy, dz ] )
	h.data.vertices.foreach_set( 'co', P.ravel() )
	h.matrix_world = Matrix.Identity( 4 )
	h.data.update()
	for p in h.data.polygons:
		p.use_smooth = True
	A_parent( h, rig, 'head' )
	arm.parts.append( { 'name': 'helm', 'bone': 'head', 'helm': True, 'mat': 'sculpt' } )
	return h


def A_parent( ob, rig, bone ):
	import armor as A
	A.parent_to_bone( ob, rig, bone )


def conform( arm, shell, names, inset=0.003 ):
	"""Pull the soft layers under the shell wherever they poke out through it."""
	P = world_co( shell )
	bvh = mesh_bvh( P, [ tuple( p.vertices ) for p in shell.data.polygons ] )
	for nm in names:
		o = bpy.data.objects.get( nm )
		if not o:
			continue
		Q = world_co( o )
		moved = 0
		for i, p in enumerate( Q ):
			loc, nr, _, d = bvh.find_nearest( Vector( p ), 0.06 )
			if loc is None:
				continue
			sd = ( Vector( p ) - loc ).dot( nr )
			if sd > -inset:
				Q[ i ] = np.array( loc - nr * inset )
				moved += 1
		Mi = np.array( o.matrix_world.inverted() )
		o.data.vertices.foreach_set( 'co', ( Q @ Mi[ :3, :3 ].T + Mi[ :3, 3 ] ).ravel() )
		o.data.update()
		print( 'conform', nm, moved, '/', len( Q ) )


if __name__ == '__main__':
	argv = sys.argv[ sys.argv.index( '--' ) + 1: ] if '--' in sys.argv else []
	if argv and argv[ 0 ] == 'prep':
		prep()
