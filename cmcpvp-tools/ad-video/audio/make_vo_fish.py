"""Voiceover for the CMCPVP ad from Fish Audio (human-sounding narrator).

    python3 audio/make_vo_fish.py

Needs a Fish Audio API key: this environment's proxy adds it to requests to api.fish.audio.
Writes public/audio/vo_*.wav and public/audio/timing.json (start of each line, in seconds).
"""
import json
import os
import pathlib
import subprocess
import urllib.request

import soundfile as sf

FPS = 30
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "audio"
OUT.mkdir(parents=True, exist_ok=True)

VOICE = os.environ.get("FISH_VOICE", "c3958f083c2d407982263c77cfa831e3")  # "Documentary": deep, calm, British
MODEL = os.environ.get("FISH_MODEL", "s2.1-pro-free")
KEY = os.environ.get("FISH_API_KEY", "proxy-injected")  # the proxy replaces this


def tts(text):
    body = json.dumps({"text": text, "reference_id": VOICE, "format": "wav", "normalize": True}).encode()
    req = urllib.request.Request("https://api.fish.audio/v1/tts", data=body, method="POST")
    req.add_header("Authorization", f"Bearer {KEY}")
    req.add_header("Content-Type", "application/json")
    req.add_header("model", MODEL)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


# scene starts in seconds (must match SCENES in src/Composition.tsx)
lens = [135, 195, 270, 300, 240, 240, 240]
S = [sum(lens[:i]) / FPS for i in range(len(lens))]
KIT_STOP = lambda i: (26 + 25 * i - 5) / FPS  # when kit i turns to the front

lines = [
    # (id, text, start)  start < 0 means "end at -start"
    ("open", "This is C-M-C P-V-P.", S[0] + 0.9),
    ("ver1", "From one point eight... to one point twenty-one.", S[1] + 0.25),
    ("ver2", "One server. Every version. Cracked, or premium.", S[1] + 2.95),
    ("kits", "Eight kits.", S[2] + 0.35),
    *[(f"kit{i}", name, S[2] + KIT_STOP(i) + 0.55) for i, name in enumerate(
        ["Sword.", "Axe.", "Mace.", "Crystal.", "UHC.", "Pot.", "Neth pot.", "Sumo."])],
    ("fight", "Pick your fight.", S[2] + 7.9),
    ("tier1", "Queue ranked. Climb the ladder.", S[3] + 0.15),
    ("tier2", "Earn your tier in official tier tests... from L-T five, all the way to H-T one.", -(S[3] + 8.3)),
    ("modes", "F-F-A, with no queue. Parties with your friends. Practice bots, and a full kit editor.", S[4] + 0.4),
    ("web1", "Track every tier, live, on our website.", S[5] + 0.3),
    ("web2", "Grab the free Matrex Client.", S[5] + 3.6),
    ("web3", "And join us on Discord.", S[5] + 5.85),
    ("end", "C-M-C P-V-P. Get in the queue.", S[6] + 0.7),
]

timing = []
for lid, text, start in lines:
    raw = OUT / f"raw_{lid}.wav"
    raw.write_bytes(tts(text))
    f = f"vo_{lid}.wav"
    # trim silence at both ends, light studio polish (no pitch tricks)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "highpass=f=60,equalizer=f=120:t=q:w=1:g=2,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=150:makeup=2,"
        "alimiter=limit=0.9,apad=pad_dur=0.05",
        "-ar", "44100", str(OUT / f)], check=True)
    raw.unlink()
    audio, sr = sf.read(OUT / f)
    dur = len(audio) / sr
    if start < 0:
        start = -start - dur
    timing.append({"file": f, "start": round(start, 3), "dur": round(dur, 3), "text": text})
    print(f"{lid:6} {start:6.2f}s +{dur:4.2f}s  {text}")

for a, b in zip(timing, timing[1:]):
    if a["start"] + a["dur"] > b["start"] + 0.05:
        print("OVERLAP", a["file"], b["file"], round(a["start"] + a["dur"] - b["start"], 2))
(OUT / "timing.json").write_text(json.dumps({"vo": timing}, indent=1))
