"""a Paris musette waltz that turns Italian once the letter goes to Italy, plus effects (all original)"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); from synth import *
J = json.load(open(H + "/timing.json")); T = J["total"]; C = {k: v[0] / 30 for k, v in J["cuts"].items()}; M, X = Bus(T), Bus(T); E = lambda s, t, x, g=1, p=0: X(C[s] + t, x, g, p)
f0 = lambda m: 440 * 2 ** ((m - 69) / 12)
def reed(m, d, a=.03):                                       # musette accordion: three slightly detuned reeds
    t = tt(d); o = np.zeros_like(t)
    for dt in (-.0035, 0, .0042):
        for h in range(1, 9): o += np.sin(2 * np.pi * f0(m) * (1 + dt) * h * t + h) * (1, .55, .62, .30, .26, .12, .10, .06)[h - 1]
    return lp(o, 5200) * np.minimum(1, t / a) * np.minimum(1, np.maximum(0, d - t) / .06) * .30
def pizz(m, d=.45): t = tt(d); return sum(np.sin(2 * np.pi * f0(m) * h * t) * np.exp(-t * (9 + 4 * h)) / h for h in range(1, 6)) * np.minimum(1, t / .003)
def mando(m, d, r=13):                                       # tremolo mandolin
    o = np.zeros(int((d + .4) * SR)); n = max(1, int(d * r))
    for i in range(n): x = twang(m, .30); a = int(i * d / n * SR); x = x[:len(o) - a]; o[a:a + len(x)] += x * (.55 + .45 * np.sin(np.pi * (i + .5) / n))
    return o
B = 60 / 174
CH = [(45, (57, 60, 64)), (40, (56, 59, 64)), (45, (57, 60, 64)), (38, (57, 62, 65)), (45, (57, 60, 64)), (40, (56, 62, 64)), (41, (57, 60, 65)), (40, (56, 59, 64))]
ML = [[(0, 76, 1), (1, 77, .5), (1.5, 76, .5), (2, 72, 1)], [(0, 74, 1.5), (1.5, 71, .5), (2, 68, 1)], [(0, 69, .5), (.5, 72, .5), (1, 76, 1), (2, 81, 1)], [(0, 80, .5), (.5, 81, .5), (1, 77, 2)], [(0, 76, 1), (1, 74, .5), (1.5, 72, .5), (2, 69, 1)], [(0, 71, .5), (.5, 74, .5), (1, 80, 1), (2, 76, 1)], [(0, 77, .5), (.5, 76, .5), (1, 74, .5), (1.5, 72, .5), (2, 71, 1)], [(0, 71, 1), (1, 76, 2)]]
IT = [(43, (55, 59, 62)), (43, (55, 59, 62)), (38, (54, 57, 60)), (38, (54, 60, 62)), (36, (55, 60, 64)), (43, (55, 59, 62)), (38, (54, 57, 60)), (43, (55, 59, 62))]
IM = [[(0, 74, 2), (2, 71, 1)], [(0, 79, 2), (2, 78, 1)], [(0, 76, 1), (1, 74, 1), (2, 72, 1)], [(0, 69, 3)], [(0, 72, 1), (1, 76, 1), (2, 79, 1)], [(0, 78, 1), (1, 74, 2)], [(0, 72, 1), (1, 71, 1), (2, 69, 1)], [(0, 67, 3)]]
def waltz(a, b, g=1., mel="reed", ch=CH, ml=ML, beat=B, start=0, soft=False):
    t = a; i = start
    while t < b - .08:
        r, c = ch[i % 8]; M(t, bass(r, beat * 1.3), .50 * g); L = lambda q, n: min(n * beat, b - t - q * beat)
        for q in (1, 2):
            if t + q * beat < b - .05: [M(t + q * beat, pizz(m), .11 * g, p) for m, p in zip(c, (-.3, 0, .3))]; None if soft else M(t + q * beat, brush(.07), .08 * g, .3)
        if mel:
            for q, m, n in ml[i % 8]:
                if L(q, n) > .06: M(t + q * beat, reed(m, L(q, n) * .95) if mel == "reed" else mando(m, L(q, n)), (.115 if mel == "reed" else .13) * g, .15)
        t += 3 * beat; i += 1
def tip(a, b, g=1.):                                         # tiptoe pizzicato
    t = a; i = 0
    while t < b - .05: M(t, pizz((45, 52, 48, 51, 45, 52, 50, 51)[i % 8] + 12), .24 * g, -.2); M(t, bass((33, 33, 36, 35)[i // 2 % 4], .22), .20 * g) if i % 2 == 0 else None; t += .26; i += 1
# score
M(0, boom(1), .7); waltz(0, C["S02"], 1.0); M(C["S02"], strs((45, 52, 57, 60), 2.8, .1, .3), .09); tip(C["S02"] + .1, C["S02"] + 1.9, .8); M(C["S02"] + 2.13, pizz(33, .9), .5)
waltz(C["S03"], C["S05"], 1.0); waltz(C["S05"], C["S06"], .95, start=4); tip(C["S06"], C["S06"] + 2.16); waltz(C["S06"] + 2.20, C["S07"], .95, start=6)
M(C["S07"], strs((45, 51, 57, 60), 1.0, .5, .1, 1500), .10); M(C["S07"] + .74, boom(1), .75); waltz(C["S07"] + .78, C["S08"], 1.05, beat=60 / 230, start=2); M(C["S08"], strs((45, 51, 57, 63), 1.8, .05, .3, 2400), .11); tip(C["S08"], C["S09"], .7)
waltz(C["S09"], C["S10"], .75, beat=60 / 118, soft=True); tip(C["S10"], C["S10"] + 3.5, .9); M(C["S10"], strs((33, 45, 51), 3.6, 1.6, .2, 1100), .10); M(C["S10"] + 3.70, strs((45, 52, 57, 61, 64, 69), 1.7, .15, .3, 2800), .14); [M(C["S10"] + 3.75 + .09 * i, vib(m, 1.5), .09, -.4 + .2 * i) for i, m in enumerate((69, 73, 76, 81, 85))]
M(C["S11"], strs((33, 45, 52, 58), 3.7, .3, .3, 1700), .11); tip(C["S11"] + .4, C["S11"] + 1.9, .6); M(C["S11"] + 1.95, boom(1.2), .85); M(C["S11"] + 1.95, strs((44, 50, 56, 59), 1.7, .02, .3, 2400), .11)
tip(C["S12"], C["S12"] + 2.2, .7); waltz(C["S12"] + 2.35, C["S13"], .9, "mando", IT, IM, 60 / 150, soft=True); M(C["S12"] + 5.42, strs((43, 50, 55, 59, 66), .95, .02, .2, 2400), .10)
tip(C["S13"], C["S13"] + 2.6, .8); M(C["S13"], strs((38, 45, 50, 54), 3.3, 2.2, .1, 1500), .09); M(C["S13"] + 2.7, riser(.6), .14); M(C["S13"] + 3.30, strs((43, 50, 55, 59, 62, 67, 71), 1.3, .06, .3, 3600), .19); [M(C["S13"] + 3.32 + .08 * i, vib(m, 1.5), .10, -.5 + .25 * i) for i, m in enumerate((67, 71, 74, 79, 83))]
waltz(C["S14"], C["S17"], .85, "mando", IT, IM, 60 / 150, start=4, soft=True); waltz(C["S17"], C["S17"] + 2.40, .75, "mando", IT, IM, 60 / 150, start=0, soft=True); M(C["S17"] + 3.12, boom(1.2), .9); M(C["S17"] + 3.12, strs((45, 51, 57, 60, 63), .8, .02, .2, 2800), .14)
waltz(C["S15"], C["S15"] + 2.95, .85, None); M(C["S15"] + 3.15, riser(1.05), .2); M(C["S15"] + 4.24, boom(1.5, 40, 2), .95); M(C["S15"] + 4.24, strs((33, 45, 52, 57, 60), 1.0, .02, .3, 2000), .13); waltz(C["S16"], T - .45, 1.0); M(T - 1.0, riser(1.0), .16)
# effects
X(0, lp(nz(T), 420) * .016); bird = lambda: (lambda t: np.sin(2 * np.pi * np.cumsum(3000 + 900 * np.sin(2 * np.pi * 17 * t)) / SR) * np.sin(np.pi * t / .22))(tt(.22)); [X(d, bird(), .035, p) for d, p in ((.5, .7), (.8, .6), (2.7, -.7), (3.6, .5))]
for i in range(12): X(.17 + .349 * i, hit(.07, 200, 1800, 60), .24, (-.15, .15)[i % 2])
sn = tt(1.0); snore = bp(nz(1.0) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 27 * sn))), 150, 900) * np.sin(np.pi * sn) ** 2; [X(d, snore, .16, -.5) for d in (.7, 2.4, 3.3)]
E("S02", 0, paper(.3), .3); E("S02", 1.35, whoosh(.5), .25); E("S02", 2.04, paper(.25), .5); E("S02", 2.22, hit(.10, 200, 2500, 40), .8); E("S02", 2.26, metal((420, 1130, 1760), .7, 7), .14)
E("S03", 0, boom(1), .65); E("S03", .1, metal((523, 784, 1046, 1568), 1.8, 2.4), .10); [E("S03", .6 + .035 * i, bp(nz(.06), 500, 3500) * np.hanning(int(.06 * SR)), .20, rng.uniform(-.7, .7)) for i in range(34)]; E("S03", 1.4, whoosh(1.4, 150, 3500), .4); E("S03", 3.30, hit(.14, 200, 2600, 30), .8); [E("S03", 3.42 + .13 * i, creak(.12, 500, 1.1), .08) for i in range(2)]
[E("S04", .17 + .349 * i, hit(.09, 200, 2200, 48), .32, -.2 + .03 * i) for i in range(12)]; E("S04", 1.4, whoosh(.35), .10)
E("S05", .15, metal((1800, 2700, 4100), .5, 8), .10); E("S05", .30, creak(.35, 260, 1.2), .12); E("S05", .75, whoosh(.6), .3); [(E("S05", 2.30 + .16 * i, hit(.10, 300, 3500, 40), .7, p), E("S05", 2.95 + .17 * i, hit(.18, 150, 1800, 24), .55, p), E("S05", 2.96 + .17 * i, metal((700, 1240, 2100), .5, 8), .07, p)) for i, p in enumerate((0, -.3, .5, -.5))]; [E("S05", 3.75 + .112 * i, hit(.07, 200, 2200, 55), .35, .05 * i) for i in range(8)]; E("S05", 3.7, whoosh(.8), .34)
[E("S06", d, hit(.07, 200, 2400, 50), .55) for d in (.42, .49, .56, .63, .70, .98, 1.05, 1.12, 1.19, 1.26)]; E("S06", 1.9, metal((1500, 2600, 3900), .5, 9), .12); E("S06", 2.02, hit(.06, 1200, 7000, 70), .5); E("S06", 2.22, creak(.5, 300, 1.35), .15); E("S06", 2.24, whoosh(.5), .28); E("S06", 2.3, metal((1046, 1568, 2093), 1.0, 4), .08)
w = tt(.45); wh = lambda: bp(np.sin(2 * np.pi * np.cumsum(2500 + 130 * np.sign(np.sin(2 * np.pi * 34 * w))) / SR) + nz(.45) * .25, 1500, 6000) * np.sin(np.pi * w / .45) ** .4
E("S07", .74, wh(), .17, -.4); E("S07", 1.35, wh(), .13, .4); [E("S07", rng.uniform(.6, 2.9), hit(.07, 200, 2000, 55), .28, rng.uniform(-.8, .8)) for i in range(46)]
E("S08", .02, hit(.12, 300, 3000, 40), .6); E("S08", .03, metal((210, 480), .9, 5), .07); E("S08", 1.12, whoosh(.3), .25)
mur = tt(3.8); E("S09", 0, sum(bp(nz(3.8), f, f * 1.5) * (.5 + .5 * np.sin(2 * np.pi * r * mur + r)) for f, r in ((260, 2.1), (380, 3.3), (520, 2.7), (760, 4.1))) * np.minimum(1, (3.8 - mur) / 1.6), .07); E("S09", 1.0, whoosh(2.1, 150, 2500, .8), .3)
[E("S10", .3 + .22 * i + rng.uniform(-.04, .04), bp(nz(.12), 2500, 8000) * np.hanning(int(.12 * SR)), .12, .4) for i in range(11)]; E("S10", 3.0, whoosh(1.0), .28); E("S10", 3.68, creak(.4, 190, 1.2), .15); E("S10", 3.9, hit(.16, 120, 1500, 28), .5)
E("S11", .28, metal((1318, 1976, 2637), 1.3, 3.5), .12); E("S11", 1.6, whoosh(.4), .3); E("S11", 1.98, hit(.12, 200, 2500, 36), .9); E("S11", 2.8, whoosh(.6), .34)
[E("S12", d, paper(.38), .5) for d in (.42, .90)]; E("S12", 1.6, whoosh(.9), .2); [E("S12", 2.35 + 1.8 * i / 26, bp(nz(.07), 2500, 9000) * np.hanning(int(.07 * SR)), .12, .1) for i in range(26)]; [E("S12", 4.72 + .10 * i, bp(nz(.09), 2000, 8000) * np.hanning(int(.09 * SR)), .20) for i in range(8)]; E("S12", 5.58, bp(nz(.24), 1800, 8000) * np.hanning(int(.24 * SR)), .28)
[E("S13", d, hit(.08, 200, 2000, 50), .35, p) for d, p in ((.2, -.6), (.42, -.5), (.64, -.4), (.86, .6), (1.08, .5), (1.3, .4))]; E("S13", 2.55, hit(.08, 900, 5000, 60), .5); E("S13", 2.64, creak(.55, 170, 1.4), .18); E("S13", 3.3, whoosh(.5), .3)
[E("S14", .6 + .314 * i, hit(.07, 200, 1900, 55), .26, (-.3, .3)[i % 2]) for i in range(9)]; [X(C["S14"] + d, bird(), .035, p) for d, p in ((.4, .7), (1.9, -.6))]
[E("S17", .9 + .045 * i, metal((2093 * 2 ** (i % 5 / 12), 4186), .5, 9), .045, rng.uniform(-.6, .6)) for i in range(22)]; [E("S17", d, hit(.13, 120, 1400, 32), 1.0, .35) for d in (2.72, 2.86, 3.0)]; [E("S17", 3.02 + .025 * i, metal((1900 + 90 * i, 3700 + 70 * i), .4, 10), .05, rng.uniform(-.6, .6)) for i in range(16)]; E("S17", 3.14, hit(.3, 120, 2200, 14), .7, .4); E("S17", 3.3, wh(), .16, .4)
[E("S15", d, metal((1046, 1568, 2093), .8, 6), .17) for d in (.88, 1.58, 2.55)]; [E("S15", d, whoosh(.42), .26) for d in (1.0, 1.95, 3.05)]; E("S15", 4.22, hit(.2, 120, 1500, 22), .9); E("S15", 4.38, metal((1318, 1976, 2637), 1.0, 4), .10)
E("S16", -.1, whoosh(.5), .24); E("S16", .12, hit(.08, 300, 2500, 50), .4); E("S16", 1.7, whoosh(1.25, 300, 6000, .9), .32)
master(H + "/voice.flac", M, X, sys.argv[1], T)
x, _ = sf.read(sys.argv[1]); sf.write(sys.argv[1], (np.tanh(x) / np.tanh(.84) * .845).astype(np.float32), SR)      # match the loudness of case 018
