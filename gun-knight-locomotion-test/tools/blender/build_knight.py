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
import harness as HS  # noqa: E402
import tripo as T  # noqa: E402
sys.path.insert( 0, os.path.abspath( os.path.join( ROOT, '..', 'study-room', 'tools', 'blender' ) ) )
import build_character as BC  # noqa: E402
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
	# shaft: horizontal rings round the ankle, up just inside the greave
	calf = w( f'calf_{s}' ) > 0.3
	rings = []
	for zc in np.linspace( 0.05, 0.175, 6 ):   # up to 1 cm inside the greave's lower rim
		m = ( np.abs( P[ :, 2 ] - zc ) < 0.02 ) & ( calf | foot )
		q = P[ m ]
		q = q[ - q[ :, 1 ] < np.percentile( - q[ :, 1 ], 70 ) ] if zc < 0.1 else q  # drop the instep at the bottom
		cx, cy = ( q[ :, 0 ].max() + q[ :, 0 ].min() ) / 2, ( q[ :, 1 ].max() + q[ :, 1 ].min() ) / 2
		rx, ry = ( q[ :, 0 ].max() - q[ :, 0 ].min() ) / 2 + off, ( q[ :, 1 ].max() - q[ :, 1 ].min() ) / 2 + off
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
		t = A.trim_tube( [ sel[ 0 ] ], f'sabaton_{s}_{k + 1}_trim', arm.mats[ 'gunmetal' ], arm.coll, 0.0018 )
		A.parent_to_bone( t, arm.rig, bone )
		arm.parts.append( { 'name': t.name, 'bone': bone, 'follow': ob.name } )


KEEP = ( 'arming_hose', 'mail_hauberk', 'mail_standard', 'mail_skirt', 'cuisse_', 'poleyn_', 'greave_' )


def main():
	rig = next( o for o in bpy.data.objects if o.type == 'ARMATURE' )
	body = bpy.data.objects[ 'knight_body' ]
	rig.data.pose_position = 'REST'
	bpy.context.view_layer.update()
	mats = materials()
	coll = bpy.context.scene.collection
	mats[ 'skin' ] = body.data.materials[ 0 ]
	arm = A.Armory( body, rig, mats, coll )
	HS.build( arm )
	# the sculpted armour (helm to mid-thigh, cape, shield) replaces every forged plate above
	# the legs; under it stays the mail, and below it the leg harness
	keep = lambda n: n.startswith( KEEP ) or ( n.startswith( ( 'gauntlet_', 'finger_' ) ) and ( '_r_' in n or n.split( '_trim' )[ 0 ].split( '_rivets' )[ 0 ].endswith( '_r' ) ) )
	drop = [ p for p in arm.parts if not ( keep( p[ 'name' ] ) or keep( p.get( 'follow', '' ) ) ) ]
	for p in drop:
		o = bpy.data.objects.get( p[ 'name' ] )
		if o:
			bpy.data.objects.remove( o )
	arm.parts = [ p for p in arm.parts if p not in drop ]
	# a leather glove under the right gauntlet
	B0 = arm.body
	for sd in ( 'r', ):
		hb = [ f'{f}_{i:02d}_{sd}' for f in ( 'thumb', 'index', 'middle', 'ring', 'pinky' ) for i in ( 1, 2, 3 ) ] + [ f'hand_{sd}' ]
		arm.cloth( f'glove_{sd}', B0.w( *hb ) > 0.3, 0.005, 'leather', smooth=2 )
	shell, _ = T.dress( arm )
	T.helm( arm, shell )
	T.conform( arm, shell, [ 'mail_hauberk', 'mail_standard', 'mail_skirt' ] )
	legs = [ o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith( ( 'cuisse_', 'poleyn_', 'greave_' ) ) and not o.name.endswith( ( '_trim', '_rivets' ) ) ]
	T.clean_hem( bpy.data.objects[ 'mail_hauberk' ], 0.5 )
	T.conform( arm, legs, [ 'arming_hose', 'mail_hauberk' ], inset=0.003 )
	B = arm.body
	for s in ( 'l', 'r' ):
		boots( arm, s, B.w, B.P )
	# the face under the helm, and the scalp the strand hair grows from
	w = B.w
	z = B.P[ :, 2 ]
	arm.cloth( 'head_skin', ( w( 'head' ) > 0.15 ) & ( z > B.head( 'neck_01' )[ 2 ] - 0.02 ), 0.0, 'skin' )
	T.conform( arm, bpy.data.objects[ 'helm_liner' ], [ 'head_skin' ], inset=0.002 )
	sel, hair = BC.hair_data( rig, body )
	cap = BC.hair_cap( rig, body, sel )
	meta = { 'parts': arm.parts, 'hair': hair }
	if '--no-weapons' not in argv:
		import weapons as WP
		meta[ 'weapons' ] = WP.build_all( mats, coll )
		import mount
		meta[ 'mounts' ] = mount.mount_all( rig, body, meta[ 'weapons' ] )
		# the shield he carries is the sculpt's own, in his left fist: the kit's shield gives way to
		# a bare frame on the hand, on the sculpt shield's face, for the runtime to steer by
		sh = bpy.data.objects[ meta[ 'weapons' ][ 'shield' ][ 'root' ] ]
		for c in list( sh.children_recursive ):
			bpy.data.objects.remove( c )
		sh.parent = None
		sh.matrix_world = T.SHIELD_FRAME
		mount.parent_keep( sh, rig, 'hand_l' )
		meta[ 'weapons' ][ 'shield' ][ 'parts' ] = []
		meta[ 'mounts' ][ 'shield' ] = { 'bone': 'hand_l', 'sculpt': True }
		T.remount( arm, meta, shell )
		T.enarmes( arm, shell )
		# the cape comes off the shell last: the baldric and the sword were laid on it
		cape = T.cape_split( arm, shell )
		meta[ 'capsules' ] = T.capsules( arm, cape )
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
