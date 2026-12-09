"""Render every kit in a CMCPvP kits.yml as a picture (armour, off-hand, hotbar, inventory, enchantments).

Usage: python3 render_kits.py <kits.yml> <minecraft textures dir> <out dir>
The textures dir is assets/minecraft/textures from the Minecraft client jar (not kept in git).
"""
import json, re, sys, os
import yaml
from PIL import Image, ImageDraw, ImageFont

src, TEX, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)

RED, WHITE, SOFT, DIM, BG, PANEL, SLOT = (227, 23, 43), (255, 255, 255), (201, 201, 201), (110, 110, 110), (10, 10, 11), (22, 22, 24), (38, 38, 42)
S = 4                     # texture scale (16px -> 64px)
CELL = 18 * S             # slot pitch
FONT = '/usr/share/fonts/opentype/inter/'
f_title = ImageFont.truetype(FONT + 'InterDisplay-Bold.otf', 56)
f_sub = ImageFont.truetype(FONT + 'Inter-Medium.otf', 22)
f_label = ImageFont.truetype(FONT + 'Inter-Bold.otf', 18)
f_item = ImageFont.truetype(FONT + 'Inter-SemiBold.otf', 21)
f_ench = ImageFont.truetype(FONT + 'Inter-Regular.otf', 19)
f_count = ImageFont.truetype(FONT + 'Inter-Bold.otf', 24)

POTION_COLOUR = {'strength': (255, 199, 0), 'swiftness': (51, 235, 255), 'fire_resistance': (255, 153, 0),
                 'healing': (248, 36, 35), 'weaving': (120, 105, 90), 'regeneration': (205, 92, 171),
                 'slowness': (139, 175, 224), 'poison': (135, 163, 99), 'harming': (169, 101, 106),
                 'turtle_master': (167, 115, 255)}
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
NO_LEVEL = {'mending', 'silk_touch', 'infinity', 'flame', 'multishot', 'channeling', 'aqua_affinity'}
BLOCK_FACES = {'oak_log': ('oak_log_top', 'oak_log'), 'respawn_anchor': ('respawn_anchor_top', 'respawn_anchor_side0'),
               'glowstone': ('glowstone', 'glowstone')}
FLAT_BLOCK = {'cobweb', 'rail'}

def title(s): return ' '.join(w.capitalize() for w in s.split('_'))

def load(path):
    try: return Image.open(path).convert('RGBA')
    except FileNotFoundError: return None

def first_frame(img):
    return img.crop((0, 0, img.width, img.width)) if img.height > img.width else img

def cube(top, side):
    """Small isometric block icon, the way the game shows blocks in an inventory."""
    n = 16 * S
    top, side = first_frame(top).resize((n, n), Image.NEAREST), first_frame(side).resize((n, n), Image.NEAREST)
    out = Image.new('RGBA', (n, n))
    w, h = n, n
    # top face: diamond
    t = top.rotate(45, expand=True, resample=Image.NEAREST).resize((w, h // 2), Image.NEAREST)
    out.alpha_composite(t, (0, 0))
    # side faces: sheared
    half = w // 2
    def shear(img, k, dark):
        img = img.resize((half, int(h * 0.62)), Image.NEAREST)
        sh = img.transform((half, int(h * 0.62) + half // 2), Image.AFFINE, (1, 0, 0, k, 1, -k * half if k > 0 else 0), Image.NEAREST)
        px = Image.new('RGBA', sh.size, (0, 0, 0, int(255 * dark)))
        return Image.composite(Image.alpha_composite(sh, px), sh, sh)
    left = shear(side, -0.5, 0.25)
    right = shear(side, 0.5, 0.45)
    out.alpha_composite(left, (0, h // 4))
    out.alpha_composite(right, (half, h // 4))
    return out

def potion(kind, name):
    base = load(f'{TEX}/item/{kind}.png')
    over = load(f'{TEX}/item/potion_overlay.png')
    eff = re.sub(r'^(strong|long)_', '', name)
    col = POTION_COLOUR.get(eff, (200, 60, 200))
    tint = Image.new('RGBA', over.size, col + (255,))
    over = Image.composite(tint, Image.new('RGBA', over.size), over.split()[3])
    img = Image.alpha_composite(over, base)
    return img.resize((16 * S, 16 * S), Image.NEAREST)

def shield():
    tex = load(f'{TEX}/entity/shield/shield_base_nopattern.png') or load(f'{TEX}/entity/shield_base_nopattern.png')
    face = tex.crop((1, 1, 13, 23)).resize((int(12 * S * 0.7), int(22 * S * 0.7)), Image.NEAREST)
    out = Image.new('RGBA', (16 * S, 16 * S))
    out.alpha_composite(face, ((16 * S - face.width) // 2, (16 * S - face.height) // 2))
    return out

def icon(item_id, comps):
    name = item_id.replace('minecraft:', '')
    if name in ('potion', 'splash_potion', 'lingering_potion'):
        m = re.search(r'potion:"minecraft:([a-z_]+)"', str(comps.get('minecraft:potion_contents', '')))
        return potion(name, m.group(1) if m else 'water')
    if name == 'shield': return shield()
    if name == 'crossbow': name = 'crossbow_standby'
    img = load(f'{TEX}/item/{name}.png')
    if img: return first_frame(img).resize((16 * S, 16 * S), Image.NEAREST)
    if name in FLAT_BLOCK:
        return first_frame(load(f'{TEX}/block/{name}.png')).resize((16 * S, 16 * S), Image.NEAREST)
    top, side = BLOCK_FACES.get(name, (name, name))
    t, s = load(f'{TEX}/block/{top}.png'), load(f'{TEX}/block/{side}.png')
    if t and s: return cube(t, s)
    ph = Image.new('RGBA', (16 * S, 16 * S), (80, 0, 10, 255))
    ImageDraw.Draw(ph).text((4, 20), name[:8], fill=WHITE, font=f_ench)
    return ph

def glint(img):
    a = img.split()[3]
    purple = Image.new('RGBA', img.size, (190, 130, 255, 0))
    purple.putalpha(a.point(lambda v: 38 if v > 0 else 0))
    return Image.alpha_composite(img, purple)

def enchants(comps):
    raw = comps.get('minecraft:enchantments')
    if not raw: return []
    try: e = json.loads(raw) if isinstance(raw, str) else raw
    except ValueError: e = dict(re.findall(r'"?minecraft:([a-z_]+)"?\s*:\s*(\d+)', raw))
    out = []
    for k, v in e.items():
        k = k.replace('minecraft:', ''); v = int(v)
        out.append(title(k) if (k in NO_LEVEL and v == 1) else f'{title(k)} {ROMAN[v] if v < len(ROMAN) else v}')
    return out

def potion_name(item_id, comps):
    m = re.search(r'potion:"minecraft:([a-z_]+)"', str(comps.get('minecraft:potion_contents', '')))
    if not m: return None
    p = m.group(1)
    lvl = ' II' if p.startswith('strong_') else ''
    dur = ' (long)' if p.startswith('long_') else ''
    eff = title(re.sub(r'^(strong|long)_', '', p)).replace('Swiftness', 'Speed')
    kind = 'Splash ' if 'splash' in item_id else ''
    return f'{kind}{eff}{lvl}{dur} potion'

def shulker_summary(comps):
    raw = str(comps.get('minecraft:container', ''))
    counts = {}
    for m in re.finditer(r'item:\{(?:components:\{"minecraft:potion_contents":\{potion:"minecraft:([a-z_]+)"\}\},)?count:(\d+),id:"minecraft:([a-z_]+)"', raw):
        pot, c, i = m.groups()
        label = potion_name(i, {'minecraft:potion_contents': f'{{potion:"minecraft:{pot}"}}'}) if pot else title(i)
        counts[label] = counts.get(label, 0) + int(c)
    return [f'{n} × {k}' for k, n in counts.items()]

def text_shadow(d, xy, s, font, fill):
    d.text((xy[0] + 3, xy[1] + 3), s, font=font, fill=(0, 0, 0))
    d.text(xy, s, font=font, fill=fill)

kits = yaml.safe_load(open(src, encoding='utf-8'))['kits']
for kid, kit in kits.items():
    items = {int(k): v for k, v in (kit.get('items') or {}).items()}
    # left column: inventory grid
    grid_w = 9 * CELL
    pad = 48
    details = []
    seen = set()
    for slot in [39, 38, 37, 36, 40] + list(range(0, 36)):
        it = items.get(slot)
        if not it: continue
        comps = it.get('components') or {}
        name = it['id'].replace('minecraft:', '')
        label = potion_name(it['id'], comps) or title(name)
        lines = enchants(comps)
        if 'shulker_box' in name: lines = shulker_summary(comps)
        key = (label, tuple(lines))
        if key in seen or (not lines and slot not in (36, 37, 38, 39, 40)): continue
        seen.add(key)
        details.append((label, lines))
    det_h = sum(34 + 26 * len(l) + 10 for _, l in details)
    grid_h = 4 * CELL + 3 * CELL + CELL + 70
    W = pad * 3 + grid_w + 560
    H = max(160 + grid_h + pad, 160 + det_h + pad)
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 10, H), fill=RED)
    name = re.sub(r'<[^>]+>', '', kit.get('name', kid))
    d.text((pad, 34), name.upper(), font=f_title, fill=WHITE)
    cat = {'SKILL': 'Skill', 'VANILLA': 'Vanilla', 'OTHER': 'Community'}.get(kit.get('category'), kit.get('category', ''))
    modes = [m for m, on in (('Ranked', kit.get('ranked')), ('Unranked', kit.get('unranked')), ('FFA', kit.get('ffa'))) if on]
    d.text((pad, 104), f'{cat} kit  ·  {" / ".join(modes) or "off"}', font=f_sub, fill=RED)

    def slot_at(x, y, it):
        d.rectangle((x, y, x + CELL - 6, y + CELL - 6), fill=SLOT, outline=(55, 55, 60), width=2)
        if not it: return
        comps = it.get('components') or {}
        ic = icon(it['id'], comps)
        if enchants(comps): ic = glint(ic)
        img.paste(ic, (x + (CELL - 6 - ic.width) // 2, y + (CELL - 6 - ic.height) // 2), ic)
        c = int(it.get('count', 1))
        if c > 1:
            s = str(c); w = d.textlength(s, font=f_count)
            text_shadow(d, (x + CELL - 12 - w, y + CELL - 38), s, f_count, WHITE)

    x0, y = pad, 160
    d.text((x0, y), 'ARMOUR + OFF-HAND', font=f_label, fill=DIM); y += 28
    for i, slot in enumerate([39, 38, 37, 36]): slot_at(x0 + i * CELL, y, items.get(slot))
    slot_at(x0 + 5 * CELL, y, items.get(40))
    y += CELL + 26
    d.text((x0, y), 'INVENTORY', font=f_label, fill=DIM); y += 28
    for r in range(3):
        for c in range(9): slot_at(x0 + c * CELL, y + r * CELL, items.get(9 + r * 9 + c))
    y += 3 * CELL + 16
    d.text((x0, y), 'HOTBAR', font=f_label, fill=DIM); y += 28
    for c in range(9): slot_at(x0 + c * CELL, y, items.get(c))

    dx, dy = pad * 2 + grid_w, 160
    d.text((dx, dy), 'ENCHANTMENTS & CONTENTS', font=f_label, fill=DIM); dy += 34
    for label, lines in details:
        d.text((dx, dy), label, font=f_item, fill=WHITE); dy += 30
        for l in lines:
            d.text((dx + 14, dy), l, font=f_ench, fill=SOFT); dy += 26
        dy += 10
    eff = kit.get('effects') or []
    if eff:
        d.text((dx, dy), 'Effects: ' + ', '.join(map(str, eff)), font=f_ench, fill=SOFT)
    img.save(f'{OUT}/{kit.get("order", 99):02d}-{kid}.png')
    print(kid)
