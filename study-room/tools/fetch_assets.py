#!/usr/bin/env python3
"""Download every asset the study room uses from Poly Haven (all CC0).

Models come as glTF with their scanned/authored PBR maps, surfaces as full
PBR sets (albedo, OpenGL normal, roughness, 16-bit displacement, AO) and the
sky as a linear HDR. Files land in study-room/assets/raw/ and are skipped
when already present with the right md5.

    python3 tools/fetch_assets.py            # 2k (default)
    python3 tools/fetch_assets.py --res 4k   # sharper, ~4x the download
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.request

API = "https://api.polyhaven.com"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(ROOT, "assets", "raw")

# id -> why it is in the room (kept here so the manifest documents itself)
MODELS = {
    "ArmChair_01": "reading chair, turned toward the window",
    "GreenChair_01": "the opponent's chair across the chess game",
    "Ottoman_01": "leather footstool",
    "gothic_coffee_table": "low table holding the chess game",
    "chess_set": "game left mid-play",
    "tea_set_01": "tea gone cold beside the board",
    "ClassicNightstand_01": "nightstand beside the armchair",
    "vintage_oil_lamp": "lamp on the side table",
    "ClassicConsole_01": "carved console on the back wall",
    "mantel_clock_01": "clock on the console",
    "brass_candleholders": "candelabra on the console",
    "fancy_picture_frame_02": "oil painting above the console",
    "vintage_cabinet_01": "glazed display cabinet",
    "book_encyclopedia_set_01": "encyclopedia row",
    "marble_bust_01": "bust on the cabinet",
    "vintage_grandfather_clock_01": "corner clock",
    "Chandelier_02": "brass chandelier",
    "anthurium_botany_01": "plant by the window",
    "ceramic_vase_03": "planter for the anthurium",
    "throw_pillows_01": "cushion on the armchair",
    # garden outside the window (real 3D, decimated in Blender for real time)
    "jacaranda_tree": "tree in the garden",
    "fern_02": "ferns under the window",
    "boulder_01": "garden boulder",
    "rock_07": "small rock",
    "dead_tree_trunk": "fallen log",
    "grass_bermuda_01": "grass clumps",
}

TEXTURES = {
    "herringbone_parquet": "floor",
    "wooden_panels": "wainscot field panels",
    "dark_wood": "wainscot frame, mouldings, window joinery",
    "plastered_wall_04": "upper walls (tinted)",
    "white_plaster_02": "ceiling",
    "forest_leaves_02": "garden ground (leaf litter)",
}
TEX_MAPS = {  # Poly Haven map name -> preferred format
    "Diffuse": "jpg",
    "nor_gl": "jpg",
    "Rough": "jpg",
    "Displacement": "png",  # 16-bit, needed for real geometric displacement
    "AO": "jpg",
}

HDRI = "autumn_forest_04"

UA = {"User-Agent": "study-room-asset-fetcher/1.0"}


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest, want_md5=None):
    if os.path.exists(dest) and (want_md5 is None or md5(dest) == want_md5):
        return False
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    if want_md5 and md5(tmp) != want_md5:
        os.remove(tmp)
        raise RuntimeError(f"md5 mismatch for {url}")
    os.replace(tmp, dest)
    return True


def pick(res_table, res):
    if res in res_table:
        return res_table[res]
    for fallback in ("2k", "1k", "4k"):
        if fallback in res_table:
            return res_table[fallback]
    raise KeyError(res)


def fetch_model(asset_id, res):
    files = get_json(f"{API}/files/{asset_id}")
    entry = pick(files["gltf"], res)["gltf"]
    out = os.path.join(RAW, "models", asset_id)
    n = int(download(entry["url"], os.path.join(out, f"{asset_id}.gltf"), entry.get("md5")))
    for rel, inc in entry.get("include", {}).items():
        n += int(download(inc["url"], os.path.join(out, rel), inc.get("md5")))
    return n


def fetch_texture(asset_id, res):
    files = get_json(f"{API}/files/{asset_id}")
    out = os.path.join(RAW, "textures", asset_id)
    n = 0
    for name, fmt in TEX_MAPS.items():
        if name not in files:
            continue
        f = pick(files[name], res)[fmt]
        n += int(download(f["url"], os.path.join(out, os.path.basename(f["url"])), f.get("md5")))
    return n


def fetch_hdri(asset_id, res):
    files = get_json(f"{API}/files/{asset_id}")
    f = pick(files["hdri"], res)["hdr"]
    return int(download(f["url"], os.path.join(RAW, "hdris", os.path.basename(f["url"])), f.get("md5")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", default="2k", choices=["1k", "2k", "4k", "8k"])
    ap.add_argument("--hdri-res", default="4k")
    args = ap.parse_args()

    jobs = [(fetch_model, a, args.res) for a in MODELS]
    jobs += [(fetch_texture, a, args.res) for a in TEXTURES]
    jobs += [(fetch_hdri, HDRI, args.hdri_res), (fetch_hdri, HDRI, "2k")]
    failed = []
    for fn, asset_id, res in jobs:
        try:
            n = fn(asset_id, res)
            print(f"  {asset_id:32s} {'downloaded ' + str(n) + ' file(s)' if n else 'up to date'}")
        except Exception as e:  # keep going, report at the end
            failed.append(asset_id)
            print(f"  {asset_id:32s} FAILED: {e}", file=sys.stderr)

    manifest = {"source": "https://polyhaven.com (CC0)", "models": MODELS, "textures": TEXTURES, "hdri": HDRI}
    with open(os.path.join(RAW, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    if failed:
        sys.exit(f"{len(failed)} asset(s) failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
