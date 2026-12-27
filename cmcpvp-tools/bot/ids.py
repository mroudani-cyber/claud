"""Everything that is specific to the CMCPVP Discord and servers, in one place. Roles and channels go by id, so
renaming them on Discord breaks nothing. Channels can be changed with /bot channel."""
import json
import re
from pathlib import Path

import discord

import store

HERE = Path(__file__).resolve().parent
RED, WHITE, GREY, GREEN = 0xE3172B, 0xF4F4F5, 0x2B2D31, 0x22C55E
SITE = "https://cmcpvp.netlify.app"
GOAL = 100  # members needed for tier tests

OWNER, CO_OWNER, CLIENT_OWNER, EXECUTIVE, MANAGER = (1574861249550884904, 1584582640466403429, 1579836717341614211,
                                                     1574865150819827753, 1580673335707050195)
SR_ADMIN, ADMIN, SR_MOD, MOD = 1574865153453858838, 1574861250532483145, 1574865160982765700, 1574861257943814256
SR_HELPER, HELPER, SUPPORT_TEAM = 1574865164212244572, 1574861261622214776, 1574865166632230992
HEAD_TESTER, TESTER = 1574865168834367502, 1574861262758744124
MANAGEMENT = [OWNER, CO_OWNER, CLIENT_OWNER, EXECUTIVE, MANAGER]
STAFF = MANAGEMENT + [SR_ADMIN, ADMIN, SR_MOD, MOD, SR_HELPER, HELPER, SUPPORT_TEAM]
TESTERS = [TESTER, HEAD_TESTER, OWNER, CO_OWNER, EXECUTIVE, MANAGER, SR_ADMIN, ADMIN]
MEMBER = 1574861266550399090

REGIONS = {"Europe": (1574865276871381092, "cm_eu"), "North America": (1574865278473347094, "cm_na"),
           "South America": (1574865280281092127, "cm_sa"), "Asia": (1574865281807810620, "cm_as"),
           "Oceania": (1574865282986549395, "cm_oc"), "Middle East": (1574865284035248249, "cm_me"),
           "Africa": (1574865285507190934, "cm_af")}
KITS = {"Sword": (1574865257195765841, "cm_sword"), "Axe": (1574865258101608458, "cm_axe"),
        "Mace": (1574865260500750428, "cm_mace"), "Crystal": (1574865262124081333, "cm_crystal"),
        "UHC": (1574865270709686293, "cm_uhc"), "Pot": (1574865272060379230, "cm_pot"),
        "NethPot": (1574865273809276958, "cm_nethpot"), "Sumo": (1574865274954457145, "cm_sumo")}
PINGS = {"Updates": (1574861268408475708, "cm_megaphone"), "Events": (1574861269285212181, "cm_trophy"),
         "Giveaways": (1574865290477576276, "cm_bundle"), "Polls": (1574865294642520145, "cm_question"),
         "Tier tests": (1574865296626425920, "cm_sword")}

# what: (id, names to look for if that channel is gone)
CHANNELS = {
    "welcome": (1579795657663840286, ["welcome"]), "rules": (1574861378504892518, ["rules"]),
    "announcements": (1574861376546017501, ["announcements"]), "updates": (1574861380106850364, ["updates"]),
    "general": (1574852051861512294, ["general"]), "events": (1586414811690836080, ["events"]),
    "find-a-duel": (1574861400306618428, ["findaduel"]), "ranking": (1574861385798778882, ["rankinginfo"]),
    "tickets": (1574861403532034048, ["supporttickets"]), "suggestions": (1574861476273979472, ["suggestions"]),
    "staff-logs": (1574861412969218098, ["stafflogs"]), "tier-test-logs": (1579588954855047198, ["tiertestlogs"]),
    "tier-results": (1574861397987434596, ["tierresults", "tiertestresults", "tiertestresult"]),
}


def channel(guild, what):
    """The channel for this job: the one set with /bot channel, else the usual one, else one with a fitting name."""
    if not guild:
        return None
    set_, (usual, names) = (store.get("channels") or {}).get(what), CHANNELS[what]
    ch = (set_ and guild.get_channel(set_)) or guild.get_channel(usual)
    return ch or next((c for c in guild.channels if re.sub(r"[^a-z]", "", c.name.lower()) in names), None)


def mention(guild, what):
    ch = channel(guild, what)
    return ch.mention if ch else f"#{what}"


def icon(guild):
    return guild.icon.url if guild and guild.icon else None


_EMO = json.loads((HERE.parent / "emoji_ids.json").read_text())


def emo(name):
    return discord.PartialEmoji(name=name, id=int(_EMO[name]))


def embed(text=None, title=None, color=RED, **kw):
    return discord.Embed(description=text, title=title, color=color, **kw)


def servers():
    """(name, emoji, host, port). private.json holds the addresses that must not be on GitHub."""
    out = [("Europe", "cm_eu", "cmcpvp.playwithbao.com", 18951)]
    try:
        out += [tuple(s) for s in json.loads((HERE / "private.json").read_text())["servers"]]
    except (OSError, ValueError, KeyError):
        pass
    return out


def is_open():
    return bool(store.get("open"))


NOT_OPEN = "The servers aren't open yet. We'll announce it in {ann}, turn on **Updates** pings so you don't miss it."


def not_open(guild):
    return NOT_OPEN.format(ann=mention(guild, "announcements"))


def seconds(text):
    """'10m', '2h', '1d 12h' -> seconds"""
    parts = re.findall(r"(\d+)\s*([smhdw])", (text or "").lower())
    if not parts or re.sub(r"\d+\s*[smhdw]|\s", "", text.lower()):
        raise ValueError("Write a time like `30m`, `2h` or `1d 12h`.")
    return sum(int(n) * {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}[u] for n, u in parts)


async def staff_log(guild, e, **kw):
    ch = channel(guild, "staff-logs")
    if ch:
        try:
            await ch.send(embed=e, allowed_mentions=discord.AllowedMentions.none(), **kw)
        except discord.HTTPException as ex:
            print("staff log:", ex)
