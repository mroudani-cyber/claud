"""Stacked CMCPVP logo with a 3D metal look: chrome CMC, deep red PVP, bevels and extruded depth.
Built from website/assets/brand/logo.png."""
from PIL import Image, ImageFilter
import numpy as np
from scipy import ndimage

S = 3
src = Image.open("website/assets/brand/logo.png").convert("RGBA")
src = src.resize((src.width * S, src.height * S), Image.LANCZOS)
a = np.array(src).astype(float)
alpha = a[:, :, 3] / 255
lab, _ = ndimage.label(alpha > 0.08)
objs = ndimage.find_objects(lab)
H, W = alpha.shape


def mask_of(cond):
    ids = [i + 1 for i, s in enumerate(objs) if (lab[s] == i + 1).sum() > 50 * S * S and cond(s)]
    m = ndimage.binary_dilation(np.isin(lab, ids), iterations=2 * S)
    return alpha * m


white = a[:, :, 1] > 120
cmc = mask_of(lambda s: s[0].stop <= 232 * S and s[0].start < 10 * S) * white
pvp = mask_of(lambda s: s[0].start >= 279 * S and (s[0].stop - s[0].start) > 100 * S)
sws = mask_of(lambda s: s[0].start >= 185 * S and s[1].stop - s[1].start > 200 * S and s[0].stop < 280 * S)
swd = mask_of(lambda s: s[0].start >= 185 * S and s[1].stop - s[1].start < 120 * S and s[0].stop < 300 * S)


def bbox_rows(m):
    r = np.where(m.max(1) > 0.5)[0]
    return r[0], r[-1]


def ramp(m, stops):
    """Vertical colour ramp inside a mask's own height. stops: [(pos 0..1, (r,g,b))]."""
    y0, y1 = bbox_rows(m)
    t = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)
    out = np.zeros((H, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        k = (t >= p0) & (t <= p1)
        f = ((t[k] - p0) / max(1e-6, p1 - p0))[:, None]
        out[k] = np.array(c0) * (1 - f) + np.array(c1) * f
    return np.repeat(out[:, None, :], W, 1)


def bevel(m, depth=7):
    """Light from the top left: returns -1..1 shading from the mask's edges."""
    h = ndimage.gaussian_filter(m, depth * S / 2)
    gy, gx = np.gradient(h)
    shade = -(gx * -0.6 + gy * -0.8) * 12 * S
    edge = np.clip(1 - h * 1.15, 0, 1) * (m > 0.5)  # stronger near edges
    return np.clip(shade, -1, 1) * edge


def paint(m, base, spec=1.0):
    sh = bevel(m)[:, :, None]
    col = base + np.where(sh > 0, (255 - base) * sh * 0.9 * spec, base * sh * 0.75)
    return col


def steel_rim(m, face, width=6):
    """Flat letter face, with a chrome bevel only around the edges."""
    d = ndimage.distance_transform_edt(m > 0.5) / S
    k = np.clip((d - width) / 1.2, 0, 1)[:, :, None]          # 0 on the rim, 1 on the face
    t = np.clip(d / width, 0, 1)
    sh = bevel(m, 3)                                            # light from the top left
    band = 0.5 + 0.5 * np.cos(t * np.pi * 2.2)                  # light/dark bands across the bevel
    v = np.clip(150 + 95 * band + 110 * sh * 3, 40, 255)
    steel = np.stack([v * 0.97, v * 0.98, v], -1)
    inner = ((d - width > 0) & (d - width < 1.2))[:, :, None] * 0.35  # thin dark line between rim and face
    face = face * (1 - inner)
    return steel * (1 - k) + face * k


white_face = ramp(cmc, [(0, (255, 255, 255)), (0.6, (244, 244, 247)), (1, (214, 216, 222))])
red_face = ramp(pvp, [(0, (240, 36, 48)), (0.55, (214, 20, 34)), (1, (150, 6, 20))])
sred = ramp(sws, [(0, (240, 40, 52)), (1, (150, 6, 20))])

layers = [(cmc, steel_rim(cmc, white_face), (40, 44, 52)), (pvp, steel_rim(pvp, red_face), (40, 2, 6)),
          (sws, steel_rim(sws, sred, 3), (40, 2, 6)), (swd, a[:, :, :3], (40, 2, 6))]

out = np.zeros((H + 40 * S, W + 40 * S, 4))
P = 16 * S
def over(rgb, m, dy=0, dx=0):
    m2 = np.zeros(out.shape[:2]); m2[P + dy:P + dy + H, P + dx:P + dx + W] = m
    c2 = np.zeros(out.shape[:2] + (3,)); c2[P + dy:P + dy + H, P + dx:P + dx + W] = rgb
    am = m2[:, :, None]
    out[:, :, :3] = c2 * am + out[:, :, :3] * (1 - am)
    out[:, :, 3] = m2 + out[:, :, 3] * (1 - m2)

allm = np.clip(cmc + pvp + sws + swd, 0, 1)
blur = ndimage.gaussian_filter(allm, 6 * S)
over(np.zeros((H, W, 3)), blur * 0.75, 14 * S, 6 * S)       # soft drop shadow
for m, rgb, ext in layers:                                     # extruded depth, darker as it goes back
    for d in range(7 * S, 0, -1):
        k = d / (7 * S)
        over(np.ones((H, W, 3)) * np.array(ext) * (1.0 - 0.5 * k), m, d, d // 3)
for m, rgb, ext in layers:
    over(np.clip(rgb, 0, 255), m)

out[:, :, 3] *= 255
img = Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")
img = img.crop(img.getbbox())
img = img.resize((img.width * 2 // S, img.height * 2 // S), Image.LANCZOS)
img.save("logo/cmcpvp-3d.png")
p = Image.new("RGBA", (img.width + 120, img.height + 120), (30, 10, 12, 255)); p.alpha_composite(img, (60, 60))
p.convert("RGB").save("logo/cmcpvp-3d-preview.png")
print(img.size)
