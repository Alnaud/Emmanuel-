"""Music + sound effects for Ep 12 - The Crow and the Pitcher. Writes audio.wav."""
import numpy as np, wave
SR = 44100
TOTAL = 47.5
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(12)

# timeline (same as ep12_crow_pitcher.py)
HOT, SPOT, REACH, PUSH, SAD, ZUBA, THINK, PEBBLES, DRINK, LAUGH, LESSON = 3.6, 7.6, 10.6, 13.4, 16.0, 18.0, 21.4, 23.6, 33.6, 38.4, 41.8
LAND0 = 3.3
HOP_UP = (8.5, 9.2); HOP_DN = (13.4, 13.9)
IDEA = 22.9
TRIP = 2.0
PLOPS = [PEBBLES + k * TRIP + 1.45 for k in range(5)]
GULPS = (34.6, 35.3, 36.0)
BURP = 37.4
HOP_OFF = (40.9, 41.6)

def add(sig, t, gain=1.0):
    i = int(t * SR); j = min(n, i + len(sig))
    if j > i: mix[i:j] += sig[: j - i] * gain

def env(L, a=0.005, d=None):
    t = np.arange(L) / SR
    e = np.minimum(1, t / a)
    if d: e *= np.exp(-t / d)
    return e

def pluck(f, dur=0.35, d=0.12):
    L = int(SR * dur); t = np.arange(L) / SR
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    return s * env(L, 0.003, d)

G = 392.0
def note(semi): return G * 2 ** (semi / 12)

def sweep(f0, f1, dur):
    L = int(SR * dur); f = np.geomspace(f0, f1, L)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

def shaker(t0, g=0.05):
    L = int(SR * 0.06); add(np.diff(rng.normal(0, 1, L + 1)) * env(L, 0.003, 0.02), t0, g)

def music(t0, t1, bpm, gain, tune="happy"):
    beat = 60 / bpm
    if tune == "happy":
        melody = [0, 4, 7, 9, 7, 4, 2, 4, 0, 2, 4, 7, 9, 12, 9, None]
        bass = [-12, -12, -7, -7, -8, -8, -5, -5]
    else:   # pitter-patter rain tune
        melody = [12, 7, 12, 7, 9, 5, 9, 5, 7, 4, 7, 4, 5, 2, 7, None]
        bass = [-12, -12, -15, -15, -19, -19, -17, -17]
    t = t0; k = 0
    while t < t1 - 0.05:
        m = melody[k % len(melody)]
        if m is not None: add(pluck(note(m), 0.4, 0.13), t, 0.13 * gain)
        if k % 2 == 0: add(pluck(note(bass[(k // 2) % len(bass)]), 0.5, 0.2), t, 0.2 * gain)
        if k % 2 == 1: shaker(t, 0.04 * gain)
        t += beat / 2; k += 1


# ---- sfx ----
def chime(t0, g=0.3):
    for i, sm in enumerate([12, 16, 19, 24]):
        add(pluck(note(sm), 0.6, 0.2), t0 + i * 0.07, g)

def boing(t0, g=0.4):
    L = int(SR * 0.45); tt = np.arange(L) / SR
    f = 220 + 180 * np.exp(-tt * 8) * np.cos(tt * 60) + tt * 300
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.003, 0.18), t0, g)

def thud(t0, g=0.9):
    L = int(SR * 0.4); tt = np.arange(L) / SR
    s = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-tt * 6) + 40) / SR) * env(L, 0.002, 0.12)
    s += rng.normal(0, 1, L) * env(L, 0.001, 0.02) * 0.5
    add(s, t0, g)

def whoosh(t0, dur=0.4, g=0.35):
    L = int(SR * dur); x = rng.normal(0, 1, L)
    out = np.convolve(x, np.ones(30) / 30, mode="same")
    add(out * np.sin(np.pi * np.arange(L) / L) * 3, t0, g)

def wind_noise(t0, t1, g=0.3):
    L = int(SR * (t1 - t0)); x = np.convolve(rng.normal(0, 1, L), np.ones(60) / 60, mode="same") * 6
    tt = np.arange(L) / SR
    e = np.sin(np.pi * tt / (t1 - t0)) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * tt))
    add(x * e, t0, g)

def rain_noise(t0, t1, g=0.12):
    L = int(SR * (t1 - t0)); x = rng.normal(0, 1, L)
    x = x - np.convolve(x, np.ones(4) / 4, mode="same")
    e = np.minimum(1, np.arange(L) / (SR * 0.5)) * np.minimum(1, (L - np.arange(L)) / (SR * 0.8))
    add(x * e, t0, g)

def thunder(t0, g=0.9):
    L = int(SR * 2.2); tt = np.arange(L) / SR
    x = np.convolve(rng.normal(0, 1, L), np.ones(300) / 300, mode="same") * 18
    add(x * np.minimum(1, tt / 0.05) * np.exp(-tt / 0.8) * (1 + 0.5 * np.sin(2 * np.pi * 3 * tt)), t0, g)

def splash(t0, g=0.5, dur=0.5):
    L = int(SR * dur); x = np.convolve(rng.normal(0, 1, L), np.ones(12) / 12, mode="same")
    add(x * env(L, 0.002, dur * 0.25) * 3, t0, g)
    for k in range(4):   # droplet blips
        f = 900 + 500 * rng.random()
        Lb = int(SR * 0.06); tb = np.arange(Lb) / SR
        add(np.sin(2 * np.pi * np.cumsum(np.linspace(f, f * 1.8, Lb)) / SR) * env(Lb, 0.002, 0.02), t0 + 0.08 + k * 0.07, g * 0.25)

def pop_snd(t0, g=0.5):
    L = int(SR * 0.12); tt = np.arange(L) / SR
    add(np.sin(2 * np.pi * np.cumsum(np.geomspace(300, 1200, L)) / SR) * env(L, 0.001, 0.04), t0, g)

def ribbit(t0, g=0.35):
    for i in range(2):
        L = int(SR * 0.14); tt = np.arange(L) / SR
        f = 170 + 40 * np.sin(np.pi * tt / 0.14)
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 35 * tt))
        add(np.convolve(s, np.ones(8) / 8, mode="same") * np.sin(np.pi * tt / 0.14), t0 + i * 0.18, g)

def laugh(t0, g=0.2, base=500):
    for i in range(5):
        L = int(SR * 0.13); tt = np.arange(L) / SR
        f = base + 200 * np.sin(np.pi * tt / 0.13) - i * 20
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.004, 0.06), t0 + i * 0.2, g)

def tap(t0, g=0.12, f=180):
    L = int(SR * 0.07); tt = np.arange(L) / SR
    add(np.sin(2 * np.pi * f * tt) * env(L, 0.001, 0.02), t0, g)

def fanfare(t0, g=0.35):
    for i, sm in enumerate([0, 4, 7, 12, 7, 12]):
        add(pluck(note(sm), 0.5, 0.25), t0 + i * 0.12, g)


def caw(t0, g=0.3):
    for i in range(2):
        L = int(SR * 0.22); tt = np.arange(L) / SR
        f = 620 - 260 * tt / 0.22
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + rng.normal(0, 0.25, L)
        s = np.convolve(s, np.ones(6) / 6, mode="same")
        add(s * np.sin(np.pi * tt / 0.22), t0 + i * 0.32, g)

def flaps(t0, t1, g=0.12):
    t = t0
    while t < t1:
        whoosh(t, 0.12, g); t += 0.16

def plop(t0, g=0.5):
    L = int(SR * 0.25); tt = np.arange(L) / SR
    add(np.sin(2 * np.pi * np.cumsum(np.geomspace(250, 900, L)) / SR) * env(L, 0.002, 0.07), t0, g)
    splash(t0 + 0.02, g * 0.4, 0.3)

def gulp(t0, g=0.5):
    L = int(SR * 0.18); tt = np.arange(L) / SR
    add(np.sin(2 * np.pi * np.cumsum(np.geomspace(500, 160, L)) / SR) * env(L, 0.004, 0.06), t0, g)

def burp(t0, g=0.8):
    L = int(SR * 0.75); tt = np.arange(L) / SR
    f = 95 + 25 * np.sin(2 * np.pi * 7 * tt) - 30 * tt
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt))
    s = np.convolve(s, np.ones(20) / 20, mode="same")
    add(s * np.minimum(1, tt / 0.03) * np.exp(-tt / 0.45), t0, g)

music(0.0, HOT, 116, 1.0)
music(HOT, SAD, 96, 0.55, tune="rain")
music(ZUBA + 0.8, PEBBLES, 110, 0.6)
music(PEBBLES, DRINK, 128, 0.85)
music(LAUGH, TOTAL - 1.0, 124, 1.0)

chime(0.2, 0.25)
flaps(0.4, LAND0, 0.1); caw(1.6, 0.3)
thud(LAND0, 0.3)
for i in range(12): tap(4.0 + i * 0.22, 0.08, 500 + 120 * (i % 2))   # panting
caw(5.7, 0.2)
chime(SPOT + 0.1, 0.25)
flaps(*HOP_UP, 0.1)
chime(9.65, 0.3); splash(9.7, 0.15, 0.3)
add(sweep(300, 1100, 1.4) * env(int(SR * 1.4), 0.05) * 0.5, REACH + 0.1, 0.18)   # stretch
boing(12.35, 0.4)
flaps(*HOP_DN, 0.1)
for i in range(6): tap(14.0 + i * 0.28, 0.2, 140); thud(14.0 + i * 0.28, 0.12)
thud(15.1, 0.5)
add(sweep(500, 200, 1.0) * env(int(SR * 1.0), 0.02, 0.5) * 0.6, SAD + 0.3, 0.2)   # sad slide
for i in range(5): tap(ZUBA + i * 0.2, 0.1, 200)                                    # footsteps
chime(ZUBA + 1.0, 0.25)
for i in range(3): tap(THINK + 0.2 + i * 0.4, 0.1, 700)                             # hmm ticks
chime(IDEA, 0.35); pop_snd(IDEA, 0.5)
for k, p in enumerate(PLOPS):
    t0 = PEBBLES + k * TRIP
    tap(t0 + 0.2, 0.25, 900)                 # peck
    flaps(t0 + 0.35, t0 + 1.05, 0.08)
    plop(p, 0.6); chime(p + 0.05, 0.08 + 0.04 * k)
    if k < 4: flaps(t0 + 1.5, t0 + 2.0, 0.07)
fanfare(DRINK, 0.3)
for g in GULPS: gulp(g, 0.6)
chime(36.65, 0.2)
burp(BURP, 0.9)
laugh(LAUGH, 0.22, 520); laugh(LAUGH + 0.4, 0.15, 800); caw(39.8, 0.2)
chime(40.3, 0.25)
flaps(*HOP_OFF, 0.1); boing(HOP_OFF[1], 0.3)
chime(LESSON, 0.3); chime(LESSON + 2.2, 0.22)

fade = np.ones(n); fe = int(SR * 1.5); fade[-fe:] = np.linspace(1, 0, fe); mix *= fade
mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
