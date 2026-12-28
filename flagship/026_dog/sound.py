"""a sly little gavotte for harpsichord, pizzicato and bass, with a whistled tune for the dog, plus effects. All original, all synthesised."""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); from synth import *
J = json.load(open(H + "/timing.json")); T = J["total"]; C = {k: v[0] / 30 for k, v in J["cuts"].items()}; M, X = Bus(T), Bus(T); E = lambda s, t, x, g=1, p=0: X(C[s] + t, x, g, p)
def clar(m, d, sl=0):                                        # clarinet: odd harmonics, soft edge, optional slide in
    t = tt(d); f = m2f(m) * 2 ** (-(sl / 12) * np.exp(-t * 16)) * (1 + .004 * np.sin(2 * np.pi * 5.3 * t) * np.minimum(1, t * 3)); ph = 2 * np.pi * np.cumsum(f) / SR
    return lp(sum(np.sin(ph * h) * a for h, a in ((1, 1), (2, .06), (3, .42), (5, .20), (7, .09), (9, .04))) + nz(d) * .02, 4200) * np.minimum(1, t / .025) * np.minimum(1, np.maximum(0, d - t) / .05) * .45
def pizz(m, d=.45): t = tt(d); return sum(np.sin(2 * np.pi * m2f(m) * h * t) * np.exp(-t * (9 + 4 * h)) / h for h in range(1, 6)) * np.minimum(1, t / .003)
B = 60 / 138; SW = .64
WB = [(45, 48, 52, 51), (50, 53, 57, 56), (52, 50, 47, 44), (45, 52, 50, 47), (41, 45, 48, 47), (46, 45, 43, 42), (40, 44, 47, 50), (45, 40, 43, 44)]
CB = [(57, 60, 66), (57, 62, 65), (56, 62, 65), (57, 60, 64), (57, 60, 63), (56, 62, 65), (56, 62, 67), (57, 60, 66)]
ML = [[(0, 69, .5, 0), (.64, 72, .4, 0), (1, 75, .8, 1), (2, 76, 1.6, 0)], [(.64, 74, .4, 0), (1, 72, .4, 0), (1.64, 69, .9, 0)], [(0, 68, .5, 0), (.64, 71, .4, 0), (1, 74, .5, 0), (1.64, 77, .4, 0), (2, 76, 1.3, 1)], [(1, 72, .4, 0), (1.64, 71, .4, 0), (2, 69, 1.4, 0)], [(0, 81, .5, 2), (.64, 79, .4, 0), (1, 75, .5, 0), (1.64, 72, 1.2, 0)], [(.64, 74, .4, 0), (1, 77, .5, 0), (1.64, 80, 1.1, 1)], [(0, 79, .4, 0), (.64, 77, .4, 0), (1, 76, .4, 0), (1.64, 74, .4, 0), (2, 71, 1.2, 0)], [(0, 72, .4, 0), (.64, 71, .4, 0), (1, 69, 1.4, 0)]]
def walk(a, b, g=1., mel=True, start=0, drums=True, chords=True):
    t = a; i = start
    while t < b - .1:
        for q in range(4):
            u = t + q * B
            if u > b - .1: break
            M(u, bass(WB[i % 8][q], min(.42, b - u)), .52 * g)
            if drums: M(u, brush(.08), .13 * g, .25); M(u + SW * B, brush(.05), .08 * g, .3) if u + SW * B < b else None; M(u, snap(), .16 * g, -.25) if q % 2 else None
        if chords:
            for u in (t + B * SW, t + 2.64 * B):
                if u < b - .3: [M(u, vib(m, .9), .038 * g, p) for m, p in zip(CB[i % 8], (-.4, 0, .4))]
        if mel:
            for q, m, n, sl in ML[i % 8]:
                u = t + q * B; d = min(n * B, b - u)
                if d > .07: M(u, clar(m, d, sl), .13 * g, .12)
        t += 4 * B; i += 1
def tip(a, b, g=1.):
    t = a; i = 0
    while t < b - .05: M(t, pizz((57, 60, 63, 62, 57, 65, 63, 60)[i % 8]), .24 * g, -.2); M(t, bass((33, 36, 35, 32)[i // 2 % 4], .22), .22 * g) if i % 2 == 0 else None; t += .27; i += 1

def cel(m, d=.9): t = tt(d); f = m2f(m); return (np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 9) + .22 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 3.6) * np.minimum(1, t / .003) * .6

def basn(m, d, sl=0):                                        # bassoon: nasal, a little reedy
    t = tt(d); f = m2f(m) * 2 ** (-(sl / 12) * np.exp(-t * 18)) * (1 + .003 * np.sin(2 * np.pi * 5 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return bp(sum(np.sin(ph * k + k) * a for k, a in enumerate((.45, .8, 1, .85, .5, .42, .25, .2, .12, .08), 1)), 90, 2600) * np.minimum(1, t / .018) * np.minimum(1, np.maximum(0, d - t) / .04) * .34
def tuba(m, d): t = tt(d); f = m2f(m); return lp(sum(np.sin(2 * np.pi * f * k * t) * a for k, a in ((1, 1), (2, .55), (3, .28), (4, .12))), 900) * np.minimum(1, t / .015) * np.exp(-t * 2.4) * np.minimum(1, np.maximum(0, d - t) / .05) * .6
B2 = 60 / 152
TC = [(38, 45, (62, 65, 69)), (38, 45, (62, 65, 69)), (43, 38, (62, 67, 70)), (38, 45, (62, 65, 69)), (45, 40, (61, 64, 69)), (38, 45, (62, 65, 69)), (46, 41, (62, 65, 70)), (45, 45, (61, 64, 67))]
TM = [[(0, 50, .5), (.5, 53, .5), (1, 57, .5), (1.5, 56, .5), (2, 57, 1), (3, 53, .8)], [(0, 50, .5), (.5, 49, .5), (1, 50, 1.4)], [(0, 55, .5), (.5, 58, .5), (1, 62, .5), (1.5, 61, .5), (2, 62, 1), (3, 58, .8)], [(0, 57, 1), (1, 53, .9), (2, 50, 1.6)], [(0, 61, .5), (.5, 57, .5), (1, 52, .5), (1.5, 57, .5), (2, 61, .9), (3, 64, .8)], [(0, 62, .5), (.5, 60, .5), (1, 57, .5), (1.5, 53, .5), (2, 50, 1.6)], [(0, 58, .5), (.5, 57, .5), (1, 55, .5), (1.5, 53, .5), (2, 52, .5), (2.5, 50, .5), (3, 49, .8)], [(0, 45, .9), (1, 57, .9), (2, 61, .5), (2.5, 57, .5), (3, 52, .8)]]
def march(a, b, g=1., mel=True, start=0, beat=B2, glock=False):
    t = a; i = start
    while t < b - .1:
        r1, r2, c = TC[i % 8]
        for q in range(4):
            u = t + q * beat
            if u > b - .1: break
            if q % 2 == 0: M(u, tuba((r1, r2)[q // 2] - 12 + 12 * ((r1, r2)[q // 2] < 40), min(.42, b - u)), .55 * g)
            else: [M(u, pizz(m, .28), .13 * g, p) for m, p in zip(c, (-.35, 0, .35))]; M(u, snap(), .10 * g, -.25)
            M(u + beat * .5, brush(.05), .08 * g, .3) if u + beat * .5 < b else None
        if mel:
            for q, m, n in TM[i % 8]:
                u = t + q * beat; dd = min(n * beat * .92, b - u)
                if dd > .06: M(u, basn(m, dd), .17 * g, -.05); M(u, cel(m + 24, .5), .06 * g, .25) if glock else None
        t += 4 * beat; i += 1
def creep(a, b, g=1.):
    t = a; i = 0
    while t < b - .05: M(t, pizz((50, 53, 56, 55, 50, 58, 56, 53)[i % 8] + 12), .23 * g, -.2); M(t, tuba((38, 41, 40, 37)[i // 2 % 4], .22), .30 * g) if i % 2 == 0 else None; t += .26; i += 1
DM = lambda s, a, d, ms, g=.12, c=2400: M(C[s] + a, strs(ms, d, .03, .25, c), g)
def acc(m, d, sl=0):                                         # musette accordion: two reeds slightly out of tune
    t = tt(d); f = m2f(m) * 2 ** (-(sl / 12) * np.exp(-t * 18)); o = 0
    for det in (.9955, 1.0, 1.0050): ph = 2 * np.pi * np.cumsum(np.full(len(t), 1.0) * f * det) / SR; o = o + sum(np.sin(ph * k + k * det) * a for k, a in ((1, 1), (2, .62), (3, .48), (4, .30), (5, .22), (6, .13), (7, .08)))
    return bp(o, 150, 4200) * np.minimum(1, t / .022) * np.minimum(1, np.maximum(0, d - t) / .05) * .13 * (1 + .10 * np.sin(2 * np.pi * 5.6 * t))
def hpsi(m, d=.7): t = tt(d); f = m2f(m); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3.2 + 1.1 * k)) / k ** .55 for k in range(1, 11)) * np.minimum(1, t / .002) * .20
B3 = 60 / 186
WC = [(45, (57, 60, 64)), (45, (57, 60, 64)), (40, (56, 59, 62)), (40, (56, 59, 64)), (38, (57, 62, 65)), (45, (57, 60, 64)), (40, (56, 59, 62)), (45, (57, 60, 64))]
WM = [[(0, 76, 1), (1, 75, .5), (1.5, 76, .5), (2, 81, 1)], [(0, 84, 2), (2, 81, 1)], [(0, 80, 1), (1, 83, .5), (1.5, 80, .5), (2, 76, 1)], [(0, 74, 2), (2, 71, 1)], [(0, 77, 1), (1, 76, .5), (1.5, 77, .5), (2, 81, 1)], [(0, 76, 1), (1, 72, 1), (2, 69, 1)], [(0, 71, .5), (.5, 72, .5), (1, 74, .5), (1.5, 76, .5), (2, 80, 1)], [(0, 81, 2.6)]]
def waltz(a, b, g=1., mel=True, start=0, harp=False):
    t = a; i = start
    while t < b - .1:
        r, c = WC[i % 8]
        for q in range(3):
            u = t + q * B3
            if u > b - .08: break
            if q == 0: M(u, bass(r - (0 if i % 2 == 0 else 5 if r > 40 else 0), min(.5, b - u)), .55 * g); M(u, brush(.09), .10 * g, .3)
            else: [M(u, acc(m, min(.15, b - u)), .17 * g, p) for m, p in zip(c, (-.35, 0, .35))]; M(u, snap(), .06 * g, -.25)
        if mel:
            for q, m, n in WM[i % 8]:
                u = t + q * B3; dd = min(n * B3 * .94, b - u)
                if dd > .06: M(u, acc(m, dd, 1 if n >= 2 else 0), .40 * g, .05); M(u, hpsi(m + (0 if m > 79 else 12), .5), .10 * g, .3) if harp else None
        t += 3 * B3; i += 1
def sly(a, b, g=1.):
    t = a; i = 0
    while t < b - .05: M(t, pizz((57, 60, 63, 64, 68, 64, 63, 60)[i % 8]), .26 * g, -.2); M(t, bass((33, 40, 32, 40)[i // 2 % 4], .22), .30 * g) if i % 2 == 0 else None; t += .26; i += 1
DM = lambda s, a, d, ms, g=.12, c=2400: M(C[s] + a, strs(ms, d, .03, .25, c), g)
def mand(m, d=.3, trem=False):                               # mandolin: two strings a hair apart, tremolo on long notes
    def pl(dd): t = tt(dd); f = m2f(m); return sum(np.sin(2 * np.pi * f * dt * k * t) * np.exp(-t * (5 + 2.2 * k)) / k ** .75 for dt in (.9985, 1.0018) for k in range(1, 9)) * np.minimum(1, t / .0015) * .17
    if not trem: return pl(max(.12, d))
    o = np.zeros(int(d * SR) + int(.3 * SR)); n = max(2, int(d / .072))
    for i in range(n): x = pl(.28) * (.72 + .28 * (i % 2)); a = int(i * .072 * SR); o[a:a + len(x)] += x[:len(o) - a]
    return o[:int(d * SR)] * np.minimum(1, np.maximum(0, d - tt(d)) / .04)[:int(d * SR)]
def tamb(g=1): t = tt(.12); return (bp(nz(.12), 6500, 15000) * np.exp(-t * 32) + sum(np.sin(2 * np.pi * f * t) for f in (5200, 7100, 8900)) * np.exp(-t * 45) * .12) * g
E8 = 60 / 152 / 3 * 1.0                                        # one eighth of a 6/8 bar at dotted quarter = 152
TC_ = [(45, (57, 60, 64)), (45, (57, 60, 64)), (40, (56, 59, 64)), (45, (57, 60, 64)), (38, (57, 62, 65)), (45, (57, 60, 64)), (40, (56, 59, 62)), (45, (57, 60, 64))]
TM_ = [(76, 75, 76, 81, 76, 72), (69, 72, 76, 74, 72, 71), (71, 74, 80, 76, 74, 71), (72, 71, 69, 76, 0, 76), (77, 76, 77, 81, 77, 74), (76, 74, 72, 76, 72, 69), (71, 72, 74, 76, 80, 83), (81, 0, 76, 81, 0, 0)]
def fid(m, d, sl=0, vb=.004):                                # fiddle: bright bowed string with a scrape at the start
    t = tt(d); f = m2f(m) * 2 ** (-(sl / 12) * np.exp(-t * 22)) * (1 + vb * np.sin(2 * np.pi * 5.8 * t) * np.minimum(1, t * 5)); ph = 2 * np.pi * np.cumsum(np.full(len(t), 1.0) * f) / SR
    o = sum(np.sin(ph * k + .4 * k) * a for k, a in ((1, .8), (2, .75), (3, .62), (4, .40), (5, .34), (6, .20), (7, .16), (8, .12), (9, .08))) + bp(nz(d), 2500, 7000) * .25 * np.exp(-t * 40)
    return bp(o, 220, 6500) * np.minimum(1, t / .012) * np.minimum(1, np.maximum(0, d - t) / .03) * .13
def spoon(): t = tt(.05); return sum(np.sin(2 * np.pi * f * t) for f in (2350, 3480, 5100)) * np.exp(-t * 95) * .30
def stamp(): t = tt(.16); return np.sin(2 * np.pi * (92 * t - 40 * t * t)) * np.exp(-t * 28) + bp(nz(.16), 200, 900) * np.exp(-t * 45) * .5
S6 = 60 / 114 / 4                                               # a sixteenth at 114
RC = [(38, (57, 62, 66)), (38, (57, 62, 66)), (43, (55, 59, 62)), (45, (57, 61, 64)), (38, (57, 62, 66)), (43, (55, 59, 62)), (45, (57, 61, 64)), (38, (57, 62, 66))]
RM = [(74, 78, 81, 78, 74, 78, 81, 83), (81, 78, 74, 78, 76, 74, 71, 69), (71, 74, 79, 74, 71, 74, 79, 81), (79, 76, 73, 76, 69, 73, 76, 79), (78, 81, 86, 81, 78, 81, 83, 81), (79, 78, 76, 74, 71, 74, 76, 78), (79, 81, 79, 76, 73, 76, 79, 76), (74, 78, 76, 73, 74, 0, 74, 0)]
def whis(m, d, sl=0): t = tt(d); f = m2f(m) * 2 ** (-(sl / 12) * np.exp(-t * 16)) * (1 + .007 * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1, t * 6)); ph = 2 * np.pi * np.cumsum(np.full(len(t), 1.0) * f) / SR; return (np.sin(ph) + .10 * np.sin(2 * ph) + bp(nz(d), 1500, 5000) * .05) * np.minimum(1, t / .03) * np.minimum(1, np.maximum(0, d - t) / .05) * .22
def horn(m, d): t = tt(d); f = m2f(m); return lp(sum(np.sin(2 * np.pi * f * k * t) * a for k, a in ((1, 1), (2, .8), (3, .55), (4, .35), (5, .22), (6, .12))), 1500) * np.minimum(1, t / .07) * np.minimum(1, np.maximum(0, d - t) / .16) * .16
G8 = 60 / 132 / 2
GC = [(43, (55, 58, 62)), (38, (54, 57, 62)), (43, (55, 58, 62)), (36, (55, 60, 63)), (43, (55, 58, 62)), (39, (55, 58, 63)), (38, (54, 57, 60)), (43, (55, 58, 62))]
GM = [(74, 0, 79, 78, 79, 82, 81, 79), (78, 0, 74, 0, 81, 79, 78, 74), (79, 0, 82, 81, 82, 86, 84, 82), (84, 82, 81, 79, 75, 0, 79, 0), (74, 75, 74, 72, 70, 0, 79, 0), (75, 77, 79, 75, 82, 0, 79, 0), (78, 79, 81, 78, 74, 76, 78, 81), (79, 0, 74, 0, 67, 0, 0, 0)]
def gav(a, b, g=1., start=0, mel=True, wh=False):
    t = a; i = start
    while t < b - .05:
        r, c = GC[i % 8]
        for q in range(8):
            u = t + q * G8
            if u > b - .04: break
            if q in (0, 4): M(u, bass(r if q == 0 else r + 7 if r < 40 else r - 5, min(.36, b - u)), .52 * g); M(u, brush(.08), .08 * g, .3)
            if q in (2, 6): [M(u, pizz(m, .3), .15 * g, pp) for m, pp in zip(c, (-.35, 0, .35))]
            M(u, snap(), .03 * g, .3) if q % 2 else None; n = GM[i % 8][q]
            if mel and n: M(u, whis(n, G8 * 1.5 if GM[i % 8][(q + 1) % 8] == 0 else G8 * .95, 1 if q == 0 else 0), .52 * g, .05) if wh else (M(u, hpsi(n, .6), .56 * g, -.08), M(u, hpsi(n - 12, .5), .22 * g, .15))
        t += 8 * G8; i += 1
def sneak(a, b, g=1.):
    P_ = (67, 0, 70, 73, 0, 72, 67, 0, 66, 69, 0, 72); t = a; i = 0
    while t < b - .05: M(t, pizz(P_[i % 12], .4), .28 * g, -.2) if P_[i % 12] else M(t, snap(), .06 * g, .2); M(t, bass((43, 43, 38, 42)[i // 3 % 4] - 12 * 0, .22), .30 * g) if i % 3 == 0 else None; t += G8 * .85; i += 1
DM = lambda s, a, d, ms, g=.12, c=2400: M(C[s] + a, strs(ms, d, .03, .25, c), g)
WH = lambda s, a, ns, g=.40: [M(C[s] + a + q, whis(m, dd, sl), g, .05) for q, m, dd, sl in ns]
# score
M(0, boom(1), .5); gav(0, 3.15, 1.0); M(3.52, cel(91, 1), .13); M(4.05, basn(43, .45, 3), .26); DM("S01", 3.2, 1.4, (43, 55, 58, 62), .09, 1700)
gav(C["S02"], C["S03"], .95, start=2); M(C["S02"] + 4.3, cel(86, 1.2), .13); M(C["S02"] + 4.5, cel(91, 1.2), .13); sneak(C["S03"], C["S04"], 1.05); WH("S03", 2.4, ((0, 79, .22, 0), (.26, 78, .22, 0), (.52, 79, .5, 1)), .22)
sneak(C["S04"], C["S04"] + 1.35, .85); DM("S04", 0, 1.35, (55, 58, 61, 67), .08, 1500); M(C["S04"] + 1.42, boom(.9), .6); gav(C["S04"] + 1.5, C["S05"], .85, start=4); WH("S04", 3.0, ((0, 82, .16, 0), (.18, 79, .16, 0), (.36, 74, .30, 1)), .30)
gav(C["S05"], C["S06"], 1.15, start=0); DM("S06", 0, 2.25, (43, 55, 58, 62, 67), .13, 1800); [M(C["S06"] + .1 + .25 * i, cel(m, 1.1), .10, -.3 + .1 * i) for i, m in enumerate((74, 79, 82, 86, 91, 94))]
[M(C["S07"] + .28 * i, hpsi(m, .8), .30, .1) for i, m in enumerate((67, 70, 74, 79, 74, 70))]; DM("S07", 0, 1.65, (43, 50, 58, 62), .10, 1800); DM("S07", 1.66, 1.25, (43, 55, 59, 62, 67, 71), .17, 3800); M(C["S07"] + 1.66, boom(1), .6)
DM("S08", 0, 2.0, (43, 50, 55, 62), .10, 1500); M(C["S08"] + .70, horn(55, .42), .55); M(C["S08"] + 1.12, horn(62, .30), .55); M(C["S08"] + 1.42, horn(67, .85), .60); sneak(C["S08"] + 2.1, C["S08"] + 4.0, .95); M(C["S08"] + 2.98, cel(86, 1.2), .15); M(C["S08"] + 4.04, horn(67, .8), .42); M(C["S08"] + 4.04, horn(59, .8), .32)
M(C["S09"] + .55, boom(.9), .7); DM("S09", .55, .5, (49, 55, 61, 67), .15, 2800); gav(C["S09"] + 1.0, C["S10"], 1.15, start=6)
DM("S10", 0, 2.0, (38, 45, 51, 54), .13, 1500); [M(C["S10"] + .30 * i, tuba((38, 38, 39, 38, 42, 41)[i], .22), .32) for i in range(6)]
gav(C["S11"], C["S11"] + 2.65, 1.0, start=0, wh=True); DM("S11", 2.75, 2.5, (43, 50, 55, 61), .10, 1500); [M(C["S11"] + 2.85 + .34 * i, pizz(m, .4), .28, -.2) for i, m in enumerate((67, 66, 67, 70, 69, 66, 61))]; M(C["S11"] + 4.02, cel(91, 1.1), .12); M(C["S11"] + 4.3, cel(94, 1.1), .12); WH("S11", 5.38, ((0, 74, .22, 0), (.24, 78, .55, 3)), .34)
gav(C["S12"], C["S12"] + 1.7, 1.0, start=2, wh=True); M(C["S12"] + 1.4, riser(.9), .15); DM("S12", 2.1, .8, (43, 50, 55, 59, 62), .15, 2800)
DM("S13", 0, 1.45, (43, 49, 55, 58), .12, 1700); [M(C["S13"] + .11 * i, pizz((79, 78)[i % 2], .15), .20) for i in range(12)]; [M(C["S13"] + a, hpsi(m, .7), .40, .1) for a, m in ((1.55, 86), (1.95, 82), (2.32, 79), (2.70, 74))]; DM("S13", 1.5, 1.8, (38, 45, 51, 54), .11, 1500)
WH("S14", .30, ((0, 74, .16, 0), (.18, 79, .16, 0), (.36, 83, .30, 2)), .36); [M(C["S14"] + a, snap(), .2) for a in (1.0, 1.2, 1.4, 1.5, 1.6)]; M(C["S14"] + .9, riser(1.15), .13); gav(C["S14"] + 2.05, C["S15"], 1.2, start=0, wh=True); DM("S14", 2.05, 1.3, (43, 55, 59, 62, 67, 71), .13, 3800); M(C["S14"] + 2.05, boom(1), .6)
gav(C["S15"], C["S15"] + 1.85, 1.0, start=4); sneak(C["S15"] + 1.9, C["S15"] + 3.3, .95); M(C["S15"] + 2.55, riser(1.15), .20); M(C["S15"] + 3.70, boom(1.4, 42, 2), .85); DM("S15", 3.70, .7, (43, 49, 55, 61, 67), .15, 2600); gav(C["S16"], T - .45, 1.15, start=0, wh=True); M(T - 1.0, riser(1.0), .16)
# effects
pop_ = lambda f=420: (lambda t: np.sin(2 * np.pi * f * t * (1 + 2.5 * t)) * np.exp(-t * 26))(tt(.18)); X(0, lp(nz(T), 420) * .012); clink = lambda f=2300: metal((f, f * 1.52, f * 2.31), .7, 6)
def bark(f=430):
    t = tt(.17); p = f * (1 + .55 * np.exp(-((t - .045) / .03) ** 2)); ph = 2 * np.pi * np.cumsum(p) / SR; v = sum(np.sin(ph * k) / k ** .7 for k in range(1, 9)); return (bp(v, 500, 2600) * .8 + bp(nz(.17), 700, 3000) * .25) * np.minimum(1, t / .008) * np.exp(-np.maximum(0, t - .06) * 32)
def splash(): t = tt(.7); return bp(nz(.7), 350, 4200) * np.exp(-t * 7) * np.minimum(1, t / .01) + np.sin(2 * np.pi * np.cumsum(180 + 500 * t) / SR) * np.exp(-t * 14) * .5
def pant(d): t = tt(d); return bp(nz(d), 900, 3200) * np.maximum(0, np.sin(2 * np.pi * 4.2 * t)) ** 2
bd = lambda: (lambda t: np.sin(2 * np.pi * np.cumsum(3400 + 700 * np.sin(2 * np.pi * 17 * t)) / SR) * np.sin(np.pi * t / .22))(tt(.22))
E("S01", 0, whoosh(.4), .25); [E("S01", a, clink(f), .045, p) for a, f, p in ((.4, 2300, -.4), (1.2, 2700, .4), (2.2, 2100, -.3))]; E("S01", 3.24, whoosh(.25), .2); E("S01", 3.52, clink(1500), .16); E("S01", 4.08, hit(.16, 150, 2200, 22), .95)
[E("S02", a, bd(), .028, p) for a, p in ((.3, .5), (2.6, -.5))]; E("S02", 1.85, whoosh(.45, 150, 3500), .32); E("S02", 4.16, clink(1800), .12); E("S02", 4.18, whoosh(.3), .22); [E("S02", 4.5 + .12 * i, pop_(560 + 80 * i), .16, -.2 + .2 * i) for i in range(3)]
[E("S03", .08 + .20 * i, hit(.05, 250, 1600, 55), .26, -.4 + .08 * i) for i in range(5)]; E("S03", 1.85, whoosh(.42), .24); sn = tt(.6); [E("S03", a, bp(nz(.6), 90, 420) * np.sin(np.pi * sn / .6) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 26 * sn)), .15, .4) for a in (2.4, 3.2)]
ct = tt(1.12); E("S04", .22, bp(nz(1.12), 1800, 7000) * (.5 + .5 * np.sin(2 * np.pi * 9 * ct) ** 2), .085); E("S04", 1.42, pop_(360), .5); E("S04", 1.44, whoosh(.5), .3); E("S04", 2.78, bp(nz(.38), 500, 3500) * np.sin(np.pi * tt(.38) / .38), .14)
n_ = 15; [(E("S05", max(0, (C["S06"] - C["S05"]) * (1.12 * i + .6) / (1.12 * 12.4 + .6) - .06), whoosh(.22, 300, 4500), .24, .1), E("S05", max(0, (C["S06"] - C["S05"]) * (1.12 * i + .6) / (1.12 * 12.4 + .6) + .02), hit(.05, 700, 4000, 60), .35)) for i in range(12)]
cr_ = tt(2.3); E("S06", 0, np.sin(2 * np.pi * 4300 * cr_) * (np.sin(2 * np.pi * 15 * cr_) > .2) * (np.sin(2 * np.pi * 1.3 * cr_) > -.3), .010, .5); E("S06", .3, whoosh(1.8, 150, 2600, .7), .28); E("S06", 1.3, clink(2600), .07)
E("S07", .1, creak(.4, 230, 1.2), .07); E("S07", 1.36, whoosh(.25), .22); E("S07", 1.66, metal((1046, 1568, 2093), 1.2, 3.5), .20); E("S07", 1.66, hit(.08, 300, 2500, 45), .5); [E("S07", 2.1 + .2 * i, clink(2400 + 200 * i), .05, (-.5, .5)[i % 2]) for i in range(4)]
E("S08", .50, whoosh(.38), .28); E("S08", .88, hit(.22, 80, 1200, 18), .7); E("S08", 1.88, whoosh(.45, 150, 3500), .32); [E("S08", 2.1 + .14 * i, hit(.05, 250, 1600, 55), .28, .5 - .08 * i) for i in range(5)]; E("S08", 2.98, clink(1700), .14); E("S08", 3.88, whoosh(.3), .3); E("S08", 4.14, paper(.25), .5)
E("S09", .55, pop_(700), .45); [E("S09", 1.05 + .12 * i, hit(.06, 250, 2000, 50), .40, .06 * i) for i in range(9)]; E("S09", 1.2, whoosh(.9, 200, 4500, .6), .3)
[E("S10", .10 + .30 * i, hit(.08, 900, 4200, 38), .26) for i in range(5)]; [E("S10", a, bd(), .03, p) for a, p in ((.4, -.5), (1.6, .5))]
[E("S11", .1 + .145 * i, hit(.04, 1200, 5000, 70), .16, -.5 + .035 * i) for i in range(16)]; [E("S11", a, bd(), .028, p) for a, p in ((.6, .5), (1.7, -.5), (3.3, .4))]; E("S11", 2.72, bark(400), .30); E("S11", 3.35, whoosh(.65), .22); [E("S11", 4.0 + .2 * i, clink(3000 + 150 * i), .035, .2) for i in range(5)]; E("S11", 5.36, pop_(520), .35); tt9 = tt(.45); E("S11", 5.5, np.sin(2 * np.pi * np.cumsum(620 + 260 * np.sin(np.pi * tt9 / .45)) / SR) * np.sin(np.pi * tt9 / .45), .05)
[E("S12", a, bark(430 + 20 * (i % 2)), .42) for i, a in enumerate((.06, .40, 1.52, 1.88))]; E("S12", .74, pop_(700), .35); E("S12", 1.45, tick(), .9); [E("S12", 1.75 + .1 * i, np.sin(2 * np.pi * (697, 770, 852)[i] * tt(.07)) + np.sin(2 * np.pi * (1209, 1336, 1477)[i] * tt(.07)), .035, .2) for i in range(3)]; sr = tt(1.2); E("S12", 1.85, np.sin(2 * np.pi * np.cumsum(np.where((sr * 1.6) % 1 < .5, 660, 880)) / SR) * np.minimum(1, sr / .3) * np.minimum(1, (1.2 - sr) / .3), .020); E("S12", 2.1, whoosh(.4), .3)
wv = tt(3.4); E("S13", 0, bp(nz(3.4), 250, 1000) * (.6 + .4 * np.sin(2 * np.pi * .5 * wv)), .04); [(E("S13", a - .05, whoosh(.3), .24), E("S13", a + .69, splash(), .42, p)) for a, p in ((1.55, -.4), (1.95, .4), (2.32, -.1), (2.70, .4))]
E("S14", .42, bark(420), .50); E("S14", .02, pant(.38), .05); [E("S14", 1.05 + .13 * i, hit(.06, 250, 2000, 50), .28, (-.4, .4)[i % 2]) for i in range(4)]; E("S14", 1.62, hit(.07, 400, 3000, 50), .5); [E("S14", 2.30 + .028 * i, hit(.035, 600, 3500, 90), .30, rng.uniform(-.5, .5)) for i in range(40)]; [E("S14", a, bark(440), .42) for a in (2.10, 2.75)]; [E("S14", 2.45 + .07 * i, tick(), .6, rng.uniform(-.6, .6)) for i in range(12)]
[E("S15", .15 + .28 * i, clink(1900 + 150 * (i % 3)), .06) for i in range(5)]; E("S15", .95, creak(.25, 260, .8), .10); E("S15", 1.25, hit(.14, 90, 1100, 24), .8); [E("S15", 2.0 + .3 * i, hit(.08, 900, 4200, 38), .24, .4 - .12 * i) for i in range(4)]; E("S15", 3.10, creak(.42, 230, 1.5), .16); E("S15", 3.62, whoosh(.22), .3); E("S15", 3.74, hit(.2, 90, 1600, 18), .8); [E("S15", a, bark(430), .45, -.3) for a in (3.92, 4.18)]
E("S16", -.1, whoosh(.5), .24); E("S16", .12, hit(.08, 300, 2500, 50), .4); E("S16", 1.7, whoosh(1.25, 300, 6000, .9), .32); E("S16", 2.1, bark(420), .22)
master(H + "/voice.flac", M, X, sys.argv[1], T)
