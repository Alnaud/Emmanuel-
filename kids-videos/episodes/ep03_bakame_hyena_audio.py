"""Music + sound effects for Ep 3 - Bakame and the Greedy Hyena. Writes audio.wav."""
import numpy as np, wave
SR = 44100
TOTAL = 48.0
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(3)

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

F = 392.00   # G
def note(semi): return F * 2 ** (semi / 12)

# ---- background music: original sunny "picnic" loop in G (6/8 skip feel) ----
bpm = 112; beat = 60 / bpm
melody = [0, 4, 7, 9, 7, 4, 5, 7, 9, 7, 4, 2, 0, 4, 7, 12, 11, 9, 7, 5, 4, 2, 0, None]
bass = [-12, -5, -10, -3, -7, -5, -12, -5]
t = 0.0; k = 0
while t < TOTAL - 1:
    quiet = 0.5 if 20.0 < t < 28.0 else 1.0       # tense pond moment: softer
    m = melody[k % len(melody)]
    if m is not None and k % 3 != 1: add(pluck(note(m)), t, 0.13 * quiet)
    if k % 3 == 0: add(pluck(note(bass[(k // 3) % len(bass)]), 0.55, 0.22), t, 0.2 * quiet)
    if k % 3 == 2:
        L = int(SR * 0.05); add(rng.normal(0, 1, L) * env(L, 0.001, 0.015), t, 0.04 * quiet)
    t += beat / 3 * 1.5; k += 1
fade = np.ones(n); fe = int(SR * 1.5); fade[-fe:] = np.linspace(1, 0, fe); mix *= fade

def sweep(f0, f1, dur):
    L = int(SR * dur); f = np.geomspace(f0, f1, L)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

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

def zoom(t0, g=0.3):
    whoosh(t0, 0.5, 0.5)
    L = int(SR * 0.5); add(sweep(250, 1600, 0.5) * env(L, 0.01) * np.linspace(1, 0, L), t0, g)

def chime(t0, g=0.3):
    for i, sm in enumerate([12, 16, 19, 24]):
        add(pluck(note(sm), 0.6, 0.2), t0 + i * 0.07, g)

def beep(t0, f, dur=0.25, g=0.3):
    L = int(SR * dur); tt = np.arange(L) / SR
    add(np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 * env(L, 0.005, dur * 0.6), t0, g)

def tap(t0, g=0.12):
    L = int(SR * 0.07); tt = np.arange(L) / SR
    add(np.sin(2 * np.pi * 180 * tt) * env(L, 0.001, 0.02), t0, g)

def tweet(t0):
    s = sweep(2500, 3800, 0.08) * env(int(SR * 0.08), 0.005, 0.04)
    add(s, t0, 0.12); add(s, t0 + 0.12, 0.12)

def snore(t0):
    L = int(SR * 1.0); tt = np.arange(L) / SR
    buzz = np.sin(2 * np.pi * 70 * tt) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 28 * tt)))
    e = np.sin(np.pi * tt / 1.0) ** 2
    add(buzz * e, t0, 0.35)
    Lw = int(SR * 0.6); w = np.convolve(rng.normal(0, 1, Lw), np.ones(8) / 8, mode="same")
    add(w * np.sin(np.pi * np.arange(Lw) / Lw) * 0.6, t0 + 1.05, 0.25)   # whistle out

def shh(t0, dur=0.9):
    L = int(SR * dur); x = np.diff(rng.normal(0, 1, L + 1))
    add(x * np.sin(np.pi * np.arange(L) / L) * 0.5, t0, 0.35)

def skid(t0):
    L = int(SR * 0.6); tt = np.arange(L) / SR
    add(np.sin(2 * np.pi * np.cumsum(900 - 600 * tt) / SR) * (rng.random(L) > 0.5) * env(L, 0.01, 0.3), t0, 0.25)

def fanfare(t0):
    for i, sm in enumerate([0, 4, 7, 12, 7, 12]):
        add(pluck(note(sm), 0.5, 0.25), t0 + i * 0.12, 0.35)
    L = int(SR * 2.0)   # little crowd cheer
    x = np.convolve(rng.normal(0, 1, L), np.ones(12) / 12, mode="same")
    add(x * np.sin(np.pi * np.arange(L) / L) * 1.2, t0, 0.3)

def stomp(t0, g=0.5):
    thud(t0, g)

def hee(t0, k=3, g=0.22):
    """silly hyena giggle: quick high chirps"""
    for i in range(k):
        L = int(SR * 0.11); tt = np.arange(L) / SR
        f = 900 + 500 * np.sin(np.pi * tt / 0.11) + 60 * np.sin(tt * 2 * np.pi * 30)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.004, 0.05), t0 + i * 0.16, g)

def growl(t0, dur=1.0, g=0.4):
    L = int(SR * dur); tt = np.arange(L) / SR
    buzz = np.sin(2 * np.pi * 85 * tt + 3 * np.sin(2 * np.pi * 23 * tt))
    rough = np.convolve(rng.normal(0, 1, L), np.ones(20) / 20, mode="same")
    add((buzz * 0.7 + rough * 1.5) * np.sin(np.pi * tt / dur) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * tt)), t0, g)

def ding(t0, g=0.35):
    for sm, d in ((24, 0.0), (31, 0.08)):
        add(pluck(note(sm), 0.9, 0.35), t0 + d, g)

def splash_snd(t0, g=0.8):
    L = int(SR * 1.2); x = rng.normal(0, 1, L)
    hp = np.diff(np.concatenate([[0], x]))
    e = env(L, 0.005, 0.35)
    add((hp * 0.6 + x * 0.4) * e, t0, g)
    thud(t0, 0.5)

def bloop(t0, f0=300, g=0.25):
    L = int(SR * 0.12); add(sweep(f0, f0 * 2.2, 0.12) * env(L, 0.003, 0.05), t0, g)

def plink(t0, g=0.12):
    L = int(SR * 0.1); add(sweep(1800, 1200, 0.1) * env(L, 0.002, 0.03), t0, g)

def chomp(t0, g=0.35):
    L = int(SR * 0.09); x = rng.normal(0, 1, L) * env(L, 0.002, 0.025)
    add(np.convolve(x, np.ones(6) / 6, mode="same") * 2, t0, g)

def wah(t0, g=0.3):
    for i, sm in enumerate([0, -1, -2]):
        add(pluck(note(sm - 12), 0.4, 0.2), t0 + i * 0.35, g)
    L = int(SR * 0.9); add(sweep(220, 150, 0.9) * env(L, 0.02, 0.4), t0 + 1.05, g * 0.8)

# ---- sound effects on the story timeline ----
chime(0.2, 0.25)
for i in range(4): boing(3.7 + i * 0.5, 0.2)           # Zuba & Bakame bounce: picnic time!
for i in range(6): stomp(8.0 + i * 0.2, 0.35)          # STOMP STOMP
whoosh(9.1, 0.3, 0.4); boing(9.2, 0.5)                 # GRAB!
hee(9.8, 4); hee(11.0, 4)                              # MINE! ALL MINE!
beep(12.5, 520, 0.18, 0.15); beep(12.7, 620, 0.18, 0.15)   # "Hey!"
hee(14.0, 6, 0.26)                                     # hee hee hee!
for i in range(4): tap(15.6 + i * 0.3, 0.18)           # Bakame taps chin
ding(17.0)                                             # idea!
boing(17.05, 0.35)
for i in range(5): tap(20.0 + i * 0.3, 0.12)           # hyena walks to the pond
boing(21.6, 0.25)                                      # Huh?
add(sweep(400, 900, 0.4) * env(int(SR * 0.4), 0.01, 0.2), 23.0, 0.25)   # ANOTHER hyena?!
hee(24.9, 3, 0.2)
growl(26.5, 1.4, 0.45)                                 # GRRRR!
whoosh(28.0, 0.5, 0.45)                                # leap (basket whooshes away)
splash_snd(28.6)
for i in range(6): bloop(29.7 + i * 0.25, 250 + 40 * (i % 3))   # blub blub
boing(31.5, 0.35); thud(32.2, 0.35)                    # hops out
for i in range(10): plink(32.3 + i * 0.4)              # drips
wah(34.3, 0.3)                                         # sad trombone-ish
chime(36.6, 0.2)
whoosh(37.5, 0.3, 0.25)                                # banana handoff
for i in range(3): chomp(38.1 + i * 0.5)
fanfare(39.4)                                          # Thank you! Murakoze!
chime(42.0, 0.3)
for k in range(3): tap(42.2 + k * 0.3, 0.2)
chime(45.0, 0.25)

mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
