# Builders for the island: scanned assets, instancing, stone, water, foliage shaders.
import bpy, bmesh, os, math, numpy as np
from mathutils import Vector, Matrix, noise
H = os.path.abspath( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..' ) ); RAW = H + '/raw'
Z = np.load( H + '/build/terrain.npz' ); h = Z[ 'h' ].astype( float ); W = Z[ 'W' ]; SIZE = float( Z[ 'size' ] ); N = h.shape[ 0 ]; CELL = SIZE / ( N - 1 ); rng = np.random.default_rng( 5 )
def samp( A, x, y ):
	u = np.clip( ( np.asarray( x ) + SIZE / 2 ) / CELL, 0, N - 1.001 ); v = np.clip( ( np.asarray( y ) + SIZE / 2 ) / CELL, 0, N - 1.001 ); i = u.astype( int ); j = v.astype( int ); a = u - i; b = v - j
	return A[ j, i ] * ( 1 - a ) * ( 1 - b ) + A[ j, i + 1 ] * a * ( 1 - b ) + A[ j + 1, i ] * ( 1 - a ) * b + A[ j + 1, i + 1 ] * a * b
ground = lambda x, y: samp( h, x, y ); mask = lambda k, x, y: samp( Z[ 'm_' + k ], x, y )
scene = bpy.context.scene
def link( name, me, col=None ): o = bpy.data.objects.new( name, me ); ( col or scene.collection ).objects.link( o ); return o
def mesh( name, V, F, mat=None, smooth=True, attrs={} ):
	me = bpy.data.meshes.new( name ); V = np.asarray( V, np.float32 ); F = np.asarray( F, np.int32 ); me.vertices.add( len( V ) ); me.vertices.foreach_set( 'co', V.ravel() ); k = F.shape[ 1 ]
	me.loops.add( F.size ); me.loops.foreach_set( 'vertex_index', F.ravel() ); me.polygons.add( len( F ) ); me.polygons.foreach_set( 'loop_start', np.arange( len( F ) ) * k )
	for n, a in attrs.items(): me.attributes.new( n, 'FLOAT', 'POINT' ).data.foreach_set( 'value', np.asarray( a, np.float32 ).ravel() )
	me.update( calc_edges=True ); me.polygons.foreach_set( 'use_smooth', np.full( len( F ), smooth ) )
	if mat: me.materials.append( mat )
	return link( name, me )
# ------------------------------------------------ shaders
def mat( name ): m = bpy.data.materials.new( name ); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new( 'ShaderNodeOutputMaterial' ); return m, nt, o
def nd( nt, t, **k ):
	n = nt.nodes.new( 'ShaderNode' + t )
	for a, v in k.items(): setattr( n, a, v )
	return n
def val( nt, sock, v ):
	( nt.links.new( v, sock ) if isinstance( v, bpy.types.NodeSocket ) else setattr( sock, 'default_value', v ) )
def math_( nt, op, a, b=0. , c=None ): n = nd( nt, 'Math', operation=op ); val( nt, n.inputs[ 0 ], a ); val( nt, n.inputs[ 1 ], b ); ( c is not None ) and val( nt, n.inputs[ 2 ], c ); return n.outputs[ 0 ]
def rmp( nt, x, a, b, lo=0., hi=1. ): n = nd( nt, 'MapRange' ); [ val( nt, n.inputs[ i ], v ) for i, v in enumerate( ( x, a, b, lo, hi ) ) ]; return n.outputs[ 0 ]
def mixc( nt, f, a, b, mode='MIX' ): n = nd( nt, 'Mix', data_type='RGBA', blend_type=mode ); val( nt, n.inputs[ 0 ], f ); val( nt, n.inputs[ 6 ], a ); val( nt, n.inputs[ 7 ], b ); return n.outputs[ 2 ]
def mixf( nt, f, a, b ): n = nd( nt, 'Mix' ); val( nt, n.inputs[ 0 ], f ); val( nt, n.inputs[ 2 ], a ); val( nt, n.inputs[ 3 ], b ); return n.outputs[ 0 ]
def attr( nt, n ): return nd( nt, 'Attribute', attribute_name=n ).outputs[ 'Fac' ]
def noi( nt, scale, vec=None, det=4 ): n = nd( nt, 'TexNoise' ); n.inputs[ 'Scale' ].default_value = scale; n.inputs[ 'Detail' ].default_value = det; vec and nt.links.new( vec, n.inputs[ 'Vector' ] ); return n.outputs[ 0 ]
def scan( nt, name, size, coord='Object', box=.25 ):
	"""a scanned surface, `size` metres per tile, box-projected: colour, roughness, height"""
	c = nd( nt, 'TexCoord' ).outputs[ coord ] if isinstance( coord, str ) else coord; mp = nd( nt, 'Mapping' ); nt.links.new( c, mp.inputs[ 0 ] ); mp.inputs[ 3 ].default_value = ( 1 / size, ) * 3; r = []
	for k in ( 'diff', 'rough', 'disp' ):
		i = nd( nt, 'TexImage', projection='BOX', projection_blend=box ); i.image = bpy.data.images.load( f'{ RAW }/tex/{ name }_{ k }.jpg', check_existing=True ); k != 'diff' and setattr( i.image.colorspace_settings, 'name', 'Non-Color' ); nt.links.new( mp.outputs[ 0 ], i.inputs[ 0 ] ); r.append( i.outputs[ 0 ] )
	return r
def finish( nt, out, col, rough, height=None, dist=.05, spec=.4, extra=None ):
	b = nd( nt, 'BsdfPrincipled' ); val( nt, b.inputs[ 'Base Color' ], col ); val( nt, b.inputs[ 'Roughness' ], rough ); b.inputs[ 'Specular IOR Level' ].default_value = spec
	if height is not None: bp = nd( nt, 'Bump' ); bp.inputs[ 'Distance' ].default_value = dist; val( nt, bp.inputs[ 'Height' ], height ); nt.links.new( bp.outputs[ 0 ], b.inputs[ 'Normal' ] )
	for k, v in ( extra or {} ).items(): val( nt, b.inputs[ k ], v )
	nt.links.new( b.outputs[ 0 ], out.inputs[ 0 ] ); return b
def scan_mat( name, tex, size, dist=.04, tint=None, moss=0. ):
	m, nt, o = mat( name ); c, r, d = scan( nt, tex, size )
	if tint: c = mixc( nt, 1., c, ( *tint, 1 ), 'MULTIPLY' )
	if moss:  # moss settles where rain does: on top, and in patches
		g = nd( nt, 'NewGeometry' ); sx = nd( nt, 'SeparateXYZ' ); nt.links.new( g.outputs[ 'Normal' ], sx.inputs[ 0 ] ); P = g.outputs[ 'Position' ]
		k = math_( nt, 'ADD', math_( nt, 'MULTIPLY', sx.outputs[ 2 ], .55 ), noi( nt, .9, P, 6 ) ); k = rmp( nt, k, 1.02 - moss * .5, 1.28 - moss * .5 )
		gc, gr, gd = scan( nt, 'leafy_grass', 1.6 ); c = mixc( nt, k, c, mixc( nt, 1., gc, ( .75, .8, .45, 1 ), 'MULTIPLY' ) ); r = mixf( nt, k, r, .95 ); d = math_( nt, 'ADD', d, math_( nt, 'MULTIPLY', k, gd ) )
		st = rmp( nt, noi( nt, .5, P, 5 ), .35, .7, .72, 1.08 ); c = mixc( nt, 1., c, nd_rgb( nt, st ), 'MULTIPLY' )
	finish( nt, o, c, r, d, dist ); return m
def nd_rgb( nt, v ): n = nd( nt, 'CombineColor' ); [ nt.links.new( v, n.inputs[ i ] ) for i in range( 3 ) ]; return n.outputs[ 0 ]
def leaf_mat( name, col, var=.25, trans=.35, rough=.45 ):
	m, nt, o = mat( name ); r = nd( nt, 'ObjectInfo' ).outputs[ 'Random' ]; c = nd( nt, 'HueSaturation' ); c.inputs[ 'Color' ].default_value = ( *col, 1 ); val( nt, c.inputs[ 'Value' ], rmp( nt, r, 0, 1, 1 - var * 1.6, 1 + var * 1.6 ) ); val( nt, c.inputs[ 'Hue' ], rmp( nt, r, 0, 1, .5 - var * .08, .5 + var * .05 ) )
	b = finish( nt, o, c.outputs[ 0 ], rough ); t = nd( nt, 'BsdfTranslucent' ); nt.links.new( c.outputs[ 0 ], t.inputs[ 0 ] ); x = nd( nt, 'MixShader' ); x.inputs[ 0 ].default_value = trans; nt.links.new( b.outputs[ 0 ], x.inputs[ 1 ] ); nt.links.new( t.outputs[ 0 ], x.inputs[ 2 ] ); nt.links.new( x.outputs[ 0 ], o.inputs[ 0 ] ); return m
def water_mat( name, waves, deep, shallow, clear, foam_w=.4 ):
	"""Fresnel mirror over a body that darkens with depth; foam at the edge and where it falls steeply"""
	m, nt, o = mat( name ); P = nd( nt, 'NewGeometry' ).outputs[ 'Position' ]; dep = attr( nt, 'depth' ); st = attr( nt, 'steep' ); hh = 0.
	for sc, am, stretch in waves:
		mp = nd( nt, 'Mapping' ); nt.links.new( P, mp.inputs[ 0 ] ); mp.inputs[ 3 ].default_value = ( 1, stretch, 1 ); mp.inputs[ 2 ].default_value = ( 0, 0, .6 ); hh = math_( nt, 'ADD', hh, math_( nt, 'MULTIPLY', noi( nt, sc, mp.outputs[ 0 ], 3 ), am ) )
	bp = nd( nt, 'Bump' ); bp.inputs[ 'Distance' ].default_value = 1; nt.links.new( hh, bp.inputs[ 'Height' ] ); nrm = bp.outputs[ 0 ]
	gl = nd( nt, 'BsdfAnisotropic' ); gl.inputs[ 'Roughness' ].default_value = .03; nt.links.new( nrm, gl.inputs[ 'Normal' ] ); fr = nd( nt, 'Fresnel' ); fr.inputs[ 0 ].default_value = 1.33; nt.links.new( nrm, fr.inputs[ 'Normal' ] )
	k = math_( nt, 'SUBTRACT', 1., math_( nt, 'POWER', 2.718, math_( nt, 'MULTIPLY', dep, -1 / clear ) ) ); body = nd( nt, 'BsdfDiffuse' ); nt.links.new( mixc( nt, k, ( *shallow, 1 ), ( *deep, 1 ) ), body.inputs[ 0 ] ); tr = nd( nt, 'BsdfTransparent' ); tr.inputs[ 0 ].default_value = ( .86, .95, .93, 1 )
	a = nd( nt, 'MixShader' ); nt.links.new( k, a.inputs[ 0 ] ); nt.links.new( tr.outputs[ 0 ], a.inputs[ 1 ] ); nt.links.new( body.outputs[ 0 ], a.inputs[ 2 ] )
	b = nd( nt, 'MixShader' ); nt.links.new( fr.outputs[ 0 ], b.inputs[ 0 ] ); nt.links.new( a.outputs[ 0 ], b.inputs[ 1 ] ); nt.links.new( gl.outputs[ 0 ], b.inputs[ 2 ] )
	n1 = noi( nt, .7, P, 8 ); n2 = noi( nt, 4., P, 6 ); f = math_( nt, 'MULTIPLY', rmp( nt, math_( nt, 'ADD', dep, math_( nt, 'MULTIPLY', n1, foam_w ) ), foam_w * .55, foam_w * .85, 1, 0 ), rmp( nt, n2, .42, .6 ) ); mp = nd( nt, 'Mapping' ); nt.links.new( P, mp.inputs[ 0 ] ); mp.inputs[ 3 ].default_value = ( 1, 1, .10 ); n3 = noi( nt, 3.2, mp.outputs[ 0 ], 7 ); f = math_( nt, 'MAXIMUM', f, math_( nt, 'MULTIPLY', rmp( nt, st, .12, .7 ), rmp( nt, n3, .40, .66 ) ) )
	fo = nd( nt, 'BsdfDiffuse' ); fo.inputs[ 0 ].default_value = ( .86, .9, .9, 1 ); c = nd( nt, 'MixShader' ); nt.links.new( f, c.inputs[ 0 ] ); nt.links.new( b.outputs[ 0 ], c.inputs[ 1 ] ); nt.links.new( fo.outputs[ 0 ], c.inputs[ 2 ] ); nt.links.new( c.outputs[ 0 ], o.inputs[ 0 ] ); return m
# ------------------------------------------------ scanned models and instancing
_hid = None
def asset( model, names, tag ):
	"""append objects, keep them in a hidden collection for instancing"""
	p = f'{ RAW }/models/{ model }/{ model }.blend'
	with bpy.data.libraries.load( p, link=False ) as ( a, b ): b.objects = [ n for n in a.objects if n in names ]
	c = bpy.data.collections.new( tag ); got = [ o for o in b.objects if o ]; assert len( got ) == len( names ), ( model, names, [ o.name for o in got ] )
	for i, o in enumerate( sorted( got, key=lambda o: names.index( o.name.split( '.' )[ 0 ] ) ) ):
		o.name = f'{ tag }_{ i:02d}'; o.parent = None; o.location = ( 0, 0, 0 ); c.objects.link( o )
		for m in list( o.modifiers ):
			if m.type == 'NODES' or m.type == 'PARTICLE_SYSTEM': o.modifiers.remove( m )
	return c
def own( objs, tag ):
	c = bpy.data.collections.new( tag )
	for i, o in enumerate( objs ):
		for k in list( o.users_collection ): k.objects.unlink( o )
		o.name = f'{ tag }_{ i:02d}'; c.objects.link( o )
	return c
TOTAL = {}
def instance( name, col, P, scale, rot=None, idx=None ):
	n = len( P )
	if not n: return
	TOTAL[ name ] = n; me = bpy.data.meshes.new( name ); me.vertices.add( n ); me.vertices.foreach_set( 'co', np.asarray( P, np.float32 ).ravel() ); k = len( col.objects )
	rot = np.c_[ np.zeros( ( n, 2 ) ), rng.random( n ) * 6.283 ] if rot is None else rot; idx = rng.integers( 0, k, n ) if idx is None else idx
	me.attributes.new( 'rot', 'FLOAT_VECTOR', 'POINT' ).data.foreach_set( 'vector', np.asarray( rot, np.float32 ).ravel() ); me.attributes.new( 'sc', 'FLOAT', 'POINT' ).data.foreach_set( 'value', np.broadcast_to( np.asarray( scale, np.float32 ), n ).copy() ); me.attributes.new( 'idx', 'INT', 'POINT' ).data.foreach_set( 'value', np.asarray( idx, np.int32 ) )
	o = link( name, me ); g = bpy.data.node_groups.new( name, 'GeometryNodeTree' ); g.interface.new_socket( 'Geometry', in_out='INPUT', socket_type='NodeSocketGeometry' ); g.interface.new_socket( 'Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry' ); A = g.nodes.new
	i, u, p, c = A( 'NodeGroupInput' ), A( 'NodeGroupOutput' ), A( 'GeometryNodeInstanceOnPoints' ), A( 'GeometryNodeCollectionInfo' ); c.inputs[ 'Collection' ].default_value = col; c.inputs[ 'Separate Children' ].default_value = True; c.inputs[ 'Reset Children' ].default_value = False
	def na( n_, t ): q = A( 'GeometryNodeInputNamedAttribute' ); q.data_type = t; q.inputs[ 0 ].default_value = n_; return q.outputs[ 0 ]
	L = g.links.new; mp = A( 'GeometryNodeMeshToPoints' ); L( i.outputs[ 0 ], mp.inputs[ 0 ] ); L( mp.outputs[ 0 ], p.inputs[ 'Points' ] ); L( c.outputs[ 0 ], p.inputs[ 'Instance' ] ); p.inputs[ 'Pick Instance' ].default_value = True; L( na( 'idx', 'INT' ), p.inputs[ 'Instance Index' ] ); e = A( 'FunctionNodeEulerToRotation' ); L( na( 'rot', 'FLOAT_VECTOR' ), e.inputs[ 0 ] ); L( e.outputs[ 0 ], p.inputs[ 'Rotation' ] ); L( na( 'sc', 'FLOAT' ), p.inputs[ 'Scale' ] ); L( p.outputs[ 0 ], u.inputs[ 0 ] )
	o.modifiers.new( 'i', 'NODES' ).node_group = g; return o
def scatter( spacing, dens, box=None, cam=None, near=0, far=1e9, jitter=.9 ):
	"""jittered grid points kept with probability dens(x,y); optional ring around the camera"""
	x0, x1, y0, y1 = box or ( -SIZE / 2 + 5, SIZE / 2 - 5 ) * 2
	if cam is not None: x0, x1, y0, y1 = max( x0, cam[ 0 ] - far ), min( x1, cam[ 0 ] + far ), max( y0, cam[ 1 ] - far ), min( y1, cam[ 1 ] + far )
	gx, gy = np.meshgrid( np.arange( x0, x1, spacing ), np.arange( y0, y1, spacing ) ); p = np.c_[ gx.ravel(), gy.ravel() ] + ( rng.random( ( gx.size, 2 ) ) - .5 ) * spacing * jitter * 2
	if cam is not None: d = np.hypot( *( p - np.asarray( cam[ :2 ] ) ).T ); p = p[ ( d >= near ) & ( d < far ) ]
	p = p[ rng.random( len( p ) ) < np.nan_to_num( dens( p[ :, 0 ], p[ :, 1 ] ) ) ]; return np.c_[ p, ground( p[ :, 0 ], p[ :, 1 ] ) ]
def frustum( p, cam, tgt, half, near=0, far=1e9, pad=6 ):
	f = np.array( tgt[ :2 ] ) - np.array( cam[ :2 ] ); f = f / np.linalg.norm( f ); d = p[ :, :2 ] - np.array( cam[ :2 ] ); a = d @ f; b = np.abs( d @ np.array( ( -f[ 1 ], f[ 0 ] ) ) ); return p[ ( a > near - pad ) & ( a < far ) & ( b < a * half + pad ) ]
# ------------------------------------------------ worn stone
def fbm( P, s, o=4 ): return np.array( [ noise.fractal( Vector( p ) * s, 1., 2., o ) for p in P ] )
class Heap:
	"""collects verts and quads of many pieces into one mesh"""
	def __init__( s ): s.V, s.F, s.n = [], [], 0
	def add( s, V, F ): s.V.append( V ); s.F.append( np.asarray( F ) + s.n ); s.n += len( V )
	def build( s, name, m ): return mesh( name, np.concatenate( s.V ), np.concatenate( s.F ), m )
def grid_box( cuts ):
	bm = bmesh.new(); bmesh.ops.create_cube( bm, size=2 ); bmesh.ops.subdivide_edges( bm, edges=bm.edges[ : ], cuts=cuts, use_grid_fill=True ); V = np.array( [ v.co for v in bm.verts ] ); F = np.array( [ [ v.index for v in f.verts ] for f in bm.faces ] ); bm.free(); return V, F
BOXES = { c: grid_box( c ) for c in ( 5, 9 ) }
def block( size, at, rot=0., tilt=( 0, 0 ), wear=.05, cuts=5, chip=.0 ):
	"""a cut stone, edges rubbed round and chipped"""
	V, F = BOXES[ cuts ]; s = np.array( size ) / 2; r = wear * rng.uniform( .7, 1.4 ); P = V * s; core = np.clip( P, -( s - r ), s - r ); d = P - core; l = np.linalg.norm( d, axis=1 )[ :, None ]; P = np.where( l > 1e-6, core + d / np.maximum( l, 1e-6 ) * np.minimum( l, r ), P ); seed = rng.random( 3 ) * 99
	edge = ( np.abs( V ) > .75 ).sum( 1 )[ :, None ] >= 2; nz = fbm( P + seed, 1.7 ); P = P - np.sign( V ) * ( np.abs( V ) > .9 ) * ( np.maximum( nz, 0 )[ :, None ] * ( .03 + chip * edge ) + .012 * fbm( P + seed, 6, 2 )[ :, None ] )
	M = np.array( ( Matrix.Rotation( rot, 3, 'Z' ) @ Matrix.Rotation( tilt[ 0 ], 3, 'X' ) @ Matrix.Rotation( tilt[ 1 ], 3, 'Y' ) ) ); return P @ M.T + np.array( at ), F
def column( hgt, r0, r1, at, broken=False, flutes=20, tilt=None ):
	A = flutes * 6; R = 30; a = np.arange( A ) / A * 2 * np.pi; t = np.linspace( 0, 1, R ); V = []; seed = rng.random( 3 ) * 99; top = hgt * ( 1 + ( .08 * np.array( [ noise.noise( Vector( ( math.cos( x ) * 1.5, math.sin( x ) * 1.5, seed[ 0 ] ) ) ) for x in a ] ) if broken else 0 ) )
	fl = np.abs( np.sin( a * flutes / 2 ) ) ** .7
	for i, u in enumerate( t ):
		r = ( r0 + ( r1 - r0 ) * u + .035 * math.sin( math.pi * u ) ) * ( 1 - .062 * fl ); drum = abs( ( u * 5 ) % 1 - .5 ) > .485; r = r * ( .972 if drum else 1 ); V.append( np.c_[ r * np.cos( a ), r * np.sin( a ), u * top * np.ones( A ) ] )
	V = np.concatenate( V ); n = fbm( V + seed, 1.3 ); V[ :, :2 ] *= ( 1 - .07 * np.maximum( n, 0 ) - .012 * fbm( V + seed, 7, 2 ) )[ :, None ]; V = np.r_[ V, [ ( 0, 0, hgt * ( .97 if broken else 1 ) ) ] ]; c = len( V ) - 1; i, j = np.meshgrid( np.arange( R - 1 ), np.arange( A ), indexing='ij' ); q = lambda i, j: ( i * A + j % A ).ravel(); F = np.c_[ q( i, j ), q( i, j + 1 ), q( i + 1, j + 1 ), q( i + 1, j ) ]
	k = np.arange( 0, A, 2 ); F = np.r_[ F, np.c_[ ( R - 1 ) * A + k, ( R - 1 ) * A + ( k + 1 ) % A, ( R - 1 ) * A + ( k + 2 ) % A, np.full( len( k ), c ) ] ]
	if tilt is not None: V = V @ np.array( tilt.to_3x3() ).T
	return V + np.array( at ), F
def ivy( objs, starts, name, steps=170, step=.05, up=.55 ):
	"""vines creep over the stone and put out leaves; returns leaf points, normals"""
	from mathutils.bvhtree import BVHTree
	Vs, Fs, k = [], [], 0
	for o in objs: v = np.empty( len( o.data.vertices ) * 3, np.float32 ); o.data.vertices.foreach_get( 'co', v ); Vs.append( v.reshape( -1, 3 ) ); Fs += [ [ i + k for i in p.vertices ] for p in o.data.polygons ]; k += len( Vs[ -1 ] )
	T = BVHTree.FromPolygons( np.concatenate( Vs ).tolist(), Fs ); L, NN = [], []
	for s in starts:
		p, n, _, dd = T.find_nearest( Vector( s ) )
		if p is None or dd > 1.5: continue
		d = Vector( ( 0, 0, 1 ) ) if up > 0 else Vector( ( 0, 0, -1 ) ); life = int( steps * rng.uniform( .3, 1 ) )
		for i in range( life ):
			d = ( d + Vector( rng.normal( 0, .45, 3 ) ) + Vector( ( 0, 0, up ) ) ).normalized(); d = ( d - n * d.dot( n ) ).normalized(); q, m, _, dd = T.find_nearest( p + d * step + n * .02 )
			if q is None or dd > .2: break
			p, n = q, m
			for _ in range( 3 ): L.append( p + n * rng.uniform( .01, .10 ) + Vector( rng.normal( 0, .06, 3 ) ) ); NN.append( n )
	return np.array( L ), np.array( NN )
def face_rot( NN, spread=.5 ):
	D = NN + rng.normal( 0, spread, NN.shape ) + ( 0, 0, .5 ); return np.array( [ Vector( d ).to_track_quat( 'Z', 'Y' ).to_euler() for d in D ] )
def leaf_mesh( name, m, kind='ivy' ):
	if kind == 'ivy': o = [ ( 0, -.45 ), ( .28, -.5 ), ( .5, -.12 ), ( .27, .05 ), ( .3, .3 ), ( 0, .62 ), ( -.3, .3 ), ( -.27, .05 ), ( -.5, -.12 ), ( -.28, -.5 ) ]
	else: o = [ ( .5 * math.cos( a ), .5 * math.sin( a ) ) for a in np.linspace( .16, 6.12, 16 ) ]
	V = [ ( 0, -.05 if kind == 'ivy' else 0, .06 if kind == 'ivy' else -.01 ) ] + [ ( x, y, -.12 * x * x if kind == 'ivy' else .012 * abs( math.sin( 5 * math.atan2( y, x ) ) ) ) for x, y in o ]; n = len( o ); F = [ ( 0, i + 1, ( i + 1 ) % n + 1 ) for i in range( n if kind == 'ivy' else n - 1 ) ]; return mesh( name, V, F, m )
