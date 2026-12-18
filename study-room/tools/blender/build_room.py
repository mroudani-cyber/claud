"""Build the study room in Blender from the Poly Haven downloads.

    blender -b --python tools/blender/build_room.py -- [--out build/study_room.blend]

Everything is metric (1 unit = 1 m), Z up, front of every prop facing -Y
before placement. Surfaces that should read as 3D are real geometry:

* floor and plaster walls are dense grids pushed by the 16-bit Poly Haven
  displacement maps (sampled here in numpy, so the result exports to glTF
  and to any path tracer, not only to Cycles' render-time displacement);
* wainscot, rails, mouldings, baseboard, crown and the sash window are
  modelled joinery with bevelled edges, not a picture of panels.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.path.join(ROOT, "assets", "raw")
TEX = os.path.join(RAW, "textures")
MODELS = os.path.join(RAW, "models")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(ROOT, "build", "study_room.blend")
if "--out" in argv:
    OUT = os.path.abspath(argv[argv.index("--out") + 1])

# ---------------------------------------------------------------- room size
W, D, H = 5.0, 4.4, 3.1          # x width, y depth, ceiling height
X0, X1, Y0, Y1 = -W / 2, W / 2, -D / 2, D / 2
WAINSCOT_TOP = 0.95
WIN = dict(y0=-0.35, y1=0.95, z0=WAINSCOT_TOP, z1=2.62)  # window in the left wall (x = X0)
WALL_T = 0.28                    # wall thickness at the window reveal

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0


# ================================================================ materials
def tex_path(asset, key):
    d = os.path.join(TEX, asset)
    alias = {"diff": ("diff", "diffuse")}.get(key, (key,))
    for f in sorted(os.listdir(d)):
        if any(f"_{k}_" in f for k in alias):
            return os.path.join(d, f)
    raise FileNotFoundError(f"{asset}: {key}")


def load_image(path, color):
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = "sRGB" if color else "Non-Color"
    return img


def pbr_material(name, asset, tint=None, rough_mul=1.0, normal_strength=1.0, sheen=0.0, coat=0.0):
    """Principled BSDF fed straight by the Poly Haven maps.

    The node layout is the one Blender's glTF exporter understands, so the
    same material reaches the web build: albedo, roughness, OpenGL normal.
    A tint is baked into a copy of the albedo instead of a Mix node.
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    diff = nt.nodes.new("ShaderNodeTexImage")
    diff.image = load_image(tex_path(asset, "diff"), True)
    if tint is not None:
        diff.image = tinted_copy(diff.image, tint, f"{name}_albedo")
    nt.links.new(diff.outputs["Color"], bsdf.inputs["Base Color"])
    rough = nt.nodes.new("ShaderNodeTexImage")
    rough.image = load_image(tex_path(asset, "rough"), False)
    if rough_mul != 1.0:
        rough.image = scaled_copy(rough.image, rough_mul, f"{name}_rough")
    nt.links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    nor = nt.nodes.new("ShaderNodeTexImage")
    nor.image = load_image(tex_path(asset, "nor_gl"), False)
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = normal_strength
    nt.links.new(nor.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if sheen:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Sheen Roughness"].default_value = 0.4
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    return m


def _pixels(img):
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(img.size[1], img.size[0], 4)


def _new_image_like(img, name, data, color):
    out = bpy.data.images.new(name, img.size[0], img.size[1], alpha=False)
    out.colorspace_settings.name = "sRGB" if color else "Non-Color"
    out.pixels.foreach_set(data.ravel())
    out.filepath_raw = os.path.join(ROOT, "build", "textures", name + ".png")
    out.file_format = "PNG"
    os.makedirs(os.path.dirname(out.filepath_raw), exist_ok=True)
    out.save()
    return out


def tinted_copy(img, tint, name):
    # pixels are display-encoded sRGB in [0,1]; tint in linear -> convert
    px = _pixels(img).copy()
    lin = np.where(px[..., :3] <= 0.04045, px[..., :3] / 12.92, ((px[..., :3] + 0.055) / 1.055) ** 2.4)
    lin *= np.asarray(tint, dtype=np.float32)
    lin = np.clip(lin, 0.03 ** 2.2 * 0, 0.85)  # PBR albedo ceiling
    px[..., :3] = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return _new_image_like(img, name, px, True)


def scaled_copy(img, mul, name):
    px = _pixels(img).copy()
    px[..., :3] = np.clip(px[..., :3] * mul, 0.02, 1.0)
    return _new_image_like(img, name, px, False)


def flat_material(name, color, rough, metal=0.0, transmission=0.0, ior=1.5, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = transmission
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


MAT = {
    "floor": pbr_material("parquet", "herringbone_parquet", coat=0.35),
    # deep Victorian green over the plaster, ~0.12 linear albedo
    "plaster": pbr_material("wall_plaster_green", "plastered_wall_04", tint=(0.30, 0.42, 0.33), rough_mul=1.05),
    "ceiling": pbr_material("ceiling_plaster", "white_plaster_02", tint=(0.92, 0.88, 0.80)),
    "wood": pbr_material("joinery_mahogany", "dark_wood", coat=0.5),
    "panel": pbr_material("wainscot_panel", "wooden_panels", tint=(0.55, 0.42, 0.36)),
    "paint": flat_material("window_paint", (0.70, 0.67, 0.60), 0.38),
    "glass": flat_material("window_glass", (1, 1, 1), 0.0, transmission=1.0, ior=1.5),
    "outside": flat_material("exterior_shell", (0.05, 0.05, 0.05), 0.9),
}
# glass: let Cycles' sun reach the room (caustic-free thin pane)
GLASS_SHADOWLESS = []


# ================================================================ geometry
_disp_cache = {}


def disp_sampler(asset):
    if asset not in _disp_cache:
        img = bpy.data.images.load(tex_path(asset, "disp"), check_existing=True)
        img.colorspace_settings.name = "Non-Color"
        _disp_cache[asset] = _pixels(img)[..., 0].copy()
    hmap = _disp_cache[asset]
    hgt, wid = hmap.shape

    def sample(u, v):  # bilinear, wrapping, u/v arrays in texture tiles
        x = (u % 1.0) * wid - 0.5
        y = (v % 1.0) * hgt - 0.5
        x0 = np.floor(x).astype(int)
        y0 = np.floor(y).astype(int)
        fx, fy = x - x0, y - y0
        x0 %= wid
        y0 %= hgt
        x1 = (x0 + 1) % wid
        y1 = (y0 + 1) % hgt
        a = hmap[y0, x0] * (1 - fx) + hmap[y0, x1] * fx
        b = hmap[y1, x0] * (1 - fx) + hmap[y1, x1] * fx
        return a * (1 - fy) + b * fy

    return sample


def grid(name, origin, ax_u, ax_v, size_u, size_v, step, tile, mat, disp=None, disp_scale=0.0,
         holes=(), uv_offset=(0.0, 0.0), smooth=True):
    """A displaced grid in the plane origin + s*ax_u + t*ax_v.

    Normal = ax_u x ax_v. UVs are metres / tile so texel density is real-world.
    holes: list of (s0, s1, t0, t1) rectangles (metres) whose faces are dropped.
    Displacement fades to zero over 2 cm at the edges so seams close.
    """
    ax_u, ax_v = Vector(ax_u).normalized(), Vector(ax_v).normalized()
    n = ax_u.cross(ax_v)
    nu = max(1, round(size_u / step))
    nv = max(1, round(size_v / step))
    s = np.linspace(0, size_u, nu + 1)
    t = np.linspace(0, size_v, nv + 1)
    S, T = np.meshgrid(s, t)                       # (nv+1, nu+1)
    U = (S + uv_offset[0]) / tile
    V = (T + uv_offset[1]) / tile
    off = np.zeros_like(S)
    if disp:
        h = disp_sampler(disp)(U, V)
        fade = np.clip(np.minimum.reduce([S, size_u - S, T, size_v - T]) / 0.02, 0, 1)
        off = (h - 0.5) * disp_scale * fade
    o = Vector(origin)
    P = np.stack([o[i] + S * ax_u[i] + T * ax_v[i] + off * n[i] for i in range(3)], axis=-1)

    vid = np.arange((nu + 1) * (nv + 1)).reshape(nv + 1, nu + 1)
    quads = np.stack([vid[:-1, :-1], vid[:-1, 1:], vid[1:, 1:], vid[1:, :-1]], axis=-1).reshape(-1, 4)
    if holes:
        cs = (s[:-1] + s[1:]) / 2
        ct = (t[:-1] + t[1:]) / 2
        CS, CT = np.meshgrid(cs, ct)
        keep = np.ones_like(CS, dtype=bool)
        for (s0, s1, t0, t1) in holes:
            keep &= ~((CS > s0) & (CS < s1) & (CT > t0) & (CT < t1))
        quads = quads[keep.ravel()]

    me = bpy.data.meshes.new(name)
    verts = P.reshape(-1, 3)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(len(quads) * 4)
    me.loops.foreach_set("vertex_index", quads.astype(np.int32).ravel())
    me.polygons.add(len(quads))
    me.polygons.foreach_set("loop_start", (np.arange(len(quads)) * 4).astype(np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(quads), 4, np.int32))
    uv = me.uv_layers.new(name="UVMap")
    uvs = np.stack([U.ravel(), V.ravel()], -1)[quads.ravel()]
    uv.data.foreach_set("uv", uvs.astype(np.float32).ravel())
    me.update(calc_edges=True)
    me.validate()
    if smooth:
        me.shade_smooth()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


def box(name, lo, hi, mat, bevel=0.0, segments=2, tile=2.0, grain="x", parent_col=None, bevel_faces=None):
    """Axis-aligned box with optional bevel, box-mapped UVs in metres.

    grain: axis the wood grain runs along ('x', 'y' or 'z').
    """
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    lo, hi = Vector(lo), Vector(hi)
    size = hi - lo
    centre = (lo + hi) / 2
    for v in bm.verts:
        v.co = Vector((v.co.x * size.x, v.co.y * size.y, v.co.z * size.z)) + centre
    if bevel > 0:
        edges = bm.edges[:]
        if bevel_faces is not None:  # only edges of faces pointing these ways
            want = [Vector(d) for d in bevel_faces]
            edges = list({e for f in bm.faces if any(f.normal.dot(w) > 0.9 for w in want) for e in f.edges})
        bmesh.ops.bevel(bm, geom=edges, offset=min(bevel, min(size) * 0.49), segments=segments,
                        affect="EDGES", profile=0.5)
    _box_uv(bm, tile, grain)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    (parent_col or scene.collection).objects.link(ob)
    # keep hard 90 degree edges crisp while bevels shade smoothly
    mod = ob.modifiers.new("ws", "WEIGHTED_NORMAL")
    mod.keep_sharp = True
    return ob


def _box_uv(bm, tile, grain):
    uvl = bm.loops.layers.uv.verify()
    ax = {"x": 0, "y": 1, "z": 2}[grain]
    for f in bm.faces:
        nrm = f.normal
        major = max(range(3), key=lambda i: abs(nrm[i]))
        plane = [i for i in range(3) if i != major]
        # u follows the grain when the grain lies in this face
        if ax in plane:
            u_ax, v_ax = ax, [i for i in plane if i != ax][0]
        else:
            u_ax, v_ax = plane
        for l in f.loops:
            l[uvl].uv = (l.vert.co[u_ax] / tile, l.vert.co[v_ax] / tile)


# ---------------------------------------------------------------- shell
FLOOR_STEP, WALL_STEP = 0.01, 0.02
floor = grid("floor", (X0, Y0, 0), (1, 0, 0), (0, 1, 0), W, D, FLOOR_STEP, 3.4, MAT["floor"],
             disp="herringbone_parquet", disp_scale=0.003)
ceiling = grid("ceiling", (X0, Y1, H), (1, 0, 0), (0, -1, 0), W, D, 0.04, 1.0, MAT["ceiling"],
               disp="white_plaster_02", disp_scale=0.002)

# upper walls (plaster above the wainscot); normals point into the room
UPPER_H = H - WAINSCOT_TOP
walls = {
    # name: origin, u axis, length
    "wall_back": ((X0, Y1, WAINSCOT_TOP), (1, 0, 0), W),
    "wall_right": ((X1, Y1, WAINSCOT_TOP), (0, -1, 0), D),
    "wall_front": ((X1, Y0, WAINSCOT_TOP), (-1, 0, 0), W),
    "wall_left": ((X0, Y0, WAINSCOT_TOP), (0, 1, 0), D),
}
u_off = 0.0
for name, (orig, ax_u, length) in walls.items():
    holes = []
    if name == "wall_left":
        holes = [(WIN["y0"] - Y0, WIN["y1"] - Y0, 0.0, WIN["z1"] - WAINSCOT_TOP)]
    # ax_u x (0,0,1) must point into the room -> flip v when needed
    nrm = Vector(ax_u).cross(Vector((0, 0, 1)))
    into = Vector((0, 0, 0)) - Vector((orig[0], orig[1], 0))
    if nrm.dot(into) > 0:
        grid(name, orig, ax_u, (0, 0, 1), length, UPPER_H, WALL_STEP, 3.2, MAT["plaster"],
             disp="plastered_wall_04", disp_scale=0.006, holes=holes, uv_offset=(u_off, 0))
    else:
        o = Vector(orig) + Vector((0, 0, UPPER_H))
        hl = [(s0, s1, UPPER_H - t1, UPPER_H - t0) for (s0, s1, t0, t1) in holes]
        grid(name, o, ax_u, (0, 0, -1), length, UPPER_H, WALL_STEP, 3.2, MAT["plaster"],
             disp="plastered_wall_04", disp_scale=0.006, holes=hl, uv_offset=(u_off, 0))
    u_off += length

# light-tight exterior shell (dark, outside the walls) with the window cut out
EXT = 0.30
shell = []
shell.append(box("shell_back", (X0 - EXT, Y1 + 0.001, -0.1), (X1 + EXT, Y1 + EXT, H + EXT), MAT["outside"]))
shell.append(box("shell_front", (X0 - EXT, Y0 - EXT, -0.1), (X1 + EXT, Y0 - 0.001, H + EXT), MAT["outside"]))
shell.append(box("shell_right", (X1 + 0.001, Y0, -0.1), (X1 + EXT, Y1, H + EXT), MAT["outside"]))
shell.append(box("shell_floor", (X0 - EXT, Y0 - EXT, -0.2), (X1 + EXT, Y1 + EXT, -0.004), MAT["outside"]))
shell.append(box("shell_roof", (X0 - EXT, Y0 - EXT, H + 0.004), (X1 + EXT, Y1 + EXT, H + EXT), MAT["outside"]))
# left wall pieces around the window opening (the real wall thickness)
lx0, lx1 = X0 - WALL_T, X0 - 0.001
for nm, lo, hi in [
    ("shell_left_a", (lx0, Y0, -0.1), (lx1, WIN["y0"], H)),
    ("shell_left_b", (lx0, WIN["y1"], -0.1), (lx1, Y1, H)),
    ("shell_left_sill", (lx0, WIN["y0"], -0.1), (lx1, WIN["y1"], WIN["z0"])),
    ("shell_left_head", (lx0, WIN["y0"], WIN["z1"]), (lx1, WIN["y1"], H)),
]:
    shell.append(box(nm, lo, hi, MAT["outside"]))

# window reveal (plaster returns into the thickness of the wall)
rv = 0.002
grid("reveal_head", (X0, WIN["y0"], WIN["z1"]), (0, 1, 0), (-1, 0, 0), WIN["y1"] - WIN["y0"], WALL_T, 0.02, 3.2,
     MAT["ceiling"])
grid("reveal_left", (X0 - WALL_T, WIN["y0"], WIN["z0"]), (1, 0, 0), (0, 0, 1), WALL_T, WIN["z1"] - WIN["z0"], 0.02,
     3.2, MAT["ceiling"])
grid("reveal_right", (X0, WIN["y1"], WIN["z0"]), (-1, 0, 0), (0, 0, 1), WALL_T, WIN["z1"] - WIN["z0"], 0.02,
     3.2, MAT["ceiling"])

# ---------------------------------------------------------------- joinery
J = bpy.data.collections.new("joinery")
scene.collection.children.link(J)
BASE_H, RAIL_H = 0.17, 0.09
PROUD = 0.022      # frame stands off the wall
PANEL_PROUD = 0.014


def wall_frame(origin, ax_u, length, inward, skip=()):
    """Wainscot along one wall: backing, rails, stiles, raised panels, cap.

    origin: wall start at floor level; ax_u: unit along the wall; inward:
    unit normal into the room. Boxes are built in wall space then mapped.
    """
    o, u, n = Vector(origin), Vector(ax_u), Vector(inward)
    up = Vector((0, 0, 1))

    def wbox(name, s0, s1, z0, z1, d0, d1, mat, bevel=0.0, grain="u", seg=2, front_only=False):
        # wall-space (s along wall, z up, d into room) -> world AABB (walls are axis aligned)
        c = [o + u * s + up * z + n * d for s in (s0, s1) for z in (z0, z1) for d in (d0, d1)]
        lo = Vector((min(p.x for p in c), min(p.y for p in c), min(p.z for p in c)))
        hi = Vector((max(p.x for p in c), max(p.y for p in c), max(p.z for p in c)))
        g = "z" if grain == "z" else ("x" if abs(u.x) > 0.5 else "y")
        bf = [tuple(n)] if front_only else None
        return box(name, lo, hi, mat, bevel=bevel, segments=seg, grain=g, parent_col=J, bevel_faces=bf)

    nm = f"wc{abs(hash((tuple(o), tuple(u)))) % 1000}"
    wbox(nm + "_back", 0, length, 0, WAINSCOT_TOP, 0.0, 0.006, MAT["panel"])
    wbox(nm + "_base", 0, length, 0, BASE_H, 0.006, PROUD + 0.012, MAT["wood"], bevel=0.006, seg=3, front_only=True)
    wbox(nm + "_plinth", 0, length, BASE_H, BASE_H + 0.02, 0.006, PROUD + 0.006, MAT["wood"], bevel=0.008, seg=3,
         front_only=True)
    wbox(nm + "_rail_lo", 0, length, BASE_H + 0.02, BASE_H + 0.02 + RAIL_H, 0.006, PROUD, MAT["wood"], bevel=0.003)
    top_rail_z0 = WAINSCOT_TOP - 0.05 - RAIL_H
    wbox(nm + "_rail_hi", 0, length, top_rail_z0, WAINSCOT_TOP - 0.05, 0.006, PROUD, MAT["wood"], bevel=0.003)
    # chair-rail cap: a rounded nosing that overhangs the frame
    wbox(nm + "_cap", 0, length, WAINSCOT_TOP - 0.05, WAINSCOT_TOP, 0.006, PROUD + 0.03, MAT["wood"], bevel=0.016,
         seg=5, front_only=True)
    # bays
    stile = 0.085
    bays = max(1, round((length - stile) / 0.62))
    bay_w = (length - stile) / bays
    z_lo, z_hi = BASE_H + 0.02 + RAIL_H, top_rail_z0
    for i in range(bays + 1):
        s = i * bay_w
        wbox(f"{nm}_stile{i}", s, s + stile, z_lo, z_hi, 0.006, PROUD, MAT["wood"], bevel=0.003, grain="z")
    for i in range(bays):
        s0, s1 = i * bay_w + stile, (i + 1) * bay_w
        if any(a <= (s0 + s1) / 2 <= b for a, b in skip):
            continue
        m = 0.018  # gap between frame and raised field
        wbox(f"{nm}_panel{i}", s0 + m, s1 - m, z_lo + m, z_hi - m, 0.006, PANEL_PROUD, MAT["wood"], bevel=0.022,
             seg=4, grain="z", front_only=True)


wall_frame((X0, Y1, 0), (1, 0, 0), W, (0, -1, 0))   # back
wall_frame((X1, Y1, 0), (0, -1, 0), D, (-1, 0, 0))  # right
wall_frame((X1, Y0, 0), (-1, 0, 0), W, (0, 1, 0))   # front
wall_frame((X0, Y0, 0), (0, 1, 0), D, (1, 0, 0))    # left

# crown moulding: stepped cove at the ceiling line, four runs
for nm, lo, hi in [
    ("crown_back", (X0, Y1 - 0.06, H - 0.12), (X1, Y1, H)),
    ("crown_front", (X0, Y0, H - 0.12), (X1, Y0 + 0.06, H)),
    ("crown_left", (X0, Y0, H - 0.12), (X0 + 0.06, Y1, H)),
    ("crown_right", (X1 - 0.06, Y0, H - 0.12), (X1, Y1, H)),
]:
    box(nm, lo, hi, MAT["paint"], bevel=0.05, segments=8, parent_col=J,
        bevel_faces=[(0, 0, -1)])
for nm, lo, hi in [
    ("crown2_back", (X0, Y1 - 0.085, H - 0.16), (X1, Y1, H - 0.14)),
    ("crown2_front", (X0, Y0, H - 0.16), (X1, Y0 + 0.085, H - 0.14)),
    ("crown2_left", (X0, Y0, H - 0.16), (X0 + 0.085, Y1, H - 0.14)),
    ("crown2_right", (X1 - 0.085, Y0, H - 0.16), (X1, Y1, H - 0.14)),
]:
    box(nm, lo, hi, MAT["paint"], bevel=0.008, segments=3, parent_col=J)

# ---------------------------------------------------------------- window
WJ = bpy.data.collections.new("window")
scene.collection.children.link(WJ)
wy0, wy1, wz0, wz1 = WIN["y0"], WIN["y1"], WIN["z0"], WIN["z1"]
xin = X0 - 0.11   # sash plane, set back into the reveal
F = 0.07          # frame member width


def wpaint(name, lo, hi, bevel=0.004):
    return box(name, lo, hi, MAT["paint"], bevel=bevel, segments=2, parent_col=WJ)


# stone-like painted sill board with nosing into the room
box("sill", (X0 - WALL_T, wy0 - 0.06, wz0 - 0.035), (X0 + 0.05, wy1 + 0.06, wz0), MAT["wood"], bevel=0.012,
    segments=4, parent_col=WJ, grain="y")
# architrave around the opening on the room side
for nm, lo, hi in [
    ("arch_l", (X0, wy0 - 0.11, wz0), (X0 + 0.025, wy0, wz1 + 0.11)),
    ("arch_r", (X0, wy1, wz0), (X0 + 0.025, wy1 + 0.11, wz1 + 0.11)),
    ("arch_t", (X0, wy0 - 0.11, wz1), (X0 + 0.025, wy1 + 0.11, wz1 + 0.11)),
]:
    box(nm, lo, hi, MAT["wood"], bevel=0.008, segments=3, parent_col=WJ, grain="z" if nm != "arch_t" else "y")
# outer frame in the reveal
wpaint("wf_l", (xin - 0.05, wy0, wz0), (xin + 0.05, wy0 + 0.04, wz1))
wpaint("wf_r", (xin - 0.05, wy1 - 0.04, wz0), (xin + 0.05, wy1, wz1))
wpaint("wf_t", (xin - 0.05, wy0, wz1 - 0.04), (xin + 0.05, wy1, wz1))
wpaint("wf_b", (xin - 0.05, wy0, wz0), (xin + 0.05, wy1, wz0 + 0.03))
# two sashes (lower one in front), each 2 x 3 panes
mid = (wz0 + wz1) / 2
for si, (z0, z1, dx) in enumerate([(wz0 + 0.03, mid + 0.025, 0.03), (mid - 0.025, wz1 - 0.04, -0.03)]):
    x = xin + dx
    sy0, sy1 = wy0 + 0.04, wy1 - 0.04
    wpaint(f"sash{si}_l", (x - 0.024, sy0, z0), (x + 0.024, sy0 + F, z1))
    wpaint(f"sash{si}_r", (x - 0.024, sy1 - F, z0), (x + 0.024, sy1, z1))
    wpaint(f"sash{si}_t", (x - 0.022, sy0, z1 - F * 0.7), (x + 0.022, sy1, z1))
    wpaint(f"sash{si}_b", (x - 0.022, sy0, z0), (x + 0.022, sy1, z0 + F * (1.3 if si == 0 else 0.7)))
    # glazing bars
    iy0, iy1 = sy0 + F, sy1 - F
    iz0, iz1 = z0 + F * (1.3 if si == 0 else 0.7), z1 - F * 0.7
    for k in (1, 2):
        yy = iy0 + (iy1 - iy0) * k / 3
        wpaint(f"sash{si}_bar_v{k}", (x - 0.014, yy - 0.011, iz0), (x + 0.014, yy + 0.011, iz1), bevel=0.003)
    zz = (iz0 + iz1) / 2
    wpaint(f"sash{si}_bar_h", (x - 0.014, iy0, zz - 0.011), (x + 0.014, iy1, zz + 0.011), bevel=0.003)
    g = box(f"glass{si}", (x - 0.002, iy0, iz0), (x + 0.002, iy1, iz1), MAT["glass"], parent_col=WJ)
    GLASS_SHADOWLESS.append(g)

for g in GLASS_SHADOWLESS:
    g.visible_shadow = False

# ---------------------------------------------------------------- hand-knotted rug
# Maps come from tools/rug.py. The pile is real geometry: knots, carved
# grooves and the selvedge cord displace a 5 mm grid; the normal map adds
# the per-knot detail below that. The cloth also lies a little unevenly.
RUG_L, RUG_W, RUG_C = 2.60, 1.85, (-0.25, 0.15)
RUG_PILE, RUG_BACK, RUG_STEP = 0.010, 0.003, 0.005
RTEX = os.path.join(ROOT, "build", "textures")


def rug_material():
    m = bpy.data.materials.new("rug_wool")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    for key, sock, color in (("albedo", "Base Color", True), ("rough", "Roughness", False)):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = load_image(os.path.join(RTEX, f"rug_{key}.png"), color)
        nt.links.new(t.outputs["Color"], b.inputs[sock])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = load_image(os.path.join(RTEX, "rug_normal.png"), False)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Sheen Weight"].default_value = 0.45    # wool fibres catch grazing light
    b.inputs["Sheen Roughness"].default_value = 0.45
    b.inputs["Sheen Tint"].default_value = (0.75, 0.45, 0.35, 1)
    return m


def build_rug():
    img = load_image(os.path.join(RTEX, "rug_height.png"), False)
    hmap = _pixels(img)[..., 0].copy()
    hh, hw = hmap.shape
    nu, nv = round(RUG_L / RUG_STEP), round(RUG_W / RUG_STEP)
    U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
    xi = np.clip(U * (hw - 1), 0, hw - 1)
    yi = np.clip(V * (hh - 1), 0, hh - 1)
    x0, y0 = np.floor(xi).astype(int), np.floor(yi).astype(int)
    x1, y1 = np.minimum(x0 + 1, hw - 1), np.minimum(y0 + 1, hh - 1)
    fx, fy = xi - x0, yi - y0
    h = (hmap[y0, x0] * (1 - fx) + hmap[y0, x1] * fx) * (1 - fy) + (hmap[y1, x0] * (1 - fx) + hmap[y1, x1] * fx) * fy
    X = RUG_C[0] - RUG_L / 2 + U * RUG_L
    Y = RUG_C[1] - RUG_W / 2 + V * RUG_W
    # cloth: soft lumps where it has been walked on and pushed, lifting off the floor a little
    rng = np.random.default_rng(3)
    lump = np.zeros_like(U)
    for _ in range(9):
        cx, cy = rng.uniform(0.1, 0.9), rng.uniform(0.1, 0.9)
        sx, sy = rng.uniform(0.06, 0.16), rng.uniform(0.05, 0.14)
        lump += rng.uniform(0.0015, 0.0045) * np.exp(-(((U - cx) / sx) ** 2 + ((V - cy) / sy) ** 2))
    # the corner nearest the armchair has curled up slightly
    lump += 0.012 * np.exp(-(((U - 0.0) / 0.06) ** 2 + ((V - 0.0) / 0.08) ** 2))
    Z = RUG_BACK + RUG_PILE * h + lump
    # rolled bound edge: the outermost 6 mm slope down to the floor
    d_edge = np.minimum.reduce([U * RUG_L, (1 - U) * RUG_L, V * RUG_W, (1 - V) * RUG_W])
    roll = np.clip(d_edge / 0.006, 0, 1)
    Z = 0.0018 + (Z - 0.0018) * np.sqrt(roll)
    P = np.stack([X, Y, Z], -1)
    vid = np.arange((nu + 1) * (nv + 1)).reshape(nv + 1, nu + 1)
    quads = np.stack([vid[:-1, :-1], vid[:-1, 1:], vid[1:, 1:], vid[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("rug")
    me.vertices.add(len(P.reshape(-1, 3)))
    me.vertices.foreach_set("co", P.reshape(-1, 3).astype(np.float32).ravel())
    me.loops.add(len(quads) * 4)
    me.loops.foreach_set("vertex_index", quads.astype(np.int32).ravel())
    me.polygons.add(len(quads))
    me.polygons.foreach_set("loop_start", (np.arange(len(quads)) * 4).astype(np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(quads), 4, np.int32))
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.stack([U.ravel(), V.ravel()], -1)[quads.ravel()].astype(np.float32).ravel())
    me.update(calc_edges=True)
    me.validate()
    me.shade_smooth()
    me.materials.append(rug_material())
    ob = bpy.data.objects.new("rug", me)
    scene.collection.objects.link(ob)
    return ob, (lambda u, v: float(Z[int(round(v * nv)), int(round(u * nu))]))


def build_fringe(rug_z):
    """Knotted warp tassels at both short ends: real tubes, two strands each."""
    cu = bpy.data.curves.new("fringe", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0011
    cu.bevel_resolution = 1
    cu.resolution_u = 3
    cu.use_fill_caps = True
    rng = np.random.default_rng(11)
    knots = []
    n = int(RUG_W / 0.021)
    for end in (-1, 1):
        x_end = RUG_C[0] + end * RUG_L / 2
        for i in range(n):
            y = RUG_C[1] - RUG_W / 2 + (i + 0.5 + rng.uniform(-0.15, 0.15)) * RUG_W / n
            u = 0.0 if end < 0 else 1.0
            z0 = 0.0035
            knots.append((x_end + end * 0.004, y, z0))
            length = rng.uniform(0.055, 0.080)
            for strand in (-1, 1):
                sp = cu.splines.new("POLY")
                pts = 7
                sp.points.add(pts - 1)
                ang = rng.uniform(-0.25, 0.25) + strand * 0.06
                wob = rng.uniform(0, 6.28)
                for k in range(pts):
                    t = k / (pts - 1)
                    px = x_end + end * (0.002 + t * length * math.cos(ang))
                    py = y + strand * 0.0012 + t * length * math.sin(ang) + 0.003 * t * math.sin(wob + t * 5)
                    # leaves the rug at pile height, drops and lies on the floor
                    pz = 0.0014 + (z0 - 0.0014) * max(0.0, 1 - t * 3.5)
                    sp.points[k].co = (px, py, pz, 1)
    ob = bpy.data.objects.new("fringe", cu)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    wool = flat_material("fringe_wool", (0.62, 0.56, 0.45), 0.9)
    wb = wool.node_tree.nodes["Principled BSDF"]
    wb.inputs["Sheen Weight"].default_value = 1.0
    wb.inputs["Sheen Roughness"].default_value = 0.5
    ob.data.materials.clear()
    ob.data.materials.append(wool)
    # the knot where each pair of warps is tied off
    bm = bmesh.new()
    for (kx, ky, kz) in knots:
        r = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.0028)
        for v in r["verts"]:
            v.co = Vector((kx + v.co.x * 1.3, ky + v.co.y, kz + v.co.z * 0.8))
    km = bpy.data.meshes.new("fringe_knots")
    bm.to_mesh(km)
    bm.free()
    km.materials.append(wool)
    km.shade_smooth()
    ko = bpy.data.objects.new("fringe_knots", km)
    scene.collection.objects.link(ko)
    return ob


rug, rug_z = build_rug()
build_fringe(rug_z)


# ================================================================ props
PROPS = bpy.data.collections.new("props")
scene.collection.children.link(PROPS)


def import_asset(asset, keep=None):
    path = os.path.join(MODELS, asset, f"{asset}.gltf")
    processed = os.path.join(RAW, "..", "processed", f"{asset}.glb")
    if os.path.exists(processed):   # decimated by tools/blender/process_assets.py
        path = processed
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    if keep:
        for o in list(new):
            if o.type == "MESH" and not any(k in o.name for k in keep):
                bpy.data.objects.remove(o)
        new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(asset, None)
    PROPS.objects.link(root)
    for o in new:
        for c in o.users_collection:
            c.objects.unlink(o)
        PROPS.objects.link(o)
        if o.parent is None:
            o.parent = root
    return root


def world_bbox(root):
    bpy.context.view_layer.update()
    pts = []
    for o in root.children_recursive:
        if o.type == "MESH":
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def place(asset, at, rot=0.0, keep=None, scale=1.0, against=None, z=None, gap=0.01):
    """at: (x, y) centre; rot: degrees about Z (0 = front faces -Y).

    against: 'back' | 'right' | 'left' | 'front' pushes the prop's bbox
    flush to that wall (plus gap). z: floor height of the prop's base.
    """
    r = import_asset(asset, keep)
    r.rotation_euler = (0, 0, math.radians(rot))
    r.scale = (scale, scale, scale)
    r.location = (at[0], at[1], 0)
    lo, hi = world_bbox(r)
    dx = at[0] - (lo.x + hi.x) / 2
    dy = at[1] - (lo.y + hi.y) / 2
    dz = (z if z is not None else 0.0) - lo.z
    if against == "back":
        dy = (Y1 - PROUD - 0.03 - gap) - hi.y
    elif against == "right":
        dx = (X1 - PROUD - 0.03 - gap) - hi.x
    elif against == "left":
        dx = (X0 + PROUD + 0.03 + gap) - lo.x
    r.location = (at[0] + dx, at[1] + dy, dz)
    bpy.context.view_layer.update()
    return r


def top_of(root):
    return world_bbox(root)[1].z


console = place("ClassicConsole_01", (0.35, 0), against="back")
clock = place("mantel_clock_01", (0.62, 0), z=top_of(console), against="back", gap=0.08)
candles = place("brass_candleholders", (-0.18, 0), keep=["brass_candleholder_03"], z=top_of(console),
                against="back", gap=0.10)
painting = place("fancy_picture_frame_02", (0.35, 0), z=1.30, against="back", gap=-0.02, scale=1.25)

cabinet = place("vintage_cabinet_01", (0, 0.05), rot=-90, against="right")
bust = place("marble_bust_01", (0, 0.35), rot=-110, z=top_of(cabinet), against="right", gap=0.12)

gclock = place("vintage_grandfather_clock_01", (1.95, 1.65), rot=-30)

table = place("gothic_coffee_table", (-0.25, 0.15), rot=0, scale=0.72)
chess = place("chess_set", (-0.42, 0.2), rot=8, z=top_of(table) - 0.004)
tea = place("tea_set_01", (0.05, 0.3), keep=["teapot", "cup_small_01", "saucer_circular_03", "sugar"],
            rot=-15, z=top_of(table) - 0.004, scale=0.95)

arm = place("ArmChair_01", (-1.40, -0.66), rot=-55)
pillow = place("throw_pillows_01", (-1.42, -0.63), keep=["pillow01"], rot=-55, z=0.47, scale=0.82)
green = place("GreenChair_01", (0.85, 0.45), rot=105)
ottoman = place("Ottoman_01", (-0.45, -1.45), rot=20, scale=0.85)

night = place("ClassicNightstand_01", (-1.95, 0.75), rot=90, against="left", gap=0.02)
lamp = place("vintage_oil_lamp", (-1.95, 0.75), z=top_of(night))

vase = place("ceramic_vase_03", (-1.95, 1.75), scale=1.0)
plant = place("anthurium_botany_01", (-1.95, 1.75), keep=["anthurium_botany_01_a"], z=top_of(vase) - 0.12,
              scale=1.6)
books = place("book_encyclopedia_set_01", (1.55, 0.05), rot=-90, against="right", gap=0.07, z=0.0)

# ---------------------------------------------------------------- garden
# Real geometry outside the window: the HDRI is only the far sky now.
GROUND_Z = -0.35
garden_mat = pbr_material("leaf_litter", "forest_leaves_02")
grid("garden_ground", (-16.0, -9.0, GROUND_Z), (1, 0, 0), (0, 1, 0), 16.0 + X0 - WALL_T - 0.32, 18.0, 0.05, 2.0,
     garden_mat, disp="forest_leaves_02", disp_scale=0.05)
# window-side flower bed edge so the wall meets the ground
box("garden_plinth", (X0 - WALL_T - 0.32, Y0 - EXT, GROUND_Z - 0.2), (X0 - WALL_T + 0.02, Y1 + EXT, -0.1),
    MAT["outside"])


def place_out(asset, at, rot=0.0, scale=1.0, keep=None, sink=0.02):
    r = place(asset, at, rot=rot, scale=scale, keep=keep, z=GROUND_Z - sink)
    return r


place_out("jacaranda_tree", (-10.5, -4.5), rot=40, scale=0.55)
place_out("boulder_01", (-4.6, 1.9), rot=70, scale=0.9, sink=0.18)
place_out("dead_tree_trunk", (-5.4, -1.2), rot=-25, sink=0.06)
for i, (x, y, r) in enumerate([(-3.6, 0.7, 10), (-3.9, -0.6, 80), (-5.9, 1.2, 140)]):
    place_out("rock_07", (x, y), rot=r, scale=1.6, sink=0.03)
for i, (x, y, r) in enumerate([(-3.35, 0.2, 0), (-3.5, 1.4, 120), (-4.2, -1.8, 200)]):
    place_out("fern_02", (x, y), rot=r, scale=0.9, keep=["fern_02_a", "fern_02_c"][i % 2:i % 2 + 1])
for i, (x, y, r) in enumerate([(-3.8, 2.6, 30), (-4.6, 0.2, 90), (-6.4, -0.4, 10), (-3.4, -1.3, 60)]):
    place_out("grass_bermuda_01", (x, y), rot=r, scale=1.4)

chand = place("Chandelier_02", (-0.25, 0.15), scale=1.0)
lo, hi = world_bbox(chand)
chand.location.z += (H - 0.005) - hi.z
bpy.context.view_layer.update()

# ================================================================ lighting
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]
env = wn.nodes.new("ShaderNodeTexEnvironment")
hdr = sorted(f for f in os.listdir(os.path.join(RAW, "hdris")) if "_4k" in f)[0]
env.image = bpy.data.images.load(os.path.join(RAW, "hdris", hdr))
mapping = wn.nodes.new("ShaderNodeMapping")
coord = wn.nodes.new("ShaderNodeTexCoord")
wn.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
wn.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
wn.links.new(env.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0

# find the HDRI's sun and turn the dome so it shines in through the window
px = _pixels(env.image)[..., :3].sum(-1)
iy, ix = np.unravel_index(np.argmax(px), px.shape)
hgt, wid = px.shape
u, v = (ix + 0.5) / wid, (iy + 0.5) / hgt
hdr_az = (u - 0.5) * 2 * math.pi          # Blender: u=0.5 looks down -X... see below
hdr_el = (v - 0.5) * math.pi
SUN_AZ = math.radians(172.0)               # direction *towards* the sun, from +X counter-clockwise
SUN_EL = math.radians(32.0)
# Blender equirect: dir = (-cos(el)cos(phi), cos(el)sin(phi)... ) with phi = 2pi(u-0.5)
# pixel azimuth measured from -X turning toward +Y? Solve numerically instead:


def env_dir(uu, vv, rot):
    phi = (uu - 0.5) * 2 * math.pi
    th = (vv - 0.5) * math.pi
    d = Vector((-math.cos(th) * math.cos(phi), -math.cos(th) * math.sin(phi), math.sin(th)))
    return Matrix.Rotation(rot, 3, "Z") @ d


target = Vector((math.cos(SUN_EL) * math.cos(SUN_AZ), math.cos(SUN_EL) * math.sin(SUN_AZ), math.sin(SUN_EL)))
best = max((env_dir(u, v, math.radians(a)).dot(target), a) for a in range(0, 360))
mapping.inputs["Rotation"].default_value[2] = math.radians(best[1])
print(f"HDRI sun at u={u:.3f} v={v:.3f} (el {math.degrees(hdr_el):.1f} deg); dome rotated {best[1]} deg")

sun_data = bpy.data.lights.new("sun", "SUN")
sun_data.energy = 8.0
sun_data.angle = math.radians(1.2)
sun_data.color = (1.0, 0.80, 0.60)   # ~3600 K late-afternoon
sun = bpy.data.objects.new("sun", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (-target).to_track_quat("-Z", "Y").to_euler()

# warm practicals: oil lamp flame and the chandelier's six shades
def point(name, loc, watts, color, radius=0.02):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = watts
    ld.color = color
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    scene.collection.objects.link(ob)
    return ob


lo, hi = world_bbox(lamp)
point("lamp_flame", ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + (hi.z - lo.z) * 0.62), 18, (1.0, 0.62, 0.30),
      radius=0.015)
lo, hi = world_bbox(chand)
cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
ring = (hi.x - lo.x) / 2 * 0.78
for k in range(6):
    a = k * math.pi / 3 + math.radians(15)
    point(f"chand_bulb{k}", (cx + ring * math.cos(a), cy + ring * math.sin(a), lo.z + (hi.z - lo.z) * 0.22), 9,
          (1.0, 0.70, 0.42), radius=0.03)

# ================================================================ camera
cam_d = bpy.data.cameras.new("camera")
cam_d.lens = 26
cam_d.sensor_width = 36
cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 5.6
cam = bpy.data.objects.new("camera", cam_d)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (1.95, -1.95, 1.42)
look = Vector((-1.0, 0.85, 0.62))
cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_d.dof.focus_distance = (Vector((-0.35, 0.2, 0.6)) - cam.location).length

# ================================================================ render
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 256
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.02
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.max_bounces = 10
scene.cycles.diffuse_bounces = 5
scene.cycles.glossy_bounces = 4
scene.cycles.transmission_bounces = 8
scene.cycles.sample_clamp_indirect = 8.0
scene.cycles.blur_glossy = 1.0
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 1.0

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in scene.objects if o.type == "MESH")
print(f"saved {OUT}  ({tris:,} triangles)")
