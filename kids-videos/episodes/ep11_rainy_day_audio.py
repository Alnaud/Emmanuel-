"""Music + sound effects for Ep 11 - Zuba's Rainy Day. Writes audio.wav."""
import numpy as np, wave
SR = 44100
TOTAL = 48.0
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(11)

# timeline (same as ep11_rainy_day.py)
RAIN, UMB, WIND, FROG, PUDDLE, FSPLASH, DANCE, SUN, POUR, LESSON = 3.5, 8.0, 10.8, 18.4, 21.6, 27.0, 30.6, 34.0, 37.4, 42.2
THUNDER, POP_T = 3.8, 8.7
FLIP1, BACK, FLIP2, LIFT, LETGO, LAND = 11.2, 12.7, 13.8, 15.2, 16.7, 18.0
FROG_IN = 19.3
JUMPS = (22.8, 24.2, 25.7)
FROG_LAND = 28.1
GRAB, DUMP = 38.7, 39.25
GUSTS = [(10.8, 12.3), (13.4, 14.9), (15.0, 17.0)]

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

music(0.0, THUNDER, 116, 1.0)
music(UMB + 0.6, PUDDLE, 104, 0.6, tune="rain")
music(PUDDLE, SUN, 124, 0.9)
music(SUN + 0.2, TOTAL - 1.0, 124, 1.0)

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

chime(0.2, 0.25)
laugh(1.4, 0.12, 700)                                  # Muraho!
thunder(THUNDER, 1.0)
rain_noise(THUNDER + 0.3, SUN + 0.6, 0.09)
for i in range(10): tap(6.1 + i * 0.1, 0.07, 900 + 80 * (i % 2))   # Brrr chatter
whoosh(UMB + 0.2, 0.3, 0.2)
pop_snd(POP_T, 0.6); chime(POP_T + 0.1, 0.2)
for a, b in GUSTS: wind_noise(a, b, 0.35)
for ft in (FLIP1, FLIP2): pop_snd(ft, 0.45); boing(ft + 0.05, 0.3)
for i in range(4): tap(BACK - 0.5 + i * 0.12, 0.12, 300)      # shake shake
pop_snd(BACK, 0.4); chime(BACK + 0.1, 0.15)
add(sweep(300, 900, 1.4) * env(int(SR * 1.4), 0.05) * 0.5, LIFT, 0.25)   # lifted up
thud(LETGO + 0.35, 0.8)
add(sweep(1400, 400, 1.0) * env(int(SR * 1.0), 0.02) * 0.6, LETGO + 0.3, 0.2)   # umbrella flies away
splash(LAND, 0.4); boing(LAND + 0.05, 0.25)
for i in range(2): boing(FROG + i * 0.5 + 0.4, 0.18)              # frog hops in
ribbit(FROG_IN, 0.35); ribbit(23.5, 0.25)
laugh(20.0, 0.18, 520)
for i, L in enumerate(JUMPS):
    boing(L - 0.55, 0.25)
    splash(L, 0.35 + 0.15 * i, 0.4 + 0.15 * i)
    chime(L + 0.05, 0.1 + 0.05 * i)
ribbit(FSPLASH, 0.35)
add(sweep(400, 1500, 0.6) * env(int(SR * 0.6), 0.02) * 0.6, FSPLASH + 0.5, 0.2)   # big frog jump
splash(FROG_LAND, 1.0, 1.1); thud(FROG_LAND, 0.5)
laugh(FROG_LAND + 1.1, 0.22, 520); ribbit(FROG_LAND + 0.5, 0.25)
for i in range(6): splash(DANCE + 0.45 + i * 0.45, 0.12, 0.25)     # splish splash dance
fanfare(SUN, 0.3); chime(SUN + 0.7, 0.3)
for i in range(3): boing(POUR + 0.1 + i * 0.18, 0.1)
whoosh(GRAB + 0.1, 0.5, 0.3)
splash(DUMP + 0.2, 0.9, 1.0); thud(DUMP + 0.25, 0.3)
laugh(DUMP + 1.25, 0.22, 520); ribbit(DUMP + 1.5, 0.3); ribbit(DUMP + 2.1, 0.2)
chime(LESSON, 0.3)
chime(LESSON + 2.2, 0.22)

fade = np.ones(n); fe = int(SR * 1.5); fade[-fe:] = np.linspace(1, 0, fe); mix *= fade
mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
