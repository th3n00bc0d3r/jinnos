#!/usr/bin/python3 -I
"""Synthesize the JinnOS burn-and-shutdown soundtrack (no samples, no numpy)
-> ~/.local/share/sounds/jinn-burn.wav  (stereo, 48 kHz, matches jinn-burn.py's timeline)

  0.0 s   two ignition whoomps at the bottom corners (left, right); the top corners catch later
  0.5-7   roaring fire that follows how much fire front is on screen, crackles, wood pops
  4-11    ash crumbling: sifting grains + soft collapsing thuds
  11-13   embers ticking, smoke hiss dying down
  13.0    deep soft power-down boom, silence at 13.9 s
"""
import math, os, random, struct, wave

random.seed(11)
SR = 48000
# --- timeline, same numbers as jinn-burn.py
IGNITE, BURN = 0.5, 6.0
FRONT, CHAR, ASH, CRUMBLE = 0.25, 1.5, 1.4, 1.2
LAST = IGNITE + 255 * BURN / 250.0
BLACK_T = LAST + FRONT + CHAR + ASH + CRUMBLE
SETTLE, FADE = 2.0, 0.9
TOTAL = BLACK_T + SETTLE + FADE
DUR = TOTAL + 0.35
N = int(SR * DUR)
L = [0.0] * N
R = [0.0] * N


def put(i, v, pan):            # pan -1 (left) .. 1 (right), equal power
    if 0 <= i < N:
        a = (pan + 1) * math.pi / 4
        L[i] += v * math.cos(a)
        R[i] += v * math.sin(a)


# --- how much fire is on screen over time (same spread model as the picture, without noise)
CW, CH, A = 150, 100, 1.5
corners = [(0, 1, 0.02), (A, 1, 0.02), (0, 0, 0.37), (A, 0, 0.37)]
arr = []
for j in range(CH):
    y = (j + 0.5) / CH
    for i in range(CW):
        x = (i + 0.5) / CW * A
        arr.append(min(d0 + math.hypot(x - cx, (y - cy) * (0.55 if y < cy else 1.25)) for cx, cy, d0 in corners))
lo, hi = min(arr), max(arr)
times = sorted(IGNITE + (a - lo) / (hi - lo) * BURN * 255 / 250 for a in arr)
top_catch = IGNITE + (0.37 - lo) / (hi - lo) * BURN


def hist(offset, width, step=0.01):
    """fraction of the screen whose (arrival + offset) lies within [t - width, t], sampled every `step`."""
    out, k0, k1, n = [], 0, 0, len(times)
    t = 0.0
    while t < DUR + step:
        while k1 < n and times[k1] + offset <= t: k1 += 1
        while k0 < n and times[k0] + offset <= t - width: k0 += 1
        out.append((k1 - k0) / n)
        t += step
    m = max(out) or 1
    return [v / m for v in out]


FIRE = hist(0.0, 0.35)                                   # open flame
EMBER = hist(FRONT, CHAR)                                # glowing char
CRUM = hist(FRONT + CHAR + ASH, CRUMBLE)                 # ash falling


def env(tab, t):
    k = t / 0.01
    i = int(k)
    if i >= len(tab) - 1: return 0.0
    f = k - i
    return tab[i] * (1 - f) + tab[i + 1] * f


def whoomp(t0, pan, gain, dur=1.0):
    lp = 0.0
    for i in range(int(t0 * SR), int((t0 + dur) * SR)):
        t = i / SR - t0
        a = min(1, t / 0.035) * math.exp(-t / (0.18 * dur))
        fc = 250 + 2600 * math.exp(-t / 0.14)
        lp += (1 - math.exp(-2 * math.pi * fc / SR)) * (random.uniform(-1, 1) - lp)
        thump = math.sin(2 * math.pi * (58 - 22 * min(t, 0.3)) * t) * math.exp(-t / 0.11)
        put(i, gain * (2.6 * a * lp + 0.55 * thump), pan)


# 1. ignition: bottom-left, bottom-right; softer catches at the top corners
whoomp(0.02, -0.75, 1.0)
whoomp(0.11, 0.75, 0.95)
whoomp(top_catch, -0.55, 0.5, 0.7)
whoomp(top_catch + 0.06, 0.55, 0.5, 0.7)

# 2. roar: brown-ish noise, independent per channel, flickering, follows the fire
for ch, buf in ((0, L), (1, R)):
    lp1 = lp2 = 0.0; flick = 1.0; ft = 1.0
    for i in range(N):
        t = i / SR
        e = env(FIRE, t) * 0.85 + env(EMBER, t) * 0.25
        if 0.15 < t < LAST:                      # small fire is still a fire
            e = max(e, 0.32 * min(1, (t - 0.15) / 0.3))
        if e < 0.002:
            continue
        if i % 400 == 0: ft = random.uniform(0.55, 1.3)
        flick += 0.0025 * (ft - flick)
        w = random.uniform(-1, 1)
        lp1 += 0.07 * (w - lp1)
        lp2 += 0.011 * (w - lp2)
        buf[i] += e * flick * (0.95 * lp1 + 2.2 * lp2) * 0.55

# 3. crackles (many small) and 4. wood pops (fewer, with a woody body)
t = 0.15
while t < BLACK_T:
    f, em = env(FIRE, t), env(EMBER, t)
    rate = 3 + 48 * f + 10 * em
    t += random.expovariate(rate)
    big = random.random() < 0.10 * (f + 0.2)
    amp = random.uniform(0.25, 0.7) * (0.35 + f + 0.4 * em) * (1.9 if big else 1.0)
    pan = random.uniform(-0.9, 0.9)
    start = int(t * SR)
    ln = int(SR * (random.uniform(0.008, 0.025) if big else random.uniform(0.0015, 0.008)))
    prev = 0.0
    b1, b2 = random.uniform(170, 420), random.uniform(500, 1100)
    for j in range(ln * 5):
        d = math.exp(-j / ln)
        n = random.uniform(-1, 1)
        v = (n - prev) * 0.75; prev = n
        if big:
            tt = j / SR
            v += 0.9 * math.sin(2 * math.pi * b1 * tt) * math.exp(-tt / 0.05) + 0.4 * math.sin(2 * math.pi * b2 * tt) * math.exp(-tt / 0.02)
        put(start + j, amp * d * v, pan)
    for _ in range(random.randint(0, 3)):            # splinters
        s2 = start + int(SR * random.uniform(0.004, 0.035))
        for j in range(int(SR * 0.002)):
            put(s2 + j, amp * 0.35 * random.uniform(-1, 1) * math.exp(-j / 25), pan)

# 5. ash crumbling: sifting grains + soft thuds
t = FRONT + CHAR + IGNITE
while t < BLACK_T + 1.2:
    c = env(CRUM, t)
    t += random.expovariate(20 + 260 * c)
    if c < 0.02: continue
    pan = random.uniform(-1, 1)
    s0 = int(t * SR)
    ln = int(SR * random.uniform(0.003, 0.012))
    a = 0.10 * c * random.uniform(0.4, 1.0)
    lp = 0.0
    for j in range(ln):
        lp += 0.35 * (random.uniform(-1, 1) - lp)
        put(s0 + j, a * lp * math.sin(math.pi * j / ln), pan)
t = IGNITE + FRONT + CHAR + ASH
while t < BLACK_T + 0.6:
    c = env(CRUM, t)
    t += random.expovariate(0.6 + 2.2 * c)
    if c < 0.05: continue
    f0 = random.uniform(55, 110)
    a = 0.55 * c * random.uniform(0.5, 1.0)
    pan = random.uniform(-0.7, 0.7)
    lp = 0.0
    for j in range(int(SR * 0.35)):
        tt = j / SR
        lp += 0.02 * (random.uniform(-1, 1) - lp)
        put(int(t * SR) + j, a * (math.sin(2 * math.pi * f0 * tt) * 0.8 + lp * 4) * math.exp(-tt / 0.08) * min(1, tt / 0.004), pan)

# 6. embers ticking + smoke hiss while the heap smoulders
t = LAST
while t < TOTAL - FADE:
    k = max(0.0, 1 - (t - LAST) / (TOTAL - FADE - LAST))
    t += random.expovariate(2 + 10 * k)
    s0 = int(t * SR); pan = random.uniform(-1, 1); a = 0.12 * k + 0.03
    for j in range(int(SR * 0.004)):
        put(s0 + j, a * random.uniform(-1, 1) * math.exp(-j / 30), pan)
prevL = prevR = hpL = hpR = 0.0
for i in range(int(0.6 * SR), N):
    t = i / SR
    e = min(1, (t - 0.6) / 1.5) * max(0.0, 1 - max(0, t - 9.5) / 3.4)
    if e <= 0: continue
    n1, n2 = random.uniform(-1, 1), random.uniform(-1, 1)
    hpL = 0.86 * (hpL + n1 - prevL); prevL = n1
    hpR = 0.86 * (hpR + n2 - prevR); prevR = n2
    L[i] += 0.045 * e * hpL
    R[i] += 0.045 * e * hpR

# 7. power-down: deep soft boom sinking into silence
t0 = TOTAL - FADE - 0.05
lp = 0.0
for i in range(int(t0 * SR), N):
    t = i / SR - t0
    f = 62 * math.exp(-t / 0.9) + 26
    ph = 2 * math.pi * (26 * t + 62 * 0.9 * (1 - math.exp(-t / 0.9)))
    lp += 0.004 * (random.uniform(-1, 1) - lp)
    v = (0.9 * math.sin(ph) + 6 * lp) * min(1, t / 0.03) * math.exp(-t / 0.55)
    L[i] += 0.55 * v
    R[i] += 0.55 * v

# --- a little room: two short stereo echoes
for buf, d in ((L, int(0.031 * SR)), (R, int(0.043 * SR))):
    for i in range(N - 1, d - 1, -1):
        buf[i] += 0.16 * buf[i - d]

# --- fade, normalise, soft-clip, write
for i in range(int((TOTAL - 0.1) * SR), N):
    k = max(0.0, 1 - (i / SR - (TOTAL - 0.1)) / 0.3)
    L[i] *= k; R[i] *= k
peak = max(max(abs(x) for x in L), max(abs(x) for x in R)) or 1
g = 0.8 / peak
sc = 32767 / math.tanh(1.3)
frames = bytearray()
for a, b in zip(L, R):
    frames += struct.pack("<hh", int(sc * math.tanh(a * g * 1.3)), int(sc * math.tanh(b * g * 1.3)))
dst = os.path.expanduser("~/.local/share/sounds/jinn-burn.wav")
os.makedirs(os.path.dirname(dst), exist_ok=True)
with wave.open(dst, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(frames))
print("wrote %s  (%.2f s, top corners catch at %.2f s)" % (dst, DUR, top_catch))
