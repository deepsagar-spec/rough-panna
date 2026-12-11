"""Original uplifting backing track plus pencil and page-flip sounds.

make_track(D, ring, swell)  -> mono float array at 44.1 kHz
  D      total length in seconds
  ring   time the final page starts: the music resolves on a long chord here
  swell  time the drums and claps come in (the lift)
make_fx(D, reveals, flips) -> pencil scratches during sketch reveals + paper swooshes at flips
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100


def _hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def _env(n, a, d):
    t = np.arange(n) / SR
    e = np.exp(-t * d) * np.minimum(1, t / a)
    k = min(n, 1500)
    e[-k:] *= np.linspace(1, 0, k)
    return e


def make_track(D, ring, swell, seed=12):
    rng = np.random.default_rng(seed)
    N = int(SR * D)
    mix = np.zeros(N)

    def put(sig, at, g=1.0):
        i = int(at * SR)
        if i >= N or at < 0:
            return
        j = min(N, i + len(sig))
        mix[i:j] += sig[:j - i] * g

    def piano(m, dur, vel, dec=2.2):
        n = int(dur * SR); t = np.arange(n) / SR; f = _hz(m)
        s = np.sin(2*np.pi*f*t) + .45*np.sin(4*np.pi*f*t)*np.exp(-t*4) + .2*np.sin(6*np.pi*f*t)*np.exp(-t*7)
        return s * _env(n, .005, dec) * vel

    def glock(m, dur, vel):
        n = int(dur * SR); t = np.arange(n) / SR; f = _hz(m)
        s = np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9) + .15*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*16)
        return s * _env(n, .002, 3.2) * vel

    def bass(m, dur, vel):
        n = int(dur * SR); t = np.arange(n) / SR; f = _hz(m)
        return (np.sin(2*np.pi*f*t) + .25*np.sin(4*np.pi*f*t)) * _env(n, .01, 1.6) * vel

    b = 60 / 104
    prog = [(36, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
    hook = [(76, 0), (79, 1), (81, 1.5), (79, 2.5), (76, 3), (74, 3.5)]
    hook2 = [(72, 0), (74, 1), (76, 1.5), (74, 2.5), (72, 3)]
    t = 0.0; bar = 0
    while t < ring - 0.2:
        bs, ch = prog[bar % 4]
        put(bass(bs, b * 1.8, .55), t); put(bass(bs, b * 1.8, .45), t + 2 * b)
        for k in range(4):
            for m in ch:
                put(piano(m, b * .9, .16, 3.5), t + k * b + b / 2 + rng.normal(0, .004))
        put(piano(ch[0] - 12, b * 3.5, .14, 1.2), t)
        if t >= swell * 0.5:
            for m, off in (hook if bar % 2 else hook2):
                put(glock(m + 12 if t >= swell + 6 else m, b * 1.2, .16), t + off * b)
        if t >= swell - 0.05:
            for k in range(8):
                n = int(.06 * SR)
                sh = sosfilt(butter(2, [6000, 12000], 'band', fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-np.arange(n) / SR * 70)
                put(sh, t + k * b / 2, .05 if k % 2 == 0 else .08)
            for k in (0, 2):
                tk = np.arange(int(.22 * SR)) / SR
                put(np.sin(2 * np.pi * np.cumsum(55 + 80 * np.exp(-tk * 35)) / SR) * np.exp(-tk * 16), t + k * b, .32)
            for k in (1, 3):
                tc = np.arange(int(.15 * SR)) / SR
                cl = sosfilt(butter(2, [900, 4000], 'band', fs=SR, output='sos'), rng.standard_normal(len(tc))) * np.exp(-tc * 28)
                put(cl, t + k * b, .16)
        t += 4 * b; bar += 1
    for j, m in enumerate([36, 48, 55, 64, 67, 72, 76, 79]):
        put(piano(m, D - ring + .2, .2 if j < 2 else .12, .55), ring + j * .08)
    put(glock(84, 2.5, .12), ring + .7)
    n = int(1.8 * SR)
    ir = sosfilt(butter(2, 6000, 'low', fs=SR, output='sos'), rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n)))
    wet = fftconvolve(mix, ir)[:N]
    mix = mix / (np.max(np.abs(mix)) + 1e-9) + .2 * wet / (np.max(np.abs(wet)) + 1e-9)
    f = np.ones(N); k = int(1.5 * SR); f[-k:] = np.linspace(1, 0, k)
    mix *= f
    # quiet start, lifting over 2.2 s at the swell
    t = np.arange(N) / SR
    vol = np.where(t < swell - 0.8, 0.38, np.where(t < swell + 1.4, 0.38 + 0.62 * (t - (swell - 0.8)) / 2.2, 1.0))
    mix *= vol
    return mix / np.max(np.abs(mix)) * .85


def make_fx(D, reveals, flips, seed=9):
    rng = np.random.default_rng(seed)
    N = int(SR * D); t = np.arange(N) / SR
    gate = np.zeros(N)
    for a, b, g in reveals:
        gate[(t >= a) & (t <= b)] = g
    k = int(0.03 * SR)
    gate = np.convolve(gate, np.ones(k) / k, 'same')
    noise = sosfilt(butter(2, [2500, 6500], 'band', fs=SR, output='sos'), rng.standard_normal(N))
    # short, irregular pencil strokes (not a steady hiss), kept quiet under the music
    stroke = np.zeros(N); pos = 0
    while pos < N:
        L = int(SR * rng.uniform(0.06, 0.16)); gap = int(SR * rng.uniform(0.02, 0.07))
        stroke[pos:pos + L] = np.hanning(L)[:max(0, min(L, N - pos))]
        pos += L + gap
    x = noise * gate * stroke * 0.016
    for st in flips:
        n = int(0.7 * SR); tt = np.arange(n) / SR
        lo = sosfilt(butter(2, [400, 3500], 'band', fs=SR, output='sos'), rng.standard_normal(n))
        e = np.sin(np.pi * np.clip(tt / 0.62, 0, 1)) ** 2
        snap = np.zeros(n); k = int(0.56 * SR)
        snap[k:k + 900] = rng.standard_normal(900) * np.exp(-np.arange(900) / 120)
        snap = sosfilt(butter(2, [1500, 6000], 'band', fs=SR, output='sos'), snap)
        i = int(st * SR); m = max(0, min(n, N - i))
        x[i:i + m] += (lo * e * 0.07 + snap * 0.035)[:m]
    return x
