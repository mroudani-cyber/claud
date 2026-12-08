"""CMCPVP x Matrex Client collab logo: pitch black, two logos, a clean x between."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).parent


def trim(p):
    im = Image.open(p).convert("RGBA")
    a = im.getchannel("A").point(lambda v: 255 if v > 20 else 0)
    return im.crop(a.getbbox())


def fit(im, h):
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def cross(size, stroke):
    s = 4  # draw big, shrink = smooth edges
    c = Image.new("RGBA", (size * s, size * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    w, pad = stroke * s, stroke * s
    d.line((pad, pad, size * s - pad, size * s - pad), fill=(245, 245, 245, 255), width=w)
    d.line((pad, size * s - pad, size * s - pad, pad), fill=(245, 245, 245, 255), width=w)
    return c.resize((size, size), Image.LANCZOS)


def make(W, H, logo_h, out):
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    a, b = fit(trim(HERE / "cmcpvp.png"), logo_h), fit(trim(HERE / "matrex.png"), logo_h)
    x = cross(round(logo_h * 0.16), max(3, round(logo_h * 0.018)))
    gap = round(logo_h * 0.16)
    total = a.width + gap + x.width + gap + b.width
    left = (W - total) // 2
    bg.alpha_composite(a, (left, (H - a.height) // 2))
    bg.alpha_composite(x, (left + a.width + gap, (H - x.height) // 2))
    bg.alpha_composite(b, (left + a.width + gap + x.width + gap, (H - b.height) // 2))
    bg.convert("RGB").save(out)


make(1920, 1080, 340, HERE / "cmcpvp-x-matrex.png")        # wide, for posts and banners
make(1080, 1080, 190, HERE / "cmcpvp-x-matrex-square.png")  # square, for icons and socials
print("ok")
