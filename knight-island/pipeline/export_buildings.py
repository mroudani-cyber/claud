# Runs the island builder for one place and keeps what people built there, as light game meshes.
#   blender -b -P export_buildings.py -- temple|cottage|camp|beach
import bpy, sys, os, json, numpy as np, traceback
HERE = os.path.dirname( os.path.abspath( __file__ ) ); I = os.path.abspath( HERE + '/../../island/blender' ); view = sys.argv[ -1 ]; sys.path.insert( 0, I ); sys.argv = [ 'x', '--', view, '/tmp/x.png', '64x36', '0' ]
src = open( I + '/build_island.py' ).read().split( '# ================================================ sky, camera, render' )[ 0 ]
# skip the scatter: the game grows its own plants
a, b = src.index( '# ================================================ rocks' ), src.index( '# ================================================ lilies on the lake' ); keep = [ l for l in src[ a:b ].splitlines() if 'E.garden(' in l or 'E.camp(' in l ]
mid = "dwf = lambda x, y: samp( Z[ 'dw' ], x, y )\nfar_view = False\n" + ( "p_ = None\nE.garden( CX, CY, w_, wood )\n" if view == 'cottage' else "E.camp( 30, -150, wood )\n" if view == 'camp' else '' )
src = src[ :a ] + mid + src[ b: ]; g = { '__file__': I + '/build_island.py', '__name__': 'x' }
try: exec( compile( src, 'build_island.py', 'exec' ), g )
except Exception: traceback.print_exc()
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); skip = ( 'land', 'sea', 'river' ); out = []; inst = {}
for it in dg.object_instances:  # real geometry for single things, counted placements for repeated ones
	o = it.object
	if o.type != 'MESH' or any( o.name.startswith( s ) for s in skip ): continue
	key = o.data.name + '|' + ','.join( m.name if m else '-' for m in o.data.materials ); inst.setdefault( ( it.parent.name if it.is_instance and it.parent else o.name, key ), [] ).append( ( o.name, [ list( r ) for r in it.matrix_world ] ) )
for k, v in inst.items(): print( '##', view, k[ 0 ], '|', k[ 1 ][ :70 ], len( v ), sum( len( p.vertices ) - 2 for p in bpy.data.objects[ v[ 0 ][ 0 ] ].data.polygons ) if v[ 0 ][ 0 ] in bpy.data.objects else '?' )
bpy.ops.wm.save_as_mainfile( filepath=HERE + f'/build/b_{ view }.blend' )
