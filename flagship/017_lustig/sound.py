"""Original score (sneaky heist bass, snaps, vibes) and sound effects, all synthesised here. The voice stays dry."""
import numpy as np, soundfile as sf, sys, os
from scipy.signal import lfilter, fftconvolve, butter, sosfilt
SR = 48000; T = 67.3; N = int(T * SR); rng = np.random.default_rng(7); HERE = os.path.dirname(os.path.abspath(__file__))
mus = np.zeros((N + SR * 4, 2)); fx = np.zeros((N + SR * 4, 2))
def put(b, at, s, g=1.0, pan=0.0):
    i = int(max(0, at) * SR); e = min(len(b), i + len(s)); b[i:e, 0] += s[:e - i] * g * np.cos((pan + 1) * np.pi / 4) * 1.2; b[i:e, 1] += s[:e - i] * g * np.sin((pan + 1) * np.pi / 4) * 1.2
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
C = dict(S01=0, S02=3.2333, S03=6.6, S04=11.7, S05=16.4333, S06=19.9333, S07=24.1, S08=29.3667, S09=32.7667, S10=35.7, S11=39.0667, S12=40.9333, S13=42.9, S14=49.4667, S15=55.0, S16=58.8333, S17=64.2)
# ---------------- score, D minor ----------------
B = 60 / 116
def groove(t0, t1, g=1.0, vibes=True, start=0):
    line = [38, 41, 43, 44, 45, 44, 43, 41, 38, 36, 34, 36, 37, 33, 36, 37]; mel = {2: 77, 2.67: 74, 5: 80, 5.67: 77, 10: 74, 10.67: 70, 13: 73, 14.67: 76}; i = start; t = t0
    while t < t1 - .08:
        put(mus, t, bass(line[i % 16] , B * .92), .50 * g); 
        if i % 4 == 3: put(mus, t + B * .667, bass(line[i % 16] - 1, B * .3), .30 * g)
        if i % 2 == 1: put(mus, t, snap(), .42 * g, .15)
        put(mus, t, brush(), .10 * g, -.35)
        if i % 2 == 1: put(mus, t + B * .667, brush(.06), .08 * g, -.35)
        if vibes:
            for k, m in mel.items():
                if int(k) == i % 16: put(mus, t + (k - int(k)) * B, vib(m), .13 * g, .4)
        t += B; i += 1
put(mus, 0, boom(1.2), .8); put(mus, 0, strs((38, 50, 57), 3.4, .02, .5), .085); put(mus, 3.2, strs((37, 49, 56, 61), 3.4, .5, .25), .085)
for k in range(6): put(mus, 3.35 + k * .52, boom(.5, 40, .5), .42)
put(mus, 5.4, riser(1.2), .20)
groove(C["S03"], C["S06"] + 2.62); groove(C["S07"], C["S10"], start=8)
for a, b, ch in ((C["S08"], C["S09"], (50, 57, 62, 65)), (C["S09"], C["S10"], (49, 55, 58, 64))): put(mus, a, strs(ch, b - a, .6, .2), .055)
t = C["S10"]                                             # arrest: clock and pulse, then the floor drops out for the key
while t < 42.0: put(mus, t, tick(), .20, .3 if int(t * 4) % 2 else -.3); put(mus, t, bass(26, .2), .30); t += B / 2
put(mus, C["S10"], strs((38, 44, 50, 53), 5.6, 1.5, .3, 1800), .075); put(mus, 42.1, vib(86, 2.2), .10); put(mus, 42.1, vib(93, 2.2), .05, .4)
put(mus, C["S13"], strs((38, 45, 50), 2.3, .5, .2), .07); put(mus, 43.6, riser(1.42), .22); put(mus, 45.02, boom(1), .7); put(mus, 45.02, strs((38, 45, 50, 54, 57, 62), 4.5, .05, 1.2, 2600), .10)
for i, m in enumerate((74, 78, 81, 86, 90)): put(mus, 45.02 + i * .07, vib(m, 2), .10, -.5 + .25 * i)
groove(C["S14"], C["S15"], 1.0, start=0)
put(mus, C["S15"], strs((26, 38, 45, 50), 3.9, .3, .4, 900), .15); put(mus, C["S15"], boom(1), .6)
put(mus, C["S16"], strs((38, 50, 53, 57), 2.75, .6, .06, 1500), .085); put(mus, 61.0, riser(.60), .16)
KEYHIT = C["S16"] + 2.78
put(mus, KEYHIT, boom(1.5, 40, 2.2), .95); put(mus, KEYHIT, strs((26, 38, 45, 49, 53), 2.7, .03, .8, 1700), .12)
groove(C["S17"], 66.55, .9, vibes=False); put(mus, 66.55, bass(38, .7), .5); put(mus, 66.3, riser(1.0), .18)
# ---------------- effects ----------------
t = tt(T); air = lp(nz(T), 420) * .020; put(fx, 0, air)
E = lambda sh, x: C[sh] + x
put(fx, .05, creak(.8, 150), .10); put(fx, .95, creak(.8, 170, .8), .08); put(fx, E("S01", 1.75), whoosh(.9), .34)
put(fx, E("S02", -.15), whoosh(.5), .22); put(fx, E("S02", .05), metal(KEYF, 2.2, 2.0), .10, .2); put(fx, E("S02", 2.1), metal(KEYF, 1.4, 3), .05, -.3)
put(fx, E("S03", 0), boom(1.1), .75); put(fx, E("S03", 1.5), whoosh(1.2, 200, 3500), .32)
for i in range(16): put(fx, E("S03", 2.0 + rng.uniform(0, 3)), hit(.08, 1500, 6000, 70), .10, rng.uniform(-.8, .8))
put(fx, E("S03", 2.6), creak(1.2, 95, 1.3), .10)
put(fx, E("S04", .33), boom(.7, 60, .5), .7); put(fx, E("S04", .33), hit(.2, 200, 2500, 40), .5); put(fx, E("S04", 1.0), whoosh(.9), .24)
for i in range(4): put(fx, E("S04", 1.6 + .16 * i), paper(.3), .26, (-.5, -.3, .3, .5)[i])
for d, g in ((.12, 1.2), (.46, 1.0)): put(fx, E("S05", d), boom(g, 42), .95); put(fx, E("S05", d), metal((210, 337, 521, 790, 1210), 1.3, 4), .17); put(fx, E("S05", d), hit(.5, 300, 4000, 14), .22)
for i, d in enumerate((1.72, 1.95, 2.15, 2.32, 2.52)): put(fx, E("S05", d), whoosh(.18, 600, 6000), .18); put(fx, E("S05", d + .14), hit(.07, 400, 2600, 60), .40, (-.6, .6, -.3, .35, 0)[i])
for k in range(18): put(fx, E("S06", .10 + .105 * k + .17), hit(.12, 150, 1800, 38), .34, rng.uniform(-.4, .4)); put(fx, E("S06", .10 + .105 * k + .17), paper(.08), .12)
put(fx, E("S06", 2.63), hit(.25, 120, 1800, 24), .9); put(fx, E("S06", 2.70), tick(), .5, -.3); put(fx, E("S06", 2.74), tick(), .5, .3)
put(fx, E("S06", 3.20), whoosh(.5, 200, 3000, .15), .75); put(fx, E("S06", 3.20), boom(.6, 70, .4), .5); put(fx, E("S06", 4.0), hit(.12, 150, 1200, 40), .4)
put(fx, E("S07", .75), tick(), .3); put(fx, E("S07", 1.35), hit(.1, 200, 900, 40), .3)
def wah(m, d): t = tt(d); f = m2f(m) * (1 - .03 * t / d); s = lp(np.sign(np.sin(2 * np.pi * np.cumsum(f * np.ones(len(t))) / SR)), 1100); return bp(s, 250, 1300) * (.55 + .45 * np.sin(2 * np.pi * 3.2 * t - 1.2)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .08)
for d, m, l in ((1.0, 53, .26), (1.28, 52, .26), (1.56, 51, .62)): put(fx, E("S07", d), wah(m, l), .15)
for i in range(5): put(fx, E("S07", 2.38 + .17 * i), hit(.07, 500, 3000, 60), .22, .7 - .1 * i)
put(fx, E("S07", 2.45), whoosh(.6), .22); put(fx, E("S07", 3.85), boom(.7, 60, .6), .6); put(fx, E("S07", 3.85), creak(.5, 200), .12)
for d in (4.05, 4.13): put(fx, E("S07", d), metal((2093, 3136, 4186, 6270), 1.1, 4), .13, .2)
x = 0
while x < 3.3: put(fx, E("S08", x), hit(.16, 90, 900, 30), .55); put(fx, E("S08", x + .15), hit(.1, 900, 5000, 45), .22, .3); put(fx, E("S08", x + .22), paper(.12), .20, -.2); x += .31
put(fx, E("S08", 0), bp(nz(3.4), 70, 260) * .5, .25); put(fx, E("S08", .8), whoosh(1.1, 200, 3500), .22)
for i in range(26): put(fx, E("S09", rng.uniform(0, 2.8)), paper(rng.uniform(.12, .3)), .11, rng.uniform(-.9, .9))
put(fx, E("S09", -.1), whoosh(1.0, 200, 3000, .3), .26); put(fx, E("S09", 1.0), creak(1.9, 62, .7), .38); put(fx, E("S09", 1.2), metal((98, 151, 233, 377), 1.8, 1.2, .002), .15)
sr = tt(3.2); f = 640 + 260 * np.sin(2 * np.pi * .62 * sr - 1.2); put(fx, E("S10", .1), lp(np.sin(2 * np.pi * np.cumsum(f) / SR), 1500) * np.minimum(1, sr / .8) * np.minimum(1, (3.2 - sr) / .4), .060, -.4)
for i in range(7): put(fx, E("S10", .1 + .2 * i), hit(.07, 700, 3200, 60), .22)
for s, a in ((-.8, 1.1), (.8, 1.3)):
    for i in range(6): put(fx, E("S10", a + .09 * i), hit(.07, 300, 2200, 55), .34, s * (1 - i * .1))
put(fx, E("S10", 1.76), boom(.9), .75); put(fx, E("S10", 1.7), whoosh(.3), .3); put(fx, E("S10", 1.98), hit(.2, 120, 1200, 26), .45)
for d in (.02, .06): put(fx, E("S11", d), tick(), .6)
put(fx, E("S11", .10), whoosh(.55, 200, 3500, .3), .4); put(fx, E("S11", 1.2), hit(.25, 100, 900, 18), .4)
put(fx, E("S12", .02), creak(.35, 120), .14); put(fx, E("S12", .30), hit(.12, 120, 900, 40), .4); put(fx, E("S12", .62), whoosh(.7, 600, 7000, .5), .2); put(fx, E("S12", 1.10), metal(KEYF, 2.4, 1.8), .16)
put(fx, E("S13", .1), whoosh(1.0, 200, 3500), .24); put(fx, E("S13", 1.0), metal((1430, 2210, 3170), .3, 18), .30); put(fx, E("S13", .98), hit(.1, 900, 5000, 50), .3)
for d in (1.35, 1.62): put(fx, E("S13", d), hit(.08, 500, 4500, 60), .7); put(fx, E("S13", d), metal((620, 1010, 1730), .25, 20), .25)
put(fx, E("S13", 2.10), creak(.55, 330, 1.5), .22); put(fx, E("S13", 2.62), metal((310, 497, 803), .7, 7), .16)
for i in range(6): q = tt(.17); put(fx, E("S14", .5 + .74 * i + (.1 if i % 2 else 0)), bp(np.sin(2 * np.pi * np.cumsum(1500 + 900 * np.sin(np.pi * q / .17)) / SR) + nz(.17) * .2, 900, 4200) * np.sin(np.pi * q / .17), .085, .3)
put(fx, E("S14", 0), bp(nz(5.5), 250, 900) * (.6 + .4 * np.sin(2 * np.pi * .4 * tt(5.5))), .055); put(fx, E("S14", .1), whoosh(.9, 200, 3000), .2); put(fx, E("S14", 2.35), whoosh(.9, 200, 3000), .26)
fh = tt(1.9); put(fx, E("S15", .15), lp(sum(np.sin(2 * np.pi * 87 * k * fh) / k for k in range(1, 7)), 600) * np.minimum(1, fh / .15) * np.minimum(1, (1.9 - fh) / .5), .17); put(fx, E("S15", 0), lp(nz(3.8), 700) * (.6 + .4 * np.sin(2 * np.pi * .35 * tt(3.8))), .15)
put(fx, E("S15", 2.55), whoosh(.3), .4); put(fx, E("S15", 2.76), boom(1.3, 44), .95); put(fx, E("S15", 2.76), metal((233, 389, 611, 947, 1490, 2230), 2.4, 2.4), .34); put(fx, E("S15", 2.92), metal((233, 389, 611, 947), 1, 6), .14)
put(fx, E("S16", .3), creak(1.0, 210, .8), .08); put(fx, KEYHIT, metal(KEYF, 2.8, 1.6), .26, .3); put(fx, KEYHIT, metal((523, 841, 1330, 2010), 2.2, 2.2), .22); put(fx, KEYHIT - .5, whoosh(.5, 500, 7000, .95), .30); put(fx, KEYHIT + .15, creak(.8, 260, .7), .12)
put(fx, E("S17", -.1), whoosh(.5), .24); put(fx, E("S17", .12), hit(.08, 300, 2500, 50), .4); put(fx, E("S17", 1.8), whoosh(1.2, 300, 6000, .9), .34)
# ---------------- mix ----------------
def verb(x, d, g, hp=250):
    n = int(d * SR); ir = np.stack([rng.normal(0, 1, n), rng.normal(0, 1, n)], 1) * np.exp(-np.arange(n) / SR * 6.9 / d)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); s = np.stack([sosfilt(butter(2, hp, 'high', fs=SR, output='sos'), x[:, c]) for c in (0, 1)], 1); return x + g * np.stack([fftconvolve(s[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
mus, fx = verb(mus, 1.1, .16), verb(fx, 1.6, .20)
v, sr0 = sf.read(os.path.join(HERE, "voice.flac")); v = v if v.ndim == 1 else v.mean(1); assert sr0 == SR
vo = np.zeros(len(mus)); vo[:min(len(v), len(vo))] = v[:len(vo)]; vo *= .80 / np.abs(vo).max()
env = np.sqrt(lfilter([.0009], [1, -.9991], vo ** 2)); env = np.minimum(1, env / .10); duck = 1 - .52 * lfilter([.0006], [1, -.9994], env)
mix = vo[:, None] * 1.0 + mus * .62 * duck[:, None] + fx * .60 * (1 - .30 * (1 - duck[:, None]) / .52); mix = mix[:N]; mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]
mix = np.tanh(mix * 1.15) / np.tanh(1.15) * .84; out = sys.argv[1]; sf.write(out, mix.astype(np.float32), SR)
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print("voice", round(rms(vo[:N]), 1), "music", round(rms(mus[:N] * .62 * duck[:N, None]), 1), "fx", round(rms(fx[:N] * .6), 1), "peak", np.abs(mix).max())
