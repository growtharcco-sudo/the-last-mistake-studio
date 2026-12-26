"""a runaway tarantella for mandolin, accordion, plucked bass and tambourine, plus effects. All original, all synthesised."""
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
def tara(a, b, g=1., start=0, mel=True, sq=True, oct=0):
    t = a; i = start
    while t < b - .06:
        r, c = TC_[i % 8]
        for q in range(6):
            u = t + q * E8
            if u > b - .05: break
            if q % 3 == 0: M(u, bass(r - (5 if q == 3 and r > 40 else 0), min(.24, b - u)), .56 * g); M(u, tamb(), .16 * g, .3)
            else:
                M(u, tamb(), .07 * g, .3)
                if sq and q % 3 == 1: [M(u, acc(m, min(.11, b - u)), .13 * g, pp) for m, pp in zip(c, (-.35, 0, .35))]
            n = TM_[i % 8][q]
            if mel and n: M(u, mand(n + oct, .26), .56 * g, -.08)
        t += 6 * E8; i += 1
def sneak(a, b, g=1.):
    t = a; i = 0
    while t < b - .05: M(t, pizz((57, 0, 60, 63, 0, 62, 57, 0, 56, 59, 0, 62)[i % 12], .4), .28 * g, -.2) if (57, 0, 60, 63, 0, 62, 57, 0, 56, 59, 0, 62)[i % 12] else M(t, snap(), .07 * g, .2); M(t, bass((33, 33, 40, 32)[i // 3 % 4], .22), .32 * g) if i % 3 == 0 else None; t += E8 * 1.5; i += 1
TR = lambda s, a, d, m, g=.42: M(C[s] + a, mand(m, d, True), g, .05)
DM = lambda s, a, d, ms, g=.12, c=2400: M(C[s] + a, strs(ms, d, .03, .25, c), g)
# score
M(0, boom(1), .5); sneak(0, 2.6, 1.0); TR("S01", 0, .75, 76, .30); TR("S01", .8, .75, 75, .30); TR("S01", 1.6, .9, 76, .30); M(2.7, riser(1.45), .18); M(4.22, boom(1.1), .8); DM("S01", 4.22, .62, (45, 52, 57, 63, 69), .15, 3000)
DM("S02", 0, 1.9, (33, 45, 52, 57, 60), .12, 1600); TR("S02", .55, 1.3, 69, .30); sneak(C["S02"] + 1.95, C["S02"] + 4.2, 1.0); M(C["S02"] + 4.3, boom(.8), .5)
tara(C["S03"], C["S05"], 1.0, start=0); M(C["S04"] + 2.36, cel(88, 1), .14); tara(C["S05"], C["S06"], 1.0, start=4)
sneak(C["S06"], C["S06"] + 3.6, .9); [TR("S06", a, .5, m, .26) for a, m in ((.55, 72), (1.05, 71), (1.6, 69))]; DM("S06", 0, 3.6, (45, 52, 57, 60), .06, 1300)
DM("S07", 0, 3.6, (33, 45, 52, 56), .11, 1500); [M(C["S07"] + .28 * i, tuba((33, 33, 34, 33, 36, 34)[i % 6], .2), .30 + .016 * i) for i in range(13)]; M(C["S07"] + 1.9, riser(1.7), .22)
sneak(C["S08"], C["S08"] + .85, .8); M(C["S08"] + 1.02, boom(1.4, 42, 2), .95); DM("S08", 1.02, 1.35, (45, 51, 57, 63, 69), .16, 2600); TR("S08", 1.02, 1.2, 81, .26)
sneak(C["S09"], C["S09"] + 2.3, .95); M(C["S09"] + 1.5, riser(.85), .14); DM("S09", 2.32, 1.1, (45, 52, 57, 60, 64), .13, 2400)
DM("S10", 0, 1.9, (33, 45, 51, 57), .13, 1800); [M(C["S10"] + .15 * i, bass(33, .12), .30 + .03 * i) for i in range(12)]; M(C["S10"] + .62, boom(.9), .6)
tara(C["S11"], C["S11"] + 2.6, .85, start=4); M(C["S11"] + 2.9, riser(1.15), .20); M(C["S11"] + 4.05, boom(1.1), .8); DM("S11", 4.05, .6, (45, 51, 57, 63), .14, 2400)
[(M(C["S12"] + a, boom(1), g), M(C["S12"] + a, strs(ms, .36, .01, .2, 3200), .16)) for a, g, ms in ((.36, .6, (45, 52, 57, 64)), (.74, .6, (44, 52, 56, 64)), (1.17, .95, (45, 57, 61, 64, 69)))]
tara(C["S13"], C["S13"] + 2.2, 1.0, start=0); M(C["S13"] + 2.3, boom(1.1), .85); DM("S13", 2.3, .7, (45, 52, 57, 61, 64), .15, 3200); sneak(C["S13"] + 3.0, C["S13"] + 4.5, .8); [M(C["S13"] + 3.1 + .2 * i, basn(m, .18), .18) for i, m in enumerate((48, 47, 46, 45))]; M(C["S13"] + 4.58, cel(93, 1), .18); M(C["S13"] + 4.58, cel(88, 1), .14)
tara(C["S14"], C["S14"] + 3.86, .8, mel=False, start=0); [M(C["S14"] + a, cel(m, .8), .12) for a, m in ((.62, 81), (1.80, 84), (3.45, 88))]; TR("S14", 3.95, .75, 76, .30); TR("S14", 4.75, .60, 80, .30); M(C["S14"] + 4.3, riser(1.22), .2); M(C["S14"] + 5.52, boom(1.6, 40, 2), 1.0); DM("S14", 5.52, .7, (33, 45, 51, 57, 63), .16, 2600); tara(C["S16"], T - .45, 1.1, start=0); M(T - 1.0, riser(1.0), .16)
# effects
pop_ = lambda f=420: (lambda t: np.sin(2 * np.pi * f * t * (1 + 2.5 * t)) * np.exp(-t * 26))(tt(.18)); X(0, lp(nz(T), 420) * .012)
def car(d, pk): t = tt(d); e = np.exp(-((t - pk) / (d * .22)) ** 2); f = 62 * (1.10 - .16 / (1 + np.exp(-(t - pk) * 9))); ph = 2 * np.pi * np.cumsum(f) / SR; return (lp(sum(np.sin(ph * k) / k for k in range(1, 9)), 700) * .5 + bp(nz(d), 300, 2200) * .55) * e
def shutter(): a = hit(.05, 2500, 11000, 70); b = hit(.06, 1500, 8000, 60); o = np.zeros(int(.2 * SR)); o[:len(a)] += a; k = int(.085 * SR); o[k:k + len(b)] += b; return o
bd = lambda: (lambda t: np.sin(2 * np.pi * np.cumsum(3400 + 700 * np.sin(2 * np.pi * 17 * t)) / SR) * np.sin(np.pi * t / .22))(tt(.22)); [E("S01", a, bd(), .030, p) for a, p in ((.3, -.6), (1.3, .5), (2.1, -.4))]
E("S01", .55, paper(.15), .25); E("S01", 2.95, car(2.0, 1.15), .34, .1); E("S01", 4.20, shutter(), .9); E("S01", 4.30, paper(.22), .4)
E("S02", .08, whoosh(.4), .3); E("S02", .43, hit(.25, 80, 1200, 16), .7); E("S02", 2.0, whoosh(.5, 150, 3500), .35); E("S02", 3.3, whoosh(.4), .3); E("S02", 4.29, hit(.09, 700, 5000, 42), 1.5); E("S02", 4.29, hit(.05, 2500, 9000, 70), .6); rl = tt(2.2); E("S02", 2.6, bp(nz(2.2), 1800, 5200) * (np.sin(2 * np.pi * 24 * rl) > .3), .018)
E("S03", .02, creak(.5, 210, 1.3), .14); [E("S03", .55 + .285 * i, hit(.05, 300, 1500, 55), .35, (-.2, .2)[i % 2]) for i in range(4)]
[E("S04", .12 + .286 * i, pop_(300 + 40 * i), .26, .5 - .22 * i) for i in range(6)]; sea = tt(3.1); E("S04", 0, bp(nz(3.1), 250, 1400) * (.6 + .4 * np.sin(2 * np.pi * .45 * sea)), .035); E("S04", .5, hit(.12, 120, 900, 26), .5); E("S04", 2.34, whoosh(.2), .25); E("S04", 2.40, hit(.08, 300, 2400, 40), .7)
E("S05", .18, whoosh(.35), .3); E("S05", .84, hit(.10, 200, 1600, 30), .6); sz = tt(.9); E("S05", 0, bp(nz(.9), 3000, 9000) * (.7 + .3 * rng.random(len(sz))), .035); E("S05", .70, whoosh(.36), .22); E("S05", 1.10, metal((1318, 1976, 2637), 1.0, 4), .16); E("S05", 1.98, whoosh(.45), .22); E("S05", 2.78, metal((1975, 2637, 3951), .9, 5), .14); E("S05", 2.90, metal((1567, 2093, 3136), .9, 5), .12)
[(E("S06", .35 + .27 * i, paper(.20), .42, (-.3, .3)[i % 2])) for i in range(10)]; [E("S06", .02 + .5 * i, tick(), .45) for i in range(7)]; E("S06", 1.46, whoosh(.22), .18)
E("S07", 0, car(3.75, 3.45), .55); [E("S07", a, bd(), .030, p) for a, p in ((.2, .6), (.8, -.5), (1.6, .3))]; mw = tt(3.4); E("S07", .1, np.sin(2 * np.pi * (520 + 160 * mw / 3.4) * mw) * (mw / 3.4) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 7 * mw)), .016)
E("S08", 1.00, shutter(), 1.1); E("S08", 1.02, hit(.2, 90, 1200, 18), .6); E("S08", 0, car(1.0, .1), .22)
[E("S09", .15 + .13 * i, tick(), .5, -.2) for i in range(8)]; E("S09", 1.74, pop_(620), .4); E("S09", 2.24, tick(), .9); E("S09", 2.32, whoosh(.3), .3); hu = tt(3.4); E("S09", 0, np.sin(2 * np.pi * 120 * hu) + .4 * np.sin(2 * np.pi * 240 * hu), .008)
E("S10", .12, whoosh(.5, 200, 5000, .9), .42); E("S10", .62, metal((880, 1320), .3, 14), .18); E("S10", .62, tick(), 1.0); E("S10", 1.42, pop_(700), .4)
E("S11", 0, whoosh(.5), .25); E("S11", 2.55, whoosh(.95, 200, 4500, .8), .32); E("S11", 4.02, bp(nz(.26), 1500, 6000) * np.sin(np.pi * tt(.26) / .26), .10)
[E("S12", a, bp(nz(.24), 1500, 6000) * np.sin(np.pi * tt(.24) / .24), .10, p) for a, p in ((.30, -.4), (.68, .4))]; E("S12", 1.02, whoosh(.17), .3); E("S12", 1.17, hit(.22, 90, 2200, 18), 1.0)
sr = tt(2.6); E("S13", 0, np.sin(2 * np.pi * np.cumsum(np.where((sr * 1.6) % 1 < .5, 660, 880)) / SR) * np.minimum(1, (2.6 - sr) / .8), .016); [E("S13", 1.2 + .14 * i, hit(.07, 200, 1800, 48), .3, (-.4, .4)[i % 2]) for i in range(5)]; [E("S13", 2.26 + .10 * i, metal((2400, 3650, 5200), .28, 16), .30) for i in range(2)]; [E("S13", 3.9 + .14 * i, pop_(420 + 90 * i), .30, (0, -.3, .3)[i]) for i in range(3)]; E("S13", 4.40, whoosh(.2), .25); E("S13", 4.58, metal((1318, 1760), .6, 7), .18)
[(E("S14", d, metal((1046, 1568, 2093), .8, 6), .14), E("S14", d, pop_(440), .25)) for d in (.62, 1.80, 3.45)]; [E("S14", d, whoosh(.42), .26) for d in (.92, 2.22, 3.92)]; E("S14", 5.24, whoosh(.30, 300, 6000, .95), .5); E("S14", 5.52, hit(.24, 80, 1500, 16), 1.2); E("S14", 5.53, metal((523, 784, 1046), .7, 6), .12)
E("S16", -.1, whoosh(.5), .24); E("S16", .12, hit(.08, 300, 2500, 50), .4); E("S16", 1.7, whoosh(1.25, 300, 6000, .9), .32)
master(H + "/voice.flac", M, X, sys.argv[1], T)
