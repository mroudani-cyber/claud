# The full harness: forged shells over a mail base layer.
#
# A plate is not a patch of skin. Every piece here is a shell lofted round a
# bone axis. For each ring along the bone it measures how far the body (or the
# layers under it) reaches at each angle, takes the convex hull of that
# section and adds the padding. Steel bridges the body's hollows. It is
# smoothed along the bone, so it reads as one forged form with crisp edges:
#   - globose breastplate with a medial ridge, backplate, fauld, culet;
#   - gorget lames, articulated pauldrons, closed rerebraces and vambraces,
#     couters and poleyns with side wings;
#   - cuisses, greaves, gauntlet cuffs and lames, tassets;
#   - a close helm: skull with a low comb, a visor on side pivots with a sight
#     and breaths, flared at the neck over the gorget.
# Under it all, the man wears mail from neck to knee and to the wrists, so a
# gap between plates shows mail, never skin.
#
# Coordinates: Blender, Z up, the man faces -Y, his left is +X.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
import armor as A

TAU = 2 * math.pi


# ---------------------------------------------------------------- geometry
def hull2d( pts ):
	"""Monotone-chain convex hull of (n, 2) points, counter-clockwise."""
	p = sorted( set( map( tuple, np.round( pts, 6 ) ) ) )
	if len( p ) < 3:
		return np.array( p )
	def cross( o, a, b ):
		return ( a[ 0 ] - o[ 0 ] ) * ( b[ 1 ] - o[ 1 ] ) - ( a[ 1 ] - o[ 1 ] ) * ( b[ 0 ] - o[ 0 ] )
	lo, hi = [], []
	for q in p:
		while len( lo ) >= 2 and cross( lo[ -2 ], lo[ -1 ], q ) <= 0:
			lo.pop()
		lo.append( q )
	for q in reversed( p ):
		while len( hi ) >= 2 and cross( hi[ -2 ], hi[ -1 ], q ) <= 0:
			hi.pop()
		hi.append( q )
	return np.array( lo[ :-1 ] + hi[ :-1 ] )


def hull_radius( hull, angles ):
	"""Distance from the origin to the hull boundary along each angle."""
	out = np.zeros( len( angles ) )
	n = len( hull )
	for k, a in enumerate( angles ):
		d = np.array( ( math.cos( a ), math.sin( a ) ) )
		best = 0.0
		for i in range( n ):
			p, q = hull[ i ], hull[ ( i + 1 ) % n ]
			e = q - p
			den = d[ 0 ] * e[ 1 ] - d[ 1 ] * e[ 0 ]
			if abs( den ) < 1e-12:
				continue
			t = ( p[ 0 ] * e[ 1 ] - p[ 1 ] * e[ 0 ] ) / den
			s = ( p[ 0 ] * d[ 1 ] - p[ 1 ] * d[ 0 ] ) / den
			if t > 0 and - 1e-6 <= s <= 1 + 1e-6:
				best = max( best, t )
		out[ k ] = best
	return out


def circ_smooth( r, passes ):
	for _ in range( passes ):
		r = ( np.roll( r, 1, - 1 ) + 2 * r + np.roll( r, - 1, - 1 ) ) / 4
	return r


class Axis:
	"""A loft axis: origin o, direction d, and the frame (u, v) round it; angle 0 is u."""

	def __init__( self, o, d, front=( 0, - 1, 0 ) ):
		self.o = np.array( o, float )
		d = np.array( d, float )
		self.d = d / np.linalg.norm( d )
		f = np.array( front, float )
		u = f - ( f @ self.d ) * self.d
		if np.linalg.norm( u ) < 1e-4:
			u = np.array( ( 1.0, 0, 0 ) ) - self.d[ 0 ] * self.d
		self.u = u / np.linalg.norm( u )
		self.v = np.cross( self.d, self.u )

	def angle_of( self, vec ):
		vec = np.asarray( vec, float )
		return math.atan2( vec @ self.v, vec @ self.u )

	def point( self, t, a, r ):
		return self.o + self.d * t + ( self.u * math.cos( a ) + self.v * math.sin( a ) ) * r


class Harness:
	def __init__( self, arm ):
		self.arm = arm
		self.B = arm.body
		self.P = self.B.P
		self.extra_pts = []  # points of layers already built (mail), which plates must clear

	# ------------------------------------------------------------ profile
	def profile( self, ax, mask, ts, nang=64, slab=None, centre=False, pct=97, tsmooth=2 ):
		"""Ring radii (len(ts), nang) of the body points in mask round the axis, convexified.
		With centre=True each ring is centred on its section (returns offsets too)."""
		P = self.P[ mask ]
		rel = P - ax.o
		along = rel @ ax.d
		x, y = rel @ ax.u, rel @ ax.v
		slab = slab or max( 0.01, ( ts[ -1 ] - ts[ 0 ] ) / max( 1, len( ts ) - 1 ) * 0.9 )
		angles = np.linspace( - math.pi, math.pi, nang, endpoint=False )
		R = np.full( ( len( ts ), nang ), np.nan )
		C = np.zeros( ( len( ts ), 2 ) )
		for i, t in enumerate( ts ):
			s = np.abs( along - t ) < slab
			if s.sum() < 6:
				continue
			q = np.stack( [ x[ s ], y[ s ] ], 1 )
			if centre:
				C[ i ] = ( q.min( 0 ) + q.max( 0 ) ) / 2
				q = q - C[ i ]
			# trim outliers a little (stray vertices of fingers, folds)
			rr = np.hypot( q[ :, 0 ], q[ :, 1 ] )
			q = q[ rr <= np.percentile( rr, pct ) * 1.02 ]
			h = hull2d( q )
			if len( h ) < 3:
				continue
			R[ i ] = hull_radius( h, angles )
		ok = ~np.isnan( R[ :, 0 ] )
		if not ok.any():
			raise RuntimeError( 'empty profile' )
		idx = np.arange( len( ts ) )
		for k in range( nang ):
			R[ :, k ] = np.interp( idx, idx[ ok ], R[ ok, k ] )
		for c in range( 2 ):
			C[ :, c ] = np.interp( idx, idx[ ok ], C[ ok, c ] )
		R = circ_smooth( R, 3 )
		for _ in range( tsmooth ):  # along the bone
			R[ 1:-1 ] = ( R[ :-2 ] + 2 * R[ 1:-1 ] + R[ 2: ] ) / 4
			C[ 1:-1 ] = ( C[ :-2 ] + 2 * C[ 1:-1 ] + C[ 2: ] ) / 4
		return angles, R, C

	# ------------------------------------------------------------ shell
	def shell( self, name, bone, ax, ts, R, angles, pad, a0=- math.pi, a1=math.pi, C=None, nseg=None,
			shape=None, keep=None, **finish ):
		"""Loft the shell over angles a0..a1 (closed when it spans the full circle)."""
		closed = ( a1 - a0 ) >= TAU - 1e-6
		nseg = nseg or ( 64 if closed else max( 8, int( 64 * ( a1 - a0 ) / TAU ) ) )
		bm = bmesh.new()
		rows = []
		for i, t in enumerate( ts ):
			row = []
			for k in range( nseg if closed else nseg + 1 ):
				a = a0 + ( a1 - a0 ) * k / nseg
				aa = ( a + math.pi ) % TAU - math.pi
				r = np.interp( aa, angles, R[ i ], period=TAU )
				p = pad[ i ] if np.ndim( pad ) else pad
				if shape:
					r, p = shape( i, t, a, r, p )
				q = ax.point( t, a, r + p )
				if C is not None:
					q = q + ax.u * C[ i, 0 ] + ax.v * C[ i, 1 ]
				row.append( bm.verts.new( Vector( q ) ) )
			rows.append( row )
		n = len( rows[ 0 ] )
		for r0, r1 in zip( rows, rows[ 1: ] ):
			for k in range( n if closed else n - 1 ):
				bm.faces.new( ( r0[ k ], r0[ ( k + 1 ) % n ], r1[ ( k + 1 ) % n ], r1[ k ] ) )
		bmesh.ops.remove_doubles( bm, verts=bm.verts, dist=1e-5 )
		if keep:
			dead = [ f for f in bm.faces if not keep( np.array( f.calc_center_median() ) ) ]
			bmesh.ops.delete( bm, geom=dead, context='FACES' )
			bmesh.ops.delete( bm, geom=[ v for v in bm.verts if not v.link_faces ], context='VERTS' )
			A.largest_island( bm )
		return self.finish( bm, name, bone, ax=ax, **finish )

	def finish( self, bm, name, bone, ax=None, mat='gunmetal', thick=0.0022, trim=True, trim_r=0.0028, rivet=True, hinge=None, follow_bone=None ):
		"""Outward normals, thickness, bevel, a rolled edge on the border, rivets; rides on its bone."""
		arm = self.arm
		bm.normal_update()
		if ax is not None:
			inward = 0
			for v in bm.verts[ : 60 ]:
				rel = np.array( v.co ) - ax.o
				radial = rel - ( rel @ ax.d ) * ax.d
				inward += ( Vector( radial ).dot( v.normal ) < 0 )
			if inward > min( 30, len( bm.verts ) // 2 ):
				bmesh.ops.reverse_faces( bm, faces=bm.faces[ : ] )
				bm.normal_update()
		loops = A.boundary_loops( bm )
		ob = A.to_object( bm, name, arm.mats[ mat ], arm.coll )
		sub = ob.modifiers.new( 'sub', 'SUBSURF' )
		sub.levels = 1
		sol = ob.modifiers.new( 'thick', 'SOLIDIFY' )
		sol.thickness = thick
		sol.offset = - 1
		sol.use_even_offset = False
		sol.use_quality_normals = True
		bev = ob.modifiers.new( 'bevel', 'BEVEL' )
		bev.width = min( 0.0009, thick * 0.4 )
		bev.segments = 2
		bev.limit_method = 'ANGLE'
		bev.angle_limit = math.radians( 40 )
		A.apply_mods( ob )
		A.smooth_shade( ob )
		A.wear_colors( ob, arm.seed )
		arm.seed += 1
		A.parent_to_bone( ob, arm.rig, bone )
		info = { 'name': name, 'bone': bone, 'mat': mat }
		if hinge:
			info.update( hinge )
		arm.parts.append( info )
		extra = []
		if trim and loops:
			# the border rolled over a wire: same steel, a round bead
			t = A.trim_tube( loops, name + '_trim', arm.mats[ mat ], arm.coll, trim_r )
			A.wear_colors( t, arm.seed )
			A.parent_to_bone( t, arm.rig, bone )
			extra.append( t )
		if rivet and loops:
			r = A.rivets( ob, loops, name + '_rivets', arm.mats[ 'steel_bright' ], arm.coll, every=0.07, inset=0.011, r=0.0028 )
			if r:
				A.parent_to_bone( r, arm.rig, bone )
				extra.append( r )
		for e in extra:
			arm.parts.append( { 'name': e.name, 'bone': bone, 'follow': name } )
		return ob

	def hinge( self, ax, t, a, r, axis ):
		hp = ax.point( t, a, r )
		ax_ = np.asarray( axis, float )
		ax_ = ax_ / np.linalg.norm( ax_ )
		return [ float( hp[ 0 ] ), float( hp[ 2 ] ), float( - hp[ 1 ] ) ], [ float( ax_[ 0 ] ), float( ax_[ 2 ] ), float( - ax_[ 1 ] ) ]


# ---------------------------------------------------------------- the harness
def build( arm, BC=None ):
	H = Harness( arm )
	B = arm.body
	P, w = B.P, B.w
	x, y, z = P[ :, 0 ], P[ :, 1 ], P[ :, 2 ]
	neck = B.head( 'neck_01' )
	head = B.head( 'head' )
	neck_z, head_z = neck[ 2 ], head[ 2 ]
	waist = B.head( 'spine_01' )
	pelvis = B.head( 'pelvis' )
	chest = B.head( 'spine_03' )
	hand_bones = [ f'{f}_{i:02d}_{s}' for f in ( 'thumb', 'index', 'middle', 'ring', 'pinky' ) for i in ( 1, 2, 3 ) for s in 'lr' ]
	hands = w( *hand_bones, 'hand_l', 'hand_r' ) > 0.3
	feet = w( 'foot_l', 'foot_r', 'ball_l', 'ball_r' ) > 0.3
	headm = w( 'head' ) > 0.5
	legs = w( 'thigh_l', 'thigh_r', 'calf_l', 'calf_r' ) > 0.3
	torso = w( 'spine_01', 'spine_02', 'spine_03', 'pelvis', 'neck_01' ) > 0.45
	armsm = w( 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r' ) > 0.35
	parts = arm.parts

	# ============ base layers (skinned) ============
	# arming clothes under everything; mail from the neck to the knees and the wrists
	# the hose only shows at the knee, between the greave and the cuisse: elsewhere it would
	# only push through the plate
	arm.cloth( 'arming_hose', legs & ( z > 0.38 ) & ( z < 0.56 ) & ~feet, 0.006, 'cloth_dark' )
	arm.cloth( 'gloves', hands, 0.005, 'leather', smooth=2 )
	mailm = ~headm & ~hands & ~feet & ~( legs & ( z < 0.5 ) ) & ( z < neck_z + 0.02 )
	arm.cloth( 'mail_hauberk', mailm, 0.013, 'mail' )
	neckm = ( w( 'neck_01' ) > 0.2 ) | ( ( w( 'head' ) > 0.2 ) & ( z < head_z + 0.02 ) & ( y > head[ 1 ] - 0.02 ) )
	arm.cloth( 'mail_standard', neckm & ~( ( w( 'head' ) > 0.5 ) & ( y < head[ 1 ] ) & ( z > head_z - 0.02 ) ), 0.02, 'mail' )
	arm.cloth( 'mail_skirt', ( w( 'pelvis', 'thigh_l', 'thigh_r' ) > 0.3 ) & ( z > 0.7 ) & ( z < waist[ 2 ] + 0.02 ), 0.026, 'mail' )

	# ============ torso ============
	tax = Axis( ( 0, chest[ 1 ], waist[ 2 ] - 0.16 ), ( 0, 0, 1 ) )
	ts = np.linspace( 0, neck_z - 0.02 - tax.o[ 2 ], 28 )
	tmask = torso & ~armsm
	ang, R, C = H.profile( tax, tmask, ts, centre=True )
	sh_l, sh_r = B.head( 'upperarm_l' ), B.head( 'upperarm_r' )
	top = neck_z - 0.045 - tax.o[ 2 ]
	breast_lo = waist[ 2 ] + 0.0 - tax.o[ 2 ]
	cz = chest[ 2 ] - tax.o[ 2 ]

	def globose( front=True ):
		def f( i, t, a, r, p ):
			# the swell of the breastplate: forward over the chest, fullest a hand below the collarbones
			if front:
				p += 0.022 * math.exp( - ( ( t - cz ) / 0.13 ) ** 2 ) * max( 0, math.cos( a ) ) ** 1.5
				p += 0.007 * math.exp( - ( a / 0.09 ) ** 2 ) * min( 1, max( 0, ( t - breast_lo ) / 0.08 ) )  # medial ridge
			return r, p
		return f

	def armholes( q ):
		return np.linalg.norm( q - sh_l ) > 0.13 and np.linalg.norm( q - sh_r ) > 0.13

	tsel = ( ts >= breast_lo - 0.01 ) & ( ts <= top )
	tb = ts[ tsel ]
	H.shell( 'breastplate', 'spine_03', tax, tb, R[ tsel ], ang, 0.05, a0=- 1.95, a1=1.95, C=C[ tsel ], shape=globose( True ), keep=armholes, thick=0.0026 )
	H.shell( 'backplate', 'spine_03', tax, tb, R[ tsel ], ang, 0.044, a0=1.7, a1=TAU - 1.7, C=C[ tsel ], keep=armholes, thick=0.0024 )
	# fauld: four hoops below the breastplate, each a little further out, and a culet behind
	fz = np.linspace( breast_lo + 0.03, breast_lo - 0.17, 5 )
	for k in range( 4 ):
		lo, hi = fz[ k + 1 ] - 0.006, fz[ k ] + 0.012
		sel = ( ts >= lo - 0.02 ) & ( ts <= hi + 0.02 )
		tt = np.linspace( lo, hi, 5 )
		Rk = np.array( [ [ np.interp( t, ts[ sel ], R[ sel, j ] ) for j in range( R.shape[ 1 ] ) ] for t in tt ] )
		Ck = np.array( [ [ np.interp( t, ts, C[ :, c ] ) for c in range( 2 ) ] for t in tt ] )
		pad = 0.052 + 0.007 * k + 0.012 * ( hi - tt ) / ( hi - lo )  # flaring downward
		hp, ha = H.hinge( tax, hi, 0, float( np.interp( 0, ang, Rk[ -1 ] ) ) + 0.05, ( 1, 0, 0 ) )
		hinge = { 'hinge': hp, 'axis': ha, 'limit': 0.14, 'freq': 3.2, 'damp': 0.3 }
		H.shell( f'fauld_{k + 1}', 'pelvis', tax, tt, Rk, ang, pad, a0=- 2.0, a1=2.0, C=Ck, hinge=hinge, rivet=( k == 0 ), trim=( k == 3 ) )
		if k < 2:
			H.shell( f'culet_{k + 1}', 'pelvis', tax, tt, Rk, ang, pad - 0.004, a0=1.8, a1=TAU - 1.8, C=Ck, hinge=hinge, rivet=False, trim=( k == 1 ) )

	# ============ neck: gorget ============
	gax = Axis( neck - np.array( ( 0, 0, 0.0 ) ), np.array( head ) - neck )
	gts = np.linspace( - 0.08, 0.05, 14 )
	gmask = ( w( 'neck_01', 'spine_03', 'head' ) > 0.3 ) & ~armsm & ( np.abs( ( P - neck ) @ gax.d ) < 0.1 )
	gang, GR, GC = H.profile( gax, gmask, gts, centre=True )
	for k, ( lo, hi ) in enumerate( ( ( - 0.08, - 0.035 ), ( - 0.042, 0.005 ), ( - 0.002, 0.05 ) ) ):
		sel = ( gts >= lo - 0.012 ) & ( gts <= hi + 0.012 )
		tt = np.linspace( lo, hi, 5 )
		Rk = np.array( [ [ np.interp( t, gts[ sel ], GR[ sel, j ] ) for j in range( GR.shape[ 1 ] ) ] for t in tt ] )
		Ck = np.array( [ [ np.interp( t, gts, GC[ :, c ] ) for c in range( 2 ) ] for t in tt ] )
		pad = np.array( [ 0.035 + 0.006 * ( 2 - k ) + 0.03 * max( 0, - t ) for t in tt ] )  # flares onto the shoulders
		H.shell( f'gorget_{k + 1}', 'spine_03' if k == 0 else 'neck_01', gax, tt, Rk, gang, pad, C=Ck, rivet=False, trim=( k == 0 ) )

	# ============ arms ============
	for s, sx in ( ( 'l', 1 ), ( 'r', - 1 ) ):
		ua_h, ua_t = B.head( f'upperarm_{s}' ), np.array( B.B[ f'upperarm_{s}' ][ 1 ] )
		la_h, la_t = B.head( f'lowerarm_{s}' ), np.array( B.B[ f'lowerarm_{s}' ][ 1 ] )
		hd_h = B.head( f'hand_{s}' )
		uL, lL = np.linalg.norm( ua_t - ua_h ), np.linalg.norm( la_t - la_h )
		uax = Axis( ua_h, ua_t - ua_h, front=( 0, 0, 1 ) )   # angle 0 = up, over the shoulder
		lax = Axis( la_h, la_t - la_h, front=( 0, 0, 1 ) )
		ua_m = ( w( f'upperarm_{s}', f'lowerarm_{s}' ) > 0.4 )
		uts = np.linspace( - 0.06, uL + 0.02, 22 )
		ang_u, UR, UC = H.profile( uax, ua_m, uts, tsmooth=5 )
		# pauldron: five lames over the shoulder cap, open under the arm
		inner = uax.angle_of( np.array( ( - sx, 0, - 0.6 ) ) )  # toward the armpit
		def open_under( q, inner=inner, uax=uax ):
			rel = q - uax.o
			a = math.atan2( rel @ uax.v, rel @ uax.u )
			return abs( math.atan2( math.sin( a - inner ), math.cos( a - inner ) ) ) > 0.95
		edges = [ - 0.11, - 0.06, - 0.01, 0.04, 0.09, 0.14 ]
		hax = np.cross( uax.d, ( 0, 0, 1 ) )
		for k in range( 5 ):
			lo, hi = edges[ k ] - 0.008, edges[ k + 1 ] + 0.008
			tt = np.linspace( lo, hi, 6 )
			Rk = np.array( [ [ np.interp( max( t, uts[ 0 ] ), uts, UR[ :, j ] ) for j in range( UR.shape[ 1 ] ) ] for t in tt ] )
			# the shoulder cap: wider than the arm near the top, closing over the joint
			def cap( i, t, a, r, p, k=k ):
				r = max( r, 0.058 ) + 0.022 * max( 0, - t ) / 0.11
				return r, p
			pad = 0.036 + 0.004 * ( 4 - abs( k - 2 ) * 1.5 )
			hp, ha = H.hinge( uax, lo + 0.008, 0, 0.13, hax )
			bone = f'clavicle_{s}' if k == 0 else f'upperarm_{s}'
			H.shell( f'pauldron_{s}_{k + 1}', bone, uax, tt, Rk, ang_u, pad, shape=cap, keep=open_under,
				hinge={ 'hinge': hp, 'axis': ha, 'limit': 0.16, 'freq': 3.6, 'damp': 0.32 }, rivet=( k == 2 ), trim=( k in ( 0, 4 ) ) )
		sel = ( uts > 0.12 ) & ( uts < uL - 0.05 )
		H.shell( f'rerebrace_{s}', f'upperarm_{s}', uax, uts[ sel ], UR[ sel ], ang_u, 0.026, thick=0.002, rivet=False )
		# couter: a cup over the point of the elbow with a fan-shaped wing on the outside
		la_m = ( w( f'lowerarm_{s}', f'upperarm_{s}' ) > 0.4 )
		cts = np.linspace( - 0.075, 0.07, 10 )
		ang_c, CR, _ = H.profile( lax, la_m & ( np.abs( ( P - la_h ) @ lax.d ) < 0.12 ), cts )
		back = lax.angle_of( np.array( ( 0, 1, 0 ) ) )
		def cup( i, t, a, r, p, back=back ):
			da = abs( math.atan2( math.sin( a - back ), math.cos( a - back ) ) )
			return r, p + 0.018 * math.exp( - ( t / 0.05 ) ** 2 ) * max( 0, math.cos( da ) )
		H.shell( f'couter_{s}', f'lowerarm_{s}', lax, cts, CR, ang_c, 0.034, a0=back - 2.0, a1=back + 2.0, shape=cup, thick=0.0024, rivet=False )
		lts = np.linspace( 0.07, lL - 0.035, 14 )
		ang_l, LR, _ = H.profile( lax, w( f'lowerarm_{s}' ) > 0.45, lts, tsmooth=5 )
		H.shell( f'vambrace_{s}', f'lowerarm_{s}', lax, lts, LR, ang_l, 0.022, thick=0.002, rivet=False )
		# gauntlet: a flared cuff over the wrist, then lames over the back of the hand
		hax_ = Axis( la_t - ( la_t - la_h ) / lL * 0.035, la_t - la_h, front=( 0, 0, 1 ) )
		gts_ = np.linspace( 0, 0.065, 7 )
		ang_g, GRR, _ = H.profile( hax_, ( w( f'hand_{s}', f'lowerarm_{s}' ) > 0.4 ), gts_ )
		H.shell( f'gauntlet_cuff_{s}', f'hand_{s}', hax_, gts_, GRR, ang_g, np.linspace( 0.007, 0.016, len( gts_ ) ), thick=0.0018, rivet=False )
		# metacarpal lames: over the back of the hand only (the palm stays leather)
		hh, ht = hd_h, np.array( B.B[ f'hand_{s}' ][ 1 ] )
		mid = B.head( f'middle_01_{s}' )
		hx = Axis( hh, mid - hh, front=( 0, 0, 1 ) )
		hts = np.linspace( 0.02, np.linalg.norm( mid - hh ) + 0.01, 8 )
		ang_h, HR, _ = H.profile( hx, w( f'hand_{s}' ) > 0.5, hts, slab=0.02 )
		up = hx.angle_of( np.array( ( 0, 0, 1 ) ) )
		for k in range( 3 ):
			lo, hi = hts[ 0 ] + ( hts[ -1 ] - hts[ 0 ] ) * k / 3 - 0.004, hts[ 0 ] + ( hts[ -1 ] - hts[ 0 ] ) * ( k + 1 ) / 3 + 0.004
			tt = np.linspace( lo, hi, 4 )
			Rk = np.array( [ [ np.interp( t, hts, HR[ :, j ] ) for j in range( HR.shape[ 1 ] ) ] for t in tt ] )
			H.shell( f'gauntlet_lame_{s}_{k + 1}', f'hand_{s}', hx, tt, Rk, ang_h, 0.008 + 0.002 * k, a0=up - 1.25, a1=up + 1.25, thick=0.0015, rivet=False, trim=False )
		# finger scales: a small plate over the back of each finger joint
		for f in ( 'index', 'middle', 'ring', 'pinky', 'thumb' ):
			for i in ( 1, 2, 3 ):
				bn = f'{f}_{i:02d}_{s}'
				if bn not in B.B:
					continue
				fh, ft = B.head( bn ), np.array( B.B[ bn ][ 1 ] )
				fL = np.linalg.norm( ft - fh )
				fx = Axis( fh, ft - fh, front=( 0, 0, 1 ) )
				fts = np.linspace( 0.0, fL * 0.95, 4 )
				try:
					ang_f, FR, _ = H.profile( fx, w( bn ) > 0.5, fts, slab=fL * 0.4 )
				except RuntimeError:
					continue
				upf = fx.angle_of( np.array( ( 0, 0, 1 ) ) if f != 'thumb' else np.array( ( sx * 0.3, - 0.5, 1 ) ) )
				H.shell( f'finger_{f}{i}_{s}', bn, fx, fts, FR, ang_f, 0.006, a0=upf - 1.3, a1=upf + 1.3, thick=0.0012, rivet=False, trim=False, nseg=10 )

	# ============ legs ============
	for s, sx in ( ( 'l', 1 ), ( 'r', - 1 ) ):
		th_h, th_t = B.head( f'thigh_{s}' ), np.array( B.B[ f'thigh_{s}' ][ 1 ] )
		ca_h, ca_t = B.head( f'calf_{s}' ), np.array( B.B[ f'calf_{s}' ][ 1 ] )
		tL, cL = np.linalg.norm( th_t - th_h ), np.linalg.norm( ca_t - ca_h )
		tax_ = Axis( th_h, th_t - th_h )   # angle 0 = front
		cax = Axis( ca_h, ca_t - ca_h )
		tts = np.linspace( 0.0, tL + 0.02, 24 )
		ang_t, TR, TC = H.profile( tax_, ( w( f'thigh_{s}' ) > 0.45 ), tts, centre=True, tsmooth=5 )
		# tassets: three lames hanging from the fauld over the front of the thigh (ride the pelvis)
		tz = [ 0.06, 0.13, 0.2, 0.27 ]
		for k in range( 3 ):
			lo, hi = tz[ k ] - 0.006, tz[ k + 1 ] + 0.008
			tt = np.linspace( lo, hi, 5 )
			Rk = np.array( [ [ np.interp( t, tts, TR[ :, j ] ) for j in range( TR.shape[ 1 ] ) ] for t in tt ] )
			Ck = np.array( [ [ np.interp( t, tts, TC[ :, c ] ) for c in range( 2 ) ] for t in tt ] )
			hp, ha = H.hinge( tax_, lo, 0, float( Rk[ 0, len( ang_t ) // 2 ] ) + 0.07, ( 1, 0, 0 ) )
			H.shell( f'tasset_{s}_{k + 1}', 'pelvis', tax_, tt, Rk, ang_t, 0.07 + 0.006 * k, a0=- 1.25 - 0.3 * sx, a1=1.25 - 0.3 * sx, C=Ck,
				hinge={ 'hinge': hp, 'axis': ha, 'limit': 0.4, 'freq': 2.4, 'damp': 0.26 }, rivet=( k == 0 ), trim=( k == 2 ) )
		sel = ( tts > 0.16 ) & ( tts < tL - 0.06 )
		# cuisse: the front and sides of the thigh; behind, the mail (a closed tube would be a steel seat)
		H.shell( f'cuisse_{s}', f'thigh_{s}', tax_, tts[ sel ], TR[ sel ], ang_t, 0.034, a0=- 2.2, a1=2.2, C=TC[ sel ], thick=0.0024, rivet=False )
		# poleyn: a domed knee cop with a heart-shaped wing on the outside
		kts = np.linspace( - 0.07, 0.075, 10 )
		ang_k, KR, _ = H.profile( cax, ( w( f'calf_{s}', f'thigh_{s}' ) > 0.4 ) & ( np.abs( ( P - ca_h ) @ cax.d ) < 0.12 ), kts )
		outer = cax.angle_of( np.array( ( sx, 0, 0 ) ) )
		def knee( i, t, a, r, p, outer=outer ):
			p += 0.02 * math.exp( - ( t / 0.05 ) ** 2 ) * max( 0, math.cos( a ) ) ** 2
			do = abs( math.atan2( math.sin( a - outer ), math.cos( a - outer ) ) )
			p += 0.018 * math.exp( - ( t / 0.045 ) ** 2 ) * math.exp( - ( do / 0.5 ) ** 2 )  # the wing
			return r, p
		H.shell( f'poleyn_{s}', f'calf_{s}', cax, kts, KR, ang_k, 0.04, a0=- 2.1, a1=2.1, shape=knee, thick=0.0024, rivet=False )
		cts = np.linspace( 0.08, cL - 0.06, 18 )
		ang_c, CR, CC = H.profile( cax, w( f'calf_{s}' ) > 0.45, cts, centre=True, tsmooth=6 )
		H.shell( f'greave_{s}', f'calf_{s}', cax, cts, CR, ang_c, 0.024, C=CC, thick=0.0022, rivet=False )

	# ============ belt ============
	bts = np.linspace( fz[ 0 ] - 0.012, fz[ 0 ] + 0.022, 4 )
	Rb = np.array( [ [ np.interp( t, ts, R[ :, j ] ) for j in range( R.shape[ 1 ] ) ] for t in bts ] )
	Cb = np.array( [ [ np.interp( t, ts, C[ :, c ] ) for c in range( 2 ) ] for t in bts ] )
	H.shell( 'belt', 'pelvis', tax, bts, Rb, ang, 0.06, C=Cb, mat='leather', thick=0.005, trim=False, rivet=True )
	return H


# ---------------------------------------------------------------- the helm
def helm( arm, H ):
	"""A close helm on the head bone: skull with a low comb, visor on side pivots with a
	sight and breaths, the lower edge flared over the gorget. Returns its parts."""
	B = arm.body
	P, w = B.P, B.w
	head, neck = B.head( 'head' ), B.head( 'neck_01' )
	hm = ( w( 'head' ) > 0.35 ) & ( P[ :, 2 ] > neck[ 2 ] - 0.01 )
	top = P[ hm, 2 ].max()
	ax = Axis( ( head[ 0 ], head[ 1 ], neck[ 2 ] - 0.01 ), ( 0, 0, 1 ) )
	ts = np.linspace( 0, top - ax.o[ 2 ], 26 )
	ang, R, C = H.profile( ax, hm, ts, centre=True, pct=99 )
	R = R.copy()
	# the face is not part of the helm's shape: fill the nose and chin into a smooth front
	for _ in range( 4 ):
		R = circ_smooth( R, 2 )
		R[ 1:-1 ] = ( R[ :-2 ] + 2 * R[ 1:-1 ] + R[ 2: ] ) / 4
	H_ = ts[ -1 ]
	eye_t = ( head[ 2 ] + 0.045 ) - ax.o[ 2 ]
	# close the crown: shrink the last rings to a dome
	n = len( ts )
	def dome( i, t, a, r, p ):
		f = t / H_
		if f > 0.72:
			k = min( 1.0, ( f - 0.72 ) / 0.28 )
			r = r * math.sqrt( max( 0.0, 1 - k ** 2 ) )
			p = p * math.sqrt( max( 0.0, 1 - k ** 2 ) ) ** 0.5
		# flare at the bottom onto the gorget
		if t < 0.05:
			p += ( 0.05 - t ) * 0.45
		# low comb along the crown, front to back
		ac = min( abs( math.sin( a ) ), 1 )
		if f > 0.55:
			p += 0.006 * math.exp( - ( ac / 0.06 ) ** 2 ) * min( 1, ( f - 0.55 ) / 0.15 )
		return r, p
	# extra top rings to close the dome
	ts2 = np.concatenate( [ ts, ts[ -1 ] + np.array( [ 0.012, 0.022, 0.028 ] ) ] )
	R2 = np.concatenate( [ R, R[ -1: ].repeat( 3, 0 ) ] )
	C2 = np.concatenate( [ C, C[ -1: ].repeat( 3, 0 ) ] )
	H_ = ts2[ -1 ]
	pad = 0.024
	vis_lo, vis_hi = 0.035, eye_t + 0.028
	def is_visor( q ):
		rel = q - ax.o
		a = math.atan2( rel @ ax.v, rel @ ax.u )
		t = rel @ ax.d
		return abs( a ) < 1.35 and vis_lo < t < vis_hi
	def sight( q ):
		rel = q - ax.o
		a = math.atan2( rel @ ax.v, rel @ ax.u )
		t = rel @ ax.d
		if abs( a ) < 1.0 and eye_t - 0.004 < t < eye_t + 0.009 and abs( a ) > 0.05:
			return False
		# breaths: two rows of small holes on the right side of the visor
		if - 1.05 < a < - 0.35 and eye_t - 0.075 < t < eye_t - 0.03:
			if int( ( t - eye_t ) / 0.011 ) % 2 == 0 and int( a / 0.09 ) % 2 == 0:
				return False
		return True
	skull = H.shell( 'helm', 'head', ax, ts2, R2, ang, pad, C=C2, shape=dome, keep=lambda q: not is_visor( q ), thick=0.0026, rivet=True )
	visor = H.shell( 'helm_visor', 'head', ax, ts2, R2, ang, pad + 0.006, C=C2, shape=dome, keep=lambda q: is_visor( q ) and sight( q ), thick=0.0024, rivet=False )
	# the visor turns up on two pivots at the temples
	piv = ax.point( eye_t + 0.01, math.pi / 2, float( np.interp( eye_t, ts, R[ :, len( ang ) * 3 // 4 ] ) ) + pad ) + ax.u * C[ int( np.searchsorted( ts, eye_t ) ), 0 ]
	info = next( p for p in arm.parts if p[ 'name' ] == 'helm_visor' )
	info[ 'pivot' ] = [ float( 0 ), float( piv[ 2 ] ), float( - head[ 1 ] ) ]
	info[ 'pivotAxis' ] = [ 1.0, 0.0, 0.0 ]
	info[ 'pivotOpen' ] = - 1.35
	for p in arm.parts:
		if p[ 'name' ] in ( 'helm', 'helm_visor' ) or p.get( 'follow' ) in ( 'helm', 'helm_visor' ):
			p[ 'helm' ] = True
	return skull, visor
