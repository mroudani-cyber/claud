"""Build website/assets/data.js from the CMCPVP Discord: every member with their
tier, kits, region and badges, plus the latest posts from the news channels.

Run it wherever the bot runs, with the bot token in DISCORD_TOKEN:
    DISCORD_TOKEN=... python website_data.py
Then re-upload the website folder (or run it on a schedule next to the site).
"""
import json, os, re, urllib.request, datetime

GUILD = "1574852051366707240"
NEWS_CHANNELS = {  # channel id -> label shown on the site
    "1574861376546017501": "Announcement",
    "1574861380106850364": "Update",
    "1574861397987434596": "Tier results",
}
TIERS = ["HT1", "MT1", "LT1", "HT2", "MT2", "LT2", "HT3", "MT3", "LT3",
         "HT4", "MT4", "LT4", "HT5", "MT5", "LT5", "LT6"]
KITS = {"Sword": "sword", "Axe": "axe", "Mace": "mace", "Crystal": "crystal",
        "UHC": "uhc", "Pot": "pot", "NethPot": "nethpot", "Sumo": "sumo"}
REGIONS = ["Europe", "North America", "South America", "Asia", "Oceania", "Middle East", "Africa"]
# the team page, highest first; the names are the Discord roles
STAFF = ["Owner", "Co Owner", "Executive", "Manager", "Senior Admin", "Admin", "Developer", "Senior Moderator",
         "Moderator", "Senior Helper", "Helper", "Support Team", "Head Tester", "Tester", "Event Manager",
         "Media Manager", "Builder"]
BADGES = STAFF + ["Partner",
          "YouTuber", "Streamer", "Content Creator", "Media", "Server Booster", "Early Supporter",
          "Beta Tester", "Legend", "MVP", "VIP"]
OUT = os.path.join(os.path.dirname(__file__), "website", "assets", "data.js")


def api(path):
    req = urllib.request.Request("https://discord.com/api/v10" + path, headers={
        "Authorization": "Bot " + os.environ.get("DISCORD_TOKEN", "x"),
        "User-Agent": "DiscordBot (cmcpvp-site, 1.0)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


ROLES = {}


def display(name):
    """Staff write their rank in their nickname ("Admin | Matrex"); the site shows the rank separately."""
    parts = [p.strip() for p in name.split("|")]
    if len(parts) > 1 and parts[-1] and any(p in STAFF for p in parts[:-1]):
        return parts[-1]
    return name


def clean(text):
    text = re.sub(r"<a?:(\w+):\d+>", "", text or "")          # custom emoji
    text = re.sub(r"<@&(\d+)>", lambda m: "@" + ROLES.get(m.group(1), "role"), text)  # role pings
    text = re.sub(r"<@!?\d+>", "", text)                      # user mentions
    text = re.sub(r"@(everyone|here)", "", text)
    text = re.sub(r"[*_`#>|]+", "", text)                      # markdown
    return re.sub(r"\s+", " ", text).strip()


def main():
    roles = {r["id"]: r["name"] for r in api(f"/guilds/{GUILD}/roles")}
    ROLES.update(roles)
    players, after = [], "0"
    while True:
        page = api(f"/guilds/{GUILD}/members?limit=1000&after={after}")
        for m in page:
            u = m["user"]
            if u.get("bot"):
                continue
            names = [roles.get(r, "") for r in m["roles"]]
            tier = next((t for t in TIERS if t in names), None)
            players.append({
                "id": u["id"],
                "name": display(m.get("nick") or u.get("global_name") or u["username"]),
                "avatar": u.get("avatar"),
                "tier": tier,
                "kits": [KITS[n] for n in KITS if n in names],
                "region": next((r for r in REGIONS if r in names), None),
                "badges": [b for b in BADGES if b in names],
                "joined": m.get("joined_at", "")[:10],
            })
        if len(page) < 1000:
            break
        after = page[-1]["user"]["id"]

    news = []
    for cid, label in NEWS_CHANNELS.items():
        for msg in api(f"/channels/{cid}/messages?limit=10"):
            lines = [clean(x) for x in (msg.get("content") or "").split("\n")]
            lines = [x for x in lines if x]
            e = (msg.get("embeds") or [{}])[0]
            if lines:   # the message text leads; its first line is the headline
                title, body = lines[0], " ".join(lines[1:])
            else:
                title, body = clean(e.get("title")), clean(e.get("description"))
            if title:
                news.append({"date": msg["timestamp"][:10], "type": label, "title": title, "body": body[:280]})
    news.sort(key=lambda n: n["date"], reverse=True)

    wanted = set(TIERS) | set(KITS) | set(REGIONS) | set(BADGES)
    role_map = {i: n for i, n in roles.items() if n in wanted}   # lets the login page read a member's roles
    data = {"updated": datetime.date.today().isoformat(), "roles": role_map, "staff": STAFF, "players": players, "news": news}
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("// Built by website_data.py from the CMCPVP Discord. Do not edit by hand.\n")
        f.write("window.CMDATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
    print(f"{len(players)} players, {len(news)} news posts -> {OUT}")


if __name__ == "__main__":
    main()
