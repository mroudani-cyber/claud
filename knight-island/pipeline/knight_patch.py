# After knight.py: small holes left in the elbow plates where the arm was cut free from the body are closed with steel.  blender -b -P knight_patch.py
import sys, os; sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
from charlib import *
bpy.ops.wm.open_mainfile( filepath=HOME + '/knight-island/pipeline/build/knight.blend' ); rig = bpy.data.objects[ 'rig' ]; o = bpy.data.objects[ 'shell' ]; H = lambda b: rig.matrix_world @ rig.data.bones[ b ].head_local
bm = bmesh.new(); bm.from_mesh( o.data ); uv = bm.loops.layers.uv.active; dl = bm.verts.layers.deform.active; el = [ H( 'lowerarm_l' ), H( 'lowerarm_r' ) ]
up = lambda v: v.co.z > .95 and v.co.z < 1.56 and ( v.co - ( rig.matrix_world @ rig.data.bones[ 'head' ].head_local ) ).length > .10
cut = 0
for it in range( 14 ):  # ragged tongues along the cut edges go: whatever hangs on by one side, and scraps
	ears = [ f for f in bm.faces if all( up( v ) for v in f.verts ) and sum( len( e.link_faces ) == 1 for e in f.edges ) >= 2 ]; cut += len( ears )
	if not ears: break
	bmesh.ops.delete( bm, geom=ears, context='FACES' )
bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' )
for it in range( 10 ):  # then the rim is drawn smooth
	mv = {}
	for v in bm.verts:
		if not up( v ): continue
		q = [ e.other_vert( v ) for e in v.link_edges if len( e.link_faces ) == 1 ]
		if len( q ) == 2: mv[ v ] = v.co.lerp( ( q[ 0 ].co + q[ 1 ].co ) / 2, .55 )
	for v, c in mv.items(): v.co = c
print( 'EARS', cut, 'RIM', len( mv ) )
near = lambda v: min( ( v.co - e ).length for e in el ) < .135; E = { e for e in bm.edges if len( e.link_faces ) == 1 and near( e.verts[ 0 ] ) and near( e.verts[ 1 ] ) }; seen, closed, tot = set(), 0, 0
for e0 in list( E ):
	if e0 in seen: continue
	st, comp = [ e0 ], []; seen.add( e0 )
	while st:
		e = st.pop(); comp.append( e )
		for v in e.verts:
			for f in v.link_edges:
				if f in E and f not in seen: seen.add( f ); st.append( f )
	n = {}
	for e in comp:
		for v in e.verts: n[ v ] = n.get( v, 0 ) + 1
	per = sum( e.calc_length() for e in comp ); tot += 1
	if any( k % 2 for k in n.values() ) or per > .42: print( 'left', len( comp ), round( per, 3 ), sum( k % 2 for k in n.values() ) ); continue
	r = bmesh.ops.holes_fill( bm, edges=comp, sides=0 ); fs = r[ 'faces' ]
	if not fs: r = bmesh.ops.triangle_fill( bm, edges=comp, use_beauty=True ); fs = [ g for g in r[ 'geom' ] if isinstance( g, bmesh.types.BMFace ) ]
	T = bmesh.ops.triangulate( bm, faces=fs )[ 'faces' ]; closed += 1
	for f in T:
		f.smooth = True; f.material_index = next( iter( comp ) ).link_faces[ 0 ].material_index; src = None
		for l in f.loops:
			for g in l.vert.link_loops:
				if g.face not in T and src is None: src = g[ uv ].uv.copy()
		for l in f.loops: l[ uv ].uv = src or l[ uv ].uv
		# face the way the plate around it faces
		q = [ g.normal for v in f.verts for g in v.link_faces if g not in T ]; m = sum( q, Vector() )
		if m.length and f.normal.dot( m ) < 0: f.normal_flip()
print( 'HOLES', tot, 'closed', closed ); bm.to_mesh( o.data ); bm.free(); parts = [ q for q in bpy.data.objects if q.type == 'MESH' and q.parent == rig or q.type == 'MESH' and any( m.type == 'ARMATURE' for m in q.modifiers ) ]; print( [ p.name for p in parts ] )
export( 'knight.glb', [ rig ] + parts )
