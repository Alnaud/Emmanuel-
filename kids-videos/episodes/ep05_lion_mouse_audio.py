"""Music + sound effects for Ep 5 - The Lion and the Mouse. Writes audio.wav."""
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

# ---- background music: original bouncy savanna loop in G ----
bpm = 116; beat = 60 / bpm
melody = [0, 2, 4, 7, 4, 2, 0, None, 7, 9, 7, 4, 5, 4, 2, None, 0, 4, 7, 12, 9, 7, 4, 2, 0, None]
bass = [-12, -8, -5, -10, -12, -7, -5, -12]
t = 0.0; k = 0
while t < TOTAL - 1:
    quiet = 0.45 if (3.5 < t < 12.4 or 25.4 < t < 31.0) else 1.0   # sleeping lion / stuck in the net: softer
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
for i in range(3): snore(0.5 + i * 3.6)                # lion snores during the title + Shhh
shh(3.7, 1.0)
for i in range(6): tap(6.1 + i * 0.15, 0.12)           # Zuba tiptoes away
squeak(7.2, 3); squeak(7.9, 2)                         # La la la!
for i in range(8): tap(7.0 + i * 0.15, 0.1)            # little mouse feet
boing(8.95, 0.5)                                       # BOING on the belly
boing(9.6, 0.25); boing(10.3, 0.25)
squeak(9.8, 2, 0.15)
for i in range(4): boing(11.0 + i * 0.5, 0.3)          # Boing! Boing! on the nose
roar(12.5, 1.5, 1.0)                                   # ROAR!
whoosh(12.6, 0.5, 0.4); squeak(12.7, 3, 0.25, 2400)
boing(13.2, 0.35)                                      # caught by the tail
squeak(14.1, 4, 0.2); squeak(15.9, 4, 0.2)             # Please let me go! / One day...
ha(17.6, 4, 0.4); ha(19.0, 3, 0.3)                     # HA HA HA!
whoosh(20.6, 0.4, 0.25); thud(21.0, 0.25)              # set down
chime(22.2, 0.2); squeak(22.3, 3, 0.18)                # Thank you, Lion!
for i in range(6): tap(22.8 + i * 0.1, 0.1)            # scurries off
chime(23.5, 0.3)                                       # The next day...
boing(23.6, 0.3)
for i in range(4): stomp(24.1 + i * 0.25, 0.2)         # strolls
whoosh(25.0, 0.45, 0.5); thud(25.4, 0.7)               # net falls
boing(25.5, 0.3)
wah(26.0, 0.25)                                        # Oh no!
growl(27.3, 1.0, 0.4); growl(28.4, 1.0, 0.4)           # Help! HELP!
for i in range(10): tap(29.5 + i * 0.12, 0.12)         # mouse zooms in
squeak(29.7, 3, 0.2)                                   # I'm coming!
for ct in (31.0, 31.6, 32.6, 33.6):
    for i in range(5): chomp(ct - 0.4 + i * 0.1, 0.3)  # nibble nibble
for i, ct in enumerate((31.6, 32.6, 33.6)): ding(ct, 0.2)
snap(34.4); whoosh(34.45, 0.6, 0.5)                    # SNAP!
fanfare(34.6)
for i in range(3): boing(35.0 + i * 0.6, 0.3)          # jumps for joy
boing(36.9, 0.3); fanfare(37.4)                        # You saved me! Murakoze!
squeak(38.7, 3, 0.2)
chime(40.5, 0.3)
for k in range(3): tap(40.7 + k * 0.3, 0.2)
chime(45.0, 0.25)

mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
