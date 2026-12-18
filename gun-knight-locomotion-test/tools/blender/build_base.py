# Stage A of the knight: the man inside the armour, and how he moves.
#
# A heavy, muscular MakeHuman body (MPFB2, CC0) on the game-engine skeleton,
# with CMU motion capture retargeted onto it (the retargeting code is shared
# with The Study's character build). Saved as build/knight_base.blend; stage B
# (build_knight.py) dresses him and exports the game asset.
#
#   blender -b -P tools/blender/build_base.py -- [--clips idle,walk]
import bpy, sys, os, json
import numpy as np

HERE = os.path.dirname( os.path.abspath( __file__ ) )
ROOT = os.path.abspath( os.path.join( HERE, '..', '..' ) )
sys.path.insert( 0, os.path.abspath( os.path.join( ROOT, '..', 'study-room', 'tools', 'blender' ) ) )
import build_character as BC  # noqa: E402

BUILD = os.path.join( ROOT, 'build' )
argv = sys.argv[ sys.argv.index( '--' ) + 1: ] if '--' in sys.argv else []

# name: (CMU trial, start s, end s or None, kind, loop search window s)
CLIPS = {
	'idle':    ( '77_02', 0, None, 'loop', ( 3.5, 8 ) ),
	'walk':    ( '17_08', 0, None, 'loop', ( 0.9, 1.6 ) ),   # "muscular, heavyset person's walk"
	'jog':     ( '16_35', 0, None, 'loop', ( 0.6, 1.1 ) ),
	'run':     ( '09_01', 0, None, 'loop', ( 0.5, 1.0 ) ),
	'stop':    ( '16_57', 0, None, 'once', None ),           # run/jog, sudden stop
	'turn90':  ( '16_41', 0, None, 'once', None ),           # run/jog, 90-degree left turn
	'stumble': ( '22_12', 0, None, 'once', None ),           # stumbles into someone
	'shoot':   ( '80_03', 0, None, 'once', None ),
	'look_around': ( '77_01', 0, None, 'once', None ),
}


def build_human():
	from bl_ext.user_default.mpfb.services.humanservice import HumanService
	for o in list( bpy.data.objects ):
		bpy.data.objects.remove( o, do_unlink=True )
	info = HumanService._create_default_human_info_dict()
	ph = info[ 'phenotype' ]
	# a big, strong man: about 1.86 m and 85 kg before the steel
	ph.update( { 'gender': 1.0, 'age': 0.5, 'muscle': 0.85, 'weight': 0.62, 'height': 0.59, 'proportions': 0.8 } )
	if 'race' in ph:
		ph[ 'race' ].update( { 'african': 0.2, 'asian': 0.1, 'caucasian': 0.7 } )
	info[ 'rig' ] = 'game_engine'
	info[ 'skin_mhmat' ] = 'middleage_caucasian_male/middleage_caucasian_male.mhmat'
	info[ 'skin_material_type' ] = 'MAKESKIN'
	info[ 'clothes' ] = []
	# a face for when the helm comes off
	info[ 'eyes' ] = 'high-poly.mhclo'
	info[ 'eyebrows' ] = 'eyebrow009.mhclo'
	info[ 'eyelashes' ] = 'eyelashes01.mhclo'
	info[ 'teeth' ] = ''
	info[ 'tongue' ] = ''
	info[ 'eyes_material_type' ] = 'MAKESKIN'
	settings = HumanService.get_default_deserialization_settings()
	settings.update( { 'subdiv_levels': 0, 'override_skin_model': 'MAKESKIN', 'override_rig': 'game_engine', 'scale': 0.1 } )
	return HumanService.deserialize_from_dict( info, settings )


def main():
	which = argv[ argv.index( '--clips' ) + 1 ] if '--clips' in argv else 'all'
	names = list( CLIPS ) if which == 'all' else which.split( ',' )
	body = build_human()
	rig = body.parent if body.parent and body.parent.type == 'ARMATURE' else next( o for o in bpy.data.objects if o.type == 'ARMATURE' )
	rig.name = 'knight_rig'
	body.name = 'knight_body'
	BC.gltf_materials()  # skin, eyes, brows and lashes as glTF-friendly materials
	# bake the shape so the mesh is plain geometry with weights
	from bl_ext.user_default.mpfb.services.targetservice import TargetService
	TargetService.bake_targets( body )
	BC.strip_hidden( body )
	bones, order = BC.rest_info( rig )
	for pb in rig.pose.bones:
		pb.rotation_mode = 'QUATERNION'
	meta = { 'clips': {} }
	rig.animation_data_create()
	for name in names:
		trial, t0, t1, kind, win = CLIPS[ name ]
		try:
			clip = BC.retarget_clip( rig, bones, order, trial, t0, t1, kind )
		except Exception as e:
			print( 'skip', name, trial, e )
			continue
		info = { 'trial': trial, 'kind': kind }
		if kind == 'loop':
			err, i, j = BC.find_loop( clip, *win )
			disp = clip[ 'hip' ][ j, :2 ] - clip[ 'hip' ][ i, :2 ]
			info[ 'speed' ] = float( np.linalg.norm( disp ) / ( ( j - i ) / clip[ 'fps' ] ) )
			clip = BC.trim( clip, i, j + 1 )
			n = len( clip[ 'pelvis' ] )
			drift = np.linspace( 0, 1, n )[ :, None ] * ( clip[ 'pelvis' ][ - 1 ] - clip[ 'pelvis' ][ 0 ] )[ None, : ]
			clip[ 'pelvis' ] = clip[ 'pelvis' ] - drift
			info[ 'loopError' ] = float( err )
		info[ 'duration' ] = len( clip[ 'root' ] ) / clip[ 'fps' ]
		info[ 'hipHeight' ] = float( np.median( clip[ 'hip' ][ :, 2 ] ) )
		info[ 'rootEnd' ] = [ float( clip[ 'hip' ][ - 1, 0 ] ), float( clip[ 'hip' ][ - 1, 1 ] ), float( clip[ 'yaw' ][ - 1 ] ) ] if kind != 'loop' else [ 0, 0, 0 ]
		BC.write_action( rig, name, clip, kind == 'loop' )
		meta[ 'clips' ][ name ] = info
		print( f"clip {name:10s} {trial:6s} {info[ 'duration' ]:5.2f}s", { k: round( v, 3 ) for k, v in info.items() if isinstance( v, float ) } )
	os.makedirs( BUILD, exist_ok=True )
	json.dump( meta, open( os.path.join( BUILD, 'clips.json' ), 'w' ), indent=1 )
	bpy.ops.wm.save_as_mainfile( filepath=os.path.join( BUILD, 'knight_base.blend' ) )
	print( 'height', max( ( rig.matrix_world @ __import__( 'mathutils' ).Vector( c ) ).z for c in body.bound_box ) )


if __name__ == '__main__':
	main()
