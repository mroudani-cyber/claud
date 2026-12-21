# Scanned assets for the island, all CC0 from Poly Haven. python3 fetch.py
import json, os, subprocess, concurrent.futures as cf
H = os.path.dirname( os.path.abspath( __file__ ) )
MODELS = 'fir_tree_01 fir_sapling_medium island_tree_01 tree_small_02 jacaranda_tree coastal_cliff_02 coast_rocks_05 rock_moss_set_01 rock_moss_set_02 namaqualand_boulder_04 namaqualand_boulder_05 grass_medium_01 grass_medium_02 fern_02 dandelion_01 celandine_01 flower_gazania shrub_02 shrub_04 nettle_plant periwinkle_plant tree_stump_01 dead_tree_trunk_02 wooden_barrels_01 wooden_lantern_01 modular_wooden_pier dead_tree_trunk bark_debris_01 dry_branches_medium_01 root_cluster_01 pine_roots moss_01 stone_fire_pit wine_barrel_01 shrub_01 shrub_03 weed_plant_02 wild_rooibos_bush flower_ursinia flower_heliophila fir_sapling pine_sapling_small lambis_shell sand_rocks_small_01 coast_land_rocks_04 tree_stump_02 searsia_lucida island_tree_02 wooden_crate_01 wooden_bucket_01 wooden_picnic_table wicker_basket_01 marble_bust_01 wooden_axe wooden_axe_02 street_rat lion_head horse_statue_01 treasure_chest wooden_ladder_01 hand_plane_no4 rusted_spade_01 garden_gnome cast_iron_pot wooden_stool_01 outdoor_table_chair_set_01'.split()
TEX = 'aerial_grass_rock leafy_grass forrest_ground_01 coast_sand_01 damp_sand mossy_rock cliff_side mossy_cobblestone brown_mud_rocks_01 worn_mossy_plasterwall clay_roof_tiles_02 mossy_sandstone old_stone_wall dark_wooden_planks pine_bark'.split()
HDRI = [ 'kloofendal_48d_partly_cloudy_puresky', 'qwantani_late_afternoon_puresky' ]
def curl( u, o=None ):
	if o and os.path.exists( o ) and os.path.getsize( o ): return
	if o: os.makedirs( os.path.dirname( o ), exist_ok=True )
	r = subprocess.run( [ 'curl', '-sfL', '--retry', '4', u ] + ( [ '-o', o + '.part' ] if o else [] ), capture_output=True )
	if r.returncode: return print( 'FAILED', u )
	if o: os.replace( o + '.part', o )
	return r.stdout
jobs = []
def model( m ):
	r = curl( f'https://api.polyhaven.com/files/{ m }' )
	if not r: return []
	f = json.loads( r )[ 'blend' ][ '1k' ][ 'blend' ]; d = f'{ H }/raw/models/{ m }'
	return [ ( f[ 'url' ], f'{ d }/{ m }.blend' ) ] + [ ( v[ 'url' ], f'{ d }/{ k }' ) for k, v in f.get( 'include', {} ).items() if '..' not in k and k[ 0 ] != '/' ]
def tex( t ):
	r = curl( f'https://api.polyhaven.com/files/{ t }' )
	if not r: return []
	f = json.loads( r ); out = []
	for k, n in ( ( 'Diffuse', 'diff' ), ( 'nor_gl', 'nor' ), ( 'Rough', 'rough' ), ( 'Displacement', 'disp' ) ):
		if k in f: out.append( ( f[ k ][ '2k' ][ 'jpg' ][ 'url' ], f'{ H }/raw/tex/{ t }_{ n }.jpg' ) )
	return out
def hdri( h ):
	r = curl( f'https://api.polyhaven.com/files/{ h }' ); return [ ( json.loads( r )[ 'hdri' ][ '4k' ][ 'hdr' ][ 'url' ], f'{ H }/raw/hdri/{ h }.hdr' ) ] if r else []
with cf.ThreadPoolExecutor( 12 ) as ex:
	for g in [ *ex.map( model, MODELS ), *ex.map( tex, TEX ), *ex.map( hdri, HDRI ) ]: jobs += g
	list( ex.map( lambda j: curl( *j ), jobs ) )
print( len( jobs ), 'files' )
