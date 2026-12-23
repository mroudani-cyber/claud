# The harbour launch: a painted steel hull with a sharp bow and a broad stern, foredeck, windscreen, wheel, two seats, a stern bench and an outboard that turns.  blender -b -P launch.py -- game/models/launch.glb [look.png]
# Bow to +z of the game (Blender -y), his left +x, water line at height 0. Node names: hull, motor (its pivot at 0), prop, wheel.
import bpy, sys, math, numpy as np
A = sys.argv[ sys.argv.index( '--' ) + 1: ]; bpy.ops.wm.read_factory_settings( use_empty=True ); R = np.random.default_rng( 9 ); M = { k: bpy.data.materials.new( 'launch_' + k ) for k in ( 'paint', 'deck', 'steel', 'rubber', 'glass', 'leather', 'cowl' ) }; CUR = [ M[ 'paint' ] ]; parts = []; L = 6.4
def mesh( name, V, F, UV, mat=None, smooth=False ):
	me = bpy.data.meshes.new( name ); me.from_pydata( [ tuple( map( float, v ) ) for v in V ], [], F ); u = me.uv_layers.new( name='UVMap' ); k = 0
	for p in me.polygons:
		p.use_smooth = smooth
		for i in p.loop_indices: u.data[ i ].uv = UV[ me.loops[ i ].vertex_index ]
	me.materials.append( mat or CUR[ 0 ] ); o = bpy.data.objects.new( name, me ); bpy.context.scene.collection.objects.link( o ); return o
def box( c, d, rot=0., pitch=0., along=0, seed=None ):  # lengths d; the grain runs along axis "along"
	c, h = np.array( c, float ), np.array( d ) / 2; V, F, U = [], [], []; o = R.random( 2 ) * 4; cz, sz, cx, sx = math.cos( rot ), math.sin( rot ), math.cos( pitch ), math.sin( pitch )
	for ax in range( 3 ):
		for sg in ( -1, 1 ):
			p, q = [ i for i in range( 3 ) if i != ax ]; b = len( V )
			for u, v in ( ( -1, -1 ), ( 1, -1 ), ( 1, 1 ), ( -1, 1 ) ): w = np.zeros( 3 ); w[ ax ], w[ p ], w[ q ] = sg * h[ ax ], u * h[ p ], v * h[ q ]; g = ( w[ along ], w[ p if p != along else q ] ) if ax != along else ( w[ p ], w[ q ] ); U.append( ( g[ 0 ] + o[ 0 ], g[ 1 ] + o[ 1 ] ) ); w = np.array( ( w[ 0 ], w[ 1 ] * cx - w[ 2 ] * sx, w[ 1 ] * sx + w[ 2 ] * cx ) ); V.append( c + np.array( ( w[ 0 ] * cz - w[ 1 ] * sz, w[ 0 ] * sz + w[ 1 ] * cz, w[ 2 ] ) ) )
			f = ( b, b + 1, b + 2, b + 3 ); F.append( f if ( sg > 0 ) == ( ax != 1 ) else f[ ::-1 ] )
	parts.append( mesh( 'b', V, F, U ) )
def pipe( P, r, sides=8, cap=True, seed=0. ):
	P = [ np.array( p, float ) for p in P ]; r = r if hasattr( r, '__len__' ) else [ r ] * len( P ); V, F, U = [], [], []; ln = 0.
	for i, p in enumerate( P ):
		d = P[ min( i + 1, len( P ) - 1 ) ] - P[ max( i - 1, 0 ) ]; d /= np.linalg.norm( d ); s = np.cross( d, ( 0, 0, 1 ) if abs( d[ 2 ] ) < .9 else ( 1, 0, 0 ) ); s /= np.linalg.norm( s ); u = np.cross( s, d ); ln += np.linalg.norm( p - P[ i - 1 ] ) if i else 0.
		for j in range( sides + 1 ): a = j / sides * 2 * math.pi; V.append( p + ( s * math.cos( a ) + u * math.sin( a ) ) * r[ i ] ); U.append( ( ln + seed, j / sides * 2 * math.pi * max( r[ i ], .012 ) ) )
	m = sides + 1; F = [ ( i * m + j, i * m + j + 1, ( i + 1 ) * m + j + 1, ( i + 1 ) * m + j ) for i in range( len( P ) - 1 ) for j in range( sides ) ]
	if cap: F += [ tuple( range( sides - 1, -1, -1 ) ), tuple( range( ( len( P ) - 1 ) * m, ( len( P ) - 1 ) * m + sides ) ) ]
	o = mesh( 'c', V, F, U ); parts.append( o )
	for q in o.data.polygons: q.use_smooth = len( q.vertices ) == 4

def use( k ): CUR[ 0 ] = M[ k ]
def done( name ):
	bpy.ops.object.select_all( action='DESELECT' ); [ o.select_set( True ) for o in parts ]; bpy.context.view_layer.objects.active = parts[ 0 ]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; bpy.ops.object.mode_set( mode='EDIT' ); bpy.ops.mesh.select_all( action='SELECT' ); bpy.ops.mesh.remove_doubles( threshold=.0004 ); bpy.ops.object.mode_set( mode='OBJECT' ); parts.clear(); print( name, len( o.data.polygons ), [ round( v, 2 ) for v in o.dimensions ] ); return o
half = lambda t: 1.04 * ( 1 - max( t, 0 ) ** 2.6 ) ** .72 if t > 0 else 1.04 - .09 * t * t; rail = lambda t: .66 + .34 * max( t, 0 ) ** 1.8; keel = lambda t: -.42 + .66 * max( t - .45, 0 ) ** 2. / .3025 * .9; chine = lambda t: -.10 + .46 * max( t - .1, 0 ) ** 1.9
def sec( t ):  # from the keel over the chine to the rail
	h, k, c, r = half( t ), keel( t ), chine( t ), rail( t ); w = h * ( .84 - .26 * max( t, 0 ) ** 1.5 ); P = [ ( 0, k ), ( w * .5, k + ( c - k ) * .50 ), ( w * .97, c - .012 ), ( w * 1.0, c ), ( w * 1.045, c + .012 ), ( w * 1.035, c + .045 ) ] + [ ( w * 1.035 + ( h - w * 1.035 ) * ( q ** .8 ), c + .045 + ( r - c - .045 ) * q ) for q in ( .25, .5, .75, 1. ) ]; return [ np.array( ( x, -t * L / 2, y ) ) for x, y in P ]
def wide( t, z ):  # how far out the inner skin is at a height
	S = sec( t )[ 3: ]; return np.interp( z, [ p[ 2 ] for p in S ], [ p[ 0 ] for p in S ] ) - .062
T = np.concatenate( ( np.linspace( -1, .7, 24 ), np.linspace( .75, .995, 9 ) ) )
def shell( off, lo, mat, rev, t0=-1., t1=1. ):
	use( mat ); V, F, U = [], [], []; Q = [ t for t in T if t0 <= t <= t1 ]
	for t in Q:
		S = sec( t )[ lo: ]; run = 0
		for sd in ( 1, -1 ):
			run = 0
			for i, p in enumerate( S ): run += np.linalg.norm( p - S[ i - 1 ] ) if i else 0; x = max( p[ 0 ] - off, 0 ); V.append( ( x * sd, p[ 1 ], p[ 2 ] + ( off if i + lo < 3 else 0 ) ) ); U.append( ( ( t + 1 ) * L / 2, run ) )
	m = len( sec( 0 ) ) - lo
	for i in range( len( Q ) - 1 ):
		for sd in ( 0, 1 ):
			for j in range( m - 1 ): a, b = ( i * 2 + sd ) * m + j, ( i * 2 + 2 + sd ) * m + j; f = ( a, a + 1, b + 1, b ); F.append( f if ( sd == 0 ) != rev else f[ ::-1 ] )
	o = mesh( 's', V, F, U, None, True ); parts.append( o )
shell( 0., 0, 'paint', False ); shell( .045, 3, 'paint', True, -1., .40 )
# transom, thick
S = sec( -1 ); V = [ tuple( p ) for p in S ] + [ ( -p[ 0 ], p[ 1 ], p[ 2 ] ) for p in S[ ::-1 ] ]; m = len( V ); W2 = V + [ ( v[ 0 ], v[ 1 ] - .055, v[ 2 ] ) for v in V ]; parts.append( mesh( 't', W2, [ tuple( range( m ) ), tuple( range( m, 2 * m ) )[ ::-1 ] ] + [ ( i, i + m, ( i + 1 ) % m + m, ( i + 1 ) % m ) for i in range( m ) ], [ ( v[ 0 ], v[ 2 ] ) for v in W2 ] ) )
# rail with a rubber fender under it, frames inside
use( 'steel' )
for sd in ( -1, 1 ): pipe( [ ( half( t ) * sd, -t * L / 2, rail( t ) + .012 ) for t in T ], .024, 8 )
pipe( [ ( 0, -t * L / 2, keel( t ) + .004 ) for t in np.linspace( .30, .995, 14 ) ] + [ ( 0, -L / 2 * 1.002, ( keel( 1 ) + rail( 1 ) ) / 2 ), ( 0, -L / 2 * 1.006, rail( 1 ) + .03 ) ], [ .010 ] * 4 + [ .024 ] * 10 + [ .032, .034 ], 8 )
use( 'rubber' )
for sd in ( -1, 1 ): pipe( [ ( ( half( t ) + .018 ) * sd, -t * L / 2, rail( t ) - .085 ) for t in T ], .036, 8 )
use( 'paint' )
for t in np.linspace( -.88, .30, 8 ):
	for sd in ( -1, 1 ): pipe( [ ( wide( t, z ) * sd, -t * L / 2, z ) for z in np.linspace( .05, rail( t ) - .02, 6 ) ], .024, 8 )
# floor planks
use( 'deck' )
for x in np.linspace( -.72, .72, 9 ):
	ok = [ t for t in np.linspace( -.965, .355, 60 ) if wide( t, .02 ) + .02 > abs( x ) + .088 ]; a, b = min( ok ), max( ok ); box( ( x, -( a + b ) / 2 * L / 2, .035 + R.normal( 0, .0015 ) ), ( .176, ( b - a ) * L / 2, .028 ), 0, 0, 1 )
# foredeck: a crowned skin from the windscreen to the bow
use( 'paint' ); V, F, U = [], [], []; Q = [ t for t in np.linspace( .36, .985, 16 ) ]; m = 9
for t in Q:
	for j in range( m ): q = j / ( m - 1 ) * 2 - 1; V.append( ( half( t ) * .985 * q, -t * L / 2, rail( t ) + .002 + .075 * ( 1 - q * q ) * ( 1 - max( 0, t - .7 ) * 2 ) ) ); U.append( ( t * L / 2, half( t ) * q ) )
F = [ ( i * m + j, i * m + j + 1, ( i + 1 ) * m + j + 1, ( i + 1 ) * m + j ) for i in range( len( Q ) - 1 ) for j in range( m - 1 ) ]; parts.append( mesh( 'd', V, F, U, None, True ) )
t = .36; h = half( t ) * .985; V = [ ( h * q, -t * L / 2 + .001, rail( t ) + .075 * ( 1 - q * q ) ) for q in np.linspace( -1, 1, 9 ) ]; n = len( V ); V += [ ( v[ 0 ] / h * ( wide( t, .03 ) + .03 ), v[ 1 ], .03 ) for v in V ]; parts.append( mesh( 'b', V, [ ( i + 1, i, i + n, i + n + 1 ) for i in range( n - 1 ) ], [ ( v[ 0 ], v[ 2 ] ) for v in V ] ) )
# console and its dials
Y = -t * L / 2; box( ( -.44, Y + .13, .60 ), ( .72, .26, .30 ), 0, -.32, 0 ); use( 'steel' )
for x, r in ( ( -.66, .048 ), ( -.53, .058 ), ( -.38, .048 ) ): pipe( [ ( x, Y + .25, .705 ), ( x, Y + .295, .69 ) ], r, 20 )
for x in np.linspace( -.26, -.14, 4 ): pipe( [ ( x, Y + .26, .66 ), ( x, Y + .30, .645 ) ], .009, 8 )
pipe( [ ( -.86, Y + .42, .62 ), ( -.86, Y + .42, .74 ), ( -.86, Y + .36, .86 ) ], .012, 8 ); use( 'rubber' ); pipe( [ ( -.86, Y + .375, .83 ), ( -.86, Y + .345, .89 ) ], .024, 10 ); use( 'paint' ); box( ( -.88, Y + .42, .60 ), ( .10, .20, .14 ) )
# windscreen: three panes in a steel frame leaning back
z0, z1 = rail( t ) + .05, rail( t ) + .50; C = [ ( -.94, Y - .02 ), ( -.62, Y - .36 ), ( 0, Y - .44 ), ( .62, Y - .36 ), ( .94, Y - .02 ) ]; low = [ ( x, y, z0 + .02 * ( 1 - abs( x ) ) ) for x, y in C ]; top = [ ( x * .95, y + .20, z1 ) for x, y in C ]
use( 'steel' ); pipe( low, .015, 8 ); pipe( top, .017, 8 ); [ pipe( [ low[ i ], top[ i ] ], .013, 8 ) for i in range( 5 ) ]; use( 'glass' )
for i in range( 4 ): V = [ low[ i ], low[ i + 1 ], top[ i + 1 ], top[ i ] ]; parts.append( mesh( 'g', V, [ ( 0, 1, 2, 3 ) ], [ ( 0, 0 ), ( .7, 0 ), ( .7, .5 ), ( 0, .5 ) ] ) )
# seats: a rounded cushion and back on a steel foot; the bench across the stern
def cushion( c, d, pitch=0. ):
	use( 'leather' ); n = 10; V, F, U = [], [], []; cx, sx = math.cos( pitch ), math.sin( pitch )
	for i in range( n + 1 ):
		for j in range( n * 2 ): a, b = ( i / n - .5 ) * math.pi, j / ( n * 2 ) * 2 * math.pi; g = lambda v: math.copysign( abs( v ) ** .32, v ); p = np.array( ( g( math.cos( a ) ) * g( math.cos( b ) ) * d[ 0 ] / 2, g( math.cos( a ) ) * g( math.sin( b ) ) * d[ 1 ] / 2, g( math.sin( a ) ) * d[ 2 ] / 2 ) ); V.append( ( c[ 0 ] + p[ 0 ], c[ 1 ] + p[ 1 ] * cx - p[ 2 ] * sx, c[ 2 ] + p[ 1 ] * sx + p[ 2 ] * cx ) ); U.append( ( p[ 0 ] + p[ 2 ], p[ 1 ] + p[ 2 ] ) )
	F = [ ( i * 2 * n + j, i * 2 * n + ( j + 1 ) % ( 2 * n ), ( i + 1 ) * 2 * n + ( j + 1 ) % ( 2 * n ), ( i + 1 ) * 2 * n + j ) for i in range( n ) for j in range( 2 * n ) ]; parts.append( mesh( 'q', V, F, U, None, True ) )
for x in ( -.44, .44 ): cushion( ( x, .06, .44 ), ( .50, .48, .12 ) ); cushion( ( x, .34, .72 ), ( .50, .10, .50 ), -.16 ); use( 'steel' ); pipe( [ ( x, .06, .05 ), ( x, .06, .39 ) ], .045, 12 ); pipe( [ ( x, .06, .045 ), ( x, .06, .062 ) ], .17, 20 ); [ pipe( [ ( x + d, .24, .40 ), ( x + d, .33, .60 ) ], .012, 6 ) for d in ( -.18, .18 ) ]
use( 'paint' ); box( ( 0, 2.42, .22 ), ( 1.62, .46, .36 ), 0, 0, 0 ); cushion( ( 0, 2.42, .44 ), ( 1.70, .46, .10 ) )
# cleats, lamp, coil of rope place, jerrycan, engine well board
use( 'steel' )
for x, y, z in ( ( 0, -2.72, rail( .85 ) + .06 ), ( -.88, 2.85, rail( -.9 ) + .03 ), ( .88, 2.85, rail( -.9 ) + .03 ) ): pipe( [ ( x, y - .09, z + .05 ), ( x, y + .09, z + .05 ) ], .012, 8 ); [ pipe( [ ( x, y + d, z - .01 ), ( x, y + d, z + .05 ) ], .010, 6 ) for d in ( -.035, .035 ) ]
for sd in ( -1, 1 ): pipe( [ ( sd * .30, -2.70, rail( .85 ) + .04 ), ( sd * .52, -2.10, rail( .66 ) + .22 ), ( sd * .80, -1.35, rail( .42 ) + .22 ), ( sd * .90, -1.22, rail( .38 ) + .02 ) ], .013, 8 )
pipe( [ ( 0, -1.62, .82 ), ( 0, -1.62, .98 ) ], .012, 8 ); pipe( [ ( 0, -1.70, 1.02 ), ( 0, -1.54, 1.02 ) ], .062, 16 ); use( 'paint' ); box( ( .62, 1.72, .22 ), ( .18, .36, .34 ) ); box( ( 0, 3.03, .40 ), ( .60, .10, .52 ), 0, 0, 0 )
hull = done( 'hull' )
# outboard: pivot at the transom bracket; cowl, leg, cavitation plate, gearcase, skeg
def lathe( P, squash=1. ):  # rings ( y, z, halfwidth, halflength ), a rounded box in plan
	V, F, U = [], [], []; n = 20
	for y, z, w, l in P:
		for j in range( n ): b = j / n * 2 * math.pi; g = lambda v: math.copysign( abs( v ) ** .62, v ); V.append( ( g( math.cos( b ) ) * w, y + g( math.sin( b ) ) * l, z ) ); U.append( ( b * w, z ) )
	F = [ ( i * n + j, i * n + ( j + 1 ) % n, ( i + 1 ) * n + ( j + 1 ) % n, ( i + 1 ) * n + j ) for i in range( len( P ) - 1 ) for j in range( n ) ] + [ tuple( range( n ) )[ ::-1 ], tuple( range( ( len( P ) - 1 ) * n, len( P ) * n ) ) ]; parts.append( mesh( 'l', V, F, U, None, True ) )
use( 'cowl' ); lathe( [ ( .20, .16, .13, .20 ), ( .20, .20, .185, .275 ), ( .20, .34, .20, .295 ), ( .205, .50, .195, .285 ), ( .22, .60, .17, .25 ), ( .235, .655, .12, .19 ), ( .24, .67, .05, .09 ) ] ); use( 'steel' ); lathe( [ ( .20, -.52, .045, .115 ), ( .20, -.10, .055, .125 ), ( .20, .16, .10, .17 ) ] ); lathe( [ ( .22, -.485, .02, .05 ), ( .23, -.48, .11, .20 ), ( .23, -.468, .11, .20 ), ( .22, -.463, .02, .05 ) ] ); lathe( [ ( .21, -.98, .006, .05 ), ( .21, -.80, .012, .11 ), ( .20, -.70, .030, .10 ), ( .20, -.50, .040, .11 ) ] )
G = [ ( -.06, .008 ), ( -.02, .035 ), ( .06, .052 ), ( .20, .056 ), ( .34, .050 ), ( .40, .042 ) ]; pipe( [ ( 0, y, -.74 ) for y, r in G ], [ r for y, r in G ], 14 ); box( ( 0, .02, .02 ), ( .22, .10, .34 ) ); [ box( ( d, -.05, .05 ), ( .04, .14, .26 ) ) for d in ( -.10, .10 ) ]
motor = done( 'motor' )
use( 'steel' ); pipe( [ ( 0, 0, 0 ), ( 0, .07, 0 ), ( 0, .11, 0 ) ], [ .042, .036, .012 ], 14 )
for k in range( 3 ):
	V, F, U = [], [], []; a0 = k * 2 * math.pi / 3
	for i in range( 7 ):
		r = .03 + i / 6 * .125; w = .055 * math.sin( min( 1, i / 6 * .86 + .22 ) * math.pi ) ** .6 + .01; tw = .95 - i / 6 * .45
		for q in ( -1, 0, 1 ): a = a0 + q * w * math.cos( tw ) / r * .8 + i * .03; V.append( ( math.cos( a ) * r, .035 + q * w * math.sin( tw ), math.sin( a ) * r ) ); U.append( ( r, q * w ) )
	F = [ ( i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3 ) for i in range( 6 ) for j in range( 2 ) ]; F += [ f[ ::-1 ] for f in [ tuple( v + len( V ) for v in f ) for f in F ] ]; V2 = V + [ ( v[ 0 ], v[ 1 ] + .004, v[ 2 ] ) for v in V ]; parts.append( mesh( 'v', V2, F, U + U, None, True ) )
prop = done( 'prop' )
use( 'rubber' ); n = 28; pipe( [ ( math.cos( a ) * .185, math.sin( a ) * .185, 0 ) for a in np.linspace( 0, 2 * math.pi, n + 1 ) ], .0145, 10, False ); use( 'steel' ); [ pipe( [ ( 0, 0, -.03 ), ( math.cos( a ) * .09, math.sin( a ) * .09, -.012 ), ( math.cos( a ) * .182, math.sin( a ) * .182, 0 ) ], [ .013, .010, .008 ], 8 ) for a in ( math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 - 2.094 ) ]; pipe( [ ( 0, 0, -.22 ), ( 0, 0, .008 ) ], [ .018, .030 ], 12 )
wheel = done( 'wheel' )
for o in ( hull, motor, prop, wheel ): o.data.update()
bpy.ops.object.select_all( action='SELECT' ); bpy.ops.export_scene.gltf( filepath=A[ 0 ], export_format='GLB', export_tangents=True, export_yup=True )
if len( A ) > 1:
	from mathutils import Vector; sc = bpy.context.scene; col = dict( paint=( .10, .17, .20 ), deck=( .3, .2, .12 ), steel=( .5, .5, .5 ), rubber=( .03, .03, .03 ), glass=( .6, .7, .7 ), leather=( .22, .10, .05 ), cowl=( .5, .08, .05 ) )
	for k, c in col.items(): M[ k ].use_nodes = True; b = M[ k ].node_tree.nodes[ 'Principled BSDF' ]; b.inputs[ 0 ].default_value = ( *c, 1 ); b.inputs[ 'Roughness' ].default_value = .4; b.inputs[ 'Metallic' ].default_value = float( k == 'steel' ); b.inputs[ 'Alpha' ].default_value = .3 if k == 'glass' else 1.
	motor.location = ( 0, 3.28, .42 ); prop.location = ( 0, 3.28 + .40, .42 - .74 ); wheel.location = ( -.44, Y + .40, .82 ); wheel.rotation_euler = ( -1.05, 0, 0 ); cam = bpy.data.cameras.new( 'c' ); co = bpy.data.objects.new( 'c', cam ); sc.collection.objects.link( co ); sc.camera = co; l = bpy.data.objects.new( 's', bpy.data.lights.new( 's', 'SUN' ) ); l.data.energy = 4; l.rotation_euler = ( .7, .3, .4 ); sc.collection.objects.link( l ); sc.world = bpy.data.worlds.new( 'w' ); sc.world.use_nodes = True; sc.world.node_tree.nodes[ 'Background' ].inputs[ 0 ].default_value = ( .5, .6, .7, 1 ); sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.render.resolution_x, sc.render.resolution_y = 800, 520
	for i, p in enumerate( ( ( 4.6, -5.4, 3.2 ), ( -3.6, 6.4, 3.0 ), ( 6.5, .4, .5 ) ) ): co.location = Vector( p ) * 1.25; co.rotation_euler = ( Vector( ( 0, .1, .2 ) ) - co.location ).to_track_quat( '-Z', 'Y' ).to_euler(); sc.render.filepath = A[ 1 ].replace( '.png', f'{ i }.png' ); bpy.ops.render.render( write_still=True )
