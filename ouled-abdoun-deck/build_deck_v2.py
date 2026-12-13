"""Ouled Abdoun / Khouribga — v2 : photo-led editorial deck, Morph on every slide, Blender 3D.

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
N = 20


# ------------------------------------------------------------------ helpers
def credit_of(key):
    c = CREDITS[key]
    a = c["artist"].split("(")[0].strip().rstrip(",") or "Wikimedia Commons"
    a = a.replace("Bertrand SOUBEYRAND", "Bertrand Soubeyrand")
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


# ======================================================================== SCENES
# 1 — opening : flyover video -----------------------------------------------------------------
s = D.scene(notes=(
    "Ouverture sur un survol 3D d'une mine à ciel ouvert en lanières, telle qu'on l'exploite à Khouribga. "
    "Annonce du plan : le gisement, son histoire, sa géologie et ses fossiles, l'exploitation, la valorisation."))
D.video(s, "video_flyover_bleed", "photo", AS_VIDEO, AS_POSTER, 0, 0, W, H)
scrim(s, "left", 0.9)
D.text(s, "brand", M, 2.35, 9, 1.35, "Ouled Abdoun", band="chrome", size=84, bold=True, color=PAPER, spacing=0.9)
D.box(s, "rule", "text", M, 3.85, 1.1, 0.05, fill=SAND)
D.text(s, "s1_sub", M, 4.05, 7.5, 0.6, "Le bassin phosphatier de Khouribga", size=28, color=PAPER)
D.text(s, "s1_meta", M, 4.75, 8, 0.4, [[("GÉOLOGIE  ·  HISTOIRE  ·  EXPLOITATION  ·  VALORISATION", {"spc": 200})]],
       size=14, color=SAND, bold=True)
credit(s, "s1", "Survol : rendu 3D Blender (schématique)")
D.anim(s, "rule", 300, 400, "wipe")
D.anim(s, "s1_sub", 450, 600)
D.anim(s, "s1_meta", 750, 600)

# 2 — Morocco & the world ----------------------------------------------------------------------
s = D.scene(notes=(
    "USGS, Mineral Commodity Summaries 2026 : réserves marocaines de 50 milliards de tonnes sur 73 dans le monde, "
    "soit environ 68 %. Production 2025 estimée à 36 Mt, deuxième derrière la Chine (110 Mt), sur 250 Mt."),
    dur=1200)
chrome(s, 2, "01  Le gisement")
title(s, "s2", "Plus des deux tiers des réserves mondiales de phosphate sont au Maroc", lines=2, w=9.5)
bigline(s, "res", M, 2.55, 5.2, "50 Gt", "de réserves au Maroc, sur 73 Gt dans le monde", size=110)
BX0, BW = 6.4, 6.33
D.text(s, "bar_lbl_ma", BX0, 2.75, 4, 0.4, [[("Maroc ", {"bold": True}), ("68 %", {"color": SAND, "bold": True})]],
       size=18)
D.text(s, "bar_lbl_rw", BX0 + BW * 50 / 73 + 0.1, 2.75, 2.2, 0.4, "Reste du monde", size=16, color=MUTED)
D.box(s, "bar_ma", "card", BX0, 3.25, BW * 50 / 73, 0.5, fill=SAND, g_in=dict(w=0.02, dy=0, alpha=0))
D.box(s, "bar_rw", "card", BX0 + BW * 50 / 73 + 0.04, 3.25, BW * 23 / 73 - 0.04, 0.5, fill=LINE,
      g_in=dict(dx=2.0, dy=0))
D.box(s, "hair2", "text", BX0, 4.35, BW, 0.015, fill=LINE)
bigline(s, "prod", BX0, 4.6, 6.3, "36 Mt", "extraites en 2025 : 2ᵉ producteur mondial, après la Chine (110 Mt)",
        size=60, color=PAPER, label_size=16)
credit(s, "s2", "Source : USGS, Mineral Commodity Summaries 2026 (réserves 2025, production 2025 estimée)")
for k, d in (("res_lbl", 500), ("prod_num", 700), ("prod_lbl", 800), ("hair2", 600)):
    D.anim(s, k, d, 450, "wipe" if k == "hair2" else "fade")

# 3 — Ouled Abdoun share ------------------------------------------------------------------------
s = D.scene(notes=(
    "Le bassin des Ouled Abdoun, aussi appelé bassin de Khouribga, est le plus grand et le plus septentrional "
    "des quatre grands bassins marocains : Ouled Abdoun, Gantour, Meskala, Oued Eddahab. Il représente 44 % "
    "des réserves marocaines, au moins 26,8 milliards de tonnes selon une estimation OCP de 1989."), dur=1200)
chrome(s, 3, "01  Le gisement")
title(s, "s3", "Le bassin des Ouled Abdoun concentre 44 % des réserves marocaines", lines=2, w=9.5)
OA = 12.13 * 0.44
D.box(s, "bar_oa", "card", M, 3.25, OA, 0.5, fill=SAND, g_in=dict(w=0.02, dy=0, alpha=0))
D.box(s, "bar_ma", "card", M + OA + 0.04, 3.25, 12.13 - OA - 0.04, 0.5, fill=SAND_D)
D.text(s, "bar_lbl_oa", M, 2.75, 5, 0.4, [[("Ouled Abdoun ", {"bold": True}), ("44 %", {"color": SAND, "bold": True})]],
       size=18)
D.text(s, "bar_lbl_ma", M + OA + 0.14, 2.75, 6.5, 0.4,
       [[("Gantour, Meskala, Oued Eddahab ", {"bold": True}), ("56 %", {"color": MUTED, "bold": True})]], size=18)
bigline(s, "oa", M, 4.2, 6.0, "≥ 26,8 Gt", "dans le seul bassin des Ouled Abdoun", size=80,
        label_size=18)
body(s, "s3_body", 7.2, 4.45, 5.5, 2.0, [
    [("Le plus grand ", {"bold": True}), ("et le plus septentrional des quatre bassins marocains.", {})],
    [("Aussi appelé ", {}), ("bassin de Khouribga", {"bold": True}), (".", {})]],
    size=18)
credit(s, "s3", "Source : estimation OCP (1989), citée par Wikipédia, « Oulad Abdoun Basin » ; part de 44 % des réserves marocaines")
D.anim(s, "s3_body", 600, 500)

# 4 — map : central Morocco --------------------------------------------------------------------
CAM_W = Cam(-7.75, 32.55, 2.55, ax=8.3, ay=4.25)
s = D.scene(notes=(
    "Khouribga est à une centaine de kilomètres au sud-est de Casablanca, sur le plateau des phosphates, "
    "à environ 800 m d'altitude. Plus au sud, le bassin des Gantour (Benguerir, Youssoufia)."), dur=1400)
chrome(s, 4, "01  Le gisement")
draw_map(s, CAM_W, ["casablanca", "rabat", "el_jadida", "jorf_lasfar", "safi", "settat", "khouribga",
                    "beni_mellal", "benguerir", "youssoufia", "marrakech"], basins=("oa", "gt"),
         lbl={"khouribga": (0.2, -0.48, "l"), "jorf_lasfar": (-0.18, -0.05, "r"), "el_jadida": (-0.14, -0.3, "r"),
              "safi": (-0.14, -0.2, "r"), "casablanca": (-0.12, -0.36, "r"), "rabat": (-0.12, -0.3, "r")})
title(s, "s4", "Sur le plateau des phosphates, à 100 km de Casablanca", w=6.7, lines=2)
body(s, "s4_body", M, 2.55, 3.6, 3.2, [
    [("Khouribga", {"bold": True, "color": SAND}), (" : province de la région Béni Mellal-Khénifra, ≈ 800 m d'altitude.", {})],
    [("Gantour", {"bold": True, "color": SAND_D}), (" : le bassin voisin, autour de Benguerir et Youssoufia.", {})]],
    size=17)
D.text(s, "map_tag_oa", *CAM_W(-6.55, 33.25), 1.9, 0.4, "Ouled Abdoun", size=16, bold=True, color=SAND)
D.text(s, "map_tag_gt", *CAM_W(-8.6, 31.98), 2.0, 0.4, "Gantour", size=16, bold=True, color=SAND_D)
credit(s, "s4", "Carte schématique : contours des bassins approximatifs")
D.anim(s, "s4_body", 600, 500)

# 5 — zoom on the basin ------------------------------------------------------------------------
CAM_Z = Cam(-6.86, 32.80, 6.4, ax=8.0, ay=4.2)
s = D.scene(notes=(
    "Le gisement s'étend sur environ 100 km sur 45, soit près de 4 500 km², entre Khouribga, Boujniba et "
    "Oued Zem. Image : vue satellite de Khouribga (domaine public)."), dur=1400)
chrome(s, 5, "01  Le gisement")
draw_map(s, CAM_Z, ["khouribga", "oued_zem", "boujniba", "beni_mellal"], basins=("oa",),
         lbl={"khouribga": (-0.16, -0.5, "r"), "boujniba": (0.1, -0.38, "l")})
title(s, "s5", "100 km sur 45 : près de 4 500 km² de phosphate", w=6.2, lines=2)
bigline(s, "area", M, 2.6, 4.0, "4 500", "km² de gisement, du nord-ouest de Khouribga jusqu'à Oued Zem", size=80,
        label_size=17, label_w=3.4)
sx, sy = CAM_Z(-6.86, 32.80)
km25 = 25 / (111.3 * KX) * KX * CAM_Z.k
D.box(s, "scalebar", "text", 8.9, 6.55, km25, 0.05, fill=PAPER)
D.text(s, "scalebar_t", 8.9 + km25 + 0.12, 6.42, 1.2, 0.3, "25 km", size=14, color=PAPER)
D.anim(s, "scalebar", 900, 300, "wipe")
D.anim(s, "scalebar_t", 1100, 300)
D.text(s, "map_tag_oa", *CAM_Z(-6.40, 33.12), 1.9, 0.4, "Ouled Abdoun", size=16, bold=True, color=SAND)
credit(s, "s5", "Carte schématique : contour du bassin approximatif (100 × 45 km)")

# 6 — history 1920–1921 (photo) ----------------------------------------------------------------
TL = {1920: 1.0, 1921: 2.1, 2014: 8.6, 2025: 11.9}
TLY = 6.35


def timeline(sc, active, shown):
    D.box(sc, "tl_track", "text", M, TLY, W - 2 * M, 0.02, fill=MUTED, fill_alpha=0.6)
    for yr, x in TL.items():
        on = yr in shown
        D.box(sc, f"tl_tick_{yr}", "text", x - 0.05, TLY - 0.04, 0.1, 0.1, kind="ellipse",
              fill=SAND if yr == active else PAPER, alpha=1 if on else 0)
        D.text(sc, f"tl_yr_{yr}", x - 0.5, TLY + 0.14, 1.0, 0.35, str(yr), size=14, bold=yr == active,
               color=SAND if yr == active else MUTED, align="c", alpha=1 if on else 0)
    ax = TL[active]
    D.box(sc, "tl_marker", "callout", ax - 0.16, TLY - 0.15, 0.32, 0.32, kind="ellipse", fill=None, line=SAND, lw=2)


s = D.scene(notes=(
    "Histoire. L'Office chérifien des phosphates est créé par dahir en 1920. Le 1er mars 1921, la mine de "
    "Boujniba ouvre près de Khouribga ; en juillet 1921, les premières cargaisons partent par train jusqu'au "
    "port de Casablanca. Sur la photo : un ancien terril et des installations OCP à Khouribga."), dur=1300)
photo_bleed(s, "terril", PH / "terril.jpg", k=1.06, fx=0.55, fy=0.6, g_in=dict(scale=1.12, dy=0))
scrim(s, "left", 0.93)
chrome(s, 6, "02  Un siècle d'exploitation")
D.text(s, "hist_year", M, 1.0, 6, 1.6, "1921", size=120, color=SAND, font=LIGHT, spacing=0.9)
body(s, "hist_s6", M, 2.85, 5.2, 2.8, [
    [("1920", {"bold": True, "color": SAND}), ("  Dahir créant l'Office chérifien des phosphates (OCP).", {})],
    [("1er mars 1921", {"bold": True, "color": SAND}), ("  Ouverture de la mine de Boujniba, près de Khouribga.", {})],
    [("Juillet 1921", {"bold": True, "color": SAND}), ("  Premières exportations, par train jusqu'au port de Casablanca.", {})]],
    size=18, gap=10)
timeline(s, 1921, {1920, 1921})
credit(s, "terril", "Ancien terril et installations OCP, Khouribga · " + credit_of("terril"), y=7.0, w=12)
D.anim(s, "hist_s6", 500, 600)
s["loops"].append(("!!photo_terril_bleed", "drift", 14000, 0.012))

# 7 — history 2014 : the train gives way to the pipeline ----------------------------------------
s = D.scene(notes=(
    "Pendant des décennies, le minerai voyage par train. En 2014, OCP met en service un pipeline de transport "
    "de pulpe (slurry) : 187 km de conduite principale de 36 pouces jusqu'à Jorf Lasfar ; la station terminale "
    "est inaugurée en octobre 2014."), dur=1300)
photo_bleed(s, "train", PH / "train.jpg", k=1.06, fx=0.6, fy=0.5, g_in=dict(scale=0.96, dy=0),
            g_out=dict(scale=1.1, dy=0))
scrim(s, "left", 0.93)
chrome(s, 7, "02  Un siècle d'exploitation")
D.text(s, "hist_year", M, 1.0, 6, 1.6, "2014", size=120, color=SAND, font=LIGHT, spacing=0.9)
body(s, "hist_s7", M, 2.85, 5.0, 2.8, [
    "Pendant près d'un siècle, le phosphate quitte Khouribga par le rail.",
    [("En 2014, un pipeline de 187 km ", {"bold": True}), ("transporte le minerai en pulpe jusqu'à Jorf Lasfar ; "
                                                          "sa station terminale est inaugurée en octobre.", {})]],
    size=18, gap=10)
timeline(s, 2014, {1920, 1921, 2014})
credit(s, "train", "Train de phosphate de l'ONCF · " + credit_of("train"), y=7.0, w=12)
D.anim(s, "hist_s7", 500, 600)
s["loops"].append(("!!photo_train_bleed", "drift", 14000, 0.012))

# 8 — history 2025 : water comes back -----------------------------------------------------------
s = D.scene(notes=(
    "Juillet 2025 : OCP Green Water met en service un pipeline d'environ 203 km qui amène de l'eau de mer "
    "dessalée de Jorf Lasfar à Khouribga, jusqu'à 80 millions de m³ par an, d'abord pour la mine puis pour "
    "la ville. Photo : le port industriel de Jorf Lasfar."), dur=1300)
photo_bleed(s, "jorf_port", PH / "jorf_port.jpg", k=1.06, fx=0.5, fy=0.5, g_in=dict(scale=0.96, dy=0))
scrim(s, "left", 0.93)
chrome(s, 8, "02  Un siècle d'exploitation")
D.text(s, "hist_year", M, 1.0, 6, 1.6, "2025", size=120, color=WATER, font=LIGHT, spacing=0.9)
body(s, "hist_s8", M, 2.85, 5.0, 2.8, [
    [("Le flux s'inverse : ", {"bold": True}), ("un second pipeline de 203 km amène l'eau de mer dessalée "
                                                 "de Jorf Lasfar à Khouribga.", {})],
    [("Jusqu'à 80 millions de m³ par an", {"bold": True, "color": WATER}), (", d'abord pour la mine, puis pour la ville.", {})]],
    size=18, gap=10)
timeline(s, 2025, {1920, 1921, 2014, 2025})
credit(s, "jorf_port", "Port industriel de Jorf Lasfar · " + credit_of("jorf_port"), y=7.0, w=12)
D.anim(s, "hist_s8", 500, 600)
s["loops"].append(("!!photo_jorf_port_bleed", "drift", 14000, 0.012))

# 9 — geology : Blender block ----------------------------------------------------------------------
s = D.scene(notes=(
    "Géologie. Du Maastrichtien (vers 72 Ma) à l'Yprésien (vers 48 Ma), environ 25 millions d'années de "
    "sédimentation marine : phosphates, marnes, calcaires et silex alternent. Des corps stériles, appelés "
    "« dérangements » par les mineurs, interrompent localement les couches et compliquent l'extraction."), dur=1300)
chrome(s, 9, "03  Géologie")
D.pic(s, "hero3d", "image", AS / "hero3d.png", 5.2, 1.15, 8.1, g_in=dict(scale=0.85, dy=0.8))
title(s, "s9", "25 millions d'années de mer, en couches", w=5.0, lines=2)
body(s, "s9_body", M, 2.65, 4.6, 3.6, [
    [("Du Maastrichtien à l'Yprésien", {"bold": True, "color": SAND}), (" (≈ 72 → 48 Ma).", {})],
    "Phosphates, marnes, calcaires et silex alternent sous un recouvrement stérile.",
    [("Des « dérangements »", {"bold": True}), (" stériles interrompent localement les couches et compliquent "
                                                 "l'extraction.", {})]], size=18, gap=10)
credit(s, "s9", "Bloc-diagramme : rendu 3D Blender, schématique (couleurs et épaisseurs indicatives)")
D.anim(s, "s9_body", 500, 600)
s["loops"].append(("!!hero3d", "float", 6000, 0.01))

# 10 — exploded strata (Blender layers) -------------------------------------------------------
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


s = D.scene(notes=(
    "Vue éclatée de la série. Quatre étages phosphatés principaux : Maastrichtien, Danien, Thanétien et "
    "Yprésien. Le lit osseux de la couche IIa, à Sidi Chennane, a livré Eritherium."), dur=1300)
chrome(s, 10, "03  Géologie")
title(s, "s10", "Vue éclatée : quatre étages phosphatés", w=11)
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
    D.anim(s, f"lbl_{k}", 320 + j * 110, 350)
credit(s, "s10", "Couches : rendus 3D Blender, schématiques · âges indicatifs")


# 11 — Cretaceous fossils emerge from layer l1 ------------------------------------------------
def fossil(sc, key, img, x, y, w, h, name, age, desc, cred, src_pt, src_layer_w=0.6):
    sx, sy = src_pt
    tiny = (sx - src_layer_w / 2, sy - 0.2, src_layer_w, 0.4)
    D.pic(sc, f"foss_{key}", "image", PH / img, x, y, w, h, crop=w / h, line=LINE, lw=0.75, shadow=True,
          g_in=dict(to=tiny, alpha=0), g_out=dict(to=tiny, alpha=0))
    D.text(sc, f"foss_{key}_t", x, y + h + 0.1, w, 0.9,
           [[(name, {"bold": True})], [(age, {"color": SAND, "bold": True}), (f"  ·  {desc}", {"color": MUTED})]],
           size=15, spacing=1.0)
    D.text(sc, f"credit_foss_{key}", x, y + h + 1.12, w, 0.3, cred, band="chrome", size=9, color=MUTED)


s = D.scene(notes=(
    "La limite Crétacé–Paléogène, il y a 66 millions d'années, traverse la série. Au Maastrichtien, les "
    "phosphates de Khouribga livrent des mosasaures en abondance, surtout des dents : au moins quinze espèces, "
    "l'un des sites à mosasaures les plus riches au monde. On y trouve aussi des plésiosaures (Zarafasaura) et de "
    "rares dinosaures."), dur=1300)
chrome(s, 11, "03  Géologie · Fossiles")
title(s, "s11", "Fin du Crétacé : le royaume des mosasaures")
pos = strata(s, 0.45, 2.3, 3.0, gap=0.22, focus={"l1"}, dim=0.25)
D.text(s, "kpg_lbl", 0.45, 6.25, 3.3, 0.6, [[("≥ 15 espèces", {"bold": True, "color": SAND})],
                                           [("de mosasaures au Maastrichtien", {})]], size=15, spacing=1.0)
src = pos["l1"]["centre"]
fossil(s, "mosa_tooth", "mosa_tooth.jpg", 4.2, 1.85, 2.75, 2.75, "Dent de mosasaure", "Maastrichtien",
       "Khouribga", credit_of("mosa_tooth"), src)
fossil(s, "mosa_beaugei", "mosa_beaugei.jpg", 7.15, 1.85, 2.75, 2.75, "Mosasaurus beaugei", "≈ 67 Ma",
       "spécimens de Khouribga", credit_of("mosa_beaugei"), src)
for key_, f_, nm_, age_, d_ in [
        ("hainosaurus", "hainosaurus.png", "Hainosaurus", "reconstitution", "mosasaure géant des Ouled Abdoun"),
        ("zarafasaura", "zarafasaura.jpg", "Zarafasaura oceanis", "Maastrichtien", "plésiosaure de Khouribga"),
        ("chenanisaurus", "chenanisaurus.jpg", "Chenanisaurus", "Maastrichtien", "dinosaure abélisauridé, Sidi Chennane")]:
    if (PH / f_).exists() and key_ in CREDITS:
        THIRD = key_
        fossil(s, "haino", f_, 10.1, 1.85, 2.65, 2.75, nm_, age_, d_, credit_of(key_), src)
        break
D.anim(s, "kpg_lbl", 700, 500)

# 12 — Paleogene fossils emerge from layer l3/l4 --------------------------------------------------
s = D.scene(notes=(
    "Après la crise, les mammifères. Eritherium azzouzorum, environ 60 millions d'années, de la couche IIa de "
    "Sidi Chennane : le plus ancien parent connu des éléphants, de la taille d'un chat (Gheerbrant, PNAS 2009). "
    "Phosphatherium, du tout début de l'Yprésien. Et partout, des dents de requins comme Otodus obliquus."),
    dur=1300)
chrome(s, 12, "03  Géologie · Fossiles")
title(s, "s12", "Après la crise : les premiers parents des éléphants")
pos = strata(s, 0.45, 2.3, 3.0, gap=0.22, focus={"l3", "l4"}, dim=0.25)
D.text(s, "kpg_lbl", 0.45, 6.25, 3.3, 0.6, [[("Plus anciens oiseaux", {"bold": True, "color": SAND})],
                                           [("et proboscidiens d'Afrique", {})]], size=15, spacing=1.0)
s3c, s4c = pos["l3"]["centre"], pos["l4"]["centre"]
fossil(s, "eri", "eritherium.jpg", 4.2, 1.85, 2.75, 2.75, "Eritherium azzouzorum", "≈ 60 Ma",
       "plus ancien proboscidien connu", credit_of("eritherium"), s3c)
fossil(s, "phos", "phosphatherium.jpg", 7.15, 1.85, 2.75, 2.75, "Phosphatherium", "≈ 56 Ma",
       "crâne, Yprésien basal", credit_of("phosphatherium"), s4c)
fossil(s, "otodus", "otodus.jpg", 10.1, 1.85, 2.65, 2.75, "Otodus obliquus", "Yprésien",
       "dents de requin, Khouribga", credit_of("otodus"), s4c)
D.anim(s, "kpg_lbl", 700, 500)

# 13 — mining : dragline photo ---------------------------------------------------------------------
s = D.scene(notes=(
    "Exploitation à ciel ouvert, en lanières. Les draglines décapent le recouvrement ; chaque couche phosphatée "
    "est ensuite extraite séparément (le défruitage) ; les stériles de la lanière suivante remblaient la "
    "précédente. Sites du bassin : Sidi Daoui, Merah El Ahrach, Sidi Chennane, Beni Amir (ouvert en 2015). "
    "La photo montre une dragline OCP à Benguerir, bassin des Gantour : même méthode."), dur=1300)
photo_bleed(s, "dragline", PH / "dragline.jpg", k=1.02, fx=0.75, fy=0.3, g_in=dict(scale=1.15, dy=0))
scrim(s, "left", 0.93)
chrome(s, 13, "04  Exploitation")
title(s, "s13", "Une mine à ciel ouvert, exploitée en lanières", w=6.2, lines=2)
body(s, "s13_body", M, 2.65, 5.0, 3.6, [
    [("Les draglines", {"bold": True, "color": SAND}), (" décapent des dizaines de mètres de recouvrement.", {})],
    [("Chaque couche", {"bold": True, "color": SAND}), (" phosphatée est extraite séparément : le défruitage.", {})],
    [("Les sites", {"bold": True, "color": SAND}), (" : Sidi Daoui, Merah El Ahrach, Sidi Chennane, Beni Amir (2015).", {})]],
    size=18, gap=10)
credit(s, "dragline", "Dragline OCP à Benguerir (bassin des Gantour, même méthode) · " + credit_of("dragline"), y=7.0,
       w=12)
D.anim(s, "s13_body", 500, 600)
s["loops"].append(("!!photo_dragline_bleed", "drift", 14000, 0.012))

# 14 — mining cycle on the 3D block ---------------------------------------------------------------
s = D.scene(notes=(
    "Le cycle sur le bloc 3D : 1, la dragline décape le recouvrement ; 2, les couches phosphatées sont extraites "
    "en gradins au fond de la lanière ; 3, les stériles remblaient la lanière exploitée."), dur=1300)
chrome(s, 14, "04  Exploitation")
HX, HY, HW = 4.6, 1.05, 8.6
HH = HW * 1600 / 2400
D.pic(s, "hero3d", "image", AS / "hero3d.png", HX, HY, HW)
title(s, "s14", "Le cycle d'une lanière", w=6)
STEPS = [("1", "Décapage", "la dragline retire le recouvrement stérile", (0.415, 0.235)),
         ("2", "Défruitage", "extraction des couches, gradin par gradin", (0.60, 0.455)),
         ("3", "Remblayage", "les stériles comblent la lanière exploitée", (0.385, 0.40))]
for j, (n, t, d, (fx, fy)) in enumerate(STEPS):
    px, py = HX + fx * HW, HY + fy * HH
    D.box(s, f"cyc_dot{n}", "callout", px - 0.2, py - 0.2, 0.4, 0.4, kind="ellipse", fill=SAND, line=INK, lw=1.5)
    D.text(s, f"cyc_n{n}", px - 0.2, py - 0.2, 0.4, 0.4, n, band="callout", size=15, bold=True, color=INK, align="c",
           anchor="m")
    D.text(s, f"cyc_t{n}", M, 2.3 + j * 1.25, 3.8, 1.1, [[(f"{n}  ", {"color": SAND, "bold": True}), (t, {"bold": True})],
                                                       [(d, {"color": MUTED})]], size=18, spacing=1.0)
    for k_ in (f"cyc_dot{n}", f"cyc_n{n}"):
        D.anim(s, k_, 300 + j * 350, 300)
    D.anim(s, f"cyc_t{n}", 380 + j * 350, 400)
credit(s, "s14", "Bloc-diagramme : rendu 3D Blender, schématique")
s["loops"].append(("!!hero3d", "float", 6000, 0.008))

# 15 — slurry pipeline map -----------------------------------------------------------------------
CAM_P = Cam(-7.78, 33.0, 4.6, ax=8.4, ay=4.3)
s = D.scene(notes=(
    "Le slurry pipeline : 187 km de conduite principale, 36 pouces de diamètre, plus des antennes vers les "
    "laveries. Le minerai lavé descend en pulpe de Khouribga, vers 800 m d'altitude, jusqu'à la côte."), dur=1400)
chrome(s, 15, "05  Valorisation")
draw_map(s, CAM_P, ["casablanca", "el_jadida", "jorf_lasfar", "settat", "khouribga"], slurry=1.0,
         lbl={"khouribga": (-0.55, 0.16, "l"), "jorf_lasfar": (-0.16, -0.05, "r"), "el_jadida": (-0.12, -0.32, "r"),
              "casablanca": (-0.12, -0.36, "r")})
s["actors"]["!!map_slurry"]["g_in"] = dict(collapse="start")
title(s, "s15", "Du minerai à la mer : 187 km de pipeline", w=6.0, lines=2)
bigline(s, "pipe", M, 2.65, 4.2, "187 km", "de conduite principale, mise en service en 2014", size=72,
        label_size=17, label_w=3.4)
body(s, "s15_body", M, 4.75, 3.2, 1.6, ["Le minerai lavé voyage mélangé à l'eau, en pulpe, de Khouribga (≈ 800 m) à Jorf Lasfar."],
     size=16, color=MUTED)
credit(s, "s15", "Tracés schématiques")
D.anim(s, "s15_body", 900, 500)

# 16 — water pipeline : opposite flow ----------------------------------------------------------
s = D.scene(notes=(
    "En sens inverse depuis 2025 : environ 203 km de conduite amènent l'eau de mer dessalée de Jorf Lasfar "
    "à Khouribga, jusqu'à 80 millions de m³ par an. Investissement annoncé : environ 5 milliards de dirhams."),
    dur=1400)
chrome(s, 16, "05  Valorisation")
draw_map(s, CAM_P, ["casablanca", "el_jadida", "jorf_lasfar", "settat", "khouribga"], slurry=1.0, water=1.0,
         lbl={"khouribga": (-0.55, 0.16, "l"), "jorf_lasfar": (-0.16, -0.05, "r"), "el_jadida": (-0.12, -0.32, "r"),
              "casablanca": (-0.12, -0.36, "r")})
s["actors"]["!!map_water"]["g_in"] = dict(collapse="start")
title(s, "s16", "En sens inverse : l'eau dessalée remonte vers la mine", w=6.7, lines=2)
bigline(s, "pipe", M, 2.65, 4.2, "203 km", "d'eau de mer dessalée vers Khouribga, depuis 2025", size=72,
        label_size=17, label_w=3.4, color=WATER)
body(s, "s15_body", M, 4.75, 3.6, 1.6, [[("Jusqu'à 80 Mm³ par an", {"bold": True, "color": WATER}),
                                          (" : la mine d'abord, la ville ensuite.", {})]], size=16, color=MUTED)
D.text(s, "legend", 8.0, 6.3, 4.8, 0.4, [[("━  pulpe de phosphate   ", {"color": SAND, "bold": True}),
                                          ("━  eau dessalée", {"color": WATER, "bold": True})]], size=14)
credit(s, "s16", "Tracés schématiques · Sources : presse marocaine (Médias24, Le Matin), juillet 2025")
D.anim(s, "legend", 1000, 400)

# 17 — Jorf Lasfar from space : photo grows out of the map point ------------------------------
jx, jy = CAM_P(*JORF)
s = D.scene(notes=(
    "Jorf Lasfar vu depuis la Station spatiale internationale (NASA, domaine public). Le minerai y est "
    "transformé en acide phosphorique puis en engrais, et exporté par le port."), dur=1400)
x_, y_, w_, h_ = cover(PH / "iss_jorf.jpg", 1.08, 0.5, 0.45)
D.pic(s, "photo_iss_jorf_bleed", "photo", PH / "iss_jorf.jpg", x_, y_, w_, h_,
      g_in=dict(to=(jx - 0.3, jy - 0.3 * h_ / w_, 0.6, 0.6 * h_ / w_), alpha=0))
scrim(s, "left", 0.9)
chrome(s, 17, "05  Valorisation")
title(s, "s17", "Jorf Lasfar : la roche devient engrais", w=6.0, lines=2)
body(s, "s17_body", M, 2.65, 4.8, 3.2, [
    [("Acide phosphorique", {"bold": True, "color": SAND}), (" : la roche est attaquée à l'acide sulfurique.", {})],
    [("Engrais", {"bold": True, "color": SAND}), (" : DAP, MAP, TSP, exportés depuis le port.", {})],
    [("Terminal du pipeline", {"bold": True, "color": SAND}), (" inauguré en octobre 2014.", {})]], size=18, gap=10)
credit(s, "iss", "Port de Jorf Lasfar vu de l'ISS, expédition 56 · NASA, domaine public", y=7.0, w=12)
D.anim(s, "s17_body", 600, 600)
s["loops"].append(("!!photo_iss_jorf_bleed", "drift", 16000, 0.01))

# 18 — Khouribga tomorrow : 1337 ---------------------------------------------------------------------
s = D.scene(notes=(
    "La ville se diversifie. En 2018, OCP crée à Khouribga l'école de programmation 1337 : gratuite, ouverte "
    "sans condition de diplôme, membre du réseau international 42 depuis 2019."), dur=1300)
photo_bleed(s, "school", PH / "school1337.jpg", k=1.05, fx=0.6, fy=0.5, g_in=dict(scale=1.12, dy=0))
scrim(s, "left", 0.93)
chrome(s, 18, "06  Et demain")
title(s, "s18", "Khouribga se forme au numérique", w=6.0, lines=2)
bigline(s, "y1337", M, 2.35, 4.4, "1337", "école de code créée par OCP à Khouribga en 2018", size=96,
        label_size=18, label_w=4.4)
body(s, "s18_body", M, 4.85, 4.6, 1.6, [
    "Gratuite et ouverte sans condition de diplôme.",
    "Membre du réseau international 42 depuis 2019."], size=17, gap=8, color=PAPER)
credit(s, "school", "Salle de l'école 1337, Khouribga · " + credit_of("school1337"), y=7.0, w=12)
D.anim(s, "s18_body", 600, 500)
s["loops"].append(("!!photo_school_bleed", "drift", 14000, 0.012))

# 19 — synthesis ---------------------------------------------------------------------------------------
s = D.scene(notes="Synthèse en trois chiffres, un par partie.", dur=1200)
chrome(s, 19, "Synthèse")
D.pic(s, "hero3d", "image", AS / "hero3d.png", 7.4, 2.2, 5.6, g_in=dict(scale=0.8, dy=0.5))
title(s, "s19", "Ouled Abdoun, en trois chiffres")
for j, (num, lbl, col) in enumerate([("44 %", "des réserves du Maroc, premier détenteur mondial", SAND),
                                     ("25 Ma", "d'histoire marine, de la fin du Crétacé à l'Éocène", PAPER),
                                     ("187 km", "de pipeline : la mine reliée à la mer depuis 2014", SAND)]):
    y0 = 2.1 + j * 1.55
    D.text(s, f"syn{j}_n", M, y0, 2.9, 1.0, num, size=54, color=col, font=LIGHT)
    D.text(s, f"syn{j}_l", M + 3.0, y0 + 0.22, 3.8, 0.9, lbl, size=18, color=PAPER, spacing=1.0)
    D.box(s, f"syn{j}_rule", "text", M, y0 + 1.25, 6.4, 0.015, fill=LINE)
    for k_ in (f"syn{j}_n", f"syn{j}_l"):
        D.anim(s, k_, 200 + j * 250, 450)
    D.anim(s, f"syn{j}_rule", 260 + j * 250, 400, "wipe")
s["loops"].append(("!!hero3d", "float", 6000, 0.01))

# 20 — sources & credits ------------------------------------------------------------------------------
s = D.scene(notes="Sources et crédits photographiques (licences Creative Commons : attribution obligatoire).",
            dur=1000)
chrome(s, 20, "Sources et crédits")
title(s, "s20", "Sources et crédits")
SRC = [
    "USGS, Mineral Commodity Summaries 2026, « Phosphate rock » (réserves et production).",
    "Wikipédia, « Oulad Abdoun Basin » (superficie, part des réserves, faune fossile).",
    "Gheerbrant E. et al., PNAS 106 (2009), « Paleocene emergence of elephant relatives » (Eritherium).",
    "Gheerbrant E. et al., Geodiversitas 27 (2005) (Phosphatherium, Éocène inférieur).",
    "OCP : centenaire 1920-2020 (Hespress, Bladi) ; slurry pipeline (Le Matin, oct. 2014).",
    "OCP Green Water, pipeline Jorf Lasfar-Khouribga (Médias24, TelQuel, juillet 2025).",
    "École 1337 (Médias24 2018, Hespress 2019).",
]
D.text(s, "src_list", M, 1.85, 6.0, 4.8, [[(t, {})] for t in SRC], size=12, color=PAPER, spacing=1.05,
       space_after=6)
PHOTOS = ["terril", "train", "jorf_port", "mosa_tooth", "mosa_beaugei", THIRD, "eritherium", "phosphatherium",
          "otodus", "dragline", "school1337"]
lines = [[("Photos (Wikimedia Commons) :", {"bold": True, "color": SAND})]]
for k in PHOTOS:
    c = CREDITS[k]
    a = c["artist"].split("(")[0].strip()[:40].replace("SOUBEYRAND", "Soubeyrand")
    lines.append([(f"{c['title'].replace('File:', '')[:52]} — {a}, {c['license']}", {})])
lines.append([("ISS-56, Port of Jorf Lasfar — NASA, domaine public", {})])
lines.append([("Rendus 3D et survol : Blender (créés pour cette présentation)", {})])
D.text(s, "credit_list", 6.9, 1.85, 5.85, 5.0, lines, band="chrome", size=10, color=MUTED, spacing=1.05,
       space_after=3)
D.anim(s, "src_list", 200, 500)
D.anim(s, "credit_list", 400, 500)

# ======================================================================== explicit exits / interactions
# title of slide 1 is the running header afterwards (same actor !!brand) ; bar_rw leaves to the right
SC = D.scenes
SC[1]["actors"]["!!bar_rw"]["g_out"] = dict(dx=3.0, dy=0)
# big numbers glide out upward
for i in range(len(SC)):
    for n, p in SC[i]["actors"].items():
        if n.startswith("!!title_"):
            p.setdefault("g_in", dict(dy=0.25))
            p.setdefault("g_out", dict(dy=-0.25))
# geology: hero leaves by shrinking into the place where the exploded block appears
SC[8]["actors"]["!!hero3d"]["g_out"] = dict(to=(0.9, 2.2, 5.0, 5.0 * 1600 / 2400), alpha=0)
# Cretaceous fossils sink back into layer l1 when slide 12 opens
# (handled by fossil g_out 'to' = source point)
# map dives into the photo of Jorf Lasfar
for n, p in SC[15]["actors"].items():
    if n.startswith("!!map_"):
        p["g_out"] = dict(zoom=((jx, jy), 3.0), alpha=0)

if __name__ == "__main__":
    out = Path(os.environ["DRY"]) / "dry.pptx" if os.environ.get("DRY") else HERE / "Bassin_Ouled_Abdoun_Khouribga_v2.pptx"
    prs = D.build(out, title="Ouled Abdoun — le bassin phosphatier de Khouribga")
    print("saved", out.name, len(prs.slides), "slides,", len(D.reg), "actors")
