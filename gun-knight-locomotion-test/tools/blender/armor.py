# Plate armour, fitted to the body it is built on.
#
# Every plate starts as a region of the man's own skin (chosen by which bones
# move it and where it is), is lifted off the body by its padding, smoothed
# until the anatomy is gone and only a steel form is left, then pushed back out
# wherever smoothing pulled it closer than its padding. The plate gets real
# thickness, bevelled edges, a brass roll on its border and rivets, and rides
# rigidly on one bone: steel does not stretch. Lames that overlap carry a hinge
# (point, axis, limit) for the runtime spring that makes them swing and settle.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree


class Body:
	"""The rest-pose body: world positions, normals, faces and bone weights."""

	def __init__( self, body, rig ):
		self.ob, self.rig = body, rig
		me = body.data
		mw = body.matrix_world
		n = len( me.vertices )
		co = np.empty( n * 3 )
		me.vertices.foreach_get( 'co', co )
		P = co.reshape( - 1, 3 )
		self.P = np.array( [ list( mw @ Vector( p ) ) for p in P ] )
		nr = np.empty( n * 3 )
		me.vertices.foreach_get( 'normal', nr )
		R = mw.to_3x3().inverted().transposed()
		self.N = np.array( [ list( ( R @ Vector( v ) ).normalized() ) for v in nr.reshape( - 1, 3 ) ] )
		self.faces = [ list( p.vertices ) for p in me.polygons ]
		names = [ g.name for g in body.vertex_groups ]
		self.W = { nm: np.zeros( n ) for nm in names }
		for v in me.vertices:
			for g in v.groups:
				self.W[ names[ g.group ] ][ v.index ] = g.weight
		self.bvh = BVHTree.FromPolygons( [ Vector( p ) for p in self.P ], self.faces )
		# bones at rest, world
		self.B = {}
		for b in rig.data.bones:
			self.B[ b.name ] = ( rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local, ( rig.matrix_world.to_3x3() @ b.matrix_local.to_3x3() ) )

	def w( self, *names ):
		out = np.zeros( len( self.P ) )
		for n in names:
			if n in self.W:
				out += self.W[ n ]
		return out

	def head( self, name ):
		return np.array( self.B[ name ][ 0 ] )

	def axis_t( self, name ):
		"""Distance of every vertex along a bone from its head, and from its axis."""
		h, t, _ = self.B[ name ]
		h, t = np.array( h ), np.array( t )
		d = ( t - h ) / np.linalg.norm( t - h )
		rel = self.P - h
		along = rel @ d
		radial = rel - np.outer( along, d )
		return along, np.linalg.norm( radial, axis=1 ), radial


def faces_in( body, mask ):
	return [ f for f in body.faces if all( mask[ i ] for i in f ) ]


def make_bm( body, faces, off ):
	bm = bmesh.new()
	vmap = {}
	for f in faces:
		for i in f:
			if i not in vmap:
				vmap[ i ] = bm.verts.new( Vector( body.P[ i ] + body.N[ i ] * off ) )
	for f in faces:
		try:
			bm.faces.new( [ vmap[ i ] for i in f ] )
		except ValueError:
			pass
	bm.verts.ensure_lookup_table()
	return bm


def keep_out( bm, body, off, tries=2 ):
	"""No point of the plate may sit closer to the skin than its padding."""
	for _ in range( tries ):
		for v in bm.verts:
			hit = body.bvh.find_nearest( v.co )
			if hit[ 0 ] is None:
				continue
			loc, nrm, idx, dist = hit
			if dist < off:
				d = v.co - loc
				if d.length < 1e-6 or d.dot( nrm ) < 0:
					d = nrm.copy()
				v.co = loc + d.normalized() * off


def convexify( bm ):
	"""Raise every point to the convex hull of the plate: forged plate is a smooth
	convex shell that bridges the body's hollows, it does not follow the muscles."""
	import bmesh as _bm
	bm.normal_update()
	h = _bm.new()
	vs = [ h.verts.new( v.co ) for v in bm.verts ]
	_bm.ops.convex_hull( h, input=vs )
	_bm.ops.delete( h, geom=[ v for v in h.verts if not v.link_faces ], context='VERTS' )
	tree = BVHTree.FromBMesh( h )
	for v in bm.verts:
		hit = tree.ray_cast( v.co - v.normal * 0.001, v.normal, 0.08 )
		if hit[ 0 ] is not None:
			v.co = hit[ 0 ]
	h.free()
	for _ in range( 4 ):
		_bm.ops.smooth_vert( bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True )


def largest_island( bm ):
	seen, best = set(), []
	for f in bm.faces:
		if f in seen:
			continue
		stack, isl = [ f ], []
		seen.add( f )
		while stack:
			g = stack.pop()
			isl.append( g )
			for e in g.edges:
				for h in e.link_faces:
					if h not in seen:
						seen.add( h )
						stack.append( h )
		if len( isl ) > len( best ):
			best = isl
	keep = set( best )
	bmesh.ops.delete( bm, geom=[ f for f in bm.faces if f not in keep ], context='FACES' )
	bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' )


def boundary_loops( bm ):
	edges = [ e for e in bm.edges if e.is_boundary ]
	adj = {}
	for e in edges:
		a, b = e.verts
		adj.setdefault( a, [] ).append( b )
		adj.setdefault( b, [] ).append( a )
	seen, loops = set(), []
	for start in adj:
		if start in seen:
			continue
		loop, prev, cur = [ start ], None, start
		seen.add( start )
		while True:
			nxt = [ x for x in adj[ cur ] if x is not prev and x not in seen ]
			if not nxt:
				break
			prev, cur = cur, nxt[ 0 ]
			seen.add( cur )
			loop.append( cur )
		if len( loop ) > 4:
			loops.append( [ v.co.copy() for v in loop ] )
	return loops


def to_object( bm, name, mat, coll ):
	me = bpy.data.meshes.new( name )
	bm.to_mesh( me )
	bm.free()
	ob = bpy.data.objects.new( name, me )
	coll.objects.link( ob )
	if mat:
		ob.data.materials.append( mat )
	return ob


def apply_mods( ob ):
	dg = bpy.context.evaluated_depsgraph_get()
	ev = ob.evaluated_get( dg )
	me = bpy.data.meshes.new_from_object( ev )
	old = ob.data
	ob.modifiers.clear()
	ob.data = me
	bpy.data.meshes.remove( old )


def smooth_shade( ob ):
	for p in ob.data.polygons:
		p.use_smooth = True


def trim_tube( loops, name, mat, coll, radius=0.0032, lift=0.0 ):
	"""A rolled brass edge along the plate's border."""
	cu = bpy.data.curves.new( name, 'CURVE' )
	cu.dimensions = '3D'
	cu.bevel_depth = radius
	cu.bevel_resolution = 2
	cu.use_fill_caps = True
	for pts in loops:
		sp = cu.splines.new( 'POLY' )
		sp.points.add( len( pts ) - 1 )
		for i, p in enumerate( pts ):
			sp.points[ i ].co = ( p.x, p.y, p.z, 1 )
		closed = ( pts[ 0 ] - pts[ - 1 ] ).length < 0.03
		sp.use_cyclic_u = closed
	ob = bpy.data.objects.new( name, cu )
	coll.objects.link( ob )
	dg = bpy.context.evaluated_depsgraph_get()
	me = bpy.data.meshes.new_from_object( ob.evaluated_get( dg ) )
	bpy.data.objects.remove( ob )
	bpy.data.curves.remove( cu )
	o2 = bpy.data.objects.new( name, me )
	coll.objects.link( o2 )
	o2.data.materials.append( mat )
	smooth_shade( o2 )
	return o2


def rivets( plate, loops, name, mat, coll, every=0.05, inset=0.012, r=0.0034 ):
	"""Dome-headed rivets a little in from the border, on the plate's outer face."""
	bvh = BVHTree.FromObject( plate, bpy.context.evaluated_depsgraph_get() )
	bm = bmesh.new()
	centre = Vector( np.mean( [ list( v.co ) for v in plate.data.vertices ], axis=0 ) )
	for pts in loops:
		acc = every / 2
		for a, b in zip( pts, pts[ 1: ] ):
			seg = ( b - a ).length
			while acc < seg:
				p = a.lerp( b, acc / seg )
				p = p + ( centre - p ).normalized() * inset
				loc, nrm, _, d = bvh.find_nearest( p )
				if loc is not None and d < 0.05:
					m = Matrix.Translation( loc ) @ nrm.to_track_quat( 'Z', 'Y' ).to_matrix().to_4x4() @ Matrix.Diagonal( Vector( ( r, r, r * 0.55, 1 ) ) )
					bmesh.ops.create_uvsphere( bm, u_segments=8, v_segments=5, radius=1, matrix=m )
				acc += every
			acc -= seg
	if not bm.verts:
		bm.free()
		return None
	ob = to_object( bm, name, mat, coll )
	smooth_shade( ob )
	return ob


def wear_colors( ob, seed ):
	"""Vertex colour R: convex edges (worn bright), G: hollows (grime), B: per-part random."""
	me = ob.data
	bm = bmesh.new()
	bm.from_mesh( me )
	bm.normal_update()
	conv = np.zeros( len( bm.verts ) )
	for v in bm.verts:
		s, n = 0.0, 0
		for e in v.link_edges:
			o = e.other_vert( v )
			d = o.co - v.co
			if d.length > 1e-7:
				s += v.normal.dot( d.normalized() )
				n += 1
		conv[ v.index ] = - s / max( n, 1 )
	bm.free()
	rnd = ( math.sin( seed * 12.9898 ) * 43758.5453 ) % 1.0
	if 'wear' in me.color_attributes:
		me.color_attributes.remove( me.color_attributes[ 'wear' ] )
	ca = me.color_attributes.new( 'wear', 'FLOAT_COLOR', 'POINT' )
	vals = np.zeros( ( len( me.vertices ), 4 ) )
	vals[ :, 0 ] = np.clip( conv * 4.0, 0, 1 )
	vals[ :, 1 ] = np.clip( - conv * 4.0, 0, 1 )
	vals[ :, 2 ] = rnd
	vals[ :, 3 ] = 1
	ca.data.foreach_set( 'color', vals.ravel() )
	me.color_attributes.active_color = ca
	me.color_attributes.render_color_index = me.color_attributes.find( 'wear' )


def parent_to_bone( ob, rig, bone ):
	ob.parent = rig
	ob.parent_type = 'BONE'
	ob.parent_bone = bone
	bpy.context.view_layer.update()
	ob.matrix_world = Matrix.Identity( 4 )


class Armory:
	def __init__( self, body, rig, mats, coll ):
		self.body = Body( body, rig )
		self.rig, self.mats, self.coll = rig, mats, coll
		self.parts = []  # meta for the runtime
		self.seed = 1

	def plate( self, name, mask, bone, off, thick=0.002, iters=12, subdiv=1, mat='gunmetal', trim='brass', trim_r=0.0032, rivet=True, hinge=None, ridge=0.0, shape=None, convex=False ):
		B = self.body
		faces = faces_in( B, mask )
		if len( faces ) < 3:
			print( 'plate', name, 'has no faces' )
			return None
		bm = make_bm( B, faces, off )
		largest_island( bm )
		for _ in range( iters ):
			bmesh.ops.smooth_vert( bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True )
		keep_out( bm, B, off )
		if convex:
			convexify( bm )
			keep_out( bm, B, off )
		if shape:
			shape( bm )
		for _ in range( subdiv ):
			bmesh.ops.subdivide_edges( bm, edges=bm.edges[ : ], cuts=1, use_grid_fill=True, smooth=1.0 )
		for _ in range( 3 ):
			bmesh.ops.smooth_vert( bm, verts=bm.verts, factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True )
		keep_out( bm, B, off )
		if ridge:
			bm.normal_update()
			c = Vector( np.mean( [ list( v.co ) for v in bm.verts ], axis=0 ) )
			for v in bm.verts:
				v.co += v.normal * ridge * math.exp( - ( ( v.co.x - c.x ) / 0.035 ) ** 2 )
		bm.normal_update()
		# outward normals: away from the body
		inward = sum( ( ( v.co - Vector( B.bvh.find_nearest( v.co )[ 0 ] ) ).dot( v.normal ) < 0 ) for v in bm.verts[ :50 ] )
		if inward > 25:
			bmesh.ops.reverse_faces( bm, faces=bm.faces[ : ] )
		loops = boundary_loops( bm )
		ob = to_object( bm, name, self.mats[ mat ], self.coll )
		sol = ob.modifiers.new( 'thick', 'SOLIDIFY' )
		sol.thickness = thick
		sol.offset = - 1
		sol.use_even_offset = False  # even offset turns any fold into a spike
		sol.use_quality_normals = True
		bev = ob.modifiers.new( 'bevel', 'BEVEL' )
		bev.width = min( 0.0012, thick * 0.45 )
		bev.segments = 2
		bev.limit_method = 'ANGLE'
		bev.angle_limit = math.radians( 40 )
		apply_mods( ob )
		smooth_shade( ob )
		wear_colors( ob, self.seed )
		self.seed += 1
		parent_to_bone( ob, self.rig, bone )
		info = { 'name': name, 'bone': bone, 'mat': mat }
		if hinge:
			info.update( hinge )
		self.parts.append( info )
		extra = []
		if trim and loops:
			t = trim_tube( loops, name + '_trim', self.mats[ trim ], self.coll, trim_r )
			wear_colors( t, self.seed )
			parent_to_bone( t, self.rig, bone )
			extra.append( t )
		if rivet and loops:
			r = rivets( ob, loops, name + '_rivets', self.mats[ 'steel_bright' ], self.coll )
			if r:
				parent_to_bone( r, self.rig, bone )
				extra.append( r )
		# trim and rivets ride with their plate (the runtime swings them together)
		for e in extra:
			self.parts.append( { 'name': e.name, 'bone': bone, 'follow': name } )
		return ob

	def helm( self, name, head_mask, bottom_z, off, shape=None, thick=0.0025 ):
		"""A closed great helm: a dome over a near-cylindrical skull, fitted with clearance."""
		import bmesh as _bm
		B = self.body
		P = B.P[ head_mask ]
		c = ( P.min( 0 ) + P.max( 0 ) ) / 2
		h = ( P.max( 0 ) - P.min( 0 ) ) / 2
		rx, ry = h[ 0 ] + off, h[ 1 ] + off
		top = P[ :, 2 ].max() + off
		bm = _bm.new()
		_bm.ops.create_uvsphere( bm, u_segments=48, v_segments=36, radius=1 )
		cz = c[ 2 ] + 0.02
		for v in bm.verts:
			x, y, z = v.co
			if z >= 0:
				# dome, slightly flattened on top like a sugarloaf
				v.co = Vector( ( c[ 0 ] + x * rx, c[ 1 ] + y * ry, cz + z * ( top - cz ) ) )
			else:
				r = math.hypot( x, y ) or 1
				k = 0.55 + 0.45 * ( x * x + y * y ) ** 0.5  # sides go straight down
				ux, uy = x / r * k, y / r * k
				v.co = Vector( ( c[ 0 ] + ux * rx, c[ 1 ] + uy * ry, cz + z * ( cz - bottom_z ) * 1.25 ) )
		_bm.ops.delete( bm, geom=[ f for f in bm.faces if f.calc_center_median().z < bottom_z ], context='FACES' )
		_bm.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' )
		_bm.ops.subdivide_edges( bm, edges=bm.edges[ : ], cuts=1, use_grid_fill=True )
		# a ridge down the face: the plates meet at a point, like a beak
		for v in bm.verts:
			if v.co.y < c[ 1 ]:
				v.co.y -= 0.018 * math.exp( - ( ( v.co.x - c[ 0 ] ) / 0.03 ) ** 2 ) * min( 1, ( c[ 1 ] - v.co.y ) / ry )
		keep_out( bm, B, 0.022 )
		if shape:
			shape( bm )
		bm.normal_update()
		loops = boundary_loops( bm )
		ob = to_object( bm, name, self.mats[ 'gunmetal' ], self.coll )
		sol = ob.modifiers.new( 'thick', 'SOLIDIFY' )
		sol.thickness = thick
		sol.offset = - 1
		sol.use_quality_normals = True
		bev = ob.modifiers.new( 'bevel', 'BEVEL' )
		bev.width = 0.001
		bev.segments = 2
		bev.limit_method = 'ANGLE'
		bev.angle_limit = math.radians( 40 )
		apply_mods( ob )
		smooth_shade( ob )
		wear_colors( ob, self.seed )
		self.seed += 1
		parent_to_bone( ob, self.rig, 'head' )
		self.parts.append( { 'name': name, 'bone': 'head', 'mat': 'gunmetal' } )
		if loops:
			t = trim_tube( [ l for l in loops if len( l ) > 30 ], name + '_trim', self.mats[ 'brass' ], self.coll, 0.004 )
			parent_to_bone( t, self.rig, 'head' )
			self.parts.append( { 'name': t.name, 'bone': 'head', 'follow': name } )
		return ob, c, rx, ry, top

	def band_plates( self, base, mask, t, edges, bone, off, step, overlap=0.008, bones=None, hinge_axis=None, limit=0.2, freq=3.0, damp=0.35, **kw ):
		"""Lames: the region cut into bands of the parameter t, each a little further out."""
		out = []
		n = len( edges ) - 1
		B = self.body
		for k in range( n ):
			a, b = edges[ k ] - overlap / 2, edges[ k + 1 ] + overlap / 2
			m = mask & ( t >= a ) & ( t <= b )
			o = off + step * k
			hinge = None
			if hinge_axis is not None:
				# hinge along the lame's upper edge (the edge nearest the previous band)
				sel = np.where( m & ( t <= a + 0.012 ) )[ 0 ]
				if len( sel ):
					hp = B.P[ sel ].mean( axis=0 ) + B.N[ sel ].mean( axis=0 ) * o
					hinge = { 'hinge': [ float( hp[ 0 ] ), float( hp[ 2 ] ), float( - hp[ 1 ] ) ], 'axis': [ float( hinge_axis[ 0 ] ), float( hinge_axis[ 2 ] ), float( - hinge_axis[ 1 ] ) ], 'limit': limit, 'freq': freq, 'damp': damp }
			bn = ( bones[ k ] if bones else bone )
			kk = dict( kw )
			if k != n - 1 and 'trim' not in kw:
				kk[ 'trim' ] = None  # brass only on the outer edge of the set
			p = self.plate( f'{base}_{k + 1}', m, bn, o, hinge=hinge, **kk )
			if p:
				out.append( p )
		return out

	def cloth( self, name, mask, off, mat, smooth=0 ):
		"""A soft layer (skinned): the region of the body, lifted by its thickness."""
		B = self.body
		src = B.ob
		bm = bmesh.new()
		bm.from_mesh( src.data )
		bm.verts.ensure_lookup_table()
		keep = set( np.where( mask )[ 0 ].tolist() )
		bmesh.ops.delete( bm, geom=[ f for f in bm.faces if not all( v.index in keep for v in f.verts ) ], context='FACES' )
		bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' )
		bm.normal_update()
		for v in bm.verts:
			v.co += v.normal * off / max( 1e-6, src.matrix_world.to_scale().x )
		for _ in range( smooth ):
			bmesh.ops.smooth_vert( bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True )
		me = bpy.data.meshes.new( name )
		bm.to_mesh( me )
		bm.free()
		ob = bpy.data.objects.new( name, me )
		self.coll.objects.link( ob )
		ob.matrix_world = src.matrix_world.copy()
		ob.parent = src.parent
		ob.matrix_parent_inverse = src.matrix_parent_inverse.copy()
		for g in src.vertex_groups:
			ob.vertex_groups.new( name=g.name )
		# vertex groups carry over through bmesh deform layer
		me.materials.clear()
		me.materials.append( self.mats[ mat ] )
		mod = ob.modifiers.new( 'arm', 'ARMATURE' )
		mod.object = self.rig
		smooth_shade( ob )
		self.parts.append( { 'name': name, 'skinned': True, 'mat': mat } )
		return ob
