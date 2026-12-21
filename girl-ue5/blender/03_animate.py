# Step 3: motion capture on her skeleton, plus jiggle on flesh and sweater, baked to bones.
#   blender -b in.blend -P blender/03_animate.py -- out.blend walk,run
import bpy, sys, os, numpy as np
from mathutils import Vector, Matrix
argv = sys.argv[ sys.argv.index( '--' ) + 1: ]
OUT, NAMES = argv[ 0 ], argv[ 1 ].split( ',' )
HERE = os.path.dirname( os.path.abspath( __file__ ) )
sys.path[ :0 ] = [ HERE, os.path.join( HERE, '..', '..', 'study-room', 'tools', 'blender' ) ]
import jig, build_character as BC
FPS = 60
scene = bpy.context.scene; scene.render.fps = FPS
rig = next( o for o in bpy.data.objects if o.type == 'ARMATURE' )
meshes = [ o for o in bpy.data.objects if o.type == 'MESH' ]

# ---------------------------------------------------------------- jiggle bones and their skin weights
spec = {}
for n, c in jig.PROF[ 'body' ].items():
	for s in ( 'l', 'r' ) if n.endswith( '_l' ) else ( None, ):
		m = dict( c ); nm = n if s != 'r' else n[ :-1 ] + 'r'
		if s == 'r':
			if c[ 'parent' ].endswith( '_l' ): m[ 'parent' ] = c[ 'parent' ][ :-1 ] + 'r'
			if 'at' in c: m[ 'at' ] = [ - c[ 'at' ][ 0 ], *c[ 'at' ][ 1: ] ]
		spec[ nm ] = m
cl = jig.PROF[ 'cloth' ]
for k in range( cl[ 'panels' ] ):
	a = k / cl[ 'panels' ] * 2 * np.pi
	spec[ f'jig_hem_{ k }' ] = dict( parent=cl[ 'parent' ], at=[ .16 * np.sin( a ), -.12 * np.cos( a ), cl[ 'z' ][ 1 ] ], ang=a, hz=cl[ 'hz' ], zeta=cl[ 'zeta' ], max=cl[ 'max' ], gain=cl[ 'gain' ], hem=True )
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set( mode='EDIT' )
for n, c in spec.items():
	if c.get( 'existing' ): continue
	b = rig.data.edit_bones.new( n ); b.head = c[ 'at' ]; b.tail = Vector( c[ 'at' ] ) + Vector( ( 0, 0, .04 ) ); b.parent = rig.data.edit_bones[ c[ 'parent' ] ]; b.use_deform = True
bpy.ops.object.mode_set( mode='OBJECT' )
ss = lambda t: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( t, 0, 1 ) )
for o in meshes:
	V = np.array( [ v.co for v in o.data.vertices ] ); W = {}
	name = o.name.lower()
	for n, c in spec.items():
		if c.get( 'existing' ): continue
		if c.get( 'hem' ):
			if cl[ 'mesh' ] not in name: continue
			ang = np.arctan2( V[ :, 0 ] / .16, - V[ :, 1 ] / .12 ); d = np.abs( ( ang - c[ 'ang' ] + np.pi ) % ( 2 * np.pi ) - np.pi ) / ( 2 * np.pi / cl[ 'panels' ] )
			arm = np.abs( V[ :, 0 ] ) > .27  # sleeves hang beside the hem in rest pose
			W[ n ] = np.clip( 1 - d, 0, 1 ) * ss( ( cl[ 'z' ][ 0 ] - V[ :, 2 ] ) / ( cl[ 'z' ][ 0 ] - cl[ 'z' ][ 1 ] ) ) * cl[ 'w' ] * ~ arm
		elif not any( k in name for k in ( 'eye', 'teeth', 'tongue', 'nails', 'boots' ) ):
			w = ss( 1 - np.linalg.norm( V - c[ 'at' ], axis=1 ) / c[ 'r' ] ) * c[ 'w' ]
			if c[ 'at' ][ 0 ]: w *= V[ :, 0 ] * np.sign( c[ 'at' ][ 0 ] ) > 0
			# stay on this limb: only where the parent already holds the skin
			g = o.vertex_groups.get( c[ 'parent' ] ); gi = g.index if g else -1
			own = np.array( [ sum( x.weight for x in v.groups if x.group == gi ) for v in o.data.vertices ] )
			W[ n ] = w * np.clip( own * 1.6, 0, 1 )
	if not W: continue
	tot = np.clip( sum( W.values() ), 0, .9 ); raw = sum( W.values() ); bones = { g.index for g in o.vertex_groups if g.name in rig.data.bones }
	gs = { n: o.vertex_groups.new( name=n ) for n in W if W[ n ].max() > .01 }
	for v in o.data.vertices:
		i = v.index
		if tot[ i ] < 1e-3: continue
		for g in v.groups:
			if g.group in bones: g.weight *= 1 - tot[ i ]
		for n, g in gs.items():
			if W[ n ][ i ] > 1e-3: g.add( [ i ], float( W[ n ][ i ] * tot[ i ] / raw[ i ] ), 'REPLACE' )

# ---------------------------------------------------------------- clips
bones, order = BC.rest_info( rig ); order = [ n for n in order if n not in spec ]
for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
rig.animation_data_create()
# relaxed hands: the capture has no fingers, so give them a natural resting curl
CURL = { 'index': ( 16, 24, 14 ), 'middle': ( 22, 30, 18 ), 'ring': ( 27, 34, 20 ), 'pinky': ( 32, 36, 22 ), 'thumb': ( 6, 12, 14 ) }
from mathutils import Quaternion
def hands( quats, m ):
	for s in 'lr':
		H = lambda b: rig.data.bones[ b ].head_local
		across = ( H( f'index_01_{ s }' ) - H( f'pinky_01_{ s }' ) ).normalized(); along = ( H( f'middle_01_{ s }' ) - H( f'hand_{ s }' ) ).normalized()
		palm = across.cross( along ).normalized()
		if palm.dot( H( f'thumb_03_{ s }' ) - H( f'hand_{ s }' ) ) < 0: palm = - palm  # the thumb sits on the palm side
		for f, deg in CURL.items():
			for k, d in enumerate( deg ):
				b = rig.data.bones[ f'{ f }_0{ k + 1 }_{ s }' ]; dr = ( b.tail_local - b.head_local ).normalized()
				ax = dr.cross( palm if f != 'thumb' else palm * .6 - across * .4 ).normalized()
				q = Quaternion( ax, np.radians( d ) )
				if k == 0 and f != 'thumb':  # close the spread toward the middle finger
					md = ( H( f'middle_02_{ s }' ) - H( f'middle_01_{ s }' ) ).normalized(); q = q @ Quaternion().slerp( dr.rotation_difference( md ), .55 )
				L = b.matrix_local.to_quaternion(); quats[ b.name ] = np.tile( np.array( L.inverted() @ q @ L ), ( m, 1 ) )
LOOP = { 'walk': ( .8, 1.5 ), 'run': ( .5, 1. ), 'idle': ( 3.5, 8 ), 'sit_idle': ( 3, 7 ) }
for name in NAMES:
	trial, t0, t1, kind = BC.CLIPS[ name ]
	clip = BC.retarget_clip( rig, { **bones }, order, trial, t0, t1, kind ); loop = kind == 'loop'; speed = 0
	if loop:
		err, i, j = BC.find_loop( clip, *LOOP.get( name, ( 1, 4 ) ) )
		speed = np.linalg.norm( clip[ 'hip' ][ j, :2 ] - clip[ 'hip' ][ i, :2 ] ) / ( ( j - i ) / clip[ 'fps' ] )
		clip = BC.trim( clip, i, j + 1 ); n = len( clip[ 'pelvis' ] ); u = np.linspace( 0, 1, n )
		clip[ 'pelvis' ] = clip[ 'pelvis' ] - u[ :, None ] * ( clip[ 'pelvis' ][ -1 ] - clip[ 'pelvis' ][ 0 ] )
		# spread the pose gap over the last 30% so the seam is invisible
		f = ss( ( u - .7 ) / .3 )[ :, None ]
		for k, q in clip[ 'quats' ].items():
			q0 = q[ 0 ] * np.sign( np.dot( q[ 0 ], q[ -1 ] ) or 1 ); q = q + f * ( q0 - q[ -1 ] ); clip[ 'quats' ][ k ] = q / np.linalg.norm( q, axis=1 )[ :, None ]
	# to 60 fps
	n = len( clip[ 'root' ] ); T = ( n - 1 ) / clip[ 'fps' ]; m = max( 2, round( T * FPS ) + 1 ); src = np.linspace( 0, n - 1, m ); x = np.arange( n )
	rs = lambda A: np.stack( [ np.interp( src, x, A[ :, k ] ) for k in range( A.shape[ 1 ] ) ], 1 )
	clip = { 'quats': { k: rs( v ) for k, v in clip[ 'quats' ].items() }, 'root': rs( clip[ 'root' ] ), 'pelvis': rs( clip[ 'pelvis' ] ) }
	for v in clip[ 'quats' ].values(): v /= np.linalg.norm( v, axis=1 )[ :, None ]
	hands( clip[ 'quats' ], m )
	# forward kinematics of the parents, then the springs on top
	dt = T / ( m - 1 ); PM = { n: [] for n in order }
	for t in range( m ):
		M = {}
		for bn in order:
			b = bones[ bn ]; q = clip[ 'quats' ][ bn ][ t ]
			loc = clip[ { 'Root': 'root', 'pelvis': 'pelvis' }[ bn ] ][ t ] if bn in ( 'Root', 'pelvis' ) else ( 0, 0, 0 )
			from mathutils import Quaternion
			basis = Matrix.Translation( loc ) @ Quaternion( q ).to_matrix().to_4x4()
			rel = ( bones[ b[ 'parent' ] ][ 'L' ].inverted() @ b[ 'L' ] ) if b[ 'parent' ] else b[ 'L' ]
			M[ bn ] = ( M[ b[ 'parent' ] ] @ rel if b[ 'parent' ] else rel ) @ basis; PM[ bn ].append( np.array( M[ bn ] ) )
	PM = { k: np.array( v ) for k, v in PM.items() }; jl = {}
	for bn, c in spec.items():
		L = np.array( rig.data.bones[ bn ].matrix_local ); par = rig.data.bones[ bn ].parent.name; S = PM[ par ] @ np.linalg.inv( np.array( bones[ par ][ 'L' ] ) )
		at = np.array( c[ 'at' ] ) if 'at' in c else np.array( rig.data.bones[ bn ].tail_local )
		A = np.einsum( 'nij,j->ni', S, np.append( at, 1 ) )[ :, :3 ]; R = S[ :, :3, :3 ]
		g = np.array( ( 0, 0, -9.81 ) ); rest = c[ 'gain' ] * ( R @ g * -1 + g ) / ( 2 * np.pi * c[ 'hz' ] ) ** 2
		if c.get( 'hem' ): rest *= .3
		a = A[ :-1 ] if loop else A; o = jig.track( a, dt, c[ 'hz' ], c[ 'zeta' ], c[ 'max' ], gain=c[ 'gain' ], warm=4 if loop else 0, rest=rest[ :len( a ) ] )
		if loop: o = np.concatenate( [ o, o[ :1 ] ] )
		if c.get( 'hem' ):  # the sweater may swing out, never into her
			out_w = R @ np.array( ( np.sin( c[ 'ang' ] ), - np.cos( c[ 'ang' ] ), 0 ) ); d = ( o * out_w ).sum( 1 ); o = o - out_w * np.minimum( d, 0 )[ :, None ] * .85
		jl[ bn ] = np.einsum( 'nji,nj->ni', R @ L[ :3, :3 ], o )  # world -> bone axes
		print( f'JIG { name } { bn }: peak { np.linalg.norm( o, axis=1 ).max() * 1000:.1f} mm of { c[ "max" ] * 1000:.0f}, swing { np.ptp( o[ :, 2 ] ) * 1000:.1f} mm' )
	act, slot = BC.write_action( rig, name, clip, loop ); act[ 'speed' ] = float( speed ); act[ 'loop' ] = loop
	cb = act.layers[ 0 ].strips[ 0 ].channelbag( slot )
	for bn, v in jl.items():
		for k in range( 3 ):
			fc = cb.fcurves.new( f'pose.bones["{ bn }"].location', index=k, group_name=bn ); fc.keyframe_points.add( m )
			fc.keyframe_points.foreach_set( 'co', np.stack( [ np.arange( m ) + 1., v[ :, k ] ], 1 ).ravel() ); fc.update()
	print( 'CLIP', name, m, 'frames', round( T, 2 ), 's', round( float( speed ), 2 ), 'm/s' )
rig.animation_data.action = bpy.data.actions[ NAMES[ 0 ] ]; rig.animation_data.action_slot = rig.animation_data.action.slots[ 0 ]
bpy.ops.wm.save_as_mainfile( filepath=OUT )
