"""Chat helper: auto-replies and a swear filter that keeps the message but censors the bad words.

Auto-replies (with cooldowns so they never spam):
- Someone asks for the IP / how to join  -> both addresses and the /region tip
- A new member says hi                   -> a short welcome back
- Someone asks about the rules           -> link to #rules
- Someone asks how to get a tier          -> how tier tests work
- Someone asks which version             -> the version to use
Add your own with /chat reply add.

Swear filter:
- The message is removed and posted again under the member's own name and avatar with the bad words
  replaced ("f***", or 🤬, or [censored]), so the conversation still makes sense.
- Slurs are removed completely, not reposted.
- The member gets a warning that disappears after a few seconds (and a DM). Repeat offenders are timed out:
  3 warnings in 24 hours = 10 minutes, 5 = 1 hour. Staff are censored but never warned or timed out.
- Everything is logged in #staff-logs with the original text.
"""
import datetime
import re
import time

import discord
from discord import app_commands

import store

RED = 0xE3172B
client: discord.Client = None
CFG = {}
_cool = {}       # (key, scope) -> last time
_hooks = {}      # channel id -> webhook

SWEARS = [r"f+[u*@#4v]+c+k+\w*", r"f+[u*@]+k+\w*", r"f+a+c+k+\w*", r"motherf\w*", r"wtf+", r"stfu+",
          r"sh+[i1!*]+t+\w*", r"b+[i1!*]+t+c+h+\w*", r"a+[s$]{2,}(?:h+o+l+e+\w*)?", r"d+[i1!]+c+k+(?:h+e+a+d+)?s?",
          r"p+u+s+s+(?:y|ies)", r"c+u+n+t+s?", r"w+h+o+r+e+s?", r"s+l+u+t+s?", r"b+a+s+t+a+r+d+s?", r"kys",
          r"dumb\s?ass\w*", r"jack\s?ass\w*", r"bullshit\w*", r"dipshit\w*", r"pr[i1]ck\w*", r"twat\w*", r"wank\w*"]
SLURS = [r"n+[i1!]+g+(?:g+|h)\w*", r"f+a+g+(?:g+o+t+)?s?", r"r+e+t+a+r+d+\w*", r"tr+a+n+n+(?:y|ie)s?"]
IGNORE_NAME = ("staff", "management", "tier-test-logs", "preview", "logs")

DEFAULT_REPLIES = [
    ("ip", r"\b(what'?s|what is|whats|send|give|drop)\b.{0,15}\b(ip|address)\b|\bserver ip\b|^ip\??$|\bhow (do|can|to) (i |we )?(join|play)\b",
     "**How to join CMCPVP**\n🇪🇺 Europe · `cmcpvpeu.playwithbao.com:32700`\n🌏 Asia · `cmcpvp.playwithbao.com:42123`\n"
     "Join either one, you're sent to the closest server. Wrong server? Type `/region eu` or `/region asia` in game."),
    ("version", r"\bwhat (mc |minecraft )?version\b|\bwhich version\b|\bversion\b.{0,10}\?",
     "We run **1.21.11**. Use **Java 1.20.5 or newer** so you're moved to the closest server automatically."),
    ("rules", r"\b(what are the|where are the|read the|the) rules\b|^rules\??$|\bwhere.{0,10}rules\b",
     "Our rules are in {rules}. Short version: no cheating, no hate, respect everyone."),
    ("tier", r"\bhow (do|can|to) (i )?(get|have) (a )?tier\b|\btier ?test(ed|ing)?\b.{0,20}\?|\bhow.{0,20}tier ?test\b",
     "**Getting a tier:** open a ticket in {tickets}, or queue for a test in game with `/testqueue`. "
     "Fight a tester, get your tier (LT5 up to HT1) and the role. More in {ranking}."),
]
GREETING = r"^\s*(hi+|hey+|hello+|yo+|sup|salam|salut|hola|wsg|wassup|good (morning|evening))\b[\s!.,:)]*\S{0,20}\s*$"


def compile_words():
    extra = store.get("chat_words") or []
    sw = re.compile(r"(?<![a-z])(" + "|".join(SWEARS + [re.escape(w) for w in extra]) + r")(?![a-z])", re.I)
    sl = re.compile(r"(?<![a-z])(" + "|".join(SLURS) + r")(?![a-z])", re.I)
    return sw, sl


SW, SL = compile_words()


def mask(word):
    mode = store.get("chat_mask") or "stars"
    if mode == "emoji":
        return "🤬"
    if mode == "tag":
        return "[censored]"
    return word[0] + "\\*" * (len(word) - 1)  # escaped so Discord doesn't turn it into italics


def cool(key, scope, seconds):
    k = (key, scope)
    if time.time() - _cool.get(k, 0) < seconds:
        return False
    _cool[k] = time.time()
    return True


def is_staff(m):
    return isinstance(m, discord.Member) and (m.guild_permissions.manage_messages or m.guild_permissions.administrator)


def skip(channel):
    name = getattr(channel, "name", "") or ""
    cat = getattr(getattr(channel, "category", None), "name", "") or ""
    return any(x in name for x in IGNORE_NAME) or "Tickets" in cat


async def webhook(channel):
    base = channel.parent if isinstance(channel, discord.Thread) else channel
    h = _hooks.get(base.id)
    if h:
        return h
    for w in await base.webhooks():
        if w.name == "CMCPVP Filter" and w.token:
            _hooks[base.id] = w
            return w
    _hooks[base.id] = await base.create_webhook(name="CMCPVP Filter", reason="Reposts censored messages")
    return _hooks[base.id]


async def warn(msg, slur):
    m = msg.author
    store.run("INSERT INTO events VALUES('warn',?,?)", m.id, store.now())
    n = store.one("SELECT COUNT(*) c FROM events WHERE kind='warn' AND user_id=? AND at>?", m.id, store.now() - 86400)["c"]
    text = (f"{m.mention}, that word isn't allowed here." if slur else f"{m.mention}, please keep the chat clean.")
    text += f" Warning **{n}**/3." if n < 3 else ""
    punish = None
    if n >= 5:
        punish = 60
    elif n >= 3:
        punish = 10
    if punish:
        try:
            await m.timeout(discord.utils.utcnow() + datetime.timedelta(minutes=punish),
                            reason=f"Chat filter: {n} warnings in 24h")
            text += f" You're muted for **{punish} minutes**."
        except discord.HTTPException:
            pass
    await msg.channel.send(text, delete_after=10, allowed_mentions=discord.AllowedMentions(users=[m]))
    try:
        await m.send(embed=discord.Embed(color=RED, description=f"Your message in {msg.channel.mention} broke the chat rules "
                                         f"and was censored. Warning {n} in the last 24 hours."
                                         + (f" You're muted for {punish} minutes." if punish else "")))
    except discord.HTTPException:
        pass
    return n, punish


async def log(msg, kind, n=None, punish=None):
    ch = client.get_channel(CFG.get("staff_logs", 0))
    if not ch:
        return
    e = discord.Embed(color=RED, description=f"**{kind}** in {msg.channel.mention}\n>>> {msg.content[:1500]}")
    e.set_author(name=str(msg.author), icon_url=msg.author.display_avatar.url)
    if n:
        e.set_footer(text=f"Warning {n} in 24h" + (f" · muted {punish} min" if punish else ""))
    await ch.send(embed=e, allowed_mentions=discord.AllowedMentions.none())


async def filter_message(msg):
    if store.get("chat_filter_on") is False:
        return False
    text = msg.content or ""
    slur = SL.search(text)
    swear = SW.search(text)
    if not (slur or swear):
        return False
    try:
        await msg.delete()
    except discord.HTTPException:
        return False
    staff = is_staff(msg.author)
    if slur:
        n, p = (None, None) if staff else await warn(msg, True)
        await log(msg, "Slur removed", n, p)
        return True
    clean = SW.sub(lambda m: mask(m.group(0)), text)
    try:
        hook = await webhook(msg.channel)
        kw = dict(content=clean[:2000], username=msg.author.display_name[:80], avatar_url=msg.author.display_avatar.url,
                  allowed_mentions=discord.AllowedMentions.none(), files=[await a.to_file() for a in msg.attachments[:5]])
        if isinstance(msg.channel, discord.Thread):
            kw["thread"] = msg.channel
        await hook.send(**kw)
    except discord.HTTPException as ex:
        print("chat filter repost:", ex)
    n, p = (None, None) if staff else await warn(msg, False)
    await log(msg, "Swearing censored", n, p)
    return True


def fill(text):
    ch = lambda k: f"<#{CFG[k]}>" if CFG.get(k) else "#" + k
    return text.replace("{rules}", ch("rules")).replace("{tickets}", ch("tickets")).replace("{ranking}", ch("ranking"))


async def auto_reply(msg):
    if store.get("chat_replies_on") is False:
        return
    text = (msg.content or "").strip()
    if not text or len(text) > 300:
        return
    replies = DEFAULT_REPLIES + [(r["name"], r["body"].split("\n", 1)[0], r["body"].split("\n", 1)[1])
                                 for r in store.q("SELECT name, body FROM tags WHERE name LIKE 'auto:%'")]
    for key, pattern, answer in replies:
        try:
            hit = re.search(pattern, text, re.I)
        except re.error:
            hit = pattern.lower() in text.lower()
        if hit and cool(key, msg.channel.id, 90) and cool(key, msg.author.id, 600):
            e = discord.Embed(color=RED, description=fill(answer))
            await msg.reply(embed=e, mention_author=False)
            return
    joined = getattr(msg.author, "joined_at", None)
    if re.search(GREETING, text, re.I) and joined and (discord.utils.utcnow() - joined).days < 7 \
            and cool("hi", msg.author.id, 86400) and cool("hi", msg.channel.id, 30):
        await msg.reply(f"Hey {msg.author.mention}, welcome to CMCPVP! 👋 Grab the IP by asking \"what's the ip\", "
                        f"or check {fill('{rules}')} first.", mention_author=False,
                        allowed_mentions=discord.AllowedMentions.none())


async def on_message(msg):
    if msg.author.bot or not msg.guild or msg.webhook_id or skip(msg.channel):
        return
    if await filter_message(msg):
        return
    await auto_reply(msg)


# ---------------------------------------------------------------- commands
chat = app_commands.Group(name="chat", description="Chat filter and auto-replies",
                          default_permissions=discord.Permissions(manage_messages=True))


@chat.command(name="settings", description="Turn the filter / auto-replies on or off and pick how words are hidden")
@app_commands.choices(mask=[app_commands.Choice(name="f*** (first letter and stars)", value="stars"),
                            app_commands.Choice(name="🤬", value="emoji"), app_commands.Choice(name="[censored]", value="tag")])
async def c_settings(inter: discord.Interaction, filter_on: bool = None, replies_on: bool = None,
                     mask: app_commands.Choice[str] = None):
    if filter_on is not None:
        store.put("chat_filter_on", filter_on)
    if replies_on is not None:
        store.put("chat_replies_on", replies_on)
    if mask:
        store.put("chat_mask", mask.value)
    await inter.response.send_message(
        f"Filter: **{'on' if store.get('chat_filter_on') is not False else 'off'}** · "
        f"Auto-replies: **{'on' if store.get('chat_replies_on') is not False else 'off'}** · "
        f"Hidden as: **{store.get('chat_mask') or 'stars'}**", ephemeral=True)


@chat.command(name="word", description="Add or remove an extra word for the filter")
@app_commands.choices(action=[app_commands.Choice(name=x, value=x) for x in ("add", "remove", "list")])
async def c_word(inter: discord.Interaction, action: app_commands.Choice[str], word: str = None):
    global SW, SL
    words = list(store.get("chat_words") or [])
    if action.value == "add" and word:
        words.append(word.lower().strip())
    elif action.value == "remove" and word:
        words = [w for w in words if w != word.lower().strip()]
    store.put("chat_words", sorted(set(words)))
    SW, SL = compile_words()
    await inter.response.send_message("Extra words: " + (", ".join(f"||{w}||" for w in store.get("chat_words")) or "none")
                                      + "\n-# The built-in list already covers common swears and their spellings.", ephemeral=True)


@chat.command(name="reply", description="Your own auto-replies: when a message matches, the bot answers")
@app_commands.choices(action=[app_commands.Choice(name=x, value=x) for x in ("add", "remove", "list")])
@app_commands.describe(trigger="Words that trigger it, e.g. store or 'how to rank up'", answer="What the bot says")
async def c_reply(inter: discord.Interaction, action: app_commands.Choice[str], trigger: str = None, answer: str = None):
    if action.value == "add" and trigger and answer:
        name = "auto:" + re.sub(r"[^a-z0-9]+", "-", trigger.lower())[:24]
        store.run("INSERT OR REPLACE INTO tags VALUES(?,?,?)", name, r"\b" + re.escape(trigger.lower()) + r"\b" + "\n" +
                  answer.replace("\\n", "\n"), inter.user.id)
    elif action.value == "remove" and trigger:
        store.run("DELETE FROM tags WHERE name=?", "auto:" + re.sub(r"[^a-z0-9]+", "-", trigger.lower())[:24])
    rows = store.q("SELECT name FROM tags WHERE name LIKE 'auto:%'")
    await inter.response.send_message("Built in: ip, version, rules, tier, hi (new members).\nYours: "
                                      + (", ".join(f"`{r['name'][5:]}`" for r in rows) or "none"), ephemeral=True)


@chat.command(name="warnings", description="See or clear someone's warnings")
async def c_warnings(inter: discord.Interaction, member: discord.Member, clear: bool = False):
    if clear:
        store.run("DELETE FROM events WHERE kind='warn' AND user_id=?", member.id)
    day = store.one("SELECT COUNT(*) c FROM events WHERE kind='warn' AND user_id=? AND at>?", member.id, store.now() - 86400)["c"]
    total = store.one("SELECT COUNT(*) c FROM events WHERE kind='warn' AND user_id=?", member.id)["c"]
    await inter.response.send_message(f"{member.mention}: **{day}** warnings in 24h, **{total}** total.", ephemeral=True,
                                      allowed_mentions=discord.AllowedMentions.none())


def setup(bot, tree, cfg):
    global client
    client = bot
    CFG.update(cfg)
    tree.add_command(chat)
