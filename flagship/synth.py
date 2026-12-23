"""shared instruments and effects for the flagship Reels: everything is synthesised, nothing sampled"""
import numpy as np, soundfile as sf
from scipy.signal import lfilter, fftconvolve, butter, sosfilt
SR = 48000; rng = np.random.default_rng(7)
class Bus:
    def __init__(s, T): s.N = int(T * SR); s.b = np.zeros((s.N + SR * 4, 2))
    def __call__(s, at, x, g=1.0, pan=0.0):
        i = int(max(0, at) * SR); e = min(len(s.b), i + len(x))
        if e > i: s.b[i:e, 0] += x[:e - i] * g * np.cos((pan + 1) * np.pi / 4) * 1.2; s.b[i:e, 1] += x[:e - i] * g * np.sin((pan + 1) * np.pi / 4) * 1.2
def tt(d): return np.arange(int(d * SR)) / SR
def nz(d): return rng.normal(0, 1, int(d * SR))
def bp(x, lo, hi): return sosfilt(butter(2, (lo, min(hi, 23000)), 'band', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
m2f = lambda m: 440 * 2 ** ((m - 69) / 12)
def bass(m, d=.5):
    f = m2f(m); t = tt(d + .12); s = sum(np.sin(2 * np.pi * f * k * t * (1 + .0004 * k * k)) * np.exp(-t * (2.6 + 2.1 * k)) / k ** 1.1 for k in range(1, 9)); s += lp(nz(d + .12), 900) * np.exp(-t * 90) * .7
    return s * np.minimum(1, t * 300) * np.minimum(1, (d + .12 - t) / .05)
def vib(m, d=1.6):
    f = m2f(m); t = tt(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 9)) * np.exp(-t * 2.4) * (1 + .18 * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t * 400)
def snap(): t = tt(.16); return bp(nz(.16), 1500, 5200) * (np.exp(-t * 60) + .5 * np.exp(-np.abs(t - .012) * 400))
def brush(d=.09): t = tt(d); return bp(nz(d), 5000, 13000) * np.exp(-t * 38)
def strs(ms, d, a=.8, r=.6, br=1400):
    t = tt(d); s = np.zeros(len(t))
    for m in ms:
        for det in (-.07, 0, .06): f = m2f(m + det); p = rng.uniform(0, 6); s += sum(np.sin(2 * np.pi * f * k * t + p * k + .25 * np.sin(2 * np.pi * 5 * t + p)) / k for k in range(1, 9))
    return lp(s, br) * np.minimum(1, t / a) * np.minimum(1, (d - t) / r) / len(ms)
def boom(g=1, f0=46, d=1.5): t = tt(d); return g * (np.sin(2 * np.pi * (f0 * t + 34 / 18 * (1 - np.exp(-t * 18)))) * np.exp(-t * 3.4) + lp(nz(d), 500) * np.exp(-t * 22) * .6)
def hit(d=.35, lo=200, hi=3000, k=26): t = tt(d); return bp(nz(d), lo, hi) * np.exp(-t * k)
def whoosh(d=.6, lo=300, hi=5000, pk=.6): t = tt(d); x = t / d; env = np.where(x < pk, (x / pk) ** 2.2, ((1 - x) / (1 - pk)) ** 1.4); a, b = bp(nz(d), lo, 1100), bp(nz(d), 900, hi); return (a * (1 - x) + b * x) * env
def riser(d): t = tt(d); x = t / d; return (bp(nz(d), 700, 7000) * x ** 2.4 * .5 + np.sin(2 * np.pi * (110 * t + 120 * t * t / d)) * x ** 2 * .22) * np.minimum(1, (d - t) / .015)
def metal(fs, d=1.6, k=3.2, det=.0): t = tt(d); return sum(np.sin(2 * np.pi * f * t * (1 + det * i)) * np.exp(-t * (k + i * .9)) / (1 + .35 * i) for i, f in enumerate(fs)) * np.minimum(1, t * 900)
KEYF = (1830, 2745, 4120, 5480, 7210)
def creak(d=.7, f=170, up=1.25): t = tt(d); ph = 2 * np.pi * np.cumsum(f * (1 + (up - 1) * t / d) * (1 + .05 * np.sin(2 * np.pi * 7 * t))) / SR; return bp(np.sign(np.sin(ph)) * (.5 + .5 * np.sin(2 * np.pi * 23 * t)) + nz(d) * .15, 250, 2600) * np.sin(np.pi * t / d) ** .6
def tick(): t = tt(.05); return bp(nz(.05), 2200, 7000) * np.exp(-t * 160) + .4 * np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 130)
def paper(d=.22): t = tt(d); return bp(nz(d), 1800, 9000) * np.sin(np.pi * t / d) * (.55 + .45 * np.sin(2 * np.pi * 31 * t))
def twang(m, d=.6, trem=0, br=.5):
    """spy guitar: plucked string with a spring-like shimmer"""
    f = m2f(m); n = int(d * SR); p = SR / f; k = int(p); x = np.zeros(n); x[:k] = rng.uniform(-1, 1, k); x[:k] = np.convolve(x[:k], np.ones(3) / 3, "same"); fr = p - k; a = np.zeros(k + 3); a[0] = 1; g = .9965; a[k] = -g * .5 * (1 - fr); a[k + 1] = -g * .5; a[k + 2] = -g * .5 * fr
    s = lfilter([1], a, x); t = tt(d)[:n]; s = np.tanh(1.6 * s / (np.abs(s).max() + 1e-9)); s = bp(s, 90, 4200); return s * (1 - trem * .5 * (1 + np.sin(2 * np.pi * 9 * t))) * np.minimum(1, (d - t) / .04)
def verb(x, d, g, hp=250):
    n = int(d * SR); ir = np.stack([rng.normal(0, 1, n), rng.normal(0, 1, n)], 1) * np.exp(-np.arange(n) / SR * 6.9 / d)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); s = np.stack([sosfilt(butter(2, hp, 'high', fs=SR, output='sos'), x[:, c]) for c in (0, 1)], 1); return x + g * np.stack([fftconvolve(s[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
def master(voice, mus, fx, out, T):
    N = int(T * SR); m, f = verb(mus.b, 1.1, .16), verb(fx.b, 1.6, .20); v, sr = sf.read(voice); v = v if v.ndim == 1 else v.mean(1); assert sr == SR
    vo = np.zeros(len(m)); vo[:min(len(v), len(vo))] = v[:len(vo)]; vo *= .80 / np.abs(vo).max(); env = np.minimum(1, np.sqrt(lfilter([.0009], [1, -.9991], vo ** 2)) / .10); duck = (1 - .52 * lfilter([.0006], [1, -.9994], env))[:, None]
    x = (vo[:, None] + m * .62 * duck + f * .60 * (1 - .30 * (1 - duck) / .52))[:N]; x[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]; x = np.tanh(x * 1.15) / np.tanh(1.15) * .84; sf.write(out, x.astype(np.float32), SR)
    r = lambda y: round(20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9), 1); print("voice", r(vo[:N]), "music", r(m[:N] * .62 * duck[:N]), "fx", r(f[:N] * .6), "peak", round(np.abs(x).max(), 3))
