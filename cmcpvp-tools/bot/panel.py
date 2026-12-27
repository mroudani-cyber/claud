"""The staff side: /bot panel (everything on or off with buttons), /bot check (what is set up wrong), /bot channel,
/bot roles, /bot backup, /announce with a preview only you see, and /help."""
import io
import sqlite3

import discord
from discord import app_commands, ui

import community
import ids
import store
from ids import embed

client = None
SWITCHES = [  # setting, name, what it does
    ("open", "Servers open", "Shows the addresses. Off: people hear that it opens soon"),
    ("welcome_on", "Welcome cards", "A card for everyone who joins"),
    ("welcome_dm", "Welcome DMs", "A short DM with the links"),
    ("goodbye_on", "Goodbye cards", "A card when someone leaves"),
    ("chat_filter_on", "Swear filter", "Hides bad words and warns"),
    ("chat_replies_on", "Auto-replies", "Answers questions about the IP, rules, tiers"),
    ("automod_on", "Anti-spam", "Spam, mass pings and links to other Discords"),
    ("logs_on", "Extra logs", "Deleted and edited messages, role changes"),
    ("levels_on", "Chat levels", "Xp for chatting"),
    ("levels_say", "Level messages", "Says it every fifth level"),
]


def panel_embed(guild):
    e = embed("\n".join(f"{'🟢' if store.get(k) else '⚫'} **{n}** · {d}" for k, n, d in SWITCHES), title="Bot control panel")
    e.set_footer(text="Tap a button to switch it")
    return e


class Switch(ui.Button):
    def __init__(self, key, name):
        super().__init__(label=name, style=discord.ButtonStyle.success if store.get(key) else discord.ButtonStyle.secondary)
        self.key = key

    async def callback(self, inter):
        store.put(self.key, not store.get(self.key))
        await inter.response.edit_message(embed=panel_embed(inter.guild), view=panel_view())


def panel_view():
    v = ui.View(timeout=900)
    for k, n, _ in SWITCHES:
        v.add_item(Switch(k, n))
    return v


bot = app_commands.Group(name="bot", description="Set up the bot", guild_only=True, default_permissions=discord.Permissions(manage_guild=True))


@bot.command(name="panel", description="Turn every part of the bot on or off")
async def b_panel(inter: discord.Interaction):
    await inter.response.send_message(embed=panel_embed(inter.guild), view=panel_view(), ephemeral=True)


def problems(guild):
    """Plain sentences about what is missing or wrong."""
    me, out = guild.me, []
    p = me.guild_permissions
    for perm in ("manage_roles", "manage_channels", "manage_messages", "manage_webhooks", "moderate_members", "kick_members",
                 "ban_members", "manage_guild", "embed_links", "attach_files", "view_audit_log"):
        if not getattr(p, perm):
            out.append(f"I don't have the **{perm.replace('_', ' ').title()}** permission.")
    for what in ids.CHANNELS:
        ch = ids.channel(guild, what)
        if not ch:
            out.append(f"No **{what}** channel. Make one, or pick it with `/bot channel`.")
        elif not ch.permissions_for(me).view_channel or not ch.permissions_for(me).send_messages:
            out.append(f"I can't write in {ch.mention}.")
    groups = [*ids.KITS.items(), *ids.REGIONS.items(), *ids.PINGS.items(), ("Member", (ids.MEMBER, ""))]
    gone = [n for n, (rid, _) in groups if not guild.get_role(rid)]
    high = [n for n, (rid, _) in groups if guild.get_role(rid) and guild.get_role(rid) >= me.top_role]
    if gone:
        out.append("These roles are gone: " + ", ".join(gone) + ".")
    if high:
        out.append("My role is below " + ", ".join(high) + ", so I can't give them. Move my role up.")
    return out


@bot.command(name="check", description="Look for things that are set up wrong")
async def b_check(inter: discord.Interaction):
    bad = problems(inter.guild)
    await inter.response.send_message(embed=embed("\n".join("🔸 " + b for b in bad)[:4000] or "🟢 Everything is set up right.",
                                                  title=f"{len(bad)} thing{'s' * (len(bad) != 1)} to fix" if bad else "All good"), ephemeral=True)


@bot.command(name="channel", description="Tell the bot which channel is for what")
@app_commands.choices(use=[app_commands.Choice(name=k, value=k) for k in ids.CHANNELS])
async def b_channel(inter: discord.Interaction, use: app_commands.Choice[str], channel: discord.abc.GuildChannel):
    store.put("channels", {**(store.get("channels") or {}), use.value: channel.id})
    await inter.response.send_message(f"**{use.value}** is {channel.mention} now.", ephemeral=True)


@bot.command(name="roles", description="Post the role picker in a channel")
async def b_roles(inter: discord.Interaction, channel: discord.TextChannel = None):
    ch = channel or inter.channel
    await ch.send(embed=embed("Pick the kits you play, your region, and what you want to be pinged for.", title="Roles"), view=community.RoleButton())
    await inter.response.send_message(f"Posted in {ch.mention}.", ephemeral=True)


@bot.command(name="backup", description="Download everything the bot remembers (tickets, warnings, levels, settings)")
@app_commands.checks.has_permissions(administrator=True)
async def b_backup(inter: discord.Interaction):
    copy = sqlite3.connect(":memory:")
    store._c.backup(copy)
    await inter.response.send_message("Keep this private. To restore it, upload it as `bot/data.db` while the bot is stopped.",
                                      file=discord.File(io.BytesIO(copy.serialize()), filename="data.db"), ephemeral=True)


# ---------------------------------------------------------------- announcements
class Announce(ui.Modal, title="Write an announcement"):
    head = ui.TextInput(label="Title", max_length=200)
    text = ui.TextInput(label="Text", style=discord.TextStyle.paragraph, max_length=3500)
    image = ui.TextInput(label="Picture link (optional)", required=False, max_length=400)

    def __init__(self, channel, ping, old=None):
        super().__init__()
        self.channel, self.ping = channel, ping
        if old:
            self.head.default, self.text.default, self.image.default = old.title, old.description, old.image.url if old.image else None

    async def on_submit(self, inter):
        e = embed(self.text.value, title=self.head.value)
        if self.image.value.startswith("https://"):
            e.set_image(url=self.image.value)
        e.set_footer(text=inter.guild.name, icon_url=ids.icon(inter.guild))
        await inter.response.send_message(f"Preview, only you see it. It goes to {self.channel.mention}" + (f" and pings **{self.ping}**." if self.ping else "."),
                                          embed=e, view=Send(e, self.channel, self.ping), ephemeral=True)


class Send(ui.View):
    def __init__(self, e, channel, ping):
        super().__init__(timeout=900)
        self.e, self.channel, self.ping = e, channel, ping

    @ui.button(label="Send it", style=discord.ButtonStyle.danger)
    async def send(self, inter, _):
        role = ids.PINGS[self.ping][0] if self.ping else None
        await inter.response.edit_message(content="Sending…", view=None)
        try:
            msg = await self.channel.send(f"<@&{role}>" if role else None, embed=self.e, allowed_mentions=discord.AllowedMentions(roles=True))
        except discord.HTTPException as ex:
            return await inter.edit_original_response(content=f"Discord refused it: {ex.text}")
        await inter.edit_original_response(content=f"Sent: {msg.jump_url}", embed=None)

    @ui.button(label="Change it", style=discord.ButtonStyle.secondary)
    async def edit(self, inter, _):
        await inter.response.send_modal(Announce(self.channel, self.ping, self.e))


@app_commands.command(name="announce", description="Write an announcement and see it before it's sent")
@app_commands.guild_only()
@app_commands.default_permissions(manage_guild=True)
@app_commands.choices(ping=[app_commands.Choice(name=k, value=k) for k in ids.PINGS])
async def announce(inter: discord.Interaction, channel: discord.TextChannel = None, ping: app_commands.Choice[str] = None):
    ch = channel or ids.channel(inter.guild, "announcements") or inter.channel
    if not ch.permissions_for(inter.user).send_messages:
        return await inter.response.send_message(f"You can't write in {ch.mention}.", ephemeral=True)
    await inter.response.send_modal(Announce(ch, ping.value if ping else None))


# ---------------------------------------------------------------- help
HELP = {
    "Play": "`/ip` how to join\n`/online` who is playing\n`/player` tiers and stats\n`/compare` two players\n`/top` leaderboards\n`/status now` server status\n`/duel` find a fight",
    "Community": "`/roles` kits, region, pings\n`/level` `/levels` chat levels\n`/goal` road to tier tests\n`/invites check` `/invites top`\n`/suggest` post an idea\n`/remind` a DM later",
    "Help": "Open a ticket in {tickets}\nReport a message: hold it, then Apps, then **Report message**",
}
STAFF_HELP = {
    "Moderation": "`/mod warn` `mute` `unmute` `kick` `ban` `unban` `note` `history` `clear` `slowmode` `lock` `unlock`\n`/chat` filter and auto-replies",
    "Posts": "`/announce` with a preview\n`/giveaway` `/poll`\n`/live leaderboard` `/live results`\n`/status setup`\n`/bot roles` role picker",
    "Setup": "`/bot panel` everything on or off\n`/bot check` finds problems\n`/bot channel` `/bot backup`\n`/welcome` `/ticket` `/tag` `/growth`",
}


@app_commands.command(name="help", description="Everything the bot can do")
async def help_cmd(inter: discord.Interaction):
    e = embed(title="CMCPVP bot")
    staff = inter.guild and inter.user.guild_permissions.moderate_members
    for k, v in {**HELP, **(STAFF_HELP if staff else {})}.items():
        e.add_field(name=k, value=v.replace("{tickets}", ids.mention(inter.guild, "tickets")), inline=False)
    await inter.response.send_message(embed=e, ephemeral=True)


async def on_error(inter, error):
    """Answers a person instead of leaving 'the application did not respond'."""
    if isinstance(error, app_commands.CommandNotFound):
        return  # /link and /cheaters belong to the Minecraft plugin, which answers them itself
    if isinstance(error, app_commands.CommandOnCooldown):
        text = f"Wait {int(error.retry_after // 60) + 1} more minutes."
    elif isinstance(error, app_commands.MissingPermissions):
        text = "Your role can't do that."
    elif isinstance(getattr(error, "original", None), discord.Forbidden):
        text = "Discord doesn't let me do that. Staff: run `/bot check`."
    else:
        print("command error:", inter.command.qualified_name if inter.command else "?", repr(error))
        text = "Something went wrong. Try again."
    try:
        await (inter.followup.send if inter.response.is_done() else inter.response.send_message)(text, ephemeral=True)
    except discord.HTTPException:
        pass


def setup(client_, tree):
    global client
    client = client_
    tree.error(on_error)
    for c in (bot, announce, help_cmd):
        tree.add_command(c)
