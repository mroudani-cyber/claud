"""Export the built room for the game: a Draco GLB plus meta.json.

    blender -b build/study_room.blend --python tools/blender/export_web.py -- \
        [--out game/public/assets] [--tex 1024] [--hero-tex 2048]

meta.json carries what glTF lights don't carry well between Cycles and a
path tracer: the sun (irradiance in the HDRI's units), the practical lights,
the sky rotation that puts the HDRI's sun where the scene's sun is, the
spawn point, the two chess chairs and the collision boxes. Everything is in
glTF space (Y up, metres).
"""
import json
import math
import os
import shutil
import sys

import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.abspath(arg("--out", os.path.join(ROOT, "game", "public", "assets")))
TEX = int(arg("--tex", "1024"))
HERO_TEX = int(arg("--hero-tex", "2048"))
HERO = ("parquet", "rug_", "herringbone", "wall_plaster", "joinery")
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene


def gl(v):  # Blender Z-up -> glTF Y-up
    return [round(v[0], 5), round(v[2], 5), round(-v[1], 5)]


# ------------------------------------------------------------- textures
for img in bpy.data.images:
    if img.type != "IMAGE" or img.size[0] == 0:
        continue
    users = [m.name for m in bpy.data.materials if m.node_tree and any(
        n.type == "TEX_IMAGE" and n.image == img for n in m.node_tree.nodes)]
    limit = HERO_TEX if any(any(h in u for h in HERO) for u in users) or any(h in img.name for h in HERO) else TEX
    if max(img.size) > limit:
        s = limit / max(img.size)
        img.scale(max(1, int(img.size[0] * s)), max(1, int(img.size[1] * s)))

# glass lets the sun through in the path tracer, as in Cycles
for o in scene.objects:
    if o.name.startswith("glass"):
        o["visibleToShadowRays"] = False
# the world dome is the sky only; keep the exterior shell out of the camera's way
bpy.ops.object.select_all(action="DESELECT")
for o in scene.objects:
    o.select_set(o.type in {"MESH", "EMPTY", "CURVE"})

glb = os.path.join(OUT, "study_room.glb")
bpy.ops.export_scene.gltf(
    filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
    export_extras=True, export_lights=False, export_cameras=False,
    export_image_format="JPEG", export_jpeg_quality=88,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    export_draco_position_quantization=16, export_draco_normal_quantization=10,
    export_draco_texcoord_quantization=14,
)

# ------------------------------------------------------------- lights
sun = scene.objects["sun"]
sun_dir = (sun.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()   # direction light travels
points = []
for o in scene.objects:
    if o.type == "LIGHT" and o.data.type == "POINT":
        points.append({
            "name": o.name, "position": gl(o.matrix_world.translation),
            # Cycles point power (W) -> radiant intensity in the HDRI's radiance units
            "intensity": o.data.energy / (4 * math.pi), "color": list(o.data.color),
            "radius": o.data.shadow_soft_size,
        })

# sky rotation: put the HDRI's brightest pixel (its sun) on the scene sun's azimuth
env = scene.world.node_tree.nodes["Environment Texture"].image
w, h = env.size
px = np.empty(w * h * 4, np.float32)
env.pixels.foreach_get(px)
lum = px.reshape(h, w, 4)[..., :3].sum(-1)
iy, ix = np.unravel_index(np.argmax(lum), lum.shape)
u_sun = (ix + 0.5) / w
toward = gl(-sun_dir)
env_rot_y = 2 * math.pi * (u_sun - 0.5) - math.atan2(toward[2], toward[0])

# ------------------------------------------------------------- gameplay data
cam = scene.camera
look = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))


def bbox(root):
    pts = [o.matrix_world @ Vector(c) for o in [root, *root.children_recursive] if o.type == "MESH"
           for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


SOLID = ["ClassicConsole_01", "vintage_cabinet_01", "vintage_grandfather_clock_01", "gothic_coffee_table",
         "ArmChair_01", "GreenChair_01", "Ottoman_01", "ClassicNightstand_01", "ceramic_vase_03"]
colliders = []
for name in SOLID:
    root = bpy.data.objects.get(name)
    if root is None:
        continue
    lo, hi = bbox(root)
    a, b = gl(lo), gl(hi)
    colliders.append({"name": name, "min": [min(a[i], b[i]) for i in range(3)],
                      "max": [max(a[i], b[i]) for i in range(3)]})

seats = []
for name in ("ArmChair_01", "GreenChair_01"):
    root = bpy.data.objects[name]
    lo, hi = bbox(root)
    c = (lo + hi) / 2
    seats.append({"name": name, "position": gl(Vector((c.x, c.y, 0)))})

bounds = {"min": gl(Vector((-2.5 + 0.2, 2.2 - 0.2, 0))), "max": gl(Vector((2.5 - 0.2, -2.2 + 0.2, 3.1)))}
meta = {
    "sun": {"direction": gl(sun_dir), "intensity": sun.data.energy, "color": list(sun.data.color),
            "angle": sun.data.angle},
    "points": points,
    "environment": {"file": "sky.hdr", "rotationY": env_rot_y, "intensity": 1.0},
    "exposure": 2 ** scene.view_settings.exposure,
    "camera": {"position": gl(cam.location), "target": gl(cam.location + look),
               "fovH": math.degrees(cam.data.angle_x)},
    "walkBounds": {"min": [min(bounds["min"][i], bounds["max"][i]) for i in range(3)],
                   "max": [max(bounds["min"][i], bounds["max"][i]) for i in range(3)]},
    "colliders": colliders,
    "seats": seats,
}
with open(os.path.join(OUT, "meta.json"), "w") as f:
    json.dump(meta, f, indent=1)

# sky: the HDRI travels alongside (2k is plenty for a dome seen through one window)
hdr_src = bpy.path.abspath(env.filepath)
if os.path.exists(hdr_src.replace("_4k", "_2k")):
    hdr_src = hdr_src.replace("_4k", "_2k")
shutil.copy(hdr_src, os.path.join(OUT, "sky.hdr"))
print(f"exported {glb} ({os.path.getsize(glb) / 1e6:.1f} MB), meta.json, sky.hdr")
