"""1960s spy guitar over a train rhythm, plus effects"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); from synth import *
J = json.load(open(H + "/timing.json")); T = J["total"]; C = {k: v[0] / 30 for k, v in J["cuts"].items()}; M, X = Bus(T), Bus(T); E = lambda s, t, x, g=1, p=0: X(C[s] + t, x, g, p)
B = 60 / 132
def snare(): t = tt(.18); return (bp(nz(.18), 900, 8000) * np.exp(-t * 26) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 34) * .7)
def kick(): t = tt(.25); return np.sin(2 * np.pi * (52 * t + 3.2 * (1 - np.exp(-t * 40)))) * np.exp(-t * 14)
def chug(a, b, g=1.0):                     # train wheels
    t = a; i = 0
    while t < b: X(t, hit(.09, 180, 1600, 44), g * (.55, .30, .42, .22)[i % 4], (-.3, .3)[i % 2]); t += B / 4 if i % 4 != 3 else B / 4 * 1.0; i += 1
RIFF = [(0, 52), (.75, 55), (1.5, 57), (2, 58), (2.75, 57), (3.5, 55), (4, 52), (5.5, 50), (6, 52)]; RIFF2 = [(0, 64), (.5, 67), (1, 70), (1.5, 69), (3, 67), (3.5, 64), (4.5, 62), (5, 63), (5.5, 64)]
def spy(a, b, g=1.0, lead=True, drums=True, start=0):
    line = [40, 40, 43, 40, 45, 46, 45, 43]; t = a; i = start
    while t < b - .06:
        M(t, bass(line[i % 8], B * .9), .52 * g); M(t + B / 2, bass(line[i % 8], B * .4), .28 * g)
        if drums: M(t, kick(), .55 * g) if i % 2 == 0 else M(t, snare(), .24 * g, .1); M(t, brush(), .11 * g, -.35); M(t + B / 2, brush(.06), .09 * g, -.35)
        if lead:
            for q, m in (RIFF if (i // 8) % 2 == 0 else RIFF2):
                if int(q) == i % 8 and t + (q % 1) * B < b: M(t + (q % 1) * B, twang(m, .62), .26 * g, .25)
        t += B; i += 1
# score
M(0, boom(1.2), .8); M(0, twang(40, 1.8), .5); M(0, twang(52, 1.8), .35, .3); chug(0, C["S02"], .8); M(C["S02"], twang(47, 1.4, .8), .28); M(C["S02"], strs((40, 47, 52, 55), 2.9, .1, .4), .07); M(C["S02"] + 1.85, twang(46, 1.0, .5), .40)
spy(C["S03"], C["S05"], 1.0); chug(C["S03"], C["S04"], .75)
M(C["S05"], strs((28, 40, 46, 52), 3.9, .8, .4, 1200), .13); [M(C["S05"] + 1.1 + k * .6, boom(.6, 42, .6), .5) for k in range(5)]
spy(C["S06"], C["S07"], 1.0, start=8); M(C["S07"], strs((52, 56, 59, 64, 68), 2.2, .05, .5, 3000), .13); [M(C["S07"] + .06 * i, vib(m, 1.8), .11, -.5 + .25 * i) for i, m in enumerate((76, 80, 83, 88, 92))]; M(C["S07"], boom(1), .7)
spy(C["S08"], C["S09"], .72, True, False); t = C["S09"]
while t < C["S09"] + 2.0: M(t, tick(), .18, .3 if int(t * 4) % 2 else -.3); M(t, bass(28, .2), .28); t += B / 2
spy(C["S09"] + 2.02, C["S10"], 1.1, False, True); M(C["S10"], strs((40, 46, 52, 55), C["S11"] - C["S10"], 1.0, .3, 1500), .09); M(C["S10"] + 1.62, twang(40, 1.6, .7), .32)
for k in range(5): M(C["S11"] + k * B * 1.2, kick(), .5); M(C["S11"] + k * B * 1.2 + B * .6, snare(), .13)
M(C["S11"], strs((40, 47, 52, 59), 2.8, .3, .4, 2000), .08); M(C["S17"], strs((39, 45, 51), 2.3, .8, .1, 1200), .08); M(C["S17"] + 1.05, riser(1.2), .20)
M(C["S12"], boom(1.3), .85); M(C["S12"], strs((40, 46, 52, 58, 64), 2.2, .02, .5, 2600), .12); M(C["S12"] + 2.62, boom(1.2), .75); M(C["S12"] + 2.62, strs((39, 45, 51, 57, 63), 1.15, .02, .3, 2800), .12)
spy(C["S13"], C["S14"], 1.0, start=8); M(C["S14"], twang(40, 1.5, .8), .36); spy(C["S15"], C["S15"] + 2.9, .8, False, True); M(C["S15"] + 3.3, riser(1.05), .2); M(C["S15"] + 4.36, boom(1.5, 40, 2), .95); M(C["S15"] + 4.36, strs((28, 40, 46, 52, 58), 1.35, .02, .5, 2000), .13)
spy(C["S16"], T - .8, .95); M(T - .8, bass(40, .7), .5); M(T - 1.0, riser(1.0), .18)
# effects
X(0, lp(nz(T), 420) * .018); t_ = tt(1.7); X(.0, (np.sin(2 * np.pi * 311 * t_) + np.sin(2 * np.pi * 370 * t_)) * np.minimum(1, t_ / .05) * np.minimum(1, (1.7 - t_) / .5) * .5, .16, -.2)
for i in range(12): X(rng.uniform(0, 1.8), paper(rng.uniform(.1, .25)), .10, rng.uniform(-.9, .9))
E("S02", -.08, whoosh(.35), .3); [E("S02", d, hit(.06, 700, 5000, 80), .4, p) for d, p in ((.12, .5), (.30, .3), (.48, .2), (.62, .1), (.74, 0), (.84, 0))]; [E("S02", d, hit(.07, 300, 2600, 60), .45) for d in (.62, 1.06, 1.46)]; E("S02", 1.80, hit(.12, 120, 900, 34), .8); E("S02", 1.98, metal(KEYF, 1.6, 3), .10)
E("S03", 0, boom(1), .6); E("S03", 1.7, whoosh(1.5, 150, 3500), .5); tt2 = tt(1.3); E("S03", 2.0, (np.sin(2 * np.pi * np.cumsum(340 - 50 * tt2 / 1.3) / SR) + np.sin(2 * np.pi * np.cumsum(404 - 60 * tt2 / 1.3) / SR)) * np.sin(np.pi * tt2 / 1.3), .10, .4); E("S03", 4.4, whoosh(1.1, 200, 2500), .28)
E("S04", 0, bp(nz(5), 300, 900) * .4, .05); E("S04", 2.0, whoosh(.75), .3); E("S04", 2.78, hit(.14, 150, 1400, 30), .8); E("S04", 2.84, tick(), .5); E("S04", 3.35, whoosh(.6), .26); E("S04", 3.95, hit(.1, 300, 3000, 40), .8)
z = tt(.28); E("S04", 4.6, bp(np.sign(np.sin(2 * np.pi * 100 * z)) + nz(.28) * .8, 600, 9000) * (np.sin(2 * np.pi * 14 * z) > 0), .24); hum = tt(.5); E("S04", 4.62, np.sin(2 * np.pi * 100 * hum) * np.minimum(1, (.5 - hum) / .1), .12); E("S04", 4.62, boom(.8), .6)
br = tt(1.25); E("S05", 0, bp(np.sin(2 * np.pi * np.cumsum(2900 - 900 * br / 1.25 + 60 * np.sin(2 * np.pi * 31 * br)) / SR) + nz(1.25) * .5, 1200, 9000) * np.minimum(1, (1.25 - br) / .35), .20); E("S05", 1.05, hit(.5, 80, 900, 12), .8); E("S05", 1.15, bp(nz(1.0), 2000, 9000) * np.exp(-tt(1.0) * 4), .16)
for s, a in ((-.8, 1.25), (.8, 1.4), (-.6, 1.5), (.6, 1.6)): [E("S05", a + .11 * i, hit(.07, 250, 1800, 55), .34, s * (1 - i * .1)) for i in range(6)]
E("S05", 2.62, bp(np.sign(np.sin(2 * np.pi * 100 * z)), 500, 6000) * (np.sin(2 * np.pi * 11 * z) > 0), .12); E("S05", 3.0, boom(1, 38), .8)
for i in range(11): E("S06", .06 + .40 * i, whoosh(.24, 200, 2200), .22, -.4 + .08 * i); E("S06", .30 + .40 * i, hit(.14, 90, 900, 30), .55, -.4 + .08 * i)
for i in range(14): E("S07", rng.uniform(0, 1.8), paper(rng.uniform(.12, .3)), .15, rng.uniform(-.8, .8))
[E("S07", d, metal((2093, 3136, 4186, 6270), 1.2, 4), .14, .2) for d in (.30, .38)]
E("S08", .3, hit(.08, 900, 5000, 50), .3); [E("S08", d, hit(.07, 300, 2600, 60), .4) for d in (2.0, 2.4, 2.8)]; [E("S08", 3.85 + .12 * i + .3, hit(.12, 150, 1800, 38), .5) for i in range(5)]
rs = bp(nz(2.0), 500, 2600); w = tt(2.0); E("S09", 0, rs * (.35 + .65 * (np.sin(2 * np.pi * 3.7 * w) * np.sin(2 * np.pi * 9.1 * w) > -.1)), .10, -.3); E("S09", .1, np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(2 * np.pi * .8 * w)) / SR), .022, -.3); E("S09", 2.02, boom(.9), .7); [E("S09", 2.1 + .06 * i, hit(.07, 250, 2200, 55), .4, -.5 + .08 * i) for i in range(14)]; E("S09", 2.05, hit(.4, 200, 3000, 10), .4); E("S09", 2.1, whoosh(.75), .35); [E("S09", 2.1 + .07 * i, paper(.2), .14, rng.uniform(-.6, .6)) for i in range(7)]
for d in (.08, .42, .78): q = tt(.26); E("S10", d, bp(np.sin(2 * np.pi * np.cumsum(1300 + 900 * np.sin(np.pi * q / .26)) / SR) + nz(.26) * .4, 900, 5000) * np.sin(np.pi * q / .26), .14)
E("S10", 1.42, bp(nz(.32), 1500, 11000) * np.sin(np.pi * tt(.32) / .32) ** .5, .42); E("S10", 1.62, whoosh(.5, 300, 3500, .2), .5); fl = tt(1.75); E("S10", 1.66, lp(nz(1.75), 900) * (.6 + .4 * lp(nz(1.75), 14) * 12) * np.minimum(1, (1.75 - fl) / .05), .12); E("S10", 3.40, bp(nz(.6), 1500, 7000) * np.exp(-tt(.6) * 9), .34)
sr = tt(2.4); E("S11", 0, lp(np.sin(2 * np.pi * np.cumsum(np.where(np.sin(2 * np.pi * 1.6 * sr) > 0, 620, 470)) / SR), 1800) * np.minimum(1, (2.4 - sr) / .8), .07, .2); E("S11", .1, whoosh(.9, 100, 1500), .4); E("S11", .85, bp(nz(.35), 300, 3000) * np.exp(-tt(.35) * 9), .35); [E("S11", 1.1 + .17 * i, hit(.08, 300, 2600, 45), .30, (-.2, .2)[i % 2]) for i in range(10)]
E("S17", 0, creak(.7, 230, 1.4), .13); E("S17", .1, tick(), .6); E("S17", 1.35, metal(KEYF, 1.2, 3), .05)
E("S12", .10, metal((880, 1320, 1980, 2970), 2.0, 2.2), .15); [E("S12", 2.62 + .16 * i, metal((880 * r, 1320 * r, 1980 * r), 1.3, 3), .11, -.4 + .2 * i) for i, r in enumerate((1, 1.12, 1.19, 1.34, 1.5))]; E("S12", 2.05, whoosh(.55), .34)
for i in range(7): E("S13", .10 + .20 * i, metal((233 * (1 + .04 * i), 389, 611, 947, 1490), 1.0, 5), .26, (-.4, .4)[i % 2]); E("S13", .10 + .20 * i, hit(.16, 90, 1200, 26), .8, (-.4, .4)[i % 2])
E("S14", .15, whoosh(.55, 200, 2500), .3); [E("S14", .74 + .11 * i, bp(nz(.09), 300, 3000), .20) for i in range(4)]; E("S14", 1.0, paper(.5), .16)
[E("S15", d, metal((1046, 1568, 2093), .8, 6), .17) for d in (.95, 1.80, 2.62)]; [E("S15", d, whoosh(.42), .26) for d in (1.2, 2.05, 3.2)]; [E("S15", 4.36 + .10 * i, metal((880 * r, 1320 * r, 1980 * r), 1.3, 3), .12, -.3 + .2 * i) for i, r in enumerate((1, 1.12, 1.19, 1.41))]
E("S16", -.1, whoosh(.5), .24); E("S16", .12, hit(.08, 300, 2500, 50), .4); E("S16", 1.7, whoosh(1.25, 300, 6000, .9), .34)
master(H + "/voice.flac", M, X, sys.argv[1], T)
