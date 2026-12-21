# Films a clip: hair swings on springs from the head and rests on the moving shoulders.
#   blender -b anim.blend -P blender/04_film.py -- outdir clip frames_from frames_to view WxH spp [nojiggle]
import bpy, sys, os, numpy as np
from mathutils import Vector
sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) ); import jig
a = sys.argv[ sys.argv.index( '--' ) + 1: ]; out, clip, f0, f1, view, res, spp = a[ 0 ], a[ 1 ], int( a[ 2 ] ), int( a[ 3 ] ), a[ 4 ], a[ 5 ].split( 'x' ), int( a[ 6 ] ); off = 'nojiggle' in a
s = bpy.context.scene; rig = next( o for o in bpy.data.objects if o.type == 'ARMATURE' ); act = bpy.data.actions[ clip ]
rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[ 0 ]; loop = bool( act[ 'loop' ] ); n = int( act.frame_range[ 1 ] )
if off:
	for c in act.layers[ 0 ].strips[ 0 ].channelbags[ 0 ].fcurves:
		if 'jig_' in c.data_path or ( 'breast' in c.data_path and 'location' in c.data_path ): c.mute = True
npz = [ x for x in a if x.endswith( '.npz' ) ]; cloth = None
if npz:
	Z = np.load( npz[ 0 ] ); cloth = Z[ 'F' ]; old = next( o for o in bpy.data.objects if 'sweater' in o.name ); me = bpy.data.meshes.new( 'sweater_sim' )
	me.from_pydata( cloth[ 0 ].tolist(), [], Z[ 'poly' ].tolist() ); me.uv_layers.new().data.foreach_set( 'uv', Z[ 'uv' ].ravel() ); me.materials.append( old.data.materials[ 0 ] ); me.polygons.foreach_set( 'use_smooth', [ True ] * len( me.polygons ) )
	sob = bpy.data.objects.new( 'sim_top', me ); s.collection.objects.link( sob ); bpy.data.objects.remove( old )
	m = sob.modifiers.new( 't', 'SOLIDIFY' ); m.thickness = .0035; m.offset = 1; m = sob.modifiers.new( 's', 'SUBSURF' ); m.levels = 0; m.render_levels = 1
fr = lambda f: ( f % ( n - 1 ) + 1 ) if loop else min( f + 1, n )
hair = bpy.data.objects[ 'Hair' ]; hc = hair.data; X = np.zeros( len( hc.points ) * 3, np.float32 ); hc.attributes[ 'position' ].data.foreach_get( 'vector', X ); X = X.reshape( -1, 34, 3 ).astype( float )
hair.parent = None; hair.matrix_world.identity()
rest = { b: np.array( rig.data.bones[ b ].matrix_local ) for b in ( 'head', 'spine_03' ) }
vis = { o: o.hide_viewport for o in bpy.data.objects if o.type == 'MESH' }
for o in vis: o.hide_viewport = True
H, C = [], []
for f in range( n ):
	s.frame_set( f + 1 ); H.append( np.array( rig.pose.bones[ 'head' ].matrix ) @ np.linalg.inv( rest[ 'head' ] ) ); C.append( np.array( rig.pose.bones[ 'spine_03' ].matrix ) @ np.linalg.inv( rest[ 'spine_03' ] ) )
for o in vis: o.hide_viewport = vis[ o ]
H, C = np.array( H ), np.array( C ); p = jig.PROF[ 'hair' ]
# twelve lock groups round the head, each with its own length and beat
r = X[ :, 0 ]; tip = X[ :, -1 ]; grp = ( ( np.arctan2( tip[ :, 0 ], tip[ :, 1 ] ) / 6.2832 * 12 ).astype( int ) ) % 12
lag = np.zeros( ( n, 12, 3 ) )
for g in range( 12 ):
	k = grp == g; t = np.append( X[ k, 20 ].mean( 0 ) if k.any() else r.mean( 0 ), 1 ); A = np.einsum( 'nij,j->ni', H, t )[ :, :3 ]
	o = jig.track( A[ :-1 ] if loop else A, 1 / 60, p[ 'hz' ] * ( .85 + .3 * ( g * 7 % 12 ) / 12 ), p[ 'zeta' ], p[ 'max' ], gain=0 if off else p[ 'gain' ], warm=4 if loop else 0 ); lag[ :len( o ), g ] = o
	if loop: lag[ -1, g ] = o[ 0 ]
ss = lambda t: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( t, 0, 1 ) )
T = np.linspace( 0, 1, 34 ); wc = ss( ( 1.44 - X[ :, :, 2 ] ) / .13 )[ :, :, None ]; X1 = np.concatenate( [ X, np.ones( ( *X.shape[ :2 ], 1 ) ) ], 2 )
free = ( ss( ( T - .15 ) / .8 )[ None, :, None ] ) * ( 1 - .45 * wc )
def pose( f ):
	i = fr( f ) - 1; P = ( X1 @ H[ i ].T )[ :, :, :3 ] * ( 1 - wc ) + ( X1 @ C[ i ].T )[ :, :, :3 ] * wc
	if cloth is not None: me.vertices.foreach_set( 'co', cloth[ i % len( cloth ) ].ravel() ); me.update()
	L = lag[ i ][ grp ][ :, None ]; 
	# locks may swing away from the neck and back, not through them
	out_d = ( P - ( C[ i ] @ np.array( ( 0, -.02, 1.36, 1 ) ) )[ :3 ] ) * ( 1, 1, 0 ); out_d /= np.linalg.norm( out_d, axis=2 )[ :, :, None ] + 1e-6
	inn = np.minimum( ( L * out_d ).sum( 2 ), 0 )[ :, :, None ]; P += ( L - out_d * inn * .85 ) * free
	hc.attributes[ 'position' ].data.foreach_set( 'vector', P.astype( np.float32 ).ravel() ); hc.update_tag()
# studio
s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.render.use_persistent_data = True
s.render.resolution_x, s.render.resolution_y = int( res[ 0 ] ), int( res[ 1 ] ); s.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new( 'w' ); s.world = w; w.use_nodes = True; w.node_tree.nodes[ 'Background' ].inputs[ 0 ].default_value = ( .06, .066, .078, 1 )
def light( p, t, e, z, c ):
	l = bpy.data.lights.new( 'l', 'AREA' ); l.energy = e; l.size = z; l.color = c; o = bpy.data.objects.new( 'l', l ); s.collection.objects.link( o ); o.location = p; o.rotation_euler = ( Vector( t ) - Vector( p ) ).to_track_quat( '-Z', 'Y' ).to_euler()
light( ( -2, -2.4, 2.4 ), ( 0, 0, 1.1 ), 130, 1, ( 1, .93, .85 ) ); light( ( 2.6, -1.5, 1.6 ), ( 0, 0, 1 ), 45, 2, ( .8, .9, 1 ) ); light( ( 1.4, 2.2, 2.4 ), ( 0, 0, 1.2 ), 130, .8, ( 1, .95, .9 ) )
bpy.ops.mesh.primitive_plane_add( size=14 ); m = bpy.data.materials.new( 'f' ); m.use_nodes = True; m.node_tree.nodes[ 'Principled BSDF' ].inputs[ 0 ].default_value = ( .13, .13, .14, 1 ); bpy.context.object.data.materials.append( m )
V = { 'q': ( ( -2.3, -3.6, 1.15 ), ( 0, 0, .86 ), 62 ), 'side': ( ( -4.2, 0, 1.05 ), ( 0, 0, .86 ), 62 ), 'bust': ( ( -.9, -1.7, 1.45 ), ( 0, 0, 1.32 ), 62 ), 'back': ( ( 1.7, 3.6, 1.25 ), ( 0, 0, .88 ), 62 ) }[ view ]
cd = bpy.data.cameras.new( 'c' ); cd.lens = V[ 2 ]; cam = bpy.data.objects.new( 'c', cd ); s.collection.objects.link( cam ); cam.location = V[ 0 ]; cam.rotation_euler = ( Vector( V[ 1 ] ) - Vector( V[ 0 ] ) ).to_track_quat( '-Z', 'Y' ).to_euler(); s.camera = cam
os.makedirs( out, exist_ok=True )
for f in range( f0, f1 ):
	pth = os.path.join( out, f'{ f:04d}.png' )
	s.frame_set( fr( f * 2 ) ); pose( f * 2 ); s.render.filepath = pth; bpy.ops.render.render( write_still=True )
