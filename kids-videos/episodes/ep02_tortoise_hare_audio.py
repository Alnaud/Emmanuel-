"""Music + sound effects for Ep 2 - The Tortoise and the Hare. Writes audio.wav."""
import numpy as np, wave
SR = 44100
TOTAL = 47.0
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(2)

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

F = 349.23
def note(semi): return F * 2 ** (semi / 12)

# ---- background music: original bouncy "race day" loop in F ----
bpm = 120; beat = 60 / bpm
melody = [0, None, 4, 7, 9, 7, 4, None, 2, 4, 5, 4, 2, None, -1, None,
          0, None, 4, 7, 12, 11, 9, 7, 5, 4, 2, 4, 0, None, None, None]
bass = [-12, -5, -12, -5, -10, -3, -7, -5, -12, -5, -12, -5, -10, -7, -12, -12]
t = 0.0; k = 0
while t < TOTAL - 1:
    quiet = 0.55 if 19.0 < t < 28.5 else 1.0      # softer while the hare snores
    m = melody[k % len(melody)]
    if m is not None: add(pluck(note(m)), t, 0.14 * quiet)
    if k % 2 == 0: add(pluck(note(bass[(k // 2) % len(bass)]), 0.5, 0.2), t, 0.2 * quiet)
    if k % 2 == 1:
        L = int(SR * 0.05); add(rng.normal(0, 1, L) * env(L, 0.001, 0.015), t, 0.045 * quiet)
    t += beat / 2; k += 1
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

# ---- sound effects on the story timeline ----
chime(0.2, 0.25)
for i in range(5): boing(3.6 + i * 0.5, 0.25)          # hare boasting hops
chime(6.2, 0.18)                                     # "Let's have a race!"
for tt in (8.3, 9.2, 10.1): beep(tt, 660)
beep(11.0, 1320, 0.5, 0.35)                          # GO!
zoom(11.0)
for i in range(5): tap(11.6 + i * 0.83)
zoom(15.0); skid(15.6)                               # hare arrives at the tree
add(sweep(420, 180, 1.0) * env(int(SR * 1.0), 0.1, 0.5), 17.2, 0.2)  # yawn
thud(19.1, 0.3)                                      # flops down
for i in range(5): snore(19.6 + i * 1.8)
for i in range(14): tap(21.2 + i * 0.6, 0.1)
shh(23.7)
boing(28.5, 0.6); chime(28.55, 0.25)                 # HUH?!
zoom(30.6)
for i in range(5): tap(31.7 + i * 0.66, 0.1)
zoom(33.9, 0.35)
add(np.sin(2 * np.pi * 1500 * np.arange(int(SR * 0.05)) / SR) * env(int(SR * 0.05), 0.001, 0.01), 35.0, 0.4)  # snap
fanfare(35.0)
whoosh(35.2, 0.3, 0.3); whoosh(35.6, 0.3, 0.3)
thud(36.1, 1.0)
for k in range(3): tweet(36.4 + k * 0.5)
chime(38.2, 0.25)
chime(40.5, 0.3)
for k in range(3): tap(40.7 + k * 0.3, 0.2)
chime(42.7, 0.25)

mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
