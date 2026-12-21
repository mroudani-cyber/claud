# Step 3b: the sweater as real cloth. Loose knit, hung from the collar, colliding with
# her body and jeans; simulated through a clip and saved as one mesh per frame.
#   blender -b anim.blend -P blender/03b_cloth.py -- out.npz clip
import bpy, bmesh, sys, time, numpy as np
from mathutils import Matrix
out, clip = sys.argv[ sys.argv.index( '--' ) + 1: ][ :2 ]; LV = int( sys.argv[ -1 ] )
s = bpy.context.scene; s.render.fps = 60
rig = next( o for o in bpy.data.objects if o.type == 'ARMATURE' ); act = bpy.data.actions[ clip ]
rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[ 0 ]; loop = bool( act[ 'loop' ] ); n = int( act.frame_range[ 1 ] )
sw = next( o for o in bpy.data.objects if 'sweater' in o.name ); body = bpy.data.objects[ 'Human' ]; je = next( o for o in bpy.data.objects if 'jeans' in o.name )
for o in bpy.data.objects:
	if o is not rig: o.hide_viewport = True
B = []
for f in range( 1, n + 1 ): s.frame_set( f ); B.append( { b.name: b.matrix_basis.copy() for b in rig.pose.bones } )
rig.animation_data.action = None
PRE, SETTLE = 45, 30
LAPS = 2 if n > 120 else 3  # long loops have settled by the first lap
total = PRE + SETTLE + ( LAPS * ( n - 1 ) if loop else n )
def basis( f ):
	if f < PRE: u = f / PRE; u = u * u * ( 3 - 2 * u ); return { k: Matrix.Identity( 4 ).lerp( m, u ) for k, m in B[ 0 ].items() }
	f -= PRE + SETTLE
	return B[ 0 ] if f < 0 else B[ f % ( n - 1 ) ] if loop else B[ min( f, n - 1 ) ]
def pose( sc, *_ ):
	for k, m in basis( sc.frame_current - 1 ).items(): rig.pose.bones[ k ].matrix_basis = m
bpy.app.handlers.frame_change_pre.append( pose )

# ---------------------------------------------------------------- what the cloth lies on: body with a smooth, supported chest, and the jeans
bc = body.copy(); bc.data = body.data.copy(); bc.name = 'collider'; s.collection.objects.link( bc ); bc.hide_viewport = False
if bc.data.shape_keys: 
	bpy.context.view_layer.objects.active = bc; bc.shape_key_add( from_mix=True ); bc.active_shape_key_index = len( bc.data.shape_keys.key_blocks ) - 1
	co = np.zeros( len( bc.data.vertices ) * 3 ); bc.data.shape_keys.key_blocks[ -1 ].data.foreach_get( 'co', co ); bc.shape_key_clear(); bc.data.vertices.foreach_set( 'co', co )
for m in list( bc.modifiers ):
	if m.type not in ( 'ARMATURE', ) and 'helper' not in m.name.lower(): bc.modifiers.remove( m )
# only what a sweater can touch: no head, hands, helpers or legs below mid-thigh
def crop( o, lo, hi ):
	bm = bmesh.new(); bm.from_mesh( o.data ); d = bm.verts.layers.deform.verify(); bad = [ v for v in bm.verts if not lo < v.co.z < hi or ( abs( v.co.x ) > .43 ) ]
	if o is bc: g = o.vertex_groups[ 'body' ].index; bad = list( { *bad, *[ v for v in bm.verts if g not in v[ d ] ] } )
	bmesh.ops.delete( bm, geom=bad, context='VERTS' ); bm.to_mesh( o.data ); bm.free(); print( 'collider', o.name, len( o.data.vertices ) )
crop( bc, .84, 1.36 ); je.data = je.data.copy(); crop( je, .6, 1.1 )
for m in list( bc.modifiers ):
	if m.type == 'MASK': bc.modifiers.remove( m )
ch = bc.vertex_groups.new( name='chest' ); gi = { bc.vertex_groups[ g ].index for g in ( 'breast_l', 'breast_r' ) }
for v in bc.data.vertices:
	w = sum( g.weight for g in v.groups if g.group in gi )
	if w > .02: ch.add( [ v.index ], min( 1, w * 2 ), 'REPLACE' )
m = bc.modifiers.new( 'bra', 'SMOOTH' ); m.vertex_group = 'chest'; m.factor = .5; m.iterations = 14
je.hide_viewport = False
for o in ( bc, je ):
	for m in list( o.modifiers ):
		if m.type == 'SUBSURF': o.modifiers.remove( m )
	o.modifiers.new( 'col', 'COLLISION' ); o.collision.thickness_outer = .004; o.collision.thickness_inner = .02; o.collision.cloth_friction = 12; o.collision.use_culling = False

# ---------------------------------------------------------------- the garment
sw.hide_viewport = False
for m in list( sw.modifiers ):
	if m.type == 'SUBSURF': sw.modifiers.remove( m )
bpy.context.view_layer.objects.active = sw
if sw.data.shape_keys: sw.shape_key_clear()
bpy.ops.object.select_all( action='DESELECT' ); sw.select_set( True )
m = sw.modifiers.new( 'sub', 'SUBSURF' ); m.levels = LV
while sw.modifiers[ 0 ] != m: bpy.ops.object.modifier_move_up( modifier=m.name )
bpy.ops.object.modifier_apply( modifier=m.name )
V = np.array( [ v.co for v in sw.data.vertices ] ); pin = sw.vertex_groups.new( name='pin' )
wr = np.array( rig.data.bones[ 'hand_l' ].head_local ); el = np.array( rig.data.bones[ 'lowerarm_l' ].head_local )
ax = ( wr - el ) / np.linalg.norm( wr - el ); A = np.abs( V[ :, 0 ] ); Q = np.stack( [ A, V[ :, 1 ], V[ :, 2 ] ], 1 ); along = ( Q - wr ) @ ax
r = np.hypot( V[ :, 0 ], V[ :, 1 ] ); w = np.clip( ( V[ :, 2 ] - 1.315 ) / .03, 0, 1 ) * ( A < .09 )
w = np.maximum( w, np.where( A > .3, np.clip( ( along + .045 ) / .02, 0, 1 ), 0 ) )  # elastic cuffs
for i in np.where( w > 0 )[ 0 ]: pin.add( [ int( i ) ], float( w[ i ] ), 'REPLACE' )
print( 'CLOTH', len( V ), 'verts, pinned', int( ( w > .5 ).sum() ), 'frames', total )
c = sw.modifiers.new( 'cloth', 'CLOTH' ); k = c.settings; k.vertex_group_mass = 'pin'
k.quality = 7; k.mass = .22; k.air_damping = 2; k.tension_stiffness = k.compression_stiffness = 14; k.shear_stiffness = 4; k.bending_stiffness = .35
k.tension_damping = k.compression_damping = 8; k.shear_damping = 6; k.bending_damping = .6
k.shrink_min = k.shrink_max = -.055  # cut 5% bigger than her: that slack is what makes the folds
c.collision_settings.collision_quality = 4; c.collision_settings.distance_min = .003; c.collision_settings.use_self_collision = False
c.point_cache.frame_start = 1; c.point_cache.frame_end = total + 2; s.frame_start = 1; s.frame_end = total + 2
keep = range( PRE + SETTLE + ( ( LAPS - 2 ) * ( n - 1 ) if loop else 0 ), total ); F = []; t = time.time()
for f in range( total ):
	s.frame_set( f + 1 )
	if f % 20 == 0: print( 'CLOTH f', f, round( time.time() - t, 1 ), flush=True )
	if f in keep or f == PRE + SETTLE - 1:
		e = sw.evaluated_get( bpy.context.evaluated_depsgraph_get() ); a = np.zeros( len( e.data.vertices ) * 3, np.float32 ); e.data.vertices.foreach_get( 'co', a ); a = a.reshape( -1, 3 )
		if f in keep: F.append( a )
F = np.array( F )
if loop:  # two laps kept: blend the end of one into the start of the next, so the seam closes
	L = n - 1; a, b = F[ :L ], F[ L:2 * L ]; u = ( np.arange( L ) / L )[ :, None, None ]; u = u * u * ( 3 - 2 * u ); gap = np.linalg.norm( b[ 0 ] - a[ 0 ], axis=1 ); F = b * ( 1 - u ) + a * u
	print( 'LOOP gap before blend, mm: mean', round( gap.mean() * 1000, 1 ), 'max', round( gap.max() * 1000, 1 ) )
st = np.linalg.norm( np.diff( F, axis=0 ), axis=2 ); print( 'CLOTH done', F.shape, round( time.time() - t ), 's; fastest point', round( float( st.max() * 60 ), 2 ), 'm/s; finite', np.isfinite( F ).all() )
poly = np.array( [ list( p.vertices ) for p in sw.data.polygons ] ); uv = np.array( [ l.uv for l in sw.data.uv_layers[ 0 ].data ] )
np.savez( out, F=F.astype( np.float32 ), poly=poly, uv=uv )
