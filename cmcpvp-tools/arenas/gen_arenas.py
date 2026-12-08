"""Generate CMCPVP's original PvP arenas from scratch.

Every block is placed by this script (noise terrain, trees, mushrooms, rocks, rivers, lava),
so the arenas are CMCPVP's own. Each arena is written as:
  <name>.schem      Sponge schematic v2 (WorldEdit / FAWE on 1.13+ servers)
  <name>.schematic  MCEdit legacy schematic (WorldEdit 6 on 1.8 servers)
plus arenas.json with spawn points, and preview data for the 3D viewer.

Run: python3 gen_arenas.py [out_dir]
"""
import gzip, io, json, math, os, random, struct, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- blocks
# key: (modern block state, legacy id, legacy data, preview colour)
B = {
    'stone': ('minecraft:stone', 1, 0, '#7d7d7d'), 'andesite': ('minecraft:andesite', 1, 5, '#888a8a'),
    'pandesite': ('minecraft:polished_andesite', 1, 6, '#8f9191'), 'diorite': ('minecraft:diorite', 1, 3, '#c4c4c6'),
    'granite': ('minecraft:granite', 1, 1, '#9a6a5a'), 'grass': ('minecraft:grass_block[snowy=false]', 2, 0, '#5d9c3a'),
    'grass_snowy': ('minecraft:grass_block[snowy=true]', 2, 0, '#5d9c3a'),
    'dirt': ('minecraft:dirt', 3, 0, '#866043'), 'coarse': ('minecraft:coarse_dirt', 3, 1, '#77553b'),
    'podzol': ('minecraft:podzol[snowy=false]', 3, 2, '#5a3d1b'), 'cobble': ('minecraft:cobblestone', 4, 0, '#6b6b6b'),
    'mossy': ('minecraft:mossy_cobblestone', 48, 0, '#627162'), 'oak_planks': ('minecraft:oak_planks', 5, 0, '#9c7f4e'),
    'spruce_planks': ('minecraft:spruce_planks', 5, 1, '#67502f'), 'dark_planks': ('minecraft:dark_oak_planks', 5, 5, '#422b15'),
    'water': ('minecraft:water[level=0]', 9, 0, '#3f76e4'), 'lava': ('minecraft:lava[level=0]', 11, 0, '#d45a12'),
    'sand': ('minecraft:sand', 12, 0, '#dbd3a0'), 'gravel': ('minecraft:gravel', 13, 0, '#857f7e'), 'clay': ('minecraft:clay', 82, 0, '#a0a6b4'),
    'oak_log': ('minecraft:oak_log[axis=y]', 17, 0, '#6b5432'), 'spruce_log': ('minecraft:spruce_log[axis=y]', 17, 1, '#3d2a14'),
    'birch_log': ('minecraft:birch_log[axis=y]', 17, 2, '#d8d4c8'), 'dark_log': ('minecraft:dark_oak_log[axis=y]', 162, 1, '#3c2a16'),
    'spruce_log_x': ('minecraft:spruce_log[axis=x]', 17, 5, '#3d2a14'), 'spruce_log_z': ('minecraft:spruce_log[axis=z]', 17, 9, '#3d2a14'),
    'oak_leaves': ('minecraft:oak_leaves[distance=1,persistent=true]', 18, 4, '#3b7a26'),
    'spruce_leaves': ('minecraft:spruce_leaves[distance=1,persistent=true]', 18, 5, '#3d5e3d'),
    'birch_leaves': ('minecraft:birch_leaves[distance=1,persistent=true]', 18, 6, '#5c8a3c'),
    'dark_leaves': ('minecraft:dark_oak_leaves[distance=1,persistent=true]', 161, 5, '#2f6420'),
    'white_wool': ('minecraft:white_wool', 35, 0, '#e9ecec'), 'red_wool': ('minecraft:red_wool', 35, 14, '#a12722'),
    'black_wool': ('minecraft:black_wool', 35, 15, '#141519'), 'gray_wool': ('minecraft:gray_wool', 35, 7, '#3e4447'),
    'red_cap': ('minecraft:red_mushroom_block[down=false,east=true,north=true,south=true,up=true,west=true]', 100, 14, '#b5332f'),
    'brown_cap': ('minecraft:brown_mushroom_block[down=false,east=true,north=true,south=true,up=true,west=true]', 99, 14, '#8c6a53'),
    'stem': ('minecraft:mushroom_stem[down=true,east=true,north=true,south=true,up=true,west=true]', 99, 10, '#cfc8b8'),
    'quartz': ('minecraft:quartz_block', 155, 0, '#ece6df'), 'obsidian': ('minecraft:obsidian', 49, 0, '#1b1427'),
    'glowstone': ('minecraft:glowstone', 89, 0, '#fbda74'), 'netherrack': ('minecraft:netherrack', 87, 0, '#6e3533'),
    'soul_sand': ('minecraft:soul_sand', 88, 0, '#544033'), 'nether_bricks': ('minecraft:nether_bricks', 112, 0, '#2c161a'),
    'nether_fence': ('minecraft:nether_brick_fence', 113, 0, '#2c161a'), 'quartz_ore': ('minecraft:nether_quartz_ore', 153, 0, '#8a4a4a'),
    'snow_block': ('minecraft:snow_block', 80, 0, '#f8f8f8'), 'snow': ('minecraft:snow[layers=1]', 78, 0, '#f0f0f0'),
    'ice': ('minecraft:ice', 79, 0, '#9cc0f7'), 'packed_ice': ('minecraft:packed_ice', 174, 0, '#a0b8f0'),
    'bricks_stone': ('minecraft:stone_bricks', 98, 0, '#7a7a7a'), 'bricks_mossy': ('minecraft:mossy_stone_bricks', 98, 1, '#6f7a68'),
    'bricks_cracked': ('minecraft:cracked_stone_bricks', 98, 2, '#767676'),
    'oak_fence': ('minecraft:oak_fence', 85, 0, '#9c7f4e'), 'spruce_fence': ('minecraft:spruce_fence', 188, 0, '#67502f'),
    'rail': ('minecraft:rail[shape=east_west]', 66, 1, '#8a7a5a'), 'rail_ns': ('minecraft:rail[shape=north_south]', 66, 0, '#8a7a5a'),
    'torch': ('minecraft:torch', 50, 5, '#ffd000'), 'tall_grass': ('minecraft:grass', 31, 1, '#6aa23c'),
    'fern': ('minecraft:fern', 31, 2, '#5a8a3c'), 'poppy': ('minecraft:poppy', 38, 0, '#d33030'),
    'dandelion': ('minecraft:dandelion', 37, 0, '#e5d228'), 'daisy': ('minecraft:oxeye_daisy', 38, 8, '#eeeeee'),
    'red_tulip': ('minecraft:red_tulip', 38, 4, '#d33030'), 'white_tulip': ('minecraft:white_tulip', 38, 6, '#eeeeee'),
    'red_shroom': ('minecraft:red_mushroom', 40, 0, '#c03030'), 'brown_shroom': ('minecraft:brown_mushroom', 39, 0, '#9c7a5a'),
    'coal_ore': ('minecraft:coal_ore', 16, 0, '#5a5a5a'), 'iron_ore': ('minecraft:iron_ore', 15, 0, '#8a7a6a'),
    'redstone_ore': ('minecraft:redstone_ore[lit=false]', 73, 0, '#8a3a3a'), 'coal_block': ('minecraft:coal_block', 173, 0, '#151515'),
    'redstone_block': ('minecraft:redstone_block', 152, 0, '#a01a0a'), 'barrier': ('minecraft:barrier', 166, 0, None),
    'red_terracotta': ('minecraft:red_terracotta', 159, 14, '#8f3d2e'), 'white_terracotta': ('minecraft:white_terracotta', 159, 0, '#d1b1a1'),
    'black_terracotta': ('minecraft:black_terracotta', 159, 15, '#251610'), 'gray_terracotta': ('minecraft:gray_terracotta', 159, 7, '#392a23'),
    'hay': ('minecraft:hay_block[axis=y]', 170, 0, '#a88f1a'), 'cobble_wall': ('minecraft:cobblestone_wall', 139, 0, '#6b6b6b'),
    'stone_slab': ('minecraft:stone_brick_slab[type=bottom]', 44, 5, '#7a7a7a'), 'bookshelf': ('minecraft:bookshelf', 47, 0, '#9c7f4e'),
    'red_sand': ('minecraft:red_sand', 12, 1, '#a9561f'), 'terracotta': ('minecraft:terracotta', 172, 0, '#975d43'),
    'orange_terracotta': ('minecraft:orange_terracotta', 159, 1, '#a1531d'), 'yellow_terracotta': ('minecraft:yellow_terracotta', 159, 4, '#ba8523'),
    'brown_terracotta': ('minecraft:brown_terracotta', 159, 12, '#4d3324'), 'light_gray_terracotta': ('minecraft:light_gray_terracotta', 159, 8, '#876a61'),
    'sandstone': ('minecraft:sandstone', 24, 0, '#d8cb9b'), 'cut_sandstone': ('minecraft:smooth_sandstone', 24, 2, '#dbcf9f'),
    'cactus': ('minecraft:cactus[age=0]', 81, 0, '#5a8a2a'), 'dead_bush': ('minecraft:dead_bush', 32, 0, '#8a6a3a'),
    'chiseled_bricks': ('minecraft:chiseled_stone_bricks', 98, 3, '#777777'), 'brick_slab': ('minecraft:stone_brick_slab[type=bottom]', 44, 5, '#7a7a7a'),
    'birch_planks': ('minecraft:birch_planks', 5, 2, '#c4b07b'),
    'sea_lantern': ('minecraft:sea_lantern', 169, 0, '#c0e0d0'), 'iron_block': ('minecraft:iron_block', 42, 0, '#d8d8d8'),
}
SEE_THROUGH = {'water', 'lava', 'barrier', 'tall_grass', 'fern', 'poppy', 'dandelion', 'daisy', 'red_tulip', 'white_tulip', 'red_shroom',
               'brown_shroom', 'torch', 'rail', 'rail_ns', 'snow', 'oak_fence', 'spruce_fence', 'nether_fence', 'cobble_wall', 'ice', 'stone_slab', 'brick_slab', 'dead_bush', 'cactus'}
PLANTS = {'tall_grass', 'fern', 'poppy', 'dandelion', 'daisy', 'red_tulip', 'white_tulip', 'red_shroom', 'brown_shroom', 'torch', 'snow', 'rail', 'rail_ns', 'dead_bush'}


# ---------------------------------------------------------------- noise
def _h(ix, iz, seed):
    n = (ix * 374761393 + iz * 668265263 + seed * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffffff) / 0xffffff

def vnoise(x, z, s, seed):
    x /= s; z /= s; ix, iz = math.floor(x), math.floor(z); fx, fz = x - ix, z - iz
    fx = fx * fx * (3 - 2 * fx); fz = fz * fz * (3 - 2 * fz)
    a, b = _h(ix, iz, seed), _h(ix + 1, iz, seed); c, d = _h(ix, iz + 1, seed), _h(ix + 1, iz + 1, seed)
    return (a + (b - a) * fx) + ((c + (d - c) * fx) - (a + (b - a) * fx)) * fz

def fbm(x, z, s, seed, o=4):
    t, amp, norm = 0, 1, 0
    for i in range(o):
        t += vnoise(x, z, s / (2 ** i), seed + i * 17) * amp; norm += amp; amp *= .5
    return t / norm

def n3(x, y, z, seed):
    return _h(x * 7 + y * 131, z * 13 - y * 31, seed)


# ---------------------------------------------------------------- world
class World:
    def __init__(self, name, size, height, seed):
        self.name, self.W, self.L, self.H = name, size, size, height
        self.b = {}; self.seed = seed; self.rng = random.Random(seed); self.spawns = []
        self.top = {}

    def set(self, x, y, z, k, force=True):
        if 0 <= x < self.W and 0 <= z < self.L and 0 <= y < self.H:
            if force or (x, y, z) not in self.b: self.b[(x, y, z)] = k

    def get(self, x, y, z): return self.b.get((x, y, z))

    def mirror(self, x, z): return self.W - 1 - x, self.L - 1 - z

    # floating island: top surface from heightmap, tapered stone underside
    def island(self, R, top_fn, mat_fn, depth=26, cx=None, cz=None):
        cx = self.W / 2 - .5 if cx is None else cx; cz = self.L / 2 - .5 if cz is None else cz
        for x in range(self.W):
            for z in range(self.L):
                dx, dz = x - cx, z - cz; d = math.hypot(dx, dz); a = math.atan2(dz, dx)
                edge = R * (.86 + .14 * fbm(math.cos(a) * 30, math.sin(a) * 30, 18, self.seed + 5))
                if d > edge: continue
                e = d / edge; T = int(round(top_fn(x, z, e)))
                deep = (depth * (1 - e ** 2) ** .7 + 3) * (.65 + .7 * fbm(x, z, 14, self.seed + 9))
                bot = int(T - deep)
                for y in range(max(0, bot), T + 1):
                    k = mat_fn(x, y, z, T, T - y)
                    if k: self.set(x, y, z, k)
                self.top[(x, z)] = T

    def surface(self, x, z):
        return self.top.get((x, z))

    def box_barrier(self, x0, z0, x1, z1, y0, y1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                for y in range(y0, y1 + 1):
                    if (edge or y == y1) and self.get(x, y, z) is None: self.set(x, y, z, 'barrier')

    # ---------- props
    def spruce(self, x, y, z, h, snowy=False):
        for i in range(h): self.set(x, y + i, z, 'spruce_log')
        r = 0; top = y + h
        for yy in range(top + 1, y + 2, -1):
            r = (r + 1) % 4 if yy < top - 1 else min(r + 1, 1)
            rr = min(r, 1 + (top - yy) // 3)
            for dx in range(-rr, rr + 1):
                for dz in range(-rr, rr + 1):
                    if abs(dx) + abs(dz) <= rr + (1 if rr > 1 else 0) and not (dx == 0 and dz == 0 and yy < top):
                        self.set(x + dx, yy, z + dz, 'spruce_leaves', False)
                        if snowy and self.get(x + dx, yy + 1, z + dz) is None and self.rng.random() < .7:
                            self.set(x + dx, yy + 1, z + dz, 'snow', False)
        self.set(x, top + 1, z, 'spruce_leaves'); self.set(x, top + 2, z, 'spruce_leaves')
        if snowy: self.set(x, top + 3, z, 'snow')

    def oak(self, x, y, z, h, log='oak_log', leaves='oak_leaves'):
        for i in range(h): self.set(x, y + i, z, log)
        for dy in range(-2, 2):
            r = 2 if dy < 0 else 1
            for dx in range(-r - 1, r + 2):
                for dz in range(-r - 1, r + 2):
                    if dx * dx + dz * dz <= (r + .6) ** 2 + (self.rng.random() * 1.2):
                        self.set(x + dx, y + h + dy, z + dz, leaves, False)
        self.set(x, y + h + 2, z, leaves, False)

    def big_oak(self, x, y, z, h):
        for i in range(h):
            for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)): self.set(x + dx, y + i, z + dz, 'dark_log')
        for k in range(3):
            a = self.rng.random() * 6.28; bx, bz = x + int(math.cos(a) * 3), z + int(math.sin(a) * 3); by = y + h - 2 + k
            for t in range(4): self.set(int(x + (bx - x) * t / 3), by - 1 + t // 2, int(z + (bz - z) * t / 3), 'dark_log')
            self.blob(bx, by + 2, bz, 3.2, 'dark_leaves')
        self.blob(x, y + h + 1, z, 4, 'dark_leaves')

    def blob(self, cx, cy, cz, r, k):
        R = int(r) + 1
        for dx in range(-R, R + 1):
            for dy in range(-R, R + 1):
                for dz in range(-R, R + 1):
                    if dx * dx + (dy * 1.4) ** 2 + dz * dz <= r * r * (.8 + .35 * n3(cx + dx, cy + dy, cz + dz, self.seed)):
                        self.set(cx + dx, cy + dy, cz + dz, k, False)

    def mushroom(self, x, y, z, h, r, cap='red_cap', spots='white_wool', lean=(0, 0)):
        thick = 1 if r < 5 else 2
        for i in range(h):
            ox, oz = round(lean[0] * i / h), round(lean[1] * i / h)
            for dx in range(-thick + 1, thick):
                for dz in range(-thick + 1, thick):
                    if abs(dx) + abs(dz) < thick + (1 if thick > 1 else 0): self.set(x + ox + dx, y + i, z + oz + dz, 'stem')
        cx, cz, top = x + lean[0], z + lean[1], y + h
        ch = max(3, int(r * .75))
        for dy in range(-1, ch + 1):
            rr = r * math.sqrt(max(0, 1 - (dy / (ch + .5)) ** 2)) + (1 if dy <= 0 else 0)
            for dx in range(-int(rr) - 1, int(rr) + 2):
                for dz in range(-int(rr) - 1, int(rr) + 2):
                    dd = math.hypot(dx, dz)
                    if dd <= rr and (dd > rr - 1.6 or dy == ch or dy == -1 and dd > rr - 2.2):
                        k = cap
                        if spots and dy >= 0 and n3(cx + dx, top + dy, cz + dz, self.seed + 3) > .86: k = spots
                        if dy == -1: k = 'stem' if dd < rr - 1.2 else cap
                        self.set(cx + dx, top + dy, cz + dz, k)

    def boulder(self, x, y, z, r, mats=('stone', 'andesite', 'cobble', 'mossy')):
        R = int(r) + 1
        for dx in range(-R, R + 1):
            for dy in range(-R, R + 1):
                for dz in range(-R, R + 1):
                    if dx * dx + (dy * 1.25) ** 2 + dz * dz <= r * r * (.75 + .4 * n3(x + dx, y + dy, z + dz, self.seed + 1)):
                        k = mats[int(n3(x + dx, y + dy, z + dz, self.seed + 2) * len(mats))]
                        if dy >= R - 1 and 'mossy' in mats and n3(dx, dy, dz, 9) > .5: k = 'mossy'
                        self.set(x + dx, y + dy, z + dz, k)

    def plants(self, x, z, kinds, chance):
        T = self.surface(x, z)
        if T is None: return
        if self.get(x, T, z) in ('grass', 'podzol', 'grass_snowy') and self.get(x, T + 1, z) is None and self.rng.random() < chance:
            self.set(x, T + 1, z, self.rng.choice(kinds))

    def spawn_pair(self, x, y, z, yaw):
        mx, mz = self.mirror(x, z)
        self.spawns = [{'x': x + .5, 'y': y, 'z': z + .5, 'yaw': yaw}, {'x': mx + .5, 'y': y, 'z': mz + .5, 'yaw': (yaw + 180) % 360}]


def pick(seed, x, y, z, table):
    r = n3(x, y, z, seed); acc = 0
    for k, p in table:
        acc += p
        if r < acc: return k
    return table[-1][0]


# ================================================================ 1. CRIMSON RING
def crimson_ring():
    w = World('Crimson Ring', 150, 96, 101); C = 74.5; F = 40; P = 30  # pit half size
    w.C, w.P, w.F = C, P, F
    def top(x, z, e):
        d = max(abs(x - C), abs(z - C)) - P
        if d <= 0: return F + (1 if fbm(x, z, 9, 7) > .78 else 0)
        rise = min(16, d * 1.1) + fbm(x, z, 22, 8) * 9 * min(1, d / 10)
        return F + rise - max(0, (e - .82) * 40)
    def mat(x, y, z, T, depth):
        inside = max(abs(x - C), abs(z - C)) <= P
        if depth == 0:
            if inside:
                f = fbm(x, z, 7, 31)
                return 'podzol' if f > .66 else 'coarse' if f < .3 else 'grass'
            slope = abs((w.top.get((x + 1, z)) or T) - T) + abs((w.top.get((x, z + 1)) or T) - T)
            return 'grass' if slope < 3 else pick(2, x, y, z, [('stone', .5), ('andesite', .3), ('coarse', .2)])
        if depth < 4: return 'dirt'
        return pick(3, x, y, z, [('stone', .55), ('andesite', .22), ('granite', .08), ('cobble', .1), ('coal_ore', .05)])
    w.island(73, top, mat, depth=34)
    # giant mushrooms around the rim, point-symmetric for fairness
    rng = random.Random(5)
    for i in range(9):
        a = i / 9 * math.pi + rng.uniform(-.12, .12); rad = rng.uniform(42, 56)
        x, z = int(C + math.cos(a) * rad), int(C + math.sin(a) * rad)
        h, r = rng.randint(9, 17), rng.randint(4, 8); red = i % 3 != 1
        lean = (rng.randint(-2, 2), rng.randint(-2, 2))
        for (px, pz), ln in (((x, z), lean), (w.mirror(x, z), (-lean[0], -lean[1]))):
            T = w.surface(px, pz)
            if T and max(abs(px - C), abs(pz - C)) > P + 3 + r: w.mushroom(px, T + 1, pz, h, r, 'red_cap' if red else 'brown_cap', 'white_wool' if red else None, ln)
    # small shroom clusters and oaks between them
    for i in range(26):
        a = rng.random() * math.pi; rad = rng.uniform(38, 64); x, z = int(C + math.cos(a) * rad), int(C + math.sin(a) * rad)
        for px, pz in ((x, z), w.mirror(x, z)):
            T = w.surface(px, pz)
            if T and w.get(px, T + 1, pz) is None and max(abs(px - C), abs(pz - C)) > P + 5:
                if i % 4 == 0: w.oak(px, T + 1, pz, rng.randint(4, 6))
                else: w.mushroom(px, T + 1, pz, rng.randint(3, 5), 2, 'red_cap', 'white_wool')
    for x in range(w.W):
        for z in range(w.L):
            inside = max(abs(x - C), abs(z - C)) <= P
            w.plants(x, z, ['tall_grass'] * 3 + ['red_shroom', 'poppy', 'red_tulip', 'white_tulip', 'daisy'], .05 if inside else .22)
    # red and white quartz/redstone rim inlay marking the pit edge
    for t in range(-P, P + 1):
        for (x, z) in ((C + t, C - P - 1), (C + t, C + P + 1), (C - P - 1, C + t), (C + P + 1, C + t)):
            x, z = int(x), int(z); T = w.surface(x, z)
            if T: w.set(x, T, z, 'red_terracotta' if (t // 3) % 2 else 'white_terracotta')
    w.box_barrier(int(C - P), int(C - P), int(C + P), int(C + P), F + 1, F + 26)
    w.spawn_pair(int(C - P + 6), F + 1, int(C), 270)
    return w


# ================================================================ 2. DEEP QUARRY
def deep_quarry():
    w = World('Deep Quarry', 150, 110, 202); C = 74.5; F = 44; P = 28
    w.C, w.P, w.F = C, P, F
    def top(x, z, e):
        d = max(abs(x - C), abs(z - C)) - P
        if d <= 0: return F
        step = min(4, int(d // 6)); rim = F + step * 6 + (min(6, d - step * 6) if step < 4 else 0)
        if d > 30: rim = F + 26 + fbm(x, z, 20, 4) * 8
        return rim - max(0, (e - .84) * 40)
    def mat(x, y, z, T, depth):
        d = max(abs(x - C), abs(z - C)) - P
        if depth == 0:
            if d <= 0:
                f = fbm(x, z, 6, 41)
                return 'gravel' if f > .64 else 'stone' if f < .3 else 'coarse'
            if d > 30: return pick(5, x, 0, z, [('grass', .75), ('podzol', .25)])
            return pick(6, x, 0, z, [('gravel', .4), ('coarse', .35), ('stone', .25)])
        if d > 30 and depth < 4: return 'dirt'
        band = (y // 3) % 4
        return pick(7 + band, x, y, z, [('stone', .5), ('andesite', .2), ('cobble', .12), ('gravel', .05), ('coal_ore', .05), ('iron_ore', .04), ('redstone_ore', .04)])
    w.island(74, top, mat, depth=40)
    rng = random.Random(9)
    # mine rails and timber frames on the second terrace, all four walls
    for side in range(4):
        for t in range(-P - 9, P + 10):
            if side == 0: x, z = C + t, C - P - 9
            elif side == 1: x, z = C + t, C + P + 9
            elif side == 2: x, z = C - P - 9, C + t
            else: x, z = C + P + 9, C + t
            x, z = int(x), int(z); T = w.surface(x, z)
            if not T: continue
            w.set(x, T + 1, z, 'rail' if side < 2 else 'rail_ns')
            if t % 8 == 0:  # timber frame over the track
                for dy in range(1, 5): w.set(x, T + dy, z, 'spruce_fence' if dy < 4 else 'spruce_planks')
                ox, oz = (0, 1) if side < 2 else (1, 0)
                for k in (-1, 1):
                    for dy in range(1, 5): w.set(x + ox * k * 2, T + dy, z + oz * k * 2, 'spruce_fence' if dy < 4 else 'spruce_planks')
                    w.set(x + ox * k, T + 4, z + oz * k, 'spruce_planks')
                w.set(x, T + 3, z + (1 if side == 0 else -1 if side == 1 else 0), 'glowstone')
    # spruce forest on the rim plateau
    for i in range(70):
        a = rng.random() * math.pi; rad = rng.uniform(52, 68); x, z = int(C + math.cos(a) * rad), int(C + math.sin(a) * rad)
        for px, pz in ((x, z), w.mirror(x, z)):
            T = w.surface(px, pz)
            if T and w.get(px, T, pz) in ('grass', 'podzol') and w.get(px, T + 1, pz) is None: w.spruce(px, T + 1, pz, rng.randint(6, 11))
    for i in range(10):
        a = rng.random() * math.pi; rad = rng.uniform(40, 64); x, z = int(C + math.cos(a) * rad), int(C + math.sin(a) * rad)
        for px, pz in ((x, z), w.mirror(x, z)):
            T = w.surface(px, pz)
            if T and max(abs(px - C), abs(pz - C)) > P + 5: w.boulder(px, T, pz, rng.uniform(1.8, 3))
    # ore carts: small piles of ore blocks and hay on the floor corners
    for (x, z) in ((C - P + 2, C - P + 2), (C + P - 2, C + P - 2)):
        w.boulder(int(x), F + 1, int(z), 1.6, ('iron_ore', 'coal_ore', 'redstone_ore', 'stone'))
    for x in range(w.W):
        for z in range(w.L): w.plants(x, z, ['fern', 'tall_grass', 'brown_shroom'], .25)
    w.box_barrier(int(C - P), int(C - P), int(C + P), int(C + P), F + 1, F + 26)
    w.spawn_pair(int(C - P + 5), F + 1, int(C), 270)
    return w


# ================================================================ 3. FROSTBITE
def frostbite():
    w = World('Frostbite', 140, 90, 303); C = 69.5; F = 34; P = 32
    w.C, w.P, w.F = C, P, F
    def top(x, z, e):
        d = max(abs(x - C), abs(z - C)) - P
        if d <= 0: return F
        cliff = min(20, d * 2.2) * (.75 + .5 * fbm(x, z, 12, 3))
        return F + cliff - max(0, (e - .85) * 45)
    def mat(x, y, z, T, depth):
        d = max(abs(x - C), abs(z - C)) - P
        if depth == 0:
            if d <= 0:
                f = fbm(x, z, 8, 51) + (d + 6) * .05 * (d > -6)
                return 'snow_block' if f > .62 else 'packed_ice' if f < .26 else 'grass_snowy' if f > .5 else 'grass'
            return pick(11, x, y, z, [('snow_block', .7), ('packed_ice', .1), ('stone', .2)])
        if d > 0 and depth < 3: return 'snow_block'
        return pick(12 + (y // 4) % 3, x, y, z, [('stone', .45), ('andesite', .2), ('diorite', .15), ('packed_ice', .1), ('snow_block', .1)])
    w.island(68, top, mat, depth=30)
    rng = random.Random(3)
    for x in range(w.W):
        for z in range(w.L):
            T = w.surface(x, z)
            if T is None: continue
            d = max(abs(x - C), abs(z - C)) - P
            if d > 0 and w.get(x, T + 1, z) is None and rng.random() < .8: w.set(x, T + 1, z, 'snow')
            elif d <= -2: w.plants(x, z, ['tall_grass', 'fern', 'white_tulip'], .06)
    # frozen ponds in two opposite corners, spruces inside the arena off the centre line
    for (x, z) in ((C - P + 7, C + P - 8),):
        for px, pz in ((int(x), int(z)), w.mirror(int(x), int(z))):
            for dx in range(-4, 5):
                for dz in range(-3, 4):
                    if dx * dx / 16 + dz * dz / 9 <= 1: w.set(px + dx, F, pz + dz, 'ice'); w.set(px + dx, F - 1, pz + dz, 'packed_ice')
    for (x, z, h) in ((C - 12, C - 18, 12), (C + 4, C - 24, 9), (C - 22, C + 6, 10)):
        for px, pz in ((int(x), int(z)), w.mirror(int(x), int(z))): w.spruce(px, F + 1, pz, h, snowy=True)
    for i in range(46):
        a = rng.random() * math.pi; rad = rng.uniform(44, 62); x, z = int(C + math.cos(a) * rad), int(C + math.sin(a) * rad)
        for px, pz in ((x, z), w.mirror(x, z)):
            T = w.surface(px, pz)
            if T and max(abs(px - C), abs(pz - C)) > P + 4: w.spruce(px, T + 1, pz, rng.randint(7, 13), snowy=True)
    # spectator stands with red and white flags on the north and south cliffs
    for side in (-1, 1):
        z0 = int(C + side * (P + 3))
        for x in range(int(C - 12), int(C + 13)):
            for step in range(3):
                z = z0 + side * step * 1; T = F + 2 + step * 2
                for y in range(F, T + 1): w.set(x, y, z, 'spruce_planks' if y == T else 'stone')
            if x % 6 == 0:
                for dy in range(1, 7): w.set(x, F + 7 + dy, z0 + side * 2, 'spruce_fence')
                for dy in range(3): w.set(x + 1, F + 13 - dy, z0 + side * 2, 'red_wool' if dy % 2 == 0 else 'white_wool')
    w.box_barrier(int(C - P), int(C - P), int(C + P), int(C + P), F + 1, F + 24)
    w.spawn_pair(int(C - P + 6), F + 1, int(C), 270)
    return w


# ================================================================ 4. RIVERSIDE
def riverside():
    w = World('Riverside', 112, 70, 404); C = 55.5; F = 32; P = 36
    w.C, w.P, w.F = C, P, F
    river = lambda z: C + math.sin((z - C) / 13) * 9 + math.sin((z - C) / 5.5) * 2
    def top(x, z, e):
        h = F + (fbm(x, z, 16, 2) - .5) * (2 if max(abs(x - C), abs(z - C)) < P else 7)
        if max(abs(x - C), abs(z - C)) >= P: h += (max(abs(x - C), abs(z - C)) - P) * .5
        dr = abs(x - river(z))
        if dr < 4: h = F - 2 + dr * .3
        elif dr < 6: h = min(h, F)
        return h - max(0, (e - .85) * 30)
    def mat(x, y, z, T, depth):
        dr = abs(x - river(z))
        if depth == 0:
            if dr < 6: return pick(21, x, 0, z, [('sand', .5), ('gravel', .3), ('clay', .2)])
            return pick(22, x, 0, z, [('grass', .9), ('podzol', .05), ('coarse', .05)])
        if depth < 4: return 'dirt' if dr >= 6 else 'sand'
        return pick(23, x, y, z, [('stone', .6), ('andesite', .2), ('cobble', .1), ('gravel', .1)])
    w.island(56, top, mat, depth=24)
    # river water
    for z in range(w.L):
        for x in range(w.W):
            if abs(x - river(z)) < 4 and (x, z) in w.top:
                for y in range(w.top[(x, z)] + 1, F): w.set(x, y, z, 'water')
    # stone-brick road with a timber bridge, crossing west to east
    for x in range(w.W):
        for dz in range(-2, 3):
            z = int(C) + dz; T = w.surface(x, z)
            if T is None: continue
            if abs(x - river(z)) < 6:
                w.set(x, F, z, 'spruce_planks')
                if abs(dz) == 2: w.set(x, F + 1, z, 'spruce_fence')
            else: w.set(x, T, z, pick(24, x, 0, z, [('bricks_stone', .45), ('bricks_mossy', .2), ('bricks_cracked', .15), ('gravel', .2)]))
    rng = random.Random(4)
    # mirrored boulders, trees and lanterns
    for (x, z, r) in ((C - 22, C - 16, 2.6), (C - 8, C + 20, 2.2), (C - 28, C + 14, 3), (C + 14, C - 26, 2)):
        for px, pz in ((int(x), int(z)), w.mirror(int(x), int(z))):
            T = w.surface(px, pz); w.boulder(px, T, pz, r)
    for i in range(34):
        x, z = rng.randint(2, w.W - 3), rng.randint(2, w.L // 2)
        if max(abs(x - C), abs(z - C)) < P - 4 and rng.random() < .7: continue
        for px, pz in ((x, z), w.mirror(x, z)):
            T = w.surface(px, pz)
            if T and abs(px - river(pz)) > 6 and w.get(px, T, pz) == 'grass' and w.get(px, T + 1, pz) is None:
                (w.oak if i % 3 else lambda a, b, c, h: w.oak(a, b, c, h, 'birch_log', 'birch_leaves'))(px, T + 1, pz, rng.randint(4, 6))
    w.big_oak(int(C + 20), w.surface(int(C + 20), int(C + 24)) + 1, int(C + 24), 7)
    mx, mz = w.mirror(int(C + 20), int(C + 24)); w.big_oak(mx - 1, w.surface(mx, mz) + 1, mz - 1, 7)
    # camps at each end of the road: tent, crates and a lantern post
    for sx, face in ((int(C - P + 4), 1),):
        for px, pz, f in ((sx, int(C) + 6, face), (*w.mirror(sx, int(C) + 6), -face)):
            T = w.surface(px, pz) or F
            for k in range(5):
                for h in range(3):
                    for s in (-1, 1):
                        w.set(px + s * (2 - h), T + 1 + h, pz + f * k, 'red_wool' if (k + h) % 2 else 'white_wool')
                w.set(px, T + 4, pz + f * k, 'red_wool')
            for k in range(3): w.set(px + 4, T + 1 + (k == 2), pz + f * (k - 2), 'oak_planks' if k < 2 else 'hay')
            for dy in range(1, 4): w.set(px - 4, T + dy, pz + f * 2, 'spruce_fence')
            w.set(px - 4, T + 4, pz + f * 2, 'glowstone')
    for x in range(w.W):
        for z in range(w.L): w.plants(x, z, ['tall_grass'] * 4 + ['poppy', 'dandelion', 'daisy', 'red_tulip', 'fern'], .2)
    w.box_barrier(int(C - P), int(C - P), int(C + P), int(C + P), F - 3, F + 22)
    w.spawn_pair(int(C - P + 6), F + 1, int(C), 270)
    return w


# ================================================================ 5. NETHERRIFT
def netherrift():
    w = World('Netherrift', 120, 84, 505); C = 59.5; F = 36; P = 30
    w.C, w.P, w.F = C, P, F
    def top(x, z, e):
        d = max(abs(x - C), abs(z - C)) - P
        if d <= 0: return F
        if d <= 4: return F - 2  # lava moat
        return F + (fbm(x, z, 10, 6) * 10) * min(1, (d - 4) / 6) - max(0, (e - .8) * 40)
    def mat(x, y, z, T, depth):
        d = max(abs(x - C), abs(z - C)) - P
        if depth == 0:
            if d <= 0:
                if (int(x) + int(z)) % 2 == 0 and abs(x - C) < 6 and abs(z - C) < 6: return 'red_terracotta'
                f = fbm(x, z, 7, 61)
                return 'soul_sand' if f > .68 else 'netherrack' if f > .52 else 'nether_bricks'
            if d <= 4: return 'obsidian'
        return pick(32, x, y, z, [('netherrack', .7), ('quartz_ore', .08), ('soul_sand', .07), ('obsidian', .05), ('coal_block', .05), ('gravel', .05)])
    w.island(60, top, mat, depth=34)
    # lava moat with nether brick fence rails, gaps closed by the barrier box anyway
    for x in range(w.W):
        for z in range(w.L):
            d = max(abs(x - C), abs(z - C)) - P
            if 0 < d <= 4 and (x, z) in w.top:
                w.set(x, F - 1, z, 'lava')
                if d == 4: w.set(x, F, z, 'nether_bricks'); w.set(x, F + 1, z, 'nether_fence')
    rng = random.Random(6)
    # basalt-style spires with glowstone crowns
    for i in range(16):
        a = rng.random() * math.pi; rad = rng.uniform(40, 54); x, z = int(C + math.cos(a) * rad), int(C + math.sin(a) * rad)
        h, r = rng.randint(8, 22), rng.uniform(1.5, 3.2)
        for px, pz in ((x, z), w.mirror(x, z)):
            T = w.surface(px, pz)
            if T is None or max(abs(px - C), abs(pz - C)) <= P + 7: continue
            for dy in range(h):
                rr = r * (1 - dy / h * .7)
                for dx in range(-3, 4):
                    for dz in range(-3, 4):
                        if dx * dx + dz * dz <= rr * rr: w.set(px + dx, T + dy, pz + dz, 'coal_block' if n3(px + dx, T + dy, pz + dz, 4) > .4 else 'obsidian')
            w.blob(px, T + h, pz, 1.6, 'glowstone')
    # hanging glowstone under the island
    for i in range(30):
        x, z = rng.randint(20, w.W - 20), rng.randint(20, w.L - 20)
        ys = [y for y in range(w.H) if w.get(x, y, z)]
        if ys: w.blob(x, min(ys) - 1, z, rng.uniform(1.2, 2.2), 'glowstone')
    # spawn gates: nether brick arches with red banners
    for gx in (int(C - P + 2),):
        for px, pz, f in ((gx, int(C), 1), (*w.mirror(gx, int(C)), -1)):
            for dz in (-4, 4):
                for dy in range(1, 8): w.set(px, F + dy, pz + dz, 'nether_bricks')
            for dz in range(-4, 5): w.set(px, F + 8, pz + dz, 'nether_bricks')
            for dz in (-3, 3):
                for dy in range(5, 8): w.set(px, F + dy, pz + dz, 'red_wool')
            w.set(px, F + 8, pz, 'glowstone')
    w.box_barrier(int(C - P), int(C - P), int(C + P), int(C + P), F + 1, F + 24)
    w.spawn_pair(int(C - P + 6), F + 1, int(C), 270)
    return w


# ================================================================ detail pass (all arenas)
STYLE = {
    'Crimson Ring': dict(wall=('mossy', 'cobble', 'bricks_mossy'), fence='oak_fence', light='glowstone', flowers=('poppy', 'red_tulip', 'red_shroom'), log='oak_log'),
    'Deep Quarry': dict(wall=('cobble', 'stone', 'andesite'), fence='spruce_fence', light='glowstone', flowers=('fern', 'brown_shroom'), log='spruce_log'),
    'Frostbite': dict(wall=('bricks_stone', 'bricks_cracked', 'packed_ice'), fence='spruce_fence', light='sea_lantern', flowers=('white_tulip', 'fern'), log='spruce_log'),
    'Riverside': dict(wall=('bricks_mossy', 'bricks_stone', 'mossy'), fence='oak_fence', light='glowstone', flowers=('dandelion', 'daisy', 'poppy'), log='birch_log'),
    'Netherrift': dict(wall=('nether_bricks', 'obsidian', 'black_terracotta'), fence='nether_fence', light='glowstone', flowers=(), log=None),
    'Sunfields': dict(wall=('bricks_mossy', 'mossy', 'cobble'), fence='oak_fence', light='glowstone', flowers=('dandelion', 'daisy', 'poppy', 'red_tulip'), log='birch_log'),
    'Mesa': dict(wall=('cut_sandstone', 'sandstone', 'terracotta'), fence='oak_fence', light='glowstone', flowers=('dead_bush',), log=None),
    'Old Ruins': dict(wall=('bricks_mossy', 'bricks_cracked', 'bricks_stone'), fence='oak_fence', light='glowstone', flowers=('fern', 'daisy', 'poppy'), log='oak_log'),
}

def cheb(w, x, z): return max(abs(x - w.C), abs(z - w.C))

def ruin_wall(w, x, z, length, axis, mats, h=2, y=None):
    """Broken low wall: jagged top, a gap or two, moss creeping in."""
    for i in range(length):
        px, pz = (x + i, z) if axis == 'x' else (x, z + i)
        T = w.surface(px, pz) if y is None else y
        if T is None: continue
        hh = h - (1 if n3(px, 0, pz, 71) > .7 else 0) + (1 if n3(px, 1, pz, 72) > .85 else 0)
        if n3(px, 2, pz, 73) > .88 and 0 < i < length - 1: hh = 0  # gap
        for dy in range(1, hh + 1): w.set(px, T + dy, pz, mats[int(n3(px, T + dy, pz, 74) * len(mats))])

def lantern_post(w, x, z, st):
    T = w.surface(x, z)
    if T is None or w.get(x, T + 1, z) is not None: return
    for dy in range(1, 4): w.set(x, T + dy, z, st['fence'])
    w.set(x, T + 4, z, st['light'])

def fallen_log(w, x, z, length, axis, log):
    T = w.surface(x, z)
    if T is None: return
    for i in range(length):
        px, pz = (x + i, z) if axis == 'x' else (x, z + i)
        if w.surface(px, pz) != T or w.get(px, T + 1, pz) is not None: return
    for i in range(length):
        px, pz = (x + i, z) if axis == 'x' else (x, z + i)
        w.set(px, T + 1, pz, log.replace('_log', '_log') if axis == 'y' else log)
        if n3(px, 0, pz, 81) > .6: w.set(px, T + 2, pz, 'brown_shroom', False)

def flower_patch(w, x, z, k, r=2.5):
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if dx * dx + dz * dz <= r * r and n3(x + dx, 0, z + dz, 91) > .35:
                T = w.surface(x + dx, z + dz)
                if T and w.get(x + dx, T, z + dz) in ('grass', 'podzol', 'grass_snowy', 'red_sand', 'sand', 'coarse') and w.get(x + dx, T + 1, z + dz) is None:
                    w.set(x + dx, T + 1, z + dz, k)

def detail(w):
    st = STYLE[w.name]; rng = random.Random(w.seed + 77); C, P = w.C, w.P
    mirror2 = lambda x, z: ((x, z), w.mirror(x, z))
    # lantern posts ringing the fight area, every 8 blocks, just outside the barrier
    for t in range(-P, P + 1, 8):
        for x, z in ((C + t, C - P - 3), (C - P - 3, C + t)):
            for px, pz in mirror2(int(x), int(z)): lantern_post(w, px, pz, st)
    # low cover inside the fight area: two mirrored pairs of broken walls, away from spawns and the centre line
    # outside: ruin fragments, fallen logs and flower patches, all mirrored
    for i in range(22):
        a = rng.random() * math.pi; rad = rng.uniform(P + 8, P + 26)
        x, z = int(C + math.cos(a) * rad), int(C + math.sin(a) * rad)
        if cheb(w, x, z) <= P + 4: continue
        kind = i % 3
        for px, pz in mirror2(x, z):
            if kind == 0: ruin_wall(w, px, pz, rng.randint(3, 5), rng.choice('xz'), st['wall'], h=rng.randint(1, 3))
            elif kind == 1 and st['log']: fallen_log(w, px, pz, rng.randint(3, 5), rng.choice('xz'), st['log'])
            elif st['flowers']: flower_patch(w, px, pz, rng.choice(st['flowers']))


# ================================================================ 6. SUNFIELDS (open meadow)
def sunfields():
    w = World('Sunfields', 140, 70, 606); C = 69.5; F = 30; P = 40
    w.C, w.P, w.F = C, P, F
    def top(x, z, e):
        d = max(abs(x - C), abs(z - C)) - P
        if d <= 0: return F
        return F + fbm(x, z, 14, 2) * 4 * min(1, d / 6) - max(0, (e - .86) * 30)
    def mat(x, y, z, T, depth):
        if depth == 0:
            f = fbm(x, z, 9, 12)
            return 'coarse' if f < .25 else 'podzol' if f > .72 else 'grass'
        if depth < 4: return 'dirt'
        return pick(13, x, y, z, [('stone', .6), ('andesite', .2), ('cobble', .1), ('gravel', .1)])
    w.island(68, top, mat, depth=24)
    rng = random.Random(16)
    # hay bale stacks inside as low cover, mirrored
    for (x, z) in ((C - 20, C + 10), (C - 4, C - 22), (C - 26, C - 18)):
        for px, pz in ((int(x), int(z)), w.mirror(int(x), int(z))):
            for dx in range(2):
                for dz in range(2): w.set(px + dx, F + 1, pz + dz, 'hay')
            w.set(px, F + 2, pz, 'hay')
    # birch and oak groves outside
    for i in range(40):
        a = rng.random() * math.pi; rad = rng.uniform(46, 64); x, z = int(C + math.cos(a) * rad), int(C + math.sin(a) * rad)
        for px, pz in ((x, z), w.mirror(x, z)):
            T = w.surface(px, pz)
            if T and cheb(w, px, pz) > P + 4 and w.get(px, T + 1, pz) is None:
                if i % 3: w.oak(px, T + 1, pz, rng.randint(5, 7), 'birch_log', 'birch_leaves')
                else: w.oak(px, T + 1, pz, rng.randint(4, 6))
    # windmill-style lookout towers on two opposite corners
    for (x, z) in ((C - 26, C - P - 11),):
        for px, pz in ((int(x), int(z)), w.mirror(int(x), int(z))):
            T = w.surface(px, pz) or F
            for dy in range(1, 13):
                for dx in range(-2, 3):
                    for dz in range(-2, 3):
                        if max(abs(dx), abs(dz)) == 2: w.set(px + dx, T + dy, pz + dz, 'cobble' if dy < 5 else 'oak_planks' if dy % 4 else 'oak_log')
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    if max(abs(dx), abs(dz)) <= 3 - (0): w.set(px + dx, T + 13, pz + dz, 'red_wool' if (dx + dz) % 2 else 'white_wool')
            for k in range(1, 3):
                for dx in range(-3 + k, 4 - k):
                    for dz in range(-3 + k, 4 - k): w.set(px + dx, T + 13 + k, pz + dz, 'red_wool')
            for i in range(-6, 7):
                if i: w.set(px + i, T + 9, pz - 3, 'birch_planks'); w.set(px, T + 9 + i, pz - 3, 'birch_planks')
            w.set(px, T + 9, pz - 3, 'oak_log')
    for x in range(w.W):
        for z in range(w.L):
            inside = cheb(w, x, z) <= P
            w.plants(x, z, ['tall_grass'] * 5 + ['dandelion', 'poppy', 'daisy', 'red_tulip', 'white_tulip'], .1 if inside else .3)
    w.box_barrier(int(C - P), int(C - P), int(C + P), int(C + P), F + 1, F + 24)
    w.spawn_pair(int(C - P + 6), F + 1, int(C), 270)
    return w


# ================================================================ 7. MESA (desert canyon)
def mesa():
    w = World('Mesa', 140, 100, 707); C = 69.5; F = 36; P = 32
    w.C, w.P, w.F = C, P, F
    BANDS = ['terracotta', 'orange_terracotta', 'terracotta', 'yellow_terracotta', 'brown_terracotta', 'terracotta', 'white_terracotta',
             'light_gray_terracotta', 'orange_terracotta', 'red_terracotta']
    def top(x, z, e):
        d = max(abs(x - C), abs(z - C)) - P
        if d <= 0: return F
        mesa_h = 26 if fbm(x, z, 16, 3) > .42 else 12
        return F + min(mesa_h, d * 3) - max(0, (e - .85) * 45)
    def mat(x, y, z, T, depth):
        d = max(abs(x - C), abs(z - C)) - P
        if depth == 0:
            if d <= 0:
                f = fbm(x, z, 7, 21)
                return 'red_sand' if f > .4 else 'sand' if f > .25 else 'coarse'
            return 'red_sand' if T - F < 14 or n3(x, 0, z, 3) > .5 else 'coarse'
        if y > F - 3: return BANDS[(y + int(fbm(x, z, 30, 5) * 3)) % len(BANDS)]
        return pick(22, x, y, z, [('terracotta', .5), ('sandstone', .3), ('stone', .2)])
    w.island(68, top, mat, depth=30)
    rng = random.Random(27)
    for i in range(60):
        x, z = rng.randint(4, w.W - 5), rng.randint(4, w.L // 2)
        for px, pz in ((x, z), w.mirror(x, z)):
            T = w.surface(px, pz)
            if T is None or w.get(px, T, pz) not in ('red_sand', 'sand') or w.get(px, T + 1, pz) is not None: continue
            if cheb(w, px, pz) <= P: continue
            if i % 2:
                for dy in range(1, rng.randint(2, 4)): w.set(px, T + dy, pz, 'cactus')
            else: w.set(px, T + 1, pz, 'dead_bush')
    # dead bushes inside, sparse
    for x in range(w.W):
        for z in range(w.L):
            T = w.surface(x, z)
            if T == F and cheb(w, x, z) < P - 2 and n3(x, 0, z, 33) > .985: w.set(x, T + 1, z, 'dead_bush')
    # sandstone pillars ringing the arena with glowstone tops
    for t in range(-P + 4, P - 3, 12):
        for x, z in ((C + t, C - P - 2), (C - P - 2, C + t)):
            for px, pz in ((int(x), int(z)), w.mirror(int(x), int(z))):
                T = w.surface(px, pz)
                if T is None: continue
                for dy in range(1, 7): w.set(px, T + dy, pz, 'cut_sandstone' if dy % 3 else 'sandstone')
                w.set(px, T + 7, pz, 'glowstone')
    w.box_barrier(int(C - P), int(C - P), int(C + P), int(C + P), F + 1, F + 24)
    w.spawn_pair(int(C - P + 6), F + 1, int(C), 270)
    return w


# ================================================================ 8. OLD RUINS (overgrown temple)
def old_ruins():
    w = World('Old Ruins', 130, 80, 808); C = 64.5; F = 32; P = 33
    w.C, w.P, w.F = C, P, F
    def top(x, z, e):
        d = max(abs(x - C), abs(z - C)) - P
        if d <= 0: return F
        return F + fbm(x, z, 12, 8) * 7 * min(1, d / 5) - max(0, (e - .85) * 35)
    def mat(x, y, z, T, depth):
        d = max(abs(x - C), abs(z - C)) - P
        if depth == 0:
            if d <= 0:
                # cracked temple floor with grass breaking through
                f = fbm(x, z, 6, 41)
                if f > .58: return 'grass'
                if f > .5: return 'mossy' if n3(x, 0, z, 2) > .5 else 'bricks_mossy'
                return pick(42, x, 0, z, [('bricks_stone', .55), ('bricks_cracked', .25), ('bricks_mossy', .15), ('chiseled_bricks', .05)])
            return 'grass' if n3(x, 0, z, 5) > .1 else 'coarse'
        if depth < 3 and d > 0: return 'dirt'
        return pick(43, x, y, z, [('stone', .55), ('andesite', .2), ('cobble', .15), ('mossy', .1)])
    w.island(63, top, mat, depth=26)
    rng = random.Random(38)
    # broken pillars inside (mirrored), full columns outside the barrier
    for (x, z, h) in ((C - 14, C - 14, 4), (C - 14, C + 2, 2), (C - 3, C - 20, 3), (C - 24, C - 6, 5)):
        for px, pz in ((int(x), int(z)), w.mirror(int(x), int(z))):
            for dy in range(1, h + 1):
                for dx in range(2):
                    for dz in range(2):
                        if dy < h or n3(px + dx, dy, pz + dz, 4) > .4:
                            w.set(px + dx, F + dy, pz + dz, 'chiseled_bricks' if dy == 1 else pick(44, px + dx, dy, pz + dz, [('bricks_stone', .5), ('bricks_mossy', .3), ('bricks_cracked', .2)]))
    # colonnade outside the fight area
    for t in range(-P + 2, P - 1, 8):
        for x, z in ((C + t, C - P - 5), (C - P - 5, C + t)):
            for px, pz in ((int(x), int(z)), w.mirror(int(x), int(z))):
                T = w.surface(px, pz)
                if T is None: continue
                h = 10 if n3(px, 0, pz, 51) > .35 else rng.randint(3, 6)
                for dy in range(1, h + 1):
                    for dx in range(2):
                        for dz in range(2):
                            if dy < h - 1 or n3(px + dx, dy, pz + dz, 53) > .3:
                                w.set(px + dx, T + dy, pz + dz, 'chiseled_bricks' if dy in (1, 10) else 'bricks_stone' if n3(px + dx, dy, pz + dz, 52) > .35 else 'bricks_mossy')
                if h == 10:
                    for dx in range(-1, 3):
                        for dz in range(-1, 3): w.set(px + dx, T + 11, pz + dz, 'brick_slab')
    # big old oaks and dark oaks in the corners, vines of leaves on the columns
    for (x, z) in ((C - P - 14, C - P - 12), (C + P + 10, C - P - 16)):
        for px, pz in ((int(x), int(z)), w.mirror(int(x), int(z))):
            T = w.surface(px, pz)
            if T: w.big_oak(px, T + 1, pz, 8)
    for i in range(24):
        a = rng.random() * math.pi; rad = rng.uniform(P + 10, 60); x, z = int(C + math.cos(a) * rad), int(C + math.sin(a) * rad)
        for px, pz in ((x, z), w.mirror(x, z)):
            T = w.surface(px, pz)
            if T and cheb(w, px, pz) > P + 6 and w.get(px, T + 1, pz) is None: w.oak(px, T + 1, pz, rng.randint(4, 6))
    for x in range(w.W):
        for z in range(w.L): w.plants(x, z, ['tall_grass'] * 4 + ['fern', 'fern', 'poppy', 'daisy'], .3)
    w.box_barrier(int(C - P), int(C - P), int(C + P), int(C + P), F + 1, F + 24)
    w.spawn_pair(int(C - P + 6), F + 1, int(C), 270)
    return w

# ================================================================ clean fight area
FLOOR = {  # main floor block, rare accent block
    'Crimson Ring': ('grass', 'coarse'), 'Deep Quarry': ('coarse', 'gravel'), 'Frostbite': ('snow_block', 'packed_ice'),
    'Riverside': ('grass', 'coarse'), 'Netherrift': ('nether_bricks', 'netherrack'), 'Sunfields': ('grass', 'coarse'),
    'Mesa': ('red_sand', 'sand'), 'Old Ruins': ('bricks_stone', 'bricks_cracked'),
}

def clear_inside(w):
    """Nothing inside the fight area: a flat floor at F and empty air up to the barrier ceiling."""
    main, accent = FLOOR[w.name]; sub = 'dirt' if main in ('grass', 'coarse') else 'sandstone' if main == 'red_sand' else main
    lo, hi = int(w.C - w.P), int(w.C + w.P)
    for x in range(lo, hi + 1):
        for z in range(lo, hi + 1):
            for y in range(w.F + 1, w.H):
                if w.b.get((x, y, z)) not in (None, 'barrier'): del w.b[(x, y, z)]
            for y in range(w.F - 4, w.F):
                if w.b.get((x, y, z)) in (None, 'water', 'lava', 'ice', 'tall_grass'): w.set(x, y, z, sub)
            w.set(x, w.F, z, accent if n3(x, 0, z, 97) > .93 else main)
            w.top[(x, z)] = w.F


# ================================================================ writers
def nbt_tag(t, v):
    if t == 'byte': return struct.pack('>b', v)
    if t == 'short': return struct.pack('>h', v)
    if t == 'int': return struct.pack('>i', v)
    if t == 'string': e = v.encode(); return struct.pack('>H', len(e)) + e
    if t == 'bytes': return struct.pack('>i', len(v)) + bytes(v)
    if t == 'ints': return struct.pack('>i', len(v)) + b''.join(struct.pack('>i', i) for i in v)
    if t == 'list_compound_empty': return bytes([10]) + struct.pack('>i', 0)
    if t == 'compound': return b''.join(nbt_named(k, tt, vv) for k, (tt, vv) in v.items()) + b'\x00'
    raise ValueError(t)
IDS = {'byte': 1, 'short': 2, 'int': 3, 'string': 8, 'bytes': 7, 'ints': 11, 'list_compound_empty': 9, 'compound': 10}
def nbt_named(name, t, v): return bytes([IDS[t]]) + nbt_tag('string', name) + nbt_tag(t, v)

def bounds(w):
    xs = [p[0] for p in w.b]; ys = [p[1] for p in w.b]; zs = [p[2] for p in w.b]
    return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)

def write_schem(w, path):
    x0, y0, z0, x1, y1, z1 = bounds(w); W, H, L = x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1
    pal = {'minecraft:air': 0}; data = bytearray()
    for y in range(H):
        for z in range(L):
            for x in range(W):
                k = w.b.get((x + x0, y + y0, z + z0)); st = B[k][0] if k else 'minecraft:air'
                if st not in pal: pal[st] = len(pal)
                v = pal[st]
                while True:
                    b = v & 0x7f; v >>= 7
                    data.append(b | (0x80 if v else 0))
                    if not v: break
    root = {'Version': ('int', 2), 'DataVersion': ('int', 2586), 'Width': ('short', W), 'Height': ('short', H), 'Length': ('short', L),
            'PaletteMax': ('int', len(pal)), 'Palette': ('compound', {k: ('int', v) for k, v in pal.items()}),
            'BlockData': ('bytes', data), 'Offset': ('ints', [0, 0, 0]), 'BlockEntities': ('list_compound_empty', None),
            'Metadata': ('compound', {'WEOffsetX': ('int', 0), 'WEOffsetY': ('int', 0), 'WEOffsetZ': ('int', 0)})}
    with gzip.open(path, 'wb') as f: f.write(nbt_named('Schematic', 'compound', root))
    return (W, H, L), (x0, y0, z0)

def write_legacy(w, path):
    x0, y0, z0, x1, y1, z1 = bounds(w); W, H, L = x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1
    ids = bytearray(W * H * L); dat = bytearray(W * H * L)
    for (x, y, z), k in w.b.items():
        i = ((y - y0) * L + (z - z0)) * W + (x - x0); ids[i] = B[k][1]; dat[i] = B[k][2]
    root = {'Width': ('short', W), 'Height': ('short', H), 'Length': ('short', L), 'Materials': ('string', 'Alpha'),
            'Blocks': ('bytes', ids), 'Data': ('bytes', dat), 'Entities': ('list_compound_empty', None), 'TileEntities': ('list_compound_empty', None),
            'WEOffsetX': ('int', 0), 'WEOffsetY': ('int', 0), 'WEOffsetZ': ('int', 0)}
    with gzip.open(path, 'wb') as f: f.write(nbt_named('Schematic', 'compound', root))

def preview(w):
    """Visible faces only, same format as the Classic Maps viewer."""
    import base64
    x0, y0, z0, x1, y1, z1 = bounds(w)
    solid = lambda k: k is not None and k not in SEE_THROUGH
    pal, pidx, buf = [], {}, bytearray()
    for (x, y, z), k in w.b.items():
        if k == 'barrier' or k in PLANTS and k not in ('torch',): continue
        m = 0
        for bit, (dx, dy, dz) in enumerate(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
            n = w.b.get((x + dx, y + dy, z + dz))
            if not solid(n) and n != k: m |= 1 << bit
        if not m: continue
        col = B[k][3]; key = col + ('1' if k == 'water' else '0')
        if key not in pidx: pidx[key] = len(pal); pal.append(key)
        buf += bytes((x - x0, y - y0, z - z0, pidx[key], m))
    return {'name': w.name, 'size': [x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1], 'pal': pal, 'b': base64.b64encode(bytes(buf)).decode()}


if __name__ == '__main__':
    meta, prev = [], []
    for gen in (crimson_ring, deep_quarry, frostbite, riverside, netherrift, sunfields, mesa, old_ruins):
        w = gen(); detail(w); clear_inside(w); slug = w.name.lower().replace(' ', '_')
        size, off = write_schem(w, f'{OUT}/{slug}.schem'); write_legacy(w, f'{OUT}/{slug}.schematic')
        spawns = [{**s, 'x': s['x'] - off[0], 'y': s['y'] - off[1], 'z': s['z'] - off[2]} for s in w.spawns]
        solid = sum(1 for k in w.b.values() if k != 'barrier')
        meta.append({'name': w.name, 'file': slug, 'size': {'x': size[0], 'y': size[1], 'z': size[2]}, 'blocks': solid, 'spawns': spawns})
        prev.append(preview(w))
        print(f'{w.name}: {size[0]}x{size[2]}, {size[1]} tall, {solid:,} blocks, spawns {[(s["x"], s["y"], s["z"]) for s in spawns]}')
    json.dump(meta, open(f'{OUT}/arenas.json', 'w'), indent=1)
    json.dump(prev, open(f'{OUT}/preview.json', 'w'))
