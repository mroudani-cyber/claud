# A film of the pond, moved only by physics/WorldCore.h: brass shell, knife, rifle shot, rain.
#   blender -b -P blender/ripples.py -- outdir f0 f1 step WxH spp
import bpy, sys, os, math, ctypes, numpy as np
sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
from kit import *
out, f0, f1, stp, res, spp = sys.argv[ sys.argv.index( '--' ) + 1: ][ :6 ]; f0, f1, stp = int( f0 ), int( f1 ), int( stp ); res = [ int( x ) for x in res.split( 'x' ) ]; os.makedirs( out, exist_ok=True )
for o in list( bpy.data.objects ): bpy.data.objects.remove( o, do_unlink=True )
L = ctypes.CDLL( os.path.join( os.path.dirname( RAW ), 'build/libworld.so' ) ); D = ctypes.c_double; VP = ctypes.c_void_p; L.wf_new.restype = VP; L.wf_new.argtypes = [ ctypes.c_int, ctypes.c_int, D, D, D ]; L.wf_hit.argtypes = [ VP, D, D, D, D, D, VP ]; L.wf_step.argtypes = [ VP, D, D, VP ]; L.wf_get.argtypes = [ VP, VP, VP ]
n = 400; dx = .01; W0 = n * dx; F = L.wf_new( n, n, dx, .55, .55 ); seed = ctypes.c_uint64( 99 ); FPS = 24
# what is thrown in: time of contact, place, mass, speed
HIT = [ ( .55, ( 1.55, 1.55 ), .010, 5.0, 'shell' ), ( 1.45, ( 2.35, 1.75 ), .30, 5.4, 'knife' ), ( 2.6, ( 2.0, 2.5 ), .0097, 800., 'bullet' ) ]; rain = lambda t: 45 * np.clip( ( t - 3.5 ) / 1., 0, 1 ); drops = []; rg = np.random.default_rng( 4 ); H = np.empty( n * n, np.float32 ); Fo = np.empty( n * n, np.float32 )
rim = lambda z, s, mt, nm: mesh( nm, [ ( 2 + s * a, 2 + s * b, z ) for a, b in ( ( -1, -1 ), ( 1, -1 ), ( 1, 1 ), ( -1, 1 ) ) ] + [ ( 2 + 2 * a, 2 + 2 * b, z ) for a, b in ( ( -1, -1 ), ( 1, -1 ), ( 1, 1 ), ( -1, 1 ) ) ], [ ( 0, 1, 5, 4 ), ( 1, 2, 6, 5 ), ( 2, 3, 7, 6 ), ( 3, 0, 4, 7 ) ], mt, False )
bed = scan_mat( 'bed', 'brown_mud_rocks_01', 1.6, .05, ( .20, .22, .17 ) ); b_ = np.linspace( 0, W0, 60 ); bx, by = np.meshgrid( b_, b_ ); I = lambda n: ( lambda q: np.stack( [ q[ :-1, :-1 ], q[ :-1, 1: ], q[ 1:, 1: ], q[ 1:, :-1 ] ], -1 ).reshape( -1, 4 ) )( np.arange( n * n ).reshape( n, n ) ); mesh( 'bed', np.c_[ bx.ravel(), by.ravel(), -.45 + .06 * np.sin( bx.ravel() * 3 ) * np.sin( by.ravel() * 2 ) ], I( 60 ), bed )
m, nt, o = mat( 'water' ); g = nd( nt, 'BsdfGlass' ); g.inputs[ 'IOR' ].default_value = 1.33; g.inputs[ 'Roughness' ].default_value = 0; g.inputs[ 0 ].default_value = ( .80, .93, .90, 1 ); f = nd( nt, 'BsdfDiffuse' ); f.inputs[ 0 ].default_value = ( .85, .9, .9, 1 ); mx = nd( nt, 'MixShader' ); nt.links.new( math_( nt, 'MULTIPLY', rmp( nt, attr( nt, 'foam' ), .35, .9 ), rmp( nt, noi( nt, 55 ), .5, .62 ) ), mx.inputs[ 0 ] ); nt.links.new( g.outputs[ 0 ], mx.inputs[ 1 ] ); nt.links.new( f.outputs[ 0 ], mx.inputs[ 2 ] ); lp = nd( nt, 'LightPath' ); tr = nd( nt, 'BsdfTransparent' ); tr.inputs[ 0 ].default_value = ( .8, .9, .87, 1 ); m2 = nd( nt, 'MixShader' ); nt.links.new( lp.outputs[ 'Is Shadow Ray' ], m2.inputs[ 0 ] ); nt.links.new( mx.outputs[ 0 ], m2.inputs[ 1 ] ); nt.links.new( tr.outputs[ 0 ], m2.inputs[ 2 ] ); nt.links.new( m2.outputs[ 0 ], o.inputs[ 0 ] )
a = ( np.arange( n ) + .5 ) * dx; X, Y = np.meshgrid( a, a ); wo = mesh( 'water', np.c_[ X.ravel(), Y.ravel(), np.zeros( n * n ) ], I( n ), m, True, { 'foam': np.zeros( n * n ) } ); P = np.c_[ X.ravel(), Y.ravel(), np.zeros( n * n ) ].astype( np.float32 )
rim( 0, 60, m, 'far_water' ); rim( -.45, 60, bed, 'far_bed' )
br, nt, o = mat( 'brass' ); finish( nt, o, ( .80, .52, .18, 1 ), .22, noi( nt, 300 ), .0002, extra={ 'Metallic': 1. } ); st, nt, o = mat( 'steel' ); finish( nt, o, ( .55, .56, .58, 1 ), .25, None, extra={ 'Metallic': 1. } ); lt, nt, o = mat( 'grip' ); finish( nt, o, ( .10, .05, .025, 1 ), .6, noi( nt, 200 ), .001 )
def tube( pr, mt, name, sg=24 ): a = np.arange( sg ) / sg * 6.2832; return mesh( name, np.concatenate( [ np.c_[ r * np.cos( a ), r * np.sin( a ), np.full( sg, z ) ] for r, z in pr ] ), [ ( k * sg + j, k * sg + ( j + 1 ) % sg, ( k + 1 ) * sg + ( j + 1 ) % sg, ( k + 1 ) * sg + j ) for k in range( len( pr ) - 1 ) for j in range( sg ) ], mt )
sh = tube( [ ( .001, 0 ), ( .006, 0 ), ( .006, .0015 ), ( .0052, .002 ), ( .006, .004 ), ( .006, .036 ), ( .0045, .042 ), ( .0045, .050 ), ( .0038, .050 ), ( .0038, .01 ) ], br, 'shell' ); sh.scale = ( 1.5, ) * 3
bl = mesh( 'blade', [ ( -.014, 0, 0 ), ( .010, .0022, 0 ), ( .010, -.0022, 0 ), ( -.014, 0, -.12 ), ( .010, .0022, -.13 ), ( .010, -.0022, -.13 ), ( .004, 0, -.18 ) ], [ ( 0, 3, 4 ), ( 0, 4, 1 ), ( 0, 2, 5 ), ( 0, 5, 3 ), ( 1, 4, 5 ), ( 1, 5, 2 ), ( 3, 6, 4 ), ( 3, 5, 6 ), ( 4, 6, 5 ) ], st, False ); gr = tube( [ ( .001, 0 ), ( .013, 0 ), ( .011, .03 ), ( .013, .07 ), ( .011, .10 ), ( .013, .115 ), ( .001, .118 ) ], lt, 'grip' ); gr.parent = bl; gu = tube( [ ( .001, -.004 ), ( .024, -.004 ), ( .024, .004 ), ( .001, .004 ) ], br, 'guard' ); gu.parent = bl
bm = bmesh.new(); bmesh.ops.create_icosphere( bm, subdivisions=2, radius=1 ); dm = bpy.data.meshes.new( 'd' ); bm.to_mesh( dm ); bm.free(); dm.materials.append( m ); pool = [ link( f'd{ i }', dm ) for i in range( 520 ) ]
rm, nt, o = mat( 'streak' ); finish( nt, o, ( .7, .75, .8, 1 ), .2, None, extra={ 'Alpha': .25 } ); streaks = [ tube( [ ( .0006, 0 ), ( .0011, .05 ), ( .0004, .13 ) ], rm, 's', 5 ) for _ in range( 130 ) ]
w = bpy.data.worlds.new( 'w' ); scene.world = w; w.use_nodes = True; e = w.node_tree.nodes.new( 'ShaderNodeTexEnvironment' ); e.image = bpy.data.images.load( f'{ RAW }/hdri/kloofendal_48d_partly_cloudy_puresky.hdr' ); w.node_tree.links.new( e.outputs[ 0 ], w.node_tree.nodes[ 'Background' ].inputs[ 0 ] ); w.node_tree.nodes[ 'Background' ].inputs[ 1 ].default_value = .7
cd = bpy.data.cameras.new( 'c' ); cd.lens = 30; co = bpy.data.objects.new( 'c', cd ); scene.collection.objects.link( co ); co.location = ( 2.0, -.10, .62 ); co.rotation_euler = ( Vector( ( 2.0, 2.0, .06 ) ) - co.location ).to_track_quat( '-Z', 'Y' ).to_euler(); scene.camera = co
r = scene.render; r.engine = 'CYCLES'; c = scene.cycles; c.samples = int( spp ); c.use_denoising = True; c.max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; r.resolution_x, r.resolution_y = res; scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'; r.use_persistent_data = True; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95; done = set(); sub = 4; buf = ( D * 4 )()
for fr in range( f1 ):
	for s in range( sub ):
		t = ( fr + s / sub ) / FPS
		for i, ( th, p, ms, v, k ) in enumerate( HIT ):
			if t >= th and i not in done:
				done.add( i ); L.wf_hit( F, *p, ms, v, .45, ctypes.addressof( buf ) ); R_, dp, hg, nd_ = buf; print( 'hit', k, 'hole %.3f m, splash %.2f m, %d drops' % ( R_, hg, nd_ ) ); a_ = rg.random( int( nd_ ) ) * 6.283; vz = np.sqrt( 2 * 9.81 * max( hg, .03 ) ) * rg.uniform( .3, 1, len( a_ ) ); vr = vz * rg.uniform( .05, .5, len( a_ ) ); drops += [ [ p[ 0 ] + R_ * .3 * math.cos( q ), p[ 1 ] + R_ * .3 * math.sin( q ), 0., u * math.cos( q ), u * math.sin( q ), z, rg.uniform( .0015, .007 ) * min( 1.6, .6 + R_ * 2 ) ] for q, u, z in zip( a_, vr, vz ) ]
		h_ = 1 / FPS / sub
		for d in drops: d[ 0 ] += d[ 3 ] * h_; d[ 1 ] += d[ 4 ] * h_; d[ 2 ] += d[ 5 ] * h_; d[ 5 ] -= 9.81 * h_
		for d in [ d for d in drops if d[ 2 ] < 0 ]: L.wf_hit( F, d[ 0 ], d[ 1 ], 4189 * d[ 6 ] ** 3, abs( d[ 5 ] ), .45, ctypes.addressof( buf ) )  # and every drop that falls back makes its own ring
		drops = [ d for d in drops if d[ 2 ] >= 0 ]; L.wf_step( F, h_, float( rain( t ) ), ctypes.addressof( seed ) )
	if fr < f0 or ( fr - f0 ) % stp or os.path.exists( f'{ out }/{ fr:04d}.jpg' ): continue
	t = ( fr + 1 ) / FPS; L.wf_get( F, H.ctypes.data, Fo.ctypes.data ); P[ :, 2 ] = H; wo.data.vertices.foreach_set( 'co', P.ravel() ); wo.data.attributes[ 'foam' ].data.foreach_set( 'value', Fo ); wo.data.update()
	for o_, ( th, p, ms, v, k ) in ( ( sh, HIT[ 0 ] ), ( bl, HIT[ 1 ] ) ):
		q = t - th; z = -v * q - 4.905 * q * q if q < 0 else -min( .42, .55 * q ); o_.location = ( *p, z + ( .18 if o_ is bl else 0 ) ); o_.rotation_euler = ( 1.2 + 9 * min( q, .3 ), .4 + 5 * min( q, .2 ), 0 ) if o_ is sh else ( .12, .1 + .8 * max( min( q, .5 ), 0 ), .9 ); o_.hide_render = bool( q < -.6 )
	for i, o_ in enumerate( pool ):
		o_.hide_render = i >= len( drops )
		if i < len( drops ): o_.location = drops[ i ][ :3 ]; o_.scale = ( drops[ i ][ 6 ], ) * 3
	for i, o_ in enumerate( streaks ): o_.hide_render = bool( i >= 130 * rain( t ) / 45 ); o_.location = ( rg.uniform( .4, 3.6 ), rg.uniform( .3, 3.8 ), rg.uniform( 0, 1.6 ) )
	r.filepath = f'{ out }/{ fr:04d}.jpg'; bpy.ops.render.render( write_still=True )
print( 'DONE' )
