"""a cheeky detective tune for tuba, bassoon, pizzicato and glockenspiel, plus effects. All original, all synthesised."""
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
# score
M(0, boom(1), .7); march(0, 2.2, 1.0, glock=True); M(2.34, boom(1.4, 42, 2), .95); DM("S01", 2.34, 2.1, (38, 45, 50, 53, 57), .13); creep(2.9, C["S02"], .8)
march(C["S02"], C["S03"], 1.0, start=2); creep(C["S03"], C["S04"], .8); DM("S03", 0, 1.9, (38, 44, 50, 53), .10, 1500)
march(C["S04"], C["S05"], .85, mel=False, start=4); M(C["S04"] + 2.5, cel(86, .9), .12)
DM("S05", 0, 4.4, (38, 45, 50, 57, 62), .11, 2000); [M(C["S05"] + .16 * i, cel((74, 77, 81, 86, 89, 86, 81, 77)[i % 8], .6), .06, -.5 + .14 * (i % 8)) for i in range(26)]; [M(C["S05"] + .32 * i, tuba((38, 38, 41, 45)[i % 4], .26), .34) for i in range(13)]
M(C["S06"] + .30, basn(44, .5, 2), .2); M(C["S06"] + .86, boom(1.2), .85); DM("S06", .86, 1.7, (44, 50, 53, 59, 65), .16, 3200); march(C["S06"] + 1.0, C["S07"], .8, mel=False, start=4)
march(C["S07"], C["S07"] + 1.45, .85, start=0, mel=False); creep(C["S07"] + 1.68, C["S08"], .85); [M(C["S07"] + 3.0 + .15 * i, basn(m, .13), .18) for i, m in enumerate((56, 55, 54, 53))]
march(C["S08"], C["S08"] + 2.4, 1.05, start=2, glock=True); DM("S08", 2.48, .85, (50, 57, 62, 66, 69, 74), .17, 3800); [M(C["S08"] + 2.5 + .07 * i, cel(m, 1.0), .11, -.4 + .13 * i) for i, m in enumerate((86, 90, 93, 98, 102, 105))]
creep(C["S09"], C["S09"] + .9, .7); march(C["S09"] + 1.0, C["S10"], .95, start=0, glock=True)
DM("S10", 0, 3.3, (38, 45, 50, 53), .13, 1700); [M(C["S10"] + .2 * i, tuba((38, 38, 39, 38)[i % 4], .17), .30 + .012 * i) for i in range(15)]; M(C["S10"] + 1.6, riser(1.55), .24)
M(C["S11"], pizz(50, .7), .4); M(C["S11"] + .72, boom(1.5, 40, 2), 1.0); DM("S11", .72, 1.0, (50, 56, 62, 65, 71), .18, 3600); [M(C["S11"] + .74 + .06 * i, cel(m, .9), .10, -.3 + .15 * i) for i, m in enumerate((86, 89, 92, 95, 98))]
creep(C["S12"], C["S12"] + 1.3, .9); M(C["S12"] + 1.0, riser(.6), .16); M(C["S12"] + 1.62, boom(1), .8); DM("S12", 1.62, 1.4, (50, 57, 62, 66, 69), .14, 3200); march(C["S12"] + 2.0, C["S13"], .8, mel=False, start=0)
DM("S13", 0, 1.6, (33, 40, 45, 48), .12, 1500); M(C["S13"] + .70, boom(1.3), .95); [M(C["S13"] + .95 + .24 * i, basn(m, .22 if i < 2 else .4, 1), .2) for i, m in enumerate((53, 52, 50))]; [M(C["S13"] + 1.72 + .09 * i, cel(98 + (0, 3, 1, 5)[i % 4], .3), .09, .6 - .1 * i) for i in range(13)]
march(C["S14"], C["S14"] + 3.35, .75, mel=False, start=0); [M(C["S14"] + a, cel(m, .8), .12) for a, m in ((.66, 86), (1.72, 89), (2.98, 93))]; M(C["S14"] + 3.4, riser(1.05), .2); M(C["S14"] + 4.46, boom(1.5, 40, 2), .95); DM("S14", 4.46, .85, (38, 50, 56, 62, 65), .15, 2600); march(C["S16"], T - .45, 1.0, glock=True); M(T - 1.0, riser(1.0), .16)
# effects
pop_ = lambda f=420: (lambda t: np.sin(2 * np.pi * f * t * (1 + 2.5 * t)) * np.exp(-t * 26))(tt(.18)); blip = lambda f=880: (lambda t: (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 30))(tt(.16)); X(0, lp(nz(T), 420) * .012)
E("S01", 2.10, bp(nz(.3), 200, 2500) * np.linspace(.2, 1, int(.3 * SR)), .22); E("S01", 2.34, metal((210, 480, 790, 1240), 1.8, 2.6), .30); E("S01", 2.34, hit(.3, 80, 1400, 14), 1.0)
wv = tt(4.6); E("S02", 0, lp(nz(4.6), 700) * (1 + .4 * np.sin(2 * np.pi * .5 * wv)), .035); gull = lambda: (lambda t: np.sin(2 * np.pi * np.cumsum(1500 - 900 * t + 160 * np.sin(2 * np.pi * 9 * t)) / SR) * np.sin(np.pi * t / .42) ** .7)(tt(.42)); [E("S02", d, gull(), .045, p) for d, p in ((.25, -.6), (.75, -.4), (2.2, .6))]; E("S02", .8, whoosh(.4), .3); E("S02", 1.15, hit(.25, 80, 1200, 16), .7); E("S02", 1.95, whoosh(.9, 150, 3500), .4); E("S02", 3.78, pop_(480), .4)
E("S03", .46, whoosh(.3), .25); E("S03", .52, pop_(300), .45); [E("S03", .7 + .08 * i, pop_(420 + 40 * i), .12, rng.uniform(-.7, .7)) for i in range(9)]
E("S04", 0, whoosh(.8), .28); [E("S04", .95 + .20 * i, blip(740 + 110 * (i % 2)), .16, (-.2, .2)[i % 2]) for i in range(5)]; E("S04", 2.0, whoosh(.3), .22); E("S04", 2.50, metal((900, 1510, 2340, 3400), .5, 9), .22); E("S04", 2.50, hit(.10, 300, 3000, 36), .9)
E("S05", 0, whoosh(1.3, 150, 4000, .4), .36); [E("S05", rng.uniform(.1, 4.2), blip(rng.choice((660, 880, 990, 1320, 1760))), .06, rng.uniform(-.8, .8)) for _ in range(46)]; [E("S05", .1 + .055 * i, tick(), .25) for i in range(17)]
E("S06", .84, creak(.35, 230, 1.3), .14); E("S06", .86, whoosh(.45), .34); wh = tt(.4); E("S06", 1.2, bp(np.sin(2 * np.pi * np.cumsum(2500 + 130 * np.sign(np.sin(2 * np.pi * 34 * wh))) / SR) + nz(.4) * .25, 1500, 6000) * np.sin(np.pi * wh / .4) ** .4, .14); E("S06", 1.25, hit(.12, 150, 1800, 28), .6)
[E("S07", .05 + .13 * i, blip((740, 850)[i % 2]), .08, (-.3, .3)[i % 2]) for i in range(12)]; E("S07", 1.66, whoosh(.3), .25); E("S07", 1.72, paper(.2), .5); E("S07", 2.5, bp(nz(.5), 2000, 7000) * (np.sin(2 * np.pi * 11 * tt(.5)) > 0), .05, -.4)
[E("S08", .05 + .19 * i, hit(.07, 250, 2200, 50), .30, -.6 + .09 * i) for i in range(6)]; fr = tt(3.3); E("S08", 0, np.sin(2 * np.pi * 100 * fr) + .4 * np.sin(2 * np.pi * 200 * fr), .008); E("S08", 1.72, paper(.22), .5); E("S08", 2.1, whoosh(.4), .22); [E("S08", 2.50 + .07 * i, pop_(520 + 60 * i), .16, -.3 + .12 * i) for i in range(6)]
E("S09", .40, whoosh(.5), .22); E("S09", .86, hit(.10, 1200, 9000, 40), .8); E("S09", .92, blip(1320), .25); E("S09", 1.2, whoosh(1.1), .25)
E("S10", .35, whoosh(1.1, 200, 5000, .7), .42); E("S10", 1.9, whoosh(.9, 300, 7000, .7), .46); [E("S10", a, tick(), .5) for a in (.42, 1.45, 1.92, 2.7)]
sc = tt(.66); E("S11", .08, np.sin(2 * np.pi * np.cumsum(500 + 1500 * sc) / SR) * np.sin(np.pi * sc / .66) ** .5, .05); E("S11", .72, metal((1318, 1976, 2637), 1.2, 3.5), .16); E("S11", .72, whoosh(.5, 600, 9000, .2), .3)
E("S12", .05, whoosh(.4), .3); E("S12", .4, paper(.2), .4); E("S12", 1.35, whoosh(.28), .3); E("S12", 1.62, hit(.14, 200, 2500, 28), .9); E("S12", 1.68, metal((1046, 1568, 2093), 1.0, 4), .20); E("S12", 2.05, whoosh(.25), .25); E("S12", 2.28, hit(.16, 120, 1500, 24), .8)
E("S13", .15, bp(nz(.55), 200, 2500) * np.linspace(.2, 1, int(.55 * SR)), .26); E("S13", .70, metal((210, 480, 790, 1240), 1.8, 2.6), .28); E("S13", .70, hit(.3, 80, 1400, 14), 1.0); [E("S13", 1.6 + .065 * i, hit(.04, 800, 6000, 110), .30, .7 - .07 * i) for i in range(20)]; sq = tt(.16); [E("S13", d, np.sin(2 * np.pi * np.cumsum(2700 + 900 * np.sin(2 * np.pi * 6 * sq)) / SR) * np.sin(np.pi * sq / .16), .08, .2) for d in (1.85, 2.45)]
[(E("S14", d, metal((1046, 1568, 2093), .8, 6), .16), E("S14", d, pop_(440), .25)) for d in (.66, 1.72, 2.98)]; [E("S14", d, whoosh(.42), .26) for d in (.95, 2.2, 3.4)]; E("S14", 4.46, metal((1318, 1976, 2637), 1.2, 3.5), .14); E("S14", 4.46, whoosh(.5, 600, 9000, .2), .3)
E("S16", -.1, whoosh(.5), .24); E("S16", .12, hit(.08, 300, 2500, 50), .4); E("S16", 1.7, whoosh(1.25, 300, 6000, .9), .32)
master(H + "/voice.flac", M, X, sys.argv[1], T)
