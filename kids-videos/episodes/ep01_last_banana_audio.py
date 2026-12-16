import numpy as np, wave
SR = 44100
TOTAL = 44.0
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(1)

def add(sig, t, gain=1.0):
    i = int(t * SR); j = min(n, i + len(sig))
    mix[i:j] += sig[: j - i] * gain

def env(L, a=0.005, d=None):
    t = np.arange(L) / SR
    e = np.minimum(1, t / a)
    if d: e *= np.exp(-t / d)
    return e

def pluck(f, dur=0.35):
    L = int(SR * dur); t = np.arange(L) / SR
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    return s * env(L, 0.003, 0.12)

# ---- background music: bouncy loop ----
bpm = 112; beat = 60 / bpm
C = 261.63
def note(semi): return C * 2 ** (semi / 12)
melody = [0, 4, 7, 4, 9, 7, 4, 2, 0, 4, 7, 12, 11, 7, 9, None,
          5, 9, 12, 9, 7, 4, 2, 4, 0, 2, 4, 7, 4, 2, 0, None]
bass = [-12, -12, -5, -5, -7, -7, -5, -5, -12, -12, -5, -5, -7, -5, -12, -12]
t = 0.0; k = 0
while t < TOTAL - 1:
    m = melody[k % len(melody)]
    if m is not None: add(pluck(note(m)), t, 0.16)
    if k % 2 == 0: add(pluck(note(bass[(k // 2) % len(bass)]), 0.5), t, 0.22)
    if k % 2 == 1:  # soft shaker
        L = int(SR * 0.05); add(rng.normal(0, 1, L) * env(L, 0.001, 0.015), t, 0.05)
    t += beat / 2; k += 1
# fade out music at end
fade = np.ones(n); fe = int(SR * 1.5); fade[-fe:] = np.linspace(1, 0, fe); mix *= fade

def sweep(f0, f1, dur, shape="sin"):
    L = int(SR * dur); tt = np.arange(L) / SR
    f = np.geomspace(f0, f1, L); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph)

def boing(t0, g=0.5):
    L = int(SR * 0.45); tt = np.arange(L) / SR
    f = 220 + 180 * np.exp(-tt * 8) * np.cos(tt * 60) + tt * 300
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.003, 0.18)
    add(s, t0, g)

def thud(t0, g=0.9):
    L = int(SR * 0.4); tt = np.arange(L) / SR
    s = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-tt * 6) + 40) / SR) * env(L, 0.002, 0.12)
    s += rng.normal(0, 1, L) * env(L, 0.001, 0.02) * 0.5
    add(s, t0, g)

def bonk(t0):
    thud(t0, 1.0)
    L = int(SR * 0.6); tt = np.arange(L) / SR
    s = (np.sin(2 * np.pi * 880 * tt) + np.sin(2 * np.pi * 1320 * tt) * 0.6) * env(L, 0.001, 0.15)
    add(s, t0, 0.25)

def whoosh(t0, dur=0.4, g=0.35):
    L = int(SR * dur); x = rng.normal(0, 1, L)
    # simple moving-average lowpass with varying width => sweep feel
    out = np.convolve(x, np.ones(30) / 30, mode="same")
    e = np.sin(np.pi * np.arange(L) / L)
    add(out * e * 3, t0, g)

def chime(t0, g=0.3):
    for i, sm in enumerate([12, 16, 19, 24]):
        add(pluck(note(sm), 0.6), t0 + i * 0.07, g)

def crunch(t0):
    L = int(SR * 0.18); x = rng.normal(0, 1, L) * (rng.random(L) > 0.7)
    add(x * env(L, 0.001, 0.05), t0, 0.35)

def tweet(t0):
    s = sweep(2500, 3800, 0.08) * env(int(SR * 0.08), 0.005, 0.04)
    add(s, t0, 0.12); add(s, t0 + 0.12, 0.12)

# ---- sound effects on the story timeline ----
chime(0.2, 0.25)
chime(3.8, 0.2)                 # Ooh a banana
for i in range(3): boing(7.5 + i * 1.25, 0.5)
add(sweep(200, 700, 2.2) * env(int(SR * 2.2), 0.05) * 0.5, 12.9, 0.25)  # stretch
boing(15.5, 0.7)
for i in range(16):             # tree rattle
    L = int(SR * 0.06); add(rng.normal(0, 1, L) * env(L, 0.002, 0.03), 18.55 + i * 0.165, 0.18)
add(sweep(1800, 500, 0.7) * env(int(SR * 0.7), 0.02) * 0.6, 20.5, 0.25)  # falling whistle
bonk(21.2)
for k in range(5): tweet(21.7 + k * 0.6)
chime(25.3, 0.3)
for k in range(3): crunch(28.3 + k * 1.0)
whoosh(31.2, 0.4, 0.3)
whoosh(34.0, 0.5, 0.45)
add(sweep(300, 1400, 0.45) * env(int(SR * 0.45), 0.01) * 0.6, 34.0, 0.25)  # slip zip
thud(34.55, 1.0)
for k in range(3): tweet(34.9 + k * 0.5)
whoosh(40.0, 0.5, 0.3)
thud(40.5, 0.4)
chime(40.6, 0.3)
chime(41.6, 0.25)

mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
