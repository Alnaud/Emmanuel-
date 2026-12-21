"""Music + sound effects for Ep 6 - Zuba and the Runaway Ball. Writes audio.wav."""
import numpy as np, wave
SR = 44100
TOTAL = 46.5
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(6)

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

F = 440.00   # A
def note(semi): return F * 2 ** (semi / 12)

# ---- background music: original bouncy playground loop in A ----
bpm = 124; beat = 60 / bpm
melody = [0, 4, 7, 4, 9, 7, 4, None, 5, 9, 12, 9, 7, 4, 2, None, 0, 2, 4, 7, 9, 12, 7, None]
bass = [-12, -8, -5, -10, -12, -7, -5, -12]
t = 0.0; k = 0
while t < TOTAL - 1:
    quiet = 0.55 if (13.3 < t < 20.8 or 26.4 < t < 29.0) else 1.0   # stuck ball / wobbly tower: softer
    m = melody[k % len(melody)]
    if m is not None and k % 2 == 0: add(pluck(note(m)), t, 0.13 * quiet)
    if k % 4 == 0: add(pluck(note(bass[(k // 4) % len(bass)]), 0.55, 0.22), t, 0.2 * quiet)
    if k % 4 == 2:
        L = int(SR * 0.05); add(rng.normal(0, 1, L) * env(L, 0.001, 0.015), t, 0.04 * quiet)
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


def squeak(t0, k=2, g=0.18, f0=1800):
    for i in range(k):
        L = int(SR * 0.09); add(sweep(f0, f0 * 1.5, 0.09) * env(L, 0.003, 0.04), t0 + i * 0.13, g)

def roar(t0, dur=1.5, g=0.9):
    L = int(SR * dur); tt = np.arange(L) / SR
    f = 70 + 40 * np.sin(np.pi * tt / dur)
    buzz = np.sin(2 * np.pi * np.cumsum(f) / SR + 2 * np.sin(2 * np.pi * 31 * tt))
    rough = np.convolve(rng.normal(0, 1, L), np.ones(14) / 14, mode="same")
    e = np.minimum(1, tt / 0.06) * np.exp(-np.maximum(0, tt - 0.5) * 2.0)
    add((buzz * 0.8 + rough * 2.2) * e, t0, g)

def snap(t0, g=0.7):
    L = int(SR * 0.15); x = rng.normal(0, 1, L) * env(L, 0.0005, 0.03)
    add(np.diff(np.concatenate([[0], x])) * 1.5, t0, g); thud(t0, 0.3)

def ha(t0, k=3, g=0.3):
    for i in range(k):
        L = int(SR * 0.18); tt = np.arange(L) / SR
        add(np.sin(2 * np.pi * np.cumsum(160 - 60 * tt) / SR) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 40 * tt))) * env(L, 0.01, 0.08), t0 + i * 0.32, g)

# ---- sound effects on the story timeline ----
chime(0.2, 0.25)
for i in range(3): boing(3.8 + i * 0.8, 0.2); tap(4.1 + i * 0.8, 0.25)   # bounce, bounce
tap(6.4, 0.25)
whoosh(6.5, 0.4, 0.25)                                 # wind-up
thud(7.0, 0.6); boing(7.0, 0.35); zoom(7.05, 0.3)      # KICK!
tap(7.6, 0.25); tap(8.1, 0.2)
for i in range(8): tap(8.2 + i * 0.14, 0.12)           # Zuba runs off
tap(10.2, 0.2); tap(10.8, 0.2)                         # ball bounces back in
for i in range(8): tap(10.0 + i * 0.13, 0.1)           # Pip hops
squeak(10.2, 2, 0.15, 1400)                            # I'll get it!
whoosh(11.15, 0.35, 0.3)
thud(11.5, 0.7); boing(11.5, 0.35)                     # BONK!
for i in range(8): tap(10.4 + i * 0.2, 0.08)           # Kobe plods in
boing(12.3, 0.6); zoom(12.35, 0.25)                    # BOING off the shell
plink(13.3, 0.2); plink(13.45, 0.15)                   # rustle - stuck
wah(13.6, 0.25)                                        # Oh no!
sweep_up = lambda t0, g: add(sweep(300, 900, 0.35) * env(int(SR * 0.35), 0.005, 0.2), t0, g)
sweep_up(15.6, 0.25); thud(16.3, 0.25)                 # Jump!
sweep_up(17.0, 0.3); thud(17.9, 0.3)                   # BIG jump!
bloop(18.4, 500, 0.3); tap(18.75, 0.2)                 # tiny hop
wah(19.4, 0.22)                                        # Too high!
ding(20.9, 0.35)                                       # idea!
chime(22.0, 0.3)
for i, ct in enumerate((23.6, 24.6, 25.6)): ding(ct, 0.25); boing(ct + (0.55 if i else 0.1), 0.25)
for i in range(6): squeak(26.4 + i * 0.27, 1, 0.08, 900 + 120 * (i % 2))   # wobble wobble
chime(28.0, 0.35); squeak(28.1, 3, 0.18, 1400)         # Got it!
whoosh(29.0, 0.6, 0.35); sweep_up(29.0, 0.15)
thud(30.2, 1.0); thud(30.3, 0.6)                       # PLOP!
boing(30.7, 0.45); boing(31.4, 0.3); tap(32.3, 0.3)    # ball boings, caught
ha(32.5, 4, 0.35); hee(33.2, 3, 0.2)                   # Ha ha ha!
fanfare(34.4)                                          # We did it!
t0 = 36.0
while t0 < 45.5:                                       # playing catch
    tap(t0 + 0.75, 0.2); boing(t0 + 1.6, 0.2); tap(t0 + 2.3, 0.2)
    t0 += 2.4
chime(39.5, 0.3)
chime(45.0, 0.25)

mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
