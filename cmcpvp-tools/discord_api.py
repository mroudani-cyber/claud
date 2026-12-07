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


def call_files(method, path, payload, files):
    """Send JSON plus file attachments (multipart). files: {filename: bytes}."""
    import uuid
    boundary = uuid.uuid4().hex
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="payload_json"\r\n'
             f'Content-Type: application/json\r\n\r\n{json.dumps(payload)}\r\n'.encode()]
    for i, (name, data) in enumerate(files.items()):
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="files[{i}]"; filename="{name}"\r\n'
                     f'Content-Type: image/png\r\n\r\n'.encode() + data + b"\r\n")
    body = b"".join(parts) + f"--{boundary}--\r\n".encode()
    for _ in range(6):
        req = urllib.request.Request(API + path, data=body, method=method)
        req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
        req.add_header("User-Agent", "DiscordBot (https://cmcpvp.net, 1.0)")
        try:
            with urllib.request.urlopen(req) as r:
                return json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(float(json.loads(e.read() or b"{}").get("retry_after", 2)) + 0.3)
                continue
            raise RuntimeError(f"{method} {path} -> {e.code}: {e.read()[:300]!r}")
