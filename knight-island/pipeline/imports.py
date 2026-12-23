# Writes how each picture is to be imported: GPU-compressed for PC and phone, with mipmaps.
import os, sys, glob
G = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game' )
def w( f, imp, typ, P ):
	p = f + '.import'; rel = 'res://' + os.path.relpath( f, G )
	if os.path.exists( p ) and '--force' not in sys.argv: return
	open( p, 'w' ).write( f'[remap]\n\nimporter="{ imp }"\ntype="{ typ }"\n\n[deps]\n\nsource_file="{ rel }"\n\n[params]\n\n' + ''.join( f'{ k }={ v }\n' for k, v in P.items() ) )
def tex( f, hq=False, nrm=False, mode=2, mips=True, hdr=1, lim=0 ): w( f, 'texture', 'CompressedTexture2D', { 'compress/mode': mode, 'compress/high_quality': str( hq ).lower(), 'compress/lossy_quality': .85, 'compress/hdr_compression': hdr, 'compress/normal_map': 2, 'mipmaps/generate': str( mips ).lower(), 'mipmaps/limit': -1, 'process/fix_alpha_border': 'true', 'process/size_limit': lim, 'detect_3d/compress_to': 0 } )
for f in glob.glob( G + '/land/ground_*.webp' ) + glob.glob( G + '/land/build_*.webp' ): w( f, '2d_array_texture', 'CompressedTexture2DArray', { 'compress/mode': 2, 'compress/high_quality': 'true', 'compress/lossy_quality': .85, 'compress/hdr_compression': 1, 'compress/channel_pack': 0, 'mipmaps/generate': 'true', 'mipmaps/limit': -1, 'slices/horizontal': 7 if 'ground' in f else 6, 'slices/vertical': 1 } )
for f in ( 'shape', 'masks' ): tex( f'{ G }/land/{ f }.png', mode=0, mips=False )
for f in glob.glob( G + '/fx/*.png' ): tex( f, mode=0 )
for f in glob.glob( G + '/sky/*.hdr' ): tex( f, hq=True, mips=False )
for f in glob.glob( G + '/tex/*.png' ): tex( f, hq=f.endswith( '_c.png' ) )
for f in glob.glob( G + '/chars/*.png' ): tex( f, hq=True )
for f in glob.glob( G + '/fauna/*.png' ): tex( f, hq=True )
for f in glob.glob( G + '/infected/*.webp' ) + glob.glob( G + '/infected/*.png' ): tex( f, hq=True )
for f in glob.glob( G + '/ui/*.png' ): tex( f, mode=0 )
for f in glob.glob( G + '/models/*.glb' ) + glob.glob( G + '/places/*.glb' ) + glob.glob( G + '/chars/*.glb' ) + glob.glob( G + '/fauna/*.glb' ):
	ch = '/chars/' in f or '/fauna/' in f
	w( f, 'scene', 'PackedScene', { 'nodes/root_type': '""', 'meshes/ensure_tangents': 'true', 'meshes/generate_lods': 'true', 'meshes/create_shadow_meshes': 'true', 'meshes/light_baking': 0, 'meshes/force_disable_compression': 'false', 'skins/use_named_skins': 'true', 'animation/import': str( ch ).lower(), 'animation/fps': 30, 'materials/extract': 0, 'gltf/naming_version': 2, 'gltf/embedded_image_handling': 0 } )

for f in glob.glob( G + '/snd/*.wav' ): w( f, 'wav', 'AudioStreamWAV', { 'force/8_bit': 'false', 'force/mono': 'false', 'force/max_rate': 'false', 'force/max_rate_hz': 44100, 'edit/trim': 'false', 'edit/normalize': 'false', 'edit/loop_mode': 2 if '_loop' in f else 1, 'edit/loop_begin': 0, 'edit/loop_end': -1, 'compress/mode': 2 } )
