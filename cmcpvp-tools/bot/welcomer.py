"""CMCPVP welcomer: image cards (5 designs), goodbye and boost cards, invite tracking and more.

Features
- Welcome card in #welcome with the member's avatar, name and member number. 5 designs, picked with /welcome design.
- Custom text with placeholders: {mention} {name} {server} {count} {count_ord} {inviter} {invites}
- "Wave" button under every welcome: others click it to say hi, the bot posts it with the member's name.
- Links to the rules and tickets channels, and a button to pick roles.
- Welcome DM, default Member role, goodbye card, boost thank-you card.
- Invite tracking: who invited whom, invite counts (joins, leaves, fakes), /invites and /invites top.
- New-account alert in staff logs (accounts younger than N days), member milestones (every 50 by default).
- /growth: joins and leaves for the last 7 and 30 days.
"""
import io

import discord
from discord import app_commands, ui

import cards
import store

RED = 0xE3172B
client: discord.Client = None
CFG = {}
invite_cache = {}


def jump(guild_id, channel_id):
    return f"https://discord.com/channels/{guild_id}/{channel_id}"


def ordinal(n):
    return cards.ordinal(n)


def fill(text, member, inviter=None):
    inv = store.one("SELECT COUNT(*) c FROM joins WHERE inviter_id=? AND left IS NULL AND fake=0", inviter.id)["c"] if inviter else 0
    return (text.replace("{mention}", member.mention).replace("{name}", member.display_name)
            .replace("{server}", member.guild.name).replace("{count}", str(member.guild.member_count))
            .replace("{count_ord}", ordinal(member.guild.member_count))
            .replace("{inviter}", inviter.mention if inviter else "someone")
            .replace("{invites}", str(inv)))


async def avatar_bytes(member):
    try:
        return await member.display_avatar.replace(size=256, format="png").read()
    except Exception:
        return None


async def card_file(member, kind, design=None, count=None):
    design = design or store.get("goodbye_design" if kind == "goodbye" else "welcome_design")
    png = cards.render(design, kind, member.display_name, await avatar_bytes(member), count or member.guild.member_count)
    return discord.File(io.BytesIO(png), filename=f"{kind}.png")


class WaveButton(ui.DynamicItem[ui.Button], template=r"wl:wave:(?P<uid>\d+)"):
    def __init__(self, uid):
        super().__init__(ui.Button(label="Wave", emoji="👋", style=discord.ButtonStyle.secondary, custom_id=f"wl:wave:{uid}"))
        self.uid = uid

    @classmethod
    async def from_custom_id(cls, inter, item, match):
        return cls(int(match["uid"]))

    async def callback(self, inter):
        if inter.user.id == self.uid:
            return await inter.response.send_message("You can't wave at yourself 😄", ephemeral=True)
        await inter.response.send_message(f"👋 **{inter.user.display_name}** waves at <@{self.uid}>!",
                                          allowed_mentions=discord.AllowedMentions(users=[discord.Object(self.uid)]))


def welcome_view(member):
    v = ui.View(timeout=None)
    v.add_item(WaveButton(member.id))
    g = member.guild.id
    for label, key in (("Rules", "rules"), ("Support", "tickets")):
        if CFG.get(key):
            v.add_item(ui.Button(label=label, url=jump(g, CFG[key])))
    v.add_item(ui.Button(label="Pick your roles", style=discord.ButtonStyle.danger, custom_id="rl:open"))
    return v


async def send_welcome(member, inviter=None, channel=None):
    channel = channel or client.get_channel(CFG["welcome"])
    if not channel:
        return
    await channel.send(content=fill(store.get("welcome_text"), member, inviter), file=await card_file(member, "welcome"),
                       view=welcome_view(member), allowed_mentions=discord.AllowedMentions(users=[member]))


# ---------------------------------------------------------------- invites
async def cache_invites(guild):
    try:
        invite_cache[guild.id] = {i.code: (i.uses, i.inviter.id if i.inviter else None) for i in await guild.invites()}
        if guild.vanity_url_code:
            v = await guild.vanity_invite()
            invite_cache[guild.id]["vanity"] = (v.uses, None)
    except discord.HTTPException:
        invite_cache[guild.id] = {}


async def find_inviter(guild):
    before = invite_cache.get(guild.id, {})
    await cache_invites(guild)
    after = invite_cache.get(guild.id, {})
    for code, (uses, who) in after.items():
        if uses > before.get(code, (0, None))[0]:
            return code, who
    gone = set(before) - set(after)  # single-use invite that just got used up
    if len(gone) == 1:
        code = gone.pop()
        return code, before[code][1]
    return None, None


# ---------------------------------------------------------------- events
async def on_member_join(member):
    if member.bot:
        return
    role = member.guild.get_role(CFG.get("member_role", 0))
    if role and role not in member.roles:
        await member.add_roles(role, reason="Default role on join")
    code, inviter_id = await find_inviter(member.guild)
    young = (discord.utils.utcnow() - member.created_at).days < int(store.get("new_account_days"))
    store.run("INSERT INTO joins(user_id,inviter_id,code,at,fake) VALUES(?,?,?,?,?)",
              member.id, inviter_id, code, store.now(), 1 if young else 0)
    store.run("INSERT INTO events VALUES('join',?,?)", member.id, store.now())
    inviter = member.guild.get_member(inviter_id) if inviter_id else None
    if store.get("welcome_on"):
        await send_welcome(member, inviter)
    if store.get("welcome_dm"):
        try:
            e = discord.Embed(color=RED, description=fill(store.get("dm_text"), member, inviter))
            e.set_author(name=member.guild.name, icon_url=member.guild.icon.url if member.guild.icon else None)
            links = ui.View()
            for label, key in (("Rules", "rules"), ("Support", "tickets")):
                if CFG.get(key):
                    links.add_item(ui.Button(label=label, url=jump(member.guild.id, CFG[key])))
            await member.send(embed=e, view=links)
        except discord.HTTPException:
            pass
    logs = client.get_channel(CFG.get("staff_logs", 0))
    if logs:
        e = discord.Embed(color=RED if young else 0x2B2D31, description=f"{member.mention} joined · account made "
                          f"{discord.utils.format_dt(member.created_at, 'R')}"
                          + (f"\nInvited by {inviter.mention} (`{code}`)" if inviter else (f"\nJoined with `{code}`" if code else "")))
        e.set_author(name=("⚠️ NEW ACCOUNT · " if young else "") + str(member), icon_url=member.display_avatar.url)
        await logs.send(embed=e, allowed_mentions=discord.AllowedMentions.none())
    every = int(store.get("milestone_every") or 0)
    if every and member.guild.member_count % every == 0:
        ch = client.get_channel(CFG["welcome"])
        if ch:
            await ch.send(embed=discord.Embed(color=RED, title=f"🎉 {member.guild.member_count} members!",
                                              description=f"{member.mention} is our {ordinal(member.guild.member_count)} member. "
                                                          "Thank you all for being here!"))


async def on_member_remove(member):
    if member.bot:
        return
    store.run("UPDATE joins SET left=? WHERE user_id=? AND left IS NULL", store.now(), member.id)
    store.run("INSERT INTO events VALUES('leave',?,?)", member.id, store.now())
    if store.get("goodbye_on"):
        ch = client.get_channel(CFG["welcome"])
        if ch:
            await ch.send(content=fill(store.get("goodbye_text"), member), file=await card_file(member, "goodbye"),
                          allowed_mentions=discord.AllowedMentions.none())


async def on_member_update(before, after):
    if before.premium_since is None and after.premium_since is not None and store.get("boost_on"):
        ch = client.get_channel(CFG.get("boosts") or CFG["welcome"])
        if ch:
            await ch.send(content=f"💜 {after.mention} just boosted the server! Thank you!",
                          file=await card_file(after, "boost", store.get("welcome_design")),
                          allowed_mentions=discord.AllowedMentions(users=[after]))


async def on_invite_create(invite):
    invite_cache.setdefault(invite.guild.id, {})[invite.code] = (invite.uses or 0, invite.inviter.id if invite.inviter else None)


async def on_invite_delete(invite):
    pass  # kept in the cache so a used-up single-use invite can still be matched


# ---------------------------------------------------------------- commands
welcome = app_commands.Group(name="welcome", description="Welcome cards and messages",
                             default_permissions=discord.Permissions(manage_guild=True))


class DesignPicker(ui.View):
    def __init__(self, member, kind):
        super().__init__(timeout=300)
        self.member, self.kind, self.design = member, kind, 1
        sel = ui.Select(placeholder="Pick a design…", options=[
            discord.SelectOption(label=f"{n}. {name}", value=str(n)) for n, name in cards.DESIGNS.items()])
        sel.callback = self.pick
        self.add_item(sel)

    async def pick(self, inter):
        self.design = int(inter.data["values"][0])
        await inter.response.edit_message(content=f"Design **{self.design}. {cards.DESIGNS[self.design]}** for {self.kind}:",
                                          attachments=[await card_file(self.member, self.kind, self.design)], view=self)

    @ui.button(label="Use this design", style=discord.ButtonStyle.danger, row=1)
    async def apply(self, inter, _):
        store.put("goodbye_design" if self.kind == "goodbye" else "welcome_design", self.design)
        await inter.response.edit_message(content=f"✅ {self.kind.title()} cards now use **{cards.DESIGNS[self.design]}**.", view=None)


@welcome.command(name="design", description="Preview the 5 designs and pick one")
@app_commands.choices(kind=[app_commands.Choice(name="welcome", value="welcome"), app_commands.Choice(name="goodbye", value="goodbye")])
async def w_design(inter: discord.Interaction, kind: app_commands.Choice[str] = None):
    kind = kind.value if kind else "welcome"
    await inter.response.defer(ephemeral=True, thinking=True)
    await inter.followup.send(content=f"Design **1. {cards.DESIGNS[1]}** for {kind}:", file=await card_file(inter.user, kind, 1),
                              view=DesignPicker(inter.user, kind), ephemeral=True)


@welcome.command(name="test", description="Post a real welcome for yourself")
async def w_test(inter: discord.Interaction):
    await inter.response.send_message("Posted in the welcome channel.", ephemeral=True)
    await send_welcome(inter.user)


@welcome.command(name="message", description="Change the welcome, goodbye or DM text")
@app_commands.describe(text="Placeholders: {mention} {name} {server} {count} {count_ord} {inviter} {invites}")
@app_commands.choices(which=[app_commands.Choice(name=n, value=v) for n, v in
                             (("welcome", "welcome_text"), ("goodbye", "goodbye_text"), ("dm", "dm_text"))])
async def w_message(inter: discord.Interaction, which: app_commands.Choice[str], text: str):
    store.put(which.value, text.replace("\\n", "\n"))
    await inter.response.send_message(f"Saved. Preview:\n{fill(store.get(which.value), inter.user, inter.user)}", ephemeral=True,
                                      allowed_mentions=discord.AllowedMentions.none())


@welcome.command(name="toggle", description="Turn parts on or off")
@app_commands.choices(part=[app_commands.Choice(name=n, value=v) for n, v in
                            (("welcome card", "welcome_on"), ("goodbye card", "goodbye_on"), ("boost card", "boost_on"),
                             ("welcome DM", "welcome_dm"))])
async def w_toggle(inter: discord.Interaction, part: app_commands.Choice[str], on: bool):
    store.put(part.value, on)
    await inter.response.send_message(f"{part.name}: **{'on' if on else 'off'}**", ephemeral=True)


@welcome.command(name="settings", description="Milestones and new-account alerts")
async def w_settings(inter: discord.Interaction, milestone_every: app_commands.Range[int, 0, 10000] = None,
                     new_account_days: app_commands.Range[int, 0, 365] = None):
    if milestone_every is not None:
        store.put("milestone_every", milestone_every)
    if new_account_days is not None:
        store.put("new_account_days", new_account_days)
    await inter.response.send_message(f"Milestone every **{store.get('milestone_every')}** members (0 = off) · "
                                      f"new-account alert under **{store.get('new_account_days')}** days.", ephemeral=True)


invites = app_commands.Group(name="invites", description="Invite tracking")


def invite_counts(uid):
    r = store.one("SELECT SUM(left IS NULL AND fake=0) ok, SUM(left IS NOT NULL) gone, SUM(fake) fake FROM joins WHERE inviter_id=?", uid)
    return (r["ok"] or 0), (r["gone"] or 0), (r["fake"] or 0)


@invites.command(name="check", description="How many people someone invited")
async def inv_check(inter: discord.Interaction, member: discord.Member = None):
    member = member or inter.user
    ok, gone, fake = invite_counts(member.id)
    e = discord.Embed(color=RED, description=f"**{ok}** invites ({ok + gone + fake} joined · {gone} left · {fake} new accounts)")
    e.set_author(name=member.display_name, icon_url=member.display_avatar.url)
    await inter.response.send_message(embed=e)


@invites.command(name="top", description="Invite leaderboard")
async def inv_top(inter: discord.Interaction):
    rows = store.q("SELECT inviter_id, SUM(left IS NULL AND fake=0) n FROM joins WHERE inviter_id IS NOT NULL "
                   "GROUP BY inviter_id ORDER BY n DESC LIMIT 10")
    medals = ["🥇", "🥈", "🥉"] + [f"`{i}.`" for i in range(4, 11)]
    e = discord.Embed(color=RED, title="🏆 Top inviters", description="\n".join(
        f"{medals[i]} <@{r['inviter_id']}> · **{r['n']}**" for i, r in enumerate(rows) if r["n"]) or "No invites tracked yet.")
    await inter.response.send_message(embed=e, allowed_mentions=discord.AllowedMentions.none())


@app_commands.command(name="growth", description="Joins and leaves lately")
@app_commands.default_permissions(manage_guild=True)
async def growth(inter: discord.Interaction):
    out = []
    for days in (1, 7, 30):
        since = store.now() - days * 86400
        j = store.one("SELECT COUNT(*) c FROM events WHERE kind='join' AND at>?", since)["c"]
        l = store.one("SELECT COUNT(*) c FROM events WHERE kind='leave' AND at>?", since)["c"]
        out.append(f"**{'Today' if days == 1 else f'{days} days'}** · +{j} / -{l} · net **{j - l:+d}**")
    e = discord.Embed(color=RED, title=f"📈 Growth · {inter.guild.member_count} members", description="\n".join(out))
    await inter.response.send_message(embed=e, ephemeral=True)


def setup(bot, tree, cfg):
    global client
    client = bot
    CFG.update(cfg)
    bot.add_dynamic_items(WaveButton)
    tree.add_command(welcome)
    tree.add_command(invites)
    tree.add_command(growth)
