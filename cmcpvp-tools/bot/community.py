"""Community tools: giveaways, polls, find-a-duel posts, levels, the road to 100 members, role picker, reminders.

/giveaway start end reroll · /poll · /duel · /level /levels · /goal · /roles · /remind · /suggest
"""
import asyncio
import datetime
import random
import time

import discord
from discord import app_commands, ui

import ids
import store
from ids import GREEN, GREY, RED, embed

client = None
NONE = discord.AllowedMentions.none()


def when(ts, style="R"):
    return f"<t:{int(ts)}:{style}>"


def bar(part, whole, n=12):
    full = min(n, int(n * part / max(1, whole)))
    return "▰" * full + "▱" * (n - full)


# ---------------------------------------------------------------- giveaways
def gw_embed(g, winners=None):
    n = store.one("SELECT COUNT(*) c FROM entries WHERE message_id=?", g["message_id"])["c"]
    if winners is None:
        text = f"Tap **Enter** to join.\nEnds {when(g['ends'])} · {g['winners']} winner{'s' * (g['winners'] > 1)}"
        if g["role_id"]:
            text += f"\nOnly for <@&{g['role_id']}>"
    else:
        text = "Won by " + ", ".join(f"<@{w}>" for w in winners) if winners else "Nobody entered."
    e = embed(f"{text}\nHosted by <@{g['host']}>", title=f"🎁 {g['prize']}", color=RED if winners is None else GREY)
    e.set_footer(text=f"{n} entered")
    return e


class Enter(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Enter", emoji="🎁", style=discord.ButtonStyle.danger, custom_id="gw:enter")
    async def enter(self, inter, _):
        g = store.one("SELECT * FROM giveaways WHERE message_id=?", inter.message.id)
        if not g or g["done"] or g["ends"] < time.time():
            return await inter.response.send_message("This giveaway is over.", ephemeral=True)
        if g["role_id"] and not inter.user.get_role(g["role_id"]):
            return await inter.response.send_message(f"This one is only for <@&{g['role_id']}>.", ephemeral=True)
        if store.one("SELECT 1 FROM entries WHERE message_id=? AND user_id=?", g["message_id"], inter.user.id):
            store.run("DELETE FROM entries WHERE message_id=? AND user_id=?", g["message_id"], inter.user.id)
            text = "You left the giveaway. Tap again to join."
        else:
            store.run("INSERT INTO entries VALUES(?,?)", g["message_id"], inter.user.id)
            text = "You're in. Good luck!"
        await inter.response.edit_message(embed=gw_embed(g))
        await inter.followup.send(text, ephemeral=True)


def draw(g, guild, skip=()):
    """Winners picked at random from everyone who entered and is still allowed to win."""
    pool = []
    for r in store.q("SELECT user_id FROM entries WHERE message_id=?", g["message_id"]):
        m = guild.get_member(r["user_id"])
        if m and m.id not in skip and (not g["role_id"] or m.get_role(g["role_id"])):
            pool.append(m.id)
    return random.SystemRandom().sample(pool, min(g["winners"], len(pool)))


async def gw_finish(g):
    store.run("UPDATE giveaways SET done=1 WHERE message_id=?", g["message_id"])
    ch = client.get_channel(g["channel_id"])
    if not ch:
        return
    win = draw(g, ch.guild)
    msg = ch.get_partial_message(g["message_id"])
    try:
        await msg.edit(embed=gw_embed(g, win), view=None)
    except discord.NotFound:
        return
    if win:
        await ch.send(f"{', '.join(f'<@{w}>' for w in win)} won **{g['prize']}**! Open a ticket in {ids.mention(ch.guild, 'tickets')} to claim it.",
                      reference=msg.to_reference(fail_if_not_exists=False), allowed_mentions=discord.AllowedMentions(users=True))


giveaway = app_commands.Group(name="giveaway", description="Giveaways", guild_only=True, default_permissions=discord.Permissions(manage_guild=True))


@giveaway.command(name="start", description="Start a giveaway")
@app_commands.describe(time="How long, like 1h or 3d", only_for="Only this role can enter", ping="Ping the Giveaway role")
async def gw_start(inter: discord.Interaction, prize: app_commands.Range[str, 1, 200], time: str,
                   winners: app_commands.Range[int, 1, 20] = 1, channel: discord.TextChannel = None,
                   only_for: discord.Role = None, ping: bool = False):
    try:
        ends = store.now() + min(ids.seconds(time), 60 * 86400)
    except ValueError as ex:
        return await inter.response.send_message(str(ex), ephemeral=True)
    ch = channel or inter.channel
    await inter.response.defer(ephemeral=True, thinking=True)
    msg = await ch.send(embed=embed("Starting…"))
    store.run("INSERT INTO giveaways(message_id,channel_id,host,prize,winners,ends,role_id) VALUES(?,?,?,?,?,?,?)",
              msg.id, ch.id, inter.user.id, prize, winners, ends, only_for.id if only_for else None)
    await msg.edit(embed=gw_embed(store.one("SELECT * FROM giveaways WHERE message_id=?", msg.id)), view=Enter())
    if ping:
        await ch.send(f"<@&{ids.PINGS['Giveaways'][0]}>", allowed_mentions=discord.AllowedMentions(roles=True), delete_after=5)
    await inter.followup.send(f"Started: {msg.jump_url}", ephemeral=True)


async def gw_auto(_, current):
    rows = store.q("SELECT * FROM giveaways ORDER BY done, ends DESC LIMIT 25")
    return [app_commands.Choice(name=f"{r['prize'][:70]} ({'over' if r['done'] else 'running'})", value=str(r["message_id"]))
            for r in rows if current.lower() in r["prize"].lower()]


def gw_get(text):
    return store.one("SELECT * FROM giveaways WHERE message_id=?", int(text)) if text.isdigit() else None


@giveaway.command(name="end", description="End a giveaway now")
@app_commands.rename(which="giveaway")
@app_commands.autocomplete(which=gw_auto)
async def gw_end(inter: discord.Interaction, which: str):
    g = gw_get(which)
    if not g or g["done"]:
        return await inter.response.send_message("Pick a running giveaway from the list.", ephemeral=True)
    await inter.response.send_message("Ended.", ephemeral=True)
    await gw_finish(g)


@giveaway.command(name="reroll", description="Pick another winner")
@app_commands.rename(which="giveaway")
@app_commands.autocomplete(which=gw_auto)
async def gw_reroll(inter: discord.Interaction, which: str, instead_of: discord.Member = None):
    g = gw_get(which)
    ch = g and client.get_channel(g["channel_id"])
    if not g or not g["done"] or not ch:
        return await inter.response.send_message("Pick a finished giveaway from the list.", ephemeral=True)
    win = draw(g, inter.guild, (instead_of.id,) if instead_of else ())[:1]
    if not win:
        return await inter.response.send_message("Nobody else can win it.", ephemeral=True)
    await ch.send(f"New winner of **{g['prize']}**: <@{win[0]}>!", allowed_mentions=discord.AllowedMentions(users=True))
    await inter.response.send_message("Done.", ephemeral=True)


# ---------------------------------------------------------------- polls
@app_commands.command(name="poll", description="Start a poll")
@app_commands.guild_only()
@app_commands.default_permissions(manage_messages=True)
@app_commands.describe(answers="Separate them with a comma, like: Sword, Mace, UHC", hours="How long it runs")
async def poll(inter: discord.Interaction, question: app_commands.Range[str, 1, 300], answers: str,
               hours: app_commands.Range[int, 1, 168] = 24, many: bool = False, ping: bool = False):
    opts = [a.strip()[:55] for a in answers.split(",") if a.strip()]
    if not 2 <= len(opts) <= 10:
        return await inter.response.send_message("Write 2 to 10 answers with commas between them.", ephemeral=True)
    p = discord.Poll(question=question, duration=datetime.timedelta(hours=hours), multiple=many)
    for o in opts:
        p.add_answer(text=o)
    await inter.response.send_message("Posted.", ephemeral=True)
    await inter.channel.send(f"<@&{ids.PINGS['Polls'][0]}>" if ping else None, poll=p, allowed_mentions=discord.AllowedMentions(roles=True))


# ---------------------------------------------------------------- find a duel
def duel_embed(user_id, kit, region, note, ends, by=None):
    e = embed(f"<@{user_id}> wants to play **{kit}**" + (f"\n{note}" if note else ""), color=GREEN if by else RED)
    e.add_field(name="Region", value=region)
    e.add_field(name="Status", value=f"Taken by <@{by}>" if by else f"Open until {when(ends, 't')}")
    return e


class Duel(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="I'll play", emoji=ids.emo("cm_sword"), style=discord.ButtonStyle.danger, custom_id="lfg:join")
    async def join(self, inter, _):
        d = store.one("SELECT * FROM duels WHERE message_id=?", inter.message.id)
        if not d or d["done"]:
            return await inter.response.send_message("This one is taken.", ephemeral=True)
        if d["user_id"] == inter.user.id:
            return await inter.response.send_message("That's your own post. Tap **Remove** to take it down.", ephemeral=True)
        store.run("UPDATE duels SET done=1 WHERE message_id=?", inter.message.id)
        e = inter.message.embeds[0]
        e.color = GREEN
        e.set_field_at(1, name="Status", value=f"Taken by {inter.user.mention}")
        await inter.response.edit_message(embed=e, view=None)
        await inter.channel.send(f"<@{d['user_id']}> {inter.user.mention} takes your **{d['kit']}** duel.",
                                 allowed_mentions=discord.AllowedMentions(users=[discord.Object(d["user_id"])]))

    @ui.button(label="Remove", style=discord.ButtonStyle.secondary, custom_id="lfg:remove")
    async def remove(self, inter, _):
        d = store.one("SELECT * FROM duels WHERE message_id=?", inter.message.id)
        if not (d and d["user_id"] == inter.user.id) and not inter.user.guild_permissions.manage_messages:
            return await inter.response.send_message("Only the player who posted it can remove it.", ephemeral=True)
        store.run("UPDATE duels SET done=1 WHERE message_id=?", inter.message.id)
        await inter.response.defer()
        await inter.delete_original_response()


@app_commands.command(name="duel", description="Look for someone to fight")
@app_commands.guild_only()
@app_commands.checks.cooldown(2, 600)
@app_commands.describe(note="Anything else, like first to 5 or tier level", minutes="How long you're looking")
@app_commands.choices(kit=[app_commands.Choice(name=k, value=k) for k in [*ids.KITS, "Any kit"]],
                      region=[app_commands.Choice(name=r, value=r) for r in ids.REGIONS])
async def duel(inter: discord.Interaction, kit: app_commands.Choice[str], region: app_commands.Choice[str],
               note: app_commands.Range[str, 1, 200] = "", minutes: app_commands.Range[int, 10, 240] = 60):
    ch = ids.channel(inter.guild, "find-a-duel") or inter.channel
    ends = store.now() + minutes * 60
    msg = await ch.send(embed=duel_embed(inter.user.id, kit.value, region.value, note, ends), view=Duel(), allowed_mentions=NONE)
    store.run("INSERT INTO duels(message_id,channel_id,user_id,kit,ends) VALUES(?,?,?,?,?)", msg.id, ch.id, inter.user.id, kit.value, ends)
    await inter.response.send_message(f"Posted: {msg.jump_url}", ephemeral=True)


async def duel_expire(d):
    store.run("UPDATE duels SET done=1 WHERE message_id=?", d["message_id"])
    ch = client.get_channel(d["channel_id"])
    if ch:
        await ch.get_partial_message(d["message_id"]).delete()


# ---------------------------------------------------------------- levels
def need(level):
    return 5 * level * level + 50 * level + 100


def level_of(xp):
    n = 0
    while xp >= need(n):
        xp -= need(n)
        n += 1
    return n, xp


async def on_message(msg):
    if msg.author.bot or not msg.guild or msg.webhook_id or not store.get("levels_on") or len(msg.content) < 3:
        return
    r = store.one("SELECT * FROM xp WHERE user_id=?", msg.author.id)
    if r and time.time() - r["last"] < 60:
        return
    old = r["xp"] if r else 0
    new = old + random.randint(15, 25)
    store.run("INSERT INTO xp VALUES(?,?,1,?) ON CONFLICT(user_id) DO UPDATE SET xp=excluded.xp, messages=messages+1, last=excluded.last",
              msg.author.id, new, time.time())
    up = level_of(new)[0]
    if up > level_of(old)[0] and store.get("levels_say") and up % 5 == 0:  # only every fifth level, so chat stays readable
        await msg.channel.send(f"{msg.author.mention} reached chat level **{up}**.", allowed_mentions=NONE)


@app_commands.command(name="level", description="Your chat level")
@app_commands.guild_only()
async def level(inter: discord.Interaction, member: discord.Member = None):
    m = member or inter.user
    r = store.one("SELECT * FROM xp WHERE user_id=?", m.id)
    xp = r["xp"] if r else 0
    n, into = level_of(xp)
    place = store.one("SELECT COUNT(*) c FROM xp WHERE xp>?", xp)["c"] + 1
    e = embed(f"**Level {n}** · #{place}\n{bar(into, need(n))} {into}/{need(n)}")
    e.set_author(name=m.display_name, icon_url=m.display_avatar.url)
    e.set_footer(text="You get xp for chatting, once a minute")
    await inter.response.send_message(embed=e)


@app_commands.command(name="levels", description="Most active members")
@app_commands.guild_only()
async def levels(inter: discord.Interaction):
    rows = [r for r in store.q("SELECT * FROM xp ORDER BY xp DESC LIMIT 40") if inter.guild.get_member(r["user_id"])][:10]
    text = "\n".join(f"`{i}` <@{r['user_id']}> · level **{level_of(r['xp'])[0]}**" for i, r in enumerate(rows, 1))
    await inter.response.send_message(embed=embed(text or "Nobody has a level yet.", title="Most active members"), allowed_mentions=NONE)


# ---------------------------------------------------------------- road to 100 members
@app_commands.command(name="goal", description="How close we are to tier tests, and how many people you invited")
@app_commands.guild_only()
async def goal(inter: discord.Interaction):
    n = sum(not m.bot for m in inter.guild.members)
    mine = store.one("SELECT COUNT(*) c FROM joins WHERE inviter_id=? AND left IS NULL AND fake=0", inter.user.id)["c"]
    text = f"{bar(n, ids.GOAL)} **{n}/{ids.GOAL}** members\n" + (
        f"Tier tests start at {ids.GOAL}. **{ids.GOAL - n}** to go." if n < ids.GOAL else f"We made it. See {ids.mention(inter.guild, 'ranking')}.")
    await inter.response.send_message(embed=embed(f"{text}\nYou invited **{mine}**.", title="Road to tier tests"))


# ---------------------------------------------------------------- roles
class RoleMenu(ui.Select):
    """One group of roles. What's ticked is what you have."""

    def __init__(self, member, name, group):
        self.group = {v[0] for v in group.values()}
        have = {r.id for r in member.roles}
        super().__init__(placeholder=name, min_values=0, max_values=len(group), options=[
            discord.SelectOption(label=k, value=str(rid), emoji=ids.emo(em), default=rid in have) for k, (rid, em) in group.items()])

    async def callback(self, inter):
        want, have = {int(v) for v in self.values}, {r.id for r in inter.user.roles}
        roles = lambda x: [r for r in (inter.guild.get_role(i) for i in x) if r]
        await inter.response.defer()
        try:
            await inter.user.add_roles(*roles(want - have), reason="Role picker")
            await inter.user.remove_roles(*roles((self.group & have) - want), reason="Role picker")
            await inter.edit_original_response(content="Saved.")
        except discord.HTTPException:
            await inter.edit_original_response(content="I can't give these roles. Staff: move my role above them.")


def role_view(member):
    v = ui.View(timeout=600)
    for name, group in (("Your kits", ids.KITS), ("Your region", ids.REGIONS), ("What to ping you for", ids.PINGS)):
        v.add_item(RoleMenu(member, name, group))
    return v


async def pick_roles(inter):
    await inter.response.send_message("Pick your roles. It saves by itself.", view=role_view(inter.user), ephemeral=True)


class RoleButton(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="Pick your roles", style=discord.ButtonStyle.danger, custom_id="rl:open")
    async def open(self, inter, _):
        await pick_roles(inter)


@app_commands.command(name="roles", description="Pick your kits, region and pings")
@app_commands.guild_only()
async def roles_cmd(inter: discord.Interaction):
    await pick_roles(inter)


# ---------------------------------------------------------------- suggestions and reminders
@app_commands.command(name="suggest", description="Post an idea in the suggestions forum")
@app_commands.guild_only()
@app_commands.checks.cooldown(2, 3600)
async def suggest(inter: discord.Interaction, title: app_commands.Range[str, 4, 90], idea: app_commands.Range[str, 10, 1500]):
    ch = ids.channel(inter.guild, "suggestions")
    if not isinstance(ch, (discord.ForumChannel, discord.TextChannel)):
        return await inter.response.send_message("There's no suggestions channel right now.", ephemeral=True)
    await inter.response.defer(ephemeral=True, thinking=True)
    e = embed(idea)
    e.set_author(name=inter.user.display_name, icon_url=inter.user.display_avatar.url)
    if isinstance(ch, discord.ForumChannel):
        tags = ch.available_tags[:1] if ch.flags.require_tag else []
        msg = (await ch.create_thread(name=title, embed=e, applied_tags=tags)).message
    else:
        e.title = title
        msg = await ch.send(embed=e)
    for x in ("cm_yes", "cm_no"):
        await msg.add_reaction(ids.emo(x))
    await inter.followup.send(f"Posted: {msg.jump_url}", ephemeral=True)


@app_commands.command(name="remind", description="Get a DM later")
@app_commands.describe(time="Like 30m, 2h or 1d")
async def remind(inter: discord.Interaction, time: str, text: app_commands.Range[str, 1, 300]):
    try:
        at = store.now() + min(ids.seconds(time), 365 * 86400)
    except ValueError as ex:
        return await inter.response.send_message(str(ex), ephemeral=True)
    if store.one("SELECT COUNT(*) c FROM reminders WHERE user_id=?", inter.user.id)["c"] >= 10:
        return await inter.response.send_message("You already have 10 reminders.", ephemeral=True)
    store.run("INSERT INTO reminders(user_id,text,at,link) VALUES(?,?,?,?)", inter.user.id, text, at, inter.channel.jump_url if inter.guild else "")
    await inter.response.send_message(f"I'll DM you {when(at)}.", ephemeral=True)


async def send_reminder(r):
    store.run("DELETE FROM reminders WHERE id=?", r["id"])
    user = client.get_user(r["user_id"]) or await client.fetch_user(r["user_id"])
    await user.send(embed=embed(f"{r['text']}\n{r['link'] or ''}", title="Reminder"))


async def tick(now):
    jobs = [gw_finish(g) for g in store.q("SELECT * FROM giveaways WHERE done=0 AND ends<=?", now)]
    jobs += [duel_expire(d) for d in store.q("SELECT * FROM duels WHERE done=0 AND ends<=?", now)]
    jobs += [send_reminder(r) for r in store.q("SELECT * FROM reminders WHERE at<=?", now)]
    for j in jobs:
        try:
            await j
        except discord.HTTPException as ex:
            print("community:", ex)


async def loop():
    await client.wait_until_ready()
    while not client.is_closed():
        try:
            await tick(store.now())
        except Exception as ex:
            print("community loop:", repr(ex))
        await asyncio.sleep(15)


def setup(bot, tree):
    global client
    client = bot
    for v in (Enter(), Duel(), RoleButton()):
        bot.add_view(v)
    for c in (giveaway, poll, duel, level, levels, goal, roles_cmd, suggest, remind):
        tree.add_command(c)
    asyncio.get_running_loop().create_task(loop())
