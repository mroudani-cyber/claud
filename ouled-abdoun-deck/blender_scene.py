"""Blender (bpy 4.2) scene for the Ouled Abdoun deck.

Run with a Python 3.11 env that has `bpy` installed:
    python blender_scene.py hero      -> assets/hero3d.png          (transparent, ray-traced cutaway)
    python blender_scene.py layers    -> assets/layer_<k>.png       (one render per stratum, ortho camera)
    python blender_scene.py video     -> assets/flyover/####.png    (frames for the title-slide loop)
"""
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np

HERE = Path(__file__).parent
ASSETS = HERE / "assets"
ASSETS.mkdir(exist_ok=True)

# Real-world-ish stratigraphy colours (bottom -> top), heights normalised 0..1 of block
BANDS = [
    ("l0", 0.00, 0.22, (0.16, 0.14, 0.13)),   # substratum marno-calcaire (Crétacé sup.)
    ("l1", 0.22, 0.33, (0.50, 0.33, 0.15)),   # Maastrichtien — phosphates sableux
    ("m1", 0.33, 0.37, (0.62, 0.58, 0.50)),   # marnes
    ("l2", 0.37, 0.47, (0.56, 0.38, 0.17)),   # Danien — phosphates
    ("s1", 0.47, 0.49, (0.08, 0.07, 0.06)),   # silex
    ("l3", 0.49, 0.60, (0.64, 0.44, 0.19)),   # Thanétien — phosphates (bone beds)
    ("m2", 0.60, 0.63, (0.64, 0.60, 0.52)),   # marnes
    ("l4", 0.63, 0.74, (0.47, 0.31, 0.14)),   # Yprésien — phosphates + silex
    ("s2", 0.74, 0.76, (0.08, 0.07, 0.06)),   # silex
    ("l5", 0.76, 0.88, (0.70, 0.66, 0.56)),   # Lutétien — dalle calcaire
    ("ov", 0.88, 1.10, (0.36, 0.20, 0.11)),   # recouvrement / sol
]
# grouping used for the exploded view (one render per group)
LAYER_GROUPS = {
    # each phosphate group ends on its phosphate bed, so the slab's top face shows the ore itself
    "l0": (0.00, 0.22), "l1": (0.22, 0.33), "l2": (0.33, 0.47), "l3": (0.47, 0.60),
    "l4": (0.60, 0.74), "l5": (0.74, 1.00),
}
BX, BY, BZ = 4.0, 2.8, 1.25   # block size (Blender units)


# ------------------------------------------------------------------ scene setup
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    return sc


def terrain_height(X, Y):
    """Normalised (0..1) heights: plateau with three benched strip trenches + spoil ridges."""
    Z = np.full_like(X, 1.0)
    Z -= 0.012 * np.sin(5 * X + 1.3) * np.cos(4 * Y + 0.4)
    for cx, depth, width in [(0.22, 0.66, 0.14), (0.50, 0.50, 0.13), (0.78, 0.32, 0.12)]:
        d = np.abs(X - cx) / width
        prof = np.clip(1 - d, 0, 1)
        benches = np.floor(prof * 5) / 5
        ends = np.clip(np.minimum(Y - 0.08, 0.95 - Y) / 0.08, 0, 1)
        Z -= depth * benches * np.floor(ends * 4) / 4
    for cx in (0.36, 0.64):
        Z += 0.06 * np.exp(-((X - cx) / 0.03) ** 2) * (0.55 + 0.45 * np.sin(Y * 13) ** 2)
    rng = np.random.default_rng(3)
    Z += 0.0012 * rng.standard_normal(Z.shape)
    return Z


def solid_from_heightmap(name, Z, sx, sy, sz, z_base=0.0):
    ny, nx = Z.shape
    bm = bmesh.new()
    xs = np.linspace(-sx / 2, sx / 2, nx)
    ys = np.linspace(-sy / 2, sy / 2, ny)
    top = [[bm.verts.new((xs[i], ys[j], z_base + Z[j, i] * sz)) for i in range(nx)] for j in range(ny)]
    for j in range(ny - 1):
        for i in range(nx - 1):
            bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
    ring = [top[0][i] for i in range(nx)] + [top[j][nx - 1] for j in range(1, ny)] + \
           [top[ny - 1][i] for i in range(nx - 2, -1, -1)] + [top[j][0] for j in range(ny - 2, 0, -1)]
    bot = [bm.verts.new((v.co.x, v.co.y, z_base)) for v in ring]
    n = len(ring)
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        c, d = bot[(k + 1) % n], bot[k]
        bm.faces.new((b, a, d, c))
    bm.faces.new(bot)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = False
    return ob


def strata_material(name="strata", z0=0.0, z1=BZ, wobble=True):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.92
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    # wobble the band boundaries slightly with noise
    noise_w = N.new("ShaderNodeTexNoise")
    noise_w.inputs["Scale"].default_value = 2.5
    L.new(tc.outputs["Object"], noise_w.inputs["Vector"])
    wob = N.new("ShaderNodeMath"); wob.operation = "MULTIPLY_ADD"
    L.new(noise_w.outputs["Fac"], wob.inputs[0]); wob.inputs[1].default_value = 0.025 if wobble else 0.0; wob.inputs[2].default_value = -0.0125 if wobble else 0.0
    addz = N.new("ShaderNodeMath"); addz.operation = "ADD"
    L.new(sep.outputs["Z"], addz.inputs[0]); L.new(wob.outputs[0], addz.inputs[1])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = BZ
    L.new(addz.outputs[0], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = (*BANDS[0][3], 1)
    els[1].position = BANDS[1][1]; els[1].color = (*BANDS[1][3], 1)
    for _, lo, _, col in BANDS[2:]:
        e = els.new(min(lo, 0.999)); e.color = (*col, 1)
    L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    # grain: fine noise modulates value
    grain = N.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 60.0
    grain.inputs["Detail"].default_value = 8.0
    L.new(tc.outputs["Object"], grain.inputs["Vector"])
    gmap = N.new("ShaderNodeMapRange")
    gmap.inputs["To Min"].default_value = 0.82; gmap.inputs["To Max"].default_value = 1.12
    L.new(grain.outputs["Fac"], gmap.inputs["Value"])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    L.new(ramp.outputs["Color"], mul.inputs[6])
    comb = N.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        L.new(gmap.outputs["Result"], comb.inputs[k])
    L.new(comb.outputs["Color"], mul.inputs[7])
    L.new(mul.outputs[2], bsdf.inputs["Base Color"])
    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.02
    L.new(grain.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def lights(sc):
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 5.0
    sun.angle = math.radians(3.0)
    sun.color = (1.0, 0.93, 0.84)
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = (math.radians(52), 0, math.radians(-38))
    bpy.context.collection.objects.link(so)
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.42, 0.50, 0.62, 1)
    bg.inputs["Strength"].default_value = 0.35


def shadow_catcher():
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.001))
    p = bpy.context.active_object
    p.is_shadow_catcher = True
    return p


def camera(loc, target=(0, 0, 0.45), lens=50, ortho=None):
    cam = bpy.data.cameras.new("cam")
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
    else:
        cam.lens = lens
    co = bpy.data.objects.new("cam", cam)
    bpy.context.collection.objects.link(co)
    co.location = loc
    tgt = bpy.data.objects.new("tgt", None)
    tgt.location = target
    bpy.context.collection.objects.link(tgt)
    c = co.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    bpy.context.scene.camera = co
    return co, tgt


def dragline(at=(0.0, 0.0, 0.0), yaw=0.0, s=0.11):
    """Low-poly walking dragline: house, cab, A-frame mast, lattice boom, bucket on cables."""
    mat = bpy.data.materials.new("steel")
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.78, 0.55, 0.12, 1)  # industrial yellow
    b.inputs["Roughness"].default_value = 0.5
    dark = bpy.data.materials.new("dark")
    dark.use_nodes = True
    dark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
    parts = []

    def box(loc, scale, m=mat):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.active_object
        o.scale = scale
        o.data.materials.append(m)
        parts.append(o)
        return o
    box((0, 0, 0.15), (2.2, 1.6, 0.3), dark)       # tub / base
    box((0, 0, 0.6), (1.8, 1.3, 0.6))              # house
    box((1.0, 0.0, 0.75), (0.5, 0.6, 0.4))         # cab
    box((-0.4, 0, 1.25), (0.15, 0.9, 0.9), dark)   # A-frame
    # boom
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=5.0, location=(2.9, 0, 1.75))
    boom = bpy.context.active_object
    boom.rotation_euler = (0, math.radians(72), 0)
    boom.data.materials.append(mat)
    parts.append(boom)
    # cable + bucket
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=2.2, location=(5.25, 0, 1.55))
    cab = bpy.context.active_object
    cab.data.materials.append(dark)
    parts.append(cab)
    box((5.25, 0, 0.35), (0.55, 0.45, 0.35), dark)
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    dl = bpy.context.active_object
    dl.scale = (s, s, s)
    dl.location = at
    dl.rotation_euler = (0, 0, yaw)
    return dl


def build_mine(res=(360, 260), with_dragline=True):
    nx, ny = res
    X, Y = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
    Z = terrain_height(X, Y)
    ob = solid_from_heightmap("mine", Z, BX, BY, BZ)
    ob.data.materials.append(strata_material())
    if with_dragline:
        # on the rim of the deepest trench (x≈0.22 -> -1.12 BU), plateau level
        dragline(at=(-0.50, -0.05, BZ * 1.0), yaw=math.radians(225), s=0.13)
    return ob


# ------------------------------------------------------------------ renders
def render(sc, path, res=(2400, 1600), samples=96):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def do_hero():
    sc = reset()
    lights(sc)
    shadow_catcher()
    build_mine()
    camera((5.2, -5.6, 3.9), target=(0.05, 0.1, 0.42), lens=46)
    sc.cycles.use_adaptive_sampling = True
    render(sc, ASSETS / "hero3d.png", res=(2400, 1600), samples=128)


def slab(name, z0n, z1n):
    """Flat-topped slab of the strata block between normalised heights z0n..z1n."""
    nx, ny = 160, 112
    rng = np.random.default_rng(int(z0n * 100))
    Z = np.full((ny, nx), z1n - z0n - 0.006) + 0.0015 * rng.standard_normal((ny, nx))
    ob = solid_from_heightmap(name, Z, BX, BY, BZ, z_base=z0n * BZ)
    ob.data.materials.append(strata_material(name + "_m", wobble=False))
    return ob


ORTHO_CAM = ((6.0, -6.0, 5.2), (0.0, 0.0, 0.62), 7.4)


def do_layers():
    sc = reset()
    lights(sc)
    slabs = {k: slab(k, a, b) for k, (a, b) in LAYER_GROUPS.items()}
    loc, tgt, scale = ORTHO_CAM
    camera(loc, target=tgt, ortho=scale)
    for k in slabs:
        for kk, o in slabs.items():
            o.hide_render = kk != k
        render(sc, ASSETS / f"layer_{k}.png", res=(1800, 1500), samples=64)


def do_video(frames=90, res=(1280, 720), samples=16):
    sc = reset()
    lights(sc)
    sc.render.film_transparent = False
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.035, 0.04, 0.05, 1)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    # ground plain around the block so the flyover reads as landscape
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.002))
    g = bpy.context.active_object
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.045, 0.04, 1)
    g.data.materials.append(gm)
    build_mine()
    cam, tgt = camera((6.0, -5.0, 3.6), target=(0.0, 0.1, 0.4), lens=40)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = tgt
    cam.data.dof.aperture_fstop = 5.6
    out = ASSETS / "flyover"
    out.mkdir(exist_ok=True)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples
    for f in range(frames):
        t = f / (frames - 1)
        ease = 0.5 - 0.5 * math.cos(math.pi * t)
        ang = math.radians(-40 + 32 * ease)
        r = 7.6 - 1.4 * ease
        cam.location = (r * math.cos(ang) + 0.0, r * math.sin(ang), 3.7 - 0.7 * ease)
        sc.render.filepath = str(out / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)



def env(sc, world=(0.035, 0.04, 0.05)):
    """Dark landscape setting used by the cinematic shots: ground plane + dim world."""
    sc.render.film_transparent = False
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (*world, 1)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.002))
    g = bpy.context.active_object
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.045, 0.04, 1)
    g.data.materials.append(gm)


SHOTS = {  # name: (camera, target, lens, f-stop)
    "close": ((1.9, -3.4, 2.3), (-0.55, 0.0, 1.05), 40, 5.6),        # three-quarter view, dragline on the trench rim
    "trench": ((-1.12, -1.02, 0.98), (-1.12, 1.20, 0.62), 24, 8.0),  # inside the deepest trench, benches both sides
    "wall": ((-1.12, -2.10, 1.05), (-1.12, 1.20, 0.55), 24, 6.0),    # the block's cut face: the strata as a wall
    "aerial": ((0.6, -1.2, 7.5), (0.0, 0.1, 0.6), 38, 16.0),         # near-vertical view of the three trenches
}


def do_shot(name, res=(2400, 1350), samples=96):
    sc = reset()
    lights(sc)
    env(sc)
    build_mine()
    loc, tgt, lens, fs = SHOTS[name]
    cam, t = camera(loc, target=tgt, lens=lens)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = t
    cam.data.dof.aperture_fstop = fs
    sc.cycles.use_adaptive_sampling = True
    render(sc, ASSETS / f"shot_{name}.png", res=res, samples=samples)


def do_video2(frames=96, res=(1280, 720), samples=16):
    """Dolly along the deepest trench, rising out of it towards the dragline."""
    sc = reset()
    lights(sc)
    env(sc)
    build_mine()
    cam, tgt = camera((-1.12, -1.1, 0.85), target=(-1.12, 1.2, 0.6), lens=24)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = tgt
    cam.data.dof.aperture_fstop = 6.0
    out = ASSETS / "trench"
    out.mkdir(exist_ok=True)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples
    for f in range(frames):
        t = f / (frames - 1)
        e = 0.5 - 0.5 * math.cos(math.pi * t)
        cam.location = (-1.12 + 0.9 * e, -1.1 - 1.2 * e, 0.85 + 1.25 * e)
        tgt.location = (-1.12 + 0.55 * e, 1.2 - 1.2 * e, 0.6 + 0.55 * e)
        sc.render.filepath = str(out / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "hero"
    if mode.startswith("shot_"):
        do_shot(mode[5:], **({"res": (960, 540), "samples": 12} if len(sys.argv) > 2 else {}))
    else:
        {"hero": do_hero, "layers": do_layers, "video": do_video, "video2": do_video2}[mode]()
