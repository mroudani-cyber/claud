# Broadleaf trees and bushes grown branch by branch, dressed with scanned leaf sprays; fir branches rebuilt as clean tubes.
#   blender -b -P grow_trees.py
import bpy, os, math, numpy as np
from mathutils import Vector
G = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/models/' )
UP = np.array( ( 0, 0, 1. ) ); nrm = lambda v: v / max( np.linalg.norm( v ), 1e-9 )
# leaf sprays: material, u0, u1, v0, v1 (from the top), stem at bottom (0) / left (1) / right (2), size along the stem, width
SPRAY = { 'oak': [ ( 'spray_a', 0, 1, 0, 1, 0, 1.0, .64 ) ], 'frond': [ ( 'spray_b', 0, 1, 0, 1, 0, 1.0, .64 ) ] }  # from sprays.py
class Grow:
	def __init__( s, seed ): s.r = np.random.default_rng( seed ); s.V, s.F, s.U, s.C, s.N, s.M = [], [], [], [], [], []; s.tips = []; s.H = 1.; s.n = 0
	def tube( s, P, R, sides, mat, flex, fine=1, size=.8, tip=False ):  # fine: rings between two points of the stem
		P = np.array( P, float ); R = np.array( R, float ); ph = s.r.random(); n0 = len( P ) - 1
		if fine > 1:  # a curve through the points, not a row of straight pipes
			E = np.vstack( ( 2 * P[ 0 ] - P[ 1 ], P, 2 * P[ -1 ] - P[ -2 ] ) ); Q, S = [], []
			for k in range( n0 ):
				a, b, c, d = E[ k:k + 4 ]
				for t in np.arange( fine ) / fine: Q.append( .5 * ( 2 * b + ( c - a ) * t + ( 2 * a - 5 * b + 4 * c - d ) * t * t + ( 3 * b - a - 3 * c + d ) * t ** 3 ) ); S.append( R[ k ] + ( R[ k + 1 ] - R[ k ] ) * t )
			P = np.array( Q + [ P[ -1 ] ] ); R = np.array( S + [ R[ -1 ] ] )
		if tip: P = np.vstack( ( P, P[ -1 ] + nrm( P[ -1 ] - P[ -2 ] ) * R[ -1 ] * 2.2 ) ); R = np.append( R, R[ -1 ] * .12 )
		# bark at its own scale: whole pictures round a thick limb; round a thin one half a turn forth and half a turn back, so no seam shows and nothing is stretched
		c0 = R[ 0 ] * 2 * math.pi; whole = c0 > size * .8; rep = max( 1, round( c0 / size ) ); pic = c0 / rep if whole else min( size, max( c0 * 2.4, .10 ) ); sides += 0 if whole else sides % 2
		x = nrm( np.cross( nrm( P[ 1 ] - P[ 0 ] ), ( .3, .9, .1 ) ) ); b0 = s.n; v_ = ph * 3; wob = .05 if fine > 1 else 0.
		for k in range( len( P ) ):
			d = nrm( P[ min( k + 1, len( P ) - 1 ) ] - P[ max( k - 1, 0 ) ] ); x = nrm( x - d * np.dot( x, d ) ); y = np.cross( d, x ); f = max( R[ k ] / R[ 0 ], .3 ); v_ += np.linalg.norm( P[ k ] - P[ k - 1 ] ) / ( pic * f ) if k else 0
			for j in range( sides + 1 ):
				a = 2 * math.pi * ( j % sides ) / sides; n = x * math.cos( a ) + y * math.sin( a ); w = 1 + wob * ( math.sin( 2 * a + k * 1.7 + ph * 9 ) + .7 * math.sin( 3 * a - k * 2.3 + ph * 17 ) ); s.V.append( P[ k ] + n * R[ k ] * w ); s.N.append( n ); s.U.append( ( j / sides * rep if whole else min( j, sides - j ) / sides * c0 / pic, v_ ) ); s.C.append( ( max( P[ k ][ 2 ] / s.H, 0 ) ** 1.6, flex * k / len( P ), ph, .55 + .45 * min( 1, max( 0, 1 - P[ k ][ 2 ] / s.H * 1.3 ) ) ) )
		for k in range( len( P ) - 1 ):
			for j in range( sides ): a = b0 + k * ( sides + 1 ) + j; s.F.append( ( a, a + 1, a + sides + 2, a + sides + 1 ) ); s.M.append( mat )
		s.n += len( P ) * ( sides + 1 )
	def trunk( s, P, R, sides, mat, root=.7 ):  # a stem that spreads into its roots and goes well under the ground
		P = np.array( P, float ); R = np.array( R, float ); z = P[ :, 2 ]; hs = [ -.7, -.05, .10, .26, .5, .9, 1.5 ] if s.H > 7 else [ -.4, .0, .12, .35 ]; hs = [ q for q in hs ] + [ q for q in z if q > hs[ -1 ] * 1.25 ]; C = [ np.array( ( np.interp( q, z, P[ :, 0 ] ), np.interp( q, z, P[ :, 1 ] ), q ) ) for q in hs ]; r0 = float( np.interp( 1., z, R ) ); ph = s.r.random( 4 ) * 6.28; b0 = s.n; rep = max( 1, round( r0 * 6.28 / .8 ) ); pic = r0 * 6.28 / rep; L = 0.; n_ = int( s.r.integers( 4, 7 ) )
		for k, q in enumerate( hs ):
			rr = min( float( np.interp( q, z, R ) ), r0 * 1.12 ) if q < 1.2 else float( np.interp( q, z, R ) ); fl = root * math.exp( -max( q, 0 ) / ( r0 * 1.15 ) ) * ( 1.25 if q < 0 else 1 ); L += np.linalg.norm( C[ k ] - C[ k - 1 ] ) if k else 0; row = []
			for j in range( sides + 1 ):
				a = 2 * math.pi * ( j % sides ) / sides; lobe = max( 0, .5 + .5 * math.cos( n_ * a + ph[ 0 ] ) ) ** 1.5 * .8 + .35 * ( .5 + .5 * math.cos( 2 * a + ph[ 1 ] ) ); w = 1 + .045 * math.sin( 3 * a + ph[ 2 ] + q * .5 ) + .03 * math.sin( 5 * a + ph[ 3 ] - q * .8 ); v = C[ k ] + np.array( ( math.cos( a ), math.sin( a ), 0 ) ) * rr * w * ( 1 + fl * lobe ); s.V.append( v ); s.N.append( nrm( np.array( ( math.cos( a ), math.sin( a ), .45 * fl ) ) ) ); s.U.append( ( j / sides * rep, L / pic ) ); s.C.append( ( max( q / s.H, 0 ) ** 1.6, 0., ph[ 0 ] / 6.28, .45 + .55 * min( 1, max( q, 0 ) / 1.2 ) if q < s.H * .4 else .85 - .3 * q / s.H ) )
		for k in range( len( hs ) - 1 ):
			for j in range( sides ): a = b0 + k * ( sides + 1 ) + j; s.F.append( ( a, a + 1, a + sides + 2, a + sides + 1 ) ); s.M.append( mat )
		s.n += len( hs ) * ( sides + 1 )
	def branch( s, p, d, L, r, segs, wob, lift ):
		P = [ np.array( p, float ) ]; R = [ r ]; d = nrm( np.array( d, float ) )
		for k in range( segs ): d = nrm( d + s.r.normal( 0, wob, 3 ) + UP * lift ); P.append( P[ -1 ] + d * L / segs ); R.append( r * ( 1 - .72 * ( k + 1 ) / segs ) )
		return P, R
	def card( s, p, d, size, mats, kind, mid, ext ):
		q = SPRAY[ kind ][ s.r.integers( len( SPRAY[ kind ] ) ) ]; m, u0, u1, v0, v1, st, l, w = q; d = nrm( d ); f = nrm( np.cross( d, s.r.normal( 0, 1, 3 ) + UP * .4 ) ); up = np.cross( f, d ); up *= np.sign( up[ 2 ] ) or 1; f = np.cross( d, up ); ph = s.r.random(); b = s.n; bend = .18 * size
		for i, t in enumerate( ( 0, .5, 1. ) ):
			for j, x in enumerate( ( -.5, .5 ) ):
				v = p + d * ( t - .04 ) * l * size + f * x * w * size - UP * bend * t * t - up * abs( x ) * .16 * size * ( .4 + t ); s.V.append( v ); o = ( v - mid ) / ext; e = min( np.linalg.norm( o ), 1.15 ); n = nrm( nrm( o + ( 0, 0, .25 ) ) * .8 + up * .45 ); s.N.append( n )
				s.C.append( ( max( v[ 2 ] / s.H, 0 ) ** 1.6, .35 + .65 * t, ph, float( np.clip( .22 + .62 * e ** 2.2 + .2 * o[ 2 ], .16, 1 ) ) ) )
				a, c = t, x + .5; uv = ( u0 + ( u1 - u0 ) * c, v1 + ( v0 - v1 ) * a ) if st == 0 else ( u0 + ( u1 - u0 ) * a, v0 + ( v1 - v0 ) * c ) if st == 1 else ( u1 + ( u0 - u1 ) * a, v0 + ( v1 - v0 ) * c ); s.U.append( ( uv[ 0 ], 1 - uv[ 1 ] ) )
		for i in range( 2 ): a = b + i * 2; s.F.append( ( a, a + 1, a + 3, a + 2 ) ); s.M.append( mats[ m ] )
		s.n += 6
	def mesh( s, name, mats ):
		me = bpy.data.meshes.new( name ); me.from_pydata( [ tuple( v ) for v in s.V ], [], s.F ); [ me.materials.append( bpy.data.materials.get( m ) or bpy.data.materials.new( m ) ) for m in mats ]; me.polygons.foreach_set( 'material_index', s.M ); me.polygons.foreach_set( 'use_smooth', [ True ] * len( s.F ) )
		vi = np.empty( len( me.loops ), np.int32 ); me.loops.foreach_get( 'vertex_index', vi ); me.uv_layers.new( name='uv0' ).data.foreach_set( 'uv', np.array( s.U, np.float32 )[ vi ].ravel() ); a = me.color_attributes.new( 'Col', 'FLOAT_COLOR', 'POINT' ); a.data.foreach_set( 'color', np.array( s.C, np.float32 ).ravel() ); me.color_attributes.active_color = a
		me.normals_split_custom_set( np.array( s.N )[ vi ].tolist() ); o = bpy.data.objects.new( name, me ); bpy.context.scene.collection.objects.link( o ); print( 'GROWN', name, sum( len( f ) - 2 for f in s.F ) ); return o
def tree( name, seed, kind, bark, H, spread, trunk, limbs, subs, twigs, cards, size, rad, droop=0. ):
	out = []
	for lod in ( 0, 1 ):
		g = Grow( seed ); r = g.r; g.H = H; sk = []; P, R = g.branch( ( 0, 0, -.15 ), ( .04, .02, 1 ), H * trunk[ 1 ], rad, 9, .07, .05 ); R = [ rad * ( 1 - .62 * k / 9 ) for k in range( 10 ) ]; g.trunk( P, R, ( ( 18, 8 ) if H > 7 else ( 10, 5 ) )[ lod ], 0 ); ends = []
		for i in range( limbs ):
			t = trunk[ 0 ] + ( 1 - trunk[ 0 ] ) * ( ( i + r.random() * .6 ) / limbs ); k = min( t * 9, 8.99 ); a = i * 2.4 + r.normal( 0, .25 ); b = P[ int( k ) ] + ( P[ int( k ) + 1 ] - P[ int( k ) ] ) * ( k % 1 ); el = .35 + 1.0 * t; L = H * spread * ( 1.05 - .45 * t ) * r.uniform( .85, 1.15 ); d = ( math.cos( a ), math.sin( a ), el )
			Q, S = g.branch( b, d, L, max( R[ int( k ) ] * .58, rad * .20 ), 6, .13, .06 - droop ); S[ 0 ] *= 1.22; sk.append( ( Q, S, 10, 4, .15 ) )
			for j in range( subs ):
				u = .28 + .72 * ( j + r.random() * .7 ) / subs; k2 = min( u * 6, 5.99 ); b2 = Q[ int( k2 ) ] + ( Q[ int( k2 ) + 1 ] - Q[ int( k2 ) ] ) * ( k2 % 1 ); ax = nrm( Q[ min( int( k2 ) + 1, 6 ) ] - Q[ int( k2 ) ] ); a2 = j * 2.4 + r.random(); sd = nrm( np.cross( ax, UP ) ); d2 = ax * .55 + ( sd * math.cos( a2 ) + np.cross( ax, sd ) * math.sin( a2 ) ) * .8 + UP * ( .18 - droop ); L2 = L * .48 * ( 1.15 - .5 * u ) * r.uniform( .8, 1.2 )
				W, X = g.branch( b2, d2, L2, S[ int( k2 ) ] * .55, 4, .16, .05 - droop * 1.6 ); sk.append( ( W, X, 6, 3, .35 ) )
				for m in range( twigs ):
					u3 = .3 + .7 * ( m + r.random() ) / twigs; k3 = min( u3 * 4, 3.99 ); b3 = W[ int( k3 ) ] + ( W[ int( k3 ) + 1 ] - W[ int( k3 ) ] ) * ( k3 % 1 ); d3 = nrm( nrm( W[ -1 ] - W[ 0 ] ) * .6 + r.normal( 0, .6, 3 ) + UP * ( .1 - droop * 2 ) ); L3 = L2 * .45 * r.uniform( .7, 1.2 ); Y, Z = g.branch( b3, d3, L3, max( X[ int( k3 ) ] * .5, .008 ), 2, .2, .02 - droop * 2 ); sk.append( ( Y, Z, 4, 0, .6 ) ); ends.append( ( Y, d3 ) )
		for P_, R_, n0, n1, fl in sk:
			n = ( n0, n1 )[ lod ]
			if n: g.tube( P_ if lod == 0 or len( P_ ) < 5 else P_[ ::2 ] if len( P_ ) % 2 else P_[ ::3 ], R_ if lod == 0 or len( P_ ) < 5 else R_[ ::2 ] if len( P_ ) % 2 else R_[ ::3 ], n, 0, fl, 1 if lod or n < 6 else 2, .8 if H > 7 else .45 )
		E = np.array( [ e[ 0 ][ -1 ] for e in ends ] ); mid = E.mean( 0 ); ext = np.maximum( np.percentile( np.abs( E - mid ), 95, axis=0 ), .3 ) * 1.12; mats = [ bark ] + sorted( { q[ 0 ] for q in SPRAY[ kind ] } ); mi = { m: i for i, m in enumerate( mats ) }; keep = 1. if lod == 0 else .36; grow = 1. if lod == 0 else 1.62
		for Y, d3 in ends:
			for c in range( cards ):
				t = ( c + .6 ) / cards * 2; k = min( int( t ), 1 ); p = Y[ k ] + ( Y[ k + 1 ] - Y[ k ] ) * ( t - k ); dd = nrm( d3 * .7 + r.normal( 0, .55, 3 ) + nrm( p - mid ) * .45 - UP * ( droop * 2.5 + .05 ) ); z = size * r.uniform( .75, 1.25 ) * grow
				if r.random() < keep: g.card( p, dd, z, mi, kind, mid, ext )
		out.append( g.mesh( f'{ name }_L{ lod }', mats ) )
	return out
def bush( name, seed, kind, bark, H, W, stems, cards, size ):  # stems that swell at the foot, bend, fork and end in twigs; the far one keeps only the stems and their forks
	out = []
	for lod in ( 0, 1 ):
		g = Grow( seed ); r = g.r; g.H = H; ends = []; mid = np.array( ( 0, 0, H * .45 ) ); ext = np.array( ( W * .62, W * .62, H * .6 ) ); sides = ( 8, 4 )[ lod ]; fine = ( 2, 1 )[ lod ]
		def stem( P, R, n, flex, tip=True ): g.tube( P, R, n, 0, flex, fine, .30, tip and lod == 0 ) if n else g.r.random()
		for i in range( stems ):
			a = i * 2.4 + r.random(); o = r.uniform( .15, 1. ); L = H * r.uniform( .55, .9 ); r0 = .011 + .011 * H * r.uniform( .7, 1.25 )
			P, R = g.branch( ( math.cos( a ) * .10 * W, math.sin( a ) * .10 * W, -.05 ), ( math.cos( a ) * o * W / H * 1.5, math.sin( a ) * o * W / H * 1.5, 1 ), L, r0, 5, .20, .05 ); R[ 0 ] *= 1.55; R[ 1 ] *= 1.08; stem( [ P[ 0 ] - nrm( P[ 1 ] - P[ 0 ] ) * .10 - UP * .16 ] + P, [ R[ 0 ] * 1.35 ] + R, sides, .3 )
			for j in range( 3 + int( r.random() * 2 ) ):  # forks
				u = r.uniform( 1.2, 4.8 ); k = int( u ); b = P[ k ] + ( P[ k + 1 ] - P[ k ] ) * ( u - k ); ax = nrm( P[ k + 1 ] - P[ k ] ); sd = nrm( np.cross( ax, r.normal( 0, 1, 3 ) ) ); Q, S = g.branch( b - sd * R[ k ] * .4, ax * .6 + sd * .8 + UP * .15, L * r.uniform( .28, .5 ), R[ k ] * r.uniform( .48, .66 ), 3, .22, .08 ); S[ 0 ] *= 1.35; stem( Q, S, ( 6, 3 )[ lod ], .5 ); ends.append( Q )
				for m in range( 3 ):  # twigs
					u2 = r.uniform( .8, 2.95 ); k2 = int( u2 ); b2 = Q[ k2 ] + ( Q[ k2 + 1 ] - Q[ k2 ] ) * ( u2 - k2 ); d2 = nrm( Q[ k2 + 1 ] - Q[ k2 ] ) * .6 + r.normal( 0, .55, 3 ) + UP * .1; Y, Z = g.branch( b2, d2, L * r.uniform( .10, .2 ), max( S[ k2 ] * .55, .0022 ), 2, .25, .05 ); stem( Y, Z, ( 4, 0 )[ lod ], .7, False ); ends.append( Y )
			if r.random() < .55: k = 1 + int( r.random() * 3 ); sd = nrm( np.cross( nrm( P[ k + 1 ] - P[ k ] ), r.normal( 0, 1, 3 ) ) ); q = P[ k ]; e = q + ( sd + UP * .5 ) * r.uniform( .03, .07 ); stem( [ q, ( q + e ) / 2, e ], [ R[ k ] * .62, R[ k ] * .5, R[ k ] * .44 ], ( 6, 0 )[ lod ], .3 )  # a dead stub
		mats = [ bark ] + sorted( { q[ 0 ] for q in SPRAY[ kind ] } ); mi = { m: i for i, m in enumerate( mats ) }
		for c in range( round( cards * ( 1.7, 1.1 )[ lod ] ) ):
			P = ends[ r.integers( len( ends ) ) ]; t = r.uniform( .3, .995 ) * ( len( P ) - 1 ); k = int( t ); p = P[ k ] + ( P[ k + 1 ] - P[ k ] ) * ( t - k ); g.card( p, nrm( ( p - mid ) / ext + r.normal( 0, .5, 3 ) + ( 0, 0, .35 ) ), size * r.uniform( .7, 1.2 ) * ( .86, 1.12 )[ lod ], mi, kind, mid, ext )
		out.append( g.mesh( f'{ name }_L{ lod }', mats ) )
	return out
def save( f, objs ): bpy.ops.object.select_all( action='DESELECT' ); [ o.select_set( True ) for o in objs ]; bpy.ops.export_scene.gltf( filepath=G + f + '.glb', use_selection=True, export_materials='EXPORT', export_image_format='NONE', export_vertex_color='ACTIVE', export_yup=True, export_animations=False ); [ bpy.data.objects.remove( o ) for o in objs ]
bpy.ops.wm.read_factory_settings( use_empty=True )
save( 'broad', tree( 'broad', 5, 'oak', 'bark_broad', 17., .40, ( .30, .74 ), 10, 6, 5, 4, 1.75, .50 ) )
save( 'broad2', tree( 'broad2', 21, 'frond', 'bark_broad', 15., .46, ( .26, .62 ), 9, 6, 4, 4, 1.7, .44 ) )
save( 'small', tree( 'small', 9, 'oak', 'bark_small', 4.6, .26, ( .30, .92 ), 9, 4, 3, 3, .62, .075 ) )
save( 'small2', tree( 'small2', 14, 'oak', 'bark_small', 5.2, .20, ( .36, .94 ), 12, 3, 3, 3, .58, .07, .06 ) )
save( 'shrub', [ o for B in ( bush( 'shrub_0', 3, 'oak', 'bark_small', 1.25, 1.2, 9, 70, .46 ), bush( 'shrub_1', 4, 'frond', 'bark_small', 1.0, 1.25, 8, 46, .62 ), bush( 'shrub_2', 5, 'oak', 'bark_small', .8, 1.0, 8, 52, .40 ), bush( 'shrub_3', 6, 'oak', 'bark_small', 1.6, 1.3, 10, 104, .46 ) ) for o in B ] )
if '--bush' in __import__( 'sys' ).argv: raise SystemExit
if '--leafy' in __import__( 'sys' ).argv: raise SystemExit
# ---- firs: every branch a tapered tube along the scanned one
def comps( n, e ):
	l = np.arange( n )
	while True:
		m = np.minimum( l[ e[ :, 0 ] ], l[ e[ :, 1 ] ] ); k = l.copy(); np.minimum.at( k, e[ :, 0 ], m ); np.minimum.at( k, e[ :, 1 ], m ); k = k[ k ]
		if ( k == l ).all(): return np.unique( l, return_inverse=True )[ 1 ]
		l = k
H_ = os.path.abspath( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../..' ) ) + '/island/raw/models/'
for t in ( 'fir_a', 'fir_b', 'fir_c' ):
	bpy.ops.import_scene.gltf( filepath=G + t + '.glb' ); objs = [ o for o in bpy.data.objects if o.type == 'MESH' ]
	with bpy.data.libraries.load( H_ + 'fir_tree_01/fir_tree_01.blend' ) as ( a, b ): b.objects = [ f'fir_tree_01_{ t[ -1 ] }_LOD1' ]
	src = b.objects[ 0 ]; me = src.data; bi = next( i for i, m in enumerate( me.materials ) if 'bark' in m.name ); V = np.empty( len( me.vertices ) * 3, np.float32 ); me.vertices.foreach_get( 'co', V ); V = V.reshape( -1, 3 ); ed = np.empty( len( me.edges ) * 2, np.int32 ); me.edges.foreach_get( 'vertices', ed ); c = comps( len( V ), ed.reshape( -1, 2 ) ); use = np.zeros( len( V ), bool )
	for p in me.polygons:
		if p.material_index == bi: use[ list( p.vertices ) ] = True
	T = []
	for k in np.unique( c[ use ] ):
		Q = V[ ( c == k ) & use ]
		if len( Q ) < 8: continue
		m = Q.mean( 0 ); u, s, vt = np.linalg.svd( Q - m, full_matrices=False ); x = ( Q - m ) @ vt[ 0 ]; L = np.ptp( x )
		if L < .35: continue
		nb = 5; q = np.linspace( x.min(), x.max(), nb ); P = []; R = []
		for a in q: w = np.exp( -( ( x - a ) / ( L / 7 ) ) ** 2 ); ct = ( Q * w[ :, None ] ).sum( 0 ) / w.sum(); P.append( ct ); w2 = np.abs( x - a ) < L / 6; R.append( float( np.sqrt( ( ( Q[ w2 ] - ct - np.outer( x[ w2 ] - a, vt[ 0 ] ) ) ** 2 ).sum( 1 ) ).mean() ) if w2.any() else .01 )
		if np.hypot( *P[ 0 ][ :2 ] ) > np.hypot( *P[ -1 ][ :2 ] ): P.reverse(); R.reverse()
		R = np.clip( R, .006, .09 ) * np.linspace( 1, .35, nb ); T.append( ( L, P, R ) )
	ti = next( i for i, m in enumerate( me.materials ) if 'trunk' in m.name ); use[ : ] = False
	for p in me.polygons:
		if p.material_index == ti: use[ list( p.vertices ) ] = True
	Q = V[ use ]; TP, TR = [], []; top = Q[ :, 2 ].max()
	for q in np.linspace( .6, top - .1, 13 ): w = Q[ np.abs( Q[ :, 2 ] - q ) < max( .5, top / 24 ) ]; ct = ( w.min( 0 ) + w.max( 0 ) ) / 2; TP.append( ( ct[ 0 ], ct[ 1 ], q ) ); TR.append( float( np.median( np.hypot( *( w[ :, :2 ] - ct[ :2 ] ).T ) ) ) )
	TR[ 0 ] = min( TR[ 0 ], TR[ 1 ] * 1.25 ); hz = np.linspace( 0, 1, 13 ); TR = [ float( q ) for q in np.minimum.accumulate( TR ) * .55 + ( .175 * ( 1 - .9 * hz ) ) ]; print( 'TRUNK', t, [ round( q, 2 ) for q in TR ], 'top', round( float( top ), 1 ), 'of', round( float( V[ :, 2 ].max() ), 1 ) )
	T.sort( key=lambda z: -z[ 0 ] ); print( 'BRANCHES', t, len( T ), round( T[ 0 ][ 0 ], 2 ) ); H = V[ :, 2 ].max(); out = []
	for lod in ( 0, 1 ):
		g = Grow( 1 ); g.H = H; g.trunk( TP, TR, ( 16, 7 )[ lod ], 0 )
		for L, P, R in T[ :( 150, 46 )[ lod ] ]: g.tube( P if lod == 0 else P[ ::2 ], R if lod == 0 else R[ ::2 ], ( 6, 3 )[ lod ], 0, .5, 1, .6 )
		o = next( o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith( f'{ t }_L{ lod }' ) ); bpy.ops.object.select_all( action='DESELECT' ); bpy.context.view_layer.objects.active = o; o.select_set( True ); bpy.ops.object.mode_set( mode='EDIT' ); bpy.ops.mesh.separate( type='MATERIAL' ); bpy.ops.object.mode_set( mode='OBJECT' ); K = list( bpy.context.selected_objects )
		for q in [ q for q in K if not q.data.materials or 'bark' in q.data.materials[ 0 ].name or 'dead' in q.data.materials[ 0 ].name or 'trunk' in q.data.materials[ 0 ].name ]: K.remove( q ); bpy.data.objects.remove( q )
		for q in K:
			for a in list( q.data.color_attributes )[ 1: ]: q.data.color_attributes.remove( a )
			q.data.color_attributes[ 0 ].name = 'Col'; q.data.uv_layers[ 0 ].name = 'uv0'
		n = g.mesh( 'b', [ 'bark_pine' ] ); K.insert( 0, n ); bpy.ops.object.select_all( action='DESELECT' ); [ q.select_set( True ) for q in K ]; bpy.context.view_layer.objects.active = K[ 1 ]; bpy.ops.object.join(); o = K[ 1 ]; o.name = o.data.name = f'{ t }_L{ lod }'; out.append( o ); print( 'FIR', o.name, len( o.data.polygons ), [ m.name for m in o.data.materials ] )
	save( t, out ); [ bpy.data.objects.remove( o ) for o in list( bpy.data.objects ) ]
