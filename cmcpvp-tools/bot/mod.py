"""Moderation: /mod commands with a case for everything, reports with a tap on a message, anti-spam and logs.

Nobody can punish someone with the same or a higher role. Every action goes to #staff-logs and the member gets a DM.
Anti-spam and the extra logs are off until they are turned on in /bot panel.
"""
import datetime
import re
import time
from collections import defaultdict, deque

import discord
from discord import app_commands, ui

import ids
import store
from ids import GREY, RED, embed

client = None
NONE = discord.AllowedMentions.none()
VERB = {"warn": "warned", "mute": "muted", "unmute": "unmuted", "kick": "kicked", "ban": "banned", "unban": "unbanned", "note": "noted"}
_recent = defaultdict(lambda: deque(maxlen=8))
hidden = deque(maxlen=200)  # messages the bot removed itself: no second log
INVITE = re.compile(r"(?:discord\.gg|discord(?:app)?\.com/invite)/([\w-]+)", re.I)

mod = app_commands.Group(name="mod", description="Moderation", guild_only=True, default_permissions=discord.Permissions(moderate_members=True))


def why_not(inter, member, perm):
    """None when this person may do it, else the reason."""
    me = inter.guild.me
    if not getattr(inter.user.guild_permissions, perm):
        return "Your role can't do that."
    if not getattr(me.guild_permissions, perm):
        return f"I need the **{perm.replace('_', ' ').title()}** permission for that."
    if not isinstance(member, discord.Member):
        return None
    if member == inter.guild.owner or member == inter.user or member == me:
        return "Not on this person."
    if inter.user != inter.guild.owner and member.top_role >= inter.user.top_role:
        return "Their role is as high as yours."
    if perm != "manage_messages" and member.top_role >= me.top_role:
        return "Their role is above mine. Move my role up in the server settings."
    return None


async def case(guild, user, by, kind, reason, extra=""):
    n = store.run("INSERT INTO cases(user_id,mod_id,kind,reason,at) VALUES(?,?,?,?,?)", user.id, by.id, kind, reason, store.now())
    e = embed(f"{user.mention} `{user.id}` was {VERB[kind]}{extra}\n**Why** {reason}", color=GREY if kind in ("unban", "unmute", "note") else RED)
    e.set_author(name=f"Case {n} · {user}", icon_url=user.display_avatar.url)
    e.set_footer(text=f"By {by}")
    await ids.staff_log(guild, e)
    return n


async def tell(user, guild, kind, reason, extra=""):
    try:
        v = ui.View()
        if kind == "mute" and ids.channel(guild, "tickets"):
            v.add_item(ui.Button(label="Appeal in a ticket", url=ids.channel(guild, "tickets").jump_url))
        await user.send(embed=embed(f"You were {VERB[kind]} on **{guild.name}**{extra}.\n**Why** {reason}"), view=v)
        return ""
    except discord.HTTPException:
        return " Their DMs are closed, so they weren't told."


async def act(inter, member, perm, kind, reason, do, extra=""):
    no = why_not(inter, member, perm)
    if no:
        return await inter.response.send_message(no, ephemeral=True)
    await inter.response.defer(ephemeral=True, thinking=True)
    note = await tell(member, inter.guild, kind, reason, extra) if kind in ("warn", "mute", "kick", "ban") else ""
    try:
        if do:
            await do()
    except discord.HTTPException as ex:
        return await inter.followup.send(f"Discord refused it: {ex.text or ex}", ephemeral=True)
    n = await case(inter.guild, member, inter.user, kind, reason, extra)
    await inter.followup.send(f"Case {n}: {member.mention} was {VERB[kind]}{extra}.{note}", ephemeral=True, allowed_mentions=NONE)


R = app_commands.Range[str, 1, 400]


@mod.command(name="warn", description="Warn someone")
async def m_warn(inter: discord.Interaction, member: discord.Member, reason: R):
    await act(inter, member, "moderate_members", "warn", reason, None)


@mod.command(name="mute", description="Mute someone (Discord timeout, 28 days at most)")
@app_commands.describe(time="Like 30m, 2h or 1d")
async def m_mute(inter: discord.Interaction, member: discord.Member, time: str, reason: R):
    try:
        s = min(ids.seconds(time), 28 * 86400 - 60)
    except ValueError as ex:
        return await inter.response.send_message(str(ex), ephemeral=True)
    await act(inter, member, "moderate_members", "mute", reason,
              lambda: member.timeout(datetime.timedelta(seconds=s), reason=f"{inter.user}: {reason}"), f" for {time}")


@mod.command(name="unmute", description="End a mute")
async def m_unmute(inter: discord.Interaction, member: discord.Member, reason: R = "Mute lifted"):
    await act(inter, member, "moderate_members", "unmute", reason, lambda: member.timeout(None, reason=f"{inter.user}: {reason}"))


@mod.command(name="kick", description="Kick someone from the Discord")
async def m_kick(inter: discord.Interaction, member: discord.Member, reason: R):
    await act(inter, member, "kick_members", "kick", reason, lambda: member.kick(reason=f"{inter.user}: {reason}"))


@mod.command(name="ban", description="Ban someone from the Discord")
@app_commands.describe(delete_days="Also delete their messages of the last days")
async def m_ban(inter: discord.Interaction, user: discord.User, reason: R, delete_days: app_commands.Range[int, 0, 7] = 0):
    await act(inter, inter.guild.get_member(user.id) or user, "ban_members", "ban", reason,
              lambda: inter.guild.ban(user, reason=f"{inter.user}: {reason}", delete_message_days=delete_days))


@mod.command(name="unban", description="Unban someone by their Discord id")
async def m_unban(inter: discord.Interaction, user: discord.User, reason: R = "Unbanned"):
    await act(inter, user, "ban_members", "unban", reason, lambda: inter.guild.unban(user, reason=f"{inter.user}: {reason}"))


@mod.command(name="note", description="Write something down about someone (only staff see it)")
async def m_note(inter: discord.Interaction, user: discord.User, text: R):
    n = await case(inter.guild, user, inter.user, "note", text)
    await inter.response.send_message(f"Case {n} saved.", ephemeral=True)


@mod.command(name="history", description="Everything on record about someone")
async def m_history(inter: discord.Interaction, user: discord.User):
    rows = store.q("SELECT * FROM cases WHERE user_id=? ORDER BY id DESC LIMIT 15", user.id)
    e = embed("\n".join(f"`{r['id']}` **{r['kind']}** <t:{int(r['at'])}:R> by <@{r['mod_id']}>\n{r['reason'][:120]}" for r in rows) or "Nothing on record.")
    e.set_author(name=str(user), icon_url=user.display_avatar.url)
    chat = store.one("SELECT COUNT(*) c FROM events WHERE kind='warn' AND user_id=?", user.id)["c"]
    e.set_footer(text=f"{chat} chat filter warnings")
    await inter.response.send_message(embed=e, ephemeral=True)


@mod.command(name="remove-case", description="Delete a case that was a mistake")
@app_commands.checks.has_permissions(administrator=True)
async def m_remove(inter: discord.Interaction, number: int):
    r = store.one("SELECT * FROM cases WHERE id=?", number)
    store.run("DELETE FROM cases WHERE id=?", number)
    await inter.response.send_message(f"Case {number} is gone." if r else "No such case.", ephemeral=True)


@mod.command(name="clear", description="Delete the last messages in this channel")
async def m_clear(inter: discord.Interaction, amount: app_commands.Range[int, 1, 100], member: discord.Member = None):
    no = why_not(inter, None, "manage_messages")
    if no:
        return await inter.response.send_message(no, ephemeral=True)
    await inter.response.defer(ephemeral=True, thinking=True)
    gone, left = [], [amount]

    def check(m):
        if m.pinned or (member and m.author != member) or left[0] <= 0:
            return False
        left[0] -= 1
        hidden.append(m.id)
        return True
    gone = await inter.channel.purge(limit=500 if member else amount, check=check, reason=str(inter.user))
    await ids.staff_log(inter.guild, embed(f"{inter.user.mention} deleted **{len(gone)}** messages in {inter.channel.mention}"
                                          + (f" from {member.mention}" if member else ""), color=GREY))
    await inter.followup.send(f"Deleted {len(gone)} messages.", ephemeral=True)


@mod.command(name="slowmode", description="Seconds between messages in this channel (0 = off)")
async def m_slow(inter: discord.Interaction, seconds: app_commands.Range[int, 0, 21600]):
    no = why_not(inter, None, "manage_messages")
    if no:
        return await inter.response.send_message(no, ephemeral=True)
    await inter.channel.edit(slowmode_delay=seconds, reason=str(inter.user))
    await inter.response.send_message(f"Slowmode: {seconds} seconds." if seconds else "Slowmode is off.", ephemeral=True)


async def set_lock(inter, locked):
    if not inter.user.guild_permissions.manage_channels:
        return await inter.response.send_message("Your role can't do that.", ephemeral=True)
    ow = inter.channel.overwrites_for(inter.guild.default_role)
    key = f"lock:{inter.channel.id}"
    if locked:
        if ow.send_messages is False:
            return await inter.response.send_message("This channel is already locked.", ephemeral=True)
        store.put(key, [ow.send_messages])
        ow.send_messages = False
    else:
        old = store.get(key)
        if not old:
            return await inter.response.send_message("I didn't lock this channel, so I leave it as it is.", ephemeral=True)
        ow.send_messages = old[0]
        store.put(key, None)
    await inter.channel.set_permissions(inter.guild.default_role, overwrite=ow, reason=str(inter.user))
    await inter.response.send_message("🔒 This channel is locked for now." if locked else "🔓 This channel is open again.")


@mod.command(name="lock", description="Nobody can write here until you unlock it")
async def m_lock(inter: discord.Interaction):
    await set_lock(inter, True)


@mod.command(name="unlock", description="Open the channel again")
async def m_unlock(inter: discord.Interaction):
    await set_lock(inter, False)


# ---------------------------------------------------------------- report a message (hold a message > Apps)
class ReportForm(ui.Modal, title="Report this message"):
    why = ui.TextInput(label="What's wrong with it?", max_length=300, style=discord.TextStyle.paragraph)

    def __init__(self, msg):
        super().__init__()
        self.msg = msg

    async def on_submit(self, inter):
        m = self.msg
        e = embed(f"{m.author.mention} in {m.channel.mention}\n>>> {(m.content or 'No text')[:1500]}", title="Message reported")
        e.add_field(name="Why", value=self.why.value, inline=False)
        e.set_footer(text=f"Reported by {inter.user}")
        v = ui.View()
        v.add_item(ui.Button(label="Go to the message", url=m.jump_url))
        await ids.staff_log(inter.guild, e, view=v)
        await inter.response.send_message("Thanks, our staff will look at it.", ephemeral=True)


@app_commands.context_menu(name="Report message")
@app_commands.guild_only()
@app_commands.checks.cooldown(3, 300)
async def report(inter: discord.Interaction, message: discord.Message):
    await inter.response.send_modal(ReportForm(message))


# ---------------------------------------------------------------- anti-spam
async def on_message(msg):
    """True when the message was removed."""
    if msg.author.bot or not msg.guild or msg.webhook_id or not store.get("automod_on") or msg.author.guild_permissions.manage_messages:
        return False
    why = None
    if len(set(msg.raw_mentions)) >= 6:
        why = "pinging too many people"
    elif INVITE.search(msg.content):
        ours = {i.code for i in await msg.guild.invites()} if msg.guild.me.guild_permissions.manage_guild else set()
        if any(c not in ours for c in INVITE.findall(msg.content)):
            why = "links to other Discord servers"
    q = _recent[msg.author.id]
    q.append((time.time(), msg.content.lower()))
    burst = [c for t, c in q if time.time() - t < 6]
    if not why and (len(burst) >= 6 or (msg.content and len(msg.content) > 3 and burst.count(msg.content.lower()) >= 4)):
        why = "spamming"
        q.clear()
    if not why:
        return False
    hidden.append(msg.id)
    try:
        await msg.delete()
    except discord.HTTPException:
        return False
    store.run("INSERT INTO events VALUES('warn',?,?)", msg.author.id, store.now())
    n = store.one("SELECT COUNT(*) c FROM events WHERE kind='warn' AND user_id=? AND at>?", msg.author.id, store.now() - 86400)["c"]
    muted = ""
    if why == "spamming" or n >= 3:
        try:
            await msg.author.timeout(datetime.timedelta(minutes=10), reason=f"Anti-spam: {why}")
            muted = " You're muted for 10 minutes."
        except discord.HTTPException:
            pass
    await msg.channel.send(f"{msg.author.mention}, no {why} here.{muted}", delete_after=10, allowed_mentions=discord.AllowedMentions(users=[msg.author]))
    e = embed(f"{msg.author.mention} in {msg.channel.mention}: {why}{', muted 10 minutes' if muted else ''}\n>>> {msg.content[:1000]}")
    e.set_author(name=f"Anti-spam · {msg.author}", icon_url=msg.author.display_avatar.url)
    await ids.staff_log(msg.guild, e)
    return True


# ---------------------------------------------------------------- extra logs
def _quiet(msg):
    return not store.get("logs_on") or not msg.guild or msg.author.bot or msg.webhook_id or msg.id in hidden


async def on_delete(msg):
    if _quiet(msg) or not (msg.content or msg.attachments):
        return
    e = embed(f"Message by {msg.author.mention} deleted in {msg.channel.mention}\n>>> {msg.content[:1500]}", color=GREY)
    if msg.attachments:
        e.add_field(name="Files", value=", ".join(a.filename for a in msg.attachments)[:1000])
    await ids.staff_log(msg.guild, e)


async def on_edit(before, after):
    if _quiet(before) or before.content == after.content:
        return
    e = embed(f"Message by {after.author.mention} edited in {after.channel.mention} · [open]({after.jump_url})", color=GREY)
    e.add_field(name="Before", value=before.content[:1000] or "-", inline=False)
    e.add_field(name="After", value=after.content[:1000] or "-", inline=False)
    await ids.staff_log(after.guild, e)


async def on_member(before, after):
    if not store.get("logs_on"):
        return
    out = []
    if before.nick != after.nick:
        out.append(f"Nickname: {discord.utils.escape_markdown(before.nick or 'none')} → {discord.utils.escape_markdown(after.nick or 'none')}")
    add, rem = set(after.roles) - set(before.roles), set(before.roles) - set(after.roles)
    if add:
        out.append("Got " + ", ".join(r.mention for r in add))
    if rem:
        out.append("Lost " + ", ".join(r.mention for r in rem))
    if out:
        await ids.staff_log(after.guild, embed(f"{after.mention}\n" + "\n".join(out), color=GREY))


def setup(bot, tree):
    global client
    client = bot
    tree.add_command(mod)
    tree.add_command(report)
