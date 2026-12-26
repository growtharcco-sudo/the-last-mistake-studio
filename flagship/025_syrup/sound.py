"""a barn dance reel for fiddle, accordion, plucked bass, spoons and stamping feet, plus effects. All original, all synthesised."""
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
def reel(a, b, g=1., start=0, mel=True, ch=True, oct=0):
    t = a; i = start
    while t < b - .05:
        r, c = RC[i % 8]
        for q in range(8):
            u = t + q * S6
            if u > b - .04: break
            if q % 4 == 0: M(u, bass(r - (5 if q == 4 and r > 40 else 0), min(.22, b - u)), .54 * g); M(u, stamp(), .22 * g, -.15)
            if q % 4 == 2 and ch: [M(u, acc(m, min(.10, b - u)), .13 * g, pp) for m, pp in zip(c, (-.35, 0, .35))]
            M(u, spoon(), (.05, .025, .10, .04)[q % 4] * g, .35); n = RM[i % 8][q]
            if mel and n: M(u, fid(n + oct, min(S6 * (1.0 if q % 4 != 0 else 1.05), b - u), 1 if q % 8 == 0 else 0, 0), (.62 if q % 4 == 0 else .48) * g, -.06)
        t += 8 * S6; i += 1
def sneak(a, b, g=1.):
    P_ = (62, 0, 65, 68, 0, 67, 62, 0, 61, 64, 0, 67); t = a; i = 0
    while t < b - .05: M(t, pizz(P_[i % 12], .4), .28 * g, -.2) if P_[i % 12] else M(t, spoon(), .05 * g, .2); M(t, bass((38, 38, 33, 37)[i // 3 % 4], .22), .32 * g) if i % 3 == 0 else None; t += S6 * 1.5; i += 1
FD = lambda s, a, d, m, g=.42, sl=0: M(C[s] + a, fid(m, d, sl, .006), g, .05)
DM = lambda s, a, d, ms, g=.12, c=2400: M(C[s] + a, strs(ms, d, .03, .25, c), g)
# score
M(0, boom(1), .5); reel(0, 2.95, 1.0); sneak(3.0, C["S02"], 1.05); FD("S01", 3.05, .9, 74, .22, 2)
reel(C["S02"], C["S03"] - .1, .95, start=4); M(C["S02"] + 1.68, boom(.9), .5); M(C["S02"] + 1.7, cel(86, 1), .13)
DM("S03", 0, 4.8, (38, 50, 57, 62, 65), .11, 1600); [M(C["S03"] + a, cel(m, 1.1), .11, p) for a, m, p in ((.1, 81, -.4), (.55, 77, .3), (1.0, 74, -.2), (1.5, 77, .4), (2.0, 81, -.3), (2.45, 76, .2))]; [(M(C["S03"] + a, basn(m, .22, 2), .26), M(C["S03"] + a, boom(.6), .4)) for a, m in ((3.40, 45), (4.38, 44))]
M(C["S04"], boom(1), .55); reel(C["S04"] + .02, C["S05"], 1.0, start=0); reel(C["S05"], C["S05"] + 3.55, 1.0, start=4); M(C["S05"] + 3.61, boom(1.1), .8); DM("S05", 3.61, .4, (38, 50, 57, 62, 66), .15, 3000)
sneak(C["S06"], C["S07"], 1.0)
[M(C["S07"] + S6 * 4 * i, bass((38, 45, 43, 45)[i % 4], .4), .40) for i in range(7)]; [M(C["S07"] + S6 * 4 * i + S6 * 2, acc(m, .16), .13, p) for i in range(6) for m, p in ((57, -.3), (62, 0), (66, .3))]; FD("S07", .1, .9, 69, .30, 3); FD("S07", 1.05, .5, 66, .30, 2); FD("S07", 1.6, .9, 62, .32, 3); [M(C["S07"] + 2.52 + .20 * i, basn(m, .19, 1), .20) for i, m in enumerate((50, 49, 48, 47))]
DM("S08", 0, .9, (38, 50, 53, 57), .12, 1600); reel(C["S08"] + .85, C["S08"] + 3.0, 1.05, start=0); M(C["S08"] + 2.2, riser(1.2), .18); M(C["S08"] + 3.36, boom(1.2), .85); reel(C["S08"] + 3.4, C["S09"] - .25, .9, start=4); DM("S08", 3.81, 1.3, (50, 57, 62, 66, 69), .13, 3600)
M(C["S09"], boom(1), .5); sneak(C["S09"], C["S10"], 1.0); reel(C["S10"], C["S10"] + 1.7, .9, start=0); DM("S10", 1.7, 3.0, (38, 45, 50, 53), .12, 1500); [M(C["S10"] + 1.8 + .30 * i, tuba((38, 38, 39, 38, 41, 40)[i % 6], .2), .30 + .018 * i) for i in range(10)]
DM("S11", 0, .75, (38, 50, 56), .12, 1500); [M(C["S11"] + .75 + .068 * i, fid((74, 75)[i % 2], .075, 0, 0), .34 + .02 * i) for i in range(11)]; M(C["S11"] + .3, riser(1.2), .24)
M(C["S12"], boom(1.6, 40, 2), .8); DM("S12", 0, .5, (38, 44, 50, 56, 62), .17, 2600); M(C["S12"] + 1.02, cel(93, 1), .14)
reel(C["S13"], C["S13"] + 1.6, .95, start=0); M(C["S13"] + 2.78, boom(1.3), .95); DM("S13", 1.7, 2.3, (33, 45, 50, 53), .12, 1500); [M(C["S13"] + 3.05 + .22 * i, basn(m, .20 if i < 2 else .4, 1), .2) for i, m in enumerate((50, 49, 45))]
[M(C["S14"] + a, cel(m, 1.2), .13, p) for a, m, p in ((.05, 74, -.3), (.55, 78, .3), (1.05, 81, -.2), (1.55, 86, .2))]; DM("S14", 0, 2.2, (50, 57, 62, 66), .07, 1500); [M(C["S14"] + 2.35 + S6 * 4 * i, bass((38, 45, 43)[i % 3], .4), .40) for i in range(3)]; FD("S14", 2.5, .55, 69, .28, 3); FD("S14", 3.05, .55, 66, .28, 3); M(C["S14"] + 3.98, boom(1.4, 42, 2), .9); M(C["S14"] + 3.98, basn(38, .4, 4), .3); reel(C["S16"], T - .45, 1.1, start=0); M(T - 1.0, riser(1.0), .16)
# effects
pop_ = lambda f=420: (lambda t: np.sin(2 * np.pi * f * t * (1 + 2.5 * t)) * np.exp(-t * 26))(tt(.18)); X(0, lp(nz(T), 420) * .012); clang = lambda g=1.: metal((196, 412, 655, 1010), .9, 6) * g; tunk = lambda: metal((150, 330, 520), .30, 16) + hit(.30, 90, 900, 30) * .6
def water(d): t = tt(d); return (bp(nz(d), 700, 5200) * .8 + sum(np.sin(2 * np.pi * np.cumsum(500 + 200 * np.sin(2 * np.pi * r * t)) / SR) for r in (7.3, 11.1)) * .05) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .10)
def slurp(d): t = tt(d); return bp(nz(d), 600, 2600) * (.5 + .5 * np.sin(2 * np.pi * (17 + 9 * t / d) * t)) * (.35 + .65 * t / d) * np.minimum(1, (d - t) / .04)
def drip(f=900): t = tt(.16); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t * 60) + 1.2 * t / .16)) / SR) * np.exp(-t * 24)
def engine(d, up=1.): t = tt(d); f = 46 + 12 * t / d * up; ph = 2 * np.pi * np.cumsum(f) / SR; return lp(sum(np.sin(ph * k) / k ** .8 for k in range(1, 10)), 520) * (.75 + .25 * np.sin(ph / 2)) + bp(nz(d), 200, 900) * .15
E("S01", .55, slurp(2.45), .20); E("S01", 3.02, pop_(700), .35); [E("S01", 4.05 + .26 * i, hit(.05, 300, 1500, 55), .30, .1 + .2 * i) for i in range(4)]
E("S02", 0, whoosh(1.4, 150, 2600, .5), .25); E("S02", 1.46, whoosh(.22), .25); E("S02", 1.68, metal((523, 784, 1318), 1.0, 4), .14); [E("S02", 1.9 + .55 * i, creak(.35, 260, 1.15), .05) for i in range(3)]
wd = tt(4.8); E("S03", 0, bp(nz(4.8), 250, 900) * (.5 + .5 * np.sin(2 * np.pi * .3 * wd)), .05); [(E("S03", a, pop_(500), .35, p), E("S03", a + .32, hit(.14, 180, 2200, 24), .9, p)) for a, p in ((3.05, -.3), (4.05, .3))]; E("S03", 4.08, metal((1318, 1980), .25, 12), .12, .3)
E("S04", .0, engine(3.5), .20); E("S04", 1.1, whoosh(.5, 150, 3500), .35); E("S04", 2.2, whoosh(1.3, 200, 3000, .85), .3); [E("S04", 1.3 + .33 * i, tunk(), .09, .2) for i in range(6)]
E("S05", .1, slurp(1.3), .18, -.2); [E("S05", d, whoosh(.42), .24) for d in (1.12, 2.80)]; E("S05", 1.40, creak(.22, 700, 1.4), .10); E("S05", 1.52, water(1.4), .12); E("S05", 3.61, clang(), .16); E("S05", 3.61, hit(.2, 90, 1500, 18), 1.0)
E("S06", 0, whoosh(1.0, 150, 2600, .5), .22); E("S06", 1.05, pop_(480), .4); [E("S06", 1.45 + .28 * i, drip(1200), .05) for i in range(2)]; E("S06", 2.26, whoosh(.2), .25)
E("S07", 0, water(2.62), .085, .3); E("S07", 2.36, creak(.38, 620, .8), .13, .3); E("S07", .6, slurp(.5), .10, -.3); E("S07", 3.62, drip(760), .45, .3)
[(E("S08", .85 + 1.75 * i / 49, whoosh(.18), .10, (-.6, .6)[i % 2]), E("S08", .85 + 1.75 * i / 49, tunk(), .10, (-.5, .5)[i % 2])) for i in range(0, 49, 3)]; E("S08", 3.10, whoosh(.28), .35); E("S08", 3.34, clang(), .15); E("S08", 3.34, hit(.18, 90, 1500, 20), .9); E("S08", 3.82, metal((1318, 1976, 2637), 1.1, 3.5), .13)
E("S09", 1.5, whoosh(.45, 150, 3500), .32); [E("S09", 1.75 + .35 * i, hit(.07, 200, 1800, 46), .34, (-.1, .1)[i % 2]) for i in range(6)]; E("S09", 3.7, paper(.15), .3)
[(E("S10", a, whoosh(.24), .20), E("S10", b, tunk(), .22), E("S10", b, hit(.09, 120, 1500, 28), .6)) for a, b in ((.15, .55), (.75, 1.10), (1.30, 1.65))]; E("S10", 3.0, hit(.3, 60, 500, 12), .8)
[E("S11", .75 + .143 * i, tunk(), .26, (-.2, .2)[i % 2]) for i in range(6)]; E("S11", .8, creak(.7, 240, 1.5), .15)
E("S12", 0, clang(), .20); E("S12", 0, hit(.3, 70, 1300, 13), .75); [E("S12", .16 + .12 * i, clang(.6 - .12 * i), .20) for i in range(4)]; t_ = tt(.9); E("S12", .2, metal((620, 910), .9, 4) * (.5 + .5 * np.sin(2 * np.pi * (6 + 9 * t_) * t_)), .06, .4); E("S12", 1.04, drip(520), .6)
sr = tt(1.8); E("S13", 0, np.sin(2 * np.pi * np.cumsum(np.where((sr * 1.6) % 1 < .5, 660, 880)) / SR) * np.minimum(1, (1.8 - sr) / .5), .016); [(E("S13", .42 + .18 * i, metal((2400, 3650, 5200), .28, 16), .30, (-.4, 0, .4)[i])) for i in range(3)]; E("S13", 1.55, whoosh(.45), .28); E("S13", 2.78, metal((210, 480, 790, 1240), 1.8, 2.6), .28); E("S13", 2.78, hit(.3, 80, 1400, 14), 1.0)
E("S14", .5, creak(.3, 900, 1.1), .03); E("S14", 1.95, drip(640), .8); E("S14", 2.10, whoosh(.5), .26); [E("S14", 2.6 + .62 * i, bp(nz(.5), 90, 420) * np.sin(np.pi * tt(.5) / .5) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 26 * tt(.5))), .22) for i in range(2)]; E("S14", 3.70, creak(.25, 200, .8), .10); E("S14", 3.98, clang(), .24); E("S14", 3.98, hit(.28, 80, 1500, 15), .8); E("S14", 4.10, clang(.5), .2)
E("S16", -.1, whoosh(.5), .24); E("S16", .12, hit(.08, 300, 2500, 50), .4); E("S16", 1.7, whoosh(1.25, 300, 6000, .9), .32)
master(H + "/voice.flac", M, X, sys.argv[1], T)
