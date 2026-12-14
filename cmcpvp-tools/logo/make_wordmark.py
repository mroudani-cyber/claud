"""One-line CMCPVP wordmark built from the pieces of the main logo (website/assets/brand/logo.png)."""
from PIL import Image
import numpy as np
from scipy import ndimage

src = Image.open("website/assets/brand/logo.png").convert("RGBA")
a = np.array(src)
lab, _ = ndimage.label(a[:, :, 3] > 20)
objs = ndimage.find_objects(lab)


def piece(ids):
    m = np.isin(lab, ids)
    m = ndimage.binary_dilation(m, iterations=2) & (a[:, :, 3] > 0)  # keep anti-aliased edges
    out = a.copy(); out[~m] = 0
    im = Image.fromarray(out)
    return im.crop(im.getbbox())


big = [i + 1 for i, s in enumerate(objs) if (lab[s] == i + 1).sum() > 50]
def ids(cond): return [i for i in big if cond(objs[i - 1])]
cmc = piece(ids(lambda s: s[0].stop <= 230 and s[0].start < 10))
pvp = piece(ids(lambda s: s[0].start >= 279 and (s[0].stop - s[0].start) > 100))
swoosh = piece(ids(lambda s: s[0].start >= 185 and s[1].stop - s[1].start > 200 and s[0].stop < 280))
swords = piece(ids(lambda s: s[0].start >= 185 and s[1].stop - s[1].start < 120 and s[0].stop < 300))

S = 2  # work at 2x for clean edges
def sc(im, f): return im.resize((int(im.width * f * S), int(im.height * f * S)), Image.LANCZOS)
cmc = sc(cmc, 1); pvp = sc(pvp, cmc.height / S / pvp.height)
gap = 70 * S
tw = cmc.width + gap + pvp.width
sw = swoosh.resize((int(tw * 1.06), int(swoosh.height * S * 0.8)), Image.LANCZOS)
swd = sc(swords, 1.0)

W, H = sw.width + 40 * S, cmc.height + sw.height + 40 * S
c = Image.new("RGBA", (W, H))
x0 = (W - tw) // 2
sy = cmc.height - int(sw.height * 0.45)          # swoosh tucks under the letters
c.alpha_composite(sw, ((W - sw.width) // 2, sy + 20 * S))
c.alpha_composite(cmc, (x0, 0))
c.alpha_composite(pvp, (x0 + cmc.width + gap, 0))
cx = x0 + cmc.width + gap // 2
c.alpha_composite(swd, (cx - swd.width // 2, sy + 20 * S + sw.height // 2 - swd.height // 2 + 6 * S))
c = c.crop(c.getbbox())
c = c.resize((c.width // S, c.height // S), Image.LANCZOS)
c.save("logo/cmcpvp-wordmark.png")
p = Image.new("RGBA", (c.width + 80, c.height + 80), (38, 14, 16, 255)); p.alpha_composite(c, (40, 40))
p.convert("RGB").save("logo/cmcpvp-wordmark-preview.png")
print(c.size)
