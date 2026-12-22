"""CMCPVP tickets: dropdown panel, a pop-up form per ticket type, private ticket channels and staff tools.

Features
- Panel with a dropdown: General help, Report a player, Appeal, Partnership, Bug report, Staff application, Other.
- Every type opens a pop-up form with its own questions; the answers land in the ticket.
- One private channel per ticket (ticket-0042-name) in a Tickets category, only the member and that type's staff see it.
- Partnership and staff applications only go to management.
- Claim / unclaim / transfer, close, close with reason, close request (member confirms), reopen, delete.
- Add or remove members, rename, priority (low → urgent, urgent pings management), lock / unlock.
- HTML transcript on close: posted in staff logs and sent to the member with a 1-5 star rating and feedback.
- Limits: open tickets per member, cooldown after closing, blacklist, staff applications gated by member count.
- Auto-close: a member who stops answering gets a reminder, then the ticket closes itself.
- Closed tickets delete themselves 10 seconds after closing, or after /ticket settings delete_after_minutes (transcript kept).
- Saved replies (/tag), statistics (/ticket stats), support hours note, staff ping on open.
"""
import asyncio
import datetime as dt
import html
import io
import json
import os
import re

import discord
from discord import app_commands, ui

import store

RED, WHITE, GREY = 0xE3172B, 0xF4F4F5, 0x2B2D31
try:  # black and red icon emojis uploaded to the server (assets/icons, Lucide, ISC licence)
    IC = json.load(open(os.path.join(os.path.dirname(__file__), "assets", "icons", "ids.json")))
except OSError:
    IC = {}


def ic(key, fallback):
    return IC.get(key, fallback)


ICON = "https://cdn.discordapp.com/icons/1574852051366707240/5c6bfc12a42f832548570bd1d18a027d.png?size=128"
CATEGORY = "🎫 Tickets"
STAFF_APPS_AT = 100
# Discord role names, exactly as they are on the server
MANAGEMENT = ["Owner", "Co Owner", "Client owner", "Executive", "Manager"]
SUPPORT = MANAGEMENT + ["Senior Admin", "Admin", "Senior Moderator", "Moderator", "Senior Helper", "Helper",
                        "Support Team"]
NO_PING = ("Owner", "Co Owner")
URGENT = ["Manager", "Senior Admin", "Admin"]
PRIORITY = {"low": ("🟢", "Low"), "normal": ("⚪", "Normal"), "high": ("🟠", "High"), "urgent": ("🔴", "Urgent")}

# key: (label, emoji, short description, staff roles, form questions [(label, placeholder, long?, required)])
TYPES = {
    "general": ("General help", ic("general", "❓"), "Questions about the server, ranks or kits", SUPPORT, [
        ("What do you need help with?", "Tell us as much as you can", True, True)]),
    "report": ("Report a player", ic("report", "🚨"), "Cheating, abuse or unfair play", SUPPORT, [
        ("Player's in-game name", "Exact name", False, True),
        ("What did they do?", "Cheating, abuse, bug abuse...", True, True),
        ("Proof (clip or screenshot link)", "YouTube, Medal, imgur...", False, False),
        ("When did it happen?", "Date and time, roughly", False, False)]),
    "appeal": ("Appeal", ic("appeal", "⚖️"), "Bans, mutes and timeouts", SUPPORT, [
        ("Punishment and where", "Ban, mute or timeout, in game or on Discord", False, True),
        ("When were you punished?", "Date, roughly", False, False),
        ("Why should it be lifted?", "Be honest, it helps", True, True)]),
    "partner": ("Partnership", ic("partner", "🤝"), "Servers and creators", MANAGEMENT, [
        ("Server or channel name", "Name", False, True),
        ("Members or followers", "Numbers and links", False, True),
        ("What are you offering?", "What we both get out of it", True, True)]),
    "bug": ("Bug report", ic("bug", "🐛"), "Something broken in game or on Discord", SUPPORT, [
        ("Where is the bug?", "Kit, arena, menu, command...", False, True),
        ("What happens?", "And what should happen instead", True, True),
        ("How do we make it happen?", "Steps, if you know them", True, False)]),
    "staff": ("Staff application", ic("staff", "👑"), "Join the team", MANAGEMENT, [
        ("Position", "Helper / Moderator / Tester / Builder / Media", False, True),
        ("Minecraft name and age", "Name, age", False, True),
        ("Region, timezone, hours a week", "EU, GMT+1, about 10 hours", False, True),
        ("Staff experience", "Servers, roles, how long", True, True),
        ("Why you, and why CMCPVP", "", True, True)]),
    "other": ("Other", ic("other", "📩"), "Anything else", SUPPORT, [
        ("Subject", "One line", False, True),
        ("Details", "", True, True)]),
}

client: discord.Client = None
STAFF_LOGS = 0


def roles_named(guild, names):
    # managed = a bot's own role, which can share a name with a staff role
    return [r for r in guild.roles if r.name in names and not r.managed]


def is_staff(member, kind=None):
    names = TYPES[kind][3] if kind else SUPPORT
    return isinstance(member, discord.Member) and (
        member.guild_permissions.administrator or any(r.name in names and not r.managed for r in member.roles))


def ticket_of(channel):
    return store.one("SELECT * FROM tickets WHERE channel_id=?", channel.id) if channel else None


def dur(seconds):
    seconds = int(seconds or 0)
    d, h, m = seconds // 86400, seconds % 86400 // 3600, seconds % 3600 // 60
    return " ".join(x for x in (f"{d}d" if d else "", f"{h}h" if h else "", f"{m}m" if m else "") if x) or "under a minute"


async def log(guild, embed, file=None):
    ch = guild.get_channel(STAFF_LOGS)
    if ch:
        await ch.send(embed=embed, file=file, allowed_mentions=discord.AllowedMentions.none())


# ---------------------------------------------------------------- look and feel (/ticket style)
PRESETS = {"red": 0xE3172B, "crimson": 0x9B0F1F, "white": 0xF4F4F5, "black": 0x111113, "blue": 0x3B82F6,
           "cyan": 0x22D3EE, "green": 0x22C55E, "lime": 0xA3E635, "gold": 0xF5B400, "orange": 0xF97316,
           "pink": 0xEC4899, "purple": 0x8B5CF6, "blurple": 0x5865F2}
CYCLE = [0xE3172B, 0xF97316, 0xF5B400, 0x22C55E, 0x22D3EE, 0x3B82F6, 0x8B5CF6, 0xEC4899]
EMOJI_PACKS = {  # server emoji names per ticket type; missing ones fall back to the default emoji
    "animated": {"general": "sparkles", "report": "warning", "appeal": "pray", "partner": "heartfire",
                 "bug": "boom", "staff": "crown_a", "other": "megaphone_a"},
    "minecraft": {"general": "mc_compass", "report": "mc_fire", "appeal": "mc_clock", "partner": "mc_chest",
                  "bug": "mc_zombie", "staff": "diamond_a", "other": "mc_portal"},
}
BUTTONS = {"red": discord.ButtonStyle.danger, "grey": discord.ButtonStyle.secondary,
           "green": discord.ButtonStyle.success, "blue": discord.ButtonStyle.primary}
_cycle = [0]


def parse_color(text):
    t = text.strip().lower().replace(" ", "")
    if t in PRESETS:
        return PRESETS[t]
    if re.fullmatch(r"#?[0-9a-f]{6}", t):
        return int(t.lstrip("#"), 16)
    m = re.fullmatch(r"(?:rgb\()?(\d{1,3}),(\d{1,3}),(\d{1,3})\)?", t)
    if m and all(int(x) < 256 for x in m.groups()):
        r, g, b = map(int, m.groups())
        return r << 16 | g << 8 | b
    raise ValueError("use a name (red, blue, gold...), a hex code like #e3172b, or RGB like 227,23,43")


def color():
    if store.get("tk_rainbow"):
        _cycle[0] += 1
        return CYCLE[_cycle[0] % len(CYCLE)]
    c = store.get("tk_color")
    return RED if c is None else int(c)


def emoji(kind):
    return (store.get("tk_emojis") or {}).get(kind) or TYPES[kind][1]


def pemoji(kind):
    try:
        return discord.PartialEmoji.from_str(emoji(kind))
    except Exception:
        return TYPES[kind][1]


def base_embed(title, desc=None, col=None):
    e = discord.Embed(title=title, description=desc, color=color() if col is None else col,
                      timestamp=dt.datetime.now(dt.timezone.utc))
    e.set_footer(text=store.get("tk_footer") or "CMCPVP Support")
    return e


# ---------------------------------------------------------------- panel and forms
def panel_embed(guild, col=None):
    how = "menu" if store.get("tk_layout") != "buttons" else "buttons"
    e = discord.Embed(color=col if col is not None else color(), title=store.get("tk_title") or "Support",
                      description=store.get("tk_desc") or (
                          f"Pick what you need from the {how} below. A short form pops up, then a private "
                          "channel opens with our team. Please open one ticket per problem."))
    e.set_author(name="CMCPVP · SUPPORT", icon_url=ICON)
    e.add_field(name="What we help with", inline=False, value="\n".join(
        f"{emoji(k)} **{v[0]}** · {v[2]}" for k, v in TYPES.items()))
    hours = store.get("support_hours")
    if hours:
        e.add_field(name="Support hours", value=hours, inline=False)
    if store.get("tk_banner"):
        e.set_image(url=store.get("tk_banner"))
    if store.get("tk_thumb"):
        e.set_thumbnail(url=store.get("tk_thumb"))
    e.set_footer(text=store.get("tk_footer") or "Don't DM staff, open a ticket instead.")
    return e


class TicketForm(ui.Modal):
    def __init__(self, kind):
        label = TYPES[kind][0]
        super().__init__(title=f"{label} · CMCPVP"[:45], timeout=900)
        self.kind = kind
        self.inputs = []
        for q, ph, long, req in TYPES[kind][4][:5]:
            t = ui.TextInput(label=q[:45], placeholder=ph[:100] or None, required=req,
                             style=discord.TextStyle.paragraph if long else discord.TextStyle.short,
                             max_length=1000 if long else 120)
            self.inputs.append(t)
            self.add_item(t)

    async def on_submit(self, inter):
        await inter.response.defer(ephemeral=True, thinking=True)
        try:
            ch = await open_ticket(inter.guild, inter.user, self.kind, [(i.label, i.value) for i in self.inputs])
            await inter.followup.send(f"Your ticket is open: {ch.mention}", ephemeral=True)
        except Exception as ex:
            await inter.followup.send(f"Couldn't open a ticket: {ex}", ephemeral=True)


def can_open(member, kind):
    """None if allowed, otherwise why not."""
    b = store.one("SELECT reason FROM blacklist WHERE user_id=?", member.id)
    if b:
        return f"You can't open tickets right now ({b['reason'] or 'blacklisted'}). Contact management if you think this is wrong."
    mine = store.q("SELECT * FROM tickets WHERE user_id=? AND status='open'", member.id)
    for t in mine:
        ch = member.guild.get_channel(t["channel_id"])
        if t["kind"] == kind and ch:
            return f"You already have a {TYPES[kind][0].lower()} ticket open: {ch.mention}"
    live = [t for t in mine if member.guild.get_channel(t["channel_id"])]
    if len(live) >= int(store.get("ticket_max_open")):
        return f"You can have {store.get('ticket_max_open')} tickets open at once. Close one first."
    last = store.one("SELECT MAX(closed) AS c FROM tickets WHERE user_id=?", member.id)
    wait = int(store.get("ticket_cooldown_min")) * 60
    if last and last["c"] and store.now() - last["c"] < wait and not is_staff(member):
        return f"Please wait {int((wait - (store.now() - last['c'])) // 60) + 1} more minute(s) before opening another ticket."
    if kind == "staff" and member.guild.member_count < STAFF_APPS_AT:
        return (f"Staff applications open at **{STAFF_APPS_AT} members**. We're at **{member.guild.member_count}**, "
                "invite your friends and check back soon.")
    return None


async def start(inter, kind):
    why = can_open(inter.user, kind)
    if why:
        await inter.response.send_message(why, ephemeral=True)
    else:
        await inter.response.send_modal(TicketForm(kind))


class PanelSelect(ui.Select):
    def __init__(self):
        super().__init__(custom_id="tk:select", placeholder=store.get("tk_placeholder") or "Choose a ticket type…",
                         min_values=1, max_values=1,
                         options=[discord.SelectOption(label=v[0], value=k, emoji=pemoji(k), description=v[2][:100])
                                  for k, v in TYPES.items()])

    async def callback(self, inter):
        await start(inter, self.values[0])
        try:  # reset the dropdown so the same option can be picked again
            await inter.message.edit(view=Panel())
        except discord.HTTPException:
            pass


class PanelButton(ui.Button):
    def __init__(self, kind):
        style = BUTTONS.get(store.get("tk_button") or "grey", discord.ButtonStyle.secondary)
        if kind == "general" and (store.get("tk_button") or "grey") == "grey":
            style = discord.ButtonStyle.danger  # the main one stands out in the brand red
        super().__init__(label=TYPES[kind][0], emoji=pemoji(kind), style=style, custom_id=f"tk:btn:{kind}")
        self.kind = kind

    async def callback(self, inter):
        await start(inter, self.kind)


class Panel(ui.View):
    def __init__(self, layout=None):
        super().__init__(timeout=None)
        layout = layout or store.get("tk_layout") or "dropdown"
        if layout == "buttons":
            for k in TYPES:
                self.add_item(PanelButton(k))
        else:
            self.add_item(PanelSelect())


BANNER_DIR = __import__("pathlib").Path(__file__).resolve().parent / "assets"


def panel_files():
    b = store.get("tk_banner") or ""
    if b.startswith("attachment://") and (BANNER_DIR / b[13:]).exists():
        return [discord.File(BANNER_DIR / b[13:], filename=b[13:])]
    return []


def remember_panel(msg):
    panels = [p for p in (store.get("tk_panels") or []) if p[1] != msg.id]
    store.put("tk_panels", panels + [[msg.channel.id, msg.id]])


async def refresh_panels(col=None, upload=True):
    """Re-draw every ticket panel with the current style. Returns how many were updated."""
    done, keep = 0, []
    for ch_id, msg_id in store.get("tk_panels") or []:
        ch = client.get_channel(ch_id)
        try:
            msg = await ch.fetch_message(msg_id)
        except Exception:
            continue
        keep.append([ch_id, msg_id])
        e = panel_embed(msg.guild, col)
        if not store.get("tk_banner") and msg.embeds and msg.embeds[0].image:
            e.set_image(url=msg.embeds[0].image.url)  # keep a banner that was there before
        files = panel_files() if upload else []
        if files:
            await msg.edit(embed=e, view=Panel(), attachments=files)
        else:  # leave the files already on the message alone
            await msg.edit(embed=e, view=Panel())
        done += 1
    store.put("tk_panels", keep)
    return done


async def cycle_panels():
    """'Animated' panel: the colour slowly moves through the rainbow while tk_cycle is on."""
    await client.wait_until_ready()
    i = 0
    while not client.is_closed():
        if store.get("tk_cycle"):
            i += 1
            try:
                await refresh_panels(CYCLE[i % len(CYCLE)], upload=False)
            except Exception as ex:
                print("panel cycle:", ex)
        await asyncio.sleep(90)


async def category(guild):
    cat = discord.utils.get(guild.categories, name=CATEGORY)
    if cat:
        return cat
    over = {guild.default_role: discord.PermissionOverwrite(view_channel=False),
            guild.me: discord.PermissionOverwrite(view_channel=True, manage_channels=True, manage_permissions=True)}
    return await guild.create_category(CATEGORY, overwrites=over, reason="Tickets")


def slug(name):
    return re.sub(r"[^a-z0-9]+", "", name.lower())[:16] or "member"


async def open_ticket(guild, member, kind, answers):
    why = can_open(member, kind)
    if why:
        raise RuntimeError(why)
    label, _, _, staff_names, _ = TYPES[kind]
    emo = emoji(kind)
    num = store.run("INSERT INTO tickets(user_id,kind,created,last_user,subject) VALUES(?,?,?,?,?)",
                    member.id, kind, store.now(), store.now(), (answers[0][1] if answers else label)[:100])
    staff = roles_named(guild, staff_names)
    over = {guild.default_role: discord.PermissionOverwrite(view_channel=False),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True,
                                                  manage_permissions=True, manage_messages=True, embed_links=True,
                                                  attach_files=True, read_message_history=True),
            member: discord.PermissionOverwrite(view_channel=True, send_messages=True, attach_files=True,
                                                embed_links=True, read_message_history=True)}
    for r in staff:
        over[r] = discord.PermissionOverwrite(view_channel=True, send_messages=True, attach_files=True,
                                              embed_links=True, read_message_history=True, manage_messages=True)
    try:
        ch = await guild.create_text_channel(
            f"{kind}-{num:04d}-{slug(member.name)}", category=await category(guild), overwrites=over,
            topic=f"{label} · opened by {member} ({member.id}) · ticket #{num}", reason=f"Ticket #{num}")
    except Exception:
        store.run("DELETE FROM tickets WHERE num=?", num)
        raise
    store.run("UPDATE tickets SET channel_id=? WHERE num=?", ch.id, num)

    e = base_embed(f"{emo}  {label}", f"Thanks {member.mention}, our team will be with you soon.\n"
                                      "Add anything else below: screenshots, clips, details.")
    e.set_author(name=f"TICKET #{num:04d}", icon_url=member.display_avatar.url)
    for q, a in answers:
        e.add_field(name=q, value=(a or "-")[:1024], inline=False)
    e.add_field(name="Opened by", value=member.mention, inline=True)
    e.add_field(name="Claimed by", value="Nobody yet", inline=True)
    e.add_field(name="Priority", value=" ".join(PRIORITY["normal"]), inline=True)
    hours = store.get("support_hours")
    if hours:
        e.add_field(name="Support hours", value=hours, inline=False)
    ping = " ".join(r.mention for r in staff if r.name not in NO_PING) if store.get("ping_staff") else ""
    msg = await ch.send(content=f"{member.mention} {ping}".strip(), embed=e, view=Controls(),
                        allowed_mentions=discord.AllowedMentions(users=True, roles=True))
    await msg.pin(reason="Ticket info")
    le = base_embed("Ticket opened", f"{ch.mention} · **{label}** · #{num:04d}", WHITE)
    le.add_field(name="Member", value=f"{member.mention} `{member.id}`")
    await log(guild, le)
    return ch


# ---------------------------------------------------------------- in-ticket controls
def info_message_update(embed, field, value):
    for i, f in enumerate(embed.fields):
        if f.name == field:
            embed.set_field_at(i, name=field, value=value, inline=f.inline)
    return embed


async def update_info(channel, field, value):
    pins = await channel.pins()
    for m in pins:
        if m.author == channel.guild.me and m.embeds:
            await m.edit(embed=info_message_update(m.embeds[0], field, value))
            return


async def staff_guard(inter, t):
    if not t:
        await inter.response.send_message("This isn't an open ticket.", ephemeral=True)
        return False
    if not is_staff(inter.user, t["kind"]):
        await inter.response.send_message("Only staff can do that.", ephemeral=True)
        return False
    return True


class Controls(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ToolSelect())

    @ui.button(label="Claim", emoji=ic("claim", "🙋"), style=discord.ButtonStyle.secondary, custom_id="tk:claim")
    async def claim(self, inter, _):
        t = ticket_of(inter.channel)
        if not await staff_guard(inter, t):
            return
        if t["claimed_by"] == inter.user.id:
            store.run("UPDATE tickets SET claimed_by=NULL WHERE num=?", t["num"])
            await inter.response.send_message(f"{inter.user.mention} unclaimed this ticket.")
            return await update_info(inter.channel, "Claimed by", "Nobody yet")
        if t["claimed_by"] and not inter.user.guild_permissions.administrator:
            return await inter.response.send_message(f"Already claimed by <@{t['claimed_by']}>.", ephemeral=True)
        store.run("UPDATE tickets SET claimed_by=?, first_response=COALESCE(first_response, ?) WHERE num=?",
                  inter.user.id, store.now(), t["num"])
        await inter.response.send_message(embed=base_embed("Claimed", f"{inter.user.mention} is handling this ticket.", WHITE))
        await update_info(inter.channel, "Claimed by", inter.user.mention)

    @ui.button(label="Close", emoji=ic("close", "🔒"), style=discord.ButtonStyle.danger, custom_id="tk:close")
    async def close(self, inter, _):
        t = ticket_of(inter.channel)
        if not t or t["status"] != "open":
            return await inter.response.send_message("This ticket is already closed.", ephemeral=True)
        if not (is_staff(inter.user, t["kind"]) or inter.user.id == t["user_id"]):
            return await inter.response.send_message("You can't close this ticket.", ephemeral=True)
        await inter.response.send_message("Close this ticket?", view=ConfirmClose(), ephemeral=True)

    @ui.button(label="Close with reason", emoji=ic("reason", "📝"), style=discord.ButtonStyle.secondary, custom_id="tk:closer")
    async def close_reason(self, inter, _):
        t = ticket_of(inter.channel)
        if not await staff_guard(inter, t):
            return
        await inter.response.send_modal(ReasonForm())


class ConfirmClose(ui.View):
    def __init__(self):
        super().__init__(timeout=60)

    @ui.button(label="Yes, close it", style=discord.ButtonStyle.danger)
    async def yes(self, inter, _):
        await inter.response.edit_message(content="Closing…", view=None)
        await close_ticket(inter.channel, inter.user, "Closed with the button")


class ReasonForm(ui.Modal, title="Close ticket"):
    reason = ui.TextInput(label="Reason", style=discord.TextStyle.paragraph, max_length=500,
                          placeholder="Shown to the member and saved in the logs")

    async def on_submit(self, inter):
        await inter.response.send_message("Closing…", ephemeral=True)
        await close_ticket(inter.channel, inter.user, self.reason.value)


class ToolSelect(ui.Select):
    def __init__(self):
        opts = [("add", "Add a member", "➕"), ("remove", "Remove a member", "➖"), ("rename", "Rename ticket", "✏️"),
                ("priority", "Set priority", "🚩"), ("transfer", "Transfer to staff", "🔁"),
                ("request", "Ask the member to close", "📨"), ("lock", "Lock / unlock member", "🔐"),
                ("transcript", "Save transcript now", "📄")]
        super().__init__(custom_id="tk:tools", placeholder="Staff tools…",
                         options=[discord.SelectOption(label=l, value=v, emoji=e) for v, l, e in opts])

    async def callback(self, inter):
        t = ticket_of(inter.channel)
        if not await staff_guard(inter, t):
            return
        v = self.values[0]
        if v in ("add", "remove", "transfer"):
            await inter.response.send_message(
                {"add": "Who should be added?", "remove": "Who should be removed?",
                 "transfer": "Transfer to which staff member?"}[v], view=PickUser(v), ephemeral=True)
        elif v == "rename":
            await inter.response.send_modal(RenameForm())
        elif v == "priority":
            await inter.response.send_message("Pick a priority:", view=PickPriority(), ephemeral=True)
        elif v == "request":
            await inter.response.send_message("Sent.", ephemeral=True)
            await inter.channel.send(
                content=f"<@{t['user_id']}>", view=CloseRequest(),
                embed=base_embed("Can we close this?", f"{inter.user.mention} thinks your problem is solved. "
                                 "Close the ticket, or keep it open if you still need help.", WHITE),
                allowed_mentions=discord.AllowedMentions(users=True))
        elif v == "lock":
            member = inter.guild.get_member(t["user_id"])
            if not member:
                return await inter.response.send_message("The member left the server.", ephemeral=True)
            ow = inter.channel.overwrites_for(member)
            ow.send_messages = not (ow.send_messages is not False)
            await inter.channel.set_permissions(member, overwrite=ow)
            state = "unlocked" if ow.send_messages else "locked"
            await inter.response.send_message(f"🔐 {member.mention} is {state} by {inter.user.mention}.")
        elif v == "transcript":
            await inter.response.defer(ephemeral=True, thinking=True)
            f = await transcript(inter.channel, t)
            await inter.followup.send("Transcript so far:", file=f, ephemeral=True)
        try:
            await inter.message.edit(view=Controls())  # reset the dropdown
        except discord.HTTPException:
            pass


class PickUser(ui.View):
    def __init__(self, action):
        super().__init__(timeout=120)
        self.action = action
        sel = ui.UserSelect(placeholder="Pick someone", min_values=1, max_values=1)
        sel.callback = self.picked
        self.add_item(sel)

    async def picked(self, inter):
        who = self.children[0].values[0]
        ch = inter.channel
        t = ticket_of(ch)
        if self.action == "add":
            await ch.set_permissions(who, view_channel=True, send_messages=True, attach_files=True, read_message_history=True)
            await inter.response.edit_message(content=f"Added {who.mention}.", view=None)
            await ch.send(f"➕ {who.mention} was added by {inter.user.mention}.", allowed_mentions=discord.AllowedMentions(users=[who]))
        elif self.action == "remove":
            if who.id == t["user_id"]:
                return await inter.response.edit_message(content="That's the ticket owner. Close the ticket instead.", view=None)
            await ch.set_permissions(who, overwrite=None)
            await inter.response.edit_message(content=f"Removed {who.mention}.", view=None)
            await ch.send(f"➖ {who.mention} was removed by {inter.user.mention}.")
        else:
            if not is_staff(who, t["kind"]):
                return await inter.response.edit_message(content=f"{who.mention} isn't staff for this ticket type.", view=None)
            store.run("UPDATE tickets SET claimed_by=? WHERE num=?", who.id, t["num"])
            await inter.response.edit_message(content="Transferred.", view=None)
            await ch.send(f"🔁 {inter.user.mention} handed this ticket to {who.mention}.",
                          allowed_mentions=discord.AllowedMentions(users=[who]))
            await update_info(ch, "Claimed by", who.mention)


class RenameForm(ui.Modal, title="Rename ticket"):
    name = ui.TextInput(label="New name", max_length=60, placeholder="e.g. hacker-report-steve")

    async def on_submit(self, inter):
        t = ticket_of(inter.channel)
        new = re.sub(r"[^a-z0-9-]+", "-", self.name.value.lower()).strip("-") or "ticket"
        await inter.response.send_message(f"✏️ Renamed to **{new}** by {inter.user.mention}.")
        await inter.channel.edit(name=f"{new}-{t['num']:04d}")


class PickPriority(ui.View):
    def __init__(self):
        super().__init__(timeout=120)
        for k, (e, label) in PRIORITY.items():
            b = ui.Button(label=label, emoji=e, style=discord.ButtonStyle.danger if k == "urgent" else discord.ButtonStyle.secondary)
            b.callback = self.make(k)
            self.add_item(b)

    def make(self, k):
        async def cb(inter):
            t = ticket_of(inter.channel)
            store.run("UPDATE tickets SET priority=? WHERE num=?", k, t["num"])
            await inter.response.edit_message(content=f"Priority set to {PRIORITY[k][1]}.", view=None)
            await update_info(inter.channel, "Priority", " ".join(PRIORITY[k]))
            ping = ""
            if k == "urgent":
                ping = " ".join(r.mention for r in roles_named(inter.guild, URGENT))
            await inter.channel.send(f"{PRIORITY[k][0]} Priority is now **{PRIORITY[k][1]}** ({inter.user.mention}). {ping}".strip(),
                                     allowed_mentions=discord.AllowedMentions(roles=True))
            name = re.sub(r"^[🟢⚪🟠🔴]-?", "", inter.channel.name)
            try:
                await asyncio.wait_for(inter.channel.edit(name=(PRIORITY[k][0] + "-" if k != "normal" else "") + name), 5)
            except Exception:
                pass  # Discord only allows 2 renames per 10 minutes
        return cb


class CloseRequest(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Close it", emoji=ic("yes", "✅"), style=discord.ButtonStyle.success, custom_id="tk:cr_yes")
    async def yes(self, inter, _):
        t = ticket_of(inter.channel)
        if not t or not (inter.user.id == t["user_id"] or is_staff(inter.user, t["kind"])):
            return await inter.response.send_message("Only the ticket owner can answer this.", ephemeral=True)
        await inter.response.edit_message(view=None)
        await close_ticket(inter.channel, inter.user, "Solved (the member agreed to close)")

    @ui.button(label="I still need help", emoji=ic("help", "🙋"), style=discord.ButtonStyle.secondary, custom_id="tk:cr_no")
    async def no(self, inter, _):
        t = ticket_of(inter.channel)
        if not t or inter.user.id != t["user_id"]:
            return await inter.response.send_message("Only the ticket owner can answer this.", ephemeral=True)
        await inter.response.edit_message(view=None)
        await inter.channel.send(f"{inter.user.mention} still needs help, the ticket stays open.")


class Closed(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Reopen", emoji=ic("reopen", "🔓"), style=discord.ButtonStyle.success, custom_id="tk:reopen")
    async def reopen(self, inter, _):
        t = ticket_of(inter.channel)
        if not await staff_guard(inter, t):
            return
        member = inter.guild.get_member(t["user_id"])
        if member:
            await inter.channel.set_permissions(member, view_channel=True, send_messages=True, attach_files=True,
                                                read_message_history=True)
        store.run("UPDATE tickets SET status='open', closed=NULL, warned=0, last_user=? WHERE num=?", store.now(), t["num"])
        await inter.response.edit_message(view=None)
        await inter.channel.send(content=member.mention if member else None,
                                 embed=base_embed("Reopened", f"{inter.user.mention} reopened this ticket.", WHITE),
                                 view=Controls())

    @ui.button(label="Transcript", emoji=ic("transcript", "📄"), style=discord.ButtonStyle.secondary, custom_id="tk:tx")
    async def tx(self, inter, _):
        t = ticket_of(inter.channel)
        if not await staff_guard(inter, t):
            return
        await inter.response.defer(ephemeral=True, thinking=True)
        await inter.followup.send(file=await transcript(inter.channel, t), ephemeral=True)

    @ui.button(label="Delete", emoji=ic("delete", "🗑️"), style=discord.ButtonStyle.danger, custom_id="tk:delete")
    async def delete(self, inter, _):
        t = ticket_of(inter.channel)
        if not await staff_guard(inter, t):
            return
        await inter.response.send_message("Deleting this channel in 5 seconds…")
        await asyncio.sleep(5)
        await inter.channel.delete(reason=f"Ticket deleted by {inter.user}")


# ---------------------------------------------------------------- closing, transcripts, ratings
async def transcript(channel, t):
    rows = []
    async for m in channel.history(limit=None, oldest_first=True):
        body = html.escape(m.content or "").replace("\n", "<br>")
        body = re.sub(r"&lt;@!?(\d+)&gt;", lambda x: f"<span class=m>@{html.escape(str(channel.guild.get_member(int(x.group(1))) or x.group(1)))}</span>", body)
        for e in m.embeds:
            parts = [html.escape(x) for x in (e.title or "", e.description or "") if x]
            parts += [f"<b>{html.escape(f.name)}</b><br>{html.escape(f.value)}" for f in e.fields]
            body += f"<div class=e>{'<br>'.join(parts)}</div>"
        for a in m.attachments:
            if (a.content_type or "").startswith("image"):
                body += f"<div><img src='{a.url}'></div>"
            else:
                body += f"<div><a href='{a.url}'>📎 {html.escape(a.filename)}</a></div>"
        role_col = "#e3172b" if is_staff(m.author) else "#f4f4f5"
        rows.append(f"<div class=r><img class=a src='{m.author.display_avatar.url}'><div><span class=n style='color:{role_col}'>"
                    f"{html.escape(m.author.display_name)}</span><span class=t>{m.created_at:%d %b %Y %H:%M} UTC</span>"
                    f"<div class=b>{body}</div></div></div>")
    kind = TYPES.get(t["kind"], ("Ticket",))[0]
    page = f"""<!doctype html><meta charset=utf-8><title>Ticket #{t['num']:04d}</title>
<style>body{{background:#0e0e10;color:#e9e9ea;font:15px/1.45 system-ui,sans-serif;margin:0}}header{{background:#e3172b;color:#fff;padding:18px 24px}}
header h1{{margin:0;font-size:22px}}header p{{margin:4px 0 0;opacity:.9}}main{{max-width:900px;margin:0 auto;padding:16px}}
.r{{display:flex;gap:12px;padding:10px 6px;border-bottom:1px solid #1d1d21}}.a{{width:40px;height:40px;border-radius:50%}}
.n{{font-weight:700;margin-right:8px}}.t{{color:#8b8b93;font-size:12px}}.b{{margin-top:3px;word-wrap:break-word}}
.e{{border-left:4px solid #e3172b;background:#18181b;padding:8px 12px;margin-top:6px;border-radius:4px}}
.b img{{max-width:420px;border-radius:6px;margin-top:6px}}.m{{background:#3a1a1e;color:#ff8a95;padding:0 3px;border-radius:3px}}a{{color:#ff6b78}}</style>
<header><h1>CMCPVP · Ticket #{t['num']:04d} · {html.escape(kind)}</h1><p>#{html.escape(channel.name)} · opened {dt.datetime.fromtimestamp(t['created'], dt.timezone.utc):%d %b %Y %H:%M} UTC · {len(rows)} messages</p></header>
<main>{''.join(rows)}</main>"""
    return discord.File(io.BytesIO(page.encode()), filename=f"ticket-{t['num']:04d}.html")


async def close_ticket(channel, by, reason):
    t = ticket_of(channel)
    if not t or t["status"] != "open":
        return
    store.run("UPDATE tickets SET status='closed', closed=?, closed_by=?, close_reason=? WHERE num=?",
              store.now(), by.id if by else None, reason, t["num"])
    t = ticket_of(channel)
    guild = channel.guild
    member = guild.get_member(t["user_id"])
    if member:
        await channel.set_permissions(member, view_channel=False)
    e = base_embed("Ticket closed", f"Closed by {by.mention if by else 'the bot'}\n**Reason:** {reason}", GREY)
    await channel.send(embed=e, view=Closed())
    kind = TYPES.get(t["kind"], ("Ticket",))[0]
    le = base_embed(f"Ticket #{t['num']:04d} closed · {kind}", None, GREY)
    le.add_field(name="Opened by", value=f"<@{t['user_id']}>")
    le.add_field(name="Claimed by", value=f"<@{t['claimed_by']}>" if t["claimed_by"] else "Nobody")
    le.add_field(name="Closed by", value=by.mention if by else "Auto-close")
    le.add_field(name="Open for", value=dur(t["closed"] - t["created"]))
    le.add_field(name="First reply", value=dur(t["first_response"] - t["created"]) if t["first_response"] else "None")
    le.add_field(name="Messages", value=str(t["messages"] or 0))
    le.add_field(name="Reason", value=reason[:1024], inline=False)
    f = await transcript(channel, t)
    raw = f.fp.getvalue()
    await log(guild, le, discord.File(io.BytesIO(raw), filename=f.filename))
    if member and store.get("transcript_dm"):
        de = base_embed(f"Your ticket was closed · {kind}", f"**Reason:** {reason}\n\nHow did we do? Rate your support below.")
        de.set_author(name="CMCPVP SUPPORT", icon_url=ICON)
        try:
            await member.send(embed=de, file=discord.File(io.BytesIO(raw), filename=f.filename), view=Rate(t["num"]))
        except discord.HTTPException:
            pass  # DMs closed
    if not int(store.get("delete_after_min") or 0):
        asyncio.create_task(delete_soon(channel, t["num"]))


async def delete_soon(channel, num, wait=10):
    try:
        await channel.send(embed=base_embed("Deleting this ticket", f"This channel is deleted in {wait} seconds. "
                                            "The transcript is saved in the logs.", GREY))
        await asyncio.sleep(wait)
        t = store.one("SELECT status FROM tickets WHERE num=?", num)
        if t and t["status"] == "closed":
            store.run("UPDATE tickets SET status='deleted' WHERE num=?", num)
            await channel.delete(reason="Ticket closed (transcript is in the logs)")
    except discord.HTTPException as ex:
        print("ticket delete:", ex)


class RateButton(ui.DynamicItem[ui.Button], template=r"tk:rate:(?P<num>\d+):(?P<n>\d)"):
    def __init__(self, num, n):
        super().__init__(ui.Button(label="★" * n, style=discord.ButtonStyle.danger if n >= 4 else discord.ButtonStyle.secondary,
                                   custom_id=f"tk:rate:{num}:{n}"))
        self.num, self.n = num, n

    @classmethod
    async def from_custom_id(cls, inter, item, match):
        return cls(int(match["num"]), int(match["n"]))

    async def callback(self, inter):
        t = store.one("SELECT * FROM tickets WHERE num=?", self.num)
        if not t or t["user_id"] != inter.user.id:
            return await inter.response.send_message("That isn't your ticket.", ephemeral=True)
        if t["rating"]:
            return await inter.response.send_message("You already rated this ticket, thank you!", ephemeral=True)
        store.run("UPDATE tickets SET rating=? WHERE num=?", self.n, self.num)
        await inter.response.send_modal(Feedback(self.num, self.n))


class Feedback(ui.Modal, title="Anything to add? (optional)"):
    text = ui.TextInput(label="Feedback", style=discord.TextStyle.paragraph, required=False, max_length=600)

    def __init__(self, num, n):
        super().__init__(timeout=600)
        self.num, self.n = num, n

    async def on_submit(self, inter):
        store.run("UPDATE tickets SET feedback=? WHERE num=?", self.text.value or None, self.num)
        await inter.response.edit_message(content=f"Thanks for the {'★' * self.n} rating!", view=None)
        t = store.one("SELECT * FROM tickets WHERE num=?", self.num)
        g = client.guilds[0] if client.guilds else None
        if g:
            e = base_embed(f"Rating for ticket #{self.num:04d}", f"{'★' * self.n}{'☆' * (5 - self.n)}")
            e.add_field(name="Member", value=f"<@{t['user_id']}>")
            e.add_field(name="Handled by", value=f"<@{t['claimed_by']}>" if t["claimed_by"] else "Nobody claimed it")
            if self.text.value:
                e.add_field(name="Feedback", value=self.text.value[:1024], inline=False)
            await log(g, e)


class Rate(ui.View):
    def __init__(self, num):
        super().__init__(timeout=None)
        for n in range(1, 6):
            self.add_item(RateButton(num, n))


# ---------------------------------------------------------------- activity and auto-close
async def on_message(msg):
    if not msg.guild or msg.author.bot:
        return
    t = ticket_of(msg.channel)
    if not t or t["status"] != "open":
        return
    if msg.author.id == t["user_id"]:
        store.run("UPDATE tickets SET last_user=?, warned=0, messages=messages+1 WHERE num=?", store.now(), t["num"])
    elif is_staff(msg.author, t["kind"]):
        store.run("UPDATE tickets SET last_staff=?, first_response=COALESCE(first_response, ?), messages=messages+1 WHERE num=?",
                  store.now(), store.now(), t["num"])
    else:
        store.run("UPDATE tickets SET messages=messages+1 WHERE num=?", t["num"])


async def sweep():
    """Every 10 minutes: remind quiet members, auto-close, delete old closed tickets."""
    await client.wait_until_ready()
    while not client.is_closed():
        try:
            hours = float(store.get("autoclose_hours") or 0)
            for t in store.q("SELECT * FROM tickets WHERE status='open' AND channel_id IS NOT NULL"):
                ch = client.get_channel(t["channel_id"])
                if not ch:
                    store.run("UPDATE tickets SET status='deleted' WHERE num=?", t["num"])
                    continue
                if not hours or not t["last_staff"] or (t["last_user"] or 0) > t["last_staff"]:
                    continue  # only when staff answered and the member went quiet
                quiet = store.now() - t["last_staff"]
                if quiet > hours * 3600:
                    await close_ticket(ch, None, f"No reply from the member for {int(hours)} hours")
                elif quiet > hours * 1800 and not t["warned"]:
                    store.run("UPDATE tickets SET warned=1 WHERE num=?", t["num"])
                    await ch.send(f"<@{t['user_id']}>", embed=base_embed(
                        "Still there?", f"This ticket closes on its own in about {int(hours / 2)} hours if you don't reply.", WHITE),
                        allowed_mentions=discord.AllowedMentions(users=True))
            keep = int(store.get("delete_after_min") or 0) * 60 or 60  # 0 = right away; this catches any missed
            for t in store.q("SELECT * FROM tickets WHERE status='closed' AND closed < ?", store.now() - keep):
                ch = client.get_channel(t["channel_id"])
                store.run("UPDATE tickets SET status='deleted' WHERE num=?", t["num"])
                if ch:
                    await ch.delete(reason="Closed ticket (transcript is in the logs)")
        except Exception as ex:
            print("ticket sweep:", ex)
        await asyncio.sleep(600)


# ---------------------------------------------------------------- slash commands
ticket = app_commands.Group(name="ticket", description="Ticket tools")
tag = app_commands.Group(name="tag", description="Saved replies for tickets")


def in_ticket(inter):
    t = ticket_of(inter.channel)
    return t if t and is_staff(inter.user, t["kind"]) else None


@ticket.command(name="panel", description="Post the ticket panel in a channel")
@app_commands.default_permissions(manage_guild=True)
async def cmd_panel(inter: discord.Interaction, channel: discord.TextChannel = None):
    channel = channel or inter.channel
    remember_panel(await channel.send(embed=panel_embed(inter.guild), view=Panel(), files=panel_files()))
    await inter.response.send_message(f"Panel posted in {channel.mention}.", ephemeral=True)


@ticket.command(name="add", description="Add someone to this ticket")
async def cmd_add(inter: discord.Interaction, member: discord.Member):
    if not in_ticket(inter):
        return await inter.response.send_message("Use this inside a ticket (staff only).", ephemeral=True)
    await inter.channel.set_permissions(member, view_channel=True, send_messages=True, attach_files=True, read_message_history=True)
    await inter.response.send_message(f"➕ {member.mention} was added by {inter.user.mention}.")


@ticket.command(name="remove", description="Remove someone from this ticket")
async def cmd_remove(inter: discord.Interaction, member: discord.Member):
    t = in_ticket(inter)
    if not t or member.id == t["user_id"]:
        return await inter.response.send_message("Use this inside a ticket (staff only), not on the owner.", ephemeral=True)
    await inter.channel.set_permissions(member, overwrite=None)
    await inter.response.send_message(f"➖ {member.mention} was removed by {inter.user.mention}.")


@ticket.command(name="close", description="Close this ticket")
async def cmd_close(inter: discord.Interaction, reason: str = "Closed by staff"):
    if not in_ticket(inter):
        return await inter.response.send_message("Use this inside a ticket (staff only).", ephemeral=True)
    await inter.response.send_message("Closing…", ephemeral=True)
    await close_ticket(inter.channel, inter.user, reason)


@ticket.command(name="stats", description="Ticket statistics")
@app_commands.default_permissions(manage_messages=True)
async def cmd_stats(inter: discord.Interaction, days: app_commands.Range[int, 1, 365] = 30):
    since = store.now() - days * 86400
    opened = store.one("SELECT COUNT(*) c FROM tickets WHERE created>?", since)["c"]
    open_now = store.one("SELECT COUNT(*) c FROM tickets WHERE status='open'")["c"]
    closed = store.one("SELECT COUNT(*) c, AVG(closed-created) d FROM tickets WHERE closed>?", since)
    first = store.one("SELECT AVG(first_response-created) d FROM tickets WHERE first_response IS NOT NULL AND created>?", since)["d"]
    rating = store.one("SELECT AVG(rating) r, COUNT(rating) n FROM tickets WHERE rating IS NOT NULL AND created>?", since)
    kinds = store.q("SELECT kind, COUNT(*) c FROM tickets WHERE created>? GROUP BY kind ORDER BY c DESC", since)
    top = store.q("SELECT claimed_by, COUNT(*) c, AVG(rating) r FROM tickets WHERE claimed_by IS NOT NULL AND created>? "
                  "GROUP BY claimed_by ORDER BY c DESC LIMIT 5", since)
    e = base_embed(f"Ticket stats · last {days} days")
    e.add_field(name="Opened", value=str(opened))
    e.add_field(name="Open now", value=str(open_now))
    e.add_field(name="Closed", value=str(closed["c"]))
    e.add_field(name="Avg first reply", value=dur(first) if first else "-")
    e.add_field(name="Avg time open", value=dur(closed["d"]) if closed["d"] else "-")
    e.add_field(name="Rating", value=f"{rating['r']:.1f}★ ({rating['n']})" if rating["n"] else "-")
    if kinds:
        e.add_field(name="By type", inline=False, value="\n".join(f"{TYPES.get(k['kind'], ('?', ''))[1]} {TYPES.get(k['kind'], (k['kind'],))[0]}: **{k['c']}**" for k in kinds))
    if top:
        e.add_field(name="Top staff", inline=False, value="\n".join(
            f"<@{r['claimed_by']}> · {r['c']} tickets" + (f" · {r['r']:.1f}★" if r["r"] else "") for r in top))
    await inter.response.send_message(embed=e, ephemeral=True)


@ticket.command(name="blacklist", description="Stop or allow someone opening tickets")
@app_commands.default_permissions(manage_guild=True)
@app_commands.choices(action=[app_commands.Choice(name="add", value="add"), app_commands.Choice(name="remove", value="remove"),
                              app_commands.Choice(name="list", value="list")])
async def cmd_blacklist(inter: discord.Interaction, action: app_commands.Choice[str], member: discord.Member = None, reason: str = None):
    if action.value == "list":
        rows = store.q("SELECT * FROM blacklist")
        return await inter.response.send_message("\n".join(f"<@{r['user_id']}> · {r['reason'] or '-'}" for r in rows) or "Nobody.", ephemeral=True)
    if not member:
        return await inter.response.send_message("Pick a member.", ephemeral=True)
    if action.value == "add":
        store.run("INSERT OR REPLACE INTO blacklist VALUES(?,?,?,?)", member.id, reason, inter.user.id, store.now())
    else:
        store.run("DELETE FROM blacklist WHERE user_id=?", member.id)
    await inter.response.send_message(f"{member.mention} {'can no longer' if action.value == 'add' else 'can now'} open tickets.", ephemeral=True)


@ticket.command(name="settings", description="Ticket settings")
@app_commands.default_permissions(manage_guild=True)
async def cmd_settings(inter: discord.Interaction, max_open: app_commands.Range[int, 1, 5] = None,
                       cooldown_minutes: app_commands.Range[int, 0, 1440] = None,
                       autoclose_hours: app_commands.Range[int, 0, 720] = None, ping_staff: bool = None,
                       support_hours: str = None, transcript_dm: bool = None,
                       delete_after_minutes: app_commands.Range[int, 0, 1440] = None):
    for k, v in (("ticket_max_open", max_open), ("ticket_cooldown_min", cooldown_minutes), ("autoclose_hours", autoclose_hours),
                 ("ping_staff", ping_staff), ("support_hours", support_hours), ("transcript_dm", transcript_dm),
                 ("delete_after_min", delete_after_minutes)):
        if v is not None:
            store.put(k, "" if v == "-" else v)
    keys = ["ticket_max_open", "ticket_cooldown_min", "autoclose_hours", "ping_staff", "support_hours", "transcript_dm", "delete_after_min"]
    await inter.response.send_message("\n".join(f"**{k}**: {store.get(k)!r}" for k in keys)
                                      + "\n-# Set support_hours to `-` to remove it. autoclose 0 turns it off.", ephemeral=True)


@ticket.command(name="style", description="Colours, layout, emojis, banner and text of the ticket panel and tickets")
@app_commands.default_permissions(manage_guild=True)
@app_commands.describe(
    color="A name (red, blue, gold, purple...), hex like #e3172b, or RGB like 227,23,43",
    rainbow="Every ticket gets the next colour of the rainbow", cycle="The panel slowly cycles through colours (animated)",
    layout="Dropdown menu or a row of buttons", buttons="Button colour when the layout is buttons",
    emojis="Emoji pack for the ticket types", banner="Image or GIF under the panel (upload one)",
    banner_url="Or a link to an image / GIF", thumbnail_url="Small image in the corner of the panel",
    title="Panel title", description="Panel text", footer="Footer text", placeholder="Text in the empty dropdown",
    reset="Back to the CMCPVP defaults")
@app_commands.choices(
    layout=[app_commands.Choice(name="Dropdown menu", value="dropdown"), app_commands.Choice(name="Buttons", value="buttons")],
    buttons=[app_commands.Choice(name=n.title(), value=n) for n in BUTTONS],
    emojis=[app_commands.Choice(name="Default", value="default"), app_commands.Choice(name="Animated", value="animated"),
            app_commands.Choice(name="Minecraft (animated)", value="minecraft")])
async def cmd_style(inter: discord.Interaction, color: str = None, rainbow: bool = None, cycle: bool = None,
                    layout: app_commands.Choice[str] = None, buttons: app_commands.Choice[str] = None,
                    emojis: app_commands.Choice[str] = None, banner: discord.Attachment = None, banner_url: str = None,
                    thumbnail_url: str = None, title: str = None, description: str = None, footer: str = None,
                    placeholder: str = None, reset: bool = False):
    if reset:
        for k in ("tk_color", "tk_rainbow", "tk_cycle", "tk_layout", "tk_button", "tk_emojis", "tk_banner", "tk_thumb",
                  "tk_title", "tk_desc", "tk_footer", "tk_placeholder"):
            store.put(k, None)
    try:
        if color:
            store.put("tk_color", parse_color(color))
    except ValueError as ex:
        return await inter.response.send_message(f"Colour not understood: {ex}.", ephemeral=True)
    for key, val in (("tk_rainbow", rainbow), ("tk_cycle", cycle), ("tk_title", title), ("tk_desc", description),
                     ("tk_footer", footer), ("tk_placeholder", placeholder), ("tk_thumb", thumbnail_url)):
        if val is not None:
            store.put(key, None if val in ("-", "") else (val.replace("\\n", "\n") if isinstance(val, str) else val))
    if layout:
        store.put("tk_layout", layout.value)
    if buttons:
        store.put("tk_button", buttons.value)
    if banner or banner_url:
        if banner:  # keep the file next to the bot, it's attached to every panel
            ext = (banner.filename.rsplit(".", 1)[-1] or "png").lower()[:4]
            for old in BANNER_DIR.glob("panel-banner.*"):
                old.unlink()
            (BANNER_DIR / f"panel-banner.{ext}").write_bytes(await banner.read())
            store.put("tk_banner", f"attachment://panel-banner.{ext}")
        else:
            store.put("tk_banner", None if banner_url == "-" else banner_url)
    if emojis:
        if emojis.value == "default":
            store.put("tk_emojis", None)
        else:
            names = {e.name: str(e) for e in inter.guild.emojis}
            store.put("tk_emojis", {k: names[n] for k, n in EMOJI_PACKS[emojis.value].items() if n in names})
    await inter.response.defer(ephemeral=True, thinking=True)
    n = await refresh_panels()
    await inter.followup.send(f"Saved. {n} panel(s) updated. This is how it looks now:",
                              embed=panel_embed(inter.guild), view=Panel(), files=panel_files(), ephemeral=True)


@ticket.command(name="emoji", description="Use any emoji (animated ones too) for one ticket type")
@app_commands.default_permissions(manage_guild=True)
@app_commands.choices(kind=[app_commands.Choice(name=v[0], value=k) for k, v in TYPES.items()])
async def cmd_emoji(inter: discord.Interaction, kind: app_commands.Choice[str], emoji_text: str):
    try:
        discord.PartialEmoji.from_str(emoji_text.strip())
    except Exception:
        return await inter.response.send_message("That isn't an emoji.", ephemeral=True)
    m = dict(store.get("tk_emojis") or {})
    m[kind.value] = emoji_text.strip()
    store.put("tk_emojis", m)
    await inter.response.defer(ephemeral=True, thinking=True)
    await refresh_panels()
    await inter.followup.send(f"{kind.name} now uses {emoji_text.strip()}.", ephemeral=True)


@ticket.command(name="preview", description="See the ticket panel with the current style (only you)")
@app_commands.default_permissions(manage_guild=True)
async def cmd_preview(inter: discord.Interaction):
    await inter.response.send_message(embed=panel_embed(inter.guild), view=Panel(), files=panel_files(), ephemeral=True)


@tag.command(name="use", description="Send a saved reply")
async def tag_use(inter: discord.Interaction, name: str):
    r = store.one("SELECT body FROM tags WHERE name=?", name.lower())
    if not r:
        return await inter.response.send_message("No tag with that name. See /tag list.", ephemeral=True)
    await inter.response.send_message(embed=base_embed(name.title(), r["body"], WHITE))


@tag_use.autocomplete("name")
async def tag_auto(inter, current):
    return [app_commands.Choice(name=r["name"], value=r["name"])
            for r in store.q("SELECT name FROM tags WHERE name LIKE ? LIMIT 25", f"%{current.lower()}%")]


@tag.command(name="add", description="Save a reply")
@app_commands.default_permissions(manage_messages=True)
async def tag_add(inter: discord.Interaction, name: str, text: str):
    store.run("INSERT OR REPLACE INTO tags VALUES(?,?,?)", name.lower()[:32], text.replace("\\n", "\n"), inter.user.id)
    await inter.response.send_message(f"Saved **{name.lower()}**.", ephemeral=True)


@tag.command(name="remove", description="Delete a saved reply")
@app_commands.default_permissions(manage_messages=True)
async def tag_remove(inter: discord.Interaction, name: str):
    store.run("DELETE FROM tags WHERE name=?", name.lower())
    await inter.response.send_message("Deleted.", ephemeral=True)


@tag.command(name="list", description="All saved replies")
async def tag_list(inter: discord.Interaction):
    rows = store.q("SELECT name FROM tags ORDER BY name")
    await inter.response.send_message(", ".join(f"`{r['name']}`" for r in rows) or "No tags yet. Add one with /tag add.", ephemeral=True)


DEFAULT_TAGS = {
    "proof": "To act on a report we need proof: a clip or screenshots showing the player's name. Upload it here or send a link.",
    "appeal": "Appeals are reviewed by management. Be honest and patient, you'll get an answer here. Please don't open more tickets about it.",
    "ip": "Join through the address on our website or in the server info channel. You'll be sent to the closest server automatically.",
    "solved": "Glad we could help! If everything is sorted, you can close this ticket with the button at the top.",
}


def setup(bot: discord.Client, tree: app_commands.CommandTree, staff_logs: int):
    global client, STAFF_LOGS
    client, STAFF_LOGS = bot, staff_logs
    for k, v in DEFAULT_TAGS.items():
        store.run("INSERT OR IGNORE INTO tags VALUES(?,?,0)", k, v)
    bot.add_view(Panel("dropdown"))
    bot.add_view(Panel("buttons"))
    bot.add_view(Controls())
    bot.add_view(Closed())
    bot.add_view(CloseRequest())
    bot.add_dynamic_items(RateButton)
    tree.add_command(ticket)
    tree.add_command(tag)
