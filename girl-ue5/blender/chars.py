# Shared by every character: skin, eye, cloth and leather shaders.
import bpy, bmesh, os, glob, numpy as np
from mathutils import Vector
DATA = os.path.expanduser( '~/.config/blender/5.2/extensions/.user/user_default/mpfb/data' )

# ------------------------------------------------------------------ material helpers
def fresh( mat ):
	nt = mat.node_tree
	tex = { n.image.name.lower(): n.image for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image }
	nt.nodes.clear()
	out = nt.nodes.new( 'ShaderNodeOutputMaterial' ); b = nt.nodes.new( 'ShaderNodeBsdfPrincipled' )
	nt.links.new( b.outputs[ 0 ], out.inputs[ 0 ] )
	return nt, b, out, tex

def N( nt, t, **kw ):
	n = nt.nodes.new( 'ShaderNode' + t )
	for k, v in kw.items():
		if k.startswith( 'in_' ): n.inputs[ k[ 3: ].replace( '_', ' ' ) ].default_value = v
		else: setattr( n, k, v )
	return n

def img( nt, path_or_img, data=False ):
	n = N( nt, 'TexImage' ); n.image = bpy.data.images.load( path_or_img, check_existing=True ) if isinstance( path_or_img, str ) else path_or_img
	if data: n.image.colorspace_settings.name = 'Non-Color'
	return n

def ramp( nt, src, a, b, lo=0., hi=1. ):
	m = N( nt, 'MapRange' ); m.inputs[ 1 ].default_value = a; m.inputs[ 2 ].default_value = b; m.inputs[ 3 ].default_value = lo; m.inputs[ 4 ].default_value = hi
	nt.links.new( src, m.inputs[ 0 ] ); return m.outputs[ 0 ]

# ------------------------------------------------------------------ skin
def skin( body, SKIN, rough=0., lips_on=True ):
	m = body.data.materials[ 0 ]
	nt, b, out, tex = fresh( m ); L = nt.links.new
	d = img( nt, glob.glob( f'{ DATA }/skins/{ SKIN }/*diffuse*.png' )[ 0 ] if glob.glob( f'{ DATA }/skins/{ SKIN }/*diffuse*.png' ) else glob.glob( f'{ DATA }/skins/{ SKIN }/*.png' )[ 0 ] )
	co = N( nt, 'NewGeometry' ); P = N( nt, 'TexCoord' ).outputs[ 'Object' ]
	# blotchy blood flow: a few percent of slow variation toward red
	n1 = N( nt, 'TexNoise', in_Scale=22, in_Detail=4 ); L( P, n1.inputs[ 'Vector' ] )
	hsv = N( nt, 'HueSaturation' ); L( d.outputs[ 0 ], hsv.inputs[ 'Color' ] ); L( ramp( nt, n1.outputs[ 0 ], .3, .7, 1.02, 1.2 ), hsv.inputs[ 'Saturation' ] ); L( ramp( nt, n1.outputs[ 0 ], .3, .7, .9, .84 ), hsv.inputs[ 'Value' ] )
	# the scalp is dark under the hair, so the part and hairline do not glare
	gi = body.vertex_groups[ 'scalp' ].index; at = body.data.attributes.new( 'scalp_w', 'FLOAT', 'POINT' )
	at.data.foreach_set( 'value', [ next( ( g.weight for g in v.groups if g.group == gi ), 0. ) for v in body.data.vertices ] )
	sw = N( nt, 'Attribute', attribute_name='scalp_w' ); dk = N( nt, 'Mix', data_type='RGBA' ); L( ramp( nt, sw.outputs[ 'Fac' ], .4, 1, 0, .8 ), dk.inputs[ 0 ] ); L( hsv.outputs[ 0 ], dk.inputs[ 6 ] ); dk.inputs[ 7 ].default_value = ( .05, .026, .016, 1 )
	L( dk.outputs[ 2 ], b.inputs[ 'Base Color' ] )
	# lips: where the paint is redder than skin -> glossier, no pores
	sep = N( nt, 'SeparateColor' ); L( d.outputs[ 0 ], sep.inputs[ 0 ] )
	red = N( nt, 'Math', operation='DIVIDE' ); L( sep.outputs[ 0 ], red.inputs[ 0 ] ); L( sep.outputs[ 1 ], red.inputs[ 1 ] )
	lips = ramp( nt, red.outputs[ 0 ], 1.75 if lips_on else 90, 2.3 if lips_on else 91 )
	n2 = N( nt, 'TexNoise', in_Scale=260, in_Detail=3 ); L( P, n2.inputs[ 'Vector' ] )
	r0 = ramp( nt, n2.outputs[ 0 ], .3, .7, .38 + rough, .55 + rough )
	mix = N( nt, 'Mix' ); L( lips, mix.inputs[ 0 ] ); L( r0, mix.inputs[ 2 ] ); mix.inputs[ 3 ].default_value = .3
	L( mix.outputs[ 0 ], b.inputs[ 'Roughness' ] )
	b.inputs[ 'Subsurface Weight' ].default_value = 1; b.inputs[ 'Subsurface Radius' ].default_value = ( 1, .28, .14 ); b.inputs[ 'Subsurface Scale' ].default_value = .0035
	b.inputs[ 'IOR' ].default_value = 1.4
	b.inputs[ 'Coat Weight' ].default_value = .06; b.inputs[ 'Coat Roughness' ].default_value = .28
	# pores (0.7 mm cells) and the fine criss-cross between them, in metres of real relief
	v = N( nt, 'TexVoronoi', in_Scale=1700, feature='SMOOTH_F1' ); L( P, v.inputs[ 'Vector' ] )
	v2 = N( nt, 'TexVoronoi', in_Scale=1100, feature='DISTANCE_TO_EDGE' ); L( P, v2.inputs[ 'Vector' ] )
	n3 = N( nt, 'TexNoise', in_Scale=900, in_Detail=2 ); L( P, n3.inputs[ 'Vector' ] )
	a = N( nt, 'Math', operation='MULTIPLY_ADD' ); L( v.outputs[ 0 ], a.inputs[ 0 ] ); a.inputs[ 1 ].default_value = .8; L( n3.outputs[ 0 ], a.inputs[ 2 ] )
	a2 = N( nt, 'Math', operation='MULTIPLY_ADD' ); L( ramp( nt, v2.outputs[ 0 ], 0, .12 ), a2.inputs[ 0 ] ); a2.inputs[ 1 ].default_value = .15; L( a.outputs[ 0 ], a2.inputs[ 2 ] )
	bump = N( nt, 'Bump', in_Distance=.00014 ); L( a2.outputs[ 0 ], bump.inputs[ 'Height' ] ); L( ramp( nt, lips, 0, 1, .42 + rough, .1 ), bump.inputs[ 'Strength' ] )
	L( bump.outputs[ 0 ], b.inputs[ 'Normal' ] )

# ------------------------------------------------------------------ eyes: eyeball + clear cornea
def eyes( o, iris='brownlight' ):
	me = o.data
	bm = bmesh.new(); bm.from_mesh( me ); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
	seen = set(); isl = []
	for f in bm.faces:
		if f.index in seen: continue
		st = [ f ]; seen.add( f.index ); g = []
		while st:
			c = st.pop(); g.append( c.index )
			for e in c.edges:
				for k in e.link_faces:
					if k.index not in seen: seen.add( k.index ); st.append( k )
		isl.append( g )
	print( 'EYE islands', [ ( len( g ), [ round( x, 4 ) for x in sum( ( bm.faces[ i ].calc_center_median() for i in g ), Vector() ) / len( g ) ], round( min( bm.faces[ i ].calc_center_median().y for i in g ), 4 ) ) for g in isl ] )
	base = me.materials[ 0 ]; nt, b, out, tex = fresh( base ); L = nt.links.new
	d = img( nt, f'{ DATA }/eyes/materials/{ iris }_eye.png' )
	R = N( nt, 'Attribute', attribute_name='gaze_r' ).outputs[ 'Fac' ]
	pup = ramp( nt, R, .0019, .0023 ); limb = N( nt, 'Math', operation='SUBTRACT' ); L( R, limb.inputs[ 0 ] ); limb.inputs[ 1 ].default_value = .0060
	ab = N( nt, 'Math', operation='ABSOLUTE' ); L( limb.outputs[ 0 ], ab.inputs[ 0 ] )
	ring = ramp( nt, ab.outputs[ 0 ], 0, .0012, .3, 1 )
	mu = N( nt, 'Math', operation='MULTIPLY' ); L( pup, mu.inputs[ 0 ] ); L( ring, mu.inputs[ 1 ] )
	mx = N( nt, 'Mix', data_type='RGBA', blend_type='MULTIPLY' ); mx.inputs[ 0 ].default_value = 1; L( d.outputs[ 0 ], mx.inputs[ 6 ] ); L( mu.outputs[ 0 ], mx.inputs[ 7 ] )
	g2 = N( nt, 'HueSaturation' ); L( mx.outputs[ 2 ], g2.inputs[ 'Color' ] ); L( g2.outputs[ 0 ], b.inputs[ 0 ] ); L( ramp( nt, R, .0055, .0063, .85, 1 ), g2.inputs[ 'Saturation' ] ); L( ramp( nt, R, .0055, .0063, .45, .92 ), g2.inputs[ 'Value' ] ); b.inputs[ 'Roughness' ].default_value = .6; b.inputs[ 'Specular IOR Level' ].default_value = 0; b.inputs[ 'Subsurface Weight' ].default_value = .1; b.inputs[ 'Subsurface Scale' ].default_value = .002
	gl = bpy.data.materials.new( 'cornea' ); gl.use_nodes = True; nt, b, out, _ = fresh( gl ); L = nt.links.new
	# clear wet shell: reflection by Fresnel, everything else straight through, no shadow
	t = N( nt, 'BsdfTransparent' ); g_ = N( nt, 'BsdfAnisotropic' ); g_.inputs[ 'Roughness' ].default_value = .02; fr = N( nt, 'Fresnel', in_IOR=1.38 ); mx = N( nt, 'MixShader' )
	L( fr.outputs[ 0 ], mx.inputs[ 0 ] ); L( t.outputs[ 0 ], mx.inputs[ 1 ] ); L( g_.outputs[ 0 ], mx.inputs[ 2 ] ); L( mx.outputs[ 0 ], out.inputs[ 0 ] )
	me.materials.append( gl )
	uvl = bm.loops.layers.uv.active
	for g in isl:
		us = [ l[ uvl ].uv for i in g for l in bm.faces[ i ].loops ]
		w = max( u.x for u in us ) - min( u.x for u in us )
		shell = w < .12
		print( 'island uv', len( g ), round( w, 3 ), 'shell' if shell else 'ball' )
		for i in g: bm.faces[ i ].material_index = 1 if shell else 0
	bm.to_mesh( me ); bm.free()
	# radial distance from the gaze axis, stored per vertex, drives a black pupil and a dark limbal ring
	at = me.attributes.new( 'gaze_r', 'FLOAT', 'POINT' ); vs = np.array( [ v.co for v in me.vertices ] )
	for sgn in ( 1, -1 ):
		k = vs[ :, 0 ] * sgn > 0; c = vs[ k ].mean( 0 ); mid = ( vs[ k ].max( 0 ) + vs[ k ].min( 0 ) ) / 2
		for i in np.where( k )[ 0 ]: at.data[ i ].value = float( np.hypot( vs[ i, 0 ] - mid[ 0 ], vs[ i, 2 ] - mid[ 2 ] ) ) if vs[ i, 1 ] < mid[ 1 ] else 1.

# ------------------------------------------------------------------ cloth, leather, hair cards, teeth
def pbr( o, rough, sheen=0, tint=None, spec=.5, bump=None, nstr=1., metal=0, alpha=False ):
	m = o.data.materials[ 0 ]; nt, b, out, tex = fresh( m ); L = nt.links.new
	diff = next( ( i for n, i in tex.items() if not any( k in n for k in ( 'nrm', 'norm', 'spec', 'bump', '_ao' ) ) ), None )
	nor = next( ( i for n, i in tex.items() if 'nrm' in n or 'norm' in n ), None )
	print( 'MAT', o.name, list( tex ) )
	if diff:
		d = img( nt, diff ); c = d.outputs[ 0 ]
		if tint:
			h = N( nt, 'HueSaturation' ); h.inputs[ 'Saturation' ].default_value = tint[ 0 ]; h.inputs[ 'Value' ].default_value = tint[ 1 ]; L( c, h.inputs[ 'Color' ] ); c = h.outputs[ 0 ]
			if len( tint ) > 2:
				mx = N( nt, 'Mix', data_type='RGBA', blend_type='MULTIPLY' ); mx.inputs[ 0 ].default_value = 1; L( c, mx.inputs[ 6 ] ); mx.inputs[ 7 ].default_value = ( *tint[ 2 ], 1 ); c = mx.outputs[ 2 ]
		L( c, b.inputs[ 0 ] )
		if alpha: L( d.outputs[ 1 ], b.inputs[ 'Alpha' ] )
	nn = None
	if nor:
		i = img( nt, nor, True ); nm = N( nt, 'NormalMap', in_Strength=nstr ); L( i.outputs[ 0 ], nm.inputs[ 'Color' ] ); nn = nm.outputs[ 0 ]
	if bump:
		P = N( nt, 'TexCoord' ).outputs[ 'Object' ]; v = bump( nt, P ); bp = N( nt, 'Bump', in_Distance=v[ 1 ], in_Strength=v[ 2 ] ); L( v[ 0 ], bp.inputs[ 'Height' ] )
		if nn: L( nn, bp.inputs[ 'Normal' ] )
		nn = bp.outputs[ 0 ]
	if nn: L( nn, b.inputs[ 'Normal' ] )
	b.inputs[ 'Roughness' ].default_value = rough; b.inputs[ 'Sheen Weight' ].default_value = sheen; b.inputs[ 'Sheen Roughness' ].default_value = .5; b.inputs[ 'Specular IOR Level' ].default_value = spec

def fuzz( nt, P ):
	n = N( nt, 'TexNoise', in_Scale=700, in_Detail=6 ); nt.links.new( P, n.inputs[ 'Vector' ] ); return n.outputs[ 0 ], .0012, .5
def grain( nt, P ):
	n = N( nt, 'TexVoronoi', in_Scale=900 ); nt.links.new( P, n.inputs[ 'Vector' ] ); return n.outputs[ 0 ], .0002, .5
