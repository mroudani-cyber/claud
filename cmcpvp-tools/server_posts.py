#!/usr/bin/env python3
"""Every CMCPVP info post in one place, in the black / red / white style.

    python3 server_posts.py            # edit all posts in place
    python3 server_posts.py rules faq  # only these
    python3 server_posts.py --dry-run  # print JSON, change nothing

A post with msg=None is created (once) and its new id is printed: put it
back in this file so later runs edit instead of posting again.
"""
import json
import pathlib
import sys

from discord_api import call

HERE = pathlib.Path(__file__).parent
EMO = json.loads((HERE / "emoji_ids.json").read_text())
RED, WHITE = 0xE3172B, 0xF4F4F5
ICON = "https://cdn.discordapp.com/icons/1574852051366707240/5c6bfc12a42f832548570bd1d18a027d.png?size=128"
FOOTER = {"text": "CMCPVP · Cracked Minecraft PvP", "icon_url": ICON}


def e(name):
    return f"<:cm_{name}:{EMO['cm_' + name]}>"


def r(role_id):
    return f"<@&{role_id}>"


def c(chan_id):
    return f"<#{chan_id}>"


def embed(label, title, desc=None, color=RED, fields=None, footer=True):
    em = {"author": {"name": label, "icon_url": ICON}, "title": title, "color": color}
    if desc:
        em["description"] = desc
    if fields:
        em["fields"] = [{"name": n, "value": v, "inline": i} for n, v, i in fields]
    if footer:
        em["footer"] = FOOTER
    return em


CH = dict(media="1574852051861512295", rules="1574861378504892518", faq="1574861387392483528",
          roles="1574861388546048142", commands="1574861395432968274", tournaments="1574861399203516536",
          duel="1574861400306618428", community="1574861405050372226", boosts="1576572091069636750",
          tickets="1574861403532034048", testlogs="1579588954855047198", ranking="1574861385798778882",
          bugs="1574861477284937748", ideas="1574861476273979472", results="1574861397987434596")

dot = e("dot")

POSTS = {
"rules": (CH["rules"], "1574861571656650764", [embed(
    "RULES", f"{e('rules')} Server rules",
    "Breaking a rule gets you a warning, a mute or a ban, depending on how bad it is. Staff have the final say.",
    fields=[
        ("1 · Be respectful", "No harassment, slurs, hate speech or threats. Banter is fine; bullying is not.", False),
        ("2 · No cheating", f"No hacked clients, macros, auto-clickers, x-ray or anything that gives you an unfair edge. Exploiting bugs counts too: report them in {c(CH['bugs'])}.", False),
        ("3 · No boosting or alts", "Don't throw matches, win-trade or use alt accounts to change your tier or Elo.", False),
        ("4 · No spam or advertising", "No message spam, mass pings or invites to other servers.", False),
        ("5 · Keep it clean", "No NSFW, gore or shocking content anywhere.", False),
        ("6 · Use the right channels", f"Clips in {c(CH['media'])}, help in {c(CH['community'])}, ideas in {c(CH['ideas'])}.", False),
        ("7 · Don't evade punishments", "Coming back on another account after a ban or mute means a permanent ban.", False),
        ("8 · English in public channels", "So everyone, staff included, can follow the chat.", False),
    ])]),

"faq": (CH["faq"], "1574861574764626061", [embed(
    "FAQ", f"{e('question')} Frequently asked", color=WHITE,
    fields=[
        ("What is CMCPVP?", "A competitive Minecraft PvP practice server: ranked and unranked duels, tiers for every kit, FFA, parties, bots and tournaments.", False),
        ("Do I need a premium account?", "No. Cracked accounts can join.", False),
        ("What version do I use?", "`1.21.11`", False),
        ("How do I get a tier?", f"Everything about tiers, Tier Tests and Tier Defense is in {c(CH['ranking'])}.", False),
        ("I found a bug", f"Post it in {c(CH['bugs'])} with what happened and how to make it happen again.", False),
        ("I need staff", f"Open a ticket in {c(CH['tickets'])}.", False),
        ("I got banned unfairly", "Open a ticket and explain. Please don't DM staff.", False),
    ])]),

"roles": (CH["roles"], "1574865754464059496", [
    embed("ROLES", f"{e('crown')} Staff", "\n".join([
        f"{r('1574861249550884904')} · {r('1574865150819827753')} run the server",
        f"{r('1574865151948103751')} manages the server and staff",
        f"{r('1574865153453858838')} · {r('1574861250532483145')} run day-to-day",
        f"{r('1574865159434797137')} builds the plugin and website",
        f"{r('1574865160982765700')} · {r('1574861257943814256')} · {r('1574865164212244572')} keep things fair",
        f"{r('1574861261622214776')} · {r('1574865166632230992')} answer questions and tickets",
        f"{r('1574865168834367502')} · {r('1574861262758744124')} run official Tier Tests",
        f"{r('1574865171854270465')} hosts tournaments and events",
        f"{r('1574865173724930129')} handles creators",
        f"{r('1574865177336090806')} builds lobbies and arenas"]), footer=False),
    embed("ROLES", f"{e('star')} Special", "\n".join([
        f"{r('1574865194465628290')} partnered servers and creators",
        f"{r('1574865195916861470')} season champions · {r('1574865199020638319')} tournament winners",
        f"{r('1574865201226981488')} · {r('1574865203726782574')} · {r('1574865205341716530')} · {r('1574861264902160537')} creators",
        f"{r('1574865212308455464')} · {r('1574865213394518056')} · {r('1574865214707335330')} · {r('1574865215994994899')} supporters",
        f"{r('1574865217207275590')} joined early · {r('1574865218251530342')} tested new features · {r('1574865231157403650')} found important bugs"]),
        color=WHITE, footer=False),
    embed("ROLES", f"{e('trophy')} Tiers", "\n".join([
        " ".join(r(x) for x in ["1574865233015603352", "1574865234609574010", "1574865236719309051"]),
        " ".join(r(x) for x in ["1574865237830541323", "1574865238577381520", "1574865240150245466"]),
        " ".join(r(x) for x in ["1574865242306121869", "1574865243992227932", "1574865244659130450"]),
        " ".join(r(x) for x in ["1574865245959102586", "1574865247473508413", "1574865248681332918"]),
        " ".join(r(x) for x in ["1574865249834770455", "1574865251403436052", "1574865252519116837", "1574865254079402187"]),
        "", f"Your highest tier across all kits, given after official Tier Tests. Results post in {c(CH['results'])}."]),
        footer=False),
    embed("ROLES", f"{e('community')} Pick your own",
        "Choose these in **Channels & Roles** at the top of the channel list.",
        color=WHITE, fields=[
            ("Kits", " ".join(r(x) for x in ["1574865257195765841", "1574865258101608458", "1574865260500750428", "1574865262124081333", "1574865270709686293", "1574865272060379230", "1574865273809276958", "1574865274954457145"]), False),
            ("Region", " ".join(r(x) for x in ["1574865276871381092", "1574865278473347094", "1574865280281092127", "1574865281807810620", "1574865282986549395", "1574865284035248249", "1574865285507190934"]), False),
            ("Pings", " ".join(r(x) for x in ["1574861268408475708", "1574861269285212181", "1574865289634512906", "1574865290477576276", "1574865294642520145", "1574865296626425920"]), False),
        ]),
]),

"commands": (CH["commands"], "1574865732632715276", [embed(
    "COMMANDS", f"{e('commands')} In-game commands", "\n".join([
        "`/duel <player>` challenge someone",
        "`/tiertest` get your first tier",
        "`/rankup` your progress to the next Tier Test",
        "`/challenge` Tier Challenges",
        "`/party` play with friends",
        "`/event join` join a tournament",
        "`/stats` your stats",
        "`/spectate <player>` watch a match",
        "`/kiteditor` edit your kits",
        "`/links` our links"]), color=WHITE)]),

"tournaments": (CH["tournaments"], "1574865719445946409", [embed(
    "TOURNAMENTS", f"{e('trophy')} Tournaments",
    f"Tournaments are announced here. Pick **Tournaments** in onboarding, or the {r('1574865289634512906')} role, to get pinged.",
    fields=[
        ("How to join", "When one opens, run `/event join` in game, or click the Tournaments NPC in the lobby.", False),
        ("Where matches are played", f"{dot} **Road to the Colosseum** — every round in its own arena, revealed when the round starts\n"
                                     f"{dot} **Champion's Choice** — the higher-ranked player picks the arena\n"
                                     f"{dot} **Arena Roulette** — a slot machine picks it\n"
                                     "The **final** is in the Champions Colosseum.", False),
        ("Winners", f"Winners get {r('1574865199020638319')}. Season champions get {r('1574865195916861470')}.", False),
    ])]),

"duel": (CH["duel"], "1574865729206091807", [embed(
    "FIND A DUEL", f"{e('sword')} Find a duel",
    "Looking for someone to fight or practise with? Post your **in-game name**, **kit**, **tier** and **region**.\n\n"
    "In game, `/duel <player>` sends a duel request. One post per minute.", color=WHITE)]),

"community": (CH["community"], "1574865741235364002", [embed(
    "SUPPORT", f"{e('community')} Community support",
    f"Ask the community anything about the server, kits or PvP. For account problems, bans or reports, open a ticket in {c(CH['tickets'])}.",
    color=WHITE)]),

"media": (CH["media"], "1574865736336277697", [embed(
    "MEDIA", f"{e('media')} Media",
    "Clips, montages, screenshots and videos from the server. Credit others if it isn't yours.\n\n"
    f"Make videos or streams? Open a ticket in {c(CH['tickets'])} to apply for {r('1574865201226981488')}.",
    color=WHITE)]),

"boosts": (CH["boosts"], "1576572094685384817", [embed(
    "BOOSTS", f"{e('heart')} Boost CMCPVP",
    "Boosting helps the server grow. Every boost unlocks more for everyone:\n\n"
    f"{dot} More emoji and sticker slots\n{dot} Better voice quality and bigger uploads\n"
    f"{dot} A custom banner and invite link at higher levels\n\n"
    "Boosters get the **Server Booster** role automatically. Every new boost is announced here.")]),

"testlogs": (CH["testlogs"], "1579589091517800560", [embed(
    "TIER TEST", f"{e('rules')} How to log a Tier Test",
    "After `/testqueue result <player> <tier|keep>` in game, log it here on **one line**:\n"
    "```\nplayer | kit | region | old -> new | score | @player\n```",
    fields=[
        ("Examples", "`Steve | Sword | EU | LT3 -> HT2 | 3-1 | @Steve`\n"
                     "`Steve | Mace | NA | HT4` — first test\n"
                     "`Steve | Pot | EU | HT3 -> keep | 2-3` — kept their tier", False),
        ("Kits", "Sword · Axe · Mace · Crystal · UHC · Pot · NethPot · Sumo", False),
        ("Regions", "EU · NA · SA · AS · OC · ME · AF", False),
        ("What happens", f"{e('yes')} posted to {c(CH['results'])}\n{e('no')} not posted — the bot replies with why. Fix it and post again.\n"
                         "Results go out **every hour**. Add @player so they get pinged and their tier role.", False),
    ])]),

"tickets": (CH["tickets"], "1579595836508348417", [embed(
    "SUPPORT", f"{e('ticket')} Support",
    "Open a **private thread** in this channel. Only you and staff can see it.",
    fields=[
        ("How", f"{dot} Click the **Threads** icon at the top of this channel\n"
                f"{dot} **Create Thread** → set it to **Private**\n"
                f"{dot} Name it like `report - Nyxfall` and explain in the first message", False),
        ("What for", f"{dot} **General help** — questions, ranks, kits\n"
                     f"{dot} **Report a player** — cheating, abuse, bugs used to win\n"
                     f"{dot} **Appeal** — bans and mutes\n"
                     f"{dot} **Partnership** — servers and creators\n"
                     f"{dot} **Creator role** — videos and streams", False),
        ("Rules", f"One ticket at a time. Don't ping staff — they see every ticket. For quick questions, use {c(CH['community'])}.", False),
    ])]),
}


def main(argv):
    dry = "--dry-run" in argv
    names = [a for a in argv if not a.startswith("--")] or list(POSTS)
    for n in names:
        chan, msg, embeds = POSTS[n]
        body = {"content": "", "embeds": embeds, "allowed_mentions": {"parse": []}}
        if dry:
            print(n, json.dumps(body, ensure_ascii=False)[:400])
            continue
        if msg:
            call("PATCH", f"/channels/{chan}/messages/{msg}", body)
            print(f"{n}: edited")
        else:
            m = call("POST", f"/channels/{chan}/messages", body)
            print(f"{n}: POSTED new message {m['id']} — put it in POSTS")


if __name__ == "__main__":
    main(sys.argv[1:])
