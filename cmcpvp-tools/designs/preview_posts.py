"""Render server_posts.py embeds as a phone-width preview (fields stacked like Discord mobile)."""
import base64, html, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import server_posts as sp
from discord_api import call, GUILD

roles = {r["id"]: r for r in call("GET", f"/guilds/{GUILD}/roles")}
chans = {c["id"]: c["name"] for c in call("GET", f"/guilds/{GUILD}/channels")}
emo = {}
for d in ("emoji", "emoji_mc", "emoji_regions"):
    for f in (HERE / d).glob("cm_*.png"):
        emo[f.stem] = "data:image/png;base64," + base64.b64encode(f.read_bytes()).decode()
ICON = "data:image/png;base64," + base64.b64encode((HERE / "designs/logo-mark.png").read_bytes()).decode()


def md(t):
    t = html.escape(t)
    t = re.sub(r"```\n?(.*?)```", lambda m: f'<pre>{m.group(1)}</pre>', t, flags=re.S)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"&lt;:(cm_\w+):\d+&gt;", lambda m: f'<img class="e" src="{emo.get(m.group(1), "")}">', t)
    def role(m):
        r = roles[m.group(1)]; c = r["colors"]["primary_color"]; c2 = r["colors"].get("secondary_color") or c
        return (f'<span class="m" style="background-image:linear-gradient(90deg,#{c:06x},#{c2:06x});'
                f'-webkit-background-clip:text;color:transparent">@{html.escape(r["name"])}</span>')
    t = re.sub(r"&lt;@&amp;(\d+)&gt;", role, t)
    t = re.sub(r"&lt;#(\d+)&gt;", lambda m: f'<span class="ch">#{html.escape(chans.get(m.group(1), "?"))}</span>', t)
    return t.replace("\n", "<br>")


def emb(e):
    bar = f"#{e.get('color', 0):06x}"
    out = f'<div class="emb" style="border-left-color:{bar}"><div class="au"><img src="{ICON}">{md(e["author"]["name"])}</div>'
    out += f'<div class="ti">{md(e["title"])}</div>'
    if e.get("description"): out += f'<div class="de">{md(e["description"])}</div>'
    for f in e.get("fields", []): out += f'<div class="fn">{md(f["name"])}</div><div class="fv">{md(f["value"])}</div>'
    if e.get("footer"): out += f'<div class="fo"><img src="{ICON}">{md(e["footer"]["text"])}</div>'
    return out + "</div>"


names = sys.argv[1:] or list(sp.POSTS)
body = ""
for n in names:
    ch, _, embeds = sp.POSTS[n]
    body += f'<div class="chan"># {html.escape(chans.get(ch, n))}</div>' + "".join(emb(e) for e in embeds)
page = f'''<!doctype html><meta charset=utf-8><style>
*{{box-sizing:border-box;margin:0}}body{{background:#000;color:#dbdee1;font:15px/1.4 Inter,sans-serif;width:392px;padding:10px}}
.chan{{color:#6d6f78;font:600 12px JetBrains Mono;margin:18px 0 8px}}
.emb{{background:#111113;border:1px solid #1c1c20;border-left:4px solid;border-radius:8px;padding:12px;margin-bottom:8px}}
.au{{display:flex;align-items:center;gap:8px;font:600 13px Inter;color:#f2f3f5;margin-bottom:6px}}.au img{{height:15px}}
.ti{{font:700 17px Inter;color:#fff;margin-bottom:4px}}.de{{margin-bottom:2px}}
.fn{{font:600 14px Inter;color:#fff;margin-top:10px}}
.fo{{display:flex;align-items:center;gap:8px;font-size:12px;color:#a1a3ab;margin-top:12px}}.fo img{{height:12px}}
img.e{{width:20px;height:20px;vertical-align:-4px;image-rendering:pixelated;margin-right:2px}}
code{{font:12.5px JetBrains Mono;background:#1a1a1e;border-radius:4px;padding:1px 4px}}
pre{{font:12.5px JetBrains Mono;background:#0a0a0c;border:1px solid #222;border-radius:4px;padding:8px;overflow:hidden;white-space:pre;margin:4px 0}}
.m{{font-weight:600}}.ch{{background:rgba(88,101,242,.2);color:#c9cdfb;border-radius:3px;padding:0 2px}}
</style>{body}'''
(HERE / "designs/posts-mobile.html").write_text(page)
