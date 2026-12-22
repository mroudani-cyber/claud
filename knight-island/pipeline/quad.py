# A four-legged rig and its clips: gaits from foot paths, legs solved to them, body over the legs.
import bpy, math, numpy as np
from mathutils import Vector, Matrix
L = dict(
	doe=dict( pelvis=( -.50, .80 ), spine=( -.25, .81 ), chest=( .05, .80 ), neck1=( .24, .82 ), neck2=( .34, 1.0 ), head=( .41, 1.16 ), nose=( .74, 1.12 ), tail=( -.62, .86 ), tail2=( -.68, .92 ), tip=( -.71, 1.0 ), ear=( .40, 1.24, .08 ), eart=( .37, 1.39, .19 ),
		hind=[ ( -.50, .72 ), ( -.42, .575 ), ( -.635, .375 ), ( -.675, .075 ), ( -.635, .0 ) ], fore=[ ( .13, .70 ), ( .145, .54 ), ( .205, .31 ), ( .250, .075 ), ( .315, .0 ) ], w=.085,
		walk=( 1.05, 1.1, .62 ), run=( .46, 9.5, .27 ), trot=( .66, 3.4, .46 ), graze=( -78, -34, 14 ), lift=.13 ),
	wolf=dict( pelvis=( -.36, .61 ), spine=( -.17, .62 ), chest=( .08, .60 ), neck1=( .27, .62 ), neck2=( .36, .68 ), head=( .47, .74 ), nose=( .72, .66 ), tail=( -.45, .60 ), tail2=( -.57, .42 ), tip=( -.70, .20 ), ear=( .50, .80, .06 ), eart=( .51, .87, .09 ),
		hind=[ ( -.36, .54 ), ( -.295, .36 ), ( -.41, .175 ), ( -.36, .05 ), ( -.28, .01 ) ], fore=[ ( .20, .52 ), ( .185, .355 ), ( .205, .125 ), ( .245, .045 ), ( .33, .01 ) ], w=.095,
		walk=( .88, 1.0, .62 ), run=( .44, 8.5, .28 ), trot=( .54, 2.9, .47 ), graze=( -52, -20, 6 ), lift=.09 ) )
def rig( n, mesh, sc ):
	D = L[ n ]; P = lambda q, s=0.: Vector( ( s * sc, -q[ 0 ] * sc, q[ 1 ] * sc ) ); B = []  # name, parent, head, tail
	B += [ ( 'pelvis', None, P( D[ 'pelvis' ] ), P( D[ 'spine' ] ) ), ( 'spine', 'pelvis', P( D[ 'spine' ] ), P( D[ 'chest' ] ) ), ( 'chest', 'spine', P( D[ 'chest' ] ), P( D[ 'neck1' ] ) ), ( 'neck1', 'chest', P( D[ 'neck1' ] ), P( D[ 'neck2' ] ) ), ( 'neck2', 'neck1', P( D[ 'neck2' ] ), P( D[ 'head' ] ) ), ( 'head', 'neck2', P( D[ 'head' ] ), P( D[ 'nose' ] ) ), ( 'tail1', 'pelvis', P( D[ 'tail' ] ), P( D[ 'tail2' ] ) ), ( 'tail2', 'tail1', P( D[ 'tail2' ] ), P( D[ 'tip' ] ) ) ]
	for s, g in ( ( 'l', 1 ), ( 'r', -1 ) ):
		B.append( ( 'ear_' + s, 'head', P( D[ 'ear' ], g * D[ 'ear' ][ 2 ] ), P( D[ 'eart' ], g * D[ 'eart' ][ 2 ] ) ) )
		for k, par in ( ( 'hind', 'pelvis' ), ( 'fore', 'chest' ) ):
			q = D[ k ]
			for i in range( 4 ): B.append( ( '%s%d_%s' % ( k, i, s ), par if i == 0 else '%s%d_%s' % ( k, i - 1, s ), P( q[ i ], g * D[ 'w' ] * ( .8 if i == 0 else 1 ) ), P( q[ i + 1 ], g * D[ 'w' ] ) ) )
	ad = bpy.data.armatures.new( 'rig' ); ob = bpy.data.objects.new( 'rig', ad ); bpy.context.scene.collection.objects.link( ob ); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set( mode='EDIT' )
	for b, par, h, t in B: e = ad.edit_bones.new( b ); e.head = h; e.tail = t; e.parent = ad.edit_bones[ par ] if par else None
	bpy.ops.object.mode_set( mode='OBJECT' ); weights( mesh, B, D, sc ); mesh.parent = ob; md = mesh.modifiers.new( 'rig', 'ARMATURE' ); md.object = ob; me = mesh.data
	rest = { b.name: b.matrix_local.copy() for b in ad.bones }; par = { b.name: ( b.parent.name if b.parent else None ) for b in ad.bones }; hd = { b[ 0 ]: b[ 2 ] for b in B }; tl = { b[ 0 ]: b[ 3 ] for b in B }; order = [ b[ 0 ] for b in B ]
	RX = lambda a: Matrix.Rotation( math.radians( a ), 4, 'X' ); RZ = lambda a: Matrix.Rotation( math.radians( a ), 4, 'Z' ); RY = lambda a: Matrix.Rotation( math.radians( a ), 4, 'Y' )
	ob.animation_data_create(); names = []
	def clip( name, T, fn, fps=30 ):
		act = bpy.data.actions.new( name ); act.use_fake_user = True; ob.animation_data.action = act; N = max( 8, int( round( T * fps ) ) ); names.append( name ); last = {}
		for f in range( N + 1 ):
			d = fn( f / N ); W = {}  # d: 'body' (forward, up, pitch down, roll), bone: extra rotation about its head in body axes, feet: (forward, up, cannon, toe)
			bf, bu, bp, br = d.get( 'body', ( 0, 0, 0, 0 ) ); piv = ( hd[ 'pelvis' ] + hd[ 'chest' ] ) / 2; root = Matrix.Translation( ( 0, -bf * sc, bu * sc ) ) @ Matrix.Translation( piv ) @ RY( br ) @ RX( bp ) @ Matrix.Translation( -piv )
			for b in order:
				M = ( W[ par[ b ] ] @ rest[ par[ b ] ].inverted() if par[ b ] else root ); h = M @ hd[ b ]; E = d.get( b )
				if b[ :4 ] in ( 'hind', 'fore' ) and d.get( 'feet' ):
					k, i, s = b[ :4 ], int( b[ 4 ] ), b[ -1 ]; ff, fu, can, toe = d[ 'feet' ][ k + s ]
					if i == 0:
						q = [ hd[ '%s%d_%s' % ( k, j, s ) ] for j in range( 4 ) ]; fet = q[ 3 ] + Vector( ( 0, -ff * sc, fu * sc ) ); hock = fet + RX( -can ).to_3x3() @ ( q[ 2 ] - q[ 3 ] ); a, c = ( q[ 1 ] - q[ 0 ] ).length, ( q[ 2 ] - q[ 1 ] ).length; v = hock - h; dl = min( max( v.length, abs( a - c ) * 1.02 ), ( a + c ) * .998 ); v = v.normalized() * dl; hock = h + v
						rv = q[ 2 ] - q[ 0 ]; bend = 1 if ( q[ 1 ] - q[ 0 ] ).cross( rv ).x > 0 else -1; ca = ( a * a + dl * dl - c * c ) / ( 2 * a * dl ); an = math.degrees( math.acos( max( -1, min( 1, ca ) ) ) ); kn = h + RX( -bend * an ).to_3x3() @ ( v.normalized() * a ); d[ '_' + k + s ] = ( h, kn, hock, fet )
					J = d[ '_' + k + s ]; q0 = hd[ b ]
					if i < 3: dr = ( J[ i + 1 ] - J[ i ] ).normalized(); rot = ( tl[ b ] - q0 ).normalized().rotation_difference( dr ).to_matrix().to_4x4(); W[ b ] = Matrix.Translation( J[ i ] ) @ rot @ Matrix.Translation( -q0 ) @ rest[ b ]
					else: W[ b ] = Matrix.Translation( J[ 2 ] + ( J[ 3 ] - J[ 2 ] ).normalized() * ( tl[ '%s2_%s' % ( k, s ) ] - hd[ '%s2_%s' % ( k, s ) ] ).length ) @ RX( -toe ) @ Matrix.Translation( -q0 ) @ rest[ b ]
				else: X = Matrix.Translation( h ) @ E @ Matrix.Translation( -h ) if E else Matrix(); W[ b ] = X @ M @ rest[ b ]
			for b in order:
				p = par[ b ]; loc = ( rest[ p ].inverted() @ rest[ b ] ).inverted() @ W[ p ].inverted() @ W[ b ] if p else rest[ b ].inverted() @ W[ b ]; pb = ob.pose.bones[ b ]; pb.rotation_mode = 'QUATERNION'; q = loc.to_quaternion()
				if b in last and last[ b ].dot( q ) < 0: q.negate()
				last[ b ] = q.copy(); pb.rotation_quaternion = q; pb.keyframe_insert( 'rotation_quaternion', frame=f )
				if not p: pb.location = loc.to_translation(); pb.keyframe_insert( 'location', frame=f )
		act.frame_range = ( 0, N )
	sm = lambda a, b, v: ( lambda t: t * t * ( 3 - 2 * t ) )( max( 0., min( 1., ( v - a ) / ( b - a ) ) ) ); S = lambda t, o=0.: math.sin( 2 * math.pi * ( t + o ) )
	def gait( T, v, duty, off, lift, fold, body ):
		stride = v * T / sc  # metres the body goes in one cycle
		def fn( t ):
			feet = {}
			for k in off:
				p = ( t + off[ k ] ) % 1.; half = stride * duty / 2; cap = .30 if v > 5 else .5; half = min( half, cap ); hind = k[ :4 ] == 'hind'
				if p < duty: u = p / duty; f = half - 2 * half * u; up = 0.; can = ( u - .5 ) * ( 46 if v < 2 else 62 ) * ( 1 if True else 1 ); toe = -60 * sm( .72, 1., u )
				else: u = ( p - duty ) / ( 1 - duty ); e = u * u * ( 3 - 2 * u ); f = -half + 2 * half * e; up = lift * math.sin( math.pi * min( 1, u * 1.08 ) ) ** 1.2 * ( 1 if u < .926 else 0 ); can = ( .5 - e ) * ( 46 if v < 2 else 62 ) + fold * math.sin( math.pi * u ) * ( 1 - .35 * u ); toe = -60 * ( 1 - sm( 0, .5, u ) ) - 25 * math.sin( math.pi * u )
				feet[ k ] = ( f, up, -can if False else -can, toe )
			d = body( t ); d[ 'feet' ] = feet; return d
		return fn
	W = D[ 'walk' ]; clip( 'walk', W[ 0 ], gait( W[ 0 ], W[ 1 ], W[ 2 ], dict( hindl=0, forel=.78, hindr=.5, forer=.28 ), D[ 'lift' ] * .8, 38, lambda t: dict( body=( 0, .006 * S( 2 * t ) - .012, .8 * S( 2 * t, .2 ), 0 ), pelvis=RZ( 3 * S( t ) ) @ RY( 2 * S( t, .1 ) ), chest=RZ( -4 * S( t ) ), neck1=RX( 3 * S( 2 * t, .1 ) ), neck2=RX( -2 * S( 2 * t, .15 ) ), head=RX( -2.5 * S( 2 * t, .2 ) ), tail1=RZ( 7 * S( t, .2 ) ), tail2=RZ( 9 * S( t, .1 ) ) ) ) )
	W = D[ 'trot' ]; clip( 'trot', W[ 0 ], gait( W[ 0 ], W[ 1 ], W[ 2 ], dict( hindl=0, forer=.02, hindr=.5, forel=.52 ), D[ 'lift' ] * 1.1, 58, lambda t: dict( body=( 0, .020 * S( 2 * t, .15 ) - .015, 1.2 * S( 2 * t, .3 ), 0 ), pelvis=RZ( 2 * S( t ) ), chest=RZ( -2.5 * S( t ) ), neck1=RX( 4 + 2 * S( 2 * t, .1 ) ), head=RX( -3 * S( 2 * t, .2 ) - 3 ), tail1=RX( 10 ) @ RZ( 6 * S( t, .2 ) ), tail2=RZ( 8 * S( t, .1 ) ) ) ) )
	W = D[ 'run' ]; clip( 'run', W[ 0 ], gait( W[ 0 ], W[ 1 ], W[ 2 ], dict( hindl=0, hindr=.90, forel=.50, forer=.40 ), D[ 'lift' ] * 1.9, 80, lambda t: dict( body=( .02 * S( t ), .045 * S( t, -.28 ) - .02, 5.5 * S( t, .12 ), 0 ), pelvis=RX( 13 * S( t, .02 ) ), spine=RX( -10 * S( t, .02 ) ), chest=RX( -7 * S( t, .02 ) ), neck1=RX( ( 16 if n == 'doe' else 9 ) - 5 * S( t, .1 ) ), neck2=RX( 5 * S( t, .15 ) ), head=RX( -9 - 5 * S( t, .15 ) ), tail1=RX( ( -20 if n == 'doe' else -48 ) + 9 * S( t, .3 ) ), tail2=RX( -10 + 9 * S( t, .2 ) ), ear_l=RX( -28 ), ear_r=RX( -28 ) ) ) )
	Z = dict( hindl=( 0, 0, 0, 0 ), hindr=( 0, 0, 0, 0 ), forel=( 0, 0, 0, 0 ), forer=( 0, 0, 0, 0 ) )
	def idle( t ):
		look = 26 * ( sm( .18, .24, t ) - sm( .46, .53, t ) ) - 32 * ( sm( .62, .68, t ) - sm( .90, .97, t ) ); fl = lambda c: 26 * math.exp( -( ( t - c ) / .008 ) ** 2 )
		return dict( body=( 0, .003 * S( 3 * t ), .3 * S( 3 * t ), .5 * S( t ) ), feet=dict( Z ), chest=RX( .6 * S( 3 * t ) ), neck1=RZ( look * .3 ) @ RX( 1.2 * S( 3 * t, .1 ) + 2 * S( t ) ), neck2=RZ( look * .35 ), head=RZ( look * .5 ) @ RX( 3 * S( t, .3 ) ), ear_l=RZ( fl( .12 ) + fl( .15 ) + fl( .55 ) ), ear_r=RZ( -fl( .34 ) - fl( .37 ) - fl( .8 ) ), tail1=RZ( 10 * S( 3 * t ) * ( .3 + .7 * sm( .4, .5, t ) * ( 1 - sm( .6, .7, t ) ) ) ), tail2=RZ( 12 * S( 3 * t, -.1 ) * .5 ) )
	clip( 'idle', 8., idle )
	g = D[ 'graze' ]
	def graze( t ): c = 3 * S( 9 * t ); return dict( body=( .0, -.012 + .002 * S( 3 * t ), 3.5, 0 ), feet=dict( Z, forel=( .10, 0, 0, 0 ) ), chest=RX( 4 ), neck1=RX( -g[ 0 ] + 2 * S( t ) ) @ RZ( 5 * S( t ) ), neck2=RX( -g[ 1 ] ), head=RX( -g[ 2 ] + c ) @ RZ( 5 * S( 2 * t ) ), ear_l=RZ( 8 * S( 5 * t ) ), ear_r=RZ( -8 * S( 4 * t ) ), tail1=RZ( 14 * S( 4 * t ) ), tail2=RZ( 14 * S( 4 * t, -.1 ) ) )
	clip( 'graze', 6., graze )
	def fall( t ):  # legs fold, body goes over on its side
		k = sm( 0, .45, t ); r = sm( .22, .80, t ); return dict( body=( .04 * k, -( .30 * k ) - ( D[ 'pelvis' ][ 1 ] * .84 - .30 - D[ 'w' ] * 1.1 ) * r, 6 * k * ( 1 - r ), 84 * r ), neck1=RX( 16 * k ) @ RY( 14 * r ), neck2=RX( 10 * r ), head=RY( 8 * r ), tail1=RX( 10 * r ), hind0_l=RX( 14 * k ), hind1_l=RX( -22 * k ), hind2_l=RX( 20 * k ), hind0_r=RX( -8 * k ), hind1_r=RX( -10 * k ), hind2_r=RX( 16 * k ), fore0_l=RX( -18 * k ), fore1_l=RX( 24 * k ), fore2_l=RX( -40 * k ), fore0_r=RX( 8 * k ), fore1_r=RX( 16 * k ), fore2_r=RX( -30 * k ) )
	clip( 'fall', 1.3, fall )
	if n == 'wolf':
		clip( 'howl', 5., lambda t: ( lambda k: dict( body=( 0, -.01 * k, -3 * k, 0 ), feet=dict( Z ), neck1=RX( -34 * k ), neck2=RX( -26 * k ), head=RX( -18 * k + 1.5 * S( 8 * t ) * k ), ear_l=RX( -20 * k ), ear_r=RX( -20 * k ), tail1=RX( 6 * k ) ) )( sm( .05, .25, t ) - sm( .78, .97, t ) ) )
		clip( 'bite', .8, lambda t: ( lambda c, k: dict( body=( -.10 * c + .26 * k, -.07 * c + .03 * k, 5 * c - 7 * k, 0 ), feet=dict( Z, forel=( .16 * k, .10 * k, -20 * k, 0 ), forer=( .13 * k, .08 * k, -20 * k, 0 ) ), neck1=RX( 14 * c - 8 * k ), neck2=RX( 6 * k ), head=RX( -16 * c + 14 * k ), tail1=RX( -30 * ( c + k ) ), ear_l=RX( -30 * ( c + k ) ), ear_r=RX( -30 * ( c + k ) ) ) )( sm( 0, .3, t ) - sm( .32, .5, t ), sm( .34, .5, t ) - sm( .62, .98, t ) ) )
	return len( names )
def weights( o, B, D, sc ):
	V = np.empty( len( o.data.vertices ) * 3, np.float32 ); o.data.vertices.foreach_get( 'co', V ); V = V.reshape( -1, 3 ); W = np.zeros( ( len( V ), len( B ) ) ); belly = min( D[ 'hind' ][ 1 ][ 1 ], D[ 'fore' ][ 1 ][ 1 ] ) * sc
	rad = dict( pelvis=.13, spine=.14, chest=.14, neck1=.08, neck2=.06, head=.07, tail1=.03, tail2=.03, ear_l=.012, ear_r=.012 )
	for j, ( n, p, h, t ) in enumerate( B ):
		h, t = np.array( h ), np.array( t ); d = t - h; k = np.clip( ( V - h ) @ d / ( d @ d ), 0, 1 ); r = np.linalg.norm( ( V - h - k[ :, None ] * d ) * ( [ .8, 1, 1 ] if n[ :4 ] not in ( 'hind', 'fore' ) else [ 1, 1, 1 ] ), axis=1 ) / sc
		if n[ :4 ] in ( 'hind', 'fore' ): R = ( .085, .045, .024, .03 )[ int( n[ 4 ] ) ]; side = 1 if n[ -1 ] == 'l' else -1; pen = np.maximum( 0, -V[ :, 0 ] * side / sc + ( .035 if n[ 4 ] == '0' else .0 ) ) * 6; r = r + pen
		else: R = rad[ n ]
		W[ :, j ] = np.exp( -( np.maximum( r / R - .55, 0 ) * 1.7 ) ** 2 ) + 1e-9 / ( r + .01 ) ** 4
	W /= W.sum( 1, keepdims=True ); e = np.empty( len( o.data.edges ) * 2, np.int32 ); o.data.edges.foreach_get( 'vertices', e ); e = e.reshape( -1, 2 )
	for _ in range( 5 ):
		S = np.zeros_like( W ); C = np.zeros( len( V ) ); np.add.at( S, e[ :, 0 ], W[ e[ :, 1 ] ] ); np.add.at( S, e[ :, 1 ], W[ e[ :, 0 ] ] ); np.add.at( C, e[ :, 0 ], 1 ); np.add.at( C, e[ :, 1 ], 1 ); W = np.where( C[ :, None ] > 0, .5 * W + .5 * S / np.maximum( C, 1 )[ :, None ], W )
	top = np.argsort( -W, axis=1 )[ :, :4 ]
	for j, b in enumerate( B ): o.vertex_groups.new( name=b[ 0 ] )
	for i in range( len( V ) ):
		s = W[ i, top[ i ] ].sum()
		for j in top[ i ]:
			if W[ i, j ] / s > .01: o.vertex_groups[ j ].add( [ i ], float( W[ i, j ] / s ), 'REPLACE' )
