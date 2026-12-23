# Everything that grows under water, as meshes.  blender -b -P weed.py -- out.glb
# Colour: r = how far up the plant ( 0 is fast to the ground ), g = loose edge that flutters, b = own phase
import bpy, sys, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
OUT = sys.argv[ sys.argv.index( '--' ) + 1 ]; bpy.ops.wm.read_factory_settings( use_empty = True )
BOX = dict( eel = ( 0, 0, 256, 2048 ), kelp = ( 256, 0, 768, 2048 ), blade = ( 1024, 0, 384, 1024 ), foil = ( 1408, 0, 640, 640 ), pond = ( 1024, 1024, 320, 640 ), stipe = ( 1344, 1024, 128, 1024 ), bulb = ( 1472, 1024, 320, 320 ), wrack = ( 2048, 0, 1024, 1024 ), red = ( 3072, 0, 1024, 1024 ), ulva = ( 2048, 1024, 1024, 1024 ) )
def uv( k, u, t ): x, y, w, h = BOX[ k ]; return ( ( x + 1 + u * ( w - 2 ) ) / 4096, 1 - ( y + h - 1 - t * ( h - 2 ) ) / 2048 )
Z = Vector( ( 0, 0, 1 ) )
class Net:
    def __init__( s ): s.V, s.F, s.U, s.C, s.N = [], [], [], [], []
    def grid( s, P, k, W, ph, u0 = 0., u1 = 1., t0 = 0., t1 = 1., flip = None ):  # P[ row ][ col ] points; W[ row ][ col ] = ( bend, flutter )
        n, m = len( P ), len( P[ 0 ] ); o = len( s.V )
        for i in range( n ):
            for j in range( m ): s.V.append( P[ i ][ j ] ); s.U.append( uv( k, u0 + ( u1 - u0 ) * j / ( m - 1 ), t0 + ( t1 - t0 ) * i / ( n - 1 ) ) ); s.C.append( ( W[ i ][ j ][ 0 ], W[ i ][ j ][ 1 ], ph ) )
        for i in range( n - 1 ):
            for j in range( m - 1 ): a = o + i * m + j; s.F.append( ( a, a + 1, a + m + 1, a + m ) )
    def make( s, name ):
        me = bpy.data.meshes.new( name ); me.from_pydata( s.V, [], s.F ); l = me.uv_layers.new( name = 'UVMap' ); c = me.color_attributes.new( 'Color', 'FLOAT_COLOR', 'POINT' )
        for i, q in enumerate( s.C ): c.data[ i ].color = ( q[ 0 ], q[ 1 ], q[ 2 ], 1 )
        for q in me.loops: l.data[ q.index ].uv = s.U[ q.vertex_index ]
        me.polygons.foreach_set( 'use_smooth', [ True ] * len( me.polygons ) ); me.update(); o = bpy.data.objects.new( name, me ); m = bpy.data.materials.get( 'weed' ) or bpy.data.materials.new( 'weed' ); me.materials.append( m ); bpy.context.collection.objects.link( o ); print( name, len( s.V ), 'points', sum( len( f ) - 2 for f in s.F ), 'triangles', 'height %.2f' % max( v[ 2 ] for v in s.V ) )
def path( r, p, d, L, n, bend, wob, droop = 0. ):  # a line that grows from p along d
    P = [ Vector( p ) ]; D = [ Vector( d ).normalized() ]; b = Vector( ( bend[ 0 ], bend[ 1 ], 0 ) )
    for i in range( n ): d = ( D[ -1 ] + ( b - Z * droop * ( i / n ) ) / n + Vector( r.normal( 0, wob, 3 ) ) ).normalized(); P.append( P[ -1 ] + d * L / n ); D.append( d )
    return P, D
def ribbon( N, r, k, P, D, w, cross, ph, lo, hi, side = None, frill = 0., waves = 6., twist = 0., cup = 0., t0 = 0., t1 = 1., prof = None, flut = 1. ):
    n = len( P ); side = Vector( side ) if side else Vector( ( r.normal(), r.normal(), 0 ) ); G, W = [], []; f = r.random() * 6
    for i in range( n ):
        t = i / ( n - 1 ); d = D[ i ]; x = ( side - d * side.dot( d ) ).normalized(); x = Quaternion( d, twist * t ) @ x; y = d.cross( x ); ww = w * ( prof( t ) if prof else 1. ); g, q = [], []
        for j in range( cross ): u = j / ( cross - 1 ) * 2 - 1; z = cup * ww * ( u * u - .4 ) + frill * u * u * abs( u ) * math.sin( t * waves * 6.283 + f + ( 1.7 if u > 0 else 0 ) ) * min( 1, t * 5 ) + frill * .3 * math.sin( t * waves * 2.3 + f * 2 ) * min( 1, t * 4 ); g.append( tuple( P[ i ] + x * u * ww + y * z ) ); q.append( ( lo + ( hi - lo ) * t, min( 1., abs( u ) * flut * min( 1, t * 3 ) ) ) )
        G.append( g ); W.append( q )
    N.grid( G, k, W, ph, t0 = t0, t1 = t1 )
def tube( N, P, D, r0, r1, sides, ph, lo, hi, k = 'stipe', reps = 1. ):
    n = len( P ); G, W = [], []; x = D[ 0 ].orthogonal().normalized()
    for i in range( n ): t = i / ( n - 1 ); d = D[ i ]; x = ( x - d * x.dot( d ) ).normalized(); y = d.cross( x ); q = r0 + ( r1 - r0 ) * t; G.append( [ tuple( P[ i ] + ( x * math.cos( a ) + y * math.sin( a ) ) * q ) for a in [ j / sides * 6.2832 for j in range( sides + 1 ) ] ] ); W.append( [ ( lo + ( hi - lo ) * t, 0. ) ] * ( sides + 1 ) )
    N.grid( G, k, W, ph )
def bulb( N, p, d, L, R, ph, b, rings = 4, sides = 6 ):
    P, D, pr = [], [], []
    G, W = [], []; x = d.orthogonal().normalized(); y = d.cross( x )
    for i in range( rings + 1 ): t = i / rings; q = R * math.sin( math.pi * ( .04 + .92 * t ) ) ** .7; G.append( [ tuple( p + d * L * t + ( x * math.cos( a ) + y * math.sin( a ) ) * q ) for a in [ j / sides * 6.2832 for j in range( sides + 1 ) ] ] ); W.append( [ ( b, 0. ) ] * ( sides + 1 ) )
    N.grid( G, 'bulb', W, ph )
def feet( N, r, R, n, ph ):  # holdfast: fingers that grip the stone
    for i in range( n ): a = i / n * 6.2832 + r.normal( 0, .2 ); d = Vector( ( math.cos( a ), math.sin( a ), -.35 ) ); P, D = path( r, ( 0, 0, R * .55 ), d, R * r.uniform( .9, 1.4 ), 3, ( 0, 0 ), .10, 1.0 ); tube( N, P, D, R * .16, R * .05, 4, ph, 0, 0 )
def out( r, tilt ): a = r.random() * 6.2832; return a, Vector( ( math.cos( a ) * math.sin( tilt ), math.sin( a ) * math.sin( tilt ), math.cos( tilt ) ) )
def eel( name, seed, n, w, segs ):
    r = np.random.default_rng( seed ); N = Net()
    for i in range( n ): a, d = out( r, r.uniform( .03, .32 ) ); q = r.uniform( 0, .10 ); L = r.uniform( .42, 1. ) ** .8; P, D = path( r, ( math.cos( a ) * q, math.sin( a ) * q, -.02 ), d, L, segs, ( math.cos( a ) * r.uniform( .1, 1.3 ), math.sin( a ) * r.uniform( .1, 1.3 ) ), .085, r.uniform( 0, .9 ) ); ribbon( N, r, 'eel', P, D, w * r.uniform( .62, .95 ), 2 if w > .012 else 3, r.random(), 0, L, side = ( -math.sin( a ), math.cos( a ), 0 ), twist = r.normal( 0, 1.1 ), cup = .3 )
    N.make( name )
def kelp( name, seed, n, cross, segs, far ):
    r = np.random.default_rng( seed ); N = Net()
    for i in range( n ):
        a, d = out( r, r.uniform( .10, .5 ) ); s = r.uniform( .10, .34 ); b = ( math.cos( a ) * .5, math.sin( a ) * .5 ); L = r.uniform( 1.0, 1.75 ); T = L + s; P, D = path( r, ( math.cos( a ) * .03, math.sin( a ) * .03, 0 ), d, s, 4, b, .03 ); ph = r.random()
        if not far: tube( N, P, D, .011, .008, 5, ph, 0, s / T )
        Q, E = path( r, P[ -1 ], D[ -1 ], L, segs, ( b[ 0 ] * 2.4, b[ 1 ] * 2.4 ), .05, 1.15 ); ribbon( N, r, 'kelp', Q, E, r.uniform( .085, .135 ), cross, ph, s / T, 1., side = ( -math.sin( a ), math.cos( a ), 0 ), frill = 0. if far else r.uniform( .022, .04 ), waves = L * r.uniform( 4.2, 6. ), twist = r.normal( 0, .7 ), cup = .18 )
    if not far: feet( N, r, .07, 9, 0. )
    N.make( name )
def tall( name, seed, stems, step, segs, cross, balls, far ):  # 8 m; the shader makes it as tall as the water is deep and lays the rest along the surface
    r = np.random.default_rng( seed ); N = Net(); H = 8.
    for i in range( stems ):
        a, d = out( r, .05 ); ph = r.random(); n = 9 if far else 30; P, D = [], []; q = r.uniform( .03, .12 ); f = r.random() * 6; top = H * r.uniform( .82, 1.12 )
        for j in range( n + 1 ): t = j / n; P.append( Vector( ( math.cos( a + t * 3.1 ) * q * ( .3 + t * 1.6 ) + .10 * math.sin( t * 7 + f ), math.sin( a + t * 3.1 ) * q * ( .3 + t * 1.6 ) + .10 * math.cos( t * 6 + f ), t * top ) ) )
        for j in range( n + 1 ): D.append( ( P[ min( j + 1, n ) ] - P[ max( j - 1, 0 ) ] ).normalized() )
        tube( N, P, D, .012 if not far else .02, .006 if not far else .012, 4 if not far else 3, ph, 0., top / H )
        h = .5 + r.random() * step; s = 0
        while h < top:
            t = h / top * n; j = min( int( t ), n - 1 ); p = P[ j ].lerp( P[ j + 1 ], t - j ); s += 1; b = a + s * 2.4 + r.normal( 0, .4 ); up = r.uniform( .2, .9 ); e = Vector( ( math.cos( b ), math.sin( b ), up ) ).normalized(); L = r.uniform( .34, .56 ) * ( 1.5 if far else 1. ) * ( .6 + .4 * min( 1, h / 2 ) ); k = h / H
            if balls: bulb( N, p, e, .055, .0125, ph, k )
            Q, E = path( r, p + e * ( .05 if balls else 0 ), e, L, segs, ( math.cos( b ) * .3, math.sin( b ) * .3 ), .05, r.uniform( .3, 1.1 ) ); ribbon( N, r, 'blade', Q, E, L * ( .105 if not far else .14 ), cross, r.random(), k, k, frill = .010 if not far else 0., waves = 3.2, twist = r.normal( 0, .8 ), cup = .25 ); 
            h += step * r.uniform( .75, 1.25 ) * ( 1. if h < top * .72 else .5 )
    if not far: feet( N, r, .15, 12, 0. )
    N.make( name )
def cards( name, seed, k, n, size, cross, segs, spread, cup, frill ):  # flat branching fronds, each bent its own way
    r = np.random.default_rng( seed ); N = Net()
    for i in range( n ): a, d = out( r, r.uniform( .15, spread ) ); L = size * r.uniform( .7, 1.1 ); P, D = path( r, ( math.cos( a ) * size * .07, math.sin( a ) * size * .07, -.01 ), d, L, segs, ( math.cos( a ) * .8, math.sin( a ) * .8 ), .05, .5 ); ribbon( N, r, k, P, D, L * .5, cross, r.random(), 0., 1., side = ( -math.sin( a ) + r.normal( 0, .5 ), math.cos( a ) + r.normal( 0, .5 ), 0 ), cup = cup * r.choice( [ -1, 1 ] ), frill = frill * L, waves = 1.6, twist = r.normal( 0, .5 ) )
    N.make( name )
def ulva( name, seed, n, m ):
    r = np.random.default_rng( seed ); N = Net()
    for i in range( n ):
        a, d = out( r, r.uniform( .4, 1.1 ) ); L = r.uniform( .16, .30 ); s = Vector( ( -math.sin( a ), math.cos( a ), 0 ) ); y = d.cross( s ); f = r.random( 6 ) * 6; G, W = [], []
        for p in range( m ):
            g, q = [], []
            for c in range( m ): u, t = c / ( m - 1 ) * 2 - 1, p / ( m - 1 ); e = max( abs( u ), t ) ; z = L * ( .13 * math.sin( u * 5 + f[ 0 ] + t * 4 ) + .10 * math.sin( t * 9 + f[ 1 ] - u * 3 ) + .07 * math.sin( u * 13 + f[ 2 ] ) * e + .06 * math.sin( t * 15 + f[ 3 ] ) * abs( u ) ); g.append( tuple( Vector( ( math.cos( a ) * .03, math.sin( a ) * .03, 0 ) ) + s * u * L * .55 * ( .35 + .65 * min( 1, t * 2.2 ) ) + d * t * L + y * z * min( 1, t * 3 ) ) ); q.append( ( t, e * t ) )
            G.append( g ); W.append( q )
        N.grid( G, 'ulva', W, r.random() )
    N.make( name )
def foil( name, seed, n, far ):
    r = np.random.default_rng( seed ); N = Net()
    for i in range( n ):
        a, d = out( r, r.uniform( .05, .35 ) ); L = r.uniform( .6, 1. ); w = r.uniform( .034, .046 ) * ( 1.5 if far else 1. ); k = max( 2, round( L / ( w * 2 ) / ( 3 if far else 1 ) ) ); P, D = path( r, ( math.cos( a ) * .06, math.sin( a ) * .06, -.02 ), d, L, k, ( math.cos( a ) * .4, math.sin( a ) * .4 ), .04 ); ph = r.random()
        for z in range( 1 if far else 2 ):
            s = Vector( ( math.cos( a + z * 1.571 ), math.sin( a + z * 1.571 ), 0 ) )
            for j in range( k ):
                G = []; 
                for e in ( j, j + 1 ): x = ( s - D[ e ] * s.dot( D[ e ] ) ).normalized() * w * ( 1 - .55 * ( e / k ) ** 3 ); G.append( [ tuple( P[ e ] - x ), tuple( P[ e ] ), tuple( P[ e ] + x ) ] )
                N.grid( G, 'foil', [ [ ( L * e / k, .5 ), ( L * e / k, 0 ), ( L * e / k, .5 ) ] for e in ( j, j + 1 ) ], ph )
    N.make( name )
def pond( name, seed, n, far ):  # 1.5 m; its last leaves lie on the surface
    r = np.random.default_rng( seed ); N = Net(); H = 1.5; pr = lambda t: 1.
    for i in range( n ):
        a, d = out( r, r.uniform( .02, .2 ) ); top = H * r.uniform( .9, 1.15 ); k = 4 if far else 10; P, D = path( r, ( math.cos( a ) * .08, math.sin( a ) * .08, -.02 ), d, top, k, ( 0, 0 ), .05 ); ph = r.random()
        if not far: tube( N, P, D, .0026, .0020, 3, ph, 0, top / H )
        h, s = .22, 0
        while h < top * .98:
            t = h / top * k; j = min( int( t ), k - 1 ); p = P[ j ].lerp( P[ j + 1 ], t - j ); s += 1; b = a + s * 2.6; e = Vector( ( math.cos( b ), math.sin( b ), .75 if h < top * .85 else .06 ) ).normalized(); L = r.uniform( .085, .13 ) * ( 1.35 if far else 1 ); Q, E = path( r, p, e, L, 1 if far else 3, ( 0, 0 ), .03, .5 if h < top * .85 else .0 ); ribbon( N, r, 'pond', Q, E, L * .24, 2 if far else 3, r.random(), h / H, h / H, side = ( -math.sin( b ), math.cos( b ), 0 ), cup = .3 ); h += r.uniform( .09, .15 ) * ( 2.2 if far else 1 ) * ( 1 if h < top * .8 else .45 )
    N.make( name )
eel( 'eel_0', 1, 24, .0060, 7 ); eel( 'eel_1', 2, 20, .0065, 7 ); eel( 'eel_far', 3, 9, .013, 3 ); kelp( 'kelp_0', 4, 4, 7, 20, False ); kelp( 'kelp_1', 5, 3, 7, 20, False ); kelp( 'kelp_far', 6, 3, 2, 6, True ); tall( 'tall_0', 7, 3, .30, 5, 3, True, False ); tall( 'tall_far', 8, 2, .62, 2, 2, False, True )
cards( 'wrack_0', 9, 'wrack', 7, .36, 4, 6, 1.1, .35, .05 ); cards( 'wrack_far', 10, 'wrack', 3, .36, 2, 2, 1.0, .0, 0. ); cards( 'red_0', 11, 'red', 6, .22, 4, 5, 1.0, .35, .06 ); cards( 'red_far', 12, 'red', 3, .22, 2, 2, .9, 0., 0. ); ulva( 'ulva_0', 13, 5, 9 ); ulva( 'ulva_far', 14, 3, 4 ); foil( 'foil_0', 15, 6, False ); foil( 'foil_far', 16, 4, True ); pond( 'pond_0', 17, 5, False ); pond( 'pond_far', 18, 3, True )
bpy.ops.export_scene.gltf( filepath = OUT, export_format = 'GLB', export_yup = True, export_vertex_color = 'ACTIVE', export_all_vertex_colors = True, export_animations = False )
