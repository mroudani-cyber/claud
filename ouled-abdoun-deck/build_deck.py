"""Build 'Bassin phosphatier des Ouled Abdoun — Khouribga' : a 3D / Morph PowerPoint deck.

Scene-spec engine: every slide is a dict of !!actors -> properties. Actors are created in one global
stacking order (z band, then registration order), so z-order never flips between slides. Actors
missing on a neighbour slide get automatic ghosts (alpha 0, offset) so Morph never pops.
"""
from __future__ import annotations

import copy
import math
import os
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN, MSO_AUTO_SIZE
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).parent))  # vendored copy of the ppt-3d-morph-continuity morph_kit
from morph_kit import set_morph, max_actor_delta, morph_duration, assert_unique_actors  # noqa: E402
import morph_kit  # noqa: E402

HERE = Path(__file__).parent
ASSETS = HERE / "assets"
W, H = 13.333, 7.5
ML = 0.75  # safe margin left/right

# ------------------------------------------------------------------ tokens (ppt-visual-palette-type)
T = dict(
    bg="0E1116", bg_edge="07080B", surface="1A1F27", surface2="232A35", line="3A4250",
    text="F4F1EA", muted="AEA89D", gold="E8B04B", gold_d="B98A3A", teal="4FB3A5", alert="E5674F",
    ocean="122233",
)
FONT, FONT_D = "Calibri", "Calibri Light"

# strata (bottom -> top): key, colour, thickness, label, description
STRATA = [
    ("l0", "6E6259", 0.55, "Crétacé supérieur", "substratum marneux"),
    ("l1", "C98F2E", 0.40, "Maastrichtien · ≈ 72–66 Ma", "phosphates"),
    ("l2", "D9A441", 0.34, "Danien · ≈ 66–62 Ma", "phosphates, marnes"),
    ("l3", "E3B356", 0.34, "Thanétien · ≈ 59–56 Ma", "phosphates, fossiles"),
    ("l4", "B98A3A", 0.38, "Yprésien · ≈ 56–48 Ma", "phosphates, silex"),
    ("l5", "D8CDB6", 0.45, "Lutétien · ≈ 48–41 Ma", "calcaire, recouvrement"),
]
PHOSPHATE_LAYERS = {"l1", "l2", "l3", "l4"}


def shade(hexc, f):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (int(c + (255 - c) * f) for c in (r, g, b))
    else:
        r, g, b = (int(c * (1 + f)) for c in (r, g, b))
    return f"{r:02X}{g:02X}{b:02X}"


# ------------------------------------------------------------------ scene engine
Z = dict(bg=0, topo=1, glow=2, ocean=8, map=10, strata=20, image=30, card=40, cardtext=45,
         text=60, callout=70, chrome=90)
REG: dict[str, tuple[int, int]] = {}
SCENES: list[dict] = []


def scene(chapter=None, notes="", morph=True, anims=None, loops=None, dur=None):
    sc = dict(actors={}, chapter=chapter, notes=notes, morph=morph, anims=anims or [], loops=loops or [],
              dur=dur)
    SCENES.append(sc)
    return sc


def put(sc, name, band, **p):
    name = name if name.startswith("!!") else "!!" + name
    if name not in REG:
        REG[name] = (Z[band], len(REG))
    p.setdefault("alpha", 1.0)
    sc["actors"][name] = p
    return name


def anim(sc, name, delay=0, dur=450, kind="fade"):
    name = name if name.startswith("!!") else "!!" + name
    sc["anims"].append((name, delay, dur, kind))
    sc["actors"][name]["animated"] = True


# ------------------------------------------------------------------ primitives (scene-level helpers)
def box(sc, name, band, x, y, w, h, fill=None, kind="rect", **kw):
    return put(sc, name, band, kind=kind, x=x, y=y, w=w, h=h, fill=fill, **kw)


def text(sc, name, x, y, w, h, runs, band="text", size=18, color=None, bold=False, align="l",
         anchor="t", font=FONT, spacing=1.15, **kw):
    if isinstance(runs, str):
        runs = [[(runs, {})]]
    return put(sc, name, band, kind="text", x=x, y=y, w=w, h=h, runs=runs, size=size,
               color=color or T["text"], bold=bold, align=align, anchor=anchor, font=font,
               spacing=spacing, **kw)


def poly(sc, name, band, pts, fill=None, line=None, lw=1.0, closed=True, **kw):
    return put(sc, name, band, kind="free", pts=[tuple(p) for p in pts], fill=fill, line=line, lw=lw,
               closed=closed, **kw)


def pic(sc, name, band, path, x, y, w, h=None, **kw):
    if h is None:
        from PIL import Image
        iw, ih = Image.open(path).size
        h = w * ih / iw
    return put(sc, name, band, kind="pic", path=str(path), x=x, y=y, w=w, h=h, **kw)


# ------------------------------------------------------------------ persistent furniture
def furniture(sc, idx_label=None, topo=(-1.9, -1.0, 1.3), glow=(9.4, 3.9, 7.5), glow_alpha=1.0,
              chrome=True):
    box(sc, "bg_plane_bleed", "bg", 0, 0, W, H, fill=None, grad=("radial", T["surface"], T["bg_edge"]))
    tx, ty, ts = topo
    pic(sc, "bg_topo_bleed", "topo", ASSETS / "topo.png", tx, ty, W * ts, H * ts, pic_alpha=0.10)
    gx, gy, gs = glow
    box(sc, "bg_glow_bleed", "glow", gx - gs / 2, gy - gs / 2, gs, gs, kind="ellipse",
        grad=("glow", T["gold"], 0.22 * glow_alpha))
    if chrome:
        p_tile(sc, ML, 0.42, 0.62)
        text(sc, "chrome_chapter", ML + 0.8, 0.5, 6.5, 0.45,
             [[(sc["chapter"] or "", {"spc": 300, "bold": True})]], band="chrome", size=14,
             color=T["gold"], anchor="m")


def p_tile(sc, x, y, s, line_w=1.25):
    """Periodic-table tile for phosphorus. s = side length (in)."""
    box(sc, "p_tile", "card", x, y, s, s, fill=T["surface2"], kind="rrect", radius=0.10,
        line=T["gold"], lw=line_w, shadow=s > 1.5)
    f = s / 2.6
    small = 0.0 if s < 1.2 else 1.0
    text(sc, "p_num", x + 0.16 * f, y + 0.12 * f, 1.0 * f, 0.5 * f, "15", band="cardtext",
         size=max(1, 22 * f), color=T["muted"], alpha=small)
    text(sc, "p_sym", x, y + 0.33 * f, s, 1.9 * f, "P", band="cardtext", size=max(1, 112 * f),
         color=T["gold"], bold=True, align="c", anchor="m")
    text(sc, "p_name", x, y + 2.0 * f, s, 0.55 * f, "Phosphore", band="cardtext",
         size=max(1, 22 * f), color=T["text"], align="c", alpha=small)


# ------------------------------------------------------------------ map (camera-driven)
COAST = [(-5.90, 35.80), (-6.15, 35.20), (-6.50, 34.30), (-6.83, 34.02), (-7.10, 33.85), (-7.30, 33.75), (-7.39, 33.69), (-7.62, 33.60), (-7.82, 33.52), (-8.10, 33.40), (-8.34, 33.29),
         (-8.51, 33.25), (-8.64, 33.12), (-8.85, 32.92), (-9.03, 32.73), (-9.15, 32.52), (-9.24, 32.30),
         (-9.30, 32.10), (-9.60, 31.60), (-9.80, 31.00)]
CITIES = {  # lon, lat, label, label offset (dx, dy) in inches, style
    "casablanca": (-7.59, 33.57, "Casablanca", (0.18, -0.42), "city"),
    "el_jadida": (-8.50, 33.25, "El Jadida", (0.18, -0.40), "city"),
    "jorf_lasfar": (-8.64, 33.12, "Jorf Lasfar", (0.20, 0.02), "port"),
    "settat": (-7.62, 33.00, "Settat", (0.18, -0.18), "city"),
    "khouribga": (-6.91, 32.88, "Khouribga", (-1.98, -0.5), "mine"),
    "oued_zem": (-6.57, 32.86, "Oued Zem", (0.20, -0.18), "city"),
    "boujniba": (-6.77, 32.90, "Boujniba", (0.12, -0.42), "small"),
    "beni_mellal": (-6.36, 32.34, "Béni Mellal", (-1.68, -0.2), "city"),
}
LAT0 = 33.0
KX = math.cos(math.radians(LAT0))


class Camera:
    """Maps lon/lat to slide inches. center=(lon,lat), k = inches per degree latitude, screen anchor."""

    def __init__(self, center, k, anchor=(8.6, 4.4)):
        self.c, self.k, self.a = center, k, anchor

    def __call__(self, lon, lat):
        return (self.a[0] + (lon - self.c[0]) * KX * self.k, self.a[1] - (lat - self.c[1]) * self.k)


def basin_pts(n=40):
    cx, cy, ax, ay, rot = -6.85, 32.80, 0.55, 0.21, math.radians(12)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        wob = 1 + 0.06 * math.sin(3 * t) + 0.04 * math.cos(5 * t)
        x, y = ax * math.cos(t) * wob, ay * math.sin(t) * wob
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return pts


def pipeline_lonlat(n=24):
    (x0, y0), (x1, y1) = (-6.91, 32.88), (-8.64, 33.12)
    cx, cy = (x0 + x1) / 2 + 0.05, (y0 + y1) / 2 + 0.22
    return [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t ** 2 * x1,
             (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t ** 2 * y1) for t in [i / (n - 1) for i in range(n)]]


def draw_map(sc, cam: Camera, show=("all",), alpha=1.0, basin=False, pipeline=False, viewport=(4.3, 1.5, 12.9, 7.1),
             coast_alpha=1.0, lbl=None):
    vx0, vy0, vx1, vy1 = viewport
    ocean = [cam(*p) for p in COAST] + [cam(-13.0, 31.00), cam(-13.0, 35.80)]
    poly(sc, "map_ocean_bleed", "ocean", ocean, fill=T["ocean"], alpha=alpha * coast_alpha)
    poly(sc, "map_coast_bleed", "map", [cam(*p) for p in COAST], line=shade(T["teal"], -0.25), lw=1.75,
         closed=False, alpha=alpha * coast_alpha)
    ox, oy = cam(-8.75, 33.55)
    text(sc, "map_ocean_label", ox - 1.2, oy - 0.2, 2.6, 0.4, [[("Océan Atlantique", {"italic": True})]],
         band="map", size=14, color=shade(T["teal"], 0.1), align="c",
         alpha=alpha if vx0 <= ox - 1.2 and ox + 1.4 <= vx1 + 0.4 and vy0 <= oy <= vy1 else 0)
    if basin:
        poly(sc, "map_basin_zone", "map", [cam(*p) for p in basin_pts()], fill=T["gold"], line=T["gold"],
             lw=1.5, fill_alpha=0.22, alpha=alpha)
    if pipeline:
        poly(sc, "map_pipeline", "map", [cam(*p) for p in pipeline_lonlat()], line=T["gold"], lw=4.0,
             closed=False, alpha=alpha, dash=False)
    for key, (lon, lat, label, (dx, dy), style) in CITIES.items():
        if lbl and key in lbl:
            dx, dy = lbl[key]
        if "all" not in show and key not in show:
            continue
        x, y = cam(lon, lat)
        visible = vx0 <= x <= vx1 and vy0 <= y <= vy1
        a = alpha if visible else 0.0
        r = {"mine": 0.13, "port": 0.11, "city": 0.075, "small": 0.06}[style]
        col = {"mine": T["gold"], "port": T["teal"], "city": T["muted"], "small": T["muted"]}[style]
        if style == "mine":
            box(sc, f"map_ring_{key}", "map", x - 0.32, y - 0.32, 0.64, 0.64, kind="ellipse", fill=None,
                line=T["gold"], lw=1.5, alpha=a)
        box(sc, f"map_dot_{key}", "map", x - r, y - r, 2 * r, 2 * r, kind="ellipse", fill=col, alpha=a)
        big = style in ("mine", "port")
        text(sc, f"map_lbl_{key}", x + dx, y + dy, 1.6 if big else 1.5, 0.4, label, band="map",
             size=18 if big else 15, color=T["text"] if big else T["muted"], bold=big,
             align="r" if dx < 0 else "l", alpha=a)


# ------------------------------------------------------------------ isometric strata block
def iso(ox, oy, s, x, y, z):
    return (ox + (x - y) * 0.866 * s, oy + (x + y) * 0.5 * s - z * s)


def strata(sc, ox, oy, s, gap=0.0, alpha=1.0, focus=None, dim_alpha=0.28, Wb=3.4, Db=2.2):
    """Draws 6 layers as 3 faces each. Returns dict key -> (right-face mid-point) for callouts."""
    anchors = {}
    total = sum(t for _, _, t, _, _ in STRATA) + gap * (len(STRATA) - 1)
    z = -total  # oy is the top-back corner of the block top face; z grows upward
    for i, (key, col, t, _, _) in enumerate(STRATA):
        z0, z1 = z, z + t
        a = alpha if focus is None or key in focus else alpha * dim_alpha
        top = [iso(ox, oy, s, 0, 0, z1), iso(ox, oy, s, Wb, 0, z1), iso(ox, oy, s, Wb, Db, z1), iso(ox, oy, s, 0, Db, z1)]
        left = [iso(ox, oy, s, 0, Db, z0), iso(ox, oy, s, Wb, Db, z0), iso(ox, oy, s, Wb, Db, z1), iso(ox, oy, s, 0, Db, z1)]
        right = [iso(ox, oy, s, Wb, 0, z0), iso(ox, oy, s, Wb, Db, z0), iso(ox, oy, s, Wb, Db, z1), iso(ox, oy, s, Wb, 0, z1)]
        poly(sc, f"strata_{key}_left", "strata", left, fill=col, alpha=a)
        poly(sc, f"strata_{key}_right", "strata", right, fill=shade(col, -0.32), alpha=a)
        poly(sc, f"strata_{key}_top", "strata", top, fill=shade(col, 0.18), alpha=a)
        rx, ry = iso(ox, oy, s, Wb, Db / 2, (z0 + z1) / 2)
        anchors[key] = (rx, ry)
        z = z1 + gap
    return anchors


# ------------------------------------------------------------------ cards
def card(sc, key, x, y, w, h, title, desc, value=None, value_size=54, title_size=20, chip=None,
         chip_col=None, number=None, band="card", extrude=False, inline_num=False):
    box(sc, f"{key}_card", band, x, y, w, h, fill=T["surface"], kind="rrect", radius=0.06,
        line=T["line"], lw=0.75, shadow=True, extrude=extrude)
    cy = y + 0.3
    names = [f"!!{key}_card"]
    if number is not None:
        box(sc, f"{key}_num_bg", "cardtext", x + 0.3, cy, 0.56, 0.56, kind="ellipse", fill=T["gold"])
        text(sc, f"{key}_num", x + 0.3, cy, 0.56, 0.56, str(number), band="cardtext", size=20, bold=True,
             color=T["bg"], align="c", anchor="m")
        names += [f"!!{key}_num_bg", f"!!{key}_num"]
        if inline_num:
            x, w = x + 0.75, w - 0.75
            cy += 0.08
        else:
            cy += 0.75
    if chip:
        cw = 0.16 + 0.105 * len(chip)
        box(sc, f"{key}_chip", "cardtext", x + 0.3, cy, cw, 0.36, kind="rrect", radius=0.5,
            fill=chip_col or T["gold_d"])
        text(sc, f"{key}_chip_t", x + 0.3, cy, cw, 0.36, chip, band="cardtext", size=14, bold=True,
             color=T["bg"], align="c", anchor="m")
        names += [f"!!{key}_chip", f"!!{key}_chip_t"]
        cy += 0.55
    if value:
        vh = value_size / 72 * 1.25
        text(sc, f"{key}_value", x + 0.3, cy, w - 0.6, vh, value, band="cardtext", size=value_size,
             bold=True, color=T["gold"], font=FONT)
        names.append(f"!!{key}_value")
        cy += vh + 0.05
    th = title_size / 72 * 1.3 * (2 if len(title) * title_size * 0.0075 > (w - 0.6) else 1)
    text(sc, f"{key}_title", x + 0.3, cy, w - 0.6, th, title, band="cardtext", size=title_size, bold=True)
    cy += th + 0.08
    names.append(f"!!{key}_title")
    if desc:
        text(sc, f"{key}_desc", x + 0.3, cy, w - 0.6, max(0.4, y + h - cy - 0.2), desc, band="cardtext",
             size=16, color=T["muted"])
        names.append(f"!!{key}_desc")
    return names


def title(sc, key, line, kicker=None, y=1.15, size=30, w=11.8):
    text(sc, f"title_{key}", ML, y, w, 0.62 * size / 34 * (1 if len(line) * size * 0.0077 < w else 2) + 0.05,
         [[(line, {})]], size=size, bold=True, spacing=1.0)


# ======================================================================== SCENES
N_TOTAL = 16


def progress(sc, i):
    box(sc, "chrome_progress_track", "chrome", ML, 7.1, W - 2 * ML, 0.04, fill=T["line"])
    box(sc, "chrome_progress", "chrome", ML, 7.1, (W - 2 * ML) * i / N_TOTAL, 0.04, fill=T["gold"])
    text(sc, "chrome_page", W - ML - 1.2, 6.62, 1.2, 0.4, f"{i:02d} / {N_TOTAL}", band="chrome", size=14,
         color=T["muted"], align="r")


# 1 — cold open ---------------------------------------------------------------------------------
s = scene(morph=False, notes=(
    "Ouverture. Laisser l'image respirer deux secondes. « Il y a 70 millions d'années, une mer peu profonde "
    "recouvrait le plateau de Khouribga. Elle nous a laissé l'élément numéro 15 : le phosphore. »"))
furniture(s, topo=(-2.4, -1.3, 1.35), glow=(W / 2, 3.35, 7.0), chrome=False)
p_tile(s, W / 2 - 1.3, 2.0, 2.6, line_w=2)
text(s, "cold_line", 1.5, 5.05, W - 3.0, 1.0,
     [[("Il y a 70 millions d'années, une mer peu profonde recouvrait le plateau de Khouribga…", {"italic": True})]],
     size=22, color=T["muted"], align="c")
anim(s, "cold_line", delay=600, dur=900)
s["loops"].append(("!!bg_glow_bleed", "pulse", 4200, 0.06))

# 2 — title ---------------------------------------------------------------------------------------
s = scene(notes=(
    "Titre. Le carreau « P » se range en logo : c'est notre fil conducteur. Le bloc 3D montre une mine en "
    "lanières : trois tranchées en gradins qui recoupent les niveaux phosphatés dorés."), dur=1300)
furniture(s, topo=(-3.2, -0.9, 1.35), glow=(9.4, 4.0, 8.2), chrome=False)
p_tile(s, ML, 0.55, 1.0, line_w=1.25)
pic(s, "hero_block", "image", ASSETS / "hero_block.png", 6.45, 1.55, 6.5, shadow_img=True,
    g_in=dict(dy=1.2, scale=0.82))
text(s, "title_kicker", ML, 1.95, 5.6, 0.45, [[("GÉOLOGIE · EXPLOITATION · VALORISATION", {"spc": 300, "bold": True})]],
     size=14, color=T["gold"])
text(s, "title_main", ML, 2.45, 6.0, 2.05, [[("Bassin phosphatier", {})], [("des Ouled Abdoun", {"color": T["gold"]})]],
     size=44, bold=True, spacing=0.95)
box(s, "title_rule", "text", ML, 4.72, 1.3, 0.05, fill=T["gold"])
text(s, "title_sub", ML, 4.95, 5.0, 1.1, "Khouribga, cœur de la production marocaine de phosphate", size=22,
     color=T["muted"])
anim(s, "title_kicker", 250, 500)
anim(s, "title_rule", 500, 400, "wipe")
anim(s, "title_sub", 650, 600)
s["loops"].append(("!!hero_block", "float", 5200, 0.012))

# 3 — KPIs ----------------------------------------------------------------------------------------
s = scene(chapter="01 · CONTEXTE", notes=(
    "Quatre repères. Le Maroc détient environ 70 % des réserves mondiales (USGS 2024 : 50 Gt sur 74 Gt). "
    "Le bassin des Ouled Abdoun couvre environ 10 000 km². L'extraction a commencé en 1921 à Boujniba, "
    "près de Khouribga. Depuis 2014, un pipeline de 187 km achemine la pulpe jusqu'à Jorf Lasfar."))
furniture(s, topo=(-2.0, -1.1, 1.3), glow=(3.2, 4.6, 7.0))
progress(s, 3)
title(s, "s3", "Un gisement d'échelle mondiale, exploité depuis un siècle")
KPI = [
    ("kpi_reserves", "≈ 70 %", "des réserves mondiales", "au Maroc (USGS 2024)"),
    ("kpi_area", "10 000", "km² de bassin", "environ ; le plus vaste bassin marocain"),
    ("kpi_year", "1921", "première extraction", "à Boujniba, près de Khouribga"),
    ("kpi_pipe", "187 km", "de pipeline", "de Khouribga à Jorf Lasfar"),
]
cw = (W - 2 * ML - 3 * 0.3) / 4
for i, (k, v, t_, d) in enumerate(KPI):
    names = card(s, k, ML + i * (cw + 0.3), 2.5, cw, 3.0, t_, d, value=v, value_size=44)
    for n in names:
        anim(s, n, delay=150 + i * 140, dur=450)

# 4 — hero detail: 70 % -----------------------------------------------------------------------
s = scene(chapter="01 · CONTEXTE", notes=(
    "Zoom sur le premier chiffre. Selon l'USGS (Mineral Commodity Summaries 2024), les réserves marocaines "
    "atteignent environ 50 milliards de tonnes, sur environ 74 milliards au niveau mondial."), dur=1200)
furniture(s, topo=(-2.6, -1.0, 1.3), glow=(3.6, 4.3, 7.6))
progress(s, 4)
title(s, "s4", "Le Maroc détient près de 70 % des réserves mondiales")
card(s, "kpi_reserves", ML, 2.4, 5.2, 3.3, "des réserves mondiales",
     "≈ 50 milliards de tonnes de roche phosphatée", value="≈ 70 %", value_size=88)
for k, side in (("kpi_area", 1), ("kpi_year", 1), ("kpi_pipe", 1)):
    pass  # siblings leave: handled via g_out below
bx, by, bw = 6.75, 2.75, 5.8
text(s, "bar_head", bx, by - 0.05, bw, 0.45, [[("Réserves mondiales, en milliards de tonnes (Gt)", {})]],
     size=16, color=T["muted"])
for j, (k, lbl, val, col) in enumerate((("ma", "Maroc", 50, T["gold"]), ("rw", "Reste du monde", 24, T["line"]))):
    yy = by + 0.75 + j * 1.25
    text(s, f"bar_{k}_lbl", bx, yy, 3.0, 0.4, lbl, size=18, bold=True)
    bwid = bw * val / 74 * 0.85
    box(s, f"bar_{k}", "card", bx, yy + 0.45, bwid, 0.5, fill=col, kind="rect",
        g_in=dict(w=0.02, alpha=0.0, dy=0))
    text(s, f"bar_{k}_val", bx + bwid + 0.15, yy + 0.45, 1.2, 0.5, f"{val} Gt", size=20, bold=True,
         color=col if k == "ma" else T["muted"], anchor="m")
    anim(s, f"bar_{k}_val", 900 + j * 200, 400)
text(s, "bar_src", bx, by + 3.25, bw, 0.4, "Source : USGS, Mineral Commodity Summaries 2024", size=14,
     color=T["muted"])
anim(s, "bar_src", 1200, 400)

# 5 — map wide ------------------------------------------------------------------------------------
CAM_WIDE = Camera((-7.55, 32.95), 3.05, (8.75, 4.85))
s = scene(chapter="01 · CONTEXTE", notes=(
    "Plan large. Khouribga se trouve sur le plateau des phosphates, à une centaine de kilomètres au sud-est "
    "de Casablanca, à environ 800 m d'altitude, dans la région Béni Mellal-Khénifra."), dur=1300)
furniture(s, topo=(-1.4, -1.2, 1.3), glow=(10.0, 4.6, 6.5), glow_alpha=0.7)
progress(s, 5)
title(s, "s5", "Au cœur de la Meseta, à une centaine de km de Casablanca", w=11.8)
draw_map(s, CAM_WIDE, show=("casablanca", "el_jadida", "jorf_lasfar", "settat", "khouribga", "oued_zem", "beni_mellal"),
         lbl={"khouribga": (-0.55, -0.85)})
text(s, "s5_facts", ML, 2.6, 3.5, 2.6,
     [[("Province de Khouribga", {"bold": True, "color": T["text"]})],
      [("Région Béni Mellal-Khénifra", {})], [(" ", {})],
      [("Plateau à ≈ 800 m", {"bold": True, "color": T["text"]})],
      [("d'altitude", {})]], size=20, color=T["muted"])
anim(s, "s5_facts", 500, 500)

# 6 — map push-in on basin ---------------------------------------------------------------------
CAM_BASIN = Camera((-6.85, 32.82), 7.6, (8.7, 4.45))
s = scene(chapter="01 · CONTEXTE", notes=(
    "Travelling avant sur le bassin. Le contour est schématique. Le bassin des Ouled Abdoun, le plus vaste "
    "du Maroc, couvre environ 10 000 km² entre Khouribga et Oued Zem."), dur=1400)
furniture(s, topo=(-3.6, -2.4, 1.6), glow=(8.6, 4.4, 9.0), glow_alpha=0.8)
progress(s, 6)
title(s, "s6", "Un plateau de ≈ 10 000 km², de Khouribga à Oued Zem", w=11.8)
draw_map(s, CAM_BASIN, basin=True, coast_alpha=0.0)
anim(s, "map_lbl_boujniba", 900, 400)
text(s, "s6_caption", ML, 2.6, 3.4, 2.6,
     [[("Bassin des Ouled Abdoun", {"bold": True, "color": T["gold"]})],
      [("le plus vaste des bassins phosphatiers marocains", {})], [(" ", {})],
      [("Contour schématique", {"italic": True})]], size=20, color=T["muted"])
anim(s, "s6_caption", 1000, 500)

# 7 — geology: assembled block -----------------------------------------------------------------
s = scene(chapter="02 · GÉOLOGIE", notes=(
    "Plongée sous la surface. Du Maastrichtien au Lutétien, soit environ 25 millions d'années, une mer peu "
    "profonde a déposé des couches alternées de phosphates, marnes, calcaires et silex. Les remontées d'eaux "
    "froides riches en nutriments (upwellings) expliquent la concentration du phosphore."), dur=1300)
furniture(s, topo=(-2.2, -0.6, 1.3), glow=(8.6, 4.4, 7.4))
progress(s, 7)
title(s, "s7", "Environ 25 millions d'années de sédimentation marine")
# map dives away: zoom further + fade (handled through explicit g_out on map actors)
strata(s, 8.6, 2.0, 0.9)
text(s, "s7_body", ML, 2.6, 4.6, 3.0,
     [[("Une mer épicontinentale peu profonde", {"bold": True, "color": T["text"]})],
      [("du Maastrichtien au Lutétien", {})], [(" ", {})],
      [("Les remontées d'eaux froides", {"bold": True, "color": T["text"]})],
      [("ont concentré le phosphore", {})]], size=20, color=T["muted"])
anim(s, "s7_body", 700, 500)

# 8 — exploded view ------------------------------------------------------------------------------
s = scene(chapter="02 · GÉOLOGIE", notes=(
    "Vue éclatée. Quatre étages phosphatés se superposent : Maastrichtien, Danien, Thanétien et Yprésien, "
    "séparés par des marnes et des calcaires. Au sommet, la dalle calcaire lutétienne et le recouvrement "
    "forment le stérile qu'il faut décaper."), dur=1200)
furniture(s, topo=(-2.6, -0.8, 1.3), glow=(4.0, 4.4, 7.0))
progress(s, 8)
title(s, "s8", "Vue éclatée : quatre étages phosphatés superposés")
anchors = strata(s, 3.0, 2.05, 0.72, gap=0.30)
for j, (key, col, _, lbl, desc) in enumerate(reversed(STRATA)):
    ax_, ay_ = anchors[key]
    lx = 6.6
    is_p = key in PHOSPHATE_LAYERS
    poly(s, f"s8_lead_{key}", "callout", [(ax_ + 0.12, ay_), (lx - 0.15, ay_)], line=T["gold"] if is_p else T["muted"],
         lw=1.0, closed=False)
    text(s, f"s8_lbl_{key}", lx, ay_ - 0.24, 6.0, 0.48,
         [[(lbl, {"bold": True, "color": T["gold"] if is_p else T["text"]}), ("  " + desc, {"color": T["muted"]})]],
         band="callout", size=16, anchor="m")
    anim(s, f"s8_lead_{key}", 150 + j * 120, 300, "wipe")
    anim(s, f"s8_lbl_{key}", 300 + j * 120, 350)

# 9 — paleontology spotlight ----------------------------------------------------------------------
s = scene(chapter="02 · GÉOLOGIE", notes=(
    "Focus paléontologie. Les phosphates des Ouled Abdoun sont célèbres pour leurs vertébrés fossiles : "
    "mosasaures du Maastrichtien, dents de requins et de raies dans toute la série, et Eritherium azzouzorum, "
    "décrit en 2009 (Gheerbrant et al., PNAS), environ 60 millions d'années : le plus ancien proboscidien connu."),
    dur=1100)
furniture(s, topo=(-2.9, -1.0, 1.3), glow=(2.6, 4.6, 6.0), glow_alpha=0.6)
progress(s, 9)
title(s, "s9", "Un trésor paléontologique de renommée mondiale")
strata(s, 2.6, 2.6, 0.58, gap=0.16, focus={"l1", "l3"}, dim_alpha=0.30)
FOSS = [
    ("foss_mosa", "≈ 70 Ma", "Mosasaures", "Grands reptiles marins du Maastrichtien", T["gold_d"]),
    ("foss_shark", "72–48 Ma", "Requins et raies", "Dents fossiles abondantes dans toute la série", T["muted"]),
    ("foss_eri", "≈ 60 Ma", "Eritherium azzouzorum", "Le plus ancien proboscidien connu", T["gold"]),
]
for j, (k, chip, t_, d, cc) in enumerate(FOSS):
    names = card(s, k, 6.2, 2.2 + j * 1.55, 6.38, 1.38, t_, d, title_size=20)
    for n in names:
        anim(s, n, 200 + j * 160, 450)
    text(s, f"{k}_age", 6.2 + 6.38 - 1.75, 2.2 + j * 1.55 + 0.3, 1.45, 0.4, chip, band="cardtext", size=16,
         bold=True, color=cc, align="r")
    anim(s, f"{k}_age", 200 + j * 160, 450)

# 10 — exploitation: strip mining ---------------------------------------------------------------
s = scene(chapter="03 · EXPLOITATION", notes=(
    "Exploitation à ciel ouvert en lanières. On décape le recouvrement, on fragmente les bancs durs, puis on "
    "extrait sélectivement chaque niveau phosphaté (le défruitage). Les stériles de la lanière suivante "
    "remblaient la lanière exploitée."), dur=1300)
furniture(s, topo=(-1.8, -1.0, 1.3), glow=(3.6, 4.4, 7.4))
progress(s, 10)
title(s, "s10", "Une mine à ciel ouvert, exploitée en lanières")
pic(s, "hero_block", "image", ASSETS / "hero_block.png", 0.45, 2.45, 6.2)
STEPS = [
    ("Découverture", "décapage des stériles (draglines, bulldozers)"),
    ("Forage et sautage", "fragmentation des bancs durs"),
    ("Défruitage", "extraction sélective des niveaux phosphatés"),
    ("Transport", "camions vers les stocks"),
    ("Remblayage", "les stériles comblent les lanières exploitées"),
]
for j, (t_, d) in enumerate(STEPS):
    yy = 2.15 + j * 0.92
    box(s, f"step{j}_dot", "cardtext", 7.45, yy + 0.05, 0.5, 0.5, kind="ellipse", fill=T["surface2"],
        line=T["gold"], lw=1.25)
    text(s, f"step{j}_n", 7.45, yy + 0.05, 0.5, 0.5, str(j + 1), band="cardtext", size=16, bold=True,
         color=T["gold"], align="c", anchor="m")
    text(s, f"step{j}_t", 8.15, yy, 4.6, 0.85, [[(t_, {"bold": True})], [(d, {"color": T["muted"]})]], size=17,
         spacing=1.05)
    for n in (f"step{j}_dot", f"step{j}_n", f"step{j}_t"):
        anim(s, n, 250 + j * 150, 400)
    if j < len(STEPS) - 1:
        box(s, f"step{j}_link", "card", 7.69, yy + 0.58, 0.02, 0.38, fill=T["line"])
        anim(s, f"step{j}_link", 330 + j * 150, 250, "wipe_down")
# callout on the deepest trench
box(s, "s10_ring", "callout", 1.36, 3.82, 0.9, 0.9, kind="ellipse", line=T["gold"], lw=2.0)
poly(s, "s10_lead", "callout", [(1.81, 3.82), (1.81, 2.2), (2.05, 2.2)], line=T["gold"], lw=1.25, closed=False)
text(s, "s10_note", 2.12, 1.98, 3.2, 0.45, "Lanière en gradins", band="callout", size=16, bold=True, color=T["gold"])
anim(s, "s10_ring", 1200, 300)
anim(s, "s10_lead", 1450, 300, "wipe_up")
anim(s, "s10_note", 1650, 300)

# 11 — beneficiation chain ----------------------------------------------------------------------
s = scene(chapter="03 · EXPLOITATION", notes=(
    "Traitement. Le minerai est épierré et criblé, puis lavé et flotté dans les laveries pour éliminer argiles "
    "et silice et augmenter la teneur. Il est ensuite mis en pulpe, mélangé à l'eau, pour l'expédition par "
    "pipeline."), dur=1100)
furniture(s, topo=(-2.4, -0.7, 1.3), glow=(6.6, 4.6, 8.0), glow_alpha=0.8)
progress(s, 11)
title(s, "s11", "Enrichir le minerai avant de l'expédier")
CHAIN = [
    ("Épierrage et criblage", "élimination des blocs, calibrage"),
    ("Lavage et flottation", "retrait des argiles et de la silice"),
    ("Mise en pulpe", "minerai mélangé à l'eau"),
    ("Expédition", "par pipeline vers Jorf Lasfar"),
]
ccw = (W - 2 * ML - 3 * 0.45) / 4
for j, (t_, d) in enumerate(CHAIN):
    x = ML + j * (ccw + 0.45)
    names = card(s, f"chain{j}", x, 2.55, ccw, 3.0, t_, d, number=j + 1, title_size=19)
    for n in names:
        anim(s, n, 200 + j * 220, 450)
    if j < 3:
        poly(s, f"chain_arrow{j}", "card", [(x + ccw + 0.12, 3.85), (x + ccw + 0.33, 4.05), (x + ccw + 0.12, 4.25)],
             line=T["gold"], lw=2.0, closed=False)
        anim(s, f"chain_arrow{j}", 330 + j * 220, 250)
box(s, "flow_dot", "callout", ML + 3 * (ccw + 0.45) + ccw - 0.55, 5.0, 0.26, 0.26, kind="ellipse", fill=T["gold"],
    g_in=dict(dx=0, dy=0, scale=0.1, alpha=0.0))

# 12 — pipeline map -----------------------------------------------------------------------------
CAM_PIPE = Camera((-7.75, 33.0), 3.9, (8.55, 4.35))
s = scene(chapter="04 · VALORISATION", notes=(
    "Le pipeline, en service depuis 2014, relie Khouribga au complexe chimique de Jorf Lasfar sur 187 km. "
    "Il fonctionne essentiellement par gravité, avec un dénivelé d'environ 800 m, et sa capacité est d'environ "
    "38 millions de tonnes par an. Il remplace en grande partie le transport par train."), dur=1400)
furniture(s, topo=(-1.0, -1.3, 1.3), glow=(7.6, 4.4, 7.0), glow_alpha=0.7)
progress(s, 12)
title(s, "s12", "Un pipeline de 187 km relie la mine à la côte")
draw_map(s, CAM_PIPE, show=("casablanca", "el_jadida", "jorf_lasfar", "settat", "khouribga"), pipeline=True,
         viewport=(4.3, 1.6, 12.9, 6.9), lbl={"khouribga": (-0.55, -0.85)})
kx, ky = CAM_PIPE(-6.91, 32.88)
box(s, "flow_dot", "callout", kx - 0.13, ky - 0.13, 0.26, 0.26, kind="ellipse", fill=T["gold"])
s["actors"]["!!map_pipeline"]["g_in"] = dict(collapse=True)
FACTS = [("187 km", "en service depuis 2014"), ("≈ 38 Mt/an", "de capacité"), ("≈ 800 m", "de dénivelé, écoulement gravitaire")]
for j, (v, d) in enumerate(FACTS):
    text(s, f"s12_fact{j}", ML, 2.45 + j * 1.3, 3.6, 1.2, [[(v, {"bold": True, "color": T["gold"], "size": 30})],
                                                          [(d, {})]], size=17, color=T["muted"], spacing=1.0)
    anim(s, f"s12_fact{j}", 1300 + j * 180, 450)

# 13 — value chain (extruded cards) -------------------------------------------------------------
s = scene(chapter="04 · VALORISATION", notes=(
    "À Jorf Lasfar, la roche est transformée : attaque à l'acide sulfurique pour produire l'acide "
    "phosphorique, puis fabrication d'engrais comme le DAP, le MAP ou le TSP, exportés dans le monde entier."),
    dur=1200)
furniture(s, topo=(-1.6, -0.9, 1.3), glow=(9.0, 3.6, 7.6))
progress(s, 13)
title(s, "s13", "À Jorf Lasfar, la roche devient engrais")
VAL = [
    ("Roche phosphatée", "matière première lavée, issue de Khouribga"),
    ("Acide phosphorique", "attaque de la roche par l'acide sulfurique"),
    ("Engrais", "DAP, MAP, TSP… exportés dans le monde entier"),
]
vw = 3.45
for j, (t_, d) in enumerate(VAL):
    x, y = ML + 0.2 + j * (vw + 0.55), 4.25 - j * 0.85
    names = card(s, f"val{j}", x, y, vw, 2.3, t_, d, number=j + 1, title_size=20, extrude=True, inline_num=True)
    for n in names:
        anim(s, n, 200 + j * 260, 500)
    if j < 2:
        poly(s, f"val_arrow{j}", "card", [(x + vw + 0.1, y + 0.3), (x + vw + 0.45, y - 0.05)], line=T["gold"],
             lw=2.0, closed=False, arrow=True)
        anim(s, f"val_arrow{j}", 380 + j * 260, 300, "wipe")

# 14 — challenges ---------------------------------------------------------------------------------
s = scene(chapter="05 · ENJEUX", notes=(
    "Quatre enjeux : l'eau, ressource rare, consommée par les laveries ; l'énergie et le carbone ; la "
    "réhabilitation des terrains exploités ; et la protection d'un patrimoine fossile exceptionnel."), dur=1000)
furniture(s, topo=(-2.0, -1.2, 1.3), glow=(6.6, 4.4, 8.0), glow_alpha=0.8)
progress(s, 14)
title(s, "s14", "Quatre enjeux pour les décennies à venir")
ENJ = [
    ("Eau", "réduire la consommation des laveries et recycler"),
    ("Énergie", "décarboner l'extraction, le transport et la chimie"),
    ("Territoire", "réhabiliter les lanières remblayées"),
    ("Patrimoine", "protéger les gisements fossiles du pillage"),
]
gw, gh = (W - 2 * ML - 0.35) / 2, 1.62
for j, (t_, d) in enumerate(ENJ):
    x, y = ML + (j % 2) * (gw + 0.35), 2.6 + (j // 2) * (gh + 0.35)
    names = card(s, f"enj{j}", x, y, gw, gh, t_, d, number=j + 1, title_size=22, inline_num=True)
    for n in names:
        anim(s, n, 200 + j * 150, 450)

# 15 — synthesis pyramid ------------------------------------------------------------------------
s = scene(chapter="SYNTHÈSE", notes=(
    "Synthèse : une géologie exceptionnelle, une exploitation à grande échelle depuis plus d'un siècle, "
    "et une valorisation intégrée jusqu'aux engrais."), dur=1000)
furniture(s, topo=(-2.6, -1.0, 1.3), glow=(W / 2, 3.0, 7.0))
progress(s, 15)
title(s, "s15", "Une chaîne intégrée, de la mer fossile au marché mondial")
box(s, "pyr_top", "card", W / 2 - 3.2, 2.25, 6.4, 1.05, fill=T["gold"], kind="rrect", radius=0.12, shadow=True)
text(s, "pyr_top_t", W / 2 - 3.2, 2.25, 6.4, 1.05, "Ouled Abdoun : un pilier mondial du phosphate", band="cardtext",
     size=22, bold=True, color=T["bg"], align="c", anchor="m")
PYR = [("Géologie", "4 étages phosphatés, ≈ 25 Ma"), ("Exploitation", "ciel ouvert en lanières, depuis 1921"),
       ("Valorisation", "laverie, pipeline, engrais")]
pw = (W - 2 * ML - 2 * 0.35) / 3
for j, (t_, d) in enumerate(PYR):
    x = ML + j * (pw + 0.35)
    poly(s, f"pyr_link{j}", "card", [(W / 2, 3.3), (W / 2, 3.65), (x + pw / 2, 3.65), (x + pw / 2, 4.05)],
         line=T["line"], lw=1.25, closed=False)
    names = card(s, f"pyr{j}", x, 4.05, pw, 2.2, t_, d, title_size=22)
    for n in names + [f"!!pyr_link{j}"]:
        anim(s, n, 300 + j * 180, 450)

# 16 — end ------------------------------------------------------------------------------------------
s = scene(notes="Remerciements et questions. Les sources sont en bas de la diapositive.", dur=1300)
furniture(s, topo=(-2.4, -1.3, 1.35), glow=(W / 2, 3.2, 8.0), chrome=False)
p_tile(s, ML, 0.55, 1.0)
pic(s, "hero_block", "image", ASSETS / "hero_block.png", W / 2 - 2.6, 0.95, 5.2)
text(s, "end_title", 1.5, 4.6, W - 3.0, 1.05, "Merci", size=54, bold=True, align="c")
text(s, "end_sub", 1.5, 5.78, W - 3.0, 0.5, "Questions et discussion", size=22, color=T["muted"], align="c")
text(s, "end_src", 1.0, 6.55, W - 2.0, 0.6,
     "Sources : USGS, Mineral Commodity Summaries 2024 · OCP Group · Gheerbrant et al., PNAS 2009 (Eritherium)",
     size=14, color=T["muted"], align="c")
anim(s, "end_sub", 500, 500)
anim(s, "end_src", 800, 500)
s["loops"].append(("!!hero_block", "float", 5200, 0.012))
s["loops"].append(("!!bg_glow_bleed", "pulse", 4400, 0.05))

assert len(SCENES) == N_TOTAL

# ======================================================================== explicit exits
# KPI siblings leave the hero slide sideways (ppt-shared-element-hero: radial exit away from hero)
for k in ("kpi_area", "kpi_year", "kpi_pipe"):
    for suf in ("card", "value", "title", "desc"):
        SCENES[2]["actors"][f"!!{k}_{suf}"]["g_out"] = dict(dx=7.5, alpha=0.0, dy=0)
# map dives into the ground when geology starts: zoom further, fade
for name, p in list(SCENES[5]["actors"].items()):
    if name.startswith("!!map_"):
        p["g_out"] = dict(zoom=(CAM_BASIN(-6.91, 32.88), 2.2), alpha=0.0)
# hero block leaves title slide to the right
SCENES[1]["actors"]["!!hero_block"]["g_out"] = dict(dx=6.0, alpha=0.0, dy=0)
SCENES[9]["actors"]["!!hero_block"]["g_out"] = dict(dx=-7.0, alpha=0.0, dy=0)
SCENES[9]["actors"]["!!hero_block"]["g_in"] = dict(dx=-7.0, alpha=0.0, dy=0)
SCENES[15]["actors"]["!!hero_block"]["g_in"] = dict(dy=1.4, scale=0.8)


# ======================================================================== ghost generation
def ghost_props(p, mode):
    g = copy.deepcopy(p)
    spec = p.get("g_in" if mode == "in" else "g_out", {})
    g.pop("animated", None)
    g["is_ghost"] = True
    a = spec.get("alpha", 0.0)
    g["alpha"] = a
    dx = spec.get("dx", 0.0)
    dy = spec.get("dy", 0.35 if mode == "in" else -0.35)
    if g["kind"] == "free":
        pts = g["pts"]
        if spec.get("collapse"):
            g["pts"] = [pts[0]] * len(pts)
            g["alpha"] = spec.get("alpha", 1.0)
        elif "zoom" in spec:
            (fx, fy), z = spec["zoom"]
            g["pts"] = [(fx + (x - fx) * z, fy + (y - fy) * z) for x, y in pts]
        else:
            g["pts"] = [(x + dx, y + dy) for x, y in pts]
    else:
        if "zoom" in spec:
            (fx, fy), z = spec["zoom"]
            cx, cy = g["x"] + g["w"] / 2, g["y"] + g["h"] / 2
            ncx, ncy = fx + (cx - fx) * z, fy + (cy - fy) * z
            g["x"], g["y"] = ncx - g["w"] / 2, ncy - g["h"] / 2
        sc_ = spec.get("scale", 1.0)
        if sc_ != 1.0:
            cx, cy = g["x"] + g["w"] / 2, g["y"] + g["h"] / 2
            g["w"], g["h"] = g["w"] * sc_, g["h"] * sc_
            g["x"], g["y"] = cx - g["w"] / 2, cy - g["h"] / 2
        if "w" in spec:
            g["w"] = spec["w"]
        g["x"] += dx
        g["y"] += dy
    return g


orig = [set(sc["actors"]) for sc in SCENES]
for i in range(1, len(SCENES)):
    prev, cur = SCENES[i - 1], SCENES[i]
    for n in orig[i] - orig[i - 1]:
        if cur["actors"][n].get("animated"):
            continue
        if n not in prev["actors"]:
            prev["actors"][n] = ghost_props(cur["actors"][n], "in")
    for n in orig[i - 1] - orig[i]:
        if n not in cur["actors"]:
            cur["actors"][n] = ghost_props(prev["actors"][n], "out")


# ======================================================================== OOXML writers
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"


def E(tag, **attrs):
    el = etree.Element(qn(tag))
    for k, v in attrs.items():
        el.set(k, str(v))
    return el


def srgb(hexc, alpha=1.0):
    c = E("a:srgbClr", val=hexc)
    if alpha < 0.999:
        c.append(E("a:alpha", val=int(max(0, alpha) * 100000)))
    return c


def set_fill(spPr, p):
    a = p["alpha"]
    # remove existing fills
    for tag in ("a:solidFill", "a:gradFill", "a:noFill"):
        for el in spPr.findall(qn(tag)):
            spPr.remove(el)
    grad = p.get("grad")
    if grad:
        gf = E("a:gradFill", rotWithShape="1")
        gs = E("a:gsLst")
        if grad[0] == "radial":
            stops = [(0, grad[1], 1.0), (100000, grad[2], 1.0)]
        else:  # glow
            stops = [(0, grad[1], grad[2]), (25000, grad[1], grad[2] * 0.7), (50000, grad[1], grad[2] * 0.32),
                     (75000, grad[1], grad[2] * 0.1), (100000, grad[1], 0.0)]
        for pos, col, al in stops:
            g = E("a:gs", pos=pos)
            g.append(srgb(col, al * a))
            gs.append(g)
        gf.append(gs)
        path = E("a:path", path="circle")
        path.append(E("a:fillToRect", l=50000, t=50000, r=50000, b=50000))
        gf.append(path)
        fill = gf
    elif p.get("fill"):
        fill = E("a:solidFill")
        fill.append(srgb(p["fill"], a * p.get("fill_alpha", 1.0)))
    else:
        fill = E("a:noFill")
    # fill goes right after geometry
    geom = spPr.find(qn("a:prstGeom"))
    if geom is None:
        geom = spPr.find(qn("a:custGeom"))
    geom.addnext(fill)
    # line
    for el in spPr.findall(qn("a:ln")):
        spPr.remove(el)
    ln = E("a:ln", w=int(p.get("lw", 1.0) * 12700))
    if p.get("line"):
        sf = E("a:solidFill")
        sf.append(srgb(p["line"], a))
        ln.append(sf)
        ln.append(E("a:round"))
        if p.get("arrow"):
            ln.append(E("a:tailEnd", type="triangle", w="med", len="med"))
    else:
        ln.append(E("a:noFill"))
    fill.addnext(ln)
    # effects
    effs = []
    if p.get("shadow"):
        eff = E("a:effectLst")
        sh = E("a:outerShdw", blurRad=342900, dist=88900, dir=5400000, algn="t", rotWithShape="0")
        sh.append(srgb("000000", 0.45 * a))
        eff.append(sh)
        ln.addnext(eff)
        effs.append(eff)
    if p.get("extrude"):
        anchor = effs[-1] if effs else ln
        sc3 = E("a:scene3d")
        cam = E("a:camera", prst="perspectiveRelaxedModerately")
        cam.append(E("a:rot", lat=19800000, lon=1200000, rev=0))
        sc3.append(cam)
        sc3.append(E("a:lightRig", rig="threePt", dir="t"))
        anchor.addnext(sc3)
        sp3 = E("a:sp3d", extrusionH=228600, prstMaterial="matte")
        sp3.append(E("a:bevelT", w=25400, h=25400))
        ec = E("a:extrusionClr")
        ec.append(srgb(shade(T["surface"], -0.45), a))
        sp3.append(ec)
        sc3.addnext(sp3)


def write_text(shape, p):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[p["anchor"]]
    for i, para_runs in enumerate(p["runs"]):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[p["align"]]
        para.line_spacing = p["spacing"]
        for txt, st in para_runs:
            r = para.add_run()
            r.text = txt
            f = r.font
            f.name = st.get("font", p["font"])
            f.size = Pt(st.get("size", p["size"]))
            f.bold = st.get("bold", p["bold"])
            f.italic = st.get("italic", False)
            rPr = r._r.get_or_add_rPr()
            if "spc" in st:
                rPr.set("spc", str(st["spc"]))
            sf = E("a:solidFill")
            sf.append(srgb(st.get("color", p["color"]), p["alpha"]))
            rPr.insert(0, sf)
            latin = rPr.find(qn("a:latin"))
            if latin is not None:  # schema: solidFill must precede latin
                rPr.remove(latin)
                rPr.append(latin)


def emu(v):
    return Emu(int(round(v * 914400)))


def build_actor(slide, name, p):
    k = p["kind"]
    if k in ("rect", "rrect", "ellipse"):
        st = {"rect": MSO_SHAPE.RECTANGLE, "rrect": MSO_SHAPE.ROUNDED_RECTANGLE, "ellipse": MSO_SHAPE.OVAL}[k]
        shp = slide.shapes.add_shape(st, emu(p["x"]), emu(p["y"]), emu(max(p["w"], 0.01)), emu(max(p["h"], 0.01)))
        if k == "rrect":
            shp.adjustments[0] = p.get("radius", 0.1)
        set_fill(shp._element.spPr, p)
        shp.text_frame.text = ""
    elif k == "text":
        shp = slide.shapes.add_textbox(emu(p["x"]), emu(p["y"]), emu(p["w"]), emu(p["h"]))
        write_text(shp, p)
    elif k == "free":
        pts = [(int(x * 914400), int(y * 914400)) for x, y in p["pts"]]
        # avoid zero-size geometry for collapsed ghosts
        if len({pt for pt in pts}) == 1:
            pts = [(pts[0][0] + i * 300, pts[0][1] + i * 300) for i in range(len(pts))]
        fb = slide.shapes.build_freeform(pts[0][0], pts[0][1], scale=1.0)
        fb.add_line_segments(pts[1:], close=p["closed"])
        shp = fb.convert_to_shape()
        set_fill(shp._element.spPr, p)
    elif k == "pic":
        shp = slide.shapes.add_picture(p["path"], emu(p["x"]), emu(p["y"]), emu(p["w"]), emu(p["h"]))
        amt = p.get("pic_alpha", 1.0) * p["alpha"]
        if amt < 0.999:
            blip = shp._element.find(".//" + qn("a:blip"))
            blip.append(E("a:alphaModFix", amt=int(amt * 100000)))
    else:
        raise ValueError(k)
    if p.get("rot"):
        shp.rotation = p["rot"]
    shp.name = name
    return shp


# ------------------------------------------------------------------ timing (entrances + loops)
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


def entrance_xml(cid, spid, delay, dur, kind):
    filt = {"fade": "fade", "wipe": "wipe(left)", "wipe_up": "wipe(down)", "wipe_down": "wipe(up)"}[kind]
    preset = ("10", "0") if kind == "fade" else ("22", {"wipe": "8", "wipe_up": "4", "wipe_down": "1"}[kind])
    return (
        f'<p:par><p:cTn id="{cid}" presetID="{preset[0]}" presetClass="entr" presetSubtype="{preset[1]}" '
        f'fill="hold" grpId="0" nodeType="withEffect"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>'
        f'<p:childTnLst><p:set><p:cBhvr><p:cTn id="{cid + 1}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/>'
        f'</p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst>'
        f'<p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to>'
        f'</p:set><p:animEffect transition="in" filter="{filt}"><p:cBhvr><p:cTn id="{cid + 2}" dur="{dur}"/>'
        f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>'
    )


def float_xml(cid, spid, period, amp):
    return (
        f'<p:par><p:cTn id="{cid}" presetID="0" presetClass="path" presetSubtype="0" repeatCount="indefinite" '
        f'autoRev="1" fill="hold" nodeType="withEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
        f'<p:childTnLst><p:animMotion origin="layout" path="M 0 0 L 0 -{amp} E" pathEditMode="relative" '
        f'ptsTypes="AA"><p:cBhvr><p:cTn id="{cid + 1}" dur="{period // 2}" accel="50000" decel="50000" fill="hold"/>'
        f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>ppt_x</p:attrName>'
        f'<p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr></p:animMotion></p:childTnLst></p:cTn></p:par>'
    )


def build_timing(slide, sc, shapes_by_name):
    effects, cid, bld = [], 5, []
    for name, delay, dur, kind in sc["anims"]:
        shp = shapes_by_name[name]
        effects.append(entrance_xml(cid, shp.shape_id, delay, dur, kind))
        cid += 3
        if shp._element.tag == qn("p:sp"):
            bld.append(f'<p:bldP spid="{shp.shape_id}" grpId="0" animBg="1"/>')
    for name, kind, period, amp in sc["loops"]:
        shp = shapes_by_name[name]
        if kind == "float":
            effects.append(float_xml(cid, shp.shape_id, period, amp))
        else:
            effects.append(morph_kit._effect_xml(kind, shp.shape_id, period, 0, cid, amp))
        cid += 2
    if not effects:
        return
    xml = morph_kit._TIMING_TMPL.format(p=P_NS, effects="".join(effects))
    timing = etree.fromstring(xml)
    if bld:
        bl = etree.fromstring(f'<p:bldLst xmlns:p="{P_NS}">{"".join(bld)}</p:bldLst>')
        timing.append(bl)
    sld = slide._element
    anchor = None
    for el in sld:
        if el.tag in (qn("p:transition"), "{http://schemas.openxmlformats.org/markup-compatibility/2006}AlternateContent"):
            anchor = el
    (anchor if anchor is not None else sld.find(qn("p:clrMapOvr"))).addnext(timing)


def fade_transition(slide, dur=900):
    sld = slide._element
    tr = etree.fromstring(f'<p:transition xmlns:p="{P_NS}" spd="slow"><p:fade/></p:transition>')
    sld.find(qn("p:clrMapOvr")).addnext(tr)


# ======================================================================== build
def build(out):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    blank = prs.slide_layouts[6]
    order = sorted(REG, key=lambda n: REG[n])
    for i, sc in enumerate(SCENES):
        slide = prs.slides.add_slide(blank)
        by_name = {}
        for name in order:
            if name in sc["actors"]:
                by_name[name] = build_actor(slide, name, sc["actors"][name])
        assert_unique_actors(slide)
        if sc["morph"] and i > 0:
            d, s_, r = max_actor_delta(prs, prs.slides[i - 1], slide)
            ms = sc["dur"] or morph_duration(d, s_, r, prs)
            set_morph(slide, max(700, min(1400, ms)))
        else:
            fade_transition(slide)
        build_timing(slide, sc, by_name)
        if sc["notes"]:
            slide.notes_slide.notes_text_frame.text = sc["notes"]
    prs.core_properties.title = "Bassin phosphatier des Ouled Abdoun — Khouribga"
    prs.core_properties.language = "fr-FR"
    prs.save(out)
    return prs


if __name__ == "__main__":
    out = HERE / "Bassin_Ouled_Abdoun_Khouribga.pptx"
    prs = build(out)
    print("saved", out, len(prs.slides), "slides,", len(REG), "actors")
