"""Render views of the built room with Cycles (CPU path tracing).

    blender -b build/study_room.blend --python tools/blender/render.py -- \
        --out renders/hero.jpg [--res 1600x900] [--samples 256] [--view hero]

Views are named camera placements; 'hero' is the saved scene camera.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


scene = bpy.context.scene
cam = scene.camera
VIEWS = {
    # name: (location, look-at, lens mm, focus point)
    "hero": None,
    "window": ((1.2, -1.6, 1.25), (-2.4, 0.5, 1.3), 30, (-2.3, 0.3, 1.3)),
    "chess": ((0.35, -0.75, 1.05), (-0.35, 0.25, 0.42), 45, (-0.35, 0.22, 0.42)),
    "wainscot": ((-1.0, 1.05, 0.95), (-2.0, 2.2, 0.45), 35, (-1.9, 2.2, 0.5)),
    "floor": ((1.6, -1.7, 0.45), (0.3, 1.2, 0.0), 35, (1.1, 0.2, 0.0)),
    "rug": ((0.75, -1.35, 0.42), (-0.9, -0.5, 0.0), 40, (-0.6, -0.55, 0.0)),
    "fringe": ((-1.25, -1.3, 0.22), (-1.55, -0.55, 0.0), 50, (-1.55, -0.7, 0.0)),
    "console": ((0.35, -0.4, 1.35), (0.35, 2.2, 1.35), 32, (0.35, 2.0, 1.2)),
    "top": ((0.0, 0.0, 9.0), (0.0, 0.0, 0.0), 24, None),
}
view = arg("--view", "hero")
if VIEWS.get(view):
    loc, look, lens, focus = VIEWS[view]
    cam.location = loc
    cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    if focus:
        cam.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length
    else:
        cam.data.dof.use_dof = False
    if view == "top":  # look through the ceiling
        for o in scene.objects:
            if o.name.startswith(("ceiling", "shell_roof", "chand", "Chandelier", "crown")):
                o.hide_render = True

w, h = (int(v) for v in arg("--res", "1600x900").split("x"))
scene.render.resolution_x, scene.render.resolution_y = w, h
scene.cycles.samples = int(arg("--samples", "256"))
scene.render.threads_mode = "FIXED"
scene.render.threads = os.cpu_count() or 4
out = os.path.abspath(arg("--out", "renders/hero.jpg"))
os.makedirs(os.path.dirname(out), exist_ok=True)
scene.render.image_settings.file_format = "JPEG" if out.endswith(".jpg") else "PNG"
if out.endswith(".jpg"):
    scene.render.image_settings.quality = 92
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("wrote", out)
