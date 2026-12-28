"""a sneaky game show lounge tune for vibraphone, organ, walking bass and brushes, plus effects. All original, all synthesised."""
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
def vb(m, d=.9): t = tt(d); f = m2f(m); return (np.sin(2 * np.pi * f * t) + .32 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 9) + .10 * np.sin(2 * np.pi * 10 * f * t) * np.exp(-t * 26)) * np.exp(-t * 3.4) * (1 + .30 * np.sin(2 * np.pi * 5.6 * t)) * np.minimum(1, t / .002) * np.minimum(1, np.maximum(0, d - t) / .06) * .24
def org(m, d): t = tt(d); f = m2f(m); return sum(np.sin(2 * np.pi * f * k * t + .3 * np.sin(2 * np.pi * 6.4 * t)) * a for k, a in ((.5, .5), (1, 1), (1.5, .45), (2, .6), (3, .22), (4, .25))) * np.minimum(1, t / .006) * np.minimum(1, np.maximum(0, d - t) / .03) * .085
def hat(o=.05): t = tt(o + .03); return bp(nz(o + .03), 7000, 15000) * np.exp(-t / o * 2.6)
Q4 = 60 / 150; SW = .64
LC = [(38, 45, 50, 45), (38, 42, 45, 48), (43, 50, 46, 43), (45, 52, 49, 45), (38, 45, 50, 53), (46, 53, 50, 46), (45, 43, 40, 45), (38, 45, 38, 37)]; LH = [(60, 65, 69), (60, 66, 69), (58, 62, 65), (55, 61, 64), (60, 65, 69), (58, 62, 65), (55, 61, 64), (57, 60, 65)]
LM = [[(0, 74), (.5, 77), (1, 81), (2.5, 80), (3, 81)], [(0, 84), (1.5, 81), (2, 78), (3, 74)], [(0, 82), (.5, 79), (1, 74), (2.5, 77), (3, 79)], [(0, 76), (1, 73), (1.5, 76), (2, 79), (3, 85)], [(0, 86), (.5, 84), (1, 81), (2.5, 77), (3, 74)], [(0, 77), (1, 74), (1.5, 77), (2, 82), (3, 81)], [(0, 79), (.5, 76), (1, 73), (2, 69), (3, 73)], [(0, 74), (1.5, 69), (2, 74)]]
def lounge(a, b, g=1., start=0, mel=True, oct=0):
    t = a; i = start
    while t < b - .05:
        for q in range(4):
            u = t + q * Q4
            if u > b - .05: break
            M(u, bass(LC[i % 8][q], min(.36, b - u)), .56 * g); M(u, hat(.05), .10 * g, .3)
            if u + SW * Q4 < b - .04 and q % 2: M(u + SW * Q4, hat(.03), .07 * g, .3)
            if q % 2: M(u, brush(.10), .15 * g, -.1); M(u, snap(), .10 * g, .15)
        for q, l in ((0 + SW, .10), (2 + SW, .16)):
            u = t + q * Q4
            if u < b - .1: [M(u, org(m, min(l, b - u)), .55 * g, pp) for m, pp in zip(LH[i % 8], (-.35, 0, .35))]
        if mel:
            for q, m in LM[i % 8]:
                u = t + (int(q) + (SW if q % 1 else 0)) * Q4
                if u < b - .06: M(u, vb(m + oct, min(.8, b - u + .05)), .62 * g, .08)
        t += 4 * Q4; i += 1
def sneak(a, b, g=1.):
    P_ = (62, 0, 65, 68, 0, 67, 62, 0, 61, 64, 0, 67); t = a; i = 0
    while t < b - .05: M(t, pizz(P_[i % 12], .4), .27 * g, -.2) if P_[i % 12] else M(t, hat(.03), .07 * g, .2); M(t, bass((38, 38, 33, 37)[i // 3 % 4], .22), .32 * g) if i % 3 == 0 else None; t += .24; i += 1
DM = lambda s, a, d, ms, g=.12, c=2400: M(C[s] + a, strs(ms, d, .03, .25, c), g)
ST = lambda s, a, ms, g=.6, d=.16: [M(C[s] + a, org(m, d), g, -.3 + .6 * i / max(1, len(ms) - 1)) for i, m in enumerate(ms)]
# score
M(0, boom(1), .5); lounge(0, 3.75, 1.05, start=0); ST("S01", 0, (62, 66, 69, 74), .5, .22); [M(4.12 + .14 * i, vb(m, .5), .5) for i, m in enumerate((74, 73, 72, 71, 70))]; M(4.80, basn(38, .45, 4), .28)
lounge(C["S02"], C["S03"], .95, start=2); M(C["S02"] + 1.50, cel(86, 1.1), .14); [M(C["S03"] + .11 * i, cel((74, 81, 77, 84, 81, 86, 77, 81)[i % 8], .3), .06, -.4 + .1 * (i % 8)) for i in range(17)]; sneak(C["S03"], C["S03"] + 1.95, .9); [M(C["S03"] + 2.16 + .085 * i, vb(m, .6), .5, -.4 + .16 * i) for i, m in enumerate((74, 78, 81, 84, 86, 90))]
DM("S04", 0, 1.95, (38, 45, 50, 56), .12, 1500); sneak(C["S04"], C["S04"] + 1.7, .7); M(C["S04"] + 1.10, basn(37, .4, 2), .24); [ST("S04", a, ms, .5, .2) for a, ms in ((2.40, (57, 62, 65)), (2.64, (58, 63, 66)), (2.88, (59, 64, 67)))]; DM("S04", 3.3, 1.9, (50, 57, 61, 64, 69), .10, 2600); [M(C["S04"] + 4.02 + .07 * i, cel(m, .9), .13, -.4 + .16 * i) for i, m in enumerate((81, 85, 88, 90, 93, 97))]
DM("S05", 0, 4.2, (33, 45, 50, 53), .11, 1400); [M(C["S05"] + a, vb(m, 1.2), .38) for a, m in ((.1, 69), (.75, 74), (1.4, 77), (2.05, 76), (2.7, 70), (3.35, 69))]; [M(C["S05"] + 1.7 + .32 * i, bass((38, 38, 39, 38)[i % 4], .25), .42) for i in range(8)]
lounge(C["S06"], C["S07"] - .05, .95, start=4); M(C["S07"], riser(1.75), .20); [M(C["S07"] + .12 * i, brush(.06), .12 + .015 * i) for i in range(14)]; [M(C["S07"] + .28 + .215 * i + .36, vb(m, .5), .5) for i, m in enumerate((69, 71, 73, 74, 76, 78))]; ST("S07", 1.80, (57, 62, 66, 69, 74, 78), .75, .62); DM("S07", 1.80, .7, (50, 62, 66, 69, 74), .15, 3800); M(C["S07"] + 1.80, boom(1), .7)
[M(C["S08"] + Q4 * 2 * i, bass((38, 45, 43, 45)[i % 4], .4), .40) for i in range(4)]; [M(C["S08"] + a, vb(m, 1.0), .34) for a, m in ((.1, 74), (.55, 73), (1.0, 72), (1.45, 71), (1.9, 70), (2.35, 69))]
lounge(C["S09"], C["S09"] + 2.2, .85, start=0); sneak(C["S09"] + 2.35, C["S09"] + 4.5, 1.0); M(C["S09"] + 3.7, riser(1.0), .17); M(C["S09"] + 4.72, boom(1.1), .8); DM("S09", 4.72, .8, (38, 50, 56, 62), .15, 2400); M(C["S09"] + 4.76, basn(38, .5, 3), .24)
DM("S10", 0, 3.3, (38, 45, 50, 56), .12, 1500); [M(C["S10"] + .32 * i, tuba((38, 38, 39, 38, 41, 40)[i % 6], .2), .28 + .015 * i) for i in range(10)]; M(C["S10"] + 2.66, vb(68, .7), .4)
M(C["S11"], riser(1.02), .20); DM("S11", 0, 1.0, (62, 63), .07, 2200); M(C["S11"] + 1.04, boom(1.3, 42, 2), .95); ST("S11", 1.04, (50, 57, 62, 65, 69), .6, .5); [M(C["S12"] + .15 * i, bass(38, .12), .30 + .03 * i) for i in range(8)]; DM("S12", 0, 1.2, (50, 56, 62), .10, 1800); ST("S12", 1.22, (61, 64, 67, 70), .55, .25); ST("S12", 1.72, (62, 65, 69, 74), .75, .5); M(C["S12"] + 1.72, boom(.9), .7)
DM("S13", 0, 2.6, (33, 40, 45, 48), .12, 1500); M(C["S13"] + .90, boom(1.3), .95); [M(C["S13"] + 1.5 + .22 * i, basn(m, .20 if i < 2 else .4, 1), .2) for i, m in enumerate((50, 49, 45))]
lounge(C["S14"], C["S14"] + 2.15, .85, mel=False, start=0); [M(C["S14"] + a, vb(m, .9), .5) for a, m in ((.80, 81), (1.92, 84))]; [M(C["S14"] + 2.3 + .30 * i, bass((38, 39, 38, 37, 38)[i], .24), .42) for i in range(5)]; M(C["S14"] + 2.6, riser(1.1), .22); M(C["S14"] + 3.70, boom(1.5, 40, 2), 1.0); ST("S14", 3.70, (50, 57, 62, 65, 69, 74), .7, .75); lounge(C["S16"], T - .45, 1.15, start=0); M(T - 1.0, riser(1.0), .16)
# effects
pop_ = lambda f=420: (lambda t: np.sin(2 * np.pi * f * t * (1 + 2.5 * t)) * np.exp(-t * 26))(tt(.18)); X(0, lp(nz(T), 420) * .012); clink = lambda f=2300: metal((f, f * 1.52, f * 2.31), .7, 6); ding = lambda f=1568: metal((f, f * 2, f * 3.01), 1.1, 3.6); beep = lambda f=1200, d=.07: np.sin(2 * np.pi * f * tt(d)) * np.minimum(1, (d - tt(d)) / .01)
def crowd(d): t = tt(d); return bp(nz(d), 500, 2600) * (.7 + .3 * np.sin(2 * np.pi * 1.3 * t)) * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .4)
def mumble(d, f0=118):
    t = tt(d); p = f0 * (1 + .10 * np.sin(2 * np.pi * 2.3 * t) + .05 * np.sin(2 * np.pi * 5.1 * t)); ph = 2 * np.pi * np.cumsum(p) / SR; v = sum(np.sin(ph * k) / k for k in range(1, 14)); a = np.maximum(0, np.sin(2 * np.pi * 3.9 * t)) ** .7; return (bp(v, 300, 900) + .5 * bp(v, 1100, 2100) * (.5 + .5 * np.sin(2 * np.pi * 2.7 * t))) * a * np.minimum(1, (d - t) / .05)
def tumble(d, r=16): o = np.zeros(int(d * SR)); [o.__setitem__(slice(k, min(len(o), k + int(.05 * SR))), o[k:k + int(.05 * SR)] + (hit(.05, 700, 3600, 85) * rng.uniform(.3, 1))[:len(o[k:k + int(.05 * SR)])]) for k in (rng.random(int(d * r)) * (len(o) - 10)).astype(int)]; return o
E("S01", 0, crowd(3.6), .055); E("S01", 0, tumble(5.2, 9), .16); [E("S01", a, clink(2500), .05, p) for a, p in ((.1, -.3), (1.3, .3), (2.6, -.2))]; E("S01", 3.64, whoosh(.32), .25); E("S01", 3.98, clink(1300), .10); E("S01", 4.12, whoosh(.45, 300, 6000, .4), .42); E("S01", 4.14, paper(.25), .5)
[E("S02", .05 + .11 * i, hit(.06, 250, 1900, 50), .26, -.4 + .08 * i) for i in range(5)]; E("S02", 0, tumble(3.1, 7), .12, .4); E("S02", 1.42, whoosh(.2), .2); E("S02", 1.54, ding(1318), .13); E("S02", 1.90, hit(.05, 1200, 6000, 60), .4)
[E("S03", .04 + .082 * i + rng.uniform(0, .03), hit(.03, 1800, 7000, 110), .30, rng.uniform(-.2, .2)) for i in range(34)]; [(E("S03", 1.95 + .085 * i + .16, hit(.07, 250, 1900, 45), .5, -.5 + .2 * i)) for i in range(6)]
hm = tt(1.9); E("S04", 0, np.sin(2 * np.pi * 120 * hm) + .4 * np.sin(2 * np.pi * 240 * hm) + bp(nz(1.9), 300, 1500) * .2, .014); [E("S04", .1 + .17 * i, beep(1600 + 300 * (i % 3), .03), .02, .3) for i in range(9)]; E("S04", 1.10, hit(.08, 400, 3000, 45), .8); E("S04", 1.13, beep(660, .10), .06); E("S04", 1.25, beep(990, .14), .06); E("S04", 1.46, creak(.24, 240, 1.2), .08); E("S04", 1.72, hit(.16, 100, 1500, 22), .9); [E("S04", a, bp(nz(.24), 1500, 6000) * np.sin(np.pi * tt(.24) / .24), .10, p) for a, p in ((2.40, -.3), (2.64, .2), (2.88, .4))]; E("S04", 3.32, whoosh(.4), .26); [E("S04", 4.0 + .07 * i, pop_(420 + 60 * i), .20, -.5 + .2 * i) for i in range(6)]
cr_ = tt(4.2); E("S05", 0, np.sin(2 * np.pi * 4300 * cr_) * (np.sin(2 * np.pi * 15 * cr_) > .2) * (np.sin(2 * np.pi * 1.3 * cr_) > -.3), .007, .5); E("S05", 0, np.sin(2 * np.pi * 120 * cr_), .010); E("S05", .46, whoosh(.38), .28); E("S05", .84, hit(.22, 80, 1200, 18), .7); E("S05", 1.66, whoosh(.45, 150, 3500), .3); [E("S05", 1.8 + .39 * i, hit(.07, 220, 1700, 48), .34, (-.1, .1)[i % 2]) for i in range(6)]; E("S05", 4.0, metal((1318, 1047), .4, 8), .10)
E("S06", .02, metal((1047, 1318), .5, 7), .08); [(E("S06", t0, hit(.08, 250, 1800, 40), .7, p), E("S06", t0 - .2, whoosh(.2), .15, p)) for t0, p in ((.62, -.4), (.92, 0))]; prt = tt(.32); E("S06", 1.90, bp(nz(.32), 1200, 4200) * (np.sin(2 * np.pi * 26 * prt) > 0), .11, .3); E("S06", 2.22, paper(.22), .5, .2); E("S06", 2.5, ding(1760), .08, .2); [E("S06", .3 + .9 * i, beep(2300, .04), .012, .5) for i in range(3)]
E("S07", 0, tumble(1.75, 26), .34); [(E("S07", .28 + .215 * i, pop_(380 + 50 * i), .25), E("S07", .28 + .215 * i + .36, hit(.07, 300, 2400, 48), .65, -.5 + .2 * i)) for i in range(6)]; [E("S07", 1.80 + .075 * i, ding(1568 if i % 2 else 1976)[:int(.3 * SR)], .10, (-.4, .4)[i % 2]) for i in range(9)]; E("S07", 1.80, crowd(.74), .08)
[E("S08", .25 + .5 * i, tick(), .8) for i in range(6)]; sn = tt(.6); [E("S08", a, bp(nz(.6), 90, 420) * np.sin(np.pi * sn / .6) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 26 * sn)), .15, -.2) for a in (1.35, 2.25)]; wd = tt(3.2); E("S08", 0, bp(nz(3.2), 300, 1100) * (.5 + .5 * np.sin(2 * np.pi * .4 * wd)), .035); [E("S08", 1.2 + .6 * i, bp(nz(.12), 900, 4000) * np.exp(-tt(.12) * 25), .16, -.5 + .3 * i) for i in range(4)]
[E("S09", .05 + .13 * i, hit(.07, 200, 1800, 48), .30, -.4 + .05 * i) for i in range(5)]; E("S09", 1.45, paper(.2), .5); E("S09", 1.50, clink(2400), .07); E("S09", 1.97, pop_(560), .32); [E("S09", 2.40 + .18 * i, whoosh(.16, 200, 1500), .10) for i in range(4)]; E("S09", 3.07, pop_(700), .35); E("S09", 4.56, whoosh(.17), .3); E("S09", 4.72, hit(.22, 90, 2200, 18), 1.0)
st = tt(3.3); E("S10", 0, bp(nz(3.3), 1500, 8000) * (.6 + .4 * np.sin(2 * np.pi * 9 * st)), .010); E("S10", .02, hit(.06, 800, 5000, 60), .6); E("S10", 1.95, whoosh(.75, 200, 4500, .8), .32); E("S10", 2.64, pop_(520), .35); [E("S10", .4 + .8 * i, beep(1900, .05), .015, -.4) for i in range(4)]
E("S11", .1, bp(nz(.6), 200, 2500) * np.sin(np.pi * tt(.6) / .6), .05); E("S11", 1.02, mumble(.70), .30); E("S11", 1.02, hit(.12, 300, 3000, 28), .7); E("S12", 0, mumble(1.18), .20); E("S12", 1.22, pop_(640), .35); [E("S12", 1.24 + .08 * i, hit(.05, 200, 1600, 55), .3, (-.3, .3)[i % 2]) for i in range(3)]; E("S12", 1.72, pop_(420), .4); E("S12", 2.02, clink(1900), .16, .5); E("S12", 2.03, hit(.10, 900, 6000, 32), .7, .5)
E("S13", .62, whoosh(.3, 200, 3000), .3); E("S13", .90, metal((210, 480, 790, 1240), 1.8, 2.6), .28); E("S13", .90, hit(.3, 80, 1400, 14), 1.0); [E("S13", 1.85 + .25 * i, hit(.05, 600, 2600, 60), .22, .3) for i in range(3)]
[(E("S14", d, metal((1046, 1568, 2093), .8, 6), .14), E("S14", d, pop_(440), .25)) for d in (.80, 1.92)]; [E("S14", d, whoosh(.42), .24) for d in (1.02, 2.22)]; [E("S14", 2.45 + .175 * i, hit(.05, 250, 1300, 55), .20) for i in range(5)]; fb = tt(.8); E("S14", 3.66, np.sin(2 * np.pi * np.cumsum(1500 + 900 * np.minimum(1, fb / .25)) / SR) * np.minimum(1, fb / .05) * np.exp(-fb * 5), .10); E("S14", 3.70, hit(.24, 80, 1600, 16), .9); E("S14", 3.72, mumble(.8, 105), .36); E("S14", 3.70, hit(.08, 1200, 7000, 45), .5)
E("S16", -.1, whoosh(.5), .24); E("S16", .12, hit(.08, 300, 2500, 50), .4); E("S16", 1.7, whoosh(1.25, 300, 6000, .9), .32)
master(H + "/voice.flac", M, X, sys.argv[1], T)
