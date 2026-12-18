# The knight's weapons, part by part (see docs/BLUEPRINT_SPEC.md for the bill
# of materials and the sources of the dimensions).
#
# Each weapon is an empty with one child object per part. A moving part has
# its origin on its real pivot (hammer pin, hinge pin, the slide's rest
# position), so the game moves it by turning or sliding that node.
#
# Weapon frame, written here as (x, up, fwd): x to the right, up, and fwd
# toward the muzzle. In Blender that is (x, -fwd, up); after glTF export the
# muzzle points down +Z and up is +Y.
import bpy, bmesh, math
from mathutils import Vector, Matrix
import armor as A


def V( x, up, fwd ):
	return Vector( ( x, - fwd, up ) )


class Kit:
	def __init__( self, name, mats, coll ):
		self.root = bpy.data.objects.new( name, None )
		self.root.empty_display_size = 0.05
		coll.objects.link( self.root )
		self.mats, self.coll, self.name = mats, coll, name
		self.parts = []
		self.seed = hash( name ) % 997

	def add( self, part, bm, mat, pivot=( 0, 0, 0 ), moves=None, bevel=0.0, smooth=True, parent=None ):
		"""bm is in weapon coordinates (Blender axes); the object origin goes on the pivot."""
		piv = V( *pivot )
		bmesh.ops.translate( bm, verts=bm.verts, vec=- piv )
		me = bpy.data.meshes.new( f'{self.name}_{part}' )
		bm.to_mesh( me )
		bm.free()
		ob = bpy.data.objects.new( f'{self.name}_{part}', me )
		self.coll.objects.link( ob )
		ob.data.materials.append( self.mats[ mat ] )
		ob.parent = parent or self.root
		ob.location = piv if parent is None else piv - parent.location
		if bevel:
			b = ob.modifiers.new( 'bevel', 'BEVEL' )
			b.width = bevel
			b.segments = 2
			b.limit_method = 'ANGLE'
			b.angle_limit = math.radians( 35 )
			A.apply_mods( ob )
		if smooth:
			for p in ob.data.polygons:
				p.use_smooth = True
			ob.data.set_sharp_from_angle( angle=math.radians( 40 ) ) if hasattr( ob.data, 'set_sharp_from_angle' ) else None
		A.wear_colors( ob, self.seed + len( self.parts ) )
		info = { 'part': part, 'node': ob.name, 'mat': mat, 'pivot': [ pivot[ 0 ], pivot[ 1 ], pivot[ 2 ] ] }
		if moves:
			info[ 'moves' ] = moves
		self.parts.append( info )
		return ob


# ------------------------------------------------------------------ primitives
def bm_box( size, at, rot=None ):
	bm = bmesh.new()
	sx, su, sf = size
	m = Matrix.Translation( V( *at ) )
	if rot:
		m = m @ rot
	bmesh.ops.create_cube( bm, size=1, matrix=m @ Matrix.Diagonal( Vector( ( sx, sf, su, 1 ) ) ) )
	return bm


def bm_lathe( profile, at, segs=28, axis='fwd' ):
	"""Surface of revolution about the fwd axis. profile: [(fwd, radius)], radius 0 closes."""
	bm = bmesh.new()
	rings = []
	for f, r in profile:
		ring = []
		for k in range( segs ):
			a = 2 * math.pi * k / segs
			ring.append( bm.verts.new( V( at[ 0 ] + math.cos( a ) * r, at[ 1 ] + math.sin( a ) * r, at[ 2 ] + f ) ) )
		rings.append( ring )
	for r0, r1 in zip( rings, rings[ 1: ] ):
		for k in range( segs ):
			bm.faces.new( ( r0[ k ], r0[ ( k + 1 ) % segs ], r1[ ( k + 1 ) % segs ], r1[ k ] ) )
	bmesh.ops.remove_doubles( bm, verts=bm.verts, dist=1e-6 )
	bm.normal_update()
	return bm


def bm_pipe( r_out, r_in, f0, f1, at=( 0, 0 ), segs=28 ):
	"""A tube with a real bore: outer wall, muzzle and breech faces, inner wall."""
	x, u = at
	prof = [ ( f0, r_in ), ( f0, r_out ), ( f1, r_out ), ( f1, r_in ), ( f0 + 0.0001, r_in ) ]
	return bm_lathe( prof, ( x, u, 0 ), segs )


def bm_loft( sections, segs=24 ):
	"""Elliptical cross-sections [(fwd, centre_up, half_width, half_height)], capped."""
	bm = bmesh.new()
	rings = []
	for f, cu, hw, hh in sections:
		ring = []
		for k in range( segs ):
			a = 2 * math.pi * k / segs
			# a superellipse: a stock is rounder than a box and squarer than an ellipse
			c, s = math.cos( a ), math.sin( a )
			e = 0.7
			ring.append( bm.verts.new( V( math.copysign( abs( c ) ** e, c ) * hw, cu + math.copysign( abs( s ) ** e, s ) * hh, f ) ) )
		rings.append( ring )
	for r0, r1 in zip( rings, rings[ 1: ] ):
		for k in range( segs ):
			bm.faces.new( ( r0[ k ], r0[ ( k + 1 ) % segs ], r1[ ( k + 1 ) % segs ], r1[ k ] ) )
	bm.faces.new( rings[ 0 ][ ::- 1 ] )
	bm.faces.new( rings[ - 1 ] )
	bm.normal_update()
	return bm


def bm_loft_v( sections, segs=20, e=0.6 ):
	"""Horizontal superellipse rings stacked downward: [(up, centre_fwd, half_x, half_fwd)], capped."""
	bm = bmesh.new()
	rings = []
	for u, cf, hw, hd in sections:
		ring = []
		for k in range( segs ):
			a = 2 * math.pi * k / segs
			c, s = math.cos( a ), math.sin( a )
			ring.append( bm.verts.new( V( math.copysign( abs( c ) ** e, c ) * hw, u, cf + math.copysign( abs( s ) ** e, s ) * hd ) ) )
		rings.append( ring )
	for r0, r1 in zip( rings, rings[ 1: ] ):
		for k in range( segs ):
			bm.faces.new( ( r0[ k ], r1[ k ], r1[ ( k + 1 ) % segs ], r0[ ( k + 1 ) % segs ] ) )
	bm.faces.new( rings[ 0 ] )
	bm.faces.new( rings[ - 1 ][ ::- 1 ] )
	bmesh.ops.recalc_face_normals( bm, faces=bm.faces )
	bm.normal_update()
	return bm


def bm_torus( R, r, at, axis='x', segs=24, rsegs=8, arc=2 * math.pi, a0=0.0 ):
	bm = bmesh.new()
	rings = []
	n = segs if arc >= 2 * math.pi - 1e-6 else segs + 1
	for i in range( n ):
		a = a0 + arc * i / segs
		ring = []
		for j in range( rsegs ):
			b = 2 * math.pi * j / rsegs
			rr = R + r * math.cos( b )
			if axis == 'x':  # ring in the up-fwd plane
				p = ( r * math.sin( b ), rr * math.cos( a ), rr * math.sin( a ) )
			else:  # 'fwd': ring in the x-up plane
				p = ( rr * math.cos( a ), rr * math.sin( a ), r * math.sin( b ) )
			ring.append( bm.verts.new( V( at[ 0 ] + p[ 0 ], at[ 1 ] + p[ 1 ], at[ 2 ] + p[ 2 ] ) ) )
		rings.append( ring )
	pairs = list( zip( rings, rings[ 1: ] ) ) + ( [ ( rings[ - 1 ], rings[ 0 ] ) ] if n == segs else [] )
	for r0, r1 in pairs:
		for j in range( rsegs ):
			bm.faces.new( ( r0[ j ], r0[ ( j + 1 ) % rsegs ], r1[ ( j + 1 ) % rsegs ], r1[ j ] ) )
	return bm


def bm_join( *bms ):
	out = bmesh.new()
	for b in bms:
		me = bpy.data.meshes.new( 'tmp' )
		b.to_mesh( me )
		out.from_mesh( me )
		bpy.data.meshes.remove( me )
		b.free()
	return out


# ------------------------------------------------------------------ shotgun
def shotgun( mats, coll ):
	k = Kit( 'shotgun', mats, coll )
	BA_U = 0.024   # barrel axis height above the grip origin
	MT_U = 0.001   # magazine tube axis
	k.add( '01_receiver', bm_join(
		bm_box( ( 0.034, 0.058, 0.2 ), ( 0, 0.012, 0.07 ) ),
		bm_box( ( 0.03, 0.018, 0.05 ), ( 0, - 0.024, 0.06 ) ) ), 'gunmetal', bevel=0.0015 )
	k.add( '02_barrel', bm_pipe( 0.0125, 0.00925, 0.17, 0.68, ( 0, BA_U ) ), 'gunmetal' )
	k.add( '02b_bore', bm_lathe( [ ( 0.171, 0.0091 ), ( 0.679, 0.0091 ) ], ( 0, BA_U, 0 ), 20 ), 'bore' )
	k.add( '03_magazine_tube', bm_lathe( [ ( 0.17, 0 ), ( 0.17, 0.0105 ), ( 0.62, 0.0105 ), ( 0.62, 0 ) ], ( 0, MT_U, 0 ) ), 'gunmetal' )
	k.add( '04_magazine_cap', bm_lathe( [ ( 0.62, 0 ), ( 0.62, 0.0118 ), ( 0.638, 0.0118 ), ( 0.642, 0.008 ), ( 0.642, 0 ) ], ( 0, MT_U, 0 ) ), 'brass' )
	# the pump: a walnut forend with gripping grooves; it slides back 95 mm
	prof = [ ( 0.25, 0.0108 ), ( 0.25, 0.017 ) ]
	f = 0.255
	while f < 0.415:
		prof += [ ( f, 0.0205 ), ( f + 0.009, 0.0205 ), ( f + 0.011, 0.0188 ), ( f + 0.014, 0.0188 ) ]
		f += 0.016
	prof += [ ( 0.42, 0.017 ), ( 0.42, 0.0108 ) ]
	pump = k.add( '05_forend', bm_lathe( prof, ( 0, MT_U, 0 ), 32 ), 'walnut', pivot=( 0, MT_U, 0.33 ), moves={ 'type': 'slide', 'axis': [ 0, 0, - 1 ], 'travel': 0.095 } )
	k.add( '06_action_bars', bm_join( bm_box( ( 0.003, 0.007, 0.2 ), ( 0.0118, MT_U, 0.22 ) ), bm_box( ( 0.003, 0.007, 0.2 ), ( - 0.0118, MT_U, 0.22 ) ) ),
		'gunmetal', pivot=( 0, MT_U, 0.33 ), parent=pump )
	k.add( '07_bolt', bm_box( ( 0.022, 0.026, 0.085 ), ( 0.004, 0.026, 0.11 ) ), 'steel_bright', pivot=( 0.004, 0.026, 0.11 ),
		moves={ 'type': 'slide', 'axis': [ 0, 0.08, - 1 ], 'travel': 0.095 }, bevel=0.001 )
	# exposed hammer on a pin at the back of the receiver
	ham = bm_join( bm_box( ( 0.008, 0.03, 0.012 ), ( 0, 0.05, - 0.022 ) ), bm_box( ( 0.012, 0.006, 0.018 ), ( 0, 0.066, - 0.032 ) ) )
	k.add( '08_hammer', ham, 'gunmetal', pivot=( 0, 0.036, - 0.02 ), moves={ 'type': 'rotate', 'axis': [ 1, 0, 0 ], 'angle': - 0.66 }, bevel=0.0008 )
	trig = bm_join( bm_box( ( 0.005, 0.026, 0.006 ), ( 0, - 0.035, 0.012 ) ), bm_box( ( 0.005, 0.008, 0.008 ), ( 0, - 0.046, 0.008 ) ) )
	k.add( '09_trigger', trig, 'gunmetal', pivot=( 0, - 0.024, 0.014 ), moves={ 'type': 'rotate', 'axis': [ 1, 0, 0 ], 'angle': 0.21 }, bevel=0.0008 )
	k.add( '10_trigger_guard', bm_torus( 0.026, 0.0028, ( 0, - 0.024, 0.012 ), 'x', 24, 8, math.pi, math.pi / 2 ), 'gunmetal' )
	# perforated brass heat shield over the barrel (trench pattern)
	hs = bmesh.new()
	R, segs, rows = 0.0195, 14, 36
	grid = {}
	for i in range( rows + 1 ):
		for j in range( segs + 1 ):
			a = math.pi * ( 0.08 + 0.84 * j / segs )
			grid[ i, j ] = hs.verts.new( V( math.cos( a ) * R, BA_U + math.sin( a ) * R, 0.2 + 0.4 * i / rows ) )
	for i in range( rows ):
		for j in range( segs ):
			hole = ( i % 3 == 1 ) and ( j % 3 == 1 ) and 2 <= j <= segs - 3
			if not hole:
				hs.faces.new( ( grid[ i, j ], grid[ i, j + 1 ], grid[ i + 1, j + 1 ], grid[ i + 1, j ] ) )
	shield_ob = k.add( '11_heat_shield', hs, 'brass' )
	sol = shield_ob.modifiers.new( 's', 'SOLIDIFY' )
	sol.thickness = 0.0012
	A.apply_mods( shield_ob )
	A.wear_colors( shield_ob, 5 )
	k.add( '12_barrel_band', bm_join( bm_lathe( [ ( 0.6, 0.0132 ), ( 0.6, 0.0145 ), ( 0.614, 0.0145 ), ( 0.614, 0.0132 ) ], ( 0, BA_U, 0 ) ),
		bm_lathe( [ ( 0.6, 0.0112 ), ( 0.6, 0.0124 ), ( 0.614, 0.0124 ), ( 0.614, 0.0112 ) ], ( 0, MT_U, 0 ) ) ), 'brass' )
	k.add( '13_bayonet_lug', bm_box( ( 0.008, 0.01, 0.03 ), ( 0, BA_U - 0.016, 0.655 ) ), 'gunmetal', bevel=0.0008 )
	bead = bmesh.new()
	bmesh.ops.create_uvsphere( bead, u_segments=10, v_segments=6, radius=0.0022, matrix=Matrix.Translation( V( 0, BA_U + 0.0135, 0.672 ) ) )
	k.add( '14_front_bead', bead, 'brass' )
	# walnut stock: wrist, comb and a tall butt with drop
	k.add( '15_stock', bm_loft( [ ( - 0.028, 0.006, 0.016, 0.026 ), ( - 0.07, - 0.004, 0.014, 0.021 ), ( - 0.12, - 0.014, 0.017, 0.033 ),
		( - 0.2, - 0.026, 0.019, 0.05 ), ( - 0.27, - 0.036, 0.0205, 0.06 ), ( - 0.318, - 0.042, 0.021, 0.064 ) ], 28 ), 'walnut' )
	k.add( '16_butt_plate', bm_loft( [ ( - 0.318, - 0.042, 0.0212, 0.0645 ), ( - 0.325, - 0.042, 0.0212, 0.0645 ) ], 28 ), 'gunmetal' )
	k.add( '17_sling_swivels', bm_join( bm_torus( 0.009, 0.0015, ( 0, - 0.098, - 0.25 ), 'x', 16, 6 ), bm_torus( 0.009, 0.0015, ( 0, BA_U - 0.03, 0.607 ), 'x', 16, 6 ) ), 'gunmetal' )
	# shells: five in the tube, one in the chamber (and the template the game ejects)
	for i in range( 5 ):
		f0 = 0.27 + i * 0.07
		k.add( f'18_shell_{i + 1}', bm_join( bm_lathe( [ ( f0, 0 ), ( f0, 0.0098 ), ( f0 + 0.058, 0.0098 ), ( f0 + 0.058, 0 ) ], ( 0, MT_U, 0 ), 16 ) ), 'shell_red', smooth=True )
	shell = bm_join(
		bm_lathe( [ ( 0, 0 ), ( 0, 0.0112 ), ( 0.0015, 0.0112 ), ( 0.0015, 0.0102 ), ( 0.012, 0.0102 ), ( 0.012, 0 ) ], ( 0, 0, 0 ), 20 ),
		bm_lathe( [ ( 0.012, 0 ), ( 0.012, 0.0099 ), ( 0.07, 0.0099 ), ( 0.07, 0.006 ), ( 0.0705, 0 ) ], ( 0, 0, 0 ), 20 ) )
	# two materials in one part: brass head, red paper hull
	ob = k.add( '19_shell_template', shell, 'brass', pivot=( 0, 0, 0.035 ) )
	ob.data.materials.append( mats[ 'shell_red' ] )
	for p in ob.data.polygons:
		c = sum( ( ob.data.vertices[ i ].co for i in p.vertices ), Vector() ) / len( p.vertices )
		p.material_index = 1 if - c.y > 0.012 - 0.035 else 0
	k.add( '18_shell_chambered', bm_lathe( [ ( 0.1, 0 ), ( 0.1, 0.0098 ), ( 0.165, 0.0098 ), ( 0.165, 0 ) ], ( 0, BA_U, 0 ), 16 ), 'shell_red' )
	muzzle = [ 0, BA_U, 0.68 ]
	return k, { 'muzzle': muzzle, 'ejection': [ 0.02, 0.03, 0.11 ], 'length': 0.997, 'mass': 3.6 }


# ------------------------------------------------------------------ revolver
def revolver( mats, coll ):
	k = Kit( 'revolver', mats, coll )
	AX = 0.018  # bore axis above the grip origin
	# an open frame: recoil shield behind the cylinder, a strap under it, the trigger housing
	k.add( '01_frame', bm_join( bm_box( ( 0.026, 0.05, 0.04 ), ( 0, 0.004, - 0.004 ) ), bm_box( ( 0.022, 0.012, 0.06 ), ( 0, - 0.021, 0.04 ) ),
		bm_box( ( 0.018, 0.016, 0.04 ), ( 0, - 0.03, 0.022 ) ) ), 'gunmetal', bevel=0.0015 )
	hinge = ( 0, - 0.02, 0.066 )
	brl = bm_join( bm_pipe( 0.0085, 0.0058, 0.06, 0.215, ( 0, AX ) ), bm_box( ( 0.008, 0.006, 0.155 ), ( 0, AX + 0.01, 0.138 ) ),
		bm_box( ( 0.02, 0.007, 0.08 ), ( 0, 0.032, 0.026 ) ), bm_box( ( 0.016, 0.034, 0.012 ), ( 0, 0.0, 0.066 ) ),
		bm_box( ( 0.004, 0.008, 0.006 ), ( 0, AX + 0.016, 0.208 ) ) )
	barrel = k.add( '02_barrel_with_rib', brl, 'gunmetal', pivot=hinge, moves={ 'type': 'rotate', 'axis': [ 1, 0, 0 ], 'angle': 0.75 }, bevel=0.0008 )
	k.add( '03_hinge_pin', bm_box( ( 0.028, 0.005, 0.005 ), hinge ), 'steel_bright', bevel=0.0012 )
	k.add( '04_barrel_latch', bm_box( ( 0.028, 0.008, 0.012 ), ( 0, 0.034, - 0.016 ) ), 'steel_bright', pivot=( 0, 0.03, - 0.02 ),
		moves={ 'type': 'rotate', 'axis': [ 1, 0, 0 ], 'angle': 0.3 }, bevel=0.0012 )
	# cylinder: six chambers, fluted, turns 60 degrees per shot about the bore axis
	cyl = bm_lathe( [ ( 0.017, 0 ), ( 0.017, 0.019 ), ( 0.02, 0.0205 ), ( 0.054, 0.0205 ), ( 0.057, 0.019 ), ( 0.057, 0 ) ], ( 0, AX - 0.011, 0 ), 36 )
	k.add( '05_cylinder', cyl, 'gunmetal', pivot=( 0, AX - 0.011, 0.037 ), moves={ 'type': 'rotate', 'axis': [ 0, 0, 1 ], 'angle': 1.0472, 'step': True } )
	k.add( '06_extractor_star', bm_lathe( [ ( 0.0155, 0 ), ( 0.0155, 0.0175 ), ( 0.0172, 0.0175 ), ( 0.0172, 0 ) ], ( 0, AX - 0.011, 0 ), 6 ), 'steel_bright' )
	for i in range( 6 ):
		a = math.pi / 2 + i * math.pi / 3
		cx, cu = math.cos( a ) * 0.012, AX - 0.011 + math.sin( a ) * 0.012
		k.add( f'07_cartridge_{i + 1}', bm_lathe( [ ( 0.013, 0 ), ( 0.013, 0.0068 ), ( 0.0148, 0.0068 ), ( 0.0148, 0.0058 ), ( 0.05, 0.0058 ), ( 0.05, 0 ) ], ( cx, cu, 0 ), 12 ), 'brass' )
	k.add( '08_hammer', bm_join( bm_box( ( 0.006, 0.024, 0.01 ), ( 0, AX + 0.012, 0.008 ) ), bm_box( ( 0.009, 0.005, 0.014 ), ( 0, AX + 0.024, 0.0 ) ) ), 'gunmetal',
		pivot=( 0, AX, 0.01 ), moves={ 'type': 'rotate', 'axis': [ 1, 0, 0 ], 'angle': - 0.7 }, bevel=0.0006 )
	k.add( '09_trigger', bm_box( ( 0.005, 0.02, 0.005 ), ( 0, - 0.03, 0.034 ) ), 'gunmetal', pivot=( 0, - 0.02, 0.036 ), moves={ 'type': 'rotate', 'axis': [ 1, 0, 0 ], 'angle': 0.25 } )
	k.add( '10_trigger_guard', bm_torus( 0.018, 0.0022, ( 0, - 0.016, 0.035 ), 'x', 20, 6, math.pi, math.pi / 2 ), 'gunmetal' )
	# squared "target" grip of the Mk VI, raked back
	grip = bm_loft_v( [ ( - 0.012, - 0.006, 0.0125, 0.017 ), ( - 0.04, - 0.016, 0.0145, 0.0185 ), ( - 0.075, - 0.03, 0.0145, 0.019 ), ( - 0.098, - 0.038, 0.013, 0.017 ), ( - 0.104, - 0.04, 0.009, 0.012 ) ], 24 )
	k.add( '11_grip_panels', grip, 'walnut' )
	k.add( '12_lanyard_ring', bm_torus( 0.007, 0.0014, ( 0, - 0.112, - 0.04 ), 'x', 16, 6 ), 'brass' )
	return k, { 'muzzle': [ 0, AX, 0.215 ], 'length': 0.286, 'mass': 1.1 }


# ------------------------------------------------------------------ sword & scabbard
def sword( mats, coll ):
	k = Kit( 'sword', mats, coll )
	# blade: diamond section, 50 mm at the base tapering to the point, 900 mm long
	bm = bmesh.new()
	n = 40
	rings = []
	for i in range( n + 1 ):
		t = i / n
		f = 0.02 + 0.9 * t
		w = 0.025 * ( 1 - t ) ** 0.75 + 0.0006
		th = 0.0042 * ( 1 - 0.6 * t ) + 0.0004
		fuller = t < 0.33
		pts = [ ( w, 0 ), ( 0, th ), ( - w, 0 ), ( 0, - th ) ] if not fuller else [ ( w, 0 ), ( w * 0.25, th * 0.75 ), ( 0, th * 0.55 ), ( - w * 0.25, th * 0.75 ), ( - w, 0 ), ( - w * 0.25, - th * 0.75 ), ( 0, - th * 0.55 ), ( w * 0.25, - th * 0.75 ) ]
		if not fuller:
			pts = [ ( w, 0 ), ( w * 0.5, th * 0.5 ), ( 0, th ), ( - w * 0.5, th * 0.5 ), ( - w, 0 ), ( - w * 0.5, - th * 0.5 ), ( 0, - th ), ( w * 0.5, - th * 0.5 ) ]
		# blade plane: width across x, thickness along up
		rings.append( [ bm.verts.new( V( px, pu, f ) ) for px, pu in pts ] )
	for r0, r1 in zip( rings, rings[ 1: ] ):
		for j in range( 8 ):
			bm.faces.new( ( r0[ j ], r0[ ( j + 1 ) % 8 ], r1[ ( j + 1 ) % 8 ], r1[ j ] ) )
	bm.faces.new( rings[ 0 ][ ::- 1 ] )
	bm.faces.new( rings[ - 1 ] )
	k.add( '01_blade', bm, 'blade' )
	guard = bm_join( bm_box( ( 0.2, 0.012, 0.016 ), ( 0, 0, 0.008 ) ), bm_lathe( [ ( - 0.01, 0 ), ( - 0.01, 0.009 ), ( 0.01, 0.009 ), ( 0.01, 0 ) ], ( 0.104, 0, 0.008 ), 12 ),
		bm_lathe( [ ( - 0.01, 0 ), ( - 0.01, 0.009 ), ( 0.01, 0.009 ), ( 0.01, 0 ) ], ( - 0.104, 0, 0.008 ), 12 ) )
	k.add( '02_cross_guard', guard, 'gunmetal', bevel=0.0015 )
	grip = [ ( 0.0, 0 ), ( 0.0, 0.014 ) ]
	f = - 0.005
	while f > - 0.225:
		grip += [ ( f, 0.0142 ), ( f - 0.008, 0.0148 ), ( f - 0.012, 0.0142 ) ]
		f -= 0.0125
	grip += [ ( - 0.23, 0.013 ), ( - 0.23, 0 ) ]
	k.add( '03_grip_wrap', bm_lathe( grip, ( 0, 0, 0 ), 16 ), 'leather' )
	k.add( '04_pommel', bm_lathe( [ ( - 0.23, 0 ), ( - 0.23, 0.012 ), ( - 0.236, 0.026 ), ( - 0.258, 0.027 ), ( - 0.264, 0.016 ), ( - 0.268, 0.006 ), ( - 0.268, 0 ) ], ( 0, 0, 0 ), 28 ), 'brass' )
	# scabbard: leather over a wooden core, brass locket and chape, steel bands
	sc = bm_loft( [ ( 0.012, 0, 0.034, 0.012 ), ( 0.3, 0, 0.032, 0.011 ), ( 0.7, 0, 0.026, 0.0095 ), ( 0.9, 0, 0.012, 0.007 ), ( 0.93, 0, 0.004, 0.004 ) ], 20 )
	k.add( '05_scabbard_body', sc, 'leather' )
	k.add( '06_scabbard_locket', bm_loft( [ ( 0.01, 0, 0.037, 0.0145 ), ( 0.065, 0, 0.0365, 0.0142 ) ], 20 ), 'brass', bevel=0.0008 )
	k.add( '07_scabbard_chape', bm_loft( [ ( 0.85, 0, 0.0185, 0.0088 ), ( 0.9, 0, 0.0135, 0.0075 ), ( 0.935, 0, 0.0045, 0.0045 ) ], 20 ), 'brass' )
	for i, f in enumerate( ( 0.12, 0.38 ) ):
		k.add( f'08_scabbard_band_{i + 1}', bm_loft( [ ( f, 0, 0.0352, 0.0135 ), ( f + 0.018, 0, 0.0348, 0.0133 ) ], 20 ), 'gunmetal' )
	return k, { 'length': 1.15, 'mass': 1.5, 'swing': [ 0, 0, 0.12 ] }


# ------------------------------------------------------------------ gun-shield
def bm_patch( surf, x0, x1, u0, u1, off, thick, nx=10, nu=10, width=None ):
	"""A plate of even thickness lying on a curved surface fwd = surf(x); clipped to width(u)."""
	bm = bmesh.new()
	G = {}
	for s, lay in ( ( 0, off ), ( 1, off + thick ) ):
		for i in range( nu + 1 ):
			u = u0 + ( u1 - u0 ) * i / nu
			for j in range( nx + 1 ):
				x = x0 + ( x1 - x0 ) * j / nx
				if width:
					x = max( - width( u ), min( width( u ), x ) )
				G[ s, i, j ] = bm.verts.new( V( x, u, surf( x ) + lay ) )
	def q( a, b, c, d ):
		bm.faces.new( ( a, b, c, d ) )
	for i in range( nu ):
		for j in range( nx ):
			q( G[ 1, i, j ], G[ 1, i, j + 1 ], G[ 1, i + 1, j + 1 ], G[ 1, i + 1, j ] )
			q( G[ 0, i, j ], G[ 0, i + 1, j ], G[ 0, i + 1, j + 1 ], G[ 0, i, j + 1 ] )
	for i in range( nu ):
		q( G[ 0, i, 0 ], G[ 1, i, 0 ], G[ 1, i + 1, 0 ], G[ 0, i + 1, 0 ] )
		q( G[ 0, i, nx ], G[ 0, i + 1, nx ], G[ 1, i + 1, nx ], G[ 1, i, nx ] )
	for j in range( nx ):
		q( G[ 0, 0, j ], G[ 0, 0, j + 1 ], G[ 1, 0, j + 1 ], G[ 1, 0, j ] )
		q( G[ 0, nu, j ], G[ 1, nu, j ], G[ 1, nu, j + 1 ], G[ 0, nu, j + 1 ] )
	bmesh.ops.remove_doubles( bm, verts=bm.verts, dist=1e-6 )
	bmesh.ops.recalc_face_normals( bm, faces=bm.faces )
	return bm


def gun_shield( mats, coll ):
	"""A heater shield, 600 x 780 mm, curved across its width, worn on the left forearm.
	Origin: the centre of the inner face at the enarme height; fwd is the way the face looks."""
	k = Kit( 'shield', mats, coll )
	W, TOP, BOT, R, T = 0.3, 0.33, - 0.45, 0.75, 0.01

	def width( u ):
		# straight sides down the upper part, then two arcs to the point
		if u > 0.0:
			return W
		t = u / BOT
		return max( 0.004, W * math.sqrt( max( 0, 1 - t ** 2.2 ) ) )

	def surf( x ):
		return - ( x * x ) / ( 2 * R )

	port = ( 0.075, 0.155, 0.115, 0.185 )  # x0, x1, u0, u1: the firing port, upper right of the face
	cols, rows = 36, 48
	bm = bmesh.new()
	G = {}
	for s, lay in ( ( 0, 0.0 ), ( 1, T ) ):
		for i in range( rows + 1 ):
			u = TOP + ( BOT - TOP ) * i / rows
			for j in range( cols + 1 ):
				x = ( j / cols * 2 - 1 ) * width( u )
				G[ s, i, j ] = bm.verts.new( V( x, u, surf( x ) + lay ) )
	hole = set()
	for i in range( rows ):
		for j in range( cols ):
			c = ( G[ 0, i, j ].co + G[ 0, i + 1, j + 1 ].co ) / 2
			if port[ 0 ] < c.x < port[ 1 ] and port[ 2 ] < c.z < port[ 3 ]:
				hole.add( ( i, j ) )
				continue
			bm.faces.new( ( G[ 1, i, j ], G[ 1, i, j + 1 ], G[ 1, i + 1, j + 1 ], G[ 1, i + 1, j ] ) )
			bm.faces.new( ( G[ 0, i, j ], G[ 0, i + 1, j ], G[ 0, i + 1, j + 1 ], G[ 0, i, j + 1 ] ) )
	# walls: the outer edge and the port's sides
	def wall( a, b ):
		bm.faces.new( ( G[ ( 0, ) + a ], G[ ( 0, ) + b ], G[ ( 1, ) + b ], G[ ( 1, ) + a ] ) )
	for i in range( rows ):
		wall( ( i + 1, 0 ), ( i, 0 ) )
		wall( ( i, cols ), ( i + 1, cols ) )
	for j in range( cols ):
		wall( ( 0, j ), ( 0, j + 1 ) )
		wall( ( rows, j + 1 ), ( rows, j ) )
	for ( i, j ) in hole:
		if ( i - 1, j ) not in hole:
			wall( ( i, j + 1 ), ( i, j ) )
		if ( i + 1, j ) not in hole:
			wall( ( i + 1, j ), ( i + 1, j + 1 ) )
		if ( i, j - 1 ) not in hole:
			wall( ( i, j ), ( i + 1, j ) )
		if ( i, j + 1 ) not in hole:
			wall( ( i + 1, j + 1 ), ( i, j + 1 ) )
	bmesh.ops.remove_doubles( bm, verts=bm.verts, dist=1e-5 )
	bmesh.ops.recalc_face_normals( bm, faces=bm.faces )
	outer = []
	for i in range( rows + 1 ):
		outer.append( V( width( TOP + ( BOT - TOP ) * i / rows ), TOP + ( BOT - TOP ) * i / rows, surf( width( TOP + ( BOT - TOP ) * i / rows ) ) + T / 2 ) )
	left = [ Vector( ( - p.x, p.y, p.z ) ) for p in outer ]
	loop = outer + left[ ::- 1 ][ 1: ]
	k.add( '01_face', bm, 'paint_blue' )
	rim = A.trim_tube( [ loop + [ loop[ 0 ] ] ], 'shield_02_rim', mats[ 'brass' ], coll, 0.0085 )
	rim.parent = k.root
	A.wear_colors( rim, 12 )
	k.parts.append( { 'part': '02_rim', 'node': rim.name, 'mat': 'brass', 'pivot': [ 0, 0, 0 ] } )
	# a brass cross on the face and a domed boss where its arms meet
	k.add( '03_cross', bm_join( bm_patch( surf, - 0.024, 0.024, BOT + 0.06, TOP - 0.02, T, 0.003, 4, 24, width ),
		bm_patch( surf, - W + 0.02, port[ 0 ] - 0.025, 0.04, 0.088, T, 0.003, 24, 4, width ),
		bm_patch( surf, port[ 1 ] + 0.025, W - 0.02, 0.04, 0.088, T, 0.003, 4, 4, width ) ), 'brass' )
	boss = bmesh.new()
	bmesh.ops.create_uvsphere( boss, u_segments=24, v_segments=12, radius=1, matrix=Matrix.Translation( V( 0, 0.064, T + 0.003 ) ) @ Matrix.Diagonal( Vector( ( 0.05, 0.022, 0.05, 1 ) ) ) )
	bmesh.ops.delete( boss, geom=[ v for v in boss.verts if v.co.y > - T ], context='VERTS' )
	k.add( '04_boss', boss, 'brass' )
	px, pu = ( port[ 0 ] + port[ 1 ] ) / 2, ( port[ 2 ] + port[ 3 ] ) / 2
	pw, ph = port[ 1 ] - port[ 0 ], port[ 3 ] - port[ 2 ]
	pf = surf( px ) + T
	k.add( '05_port_frame', bm_join( bm_patch( surf, port[ 0 ] - 0.012, port[ 1 ] + 0.012, port[ 3 ], port[ 3 ] + 0.012, T, 0.004, 8, 2 ),
		bm_patch( surf, port[ 0 ] - 0.012, port[ 1 ] + 0.012, port[ 2 ] - 0.012, port[ 2 ], T, 0.004, 8, 2 ),
		bm_patch( surf, port[ 0 ] - 0.012, port[ 0 ], port[ 2 ], port[ 3 ], T, 0.004, 2, 4 ),
		bm_patch( surf, port[ 1 ], port[ 1 ] + 0.012, port[ 2 ], port[ 3 ], T, 0.004, 2, 4 ) ), 'gunmetal' )
	# the shutter slides up out of the way before a shot and drops back after
	k.add( '06_port_shutter', bm_patch( surf, port[ 0 ] - 0.004, port[ 1 ] + 0.004, port[ 2 ] - 0.004, port[ 3 ] + 0.004, T + 0.004, 0.003, 6, 4 ),
		'gunmetal', pivot=( px, pu, pf + 0.005 ), moves={ 'type': 'slide', 'axis': [ 0, 1, 0 ], 'travel': 0.085 } )
	# behind the face: receiver mount, the short barrel aimed out through the port, breech, recoil spring
	k.add( '07_receiver_mount', bm_join( bm_box( ( 0.06, 0.06, 0.05 ), ( px, pu, surf( px ) - 0.026 ) ), bm_box( ( 0.1, 0.012, 0.008 ), ( px, pu + 0.036, surf( px ) - 0.004 ) ),
		bm_box( ( 0.1, 0.012, 0.008 ), ( px, pu - 0.036, surf( px ) - 0.004 ) ) ), 'gunmetal', bevel=0.002 )
	k.add( '08_short_barrel', bm_pipe( 0.0105, 0.0062, surf( px ) - 0.11, pf - 0.002, ( px, pu ) ), 'gunmetal' )
	k.add( '08b_bore', bm_lathe( [ ( surf( px ) - 0.1, 0.006 ), ( pf - 0.003, 0.006 ) ], ( px, pu, 0 ), 16 ), 'bore' )
	k.add( '09_breech_block', bm_box( ( 0.034, 0.034, 0.03 ), ( px, pu, surf( px ) - 0.125 ) ), 'steel_bright', pivot=( px, pu, surf( px ) - 0.125 ),
		moves={ 'type': 'slide', 'axis': [ 0, 0, - 1 ], 'travel': 0.014 }, bevel=0.002 )
	k.add( '10_recoil_spring', bm_join( *[ bm_torus( 0.013, 0.0018, ( px, pu, surf( px ) - 0.06 - i * 0.008 ), 'fwd', 14, 6 ) for i in range( 6 ) ] ), 'steel_bright' )
	# on the inside: the forearm lies across the shield (elbow at +x, fist at -x) through a padded
	# elbow strap and closes on an upright hand grip; the guige strap carries it on the back
	k.add( '11_enarmes', bm_join( bm_box( ( 0.04, 0.09, 0.012 ), ( 0.17, 0.0, - 0.022 ) ), bm_box( ( 0.034, 0.006, 0.06 ), ( 0.17, 0.042, - 0.06 ) ),
		bm_box( ( 0.034, 0.006, 0.06 ), ( 0.17, - 0.042, - 0.06 ) ), bm_box( ( 0.034, 0.08, 0.006 ), ( 0.17, 0.0, - 0.13 ) ),
		bm_box( ( 0.024, 0.012, 0.04 ), ( - 0.17, 0.055, - 0.035 ) ), bm_box( ( 0.024, 0.012, 0.04 ), ( - 0.17, - 0.055, - 0.03 ) ),
		bm_box( ( 0.026, 0.11, 0.026 ), ( - 0.17, 0.0, - 0.058 ) ) ), 'leather', bevel=0.003 )
	k.add( '12_guige_strap', bm_torus( 0.2, 0.004, ( 0, 0.08, - 0.07 ), 'fwd', 30, 6, math.pi ), 'leather' )
	# the shield gun's trigger: a lever under the fingers of the grip hand, a cable to the breech
	k.add( '14_grip_trigger', bm_box( ( 0.006, 0.05, 0.008 ), ( - 0.15, 0.0, - 0.085 ) ), 'steel_bright', pivot=( - 0.15, 0.025, - 0.085 ),
		moves={ 'type': 'rotate', 'axis': [ 1, 0, 0 ], 'angle': 0.3 }, bevel=0.001 )
	rv = bmesh.new()
	for i in range( 22 ):
		u = TOP - 0.03 - ( TOP - BOT - 0.09 ) * abs( ( i % 11 ) / 10 )
		x = ( width( u ) - 0.028 ) * ( 1 if i < 11 else - 1 )
		bmesh.ops.create_uvsphere( rv, u_segments=8, v_segments=5, radius=1,
			matrix=Matrix.Translation( V( x, u, surf( x ) + T ) ) @ Matrix.Diagonal( Vector( ( 0.0055, 0.003, 0.0055, 1 ) ) ) )
	k.add( '13_rivets', rv, 'brass' )
	return k, { 'muzzle': [ px, pu, pf ], 'port': [ px, pu, pf ], 'size': [ 0.6, 0.78 ], 'mass': 5.5 }


# ------------------------------------------------------------------ holster
def holster( mats, coll ):
	"""Moulded leather holster for the revolver: covers barrel and cylinder, leaves the grip out.
	Same frame as the revolver, so the revolver root sits at its origin."""
	k = Kit( 'holster', mats, coll )
	body = bm_loft( [ ( - 0.012, 0.004, 0.031, 0.037 ), ( 0.06, 0.004, 0.031, 0.035 ), ( 0.085, 0.014, 0.019, 0.02 ),
		( 0.235, 0.018, 0.017, 0.017 ), ( 0.248, 0.018, 0.012, 0.012 ) ], 24 )
	k.add( '01_body', body, 'leather' )
	k.add( '02_belt_loop', bm_join( bm_box( ( 0.006, 0.05, 0.13 ), ( 0.034, 0.004, - 0.03 ) ), bm_box( ( 0.012, 0.054, 0.012 ), ( 0.03, 0.004, - 0.09 ) ) ), 'leather', bevel=0.0015 )
	k.add( '03_welt_stitching', bm_box( ( 0.004, 0.006, 0.25 ), ( 0, - 0.03, 0.12 ) ), 'leather' )
	k.add( '04_toe_cap', bm_loft( [ ( 0.225, 0.018, 0.0182, 0.0182 ), ( 0.252, 0.018, 0.0125, 0.0125 ) ], 20 ), 'brass' )
	k.add( '05_retaining_strap', bm_torus( 0.034, 0.003, ( 0, 0.006, 0.004 ), 'x', 20, 6, math.pi, math.pi * 0.5 ), 'leather' )
	return k, { 'mass': 0.45 }


def build_all( mats, coll ):
	out = {}
	for fn in ( shotgun, revolver, holster, sword, gun_shield ):
		k, info = fn( mats, coll )
		info[ 'root' ] = k.root.name
		info[ 'parts' ] = k.parts
		out[ k.name ] = info
		print( 'weapon', k.name, len( k.parts ), 'parts' )
	return out
