# Builds the playable character: a MakeHuman body (MPFB2, CC0 assets) on a
# game-engine skeleton, with motion capture from the CMU library retargeted
# onto it, exported as one GLB for the game.
#
#   blender -b -P tools/blender/build_character.py -- [--clips all|idle,walk] [--preview out.png]
#
# Needs the MPFB2 extension and the MakeHuman system assets (see tools/setup_character.sh).
import bpy, sys, os, json, math, re
import numpy as np
from mathutils import Matrix, Vector, Quaternion

ROOT = os.path.abspath( os.path.join( os.path.dirname( __file__ ), '..', '..' ) )
BVH_DIR = os.path.join( ROOT, 'assets', 'raw', 'character', 'CMU_EcstasyMotion_BVH' )
OUT_GLB = os.path.join( ROOT, 'game', 'public', 'assets', 'character.glb' )
OUT_META = os.path.join( ROOT, 'game', 'public', 'assets', 'character.json' )
BUILD = os.path.join( ROOT, 'build' )

argv = sys.argv[ sys.argv.index( '--' ) + 1: ] if '--' in sys.argv else []
def arg( name, default=None ):
	return argv[ argv.index( name ) + 1 ] if name in argv else default

# ---------------------------------------------------------------- clip list
# name: (CMU trial, start s, end s or None, kind). kind: loop = find a clean
# cycle inside the range; once = play through; hold = loopable pose idle.
CLIPS = {
	# locomotion and the chair: the state machine uses these
	'idle':        ( '77_02', 0, None, 'loop' ),
	'walk':        ( '02_01', 0, None, 'loop' ),
	'run':         ( '09_01', 0, None, 'loop' ),
	'sit_down':    ( '75_18', 0, None, 'sitdown' ),
	'sit_idle':    ( '18_12', 1.5, 9.5, 'loop' ),
	'think':       ( '13_04', 6, 14, 'once' ),
	'stand_up':    ( '75_18', 0, None, 'standup' ),
	'talk':        ( '18_08', 0, 12, 'once' ),
	'look_around': ( '77_01', 0, None, 'once' ),
	# emotes: anything the library has, by key
	'wave':        ( '13_26', 0, 6, 'once' ),
	'shrug':       ( '111_25', 0, None, 'once' ),
	'laugh':       ( '13_14', 0, None, 'once' ),
	'stretch':     ( '42_01', 0, None, 'once' ),
	'yawn':        ( '56_07', 0, 6, 'once' ),
	'drink':       ( '13_09', 0, None, 'once' ),
	'sweep':       ( '13_23', 0, None, 'once' ),
	'wash_window': ( '13_20', 0, None, 'once' ),
	'pick_up':     ( '26_09', 0, None, 'once' ),
	'phone':       ( '80_25', 0, None, 'once' ),
	'violin':      ( '80_36', 0, None, 'once' ),
	'jumping_jacks': ( '13_29', 0, None, 'once' ),
	'jump':        ( '02_04', 0, None, 'once' ),
	'boxing':      ( '13_17', 0, None, 'once' ),
	'kick':        ( '10_01', 0, None, 'once' ),
	'tai_chi':     ( '12_04', 0, 20, 'once' ),
	'yoga':        ( '111_38', 0, None, 'once' ),
	'salsa':       ( '61_01', 0, None, 'once' ),
	'dance':       ( '05_02', 0, None, 'once' ),
	'cartwheel':   ( '49_06', 0, None, 'once' ),
	'backflip':    ( '88_01', 0, None, 'once' ),
	'crawl':       ( '111_03', 0, None, 'once' ),
	'sneak':       ( '139_29', 0, None, 'once' ),
	'march':       ( '20_06', 0, None, 'once' ),
	'limp':        ( '105_16', 0, None, 'once' ),
	'get_up_floor': ( '111_06', 0, None, 'once' ),
	'basketball':  ( '06_02', 0, None, 'once' ),
	'swim':        ( '79_02', 0, None, 'once' ),
}

# CMU (Poser-friendly) joint -> game_engine rig bone
MAP = {
	'hip': 'pelvis', 'abdomen': 'spine_01', 'chest': 'spine_03', 'neck': 'neck_01', 'head': 'head',
	'lCollar': 'clavicle_l', 'lShldr': 'upperarm_l', 'lForeArm': 'lowerarm_l', 'lHand': 'hand_l',
	'rCollar': 'clavicle_r', 'rShldr': 'upperarm_r', 'rForeArm': 'lowerarm_r', 'rHand': 'hand_r',
	'lThigh': 'thigh_l', 'lShin': 'calf_l', 'lFoot': 'foot_l',
	'rThigh': 'thigh_r', 'rShin': 'calf_r', 'rFoot': 'foot_r',
}
# BVH is Y-up facing +Z; Blender is Z-up facing -Y (both have the actor's left at +X)
A = np.array( [ [ 1, 0, 0 ], [ 0, 0, - 1 ], [ 0, 1, 0 ] ], float )


# ---------------------------------------------------------------- BVH
class Joint:
	def __init__( self, name, parent ):
		self.name, self.parent, self.offset, self.channels, self.children, self.end = name, parent, np.zeros( 3 ), [], [], None


def parse_bvh( path ):
	tok = open( path ).read().split()
	i = 0
	joints, stack = [], []
	while tok[ i ] != 'MOTION':
		t = tok[ i ]
		if t in ( 'ROOT', 'JOINT' ):
			j = Joint( tok[ i + 1 ], stack[ - 1 ] if stack else None )
			if j.parent: j.parent.children.append( j )
			joints.append( j )
			stack.append( j )
			i += 2
		elif t == 'End':
			i += 2
			assert tok[ i ] == '{'
			stack[ - 1 ].end = np.array( [ float( x ) for x in tok[ i + 2:i + 5 ] ] )
			i += 6  # { OFFSET x y z }
		elif t == 'OFFSET':
			stack[ - 1 ].offset = np.array( [ float( x ) for x in tok[ i + 1:i + 4 ] ] )
			i += 4
		elif t == 'CHANNELS':
			n = int( tok[ i + 1 ] )
			stack[ - 1 ].channels = tok[ i + 2:i + 2 + n ]
			i += 2 + n
		elif t == '}':
			stack.pop()
			i += 1
		else:
			i += 1
	nf = int( tok[ i + 2 ] )
	ft = float( tok[ i + 5 ] )
	data = np.array( tok[ i + 6: ], float ).reshape( nf, - 1 )
	return joints, data, ft


def rot_axis( axis, deg ):
	r = np.radians( deg )
	c, s = np.cos( r ), np.sin( r )
	n = len( r )
	m = np.zeros( ( n, 3, 3 ) )
	if axis == 'X':
		m[ :, 0, 0 ] = 1; m[ :, 1, 1 ] = c; m[ :, 1, 2 ] = - s; m[ :, 2, 1 ] = s; m[ :, 2, 2 ] = c
	elif axis == 'Y':
		m[ :, 1, 1 ] = 1; m[ :, 0, 0 ] = c; m[ :, 0, 2 ] = s; m[ :, 2, 0 ] = - s; m[ :, 2, 2 ] = c
	else:
		m[ :, 2, 2 ] = 1; m[ :, 0, 0 ] = c; m[ :, 0, 1 ] = - s; m[ :, 1, 0 ] = s; m[ :, 1, 1 ] = c
	return m


def bvh_world( joints, data ):
	"""World rotations (n,3,3) and positions (n,3) per joint, BVH space."""
	nf = len( data )
	col = 0
	rot, pos = {}, {}
	for j in joints:
		local = np.tile( np.eye( 3 ), ( nf, 1, 1 ) )
		trans = np.tile( j.offset, ( nf, 1 ) )
		for ch in j.channels:
			v = data[ :, col ]
			col += 1
			if ch.endswith( 'position' ):
				trans[ :, 'XYZ'.index( ch[ 0 ] ) ] = v + ( j.offset[ 'XYZ'.index( ch[ 0 ] ) ] if j.parent else 0 )
			else:
				local = local @ rot_axis( ch[ 0 ], v )
		if j.parent:
			rot[ j.name ] = rot[ j.parent.name ] @ local
			pos[ j.name ] = pos[ j.parent.name ] + np.einsum( 'nij,nj->ni', rot[ j.parent.name ], trans )
		else:
			rot[ j.name ] = local
			pos[ j.name ] = trans
	return rot, pos


# ---------------------------------------------------------------- character
def build_human():
	from bl_ext.user_default.mpfb.services.humanservice import HumanService

	for o in list( bpy.data.objects ):
		bpy.data.objects.remove( o, do_unlink=True )
	info = HumanService._create_default_human_info_dict()
	ph = info[ 'phenotype' ]
	ph.update( { 'gender': 0.0, 'age': 0.5, 'muscle': 0.5, 'weight': 0.48, 'height': 0.55, 'proportions': 0.75, 'cupsize': 0.5, 'firmness': 0.5 } )
	if 'race' in ph:
		ph[ 'race' ].update( { 'african': 0.15, 'asian': 0.15, 'caucasian': 0.7 } )
	info[ 'rig' ] = 'game_engine_with_breast'
	info[ 'eyes' ] = 'high-poly.mhclo'
	info[ 'eyebrows' ] = 'eyebrow001.mhclo'
	info[ 'eyelashes' ] = 'eyelashes01.mhclo'
	info[ 'teeth' ] = 'teeth_base.mhclo'
	info[ 'tongue' ] = 'tongue01.mhclo'
	info[ 'skin_mhmat' ] = 'young_caucasian_female/young_caucasian_female.mhmat'
	info[ 'skin_material_type' ] = 'MAKESKIN'
	info[ 'eyes_material_type' ] = 'MAKESKIN'
	info[ 'clothes' ] = [ 'female_elegantsuit01/female_elegantsuit01.mhclo', 'shoes04/shoes04.mhclo' ]
	settings = HumanService.get_default_deserialization_settings()
	settings.update( { 'subdiv_levels': 0, 'override_skin_model': 'MAKESKIN', 'override_rig': 'game_engine_with_breast', 'scale': 0.1 } )
	return HumanService.deserialize_from_dict( info, settings )


def gltf_materials():
	"""Rewire each material as plain Principled + image textures (what glTF carries)."""
	for m in bpy.data.materials:
		if not m.node_tree:
			continue
		nt = m.node_tree
		bsdf = next( ( n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED' ), None )
		if not bsdf:
			continue
		imgs = [ n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image ]
		diffuse = next( ( n for n in imgs if not re.search( r'normal|_ao|bump', n.image.name, re.I ) ), None )
		normal = next( ( n for n in imgs if re.search( r'normal', n.image.name, re.I ) ), None )
		for l in list( nt.links ):
			if l.to_node == bsdf:
				nt.links.remove( l )
		name = m.name.lower()
		if diffuse:
			nt.links.new( diffuse.outputs[ 'Color' ], bsdf.inputs[ 'Base Color' ] )
			if re.search( r'eyebrow|eyelash', name ):
				nt.links.new( diffuse.outputs[ 'Alpha' ], bsdf.inputs[ 'Alpha' ] )
				m.surface_render_method = 'DITHERED'
		if normal:
			nm = next( ( n for n in nt.nodes if n.type == 'NORMAL_MAP' ), None ) or nt.nodes.new( 'ShaderNodeNormalMap' )
			normal.image.colorspace_settings.name = 'Non-Color'
			nt.links.new( normal.outputs[ 'Color' ], nm.inputs[ 'Color' ] )
			nt.links.new( nm.outputs[ 'Normal' ], bsdf.inputs[ 'Normal' ] )
		rough, spec = 0.55, 0.5
		if 'body' in name:
			rough = 0.48
			bsdf.inputs[ 'Subsurface Weight' ].default_value = 0.2
			bsdf.inputs[ 'Subsurface Radius' ].default_value = ( 1.0, 0.35, 0.2 )
		elif 'high-poly' in name:
			rough = 0.05  # wet cornea
		elif 'teeth' in name or 'tongue' in name:
			rough = 0.3
		elif 'suit' in name:
			rough = 0.75
			bsdf.inputs[ 'Sheen Weight' ].default_value = 0.4
		elif 'shoes' in name:
			rough = 0.32  # polished leather
		bsdf.inputs[ 'Roughness' ].default_value = rough
		bsdf.inputs[ 'Specular IOR Level' ].default_value = spec


# ---------------------------------------------------------------- retargeting
def rest_info( rig ):
	bones = {}
	for b in rig.data.bones:
		bones[ b.name ] = {
			'L': b.matrix_local.copy(),
			'parent': b.parent.name if b.parent else None,
			'dir': ( b.tail_local - b.head_local ).normalized(),
		}
	order = []
	def visit( b ):
		order.append( b.name )
		for c in b.children:
			visit( c )
	for b in rig.data.bones:
		if not b.parent:
			visit( b )
	return bones, order


def to_np( m ):
	return np.array( [ list( r ) for r in m ] )


def retarget_clip( rig, bones, order, trial, t0, t1, kind ):
	subj = trial.split( '_' )[ 0 ]
	joints, data, ft = parse_bvh( os.path.join( BVH_DIR, subj, trial + '.bvh' ) )
	fps = round( 1 / ft )
	# every take opens in a calibration T-pose: start once both arms are down
	r0, p0 = bvh_world( joints, data[ :min( len( data ), 4 * fps ) ] )
	def arm_y( side ):
		j = next( x for x in joints if x.name == side + 'Shldr' )
		d = np.einsum( 'nij,j->ni', r0[ j.name ], j.children[ 0 ].offset )
		return d[ :, 1 ] / np.linalg.norm( j.children[ 0 ].offset )
	down = np.where( ( arm_y( 'l' ) < - 0.5 ) & ( arm_y( 'r' ) < - 0.5 ) )[ 0 ]
	skip = int( down[ 0 ] ) if len( down ) else fps
	a = max( int( t0 * fps ), skip )
	b = len( data ) if t1 is None else min( len( data ), int( t1 * fps ) )
	data = data[ a:b ]
	rot, pos = bvh_world( joints, data )
	nf = len( data )
	jmap = { j.name: j for j in joints }

	# source rest directions (Blender space) and leg length for scale
	src_dir = {}
	for j in joints:
		child = j.children[ 0 ].offset if j.children else j.end
		if child is not None and np.linalg.norm( child ) > 1e-6:
			v = A @ child
			src_dir[ j.name ] = Vector( v / np.linalg.norm( v ) )
	src_leg = np.linalg.norm( jmap[ 'lShin' ].offset ) + np.linalg.norm( jmap[ 'lFoot' ].offset )
	tgt_leg = ( bones[ 'calf_l' ][ 'L' ].translation - bones[ 'thigh_l' ][ 'L' ].translation ).length + ( bones[ 'foot_l' ][ 'L' ].translation - bones[ 'calf_l' ][ 'L' ].translation ).length
	scale = tgt_leg / src_leg

	R = { n: np.einsum( 'ij,njk,lk->nil', A, rot[ n ], A ) for n in rot }
	P = { n: pos[ n ] @ A.T * scale for n in pos }
	# place the target pelvis so its hip joints sit where the source's do
	# (the CMU root is ~8 cm above its thigh joints; MakeHuman's is ~1 cm)
	thigh_mid = ( P[ 'lThigh' ] + P[ 'rThigh' ] ) / 2
	tm_rest = ( bones[ 'thigh_l' ][ 'L' ].translation + bones[ 'thigh_r' ][ 'L' ].translation ) / 2
	off = np.array( tm_rest - bones[ 'pelvis' ][ 'L' ].translation )
	P[ 'hip' ] = thigh_mid - np.einsum( 'nij,j->ni', R[ 'hip' ], off )

	# ground: where the ankles rest when planted
	feet = np.minimum( P[ 'lFoot' ][ :, 2 ], P[ 'rFoot' ][ :, 2 ] )
	ground = np.percentile( feet, 5 )
	ankle_rest = bones[ 'foot_l' ][ 'L' ].translation.z
	hip = P[ 'hip' ].copy()
	hip[ :, 2 ] += ankle_rest - ground

	# facing: rotate so the clip faces -Y (locomotion: travel direction)
	fwd0 = R[ 'hip' ][ 0 ] @ np.array( [ 0, - 1, 0 ] )
	if kind == 'loop' and np.linalg.norm( hip[ - 1, :2 ] - hip[ 0, :2 ] ) > 0.5:
		d = hip[ - 1, :2 ] - hip[ 0, :2 ]
	else:
		d = fwd0[ :2 ]
	ang = math.atan2( d[ 0 ], - d[ 1 ] )  # angle from -Y
	c, s_ = math.cos( - ang ), math.sin( - ang )
	Y = np.array( [ [ c, - s_, 0 ], [ s_, c, 0 ], [ 0, 0, 1 ] ] )
	for n in R:
		R[ n ] = Y @ R[ n ]
	hip = hip @ Y.T
	hip[ :, :2 ] -= hip[ 0, :2 ]

	# yaw track (heading of the hips, unwrapped)
	f = np.einsum( 'nij,j->ni', R[ 'hip' ], np.array( [ 0, - 1, 0 ] ) )
	yaw = np.unwrap( np.arctan2( f[ :, 0 ], - f[ :, 1 ] ) )
	yaw -= yaw[ 0 ]

	# per target bone: source joint (own or nearest mapped ancestor) and correction
	inv = { v: k for k, v in MAP.items() }
	src_of, corr = {}, {}
	for name in order:
		bi = bones[ name ]
		if name in inv:
			sj = inv[ name ]
			src_of[ name ] = sj
			if sj in src_dir and sj not in ( 'hip', 'abdomen', 'chest', 'neck', 'head' ):
				corr[ name ] = bi[ 'dir' ].rotation_difference( src_dir[ sj ] ).to_matrix()
			else:
				corr[ name ] = Matrix.Identity( 3 )
		elif bi[ 'parent' ] in src_of:
			src_of[ name ] = src_of[ bi[ 'parent' ] ]
			corr[ name ] = corr[ bi[ 'parent' ] ]
	# frames
	out = { name: np.zeros( ( nf, 4 ) ) for name in order }
	root_loc = np.zeros( ( nf, 3 ) )
	pelvis_loc = np.zeros( ( nf, 3 ) )
	keep_root = kind in ( 'once', 'sitdown', 'standup' )
	for t in range( nf ):
		M = {}
		for name in order:
			bi = bones[ name ]
			L = bi[ 'L' ]
			if name == 'Root':
				if keep_root:
					m = Matrix.Translation( ( hip[ t, 0 ], hip[ t, 1 ], 0 ) ) @ Matrix.Rotation( yaw[ t ], 4, 'Z' )
				else:
					m = Matrix.Identity( 4 )
				M[ name ] = m @ L
				basis = L.inverted() @ M[ name ]
				root_loc[ t ] = basis.translation
			else:
				Mp = M[ bi[ 'parent' ] ]
				Lp = bones[ bi[ 'parent' ] ][ 'L' ]
				rest_in_parent = Mp @ Lp.inverted() @ L
				if name in src_of:
					Rw = Matrix( R[ src_of[ name ] ][ t ].tolist() ) @ corr[ name ] @ L.to_3x3()
					if name == 'head':
						# mocap heads drift (markers on caps); keep half, the game adds look-at
						Rw = rest_in_parent.to_quaternion().slerp( Rw.to_quaternion(), 0.5 ).to_matrix()
				else:
					Rw = rest_in_parent.to_3x3()
				m = Rw.to_4x4()
				if name == 'pelvis':
					if keep_root:
						m.translation = Vector( ( hip[ t, 0 ], hip[ t, 1 ], hip[ t, 2 ] ) )
					else:
						m.translation = Vector( ( 0, 0, hip[ t, 2 ] ) ) + Vector( ( hip[ t, 0 ] - 0, 0, 0 ) ) * 0
					# horizontal sway stays; drift removed below for loops
				else:
					m.translation = rest_in_parent.translation
				M[ name ] = m
				basis = rest_in_parent.inverted() @ m
				if name == 'pelvis':
					pelvis_loc[ t ] = basis.translation
			q = basis.to_quaternion()
			out[ name ][ t ] = ( q.w, q.x, q.y, q.z )
	# keep quaternion signs continuous
	for name in out:
		qs = out[ name ]
		for t in range( 1, nf ):
			if np.dot( qs[ t ], qs[ t - 1 ] ) < 0:
				qs[ t ] = - qs[ t ]
	return { 'fps': fps, 'quats': out, 'root': root_loc, 'pelvis': pelvis_loc, 'hip': hip, 'yaw': yaw }


def find_loop( clip, lo, hi ):
	"""Best cycle [i, j) inside the clip whose ends match in pose and velocity."""
	fps = clip[ 'fps' ]
	keys = [ 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'upperarm_l', 'upperarm_r', 'spine_01', 'spine_03', 'pelvis' ]
	F = np.concatenate( [ clip[ 'quats' ][ k ] for k in keys ], axis=1 )
	V = np.gradient( F, axis=0 )
	nf = len( F )
	best = ( 1e9, 0, nf )
	for i in range( 0, max( 1, nf - int( lo * fps ) ) ):
		for j in range( i + int( lo * fps ), min( nf, i + int( hi * fps ) + 1 ) ):
			d = np.sum( ( F[ i ] - F[ j ] ) ** 2 ) + 4 * np.sum( ( V[ i ] - V[ j ] ) ** 2 )
			# prefer the middle of the take (actors start and stop at the ends)
			d += 0.002 * abs( ( i + j ) / 2 - nf / 2 ) / fps
			if d < best[ 0 ]:
				best = ( d, i, j )
	return best


def trim( clip, i, j ):
	c = dict( clip )
	c[ 'quats' ] = { k: v[ i:j ] for k, v in clip[ 'quats' ].items() }
	for k in ( 'root', 'pelvis', 'hip', 'yaw' ):
		c[ k ] = clip[ k ][ i:j ]
	return c


def write_action( rig, name, clip, loop ):
	from bpy_extras import anim_utils
	act = bpy.data.actions.new( name )
	act.use_fake_user = True
	slot = act.slots.new( id_type='OBJECT', name=rig.name )
	layer = act.layers.new( 'base' )
	strip = layer.strips.new( type='KEYFRAME' )
	cb = strip.channelbag( slot, ensure=True )
	nf = len( clip[ 'root' ] )
	frames = np.arange( nf, dtype=float ) + 1
	def curve( path, idx, vals, group ):
		fc = cb.fcurves.new( path, index=idx, group_name=group )
		fc.keyframe_points.add( nf )
		co = np.empty( nf * 2 )
		co[ 0::2 ] = frames
		co[ 1::2 ] = vals
		fc.keyframe_points.foreach_set( 'co', co )
		for kp in fc.keyframe_points:
			kp.interpolation = 'LINEAR'
		fc.update()
	for bone, qs in clip[ 'quats' ].items():
		if np.allclose( qs, qs[ 0 ], atol=1e-5 ) and bone not in ( 'Root', 'pelvis' ) and np.allclose( qs[ 0 ], ( 1, 0, 0, 0 ), atol=1e-4 ):
			continue
		for k in range( 4 ):
			curve( f'pose.bones["{bone}"].rotation_quaternion', k, qs[ :, k ], bone )
	for bone, key in ( ( 'Root', 'root' ), ( 'pelvis', 'pelvis' ) ):
		for k in range( 3 ):
			curve( f'pose.bones["{bone}"].location', k, clip[ key ][ :, k ], bone )
	act.frame_range = ( 1, nf )
	return act, slot


# ---------------------------------------------------------------- hair & collision data
def gl( v ):
	"""Blender armature space -> glTF model space (Y up, character faces +Z)."""
	return [ round( v[ 0 ], 5 ), round( v[ 2 ], 5 ), round( - v[ 1 ], 5 ) ]


def scalp( rig, body ):
	"""Scalp vertex indices: above a hairline high on the forehead, low at the nape."""
	vg = { g.index: g.name for g in body.vertex_groups }
	mesh = body.data
	head = []
	for v in mesh.vertices:
		w = { vg[ g.group ]: g.weight for g in v.groups if g.group in vg }
		if w.get( 'head', 0 ) > 0.98 and not any( k.startswith( ( 'helper', 'joint' ) ) for k in w ):
			head.append( v.index )
	P = np.array( [ list( mesh.vertices[ i ].co ) for i in head ] )
	lo, hi = P.min( axis=0 ), P.max( axis=0 )
	centre = Vector( ( ( lo[ 0 ] + hi[ 0 ] ) / 2, ( lo[ 1 ] + hi[ 1 ] ) / 2, P[ :, 2 ].mean() + 0.01 ) )
	radii = Vector( ( ( hi - lo ) / 2 ).tolist() )
	sel = []
	for i in head:
		v = mesh.vertices[ i ]
		d = v.co - centre
		dn = Vector( ( d.x / radii.x, d.y / radii.y, d.z / radii.z ) ).normalized()
		front = - dn.y
		thr = 0.12 + 0.36 * max( front, 0 ) - 0.62 * max( - front, 0 )
		if abs( dn.x ) > 0.82 and dn.z < 0.25:
			continue  # ears
		if dn.z > thr and v.normal.dot( d.normalized() ) > 0.2:
			sel.append( i )
	return sel, centre, radii


def hair_cap( rig, body, sel ):
	"""A thin hair-coloured shell over the scalp, so skin never shows between strands."""
	mesh = body.data
	s = set( sel )
	faces = [ f for f in mesh.polygons if all( v in s for v in f.vertices ) ]
	idx = sorted( { v for f in faces for v in f.vertices } )
	remap = { v: k for k, v in enumerate( idx ) }
	verts = [ tuple( mesh.vertices[ v ].co + mesh.vertices[ v ].normal * 0.0012 ) for v in idx ]
	me = bpy.data.meshes.new( 'hair_cap' )
	me.from_pydata( verts, [], [ [ remap[ v ] for v in f.vertices ] for f in faces ] )
	me.shade_smooth() if hasattr( me, 'shade_smooth' ) else None
	ob = bpy.data.objects.new( 'hair_cap', me )
	bpy.context.scene.collection.objects.link( ob )
	ob.parent = rig
	g = ob.vertex_groups.new( name='head' )
	g.add( list( range( len( verts ) ) ), 1.0, 'REPLACE' )
	mod = ob.modifiers.new( 'Armature', 'ARMATURE' )
	mod.object = rig
	mat = bpy.data.materials.new( 'hair_cap' )
	mat.use_nodes = True
	b = mat.node_tree.nodes[ 'Principled BSDF' ]
	b.inputs[ 'Base Color' ].default_value = ( 0.045, 0.026, 0.016, 1 )
	b.inputs[ 'Roughness' ].default_value = 0.65
	me.materials.append( mat )
	return ob


def hair_data( rig, body ):
	sel, centre, radii = scalp( rig, body )
	mesh = body.data
	roots = [ gl( mesh.vertices[ i ].co ) + gl( mesh.vertices[ i ].normal ) for i in sel ]
	vg = { g.index: g.name for g in body.vertex_groups }
	def radius_around( name, sel_w=0.6 ):
		bn = rig.data.bones[ name ]
		a, b = bn.head_local, bn.tail_local
		ds = []
		for v in mesh.vertices:
			w = { vg[ g.group ]: g.weight for g in v.groups if g.group in vg }
			if w.get( name, 0 ) > sel_w:
				ab = b - a
				t = max( 0, min( 1, ( v.co - a ).dot( ab ) / ab.length_squared ) )
				ds.append( ( v.co - ( a + ab * t ) ).length )
		return float( np.percentile( ds, 70 ) ) if ds else 0.05
	capsules = []
	for n in ( 'neck_01', 'spine_03', 'spine_02', 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r' ):
		bn = rig.data.bones[ n ]
		capsules.append( { 'bone': n, 'a': gl( bn.head_local ), 'b': gl( bn.tail_local ), 'r': round( radius_around( n ) + 0.01, 4 ) } )
	return sel, {
		'bone': 'head',
		'roots': roots,  # [x, y, z, nx, ny, nz] in model (bind) space
		'ellipsoid': { 'bone': 'head', 'centre': gl( centre ), 'radii': [ radii.x + 0.008, radii.z + 0.008, radii.y + 0.008 ] },
		'capsules': capsules,
	}



# ---------------------------------------------------------------- face & secondary motion
# FACS-style expression units shipped with MPFB (CC0), loaded as morph targets
EXPRESSIONS = [
	'eye-left-closure', 'eye-right-closure', 'eye-left-slit', 'eye-right-slit', 'eye-left-opened-up', 'eye-right-opened-up',
	'eyebrows-left-up', 'eyebrows-right-up', 'eyebrows-left-down', 'eyebrows-right-down', 'eyebrows-left-inner-up', 'eyebrows-right-inner-up',
	'mouth-corner-puller', 'mouth-open', 'mouth-compression', 'mouth-depression', 'mouth-pursing', 'nose-left-elevation', 'nose-right-elevation',
]


def face_targets( bm ):
	"""Bake the body shape, then add the expression units as shape keys."""
	from bl_ext.user_default.mpfb.services.targetservice import TargetService
	import bl_ext.user_default.mpfb as mpfb
	TargetService.bake_targets( bm )
	base = os.path.join( os.path.dirname( mpfb.__file__ ), 'data', 'targets', 'expression', 'units', 'caucasian' )
	bm.shape_key_add( name='Basis', from_mix=False )
	for n in EXPRESSIONS:
		TargetService.load_target( bm, os.path.join( base, n + '.target.gz' ), weight=0.0, name=n )
	return EXPRESSIONS


def strip_hidden( bm ):
	"""Delete what the mask modifiers hide (helpers, skin under clothes), keeping shape keys."""
	import bmesh
	mesh = bm.data
	keep = set( range( len( mesh.vertices ) ) )
	for m in [ m for m in bm.modifiers if m.type == 'MASK' ]:
		g = bm.vertex_groups.get( m.vertex_group )
		inset = set()
		if g:
			for v in mesh.vertices:
				for gr in v.groups:
					if gr.group == g.index and gr.weight > 0.5:
						inset.add( v.index )
		keep = keep - inset if m.invert_vertex_group else keep & inset
		bm.modifiers.remove( m )
	b = bmesh.new()
	b.from_mesh( mesh )
	b.verts.ensure_lookup_table()
	bmesh.ops.delete( b, geom=[ v for v in b.verts if v.index not in keep ], context='VERTS' )
	b.to_mesh( mesh )
	b.free()
	print( 'body verts after strip', len( mesh.vertices ) )


def transfer_keys( rig, src, dst, names ):
	"""Carry the body's expression shape keys onto a fitted proxy (brows, lashes)."""
	rig.data.pose_position = 'REST'
	keys = src.data.shape_keys.key_blocks
	for kb in keys:
		kb.value = 0
	mod = dst.modifiers.new( 'sd', 'SURFACE_DEFORM' )
	mod.target = src
	with bpy.context.temp_override( object=dst, active_object=dst ):
		bpy.ops.object.surfacedeform_bind( modifier='sd' )
	def coords():
		dg = bpy.context.evaluated_depsgraph_get()
		ev = dst.evaluated_get( dg )
		return np.array( [ list( v.co ) for v in ev.data.vertices ] )
	base = coords()
	if not dst.data.shape_keys:
		dst.shape_key_add( name='Basis', from_mix=False )
	rest = np.array( [ list( v.co ) for v in dst.data.vertices ] )
	for n in names:
		keys[ n ].value = 1
		d = coords() - base
		keys[ n ].value = 0
		k = dst.shape_key_add( name=n, from_mix=False )
		k.data.foreach_set( 'co', ( rest + d ).ravel() )
	dst.modifiers.remove( mod )
	rig.data.pose_position = 'POSE'


def vgroups( ob ):
	vg = { g.index: g.name for g in ob.vertex_groups }
	return [ { vg[ g.group ]: g.weight for g in v.groups if g.group in vg } for v in ob.data.vertices ]


def reweight( ob, plan ):
	"""plan: {vertex index: [(target bone, share, from-bones or None=all)]} -> rewrite deform weights."""
	ws = vgroups( ob )
	for vi, moves in plan.items():
		w = dict( ws[ vi ] )
		for to, share, frm in moves:
			src = [ k for k in w if ( k in frm if frm is not None else not k.startswith( 'skirt_' ) ) and k != to and not k.startswith( ( 'Delete', 'body', 'helper', 'joint' ) ) ]
			tot = sum( w[ k ] for k in src )
			if tot <= 0 or share <= 0:
				continue
			moved = 0
			for k in src:
				d = w[ k ] * share
				w[ k ] -= d
				moved += d
			w[ to ] = w.get( to, 0 ) + moved
		for k, val in w.items():
			g = ob.vertex_groups.get( k ) or ob.vertex_groups.new( name=k )
			g.add( [ vi ], val, 'REPLACE' )


def secondary_bones( rig, body, suit, eyes ):
	"""Spring bones for flesh and cloth (glutes, skirt), and eye bones for gaze.
	The breast bones come with MPFB's game_engine_with_breast rig."""
	mw = lambda ob: [ v.co.copy() for v in ob.data.vertices ]
	arm = { b.name: ( b.head_local.copy(), b.tail_local.copy() ) for b in rig.data.bones }
	thigh_z = ( arm[ 'thigh_l' ][ 0 ].z + arm[ 'thigh_r' ][ 0 ].z ) / 2
	pelvis = arm[ 'pelvis' ][ 0 ]
	bones = []  # ( name, head, tail, parent )

	# ---- glutes: the fullest point of the seat on each side (+Y is back). The skin
	# there is hidden under the skirt and deleted, so the cloth gives the shape
	S = mw( suit )
	B = mw( body )
	glute = {}
	for side, sx in ( ( 'l', 1 ), ( 'r', - 1 ) ):
		cand = [ v for v in S if 0.03 < v.x * sx < 0.16 and thigh_z - 0.16 < v.z < thigh_z - 0.02 and v.y > pelvis.y ]
		ys = sorted( v.y for v in cand )
		back = [ v for v in cand if v.y >= ys[ int( len( ys ) * 0.7 ) ] ]
		c = sum( back, Vector() ) / len( back )
		head = Vector( ( c.x * 0.85, c.y - 0.09, c.z ) )
		glute[ side ] = head
		bones.append( ( 'glute_' + side, head, head + Vector( ( 0, 0.09, 0 ) ), 'pelvis' ) )

	# ---- skirt: six panels hinged at the hips, reaching the hem
	zs = [ v.z for v in S ]
	hem = min( zs )
	top = thigh_z + 0.02
	skirt = [ i for i, v in enumerate( S ) if v.z < top ]
	cx, cy = pelvis.x, pelvis.y
	angles = [ math.radians( a ) for a in ( 30, 90, 150, 210, 270, 330 ) ]  # 0 = front (-Y), 90 = left (+X)
	ang = lambda v: math.atan2( v.x - cx, - ( v.y - cy ) )
	for k, a in enumerate( angles ):
		near = [ S[ i ] for i in skirt if abs( math.atan2( math.sin( ang( S[ i ] ) - a ), math.cos( ang( S[ i ] ) - a ) ) ) < 0.35 ]
		hi = [ v for v in near if v.z > top - 0.06 ] or near
		lo = [ v for v in near if v.z < hem + 0.06 ] or near
		h = sum( hi, Vector() ) / len( hi )
		t = sum( lo, Vector() ) / len( lo )
		h = Vector( ( cx + ( h.x - cx ) * 0.75, cy + ( h.y - cy ) * 0.75, top ) )  # hinge a little inside the cloth
		bones.append( ( f'skirt_{k}', h, t, 'pelvis' ) )

	# ---- eyes
	E = mw( eyes )
	eye = {}
	for side, sx in ( ( 'l', 1 ), ( 'r', - 1 ) ):
		pts = [ v for v in E if v.x * sx > 0 ]
		c = sum( pts, Vector() ) / len( pts )
		eye[ side ] = c
		bones.append( ( 'eye_' + side, c, c + Vector( ( 0, - 0.025, 0 ) ), 'head' ) )

	bpy.context.view_layer.objects.active = rig
	bpy.ops.object.mode_set( mode='EDIT' )
	eb = rig.data.edit_bones
	for name, h, t, par in bones:
		b = eb.new( name )
		b.head, b.tail = h, t
		b.roll = 0
		b.parent = eb[ par ]
		b.use_deform = True
	bpy.ops.object.mode_set( mode='OBJECT' )

	# ---- weights
	def glute_plan( ob, P, plan ):
		for i, v in enumerate( P ):
			for side, c in glute.items():
				d = v - ( c + Vector( ( 0, 0.06, 0 ) ) )
				r = math.sqrt( ( d.x / 0.10 ) ** 2 + ( d.y / 0.12 ) ** 2 + ( d.z / 0.12 ) ** 2 )
				if r < 1 and d.y > - 0.06:
					f = ( 1 - r ) ** 1.5
					plan.setdefault( i, [] ).append( ( 'glute_' + side, 0.7 * f, { 'pelvis', 'thigh_' + side, 'spine_01' } ) )
	plan = {}
	glute_plan( body, B, plan )
	reweight( body, plan )
	plan = {}
	glute_plan( suit, S, plan )
	for i in skirt:
		v = S[ i ]
		h = max( 0.0, min( 1.0, ( top - v.z ) / ( top - hem ) ) )
		share = 0.92 * ( h * h * ( 3 - 2 * h ) ) ** 0.8
		wts = [ math.exp( - ( math.atan2( math.sin( ang( v ) - a ), math.cos( ang( v ) - a ) ) / 0.55 ) ** 2 ) for a in angles ]
		tot = sum( wts )
		left = 1.0
		for k, wk in enumerate( wts ):
			s_k = share * wk / tot
			# shares apply in sequence to what is left, so scale each to the remainder
			plan.setdefault( i, [] ).append( ( f'skirt_{k}', min( 1.0, s_k / max( left, 1e-6 ) ), None ) )
			left -= s_k
	reweight( suit, plan )
	for g in list( eyes.vertex_groups ):
		eyes.vertex_groups.remove( g )
	for side in ( 'l', 'r' ):
		g = eyes.vertex_groups.new( name='eye_' + side )
		g.add( [ i for i, v in enumerate( E ) if ( v.x > 0 ) == ( side == 'l' ) ], 1.0, 'REPLACE' )
	return {
		'breast': [ 'breast_l', 'breast_r' ],
		'glute': [ 'glute_l', 'glute_r' ],
		'skirt': [ f'skirt_{k}' for k in range( 6 ) ],
		'eyes': [ 'eye_l', 'eye_r' ],
	}

# ---------------------------------------------------------------- main
def main():
	which = arg( '--clips', 'all' )
	names = list( CLIPS ) if which == 'all' else which.split( ',' )
	bm = build_human()
	rig = bm.parent if bm.parent and bm.parent.type == 'ARMATURE' else next( o for o in bpy.data.objects if o.type == 'ARMATURE' )
	rig.name = 'character_rig'
	gltf_materials()
	part = lambda key: next( o for o in bpy.data.objects if o.type == 'MESH' and key in o.name )
	exprs = face_targets( bm )
	strip_hidden( bm )
	for proxy in ( part( 'eyebrow' ), part( 'eyelashes' ) ):
		transfer_keys( rig, bm, proxy, exprs )
	secondary = secondary_bones( rig, bm, part( 'elegantsuit' ), part( 'high-poly' ) )
	bones, order = rest_info( rig )
	for pb in rig.pose.bones:
		pb.rotation_mode = 'QUATERNION'
	sel, hair = hair_data( rig, bm )
	hair_cap( rig, bm, sel )
	meta = { 'clips': {}, 'hair': hair, 'expressions': exprs, 'secondary': secondary, 'height': max( ( rig.matrix_world @ Vector( c ) ).z for o in bpy.data.objects if o.type == 'MESH' for c in o.bound_box ) }
	print( 'scalp roots', len( hair[ 'roots' ] ) )
	rig.animation_data_create()
	first = None
	for name in names:
		trial, t0, t1, kind = CLIPS[ name ]
		try:
			clip = retarget_clip( rig, bones, order, trial, t0, t1, kind )
		except Exception as e:
			print( 'skip', name, trial, e )
			continue
		info = { 'trial': trial, 'kind': kind }
		if kind == 'loop':
			lo, hi = { 'walk': ( 0.8, 1.5 ), 'run': ( 0.5, 1.0 ), 'idle': ( 3.5, 8 ), 'sit_idle': ( 3, 7 ) }.get( name, ( 1, 4 ) )
			err, i, j = find_loop( clip, lo, hi )
			# speed before removing the drift
			disp = clip[ 'hip' ][ j, :2 ] - clip[ 'hip' ][ i, :2 ]
			info[ 'speed' ] = float( np.linalg.norm( disp ) / ( ( j - i ) / clip[ 'fps' ] ) )
			clip = trim( clip, i, j + 1 )
			# in place: remove the straight-line drift so the loop closes
			n = len( clip[ 'pelvis' ] )
			drift = np.linspace( 0, 1, n )[ :, None ] * ( clip[ 'pelvis' ][ - 1 ] - clip[ 'pelvis' ][ 0 ] )[ None, : ]
			drift[ :, 1 ] = drift[ :, 1 ]  # pelvis local axes: remove all three components
			clip[ 'pelvis' ] = clip[ 'pelvis' ] - drift
			info[ 'loopError' ] = float( err )
		elif kind == 'sitdown':
			z = clip[ 'hip' ][ :, 2 ]
			k = int( np.argmax( z < z.min() + 0.03 ) )
			a0 = max( 0, int( np.argmax( z < z[ :k + 1 ].max() - 0.03 ) ) - int( 0.4 * clip[ 'fps' ] ) )
			clip = trim( clip, a0, min( len( z ), k + int( 0.5 * clip[ 'fps' ] ) ) )
		elif kind == 'standup':
			z = clip[ 'hip' ][ :, 2 ]
			seated = np.where( z < z.min() + 0.03 )[ 0 ]
			k = int( seated[ - 1 ] )
			up = k + int( np.argmax( z[ k: ] > z.max() - 0.03 ) )
			clip = trim( clip, max( 0, k - int( 0.3 * clip[ 'fps' ] ) ), min( len( z ), up + int( 0.4 * clip[ 'fps' ] ) ) )
		info[ 'duration' ] = len( clip[ 'root' ] ) / clip[ 'fps' ]
		info[ 'hipHeight' ] = float( np.median( clip[ 'hip' ][ :, 2 ] ) )
		info[ 'rootEnd' ] = [ float( clip[ 'hip' ][ - 1, 0 ] ), float( clip[ 'hip' ][ - 1, 1 ] ), float( clip[ 'yaw' ][ - 1 ] ) ] if kind != 'loop' else [ 0, 0, 0 ]
		act, slot = write_action( rig, name, clip, kind == 'loop' )
		meta[ 'clips' ][ name ] = info
		if first is None:
			first = ( act, slot )
		print( f"clip {name:14s} {trial:7s} {info[ 'duration' ]:5.2f}s {kind}", { k: round( v, 3 ) for k, v in info.items() if isinstance( v, float ) } )
	# preview pose: hold a given clip/frame for renders
	if first:
		rig.animation_data.action = first[ 0 ]
		rig.animation_data.action_slot = first[ 1 ]
	bpy.ops.wm.save_as_mainfile( filepath=os.path.join( BUILD, 'character.blend' ) )

	if '--no-export' not in argv:
		for o in bpy.data.objects:
			o.select_set( o.type in ( 'MESH', 'ARMATURE' ) )
		bpy.context.view_layer.objects.active = rig
		os.makedirs( os.path.dirname( OUT_GLB ), exist_ok=True )
		bpy.ops.export_scene.gltf(
			filepath=OUT_GLB, export_format='GLB', use_selection=True,
			export_animation_mode='ACTIONS', export_anim_single_armature=True,
			export_force_sampling=True, export_optimize_animation_size=True,
			export_skins=True, export_morph=True, export_morph_normal=True, export_apply=False,
			export_image_format='JPEG', export_image_quality=90,
			export_draco_mesh_compression_enable=False, export_extras=True,
		)
		json.dump( meta, open( OUT_META, 'w' ) )
		print( 'wrote', OUT_GLB, os.path.getsize( OUT_GLB ) // 1024, 'KB' )


if __name__ == '__main__':
	main()
