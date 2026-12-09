"""Voiceover for the CMCPVP ad, made locally with Kokoro (free, open weights).

    python3 audio/make_vo.py <model-dir>

Writes public/audio/vo_*.wav and public/audio/timing.json (start time of each line, in seconds).
To swap in ElevenLabs later, generate the same file names and keep timing.json.
"""
import json
import pathlib
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

FPS = 30
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "audio"
OUT.mkdir(parents=True, exist_ok=True)
model = pathlib.Path(sys.argv[1])
k = Kokoro(str(model / "kokoro-v1.0.onnx"), str(model / "voices-v1.0.bin"))
# a blend of two male voices: steadier and deeper than either alone
# deep documentary narrator: British George for the delivery, Onyx for weight
voice = k.get_voice_style("bm_george") * 0.65 + k.get_voice_style("am_onyx") * 0.35

# scene starts in seconds (must match SCENES in src/Composition.tsx)
lens = [135, 195, 270, 300, 240, 240, 240]
S = [sum(lens[:i]) / FPS for i in range(len(lens))]

KIT_STOP = lambda i: (26 + 25 * i - 5) / FPS  # when kit i turns to the front
lines = [
    # (id, text, start, speed)  start < 0 means "end at -start"
    ("open", "This is, C M C, P V P.", S[0] + 0.9, 0.9),
    ("ver1", "From one point eight, to one point twenty one.", S[1] + 0.25, 0.92),
    ("ver2", "One server. Every version. Cracked, or premium.", S[1] + 3.3, 0.95),
    ("kits", "Eight kits.", S[2] + 0.2, 0.9),
    *[(f"kit{i}", name, S[2] + KIT_STOP(i) + 0.55, 1.1) for i, name in enumerate(
        ["Sword.", "Axe.", "Mace.", "Crystal.", "U-H-C.", "Pot.", "Neth pot.", "Sumo."])],
    ("fight", "Pick your fight.", S[2] + 7.9, 0.92),
    ("tier1", "Queue ranked. Climb the ladder.", S[3] + 0.15, 0.97),
    ("tier2", "Earn your tier in official tier tests, from L T five, all the way to H T one.", -(S[3] + 8.3), 0.97),
    ("modes", "F F A, with no queue. Parties with your friends. Practice bots, and a full kit editor.", S[4] + 0.4, 0.92),
    ("web1", "Track every tier, live, on our website.", S[5] + 0.3, 0.92),
    ("web2", "Grab the free Matrex Client.", S[5] + 3.6, 0.95),
    ("web3", "And join us on Discord.", S[5] + 5.85, 0.95),
    ("end", "C M C, P V P. Get in the queue.", S[6] + 0.7, 0.85),
]

timing = []
for lid, text, start, speed in lines:
    audio, sr = k.create(text, voice=voice, speed=speed, lang="en-gb")
    audio = np.asarray(audio, dtype=np.float32)
    # trim leading/trailing silence
    nz = np.where(np.abs(audio) > 0.01)[0]
    audio = audio[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.08 * sr)]
    dur = len(audio) / sr
    if start < 0:
        start = -start - dur
    f = f"vo_{lid}.wav"
    raw = OUT / f"raw_{lid}.wav"
    sf.write(raw, audio, sr)
    import subprocess
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
        "rubberband=pitch=0.9:formant=preserved,"
        "highpass=f=70,equalizer=f=140:t=q:w=1:g=4,equalizer=f=3200:t=q:w=1.5:g=-2.5,equalizer=f=9000:t=q:w=1:g=1.5,"
        "acompressor=threshold=-20dB:ratio=3.5:attack=8:release=120:makeup=3,"
        "aecho=0.85:0.5:28|47:0.13|0.07,alimiter=limit=0.9",
        "-ar", "44100", str(OUT / f)], check=True)
    raw.unlink()
    audio, sr = sf.read(OUT / f)
    dur = len(audio) / sr
    if start < 0:
        start = -start - dur
    timing.append({"file": f, "start": round(start, 3), "dur": round(dur, 3), "text": text})
    print(f"{lid:6} {start:6.2f}s +{dur:4.2f}s  {text}")

# warn on overlaps
for a, b in zip(timing, timing[1:]):
    if a["start"] + a["dur"] > b["start"] + 0.05:
        print("OVERLAP", a["file"], b["file"], round(a["start"] + a["dur"] - b["start"], 2))
(OUT / "timing.json").write_text(json.dumps({"vo": timing}, indent=1))
