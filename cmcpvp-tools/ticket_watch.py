"""Watch the CMCPVP ticket threads and exit as soon as one needs an answer.

A ticket needs an answer when its newest message is from a player (not staff,
not a bot) and has waited WAIT seconds with no reply. The script then prints
those tickets as JSON and exits, which wakes Claude to answer them.
Run: python3 ticket_watch.py [state_file]   (exits by itself after ~110 min)
"""
import json, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone

GUILD = "1574852051366707240"
TICKETS = "1574861403532034048"
STAFF = {  # role ids
    "1574852455441629197", "1574861249550884904", "1574861250532483145", "1574861257943814256",
    "1574861261622214776", "1574861262758744124", "1574865150819827753", "1574865151948103751",
    "1574865153453858838", "1574865159434797137", "1574865160982765700", "1574865164212244572",
    "1574865166632230992", "1574865168834367502",
}
WAIT, POLL, LIFE = 120, 20, 110 * 60
STATE = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/022543655453/scratchpad/ticket_state.json"


def api(path):
    req = urllib.request.Request("https://discord.com/api/v10" + path,
                                 headers={"Authorization": "Bot x", "User-Agent": "DiscordBot (cmcpvp, 1)"})
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(float(json.load(e).get("retry_after", 2)) + .5); continue
            raise
        except Exception:
            time.sleep(3)
    return None


roles_cache = {}
def is_staff(uid):
    if uid not in roles_cache:
        m = api(f"/guilds/{GUILD}/members/{uid}") or {}
        roles_cache[uid] = bool(STAFF & set(m.get("roles", [])))
    return roles_cache[uid]


def load():
    try:
        return json.load(open(STATE))
    except Exception:
        return {}  # thread id -> id of the last message already handled


start = time.time()
while time.time() - start < LIFE:
    handled, due = load(), []
    threads = (api(f"/guilds/{GUILD}/threads/active") or {}).get("threads", [])
    for t in threads:
        if t["parent_id"] != TICKETS or t.get("thread_metadata", {}).get("archived"):
            continue
        last = t.get("last_message_id")
        if not last or handled.get(t["id"]) == last:
            continue
        msgs = api(f"/channels/{t['id']}/messages?limit=1") or []
        if not msgs:
            continue
        m = msgs[0]
        if handled.get(t["id"]) == m["id"]:
            continue
        if m["author"].get("bot") or is_staff(m["author"]["id"]):
            handled[t["id"]] = m["id"]; json.dump(handled, open(STATE, "w")); continue
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(m["timestamp"])).total_seconds()
        if age >= WAIT:
            due.append({"thread": t["id"], "name": t["name"], "last_message": m["id"]})
    if due:
        print(json.dumps(due)); sys.exit(0)
    time.sleep(POLL)
print("[]")  # lifetime over, nothing waiting: restart me
