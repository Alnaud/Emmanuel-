"""Music + sound effects for Ep 13 - Zuba Learns to Ride a Bike. Writes audio.wav."""
import numpy as np, wave
SR = 44100
TOTAL = 48.5
n = int(SR * TOTAL)
mix = np.zeros(n)
rng = np.random.default_rng(13)

# timeline (same as ep13_ride_bike.py)
NEW, CLIMB, TRY1, CRASH1, POP1, AGAIN, TRY2, BONK, BANANA, FALL, SAD, PIP, HELP, HOP, RIDE, LETGO, RIDING, BACK, LOOP, UHOH, CRASH2, POP2, LESSON = \
    3.6, 6.6, 8.0, 11.0, 11.8, 13.6, 14.6, 16.6, 17.2, 17.8, 19.6, 21.0, 22.4, 25.4, 26.6, 29.6, 33.0, 34.2, 36.6, 38.0, 40.0, 40.6, 43.2
COUNTS = (27.0, 28.0, 29.0)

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


def caw(t0, g=0.3):
    for i in range(2):
        L = int(SR * 0.22); tt = np.arange(L) / SR
        f = 620 - 260 * tt / 0.22
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + rng.normal(0, 0.25, L)
        s = np.convolve(s, np.ones(6) / 6, mode="same")
        add(s * np.sin(np.pi * tt / 0.22), t0 + i * 0.32, g)

def flaps(t0, t1, g=0.12):
    t = t0
    while t < t1:
        whoosh(t, 0.12, g); t += 0.16

def plop(t0, g=0.5):
    L = int(SR * 0.25); tt = np.arange(L) / SR
    add(np.sin(2 * np.pi * np.cumsum(np.geomspace(250, 900, L)) / SR) * env(L, 0.002, 0.07), t0, g)
    splash(t0 + 0.02, g * 0.4, 0.3)

def gulp(t0, g=0.5):
    L = int(SR * 0.18); tt = np.arange(L) / SR
    add(np.sin(2 * np.pi * np.cumsum(np.geomspace(500, 160, L)) / SR) * env(L, 0.004, 0.06), t0, g)

def burp(t0, g=0.8):
    L = int(SR * 0.75); tt = np.arange(L) / SR
    f = 95 + 25 * np.sin(2 * np.pi * 7 * tt) - 30 * tt
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt))
    s = np.convolve(s, np.ones(20) / 20, mode="same")
    add(s * np.minimum(1, tt / 0.03) * np.exp(-tt / 0.45), t0, g)


def bell(t0, g=0.35):
    for i in range(2):
        L = int(SR * 0.5); tt = np.arange(L) / SR
        s = np.sin(2 * np.pi * 2350 * tt) + 0.5 * np.sin(2 * np.pi * 3530 * tt) + 0.3 * np.sin(2 * np.pi * 1180 * tt)
        add(s * env(L, 0.002, 0.15), t0 + i * 0.22, g)

def crash(t0, g=0.8):
    thud(t0, g)
    L = int(SR * 0.7); x = rng.normal(0, 1, L)
    x = x - np.convolve(x, np.ones(6) / 6, mode="same")
    add(x * env(L, 0.002, 0.18), t0, g * 0.7)       # leafy rustle
    for k in range(6): tap(t0 + 0.05 + k * 0.07, 0.15, 300 + 90 * k)

def ticks(t0, t1, rate, g=0.06):
    t = t0
    while t < t1: tap(t, g, 1400); t += 1 / rate

def wobble_snd(t0, dur, g=0.2):
    L = int(SR * dur); tt = np.arange(L) / SR
    f = 330 + 80 * np.sin(2 * np.pi * 3 * tt)
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.1), t0, g)

music(0.0, NEW, 116, 1.0)
music(NEW, CRASH1, 120, 0.6)
music(AGAIN, BONK, 124, 0.55)
music(SAD, PIP, 84, 0.4, tune="rain")
music(PIP, RIDE, 110, 0.6)
music(RIDE, RIDING, 112, 0.6)
music(RIDING, CRASH2, 136, 0.9)
music(POP2 + 0.3, TOTAL - 1.0, 124, 1.0)

chime(0.2, 0.25)
fanfare(NEW, 0.3); chime(4.1, 0.2)
bell(5.4, 0.35); bell(5.9, 0.3)
boing(CLIMB + 0.3, 0.3); chime(CLIMB + 0.1, 0.15)
wobble_snd(TRY1 + 0.3, 2.0, 0.15); ticks(TRY1, CRASH1, 6)
add(sweep(400, 1200, 1.0) * env(int(SR * 1.0), 0.02) * 0.5, 10.0, 0.18)
crash(CRASH1, 0.9)
pop_snd(POP1, 0.5); boing(POP1 + 0.05, 0.25)
chime(AGAIN, 0.25); whoosh(AGAIN + 0.2, 0.5, 0.3); boing(AGAIN + 0.9, 0.25)
ticks(TRY2, BONK, 8)
thud(BONK, 0.9); boing(BONK + 0.05, 0.35)
whoosh(BANANA - 0.55, 0.5, 0.2); thud(BANANA, 0.4); boing(BANANA, 0.4)
add(sweep(900, 300, 0.5) * env(int(SR * 0.5), 0.01, 0.3) * 0.5, FALL, 0.25); thud(FALL + 0.5, 0.5)
add(sweep(500, 200, 1.0) * env(int(SR * 1.0), 0.02, 0.5) * 0.6, SAD + 0.3, 0.2)
for i in range(8): tap(PIP + i * 0.12, 0.12, 260)
chime(HELP, 0.25); chime(24.0, 0.2)
whoosh(HOP, 0.6, 0.3); boing(HOP + 0.7, 0.25)
ticks(RIDE, RIDING, 5)
for p in COUNTS: chime(p, 0.18); tap(p, 0.2, 200)
add(sweep(700, 350, 0.4) * env(int(SR * 0.4), 0.01, 0.2) * 0.5, LETGO + 0.6, 0.15)
boing(31.8, 0.35); laugh(31.9, 0.15, 700)
fanfare(RIDING, 0.4); whoosh(RIDING + 0.2, 0.7, 0.4)
whoosh(BACK, 1.2, 0.3); bell(34.4, 0.3); bell(36.0, 0.28); laugh(BACK + 0.2, 0.18, 600)
whoosh(LOOP, 0.8, 0.25); chime(LOOP + 0.2, 0.25)
add(sweep(600, 250, 0.7) * env(int(SR * 0.7), 0.01, 0.4) * 0.5, UHOH, 0.2)
ticks(UHOH + 0.5, CRASH2, 12, 0.07); add(sweep(300, 1400, 1.4) * env(int(SR * 1.4), 0.05) * 0.5, 38.6, 0.15)
crash(CRASH2, 1.0)
pop_snd(POP2, 0.5); laugh(POP2 + 0.2, 0.22, 520); laugh(POP2 + 0.6, 0.15, 800)
chime(LESSON, 0.3); chime(LESSON + 2.2, 0.22)

fade = np.ones(n); fe = int(SR * 1.5); fade[-fe:] = np.linspace(1, 0, fe); mix *= fade
mix /= max(1e-6, np.abs(mix).max()) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
