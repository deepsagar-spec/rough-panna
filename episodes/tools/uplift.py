import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt, fftconvolve
# Uplifting second half: bright piano chords on the offbeat, warm bass, glockenspiel hook,
# soft claps and shaker. C major, I-V-vi-IV, 104 bpm. Ends on a long rolled chord at RING.
SR = 44100; D = float(sys.argv[2]); RING = float(sys.argv[3]); N = int(SR * D)
DRUMS = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
rng = np.random.default_rng(12)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def env(n, a, d):
    t = np.arange(n) / SR
    e = np.exp(-t * d) * np.minimum(1, t / a)
    e[-min(n, 1500):] *= np.linspace(1, 0, min(n, 1500))
    return e
def piano(m, dur, vel, dec=2.2):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + .45*np.sin(4*np.pi*f*t)*np.exp(-t*4) + .2*np.sin(6*np.pi*f*t)*np.exp(-t*7)
    return s * env(n, .005, dec) * vel
def glock(m, dur, vel):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9) + .15*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*16)
    return s * env(n, .002, 3.2) * vel
def bass(m, dur, vel):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + .25*np.sin(4*np.pi*f*t)
    return s * env(n, .01, 1.6) * vel
mix = np.zeros(N)
def put(sig, at, g=1):
    i = int(at * SR)
    if i >= N or at < 0: return
    j = min(N, i + len(sig)); mix[i:j] += sig[:j - i] * g
bpm = 104; b = 60 / bpm
prog = [(36, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
hook = [(76, 0), (79, 1), (81, 1.5), (79, 2.5), (76, 3), (74, 3.5)]
hook2 = [(72, 0), (74, 1), (76, 1.5), (74, 2.5), (72, 3)]
t = 0.0; bar = 0
while t < RING - 0.2:
    bs, ch = prog[bar % 4]
    put(bass(bs, b * 1.8, .55), t); put(bass(bs, b * 1.8, .45), t + 2 * b)
    for k in range(4):  # offbeat chord stabs
        for m in ch: put(piano(m, b * .9, .16, 3.5), t + k * b + b / 2 + rng.normal(0, .004))
    put(piano(ch[0] - 12, b * 3.5, .14, 1.2), t)
    if t >= DRUMS * 0.5:
        for m, off in (hook if bar % 2 else hook2): put(glock(m + 12 if bar >= 5 else m, b * 1.2, .16), t + off * b)
    # rhythm: kick 1&3, clap 2&4, shaker 8ths, from the DRUMS time on
    if t >= DRUMS - 0.05:
        for k in range(8):
            sh = sosfilt(butter(2, [6000, 12000], 'band', fs=SR, output='sos'), rng.standard_normal(int(.06 * SR))) * np.exp(-np.arange(int(.06 * SR)) / SR * 70)
            put(sh, t + k * b / 2, .05 if k % 2 == 0 else .08)
        for k in (0, 2):
            tk = np.arange(int(.22 * SR)) / SR
            put(np.sin(2 * np.pi * np.cumsum(55 + 80 * np.exp(-tk * 35)) / SR) * np.exp(-tk * 16), t + k * b, .32)
        for k in (1, 3):
            tc = np.arange(int(.15 * SR)) / SR
            cl = sosfilt(butter(2, [900, 4000], 'band', fs=SR, output='sos'), rng.standard_normal(len(tc))) * np.exp(-tc * 28)
            put(cl, t + k * b, .16)
    t += 4 * b; bar += 1
# final rolled chord ringing into the last page
for j, m in enumerate([36, 48, 55, 64, 67, 72, 76, 79]):
    put(piano(m, D - RING + .2, .2 if j < 2 else .12, .55), RING + j * .08)
put(glock(84, 2.5, .12), RING + .7)
ir = rng.standard_normal(int(1.8 * SR)) * np.exp(-np.linspace(0, 7, int(1.8 * SR)))
ir = sosfilt(butter(2, 6000, 'low', fs=SR, output='sos'), ir)
wet = fftconvolve(mix, ir)[:N]
mix = mix / (np.max(np.abs(mix)) + 1e-9) + .2 * wet / (np.max(np.abs(wet)) + 1e-9)
f = np.ones(N); k = int(1.5 * SR); f[-k:] = np.linspace(1, 0, k); mix *= f
mix = mix / np.max(np.abs(mix)) * .85
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', sys.argv[1]], input=(mix * 32767).astype(np.int16).tobytes(), check=True)
