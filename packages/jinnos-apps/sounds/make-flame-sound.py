#!/usr/bin/python3 -I
"""Synthesize the JinnOS flame sound (no samples, no numpy) -> ~/.local/share/sounds/jinn-flame.wav
Timeline matches jinn-flame.py: ignition whoomp ~0.35 s, fire roar + crackles to ~3.4 s, smoke hiss fading by 4.7 s."""
import math, os, random, struct, wave
random.seed(7)
SR = 48000
DUR = 4.8
N = int(SR * DUR)
out = [0.0] * N

def env_burn(t):           # same shape as the flame's burn() curve
    if t < 0.35: return 0.0
    if t < 0.55: return 1.6 * (t - 0.35) / 0.2
    if t < 0.75: return 1.6 - 0.6 * (t - 0.55) / 0.2
    if t < 2.9: return 1.0
    return max(0.0, 1 - (t - 2.9) / 0.6)

# --- 1. ignition whoomp: low-passed noise with a sweeping cutoff + a low thump
lp = 0.0
for i in range(int(0.30 * SR), int(1.3 * SR)):
    t = i / SR - 0.33
    if t < 0: continue
    a = (min(1, t / 0.04)) * math.exp(-t / 0.22)
    fc = 300 + 2500 * math.exp(-t / 0.15)
    k = 1 - math.exp(-2 * math.pi * fc / SR)
    lp += k * (random.uniform(-1, 1) - lp)
    thump = math.sin(2 * math.pi * (55 - 20 * min(t, 0.3)) * t) * math.exp(-t / 0.12)
    out[i] += 0.9 * a * lp * 3.0 + 0.6 * thump * (1 if t < 0.5 else 0)

# --- 2. fire roar: brown-ish noise, flickering amplitude, follows the burn envelope
lp1 = lp2 = 0.0; flick = 1.0; ft = 1.0
for i in range(N):
    t = i / SR
    e = env_burn(t)
    if e <= 0 and t > 1: continue
    if i % 480 == 0: ft = random.uniform(0.55, 1.25)
    flick += 0.002 * (ft - flick)
    w = random.uniform(-1, 1)
    lp1 += 0.06 * (w - lp1)                  # ~460 Hz
    lp2 += 0.012 * (w - lp2)                 # ~90 Hz rumble
    out[i] += min(e, 1.2) * flick * (0.55 * lp1 * 2.2 + 0.5 * lp2 * 5)

# --- 3. crackles and pops (Poisson events while burning)
t = 0.45
while t < 3.4:
    rate = 14 * max(env_burn(t), 0.15)
    t += random.expovariate(rate)
    if t >= 3.4: break
    big = random.random() < 0.18
    amp = random.uniform(0.35, 0.8) * (1.6 if big else 1.0) * max(env_burn(t), 0.3)
    start = int(t * SR)
    length = int(SR * (random.uniform(0.010, 0.030) if big else random.uniform(0.002, 0.010)))
    f0 = random.uniform(1400, 3200)
    prev = 0.0
    for j in range(length * 4):
        if start + j >= N: break
        d = math.exp(-j / length)
        n = random.uniform(-1, 1)
        click = (n - prev) * 0.7; prev = n           # high-passed noise = sharp snap
        ring = math.sin(2 * math.pi * f0 * j / SR) * 0.6 if big else 0.0
        out[start + j] += amp * d * (click + ring)
    # a few tiny follow-up ticks (wood splitting)
    for _ in range(random.randint(0, 3)):
        s2 = start + int(SR * random.uniform(0.004, 0.03))
        for j in range(int(SR * 0.002)):
            if s2 + j < N: out[s2 + j] += amp * 0.4 * random.uniform(-1, 1) * math.exp(-j / 30)

# --- 4. smoke hiss: soft high-passed noise rising then fading
prev = 0.0; hp = 0.0
for i in range(int(0.7 * SR), N):
    t = i / SR
    e = min(1, (t - 0.7) / 0.8) * max(0.0, 1 - max(0, t - 3.0) / 1.7)
    n = random.uniform(-1, 1)
    hp = 0.85 * (hp + n - prev); prev = n
    out[i] += 0.07 * e * hp

# --- fade out, normalise, soft-clip, write
for i in range(int(4.5 * SR), N):
    out[i] *= max(0.0, 1 - (i / SR - 4.5) / 0.3)
peak = max(abs(x) for x in out) or 1
g = 0.75 / peak
data = b"".join(struct.pack("<h", int(32767 * math.tanh(x * g * 1.2) / math.tanh(1.2))) for x in out)
dst = os.path.expanduser("~/.local/share/sounds/jinn-flame.wav")
os.makedirs(os.path.dirname(dst), exist_ok=True)
with wave.open(dst, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data)
print("wrote", dst)
