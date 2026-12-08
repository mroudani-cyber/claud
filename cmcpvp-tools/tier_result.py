#!/usr/bin/env python3
"""Post a CMCPVP tier test result to Discord and update the player's tier role.

The Discord bot token is injected by the session's network proxy, so this
script sends no Authorization header of its own.

Examples:
  tier_result.py --player Steve --kit Sword --region Europe --tester Alex \
      --old LT3 --new HT2 --discord 123456789012345678
  tier_result.py --player Steve --kit Mace --region "North America" \
      --tester Alex --new LT4                      # first tier (no old tier)
  tier_result.py ... --channel staff-logs --preview   # test post, no roles
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

API = "https://discord.com/api/v10"
GUILD = "1574852051366707240"
CHANNELS = {
    "tier-results": "1574861397987434596",
    "staff-logs": None,  # looked up by name
}

# Best (index 0) to worst. LT6 exists as a role only.
TIERS = ["HT1", "MT1", "LT1", "HT2", "MT2", "LT2", "HT3", "MT3", "LT3",
         "HT4", "MT4", "LT4", "HT5", "MT5", "LT5"]
# Kept separate: the MT roles exist in Discord but the plugin ladder is LT5-HT1.
ALL_TIER_ROLES = TIERS + ["LT6"]  # LT6 is a leftover Discord role, not a plugin tier

_IDS = json.loads((Path(__file__).with_name("emoji_ids.json")).read_text())


def _e(n):
    return f"<:cm_{n}:{_IDS['cm_' + n]}>"


KIT_EMOJI = {k: _e(k) for k in ["sword", "axe", "mace", "crystal", "uhc", "pot", "nethpot", "sumo"]}
E = {"up": _e("up"), "down": _e("down"), "same": _e("keep"), "new": _e("star"), "crown": _e("crown")}
ICON = "https://cdn.discordapp.com/icons/1574852051366707240/5c6bfc12a42f832548570bd1d18a027d.png?size=128"


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "DiscordBot (https://cmcpvp.net, 1.0)")
    with urllib.request.urlopen(req) as r:
        raw = r.read()
        return json.loads(raw) if raw else None


def norm_tier(t):
    t = (t or "").upper().strip()
    if t and t not in ALL_TIER_ROLES:
        sys.exit(f"Unknown tier {t!r}. Use one of: {', '.join(TIERS)}")
    return t or None


def rank(t):
    return TIERS.index(t) if t in TIERS else len(TIERS)


def avatar_of(user_id):
    """Profile picture URL (server avatar first, then account avatar, then Discord's default)."""
    try:
        m = call("GET", f"/guilds/{GUILD}/members/{user_id}")
        u = m["user"]
        if m.get("avatar"):
            return f"https://cdn.discordapp.com/guilds/{GUILD}/users/{u['id']}/avatars/{m['avatar']}.png?size=256"
        if u.get("avatar"):
            return f"https://cdn.discordapp.com/avatars/{u['id']}/{u['avatar']}.png?size=256"
        return f"https://cdn.discordapp.com/embed/avatars/{(int(u['id']) >> 22) % 6}.png"
    except Exception:
        return None


def build_embed(a):
    old, new = a.old, a.new
    if not old:
        kind, verb = "new", "PLACED"
    elif rank(new) < rank(old):
        kind, verb = "up", "PROMOTED"
    elif rank(new) > rank(old):
        kind, verb = "down", "DEMOTED"
    else:
        kind, verb = "same", "RETAINED"

    kit_e = KIT_EMOJI.get(a.kit.lower(), "")
    who = f"<@{a.discord}>" if a.discord else f"**{a.player}**"
    top = new == "HT1" and kind in ("up", "new")
    icon = E["crown"] if top else E[kind]

    # Short lines only: on phones the skin picture narrows the text column,
    # so anything longer than ~20 characters wraps onto a second line.
    if top:
        title = f"{icon}  HT1 · {a.kit}"
    elif kind == "up":
        title = f"{icon}  Promoted · {new}"
    elif kind == "down":
        title = f"{icon}  Moved · {new}"
    elif kind == "same":
        title = f"{icon}  Kept · {new}"
    else:
        title = f"{icon}  Placed · {new}"
    line = who

    fields = [
        {"name": "Kit", "value": f"{kit_e} {a.kit}".strip(), "inline": True},
        {"name": "Region", "value": a.region or "—", "inline": True},
        {"name": "Score", "value": a.score.replace("-", " – ") if a.score else "—", "inline": True},
        {"name": "Tester", "value": f"<@{a.tester_id}>" if a.tester_id else a.tester, "inline": True},
        {"name": "Tier", "value": f"`{old}` → `{new}`" if old else f"`{new}`", "inline": True},
    ]

    embed = {
        "author": {"name": "TIER TEST", "icon_url": ICON},
        "title": title,
        "description": line,
        "color": 0xE3172B if kind in ("up", "new") else 0xF4F4F5,
        "fields": fields,
        # Discord profile picture when the player was @mentioned, else their Minecraft skin
        "thumbnail": {"url": getattr(a, "avatar_url", None) or f"https://mc-heads.net/body/{a.player}/128"},
        "footer": {"text": "Official Tier Test", "icon_url": ICON},
    }
    if a.preview:
        embed["author"]["name"] = "TIER TEST · PREVIEW"
    return embed, kind


def update_roles(a):
    roles = {r["name"]: r["id"] for r in call("GET", f"/guilds/{GUILD}/roles")}
    member = call("GET", f"/guilds/{GUILD}/members/{a.discord}")
    have = set(member["roles"])
    # The tier role is the player's highest tier across all kits. Other kits
    # aren't tracked here, so the role only goes up automatically; lowering
    # it after a demotion needs --force-role.
    current = [n for n in ALL_TIER_ROLES if roles.get(n) in have]
    best_now = min(current, key=rank) if current else None
    if best_now and rank(a.new) >= rank(best_now) and not a.force_role:
        print(f"Role kept: {best_now} is already as high as {a.new}.")
        return
    for n in current:
        call("DELETE", f"/guilds/{GUILD}/members/{a.discord}/roles/{roles[n]}")
    call("PUT", f"/guilds/{GUILD}/members/{a.discord}/roles/{roles[a.new]}")
    print(f"Role set: {best_now or 'none'} -> {a.new}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--player", required=True, help="Minecraft name")
    p.add_argument("--kit", required=True)
    p.add_argument("--new", required=True, help="Tier earned, e.g. HT2")
    p.add_argument("--old", help="Tier before the test (omit for first test)")
    p.add_argument("--region", default="")
    p.add_argument("--tester", default="Tier Tester", help="Tester name")
    p.add_argument("--tester-id", help="Tester Discord ID (pings them)")
    p.add_argument("--discord", help="Player Discord ID (mention + role)")
    p.add_argument("--score", help="e.g. 3-1")
    p.add_argument("--channel", default="tier-results")
    p.add_argument("--preview", action="store_true", help="Mark as preview, skip roles")
    p.add_argument("--force-role", action="store_true", help="Set role even if lower than current best")
    p.add_argument("--dry-run", action="store_true", help="Print the message, post nothing")
    a = p.parse_args()
    a.new, a.old = norm_tier(a.new), norm_tier(a.old)

    a.avatar_url = avatar_of(a.discord) if a.discord else None
    embed, kind = build_embed(a)
    body = {
        "embeds": [embed],
        # Ping only the player, never @everyone or roles.
        "allowed_mentions": {"users": [a.discord] if a.discord else [], "parse": []},
    }
    if a.dry_run:
        print(json.dumps(body, indent=2, ensure_ascii=False))
        return

    chan = CHANNELS.get(a.channel)
    if not chan:
        for c in call("GET", f"/guilds/{GUILD}/channels"):
            if a.channel in c["name"]:
                chan = c["id"]
                break
    if not chan:
        sys.exit(f"No channel matching {a.channel!r}")
    msg = call("POST", f"/channels/{chan}/messages", body)
    print(f"Posted {kind} result: https://discord.com/channels/{GUILD}/{chan}/{msg['id']}")

    if a.discord and not a.preview:
        update_roles(a)


if __name__ == "__main__":
    main()
