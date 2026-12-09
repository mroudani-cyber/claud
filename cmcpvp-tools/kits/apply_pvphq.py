"""Apply the PvPHQ-style kit rules to a CMCPvP kits.yml.

Usage: python3 apply_pvphq.py <kits.yml in> <kits.yml out>
Only enchantments, potion levels and a few listed items change; everything else stays.
"""
import json, re, sys, yaml

class Loader(yaml.SafeLoader): pass
def _map(l, n): return l.construct_mapping(n, deep=True)
Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _map)
class Dumper(yaml.SafeDumper): pass
Dumper.add_representer(str, lambda d, s: d.represent_scalar('tag:yaml.org,2002:str', s, style="'" if ('"' in s or ':' in s or s == '' or s.strip() != s or s[:1] in '{[*&!|>%@`#') else None))

src, dst = sys.argv[1], sys.argv[2]
doc = yaml.load(open(src, encoding='utf-8'), Loader=Loader)
kits = doc['kits']
log = []

def ench(item, **e):
    comp = item.setdefault('components', {})
    comp['minecraft:enchantments'] = json.dumps({f'minecraft:{k}': v for k, v in e.items()}, separators=(',', ':'))

def slots(kit, *ids):
    """Items in the kit whose id is one of ids, in slot order."""
    return [it for _, it in sorted(kit['items'].items(), key=lambda x: int(x[0])) if it['id'].replace('minecraft:', '') in ids]

def armor(kit, helmet, chest, legs, boots):
    for slot, e in (('39', helmet), ('38', chest), ('37', legs), ('36', boots)):
        if slot in kit['items']: ench(kit['items'][slot], **e)

def free_slot(kit):
    for s in list(range(9, 36)) + list(range(0, 9)):
        if str(s) not in kit['items']: return str(s)

def item(id_, count=1, **e):
    it = {'==': 'org.bukkit.inventory.ItemStack', 'DataVersion': 4671, 'id': 'minecraft:' + id_, 'count': count}
    if e: ench(it, **e)
    it['schema_version'] = 1
    return it

# --- Sword: Prot 4 helmet, Prot 3 chest, Prot 3 legs, Prot 4 boots
k = kits.get('sword')
if k:
    armor(k, {'protection': 4}, {'protection': 3}, {'protection': 3}, {'protection': 4}); log.append('sword: armor 4/3/3/4')

# --- Diamond SMP (modern, main tier): max armor (no thorns), sword sharp5 sweep3 fire2 unb3, axe sharp5 eff5 unb3
k = kits.get('diamond_smp')
if k:
    for s in slots(k, 'diamond_sword', 'netherite_sword'): ench(s, sharpness=5, sweeping_edge=3, fire_aspect=2, unbreaking=3)
    for s in slots(k, 'diamond_axe', 'netherite_axe'): ench(s, sharpness=5, efficiency=5, unbreaking=3)
    log.append('diamond_smp: sword sharp5/sweep3/fire2/unb3, axe sharp5/eff5/unb3')

# --- UHC: Prot 3/2/2/3, sword sharp3, axe eff3, bow power1, crossbow piercing1
k = kits.get('uhc')
if k:
    armor(k, {'protection': 3}, {'protection': 2}, {'protection': 2}, {'protection': 3})
    for s in slots(k, 'diamond_sword'): ench(s, sharpness=3)
    for s in slots(k, 'diamond_axe'): ench(s, efficiency=3)
    for s in slots(k, 'bow'): ench(s, power=1)
    if not slots(k, 'crossbow'):
        k['items'][free_slot(k)] = item('crossbow', piercing=1)
    else:
        for s in slots(k, 'crossbow'): ench(s, piercing=1)
    log.append('uhc: armor 3/2/2/3, sharp3 sword, eff3 axe, power1 bow, piercing1 crossbow')

# --- Mace: armor Prot 4 only (boots + Feather Falling 4), sword sharp5 unb3 mending, axe sharp5 unb3 mending,
#     breach mace breach4 mending unb3, density mace density5 wind burst1 unb3 mending
k = kits.get('mace')
if k:
    p4 = {'protection': 4}
    armor(k, p4, p4, p4, {'protection': 4, 'feather_falling': 4})
    for s in slots(k, 'netherite_sword', 'diamond_sword'): ench(s, sharpness=5, unbreaking=3, mending=1)
    for s in slots(k, 'netherite_axe', 'diamond_axe'): ench(s, sharpness=5, unbreaking=3, mending=1)
    for s in slots(k, 'mace'):
        if 'breach' in s.get('components', {}).get('minecraft:enchantments', ''): ench(s, breach=4, mending=1, unbreaking=3)
        else: ench(s, density=5, wind_burst=1, unbreaking=3, mending=1)
    log.append('mace: prot4 armor + FF4 boots, sword/axe sharp5 unb3 mending, breach4 & density5 maces with mending')

# --- Spear Mace: armor Prot 4 (boots + Feather Falling 4), sword & axe sharp5 unb3, spear lunge3 sharp5 unb3, mace density5 wind burst1 unb3
k = kits.get('spear_mace')
if k:
    p4 = {'protection': 4}
    armor(k, p4, p4, p4, {'protection': 4, 'feather_falling': 4})
    for s in slots(k, 'netherite_sword', 'diamond_sword', 'netherite_axe', 'diamond_axe'): ench(s, sharpness=5, unbreaking=3)
    for s in slots(k, 'netherite_spear', 'diamond_spear', 'iron_spear'): ench(s, lunge=3, sharpness=5, unbreaking=3)
    for s in slots(k, 'mace'): ench(s, density=5, wind_burst=1, unbreaking=3)
    log.append('spear_mace: prot4 armor + FF4 boots, sword/axe sharp5 unb3, spear lunge3 sharp5 unb3, mace density5 wb1 unb3')

# --- Potions everywhere: Strength II in every kit. Speed: long Speed I, except mace kits (Speed II).
SPEED2 = {'mace', 'spear_mace'}
changed = 0
def fix(s, speed2):
    s2 = re.sub(r'minecraft:(?:long_)?strength"', 'minecraft:strong_strength"', s)
    s2 = re.sub(r'minecraft:(?:long_|strong_)?swiftness"', 'minecraft:strong_swiftness"' if speed2 else 'minecraft:long_swiftness"', s2)
    return s2
for name, k in kits.items():
    for it in k.get('items', {}).values():
        comp = it.get('components') or {}
        for key, val in list(comp.items()):
            if isinstance(val, str) and ('strength' in val or 'swiftness' in val):
                new = fix(val, name in SPEED2)
                if new != val: comp[key] = new; changed += 1
log.append(f'potions: {changed} item(s) set to Strength II / long Speed (Speed II in mace + spear mace)')

yaml.dump(doc, open(dst, 'w', encoding='utf-8'), Dumper=Dumper, sort_keys=False, allow_unicode=True, width=1 << 20)
print('\n'.join(log))
