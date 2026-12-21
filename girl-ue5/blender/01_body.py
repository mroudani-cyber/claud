# Step 1: the girl's body, face, skin, eyes and outfit (Blender 5.2 + MPFB2).
#   blender -b -P blender/01_body.py -- out.blend [skin_name]
import bpy, bmesh, sys, os, math, glob
import numpy as np
from mathutils import Vector
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

argv = sys.argv[ sys.argv.index( '--' ) + 1: ]
OUT = argv[ 0 ]
SKIN = argv[ 1 ] if len( argv ) > 1 else 'onlytheghosts_young_eurasian_female'
DATA = os.path.expanduser( '~/.config/blender/5.2/extensions/.user/user_default/mpfb/data' )

for o in list( bpy.data.objects ): bpy.data.objects.remove( o, do_unlink=True )

# ------------------------------------------------------------------ shape: an adult woman, ~27
info = HumanService._create_default_human_info_dict()
info[ 'phenotype' ].update( { 'gender': 0.0, 'age': 0.52, 'muscle': 0.6, 'weight': 0.43, 'height': 0.52, 'proportions': 0.85, 'cupsize': 0.45, 'firmness': 0.85 } )
info[ 'phenotype' ][ 'race' ].update( { 'african': 0.12, 'asian': 0.2, 'caucasian': 0.68 } )
info.update( rig='game_engine_with_breast', eyes='high-poly.mhclo', eyebrows='eyebrow009.mhclo', eyelashes='eyelashes01.mhclo',
	teeth='teeth_base.mhclo', tongue='tongue01.mhclo', skin_material_type='MAKESKIN', eyes_material_type='MAKESKIN' )
info[ 'skin_mhmat' ] = f'{ SKIN }/{ SKIN }.mhmat'
info[ 'clothes' ] = [ 'mindfront_knitted_sweater_01/mindfront_knitted_sweater_01.mhclo',
	'punkduck_female_tight_jeans/punkduck_female_tight_jeans.mhclo', 'punkduck_medieval_boots/punkduck_medieval_boots.mhclo',
	'mindfront_nails_01_short/mindfront_nails_01_short.mhclo' ]
both = lambda n, v: [ { 'target': f'{ s }-{ n }', 'value': v } for s in 'lr' ]
info[ 'targets' ] = [ { 'target': t, 'value': v } for t, v in {
	'head-oval': 0.6, 'head-fat-decr': 0.15, 'chin-width-decr': 0.3, 'chin-jaw-drop-decr': 0.2, 'chin-prominent-incr': 0.12,
	'nose-scale-horiz-decr': 0.25, 'nose-width3-decr': 0.45, 'nose-point-width-decr': 0.3, 'nose-point-up': 0.25, 'nose-scale-vert-decr': 0.1, 'nose-hump-decr': 0.25, 'nose-nostrils-width-decr': 0.2,
	'mouth-upperlip-volume-incr': 0.4, 'mouth-lowerlip-volume-incr': 0.4, 'mouth-cupidsbow-incr': 0.35, 'mouth-angles-up': 0.55, 'mouth-scale-horiz-incr': 0.1,
	'eyebrows-angle-down': 0.1, 'neck-scale-horiz-decr': 0.15, 'stomach-tone-incr': 0.5 }.items() ]
info[ 'targets' ] += both( 'eye-scale-incr', 0.45 ) + both( 'eye-corner2-up', 0.25 ) + both( 'eye-height2-incr', 0.2 ) + both( 'eye-bag-decr', 0.4 ) + both( 'cheek-bones-incr', 0.35 ) + both( 'cheek-inner-decr', 0.15 ) + both( 'cheek-volume-incr', 0.2 )
st = HumanService.get_default_deserialization_settings()
st.update( { 'subdiv_levels': 0, 'override_skin_model': 'MAKESKIN', 'override_rig': 'game_engine_with_breast', 'scale': 0.1 } )
HumanService.deserialize_from_dict( info, st )
by = lambda k: next( ( o for o in bpy.data.objects if o.type == 'MESH' and k in o.name.lower() ), None )
rig = next( o for o in bpy.data.objects if o.type == 'ARMATURE' )
body = max( ( o for o in bpy.data.objects if o.type == 'MESH' ), key=lambda o: len( o.data.vertices ) )
print( 'BODY', body.name, [ o.name for o in bpy.data.objects ], [ m.type + ':' + m.name for m in body.modifiers ] )
for n in ( 'eye-scale-incr', 'head-oval' ): print( 'TARGETS', [ k.name for k in body.data.shape_keys.key_blocks if n[ :6 ] in k.name ] )


sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
from chars import skin, eyes, pbr, fuzz, grain
skin( body, SKIN ); eyes( by( 'high-poly' ) )
pbr( by( 'sweater' ), .92, .6, ( .5, 1.25, ( 1, .93, .82 ) ), .2, fuzz, 1.4 )
pbr( by( 'jeans' ), .82, .15, ( .8, .75 ), .3, None, 1.2 )
pbr( by( 'boots' ), .42, 0, ( .9, .85 ), .5, grain, 1. )
for k, a in ( ( 'eyebrow', True ), ( 'eyelash', True ) ): pbr( by( k ), .6, alpha=a, spec=.2, tint=( 1, .5 ) )
pbr( by( 'teeth' ), .18 ); pbr( by( 'tongue' ), .3 ); pbr( by( 'nails' ), .15, spec=.6 )
# ------------------------------------------------------------------ outfit fit: nothing pokes through
def fit():
	sw, je, bo = by( 'sweater' ), by( 'jeans' ), by( 'boots' )
	def move( o, fn ):
		me = o.data; no = [ v.normal.copy() for v in me.vertices ]
		for v, n in zip( me.vertices, no ): v.co += n * fn( v.co )
	hem = min( v.co.z for v in sw.data.vertices ); top = max( v.co.z for v in bo.data.vertices )
	print( 'FIT hem', hem, 'boot top', top )
	s = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( min( 1, max( 0, ( x - a ) / ( b - a ) ) ) )
	move( sw, lambda c: .003 + .009 * ( 1 - s( hem + .1, hem + .3, c.z ) ) * ( abs( c.x ) < .24 ) )
	move( je, lambda c: -.006 * s( hem - .02, hem + .02, c.z ) - .012 * ( 1 - s( top - .03, top + .05, c.z ) ) )
	bm = bmesh.new(); bm.from_mesh( je.data ); bmesh.ops.delete( bm, geom=[ v for v in bm.verts if v.co.z < top - .05 ], context='VERTS' ); bm.to_mesh( je.data ); bm.free()
fit()
for o in bpy.data.objects:
	if o.type == 'MESH':
		for p in o.data.polygons: p.use_smooth = True
		if not any( m.type == 'SUBSURF' for m in o.modifiers ):
			s = o.modifiers.new( 'subdiv', 'SUBSURF' ); s.levels = 0; s.render_levels = 2 if o in ( body, by( 'sweater' ), by( 'high-poly' ), by( 'boots' ) ) else 1
		print( 'OBJ', o.name, len( o.data.polygons ), [ m.type for m in o.modifiers ] )
bpy.ops.wm.save_as_mainfile( filepath=OUT )
