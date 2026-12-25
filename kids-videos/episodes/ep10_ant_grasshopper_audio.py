"""Music + sound effects for Ep 10 - The Ant and the Grasshopper. Writes audio.wav."""
import numpy as np, wave, os, sys
SR = 44100
TOTAL = 50.5
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(10)

# timeline (same as ep10_ant_grasshopper.py)
PEEK, ZOOM, SUMMER, ANT, NO, WORK, NAP, RAIN, KNOCK, SHARE, SUN, TOGETHER, PLAY, LESSON = \
    3.5, 5.6, 6.6, 11.0, 14.5, 18.5, 23.0, 24.5, 31.0, 33.0, 38.5, 40.5, 42.5, 44.5
DROPS = (20.0, 21.4, 22.8)
THUNDER, WAKE, PLOP_T = 25.2, 25.6, 26.1
KNOCKS = (32.0, 32.45)
SEED_GIVE = 35.0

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

F = 349.23   # F
def note(semi): return F * 2 ** (semi / 12)

def sweep(f0, f1, dur):
    L = int(SR * dur); f = np.geomspace(f0, f1, L)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

# ---- drum sounds ----
def big_boom(t0, g=1.0):
    L = int(SR * 0.9); tt = np.arange(L) / SR
    f = 55 + 90 * np.exp(-tt * 18)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.002, 0.3)
    s += np.convolve(rng.normal(0, 1, L), np.ones(40) / 40, mode="same") * env(L, 0.001, 0.05) * 1.5
    add(s, t0, g)

def drum_hit(t0, g=0.6, high=False):
    L = int(SR * 0.35); tt = np.arange(L) / SR
    f = (110 if high else 70) + 80 * np.exp(-tt * 25)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.002, 0.12)
    s += rng.normal(0, 1, L) * env(L, 0.001, 0.012) * 0.4
    add(s, t0, g)

def shaker(t0, g=0.05):
    L = int(SR * 0.06); add(np.diff(rng.normal(0, 1, L + 1)) * env(L, 0.003, 0.02), t0, g)


def fiddle(f, dur=0.3, g=1.0):
    """bowed-string-ish tone: saw with vibrato and soft attack"""
    L = int(SR * dur); tt = np.arange(L) / SR
    ph = np.cumsum(f * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt))) / SR
    s = 2 * (ph % 1) - 1
    s = np.convolve(s, np.ones(6) / 6, mode="same")
    e = np.minimum(1, tt / 0.03) * np.minimum(1, (dur - tt) / 0.05)
    return s * e * g

def music(t0, t1, bpm, gain, tune="happy"):
    beat = 60 / bpm
    if tune == "happy":
        melody = [0, 2, 4, 7, 9, 7, 4, 2, 4, 5, 7, 12, 9, 7, 4, None]
        bass = [-12, -12, -7, -7, -10, -10, -5, -5]
    else:   # slow minor-ish rainy tune
        melody = [9, None, 7, None, 5, None, 4, None, 2, None, 4, None, 0, None, None, None]
        bass = [-15, -15, -10, -10, -17, -17, -12, -12]
    t = t0; k = 0
    while t < t1 - 0.05:
        m = melody[k % len(melody)]
        if m is not None:
            if tune == "happy": add(fiddle(note(m), beat * 0.9), t, 0.07 * gain)
            else: add(pluck(note(m), 0.8, 0.35), t, 0.12 * gain)
        if k % 2 == 0: add(pluck(note(bass[(k // 2) % len(bass)]), 0.5, 0.2), t, 0.2 * gain)
        if tune == "happy" and k % 2 == 1: shaker(t, 0.04 * gain)
        t += beat; k += 1

def shaker(t0, g=0.05):
    L = int(SR * 0.06); add(np.diff(rng.normal(0, 1, L + 1)) * env(L, 0.003, 0.02), t0, g)

music(0.0, ZOOM, 110, 0.7)
music(SUMMER, NAP, 130, 1.0)                      # Grasshopper's fiddle tune
music(SHARE + 0.4, SUN, 90, 0.6, tune="rain")
music(SUN + 0.2, TOTAL - 1.0, 130, 1.0)           # sunshine + play time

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

def tap(t0, g=0.12, f=180):
    L = int(SR * 0.07); tt = np.arange(L) / SR
    add(np.sin(2 * np.pi * f * tt) * env(L, 0.001, 0.02), t0, g)

def ding(t0, g=0.35):
    for sm, d in ((24, 0.0), (31, 0.08)):
        add(pluck(note(sm), 0.9, 0.35), t0 + d, g)

def snore(t0):
    L = int(SR * 1.0); tt = np.arange(L) / SR
    buzz = np.sin(2 * np.pi * 70 * tt) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 28 * tt)))
    add(buzz * np.sin(np.pi * tt / 1.0) ** 2, t0, 0.3)
    Lw = int(SR * 0.6); w = np.convolve(rng.normal(0, 1, Lw), np.ones(8) / 8, mode="same")
    add(w * np.sin(np.pi * np.arange(Lw) / Lw) * 0.6, t0 + 1.05, 0.2)

def yawn(t0, g=0.3):
    L = int(SR * 1.3); tt = np.arange(L) / SR
    f = 300 + 180 * np.sin(np.pi * tt / 1.3) - 120 * tt
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    add(s * np.sin(np.pi * tt / 1.3) * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * tt)), t0, g)

def hee(t0, k=3, g=0.22):
    for i in range(k):
        L = int(SR * 0.11); tt = np.arange(L) / SR
        f = 900 + 500 * np.sin(np.pi * tt / 0.11) + 60 * np.sin(tt * 2 * np.pi * 30)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.004, 0.05), t0 + i * 0.16, g)

def wah(t0, g=0.25):
    for i, sm in enumerate([0, -1, -2]):
        add(pluck(note(sm - 12), 0.4, 0.2), t0 + i * 0.3, g)

def beep(t0, f, dur=0.25, g=0.3):
    L = int(SR * dur); tt = np.arange(L) / SR
    add(np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 * env(L, 0.005, dur * 0.6), t0, g)

def spin(t0, g=0.3):
    whoosh(t0, 1.2, 0.4)
    L = int(SR * 1.2); add(sweep(400, 1800, 1.2) * env(L, 0.02) * np.linspace(1, 0.2, L), t0, g)

def fanfare(t0, g=0.35):
    for i, sm in enumerate([0, 4, 7, 12, 7, 12]):
        add(pluck(note(sm), 0.5, 0.25), t0 + i * 0.12, g)

def cheer(t0, dur=2.0, g=0.3):
    L = int(SR * dur)
    x = np.convolve(rng.normal(0, 1, L), np.ones(12) / 12, mode="same")
    add(x * np.sin(np.pi * np.arange(L) / L) * 1.2, t0, g)

def laugh(t0, g=0.2, base=500):
    for i in range(5):
        L = int(SR * 0.13); tt = np.arange(L) / SR
        f = base + 200 * np.sin(np.pi * tt / 0.13) - i * 20
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.004, 0.06), t0 + i * 0.2, g)


def rain_noise(t0, t1, g=0.12):
    L = int(SR * (t1 - t0)); x = rng.normal(0, 1, L)
    x = x - np.convolve(x, np.ones(4) / 4, mode="same")
    e = np.minimum(1, np.arange(L) / (SR * 0.5)) * np.minimum(1, (L - np.arange(L)) / (SR * 0.8))
    add(x * e, t0, g)

def thunder(t0, g=0.9):
    L = int(SR * 2.2); tt = np.arange(L) / SR
    x = np.convolve(rng.normal(0, 1, L), np.ones(300) / 300, mode="same") * 18
    add(x * np.minimum(1, tt / 0.05) * np.exp(-tt / 0.8) * (1 + 0.5 * np.sin(2 * np.pi * 3 * tt)), t0, g)

def grumble(t0, g=0.4):
    L = int(SR * 0.9); tt = np.arange(L) / SR
    f = 90 + 30 * np.sin(2 * np.pi * 4 * tt)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 18 * tt)))
    add(s * np.sin(np.pi * tt / 0.9), t0, g)

def knock(t0, g=0.7):
    L = int(SR * 0.12); tt = np.arange(L) / SR
    s = np.sin(2 * np.pi * 180 * tt) * env(L, 0.001, 0.025) + rng.normal(0, 1, L) * env(L, 0.001, 0.008) * 0.6
    add(s, t0, g)

def creak(t0, g=0.15):
    L = int(SR * 0.4); tt = np.arange(L) / SR
    f = 500 + 300 * tt / 0.4
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 40 * tt) > 0)
    add(s * np.sin(np.pi * tt / 0.4), t0, g)

def munch(t0, g=0.25):
    L = int(SR * 0.08); x = np.convolve(rng.normal(0, 1, L), np.ones(5) / 5, mode="same")
    add(x * env(L, 0.002, 0.03), t0, g)

def puff(t0, g=0.15):
    L = int(SR * 0.3); x = np.convolve(rng.normal(0, 1, L), np.ones(20) / 20, mode="same")
    add(x * np.sin(np.pi * np.arange(L) / L) * 3, t0, g)

chime(0.2, 0.25)
hee(1.4, 3, 0.15)                                   # Muraho!
for i in range(3): tap(PEEK + 0.1 + i * 0.25, 0.1, 300)   # Shhh tiptoe
add(sweep(300, 1600, 1.0) * env(int(SR * 1.0), 0.05, 0.6), ZOOM, 0.25)   # zoom into the grass
whoosh(ZOOM, 1.0, 0.3)
for i in range(4): puff(ANT + 0.4 + i * 0.4)        # Puff... puff...
beep(ANT + 1.9, 660, 0.18, 0.1); beep(ANT + 2.1, 880, 0.2, 0.1)   # Hey Ant!
for i, f in enumerate((440, 330)): beep(NO + 0.1 + i * 0.25, f, 0.15, 0.1)   # No thanks!
laugh(NO + 2.8, 0.2, 560); hee(NO + 3.0, 4, 0.15)   # Ha ha!
for i, d in enumerate(DROPS):
    whoosh(d - 0.7, 0.35, 0.25); whoosh(d - 0.3, 0.3, 0.2)   # zoom trips
    boing(d, 0.3); chime(d + 0.05, 0.12 + 0.04 * i)       # Rimwe, Kabiri, Gatatu
yawn(NAP, 0.3); boing(NAP + 0.2, 0.25)
whoosh(23.4, 0.6, 0.25); thud(24.3, 0.4)            # seeds rolled in, door shuts
snore(23.6)
thunder(THUNDER, 1.0)
rain_noise(THUNDER + 0.2, SUN + 0.6, 0.1)
boing(WAKE, 0.35); whoosh(WAKE + 0.05, 0.4, 0.3)
add(np.convolve(rng.normal(0, 1, int(SR * 0.5)), np.ones(15) / 15, mode="same") * env(int(SR * 0.5), 0.002, 0.12) * 3, PLOP_T, 0.5)  # PLOP splash
thud(PLOP_T, 0.4)
for i in range(10): tap(26.4 + i * 0.12, 0.08, 900 + 80 * (i % 2))   # teeth chatter
grumble(27.8, 0.5); grumble(28.5, 0.3)
wah(29.6, 0.25)
for k in KNOCKS: knock(k)
creak(SHARE, 0.15); chime(SHARE + 0.3, 0.2)
for i in range(7): munch(35.8 + i * 0.2)
ding(37.2, 0.25)
fanfare(SUN, 0.3)                                  # sun is back
for i in range(4): boing(TOGETHER + 0.3 + i * 0.45, 0.15)   # wobble wobble
fanfare(PLAY, 0.3); cheer(PLAY, 2.0, 0.25)
chime(LESSON, 0.3)
chime(LESSON + 2.2, 0.22)

fade = np.ones(n); fe = int(SR * 1.5); fade[-fe:] = np.linspace(1, 0, fe); mix *= fade
mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
