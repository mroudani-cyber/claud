"""Channel banners: black + red Minecraft texture, big CMCPVP logo, channel name under it."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = Path(__file__).parent
TEX = Path(sys.argv[1])  # folder with red_nether_bricks.png
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
W, H = 1200, 400
RED = (227, 23, 43)


def background():
    tile = Image.open(TEX / "red_nether_bricks.png").convert("RGB").resize((96, 96), Image.NEAREST)
    bg = Image.new("RGB", (W, H))
    for y in range(0, H, 96):
        for x in range(0, W, 96):
            bg.paste(tile, (x, y))
    # darken to near-black red, keep the brick pattern visible
    bg = Image.eval(bg, lambda v: int(v * 0.42))
    # radial vignette: bright red glow in the middle, black edges
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((W * 0.18, -H * 0.25, W * 0.82, H * 1.25), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(120))
    black = Image.new("RGB", (W, H), (0, 0, 0))
    bg = Image.composite(bg, black, mask)
    glow = Image.new("RGB", (W, H), RED)
    gmask = mask.point(lambda v: int(v * 0.18))
    bg = Image.composite(glow, bg, gmask)
    # thin red line top and bottom
    d = ImageDraw.Draw(bg)
    d.rectangle((0, 0, W, 3), fill=RED)
    d.rectangle((0, H - 4, W, H), fill=RED)
    return bg


def banner(title, out):
    bg = background().convert("RGBA")
    logo = Image.open(HERE.parent / "designs" / "logo-wide.png").convert("RGBA")
    lw = 760
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    top = 150 - logo.height // 2
    # soft dark shadow behind the logo
    sh = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 200), ((W - logo.width) // 2 + 6, top + 8), logo)
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    bg.alpha_composite(logo, ((W - logo.width) // 2, top))
    # channel name, letter-spaced, with red rules either side
    f = ImageFont.truetype(FONT, 40)
    text = " ".join(title.upper())
    d = ImageDraw.Draw(bg)
    tw = d.textlength(text, font=f)
    y = 280
    d.text(((W - tw) / 2, y), text, font=f, fill=(245, 245, 245))
    cy = y + 26
    d.rectangle(((W - tw) / 2 - 130, cy - 2, (W - tw) / 2 - 30, cy + 1), fill=RED)
    d.rectangle(((W + tw) / 2 + 30, cy - 2, (W + tw) / 2 + 130, cy + 1), fill=RED)
    bg.convert("RGB").save(out, optimize=True)


TITLES = {"rules": "Rules", "faq": "FAQ", "roles": "Roles", "commands": "Commands", "tournaments": "Tournaments",
          "duel": "Find a duel", "community": "Community", "media": "Media", "boosts": "Boosts",
          "testlogs": "Tier Tests", "tickets": "Support", "results": "Tier Results"}
if __name__ == "__main__":
    for k, t in TITLES.items():
        banner(t, HERE / f"{k}.png")
    print("ok")
