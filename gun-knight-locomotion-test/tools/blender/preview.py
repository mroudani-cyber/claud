# Preview renders for visual audits: front, side, back (and 3/4) of the knight.
#   blender -b build/knight.blend -P tools/blender/preview.py -- out_prefix [action frame]
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[ sys.argv.index( '--' ) + 1: ]
out = argv[ 0 ]
rig = next( o for o in bpy.data.objects if o.type == 'ARMATURE' )
if len( argv ) > 2 and argv[ 1 ] in bpy.data.actions:
	rig.animation_data.action = bpy.data.actions[ argv[ 1 ] ]
	rig.animation_data.action_slot = rig.animation_data.action.slots[ 0 ]
	bpy.context.scene.frame_set( int( argv[ 2 ] ) )
elif rig.animation_data:
	rig.animation_data.action = None
	for pb in rig.pose.bones:
		pb.matrix_basis.identity()
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 48
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 640, 900
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new( 'w' ) if not sc.world else sc.world
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes.get( 'Background' )
bg.inputs[ 1 ].default_value = 0.6
bg.inputs[ 0 ].default_value = ( 0.55, 0.6, 0.68, 1 )
for o in list( bpy.data.objects ):
	if o.type in ( 'LIGHT', 'CAMERA' ):
		bpy.data.objects.remove( o, do_unlink=True )
def light( name, loc, energy, size, color=( 1, 1, 1 ) ):
	d = bpy.data.lights.new( name, 'AREA' )
	d.energy, d.size, d.color = energy, size, color
	o = bpy.data.objects.new( name, d )
	sc.collection.objects.link( o )
	o.location = loc
	o.rotation_euler = ( Vector( ( 0, 0, 1.1 ) ) - Vector( loc ) ).to_track_quat( '-Z', 'Y' ).to_euler()
light( 'key', ( -2.2, -3, 3 ), 900, 2, ( 1, 0.95, 0.88 ) )
light( 'rim', ( 2.5, 2.5, 2.6 ), 700, 1.5, ( 0.8, 0.88, 1 ) )
light( 'fill', ( 3, -2, 1 ), 200, 3 )
if not any( o.name == 'floor_prev' for o in bpy.data.objects ):
	bpy.ops.mesh.primitive_plane_add( size=10 )
	bpy.context.active_object.name = 'floor_prev'
cam = bpy.data.objects.new( 'cam', bpy.data.cameras.new( 'cam' ) )
sc.collection.objects.link( cam )
sc.camera = cam
cam.data.lens = 50
views = { 'front': ( 0, -1 ), 'side': ( 1, 0 ), 'back': ( 0, 1 ), 'q34': ( 0.7, -0.7 ) }
if len( argv ) > 3:
	views = { k: v for k, v in views.items() if k in argv[ 3 ].split( ',' ) }
tgt, dist = Vector( ( 0, 0, 1.0 ) ), 4.6
if len( argv ) > 4:  # close-up: "x,y,z,distance"
	a = [ float( v ) for v in argv[ 4 ].split( ',' ) ]
	tgt, dist = Vector( a[ :3 ] ), a[ 3 ]
for name, ( x, y ) in views.items():
	target = tgt
	cam.location = target + Vector( ( x, y, 0.08 ) ).normalized() * dist
	cam.rotation_euler = ( target - cam.location ).to_track_quat( '-Z', 'Y' ).to_euler()
	sc.render.filepath = f'{out}_{name}.png'
	bpy.ops.render.render( write_still=True )
