import zipfile, zlib, struct, io, sys, json, os
from multiprocessing import Pool
ZIP = sys.argv[1]; OUT = sys.argv[2]
NAT = set("""air cave_air void_air stone dirt grass_block deepslate tuff andesite diorite granite gravel sand sandstone red_sand red_sandstone water lava bedrock
coal_ore iron_ore copper_ore gold_ore redstone_ore lapis_ore diamond_ore emerald_ore deepslate_coal_ore deepslate_iron_ore deepslate_copper_ore deepslate_gold_ore
deepslate_redstone_ore deepslate_lapis_ore deepslate_diamond_ore deepslate_emerald_ore clay snow snow_block ice packed_ice blue_ice powder_snow calcite dripstone_block pointed_dripstone
short_grass tall_grass fern large_fern dead_bush seagrass tall_seagrass kelp kelp_plant oak_log birch_log spruce_log jungle_log acacia_log dark_oak_log mangrove_log cherry_log
oak_leaves birch_leaves spruce_leaves jungle_leaves acacia_leaves dark_oak_leaves mangrove_leaves cherry_leaves azalea_leaves flowering_azalea_leaves vine glow_lichen moss_block moss_carpet
dandelion poppy blue_orchid allium azure_bluet red_tulip orange_tulip white_tulip pink_tulip oxeye_daisy cornflower lily_of_the_valley sunflower lilac rose_bush peony
sugar_cane cactus pumpkin melon brown_mushroom red_mushroom mushroom_stem brown_mushroom_block red_mushroom_block mud mangrove_roots muddy_mangrove_roots podzol coarse_dirt rooted_dirt mycelium
netherrack soul_sand soul_soil basalt blackstone magma_block nether_quartz_ore nether_gold_ore ancient_debris glowstone crimson_nylium warped_nylium crimson_stem warped_stem
nether_wart_block warped_wart_block shroomlight crimson_roots warped_roots nether_sprouts weeping_vines weeping_vines_plant twisting_vines twisting_vines_plant crimson_fungus warped_fungus fire soul_fire
end_stone obsidian amethyst_block budding_amethyst small_amethyst_bud medium_amethyst_bud large_amethyst_bud amethyst_cluster smooth_basalt bubble_column sculk sculk_vein
lily_pad bamboo sweet_berry_bush cave_vines cave_vines_plant spore_blossom hanging_roots big_dripleaf big_dripleaf_stem small_dripleaf azalea flowering_azalea pink_petals
terracotta white_terracotta orange_terracotta yellow_terracotta brown_terracotta red_terracotta light_gray_terracotta infested_stone sea_pickle coral_block""".split())
def chunk_score(raw):
    # minimal NBT walk: find "palette" lists of compounds with "Name" strings; count non-natural names and sizes
    names=[]; i=0
    b=raw; key=b'\x08\x00\x04Name'
    pos=0
    while True:
        j=b.find(key,pos)
        if j<0: break
        k=j+len(key); n=struct.unpack('>H',b[k:k+2])[0]; names.append(b[k+2:k+2+n].decode('utf8','replace')); pos=k+2+n
    art=[x[10:] for x in names if x.startswith('minecraft:') and x[10:] not in NAT]
    mod=[x for x in names if not x.startswith('minecraft:')]
    return len(set(art)), len(art), len(mod)
def region(name):
    out=[]
    try:
        with zipfile.ZipFile(ZIP) as z: data=z.read(name)
    except Exception as e: return name,[('err',str(e))]
    if len(data)<8192: return name,[]
    rx,rz=[int(v) for v in os.path.basename(name).split('.')[1:3]]
    for idx in range(1024):
        off=struct.unpack('>I',b'\0'+data[idx*4:idx*4+3])[0]
        if off==0: continue
        o=off*4096
        if o+5>len(data): continue
        ln=struct.unpack('>I',data[o:o+4])[0]; ct=data[o+4]
        try:
            raw=zlib.decompress(data[o+5:o+4+ln]) if ct==2 else None
        except Exception: continue
        if raw is None: continue
        u,a,m=chunk_score(raw)
        if u>0 or m>0: out.append((rx*32+idx%32, rz*32+idx//32, u, a, m))
    return name,out
if __name__=='__main__':
    with zipfile.ZipFile(ZIP) as z:
        names=[i.filename for i in z.infolist() if i.filename.endswith('.mca') and ('/region/' in '/'+i.filename) and not i.filename.startswith('voxy')]
    names=[n for n in names if n.startswith('region/') or n.startswith('DIM-1/region/') or n.startswith('DIM1/region/')]
    res={}
    with Pool(max(1,os.cpu_count()-1)) as p:
        for k,(n,o) in enumerate(p.imap_unordered(region,names,chunksize=4)):
            res[n]=o
            if k%100==0: print(k,len(names),flush=True)
    json.dump(res,open(OUT,'w'))
    print('done',flush=True)
