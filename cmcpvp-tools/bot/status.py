"""Live server status: one message that updates itself every minute, plus /status and the bot's activity.

The bot pings each server the same way the Minecraft server list does (no plugin needed). If that fails it asks
api.mcsrvstat.us before calling a server offline.

Shows per server: online / offline, players now / max, who is on, version, ping, uptime over 24h, today's peak.
Buttons: Refresh, Show IPs (copyable, only to the person who clicked).
Optional: a channel whose name shows the total ("🟢 Online: 12"), updated every 10 minutes (Discord's limit).
"""
import asyncio
import json
import struct
import time
import urllib.request

import discord
from discord import app_commands, ui

import store

RED, GREEN, GREY = 0xE3172B, 0x22C55E, 0x2B2D31
SERVERS = [  # name, flag emoji name, host, port
    ("Europe", "cm_eu", "cmcpvpeu.playwithbao.com", 32700),
    ("Asia", "cm_as", "cmcpvp.playwithbao.com", 42123),
]
JOIN = {"Europe": "cmcpvpeu.playwithbao.com", "Asia": "cmcpvp.playwithbao.com"}
client: discord.Client = None
last = {}          # name -> result dict
history = {}       # name -> [(time, online, players)] for 24h uptime and peaks


# ---------------------------------------------------------------- pinging
def _varint(n):
    out = b""
    while True:
        b = n & 0x7F
        n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out


async def _read_varint(r):
    n = shift = 0
    while True:
        b = (await r.readexactly(1))[0]
        n |= (b & 0x7F) << shift
        if not b & 0x80:
            return n
        shift += 7


async def slp(host, port, timeout=5):
    """Server List Ping. Returns the status JSON and the round trip in ms."""
    t0 = time.perf_counter()
    r, w = await asyncio.wait_for(asyncio.open_connection(host, port), timeout)
    try:
        h = host.encode()
        hs = b"\x00" + _varint(767) + _varint(len(h)) + h + struct.pack(">H", port) + b"\x01"
        w.write(_varint(len(hs)) + hs + b"\x01\x00")
        await w.drain()
        await asyncio.wait_for(_read_varint(r), timeout)
        await _read_varint(r)  # packet id
        data = await asyncio.wait_for(r.readexactly(await _read_varint(r)), timeout)
        ms = int((time.perf_counter() - t0) * 1000)
        return json.loads(data), ms
    finally:
        w.close()


def _mcsrvstat(host, port):
    req = urllib.request.Request(f"https://api.mcsrvstat.us/3/{host}:{port}", headers={"User-Agent": "CMCPVP-status/1.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.load(r)


def _text(motd):
    if isinstance(motd, str):
        return motd
    if isinstance(motd, dict):
        return (motd.get("text") or "") + "".join(_text(x) for x in motd.get("extra", []))
    if isinstance(motd, list):
        return "".join(_text(x) for x in motd)
    return ""


async def check(name, host, port):
    res = {"online": False, "players": 0, "max": 0, "names": [], "version": "", "ping": None, "motd": "", "icon": None}
    try:
        st, ms = await slp(host, port)
        p = st.get("players", {})
        res.update(online=True, players=p.get("online", 0), max=p.get("max", 0), ping=ms,
                   names=[x.get("name", "") for x in p.get("sample", []) or []],
                   version=st.get("version", {}).get("name", ""), motd=_text(st.get("description")),
                   icon=st.get("favicon"))
    except Exception:
        try:  # the bot's host may block the port; ask a public checker before saying offline
            d = await asyncio.to_thread(_mcsrvstat, host, port)
            if d.get("online"):
                p = d.get("players", {})
                res.update(online=True, players=p.get("online", 0), max=p.get("max", 0),
                           names=[x.get("name", "") for x in p.get("list", [])], version=d.get("version", ""),
                           motd=" ".join((d.get("motd") or {}).get("clean", [])), icon=d.get("icon"))
        except Exception:
            pass
    res["names"] = [n for n in res["names"] if n and "§" not in n][:12]
    now = time.time()
    h = history.setdefault(name, [])
    h.append((now, res["online"], res["players"]))
    while h and h[0][0] < now - 86400:
        h.pop(0)
    last[name] = res
    return res


async def check_all():
    return await asyncio.gather(*(check(n, h, p) for n, _, h, p in SERVERS))


# ---------------------------------------------------------------- the status message
def flag(guild, emoji_name):
    e = discord.utils.get(guild.emojis, name=emoji_name) if guild else None
    return str(e) if e else "🌍"


def uptime(name):
    h = history.get(name, [])
    return 100.0 if not h else 100.0 * sum(1 for _, on, _ in h if on) / len(h)


def peak(name):
    start = time.time() - (time.time() % 86400)  # since midnight UTC
    return max([p for t, _, p in history.get(name, []) if t >= start] or [0])


def build(guild, results=None):
    results = results or [last.get(n, {"online": False}) for n, *_ in SERVERS]
    total = sum(r.get("players", 0) for r in results if r.get("online"))
    up = sum(1 for r in results if r.get("online"))
    color = GREEN if up == len(SERVERS) else RED if up == 0 else 0xF5B400
    e = discord.Embed(color=color, title="CMCPVP · Server status",
                      description=f"**{total}** playing right now on **{up}/{len(SERVERS)}** servers.\n"
                                  "Join either address, you're sent to the closest server.\n​")
    if guild and guild.icon:
        e.set_thumbnail(url=guild.icon.url)
        e.set_author(name="CMCPVP NETWORK", icon_url=guild.icon.url)
    for (name, fl, host, port), r in zip(SERVERS, results):
        if r.get("online"):
            who = ", ".join(r.get("names", [])) or ("Nobody yet" if not r.get("players") else "Hidden")
            if r.get("players", 0) > len(r.get("names", [])) and r.get("names"):
                who += f" +{r['players'] - len(r['names'])}"
            lines = [f"🟢 **Online** · **{r['players']}**/{r['max']} players",
                     f"`{JOIN.get(name, host)}`",
                     f"Version **{r.get('version') or '?'}**" + (f" · Ping **{r['ping']} ms**" if r.get("ping") else ""),
                     f"Uptime 24h **{uptime(name):.0f}%** · Peak today **{peak(name)}**",
                     f"-# {who[:200]}"]
        else:
            lines = ["🔴 **Offline**", f"`{JOIN.get(name, host)}`", f"Uptime 24h **{uptime(name):.0f}%**",
                     "-# We're on it. Check announcements for news."]
        e.add_field(name=f"{flag(guild, fl)}  {name}", value="\n".join(lines), inline=True)
    e.add_field(name="​", value=f"-# Updated {discord.utils.format_dt(discord.utils.utcnow(), 'R')} · every minute",
                inline=False)
    e.set_footer(text="CMCPVP · Practice PvP")
    return e


class StatusView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Refresh", emoji="🔄", style=discord.ButtonStyle.secondary, custom_id="st:refresh")
    async def refresh(self, inter, _):
        await inter.response.defer()
        await check_all()
        await inter.message.edit(embed=build(inter.guild), view=StatusView())

    @ui.button(label="Show IPs", emoji="📋", style=discord.ButtonStyle.danger, custom_id="st:ips")
    async def ips(self, inter, _):
        lines = [f"**{n}**\n```{JOIN.get(n, h)}```-# or `{h}:{p}`" for n, _, h, p in SERVERS]
        await inter.response.send_message("\n".join(lines) + "\nTap and hold to copy.", ephemeral=True)


async def loop():
    await client.wait_until_ready()
    renamed = 0
    while not client.is_closed():
        try:
            results = await check_all()
            total = sum(r["players"] for r in results if r["online"])
            up = sum(1 for r in results if r["online"])
            await client.change_presence(activity=discord.Game(
                f"{total} online · CMCPVP" if up else "CMCPVP · servers offline"))
            spot = store.get("status_msg")
            if spot:
                ch = client.get_channel(spot[0])
                try:
                    msg = await ch.fetch_message(spot[1])
                    await msg.edit(embed=build(ch.guild, results), view=StatusView())
                except discord.NotFound:
                    store.put("status_msg", None)
            counter = store.get("status_counter")
            if counter and time.time() - renamed > 600:
                ch = client.get_channel(counter)
                name = f"🟢 Online: {total}" if up else "🔴 Offline"
                if ch and ch.name != name:
                    await ch.edit(name=name, reason="Live player count")
                renamed = time.time()
        except Exception as ex:
            print("status loop:", ex)
        await asyncio.sleep(60)


# ---------------------------------------------------------------- commands
status = app_commands.Group(name="status", description="Server status")


@status.command(name="now", description="Server status right now (only you see it)")
async def st_now(inter: discord.Interaction):
    await inter.response.defer(ephemeral=True, thinking=True)
    await check_all()
    await inter.followup.send(embed=build(inter.guild), ephemeral=True)


@status.command(name="setup", description="Post the live status message here; it updates every minute")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(counter="A channel (voice works best) whose name shows the player count")
async def st_setup(inter: discord.Interaction, channel: discord.TextChannel = None,
                   counter: discord.abc.GuildChannel = None):
    channel = channel or inter.channel
    await inter.response.defer(ephemeral=True, thinking=True)
    await check_all()
    msg = await channel.send(embed=build(inter.guild), view=StatusView())
    store.put("status_msg", [channel.id, msg.id])
    if counter:
        store.put("status_counter", counter.id)
    await inter.followup.send(f"Live status posted in {channel.mention}" +
                              (f", counter in {counter.mention}." if counter else "."), ephemeral=True)


def setup(bot, tree):
    global client
    client = bot
    bot.add_view(StatusView())
    tree.add_command(status)
    asyncio.get_running_loop().create_task(loop())
