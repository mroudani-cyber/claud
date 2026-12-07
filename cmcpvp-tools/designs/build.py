"""Build the CMCPVP Discord message design board (HTML) from pixel-art emoji bitmaps."""
import base64, pathlib

D = pathlib.Path(__file__).parent
RED, DRED, WHITE = "#E3172B", "#9E0F1D", "#F4F4F5"

# 12x12 pixel emojis.  R red, D dark red, W white.
ICONS = {
"sword": """
.........WWW
........WWWW
.......WWWW.
......WWWW..
.....WWWW...
..R.WWWW....
..RRWWW.....
...RRW......
..RRRRR.....
.DD..RR.....
DD..........
D...........""",
"crown": """
............
.R...RR...R.
.RR..RR..RR.
.RRR.RR.RRR.
.RRRRRRRRRR.
.RRRRRRRRRR.
.RWRRWWRRWR.
.RRRRRRRRRR.
.DDDDDDDDDD.
............
.WWWWWWWWWW.
............""",
"up": """
.....RR.....
....RRRR....
...RRRRRR...
..RRRRRRRR..
.RRR.RR.RRR.
.RR..RR..RR.
.....RR.....
.....RR.....
.....RR.....
.....RR.....
.....RR.....
............""",
"down": """
............
.....WW.....
.....WW.....
.....WW.....
.....WW.....
.....WW.....
.WW..WW..WW.
.WWW.WW.WWW.
..WWWWWWWW..
...WWWWWW...
....WWWW....
.....WW.....""",
"keep": """
............
............
............
.WWWWWWWWWW.
.WWWWWWWWWW.
............
............
.WWWWWWWWWW.
.WWWWWWWWWW.
............
............
............""",
"yes": """
............
..........RR
.........RRR
........RRR.
.......RRR..
RR....RRR...
RRR..RRR....
.RRRRRR.....
..RRRR......
...RR.......
............
............""",
"no": """
............
.WW......WW.
.WWW....WWW.
..WWW..WWW..
...WWWWWW...
....WWWW....
....WWWW....
...WWWWWW...
..WWW..WWW..
.WWW....WWW.
.WW......WW.
............""",
"ticket": """
............
............
RRRRRRRRRRRR
RRRRWRRRRRRR
.RRRRRRRRRR.
..RRWRRRRR..
..RRRRRRRR..
.RRRWRRRRRR.
RRRRRRRRRRRR
RRRRWRRRRRRR
............
............""",
"shield": """
.RRRRRRRRRR.
.RWWWWRRRRR.
.RWWWWRRRRR.
.RWWWWRRRRR.
.RWWWWRRRRR.
.RRRRRWWWWR.
.RRRRRWWWWR.
..RRRRWWWR..
..RRRRWWWR..
...RRRWWR...
....RRWR....
.....RR.....""",
"link": """
............
RRRRRR......
R....R......
R..WWWWWW...
R..W.R..W...
R..W.R..W...
RRRWRR..W...
...W....W...
...W....W...
...WWWWWW...
............
............""",
"bell": """
.....RR.....
....RRRR....
...RRRRRR...
...RRRRRR...
...RRRRRR...
..RRRRRRRR..
..RRRRRRRR..
.RRRRRRRRRR.
.WWWWWWWWWW.
............
.....RR.....
............""",
"alert": """
....RRRR....
....RRRR....
....RRRR....
....RRRR....
....RRRR....
....RRRR....
....RRRR....
............
............
....WWWW....
....WWWW....
............""",
"dot": """
............
............
............
............
....RRRR....
....RRRR....
....RRRR....
....RRRR....
............
............
............
............""",
"clock": """
...WWWWWW...
..W......W..
.W...RR...W.
W....RR....W
W....RR....W
W....RRRR..W
W....RRRR..W
W..........W
W..........W
.W........W.
..W......W..
...WWWWWW...""",
}
COL = {"R": RED, "D": DRED, "W": WHITE}

def symbol(name, bmp):
    rows = [r.ljust(12, ".")[:12] for r in bmp.strip("\n").split("\n")]
    rects = "".join(
        f'<rect x="{x}" y="{y}" width="1" height="1" fill="{COL[c]}"/>'
        for y, row in enumerate(rows) for x, c in enumerate(row) if c in COL)
    return f'<symbol id="{name}" viewBox="0 0 12 12">{rects}</symbol>'

def e(name, cls="e"):
    return f'<svg class="{cls}"><use href="#{name}"/></svg>'

def b64(p):
    return "data:image/png;base64," + base64.b64encode((D / p).read_bytes()).decode()

LOGO, HEAD = b64("logo-mark.png"), b64("head.png")

def msg(body, name="CMCPVP", bot=True, time="Today at 21:03", avatar=None):
    av = avatar or f'<div class="av bot"><img src="{LOGO}"></div>'
    tag = '<span class="app">APP</span>' if bot else ""
    return f'''<div class="msg">{av}<div class="mbody">
<div class="mhead"><span class="uname{' botname' if bot else ''}">{name}</span>{tag}<span class="ts">{time}</span></div>
{body}</div></div>'''

def embed(inner, bar=RED, thumb=None):
    th = f'<img class="thumb" src="{thumb}">' if thumb else ""
    return f'<div class="embed" style="border-left-color:{bar}"><div class="einner">{inner}</div>{th}</div>'

def author(text):
    return f'<div class="eauthor"><img src="{LOGO}">{text}</div>'

def fields(*fs):
    return '<div class="fields">' + "".join(
        f'<div class="f{" full" if full else ""}"><div class="fn">{n}</div><div class="fv">{v}</div></div>'
        for n, v, full in fs) + "</div>"

def foot(text):
    return f'<div class="efoot"><img src="{LOGO}">{text}</div>'

def buttons(*bs):
    return '<div class="btns">' + "".join(
        f'<span class="btn {k}">{(e(i, "be") if i else "")}{t}{" <span class=ext>↗</span>" if k == "link" else ""}</span>'
        for k, i, t in bs) + "</div>"

def mention(n):
    return f'<span class="mention">@{n}</span>'

def chan(n):
    return f'<span class="mention">#{n}</span>'

def section(num, title, where, content):
    return f'''<section><div class="label"><span class="num">{num}</span><span class="lt">{title}</span><span class="where">{where}</span></div>
<div class="chat">{content}</div></section>'''

# ---------------------------------------------------------------- designs
s1 = section("01", "Tier result", "#tier-results",
  msg(embed(
    author("TIER TEST") +
    f'<div class="etitle">{e("up")} Promoted to HT2</div>'
    f'<div class="edesc">{mention("Steve")} moved up from <b>LT3</b> to <b>HT2</b> in Sword.</div>' +
    fields(("Kit", f"{e('sword')} Sword", 0), ("Region", "Europe", 0), ("Score", "3 – 1", 0),
           ("Tester", mention("Alex"), 0), ("Tier", "<code>LT3</code> → <code>HT2</code>", 0)) +
    foot("Official Tier Test · Steve"), thumb=HEAD)) +
  msg(embed(
    author("TIER TEST") +
    f'<div class="etitle">{e("keep")} Kept HT3</div>'
    f'<div class="edesc">{mention("Vexed")} stays at <b>HT3</b> in Crystal.</div>' +
    fields(("Kit", "Crystal", 0), ("Score", "2 – 3", 0), ("Tester", mention("Alex"), 0)) +
    foot("Official Tier Test · Vexed"), bar=WHITE, thumb=HEAD), time="Today at 21:04")
)

s2 = section("02", "HT1 — the top", "#tier-results",
  msg(embed(
    author("TIER TEST") +
    f'<div class="etitle big">{e("crown")} HT1 · Mace</div>'
    f'<div class="edesc">{mention("Kairo")} is now <b>High Tier 1</b> in Mace — the highest tier on CMCPVP.</div>' +
    fields(("From", "<code>LT1</code>", 0), ("Score", "3 – 0", 0), ("Tester", mention("Head Tester"), 0)) +
    foot("Official Tier Test · 1 of 4 players at HT1 Mace"), thumb=HEAD)) +
  '<div class="label sub"><span class="where" style="margin-left:0">#tier-test-logs · what the tester posts</span></div>' +
  msg('<div class="plain"><code>Kairo | Mace | EU | LT1 -&gt; HT1 | 3-0 | @Kairo</code></div>'
      f'<div class="react">{e("yes")}1</div>', name="Head Tester", bot=False, time="Today at 20:41",
      avatar='<div class="av" style="background:#1a1a1e"></div>') +
  msg(f'<div class="plain">{e("no")}Another line, not posted: unknown kit <code>Bow</code>. Fix it and post again.</div>', time="Today at 21:03")
)

s3 = section("03", "Ticket panel", "#support-tickets",
  msg(embed(
    f'<div class="etitle">{e("ticket")} Support</div>'
    '<div class="edesc">Pick what you need. A private channel opens with staff — one ticket at a time.</div>'
    f'<div class="list"><div>{e("dot")}<b>General help</b> — questions, ranks, kits</div>'
    f'<div>{e("dot")}<b>Report a player</b> — cheating, abuse, bugs used to win</div>'
    f'<div>{e("dot")}<b>Appeal</b> — bans and mutes</div>'
    f'<div>{e("dot")}<b>Partnership</b> — servers and creators</div></div>' +
    foot("Average reply under 2 hours")) +
  buttons(("danger", None, "Open a ticket"), ("secondary", "alert", "Report"), ("secondary", None, "Appeal"), ("secondary", "link", "Partner")))
)

s4 = section("04", "Inside a ticket", "#ticket-0142",
  msg(embed(
    f'<div class="etitle">Ticket #0142 · Report</div>' +
    fields(("Opened by", mention("Steve"), 0), ("Player", "<code>Nyxfall</code>", 0), ("Status", f"{e('clock')} Waiting", 0),
           ("Reason", "Reach in ranked Sword, clip attached.", 1)) +
    foot("Staff will be with you shortly"), bar=RED) +
  buttons(("secondary", "shield", "Claim"), ("danger", "no", "Close"))) +
  msg(f'<div class="plain">{e("yes")} Claimed by {mention("Alex")}. Reviewing the clip now.</div>', time="Today at 21:06")
)

s5 = section("05", "Partnership", "#partners",
  msg(embed(
    author("PARTNER") +
    '<div class="etitle">Nebula Network</div>'
    '<div class="edesc">Crystal and Sword focused practice server. EU and NA nodes, weekly cash cups.</div>' +
    fields(("Members", "4,200", 0), ("Region", "EU · NA", 0), ("Since", "Dec 2026", 0)) +
    foot("CMCPVP Partner Program"), bar=WHITE) +
  buttons(("link", None, "Join Nebula")))
)

s6 = section("06", "Update", "#updates",
  msg(f'<div class="plain">{mention("Updates Ping")}</div>' + embed(
    author("UPDATE · v1.1.2") +
    '<div class="etitle">Tier tests, faster</div>'
    f'<div class="list"><div>{e("dot")}<code>/tiertest</code> puts you in the waitlist for your kit</div>'
    f'<div>{e("dot")}Results post to {chan("tier-results")} automatically</div>'
    f'<div>{e("dot")}Tier roles update the moment you rank up</div>'
    f'<div>{e("dot")}Fixed kit editor not saving offhand</div></div>' +
    foot("play.cmcpvp.net")))
)

sheet = '<div class="sheet">' + "".join(
    f'<div class="cell">{e(n, "big")}<span>:cm_{n}:</span></div>' for n in ICONS) + "</div>"
s0 = f'''<section class="wide"><div class="label"><span class="num">00</span><span class="lt">Emoji set</span><span class="where">pixel · red / white · 12×12</span></div>{sheet}</section>'''

HTML = f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0}}
body{{background:#000;color:#dbdee1;font:15px/1.375 Inter,sans-serif;padding:56px 56px 64px;width:1480px}}
header{{display:flex;align-items:flex-end;justify-content:space-between;border-bottom:1px solid #1c1c1f;padding-bottom:24px;margin-bottom:36px}}
header img{{height:64px}}
header .t{{text-align:right;color:#6d6f78;font-size:13px;letter-spacing:.08em;text-transform:uppercase}}
header .t b{{display:block;color:#f4f4f5;font:600 22px Inter Display,Inter;letter-spacing:0;text-transform:none;margin-bottom:4px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:36px 40px}}
section.wide{{grid-column:1/-1}}
.label{{display:flex;align-items:baseline;gap:12px;margin-bottom:12px}}
.num{{font:500 12px JetBrains Mono;color:{RED}}}
.lt{{font:600 15px Inter;color:#f4f4f5}}
.label.sub{{margin:6px 0 12px;padding-top:12px;border-top:1px dashed #1c1c1f}}
.where{{font:12px JetBrains Mono;color:#5c5e66;margin-left:auto}}
.chat{{background:#070708;border:1px solid #16161a;border-radius:10px;padding:18px 20px 8px}}
.msg{{display:flex;gap:16px;margin-bottom:14px}}
.av{{width:40px;height:40px;border-radius:50%;flex:none;background:#111;display:grid;place-items:center;overflow:hidden}}
.av img{{width:30px}}
.mbody{{min-width:0;flex:1}}
.mhead{{display:flex;align-items:center;gap:6px;margin-bottom:2px}}
.uname{{font-weight:600;color:#f2f3f5}} .botname{{color:{RED}}}
.app{{font:600 10px Inter;background:#5865f2;color:#fff;border-radius:3px;padding:1px 4px}}
.react{{display:inline-flex;align-items:center;gap:6px;margin-top:6px;background:rgba(227,23,43,.12);border:1px solid rgba(227,23,43,.5);border-radius:8px;padding:2px 8px;font:600 13px Inter;color:#ff8a95}} .react svg{{width:16px;height:16px;shape-rendering:crispEdges}}
.ts{{font-size:12px;color:#5c5e66;margin-left:4px}}
.plain{{color:#dbdee1}} .plain svg.e,.list svg.e{{vertical-align:-4px;margin-right:6px}}
.embed{{display:flex;gap:16px;max-width:520px;background:#0e0e10;border:1px solid #1a1a1e;border-left:4px solid;border-radius:4px;padding:12px 16px 14px 12px;margin-top:4px}}
.einner{{flex:1;min-width:0}}
.thumb{{width:72px;height:72px;border-radius:4px;image-rendering:pixelated;flex:none}}
.eauthor{{display:flex;align-items:center;gap:8px;font:600 11px Inter;letter-spacing:.12em;color:#a1a3ab;margin-bottom:8px}}
.eauthor img{{height:14px}}
.etitle{{display:flex;align-items:center;gap:8px;font:700 16px Inter;color:#fff;margin-bottom:6px}}
.etitle.big{{font-size:20px}}
.edesc{{color:#c9ccd1;font-size:14px}}
.edesc b,.list b{{color:#fff}}
.list{{display:grid;gap:4px;font-size:14px;color:#c9ccd1;margin-top:8px}}
.list div{{display:block}}
.fields{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px 16px;margin-top:12px}}
.f.full{{grid-column:1/-1}}
.fn{{font:600 12px Inter;color:#fff;margin-bottom:2px}}
.fv{{font-size:14px;color:#c9ccd1;display:flex;align-items:center;gap:6px}}
code{{font:12.5px JetBrains Mono;background:#18181b;border:1px solid #232328;border-radius:4px;padding:1px 5px;color:#f4f4f5}}
.efoot{{display:flex;align-items:center;gap:8px;font-size:12px;color:#7d808a;margin-top:12px}}
.efoot img{{height:12px}}
.mention{{background:rgba(227,23,43,.16);color:#ff8a95;border-radius:3px;padding:0 3px;font-weight:500}}
.btns{{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}}
.btn{{display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 14px;border-radius:8px;font:500 14px Inter;color:#fff}}
.btn.danger{{background:#da373c}} .btn.secondary,.btn.link{{background:#2b2d31}}
.ext{{color:#a1a3ab;font-size:12px}}
svg.e{{width:20px;height:20px;shape-rendering:crispEdges;flex:none}}
svg.be{{width:16px;height:16px;shape-rendering:crispEdges}}
.sheet{{display:grid;grid-template-columns:repeat(14,1fr);gap:10px}}
.cell{{background:#070708;border:1px solid #16161a;border-radius:10px;padding:18px 6px 12px;display:flex;flex-direction:column;align-items:center;gap:10px}}
svg.big{{width:48px;height:48px;shape-rendering:crispEdges}}
.cell span{{font:11px JetBrains Mono;color:#6d6f78}}
footer{{margin-top:40px;color:#45474e;font:12px JetBrains Mono;display:flex;justify-content:space-between}}
</style></head><body>
<svg width="0" height="0" style="position:absolute">{"".join(symbol(n, b) for n, b in ICONS.items())}</svg>
<header><img src="{b64("logo.png")}"><div class="t"><b>Discord message system</b>black · {RED} · white</div></header>
<div class="grid">{s0}{s1}{s2}{s3}{s4}{s5}{s6}</div>
<footer><span>Every block is a real Discord embed: author, title, fields, footer, thumbnail, buttons.</span><span>red bar = action · white bar = neutral</span></footer>
</body></html>'''

(D / "board.html").write_text(HTML)
print("ok")
