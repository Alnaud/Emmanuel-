"""Music + sound effects for Ep 4 (Zuba Washes Her Hands). Writes audio.wav (mono 44.1 kHz)."""
import numpy as np, wave
SR = 44100
TOTAL = 47.0
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(4)

def add(sig, t, gain=1.0):
    i = int(t * SR); j = min(n, i + len(sig))
    if j > i: mix[i:j] += sig[: j - i] * gain

def env(L, a=0.005, d=None):
    t = np.arange(L) / SR
    e = np.minimum(1, t / a)
    if d: e *= np.exp(-t / d)
    return e

def pluck(f, dur=0.35):
    L = int(SR * dur); t = np.arange(L) / SR
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    return s * env(L, 0.003, 0.12)

C = 261.63
def note(semi): return C * 2 ** (semi / 12)

# ---- background music: bouncy loop in F, a bit faster for the scrubbing ----
bpm = 118; beat = 60 / bpm
melody = [5, 9, 12, 9, 14, 12, 9, 7, 5, 7, 9, 12, 10, 9, 7, None,
          5, 9, 12, 17, 16, 12, 14, None, 12, 10, 9, 7, 9, 7, 5, None]
bass = [-7, -7, 0, 0, -2, -2, 0, 0, -7, -7, -5, -5, -2, 0, -7, -7]
t = 0.0; k = 0
while t < TOTAL - 1:
    m = melody[k % len(melody)]
    g = 0.15
    if 10.3 <= t < 11.3: g = 0.0          # music stops for "WAIT!"
    if m is not None: add(pluck(note(m)), t, g)
    if k % 2 == 0 and g: add(pluck(note(bass[(k // 2) % len(bass)]), 0.5), t, 0.22)
    if k % 2 == 1 and g:
        L = int(SR * 0.05); add(rng.normal(0, 1, L) * env(L, 0.001, 0.015), t, 0.05)
    t += beat / 2; k += 1
fade = np.ones(n); fe = int(SR * 1.5); fade[-fe:] = np.linspace(1, 0, fe); mix *= fade

def sweep(f0, f1, dur):
    L = int(SR * dur)
    f = np.geomspace(f0, f1, L)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

def lowpass_noise(L, w=30):
    return np.convolve(rng.normal(0, 1, L), np.ones(w) / w, mode="same")

def boing(t0, g=0.5, base=220):
    L = int(SR * 0.45); tt = np.arange(L) / SR
    f = base + base * 0.8 * np.exp(-tt * 8) * np.cos(tt * 60) + tt * 300
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.003, 0.18), t0, g)

def thud(t0, g=0.9):
    L = int(SR * 0.4); tt = np.arange(L) / SR
    s = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-tt * 6) + 40) / SR) * env(L, 0.002, 0.12)
    s += rng.normal(0, 1, L) * env(L, 0.001, 0.02) * 0.5
    add(s, t0, g)

def splat(t0, g=0.8):
    thud(t0, g)
    L = int(SR * 0.35); add(lowpass_noise(L, 12) * env(L, 0.002, 0.09) * 4, t0, g * 0.5)

def squelch(t0, g=0.35):
    L = int(SR * 0.16); s = sweep(500, 160, 0.16) * env(L, 0.004, 0.05)
    add(s + lowpass_noise(L, 20) * env(L, 0.002, 0.04) * 2, t0, g)

def whoosh(t0, dur=0.4, g=0.35):
    L = int(SR * dur)
    add(lowpass_noise(L) * np.sin(np.pi * np.arange(L) / L) * 3, t0, g)

def chime(t0, g=0.3):
    for i, sm in enumerate([12, 16, 19, 24]):
        add(pluck(note(sm), 0.6), t0 + i * 0.07, g)

def giggle(t0, g=0.18):
    for i in range(5):
        L = int(SR * 0.07); f0 = 1300 + 120 * (i % 2)
        add(sweep(f0, f0 * 1.3, 0.07) * env(L, 0.004, 0.03), t0 + i * 0.09, g)

def eek(t0, g=0.16):
    L = int(SR * 0.22); add(sweep(900, 2200, 0.22) * env(L, 0.01, 0.12), t0, g)

def bubble_pop(t0, g=0.4, big=False):
    L = int(SR * (0.12 if not big else 0.2))
    add(sweep(700 if not big else 400, 1800, L / SR) * env(L, 0.001, 0.03 if not big else 0.06), t0, g)
    L2 = int(SR * 0.03); add(rng.normal(0, 1, L2) * env(L2, 0.0005, 0.006), t0, g * 0.6)

def water_run(t0, t1, g=0.12):
    L = int(SR * (t1 - t0)); s = lowpass_noise(L, 6)
    e = np.minimum(1, np.arange(L) / (0.15 * SR)) * np.minimum(1, (L - np.arange(L)) / (0.15 * SR))
    add(s * e * 2.5, t0, g)

def squeak(t0, g=0.2):
    L = int(SR * 0.18); tt = np.arange(L) / SR
    f = 1500 + 400 * np.sin(tt * 60)
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, 0.01, 0.08), t0, g)

def scrub(t0, g=0.1):
    L = int(SR * 0.11); add(rng.normal(0, 1, L) * np.sin(np.pi * np.arange(L) / L), t0, g)

def crunch(t0):
    L = int(SR * 0.18); x = rng.normal(0, 1, L) * (rng.random(L) > 0.7)
    add(x * env(L, 0.001, 0.05), t0, 0.35)

def scratch(t0, g=0.4):   # "WAIT!" record-stop
    L = int(SR * 0.35); add(sweep(600, 80, 0.35) * env(L, 0.005), t0, g)

# ---- sound effects on the story timeline ----
chime(0.2, 0.25)
chime(3.7, 0.18)
add(sweep(300, 900, 0.5) * env(int(SR * 0.5), 0.02), 4.6, 0.2)    # hop up
splat(5.4, 0.9)
for k in range(6): squelch(5.9 + k * 0.23, 0.3)
for k in range(4): squelch(7.6 + k * 0.45, 0.12)              # muddy footsteps
chime(7.7, 0.15)
scratch(10.3, 0.45)
whoosh(10.8, 0.5, 0.4)
for i in range(6): boing(11.8 + i * 0.45, 0.3, 330 + 40 * i)   # germs pop in
giggle(12.1); giggle(13.4); giggle(14.3, 0.14)
water_run(16.5, 20.0, 0.14)
for k in range(3): eek(17.0 + k * 0.15)
whoosh(20.1, 0.4, 0.3)
for k in range(6): squeak(20.7 + k * 0.23, 0.14)              # soap rubbing
for k in range(int((28.4 - 22.5) / 0.227)): scrub(22.5 + k * 0.227, 0.09)
for k, tc in enumerate([22.8, 23.9, 25.0, 26.1, 27.2]):
    boing(tc, 0.18, 500)
    bubble_pop(tc + 0.9, 0.45)
    add(pluck(note(19 + k * 2), 0.4), tc + 0.95, 0.18)
giggle(28.7, 0.2); giggle(29.4, 0.2)
for k in range(int((31.6 - 30.2) / 0.11)): scrub(30.2 + k * 0.11, 0.07)
eek(31.0, 0.2)
boing(31.0, 0.2, 500)
bubble_pop(31.9, 0.6, big=True)
chime(31.95, 0.22)
water_run(32.2, 34.4, 0.13)
chime(33.6, 0.3); chime(33.9, 0.2)
whoosh(34.5, 0.5, 0.3)
chime(35.1, 0.3)
for k in range(3): crunch(38.4 + k * 0.7)
whoosh(40.7, 0.4, 0.3)
thud(41.15, 0.35)
chime(41.2, 0.3)
chime(42.6, 0.22)

mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
