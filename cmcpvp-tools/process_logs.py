#!/usr/bin/env python3
"""Turn tester log lines in #tier-test-logs into #tier-results posts.

Log format (one test per message, fields split by "|"):
    <player> | <kit> | <region> | <old> -> <new> | [score] | [@player]
Examples:
    Steve | Sword | EU | LT3 -> HT2 | 3-1 | @Steve
    Steve | Mace | NA | HT4                      (first test, no old tier)
    Steve | Pot | EU | HT3 -> keep | 2-3          (kept their tier)

The tester is whoever posted the line. Only members with a tester or senior
staff role count. Each handled message gets a ✅ (posted) or ❌ (and a reply
saying why), and messages that already carry the bot's reaction are skipped,
so running this again never double-posts.
"""
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://discord.com/api/v10"
GUILD = "1574852051366707240"
LOG_CHANNEL = "1579588954855047198"
ALLOWED_ROLES = {
    "1574861262758744124",  # Tier Tester
    "1574865168834367502",  # Head Tier Tester
    "1574861249550884904",  # Owner
    "1574865150819827753",  # Co-Owner
    "1574865151948103751",  # Server Manager
    "1574865153453858838",  # Head Admin
    "1574861250532483145",  # Admin
}
KITS = ["Sword", "Axe", "Mace", "Crystal", "UHC", "Pot", "NethPot", "Sumo"]
REGIONS = {
    "eu": "Europe", "europe": "Europe", "na": "North America", "north america": "North America",
    "sa": "South America", "south america": "South America", "as": "Asia", "asia": "Asia",
    "oc": "Oceania", "oce": "Oceania", "oceania": "Oceania", "me": "Middle East",
    "middle east": "Middle East", "af": "Africa", "africa": "Africa",
}
OK, BAD = "✅", "❌"
_IDS = json.loads(Path(__file__).with_name("emoji_ids.json").read_text())
NO_E = f"<:cm_no:{_IDS['cm_no']}>"
OK_R = f"cm_yes:{_IDS['cm_yes']}"
BAD_R = f"cm_no:{_IDS['cm_no']}"
POSTER = Path(__file__).with_name("tier_result.py")


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "DiscordBot (https://cmcpvp.net, 1.0)")
    with urllib.request.urlopen(req) as r:
        raw = r.read()
        return json.loads(raw) if raw else None


def react(msg_id, emoji):
    e = urllib.parse.quote(emoji)
    call("PUT", f"/channels/{LOG_CHANNEL}/messages/{msg_id}/reactions/{e}/@me")


def reply(msg_id, text):
    call("POST", f"/channels/{LOG_CHANNEL}/messages", {
        "content": text,
        "message_reference": {"message_id": msg_id},
        "allowed_mentions": {"parse": []},
    })


def parse(content):
    parts = [p.strip() for p in content.split("|")]
    if len(parts) < 4:
        raise ValueError("need at least `player | kit | region | tier`")
    player, kit, region, tiers = parts[:4]
    rest = parts[4:]
    if not re.fullmatch(r"[A-Za-z0-9_]{2,16}", player):
        raise ValueError(f"`{player}` isn't a valid Minecraft name")
    kit_match = [k for k in KITS if k.lower() == kit.lower()]
    if not kit_match:
        raise ValueError(f"unknown kit `{kit}` (use {', '.join(KITS)})")
    region = REGIONS.get(region.lower(), region)
    m = re.fullmatch(r"(?:([A-Za-z]{2}\d)\s*(?:->|→|>|to)\s*)?([A-Za-z]{2}\d|keep)", tiers, re.I)
    if not m:
        raise ValueError(f"can't read tiers `{tiers}` (write `LT3 -> HT2`, or just `HT4`)")
    old, new = (m.group(1) or "").upper(), m.group(2).upper()
    if new == "KEEP":
        if not old:
            raise ValueError("`keep` needs the old tier, e.g. `HT3 -> keep`")
        new = old
    score, discord_id = None, None
    for r in rest:
        mention = re.fullmatch(r"<@!?(\d+)>", r)
        if mention:
            discord_id = mention.group(1)
        elif re.fullmatch(r"\d+\s*-\s*\d+", r):
            score = r.replace(" ", "")
        elif r:
            raise ValueError(f"don't know what `{r}` is (score like `3-1`, or an @mention)")
    return dict(player=player, kit=kit_match[0], region=region, old=old, new=new,
                score=score, discord=discord_id)


def main():
    bot_id = call("GET", "/users/@me")["id"]
    msgs = call("GET", f"/channels/{LOG_CHANNEL}/messages?limit=100")
    done = 0
    for msg in reversed(msgs):  # oldest first
        if msg["author"].get("bot") or msg.get("type", 0) not in (0, 19):
            continue
        if any(r.get("me") for r in msg.get("reactions", [])):
            continue
        content = msg["content"].strip()
        if "|" not in content:
            continue  # ordinary chat, not a log line
        try:
            member = call("GET", f"/guilds/{GUILD}/members/{msg['author']['id']}")
            if not ALLOWED_ROLES & set(member["roles"]):
                raise ValueError("only Tier Testers can log results")
            r = parse(content)
            cmd = [sys.executable, str(POSTER), "--player", r["player"], "--kit", r["kit"],
                   "--region", r["region"], "--new", r["new"],
                   "--tester", member.get("nick") or msg["author"].get("global_name") or msg["author"]["username"],
                   "--tester-id", msg["author"]["id"]]
            if r["old"]:
                cmd += ["--old", r["old"]]
            if r["score"]:
                cmd += ["--score", r["score"]]
            if r["discord"]:
                cmd += ["--discord", r["discord"]]
            out = subprocess.run(cmd, capture_output=True, text=True)
            if out.returncode != 0:
                raise ValueError("posting failed: " + (out.stderr.strip().splitlines() or ["unknown"])[-1][:300])
            print(out.stdout.strip())
            react(msg["id"], OK_R)
            done += 1
        except Exception as e:  # report on the message, keep going
            print(f"{msg['id']}: {e}", file=sys.stderr)
            react(msg["id"], BAD_R)
            reply(msg["id"], f"{NO_E} Not posted: {e}. Fix it and post the line again.")
    print(f"Processed {done} result(s).")


if __name__ == "__main__":
    main()
