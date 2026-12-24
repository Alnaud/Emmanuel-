"""Music + sound effects for Ep 9 - Bakame and the Big Drum. Writes audio.wav."""
import numpy as np, wave, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SR = 44100
TOTAL = 49.0
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(9)

# timeline (same as ep09_big_drum.py)
HOT, BAKAME, NO, THINK, MAGIC, COUNT, BOOM, PARTY, STOP, REVEAL, LESSON = 3.5, 8.0, 12.5, 16.5, 19.5, 23.5, 26.0, 30.3, 37.0, 39.5, 43.0
SETDOWN_T = 9.3
COUNT_T = (23.6, 24.4, 25.2)
BOOMS = [26.0, 27.5, 29.0]
RESUME_T = 42.8
BEAT = 0.5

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

# ---- background music ----
def music(t0, t1, bpm, gain, party=False):
    beat = 60 / bpm
    melody = [0, 4, 7, 4, 9, 7, 5, 4, 2, 4, 5, 7, 4, 2, 0, None]
    bass = [-12, -12, -7, -7, -10, -10, -5, -5]
    t = t0; k = 0
    while t < t1 - 0.05:
        m = melody[k % len(melody)]
        if m is not None: add(pluck(note(m + (12 if party and k % 8 > 5 else 0))), t, 0.12 * gain)
        if k % 2 == 0: add(pluck(note(bass[(k // 2) % len(bass)]), 0.5, 0.2), t, 0.2 * gain)
        if party:
            shaker(t + beat / 2, 0.07 * gain); shaker(t, 0.05 * gain)
            if k % 2 == 1: drum_hit(t + beat / 2, 0.25 * gain, high=True)
        t += beat; k += 1

music(0.0, BAKAME, 96, 0.7)                       # lazy hot-day tune
music(BAKAME, BOOM - 2.6, 104, 0.8)
music(PARTY, STOP, 120, 1.0, party=True)          # party! (beat locked to the drum, 0.5 s)
music(RESUME_T, TOTAL - 1.0, 120, 1.0, party=True)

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

chime(0.2, 0.25)
snore(3.7); snore(5.6)                                 # lion snoring
yawn(5.8, 0.3)                                         # Yaaawn!
for i in range(5): boing(8.0 + i * 0.2, 0.18)          # Bakame hops in
thud(SETDOWN_T + 0.3, 0.8); drum_hit(SETDOWN_T + 0.3, 0.4)   # THUMP
chime(9.5, 0.22)                                       # Look! A big drum!
beep(11.0, 660, 0.18, 0.12); beep(11.2, 880, 0.2, 0.12)  # Dance party?
for i, f in enumerate((300, 260, 220)): beep(NO + 0.1 + i * 1.3, f, 0.22, 0.12)   # No! No! No!
wah(NO + 3.9, 0.22)                                    # Bakame ears droop
for i in range(4): tap(THINK + 0.2 + i * 0.3, 0.18)    # chin tap
ding(THINK + 1.3); boing(THINK + 1.35, 0.3)            # idea!
add(sweep(500, 1400, 0.6) * env(int(SR * 0.6), 0.01, 0.3), MAGIC + 0.1, 0.2)   # magic shimmer
for i in range(6): add(pluck(note(19 + (i % 3) * 5), 0.4, 0.15), MAGIC + 0.15 + i * 0.1, 0.12)
hee(MAGIC + 2.1, 6, 0.24)                              # Ha! No such thing!
for i, ct in enumerate(COUNT_T): drum_hit(ct, 0.25 + 0.1 * i, high=True)   # Rimwe, Kabiri, Gatatu (soft taps)
for b in BOOMS: big_boom(b, 1.0)                       # BOOM BOOM BOOM
for i in range(6): tap(BOOMS[0] + 0.5 + i * 0.25, 0.2, 240)   # lion's foot taps
for i in range(8): tap(BOOMS[1] + 0.4 + i * 0.12, 0.12, 400 + 40 * (i % 2))   # tail wiggle
spin(BOOMS[2] + 0.1)                                   # WHEEE!
fanfare(PARTY); cheer(PARTY, 2.0, 0.25)                # DANCE PARTY!
t = PARTY
while t < STOP - 0.01:
    drum_hit(t, 0.75); t += BEAT                       # Bakame's drum on every beat
for i in range(6): tap(STOP + 0.2 + i * 0.25, 0.2, 200 + 30 * (i % 2))   # dancing feet, no music
boing(STOP + 1.6, 0.35)                                # freeze! Huh?!
laugh(REVEAL + 2.4, 0.2, 520); laugh(REVEAL + 2.5, 0.18, 380); hee(REVEAL + 2.6, 5, 0.18)   # HA HA HA
t = RESUME_T
while t < TOTAL - 1.0:
    drum_hit(t, 0.7); t += BEAT
chime(LESSON, 0.3)
chime(LESSON + 2.2, 0.22)

fade = np.ones(n); fe = int(SR * 1.5); fade[-fe:] = np.linspace(1, 0, fe); mix *= fade
mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
