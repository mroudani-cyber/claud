# Stage B of the knight: dress the man from stage A in his harness and kit,
# and export the game asset.
#
#   blender -b build/knight_base.blend -P tools/blender/build_knight.py -- [--no-export] [--no-weapons]
#
# Writes game/public/assets/knight.glb and knight.json (parts, hinges, sockets).
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname( os.path.abspath( __file__ ) )
ROOT = os.path.abspath( os.path.join( HERE, '..', '..' ) )
sys.path.insert( 0, HERE )
import armor as A  # noqa: E402
argv = sys.argv[ sys.argv.index( '--' ) + 1: ] if '--' in sys.argv else []
OUT_GLB = os.path.join( ROOT, 'game', 'public', 'assets', 'knight.glb' )
OUT_META = os.path.join( ROOT, 'game', 'public', 'assets', 'knight.json' )
BUILD = os.path.join( ROOT, 'build' )


# ---------------------------------------------------------------- materials
# Named for the runtime, which replaces each with its full shader (edge wear,
# grime, scratches, wetness). The values here are for Blender previews.
PALETTE = {
	'gunmetal':     ( ( 0.16, 0.165, 0.17 ), 1.0, 0.36 ),   # oil-rubbed dark steel
	'steel_bright': ( ( 0.55, 0.56, 0.57 ), 1.0, 0.25 ),
	'brass':        ( ( 0.62, 0.45, 0.2 ), 1.0, 0.32 ),
	'leather':      ( ( 0.028, 0.015, 0.008 ), 0.0, 0.55 ),
	'walnut':       ( ( 0.16, 0.08, 0.04 ), 0.0, 0.42 ),
	'gambeson':     ( ( 0.055, 0.055, 0.06 ), 0.0, 0.85 ),
	'cloth_dark':   ( ( 0.04, 0.038, 0.036 ), 0.0, 0.9 ),
	'mail':         ( ( 0.2, 0.2, 0.21 ), 1.0, 0.45 ),
	'tabard':       ( ( 0.22, 0.05, 0.04 ), 0.0, 0.88 ),
	'shell_red':    ( ( 0.4, 0.05, 0.04 ), 0.0, 0.5 ),
	'blade':        ( ( 0.7, 0.71, 0.72 ), 1.0, 0.18 ),
	'paint_blue':   ( ( 0.13, 0.17, 0.2 ), 0.0, 0.62 ),     # blue-grey painted steel
	'paint_red':    ( ( 0.3, 0.07, 0.04 ), 0.0, 0.66 ),     # rust-red paint
	'bore':         ( ( 0.02, 0.02, 0.02 ), 1.0, 0.5 ),
}


def materials():
	mats = {}
	for name, ( col, metal, rough ) in PALETTE.items():
		m = bpy.data.materials.get( name ) or bpy.data.materials.new( name )
		m.use_nodes = True
		b = m.node_tree.nodes.get( 'Principled BSDF' )
		b.inputs[ 'Base Color' ].default_value = ( *col, 1 )
		b.inputs[ 'Metallic' ].default_value = metal
		b.inputs[ 'Roughness' ].default_value = rough
		mats[ name ] = m
	return mats


# ---------------------------------------------------------------- boots & sabatons
def boots( arm, s, w, P ):
	"""Riding boots lofted over the foot (no toes show through) with a shaft round the ankle,
	and four overlapping steel lames over the instep and toes."""
	import bmesh
	foot = ( w( f'foot_{s}' ) + w( f'ball_{s}' ) ) > 0.2
	Q = P[ foot ]
	f = - Q[ :, 1 ]
	off = 0.012
	f0, f1 = f.min() - off * 0.6, f.max() + off
	N = 18
	secs = []
	for j in range( N + 1 ):
		fc = f0 + ( f1 - f0 ) * j / N
		m = np.abs( f - fc ) < ( f1 - f0 ) / N * 1.2
		q = Q[ m ] if m.sum() > 3 else Q[ np.argsort( np.abs( f - fc ) )[ :8 ] ]
		cx = ( q[ :, 0 ].max() + q[ :, 0 ].min() ) / 2
		hw = ( q[ :, 0 ].max() - q[ :, 0 ].min() ) / 2 + off
		zt = min( q[ :, 2 ].max(), 0.13 ) + off
		secs.append( [ fc, cx, hw, zt ] )
	S = np.array( secs )
	for _ in range( 3 ):  # smooth the profile: a boot is a lasted shape, not a footprint
		S[ 1:-1, 1:] = ( S[ :-2, 1: ] + 2 * S[ 1:-1, 1: ] + S[ 2:, 1: ] ) / 4
	# round the toe and heel
	S[ -1, 2 ] *= 0.55; S[ -1, 3 ] = 0.035
	S[ -2, 2 ] *= 0.85; S[ -2, 3 ] = min( S[ -2, 3 ], 0.06 )
	S[ 0, 2 ] *= 0.7
	seg = 28

	def ring( fc, cx, hw, zt, lift=0.0, a0=0.0, a1=2 * math.pi, n=seg, closed=True ):
		zb = - 0.002
		zm = zb + 0.38 * ( zt - zb )
		pts = []
		for k in range( n + ( 0 if closed else 1 ) ):
			a = a0 + ( a1 - a0 ) * k / n
			c, sn = math.cos( a ), math.sin( a )
			x = cx + ( hw + lift ) * math.copysign( abs( c ) ** 0.6, c )
			if sn >= 0:
				z = zm + ( zt - zm + lift ) * sn ** 0.6
			else:
				z = zm - ( zm - zb ) * ( - sn ) ** 0.25
			pts.append( Vector( ( x, - fc, z ) ) )
		return pts

	def loft( rings, closed=True, cap=True ):
		bm = bmesh.new()
		R = [ [ bm.verts.new( p ) for p in r ] for r in rings ]
		n = len( R[ 0 ] )
		for r0, r1 in zip( R, R[ 1: ] ):
			for k in range( n if closed else n - 1 ):
				bm.faces.new( ( r0[ k ], r1[ k ], r1[ ( k + 1 ) % n ], r0[ ( k + 1 ) % n ] ) )
		if cap:
			bm.faces.new( R[ 0 ] )
			bm.faces.new( R[ -1 ][ ::-1 ] )
		bmesh.ops.recalc_face_normals( bm, faces=bm.faces )
		return bm

	def finish( bm, name, mat, bone, thick=0.0 ):
		ob = A.to_object( bm, name, arm.mats[ mat ], arm.coll )
		if thick:
			sol = ob.modifiers.new( 't', 'SOLIDIFY' )
			sol.thickness = thick
			sol.offset = - 1
			sol.use_quality_normals = True
			bev = ob.modifiers.new( 'b', 'BEVEL' )
			bev.width, bev.segments, bev.limit_method = min( 0.001, thick * 0.4 ), 2, 'ANGLE'
		sub = ob.modifiers.new( 's', 'SUBSURF' )
		sub.levels = 1
		A.apply_mods( ob )
		A.smooth_shade( ob )
		A.wear_colors( ob, arm.seed )
		arm.seed += 1
		A.parent_to_bone( ob, arm.rig, bone )
		arm.parts.append( { 'name': name, 'bone': bone, 'mat': mat } )
		return ob

	finish( loft( [ ring( *r ) for r in S ] ), f'boot_{s}', 'leather', f'foot_{s}' )
	# shaft: horizontal rings round the ankle up under the greave, with a turned-down cuff
	calf = w( f'calf_{s}' ) > 0.3
	rings = []
	for zc in np.linspace( 0.05, 0.2, 7 ):
		m = ( np.abs( P[ :, 2 ] - zc ) < 0.02 ) & ( calf | foot )
		q = P[ m ]
		q = q[ - q[ :, 1 ] < np.percentile( - q[ :, 1 ], 70 ) ] if zc < 0.1 else q  # drop the instep at the bottom
		cx, cy = ( q[ :, 0 ].max() + q[ :, 0 ].min() ) / 2, ( q[ :, 1 ].max() + q[ :, 1 ].min() ) / 2
		rx, ry = ( q[ :, 0 ].max() - q[ :, 0 ].min() ) / 2 + off, ( q[ :, 1 ].max() - q[ :, 1 ].min() ) / 2 + off
		if zc > 0.17:
			rx, ry = rx + 0.006, ry + 0.006
		rings.append( [ Vector( ( cx + rx * math.cos( a ), cy + ry * math.sin( a ), zc ) ) for a in np.linspace( 0, 2 * math.pi, seg, endpoint=False ) ] )
	finish( loft( rings, cap=False ), f'boot_shaft_{s}', 'leather', f'foot_{s}', thick=0.004 )
	# sabatons over the top of the boot, from the instep to the toe
	ball_f = - arm.body.head( f'ball_{s}' )[ 1 ]
	edges = np.linspace( f0 + ( f1 - f0 ) * 0.38, f1 - 0.004, 5 )
	for k in range( 4 ):
		lo, hi = edges[ k ] - 0.007, edges[ k + 1 ] + 0.007
		idx = [ j for j in range( N + 1 ) if lo <= S[ j, 0 ] <= hi ]
		sel = []
		for fc in np.linspace( lo, hi, 6 ):
			r = [ np.interp( fc, S[ :, 0 ], S[ :, c ] ) for c in range( 4 ) ]
			r[ 0 ] = fc
			sel.append( ring( *r, lift=0.006 + 0.0025 * k, a0=0.08 * math.pi, a1=0.92 * math.pi, n=16, closed=False ) )
		bm = loft( sel, closed=False, cap=False )
		bone = f'ball_{s}' if edges[ k ] > ball_f - 0.01 else f'foot_{s}'
		ob = finish( bm, f'sabaton_{s}_{k + 1}', 'gunmetal', bone, thick=0.0022 )
		t = A.trim_tube( [ sel[ 0 ] ], f'sabaton_{s}_{k + 1}_trim', arm.mats[ 'brass' ], arm.coll, 0.0018 )
		A.parent_to_bone( t, arm.rig, bone )
		arm.parts.append( { 'name': t.name, 'bone': bone, 'follow': ob.name } )


# ---------------------------------------------------------------- the harness
def harness( arm ):
	B = arm.body
	P, N = B.P, B.N
	x, y, z = P[ :, 0 ], P[ :, 1 ], P[ :, 2 ]
	w = B.w
	neck_z = B.head( 'neck_01' )[ 2 ]
	head_z = B.head( 'head' )[ 2 ]
	waist_z = B.head( 'spine_01' )[ 2 ]
	pelvis = B.head( 'pelvis' )
	chest = B.head( 'spine_03' )
	torso = w( 'spine_01', 'spine_02', 'spine_03', 'pelvis', 'neck_01' ) > 0.45
	arms = w( 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r' ) > 0.35
	yc = np.median( y[ torso & ( z > waist_z ) & ( z < neck_z ) ] )
	print( 'landmarks: neck %.3f head %.3f waist %.3f pelvis %.3f' % ( neck_z, head_z, waist_z, pelvis[ 2 ] ) )

	# ---- soft layers first (skinned): what the steel is buckled over
	legs = w( 'thigh_l', 'thigh_r', 'calf_l', 'calf_r' ) > 0.3
	feet = w( 'foot_l', 'foot_r', 'ball_l', 'ball_r' ) > 0.3
	hands = w( *[ f'{f}_{i:02d}_{s}' for f in ( 'thumb', 'index', 'middle', 'ring', 'pinky' ) for i in ( 1, 2, 3 ) for s in 'lr' ], 'hand_l', 'hand_r' ) > 0.3
	headm = w( 'head' ) > 0.5
	neckm = ( w( 'neck_01' ) > 0.25 ) | ( ( w( 'head' ) > 0.2 ) & ( z < head_z + 0.035 ) )
	arm.cloth( 'gambeson', ~headm & ~neckm & ~hands & ~feet & ~( legs & ( z < 0.62 ) ), 0.012, 'gambeson' )
	arm.cloth( 'trousers', legs & ( z < 0.66 ) & ~feet, 0.006, 'cloth_dark' )
	arm.cloth( 'gloves', hands, 0.005, 'leather', smooth=2 )
	arm.cloth( 'mail_coif', neckm | ( headm & ( z < head_z + 0.06 ) ), 0.018, 'mail' )
	arm.cloth( 'mail_skirt', ( w( 'pelvis', 'thigh_l', 'thigh_r' ) > 0.3 ) & ( z > 0.74 ) & ( z < waist_z + 0.02 ), 0.026, 'mail' )

	# ---- helm: a closed great helm with a sight slit and a brass crest
	eye_z = head_z + 0.045
	hy = B.head( 'head' )[ 1 ]
	def slit( bm ):
		dead = []
		for f in bm.faces:
			c = f.calc_center_median()
			if eye_z - 0.007 < c.z < eye_z + 0.011 and c.y < hy - 0.04 and 0.008 < abs( c.x ) < 0.072:
				dead.append( f )
			# breaths: two rows of holes on the right cheek
			if c.x < - 0.03 and c.y < hy - 0.03 and eye_z - 0.075 < c.z < eye_z - 0.03 and ( int( ( c.z - eye_z ) / 0.012 ) % 2 == 0 ) and ( int( c.x / 0.012 ) % 2 == 0 ):
				dead.append( f )
		import bmesh
		bmesh.ops.delete( bm, geom=list( set( dead ) ), context='FACES' )
	helm_mask = w( 'head' ) > 0.35
	_, hc, hrx, hry, htop = arm.helm( 'helm', helm_mask, neck_z + 0.015, 0.035, shape=slit )
	# brass crest from brow to nape, and a brass brow band
	def crest( name, pred, r ):
		import bmesh
		bm = bmesh.new()
		pts = []
		for k in range( 41 ):
			a = math.radians( - 70 + 160 * k / 40 )  # from the brow, over the top, to the back
			pts.append( Vector( ( hc[ 0 ], hc[ 1 ] - math.cos( a ) * ( hry + 0.004 ), hc[ 2 ] + 0.02 + math.sin( a ) * ( htop - hc[ 2 ] - 0.016 ) ) ) )
		t = A.trim_tube( [ pts ], name, arm.mats[ 'brass' ], arm.coll, r )
		A.parent_to_bone( t, arm.rig, 'head' )
		A.wear_colors( t, 99 )
		arm.parts.append( { 'name': name, 'bone': 'head', 'mat': 'brass' } )
	crest( 'helm_crest', None, 0.007 )
	brow = []
	for k in range( 49 ):
		a = 2 * math.pi * k / 48
		brow.append( Vector( ( hc[ 0 ] + math.sin( a ) * ( hrx + 0.003 ), hc[ 1 ] - math.cos( a ) * ( hry + 0.003 ), eye_z + 0.024 ) ) )
	t = A.trim_tube( [ brow ], 'helm_brow', arm.mats[ 'brass' ], arm.coll, 0.0055 )
	A.parent_to_bone( t, arm.rig, 'head' )
	A.wear_colors( t, 98 )
	arm.parts.append( { 'name': 'helm_brow', 'bone': 'head', 'mat': 'brass' } )

	# ---- gorget: two lames round the neck, over the mail
	ring = np.hypot( x - B.head( 'neck_01' )[ 0 ], y - B.head( 'neck_01' )[ 1 ] )
	gor = ( ring < 0.15 ) & ( z > neck_z - 0.07 ) & ( z < neck_z + 0.05 ) & ~arms
	arm.band_plates( 'gorget', gor, z, [ neck_z + 0.05, neck_z - 0.005, neck_z - 0.07 ][ ::- 1 ], 'spine_03', 0.04, 0.005, iters=14 )

	# ---- cuirass: breastplate with a medial ridge, backplate
	cu = torso & ~arms & ( z > waist_z + 0.02 ) & ( z < neck_z - 0.04 )
	arm.plate( 'breastplate', cu & ( y < yc + 0.01 ), 'spine_03', 0.05, thick=0.0025, iters=30, ridge=0.012, convex=True )
	arm.plate( 'backplate', cu & ( y > yc - 0.01 ), 'spine_03', 0.046, thick=0.0022, iters=30, convex=True )

	# ---- fauld: three hoops below the breastplate, flaring out; culet behind
	fz = [ waist_z + 0.035, waist_z - 0.015, waist_z - 0.065, waist_z - 0.115 ]
	fa = ( w( 'pelvis', 'spine_01', 'thigh_l', 'thigh_r' ) > 0.3 ) & ~arms
	arm.band_plates( 'fauld', fa, - z, [ - v for v in fz ], 'pelvis', 0.056, 0.006, iters=16,
		hinge_axis=( 1, 0, 0 ), limit=0.14, freq=3.2, damp=0.3 )

	# ---- legs
	for s, sx in ( ( 'l', 1 ), ( 'r', - 1 ) ):
		th = w( f'thigh_{s}' ) > 0.45
		ty = B.head( f'thigh_{s}' )[ 1 ]
		# tassets hang from the fauld over the front of the thigh, on hinges
		ta = th & ( y < ty + 0.035 ) & ( z > 0.7 ) & ( z < fz[ - 1 ] + 0.01 ) & ( sx * x > 0.01 )
		arm.band_plates( f'tasset_{s}', ta, - z, [ - ( fz[ - 1 ] + 0.01 ), - 0.82, - 0.71 ], 'pelvis', 0.062, 0.007, iters=14,
			hinge_axis=( 1, 0, 0 ), limit=0.45, freq=2.4, damp=0.26 )
		arm.plate( f'cuisse_{s}', th & ( y < ty + 0.03 ) & ( z > 0.57 ) & ( z < 0.76 ), f'thigh_{s}', 0.032, iters=16, convex=True )
		knee = B.head( f'calf_{s}' )
		dk = np.linalg.norm( P - knee, axis=1 )
		arm.plate( f'poleyn_{s}', ( dk < 0.085 ) & ( y < knee[ 1 ] + 0.01 ), f'calf_{s}', 0.036, iters=16, thick=0.0022, convex=True )
		ca = w( f'calf_{s}' ) > 0.45
		arm.plate( f'greave_{s}', ca & ( z > 0.13 ) & ( z < knee[ 2 ] - 0.07 ), f'calf_{s}', 0.024, iters=14, convex=True )
		boots( arm, s, w, P )

	# ---- arms
	for s, sx in ( ( 'l', 1 ), ( 'r', - 1 ) ):
		ua_t, ua_r, ua_rad = B.axis_t( f'upperarm_{s}' )
		up = ua_rad[ :, 2 ] / np.maximum( 1e-6, np.linalg.norm( ua_rad, axis=1 ) )
		sh = ( w( f'clavicle_{s}', f'upperarm_{s}', 'spine_03' ) > 0.4 ) & ( sx * x > 0.1 ) & ( up > - 0.25 ) & ( ua_t > - 0.1 )
		ua_dir = np.array( B.B[ f'upperarm_{s}' ][ 1 ] ) - B.head( f'upperarm_{s}' )
		ua_dir /= np.linalg.norm( ua_dir )
		hinge = np.cross( ua_dir, ( 0, 0, 1 ) )
		arm.band_plates( f'pauldron_{s}', sh, ua_t, [ - 0.1, - 0.03, 0.03, 0.09, 0.15 ], f'upperarm_{s}', 0.058, - 0.006, iters=24, overlap=0.02, convex=True,
			bones=[ f'clavicle_{s}', f'upperarm_{s}', f'upperarm_{s}', f'upperarm_{s}' ], hinge_axis=hinge, limit=0.18, freq=3.6, damp=0.32 )
		ua = w( f'upperarm_{s}' ) > 0.45
		arm.plate( f'rerebrace_{s}', ua & ( ua_t > 0.15 ) & ( ua_t < 0.27 ), f'upperarm_{s}', 0.022, iters=12, trim=None )
		el = B.head( f'lowerarm_{s}' )
		de = np.linalg.norm( P - el, axis=1 )
		arm.plate( f'couter_{s}', de < 0.07, f'lowerarm_{s}', 0.034, iters=14 )
		la_t, _, _ = B.axis_t( f'lowerarm_{s}' )
		la = w( f'lowerarm_{s}' ) > 0.45
		ln = np.linalg.norm( np.array( B.B[ f'lowerarm_{s}' ][ 1 ] ) - el )
		arm.plate( f'vambrace_{s}', la & ( la_t > 0.06 ) & ( la_t < ln - 0.035 ), f'lowerarm_{s}', 0.02, iters=12 )
		# gauntlet: flared cuff and a plate over the back of the hand
		hd = w( f'hand_{s}' ) > 0.5
		h_t, _, h_rad = B.axis_t( f'hand_{s}' )
		dors = np.array( ( sx, 0, 0.2 ) )
		dors /= np.linalg.norm( dors )
		back = ( N @ dors ) > 0.15
		arm.plate( f'gauntlet_cuff_{s}', ( la | hd ) & ( la_t > ln - 0.05 ) & ( h_t < 0.03 ), f'hand_{s}', 0.026, iters=10, trim_r=0.0025 )
		arm.plate( f'gauntlet_back_{s}', hd & back & ( h_t > 0.02 ), f'hand_{s}', 0.009, thick=0.0015, iters=8, trim_r=0.002, rivet=False )
		for f in ( 'index', 'middle', 'ring', 'pinky', 'thumb' ):
			for i in ( 1, 2, 3 ):
				bn = f'{f}_{i:02d}_{s}'
				m = ( w( bn ) > 0.5 ) & back
				arm.plate( f'finger_{f}{i}_{s}', m, bn, 0.006, thick=0.0012, iters=4, subdiv=0, trim=None, rivet=False )

	# ---- belt: a wide leather belt over the top fauld lame, with a brass buckle
	bl = fa & ( z > fz[ 0 ] - 0.03 ) & ( z < fz[ 0 ] + 0.012 )
	arm.plate( 'belt', bl, 'pelvis', 0.068, thick=0.005, iters=14, mat='leather', trim=None, rivet=True )


def main():
	rig = next( o for o in bpy.data.objects if o.type == 'ARMATURE' )
	body = next( o for o in bpy.data.objects if o.type == 'MESH' and o.parent == rig )
	rig.data.pose_position = 'REST'
	bpy.context.view_layer.update()
	mats = materials()
	coll = bpy.context.scene.collection
	arm = A.Armory( body, rig, mats, coll )
	harness( arm )
	meta = { 'parts': arm.parts }
	if '--no-weapons' not in argv:
		import weapons as WP
		meta[ 'weapons' ] = WP.build_all( mats, coll )
		import mount
		meta[ 'mounts' ] = mount.mount_all( rig, body, meta[ 'weapons' ] )
	clips = json.load( open( os.path.join( BUILD, 'clips.json' ) ) )
	meta.update( clips )
	# the body itself is never seen: it stays only as the skin the layers are weighted to
	body.hide_render = True
	rig.data.pose_position = 'POSE'
	bpy.ops.wm.save_as_mainfile( filepath=os.path.join( BUILD, 'knight.blend' ) )
	print( 'parts', len( arm.parts ) )
	if '--no-export' in argv:
		return
	for o in bpy.data.objects:
		o.select_set( o.type in ( 'MESH', 'ARMATURE', 'EMPTY' ) and o != body and not o.name.startswith( 'floor' ) )
	bpy.context.view_layer.objects.active = rig
	os.makedirs( os.path.dirname( OUT_GLB ), exist_ok=True )
	bpy.ops.export_scene.gltf(
		filepath=OUT_GLB, export_format='GLB', use_selection=True,
		export_animation_mode='ACTIONS', export_anim_single_armature=True,
		export_force_sampling=True, export_optimize_animation_size=True,
		export_skins=True, export_apply=False, export_vertex_color='ACTIVE',
		export_draco_mesh_compression_enable=False, export_extras=True,
	)
	json.dump( meta, open( OUT_META, 'w' ) )
	print( 'wrote', OUT_GLB, os.path.getsize( OUT_GLB ) // 1024, 'KB' )


if __name__ == '__main__':
	main()
