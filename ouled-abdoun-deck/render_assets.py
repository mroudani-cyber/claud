"""Render 3D / texture assets for the Ouled Abdoun deck.

hero_block.png : 3D block diagram of a strip (lanières) open-pit phosphate mine with strata walls
hero_block_blur.png : blurred copy (depth-of-field variant)
topo.png       : topographic contour texture for the background parallax layer
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource, to_rgb
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from PIL import Image, ImageFilter
from pathlib import Path

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

# z bands (bottom -> top), colours shared with the deck tokens
BANDS = [
    (0.00, 0.22, "#6E6259"),   # substratum crétacé
    (0.22, 0.33, "#C98F2E"),   # Maastrichtien phosphaté
    (0.33, 0.39, "#8F8578"),   # marnes
    (0.39, 0.49, "#D9A441"),   # Danien phosphaté
    (0.49, 0.54, "#8F8578"),   # marnes
    (0.54, 0.64, "#E3B356"),   # Thanétien phosphaté
    (0.64, 0.75, "#B98A3A"),   # Yprésien phosphates + silex
    (0.75, 0.86, "#D8CDB6"),   # dalle calcaire lutétienne
    (0.86, 1.01, "#A3927A"),   # recouvrement
]


def band_color(z):
    for lo, hi, c in BANDS:
        if lo <= z < hi:
            return np.array(to_rgb(c))
    return np.array(to_rgb(BANDS[-1][2]))


def terrain(n=220):
    x = np.linspace(0, 1, n)
    y = np.linspace(0, 1, n)
    X, Y = np.meshgrid(x, y)
    Z = np.full_like(X, 1.0)
    # gentle relief on plateau
    Z -= 0.015 * np.sin(6 * X + 1) * np.cos(5 * Y)
    # three strip trenches (lanières) running along y, each benched
    for cx, depth, width in [(0.22, 0.62, 0.15), (0.50, 0.48, 0.14), (0.77, 0.30, 0.13)]:
        d = np.abs(X - cx) / width          # 0 at axis, 1 at rim
        prof = np.clip(1 - d, 0, 1)
        benches = np.floor(prof * 5) / 5     # 5 benches
        ends = np.clip(np.minimum(Y - 0.10, 0.92 - Y) / 0.10, 0, 1)
        Z -= depth * benches * np.floor(ends * 4) / 4
    # spoil heaps (remblais) between trenches
    for cx in (0.36, 0.635):
        Z += 0.05 * np.exp(-((X - cx) / 0.035) ** 2) * (0.6 + 0.4 * np.sin(Y * 12) ** 2)
    return X, Y, np.clip(Z, 0.05, 1.08)


def render_block(path, n=220, elev=27, azim=-58):
    X, Y, Z = terrain(n)
    cols = np.zeros(Z.shape + (3,))
    for i in range(Z.shape[0]):
        for j in range(Z.shape[1]):
            cols[i, j] = band_color(min(Z[i, j], 1.0) - 0.004)
    ls = LightSource(azdeg=315, altdeg=38)
    shaded = np.clip(ls.shade_rgb(cols, Z, vert_exag=2.0, blend_mode="soft", fraction=0.8) * 1.05, 0, 1)

    fig = plt.figure(figsize=(12, 9), dpi=220)
    ax = fig.add_subplot(111, projection="3d", computed_zorder=False)
    fig.patch.set_alpha(0)
    ax.set_facecolor((0, 0, 0, 0))
    ax.plot_surface(X, Y, Z * 0.42, facecolors=shaded, rstride=1, cstride=1,
                    linewidth=0, antialiased=False, shade=False, zorder=3)

    # visible walls: y = 0 (front) and x = 1 (right)
    def wall(edge_xy, edge_z, shade):
        polys, fcs = [], []
        for k in range(len(edge_z) - 1):
            (x0, y0), (x1, y1) = edge_xy[k], edge_xy[k + 1]
            ztop0, ztop1 = edge_z[k], edge_z[k + 1]
            for lo, hi, c in BANDS:
                t0, t1 = min(hi, ztop0), min(hi, ztop1)
                if t0 <= lo and t1 <= lo:
                    continue
                t0, t1 = max(t0, lo), max(t1, lo)
                polys.append([(x0, y0, lo * 0.42), (x1, y1, lo * 0.42), (x1, y1, t1 * 0.42), (x0, y0, t0 * 0.42)])
                fcs.append(np.array(to_rgb(c)) * shade)
        pc = Poly3DCollection(polys, facecolors=fcs, edgecolors=fcs, linewidths=0.3, zorder=2)
        ax.add_collection3d(pc)

    xs = X[0]
    wall([(x, 0.0) for x in xs], Z[0], 0.82)          # front (y=0)
    ys = Y[:, -1]
    wall([(1.0, y) for y in ys], Z[:, -1], 0.62)      # right (x=1)

    ax.set_box_aspect((1.55, 1.15, 0.62))
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_zlim(0, 0.46)
    ax.set_axis_off()
    plt.subplots_adjust(0, 0, 1, 1)
    fig.savefig(path, transparent=True, dpi=220)
    plt.close(fig)
    im = Image.open(path)
    bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    im = im.crop(bbox)
    im.save(path, optimize=True)
    return im.size


def render_topo(path, w=3600, h=2025):
    rng = np.random.default_rng(7)
    gx, gy = np.meshgrid(np.linspace(0, 16, 320), np.linspace(0, 9, 180))
    Z = np.zeros_like(gx)
    for _ in range(14):
        cx, cy = rng.uniform(0, 16), rng.uniform(0, 9)
        s = rng.uniform(1.2, 3.2)
        Z += rng.uniform(-1, 1) * np.exp(-((gx - cx) ** 2 + (gy - cy) ** 2) / (2 * s ** 2))
    fig = plt.figure(figsize=(w / 200, h / 200), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.contour(gx, gy, Z, levels=34, colors=["#E8B04B"], linewidths=0.55, alpha=0.9)
    ax.set_axis_off()
    fig.patch.set_alpha(0)
    fig.savefig(path, transparent=True, dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    print("hero", render_block(OUT / "hero_block.png"))
    im = Image.open(OUT / "hero_block.png")
    im.filter(ImageFilter.GaussianBlur(10)).save(OUT / "hero_block_blur.png", optimize=True)
    render_topo(OUT / "topo.png")
    print("done")
