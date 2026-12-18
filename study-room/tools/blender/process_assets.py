"""Decimate heavy Poly Haven scans into real-time budgets.

    blender -b --python tools/blender/process_assets.py

Reads assets/raw/models/<id>/<id>.gltf, writes assets/processed/<id>.glb.
build_room.py uses the processed file when it exists. Ratios are chosen per
asset: foliage keeps more of its silhouette, rocks lose interior density
their normal maps already carry.
"""
import os

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "assets", "raw", "models")
OUT = os.path.join(ROOT, "assets", "processed")
BUDGET = {  # asset: target triangles
    "jacaranda_tree": 260_000,
    "boulder_01": 16_000,
    "dead_tree_trunk": 18_000,
    "rock_07": 3_000,
}
os.makedirs(OUT, exist_ok=True)

for asset, target in BUDGET.items():
    dst = os.path.join(OUT, f"{asset}.glb")
    if os.path.exists(dst):
        print(f"{asset}: cached")
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, asset, f"{asset}.gltf"))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    total = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
    ratio = min(1.0, target / total)
    for o in meshes:
        m = o.modifiers.new("decimate", "DECIMATE")
        m.decimate_type = "COLLAPSE"
        m.ratio = ratio
        m.use_collapse_triangulate = True
    bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_apply=True, export_yup=True)
    print(f"{asset}: {total:,} -> ~{int(total * ratio):,} triangles")
