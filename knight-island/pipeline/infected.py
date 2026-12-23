# The Ashen: people burnt out from inside by a fever made for war. Bodies, clothes and shoes from MPFB/MakeHuman (CC0), crust grown here, clips retargeted.
#   blender -b -P infected.py -- <name> [noanim]
import sys, os; sys.path.insert( 0, os.path.dirname( os.path.abspath( __file__ ) ) )
from charlib import *; import charlib
from mathutils.kdtree import KDTree
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
import bl_ext.user_default.mpfb as mpfb
A = sys.argv[ sys.argv.index( '--' ) + 1: ]; NAME = A[ 0 ]; charlib.OUT = OUT = HOME + '/knight-island/game/infected/'; os.makedirs( OUT, exist_ok=True )
# gender, age, muscle, weight, height, race(african, asian, caucasian), skin, clothes, shoes, hair, crust seeds: (bone, side offset, radius, share)
P = dict(
	jacket=( 1, .82, .45, .38, .52, ( .1, .1, .8 ), 'old_caucasian_male', 'male_casualsuit05', 'shoes05', 'short03', [ ( 'head', ( -.07, .02, .10 ), .105, 1. ), ( 'upperarm_r', ( -.05, .02, .04 ), .16, 1. ), ( 'spine_03', ( -.10, .12, .10 ), .17, .8 ), ( 'hand_r', ( 0, 0, 0 ), .10, .7 ) ] ),
	suit=( 1, .60, .40, .55, .56, ( .8, .1, .1 ), 'middleage_african_male', 'male_elegantsuit01', 'shoes03', 'short02', [ ( 'head', ( .05, -.07, .07 ), .085, 1. ), ( 'neck_01', ( .05, 0, .03 ), .10, 1. ), ( 'spine_02', ( .02, -.14, .10 ), .15, .8 ), ( 'lowerarm_l', ( 0, 0, 0 ), .13, .8 ) ] ),
	skirt=( 0, .55, .35, .36, .46, ( .15, .15, .7 ), 'middleage_caucasian_female', 'female_elegantsuit01', 'shoes01', 'bob01', [ ( 'neck_01', ( 0, .02, .02 ), .12, 1. ), ( 'head', ( .06, .03, .02 ), .08, 1. ), ( 'spine_03', ( 0, -.10, .08 ), .13, .7 ), ( 'calf_r', ( 0, 0, -.1 ), .12, .8 ) ] ),
	shirt=( 1, .48, .55, .40, .50, ( .1, .8, .1 ), 'young_asian_male', 'male_casualsuit01', 'shoes02', 'short04', [ ( 'spine_03', ( .06, -.12, .08 ), .17, 1. ), ( 'upperarm_l', ( .04, 0, .05 ), .14, 1. ), ( 'head', ( .06, .05, .12 ), .08, .9 ), ( 'thigh_r', ( 0, -.05, -.15 ), .12, .6 ) ] ),
	brute=( 1, .62, .95, .92, .90, ( .2, .1, .7 ), 'middleage_caucasian_male', 'male_worksuit01', 'shoes06', None, [ ( 'head', ( 0, .03, .14 ), .13, 1. ), ( 'spine_03', ( 0, .14, .14 ), .34, 1. ), ( 'upperarm_l', ( .05, 0, .05 ), .26, 1. ), ( 'upperarm_r', ( -.05, 0, .05 ), .26, 1. ), ( 'lowerarm_r', ( 0, 0, 0 ), .22, 1. ), ( 'hand_r', ( 0, 0, -.05 ), .15, 1. ), ( 'spine_01', ( .1, -.15, 0 ), .16, .7 ) ] ) )[ NAME ]
for o in list( bpy.data.objects ): bpy.data.objects.remove( o, do_unlink=True )
gender, age, mus, wei, hei, race, SK, CL, SH, HA, SEEDS = P; r = np.random.default_rng( sum( map( ord, NAME ) ) )
info = HumanService._create_default_human_info_dict(); info[ 'phenotype' ].update( dict( gender=float( gender ), age=age, muscle=mus, weight=wei, height=hei, proportions=.55 ) ); info[ 'phenotype' ][ 'race' ].update( dict( zip( ( 'african', 'asian', 'caucasian' ), race ) ) )
info.update( rig='game_engine', eyes='low-poly.mhclo', eyebrows='eyebrow006.mhclo', teeth='teeth_base.mhclo', tongue='tongue01.mhclo', skin_material_type='MAKESKIN', eyes_material_type='MAKESKIN', skin_mhmat=f'{ SK }/{ SK }.mhmat', clothes=[ f'{ CL }/{ CL }.mhclo', f'{ SH }/{ SH }.mhclo' ] )
if HA: info[ 'hair' ] = f'{ HA }.mhclo'
info[ 'targets' ] = [ dict( target=f'{ s }-{ n }', value=v ) for s in 'lr' for n, v in ( ( 'cheek-bones-incr', .8 ), ( 'cheek-volume-decr', 1. if NAME != 'brute' else .2 ), ( 'eye-scale-incr', .15 ) ) ]
st = HumanService.get_default_deserialization_settings(); st.update( dict( subdiv_levels=0, override_skin_model='MAKESKIN', override_rig='game_engine', scale=.1 ) ); HumanService.deserialize_from_dict( info, st )
O = bpy.data.objects; rig = next( o for o in O if o.type == 'ARMATURE' ); M = [ o for o in O if o.type == 'MESH' ]; body = max( M, key=lambda o: len( o.data.vertices ) ); find = lambda k: next( ( o for o in M if k and k in o.name and o is not body ), None ); print( 'PARTS', [ ( o.name, len( o.data.vertices ) ) for o in M ] )
# the mouth hangs open, the brows are drawn: on the body and what is fitted to it. Teeth follow the lower lip a little
base = os.path.join( os.path.dirname( mpfb.__file__ ), 'data', 'targets', 'expression', 'units', 'caucasian' ); TargetService.bake_targets( body ); body.shape_key_add( name='Basis', from_mix=False )
for n, v in ( ( 'mouth-open', .75 ), ( 'eyebrows-left-down', .7 ), ( 'eyebrows-right-down', .5 ), ( 'mouth-depression', .4 ) ): TargetService.load_target( body, os.path.join( base, n + '.target.gz' ), weight=v, name=n )
parts = dict( skin=body, cloth=find( CL ), shoe=find( SH ), hair=find( HA ), eye=find( 'low-poly' ), teeth=find( 'teeth' ), tongue=find( 'tongue' ), brow=find( 'eyebrow' ) ); parts = { k: o for k, o in parts.items() if o }
for k, o in parts.items(): apply_all( o )
if 'tongue' in parts: bpy.data.objects.remove( parts.pop( 'tongue' ) )
if 'brow' in parts: bpy.data.objects.remove( parts.pop( 'brow' ) )
H = lambda b: np.array( rig.matrix_world @ rig.data.bones[ b ].head_local ); height = arr( parts[ 'skin' ].data.vertices, 'co', 3 )[ :, 2 ].max()
if 'teeth' in parts:  # the lower row goes down with the jaw
	t = parts[ 'teeth' ]; V = arr( t.data.vertices, 'co', 3 ); mid = ( V[ :, 2 ].max() + V[ :, 2 ].min() ) / 2; V[ :, 2 ] -= np.clip( ( mid - V[ :, 2 ] ) / .006, 0, 1 ) * .017; t.data.vertices.foreach_set( 'co', V.ravel() )
S = [ ( H( b ) + np.array( o ) * ( height / 1.7 ), rad * height / 1.7, sh ) for b, o, rad, sh in SEEDS ]
near = lambda V: np.max( [ sh * np.clip( 1.25 - np.linalg.norm( V - c, axis=1 ) / rd, 0, 1 ) for c, rd, sh in S ], 0 )
# plates of burnt crust: they stand on what lies outermost, over one another like bark
def plates():
	from mathutils.bvhtree import BVHTree; TV, TF, TI = [], [], []; n = 0; src = [ parts[ k ] for k in ( 'skin', 'cloth' ) if k in parts ]
	for o in src: v = arr( o.data.vertices, 'co', 3 ); TV.append( v ); o.data.calc_loop_triangles(); TF.append( arr( o.data.loop_triangles, 'vertices', 3, np.int32 ) + n ); n += len( v )
	TV = np.concatenate( TV ); TF = np.concatenate( TF ); bv = BVHTree.FromPolygons( TV.tolist(), TF.tolist() ); c = TV[ TF ].mean( 1 ); nn = np.cross( TV[ TF[ :, 1 ] ] - TV[ TF[ :, 0 ] ], TV[ TF[ :, 2 ] ] - TV[ TF[ :, 0 ] ] ); ar = np.linalg.norm( nn, axis=1 ) / 2; nn /= ( ar * 2 )[ :, None ] + 1e-12; w = near( c ); p = ar * np.clip( w * 1.6 - .25, 0, 1 ); N = int( ( 1500 if NAME == 'brute' else 620 ) * min( 1, p.sum() / ( .30 if NAME == 'brute' else .06 ) + .35 ) ); V, F, C = [], [], []
	for f in r.choice( len( TF ), N, p=p / p.sum() ):
		a, b_ = r.random( 2 ); a, b_ = ( 1 - a, 1 - b_ ) if a + b_ > 1 else ( a, b_ ); t = TV[ TF[ f ] ]; q = t[ 0 ] + ( t[ 1 ] - t[ 0 ] ) * a + ( t[ 2 ] - t[ 0 ] ) * b_; m = nn[ f ]
		h = bv.ray_cast( Vector( q + m * .06 ), Vector( -m ), .08 )
		if h[ 0 ] is None: continue
		q = np.array( h[ 0 ] ); g = float( w[ f ] ); R = ( .007 + .020 * r.random() ** 2 * g + .006 * g ) * ( 1.9 if NAME == 'brute' else 1. ); u = np.cross( m, ( 0, 0, 1. ) if abs( m[ 2 ] ) < .9 else ( 1., 0, 0 ) ); u /= np.linalg.norm( u ); v = np.cross( m, u ); m2 = m + u * r.normal( 0, .32 ) + v * ( .30 * g + r.normal( 0, .25 ) ); m2 /= np.linalg.norm( m2 ); u = np.cross( v, m2 ); u /= np.linalg.norm( u ); v = np.cross( m2, u ); k = int( r.integers( 5, 8 ) ); an = np.sort( ( np.arange( k ) + r.uniform( -.32, .32, k ) ) / k * 2 * np.pi ); rr = R * r.uniform( .65, 1.2, k ); hh = R * r.uniform( .35, .95 ) * ( .6 + .8 * g ); b = len( V )
		for j in range( k ): V.append( q - m * R * .55 + ( u * math.cos( an[ j ] ) + v * math.sin( an[ j ] ) * .8 ) * rr[ j ] * 1.12 )
		for j in range( k ): V.append( q + m2 * hh * r.uniform( .75, 1.1 ) + ( u * math.cos( an[ j ] ) + v * math.sin( an[ j ] ) * .8 ) * rr[ j ] * .86 )
		V.append( q + m2 * hh * r.uniform( .95, 1.2 ) ); s = r.random(); C += [ ( .0, s, 0, 1 ) ] * k + [ ( .75, s, 0, 1 ) ] * k + [ ( 1., s, 0, 1 ) ]
		for j in range( k ): j2 = ( j + 1 ) % k; F += [ ( b + j, b + j2, b + k + j2, b + k + j ), ( b + k + j, b + k + j2, b + 2 * k ) ]
	V = np.array( V ); return build( 'crust', V, F, V[ :, [ 0, 2 ] ] * 4, None, C, 'bits' )
cr = plates(); cr.data.polygons.foreach_set( 'use_smooth', [ False ] * len( cr.data.polygons ) ); cr.data.update(); print( 'CRUST', len( cr.data.polygons ) )
def copy_weights( dst, srcs ):
	kd = KDTree( sum( len( o.data.vertices ) for o in srcs ) ); ref = []
	for o in srcs:
		gn = [ g.name for g in o.vertex_groups ]
		for v in o.data.vertices: kd.insert( v.co, len( ref ) ); ref.append( [ ( gn[ g.group ], g.weight ) for g in v.groups if gn[ g.group ] in rig.data.bones ] )
	kd.balance()
	for v in dst.data.vertices:
		for n, w in ref[ kd.find( v.co )[ 1 ] ]: ( dst.vertex_groups.get( n ) or dst.vertex_groups.new( name=n ) ).add( [ v.index ], w, 'REPLACE' )
copy_weights( cr, [ parts[ k ] for k in ( 'skin', 'cloth' ) if k in parts ] )
def paint( o, C ):
	for c in list( o.data.color_attributes ): o.data.color_attributes.remove( c )
	o.data.color_attributes.new( 'Col', 'FLOAT_COLOR', 'POINT' ).data.foreach_set( 'color', C.astype( np.float32 ).ravel() )
for k, o in parts.items():
	V = arr( o.data.vertices, 'co', 3 ); C = np.ones( ( len( V ), 4 ), np.float32 ); C[ :, 0 ] = np.clip( near( V ), 0, 1 ); C[ :, 1 ] = V[ :, 2 ] / height; C[ :, 2 ] = 0
	if k == 'skin':  # .b: how near the mouth and the finger tips: what they feed with
		mo = H( 'head' ) + ( 0, -.115, .015 ); fi = np.min( [ np.linalg.norm( V - H( f'{ f }_03_{ s }' ), axis=1 ) for f in ( 'index', 'middle', 'ring' ) for s in 'lr' ], 0 ); C[ :, 2 ] = np.maximum( np.clip( 1.2 - np.linalg.norm( V - mo, axis=1 ) / .075, 0, 1 ), np.clip( 1.1 - fi / .11, 0, 1 ) )
	if k == 'eye':
		for sgn in ( -1, 1 ): s = V[ :, 0 ] * sgn > 0; c = ( V[ s ].max( 0 ) + V[ s ].min( 0 ) ) / 2; d = V[ s ] - c; d /= np.linalg.norm( d, axis=1 )[ :, None ] + 1e-9; C[ s, 0 ] = np.arccos( np.clip( -d[ :, 1 ], -1, 1 ) ) / math.pi
		C[ :, 2 ] = .5
	if k == 'teeth': C[ :, 0 ] = r.random(); C[ :, 2 ] = 1.
	paint( o, C ); smooth( o, 180 ); setmat( o, k if k in ( 'skin', 'cloth', 'shoe', 'hair' ) else 'bits' )
dec( parts[ 'skin' ], 11000 ); dec( parts[ 'cloth' ], 9000 ); dec( parts[ 'shoe' ], 1600 ); 'hair' in parts and dec( parts[ 'hair' ], 2500 ); 'teeth' in parts and dec( parts[ 'teeth' ], 900 )
bits = [ o for k, o in parts.items() if k in ( 'eye', 'teeth' ) ] + [ cr ]; L = [ parts[ k ] for k in ( 'skin', 'cloth', 'shoe', 'hair' ) if k in parts ]
for o in bits: o.data.color_attributes[ 0 ].name = 'Col'
b = join( bits, 'bits' ); L.append( b )
for o in L: skin( o, rig ); o.data.uv_layers[ 0 ].name = 'uv0'
one = L[ 0 ]; names = [ m for o in L for m in [ o.data.materials[ 0 ].name ] ]
only( L ); bpy.ops.object.join(); one = bpy.context.view_layer.objects.active; one.name = one.data.name = 'body'; one.data.color_attributes.active_color = one.data.color_attributes[ 'Col' ]
for m in list( one.modifiers )[ 1: ]: one.modifiers.remove( m )
print( 'TRIS', ntris( one ), 'HEIGHT', round( float( height ), 3 ), [ m.name for m in one.data.materials ] )
# textures
sys.path.append( '/usr/lib/python3/dist-packages' ); DD = '/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data'
def tex( d, kind, out, size ):
	g = [ f for f in glob.glob( f'{ DD }/{ d }/*.png' ) if kind in f ]
	if not g: return
	im = bpy.data.images.load( g[ 0 ] ); im.scale( min( size, im.size[ 0 ] ), min( size, im.size[ 1 ] ) ) if im.size[ 0 ] > size else None; im.file_format = 'WEBP'; s = bpy.context.scene.render.image_settings; s.file_format = 'WEBP'; s.quality = 90; s.color_mode = 'RGBA' if 'hair' in d else 'RGB'; bpy.context.scene.view_settings.view_transform = 'Raw'; im.save_render( OUT + out ); print( 'TEX', out, os.path.getsize( OUT + out ) // 1024, 'KB', im.size[ : ] )
tex( 'skins/' + SK, 'diffuse', f'{ NAME }_skin.webp', 2048 ); tex( 'clothes/' + CL, 'diffuse', f'{ NAME }_cloth.webp', 2048 ); tex( 'clothes/' + CL, 'normal', f'{ NAME }_cloth_n.webp', 2048 ); tex( 'clothes/' + SH, 'diffuse', f'{ NAME }_shoe.webp', 512 ); HA and tex( 'hair/' + HA, 'diffuse', f'{ NAME }_hair.webp', 1024 )
Lp = { 'loop': True }; C = { 'loop': True, 'cycle': True }; IN = { 'flat': .35 }
CL_ = dict( idle=( 'Zombie_Idle_Loop', Lp ), walk=( 'Zombie_Walk_Fwd_Loop', C ), jog=( 'Jog_Fwd_Loop', C ), sprint=( 'Sprint_Loop', C ), claw=( 'Zombie_Scratch', IN ), hook=( 'Melee_Hook', IN ), hit=( 'Hit_Chest', IN ), hithead=( 'Hit_Head', IN ), knock=( 'Hit_Knockback', {} ), death=( 'Death01', {} ), eat=( 'Consume', {} ), rise=( 'LayToIdle', {} ), climb=( 'ClimbUp_1m', {} ), crouch=( 'Crouch_Idle_Loop', Lp ), charge=( 'Shield_Dash', { 'flat': True } ), smash=( 'TreeChopping_Loop', Lp ) )
if 'noanim' not in A:
	retarget( rig, CL_, 0., opt_name=NAME )
	# they run with dead men's arms: the legs of a sprint, the trunk of the shuffle thrown forward
	for new, legs, k in ( ( 'run', 'sprint', .55 ), ( 'trot', 'jog', .8 ) ):
		a = bpy.data.actions[ legs ].copy(); a.name = new; a.use_fake_user = True; W = { f.data_path + str( f.array_index ): f for f in bpy.data.actions[ 'walk' ].layers[ 0 ].strips[ 0 ].channelbags[ 0 ].fcurves }; G = {}
		for f in a.layers[ 0 ].strips[ 0 ].channelbags[ 0 ].fcurves: G.setdefault( f.data_path, {} )[ f.array_index ] = f
		for p_, fs in G.items():
			bn = p_.split( '"' )[ 1 ]
			if 'rotation' not in p_ or bn.startswith( ( 'pelvis', 'thigh', 'calf', 'foot', 'ball', 'Root' ) ): continue
			share = k if bn.startswith( ( 'spine', 'neck', 'head' ) ) else .92; n = len( fs[ 0 ].keyframe_points ); m = len( W[ p_ + '0' ].keyframe_points ); X = np.stack( [ arr( fs[ i ].keyframe_points, 'co', 2 )[ :, 1 ] for i in range( 4 ) ], 1 ); Y = np.stack( [ np.interp( np.linspace( 0, 1, n ), np.linspace( 0, 1, m ), arr( W[ p_ + str( i ) ].keyframe_points, 'co', 2 )[ :, 1 ] ) for i in range( 4 ) ], 1 ); Y *= np.sign( ( X * Y ).sum( 1 ) )[ :, None ]; Z = X * ( 1 - share ) + Y * share; Z /= np.linalg.norm( Z, axis=1 )[ :, None ]
			for i in range( 4 ): c = arr( fs[ i ].keyframe_points, 'co', 2 ); c[ :, 1 ] = Z[ :, i ]; fs[ i ].keyframe_points.foreach_set( 'co', c.ravel() ); fs[ i ].update()
export( f'{ NAME }.glb', [ one, rig ], 'noanim' not in A )
bpy.ops.wm.save_as_mainfile( filepath=f'/tmp/claude-0/s/690573811639/scratchpad/inf_{ NAME }.blend' )
