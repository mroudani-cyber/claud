# A square of wall under ivy, two metres wide, every leaf modelled; baked to colour, normal, height and shade. The edges meet.
#   blender -b -P city_ivy.py -- <out folder> <size>
import bpy, sys, math, numpy as np
from mathutils import Matrix, Euler, Vector
O, N = sys.argv[ sys.argv.index( '--' ) + 1: ][ :2 ]; N = int( N ); rng = np.random.default_rng( 7 ); W = 2.
bpy.ops.wm.read_factory_settings( use_empty=True ); sc = bpy.context.scene
def outline( lob, deep ):  # half a leaf from the stalk to the tip: lobes with rounded bays between them
	p = [ ( 0., 0. ) ]
	for a, r in ( ( 158, .34 ), ( 140, .52 ), ( 118, .62 ), ( 104, .50 ), ( 92, .40 * deep + .12 ), ( 80, .52 ), ( 66, .80 ), ( 57, .92 * lob ), ( 50, .82 ), ( 40, .60 ), ( 32, .50 * deep + .12 ), ( 24, .62 ), ( 14, .92 ), ( 6, 1.10 ), ( 0, 1.22 ) ): t = math.radians( a ); p.append( ( math.sin( t ) * r, math.cos( t ) * r ) )
	return p
def leaf( k ):
	half = outline( ( .9, 1., .75, .55 )[ k ], ( 1., .8, 1.15, 1.35 )[ k ] ); V, F, UV = [], [], []
	for s in ( 1, -1 ):
		b = len( V )
		for x, y in half: V.append( ( s * x * .5, ( y ) * .5, 0 ) )
		n = len( half ); m = len( V )
		for i in range( 1, n ): f = half[ i ]; V.append( ( s * f[ 0 ] * .26, max( 0., f[ 1 ] ) * .30 + .0, 0 ) )
		for i in range( 1, n - 1 ):
			q = ( b + i, b + i + 1, m + i, m + i - 1 ); F.append( q if s > 0 else q[ ::-1 ] ); t = ( m + i - 1, m + i, b ); F.append( t if s > 0 else t[ ::-1 ] )
	V = np.array( V ); r = np.hypot( V[ :, 0 ], V[ :, 1 ] ); V[ :, 2 ] = .10 * np.abs( V[ :, 0 ] ) ** .8 - .55 * r ** 2 * .55 + .02 * np.sin( V[ :, 1 ] * 23 + V[ :, 0 ] * 11 )  # folded along its rib, tips curling back
	return V, F
KIT = [ leaf( k ) for k in range( 4 ) ]
def lump( x, y ): return .5 + .25 * math.sin( x * math.pi * 2 / W * 2 + 1.3 * math.sin( y * math.pi * 2 / W ) ) * math.cos( y * math.pi * 2 / W * 1 + .6 ) + .25 * math.sin( y * math.pi * 2 / W * 3 + 2 ) * math.cos( x * math.pi * 2 / W * 2 + .4 )
AV, AF, AC, AU = [], [], [], []; base = 0; cnt = 4600
P = rng.random( ( cnt, 2 ) ) * W; Z = rng.random( cnt ) ** .8
for i in range( cnt ):
	x, y = P[ i ]; z = Z[ i ] * ( .035 + .13 * lump( x, y ) ); s = ( .065 + .085 * rng.random() ** 1.4 ) * ( .75 + .35 * Z[ i ] ) * 1.15; V, F = KIT[ rng.choice( 4, p=( .4, .25, .2, .15 ) ) ]
	e = Euler( ( math.radians( rng.normal( -28, 16 ) ), math.radians( rng.normal( 0, 18 ) ), math.radians( 180 + rng.normal( 0, 38 ) ) ), 'XYZ' ); M = np.array( e.to_matrix() ); w = V * s @ M.T; h = rng.random(); old = rng.random()
	c = ( .040 + .050 * h, .085 + .085 * h, .018 + .022 * h ) if old < .93 else ( .13 + .05 * h, .13 + .04 * h, .025 ) if old < .982 else ( .12 + .10 * h, .045 + .02 * h, .015 )
	for ox in ( -W, 0, W ):
		for oy in ( -W, 0, W ):
			if not ( -.2 < x + ox < W + .2 and -.2 < y + oy < W + .2 ): continue
			AV.append( w + ( x + ox, y + oy, z ) ); AF += [ tuple( a + base for a in f ) for f in F ]; AC.append( np.tile( ( *c, 1. ), ( len( V ), 1 ) ) ); AU.append( V[ :, :2 ] ); base += len( V )
# the stems that carry it
for i in range( 46 ):
	x, y = rng.random( 2 ) * W; a = math.radians( rng.normal( 90, 35 ) ); r = .004 + .007 * rng.random(); pts = []
	for k in range( 26 ): pts.append( ( x, y, .012 + .01 * math.sin( k * .7 + i ) ) ); a += rng.normal( 0, .22 ); a += ( math.radians( 90 ) - a ) * .08; x += math.cos( a ) * .05; y += math.sin( a ) * .05
	for ox in ( -W, 0, W ):
		for oy in ( -W, 0, W ):
			q = np.array( pts ) + ( ox, oy, 0 )
			if q[ :, 0 ].max() < -.1 or q[ :, 0 ].min() > W + .1 or q[ :, 1 ].max() < -.1 or q[ :, 1 ].min() > W + .1: continue
			d = np.gradient( q, axis=0 ); d /= np.linalg.norm( d, axis=1, keepdims=True ); sd = np.stack( ( -d[ :, 1 ], d[ :, 0 ], d[ :, 0 ] * 0 ), 1 )
			for m in range( 5 ): t = m / 4 * math.pi; AV.append( q + sd * r * math.cos( t ) + np.array( ( 0, 0, 1 ) ) * r * math.sin( t ) ); AC.append( np.tile( ( .075, .055, .036, 1. ), ( 26, 1 ) ) ); AU.append( np.full( ( 26, 2 ), 9. ) )
			for m in range( 4 ):
				for k in range( 25 ): AF.append( ( base + m * 26 + k + 1, base + m * 26 + k, base + ( m + 1 ) * 26 + k, base + ( m + 1 ) * 26 + k + 1 )[ ::-1 ] )
			base += 26 * 5
V = np.concatenate( AV ); me = bpy.data.meshes.new( 'ivy' ); me.from_pydata( V.tolist(), [], AF ); me.shade_smooth(); at = me.color_attributes.new( 'Col', 'FLOAT_COLOR', 'POINT' ); at.data.foreach_set( 'color', np.concatenate( AC ).astype( np.float32 ).ravel() ); lu = me.attributes.new( 'lu', 'FLOAT2', 'POINT' ); lu.data.foreach_set( 'vector', np.concatenate( AU ).astype( np.float32 ).ravel() )
ob = bpy.data.objects.new( 'ivy', me ); sc.collection.objects.link( ob )
bpy.ops.mesh.primitive_plane_add( size=6, location=( 1, 1, -.002 ) ); pl = bpy.context.object; pc = pl.data.color_attributes.new( 'Col', 'FLOAT_COLOR', 'POINT' ); pc.data.foreach_set( 'color', np.tile( ( .012, .012, .008, 1. ), 4 ).astype( np.float32 ) )
m = bpy.data.materials.new( 'm' ); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N_ = nt.nodes.new; L = nt.links.new
co = N_( 'ShaderNodeAttribute' ); co.attribute_name = 'Col'; uv = N_( 'ShaderNodeAttribute' ); uv.attribute_name = 'lu'; sp = N_( 'ShaderNodeSeparateXYZ' ); L( uv.outputs[ 'Vector' ], sp.inputs[ 0 ] )
def ma( op, a, b=None, c=None ):
	n = N_( 'ShaderNodeMath' ); n.operation = op
	for i, v in enumerate( ( a, b, c ) ):
		if v is None: continue
		if isinstance( v, ( int, float ) ): n.inputs[ i ].default_value = v
		else: L( v, n.inputs[ i ] )
	return n.outputs[ 0 ]
x, y = sp.outputs[ 0 ], sp.outputs[ 1 ]; ax = ma( 'ABSOLUTE', x ); ang = ma( 'ARCTAN2', ax, y ); r = ma( 'SQRT', ma( 'ADD', ma( 'MULTIPLY', x, x ), ma( 'MULTIPLY', y, y ) ) )
def vein( t, w ): return ma( 'SUBTRACT', 1., ma( 'MINIMUM', ma( 'DIVIDE', ma( 'MULTIPLY', ma( 'ABSOLUTE', ma( 'SUBTRACT', ang, t ) ), r ), w ), 1. ) )
v = ma( 'MAXIMUM', ma( 'MAXIMUM', vein( 0., .014 ), vein( 1.0, .012 ) ), vein( 2.1, .010 ) ); side = ma( 'SUBTRACT', 1., ma( 'MINIMUM', ma( 'MULTIPLY', ma( 'ABSOLUTE', ma( 'SUBTRACT', ma( 'FRACT', ma( 'MULTIPLY', ma( 'SUBTRACT', y, ma( 'MULTIPLY', ax, .8 ) ), 13. ) ), .5 ) ), 9. ), 1. ) ); v = ma( 'MULTIPLY', ma( 'MAXIMUM', v, ma( 'MULTIPLY', side, .35 ) ), ma( 'LESS_THAN', ax, 2. ) )
mx = N_( 'ShaderNodeMix' ); mx.data_type = 'RGBA'; L( ma( 'MULTIPLY', v, .55 ), mx.inputs[ 0 ] ); L( co.outputs[ 'Color' ], mx.inputs[ 6 ] ); mx.inputs[ 7 ].default_value = ( .17, .20, .075, 1 )
no = N_( 'ShaderNodeTexNoise' ); no.inputs[ 'Scale' ].default_value = 60.; hs = N_( 'ShaderNodeHueSaturation' ); L( mx.outputs[ 2 ], hs.inputs[ 'Color' ] ); L( ma( 'ADD', ma( 'MULTIPLY', no.outputs[ 0 ], .5 ), .75 ), hs.inputs[ 'Value' ] )
em = N_( 'ShaderNodeEmission' ); L( hs.outputs[ 0 ], em.inputs[ 0 ] ); ou = N_( 'ShaderNodeOutputMaterial' ); L( em.outputs[ 0 ], ou.inputs[ 0 ] )
me.materials.append( m ); pl.data.materials.append( m )
cam = bpy.data.cameras.new( 'c' ); cam.type = 'ORTHO'; cam.ortho_scale = W; co_ = bpy.data.objects.new( 'c', cam ); co_.location = ( 1, 1, 3 ); sc.collection.objects.link( co_ ); sc.camera = co_
vl = sc.view_layers[ 0 ]
sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.resolution_x = sc.render.resolution_y = N; sc.view_settings.view_transform = 'Raw'
im = sc.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'
def shot( n, link, spp ): L( link, em.inputs[ 0 ] ); sc.cycles.samples = spp; sc.render.filepath = f'{ O }/{ n }.exr'; bpy.ops.render.render( write_still=True )
ge = N_( 'ShaderNodeNewGeometry' ); sn = N_( 'ShaderNodeSeparateXYZ' ); L( ge.outputs[ 'Normal' ], sn.inputs[ 0 ] ); sz = N_( 'ShaderNodeSeparateXYZ' ); L( ge.outputs[ 'Position' ], sz.inputs[ 0 ] ); cb = N_( 'ShaderNodeCombineXYZ' ); L( ma( 'ADD', ma( 'MULTIPLY', sn.outputs[ 0 ], .5 ), .5 ), cb.inputs[ 0 ] ); L( ma( 'ADD', ma( 'MULTIPLY', sn.outputs[ 1 ], .5 ), .5 ), cb.inputs[ 1 ] ); L( ma( 'MAXIMUM', ma( 'MULTIPLY', sz.outputs[ 2 ], 4. ), 0. ), cb.inputs[ 2 ] )
ao = N_( 'ShaderNodeAmbientOcclusion' ); ao.inputs[ 'Distance' ].default_value = .12; ao.samples = 4
shot( 'colour', hs.outputs[ 0 ], 8 ); shot( 'shape', cb.outputs[ 0 ], 8 ); shot( 'shade', ao.outputs[ 'AO' ], 8 ); print( 'done' )
