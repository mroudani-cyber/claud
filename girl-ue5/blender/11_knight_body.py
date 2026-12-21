# The knight, step 1: the man inside the armour. About 36, tall, strong, weathered.
#   blender -b -P blender/11_knight_body.py -- out.blend
import bpy, sys, os
sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
from chars import skin, eyes, pbr
from bl_ext.user_default.mpfb.services.humanservice import HumanService
OUT = sys.argv[ sys.argv.index( '--' ) + 1 ]; SKIN = 'middleage_caucasian_male'
for o in list( bpy.data.objects ): bpy.data.objects.remove( o, do_unlink=True )
info = HumanService._create_default_human_info_dict()
info[ 'phenotype' ].update( { 'gender': 1.0, 'age': .6, 'muscle': .8, 'weight': .5, 'height': .59, 'proportions': .85 } )
info[ 'phenotype' ][ 'race' ].update( { 'african': .1, 'asian': .08, 'caucasian': .82 } )
info.update( rig='game_engine', eyes='high-poly.mhclo', eyebrows='eyebrow006.mhclo', eyelashes='eyelashes01.mhclo', teeth='teeth_base.mhclo', tongue='tongue01.mhclo', skin_material_type='MAKESKIN', eyes_material_type='MAKESKIN' )
info[ 'skin_mhmat' ] = f'{ SKIN }/{ SKIN }.mhmat'; info[ 'clothes' ] = []
T = { 'head-square': .35, 'chin-prominent-incr': .3, 'chin-width-incr': .25, 'chin-jaw-drop-incr': .1, 'nose-hump-incr': .3, 'nose-scale-vert-incr': .1, 'nose-width1-decr': .2, 'mouth-scale-horiz-incr': .15,
	'mouth-upperlip-volume-decr': .25, 'eyebrows-trans-down': .35, 'neck-scale-horiz-incr': .25, 'forehead-scale-vert-incr': .1 }
info[ 'targets' ] = [ { 'target': k, 'value': v } for k, v in T.items() ] + [ { 'target': f'{ s }-{ n }', 'value': v } for s in 'lr' for n, v in { 'cheek-bones-incr': .5, 'cheek-volume-decr': .35, 'eye-scale-decr': .1, 'eye-height2-decr': .2 }.items() ]
st = HumanService.get_default_deserialization_settings(); st.update( { 'subdiv_levels': 0, 'override_skin_model': 'MAKESKIN', 'override_rig': 'game_engine', 'scale': .1 } )
HumanService.deserialize_from_dict( info, st )
by = lambda k: next( ( o for o in bpy.data.objects if o.type == 'MESH' and k in o.name.lower() ), None )
body = max( ( o for o in bpy.data.objects if o.type == 'MESH' ), key=lambda o: len( o.data.vertices ) )
skin( body, SKIN, rough=.06, lips_on=False ); eyes( by( 'high-poly' ), 'grey' )
for k in ( 'eyebrow', 'eyelash' ): pbr( by( k ), .6, alpha=True, spec=.2, tint=( .8, .4 ) )
pbr( by( 'teeth' ), .2 ); pbr( by( 'tongue' ), .3 )
for o in bpy.data.objects:
	if o.type == 'MESH':
		for p in o.data.polygons: p.use_smooth = True
		m = o.modifiers.new( 'subdiv', 'SUBSURF' ); m.levels = 0; m.render_levels = 2 if o in ( body, by( 'high-poly' ) ) else 1
print( 'KNIGHT', round( max( v.co.z for v in body.data.vertices ), 3 ), [ o.name for o in bpy.data.objects ] )
bpy.ops.wm.save_as_mainfile( filepath=OUT )
