# Hang the kit on the knight at rest pose: sword across the back, revolver in its
# holster on the right rear hip, gun-shield on the left forearm. Each root is moved
# out along a push direction until every vertex clears the armor by a margin, then
# parented to its bone. The shotgun stays free: the game puts it in his hands.
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree


def frame( origin, X, fwd ):
	"""Weapon frame in Blender: X = weapon x, Y = -fwd, Z = up = X x Y."""
	X = Vector( X ).normalized()
	F = ( Vector( fwd ) - X * X.dot( Vector( fwd ) ) ).normalized()
	Y = - F
	Z = X.cross( Y )
	m = Matrix( ( X, Y, Z ) ).transposed().to_4x4()
	m.translation = Vector( origin )
	return m


def frame_up( origin, fwd, up ):
	F = Vector( fwd ).normalized()
	U = ( Vector( up ) - F * F.dot( Vector( up ) ) ).normalized()
	Y = - F
	X = Y.cross( U )
	m = Matrix( ( X, Y, U ) ).transposed().to_4x4()
	m.translation = Vector( origin )
	return m


def obstacle_bvh( skip ):
	verts, polys = [], []
	for o in bpy.data.objects:
		if o.type != 'MESH' or o.name in skip or o.name.startswith( 'floor' ):
			continue
		mw = o.matrix_world
		base = len( verts )
		verts += [ mw @ v.co for v in o.data.vertices ]
		polys += [ [ base + i for i in p.vertices ] for p in o.data.polygons ]
	return BVHTree.FromPolygons( verts, polys )


def kit_points( root ):
	pts = []
	for o in root.children_recursive:
		if o.type == 'MESH':
			mw = o.matrix_world
			step = max( 1, len( o.data.vertices ) // 400 )
			pts += [ mw @ o.data.vertices[ i ].co for i in range( 0, len( o.data.vertices ), step ) ]
	return pts


def min_distance( pts, bvh ):
	worst = 1e9
	for p in pts:
		loc, nrm, _, d = bvh.find_nearest( p, 0.5 )
		if loc is not None:
			worst = min( worst, d )
	return worst


def settle( root, bvh, push, margin, step=0.003, start=0.3 ):
	"""Come in from `start` metres out along push until the kit is `margin` from the armor.
	Unsigned distances, so open cloth shells and inverted normals cannot fool it."""
	push = Vector( push ).normalized()
	goal = root.matrix_world.translation.copy()
	t = start
	while t > - 0.05:
		root.matrix_world.translation = goal + push * t
		bpy.context.view_layer.update()
		if min_distance( kit_points( root ), bvh ) < margin:
			t += step
			break
		t -= step
	root.matrix_world.translation = goal + push * t
	bpy.context.view_layer.update()
	return round( t, 4 ), round( min_distance( kit_points( root ), bvh ), 4 )


def parent_keep( ob, rig, bone ):
	mw = ob.matrix_world.copy()
	ob.parent = rig
	ob.parent_type = 'BONE'
	ob.parent_bone = bone
	bpy.context.view_layer.update()
	ob.matrix_world = mw
	bpy.context.view_layer.update()


def to_gltf( v ):
	return [ round( v[ 0 ], 5 ), round( v[ 2 ], 5 ), round( - v[ 1 ], 5 ) ]


def mount_all( rig, body, weapons ):
	R = lambda n: bpy.data.objects[ weapons[ n ][ 'root' ] ]
	kit = { R( n ).name for n in weapons }
	skip = { body.name } | { o.name for n in weapons for o in R( n ).children_recursive }
	bvh = obstacle_bvh( skip )
	B = { b.name: ( rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local ) for b in rig.data.bones }
	out = {}

	# sword: guard behind the right shoulder blade, the scabbard running down to the left hip,
	# flat of the blade against the back. The actor faces -Y; his left is +X.
	s3 = B[ 'spine_03' ][ 0 ]
	guard = Vector( ( - 0.13, s3.y + 0.12, s3.z + 0.16 ) )
	tip = Vector( ( 0.27, s3.y + 0.1, guard.z - 0.86 ) )
	sw = R( 'sword' )
	sw.matrix_world = frame_up( guard, tip - guard, ( 0, 1, 0 ) )
	moved, c = settle( sw, bvh, ( 0, 1, 0 ), 0.012 )
	parent_keep( sw, rig, 'spine_03' )
	out[ 'sword' ] = { 'bone': 'spine_03', 'pushed': moved, 'clearance': c }

	# holster on the right buttock, muzzle down and a little back, butt to the rear for the draw
	pel = B[ 'pelvis' ][ 0 ]
	ho = R( 'holster' )
	at = Vector( ( - 0.17, pel.y + 0.06, pel.z - 0.02 ) )
	ho.matrix_world = frame_up( at, ( 0, 0.28, - 1 ), ( 0, - 1, 0.25 ) )
	moved, c = settle( ho, bvh, ( - 0.55, 0.85, 0 ), 0.01 )
	rv = R( 'revolver' )
	rv.matrix_world = ho.matrix_world.copy()
	parent_keep( ho, rig, 'pelvis' )
	rv.parent = ho
	rv.matrix_parent_inverse = Matrix.Identity( 4 )
	rv.matrix_basis = Matrix.Identity( 4 )
	out[ 'holster' ] = { 'bone': 'pelvis', 'pushed': moved, 'clearance': c }

	# shield on the left forearm: forearm across the inside, face outward
	el, wr = B[ 'lowerarm_l' ]
	d = ( wr - el ).normalized()
	f = Vector( ( 1, 0, 0 ) )
	f = ( f - d * d.dot( f ) ).normalized()
	sh = R( 'shield' )
	org = el + d * 0.17 + f * 0.085
	sh.matrix_world = frame( org, - d, f )
	moved, c = settle( sh, bvh, f, 0.006 )
	parent_keep( sh, rig, 'lowerarm_l' )
	out[ 'shield' ] = { 'bone': 'lowerarm_l', 'pushed': moved, 'clearance': c }
	for k, v in out.items():
		print( 'mount', k, v )
	return out
