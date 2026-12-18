#!/usr/bin/env python3
"""Generate the hand-knotted rug: albedo, 16-bit pile height and normal maps.

A Heriz-style Persian design drawn as a label map (one wool colour per
knot), then turned into the physical things a real rug has:

* knots: the image is quantised to a knot grid (~4.5 knots/cm^2 scaled
  for the texture) and every knot gets its own dome and slight colour
  jitter, like individually tied wool;
* abrash: hand-dyed wool batches change shade in bands along the length;
* carving: pile is clipped down along every colour boundary so motifs
  stand proud of the field (an "embossed" or carved rug);
* wear: the pile is lower and paler where feet go, the centre of the field.

    python3 tools/rug.py [--out build/textures] [--w 2600]

The height map is 0..1 over a pile depth chosen in build_room.py.
"""
import argparse
import math
import os

import numpy as np
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "build", "textures"))
ap.add_argument("--w", type=int, default=2600)
ap.add_argument("--seed", type=int, default=7)
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
rng = np.random.default_rng(args.seed)

RUG_L, RUG_W = 2.60, 1.85            # metres, must match build_room.py
W = args.w
H = int(round(W * RUG_W / RUG_L))
KNOT = 3                              # texels per knot -> ~867 x 616 knots

# ---------------------------------------------------------------- palette (sRGB wool)
PAL = {
    "red": (142, 32, 30), "red_dark": (104, 22, 24), "indigo": (32, 40, 74), "navy": (20, 24, 46),
    "ivory": (212, 198, 166), "gold": (194, 136, 52), "brown": (48, 30, 22), "sky": (104, 134, 150),
    "green": (66, 88, 58), "rose": (176, 92, 82),
}
NAMES = list(PAL)
IDX = {n: i for i, n in enumerate(NAMES)}
label = np.full((H, W), IDX["red"], dtype=np.int32)

# knot-centred coordinates: x along the length in [-1, 1], y across in [-1, 1]
ky, kx = np.mgrid[0:H, 0:W].astype(np.float32)
kx = (np.floor(kx / KNOT) * KNOT + KNOT / 2)
ky = (np.floor(ky / KNOT) * KNOT + KNOT / 2)
X = kx / W * 2 - 1
Y = ky / H * 2 - 1
# metric coordinates (metres from centre), with a gentle domain warp so
# lines wander the way a weaver's cartoon is followed by hand
MX, MY = X * RUG_L / 2, Y * RUG_W / 2
_wx = 0.006 * np.sin(MY * 41 + 1.7) + 0.004 * np.sin(MY * 97 + MX * 13)
_wy = 0.006 * np.sin(MX * 37 + 0.4) + 0.004 * np.sin(MX * 89 - MY * 11)
MX, MY = MX + _wx, MY + _wy


def paint(mask, name):
    label[mask] = IDX[name]


def outline(mask, name="brown", width=2):
    """Paint a dark wool outline just outside a shape, the way weavers do."""
    im = Image.fromarray((mask * 255).astype(np.uint8))
    grown = np.asarray(im.filter(ImageFilter.MaxFilter(width * 2 + 1))) > 127
    label[grown & ~mask] = IDX[name]


# ---------------------------------------------------------------- borders
bx = RUG_L / 2 - np.abs(MX)          # distance to the short edges (m)
by = RUG_W / 2 - np.abs(MY)          # distance to the long edges (m)
edge = np.minimum(bx, by)
paint(edge < 0.235, "indigo")       # main border band
paint(edge < 0.020, "navy")         # outer guard
paint((edge >= 0.020) & (edge < 0.036), "ivory")
paint((edge >= 0.036) & (edge < 0.046), "red_dark")
paint((edge >= 0.205) & (edge < 0.222), "gold")   # inner guard
paint((edge >= 0.222) & (edge < 0.235), "brown")

# running vine along the main border: a sinusoid in border-local coords
band_mid = 0.125
# arc length coordinate around the rectangle (approximate per side)
along = np.where(bx < by, MY, MX)
vine_d = np.abs((edge - band_mid) - 0.035 * np.sin(along / 0.22 * 2 * math.pi))
in_band = (edge > 0.05) & (edge < 0.20)
paint(in_band & (vine_d < 0.0075), "ivory")
# rosettes on the vine, every half wave
phase = (along / 0.11) % 1.0
near = np.minimum(phase, 1 - phase) * 0.11
rose_c = np.sqrt(near ** 2 + ((edge - band_mid) - 0.035 * np.sin(np.round(along / 0.11) * math.pi)) ** 2)
ang = np.arctan2((edge - band_mid), near + 1e-6)
petal = 0.030 * (0.72 + 0.28 * np.cos(8 * ang))
rose = in_band & (rose_c < petal)
paint(rose, "gold")
paint(in_band & (rose_c < 0.013), "red")
paint(in_band & (rose_c < 0.006), "ivory")
# small dots in the inner guard
dots = (edge >= 0.205) & (edge < 0.222) & ((np.abs((along / 0.04) % 1 - 0.5)) < 0.18)
paint(dots, "red_dark")

# ---------------------------------------------------------------- field
field = edge >= 0.235
FX, FY = MX, MY

# corner spandrels: quarter medallions with a scalloped edge
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = sx * (RUG_L / 2 - 0.235), sy * (RUG_W / 2 - 0.235)
        dx, dy = (FX - cx) / 0.44, (FY - cy) / 0.30
        r = np.sqrt(dx ** 2 + dy ** 2)
        a = np.arctan2(dy, dx)
        scallop = 1.0 + 0.07 * np.cos(14 * a)
        m = field & (r < scallop)
        paint(m, "indigo")
        outline(m, "ivory", 2)
        paint(field & (r < 0.70 * scallop) & (r > 0.62 * scallop), "gold")
        paint(field & (r < 0.45), "sky")
        paint(field & (r < 0.25), "red_dark")

# central medallion: stepped lozenge with a scalloped rim, an ivory ring,
# an eight-pointed gold star and a red rosette
dx, dy = np.round(FX / 0.035) * 0.035 / 0.66, np.round(FY / 0.035) * 0.035 / 0.44
r = np.abs(dx) + np.abs(dy)
a = np.arctan2(dy, dx)
rim = 1.0 + 0.05 * np.sign(np.cos(12 * a))
med = r < rim
paint(med, "indigo")
outline(med, "ivory", 3)
paint(r < 0.80 * rim, "navy")
paint((r < 0.70) & (r > 0.62), "ivory")
for k in range(16):
    t = k / 16 * 2 * math.pi
    fx_, fy_ = 0.40 * math.cos(t), 0.27 * math.sin(t)
    dd = np.abs(FX - fx_) + np.abs(FY - fy_)
    paint(med & (dd < 0.022), "ivory" if k % 2 else "rose")
star_r = np.sqrt((FX / 0.30) ** 2 + (FY / 0.30) ** 2)
star = star_r < (0.62 + 0.38 * np.abs(np.cos(4 * np.arctan2(FY, FX))) ** 3)
paint(star, "gold")
outline(star, "brown", 2)
rr = np.sqrt(FX ** 2 + FY ** 2)
paint(rr < 0.075 * (0.75 + 0.25 * np.cos(8 * np.arctan2(FY, FX))), "red")
paint(rr < 0.025, "ivory")
# pendants at both ends of the medallion
for sx in (-1, 1):
    px = sx * 0.86
    pd = np.abs(FX - px) / 0.10 + np.abs(FY) / 0.065
    m = pd < 1.0
    paint(m, "gold")
    outline(m, "brown", 2)
    paint(pd < 0.45, "indigo")

# scattered field motifs: small rosettes and stepped diamonds on a jittered grid
for gx in np.arange(-RUG_L / 2 + 0.29, RUG_L / 2 - 0.26, 0.095):
    for gy in np.arange(-RUG_W / 2 + 0.29, RUG_W / 2 - 0.26, 0.095):
        jx, jy = gx + rng.uniform(-0.008, 0.008), gy + rng.uniform(-0.008, 0.008)
        if abs(jx) / 0.74 + abs(jy) / 0.50 < 1.0:      # keep clear of the medallion
            continue
        corner_clear = min(abs(abs(jx) - (RUG_L / 2 - 0.235)) / 0.62 + 0, 9)
        dxs, dys = jx - np.sign(jx) * (RUG_L / 2 - 0.235), jy - np.sign(jy) * (RUG_W / 2 - 0.235)
        if (dxs / 0.50) ** 2 + (dys / 0.36) ** 2 < 1.0:
            continue
        sel = (np.abs(FX - jx) < 0.05) & (np.abs(FY - jy) < 0.05) & field
        if not sel.any():
            continue
        lx, ly = FX[sel] - jx, FY[sel] - jy
        rad = np.sqrt(lx ** 2 + ly ** 2)
        kind = rng.integers(0, 3)
        sub = label[sel]
        if kind == 0:   # eight-petal rosette
            p = rad < 0.024 * (0.65 + 0.35 * np.cos(8 * np.arctan2(ly, lx)))
            sub[p] = IDX[rng.choice(["ivory", "gold", "sky"])]
            sub[rad < 0.010] = IDX["indigo"]
        elif kind == 1:  # stepped diamond
            dd = np.abs(lx) + np.abs(ly)
            sub[dd < 0.030] = IDX["brown"]
            sub[dd < 0.023] = IDX[rng.choice(["ivory", "gold", "green"])]
            sub[dd < 0.012] = IDX["red_dark"]
        else:            # small cross-star
            cs = (np.minimum(np.abs(lx), np.abs(ly)) < 0.007) & (rad < 0.028)
            sub[cs] = IDX[rng.choice(["ivory", "rose", "sky"])]
        label[sel] = sub

# ---------------------------------------------------------------- colour
pal = np.array([PAL[n] for n in NAMES], dtype=np.float32) / 255.0
col = pal[label]
lin = np.where(col <= 0.04045, col / 12.92, ((col + 0.055) / 1.055) ** 2.4)

# abrash: dye batches band across the width, varying along the weaving direction (x)
u = (kx[0] / W)
abrash = 1.0 + 0.10 * np.sin(u * 23.0 + 1.3) * np.sin(u * 7.0) + 0.04 * np.sin(u * 61.0)
lin *= abrash[None, :, None]
# per-knot jitter, every knot a slightly different strand of wool
knots_h, knots_w = math.ceil(H / KNOT), math.ceil(W / KNOT)
jit = rng.normal(1.0, 0.07, size=(knots_h, knots_w)).astype(np.float32)
jit = np.kron(jit, np.ones((KNOT, KNOT), np.float32))[:H, :W]
lin *= jit[..., None]
# wear and sun fading in the walked centre
wear = np.exp(-((MX / 0.95) ** 2 + (MY / 0.55) ** 2) * 1.6)
lin = lin * (1 - 0.18 * wear[..., None]) + 0.18 * wear[..., None] * lin.mean(-1, keepdims=True) * 1.15
lin = np.clip(lin, 0.012, 0.80)
srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
Image.fromarray((srgb * 255 + 0.5).astype(np.uint8)).save(os.path.join(args.out, "rug_albedo.png"))

# ---------------------------------------------------------------- height
# 1) carving: grooves along every colour boundary
lab_img = Image.fromarray((label * 20).astype(np.uint8))
mx = np.asarray(lab_img.filter(ImageFilter.MaxFilter(3)), np.int32)
mn = np.asarray(lab_img.filter(ImageFilter.MinFilter(3)), np.int32)
boundary = ((mx != mn).astype(np.float32))
groove = np.asarray(Image.fromarray((boundary * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)),
                    np.float32) / 255.0
groove = np.clip(groove * 1.8, 0, 1)
# 2) knot domes
cy_, cx_ = np.mgrid[0:H, 0:W]
fx = (cx_ % KNOT + 0.5) / KNOT - 0.5
fy = (cy_ % KNOT + 0.5) / KNOT - 0.5
dome = np.clip(1 - (fx ** 2 + fy ** 2) * 3.2, 0, 1) ** 0.6
# 3) brighter/lighter motifs are clipped slightly higher than the field (embossed look)
lum = (lin.mean(-1) / 0.5).clip(0, 1)
height = 0.62 + 0.10 * lum + 0.10 * dome - 0.42 * groove - 0.14 * wear
height += rng.normal(0, 0.02, size=height.shape).astype(np.float32)
# overcast selvedge on the long sides: a raised, rounded binding cord
sel_d = by / 0.012
cord = np.clip(1 - (sel_d - 0.5) ** 2 * 4, 0, 1)
height = np.where(by < 0.012, 0.55 + 0.45 * cord, height)
height = np.clip(height, 0, 1)
Image.fromarray((height * 65535).astype(np.uint16)).save(os.path.join(args.out, "rug_height.png"))

# ---------------------------------------------------------------- normal (OpenGL +Y) from the height
PILE = 0.010                     # metres of relief represented by height 0..1 (matches build_room.py)
texel = RUG_L / W
gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * PILE / (2 * texel)
gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * PILE / (2 * texel)
n = np.stack([-gx, gy, np.ones_like(gx)], -1)   # image rows go down, +V goes up
n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(os.path.join(args.out, "rug_normal.png"))

# ---------------------------------------------------------------- roughness: wool is matte, worn pile a bit glossier
rough = np.clip(0.88 - 0.10 * wear + 0.05 * groove, 0.6, 0.95)
Image.fromarray((rough * 255).astype(np.uint8)).save(os.path.join(args.out, "rug_rough.png"))
print(f"rug maps {W}x{H} -> {os.path.abspath(args.out)}")
