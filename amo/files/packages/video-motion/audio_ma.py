#!/usr/bin/env python3
"""Music bed + SFX + ducked voice mix for the Mr Abdelaal sample."""
import numpy as np, json, wave, subprocess

SR = 48000
SC = json.load(open('/workspace/amo/ma/scenes_ma.json', encoding='utf-8'))
DUR = SC['DUR']
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)

def lp(x, k):
    k = max(2, int(k)); w = np.hanning(k); w /= w.sum()
    return np.convolve(x, w, mode='same')

def read_wav(p):
    with wave.open(p, 'rb') as f:
        n = f.getnframes(); ch = f.getnchannels(); sw = f.getsampwidth(); sr = f.getframerate()
        raw = f.readframes(n)
    assert sw == 2
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        idx = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
        a = np.interp(idx, np.arange(len(a)), a).astype(np.float32)
    return a

voice = read_wav('/workspace/amo/ma/voice.wav')
if len(voice) < N: voice = np.pad(voice, (0, N - len(voice)))
voice = voice[:N]

# ---------------- music bed
bed = np.zeros(N, dtype=np.float32)
for f0, amp in ((55.0, 0.30), (82.5, 0.16), (110.0, 0.13), (164.81, 0.06)):
    for det in (-0.4, 0.5):
        lfo = 0.75 + 0.25 * np.sin(2 * np.pi * (0.055 + f0 * 0.0004) * t + f0)
        bed += amp * np.sin(2 * np.pi * (f0 + det) * t) * lfo
bed = lp(bed, 400)
# airy pad
pad = np.zeros(N, dtype=np.float32)
for f0, a0 in ((220.0, 0.045), (330.0, 0.030), (440.0, 0.020)):
    for det in (-0.7, 0.0, 0.8):
        pad += a0 * np.sin(2 * np.pi * (f0 + det) * t + rng.uniform(0, 6.28))
pad = lp(pad, 260)
pad *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.035 * t) ** 2
bed = bed + pad
# soft heartbeat
beat = np.zeros(N, dtype=np.float32)
for k in range(int(DUR / 1.0)):
    t0 = 0.35 + k * 1.0
    i0 = int(t0 * SR); L = int(0.28 * SR)
    if i0 + L > N: break
    tt = np.arange(L) / SR
    e = np.exp(-tt * 13.0)
    beat[i0:i0 + L] += (0.16 * np.sin(2 * np.pi * 62 * tt) * e).astype(np.float32)
bed = bed * 0.85 + beat
bed *= np.clip(np.minimum(t / 1.6, (DUR - t) / 1.8), 0, 1) ** 0.9
bed = np.tanh(bed * 1.1) * 0.55

# ---------------- SFX
sfx = np.zeros(N, dtype=np.float32)
def whoosh(t0, dur=0.55, amp=0.30):
    i0 = int(t0 * SR); L = int(dur * SR)
    if i0 < 0 or i0 + L > N: return
    tt = np.arange(L) / SR
    n = rng.normal(0, 1, L).astype(np.float32)
    n = lp(n, 26) - lp(n, 140) * 0.6
    e = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 1.7
    sfx[i0:i0 + L] += (n * e * amp * 3.0).astype(np.float32)
def tick(t0, amp=0.22):
    i0 = int(t0 * SR); L = int(0.09 * SR)
    if i0 < 0 or i0 + L > N: return
    tt = np.arange(L) / SR
    e = np.exp(-tt * 55.0)
    sfx[i0:i0 + L] += (amp * np.sin(2 * np.pi * 1500 * tt) * e).astype(np.float32)
def thump(t0, amp=0.34):
    i0 = int(t0 * SR); L = int(0.42 * SR)
    if i0 < 0 or i0 + L > N: return
    tt = np.arange(L) / SR
    e = np.exp(-tt * 9.0)
    sfx[i0:i0 + L] += (amp * np.sin(2 * np.pi * (70 - 30 * tt / 0.42) * tt) * e).astype(np.float32)

for k in ('B', 'C', 'D', 'E1', 'E2', 'F'):
    whoosh(SC[k][0] - 0.12)
thump(SC['B'][0] - 0.02, 0.30)
thump(SC['F'][0] - 0.02, 0.26)
cd0, cd1 = SC['cd']
for i in range(3):
    tick(cd0 + i * (cd1 - cd0) / 3.0, 0.20)
tick(SC['t_aini'], 0.26)

# ---------------- duck bed under voice
env = np.abs(voice)
k = int(0.20 * SR)
env = np.convolve(env, np.ones(k) / k, mode='same').astype(np.float32)
env = np.clip(env / (np.percentile(env[env > 0.001], 92) + 1e-6), 0, 1)
duck = 1.0 - 0.62 * np.clip(env * 2.6, 0, 1)
bed = bed * duck

mix = voice * 1.0 + bed * 0.42 + sfx * 0.55
mix = np.tanh(mix * 1.05) * 0.92
peak = np.max(np.abs(mix))
if peak > 0.89: mix *= 0.89 / peak

st = np.stack([mix, np.roll(mix, 0)], axis=1)
st = np.stack([mix, mix * 0.985 + np.concatenate([np.zeros(140, np.float32), mix[:-140]]) * 0.015], axis=1)
out = np.clip(st, -1, 1)
with wave.open('/workspace/amo/ma/mix_ma_raw.wav', 'wb') as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((out * 32767).astype(np.int16).tobytes())
print('raw written', DUR)
