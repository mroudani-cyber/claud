#!/usr/bin/env python3
"""CMCPVP Discord bot: tier test results, tickets (tickets.py) and the welcomer (welcomer.py).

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

from discord import app_commands  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tickets  # noqa: E402
import welcomer  # noqa: E402
import status  # noqa: E402
import chat  # noqa: E402
import community  # noqa: E402
import game  # noqa: E402
import ids  # noqa: E402
import mod  # noqa: E402
import panel  # noqa: E402
import store  # noqa: E402

GUILD_ID = 1574852051366707240
LOG_CHANNEL = 1579588954855047198
TICKETS_CHANNEL = 1574861403532034048
STAFF_LOGS = 1574861412969218098
PLUGIN_COMMANDS = {"link", "cheaters"}  # made by the Minecraft plugin when it uses the same bot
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
intents.invites = True
client = discord.Client(intents=intents, allowed_mentions=discord.AllowedMentions.none())
tree = app_commands.CommandTree(client)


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
        results = ids.channel(msg.guild, "tier-results")
        if not results:
            raise ValueError("there is no tier results channel, pick one with `/bot channel`")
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


# ------------------------------------------------------------ old thread tickets (still answer their buttons)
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


# ------------------------------------------------------------ events
async def sync_commands():
    """Registers our commands without wiping the ones the Minecraft plugin made."""
    try:
        there = await client.http.get_guild_commands(client.application_id, GUILD_ID)
        keep = [{k: v for k, v in c.items() if k not in ("id", "application_id", "guild_id", "version")}
                for c in there if c["name"] in PLUGIN_COMMANDS]
        guild = discord.Object(id=GUILD_ID)
        tree.copy_global_to(guild=guild)
        ours = [c.to_dict(tree) for c in tree.get_commands(guild=guild)]
        unique = {(c["name"], c.get("type", 1)): c for c in keep + ours}
        await client.http.bulk_upsert_guild_commands(client.application_id, GUILD_ID, payload=list(unique.values()))
        print(f"{len(unique)} commands ready")
    except discord.HTTPException as ex:
        print("Commands could not be registered:", ex)


async def find_panel(channel):
    """The ticket panel that is already in the channel, so a restart never posts a second one."""
    async for m in channel.history(limit=50):
        if m.author == client.user and any((getattr(c, "custom_id", None) or "").startswith("tk:")
                                           for row in m.components for c in getattr(row, "children", [])):
            return m
    return None


@client.event
async def setup_hook():
    client.add_view(TicketControls())
    tickets.setup(client, tree, STAFF_LOGS)
    welcomer.setup(client, tree, dict(welcome=welcome.WELCOME_CHANNEL, member_role=MEMBER_ROLE, staff_logs=STAFF_LOGS,
                                      rules=welcome.CH["rules"], roles=welcome.CH["roles"], tickets=TICKETS_CHANNEL))
    status.setup(client, tree)
    chat.setup(client, tree, dict(staff_logs=STAFF_LOGS, rules=welcome.CH['rules'], tickets=TICKETS_CHANNEL,
                                  ranking=welcome.CH['ranking']))
    game.setup(client, tree)
    community.setup(client, tree)
    mod.setup(client, tree)
    panel.setup(client, tree)
    await sync_commands()
    client.loop.create_task(tickets.sweep())
    client.loop.create_task(tickets.cycle_panels())


@client.event
async def on_ready():
    print(f"Logged in as {client.user}")
    guild = client.get_guild(GUILD_ID)
    if not guild:
        return print("The bot is not in the CMCPVP Discord.")
    for p in panel.problems(guild):
        print("Check:", p.replace("**", ""))
    channel = ids.channel(guild, "tickets")
    if channel:
        tickets.remember_panel(await find_panel(channel) or await channel.send(
            embed=tickets.panel_embed(guild), view=tickets.Panel(), files=tickets.panel_files()))
        await tickets.refresh_panels()  # keeps the banner set by server_posts.py
    for g in client.guilds:
        await welcomer.cache_invites(g)
    # anyone who joined while the bot was offline still gets Member
    role = guild.get_role(MEMBER_ROLE)
    if role:
        for m in guild.members:
            if not m.bot and role not in m.roles:
                try:
                    await m.add_roles(role, reason="Default role")
                except discord.HTTPException as ex:
                    print("Member role:", ex)
                    break
    # catch up on lines posted while the bot was offline
    logs = ids.channel(guild, "tier-test-logs")
    if not logs:
        return
    async for m in logs.history(limit=50, oldest_first=True):
        if not m.author.bot and "|" in m.content and not any(r.me for r in m.reactions):
            await handle_log(m)


@client.event
async def on_member_join(member: discord.Member):
    await welcomer.on_member_join(member)


@client.event
async def on_member_remove(member: discord.Member):
    await welcomer.on_member_remove(member)


@client.event
async def on_member_update(before, after):
    await welcomer.on_member_update(before, after)
    await mod.on_member(before, after)


@client.event
async def on_invite_create(invite):
    await welcomer.on_invite_create(invite)


@client.event
async def on_message(msg: discord.Message):
    await tickets.on_message(msg)
    if await mod.on_message(msg) or await chat.on_message(msg):
        return
    await community.on_message(msg)
    if msg.channel.id == ((store.get("channels") or {}).get("tier-test-logs") or LOG_CHANNEL):
        await handle_log(msg)


@client.event
async def on_message_delete(msg):
    await mod.on_delete(msg)


@client.event
async def on_message_edit(before, after):
    await mod.on_edit(before, after)


if __name__ == "__main__":
    file = Path(__file__).with_name("token.txt")  # for hosts without a place for variables
    token = os.environ.get("DISCORD_TOKEN") or (file.read_text().strip() if file.exists() else "")
    if not token:
        sys.exit("No token. Add DISCORD_TOKEN to your host's variables, or put the token in bot/token.txt.")
    try:
        client.run(token)
    except discord.PrivilegedIntentsRequired:
        sys.exit("Turn on Server Members Intent and Message Content Intent: Discord Developer Portal > your bot > Bot.")
    except discord.LoginFailure:
        sys.exit("Discord doesn't accept this token. Make a new one in the Developer Portal > Bot > Reset Token.")
