"""Welcome / goodbye / boost cards drawn with Pillow. Five designs, all in the CMCPVP colours.

    render(design, kind, name, avatar_png_bytes, member_count) -> PNG bytes

design: 1 Arena, 2 Minimal, 3 Split, 4 Neon, 5 Pixel
kind:   "welcome", "goodbye" or "boost"
"""
import io
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ASSETS = Path(__file__).resolve().parent / "assets"
W, H = 1100, 400
RED = (227, 23, 43)
DARK_RED = (120, 8, 20)
WHITE = (244, 244, 245)
GREY = (201, 201, 201)
BLACK = (10, 10, 12)
DESIGNS = {1: "Arena", 2: "Minimal", 3: "Split", 4: "Neon", 5: "Pixel"}
TITLES = {"welcome": "WELCOME", "goodbye": "GOODBYE", "boost": "THANK YOU"}


def font(name, size):
    return ImageFont.truetype(str(ASSETS / "fonts" / f"{name}.ttf"), size)


def logo(size):
    im = Image.open(ASSETS / "logo.png").convert("RGBA")
    return im.resize((size, size), Image.LANCZOS)


def avatar(raw, size, shape="circle"):
    try:
        im = Image.open(io.BytesIO(raw)).convert("RGBA") if raw else None
    except Exception:
        im = None
    if im is None:
        im = Image.new("RGBA", (size, size), (40, 40, 44, 255))
    im = ImageOps.fit(im, (size, size), Image.LANCZOS)
    if shape == "square":
        return im
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    im.putalpha(mask.resize((size, size), Image.LANCZOS))
    return im


def fit(draw, text, name, start, max_w):
    """Largest font size (down from start) that keeps text within max_w."""
    size = start
    while size > 18:
        f = font(name, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return font(name, size)


def clean(name):
    # Teko/Inter have no glyphs for most emoji: drop them so the card never shows boxes
    out = "".join(ch for ch in name if ord(ch) < 0x2000 or 0x3000 <= ord(ch) < 0xFFFF and not 0xD800 <= ord(ch) < 0xE000)
    return (out.strip() or "New member")[:32]


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def lines(kind, count):
    if kind == "goodbye":
        return "See you on the battlefield.", f"We're now {count} members"
    if kind == "boost":
        return "You just boosted CMCPVP.", "Your perks are unlocked"
    return "to CMCPVP", f"You're our {ordinal(count)} member"


def ring(img, center, r, width, color):
    d = ImageDraw.Draw(img)
    x, y = center
    d.ellipse((x - r, y - r, x + r, y + r), outline=color, width=width)


# ---------------------------------------------------------------- designs
def arena(kind, name, raw, count):
    img = Image.new("RGBA", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    for i in range(0, W + H, 22):  # faint diagonal hatching
        d.line([(i, 0), (i - H, H)], fill=(22, 22, 26), width=2)
    d.polygon([(W - 210, 0), (W, 0), (W, H), (W - 360, H)], fill=RED)
    d.polygon([(W - 236, 0), (W - 214, 0), (W - 364, H), (W - 386, H)], fill=WHITE)
    av = avatar(raw, 230)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((48, 63, 322, 337), fill=RED + (190,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
    img.alpha_composite(av, (70, 85))
    ring(img, (185, 200), 122, 8, WHITE)
    sub, foot = lines(kind, count)
    d.text((360, 70), TITLES[kind], font=font("Teko-700", 120), fill=WHITE)
    d.text((364, 192), clean(name), font=fit(d, clean(name), "Inter-800", 54, 330), fill=RED)
    d.text((366, 262), sub, font=font("Inter-500", 30), fill=GREY)
    d.text((366, 310), foot.upper(), font=font("Teko-600", 38), fill=WHITE)
    d.ellipse((W - 175, H - 175, W - 25, H - 25), fill=BLACK)
    img.alpha_composite(logo(130), (W - 165, H - 165))
    return img


def minimal(kind, name, raw, count):
    img = Image.new("RGBA", (W, H), (14, 14, 16))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 6), fill=RED)
    av = avatar(raw, 170)
    img.alpha_composite(av, (W // 2 - 85, 34))
    ring(img, (W // 2, 119), 90, 4, RED)
    sub, foot = lines(kind, count)
    title = f"{TITLES[kind].title()}, {clean(name)}"
    f = fit(d, title, "Inter-800", 50, W - 160)
    d.text((W // 2, 262), title, font=f, fill=WHITE, anchor="mm")
    d.text((W // 2, 312), f"{sub}  ·  {foot}", font=font("Inter-500", 26), fill=GREY, anchor="mm")
    d.line((W // 2 - 60, 350, W // 2 + 60, 350), fill=RED, width=3)
    return img


def split(kind, name, raw, count):
    img = Image.new("RGBA", (W, H), (16, 16, 19))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 400, H), fill=RED)
    for y in range(0, H, 8):  # subtle stripes on the red side
        d.line([(0, y), (400, y)], fill=(210, 18, 38), width=3)
    img.alpha_composite(logo(220), (90, 22))
    d.text((200, 300), "CMCPVP", font=font("Teko-700", 76), fill=WHITE, anchor="mm")
    d.text((200, 352), "PRACTICE PVP", font=font("Inter-700", 22), fill=WHITE, anchor="mm")
    av = avatar(raw, 150)
    img.alpha_composite(av, (450, 50))
    ring(img, (525, 125), 78, 5, RED)
    sub, foot = lines(kind, count)
    d.text((630, 62), TITLES[kind], font=font("Teko-700", 84), fill=RED)
    d.text((452, 225), clean(name), font=fit(d, clean(name), "Inter-800", 56, 600), fill=WHITE)
    d.text((454, 295), sub, font=font("Inter-500", 28), fill=GREY)
    d.text((454, 338), foot.upper(), font=font("Teko-600", 34), fill=RED)
    return img


def neon(kind, name, raw, count):
    img = Image.new("RGBA", (W, H), (6, 4, 8))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.rounded_rectangle((24, 24, W - 24, H - 24), radius=36, outline=RED + (255,), width=10)
    g.ellipse((60, 70, 320, 330), outline=RED + (255,), width=12)
    sub, foot = lines(kind, count)
    g.text((370, 60), TITLES[kind], font=font("Teko-700", 112), fill=RED + (255,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((24, 24, W - 24, H - 24), radius=36, outline=(255, 120, 130), width=3)
    d.text((370, 60), TITLES[kind], font=font("Teko-700", 112), fill=(255, 225, 228))
    av = avatar(raw, 240)
    img.alpha_composite(av, (70, 80))
    ring(img, (190, 200), 124, 4, (255, 170, 176))
    d.text((374, 182), clean(name), font=fit(d, clean(name), "Inter-800", 54, 640), fill=WHITE)
    d.text((376, 254), sub, font=font("Inter-500", 30), fill=(255, 170, 176))
    d.text((376, 302), foot.upper(), font=font("Teko-600", 38), fill=WHITE)
    return img


def pixel(kind, name, raw, count):
    rnd = random.Random(7)
    img = Image.new("RGBA", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    s = 20  # stone-like block grid, like a Minecraft wall
    for y in range(0, H, s):
        for x in range(0, W, s):
            v = rnd.randint(28, 46)
            d.rectangle((x, y, x + s - 1, y + s - 1), fill=(v, v, v + 2))
    d.rectangle((0, H - 60, W, H), fill=(78, 8, 16))
    for x in range(0, W, s):  # netherrack-like strip with a red top edge
        d.rectangle((x, H - 60, x + s - 1, H - 60 + s - 1), fill=(150 - rnd.randint(0, 40), 14, 24))
    d.rectangle((0, H - 64, W, H - 60), fill=RED)
    av = avatar(raw, 200, "square").resize((40, 40), Image.NEAREST).resize((200, 200), Image.NEAREST)
    d.rectangle((52, 52, 268, 268), fill=BLACK)
    d.rectangle((58, 58, 262, 262), fill=WHITE)
    img.alpha_composite(av, (60, 60))
    sub, foot = lines(kind, count)
    shadow = (40, 0, 4)
    for off, col in ((5, shadow), (0, WHITE)):
        d.text((310 + off, 46 + off), TITLES[kind], font=font("Teko-700", 110), fill=col)
    nf = fit(d, clean(name), "Inter-800", 52, 700)
    d.text((316, 172), clean(name), font=nf, fill=(40, 0, 4))
    d.text((312, 168), clean(name), font=nf, fill=RED)
    d.text((314, 244), sub, font=font("Inter-700", 28), fill=GREY)
    d.text((W // 2, H - 30), foot.upper(), font=font("Teko-600", 38), fill=WHITE, anchor="mm")
    img.alpha_composite(logo(120), (W - 150, 40))
    return img


DRAW = {1: arena, 2: minimal, 3: split, 4: neon, 5: pixel}


def render(design, kind, name, raw_avatar, count):
    img = DRAW.get(int(design), arena)(kind, name, raw_avatar, max(1, int(count)))
    out = io.BytesIO()
    img.convert("RGB").save(out, "PNG", optimize=True)
    return out.getvalue()


if __name__ == "__main__":  # python3 cards.py out_dir [avatar.png]
    import sys
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    raw = Path(sys.argv[2]).read_bytes() if len(sys.argv) > 2 else None
    for n in DESIGNS:
        (out / f"card{n}.png").write_bytes(render(n, "welcome", "Rayan_Pvp", raw, 128))
    (out / "goodbye.png").write_bytes(render(1, "goodbye", "Rayan_Pvp", raw, 127))
