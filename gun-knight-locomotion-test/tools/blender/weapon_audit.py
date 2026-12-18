# Blueprint audit renders for the weapons: assembled, exploded and articulated.
#   blender -b --factory-startup -P tools/blender/weapon_audit.py -- out_prefix
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname( os.path.abspath( __file__ ) )
sys.path.insert( 0, HERE )
import build_knight as BK  # noqa: E402  (its main() does not run on import)
import weapons as WP  # noqa: E402

out = sys.argv[ sys.argv.index( '--' ) + 1 ]
for o in list( bpy.data.objects ):
	bpy.data.objects.remove( o, do_unlink=True )
sc = bpy.context.scene
mats = BK.materials()
meta = WP.build_all( mats, sc.collection )

sc.render.engine = 'CYCLES'
sc.cycles.samples = 40
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
sc.world = sc.world or bpy.data.worlds.new( 'w' )
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes[ 'Background' ]
bg.inputs[ 0 ].default_value = ( 0.6, 0.63, 0.68, 1 )
bg.inputs[ 1 ].default_value = 0.9
cam = bpy.data.objects.new( 'cam', bpy.data.cameras.new( 'cam' ) )
sc.collection.objects.link( cam )
sc.camera = cam
key = bpy.data.objects.new( 'key', bpy.data.lights.new( 'key', 'AREA' ) )
key.data.energy, key.data.size = 160, 1.5
sc.collection.objects.link( key )


def nodes_of( name ):
	root = bpy.data.objects[ meta[ name ][ 'root' ] ]
	return root, [ bpy.data.objects[ p[ 'node' ] ] for p in meta[ name ][ 'parts' ] ]


def bbox( obs ):
	pts = [ o.matrix_world @ Vector( c ) for o in obs if o.type == 'MESH' for c in o.bound_box ]
	lo = Vector( ( min( p.x for p in pts ), min( p.y for p in pts ), min( p.z for p in pts ) ) )
	hi = Vector( ( max( p.x for p in pts ), max( p.y for p in pts ), max( p.z for p in pts ) ) )
	return lo, hi


def shoot( name, view, tag, res=( 1280, 640 ) ):
	root, parts = nodes_of( name )
	for k in meta:
		r, ps = nodes_of( k )
		for o in ps:
			o.hide_render = k != name
	bpy.context.view_layer.update()
	lo, hi = bbox( parts )
	c = ( lo + hi ) / 2
	size = ( hi - lo ).length
	d = Vector( view ).normalized()
	cam.location = c + d * size * 1.55
	cam.rotation_euler = ( c - cam.location ).to_track_quat( '-Z', 'Y' ).to_euler()
	cam.data.lens = 50
	key.location = c + Vector( ( d.x * 0.6 - 0.5, d.y * 0.6 - 0.6, 1.2 ) ) * size
	key.rotation_euler = ( c - key.location ).to_track_quat( '-Z', 'Y' ).to_euler()
	key.data.energy = 220 * size * size
	sc.render.resolution_x, sc.render.resolution_y = res
	sc.render.filepath = f'{out}_{name}_{tag}.png'
	bpy.ops.render.render( write_still=True )


def explode( name, k ):
	root, parts = nodes_of( name )
	bpy.context.view_layer.update()
	lo, hi = bbox( parts )
	c = ( lo + hi ) / 2
	n = len( parts )
	for i, o in enumerate( parts ):
		if o.parent != root:
			continue
		pl, ph = bbox( [ o ] )
		pc = ( pl + ph ) / 2
		off = ( pc - c )
		off.y *= 0.25  # spread mostly sideways and up, keep the length readable
		o.location += off * k + Vector( ( ( i % 2 ) * 2 - 1, 0, 0 ) ) * 0.0 + Vector( ( 0, 0, ( i - n / 2 ) * 0.012 * k ) )


def articulate( name, amount ):
	for p in meta[ name ][ 'parts' ]:
		mv = p.get( 'moves' )
		if not mv:
			continue
		o = bpy.data.objects[ p[ 'node' ] ]
		ax = Vector( mv[ 'axis' ] ).normalized()
		bax = Vector( ( ax.x, - ax.z, ax.y ) )  # weapon frame (x, up, fwd) -> Blender
		if mv[ 'type' ] == 'slide':
			o[ 'rest' ] = o.get( 'rest', list( o.location ) )
			o.location = Vector( o[ 'rest' ] ) + bax * mv[ 'travel' ] * amount
		else:
			o.rotation_mode = 'AXIS_ANGLE'
			o.rotation_axis_angle = ( mv[ 'angle' ] * amount, *bax )


side = ( 1, 0, 0.18 )
views = { 'shotgun': side, 'revolver': side, 'sword': ( 0.12, 0.0, 1 ), 'shield': ( 0.55, - 1, 0.25 ) }
back = { 'shield': ( - 0.6, 1, 0.2 ) }
for name in meta:
	shoot( name, views[ name ], 'assembled', ( 1280, 640 ) if name != 'shield' else ( 800, 900 ) )
	if name in back:
		shoot( name, back[ name ], 'inside', ( 800, 900 ) )
	articulate( name, 1.0 )
	shoot( name, views[ name ], 'articulated', ( 1280, 640 ) if name != 'shield' else ( 800, 900 ) )
	articulate( name, 0.0 )
	explode( name, 1.2 )
	shoot( name, views[ name ], 'exploded', ( 1280, 900 ) )
print( 'parts', { k: len( v[ 'parts' ] ) for k, v in meta.items() } )
