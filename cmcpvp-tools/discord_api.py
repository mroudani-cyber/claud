"""Tiny Discord REST helper. The proxy injects the bot token."""
import json, time, urllib.request, urllib.error

API = "https://discord.com/api/v10"
GUILD = "1574852051366707240"


def call(method, path, body=None, reason=None):
    data = json.dumps(body).encode() if body is not None else None
    for _ in range(6):
        req = urllib.request.Request(API + path, data=data, method=method)
        if data is not None:
            req.add_header("Content-Type", "application/json")
        req.add_header("User-Agent", "DiscordBot (https://cmcpvp.net, 1.0)")
        if reason:
            req.add_header("X-Audit-Log-Reason", reason)
        try:
            with urllib.request.urlopen(req) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(float(json.loads(e.read() or b"{}").get("retry_after", 2)) + 0.3)
                continue
            raise RuntimeError(f"{method} {path} -> {e.code}: {e.read()[:300]!r}")
    raise RuntimeError(f"{method} {path}: rate limited")
