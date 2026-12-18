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
HELM_CUT = ( 1.552, 0.27 )     # z of the helm's rim plane at y = -0.10, and its rise per metre back
HELM_AXIS_Y = -0.03
HELM_R = 0.13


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


def surface_colors( ob, S, bvh, ev, cape, dist, back, armw ):
	"""Per-vertex wear colour, as every forged part has it: R convex edges (rubbed bright),
	G occlusion (grime, rust), B a seed; and A the cloth mask (the cape), all measured on
	the sculpt's own geometry: its baked colour map has the lighting in it and cannot be used."""
	me = ob.data
	n = len( S )
	N = np.empty( n * 3 )
	me.vertices.foreach_get( 'normal', N )
	N = N.reshape( -1, 3 )
	# occlusion: 14 rays over the hemisphere, 9 cm
	rng = np.random.default_rng( 7 )
	D = rng.normal( size=( 14, 3 ) )
	D /= np.linalg.norm( D, axis=1, keepdims=True )
	occ = np.zeros( n )
	for i in range( n ):
		nv = Vector( N[ i ] )
		o = Vector( S[ i ] ) + nv * 0.0015
		h = 0
		for d in D:
			dv = Vector( d )
			if dv.dot( nv ) < 0:
				dv = -dv
			dv = ( dv + nv * 0.3 ).normalized()
			if bvh.ray_cast( o, dv, 0.09 )[ 0 ] is not None:
				h += 1
		occ[ i ] = h / len( D )
	# convexity: the neighbours' mean against the normal
	acc = np.zeros( ( n, 3 ) )
	cnt = np.zeros( n )
	np.add.at( acc, ev[ :, 0 ], S[ ev[ :, 1 ] ] )
	np.add.at( acc, ev[ :, 1 ], S[ ev[ :, 0 ] ] )
	np.add.at( cnt, ev[ :, 0 ], 1 )
	np.add.at( cnt, ev[ :, 1 ], 1 )
	lap = ( acc / np.maximum( cnt, 1 )[ :, None ] - S )
	conv = -( lap * N ).sum( 1 )

	def smooth( a, k ):
		for _ in range( k ):
			b = np.zeros( n )
			np.add.at( b, ev[ :, 0 ], a[ ev[ :, 1 ] ] )
			np.add.at( b, ev[ :, 1 ], a[ ev[ :, 0 ] ] )
			a = 0.5 * a + 0.5 * b / np.maximum( cnt, 1 )
		return a

	conv = smooth( conv, 2 )
	edge = np.clip( conv / max( np.percentile( conv, 97 ), 1e-6 ), 0, 1 )
	occ = smooth( occ, 2 )
	cav = np.clip( ( occ - 0.25 ) / 0.6, 0, 1 )
	# the cape: grow the sure core over the sheet it belongs to (off the body, facing back)
	m = cape.copy()
	ok = ( dist > 0.012 ) & ( back > -0.2 ) & ( S[ :, 2 ] < 1.46 ) & ( armw < 0.2 )
	for _ in range( 60 ):
		g = m.copy()
		g[ ev[ :, 0 ] ] |= m[ ev[ :, 1 ] ]
		g[ ev[ :, 1 ] ] |= m[ ev[ :, 0 ] ]
		g &= ok
		if ( g == m ).all():
			break
		m = g
	cloth = smooth( m.astype( float ), 2 )
	print( 'surface: cape verts', int( m.sum() ), 'mean occlusion', round( float( occ.mean() ), 3 ), 'edge>0.5', int( ( edge > 0.5 ).sum() ) )
	col = np.stack( [ edge, cav, np.full( n, 0.37 ), cloth ], 1 ).astype( np.float32 )
	for a in list( me.color_attributes ):
		me.color_attributes.remove( a )
	at = me.color_attributes.new( 'Col', 'FLOAT_COLOR', 'POINT' )
	at.data.foreach_set( 'color', col.ravel() )
	me.color_attributes.active_color = at
	me.color_attributes.render_color_index = 0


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
	# the helm, by its rim: above a plane from under the chin (y -0.10, z 1.552) up to the
	# nape (z 1.579 at y 0), and within its own radius (the pauldrons' standing collars are not it)
	dy = S[ :, 1 ] - HELM_AXIS_Y
	r = np.hypot( S[ :, 0 ], np.where( dy < 0, dy * 0.6, dy ) )   # the visor juts forward: reach further in front
	hm = ( S[ :, 2 ] > HELM_CUT[ 0 ] + HELM_CUT[ 1 ] * ( S[ :, 1 ] + 0.10 ) ) & ( r < HELM_R )
	g = ob.vertex_groups.new( name='HELM' )
	g.add( np.where( hm )[ 0 ].tolist(), 1.0, 'REPLACE' )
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
	# the right hand goes: it was sculpted round the sword's grip, and without the sword it is
	# torn; a plate gauntlet on the finger bones takes its place (and closes on the gun)
	hr = W[ :, idx[ 'hand_r' ] ] + sum( W[ :, idx[ nm ] ] for nm in idx if nm.endswith( '_r' ) and nm.split( '_' )[ 0 ] in ( 'thumb', 'index', 'middle', 'ring', 'pinky' ) )
	guard = ( hr > 0.35 ) | ( ( dist > 0.03 ) & ( hr > 0.15 ) )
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
	armw0 = sum( W[ :, idx[ f'{b}_{sd}' ] ] for b in ( 'upperarm', 'lowerarm', 'hand' ) for sd in 'lr' )
	cape_seed = cape & ( armw0 < 0.2 )
	cape = cape_seed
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
	surface_colors( ob, S, bvh, ev, cape_seed, dist, back, armw0 )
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
	for g in list( ob.vertex_groups ):
		if g.name != 'HELM':
			ob.vertex_groups.remove( g )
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
	print( 'hands and sword guard cut', int( guard.sum() ) )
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
	if m2.color_attributes:
		m2.color_attributes.active_color = m2.color_attributes[ 0 ]
		m2.color_attributes.render_color_index = 0
	return o2


def world_co( ob ):
	return np_co( ob )


def helm( arm, ob ):
	"""Lift the helm off the shell (everything riding the head bone above the gorget),
	fit it round his skull, and hang it rigid on the head bone."""
	B = arm.body
	rig = arm.rig
	gi = ob.vertex_groups[ 'HELM' ].index
	m = np.array( [ any( g.group == gi for g in v.groups ) for v in ob.data.vertices ] )
	ob.vertex_groups.remove( ob.vertex_groups[ 'HELM' ] )
	neck = B.head( 'head' )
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
			t += max( 0.0, ( Vector( p ) - loc ).dot( nr ) + 0.008 ) ** 2
		return t / len( q )

	best = ( pen( 0, 0, 1 ), 0.0, 0.0, 1.0 )
	print( 'helm pen start', round( best[ 0 ] * 1e4, 3 ) )
	for dy in np.linspace( -0.01, 0.01, 5 ):
		for dz in ( 0.0, 0.005, 0.01, 0.015 ):
			for k in np.arange( 1.0, 1.23, 0.02 ):
				e = pen( dy, dz, k ) + 2e-5 * ( k - 1 ) ** 2 + 2e-4 * ( dy * dy + dz * dz )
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
	liner( arm, h )
	return h


def liner( arm, h, gap=0.004 ):
	"""The padded arming cap inside the helm: a closed quilted dome a few millimetres inside the
	steel, so nothing of the head shows through the helm's pierced work. It comes off with it."""
	P = world_co( h )
	bvh = mesh_bvh( P, [ tuple( p.vertices ) for p in h.data.polygons ] )
	c = Vector( ( P.min( 0 ) + P.max( 0 ) ) / 2 )
	lo = P[ :, 2 ].min()
	bm = bmesh.new()
	bmesh.ops.create_icosphere( bm, subdivisions=5, radius=1.0 )
	rad = []
	for v in bm.verts:
		d = v.co.normalized()
		hit = bvh.ray_cast( c, d, 0.4 )[ 0 ]
		rad.append( ( hit - c ).length - gap if hit else None )
	ok = [ r for r in rad if r is not None ]
	fill = float( np.median( ok ) )
	R = np.array( [ r if r is not None else fill for r in rad ] )
	# a padded cap is smooth: relax the radii over the sphere, never pushing out past the steel
	nb = [ [ e.other_vert( v ).index for e in v.link_edges ] for v in bm.verts ]
	R0 = R.copy()
	for _ in range( 6 ):
		R = np.minimum( R0, 0.5 * R + 0.5 * np.array( [ R[ n ].mean() for n in nb ] ) )
	for v, r in zip( bm.verts, R ):
		v.co = c + v.co.normalized() * float( r )
	# open at the neck: nothing below the chin line of the helm
	bmesh.ops.delete( bm, geom=[ f for f in bm.faces if min( v.co.z for v in f.verts ) < lo + 0.05 ], context='FACES' )
	bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' )
	me = bpy.data.meshes.new( 'helm_liner' )
	bm.to_mesh( me )
	bm.free()
	ob = bpy.data.objects.new( 'helm_liner', me )
	arm.coll.objects.link( ob )
	me.materials.append( arm.mats[ 'gambeson' ] )
	for f in me.polygons:
		f.use_smooth = True
	A_parent( ob, arm.rig, 'head' )
	arm.parts.append( { 'name': 'helm_liner', 'bone': 'head', 'helm': True, 'mat': 'gambeson' } )
	print( 'liner faces', len( me.polygons ), 'rays missed', len( rad ) - len( ok ) )
	return ob


def A_parent( ob, rig, bone ):
	import armor as A
	A.parent_to_bone( ob, rig, bone )


def conform( arm, shell, names, inset=0.004 ):
	"""Keep the soft layers under the shell(s): a vertex whose way out along its normal does not
	meet the shell, but whose way in does, is outside it and goes back under the plate."""
	verts, polys = [], []
	for sh in ( shell if isinstance( shell, ( list, tuple ) ) else [ shell ] ):
		base = len( verts )
		verts += [ Vector( p ) for p in world_co( sh ) ]
		polys += [ [ base + i for i in p.vertices ] for p in sh.data.polygons ]
	bvh = BVHTree.FromPolygons( verts, polys )
	for nm in names:
		o = bpy.data.objects.get( nm )
		if not o:
			continue
		Q = world_co( o )
		o.data.update()
		N = np.empty( len( o.data.vertices ) * 3 )
		o.data.vertices.foreach_get( 'normal', N )
		N = N.reshape( -1, 3 ) @ np.array( o.matrix_world )[ :3, :3 ].T
		moved = 0
		for i, p in enumerate( Q ):
			v, n = Vector( p ), Vector( N[ i ] ).normalized()
			out_hit = bvh.ray_cast( v, n, 0.12 )[ 0 ]
			if out_hit is not None and ( out_hit - v ).length > inset:
				continue
			in_hit = bvh.ray_cast( v + n * 0.001, -n, 0.06 )[ 0 ]
			if out_hit is not None:
				Q[ i ] = np.array( out_hit - n * inset )
				moved += 1
			elif in_hit is not None:
				Q[ i ] = np.array( in_hit - n * inset )
				moved += 1
		Mi = np.array( o.matrix_world.inverted() )
		o.data.vertices.foreach_set( 'co', ( Q @ Mi[ :3, :3 ].T + Mi[ :3, 3 ] ).ravel() )
		o.data.update()
		print( 'conform', nm, moved, '/', len( Q ) )



# ---------------------------------------------------------------- baldric, sword, holster
def torso_bvh( shell ):
	"""The shell without the arms and the held shield: what straps and kit lie on."""
	names = [ g.name for g in shell.vertex_groups ]
	arm = [ shell.vertex_groups[ n ].index for n in names if n.startswith( ( 'upperarm', 'lowerarm', 'hand' ) ) ]
	me = shell.data
	wa = np.zeros( len( me.vertices ) )
	for v in me.vertices:
		wa[ v.index ] = sum( g.weight for g in v.groups if g.group in arm )
	P = world_co( shell )
	polys = [ tuple( p.vertices ) for p in me.polygons if max( wa[ list( p.vertices ) ] ) < 0.3 ]
	return mesh_bvh( P, polys ), P, wa


def circ( a, k, fn ):
	n = len( a )
	return np.array( [ fn( a[ [ ( i + j ) % n for j in range( -k, k + 1 ) ] ] ) for i in range( n ) ] )


def baldric( arm, shell ):
	"""A leather baldric over the right shoulder, across the chest to the left hip and up the
	back: laid on the shell's outer surface (an upper envelope, so it bridges the relief like a
	strap pulled tight), skinned like the shell under it. Returns the line of its back run
	(guard point, direction down the back, outward normal) for the sword."""
	bvh, P, wa = torso_bvh( shell )
	P1 = Vector( ( -0.11, 0.0, 1.6 ) )     # over the right shoulder, beside the neck
	P2 = Vector( ( 0.23, 0.0, 0.98 ) )     # the left hip
	C = ( P1 + P2 ) / 2 + Vector( ( 0, 0.02, 0 ) )
	u = ( P2 - P1 ).normalized()
	v = Vector( ( 0, 1, 0 ) )
	n = u.cross( v ).normalized()
	N = 160
	ph = np.linspace( 0, 2 * math.pi, N, endpoint=False )
	R = np.zeros( N )
	for i, a in enumerate( ph ):
		d = u * math.cos( a ) + v * math.sin( a )
		hit = bvh.ray_cast( C + d * 0.8, -d, 0.8 )[ 0 ]
		R[ i ] = ( hit - C ).length if hit else np.nan
	ok = ~np.isnan( R )
	R[ ~ok ] = np.interp( ph[ ~ok ], ph[ ok ], R[ ok ], period=2 * math.pi )
	R = circ( circ( R, 4, np.max ), 4, np.mean ) + 0.006
	pts = [ C + ( u * math.cos( a ) + v * math.sin( a ) ) * r for a, r in zip( ph, R ) ]
	half, th = 0.024, 0.005
	bm = bmesh.new()
	rows = []
	for k, p in enumerate( pts ):
		t = ( pts[ ( k + 1 ) % N ] - pts[ k - 1 ] ).normalized()
		out = ( p - C ).normalized()
		w = t.cross( out ).normalized()
		o2 = out * th
		rows.append( [ bm.verts.new( p + w * half ), bm.verts.new( p - w * half ), bm.verts.new( p - w * half + o2 ), bm.verts.new( p + w * half + o2 ) ] )
	for k in range( N ):
		a, b = rows[ k ], rows[ ( k + 1 ) % N ]
		for j in range( 4 ):
			bm.faces.new( ( a[ j ], a[ ( j + 1 ) % 4 ], b[ ( j + 1 ) % 4 ], b[ j ] ) )
	me = bpy.data.meshes.new( 'baldric' )
	bm.to_mesh( me )
	bm.free()
	ob = bpy.data.objects.new( 'baldric', me )
	arm.coll.objects.link( ob )
	me.materials.append( arm.mats[ 'leather' ] )
	for f in me.polygons:
		f.use_smooth = True
	# skin: the weights of the nearest torso vertex of the shell
	from mathutils.kdtree import KDTree
	torso = np.where( wa < 0.3 )[ 0 ]
	kd = KDTree( len( torso ) )
	for j, i in enumerate( torso ):
		kd.insert( Vector( P[ i ] ), j )
	kd.balance()
	sv = shell.data.vertices
	gname = { g.index: g.name for g in shell.vertex_groups }
	groups = {}
	for vtx in me.vertices:
		_, j, _ = kd.find( vtx.co )
		for g in sv[ torso[ j ] ].groups:
			nm = gname[ g.group ]
			if nm not in groups:
				groups[ nm ] = ob.vertex_groups.new( name=nm )
			groups[ nm ].add( [ vtx.index ], g.weight, 'REPLACE' )
	ob.parent = arm.rig
	ob.matrix_parent_inverse = arm.rig.matrix_world.inverted()
	ob.modifiers.new( 'arm', 'ARMATURE' ).object = arm.rig
	arm.parts.append( { 'name': 'baldric', 'skinned': True, 'mat': 'leather' } )
	# its back run: the points behind him between the hip and the shoulder blade
	back = np.array( [ list( p ) for p in pts if p.y > C.y + 0.05 and 1.0 < p.z < 1.48 ] )
	c = back.mean( 0 )
	_, _, Vt = np.linalg.svd( back - c )
	dn = Vt[ 0 ] if Vt[ 0 ][ 2 ] < 0 else -Vt[ 0 ]
	outw = np.cross( dn, n )
	if outw[ 1 ] < 0:
		outw = -outw
	# the guard just below the shoulder blade line, on the strap
	g = c + dn * ( ( 1.42 - c[ 2 ] ) / dn[ 2 ] )
	print( 'baldric', N, 'pts; back run dir', np.round( dn, 3 ), 'guard', np.round( g, 3 ) )
	return Vector( g ), Vector( dn ), Vector( outw ).normalized()


def remount( arm, meta, shell ):
	"""Hang the sword on the baldric and the holster on the right hip lames, clear of the shell."""
	import mount as MT
	rig = arm.rig
	W = meta[ 'weapons' ]
	g, dn, outw = baldric( arm, shell )
	sw = bpy.data.objects[ W[ 'sword' ][ 'root' ] ]
	sw.parent = None
	sw.matrix_world = MT.frame_up( g, dn, outw )
	bpy.context.view_layer.update()
	skip = { arm.body.ob.name } | { o.name for k in W for o in bpy.data.objects[ W[ k ][ 'root' ] ].children_recursive }
	bvh = MT.obstacle_bvh( skip )
	moved, c = MT.settle( sw, bvh, outw, 0.004, start=0.15 )
	MT.parent_keep( sw, rig, 'spine_03' )
	meta[ 'mounts' ][ 'sword' ] = { 'bone': 'spine_03', 'pushed': moved, 'clearance': c }
	print( 'sword on the baldric', moved, c )
	# holster: on the right hip lames below the belt, a little behind the side seam
	tb, P, wa = torso_bvh( shell )
	a = math.radians( -85 )   # the hip side: further back the cape flares out over it
	d = Vector( ( math.sin( a ), -math.cos( a ), 0 ) )   # bearing: 0 = front (-y), 90 = his left (+x)
	z = 0.98
	hit = tb.ray_cast( Vector( ( 0, 0.02, z ) ) + d * 0.6, -d, 0.6 )[ 0 ]
	ho = bpy.data.objects[ W[ 'holster' ][ 'root' ] ]
	ho.parent = None
	at = ( hit if hit else Vector( ( -0.2, 0.05, z ) ) ) + d * 0.05
	# as before: muzzle down and a little back, its face forward (the revolver rides in it)
	ho.matrix_world = MT.frame_up( at, Vector( ( 0, 0.28, -1 ) ), Vector( ( 0, -1, 0.25 ) ) )
	bpy.context.view_layer.update()
	# against the hip only: at rest his forearm hangs where the holster goes, and would hold it off
	verts, polys = [], []
	for o in bpy.data.objects:
		if o.type != 'MESH' or o.name in skip or o.name.startswith( 'floor' ) or o.name in ( 'armour', arm.body.ob.name ):
			continue
		mw = o.matrix_world
		base = len( verts )
		verts += [ mw @ v.co for v in o.data.vertices ]
		polys += [ [ base + i for i in p.vertices ] for p in o.data.polygons ]
	base = len( verts )
	verts += [ Vector( p ) for p in P ]
	keep = [ tuple( p.vertices ) for p in shell.data.polygons if max( wa[ list( p.vertices ) ] ) < 0.3 ]
	polys += [ [ base + i for i in f ] for f in keep ]
	hip = BVHTree.FromPolygons( verts, polys )
	moved, c = MT.settle( ho, hip, d, 0.006, start=0.2 )
	MT.parent_keep( ho, rig, 'pelvis' )
	meta[ 'mounts' ][ 'holster' ] = { 'bone': 'pelvis', 'pushed': moved, 'clearance': c }
	print( 'holster on the hip', moved, c )



def clean_hem( ob, below, band=0.05 ):
	"""A straight hem: the open edge of a skinned layer comes out stair-stepped from the faces of
	the body it was cut from; every border vertex in the band above `below` goes down to it."""
	bm = bmesh.new()
	bm.from_mesh( ob.data )
	M = ob.matrix_world
	Mi = M.inverted()
	n = 0
	for v in bm.verts:
		if not v.is_boundary:
			continue
		w = M @ v.co
		if below - 0.005 < w.z < below + band:
			w.z = below
			v.co = Mi @ w
			n += 1
	bm.to_mesh( ob.data )
	bm.free()
	print( 'hem', ob.name, n )



def enarmes( arm, shell ):
	"""The shield's leather straps round the left forearm (the enarmes): rings laid on the
	vambrace's outer surface, held with the shield (rigid on the hand, the wrist stays straight)."""
	from mathutils.bvhtree import BVHTree
	rig = arm.rig
	M = rig.matrix_world
	wr = M @ rig.data.bones[ 'hand_l' ].head_local
	el = M @ rig.data.bones[ 'lowerarm_l' ].head_local
	u = ( el - wr ).normalized()
	a = u.cross( Vector( ( 0, 0, 1 ) ) )
	if a.length < 1e-3:
		a = u.cross( Vector( ( 0, 1, 0 ) ) )
	a.normalize()
	b = u.cross( a ).normalized()
	V = [ Vector( p ) for p in np_co( shell ) ]
	bvh = BVHTree.FromPolygons( V, [ list( p.vertices ) for p in shell.data.polygons ] )
	N = 96
	ph = np.linspace( 0, 2 * math.pi, N, endpoint=False )
	made = []
	for k, t in enumerate( ( 0.28, 0.7 ) ):
		C = wr + ( el - wr ) * t
		R = np.zeros( N )
		for i, f in enumerate( ph ):
			d = a * math.cos( f ) + b * math.sin( f )
			hit = bvh.ray_cast( C, d, 0.12 )[ 0 ]
			R[ i ] = ( hit - C ).length if hit else np.nan
		ok = ~np.isnan( R )
		if ok.sum() < N * 0.5:
			print( 'enarme', k, 'no forearm surface found' )
			continue
		R[ ~ok ] = np.interp( ph[ ~ok ], ph[ ok ], R[ ok ], period=2 * math.pi )
		R = circ( circ( np.minimum( R, np.median( R ) * 1.35 ), 3, np.max ), 3, np.mean ) + 0.004
		half, th = 0.017, 0.004
		bm = bmesh.new()
		rows = []
		for i, ( f, r ) in enumerate( zip( ph, R ) ):
			d = a * math.cos( f ) + b * math.sin( f )
			p = C + d * r
			rows.append( [ bm.verts.new( p + u * half ), bm.verts.new( p - u * half ), bm.verts.new( p - u * half + d * th ), bm.verts.new( p + u * half + d * th ) ] )
		for i in range( N ):
			r0, r1 = rows[ i ], rows[ ( i + 1 ) % N ]
			for j in range( 4 ):
				bm.faces.new( ( r0[ j ], r0[ ( j + 1 ) % 4 ], r1[ ( j + 1 ) % 4 ], r1[ j ] ) )
		# the buckle: a small steel frame on the outside of the ring
		name = f'enarme_{k + 1}'
		me = bpy.data.meshes.new( name )
		bm.to_mesh( me )
		bm.free()
		ob = bpy.data.objects.new( name, me )
		arm.coll.objects.link( ob )
		me.materials.append( arm.mats[ 'leather' ] )
		for f in me.polygons:
			f.use_smooth = True
		A_parent( ob, rig, 'hand_l' )
		arm.parts.append( { 'name': name, 'bone': 'hand_l' } )
		made.append( ( name, float( np.median( R ) ) ) )
	print( 'enarmes', made )


def cape_split( arm, shell ):
	"""Lift the cape off the shell into its own skinned mesh, for the runtime cloth.
	Its colour alpha keeps the wool mask (> 0.65) and carries how far each point may
	swing from its skinned place: A = 0.7 + 0.3 * freedom; the seams it hangs from
	(shoulders, the sides where it meets the steel) are held, the hem is free."""
	me = shell.data
	n = len( me.vertices )
	c = np.zeros( n * 4 )
	me.attributes[ 'Col' ].data.foreach_get( 'color', c )
	A = c.reshape( -1, 4 )[ :, 3 ]
	cape = split( shell, A > 0.5, 'cape' )
	cape.parent = shell.parent
	cape.matrix_parent_inverse = shell.matrix_parent_inverse.copy()
	for g in shell.vertex_groups:
		cape.vertex_groups.new( name=g.name )
	mod = cape.modifiers.new( 'arm', 'ARMATURE' )
	mod.object = arm.rig
	for p in cape.data.polygons:
		p.use_smooth = True
	cm = cape.data
	m = len( cm.vertices )
	P = np_co( cape )
	# the seam: cape vertices on an open edge whose shell counterpart stayed on the shell
	bm = bmesh.new()
	bm.from_mesh( cm )
	seam = np.array( [ v.is_boundary for v in bm.verts ] )
	bm.free()
	S = np_co( shell )
	from mathutils.kdtree import KDTree
	kd = KDTree( len( S ) )
	for i, q in enumerate( S ):
		kd.insert( q, i )
	kd.balance()
	near = np.array( [ kd.find( P[ i ] )[ 2 ] < 1e-4 for i in range( m ) ] ) & seam
	kd2 = KDTree( int( near.sum() ) )
	for k, i in enumerate( np.where( near )[ 0 ] ):
		kd2.insert( P[ i ], k )
	kd2.balance()
	ds = np.array( [ kd2.find( P[ i ] )[ 2 ] for i in range( m ) ] )
	z = P[ :, 2 ]
	free = np.clip( ( ds - 0.03 ) / 0.22, 0, 1 ) * np.clip( ( 1.18 - z ) / 0.4, 0, 1 ) ** 0.8
	cc = np.zeros( m * 4 )
	cm.attributes[ 'Col' ].data.foreach_get( 'color', cc )
	cc = cc.reshape( -1, 4 )
	cc[ :, 3 ] = 0.7 + 0.3 * free
	cm.attributes[ 'Col' ].data.foreach_set( 'color', cc.ravel() )
	cm.update()
	arm.parts.append( { 'name': 'cape', 'skinned': True, 'mat': 'sculpt', 'cloth': True } )
	print( 'cape', m, 'verts; seam', int( near.sum() ), '; free > 0.5:', int( ( free > 0.5 ).sum() ) )
	return cape


def capsules( arm, cape ):
	"""The body's collision capsules, measured off the body under the steel: each is a
	segment between two bone heads (twinned left and right across the trunk), with a
	radius at each end at the body's girth there plus what it wears, and never so fat
	that the cape's own rest drape would sit inside it."""
	B = arm.body
	rig = arm.rig
	M = rig.matrix_world
	H = lambda b: np.array( M @ rig.data.bones[ b ].head_local )
	T_ = lambda b: np.array( M @ rig.data.bones[ b ].tail_local )
	P = B.P
	C = np_co( cape )
	out = []

	def make( ra, rb, a, b, sel, add, off=( 0, 0, 0 ), side=0 ):
		pa, pb = a + np.array( off ), b + np.array( off )
		d = pb - pa
		L2 = d @ d
		Q = P[ sel ]
		if side:
			Q = Q[ np.sign( Q[ :, 0 ] ) == side ]
		t = np.clip( ( Q - pa ) @ d / L2, 0, 1 )
		dist = np.linalg.norm( Q - ( pa + t[ :, None ] * d ), axis=1 )
		inner = ( t > 0.02 ) & ( t < 0.98 )
		r0 = np.percentile( dist[ inner & ( t < 0.5 ) ], 70 ) + add
		r1 = np.percentile( dist[ inner & ( t >= 0.5 ) ], 70 ) + add
		tc = np.clip( ( C - pa ) @ d / L2, 0, 1 )
		dc = np.linalg.norm( C - ( pa + tc[ :, None ] * d ), axis=1 )
		rt = r0 + ( r1 - r0 ) * tc
		over = rt - ( dc - 0.008 )
		if ( over > 0 ).any():
			k = np.clip( 1 - over.max() / max( r0, r1 ), 0.5, 1 )
			r0, r1 = r0 * k, r1 * k
		out.append( { 'a': ra, 'b': rb, 'pa': to_gl( pa ), 'pb': to_gl( pb ), 'r0': round( float( r0 ), 4 ), 'r1': round( float( r1 ), 4 ) } )

	w = B.w
	for s, sg in ( ( 'l', 1 ), ( 'r', - 1 ) ):
		make( f'thigh_{s}', f'calf_{s}', H( f'thigh_{s}' ), H( f'calf_{s}' ), w( f'thigh_{s}' ) > 0.5, 0.016 )
		make( f'calf_{s}', f'foot_{s}', H( f'calf_{s}' ), H( f'foot_{s}' ), w( f'calf_{s}' ) > 0.5, 0.014 )
		make( f'upperarm_{s}', f'lowerarm_{s}', H( f'upperarm_{s}' ), H( f'lowerarm_{s}' ), w( f'upperarm_{s}' ) > 0.5, 0.03 )
		make( f'lowerarm_{s}', f'hand_{s}', H( f'lowerarm_{s}' ), H( f'hand_{s}' ), w( f'lowerarm_{s}' ) > 0.5, 0.022 )
		make( 'pelvis', 'spine_02', H( 'pelvis' ), H( 'spine_02' ), w( 'pelvis', 'spine_01' ) > 0.5, 0.012, ( 0.07 * sg, 0, 0 ), sg )
		make( 'spine_02', 'neck_01', H( 'spine_02' ), H( 'neck_01' ), w( 'spine_02', 'spine_03' ) > 0.5, 0.012, ( 0.075 * sg, 0, 0 ), sg )
	# the helm: a short upright capsule through its middle, inside its steel
	hm = np_co( bpy.data.objects[ 'helm' ] )
	hc = ( hm.min( 0 ) + hm.max( 0 ) ) / 2
	rh = float( np.percentile( np.linalg.norm( ( hm - hc )[ :, :2 ], axis=1 ), 40 ) )
	out.append( { 'a': 'head', 'b': 'head', 'pa': to_gl( hc - ( 0, 0, 0.05 ) ), 'pb': to_gl( hc + ( 0, 0, 0.04 ) ), 'r0': round( rh, 4 ), 'r1': round( rh, 4 ) } )
	# the scabbard over the cape: the cloth swings under it, never through it (cape only)
	sc = next( ( o for o in bpy.data.objects if o.type == 'MESH' and '05_scabbard_body' in o.name ), None )
	if sc:
		V = np.array( [ sc.matrix_world @ v.co for v in sc.data.vertices ] )
		c0 = V.mean( 0 )
		u = np.linalg.svd( V - c0 )[ 2 ][ 0 ]
		t = ( V - c0 ) @ u
		out.append( { 'a': 'spine_03', 'b': 'spine_03', 'cape': True, 'pa': to_gl( c0 + u * t.min() ), 'pb': to_gl( c0 + u * t.max() ), 'r0': 0.022, 'r1': 0.016 } )
	for c in out:
		print( 'capsule', c[ 'a' ], c[ 'b' ], c[ 'r0' ], c[ 'r1' ] )
	return out


def to_gl( v ):
	return [ round( float( v[ 0 ] ), 5 ), round( float( v[ 2 ] ), 5 ), round( float( - v[ 1 ] ), 5 ) ]

if __name__ == '__main__':
	argv = sys.argv[ sys.argv.index( '--' ) + 1: ] if '--' in sys.argv else []
	if argv and argv[ 0 ] == 'prep':
		prep()
