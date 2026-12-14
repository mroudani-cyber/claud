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


chrome = ramp(cmc, [(0, (255, 255, 255)), (0.42, (226, 229, 235)), (0.5, (120, 126, 138)),
                    (0.56, (172, 177, 188)), (0.85, (236, 238, 242)), (1, (190, 194, 204))])
yy, xx = np.mgrid[0:H, 0:W]
streak = np.exp(-(((xx * 0.35 + yy) - (W * 0.35 * 0.45 + 120 * S)) / (18 * S)) ** 2)[:, :, None]  # diagonal glint
chrome = chrome + (255 - chrome) * streak * 0.6
red = ramp(pvp, [(0, (255, 92, 100)), (0.18, (236, 28, 40)), (0.62, (170, 8, 22)), (1, (52, 0, 6))])
sred = ramp(sws, [(0, (255, 70, 80)), (1, (120, 4, 14))])

layers = [(cmc, paint(cmc, chrome, 1.0), (40, 44, 52)), (pvp, paint(pvp, red, 0.7), (40, 2, 6)),
          (sws, paint(sws, sred, 0.6), (40, 2, 6)), (swd, a[:, :, :3], (40, 2, 6))]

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
