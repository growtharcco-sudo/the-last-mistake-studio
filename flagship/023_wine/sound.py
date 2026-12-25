"""a sly Paris cafe waltz for accordion, plucked bass, harpsichord and pizzicato, plus effects. All original, all synthesised."""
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
# score
M(0, boom(1), .5); waltz(0, 1.80, 1.05, harp=True); M(1.80, basn(45, .30, 3), .18); M(2.14, boom(1.2), .8); sly(2.2, C["S02"], .95)
waltz(C["S02"], C["S03"], 1.0, start=0); M(C["S02"] + 3.6, cel(88, 1), .14)
[M(C["S03"] + .13 * i, hpsi((69, 76, 72, 76, 68, 76, 71, 76, 69, 81, 76, 72)[i % 12], .5), .34, .2) for i in range(24)]; [M(C["S03"] + .52 * i, bass((45, 40, 41, 40, 45, 40)[i], .4), .45) for i in range(6)]; M(C["S03"] + 2.3, riser(.88), .20); DM("S03", 3.20, 1.1, (45, 57, 64, 69, 73), .17, 3600)
sly(C["S04"], C["S05"], 1.0); M(C["S04"] + 1.34, basn(45, .35, 2), .2)
waltz(C["S05"], C["S06"], .95, start=4); waltz(C["S06"], C["S06"] + 2.2, .95, start=0, harp=True); DM("S06", 2.24, 1.05, (57, 64, 69, 73, 76), .15, 3800); [M(C["S06"] + 2.24 + .10 * i, cel(m, .9), .11, -.3 + .2 * i) for i, m in enumerate((81, 85, 88, 93))]
waltz(C["S07"], C["S07"] + 2.95, .85, start=4, harp=True); sly(C["S07"] + 3.0, C["S07"] + 4.5, .8); M(C["S07"] + 3.7, riser(1.0), .20); M(C["S07"] + 4.69, boom(1.4, 42, 2), .95); DM("S07", 4.69, 1.25, (45, 51, 57, 63, 69), .15, 2400)
waltz(C["S08"], C["S08"] + 1.58, .9, start=0); M(C["S08"] + 1.62, pizz(81, .6), .3); DM("S08", 1.62, 2.1, (45, 52, 57, 60, 63), .13, 1800); [M(C["S08"] + 2.35 + .17 * i, basn(m, .15), .18) for i, m in enumerate((52, 51, 50, 49, 48))]
sly(C["S09"], C["S09"] + 2.4, .9); M(C["S09"] + 1.7, riser(.95), .20); M(C["S09"] + 2.64, boom(1.2), .85); DM("S09", 2.64, 1.2, (45, 52, 57, 61, 64, 69), .17, 3800); [M(C["S09"] + 2.66 + .07 * i, cel(m, 1.0), .11, -.4 + .16 * i) for i, m in enumerate((81, 85, 88, 93, 97))]
waltz(C["S10"], C["S17"] + .55, 1.1, start=4, harp=True); M(C["S17"] + .80, boom(1.2), .9); DM("S17", .80, .6, (40, 52, 56, 62, 65), .17, 2600)
DM("S11", 0, 2.9, (33, 45, 52, 58), .12, 1500); [M(C["S11"] + .2 * i, tuba((33, 33, 34, 33)[i % 4], .17), .32 + .012 * i) for i in range(14)]
sly(C["S12"], C["S12"] + 1.9, .9); M(C["S12"] + 1.3, riser(.6), .16); DM("S12", 1.95, 1.6, (45, 51, 57, 60, 66), .15, 2800); [M(C["S12"] + 1.98 + .09 * i, hpsi((93, 88, 84, 81, 76, 72, 69, 64)[i % 8], .4), .20, .5 - .06 * i) for i in range(16)]
DM("S13", 0, 1.55, (33, 40, 45, 48), .12, 1500); M(C["S13"] + .60, boom(1.3), .95); [M(C["S13"] + .82 + .2 * i, basn(m, .18 if i < 2 else .35, 1), .2) for i, m in enumerate((48, 47, 45))]
waltz(C["S14"], C["S14"] + 2.75, .8, mel=False, start=0); [M(C["S14"] + a, cel(m, .8), .12) for a, m in ((.92, 81), (1.66, 84), (2.34, 88))]; M(C["S14"] + 3.0, riser(1.02), .2); M(C["S14"] + 4.02, boom(1.6, 40, 2), .95); DM("S14", 4.02, 1.1, (33, 45, 51, 57, 60), .15, 2200); waltz(C["S16"], T - .45, 1.05, harp=True); M(T - 1.0, riser(1.0), .16)
# effects
pop_ = lambda f=420: (lambda t: np.sin(2 * np.pi * f * t * (1 + 2.5 * t)) * np.exp(-t * 26))(tt(.18)); clink = lambda f=2300: metal((f, f * 1.52, f * 2.31), .7, 6); X(0, lp(nz(T), 420) * .012)
def pour(d): t = tt(d); return bp(nz(d), 500, 2600) * (.6 + .4 * np.sin(2 * np.pi * 13 * t + 3 * np.sin(2 * np.pi * 3.1 * t))) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .08) + sum(np.sin(2 * np.pi * np.cumsum(420 + 260 * t / d + 90 * np.sin(2 * np.pi * r * t)) / SR) * .10 for r in (7.3, 11.9)) * np.minimum(1, (d - t) / .08)
E("S01", .05, clink(), .07, .2); E("S01", .8, clink(2700), .04, -.3); E("S01", 1.74, whoosh(.55, 150, 3500), .42); E("S01", 2.14, hit(.25, 80, 1200, 16), .75); E("S01", 2.25, pour(1.2), .10, .25)
E("S02", .58, whoosh(.4), .3); E("S02", .93, hit(.25, 80, 1200, 16), .7); E("S02", 1.95, whoosh(.6, 150, 3500), .35); cw = tt(5.0); E("S02", .1, bp(nz(5.0), 500, 2200) * (.6 + .4 * np.sin(2 * np.pi * .7 * cw)) * np.minimum(1, cw / 2.5), .035); [E("S02", a, hit(.05, 2500, 11000, 60), .30, p) for a, p in ((3.3, -.5), (3.75, .5), (4.25, -.5), (4.65, .5))]; E("S02", 3.62, metal((1318, 1976, 2637), 1.2, 3.5), .16)
[E("S03", .45 + .42 * i, pop_(380 + 50 * i), .20, (-.4, .4, 0, -.7, .7)[i]) for i in range(5)]; [(E("S03", d, hit(.10, 250, 2200, 32), 1.0), E("S03", d, hit(.05, 1500, 6000, 60), .4)) for d in (3.20,)]; ap = tt(1.1); E("S03", 3.3, bp(nz(1.1), 900, 5000) * (rng.random(len(ap)) > .6) * np.sin(np.pi * ap / 1.1), .10)
[(E("S04", .22 + .16 * i, clink(1500 + 200 * i), .12, (-.3, 0, .3)[i]), E("S04", .22 + .16 * i, hit(.08, 200, 1600, 34), .45)) for i in range(3)]; E("S04", 1.30, paper(.2), .5); E("S04", 1.34, pop_(300), .3)
E("S05", .08, pour(.98), .17); E("S05", .74, whoosh(.38), .25); [(E("S05", 1.28 + .20 * i, pop_(520 + 90 * i), .5, (-.3, 0, .3)[i]), E("S05", 1.28 + .20 * i, hit(.05, 300, 2500, 50), .4)) for i in range(3)]; E("S05", 1.92, whoosh(.42), .25); pr = tt(1.5); E("S05", 2.28, (bp(nz(1.5), 1200, 4200) * .5 + np.sin(2 * np.pi * 190 * pr) * .3) * (np.sin(2 * np.pi * 9.5 * pr) > -.1), .06); [E("S05", 2.72 + .36 * i, paper(.16), .5) for i in range(4)]
[E("S06", .40 + .1 * i, bp(nz(.45), 900, 3000) * np.sin(np.pi * tt(.45) / .45) ** 2, .05, (-.4, 0, .4)[i]) for i in range(3)]; [E("S06", .86 + .08 * i, pop_(520 + 60 * i), .14, -.4 + .16 * i) for i in range(6)]; [(E("S06", 2.24 + .13 * i, pop_(420), .35, (-.4, 0, .4)[i]), E("S06", 2.20 + .13 * i, whoosh(.18), .2)) for i in range(3)]
[(E("S07", .62 + .16 * i, clink(1300 + 150 * i), .10, (0, -.3, .3, -.6, .6)[i]), E("S07", .62 + .16 * i, hit(.09, 160, 1400, 30), .5, (0, -.3, .3, -.6, .6)[i])) for i in range(5)]; E("S07", 1.88, whoosh(.32), .25); E("S07", 2.0, bp(nz(.9), 300, 1500) * np.sin(2 * np.pi * 5 * tt(.9)) ** 2, .06); E("S07", 3.0, whoosh(1.4, 150, 3500, .8), .3); E("S07", 4.69, hit(.16, 120, 2500, 24), 1.0); E("S07", 4.72, metal((1046, 1568, 2093), 1.2, 3), .12)
bd = lambda: (lambda t: np.sin(2 * np.pi * np.cumsum(3400 + 700 * np.sin(2 * np.pi * 17 * t)) / SR) * np.sin(np.pi * t / .22))(tt(.22)); [E("S08", a, bd(), .035, p) for a, p in ((.1, -.6), (.45, -.5), (1.0, .6), (2.9, .5))]; E("S08", 0, whoosh(1.2, 150, 2500, .4), .2); E("S08", 1.62, paper(.22), .6); E("S08", 1.64, pop_(700), .35)
E("S09", .7, whoosh(1.8, 120, 2600, .6), .28); [E("S09", a, hit(.05, 150, 900, 40), .25) for a in (1.12, 1.45, 1.72, 2.02)]; E("S09", 2.64, clink(1700), .16); E("S09", 2.63, hit(.14, 140, 1800, 26), .9); E("S09", 2.7, metal((1318, 1976, 2637), 1.2, 3.5), .12)
pl = tt(1.75); E("S10", -.05, lp(sum(np.sin(2 * np.pi * np.cumsum(88 * k * (1.06 - .10 * pl / 1.75)) / SR) / k for k in range(1, 9)), 1100) * (.8 + .2 * np.sin(2 * np.pi * 21 * pl)) * np.sin(np.pi * pl / 1.75) ** .6, .16); E("S10", 0, whoosh(1.3, 200, 4000, .4), .25)
[E("S17", .04 + .10 * i, hit(.06, 250, 2200, 50), .30, -.6 + .15 * i) for i in range(4)]; E("S17", .62, whoosh(.18), .3); E("S17", .80, hit(.22, 90, 2200, 18), 1.0)
[E("S11", .12 + .16 * i, hit(.07, 200, 1800, 48), .28, (-.3, .3)[i % 2]) for i in range(8)]; [E("S11", 1.50 + .19 * i, hit(.09, 180, 1300, 30), 1.0) for i in range(5)]; sr = tt(2.9); E("S11", 0, np.sin(2 * np.pi * np.cumsum(760 + 240 * np.sin(2 * np.pi * .9 * sr)) / SR), .016)
E("S12", .05, tick(), .8); [E("S12", .80 + .028 * i, hit(.04, 500, 3500, 80), .28, rng.uniform(-.6, .3)) for i in range(18)]; [E("S12", 1.02 + .14 * i, hit(.12, 130, 1700, 28), .9, .3) for i in range(3)]; [E("S12", 1.9 + .06 * i, paper(.12), .30, rng.uniform(-.7, .7)) for i in range(24)]
E("S13", .32, whoosh(.3, 200, 3000), .3); E("S13", .60, metal((210, 480, 790, 1240), 1.8, 2.6), .28); E("S13", .60, hit(.3, 80, 1400, 14), 1.0)
[(E("S14", d, metal((1046, 1568, 2093), .8, 6), .14), E("S14", d, pop_(440), .25)) for d in (.92, 1.66, 2.34)]; [E("S14", d, whoosh(.40), .26) for d in (1.12, 1.88, 2.78)]; E("S14", 4.02, whoosh(.9, 600, 9000, .15), .42); E("S14", 4.02, clink(2100), .14); [E("S14", 4.04 + .035 * i, metal((rng.uniform(2500, 6000), rng.uniform(3000, 8000)), .3, 14), .05, rng.uniform(-.6, .6)) for i in range(16)]; E("S14", 4.34, hit(.18, 100, 1500, 22), .9)
E("S16", -.1, whoosh(.5), .24); E("S16", .12, hit(.08, 300, 2500, 50), .4); E("S16", 1.7, whoosh(1.25, 300, 6000, .9), .32)
master(H + "/voice.flac", M, X, sys.argv[1], T)
