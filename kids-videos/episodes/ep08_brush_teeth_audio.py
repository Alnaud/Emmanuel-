"""Music + sound effects for Ep 8 (Zuba Brushes Her Teeth). Writes audio.wav (mono 44.1 kHz)."""
import numpy as np, wave
SR = 44100
TOTAL = 47.5
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(8)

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

# ---- background music: bouncy loop in G, extra bouncy for the dance ----
bpm = 116; beat = 60 / bpm
melody = [7, 11, 14, 11, 16, 14, 11, 9, 7, 9, 11, 14, 12, 11, 9, None,
          7, 11, 14, 19, 18, 14, 16, None, 14, 12, 11, 9, 11, 9, 7, None]
bass = [-5, -5, 2, 2, 0, 0, 2, 2, -5, -5, -3, -3, 0, 2, -5, -5]
t = 0.0; k = 0
while t < TOTAL - 1:
    m = melody[k % len(melody)]
    g = 0.15
    if 8.6 <= t < 9.6: g = 0.0               # music stops for "WAIT!"
    if 34.6 <= t < 39.6: g = 0.19            # dance: a bit louder
    if m is not None: add(pluck(note(m)), t, g)
    if k % 2 == 0 and g: add(pluck(note(bass[(k // 2) % len(bass)]), 0.5), t, 0.22)
    if k % 2 == 1 and g:
        L = int(SR * 0.05); add(rng.normal(0, 1, L) * env(L, 0.001, 0.015), t, 0.05 if g < 0.18 else 0.09)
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

def scrub(t0, g=0.1):
    L = int(SR * 0.09); add(rng.normal(0, 1, L) * np.sin(np.pi * np.arange(L) / L), t0, g)

def lick(t0, g=0.18):
    L = int(SR * 0.2); add(sweep(500, 1300, 0.2) * env(L, 0.02, 0.08) + lowpass_noise(L, 10) * env(L, 0.01, 0.05), t0, g)

def yawn(t0, g=0.25):
    L = int(SR * 0.9); tt = np.arange(L) / SR
    f = 420 * np.exp(-tt * 0.9) + 30 * np.sin(tt * 18)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1])
    add(s, t0, g)

def scratch(t0, g=0.4):   # "WAIT!" record-stop
    L = int(SR * 0.35); add(sweep(600, 80, 0.35) * env(L, 0.005), t0, g)

def squeeze(t0, dur=1.0, g=0.25):
    L = int(SR * dur); tt = np.arange(L) / SR
    f = 180 + 120 * tt / dur + 20 * np.sin(tt * 40)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + lowpass_noise(L, 15) * 2
    add(s * np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.1), t0, g)

def gargle(t0, t1, g=0.2):
    L = int(SR * (t1 - t0)); tt = np.arange(L) / SR
    s = lowpass_noise(L, 8) * 3 * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * tt))
    e = np.minimum(1, tt / 0.1) * np.minimum(1, (tt[-1] - tt) / 0.15)
    add(s * e, t0, g)

def ding(t0, g=0.25):
    for f in (2093, 2637):
        L = int(SR * 0.8); tt = np.arange(L) / SR
        add(np.sin(2 * np.pi * f * tt) * env(L, 0.002, 0.25), t0, g * 0.6)

# ---- sound effects on the story timeline ----
chime(0.2, 0.25)
chime(3.7, 0.2)                                   # lollipop
for k in range(4): lick(5.4 + k * 0.62, 0.2)
yawn(7.25, 0.3)
scratch(8.6, 0.45)
for k in range(3): boing(8.65 + k * 0.36, 0.35, 300 + 40 * k)   # Mr. Brush hops
chime(10.0, 0.15)
whoosh(11.2, 0.6, 0.4)                            # zoom into the mouth
for i in range(5): boing(12.1 + i * 0.45, 0.3, 330 + 40 * i)     # sugar bugs pop in
giggle(12.5); giggle(13.6); giggle(14.5, 0.14)
for k in range(6): add(pluck(note(-5 + (k % 2) * 3), 0.15), 15.1 + k * 0.3, 0.25)   # munch munch
whoosh(17.0, 0.6, 0.35)                           # Mr. Brush flies in
squeeze(18.4, 1.0, 0.25)
for k in range(4): eek(19.7 + k * 0.15)
for k in range(int((25.2 - 19.9) / 0.1)): scrub(19.9 + k * 0.1, 0.08)
for k, tc in enumerate([20.4, 21.6, 22.8, 24.0]):
    boing(tc, 0.18, 500)
    bubble_pop(tc + 0.9, 0.45)
    add(pluck(note(19 + k * 2), 0.4), tc + 0.95, 0.18)
giggle(25.4, 0.2); giggle(26.1, 0.2)
for k in range(int((28.2 - 27.15) / 0.1)): scrub(27.15 + k * 0.1, 0.08)
eek(27.5, 0.2); boing(27.6, 0.2, 500)
bubble_pop(28.5, 0.6, big=True)
chime(28.55, 0.22)
whoosh(28.7, 0.5, 0.3)
gargle(29.3, 30.9, 0.22)
chime(30.85, 0.3); ding(31.0, 0.25); ding(31.5, 0.2)
whoosh(32.0, 0.5, 0.3)
chime(32.7, 0.3)
for k in range(4): ding(32.9 + k * 1.4, 0.12)     # tooth glints
for k in range(10): boing(34.7 + k * 0.5, 0.12, 260 + 30 * (k % 4))   # dance boings
whoosh(39.7, 0.4, 0.25)
chime(40.0, 0.2)
chime(41.4, 0.3)
chime(42.8, 0.22)

mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
