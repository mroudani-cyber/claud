"""Original music bed and sound effects for the CMCPVP ad (pure numpy synthesis, no samples).

    python3 audio/make_music.py

Writes public/audio/music.wav (ducked under the voice using timing.json) and public/audio/sfx.wav.
"""
import json
import pathlib
import wave

import numpy as np

SR = 44100
FPS = 30
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "audio"
LENS = [135, 195, 270, 300, 240, 240, 240]
S = [sum(LENS[:i]) / FPS for i in range(len(LENS))]
DUR = sum(LENS) / FPS
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)

BPM = 128
BEAT = 60 / BPM
BAR = BEAT * 4
GRID0 = S[1]  # the beat starts with scene 2


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def saw(f, tt, cutoff=4000, detune=(0.0,)):
    out = np.zeros_like(tt)
    for d in detune:
        ff = f * (1 + d)
        n = int(min(40, cutoff // ff))
        for k in range(1, max(1, n) + 1):
            out += np.sin(2 * np.pi * ff * k * tt) / k
    return out / len(detune)


def env(n, a, r, sr=SR):
    e = np.ones(n)
    na, nr = int(a * sr), int(r * sr)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def add(buf, at, sig, gain=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def lowpass(x, cutoff):
    """FFT brick-ish lowpass with soft knee"""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def highpass(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


# ---------------------------------------------------------------- instruments
def kick():
    n = int(0.45 * SR)
    tt = np.arange(n) / SR
    f = 45 + 110 * np.exp(-tt * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.tanh(2.2 * np.sin(ph) * np.exp(-tt * 7))


def hat(open_=False):
    n = int((0.22 if open_ else 0.06) * SR)
    x = highpass(rng.standard_normal(n), 7000)
    return x * np.exp(-np.arange(n) / SR * (14 if open_ else 60)) * 0.5


def clap():
    n = int(0.25 * SR)
    x = highpass(rng.standard_normal(n), 1200)
    e = np.exp(-np.arange(n) / SR * 22)
    for d in (0.0, 0.012, 0.024):
        e += np.roll(np.exp(-np.arange(n) / SR * 120), int(d * SR)) * 0.6
    return x * e * 0.35


def bass(m, length):
    n = int(length * SR)
    tt = np.arange(n) / SR
    f = note(m)
    s = np.sin(2 * np.pi * f * tt) + 0.35 * saw(f, tt, cutoff=600)
    return np.tanh(1.6 * s) * env(n, 0.005, 0.06)


def pluck(m, length=0.22):
    n = int(length * SR)
    tt = np.arange(n) / SR
    s = saw(note(m), tt, cutoff=5200, detune=(-0.004, 0.004))
    return s * np.exp(-tt * 13) * env(n, 0.002, 0.03)


def pad(chord, length):
    n = int(length * SR)
    tt = np.arange(n) / SR
    s = sum(saw(note(m), tt, cutoff=1800, detune=(-0.006, 0, 0.007)) for m in chord) / len(chord)
    return s * env(n, 0.35, 0.5)


# A minor: Am F C G
PROG = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [52, 55, 60]), (55, [55, 59, 62])]
ARP = [0, 7, 12, 7, 15, 12, 7, 12]

mus = np.zeros(N)
drums = np.zeros(N)

# intro: low drone + riser into the logo hit (frame 58)
hit1 = 58 / FPS
n0 = int(S[1] * SR)
tt = np.arange(n0) / SR
drone = (np.sin(2 * np.pi * note(33) * tt) + 0.4 * saw(note(45), tt, cutoff=500)) * env(n0, 0.4, 0.6) * 0.5
add(mus, 0, drone)

# pads all the way, chord per bar
bar_i = 0
tb = GRID0
while tb < DUR - 0.5:
    root, ch = PROG[bar_i % 4]
    add(mus, tb, pad(ch, BAR + 0.4), 0.22)
    bar_i += 1
    tb += BAR

# drums + bass from scene 2, breakdown before the end card, big return at end card
end_hit = S[6]
beat = 0
tb = GRID0
while tb < DUR - 2.5:
    in_break = S[6] - BAR <= tb < S[6]
    pos = beat % 4
    root = PROG[(beat // 4) % 4][0]
    if not in_break:
        add(drums, tb, kick(), 0.9)
        if pos in (1, 3) and tb >= S[2]:
            add(drums, tb, clap(), 1.0)
        if tb >= S[2]:
            add(drums, tb + BEAT / 2, hat(open_=pos == 3), 1.0)
            add(drums, tb + BEAT / 4, hat(), 0.5)
            add(drums, tb + 3 * BEAT / 4, hat(), 0.5)
        add(mus, tb + BEAT / 2, bass(root - 12, BEAT / 2 - 0.01), 0.55)
        add(mus, tb, bass(root - 12, BEAT / 2 - 0.01), 0.35)
    # arp in the tier climb and after
    if S[3] <= tb < S[6] - BAR or tb >= S[6]:
        for k in range(4):
            add(mus, tb + k * BEAT / 4, pluck(root + 12 + ARP[(beat * 4 + k) % 8]), 0.16)
    beat += 1
    tb += BEAT

# riser across the break into the end card
n = int(BAR * SR)
tt = np.arange(n) / SR
riser = highpass(rng.standard_normal(n), 900) * np.linspace(0, 1, n) ** 2 * 0.25
riser += np.sin(2 * np.pi * np.cumsum(np.linspace(200, 1400, n)) / SR) * np.linspace(0, 1, n) ** 3 * 0.12
add(mus, S[6] - BAR, riser)

mix = mus + drums

# duck under the voice
timing = json.loads((OUT / "timing.json").read_text())["vo"]
duck = np.ones(N)
for v in timing:
    a, b = int(v["start"] * SR), int((v["start"] + v["dur"]) * SR)
    duck[max(0, a - int(0.08 * SR)): b + int(0.15 * SR)] = 0.45
k = int(0.06 * SR)
duck = np.convolve(duck, np.ones(k) / k, mode="same")
mix *= duck

# fade out tail
fade = int(2.0 * SR)
mix[-fade:] *= np.linspace(1, 0, fade) ** 2

# ---------------------------------------------------------------- sfx
sfx = np.zeros(N)


def whoosh(length=0.45, up=True):
    n = int(length * SR)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    seg = n // 8
    for i in range(8):  # swept band
        c = (300 + 5000 * (i / 7)) if up else (5300 - 5000 * (i / 7))
        part = lowpass(highpass(x[i * seg:(i + 1) * seg + seg], c * 0.5), c * 1.6)[:seg]
        out[i * seg:(i + 1) * seg] = part
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return out * e * 0.5


def impact(big=1.0):
    n = int(1.6 * SR)
    tt = np.arange(n) / SR
    f = 30 + 90 * np.exp(-tt * 9)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 2.6)
    crack = highpass(rng.standard_normal(n), 2000) * np.exp(-tt * 18) * 0.5
    body = lowpass(rng.standard_normal(n), 600) * np.exp(-tt * 6) * 0.6
    return np.tanh((sub + crack + body) * 1.5 * big) * 0.8


def tick():
    n = int(0.08 * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 70) * 0.35


add(sfx, hit1, impact(1.2))
for i in range(1, len(S)):
    add(sfx, S[i] - 0.38, whoosh(0.5))
add(sfx, S[1] + 112 / FPS, impact(0.7))  # "one server" headline
for i in range(8):  # kit stops
    add(sfx, S[2] + (26 + 25 * i - 4) / FPS, tick())
add(sfx, S[3] + (30 + 20 * 9) / FPS, impact(0.8))  # HT1
for i in range(4):  # cards
    add(sfx, S[4] + (14 + 22 * i) / FPS, whoosh(0.3), 0.6)
add(sfx, S[5] + 118 / FPS, whoosh(0.35, up=False), 0.7)
add(sfx, end_hit, impact(1.3))


def write(path, x):
    x = x / max(1e-9, np.max(np.abs(x))) * 0.89
    st = np.stack([x, x], 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())


write(OUT / "music.wav", mix)
write(OUT / "sfx.wav", sfx)
print("music + sfx", round(DUR, 2), "s")
