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

API = "https://discord.com/api/v10"
GUILD = "1574852051366707240"
CHANNELS = {
    "tier-results": "1574861397987434596",
    "staff-logs": None,  # looked up by name
}

# Best (index 0) to worst. LT6 exists as a role only.
TIERS = ["HT1", "LT1", "HT2", "LT2", "HT3", "LT3", "HT4", "LT4", "HT5", "LT5", "LT6"]
# Kept separate: the MT roles exist in Discord but the plugin ladder is LT5-HT1.
ALL_TIER_ROLES = TIERS + ["MT1", "MT2", "MT3", "MT4", "MT5"]

KIT_EMOJI = {
    "sword": "<:cm_swords:1574862431531049030>",
    "axe": "<:cm_axe:1574862469178851468>",
    "mace": "<:cm_hammer:1574862474807738409>",
    "crystal": "<:cm_crystal:1574862553811652648>",
    "uhc": "<:cm_bow:1574862464275841024>",
    "pot": "<:cm_gem:1574862461817987092>",
    "nethpot": "<:cm_fire:1574862456902254738>",
    "sumo": "<:cm_shield:1574862437151416433>",
}
E = {
    "up": "<:cm_rocket:1574862571880714399>",
    "down": "<:cm_red:1574862509943427163>",
    "same": "<:cm_yellow:1574862516629012600>",
    "new": "<:cm_sparkles:1574862528138182817>",
    "trophy": "<:cm_trophy:1574862439907070032>",
    "crown": "<:cm_crown:1574862454461169744>",
}
# Colour by tier group: 1 gold, 2 silver, 3 bronze, 4 blue, 5+ grey.
GROUP_COLOR = {"1": 0xF5C542, "2": 0xC0C7D1, "3": 0xCD7F32, "4": 0x4F8DF5, "5": 0x8A8F98, "6": 0x6B6F76}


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

    kit_e = KIT_EMOJI.get(a.kit.lower(), E["trophy"])
    crown = f" {E['crown']}" if new == "HT1" else ""
    who = f"<@{a.discord}>" if a.discord else f"**{a.player}**"
    move = f"`{old}` → **`{new}`**" if old else f"**`{new}`**"

    if kind == "up":
        line = f"{who} has been **promoted to {new}** in {a.kit}!{crown}"
    elif kind == "down":
        line = f"{who} has been moved to **{new}** in {a.kit}."
    elif kind == "same":
        line = f"{who} kept **{new}** in {a.kit}."
    else:
        line = f"{who} earned **{new}** in {a.kit} on their first test!{crown}"

    fields = [
        {"name": "Player", "value": f"`{a.player}`", "inline": True},
        {"name": "Kit", "value": f"{kit_e} {a.kit}", "inline": True},
        {"name": "Region", "value": a.region or "—", "inline": True},
        {"name": "Tier", "value": move, "inline": True},
        {"name": "Tester", "value": f"<@{a.tester_id}>" if a.tester_id else a.tester, "inline": True},
    ]
    if a.score:
        fields.append({"name": "Score", "value": a.score, "inline": True})

    embed = {
        "title": f"{E[kind]}  {verb} — {new}",
        "description": line,
        "color": GROUP_COLOR.get(new[-1], 0x8A8F98),
        "fields": fields,
        "thumbnail": {"url": f"https://mc-heads.net/avatar/{a.player}/128"},
        "footer": {"text": "CMCPVP • Official Tier Test"},
    }
    if a.preview:
        embed["title"] = "[PREVIEW] " + embed["title"]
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
