"""Ouled Abdoun / Khouribga — v3 : documentary deck in seven chapters (39 slides), Morph everywhere,
Blender 3D stills and videos, real photographs.

Needs: python-pptx, lxml, Pillow ; assets from blender_scene.py ; photos/ + photos/credits.json.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from morph_engine import Deck  # noqa: E402

import os
PH, AS = HERE / "photos", HERE / "assets"
CREDITS = json.loads((PH / "credits.json").read_text())
if os.environ.get("DRY"):  # dry run: placeholders for photos/video not yet downloaded or rendered
    import shutil, subprocess
    DRY = Path(os.environ["DRY"]); DRY.mkdir(parents=True, exist_ok=True)
    for f in ["terril.jpg", "train.jpg", "jorf_port.jpg", "iss_jorf.jpg", "dragline.jpg", "school1337.jpg",
              "mosa_tooth.jpg", "mosa_beaugei.jpg", "hainosaurus.png", "eritherium.jpg", "phosphatherium.jpg",
              "otodus.jpg"]:
        if not (PH / f).exists():
            Image.new("RGB", (1600, 1100), (70, 66, 60)).save(DRY / f)
        else:
            shutil.copy(PH / f, DRY / f)
        k = {"mosa_tooth.jpg": "mosa_tooth", "hainosaurus.png": "hainosaurus"}.get(f, f.split(".")[0])
        CREDITS.setdefault(k, dict(artist="placeholder", license="?", title="File:" + f))
    shutil.copy(PH / "credits.json", DRY / "credits.json")
    PH = DRY
    if not (AS / "flyover.mp4").exists():
        Image.open(AS / "hero3d.png").convert("RGB").resize((1280, 720)).save(DRY / "poster.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(DRY / "poster.png"), "-t", "1",
                        "-pix_fmt", "yuv420p", str(DRY / "fly.mp4")], check=True)
        AS_VIDEO, AS_POSTER = DRY / "fly.mp4", DRY / "poster.png"
if "AS_VIDEO" not in globals():
    AS_VIDEO, AS_POSTER = AS / "flyover.mp4", AS / "flyover_poster.png"
D = Deck(bg="0F0F0E")
W, H, M = D.W, D.H, 0.6

# ------------------------------------------------------------------ design tokens
INK, PAPER, MUTED, LINE = "0F0F0E", "F3EFE7", "A8A296", "3B3A36"
SAND, SAND_D, WATER, OCEAN, LAND = "D6B27C", "9C7A48", "6FB6CF", "0F1820", "161514"
LIGHT = "Calibri Light"
N = 39


# ------------------------------------------------------------------ helpers
def credit_of(key):
    c = CREDITS[key]
    a = c["artist"].split("(")[0].strip().rstrip(",") or "Wikimedia Commons"
    a = a.replace("Bertrand SOUBEYRAND", "Bertrand Soubeyrand")
    if a.startswith("Earth Science and Remote Sensing"):
        a = "NASA, Earth Science and Remote Sensing Unit (JSC)"
    if len(a) > 48:
        a = a[:46] + "…"
    return f"{a} · {c['license']} · Wikimedia Commons"


def chrome(sc, i, section):
    D.text(sc, "brand", M, 0.34, 2.2, 0.4, "Ouled Abdoun", band="chrome", size=16, bold=True, color=SAND)
    D.text(sc, "section", M + 1.75, 0.34, 6, 0.4, section, band="chrome", size=14, color=MUTED, anchor="t")
    D.text(sc, "pageno", W - M - 1.0, 0.34, 1.0, 0.4, f"{i:02d} / {N}", band="chrome", size=14, color=MUTED,
           align="r")


def title(sc, key, txt, y=0.95, size=32, w=11.6, lines=1, color=PAPER):
    need = -(-len(txt) // max(1, int((w - 0.2) * 72 / (size * 0.5))))
    if need > lines:
        print(f"  ! title_{key}: needs {need} lines, layout budget {lines}")
    D.text(sc, f"title_{key}", M, y, w, 0.62 * size / 32 * lines + 0.1, txt, size=size, bold=True, spacing=0.98,
           color=color)


def body(sc, key, x, y, w, h, paras, size=18, color=PAPER, gap=8, **kw):
    runs = []
    for p in paras:
        runs.append(p if isinstance(p, list) else [(p, {})])
    D.text(sc, key, x, y, w, h, runs, size=size, color=color, space_after=gap, **kw)


def credit(sc, key, txt, x=M, y=7.02, w=9.5, align="l", color=MUTED):
    D.text(sc, f"credit_{key}", x, y, w, 0.3, txt, band="chrome", size=10, color=color, align=align)


def cover(path, k=1.0, fx=0.5, fy=0.5):
    iw, ih = Image.open(path).size
    s = max(W / iw, H / ih) * k
    w, h = iw * s, ih * s
    return (W - w) * fx, (H - h) * fy, w, h


def photo_bleed(sc, name, path, k=1.05, fx=0.5, fy=0.5, **kw):
    x, y, w, h = cover(path, k, fx, fy)
    return D.pic(sc, f"photo_{name}_bleed", "photo", path, x, y, w, h, **kw)


def scrim(sc, side="left", strength=0.92, name="scrim_bleed"):
    if side == "left":
        grad = ("lin", 0, [(0, INK, strength), (0.42, INK, strength * 0.8), (0.75, INK, 0.25), (1, INK, 0.05)])
    elif side == "bottom":
        grad = ("lin", 270, [(0, INK, strength), (0.45, INK, strength * 0.55), (1, INK, 0.0)])
    else:  # full
        grad = ("lin", 0, [(0, INK, strength), (1, INK, strength)])
    D.box(sc, name, "scrim", 0, 0, W, H, grad=grad)


def bigline(sc, key, x, y, w, num, label, size=88, color=SAND, label_size=18, label_w=None):
    D.text(sc, f"{key}_num", x, y, w, size / 72 * 1.12, num, size=size, color=color, font=LIGHT, spacing=0.9)
    D.text(sc, f"{key}_lbl", x, y + size / 72 * 1.12 + 0.02, label_w or w, 0.9, label, size=label_size,
           color=PAPER, spacing=1.05)


# ------------------------------------------------------------------ map
COAST = [(-5.90, 35.80), (-6.15, 35.20), (-6.50, 34.30), (-6.83, 34.02), (-7.10, 33.85), (-7.39, 33.69),
         (-7.62, 33.60), (-7.82, 33.52), (-8.10, 33.40), (-8.34, 33.29), (-8.51, 33.25), (-8.64, 33.12),
         (-8.85, 32.92), (-9.03, 32.73), (-9.15, 32.52), (-9.24, 32.30), (-9.28, 32.05), (-9.33, 31.80),
         (-9.55, 31.60), (-9.77, 31.51), (-9.80, 31.20), (-9.70, 30.70), (-9.62, 30.40), (-9.90, 29.80)]
CITIES = {  # lon, lat, label, style
    "casablanca": (-7.59, 33.57, "Casablanca", "city"),
    "rabat": (-6.84, 34.02, "Rabat", "city"),
    "el_jadida": (-8.50, 33.25, "El Jadida", "city"),
    "jorf_lasfar": (-8.64, 33.12, "Jorf Lasfar", "port"),
    "safi": (-9.24, 32.30, "Safi", "city"),
    "settat": (-7.62, 33.00, "Settat", "city"),
    "khouribga": (-6.91, 32.88, "Khouribga", "mine"),
    "oued_zem": (-6.57, 32.86, "Oued Zem", "town"),
    "boujniba": (-6.77, 32.90, "Boujniba", "town"),
    "beni_mellal": (-6.36, 32.34, "Béni Mellal", "city"),
    "benguerir": (-7.95, 32.24, "Benguerir", "town"),
    "youssoufia": (-8.53, 32.25, "Youssoufia", "town"),
    "marrakech": (-8.00, 31.63, "Marrakech", "city"),
}
KX = math.cos(math.radians(32.8))


class Cam:
    def __init__(self, lon, lat, k, ax=W / 2, ay=H / 2):
        self.lon, self.lat, self.k, self.ax, self.ay = lon, lat, k, ax, ay

    def __call__(self, lon, lat):
        return self.ax + (lon - self.lon) * KX * self.k, self.ay - (lat - self.lat) * self.k


def ellipse_ll(cx, cy, ax_km, ay_km, rot_deg, n=44, wob=0.05):
    pts, r = [], math.radians(rot_deg)
    for i in range(n):
        t = 2 * math.pi * i / n
        f = 1 + wob * math.sin(3 * t + 0.6) + 0.6 * wob * math.cos(5 * t)
        x, y = ax_km * math.cos(t) * f, ay_km * math.sin(t) * f
        xr, yr = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
        pts.append((cx + xr / (111.3 * KX), cy + yr / 111.3))
    return pts


BASIN_OA = ellipse_ll(-6.86, 32.80, 50, 22.5, 14)      # 100 x 45 km
BASIN_GT = ellipse_ll(-8.20, 32.22, 55, 17, 4)         # Gantour, schematic


def curve_ll(a, b, bulge, n=26):
    (x0, y0), (x1, y1) = a, b
    cx, cy = (x0 + x1) / 2 - (y1 - y0) * bulge, (y0 + y1) / 2 + (x1 - x0) * bulge
    return [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t ** 2 * x1,
             (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t ** 2 * y1) for t in [i / (n - 1) for i in range(n)]]


KHB, JORF = (-6.91, 32.88), (-8.64, 33.12)
SLURRY = curve_ll(KHB, JORF, -0.10)
WATER_P = curve_ll(JORF, KHB, -0.13)   # drawn from Jorf to Khouribga, bulging the other side


def draw_map(sc, cam, cities, basins=(), alpha=1.0, lbl=None, view=(0, 1.3, W, 6.9), slurry=None, water=None):
    vx0, vy0, vx1, vy1 = view
    ocean = [cam(*p) for p in COAST] + [cam(-14, 29.8), cam(-14, 35.8)]
    D.poly(sc, "map_ocean_bleed", "map", ocean, fill=OCEAN, alpha=alpha)
    D.poly(sc, "map_coast_bleed", "map", [cam(*p) for p in COAST], line="4E6B7A", lw=1.25, closed=False,
           alpha=alpha)
    if "oa" in basins:
        D.poly(sc, "map_basin_oa_bleed", "map", [cam(*p) for p in BASIN_OA], fill=SAND, fill_alpha=0.28, line=SAND,
               lw=1.25, alpha=alpha)
    if "gt" in basins:
        D.poly(sc, "map_basin_gt_bleed", "map", [cam(*p) for p in BASIN_GT], fill=SAND_D, fill_alpha=0.25,
               line=SAND_D, lw=1.0, alpha=alpha)
    if slurry is not None:
        D.poly(sc, "map_slurry", "map", [cam(*p) for p in SLURRY], line=SAND, lw=4.5, closed=False,
               alpha=alpha * slurry)
    if water is not None:
        D.poly(sc, "map_water", "map", [cam(*p) for p in WATER_P], line=WATER, lw=4.5, closed=False,
               alpha=alpha * water)
    lbl = lbl or {}
    for key, (lon, lat, label, style) in CITIES.items():
        x, y = cam(lon, lat)
        on = key in cities and vx0 + 0.2 < x < vx1 - 0.2 and vy0 < y < vy1
        a = alpha if on else 0.0
        r = {"mine": 0.12, "port": 0.1, "city": 0.065, "town": 0.05}[style]
        col = {"mine": SAND, "port": WATER, "city": PAPER, "town": MUTED}[style]
        D.box(sc, f"map_dot_{key}", "map", x - r, y - r, 2 * r, 2 * r, kind="ellipse", fill=col, alpha=a)
        dx, dy, al = lbl.get(key, (0.14, -0.2, "l"))
        big = style in ("mine", "port")
        lw_ = len(label) * (17 if big else 14) * 0.5 / 72 + 0.35
        D.text(sc, f"map_lbl_{key}", x + dx if al == "l" else x + dx - lw_, y + dy, lw_, 0.4, label, band="map",
               size=17 if big else 14, bold=big, color=PAPER if big else MUTED, align=al, alpha=a)



LAYERS = ["l0", "l1", "l2", "l3", "l4", "l5"]
LINFO = {
    "l5": ("Lutétien", "≈ 48–41 Ma", "dalle calcaire"),
    "l4": ("Yprésien", "≈ 56–48 Ma", "phosphates, silex · Phosphatherium"),
    "l3": ("Thanétien", "≈ 59–56 Ma", "phosphates · couche IIa (Eritherium)"),
    "l2": ("Danien", "≈ 66–62 Ma", "phosphates, marnes"),
    "l1": ("Maastrichtien", "≈ 72–66 Ma", "phosphates · mosasaures"),
    "l0": ("Crétacé supérieur", "", "substratum marno-calcaire"),
}


def layer_meta():
    """Crop all layer renders to their union bbox; return paths and per-layer anchor (fraction coords)."""
    ims = {k: Image.open(AS / f"layer_{k}.png") for k in LAYERS}
    boxes = [im.getchannel("A").point(lambda a: 255 if a > 10 else 0).getbbox() for im in ims.values()]
    ub = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    out, anchors = {}, {}
    cdir = AS / "layers_crop"
    cdir.mkdir(exist_ok=True)
    for k, im in ims.items():
        c = im.crop(ub)
        p = cdir / f"{k}.png"
        c.save(p, optimize=True)
        out[k] = p
        a = c.getchannel("A")
        bb = a.point(lambda v: 255 if v > 10 else 0).getbbox()
        # right-most column of the slab -> its vertical midpoint
        xr = bb[2] - 3
        col = [y for y in range(bb[1], bb[3]) if a.getpixel((xr, y)) > 10]
        anchors[k] = (xr / c.width, (sum(col) / len(col)) / c.height if col else 0.5,
                      ((bb[0] + bb[2]) / 2) / c.width, ((bb[1] + bb[3]) / 2) / c.height)
    return out, anchors, (ub[2] - ub[0]) / (ub[3] - ub[1])


LPATH, LANCH, LASPECT = layer_meta()


def strata(sc, x, y, w, gap=0.0, alpha=1.0, focus=None, dim=0.3, g_in=None):
    """Place the 6 layer renders. gap pushes layers apart vertically (centred on the stack)."""
    h = w / LASPECT
    pos = {}
    for i, k in enumerate(LAYERS):
        dy = -(i - 2.5) * gap
        a = alpha if (focus is None or k in focus) else alpha * dim
        D.pic(sc, f"layer_{k}", "image", LPATH[k], x, y + dy, w, h, pic_alpha=a / alpha if alpha else 0,
              alpha=alpha, **({"g_in": g_in} if g_in else {}))
        ax, ay, cx, cy = LANCH[k]
        pos[k] = dict(right=(x + ax * w, y + dy + ay * h), centre=(x + cx * w, y + dy + cy * h))
    return pos



def fossil(sc, key, img, x, y, w, h, name, age, desc, cred, src_pt, src_layer_w=0.6):
    sx, sy = src_pt
    tiny = (sx - src_layer_w / 2, sy - 0.2, src_layer_w, 0.4)
    D.pic(sc, f"foss_{key}", "image", PH / img, x, y, w, h, crop=w / h, line=LINE, lw=0.75, shadow=True,
          g_in=dict(to=tiny, alpha=0), g_out=dict(to=tiny, alpha=0))
    D.text(sc, f"foss_{key}_t", x, y + h + 0.1, w, 0.9,
           [[(name, {"bold": True})], [(age, {"color": SAND, "bold": True}), (f"  ·  {desc}", {"color": MUTED})]],
           size=15, spacing=1.0)
    D.text(sc, f"credit_foss_{key}", x, y + h + 1.12, w, 0.3, cred, band="chrome", size=9, color=MUTED)




# ======================================================================== v3 : documentary layer
import re as _re

RED = "C8553D"
LB = 0.55                       # letterbox bar height (cinematic 2.39:1 feel on chapter cards)
SHOT = {k: AS / f"shot_{k}.png" for k in ("close", "trench", "wall", "aerial")}
TRENCH_MP4, TRENCH_POSTER = AS / "trench.mp4", AS / "trench_poster.png"
PH = HERE / "photos"  # v3 uses the real photo folder even in dry runs (optional photos are picked if present)
if os.environ.get("DRY"):  # stand-ins while Blender is still rendering
    for k_, p_ in list(SHOT.items()):
        if not p_.exists():
            SHOT[k_] = DRY / f"shot_{k_}.png"
            Image.open(AS / "flyover_poster.png").convert("RGB").save(SHOT[k_])
    if not TRENCH_MP4.exists():
        TRENCH_MP4, TRENCH_POSTER = AS / "flyover.mp4", AS / "flyover_poster.png"
    for k_ in ("chenanisaurus", "mosa_jaw", "thalassotitan"):
        if k_ in CREDITS and not (PH / CREDITS[k_]["file"]).exists():
            CREDITS.pop(k_)
_NB = _re.compile(r"(\d) (?=(Gt|Mt|Ma|km|%|m³|Mm³|Mds|MWc|ha|kg|m\b|t\b|millions|milliards|ans|espèces|G\$))")


def has(key):
    return key in CREDITS and "file" in CREDITS[key] and (PH / CREDITS[key]["file"]).exists()


def pick(*keys):
    for k in keys:
        if has(k):
            return k
    raise FileNotFoundError(keys)


def md(s, accent=SAND, base=None):
    """Mini markup -> runs. **x** = bold accent, __x__ = bold. Numbers keep their unit (nbsp)."""
    s = _NB.sub("\\1\u00a0", s)
    runs = []
    for part in _re.split(r"(\*\*.+?\*\*|__.+?__)", s):
        if not part:
            continue
        if part.startswith("**"):
            runs.append((part[2:-2], {"bold": True, "color": accent}))
        elif part.startswith("__"):
            runs.append((part[2:-2], {"bold": True}))
        else:
            runs.append((part, {} if base is None else {"color": base}))
    return runs


def est_h(text, size, w, spacing=1.0):
    per = max(1, int((w - 0.2) * 72 / (size * 0.5)))
    lines = -(-len(text) // per)
    return lines * size * 1.2 * 1.07 / 72 + 0.12


def paras(sc, key, x, y, w, items, size=16, gap=0.08, d0=400, step=150, color=PAPER, accent=SAND, kind="rise"):
    """Stack paragraphs as separate actors so they can be revealed one by one (documentary pacing)."""
    for i, it in enumerate(items):
        runs = md(it, accent)
        h = est_h(it.replace("**", "").replace("__", ""), size, w)
        D.text(sc, f"{key}_{i}", x, y, w, h, [runs], size=size, color=color, spacing=1.05)
        D.anim(sc, f"{key}_{i}", d0 + i * step, 550, kind)
        y += h - 0.12 + gap + size / 72 * 0.25
    return y


def lead(sc, key, x, y, w, txt, size=19, d0=250, color=PAPER):
    h = est_h(txt, size, w)
    D.text(sc, key, x, y, w, h, [md(txt)], size=size, color=color, spacing=1.05)
    D.anim(sc, key, d0, 600, "rise")
    return y + h - 0.05


def letterbox(sc):
    for nm, y, dy in (("lb_top", 0, -LB - 0.1), ("lb_bot", H - LB, LB + 0.1)):
        D.box(sc, nm, "chrome", 0, y, W, LB, fill="000000",
              g_in=dict(dy=dy, alpha=1), g_out=dict(dy=dy, alpha=1))


def progress(sc, i):
    D.box(sc, "chrome_track", "chrome", 0, H - 0.045, W, 0.045, fill=LINE)
    D.box(sc, "chrome_progress", "chrome", 0, H - 0.045, W * i / N, 0.045, fill=SAND,
          g_in=dict(w=0.01, dy=0, alpha=1))


def chrome(sc, i, section):  # overrides v2 chrome: adds the deck-long progress bar
    D.text(sc, "brand", M, 0.34, 2.2, 0.4, "Ouled Abdoun", band="chrome", size=16, bold=True, color=SAND)
    D.text(sc, "section", M + 1.75, 0.34, 7, 0.4, section, band="chrome", size=14, color=MUTED, anchor="t")
    D.text(sc, "pageno", W - M - 1.0, 0.34, 1.0, 0.4, f"{i:02d} / {N}", band="chrome", size=14, color=MUTED,
           align="r")
    progress(sc, i)


def stamp(sc, txt, y=None, x=M, color=SAND):
    """Documentary location/date stamp."""
    y = H - 0.95 if y is None else y
    D.box(sc, "stamp_bar", "callout", x, y + 0.05, 0.05, 0.26, fill=color)
    D.text(sc, "stamp", x + 0.16, y, 8, 0.36, [[(txt, {"spc": 250})]], band="callout", size=11, bold=True,
           color=PAPER)
    D.anim(sc, "stamp_bar", 900, 300, "wipe_up")
    D.anim(sc, "stamp", 1000, 500, "rise")


def new(notes, dur=1300):
    sc = D.scene(notes=notes, dur=dur)
    return sc, len(D.scenes)


def card(sc, idx, roman, name, logline, bg=None, video=None, poster=None, k=1.08, fx=0.5, fy=0.5,
         where="KHOURIBGA · MAROC", cred=None):
    if video is not None:
        D.video(sc, f"video_card{idx}_bleed", "photo", video, poster, 0, 0, W, H)
    else:
        photo_bleed(sc, f"card{idx}", bg, k=k, fx=fx, fy=fy, g_in=dict(scale=1.1, dy=0))
        sc["loops"].append((f"!!photo_card{idx}_bleed", "kenburns", 26000, 0.07))
    D.box(sc, "scrim_card_bleed", "scrim", 0, 0, W, H,
          grad=("lin", 0, [(0, INK, 0.92), (0.45, INK, 0.7), (0.8, INK, 0.25), (1, INK, 0.1)]))
    letterbox(sc)
    progress(sc, idx)
    D.text(sc, "card_roman", M, 0.62, 6, 2.6, roman, band="text", size=150, font=LIGHT, color=SAND, spacing=0.85)
    D.box(sc, "card_rule", "text", M, 3.3, 1.2, 0.05, fill=SAND)
    D.text(sc, "card_kicker", M, 3.5, 7, 0.4, [[(f"CHAPITRE {roman}", {"spc": 400})]], size=14, bold=True,
           color=SAND)
    D.text(sc, "title_card", M, 3.9, 11.5, 1.0, name, size=54, bold=True, color=PAPER, spacing=0.95)
    D.text(sc, "card_log", M, 5.0, 7.4, 1.2, [md(logline)], size=19, color=PAPER, spacing=1.08)
    D.text(sc, "card_where", M, H - LB - 0.5, 9, 0.35, [[(where, {"spc": 300})]], band="callout", size=11,
           bold=True, color=MUTED)
    if cred is None and bg is not None:
        key = next((k_ for k_, c_ in CREDITS.items() if c_.get("file") == Path(bg).name), None)
        cred = credit_of(key) if key else "Rendu 3D Blender (schématique)"
    if cred:
        D.text(sc, "credit_card", M, H - LB + 0.16, 12, 0.3, cred, band="chrome", size=10, color="7A766D")
    D.anim(sc, "card_rule", 250, 450, "wipe")
    D.anim(sc, "card_kicker", 350, 500, "rise")
    D.anim(sc, "title_card", 500, 650, "rise")
    D.anim(sc, "card_log", 800, 650, "rise")
    D.anim(sc, "card_where", 1200, 600)


def kpis(sc, key, x, y, items, cw=2.9, ch=1.45, cols=2, size=46, label_size=14, d0=300):
    for j, (num, lbl, col) in enumerate(items):
        cx, cy = x + (j % cols) * cw, y + (j // cols) * ch
        size = min(size, int((cw - 0.35) * 72 / (len(num) * 0.7)))
        num = num.replace(" ", "\u00a0")
        D.box(sc, f"{key}{j}_rule", "text", cx, cy, cw - 0.3, 0.015, fill=LINE)
        D.text(sc, f"{key}{j}_n", cx, cy + 0.08, cw - 0.2, size / 72 * 1.2, num, size=size,
               color=col, font=LIGHT, spacing=0.9)
        D.text(sc, f"{key}{j}_l", cx, cy + 0.1 + size / 72 * 1.2, cw - 0.3, 0.6, [md(lbl)], size=label_size,
               color=PAPER, spacing=1.0)
        D.anim(sc, f"{key}{j}_rule", d0 + j * 140, 400, "wipe")
        D.anim(sc, f"{key}{j}_n", d0 + 60 + j * 140, 500, "rise")
        D.anim(sc, f"{key}{j}_l", d0 + 160 + j * 140, 500, "rise")


TL = {1917: 0.95, 1920: 2.05, 1921: 3.0, 1923: 3.95, 2014: 9.4, 2025: 12.3}
TLY = 6.3


def timeline(sc, active):
    D.box(sc, "tl_track", "text", M, TLY, W - 2 * M, 0.02, fill=MUTED, fill_alpha=0.6)
    for yr, x in TL.items():
        on = yr <= active
        D.box(sc, f"tl_tick_{yr}", "text", x - 0.05, TLY - 0.04, 0.1, 0.1, kind="ellipse",
              fill=SAND if yr == active else PAPER, alpha=1 if on else 0.35)
        D.text(sc, f"tl_yr_{yr}", x - 0.5, TLY + 0.14, 1.0, 0.35, str(yr), size=14, bold=yr == active,
               color=SAND if yr == active else MUTED, align="c", alpha=1 if on else 0.35)
    ax = TL[active]
    D.box(sc, "tl_marker", "callout", ax - 0.16, TLY - 0.15, 0.32, 0.32, kind="ellipse", fill=None, line=SAND, lw=2)
    D.box(sc, "tl_fill", "text", M, TLY - 0.005, ax - M, 0.03, fill=SAND, g_in=dict(w=0.01, dy=0, alpha=1))


def photo_slide(sc, key, path, k=1.06, fx=0.6, fy=0.5, strength=0.93, kb=True):
    photo_bleed(sc, key, path, k=k, fx=fx, fy=fy, g_in=dict(scale=1.1, dy=0))
    scrim(sc, "left", strength)
    if kb:
        sc["loops"].append((f"!!photo_{key}_bleed", "kenburns", 24000, 0.06))


# ======================================================================== SCENES
# ---------------------------------------------------------------------------------------------- 1 cold open
s, i = new("Ouverture : survol 3D d'une mine en lanières. Sous le plateau de Khouribga, 25 millions d'années "
           "d'océan ; depuis 1921, on en extrait la roche qui fertilise les sols du monde.", dur=1000)
D.video(s, "video_flyover_bleed", "photo", AS_VIDEO, AS_POSTER, 0, 0, W, H)
scrim(s, "left", 0.88)
letterbox(s)
progress(s, i)
D.text(s, "s1_kicker", M, 1.45, 9, 0.4, [[("UN DOCUMENTAIRE EN SEPT CHAPITRES", {"spc": 400})]], size=14,
       bold=True, color=SAND)
D.text(s, "brand", M, 1.95, 9, 1.35, "Ouled Abdoun", band="chrome", size=84, bold=True, color=PAPER, spacing=0.9)
D.box(s, "rule", "text", M, 3.45, 1.1, 0.05, fill=SAND)
D.text(s, "s1_sub", M, 3.65, 8, 0.6, "Le bassin phosphatier de Khouribga", size=28, color=PAPER)
lead(s, "s1_lead", M, 4.45, 6.4, "Sous le plateau dorment **25 millions d'années d'océan**. Depuis 1921, on en "
     "extrait la roche qui nourrit les sols de la planète.", size=18, d0=900)
D.text(s, "card_where", M, H - LB - 0.5, 9, 0.35, [[("KHOURIBGA · MAROC · 32°53′ N  6°54′ O", {"spc": 300})]],
       band="callout", size=11, bold=True, color=MUTED)
credit(s, "s1", "Survol : rendu 3D Blender (schématique)", y=H - LB + 0.14, color="6E6A62")
D.anim(s, "s1_kicker", 200, 500, "rise")
D.anim(s, "rule", 450, 400, "wipe")
D.anim(s, "s1_sub", 600, 600, "rise")
D.anim(s, "card_where", 1300, 600)

# ---------------------------------------------------------------------------------------------- 2 contents
s, i = new("Le plan : sept chapitres, de la géologie à l'avenir de la ville.", dur=1200)
chrome(s, i, "Sommaire")
title(s, "toc", "Sept chapitres, de l'océan crétacé à l'eau dessalée", w=12.1)
TOC = [("I", "Le gisement", "Réserves mondiales, quatre bassins, la géographie du plateau"),
       ("II", "La genèse", "Comment l'océan a fabriqué le phosphate, couche après couche"),
       ("III", "Les archives fossiles", "Mosasaures, ptérosaures, dinosaures, premiers éléphants"),
       ("IV", "Un siècle d'histoire", "1917–2025 : du chemin de fer au pipeline"),
       ("V", "La mine", "Lanières, draglines, laveries : extraire et enrichir"),
       ("VI", "Le voyage du phosphate", "Pipeline, Jorf Lasfar, marchés mondiaux"),
       ("VII", "Eau, énergie, territoire", "Dessalement, solaire, ville et nouvelle économie")]
for j, (r, t, d) in enumerate(TOC):
    cx, cy = M + (j % 2) * 6.2, 2.0 + (j // 2) * 1.12
    D.text(s, f"toc{j}_r", cx, cy, 0.9, 0.8, r, size=30, font=LIGHT, color=SAND, spacing=0.9)
    D.text(s, f"toc{j}_t", cx + 0.95, cy + 0.02, 5.0, 0.9, [[(t, {"bold": True})], [(d, {"color": MUTED})]],
           size=16, spacing=1.0)
    D.anim(s, f"toc{j}_r", 250 + j * 120, 450, "rise")
    D.anim(s, f"toc{j}_t", 320 + j * 120, 450, "rise")

# ====================================================================================== CHAPTER I
s, i = new("Chapitre I : le gisement. Le Maroc détient la plus grande réserve de phosphate du monde ; le bassin des "
           "Ouled Abdoun en est le cœur.")
card(s, i, "I", "Le gisement", "Le Maroc détient la plus grande réserve de phosphate du monde. Le bassin des "
     "**Ouled Abdoun** en est le cœur historique.", bg=SHOT["aerial"], k=1.12, fx=0.75, fy=0.45,
     where="PLATEAU DES PHOSPHATES · 32°53′ N  6°54′ O")

# ---------------------------------------------------------------------------------------------- 4 world
s, i = new("USGS, Mineral Commodity Summaries 2026 : 50 Gt de réserves au Maroc sur 73 Gt dans le monde (≈ 68 %). "
           "Production 2025 estimée à 36 Mt, deuxième derrière la Chine (110 Mt), sur 250 Mt.")
chrome(s, i, "I  Le gisement")
title(s, "s4", "Plus des deux tiers des réserves mondiales de phosphate sont au Maroc", lines=2, w=9.5)
bigline(s, "res", M, 2.45, 5.2, "50 Gt", "de réserves au Maroc, sur 73 Gt dans le monde", size=100)
BX0, BW = 6.4, 6.33
D.text(s, "bar_lbl_ma", BX0, 2.5, 4, 0.4, [[("Maroc ", {"bold": True}), ("68 %", {"color": SAND, "bold": True})]],
       size=18)
D.text(s, "bar_lbl_rw", BX0 + BW * 50 / 73 + 0.1, 2.5, 2.2, 0.4, "Reste du monde", size=15, color=MUTED)
D.box(s, "bar_ma", "card", BX0, 3.0, BW * 50 / 73, 0.42, fill=SAND, g_in=dict(w=0.02, dy=0, alpha=0))
D.box(s, "bar_rw", "card", BX0 + BW * 50 / 73 + 0.04, 3.0, BW * 23 / 73 - 0.04, 0.42, fill=LINE,
      g_in=dict(dx=2.0, dy=0), g_out=dict(dx=3.0, dy=0))
paras(s, "s4p", BX0, 3.75, BW, [
    "**Un nutriment sans substitut.** Le phosphore entre dans l'ADN et la photosynthèse ; avec l'azote et le "
    "potassium, c'est l'un des trois piliers des engrais.",
    "**Production 2025 : ≈ 36 Mt**, au 2ᵉ rang mondial derrière la Chine (≈ 110 Mt), sur ≈ 250 Mt extraites "
    "dans le monde.",
    "**Plus de mille ans** de production au rythme actuel : c'est ce que représentent les réserves marocaines."],
    size=15, d0=600)
paras(s, "s4l", M, 4.6, 5.0, ["Le Maroc pèse peu dans la production mondiale par rapport à ses réserves : "
                             "l'enjeu est la **durée**, pas seulement le volume."], size=15, d0=500, color=MUTED)
credit(s, "s4", "Source : USGS, Mineral Commodity Summaries 2026 (réserves 2025, production 2025 estimée)")

# ---------------------------------------------------------------------------------------------- 5 basins
s, i = new("Quatre grands bassins : Ouled Abdoun, Gantour, Meskala, Oued Eddahab. Ouled Abdoun : 44 % des réserves, "
           "au moins 26,8 Gt (OCP 1989). Khouribga a produit 28,2 Mt en 2024, environ 79 % de la production "
           "minière du groupe.")
chrome(s, i, "I  Le gisement")
title(s, "s5", "Le bassin des Ouled Abdoun concentre 44 % des réserves marocaines", lines=2, w=9.5)
OA = 12.13 * 0.44
D.box(s, "bar_oa", "card", M, 2.95, OA, 0.42, fill=SAND, g_in=dict(w=0.02, dy=0, alpha=0))
D.box(s, "bar_ma", "card", M + OA + 0.04, 2.95, 12.13 - OA - 0.04, 0.42, fill=SAND_D)
D.text(s, "bar_lbl_oa", M, 2.45, 5, 0.4, [[("Ouled Abdoun ", {"bold": True}), ("44 %", {"color": SAND, "bold": True})]],
       size=18)
D.text(s, "bar_lbl_ma", M + OA + 0.14, 2.45, 6.5, 0.4,
       [[("Gantour, Meskala, Oued Eddahab ", {"bold": True}), ("56 %", {"color": MUTED, "bold": True})]], size=18)
bigline(s, "oa", M, 3.75, 5.6, "≥ 26,8 Gt", "dans le seul bassin des Ouled Abdoun (estimation OCP, 1989)", size=72,
        label_size=16, label_w=5.0)
paras(s, "s5p", 6.75, 3.75, 6.0, [
    "**Le plus grand et le plus septentrional** des quatre bassins phosphatiers du Maroc : on l'appelle aussi "
    "bassin de Khouribga.",
    "**Quatre bassins :** Ouled Abdoun (Khouribga), Gantour (Benguerir, Youssoufia), Meskala et Oued Eddahab.",
    "**28,2 Mt extraites à Khouribga en 2024**, soit environ 79 % de la production minière d'OCP : le bassin reste "
    "le moteur du groupe."], size=15, d0=500)
credit(s, "s5", "Sources : OCP (1989) cité par Wikipédia « Oulad Abdoun Basin » ; production 2024 : presse économique marocaine")

# ---------------------------------------------------------------------------------------------- 6 map
CAM_W = Cam(-7.75, 32.55, 2.55, ax=8.3, ay=4.25)
s, i = new("Khouribga est à une centaine de kilomètres au sud-est de Casablanca, sur le plateau des phosphates, vers "
           "800 m d'altitude. Province : 525 145 habitants (RGPH 2024), dont 195 931 dans la ville.", dur=1400)
chrome(s, i, "I  Le gisement")
draw_map(s, CAM_W, ["casablanca", "rabat", "el_jadida", "jorf_lasfar", "safi", "settat", "khouribga",
                    "beni_mellal", "benguerir", "youssoufia", "marrakech"], basins=("oa", "gt"),
         lbl={"khouribga": (0.2, -0.48, "l"), "jorf_lasfar": (-0.18, -0.05, "r"), "el_jadida": (-0.14, -0.3, "r"),
              "safi": (-0.14, -0.2, "r"), "casablanca": (-0.12, -0.36, "r"), "rabat": (-0.12, -0.3, "r")})
title(s, "s6", "Sur le plateau des phosphates, à 100 km de Casablanca", w=6.7, lines=2)
paras(s, "s6p", M, 2.4, 3.9, [
    "**Khouribga**, province de la région Béni Mellal-Khénifra, vers 800 m d'altitude.",
    "**525 145 habitants** dans la province, dont **195 931** en ville (RGPH 2024).",
    "**Une ville née de la mine :** elle se développe dans les années 1920 autour des premiers puits.",
    "**Gantour**, plus au sud, est le bassin de Benguerir et Youssoufia."], size=15, d0=600)
D.text(s, "map_tag_oa", *CAM_W(-6.55, 33.25), 1.9, 0.4, "Ouled Abdoun", size=16, bold=True, color=SAND)
D.text(s, "map_tag_gt", *CAM_W(-8.6, 31.98), 2.0, 0.4, "Gantour", size=16, bold=True, color=SAND_D)
credit(s, "s6", "Carte schématique : contours des bassins approximatifs · Population : HCP, RGPH 2024")

# ---------------------------------------------------------------------------------------------- 7 zoom
CAM_Z = Cam(-6.86, 32.80, 6.4, ax=8.0, ay=4.2)
s, i = new("Le gisement s'étend sur environ 100 km sur 45, soit près de 4 500 km², entre Khouribga, Boujniba et "
           "Oued Zem. Pôles miniers : Boujniba, Boulanouare, Hattane, Khouribga, Oued Zem.", dur=1400)
chrome(s, i, "I  Le gisement")
draw_map(s, CAM_Z, ["khouribga", "oued_zem", "boujniba", "beni_mellal"], basins=("oa",),
         lbl={"khouribga": (-0.16, -0.5, "r"), "boujniba": (0.1, -0.38, "l")})
title(s, "s7", "100 km sur 45 : près de 4 500 km² de phosphate", w=6.2, lines=2)
bigline(s, "area", M, 2.4, 4.0, "4 500", "km² de gisement", size=72, label_size=16, label_w=3.4)
paras(s, "s7p", M, 4.15, 4.1, [
    "**Pôles miniers :** Boujniba, Boulanouare, Hattane, Khouribga et Oued Zem.",
    "**Sites d'extraction :** Sidi Daoui, Merah El Ahrach, Sidi Chennane, Beni Amir.",
    "Un même plateau, des couches presque horizontales : idéal pour l'exploitation à ciel ouvert."],
    size=15, d0=700)
km25 = 25 / (111.3 * KX) * KX * CAM_Z.k
D.box(s, "scalebar", "text", 8.9, 6.55, km25, 0.05, fill=PAPER)
D.text(s, "scalebar_t", 8.9 + km25 + 0.12, 6.42, 1.2, 0.3, "25 km", size=14, color=PAPER)
D.anim(s, "scalebar", 900, 300, "wipe")
D.anim(s, "scalebar_t", 1100, 300)
D.text(s, "map_tag_oa", *CAM_Z(-6.40, 33.12), 1.9, 0.4, "Ouled Abdoun", size=16, bold=True, color=SAND)
credit(s, "s7", "Carte schématique : contour du bassin approximatif (100 × 45 km)")

# ====================================================================================== CHAPTER II
s, i = new("Chapitre II : la genèse. Entre la fin du Crétacé et l'Éocène, une mer peu profonde recouvre le plateau "
           "et y dépose, couche après couche, les sédiments phosphatés.")
card(s, i, "II", "La genèse", "Il y a 72 millions d'années, la mer recouvrait le plateau. Elle y a déposé, "
     "couche après couche, **le phosphate**.", bg=SHOT["wall"], k=1.15, fx=0.6, fy=0.5,
     where="MAASTRICHTIEN → LUTÉTIEN · ≈ 72–41 MA")

# ---------------------------------------------------------------------------------------------- 9 upwelling
s, i = new("Les phosphates marocains naissent sur une marge océanique ouverte à l'Atlantique : les remontées d'eaux "
           "profondes (upwellings) apportent le phosphore, le plancton prolifère, et le phosphore précipite dans "
           "les sédiments sous forme de carbonate-fluorapatite (francolite). Tempêtes et courants vannent et "
           "concentrent les grains.", dur=1400)
chrome(s, i, "II  La genèse")
title(s, "s9", "Une usine océanique : comment naît le phosphate", w=6.2, lines=2)
paras(s, "s9p", M, 2.35, 5.6, [
    "**1 · Upwelling.** Des eaux profondes, froides et riches en phosphore remontent sur la marge atlantique.",
    "**2 · Plancton.** Nourri par ces apports, il prolifère ; restes de plancton, de poissons et de reptiles "
    "tombent sur le fond.",
    "**3 · Précipitation.** Dans le sédiment, le phosphore cristallise en **carbonate-fluorapatite** (francolite) : "
    "grains, pellets, coprolithes, os.",
    "**4 · Vannage.** Tempêtes et courants remanient le fond et concentrent les grains : ce tri fait les couches "
    "exploitables."], size=15, d0=500, step=220)
# schematic cross-section, right half
X0, X1, YS, YB = 6.75, 12.85, 2.15, 6.55
D.box(s, "upw_sea", "map", X0, YS, X1 - X0, 3.9,
      grad=("lin", 90, [(0, "1F4E61", 1), (0.55, "13303D", 1), (1, OCEAN, 1)]))
D.poly(s, "upw_floor", "map", [(X0, 5.55), (8.6, 5.45), (9.9, 4.55), (X1, 4.25), (X1, YB), (X0, YB)], fill="241F1A")
D.poly(s, "upw_bed", "map", [(9.95, 4.53), (X1, 4.23), (X1, 4.47), (10.2, 4.72)], fill=SAND)
D.box(s, "upw_surface", "map", X0, YS, X1 - X0, 0.025, fill="7FB8CC")
for j, pts in enumerate([[(7.0, 5.25), (8.4, 5.15), (9.4, 4.55), (9.9, 3.3), (10.15, 2.55)],
                         [(7.2, 5.45), (8.9, 5.32), (10.1, 4.35), (10.75, 3.2), (11.0, 2.5)],
                         [(7.5, 5.62), (9.4, 5.42), (10.8, 4.25), (11.6, 3.25), (11.85, 2.55)]]):
    D.poly(s, f"upw_arrow{j}", "callout", pts, line=WATER, lw=2.25, closed=False, arrow="triangle")
    D.anim(s, f"upw_arrow{j}", 700 + j * 220, 900, "wipe_up")
import random as _rnd
_rnd.seed(7)
for j in range(14):
    px, py = 9.9 + _rnd.random() * 2.7, 2.3 + _rnd.random() * 0.55
    D.box(s, f"upw_pl{j}", "callout", px, py, 0.07, 0.07, kind="ellipse", fill=SAND, fill_alpha=0.9)
    D.anim(s, f"upw_pl{j}", 1400 + j * 45, 400)
for j in range(9):
    px, py = 10.3 + _rnd.random() * 2.3, 3.1 + _rnd.random() * 1.0
    D.box(s, f"upw_fall{j}", "callout", px, py, 0.05, 0.05, kind="ellipse", fill=PAPER, fill_alpha=0.6)
    D.anim(s, f"upw_fall{j}", 1900 + j * 60, 400)
for key_, x_, y_, w_, t_, al_ in [("upw_l_ocean", X0 + 0.12, YS + 0.12, 2.8, "Marge atlantique", "l"),
                                  ("upw_l_up", 7.05, 4.25, 1.9, "Upwelling", "l"),
                                  ("upw_l_pl", 10.0, YS + 0.6, 2.75, "Plancton", "r"),
                                  ("upw_l_bed", 9.6, 4.8, 3.2, "Grains de francolite, os, coprolithes", "r"),
                                  ("upw_l_deep", X0 + 0.12, 5.75, 4.0, "Eaux profondes riches en phosphore", "l")]:
    D.text(s, key_, x_, y_, w_, 0.5, t_, band="callout", size=14, bold=key_ in ("upw_l_up",),
           color=WATER if key_ == "upw_l_up" else PAPER, align=al_)
    D.anim(s, key_, 1500, 500, "rise")
credit(s, "s9", "Schéma de principe · Sources : Minerals 11 (2021) « Phosphate rocks… Morocco » ; Lucas & Prévôt, OGST (1986)")

# ---------------------------------------------------------------------------------------------- 10 block
s, i = new("Du Maastrichtien (vers 72 Ma) à l'Yprésien puis au Lutétien : alternance de phosphates, marnes, calcaires "
           "et silex sous un recouvrement stérile. Les corps stériles appelés dérangements coupent localement les "
           "couches.", dur=1300)
chrome(s, i, "II  La genèse")
D.pic(s, "hero3d", "image", AS / "hero3d.png", 5.2, 1.15, 8.1, g_in=dict(scale=0.85, dy=0.8))
title(s, "s10", "25 millions d'années de mer, en couches", w=5.0, lines=2)
paras(s, "s10p", M, 2.35, 4.7, [
    "**Du Maastrichtien à l'Yprésien** (≈ 72 → 48 Ma), coiffés par la dalle calcaire du Lutétien.",
    "**Alternances :** phosphates, marnes, calcaires et silex se succèdent ; chaque niveau a sa teneur et son usage.",
    "**Un recouvrement stérile** surmonte la série : il faut le décaper avant d'atteindre le minerai.",
    "**Les « dérangements »**, corps stériles qui coupent les couches, compliquent l'extraction."],
    size=15, d0=500)
credit(s, "s10", "Bloc-diagramme : rendu 3D Blender, schématique (couleurs et épaisseurs indicatives)")
s["loops"].append(("!!hero3d", "float", 6000, 0.01))

# ---------------------------------------------------------------------------------------------- 11 exploded
s, i = new("Vue éclatée : quatre étages phosphatés principaux, Maastrichtien, Danien, Thanétien, Yprésien, entre un "
           "substratum crétacé et la dalle lutétienne.", dur=1300)
chrome(s, i, "II  La genèse")
title(s, "s11", "Vue éclatée : quatre étages phosphatés", w=11)
pos = strata(s, 0.9, 2.05, 5.0, gap=0.56, g_in=dict(dy=0, alpha=0))
for j, k in enumerate(reversed(LAYERS)):
    rx, ry = pos[k]["right"]
    name, age, desc = LINFO[k]
    is_p = k in ("l1", "l2", "l3", "l4")
    lx = 7.1
    D.poly(s, f"lead_{k}", "callout", [(rx + 0.1, ry), (lx - 0.15, ry)], line=SAND if is_p else MUTED, lw=1.0,
           closed=False)
    D.text(s, f"lbl_{k}", lx, ry - 0.36, 5.8, 0.72,
           [[(name, {"bold": True, "color": SAND if is_p else PAPER}), (f"   {age}", {"color": MUTED})],
            [(desc, {"color": PAPER})]], band="callout", size=16, spacing=1.0, anchor="m")
    D.anim(s, f"lead_{k}", 200 + j * 110, 280, "wipe")
    D.anim(s, f"lbl_{k}", 320 + j * 110, 350, "rise")
credit(s, "s11", "Couches : rendus 3D Blender, schématiques · âges indicatifs")

# ---------------------------------------------------------------------------------------------- 12 miners' layers
s, i = new("Les mineurs numérotent les couches. La couche III, maastrichtienne, a livré Chenanisaurus ; le lit osseux "
           "de la couche IIa, à Sidi Chennane, a livré Eritherium. La limite Crétacé–Paléogène, 66 Ma, traverse la "
           "série.", dur=1300)
chrome(s, i, "II  La genèse")
title(s, "s12", "Lire la série comme un mineur : couches, lits osseux, limite K/Pg", w=11.5, lines=2)
pos = strata(s, 0.75, 2.45, 4.6, gap=0.3, focus={"l1", "l3"}, dim=0.35)
yk = (pos["l1"]["right"][1] + pos["l2"]["right"][1]) / 2
D.poly(s, "kpg_line", "callout", [(0.55, yk), (5.75, yk)], line=RED, lw=1.75, dash="dash", closed=False)
D.box(s, "kpg_pill", "callout", 0.5, yk - 0.46, 3.75, 0.36, kind="rrect", radius=0.5, fill=INK, fill_alpha=0.88,
      line=RED, lw=0.75)
D.text(s, "kpg_tag", 0.62, yk - 0.43, 3.55, 0.3, "Limite Crétacé–Paléogène · 66 Ma", band="callout", size=14,
       bold=True, color=RED)
D.anim(s, "kpg_pill", 750, 400)
D.anim(s, "kpg_line", 400, 700, "wipe")
D.anim(s, "kpg_tag", 800, 400, "rise")
paras(s, "s12p", 6.4, 2.45, 6.35, [
    "**Couche III · Maastrichtien.** Le niveau des grands reptiles marins ; elle a livré en 2017 la mâchoire de "
    "**Chenanisaurus**, l'un des derniers dinosaures d'Afrique.",
    "**Couche IIa · Thanétien.** Le lit osseux de Sidi Chennane a livré **Eritherium** (≈ 60 Ma), le plus ancien "
    "parent connu des éléphants.",
    "**66 Ma.** La limite Crétacé–Paléogène passe entre ces niveaux : la série garde la trace des deux côtés de "
    "l'extinction.",
    "**Pour la mine**, chaque couche est extraite séparément, selon sa teneur."], size=15, d0=600, step=200)
credit(s, "s12", "Sources : Longrich et al., Cretaceous Research (2017) ; Gheerbrant, PNAS (2009) · schéma indicatif")

# ====================================================================================== CHAPTER III
s, i = new("Chapitre III : les archives fossiles. Au fond de cette mer vivaient des reptiles géants ; les phosphates "
           "en ont gardé les dents, les os, parfois des crânes entiers.")
card(s, i, "III", "Les archives fossiles", "Au fond de cette mer vivaient des reptiles géants. Les phosphates en ont "
     "gardé **les dents, les os, parfois les crânes**.", bg=PH / "mosa_tooth.jpg", k=1.08, fx=0.85, fy=0.5,
     where="COUCHES PHOSPHATÉES · MAASTRICHTIEN → YPRÉSIEN")

# ---------------------------------------------------------------------------------------------- 14 mosasaurs
s, i = new("Au Maastrichtien, les phosphates livrent des mosasaures en abondance : au moins quinze espèces, l'un des "
           "sites à mosasaures les plus riches du monde. Mosasaurus beaugei a été décrit par Arambourg en 1952.")
chrome(s, i, "III  Les archives fossiles")
title(s, "s14", "Fin du Crétacé : le royaume des mosasaures", w=11.5)
pos = strata(s, 0.45, 2.15, 2.9, gap=0.2, focus={"l1"}, dim=0.25)
src = pos["l1"]["centre"]
fossil(s, "mosa_tooth", "mosa_tooth.jpg", 3.85, 1.85, 2.45, 2.45, "Dent de mosasaure", "Maastrichtien",
       "Khouribga", credit_of("mosa_tooth"), src)
fossil(s, "mosa_beaugei", "mosa_beaugei.jpg", 6.5, 1.85, 2.45, 2.45, "Mosasaurus beaugei", "≈ 67 Ma",
       "décrit par Arambourg, 1952", credit_of("mosa_beaugei"), src)
TH = pick("mosa_jaw", "thalassotitan", "zarafasaura")
_th = {"mosa_jaw": ("Mâchoire de mosasaure", "Maastrichtien", "dents en place"),
       "thalassotitan": ("Thalassotitan atrox", "reconstitution", "super-prédateur de 2022"),
       "zarafasaura": ("Zarafasaura oceanis", "Maastrichtien", "plésiosaure à long cou")}[TH]
fossil(s, "third", CREDITS[TH]["file"], 9.15, 1.85, 2.45, 2.45, *_th, credit_of(TH), src)
paras(s, "s14p", 3.85, 6.0, 8.9, [
    "**≥ 15 espèces de mosasaures** : lézards marins géants, au sommet de la chaîne alimentaire. Leurs dents, "
    "abondantes dans le minerai, sont parmi les fossiles marocains les plus répandus dans le monde."],
    size=14, d0=1000)
D.text(s, "kpg_lbl", 0.45, 5.0, 3.0, 0.6, [[("Couche maastrichtienne", {"bold": True, "color": SAND})],
                                          [("source des fossiles", {})]], size=14, spacing=1.0)
D.anim(s, "kpg_lbl", 700, 500)

# ---------------------------------------------------------------------------------------------- 15 sky & shore
s, i = new("Les mêmes couches maastrichtiennes ont livré au moins sept espèces de ptérosaures (Longrich, Martill & "
           "Andres, PLOS Biology 2018), le plésiosaure Zarafasaura et le dinosaure abélisauridé Chenanisaurus "
           "(2017), retrouvé dans des sédiments marins.", dur=1300)
chrome(s, i, "III  Les archives fossiles")
title(s, "s15", "Le ciel et le rivage : ptérosaures, plésiosaures, dinosaures", w=11.5)
ZF = pick("chenanisaurus", "zarafasaura")
D.pic(s, "foss_big", "image", PH / CREDITS[ZF]["file"], 7.55, 1.85, 5.2, 3.9, crop=5.2 / 3.9, line=LINE, lw=0.75,
      shadow=True, g_in=dict(scale=0.9, dy=0.3, alpha=0))
D.text(s, "credit_foss_big", 7.55, 5.85, 5.2, 0.3,
       ({"chenanisaurus": "Chenanisaurus (reconstitution) · ", "zarafasaura": "Zarafasaura oceanis (moulage) · "}[ZF]
        + credit_of(ZF)), band="chrome", size=9, color=MUTED)
paras(s, "s15p", M, 1.95, 6.5, [
    "**Ptérosaures · ≥ 7 espèces.** L'assemblage maastrichtien le plus diversifié connu (PLOS Biology, 2018) : "
    "Alcione, Barbaridactylus, Simurghia, Tethydraco… Les derniers ptérosaures volaient au-dessus de cette mer.",
    "**Plésiosaures.** Zarafasaura oceanis, au long cou, chassait dans les mêmes eaux que les mosasaures.",
    "**Dinosaures.** Chenanisaurus barbaricus (2017), abélisauridé géant de la couche III : un des derniers "
    "dinosaures d'Afrique, environ un million d'années avant l'extinction. Rare : sa carcasse a fini en mer.",
    "**Tortues, crocodiliens, poissons** complètent l'un des écosystèmes marins de fin du Crétacé les mieux "
    "documentés."], size=15, d0=450, step=200)

# ---------------------------------------------------------------------------------------------- 16 K/Pg
s, i = new("66 millions d'années : la crise Crétacé–Paléogène. Disparaissent mosasaures, plésiosaures, ptérosaures et "
           "dinosaures non aviens. Survivent requins, poissons, tortues, crocodiliens comme les dyrosauridés.",
           dur=1300)
chrome(s, i, "III  Les archives fossiles")
title(s, "s16", "66 millions d'années : la mer change de maîtres", w=11.5)
pos = strata(s, 0.75, 2.35, 4.6, gap=0.3, focus={"l1", "l2"}, dim=0.3)
yk = (pos["l1"]["right"][1] + pos["l2"]["right"][1]) / 2
D.poly(s, "kpg_line", "callout", [(0.55, yk), (5.75, yk)], line=RED, lw=2.25, dash="dash", closed=False)
D.box(s, "kpg_pill", "callout", 0.5, yk - 0.46, 3.75, 0.36, kind="rrect", radius=0.5, fill=INK, fill_alpha=0.88,
      line=RED, lw=0.75)
D.text(s, "kpg_tag", 0.62, yk - 0.43, 3.55, 0.3, "Limite Crétacé–Paléogène · 66 Ma", band="callout", size=14,
       bold=True, color=RED)
D.anim(s, "kpg_pill", 750, 400)
D.text(s, "kpg_out", 6.4, 2.3, 3.0, 0.4, [[("DISPARAISSENT", {"spc": 250})]], size=14, bold=True, color=RED)
paras(s, "kpg_o", 6.4, 2.7, 3.0, ["Mosasaures", "Plésiosaures", "Ptérosaures", "Dinosaures non aviens"],
      size=16, d0=500, step=120, gap=0.0)
D.text(s, "kpg_in", 9.75, 2.3, 3.0, 0.4, [[("SURVIVENT", {"spc": 250})]], size=14, bold=True, color=WATER)
paras(s, "kpg_i", 9.75, 2.7, 3.0, ["Requins et raies", "Poissons osseux", "Tortues", "Crocodiliens (dyrosauridés)"],
      size=16, d0=900, step=120, gap=0.0)
if has("thalassotitan"):
    D.pic(s, "foss_thal", "image", PH / CREDITS["thalassotitan"]["file"], 6.4, 5.45, 4.1, crop=4.1 / 1.3, line=LINE,
          lw=0.75, g_in=dict(dx=0.6, dy=0, alpha=0))
    D.text(s, "foss_thal_t", 10.65, 5.5, 2.1, 1.2, [[("Thalassotitan atrox", {"bold": True})],
                                                  [("mosasaure super-prédateur, décrit en 2022", {"color": MUTED})]],
           size=14, spacing=1.0)
    D.text(s, "credit_foss_thal", 6.4, 6.82, 6.3, 0.3, "Reconstitution · " + credit_of("thalassotitan"),
           band="chrome", size=9, color=MUTED)
    D.anim(s, "foss_thal", 1600, 600, "rise")
    D.anim(s, "foss_thal_t", 1800, 500, "rise")
paras(s, "s16p", 6.4, 4.1, 6.35, [
    "Au Paléocène, la mer reste ouverte sur le plateau : **la sédimentation phosphatée continue**, et les "
    "mammifères terrestres apparaissent dans les couches, apportés depuis les côtes voisines."],
    size=15, d0=1200)
D.anim(s, "kpg_out", 400, 400, "rise")
D.anim(s, "kpg_in", 800, 400, "rise")

# ---------------------------------------------------------------------------------------------- 17 mammals
s, i = new("Après la crise, les mammifères : Eritherium azzouzorum, environ 60 Ma, de la couche IIa de Sidi Chennane, "
           "le plus ancien parent connu des éléphants, de la taille d'un chat (Gheerbrant, PNAS 2009). "
           "Phosphatherium, à la base de l'Yprésien. Et partout, des dents de requins comme Otodus obliquus.")
chrome(s, i, "III  Les archives fossiles")
title(s, "s17", "Après la crise : les premiers parents des éléphants", w=11.5)
pos = strata(s, 0.45, 2.15, 2.9, gap=0.2, focus={"l3", "l4"}, dim=0.25)
s3c, s4c = pos["l3"]["centre"], pos["l4"]["centre"]
fossil(s, "eri", "eritherium.jpg", 3.85, 1.85, 2.45, 2.45, "Eritherium azzouzorum", "≈ 60 Ma",
       "proboscidien le plus ancien", credit_of("eritherium"), s3c)
fossil(s, "phos", "phosphatherium.jpg", 6.5, 1.85, 2.45, 2.45, "Phosphatherium", "≈ 56 Ma",
       "crâne, Yprésien basal", credit_of("phosphatherium"), s4c)
fossil(s, "otodus", "otodus.jpg", 9.15, 1.85, 2.45, 2.45, "Otodus obliquus", "Yprésien",
       "requin, Khouribga", credit_of("otodus"), s4c)
paras(s, "s17p", 3.85, 6.0, 8.9, [
    "**Eritherium** pesait 4 à 5 kg, la taille d'un chat : un ancêtre lointain des éléphants (PNAS, 2009). "
    "Le bassin a aussi livré les **plus anciens oiseaux d'Afrique**."], size=14, d0=1000)
D.text(s, "kpg_lbl", 0.45, 5.0, 3.0, 0.6, [[("Couches paléogènes", {"bold": True, "color": SAND})],
                                          [("Thanétien, Yprésien", {})]], size=14, spacing=1.0)
D.anim(s, "kpg_lbl", 700, 500)

# ====================================================================================== CHAPTER IV
s, i = new("Chapitre IV : un siècle d'histoire. En 1917, la construction de la voie ferrée vers Oued Zem met au jour "
           "des gisements proches de la surface ; quatre ans plus tard, la première mine ouvre à Boujniba.")
card(s, i, "IV", "Un siècle d'histoire", "En 1917, un chantier de chemin de fer met au jour le phosphate. "
     "Quatre ans plus tard, **la première mine ouvre**.", bg=PH / "terril.jpg", k=1.08, fx=0.7, fy=0.55,
     where="KHOURIBGA · 1917 → 2025")

# ---------------------------------------------------------------------------------------------- 19 1917
RAIL = [(-7.59, 33.57), (-7.58, 33.27), (-7.25, 33.07), (-6.91, 32.88), (-6.57, 32.86)]
s, i = new("1917 : la construction de la ligne de chemin de fer de Casablanca vers Oued Zem met au jour d'importants "
           "gisements proches de la surface sur le plateau des Oulad Abdoun (Engineering & Mining Journal).",
           dur=1400)
chrome(s, i, "IV  Un siècle d'histoire")
draw_map(s, CAM_W, ["casablanca", "el_jadida", "settat", "khouribga", "oued_zem"], basins=("oa",),
         lbl={"khouribga": (0.2, -0.48, "l"), "casablanca": (-0.12, -0.36, "r"), "el_jadida": (-0.14, -0.3, "r"),
              "oued_zem": (0.12, 0.05, "l")})
D.poly(s, "map_rail", "map", [CAM_W(*p) for p in RAIL], line=PAPER, lw=3.0, dash="sysDash", closed=False,
       g_in=dict(collapse="start"))
D.text(s, "hist_year", M, 0.95, 5, 1.6, "1917", size=110, color=SAND, font=LIGHT, spacing=0.9)
paras(s, "hist19", M, 2.65, 4.6, [
    "**Le chantier du rail.** On pose la voie de Casablanca vers Oued Zem, à travers le plateau.",
    "**La découverte.** Les travaux mettent au jour des couches phosphatées **à faible profondeur** : "
    "une exploitation à grande échelle devient possible.",
    "**Le choix du rail** fixera pour un siècle la route du phosphate : de la mine au port de Casablanca."],
    size=15, d0=500, step=200)
timeline(s, 1917)
credit(s, "s19", "Tracé ferroviaire schématique · Source : Engineering & Mining Journal (histoire du phosphate marocain)")

# ---------------------------------------------------------------------------------------------- 20 1920-21
s, i = new("1920 : un dahir crée l'Office chérifien des phosphates ; Lyautey refuse de concéder le phosphate au privé. "
           "1er mars 1921 : ouverture de la mine de Boujniba. Juillet 1921 : première cargaison exportée depuis "
           "Casablanca, seul port alors capable d'exporter le phosphate.")
photo_slide(s, "terril", PH / "terril.jpg", k=1.06, fx=0.55, fy=0.6)
chrome(s, i, "IV  Un siècle d'histoire")
D.text(s, "hist_year", M, 0.95, 5, 1.6, "1921", size=110, color=SAND, font=LIGHT, spacing=0.9)
paras(s, "hist20", M, 2.65, 5.4, [
    "**1920 · Un monopole d'État.** Un dahir crée l'**Office chérifien des phosphates** (OCP) ; Lyautey refuse "
    "de concéder le gisement au privé.",
    "**1er mars 1921 · Boujniba.** Ouverture de la première mine, près de Khouribga.",
    "**Juillet 1921 · Premier export.** La première cargaison quitte Casablanca, seul port alors équipé.",
    "Le minerai de Boujniba, humide, doit être **séché** avant le voyage en train."], size=15, d0=500, step=180)
timeline(s, 1921)
credit(s, "terril", "Ancien terril et installations OCP, Khouribga · " + credit_of("terril"), y=7.0, w=12)
stamp(s, "BOUJNIBA · 1ER MARS 1921", y=5.55)

# ---------------------------------------------------------------------------------------------- 21 rail century
s, i = new("1923 : mise en service du premier chemin de fer des phosphates. Pendant près d'un siècle, le minerai "
           "séché quitte Khouribga par le rail, vers Casablanca puis vers les usines de la côte.")
photo_slide(s, "gare", PH / "gare.jpg", k=1.06, fx=0.7, fy=0.5)
chrome(s, i, "IV  Un siècle d'histoire")
D.text(s, "hist_year", M, 0.95, 5, 1.6, "1923", size=110, color=SAND, font=LIGHT, spacing=0.9)
paras(s, "hist21", M, 2.65, 5.4, [
    "**Septembre 1923 · Le train des phosphates.** La ligne dédiée entre en service : Khouribga est reliée "
    "à la mer.",
    "**Un siècle de rail.** Le minerai, séché à Khouribga, part en convois vers Casablanca puis vers les "
    "usines chimiques de la côte.",
    "**La ville grandit avec la mine :** cités ouvrières, gare, équipements, puis quartiers modernes."],
    size=15, d0=500, step=200)
timeline(s, 1923)
credit(s, "gare", "Gare ONCF de Khouribga (2024) · " + credit_of("gare"), y=7.0, w=12)
stamp(s, "LIGNE KHOURIBGA → CASABLANCA", y=5.55)

# ---------------------------------------------------------------------------------------------- 22 2014
s, i = new("2014 : le slurry pipeline remplace le train. Le minerai part en pulpe, sans séchage : environ 3 millions "
           "de m³ d'eau économisés par an selon OCP, moins d'énergie et de poussières. La station terminale de Jorf "
           "Lasfar est inaugurée en octobre 2014.")
photo_slide(s, "train", PH / "train.jpg", k=1.06, fx=0.6, fy=0.5)
chrome(s, i, "IV  Un siècle d'histoire")
D.text(s, "hist_year", M, 0.95, 5, 1.6, "2014", size=110, color=SAND, font=LIGHT, spacing=0.9)
paras(s, "hist22", M, 2.65, 5.3, [
    "**Le rail cède la place au pipeline.** 187 km de conduite principale de 36 pouces relient Khouribga à "
    "Jorf Lasfar.",
    "**Plus de séchage :** le minerai voyage humide, en pulpe. OCP annonce **≈ 3 millions de m³ d'eau** "
    "économisés par an, moins d'énergie et de poussières.",
    "**Octobre 2014 :** inauguration de la station terminale de Jorf Lasfar."], size=15, d0=500, step=200)
timeline(s, 2014)
credit(s, "train", "Train de phosphate de l'ONCF · " + credit_of("train"), y=7.0, w=12)
stamp(s, "KHOURIBGA → JORF LASFAR · 187 KM", y=5.55)

# ---------------------------------------------------------------------------------------------- 23 2025
s, i = new("Juillet 2025 : OCP Green Water met en service un pipeline d'environ 203 km qui amène l'eau de mer "
           "dessalée de Jorf Lasfar à Khouribga, jusqu'à 80 millions de m³ par an, d'abord pour la mine puis pour "
           "la ville.")
photo_slide(s, "jorf_port", PH / "jorf_port.jpg", k=1.06, fx=0.5, fy=0.5)
chrome(s, i, "IV  Un siècle d'histoire")
D.text(s, "hist_year", M, 0.95, 5, 1.6, "2025", size=110, color=WATER, font=LIGHT, spacing=0.9)
paras(s, "hist23", M, 2.65, 5.3, [
    "**Le flux s'inverse.** Un second pipeline de ≈ 203 km remonte l'**eau de mer dessalée** de Jorf Lasfar "
    "jusqu'à Khouribga.",
    "**Jusqu'à 80 millions de m³ par an**, d'abord pour la mine, puis pour l'eau potable de la ville.",
    "**Un siècle bouclé :** la mer, qui a fabriqué le phosphate, revient sur le plateau par la conduite."],
    size=15, d0=500, step=200, accent=WATER)
timeline(s, 2025)
credit(s, "jorf_port", "Port industriel de Jorf Lasfar · " + credit_of("jorf_port"), y=7.0, w=12)
stamp(s, "JORF LASFAR · JUILLET 2025", y=5.55, color=WATER)

# ====================================================================================== CHAPTER V
s, i = new("Chapitre V : la mine. À Khouribga, on n'exploite pas une galerie : on découvre le plateau lanière après "
           "lanière, puis on extrait chaque couche séparément.")
card(s, i, "V", "La mine", "Ici, pas de galerie : on découvre le plateau **lanière après lanière**, puis on "
     "extrait chaque couche séparément.", video=TRENCH_MP4, poster=TRENCH_POSTER,
     cred="Travelling dans une lanière : rendu 3D Blender (schématique)",
     where="EXPLOITATION À CIEL OUVERT · SIDI CHENNANE · MERAH EL AHRACH · BENI AMIR")

# ---------------------------------------------------------------------------------------------- 26 dragline
s, i = new("Les draglines décapent le recouvrement ; chaque couche phosphatée est ensuite extraite séparément, "
           "c'est le défruitage ; les stériles comblent la lanière précédente. Sites : Sidi Daoui, Merah El Ahrach, "
           "Sidi Chennane, Beni Amir (ouvert en 2015). Photo : dragline OCP à Benguerir, bassin des Gantour.")
photo_slide(s, "dragline", PH / "dragline.jpg", k=1.02, fx=0.75, fy=0.3)
chrome(s, i, "V  La mine")
title(s, "s26", "Une mine à ciel ouvert, exploitée en lanières", w=6.2, lines=2)
paras(s, "s26p", M, 2.4, 5.3, [
    "**Les draglines**, pelles géantes à godet traîné, décapent le recouvrement stérile qui surmonte le minerai.",
    "**Le défruitage :** bulldozers et pelles extraient chaque couche phosphatée séparément, sans la mélanger "
    "aux intercalaires stériles.",
    "**Le remblayage :** les stériles de la lanière suivante comblent celle qu'on vient d'exploiter.",
    "**Les sites :** Sidi Daoui, Merah El Ahrach, Sidi Chennane et Beni Amir, ouvert en 2015."],
    size=15, d0=500, step=180)
credit(s, "dragline", "Dragline OCP à Benguerir (bassin des Gantour, même méthode) · " + credit_of("dragline"), y=7.0,
       w=12)
stamp(s, "DRAGLINE 7500 · MÉTHODE EN LANIÈRES", y=6.25)

# ---------------------------------------------------------------------------------------------- 27 cycle
s, i = new("Le cycle sur le bloc 3D : 1, décapage du recouvrement ; 2, défruitage des couches en gradins ; "
           "3, remblayage de la lanière exploitée.", dur=1300)
chrome(s, i, "V  La mine")
HX, HY, HW = 4.6, 1.05, 8.6
HH = HW * 1600 / 2400
D.pic(s, "hero3d", "image", AS / "hero3d.png", HX, HY, HW)
title(s, "s27", "Le cycle d'une lanière", w=6)
STEPS = [("1", "Décapage", "La dragline retire le recouvrement stérile et le dépose dans la lanière voisine.",
          (0.415, 0.235)),
         ("2", "Défruitage", "Les couches phosphatées sont extraites une à une, gradin par gradin.", (0.60, 0.455)),
         ("3", "Remblayage", "Les stériles comblent la lanière exploitée ; le terrain peut être réhabilité.",
          (0.385, 0.40))]
for j, (n, t, d, (fx, fy)) in enumerate(STEPS):
    px, py = HX + fx * HW, HY + fy * HH
    D.box(s, f"cyc_dot{n}", "callout", px - 0.2, py - 0.2, 0.4, 0.4, kind="ellipse", fill=SAND, line=INK, lw=1.5)
    D.text(s, f"cyc_n{n}", px - 0.2, py - 0.2, 0.4, 0.4, n, band="callout", size=15, bold=True, color=INK, align="c",
           anchor="m")
    D.text(s, f"cyc_t{n}", M, 2.2 + j * 1.45, 4.0, 1.3, [[(f"{n}  ", {"color": SAND, "bold": True}), (t, {"bold": True})],
                                                       [(d, {"color": PAPER})]], size=16, spacing=1.02)
    for k_ in (f"cyc_dot{n}", f"cyc_n{n}"):
        D.anim(s, k_, 300 + j * 450, 300)
    D.anim(s, f"cyc_t{n}", 380 + j * 450, 500, "rise")
credit(s, "s27", "Bloc-diagramme : rendu 3D Blender, schématique")
s["loops"].append(("!!hero3d", "float", 6000, 0.008))

# ---------------------------------------------------------------------------------------------- 28 laverie
s, i = new("À la laverie de Merah El Ahrach, à environ 25 km au sud-est de Khouribga, le minerai est lavé et flotté "
           "pour augmenter sa teneur en BPL (phosphate tricalcique). La STEP de Khouribga fournit environ 30 % des "
           "besoins en eau de la laverie (Le Matin, 2019).", dur=1300)
chrome(s, i, "V  La mine")
title(s, "s28", "Enrichir avant d'expédier : la laverie", w=11.5)
paras(s, "s28p", M, 1.95, 12.1, [
    "**Pourquoi laver ?** Le minerai brut mêle grains phosphatés, argiles et carbonates. Lavage et flottation "
    "éliminent les fines et les stériles pour **augmenter la teneur en BPL** (phosphate tricalcique).",
    "**Merah El Ahrach**, à ≈ 25 km au sud-est de Khouribga, est la grande laverie du bassin ; l'eau épurée de la "
    "**STEP de Khouribga** couvre environ **30 %** de ses besoins."], size=16, d0=300, step=220)
FLOW = [("Mine", "extraction par couche"), ("Criblage", "débourbage, tri"), ("Lavage", "élimination des fines"),
        ("Flottation", "concentré riche"), ("Pulpe", "vers le pipeline")]
bw_, gap_ = 2.1, 0.4
for j, (t, d) in enumerate(FLOW):
    bx = M + j * (bw_ + gap_)
    D.box(s, f"flow{j}", "card", bx, 4.45, bw_, 1.35, kind="rrect", radius=0.08, fill="1C1B18", line=SAND if j in (2, 3)
          else LINE, lw=1.25)
    D.text(s, f"flow{j}_t", bx + 0.15, 4.6, bw_ - 0.3, 1.1, [[(f"{j + 1:02d}", {"color": SAND, "bold": True})],
                                                          [(t, {"bold": True})], [(d, {"color": MUTED})]],
           band="cardtext", size=14, spacing=1.0)
    D.anim(s, f"flow{j}", 700 + j * 230, 400, "wipe")
    D.anim(s, f"flow{j}_t", 800 + j * 230, 400, "rise")
    if j < len(FLOW) - 1:
        D.poly(s, f"flow_arr{j}", "callout", [(bx + bw_ + 0.06, 5.12), (bx + bw_ + gap_ - 0.06, 5.12)], line=SAND,
               lw=1.5, closed=False, arrow="triangle")
        D.anim(s, f"flow_arr{j}", 900 + j * 230, 250, "wipe")
credit(s, "s28", "Schéma simplifié · Sources : Le Matin (2012, 2019), étude d'impact BEI (2011)")

# ---------------------------------------------------------------------------------------------- 29 mine figures
s, i = new("La mine en chiffres : 28,2 Mt extraites à Khouribga en 2024, environ 79 % de la production minière "
           "d'OCP. Le plan annoncé en 2017 portait la capacité du site de 18 à 38 Mt par an à l'horizon 2025.")
photo_bleed(s, "shot_close", SHOT["close"], k=1.05, fx=0.8, fy=0.5, g_in=dict(scale=1.1, dy=0))
s["loops"].append(("!!photo_shot_close_bleed", "kenburns", 24000, 0.06))
scrim(s, "left", 0.94)
chrome(s, i, "V  La mine")
title(s, "s29", "Le premier site minier du groupe", w=6.4)
kpis(s, "mk", M, 1.95, [("28,2 Mt", "extraites à Khouribga en **2024**", SAND),
                        ("≈ 79 %", "de la production minière d'**OCP**", PAPER),
                        ("38 Mt/an", "capacité visée en 2025 (contre 18 Mt)", SAND),
                        ("≈ 30 %", "de l'eau de la laverie vient de la **STEP**", WATER)], cw=3.0, ch=1.6)
paras(s, "s29p", M, 5.3, 5.9, ["Ces volumes descendent par le pipeline vers la plateforme chimique de "
                               "Jorf Lasfar."], size=14, d0=1100, color=MUTED)
credit(s, "s29", "Sources : presse économique (2025) ; Medias24 (2017) ; Le Matin (2019) · Image : rendu 3D Blender",
       y=7.0, w=12)

# ====================================================================================== CHAPTER VI
s, i = new("Chapitre VI : le voyage du phosphate. Du plateau de Khouribga à l'océan, puis aux champs du monde entier.")
card(s, i, "VI", "Le voyage du phosphate", "Du plateau de Khouribga à l'Atlantique, puis **aux champs du monde "
     "entier**.", bg=PH / CREDITS[pick("iss_morocco", "train")]["file"], k=1.1, fx=0.7, fy=0.5,
     where="CÔTE ATLANTIQUE DU MAROC · VUE DE L'ISS (NASA)" if has("iss_morocco") else "KHOURIBGA → JORF LASFAR → MONDE")

# ---------------------------------------------------------------------------------------------- 31 slurry
CAM_P = Cam(-7.78, 33.0, 4.6, ax=8.4, ay=4.3)
s, i = new("Le slurry pipeline : 187 km de conduite principale, 36 pouces, plus des antennes vers les laveries "
           "(225 à 235 km au total selon les sources). Capacité annoncée d'environ 38 Mt par an. Le minerai "
           "descend en pulpe de Khouribga, vers 800 m d'altitude, jusqu'à la côte.", dur=1400)
chrome(s, i, "VI  Le voyage du phosphate")
draw_map(s, CAM_P, ["casablanca", "el_jadida", "jorf_lasfar", "settat", "khouribga"], slurry=1.0,
         lbl={"khouribga": (-0.55, 0.16, "l"), "jorf_lasfar": (-0.16, -0.05, "r"), "el_jadida": (-0.12, -0.32, "r"),
              "casablanca": (-0.12, -0.36, "r")})
s["actors"]["!!map_slurry"]["g_in"] = dict(collapse="start")
title(s, "s31", "Du minerai à la mer : 187 km de pipeline", w=6.7, lines=2)
bigline(s, "pipe", M, 2.35, 4.2, "187 km", "de conduite principale, 36 pouces", size=64, label_size=16, label_w=3.4)
paras(s, "s31p", M, 3.95, 3.3, [
    "**≈ 38 Mt/an** de capacité annoncée.",
    "**La gravité aide :** de ≈ 800 m d'altitude jusqu'au niveau de la mer.",
    "**Moins d'eau, moins d'énergie :** plus de séchage, l'équivalent de **10 555 trajets de train** par an "
    "évités (OCP)."], size=14, d0=900)
credit(s, "s31", "Tracés schématiques · Sources : Le Matin, Aujourd'hui le Maroc, Industries.ma (2014)")

# ---------------------------------------------------------------------------------------------- 32 Jorf Lasfar
jx, jy = CAM_P(*JORF)
s, i = new("Jorf Lasfar vu depuis la Station spatiale internationale (NASA, domaine public). La roche y est attaquée à "
           "l'acide sulfurique pour produire l'acide phosphorique, puis les engrais DAP, MAP, TSP et NPK. Le site est "
           "présenté comme le plus grand complexe d'engrais phosphatés au monde.", dur=1400)
x_, y_, w_, h_ = cover(PH / "iss_jorf.jpg", 1.08, 0.5, 0.45)
D.pic(s, "photo_iss_jorf_bleed", "photo", PH / "iss_jorf.jpg", x_, y_, w_, h_,
      g_in=dict(to=(jx - 0.3, jy - 0.3 * h_ / w_, 0.6, 0.6 * h_ / w_), alpha=0))
scrim(s, "left", 0.92)
chrome(s, i, "VI  Le voyage du phosphate")
title(s, "s32", "Jorf Lasfar : la roche devient engrais", w=6.0, lines=2)
paras(s, "s32p", M, 2.4, 5.2, [
    "**1 · Acide sulfurique.** Produit sur place à partir de soufre importé.",
    "**2 · Acide phosphorique.** La roche est attaquée à l'acide sulfurique ; le phosphogypse est le "
    "sous-produit principal.",
    "**3 · Engrais.** DAP, MAP, **TSP**, NPK : granulés, ensachés ou chargés en vrac au port.",
    "**Échelle :** présenté comme **le plus grand complexe d'engrais phosphatés au monde** ; grâce au « TSP Hub », "
    "la capacité de TSP dépasse 5 Mt (2025)."], size=15, d0=500, step=200)
credit(s, "iss", "Port de Jorf Lasfar vu de l'ISS, expédition 56 · NASA, domaine public", y=7.0, w=12)
s["loops"].append(("!!photo_iss_jorf_bleed", "drift", 16000, 0.01))
stamp(s, "JORF LASFAR · ≈ 33°07′ N  8°38′ O", y=6.25)

# ---------------------------------------------------------------------------------------------- 33 markets
s, i = new("OCP en 2024 : chiffre d'affaires de 96,99 milliards de dirhams (+6 %), résultat net part du groupe de "
           "20,47 milliards, 69 % des revenus issus des engrais. Les volumes de TSP exportés progressent de 48 %, "
           "avec le Brésil et l'Inde, qui achète du TSP pour la première fois.", dur=1300)
chrome(s, i, "VI  Le voyage du phosphate")
title(s, "s33", "Des champs du Brésil à ceux de l'Inde : un marché mondial", w=11.5)
kpis(s, "mkt", M, 1.95, [("97 Mds DH", "chiffre d'affaires **2024** (+6 %)", SAND),
                         ("20,5 Mds DH", "résultat net part du groupe", PAPER),
                         ("69 %", "des revenus viennent des **engrais**", SAND),
                         ("+48 %", "de volumes de **TSP** exportés", WATER)], cw=3.05, ch=1.0, cols=4, size=40)
paras(s, "s33p", M, 3.95, 12.1, [
    "**Le premier exportateur mondial de phosphates** sous toutes leurs formes : roche, acide et engrais.",
    "**Monter en valeur :** les ventes de roche brute reculent (-35 % en 2024) tandis que les engrais "
    "progressent (+10,8 %). Le TSP pèse désormais 21 % des exportations d'engrais.",
    "**Les marchés :** le Brésil et l'Inde, qui achète du TSP pour la première fois en 2024 ; l'Afrique, où OCP "
    "développe des formules adaptées aux sols."], size=15, d0=900, step=200)
credit(s, "s33", "Sources : résultats annuels OCP 2024 relayés par Hespress, TelQuel, Le Matin, Challenge (mars 2025)")

# ====================================================================================== CHAPTER VII
s, i = new("Chapitre VII : eau, énergie, territoire. Le phosphate a fait la ville ; l'eau et l'énergie décident de "
           "son avenir.")
card(s, i, "VII", "Eau, énergie, territoire", "Le phosphate a fait la ville. **L'eau et l'énergie** décident "
     "désormais de son avenir.", bg=PH / "jorf_port.jpg", k=1.12, fx=0.25, fy=0.6,
     where="KHOURIBGA · JORF LASFAR · 2025 →")

# ---------------------------------------------------------------------------------------------- 35 water
s, i = new("En sens inverse depuis juillet 2025 : environ 203 km de conduite amènent l'eau de mer dessalée de Jorf "
           "Lasfar à Khouribga, jusqu'à 80 millions de m³ par an, pour environ 5 milliards de dirhams. La STEP de "
           "Khouribga recycle les eaux usées de la ville pour la laverie.", dur=1400)
chrome(s, i, "VII  Eau, énergie, territoire")
draw_map(s, CAM_P, ["casablanca", "el_jadida", "jorf_lasfar", "settat", "khouribga"], slurry=1.0, water=1.0,
         lbl={"khouribga": (-0.55, 0.16, "l"), "jorf_lasfar": (-0.16, -0.05, "r"), "el_jadida": (-0.12, -0.32, "r"),
              "casablanca": (-0.12, -0.36, "r")})
s["actors"]["!!map_water"]["g_in"] = dict(collapse="start")
title(s, "s35", "En sens inverse : l'eau dessalée remonte vers la mine", w=6.7, lines=2)
bigline(s, "pipe", M, 2.35, 4.2, "203 km", "d'eau de mer dessalée, depuis 2025", size=64, label_size=16,
        label_w=3.4, color=WATER)
paras(s, "s35p", M, 3.95, 3.3, [
    "**Jusqu'à 80 Mm³ par an** : la mine d'abord, la ville ensuite.",
    "**≈ 5 milliards de DH** d'investissement (OCP Green Water).",
    "**Eaux usées recyclées :** la STEP de Khouribga alimente la laverie."], size=14, d0=900, accent=WATER)
D.text(s, "legend", 8.0, 6.3, 4.8, 0.4, [[("━  pulpe de phosphate   ", {"color": SAND, "bold": True}),
                                          ("━  eau dessalée", {"color": WATER, "bold": True})]], size=14)
D.anim(s, "legend", 1000, 400)
credit(s, "s35", "Tracés schématiques · Sources : Médias24, Le Matin, TelQuel (juillet 2025) ; Le Matin (2019)")

# ---------------------------------------------------------------------------------------------- 36 energy
s, i = new("Énergie : OCP vise 100 % d'électricité renouvelable en 2027 et la neutralité carbone en 2040, avec un "
           "programme d'investissement vert d'environ 13 milliards de dollars sur 2023–2027. Première phase "
           "d'autoproduction solaire à Ouled Fares, province de Khouribga, en décembre 2025.", dur=1300)
photo_bleed(s, "shot_trench", SHOT["trench"], k=1.05, fx=0.7, fy=0.5, g_in=dict(scale=1.1, dy=0))
s["loops"].append(("!!photo_shot_trench_bleed", "kenburns", 24000, 0.06))
scrim(s, "left", 0.95)
chrome(s, i, "VII  Eau, énergie, territoire")
title(s, "s36", "Une mine qui veut tourner au soleil", w=6.4, lines=2)
kpis(s, "en", M, 2.45, [("100 %", "d'électricité renouvelable visée en **2027**", SAND),
                        ("2040", "neutralité carbone visée", PAPER),
                        ("≈ 13 G$", "programme vert **2023–2027**", SAND),
                        ("202 MWc", "trois fermes solaires d'OCP Green Energy", SAND)], cw=3.0, ch=1.5)
paras(s, "s36p", M, 5.6, 5.9, ["**Décembre 2025 :** première phase d'autoproduction solaire à **Ouled Fares**, "
                               "dans la province de Khouribga."], size=14, d0=1100)
credit(s, "s36", "Sources : IFC ; Médias24 (déc. 2025) ; Challenge ; Le Desk · Image : rendu 3D Blender", y=7.0, w=12)

# ---------------------------------------------------------------------------------------------- 37 territory
s, i = new("Territoire : la Mine Verte doit transformer environ 300 hectares d'anciennes installations minières de "
           "Khouribga (logements, hôtels, parc environnemental, musée de la mine). OCP indique réhabiliter plus de "
           "17 000 hectares à Khouribga, Benguerir et Youssoufia, notamment avec des arganiers.")
photo_slide(s, "terril2", PH / "terril.jpg", k=1.18, fx=0.95, fy=0.4)
chrome(s, i, "VII  Eau, énergie, territoire")
title(s, "s37", "Après la mine : rendre la terre à la ville", w=6.2, lines=2)
paras(s, "s37p", M, 2.4, 5.3, [
    "**La Mine Verte.** ≈ 300 ha d'anciennes installations à reconvertir : logements, hôtels, parc environnemental "
    "et **musée de la mine**.",
    "**Réhabiliter les terres :** plus de 17 000 ha visés à Khouribga, Benguerir et Youssoufia : céréales, vergers, "
    "forêts et **arganiers**.",
    "**Une ville de 195 931 habitants** (2024) qui cherche à vivre au-delà de la mine."], size=15, d0=500, step=200)
credit(s, "terril2", "Ancien terril OCP, Khouribga · " + credit_of("terril") + " · Sources : Kardham, FNH, Euronews",
       y=7.0, w=12)
stamp(s, "KHOURIBGA · MINE VERTE", y=6.25)

# ---------------------------------------------------------------------------------------------- 38 1337
s, i = new("En 2018, OCP crée à Khouribga l'école de programmation 1337 : gratuite, ouverte sans condition de "
           "diplôme, membre du réseau international 42 depuis 2019, avec une pédagogie entre pairs, par projets.")
photo_slide(s, "school", PH / "school1337.jpg", k=1.05, fx=0.6, fy=0.5)
chrome(s, i, "VII  Eau, énergie, territoire")
title(s, "s38", "Khouribga se forme au numérique", w=6.0, lines=2)
bigline(s, "y1337", M, 2.35, 4.4, "1337", "école de code créée par OCP à Khouribga, 2018", size=88,
        label_size=17, label_w=4.6)
paras(s, "s38p", M, 4.55, 5.0, [
    "**Gratuite** et ouverte sans condition de diplôme.",
    "**Réseau 42** depuis 2019 : ni cours magistraux ni professeurs, on apprend **par projets, entre pairs**.",
    "**Une reconversion :** après le phosphate, les compétences."], size=15, d0=600, step=180)
credit(s, "school", "Salle de l'école 1337, Khouribga · " + credit_of("school1337"), y=7.0, w=12)

# ====================================================================================== EPILOGUE
s, i = new("Synthèse : six chiffres pour retenir le bassin.", dur=1200)
chrome(s, i, "Épilogue")
title(s, "s39", "Ouled Abdoun, en six chiffres")
kpis(s, "syn", M, 1.95, [("68 %", "des réserves **mondiales** sont au Maroc", SAND),
                         ("44 %", "des réserves marocaines dans ce bassin", SAND),
                         ("25 Ma", "d'océan empilés en couches", PAPER),
                         ("1921", "première mine, à **Boujniba**", PAPER),
                         ("187 km", "de pulpe vers la mer depuis 2014", SAND),
                         ("203 km", "d'eau dessalée vers la mine depuis 2025", WATER)], cw=4.05, ch=2.25, cols=3,
     size=58, label_size=15)

s, i = new("Sources et crédits photographiques (licences Creative Commons : attribution obligatoire).", dur=1000)
chrome(s, i, "Sources et crédits")
title(s, "s40", "Sources et crédits")
SRC = [
    "USGS, Mineral Commodity Summaries 2026, « Phosphate rock ».",
    "Wikipédia, « Oulad Abdoun Basin » ; HCP, RGPH 2024 (province de Khouribga).",
    "Minerals 11 (2021), « Phosphate rocks… Morocco » ; Lucas & Prévôt, OGST (1986).",
    "Gheerbrant et al., PNAS (2009) ; Geodiversitas (2005).",
    "Longrich et al., Cretaceous Research (2017) ; Longrich, Martill & Andres, PLOS Biology (2018).",
    "Engineering & Mining Journal ; Hespress, chronologie de l'OCP ; La Vie Éco.",
    "Le Matin, Aujourd'hui le Maroc, Industries.ma : slurry pipeline (2014), laveries (2012), STEP (2019).",
    "Médias24, TelQuel, Le Matin : pipeline d'eau dessalée (juillet 2025).",
    "Résultats OCP 2024 : Hespress, TelQuel, Le Matin, Challenge (2025).",
    "IFC ; Médias24 (2025) ; Challenge ; Le Desk : énergie et carbone.",
    "Kardham, FNH, Euronews : Mine Verte, réhabilitation ; Médias24, Hespress : école 1337.",
]
D.text(s, "src_list", M, 1.85, 6.0, 5.0, [[(t, {})] for t in SRC], size=11, color=PAPER, spacing=1.05,
       space_after=5)
PHOTOS = [k for k in ["terril", "gare", "train", "jorf_port", "mosa_tooth", "mosa_beaugei", TH, ZF, "thalassotitan",
                      "eritherium", "phosphatherium", "otodus", "dragline", "school1337", "iss_morocco"] if has(k)]
lines = [[("Photos (Wikimedia Commons) :", {"bold": True, "color": SAND})]]
for k in dict.fromkeys(PHOTOS):
    c = CREDITS[k]
    a = c["artist"].split("(")[0].strip()[:40].replace("SOUBEYRAND", "Soubeyrand")
    lines.append([(f"{c['title'].replace('File:', '')[:50]} — {a}, {c['license']}", {})])
lines.append([("ISS-56, Port of Jorf Lasfar — NASA, domaine public", {})])
lines.append([("Rendus 3D, survol et travelling : Blender (créés pour cette présentation)", {})])
D.text(s, "credit_list", 6.9, 1.85, 5.85, 5.0, lines, band="chrome", size=10, color=MUTED, spacing=1.05,
       space_after=3)
D.anim(s, "src_list", 200, 500)
D.anim(s, "credit_list", 400, 500)

# ======================================================================== explicit exits / interactions
assert len(D.scenes) == N, len(D.scenes)
SC = D.scenes


def scene_with(actor, without=None):
    return next(x for x in SC if actor in x["actors"] and (without is None or without not in x["actors"]))

for sc_ in SC:
    for n_, p_ in sc_["actors"].items():
        if n_.startswith("!!title_") and n_ != "!!title_card":
            p_.setdefault("g_in", dict(dy=0.25))
            p_.setdefault("g_out", dict(dy=-0.25))
# the 3D block on slide 10 collapses into the exploded strata of slide 11
scene_with("!!title_s10")["actors"]["!!hero3d"]["g_out"] = dict(to=(0.9, 2.2, 5.0, 5.0 * 1600 / 2400), alpha=0)
# the slurry map dives into the space photo of Jorf Lasfar
for n_, p_ in scene_with("!!map_slurry", "!!map_water")["actors"].items():
    if n_.startswith("!!map_"):
        p_["g_out"] = dict(zoom=((jx, jy), 3.0), alpha=0)

if __name__ == "__main__":
    out = Path(os.environ["DRY"]) / "dry3.pptx" if os.environ.get("DRY") else HERE / "Bassin_Ouled_Abdoun_Khouribga_v3.pptx"
    prs = D.build(out, title="Ouled Abdoun — le bassin phosphatier de Khouribga (documentaire)")
    print("saved", out.name, len(prs.slides), "slides,", len(D.reg), "actors")
