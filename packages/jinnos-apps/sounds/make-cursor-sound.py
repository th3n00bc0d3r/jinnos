#!/usr/bin/python3 -I
"""Synthesize the 'cursor cooked in the flame' sound (no samples, no numpy)
-> ~/.local/share/sounds/jinn-cursor-burn.wav
Timeline matches jinn-flame.py's cursor effect:
  0.00-0.95 s  sizzle that rises in pitch and crackle rate as the cursor heats up
  0.95 s       pop: sharp crack + low thump + short debris burst
  1.45-3.4 s   cooling: soft steam hiss fading out, a few metallic cooling ticks"""
import math, os, random, struct, wave
random.seed(11)
SR = 48000
DUR = 3.4
N = int(SR * DUR)
out = [0.0] * N
COOK, COOL0, COOL = 0.95, 1.45, 1.8

def hp_noise(n, k):
    """crude high-pass: white noise minus its one-pole low-pass."""
    lp, res = 0.0, []
    for _ in range(n):
        x = random.uniform(-1, 1)
        lp += k * (x - lp)
        res.append(x - lp)
    return res

# --- 1. sizzle (heating)
n = int(COOK * SR)
hn = hp_noise(n, 0.08)
for i in range(n):
    t = i / SR; h = t / COOK
    a = 0.05 + 0.30 * h ** 1.6
    out[i] += a * hn[i] * (0.75 + 0.25 * math.sin(2 * math.pi * (9 + 30 * h) * t))
t = 0.05
while t < COOK:                                   # crackles, denser as it heats
    i0 = int(t * SR); amp = 0.25 + 0.5 * (t / COOK)
    for j in range(int(0.004 * SR)):
        if i0 + j < N:
            out[i0 + j] += amp * random.uniform(-1, 1) * math.exp(-j / (0.0008 * SR))
    t += random.expovariate(10 + 60 * (t / COOK))

# --- 2. pop
i0 = int(COOK * SR)
lp = 0.0
for j in range(int(0.6 * SR)):
    t = j / SR
    if i0 + j >= N: break
    crack = random.uniform(-1, 1) * math.exp(-t / 0.012)
    k = 1 - math.exp(-2 * math.pi * (200 + 4000 * math.exp(-t / 0.05)) / SR)
    lp += k * (random.uniform(-1, 1) - lp)
    burst = lp * 2.2 * math.exp(-t / 0.10)
    thump = math.sin(2 * math.pi * (90 - 50 * min(t / 0.15, 1)) * t) * math.exp(-t / 0.09)
    out[i0 + j] += 1.0 * crack + 0.8 * burst + 0.9 * thump
for _ in range(14):                               # little debris ticks after the pop
    i1 = i0 + int(random.uniform(0.05, 0.5) * SR)
    f = random.uniform(2500, 6000); amp = random.uniform(0.05, 0.15)
    for j in range(int(0.02 * SR)):
        if i1 + j < N:
            out[i1 + j] += amp * math.sin(2 * math.pi * f * j / SR) * math.exp(-j / (0.003 * SR))

# --- 3. cooling hiss + ticks
i0 = int(COOL0 * SR); n = N - i0
hn = hp_noise(n, 0.15)
for j in range(n):
    t = j / SR; u = t / COOL
    a = 0.14 * min(1, t / 0.08) * max(0.0, 1 - u) ** 1.5
    out[i0 + j] += a * hn[j]
for tt in (0.25, 0.7, 1.15, 1.6):
    i1 = i0 + int((tt + random.uniform(-0.05, 0.05)) * SR)
    for j in range(int(0.03 * SR)):
        if i1 + j < N:
            out[i1 + j] += 0.10 * math.sin(2 * math.pi * 3200 * j / SR) * math.exp(-j / (0.004 * SR))

# --- normalise, fade edges, write
peak = max(abs(x) for x in out) or 1
g = 0.85 / peak
fade = int(0.01 * SR)
path = os.path.expanduser("~/.local/share/sounds/jinn-cursor-burn.wav")
os.makedirs(os.path.dirname(path), exist_ok=True)
with wave.open(path, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    frames = bytearray()
    for i, x in enumerate(out):
        e = min(1, i / fade, (N - 1 - i) / fade)
        frames += struct.pack("<h", int(max(-1, min(1, x * g * e)) * 32767))
    w.writeframes(bytes(frames))
print(path)
