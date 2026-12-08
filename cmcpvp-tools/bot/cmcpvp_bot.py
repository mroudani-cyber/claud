#!/usr/bin/env python3
"""CMCPVP Discord bot: instant tier test results + ticket buttons.

Run on any always-on machine (the Minecraft host works):
    pip install -r requirements.txt
    DISCORD_TOKEN=... python3 cmcpvp_bot.py

Needs the "Server Members" and "Message Content" privileged intents turned on
in the Discord Developer Portal (Bot tab).
"""
import os
import sys
import types
from pathlib import Path

import discord
from discord import ui

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from process_logs import ALLOWED_ROLES, parse  # noqa: E402
from tier_result import ALL_TIER_ROLES, build_embed, rank  # noqa: E402
import welcome  # noqa: E402
import json  # noqa: E402

GUILD_ID = 1574852051366707240
LOG_CHANNEL = 1579588954855047198
RESULTS_CHANNEL = 1574861397987434596
TICKETS_CHANNEL = 1574861403532034048
STAFF_LOGS = 1574861412969218098
PANEL_MESSAGE = 1579595836508348417
MEMBER_ROLE = 1574861266550399090  # given to everyone on join
STAFF_ROLES = {int(x) for x in ALLOWED_ROLES} | {
    1574861257943814256, 1574865160982765700, 1574865164212244572,  # mods
    1574861261622214776, 1574865166632230992,                       # helper, support
}
RED, WHITE = 0xE3172B, 0xF4F4F5
EMO = json.loads((Path(__file__).resolve().parent.parent / "emoji_ids.json").read_text())
ICON = "https://cdn.discordapp.com/icons/1574852051366707240/5c6bfc12a42f832548570bd1d18a027d.png?size=128"


def emoji(name):
    return discord.PartialEmoji(name=f"cm_{name}", id=int(EMO[f"cm_{name}"]))


def is_staff(member):
    return any(r.id in STAFF_ROLES for r in getattr(member, "roles", []))


intents = discord.Intents.default()
intents.members = True
intents.message_content = True
client = discord.Client(intents=intents, allowed_mentions=discord.AllowedMentions.none())


# ------------------------------------------------------------ tier results
async def handle_log(msg: discord.Message):
    if msg.author.bot or "|" not in msg.content:
        return
    try:
        if not any(str(r.id) in ALLOWED_ROLES for r in msg.author.roles):
            raise ValueError("only Tier Testers can log results")
        r = parse(msg.content.strip())
        args = types.SimpleNamespace(
            player=r["player"], kit=r["kit"], region=r["region"], old=r["old"] or None,
            new=r["new"], score=r["score"], discord=r["discord"], preview=False,
            tester=msg.author.display_name, tester_id=str(msg.author.id))
        args.avatar_url = None
        if r["discord"]:
            try:
                who = msg.guild.get_member(int(r["discord"])) or await msg.guild.fetch_member(int(r["discord"]))
                args.avatar_url = who.display_avatar.url
            except discord.NotFound:
                pass
        embed, _ = build_embed(args)
        results = client.get_channel(RESULTS_CHANNEL)
        mention = discord.AllowedMentions(users=True) if r["discord"] else discord.AllowedMentions.none()
        await results.send(embed=discord.Embed.from_dict(embed), allowed_mentions=mention)
        if r["discord"]:
            await set_tier_role(msg.guild, int(r["discord"]), r["new"])
        await msg.add_reaction(emoji("yes"))
    except Exception as e:  # tell the tester, don't crash
        await msg.add_reaction(emoji("no"))
        await msg.reply(f"<:cm_no:{EMO['cm_no']}> Not posted: {e}. Fix it and post the line again.",
                        mention_author=False)


async def set_tier_role(guild, user_id, new):
    member = guild.get_member(user_id) or await guild.fetch_member(user_id)
    tier_roles = {r.name: r for r in guild.roles if r.name in ALL_TIER_ROLES}
    current = [r for r in member.roles if r.name in tier_roles]
    best = min((r.name for r in current), key=rank, default=None)
    if best and rank(new) >= rank(best):
        return  # role is their best tier across kits; only raise it automatically
    await member.remove_roles(*current, reason="Tier test")
    await member.add_roles(tier_roles[new], reason="Tier test")


# ------------------------------------------------------------ tickets
TICKET_TYPES = {
    "help": ("General help", "question"),
    "report": ("Report a player", "alert"),
    "appeal": ("Appeal", "shield"),
    "partner": ("Partnership", "link"),
    "staff": ("Staff application", "crown"),
}
STAFF_APPS_AT = 100  # applications open on their own once the server reaches this many members
POSITIONS = ["Helper", "Trial Moderator", "Tier Tester", "Builder", "Media"]


class StaffApp(ui.Modal, title="CMCPVP staff application"):
    position = ui.TextInput(label="Position", placeholder=" / ".join(POSITIONS), max_length=40)
    ign = ui.TextInput(label="Minecraft name and age", placeholder="Name, age", max_length=60)
    region = ui.TextInput(label="Region, timezone and hours a week", placeholder="EU, GMT+1, about 10 hours", max_length=80)
    past = ui.TextInput(label="Staff experience", style=discord.TextStyle.paragraph, max_length=700,
                        placeholder="Servers, roles, how long. Tier testers: your best kits and tier.")
    why = ui.TextInput(label="Why you, and why CMCPVP", style=discord.TextStyle.paragraph, max_length=1000)

    async def on_submit(self, inter: discord.Interaction):
        answers = [(i.label, i.value) for i in (self.position, self.ign, self.region, self.past, self.why)]
        await open_ticket(inter, "staff", answers)


class Panel(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        for key, (label, icon) in TICKET_TYPES.items():
            style = discord.ButtonStyle.danger if key == "help" else discord.ButtonStyle.secondary
            b = ui.Button(label=label, style=style, emoji=emoji(icon), custom_id=f"ticket:{key}")
            b.callback = self.make(key)
            self.add_item(b)

    def make(self, key):
        async def cb(inter: discord.Interaction):
            await open_ticket(inter, key)
        return cb


class TicketControls(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Claim", style=discord.ButtonStyle.secondary, emoji=emoji("shield"), custom_id="ticket:claim")
    async def claim(self, inter: discord.Interaction, _):
        if not is_staff(inter.user):
            return await inter.response.send_message("Only staff can claim tickets.", ephemeral=True)
        embed = inter.message.embeds[0]
        for i, f in enumerate(embed.fields):
            if f.name == "Status":
                embed.set_field_at(i, name="Status", value=f"{inter.user.mention}", inline=True)
        await inter.response.edit_message(embed=embed)
        await inter.channel.send(f"<:cm_yes:{EMO['cm_yes']}> Claimed by {inter.user.mention}.")

    @ui.button(label="Close", style=discord.ButtonStyle.danger, emoji=emoji("no"), custom_id="ticket:close")
    async def close(self, inter: discord.Interaction, _):
        thread = inter.channel
        opener = thread.name.rsplit("· ", 1)[-1]  # threads are named "<type> · <username>"
        if not (is_staff(inter.user) or opener == inter.user.name):
            return await inter.response.send_message("You can't close this ticket.", ephemeral=True)
        await inter.response.send_message(f"Closed by {inter.user.mention}.")
        logs = client.get_channel(STAFF_LOGS)
        if logs:
            await logs.send(embed=discord.Embed(
                description=f"Ticket **{thread.name}** closed by {inter.user.mention}", color=WHITE))
        await thread.edit(archived=True, locked=True)


async def open_ticket(inter: discord.Interaction, key, answers=None):
    label, icon = TICKET_TYPES[key]
    channel = client.get_channel(TICKETS_CHANNEL)
    for t in channel.threads:  # one open ticket per person
        if not t.archived and t.name.endswith(f"· {inter.user.name}"):
            return await inter.response.send_message(f"You already have a ticket: {t.mention}", ephemeral=True)
    if key == "staff" and answers is None:
        count = inter.guild.member_count if inter.guild else 0
        if count < STAFF_APPS_AT:
            return await inter.response.send_message(
                f"Staff applications open at **{STAFF_APPS_AT} members**. We're at **{count}** right now, "
                "invite your friends and check back soon.", ephemeral=True)
        return await inter.response.send_modal(StaffApp())
    thread = await channel.create_thread(
        name=f"{key} · {inter.user.name}", type=discord.ChannelType.private_thread, invitable=False)
    await thread.add_user(inter.user)
    if key == "staff":
        embed = discord.Embed(title=label, color=RED, description=(
            "Thanks for applying. Management reads every application and replies here. "
            "Please don't DM staff about it."))
        embed.set_author(name="STAFF APPLICATION", icon_url=ICON)
        for name, value in answers:
            embed.add_field(name=name, value=value[:1024] or "-", inline=len(value) < 60)
    else:
        embed = discord.Embed(title=f"{label}", color=RED,
                              description="Tell us what's going on. For reports, add the player's name and a clip.")
        embed.set_author(name="TICKET", icon_url=ICON)
    embed.add_field(name="Opened by", value=inter.user.mention, inline=True)
    embed.add_field(name="Status", value="Waiting", inline=True)
    embed.set_footer(text="Staff will be with you shortly", icon_url=ICON)
    await thread.send(content=inter.user.mention, embed=embed, view=TicketControls(),
                      allowed_mentions=discord.AllowedMentions(users=True))
    await inter.response.send_message(f"Ticket opened: {thread.mention}", ephemeral=True)


def panel_embed():
    dot = f"<:cm_dot:{EMO['cm_dot']}>"
    e = discord.Embed(title=f"<:cm_ticket:{EMO['cm_ticket']}> Support", color=RED,
                      description="Pick what you need. A private thread opens with staff. One ticket at a time.")
    e.set_author(name="SUPPORT", icon_url=ICON)
    e.add_field(name="What for", inline=False, value="\n".join([
        f"{dot} **General help** — questions, ranks, kits, creator role",
        f"{dot} **Report a player** — cheating, abuse, bugs used to win",
        f"{dot} **Appeal** — bans and mutes",
        f"{dot} **Partnership** — servers and creators",
        f"{dot} **Staff application** — opens at {STAFF_APPS_AT} members"]))
    e.set_footer(text="CMCPVP · Cracked Minecraft PvP", icon_url=ICON)
    return e


# ------------------------------------------------------------ events
@client.event
async def setup_hook():
    client.add_view(Panel())
    client.add_view(TicketControls())


@client.event
async def on_ready():
    print(f"Logged in as {client.user}")
    channel = client.get_channel(TICKETS_CHANNEL)
    try:
        msg = await channel.fetch_message(PANEL_MESSAGE)
        await msg.edit(view=Panel())  # keep the banner and text set by server_posts.py
    except discord.NotFound:
        await channel.send(embed=panel_embed(), view=Panel())
    # anyone who joined while the bot was offline still gets Member
    guild = client.get_guild(GUILD_ID)
    role = guild.get_role(MEMBER_ROLE) if guild else None
    if role:
        for m in guild.members:
            if not m.bot and role not in m.roles:
                await m.add_roles(role, reason="Default role")
    # catch up on lines posted while the bot was offline
    logs = client.get_channel(LOG_CHANNEL)
    async for m in logs.history(limit=50, oldest_first=True):
        if not m.author.bot and "|" in m.content and not any(r.me for r in m.reactions):
            await handle_log(m)


@client.event
async def on_member_join(member: discord.Member):
    if member.bot:
        return
    role = member.guild.get_role(MEMBER_ROLE)
    if role and role not in member.roles:
        await member.add_roles(role, reason="Default role on join")
    channel = client.get_channel(welcome.WELCOME_CHANNEL)
    if not channel:
        return
    body = welcome.card(member.id, member.display_name, member.display_avatar.url, member.guild.member_count)
    await channel.send(content=body["content"], embed=discord.Embed.from_dict(body["embeds"][0]),
                       allowed_mentions=discord.AllowedMentions(users=[member]))


@client.event
async def on_message(msg: discord.Message):
    if msg.channel.id == LOG_CHANNEL:
        await handle_log(msg)


if __name__ == "__main__":
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        sys.exit("Set DISCORD_TOKEN")
    client.run(token)
