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

from discord_api import call, call_files

HERE = pathlib.Path(__file__).parent
EMO = json.loads((HERE / "emoji_ids.json").read_text())
RED, WHITE = 0xE3172B, 0xF4F4F5
ICON = "https://cdn.discordapp.com/icons/1574852051366707240/5c6bfc12a42f832548570bd1d18a027d.png?size=128"
FOOTER = {"text": "CMCPVP · Cracked Minecraft PvP", "icon_url": ICON}


def e(name):
    return f"<:cm_{name}:{EMO['cm_' + name]}>"


def r(role_id):
    return f"<@&{role_id}>"


def lines(*role_ids):
    return "\n".join(r(x) for x in role_ids)


def c(chan_id):
    return f"<#{chan_id}>"


def embed(label, title, desc=None, color=RED, fields=None, footer=True, foot_text=None):
    em = {"author": {"name": label, "icon_url": ICON}, "title": title, "color": color}
    if desc:
        em["description"] = desc
    if fields:
        em["fields"] = [{"name": n, "value": v, "inline": i} for n, v, i in fields]
    if footer:
        em["footer"] = {"text": foot_text, "icon_url": ICON} if foot_text else FOOTER
    return em


CH = dict(media="1574852051861512295", rules="1574861378504892518", faq="1574861387392483528",
          roles="1574861388546048142", commands="1574861395432968274",
          duel="1574861400306618428", community="1574861405050372226", boosts="1576572091069636750",
          tickets="1574861403532034048", testlogs="1579588954855047198", ranking="1574861385798778882",
          bugs="1574861477284937748", ideas="1574861476273979472", results="1574861397987434596",
          updates="1574861380106850364", management="1579616498815860899",
          partnerships="1579795658838376491", collabs="1579795661782519858")

dot = e("dot")
LOGO_POSTS = {"rules", "roles", "tickets", "faq"}  # only these show the big logo

POSTS = {
"rules": (CH["rules"], "1574861571656650764", [embed(
    "RULES", f"{e('rules')} Server rules",
    "Warning, mute or ban depending on how bad it is.\nStaff have the final say.",
    fields=[
        ("1 · Be respectful", "No harassment, slurs, hate speech or threats.\nBanter is fine. Bullying is not.", False),
        ("2 · No cheating", f"No hacked clients, macros, auto-clickers or x-ray.\nUsing bugs counts too. Report them in {c(CH['bugs'])}.", False),
        ("3 · No boosting or alts", "No throwing matches, win-trading or alt accounts.", False),
        ("4 · No spam or ads", "No spam, mass pings or invites to other servers.", False),
        ("5 · Keep it clean", "No NSFW, gore or shocking content.", False),
        ("6 · Right channel", f"Clips {c(CH['media'])}\nHelp {c(CH['community'])}\nIdeas {c(CH['ideas'])}", False),
        ("7 · No ban evasion", "A new account after a ban or mute is a permanent ban.", False),
        ("8 · English in public", "So everyone, staff included, can follow.", False),
    ], foot_text="CMCPVP · Rules updated Dec 8, 2026")]),

"faq": (CH["faq"], "1574861574764626061", [embed(
    "FAQ", f"{e('question')} Frequently asked", color=WHITE,
    fields=[
        ("What is CMCPVP?", "Competitive Minecraft PvP practice.\nRanked duels, tiers, FFA, parties and bots.", False),
        ("Premium account needed?", "No. Cracked accounts can join.", False),
        ("Which version?", "Any version.\nThe server supports every client.", False),
        ("How do I get a tier?", f"Run `/tiertest` in game.\nEverything about tiers is in {c(CH['ranking'])}.", False),
        ("I found a bug", f"Post it in {c(CH['bugs'])}: what happened and how to repeat it.", False),
        ("I need staff", f"Open a ticket in {c(CH['tickets'])}.", False),
        ("Banned unfairly?", "Open a ticket and explain.\nDon't DM staff.", False),
    ], foot_text="CMCPVP · Not affiliated with Mojang AB")]),

"roles": (CH["roles"], "1574865754464059496", [
    embed("ROLES", f"{e('crown')} Staff", color=RED, footer=False, fields=[
        ("Run the server", lines("1574861249550884904", "1574865150819827753"), True),
        ("Management", lines("1574865151948103751", "1574865153453858838", "1574861250532483145"), True),
        ("Plugin & website", lines("1574865159434797137"), True),
        ("Moderation", lines("1574865160982765700", "1574861257943814256", "1574865164212244572"), True),
        ("Help & tickets", lines("1574861261622214776", "1574865166632230992"), True),
        ("Tier Tests", lines("1574865168834367502", "1574861262758744124"), True),
        ("Events", lines("1574865171854270465"), True),
        ("Creators", lines("1574865173724930129"), True),
        ("Builds", lines("1574865177336090806"), True),
    ]),
    embed("ROLES", f"{e('star')} Special", color=WHITE, footer=False, fields=[
        ("Partners", lines("1574865194465628290"), True),
        ("Creators", lines("1574865201226981488", "1574865203726782574", "1574865205341716530", "1574861264902160537"), True),
        ("Supporters", lines("1574865212308455464", "1574865213394518056", "1574865214707335330", "1574865215994994899"), True),
        ("Recognition", lines("1574865217207275590", "1574865218251530342", "1574865231157403650"), True),
    ]),
    embed("ROLES", f"{e('trophy')} Tiers", color=RED, footer=False,
        desc=f"Your highest tier across all kits, from official Tier Tests.\nResults post in {c(CH['results'])}.", fields=[
        ("Tier 1", lines("1574865233015603352", "1574865234609574010", "1574865236719309051"), True),
        ("Tier 2", lines("1574865237830541323", "1574865238577381520", "1574865240150245466"), True),
        ("Tier 3", lines("1574865242306121869", "1574865243992227932", "1574865244659130450"), True),
        ("Tier 4", lines("1574865245959102586", "1574865247473508413", "1574865248681332918"), True),
        ("Tier 5", lines("1574865249834770455", "1574865251403436052", "1574865252519116837"), True),
    ]),
    embed("ROLES", f"{e('community')} Pick your own", color=WHITE,
        desc="Choose these in **Channels & Roles** at the top of the channel list.", fields=[
        ("Kits", "\n".join(f"{e(k)} {r(x)}" for k, x in [("sword", "1574865257195765841"), ("axe", "1574865258101608458"), ("mace", "1574865260500750428"), ("crystal", "1574865262124081333"), ("uhc", "1574865270709686293"), ("pot", "1574865272060379230"), ("nethpot", "1574865273809276958"), ("sumo", "1574865274954457145")]), True),
        ("Region", "\n".join(f"{e(k)} {r(x)}" for k, x in [("eu", "1574865276871381092"), ("na", "1574865278473347094"), ("sa", "1574865280281092127"), ("as", "1574865281807810620"), ("oc", "1574865282986549395"), ("me", "1574865284035248249"), ("af", "1574865285507190934")]), True),
        ("Pings", "\n".join(f"{e(k)} {r(x)}" for k, x in [("bell", "1574861268408475708"), ("star", "1574861269285212181"), ("bundle", "1574865290477576276"), ("rules", "1574865294642520145"), ("ticket", "1574865296626425920")]), True),
    ]),
]),

"commands": (CH["commands"], "1574865732632715276", [embed(
    "COMMANDS", f"{e('commands')} In-game commands", color=WHITE, fields=[
        ("Fight", "`/duel <player>` challenge\n`/queue` ranked or unranked\n`/ffa` free-for-all\n`/rematch` play again", True),
        ("Tiers", "`/tiertest` get tested\n`/rankup` your next test\n`/challenge` Tier Challenges\n`/stats` your ranks", True),
        ("Friends", "`/party` play together\n`/spectate <player>` watch", True),
        ("Setup", "`/kiteditor` your layouts\n`/settings` preferences\n`/links` our links", True),
    ])]),

"duel": (CH["duel"], "1574865729206091807", [embed(
    "FIND A DUEL", f"{e('sword')} Find a duel", color=WHITE, fields=[
        ("Post", "In-game name\nKit\nTier\nRegion", True),
        ("Then", "`/duel <player>` in game", True),
        ("Limit", "One post per minute", True),
    ])]),

"community": (CH["community"], "1574865741235364002", [embed(
    "SUPPORT", f"{e('community')} Community support", color=WHITE, fields=[
        ("Ask here", "Server, kits and PvP questions.\nAnyone can answer.", False),
        ("Open a ticket instead", f"Account problems, bans or reports.\n{c(CH['tickets'])}", False),
    ])]),

"media": (CH["media"], "1574865736336277697", [embed(
    "MEDIA", f"{e('media')} Media", color=WHITE, fields=[
        ("Post", "Clips, montages, screenshots, videos.\nCredit others if it isn't yours.", False),
        ("Creators", f"Make videos or streams?\nOpen a ticket in {c(CH['tickets'])} for {r('1574865201226981488')}.", False),
    ])]),

"boosts": (CH["boosts"], "1576572094685384817", [embed(
    "BOOSTS", f"{e('heart')} Boost CMCPVP",
    "Every boost unlocks more for everyone. New boosts are announced here.",
    fields=[
        ("Unlocks", f"{dot} Emoji and sticker slots\n{dot} Voice quality and uploads\n{dot} Role icons, banner, invite link", False),
        ("You get", "The **Server Booster** role", False),
    ])]),

"testlogs": (CH["testlogs"], "1579589091517800560", [embed(
    "TIER TEST", f"{e('rules')} How to log a Tier Test",
    "After `/testqueue result` in game, post one line here:\n```\nplayer | kit | region | old -> new | score | @player\n```",
    fields=[
        ("Examples", "```\nSteve | Sword | EU | LT3 -> HT2 | 3-1 | @Steve\nSteve | Mace | NA | HT4\nSteve | Pot | EU | HT3 -> keep | 2-3\n```", False),
        ("Kits", "Sword · Axe · Mace · Crystal\nUHC · Pot · NethPot · Sumo", True),
        ("Regions", "EU · NA · SA · AS\nOC · ME · AF", True),
        ("Result", f"{e('yes')} posted to {c(CH['results'])}\n{e('no')} not posted, the bot says why", False),
        ("Tips", "No old tier = first test\n`keep` = stayed the same\n@player = ping + tier role", False),
    ])]),

"ranking": (CH["ranking"], "1579623671797121135", [embed(
    "RANKING", f"{e('trophy')} How ranking works",
    "Every kit has its own tier.\nYour best tier shows in tab, on your nametag and as your Discord role.",
    fields=[
        ("The ladder", "**Tier 1**  `HT1` `MT1` `LT1`\n**Tier 2**  `HT2` `MT2` `LT2`\n**Tier 3**  `HT3` `MT3` `LT3`\n**Tier 4**  `HT4` `MT4` `LT4`\n**Tier 5**  `HT5` `MT5` `LT5`\nHigh, then Mid, then Low. HT1 is the top.", False),
        ("1 · Placement", "Play ranked in a kit.\nFinish your placement matches\nto get your first tier.", False),
        ("2 · Climb", "Win ranked matches to earn rank points.\nReach the next tier and `/rankup` unlocks a\nTier Test Challenge.", False),
        ("3 · Challenge", "You face a player who already has that tier.\nBeat them and the tier is yours.", False),
        ("Official Tier Tests", f"`/tiertest` puts you in the waitlist.\nA Tier Tester duels you and sets your tier.\nResults post in {c(CH['results'])}.", False),
        ("Retest cooldown", "After a test you wait before testing\nthe same kit again.", False),
        ("Tier Defense", "High tiers lose points when you stop\nplaying ranked in that kit.\nYou only drop a tier by losing a Tier Defense.", False),
    ])]),

"updates": (CH["updates"], "1579623673189507196", [embed(
    "UPDATES", f"{e('bell')} Server updates", color=WHITE,
    desc=f"Every new version of the server is posted here.\nGet pinged with {r('1574861268408475708')}.",
    fields=[
        ("Each update shows", f"{dot} What's new\n{dot} What changed\n{dot} What got fixed", False),
        ("Found a bug?", f"Report it in {c(CH['bugs'])}.", False),
    ])]),

"results": (CH["results"], "1579623675311816915", [embed(
    "TIER RESULTS", f"{e('crown')} Tier results",
    "Every official Tier Test is posted here.",
    fields=[
        ("Reading a result", f"{e('up')} Promoted\n{e('star')} First tier\n{e('keep')} Kept their tier\n{e('down')} Moved down", True),
        ("Get tested", "`/tiertest` in game", True),
    ])]),

"management": (CH["management"], "1579623708316934215", [embed(
    "MANAGEMENT", f"{e('crown')} Management", color=WHITE,
    desc="Private. Only the top staff can see this channel.",
    fields=[
        ("Who", lines("1574861249550884904", "1574865150819827753", "1574865151948103751", "1574865153453858838", "1574861250532483145"), True),
        ("For", f"{dot} Staff changes\n{dot} Partnerships\n{dot} Big decisions", True),
    ], footer=False)]),

"partnerships": (CH["partnerships"], "1579795805353676851", [embed(
    "PARTNERSHIPS", f"{e('link')} Partner with CMCPVP",
    "Our partner servers and creators are posted here.",
    fields=[
        ("How", f"Open a ticket in {c(CH['tickets'])}\nand pick **Partnership**.", True),
        ("Deal", "We post your ad.\nYou post ours.", True),
        ("We look for", f"{dot} Minecraft or PvP communities\n{dot} Active members\n{dot} Follows Discord's rules", False),
        ("Partners get", f"{r('1574865194465628290')}", False),
    ])]),

"collabs": (CH["collabs"], "1579795808381960384", [embed(
    "COLLABS", f"{e('media')} Collabs", color=WHITE,
    desc="Looking for someone to make content with?\nPost here. One post every 6 hours.",
    fields=[
        ("Post", "Who you are\nYour channel or platform\nWhat you want to make", True),
        ("Then", "Talk in DMs\nor open a ticket", True),
    ])]),

"tickets": (CH["tickets"], "1579595836508348417", [embed(
    "SUPPORT", f"{e('ticket')} Support",
    "Pick what you need. A private thread opens with staff. One ticket at a time.",
    fields=[("What for", f"{dot} **General help** — questions, ranks, kits, creator role\n"
                         f"{dot} **Report a player** — cheating, abuse, bugs used to win\n"
                         f"{dot} **Appeal** — bans and mutes\n"
                         f"{dot} **Partnership** — servers and creators\n"
                         f"{dot} **Staff application** — opens at 100 members", False)])]),
}


def main(argv):
    dry = "--dry-run" in argv
    names = [a for a in argv if not a.startswith("--")] or list(POSTS)
    for n in names:
        chan, msg, embeds = POSTS[n]
        banner = HERE / "designs" / "logo-banner.png"  # the logo as-is, inside the post
        embeds = [dict(x) for x in embeds]
        files = {}
        if n in LOGO_POSTS:
            embeds[-1]["image"] = {"url": "attachment://cmcpvp.png"}
            files = {"cmcpvp.png": banner.read_bytes()}
        body = {"content": "", "embeds": embeds, "allowed_mentions": {"parse": []},
                # empty list removes the logo file from posts that used to have it
                "attachments": [{"id": i, "filename": f} for i, f in enumerate(files)]}
        if dry:
            print(n, json.dumps(body, ensure_ascii=False)[:400])
            continue
        send = (lambda m, path: call_files(m, path, body, files)) if files else (lambda m, path: call(m, path, body))
        if msg:
            send("PATCH", f"/channels/{chan}/messages/{msg}")
            print(f"{n}: edited")
        else:
            m = send("POST", f"/channels/{chan}/messages")
            print(f"{n}: POSTED new message {m['id']} — put it in POSTS")


if __name__ == "__main__":
    main(sys.argv[1:])
