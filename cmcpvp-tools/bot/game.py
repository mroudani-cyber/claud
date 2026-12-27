"""The game inside Discord: player profiles, leaderboards, who is online, ranked results. Reads the public data the
plugin already gives the website, straight from the server or through the website.

/player /compare /top /online /ip /live leaderboard /live results /live off
"""
import asyncio
import time
from urllib.parse import quote

import aiohttp
import discord
from discord import app_commands, ui

import ids
import store
from ids import embed

client = None
_cache = {}
_http = None
KIT_EMOJI = {"sword": "cm_sword", "axe": "cm_axe", "mace": "cm_mace", "crystal": "cm_crystal", "uhc": "cm_uhc",
             "pot": "cm_pot", "nethpot": "cm_nethpot", "sumo": "cm_sumo"}
NONE = discord.AllowedMentions.none()


async def api(path, age=30):
    """The JSON behind /api/<path>, or None when the game server can't be reached."""
    global _http
    hit = _cache.get(path)
    if hit and time.time() - hit[0] < age:
        return hit[1]
    if _http is None or _http.closed:
        _http = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=7), headers={"User-Agent": "Discord bot"})
    _, _, host, port = ids.servers()[0]
    data = None
    for base in (f"http://{host}:{port}", ids.SITE):
        try:
            async with _http.get(f"{base}/api/{path}") as r:
                if r.status == 200:
                    data = await r.json(content_type=None)
                    break
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
            continue
    if len(_cache) > 300:
        _cache.clear()
    _cache[path] = (time.time(), data)
    return data


def away(guild):
    return embed(ids.not_open(guild) if not ids.is_open() else "The game server isn't answering right now. Try again in a minute.")


def kit_icon(kit_id):
    n = KIT_EMOJI.get(str(kit_id).lower())
    return f"{ids.emo(n)} " if n else ""


def tier(t):
    label = str((t or {}).get("label") or "-").upper().replace(" ", "")
    return label if label != "-" else "Unranked"


def esc(n):
    return discord.utils.escape_markdown(str(n))


def head(name, size=64):
    return f"https://mc-heads.net/avatar/{quote(str(name))}/{size}"


async def names(_, current):
    """Player names for the suggestions while typing."""
    boards = await api("boards", 120) or {}
    seen = {e["name"] for b in boards.values() for e in b if e.get("name")}
    return [app_commands.Choice(name=n, value=n) for n in sorted(seen, key=str.lower) if current.lower() in n.lower()][:25]


async def kits_auto(_, current):
    ks = [{"id": "overall", "name": "Overall"}] + (await api("kits", 300) or [])
    return [app_commands.Choice(name=k["name"], value=k["id"]) for k in ks if current.lower() in k["name"].lower()][:25]


def profile(p):
    kits = sorted(p.get("kits") or [], key=lambda k: (-k.get("points", 0), -k.get("elo", 0)))
    ranked = [k for k in kits if tier(k.get("tier")) != "Unranked" or k.get("wins") or k.get("losses")]
    e = embed(f"**{p.get('points', 0)}** tier points · {esc(p.get('title') or 'Unranked')}\n"
              + ("🟢 In game now" if p.get("online") else f"Last seen <t:{int(p.get('lastSeen') or 0) // 1000}:R>" if p.get("lastSeen") else ""),
              title=esc(p["name"]), url=ids.SITE)
    e.set_thumbnail(url=f"https://mc-heads.net/body/{quote(p['name'])}/160")
    for k in ranked[:9]:
        w, l = k.get("wins", 0), k.get("losses", 0)
        e.add_field(name=f"{kit_icon(k['id'])}{k['name']}", inline=True,
                    value=f"**{tier(k.get('tier'))}** · {k.get('elo', 0)} elo\n{w}W {l}L" + (f" · #{k['position']}" if (k.get("position") or 0) > 0 else ""))
    if not ranked:
        e.add_field(name="Ranked", value="No ranked fights yet.")
    m = p.get("matches") or []
    if m:
        e.add_field(name="Last fights", inline=False, value="\n".join(
            f"{'🟩' if x.get('won') else '🟥'} {x.get('score') or ''} vs **{esc(x.get('opponent') or '?')}** · {x.get('kit')}" for x in m[:5]))
    k, d = p.get("ffaKills", 0), p.get("ffaDeaths", 0)
    if k or d:
        e.set_footer(text=f"FFA: {k} kills, {d} deaths, {k / max(1, d):.2f} K/D")
    return e


@app_commands.command(name="player", description="A player's tiers, elo and last fights")
@app_commands.describe(name="Minecraft name")
@app_commands.autocomplete(name=names)
async def player(inter: discord.Interaction, name: app_commands.Range[str, 1, 16]):
    await inter.response.defer(thinking=True)
    p = await api("player?name=" + quote(name))
    e = away(inter.guild) if p is None else embed(p["error"]) if p.get("error") else profile(p)
    await inter.followup.send(embed=e, allowed_mentions=NONE)


@app_commands.command(name="compare", description="Two players next to each other")
@app_commands.autocomplete(first=names, second=names)
async def compare(inter: discord.Interaction, first: app_commands.Range[str, 1, 16], second: app_commands.Range[str, 1, 16]):
    await inter.response.defer(thinking=True)
    a, b = await asyncio.gather(api("player?name=" + quote(first)), api("player?name=" + quote(second)))
    if a is None or b is None:
        return await inter.followup.send(embed=away(inter.guild))
    bad = a.get("error") or b.get("error")
    if bad:
        return await inter.followup.send(embed=embed(bad), allowed_mentions=NONE)
    ka, kb = ({k["id"]: k for k in x.get("kits") or []} for x in (a, b))
    lines = []
    for k in [k for k in ka if k in kb][:12]:
        x, y = ka[k].get("elo", 0), kb[k].get("elo", 0)
        mark = "◀" if x > y else "▶" if y > x else "＝"
        lines.append(f"{kit_icon(k)}**{ka[k]['name']}** · {tier(ka[k].get('tier'))} {x} {mark} {y} {tier(kb[k].get('tier'))}")
    e = embed("\n".join(lines) or "They haven't played the same kits yet.", title=f"{esc(a['name'])} vs {esc(b['name'])}")
    e.add_field(name=esc(a["name"]), value=f"{a.get('points', 0)} points")
    e.add_field(name=esc(b["name"]), value=f"{b.get('points', 0)} points")
    await inter.followup.send(embed=e, allowed_mentions=NONE)


async def board_embed(guild, kit="overall", n=10):
    rows = await api("leaderboard?kit=" + quote(kit), 45)
    if rows is None:
        return away(guild)
    ks = {k["id"]: k["name"] for k in await api("kits", 300) or []}
    medal = ["🥇", "🥈", "🥉"]
    text = "\n".join(f"{medal[i] if i < 3 else f'`{i + 1}`'} **{esc(r['name'])}** · {tier(r.get('tier'))} · {r.get('elo', 0)}"
                     + (f" · {r.get('wins', 0)}W {r.get('losses', 0)}L" if kit != "overall" else "") for i, r in enumerate(rows[:n]))
    e = embed(text or "Nobody is ranked here yet.", title=f"{kit_icon(kit)}{ks.get(kit, 'Overall')} leaderboard", url=ids.SITE)
    if rows:
        e.set_thumbnail(url=head(rows[0]["name"], 96))
    return e


@app_commands.command(name="top", description="The best players, overall or in one kit")
@app_commands.autocomplete(kit=kits_auto)
async def top(inter: discord.Interaction, kit: str = "overall"):
    await inter.response.defer(thinking=True)
    await inter.followup.send(embed=await board_embed(inter.guild, kit[:32]), view=BoardView(await kit_options()), allowed_mentions=NONE)


async def kit_options():
    ks = await api("kits", 300) or []
    return [discord.SelectOption(label="Overall", value="overall")] + [
        discord.SelectOption(label=k["name"][:100], value=k["id"][:100],
                             emoji=ids.emo(KIT_EMOJI[k["id"].lower()]) if k["id"].lower() in KIT_EMOJI else None) for k in ks[:24]]


class BoardView(ui.View):
    """Kit picker under a leaderboard. The answer is only for the person who picks."""

    def __init__(self, options=None):
        super().__init__(timeout=None)
        s = ui.Select(custom_id="gm:kit", placeholder="Another kit…", options=options or [discord.SelectOption(label="Overall", value="overall")])
        s.callback = self.pick
        self.add_item(s)

    async def pick(self, inter):
        await inter.response.defer(ephemeral=True, thinking=True)
        await inter.followup.send(embed=await board_embed(inter.guild, inter.data["values"][0]), ephemeral=True, allowed_mentions=NONE)


@app_commands.command(name="online", description="Who is playing and which fights are on")
async def online(inter: discord.Interaction):
    await inter.response.defer(thinking=True)
    d = await api("live", 10)
    if d is None:
        return await inter.followup.send(embed=away(inter.guild))
    e = embed(f"**{d.get('online', 0)}** online · **{d.get('playing', 0)}** fighting · **{d.get('queued', 0)}** in queue", title="Online now")
    ps = [esc(p["name"]) for p in d.get("players") or []]
    if ps:
        e.add_field(name="Players", value=", ".join(ps)[:1000], inline=False)
    ms = [f"**{esc(m['a']['name'])}** {m['a']['score']} - {m['b']['score']} **{esc(m['b']['name'])}** · {m['kit']}{' · ranked' if m.get('ranked') else ''}"
          for m in (d.get("matches") or [])[:8] if m.get("a") and m.get("b")]
    if ms:
        e.add_field(name="Fights", value="\n".join(ms)[:1000], inline=False)
    qs = [f"{q['name']} {q.get('ranked', 0) + q.get('unranked', 0)}" for q in d.get("queues") or [] if q.get("ranked", 0) + q.get("unranked", 0)]
    if qs:
        e.add_field(name="Queues", value=", ".join(qs)[:1000], inline=False)
    await inter.followup.send(embed=e, allowed_mentions=NONE)


def ip_text(guild):
    if not ids.is_open():
        return ids.not_open(guild)
    return "\n".join(f"{ids.emo(e)} **{n}** `{h}:{p}`" for n, e, h, p in ids.servers()) + "\nJava 1.8 to 1.21, cracked or premium. `/region` in game changes the server."


@app_commands.command(name="ip", description="How to join the server")
async def ip(inter: discord.Interaction):
    v = ui.View()
    v.add_item(ui.Button(label="Website", url=ids.SITE))
    await inter.response.send_message(embed=embed(ip_text(inter.guild), title="Joining CMCPVP"), view=v)


live = app_commands.Group(name="live", description="Messages that keep themselves up to date",
                          default_permissions=discord.Permissions(manage_guild=True))


@live.command(name="leaderboard", description="Post a leaderboard here that updates every 5 minutes")
@app_commands.autocomplete(kit=kits_auto)
async def live_board(inter: discord.Interaction, kit: str = "overall", channel: discord.TextChannel = None):
    await inter.response.defer(ephemeral=True, thinking=True)
    ch = channel or inter.channel
    msg = await ch.send(embed=await board_embed(inter.guild, kit), view=BoardView(await kit_options()))
    store.put("live_boards", [b for b in store.get("live_boards") or [] if b[2] != kit] + [[ch.id, msg.id, kit]])
    await inter.followup.send(f"Posted in {ch.mention}. It updates by itself.", ephemeral=True)


@live.command(name="results", description="Post every ranked result in a channel")
async def live_results(inter: discord.Interaction, channel: discord.TextChannel):
    store.put("feed_channel", channel.id)
    store.put("feed_at", int(time.time() * 1000))
    await inter.response.send_message(f"Ranked results go to {channel.mention} from now on.", ephemeral=True)


@live.command(name="off", description="Stop the live leaderboards and the ranked results")
async def live_off(inter: discord.Interaction):
    store.put("feed_channel", None)
    store.put("live_boards", [])
    await inter.response.send_message("Stopped. You can delete the old messages.", ephemeral=True)


async def feed():
    ch = client.get_channel(store.get("feed_channel") or 0)
    if not ch:
        return
    d = await api("live", 20)
    if not d:
        return
    since = store.get("feed_at") or 0
    new = sorted((f for f in d.get("feed") or [] if f.get("type") == "match" and f.get("ranked") and f.get("at", 0) > since), key=lambda f: f["at"])
    for f in new:
        e = embed(f"**{esc(f['winner'])}** beat **{esc(f['loser'])}**\n{f.get('kit')} · {f.get('score') or ''} · +{abs(f.get('delta') or 0)} elo")
        e.set_thumbnail(url=head(f["winner"]))
        store.put("feed_at", f["at"])
        await ch.send(embed=e, allowed_mentions=NONE)


async def refresh_boards():
    keep = []
    for ch_id, msg_id, kit in store.get("live_boards") or []:
        ch = client.get_channel(ch_id)
        if not ch:
            continue
        try:
            if await api("leaderboard?kit=" + quote(kit), 45) is not None:  # keep the last standings while the server is off
                await ch.get_partial_message(msg_id).edit(embed=await board_embed(ch.guild, kit), view=BoardView(await kit_options()))
            keep.append([ch_id, msg_id, kit])
        except discord.NotFound:
            continue
        except discord.HTTPException:
            keep.append([ch_id, msg_id, kit])
    store.put("live_boards", keep)


async def loop():
    await client.wait_until_ready()
    n = 0
    while not client.is_closed():
        for job in (feed, *([refresh_boards] if n % 10 == 0 else [])):
            try:
                await job()
            except Exception as ex:
                print("game loop:", repr(ex))
        n += 1
        await asyncio.sleep(30)


def setup(bot, tree):
    global client
    client = bot
    bot.add_view(BoardView())
    for c in (player, compare, top, online, ip, live):
        tree.add_command(c)
    asyncio.get_running_loop().create_task(loop())
