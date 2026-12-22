"""Case 017, Victor Lustig: every 3D shot. Times inside a shot are local seconds."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib3d import *
import lib3d as L
CUTS = dict(S01=(0, 3.2333), S02=(3.2333, 6.6), S03=(6.6, 11.7), S04=(11.7, 16.4333), S05=(16.4333, 19.9333), S06=(19.9333, 24.1), S07=(24.1, 29.3667),
            S08=(29.3667, 32.7667), S09=(32.7667, 35.7), S10=(35.7, 39.0667), S11=(39.0667, 40.9333), S12=(40.9333, 42.9), S13=(42.9, 49.4667), S14=(49.4667, 55.0),
            S15=(55.0, 58.8333), S16=(58.8333, 64.2), S17=(64.2, 67.3))
DUSK = [(0, (.80, .27, .09)), (.10, (.55, .17, .13)), (.28, (.16, .10, .22)), (.6, (.025, .035, .10)), (1, (.008, .012, .04))]
GREY = [(0, (.34, .38, .40)), (.15, (.22, .28, .33)), (.5, (.07, .11, .16)), (1, (.03, .05, .08))]
NIGHT = [(0, (.075, .085, .16)), (.12, (.035, .05, .11)), (.4, (.012, .02, .05)), (1, (.004, .008, .02))]

def lustig(**k): return figure(hat="top", scarf=RED(), **k)
def paris(seed=3, r0=5.2, haze=(.80, .27, .09), hs=1.0, ymin=-13):
    R = random.Random(seed); T = [building(R.uniform(1.0, 1.5), R.uniform(.8, 1.1), R.uniform(.62, .85), 'paris', i) for i in range(7)]
    plane(400, 400, (0, 0, -.02), hazy("ground", (.075, .072, .068), tuple(c * hs for c in haze))); plane(5.0, 30, (0, -4, 0), mat("lawn", (.05, .085, .03), .95, var=.35, vscale=1.5)); plane(1.3, 34, (0, -4, .008), mat("gravel", (.34, .27, .18), .95, var=.2, vscale=3))
    plane(9, 7, (0, 0, .004), mat("gravel"))
    for i in range(-15, 16):
        for j in range(-9, 27):
            x, y = i * 1.55, j * 1.25
            if abs(x) < 3.1 and y < 5 or math.hypot(x, y) < r0 or y < ymin: continue
            put(R.choice(T), (x + R.uniform(-.05, .05), y, 0), R.choice((0, pi)), (1, 1, R.uniform(.85, 1.25)))
    for s in (-1, 1):
        for i in range(17): tree((s * 2.55, -12 + i * 1.0, 0), R.uniform(.30, .42))
def swing(o, a0, w=3.4, d=.35, base=0): anim(o, "rotation_euler", lambda t: (0, base + a0 * math.exp(-d * t) * math.cos(w * t), .10 * math.sin(1.3 * t)))
def studio(col=(.03, .04, .06), size=60):       # seamless floor and wall
    n = 14; pr = [(-size, 0)] + [(8 + 5 * math.sin(a * pi / 2 / n), 5 - 5 * math.cos(a * pi / 2 / n)) for a in range(n + 1)] + [(13, 60)]
    v = [(x, y, z) for x in (-size, size) for y, z in pr]; m = len(pr)
    return mesh("cyc", v, [(i, i + m, i + m + 1, i + 1) for i in range(m - 1)], mat("cyc", col, .55, var=.15, vscale=.4), True)

def S01(d):
    reset(d, world2=DUSK, strength=1.0); paris(); T = tower(); sun((.75, .55, -.33), 4.2, (1, .60, .30)); area((-9, -14, 9), (0, 0, 4), 900, COOL, 6)
    area((0, -11, 1.0), (0, -1, 2.6), 260, WARM, 3)
    p = empty((0, -1.42, 4.55)); swing(p, .17); tag("SOLD", p, 3.5, 1.75, size=1.95); tube([(0, 0, 0), (0, .25, 1.0), (0, .7, 1.75)], .028, RED(), p)
    F = lustig(loc=(.40, -14.2, 1.50), rz=pi - .12, arms=[(-.36, -.10, .52), (.36, -.10, .52)]); box((4, 2.4, 1.5), (0, -14.6, .78), mat("roof", (.10, .12, .16), .5, var=.3), .05)
    c = empty((.40, -.12, .32), F["root"]); box((.46, .17, .32), (0, 0, 0), LEATHER(), .03, parent=c)
    H = F["hat"]; anim(H, "rotation_euler", lambda t: (-.10 + .28 * io(seg(t, 2.25, 2.6)) * (1 - io(seg(t, 2.8, 3.2))), 0, 0))
    camera(lambda t: path(t, [(0, (-1.5, -12.2, 1.1)), (1.85, (-.7, -11.3, 1.25), lambda x: x), (2.6, (-.45, -17.6, 3.35), io), (3.4, (-.40, -17.9, 3.42), out3)]),
           lambda t: path(t, [(0, (0, 0, 4.7)), (1.85, (0, 0, 4.5), lambda x: x), (2.6, (.12, 0, 4.0), io)]), 33, 5.6, focus=lambda t: (0, -1.3, 4))

def S02(d):
    reset(d, world=(.002, .003, .006)); k = empty(); K = key(k)
    anim(k, "rotation_euler", lambda t: (pi / 2 + .25 * math.sin(t * .9) + (1 - out5(t / .7)) * 5, -1.02 + .07 * t, .30 * math.sin(1.1 * t + .4)))
    area((2.2, -2.5, 3), (0, 0, 0), 190, WARM, 1.2); area((-3, 1.6, 1.5), (0, 0, 0), 260, COOL, 1.6); area((0, 2.5, -2.4), (0, 0, 0), 70, (1, .25, .12), 2); area((.8, -4, .6), (0, 0, 0), 130, (1, .9, .8), 3)
    R = random.Random(4); g = mat("dust", (1, .6, .28), .5, emit=7)
    for i in range(46):
        b = ball(R.uniform(.006, .022), (0, 0, 0), g, n=10); x, y, z, s = R.uniform(-2, 2), R.uniform(-1.5, 4), R.uniform(-3, 3), R.uniform(.1, .4)
        anim(b, "location", lambda t, x=x, y=y, z=z, s=s: (x + .1 * math.sin(t + z), y, z + s * t))
    camera(lambda t: path(t, [(0, (.55, -1.2, -.6)), (1.5, (.2, -2.9, -.2), io), (3.5, (0, -3.3, -.22), out3)]), lambda t: path(t, [(0, (.38, 0, .52)), (1.5, (.03, 0, -.10), io), (3.5, (0, 0, -.22), out3)]), 40, 1.4)

def S03(d):
    reset(d, world2=GREY, strength=1.25); paris(8, haze=(.34, .38, .40), hs=1.25); tower(RUST(), thick=1.12); sun((-.5, .6, -.6), 2.2, (1, .82, .62), 8); area((5, -10, 6), (0, 0, 5), 700, (1, .75, .5), 5)
    text("PARIS", 1.55, .16, (0, -8.4, 1.95), m=RED(), bev=.02); text("1925", 2.05, .18, (0, -8.4, .72), m=WHITE(), bev=.02)
    R = random.Random(5); m = RUST()                    # rust flakes breaking off
    for i in range(150):
        o = mesh("fl", [(-.5, -.4, 0), (.4, -.5, .08), (.55, .3, 0), (-.2, .5, .1)], [(0, 1, 2, 3)], m); s = R.uniform(.015, .05); o.scale = (s, s, s); a = R.uniform(0, 2 * pi); r = R.uniform(.3, 1.6); z0 = R.uniform(2.5, 9.5); T0 = R.uniform(1.0, 4.6); w = [R.uniform(-9, 9) for _ in range(3)]
        anim(o, "location", lambda t, a=a, r=r, z0=z0, T0=T0: (math.cos(a) * r, math.sin(a) * r, z0 - 2.4 * max(0, t - T0) ** 2) if t > T0 else (0, 0, -5)); anim(o, "rotation_euler", lambda t, w=w: tuple(q * t for q in w))
    camera(lambda t: add(path(t, [(0, (.9, -14.0, 1.0)), (1.45, (.35, -12.9, 1.15), lambda x: x), (2.9, (-1.9, -3.7, 4.6), io), (5.2, (1.4, -2.5, 7.3), io)]), shake(t, 1.9, .02, 2)),
           lambda t: path(t, [(0, (0, -6, 1.45)), (1.45, (0, -6, 1.6), lambda x: x), (2.9, (0, 0, 4.9), io), (5.2, (0, 0, 6.5), io)]), 32, 4, focus=lambda t: path(t, [(0, (0, -8.4, 1.4)), (1.5, (0, -8.4, 1.4)), (2.6, (0, -.6, 4.8), io), (5.2, (0, -.4, 6.6))]))

def table(r=1.55, z=.80):
    lathe([(r - .03, z - .09), (r, z - .07), (r, z - .02), (r - .03, z), (0.001, z)], WOOD(), 72); cyl(.16, z - .08, (0, 0, (z - .08) / 2), WOOD(), b=.05); lathe([(.62, 0), (.60, .05), (.16, .12)], WOOD())
    lathe([(r * .80, z + .002), (.001, z + .003)], mat("felt", (.018, .075, .05), .95, bump=.3, bscale=200), 60)
def lamp(z=2.65, e=150):
    lathe([(.10, .30), (.13, .28), (.46, .0), (.44, -.01), (.10, .26)], mat("shade", (.03, .13, .09), .3, coat=.6), 48, (0, 0, z)); tube([(0, 0, z + .3), (0, 0, z + 1.5), (0, 0, z + 4)], .012, BLACK()); ball(.07, (0, 0, z + .03), mat("bulb", (1, .75, .42), .4, emit=30)); point((0, 0, z - .06), e, WARM, .09)
def room():
    plane(30, 30, (0, 0, 0), mat("floor", (.13, .05, .022), .35, var=.4, vscale=1.4, coat=.3)); w = mat("wall", (.12, .028, .03), .8, var=.15, vscale=1)
    box((14, .2, 8), (0, 4.2, 4), w, 0); boxes([((.05, .06, 1.7), (x * .9, 4.07, 1.0)) for x in range(-7, 8)] + [((14, .09, .1), (0, 4.06, 1.9)), ((14, .09, .22), (0, 4.06, .1))], WOOD())
    for x in (-1.75, 1.75): plane(1.2, 2.6, (x, 4.08, 3.4), mat("win", (.12, .2, .42), .3, emit=1.0), (pi / 2, 0, 0)); boxes([((.05, .08, 2.7), (x + a, 4.05, 3.4)) for a in (-.6, 0, .6)] + [((1.3, .08, .05), (x, 4.05, 3.4 + b)) for b in (-1.3, -.4, .5, 1.3)], WOOD())
def letter(loc, rz, parent=None):
    r = empty(loc, parent); r.rotation_euler = (0, 0, rz); box((.34, .46, .008), (0, 0, .004), PAPER(), .002, parent=r)
    boxes([((.24 if i % 4 else .16, .010, .002), (0 if i % 4 else -.04, .11 - i * .032, .0095)) for i in range(7)], BLACK(), r); boxes([((.10, .014, .002), (0, .185, .0095)), ((.18, .010, .002), (0, .155, .0095))], mat("blue", (.02, .05, .25), .6), r)
    lathe([(.050, .008), (.056, .014), (.050, .022), (.036, .019), (.001, .019)], RED(), 26, (.09, -.165, 0), parent=r); return r

def S04(d):
    reset(d, world=(.006, .008, .014)); room(); table(); lamp(2.75, 210); area((-3, -3.8, 3.4), (0, .5, 1), 130, COOL, 2); area((3.2, 1.0, 2.8), (0, .8, 1.2), 90, AMBER, 1.5); area((0, -5, 2.6), (0, 1, 1.2), 70, WARM, 2)
    tower(BRASS(), loc=(-.50, .05, .80), h=1.05, thick=1.6)
    letter((0, -.92, .805), 0); st = empty((.09, -1.085, 0)); lathe([(.052, 0), (.052, .05), (.02, .07), (.022, .13), (.045, .17), (.04, .22), (.001, .24)], BRASS(), 32, parent=st)
    anim(st, "location", lambda t: (.09 + .6 * io(seg(t, .75, 1.3)), -1.085 - .5 * io(seg(t, .75, 1.3)), .83 + .42 * (1 - in3(seg(t, .08, .36))) if t < .5 else (.83 + .9 * io(seg(t, .5, 1.1)) if t < 1.4 else -5)))
    F = lustig(loc=(0, 1.75, 0), arms=[(-.55, -.42, 1.02), (.55, -.42, 1.02)]); arm_anim(F, 0, lambda t: (-.55 + .05 * math.sin(3 * t), -.42, 1.02 + .10 * math.sin(4.3 * t))); arm_anim(F, 1, lambda t: (.55, -.42 + .06 * math.sin(3.7 * t), 1.02 + .10 * math.sin(4.3 * t + 2)))
    greys = [mat("c%d" % i, c, .8, bump=.2, bscale=90) for i, c in enumerate(((.10, .065, .04), (.045, .06, .05), (.09, .085, .08), (.055, .035, .035), (.06, .07, .10)))]
    for i, (a, st_) in enumerate(((-2.62, 1), (2.52, 0), (-.52, 1), (.62, 0))):
        x, y = 1.92 * math.cos(a), 1.98 * math.sin(a) + .05; f = figure((x, y, 0), math.atan2(y, x) - pi / 2, ("bowler", "fedora")[i % 2], greys[i], stache=mat("st%d" % i, ((.25, .12, .05), (.4, .38, .35))[i // 2 % 2], .8) if st_ else False, arms=[(-.22, -.48, .86), (.22, -.48, .86)])
        anim(f["head"], "rotation_euler", lambda t, i=i: (-.10 * max(0, math.sin(5 * (t - 3.0 - .25 * i))) * seg(t, 3 + .25 * i, 3.3 + .25 * i), 0, .15 * math.sin(1.4 * t + i)))
        lx, ly = 1.12 * math.cos(a), 1.12 * math.sin(a); l = letter((0, 0, 0), a + pi / 2)
        anim(l, "location", lambda t, lx=lx, ly=ly, i=i: (lerp(0, lx, out3(seg(t, 1.6 + .16 * i, 2.2 + .16 * i))), lerp(1.2, ly, out3(seg(t, 1.6 + .16 * i, 2.2 + .16 * i))), .806 if t > 1.6 + .16 * i else -.5))
    camera(lambda t: add(path(t, [(0, (.10, -1.55, 1.42)), (.95, (.06, -1.62, 1.50), lambda x: x), (2.3, (-.55, -5.6, 2.7), io), (4.8, (.45, -5.2, 2.45), lambda x: x)]), shake(t, .36, .012, .25)),
           lambda t: path(t, [(0, (.04, -.98, .82)), (.95, (.04, -.96, .82)), (2.3, (0, .35, .92), io), (4.8, (0, .4, .95))]), lambda t: path(t, [(0, 38.), (.95, 38.), (2.3, 28., io)]), 2.4, focus=lambda t: path(t, [(0, (.06, -1.05, .82)), (.95, (.06, -1.05, .82)), (2.2, (0, .6, 1.2), io)]))

def S05(d):
    reset(d, world=(.012, .017, .03)); studio((.13, .022, .02)); tower(loc=(0, 3.2, 0), h=8.2, thick=1.3); spot((-5, -6, 9), (0, 2.5, 3), 5200, WARM, 50, .8, .5); spot((6, 1, 7), (0, 3.2, 4), 4200, (1, .35, .22), 50, .8, .5); area((-7, 4, 5), (0, 3, 4), 700, COOL, 3); area((-1, -7, 4), (0, 0, 1.2), 520, (1, .9, .8), 3); area((-7, -3, 2), (0, 0, 1), 300, COOL, 2)
    iron = mat("lettr", (.30, .30, .32), .35, .9, bump=.15, bscale=20, var=.35, vscale=4)
    for i, (s, z, t0, sz) in enumerate((("7,000", 2.02, .02, 1.95), ("TONS", .74, .34, 1.55))):
        o = text(s, sz, .28, m=iron, bev=.025); anim(o, "location", lambda t, z=z, t0=t0: (0, 0, z + 7 * (1 - in3(seg(t, t0 - .28, t0 + .12)))))
        anim(o, "rotation_euler", lambda t, i=i: (pi / 2, 0, (.05, -.04)[i]))
    RR = random.Random(2)
    for i in range(60):                              # iron chips kicked up by the impact
        o = box((.09, .06, .05), (0, 0, 0), iron, 0); t0 = .12 if i < 34 else .45; vx, vy, vz = RR.uniform(-2.6, 2.6), RR.uniform(-2.6, .4), RR.uniform(1.5, 4.6); x0 = RR.uniform(-1.4, 1.4); sc = RR.uniform(.4, 1.3); o.scale = (sc,) * 3; T = vz / 4.4
        anim(o, "location", lambda t, a=(vx, vy, vz, x0, t0, T): (a[3] + a[0] * min(max(t - a[4], 0), a[5]), -.3 + a[1] * min(max(t - a[4], 0), a[5]), .05 + max(0, a[2] * (t - a[4]) - 4.4 * (t - a[4]) ** 2)) if t > a[4] else (0, 3, -5)); anim(o, "rotation_euler", lambda t, a=(vx, vy, t0, T): tuple(5 * q * min(max(t - a[2], 0), a[3]) for q in (a[0], a[1], a[0])))
    ink = RED(); wd = mat("pad", (.80, .62, .36), .5, var=.15)
    for i, (x, z, t0) in enumerate(((-1.28, 1.25, 1.72), (1.22, 1.55, 1.95), (-.62, 2.1, 2.15), (.70, .95, 2.32), (.05, 1.62, 2.52))):       # bidding paddles
        p = empty((x, -2.6 - .22 * i, 0)); cyl(.36, .05, (0, 0, 0), wd, (pi / 2, 0, 0), p); box((.10, .05, .75), (0, 0, -.68), wd, .02, parent=p); text(str(i + 1), .46, .01, (0, -.036, 0), m=ink, parent=p, bev=.003); ball(.10, (0, 0, -.92), SKIN(), p); cyl(.12, .8, (0, 0, -1.4), COAT(), parent=p)
        anim(p, "location", lambda t, x=x, z=z, t0=t0, i=i: (x, -2.6 - .22 * i, lerp(-1.6, z, back(seg(t, t0, t0 + .32), 2.4)))); anim(p, "rotation_euler", lambda t, i=i: (0, .10 * math.sin(6 * t + i * 2), 0))
    camera(lambda t: add(path(t, [(0, (-.5, -8.1, 1.1)), (1.6, (.1, -7.6, 1.5), lambda x: x), (3.6, (.35, -8.3, 2.0), io)]), shake(t, .14, .10), shake(t, .46, .08)), lambda t: path(t, [(0, (0, 0, 2.7)), (1.6, (0, 0, 2.6)), (3.6, (0, 0, 2.55), io)]), 34, 4, focus=lambda t: path(t, [(0, (0, 0, 1)), (1.6, (0, 0, 1)), (2.0, (0, -2.6, 1), io)]))

def case(parent=None, w=1.5, dp=1.0, h=.34):
    """open briefcase, hinge at the back; returns root, lid (rotate X: 0 closed)"""
    r = empty((0, 0, 0), parent); l = LEATHER(); t = .04; inn = mat("lining", (.35, .02, .03), .85, bump=.2, bscale=120)
    for s, c in (((w, dp, t), (0, 0, t / 2)), ((w, t, h), (0, -dp / 2, h / 2)), ((w, t, h), (0, dp / 2, h / 2)), ((t, dp, h), (-w / 2, 0, h / 2)), ((t, dp, h), (w / 2, 0, h / 2))): box(s, c, l, .015, parent=r)
    plane(w - .06, dp - .06, (0, 0, t + .004), inn, parent=r); lid = empty((0, dp / 2, h), r)
    for s, c in (((w, dp, t), (0, -dp / 2, .15)), ((w, t, .16), (0, -dp, .08)), ((w, t, .16), (0, 0, .08)), ((t, dp, .16), (-w / 2, -dp / 2, .08)), ((t, dp, .16), (w / 2, -dp / 2, .08))): box(s, c, l, .015, parent=lid)
    plane(w - .06, dp - .06, (0, -dp / 2, .126), inn, (pi, 0, 0), lid)
    for x in (-.45, .45): box((.12, .03, .10), (x, -dp / 2 - .025, h - .03), BRASS(), .01, parent=r); box((.09, .16, .05), (x * 1.55, -dp / 2, .16), BRASS(), .012, parent=lid)
    tube([(-.2, -dp / 2 - .02, h * .5), (-.17, -dp / 2 - .14, h * .5), (.17, -dp / 2 - .14, h * .5), (.2, -dp / 2 - .02, h * .5)], .026, l, r); return r, lid

def S06(d):
    reset(d, world=(.006, .008, .014)); room(); table(1.9); lamp(3.15, 280); area((-3, -3.5, 3.2), (0, .5, 1), 150, COOL, 2); area((0, -5, 3), (0, 1, 1.4), 80, WARM, 2); area((3, 1.8, 2.6), (0, .8, 1.2), 60, AMBER, 1.5)
    c, lid = case(); c.location = (0, -.55, .81); TV = 3.22
    anim(lid, "rotation_euler", lambda t: (-lerp(1.72, 0, in3(seg(t, 2.42, 2.64))), 0, 0))
    k = 0
    for lay in range(3):
        for iy in range(2):
            for ix in range(3):
                t0 = .10 + .105 * k; b = bundle(w=.44); x, y, z = -.47 + ix * .47, -.55 - .22 + iy * .43, .90 + lay * .080; k += 1
                b.rotation_euler = (0, 0, random.Random(k).uniform(-.12, .12)); anim(b, "location", lambda t, x=x, y=y, z=z, t0=t0: (x, y, z + 2.6 * (1 - bounce(seg(t, t0, t0 + .46)) if t > t0 else 1)))
    F = lustig(loc=(0, 1.5, .42), arms=[(-.52, -.25, 1.15), (.52, -.25, 1.15)], scale=1.12); B = F["root"]
    anim(B, "location", lambda t: (0, 1.5, .42 if t < TV + .06 else -4)); hat2 = empty((0, 1.5, 2.02))                      # he is gone, the hat falls
    for m_ in list(F["hat"].children): o = m_.copy(); link(o); o.parent = hat2
    anim(hat2, "location", lambda t: (0, lerp(1.5, .45, seg(t, TV, TV + .6)), 2.02 if t < TV else max(.815, 2.02 + .8 * (t - TV) - 4.4 * (t - TV) ** 2)) if t > TV + .06 else (0, 1.7, -5))
    anim(hat2, "rotation_euler", lambda t: (0, 0, 0) if t < TV else (.02, .12 * math.exp(-4 * max(0, t - TV - .55)) * math.sin(22 * (t - TV)), 5 * (t - TV) * math.exp(-1.2 * (t - TV)))); hat2.scale = (1.12,) * 3
    puff((0, 1.45, 1.5), TV - .02, 46, .34, seed=9)
    camera(lambda t: add(path(t, [(0, (.25, -2.7, 2.95)), (2.2, (.05, -4.0, 2.75), io), (3.0, (0, -4.6, 2.45), io), (4.3, (-.15, -4.0, 2.25), out3)]), shake(t, 2.64, .06, .4)),
           lambda t: path(t, [(0, (0, -.5, .95)), (2.0, (0, 0, 1.15), io), (2.8, (0, .7, 1.25), io), (4.3, (0, .6, 1.10), io)]), 34, 2.8, focus=lambda t: path(t, [(0, (0, -.7, .95)), (2.2, (0, -.6, .95)), (2.8, (0, 1.5, 1.2), io), (3.6, (0, 1, .9), io)]))

def phone(parent=None, loc=(0, 0, 0)):
    r = empty(loc, parent); b = mat("bk2", (.015, .015, .018), .18, coat=.6); lathe([(.16, 0), (.165, .03), (.10, .06), (.028, .10), (.024, .42), (.04, .46), (.001, .47)], b, 36, parent=r); lathe([(.03, 0), (.035, .05), (.085, .12), (.08, .125), (.02, .06)], b, 30, (0, -.02, .45), (1.25, 0, 0), r); tube([(.03, 0, .36), (.09, 0, .37), (.10, 0, .37)], .012, BRASS(), r); lathe([(.03, 0), (.028, .16), (.05, .20), (.05, .22), (.001, .22)], b, 24, (.115, 0, .20), parent=r); return r

def S07(d):
    reset(d, world=(.010, .014, .028)); studio((.045, .085, .15)); T = tower(loc=(0, 4.2, 0), h=6.2, thick=1.3); spot((0, -3, 9.5), (0, 4, 2), 4200, COOL, 45, .8, .6); area((-7, 5, 4), (0, 4, 3), 1300, COOL, 3); area((6, 3, 5), (0, 4, 3), 900, AMBER, 2)
    a = spot((-1.8, -2.8, 6), (-1.0, 0, .7), 900, WARM, 26, .35, .12); lit(a, lambda t: 2300 * (1 - .55 * io(seg(t, 2.5, 2.9))))
    b = spot((2.2, -3.2, 6.5), (.95, .2, .8), 1500, WARM, 26, .35, .12); lit(b, lambda t: 3000 * seg(t, 2.82, 2.88)); area((0, -7, 3.4), (0, 0, 1.4), 260, (1, .9, .8), 4)
    f = figure((-.98, 0, 0), .22, "bowler", mat("cb", (.12, .075, .045), .8, bump=.2, bscale=90), stache=mat("stb", (.30, .13, .05), .8), arms=[(-.2, -.35, .8), (.34, -.34, .7)])
    tb = empty((-.28, -.62, 0)); lathe([(.30, .60), (.30, .64), (.001, .645)], WOOD(), 40, parent=tb); cyl(.035, .6, (0, 0, .3), WOOD(), parent=tb); lathe([(.2, 0), (.19, .03), (.04, .06)], WOOD(), parent=tb); phone(tb, (0, 0, .645))
    reach = lambda t: vl((.30, -.32, .70), (.40, -.52, .92), io(seg(t, .25, .85)) * (1 - io(seg(t, 1.25, 1.65)))); arm_anim(f, 1, reach, mat("cb"))
    arm_anim(f, 0, lambda t: vl((-.30, -.22, .62), (-.10, -.27, 1.28), io(seg(t, 1.35, 1.8))), mat("cb"))                 # facepalm
    anim(f["head"], "rotation_euler", lambda t: (.34 * io(seg(t, 1.35, 1.85)), 0, .22 * math.sin(9 * t) * seg(t, 1.0, 1.1) * (1 - seg(t, 1.35, 1.5))))
    for s in (-1, 1):                               # blush
        o = ball(.045, (s * .10, -.165, -.03), mat("blush", (.9, .10, .07), .6), f["head"], (1, .35, .8)); show(o, lambda t: io(seg(t, .9, 1.5)))
    G = lustig(loc=(0, 0, 0), arms=[(-.36, -.12, .55), (.36, -.12, .55)]); gr = G["root"]
    anim(gr, "location", lambda t: (path(t, [(2.3, 3.4), (3.25, .98, out3)]), .15, .09 * abs(math.sin(11 * t)) * (1 - seg(t, 3.0, 3.25)))); anim(gr, "rotation_euler", lambda t: (0, .10 * math.sin(11 * t) * (1 - seg(t, 3, 3.25)), -.5 * (1 - io(seg(t, 3.1, 3.4)))))
    ch = empty((-.38, -.14, .34), gr); box((.42, .15, .30), (0, 0, 0), LEATHER(), .03, parent=ch); arm_anim(G, 1, lambda t: vl((.36, -.12, .55), (.42, -.20, 1.62), back(seg(t, 3.5, 3.85))))
    p = empty(); anim(p, "location", lambda t: (0, 2.7, lerp(9.5, 4.35, bounce(seg(t, 3.62, 4.2))))); anim(p, "rotation_euler", lambda t: (0, .13 * math.exp(-.9 * max(0, t - 4)) * math.sin(5 * (t - 3.9)) * seg(t, 3.9, 4), 0))
    tag("FOR SALE", p, 3.1, 1.25, size=1.08); tag("AGAIN", empty((0, -.05, -1.62), p), 1.7, .62, RED(), .62, WHITE()); tube([(0, 0, 0), (0, .2, 2), (0, .4, 6)], .025, RED(), p)
    camera(lambda t: add(path(t, [(0, (-.55, -3.3, 1.15)), (2.2, (-.62, -2.75, 1.2), lambda x: x), (3.1, (.15, -6.6, 1.75), io), (5.4, (0, -7.1, 1.95), lambda x: x)]), shake(t, 3.86, .05)), lambda t: path(t, [(0, (-.72, 0, 1.02)), (2.2, (-.78, 0, 1.12), lambda x: x), (3.1, (.05, 1, 2.05), io), (5.4, (0, 1, 2.45), io)]), 34, 2.8, focus=lambda t: path(t, [(0, (-.9, -.2, 1.2)), (2.4, (-.9, -.2, 1.2)), (3.1, (.6, .3, 1.2), io)]))

def gear(r, n, m, loc, spd, parent=None):
    v = []; k = n * 4
    for y in (-.05, .05):
        for i in range(k): a = 2 * pi * i / k; q = r * (1.13 if i % 4 in (1, 2) else 1); v.append((q * math.cos(a), y, q * math.sin(a)))
    o = mesh("gear", v, [tuple(range(k)), tuple(reversed(range(k, 2 * k)))] + [(i + k, (i + 1) % k + k, (i + 1) % k, i) for i in range(k)], m, loc=loc, parent=parent); bevel(o, .012, 2)
    cyl(r * .35, .16, (0, 0, 0), BLACK(), (pi / 2, 0, 0), o)
    for i in range(5): cyl(r * .13, .115, (r * .66 * math.cos(i * 1.2566), 0, r * .66 * math.sin(i * 1.2566)), BLACK(), (pi / 2, 0, 0), o)
    anim(o, "rotation_euler", lambda t: (0, spd * t, 0)); return o

def S08(d):
    reset(d, world=(.008, .010, .016)); plane(30, 30, (0, 0, 0), mat("conc", (.10, .095, .09), .5, var=.4, vscale=1)); box((14, .2, 8), (0, 3.4, 4), mat("brk", (.16, .065, .04), .9, var=.5, vscale=2.5, bump=.6, bscale=12), 0)
    g = mat("mach", (.025, .075, .065), .35, .4, coat=.4, bump=.05); D = STEEL()
    for x in (-1.05, 1.05): box((.16, 1.5, 2.3), (x, .4, 1.15), g, .05)
    box((2.4, 1.6, .22), (0, .4, .30), g, .05); box((2.4, .3, .26), (0, .5, 2.28), g, .05)
    for z, y, r, s in ((1.62, .35, .34, 5), (.93, .35, .34, -5), (1.27, 1.0, .2, 7)):
        o = cyl(r, 1.94, (0, y, z), D, parent=None, b=.05); o.rotation_mode = 'ZYX'; anim(o, "rotation_euler", lambda t, s=s: (0, pi / 2, s * t))
    for r, n, l, s in ((.42, 14, (1.24, .35, 1.62), 5), (.42, 14, (1.24, .35, .74), -5), (.24, 9, (1.24, 1.0, 1.35), -8.7)):
        p = empty(l); p.rotation_euler = (0, 0, pi / 2); gear(r, n, BRASS(), (0, 0, 0), s, p)
    gear(.62, 20, BRASS(), (-.62, 1.4, 2.75), 1.6); gear(.40, 13, STEEL(), (.36, 1.42, 3.0), -2.46)
    # notes shoot out of the rollers toward the camera, then fall in a heap
    R = random.Random(7)
    for i in range(44):
        T0 = -.9 + i * .10; x = R.uniform(-.55, .55); vx = R.uniform(-.35, .35); vy = R.uniform(1.5, 2.6); vz = R.uniform(.7, 1.9); w = [R.uniform(-4, 4) for _ in range(3)]; o = note(bend=.12, w=.56); zf = .04 + R.uniform(0, .25)
        def P(t, T0=T0, x=x, vx=vx, vy=vy, vz=vz, zf=zf):
            q = t - T0
            if q < 0: return (0, 1, -4)
            z = 1.275 + vz * q - 1.9 * q * q; q2 = q if z > zf else (vz + math.sqrt(vz * vz + 7.6 * (1.275 - zf))) / 3.8; return (x + vx * q2, .1 - vy * q2, max(zf, z))
        def Q(t, T0=T0, w=w, vz=vz, zf=zf): q = min(max(0, t - T0), (vz + math.sqrt(vz * vz + 7.6 * (1.275 - zf))) / 3.8); k = seg(q, .05, .4); return (w[0] * q * k * .5, w[1] * q * k * .5, w[2] * q * k)
        anim(o, "location", P); anim(o, "rotation_euler", Q)
    for i in range(60): note((R.gauss(0, .75), R.uniform(-2.6, -.4), .02 + R.uniform(0, .16)), (R.uniform(-.3, .3), R.uniform(-.3, .3), R.uniform(0, 6)), .1, .56)
    F = lustig(loc=(-1.52, -.55, 0), rz=.45, arms=[(-.3, -.3, .7), (.40, -.30, .95)]); anim(F["head"], "rotation_euler", lambda t: (.06 * math.sin(6 * t), 0, .2))
    point((-.2, -1.0, 3.7), 230, WARM, .15); area((3, -3.5, 3), (0, 0, 1.3), 260, WARM, 1.5); area((-3.5, -3, 2.8), (0, 0, 1.4), 200, COOL, 2); point((0, .75, .75), 25, (1, .3, .1), .1)
    camera(lambda t: path(t, [(0, (.45, -1.35, 1.38)), (.9, (.40, -1.7, 1.4), lambda x: x), (2.2, (.45, -6.2, 2.3), io), (3.5, (.25, -6.5, 2.35), out3)]), lambda t: path(t, [(0, (0, .2, 1.3)), (.9, (0, .2, 1.32)), (2.2, (-.18, 0, 1.18), io)]), 34, 2.8, focus=lambda t: path(t, [(0, (0, 0, 1.3)), (1, (0, 0, 1.3)), (2.2, (-.2, -.2, 1.3), io)]))

def newyork(seed=2, street=2.0, n=8, far=14, ny0=-3):
    R = random.Random(seed); T = [building(R.uniform(1.3, 1.8), R.uniform(1.3, 1.8), h, 'ny', i) for i, h in enumerate((3.2, 4.4, 5.6, 7.2, 3.8, 6.2))]
    plane(120, 120, (0, 0, 0), mat("asph", (.022, .024, .03), .16, bump=.25, bscale=6, var=.4, vscale=1.2)); sw = mat("walk", (.12, .12, .13), .6, var=.2)
    for s in (-1, 1): box((5, 80, .10), (s * (street + 2.5), 20, .05), sw, .02)
    for j in range(ny0, far):
        for s in (-1, 1):
            for q in range(3): put(R.choice(T), (s * (street + 1.35 + q * 1.95), j * 1.95, .08), R.choice((0, pi / 2, pi)), (1, 1, R.uniform(.8, 1.2)))
    return R

def S09(d):
    reset(d, world2=NIGHT, strength=1.6); newyork(2, 1.55); sun((.4, .5, -.8), .5, COOL, 4); D = empty((0, 6.2, 0)); o = text("$", 5.6, .42, (0, 0, 2.55), m=GOLD(), parent=D, bev=.05)
    box((2.1, 1.3, .5), (0, 6.2, .25), mat("ped", (.10, .10, .11), .5), .04)
    anim(D, "rotation_euler", lambda t: (.10 * in3(seg(t, 1.2, 3)), .30 * in3(seg(t, 1.0, 2.9)) + .025 * math.sin(26 * t) * seg(t, .8, 1.4), 0))
    spot((-1.2, .5, .6), (0, 6, 2.8), 1500, WARM, 45, .6, .3); spot((1.3, 2, 6.5), (0, 6, 2.5), 1100, AMBER, 50, .6, .3); area((0, 11, 6), (0, 6, 3), 700, (1, .4, .2), 2)
    rain(150, ((-1.7, 1.7), (-2.2, 7), (-1, 9)), 3, .36, 1.7); rain(18, ((-.8, .8), (-3.6, -2.6), (-3, 7)), 5, .30, 2.1)
    camera(lambda t: add(path(t, [(0, (.55, -5.0, 4.6)), (3.1, (-.25, -2.0, 1.25), lambda x: io(x) * .5 + x * .5)]), shake(t, 1.6, .02, 1.5, 24)), lambda t: path(t, [(0, (0, 6, 2.4)), (3.1, (0, 6, 2.9))]), 30, 4, focus=lambda t: (0, 5.6, 2.6))

def car(loc, rz):
    r = empty(loc); r.rotation_euler = (0, 0, rz); b = mat("carb", (.012, .014, .02), .14, .2, coat=1); c = STEEL()        # front is -Y
    box((.86, 1.0, .50), (0, .55, .98), b, .10, parent=r); box((.92, 2.3, .40), (0, .25, .60), b, .09, parent=r); box((.62, .95, .36), (0, -.75, .74), b, .10, parent=r); box((.46, .05, .38), (0, -1.24, .72), c, .02, parent=r); box((.70, .02, .26), (0, .04, 1.06), mat("glass", (.05, .07, .1), .05), .01, parent=r)
    for s in (-1, 1):
        for y in (-.80, 1.05): cyl(.27, .16, (s * .46, y, .27), BLACK(), (0, pi / 2, 0), r); cyl(.13, .18, (s * .46, y, .27), c, (0, pi / 2, 0), r); lathe([(.36, -.12), (.38, 0), (.36, .12)], b, 40, (s * .46, y, .27), (0, pi / 2, 0), r, arc=2 * pi)
        cyl(.115, .12, (s * .34, -1.22, .82), c, (pi / 2, 0, 0), r); cyl(.10, .02, (s * .34, -1.29, .82), mat("hl", (1, .82, .55), .3, emit=26), (pi / 2, 0, 0), r)
    box((1.05, .06, .07), (0, -1.36, .42), c, .02, parent=r); return r

def S10(d):
    reset(d, world2=NIGHT, strength=1.2); newyork(5, 2.3, far=12, ny0=0); 
    for s, y in ((-1, 1.2), (1, 4), (-1, 7)):
        p = empty((s * 2.15, y, .1)); tube([(0, 0, 0), (0, 0, 1.4), (0, 0, 2.9), (-s * .1, 0, 3.15), (-s * .45, 0, 3.2)], .035, BLACK(), p); ball(.11, (-s * .47, 0, 3.10), mat("bulb", (1, .75, .42), .4, emit=30), p); point((-s * .47, 0, 2.95), 130, WARM, .1, p)
    car((-.72, 4.3, 0), .10); car((1.0, 5.2, 0), -.14)
    for x, y in ((-.72, 2.9), (1.0, 3.8)): spot((x, y, .82), (x * .3, -3, .4), 420, (1, .85, .6), 55, .7, .06)
    F = lustig(loc=(0, 0, 0), arms=[(-.36, -.12, .55), (.36, -.12, .55)]); up = lambda t, s: vl((s * .36, -.12, .55), (s * .52, -.10, 1.50), back(seg(t, 1.75, 2.1)))
    arm_anim(F, 0, lambda t: up(t, -1)); arm_anim(F, 1, lambda t: up(t, 1)); anim(F["root"], "location", lambda t: (0, path(t, [(0, 1.0), (1.45, 0., out3)]), .05 * abs(math.sin(9 * t)) * (1 - seg(t, 1.2, 1.45)))); anim(F["head"], "rotation_euler", lambda t: (0, 0, .7 * io(seg(t, 1.35, 1.5)) - 1.4 * io(seg(t, 1.6, 1.8)) + .7 * io(seg(t, 1.95, 2.1))))
    sc = empty((.52, .05, .22)); box((.5, .18, .34), (0, 0, 0), LEATHER(), .03, parent=sc); anim(sc, "location", lambda t: (.44 + .1 * seg(t, 1.75, 2), path(t, [(0, .95), (1.45, -.05, out3)]), max(.18, .36 - .8 * seg(t, 1.75, 1.95))))
    tr = mat("trench", (.24, .165, .085), .8, bump=.2, bscale=80)
    for s, t0 in ((-1, 1.1), (1, 1.3)):
        a = figure((0, 0, 0), 0, "fedora", tr, arms=[(-.2, -.5, .98), (.2, -.5, .98)], hatm=mat("fh", (.10, .06, .035), .7)); r = a["root"]
        anim(r, "location", lambda t, s=s, t0=t0: (s * path(t, [(t0, 3.2), (t0 + .6, 1.02, out3)]), -.30, .07 * abs(math.sin(14 * t)) * (1 - seg(t, t0 + .45, t0 + .6)))); r.rotation_euler = (0, 0, s * -1.15 + (0 if s < 0 else 0)); r.rotation_euler = (0, 0, -s * -1.15 if s < 0 else -1.15)
        r.rotation_euler = (0, 0, 1.15 if s < 0 else -1.15); fl = cyl(.045, .24, (0, -.60, 1.0), STEEL(), (pi / 2, 0, 0), r); ball(.043, (0, -.73, 1.0), mat("fl", (1, .9, .7), .3, emit=40), r)
        l = spot((0, 0, 0), (0, -1, 0), 160, (1, .9, .7), 34, .6, .03); l.parent = r; l.location = (0, -.76, 1.0)
    rb = point((-2.0, 2.2, 1.6), 0, (1, .05, .04), .2); bb = point((2.0, 2.2, 1.6), 0, (.08, .2, 1), .2); lit(rb, lambda t: 260 * (math.sin(13 * t) > 0) * seg(t, 1.0, 1.2)); lit(bb, lambda t: 260 * (math.sin(13 * t) <= 0) * seg(t, 1.0, 1.2))
    area((0, -5, 3.4), (0, 0, 1), 55, COOL, 3)
    camera(lambda t: add(path(t, [(0, (.9, -5.6, .55)), (1.35, (.3, -5.3, .75), lambda x: x), (2.0, (-.15, -4.9, 1.0), io), (3.5, (-.4, -4.5, 1.1), out3)]), shake(t, 1.75, .03)), lambda t: path(t, [(0, (0, .8, 1.45)), (1.4, (0, .1, 1.05)), (3.5, (0, 0, .92), io)]), 32, 2.4, focus=lambda t: path(t, [(0, (0, 1, 1.2)), (1.45, (0, 0, 1.2), out3)]))

def S11(d):
    reset(d, world=(.01, .012, .02)); plane(20, 20, (0, 0, 0), mat("desk", (.13, .055, .025), .75, var=.5, vscale=1.1)); c, lid = case(w=1.7, dp=1.15, h=.40); anim(lid, "rotation_euler", lambda t: (-1.95 * back(seg(t, .04, .34), 1.2), 0, 0))
    cl_ = [((.02, .03, .05), .5), ((.75, .72, .66), .4), ((.17, .02, .03), .5), ((.09, .10, .12), .5), ((.70, .66, .55), .4), ((.05, .07, .13), .5)]
    for i, ((col), s) in enumerate(cl_):
        x, y = (-.42, .42)[i % 2], (-.26, .27)[(i // 2) % 2]; m = mat("cloth%d" % i, col, .9, bump=.5, bscale=9); o = empty(); box((.72, .46, .09), (0, 0, 0), m, .035, parent=o); box((.30, .44, .03), (0, 0, .055), m, .015, parent=o); a = random.Random(i).uniform(-.1, .1); t0 = .16 + .05 * i
        anim(o, "location", lambda t, x=x, y=y, i=i, t0=t0: (x * (1 + .55 * math.sin(pi * seg(t, t0, t0 + 1.0))), y, .10 + .11 * (i // 4) + (1.15 + .25 * (i % 3)) * math.sin(pi * seg(t, t0, t0 + 1.0)))); anim(o, "rotation_euler", lambda t, a=a, t0=t0, i=i: ((2 * pi if i % 2 else 0) * io(seg(t, t0, t0 + 1)), (0 if i % 2 else -2 * pi) * io(seg(t, t0, t0 + 1)), a))
    for s in (-1, 1): cone = lathe([(.022, 0), (.06, .10), (.055, .13), (.001, .14)], RED(), 20, (0, 0, 0), (0, s * pi / 2, 0)); anim(cone, "location", lambda t, s=s: (s * .012, -.2, .32 + 1.7 * math.sin(pi * seg(t, .2, 1.3)))); cone.scale = (1, 1.6, 1)
    point((0, -.4, 2.9), 100, WARM, .25); area((-2.5, -1.5, 2), (0, 0, .4), 55, COOL, 1.5); area((2, 1.8, 1.6), (0, 0, .5), 45, AMBER, 1)
    camera(lambda t: add(path(t, [(0, (.3, -1.7, 2.6)), (1.9, (-.1, -1.95, 2.95), out3)]), shake(t, .30, .03, .3)), lambda t: (0, .05, .52), 32, 4, focus=lambda t: (0, -.2, .6))

def S12(d):
    reset(d, world=(.004, .005, .009)); plane(20, 20, (0, 0, 0), mat("desk", (.05, .02, .01), .7, var=.5, vscale=1.1)); l = LEATHER(); w = empty((0, 0, .03))
    H = []
    for s in (-1, 1):
        h = empty((0, 0, 0), w); box((.95, 1.35, .06), (s * .49, 0, 0), l, .03, parent=h); box((.86, 1.1, .03), (s * .47, -.10, .045), mat("lth2", (.17, .055, .02), .5, bump=.3, bscale=60), .012, parent=h); box((.86, .80, .03), (s * .47, -.25, .07), l, .012, parent=h); H.append(h)
        boxes([((.86, .006, .004), (s * .47, .14, .088)), ((.86, .006, .004), (s * .47, -.63, .088))], mat("stitch", (.6, .45, .25), .8), h); anim(h, "rotation_euler", lambda t, s=s: (0, -s * lerp(1.50, .06, back(seg(t, .0, .36), 1.1)), 0))
    k = empty(); K = key(k, s=.50); T0 = .62
    anim(k, "location", lambda t: path(t, [(T0, (.0, -.25, .08)), (T0 + .75, (0, -.42, 1.15), out3), (2.2, (0, -.46, 1.22))])); anim(k, "rotation_euler", lambda t: (lerp(0, .95, out3(seg(t, T0, T0 + .8))), lerp(-pi / 2 * 0, 0, 1), lerp(-6.0, -.45, out3(seg(t, T0, T0 + 1.0))) - .25 * seg(t, T0 + 1, 2.4)))
    show(k, lambda t: float(t > T0)); point((0, -.6, 3.2), 120, WARM, .2); area((-1.8, .8, 1.6), (0, -.2, 1), 45, COOL, 1); area((1.6, -1.4, 2.2), (0, -.3, 1.1), 26, WARM, .8); g = point((0, .05, .35), 0, AMBER, .1); lit(g, lambda t: 30 * seg(t, T0 - .1, T0 + .3))
    camera(lambda t: path(t, [(0, (.1, -1.5, 3.1)), (.62, (.05, -1.75, 2.9), out3), (1.5, (0, -1.95, 2.35), io), (2.1, (0, -1.85, 2.2))]), lambda t: path(t, [(0, (0, 0, 0)), (.62, (0, -.1, .15)), (1.4, (0, -.36, .95), io)]), 36, 2, focus=lambda t: path(t, [(0, (0, 0, .05)), (T0, (0, -.2, .1)), (T0 + .6, (0, -.45, 1.15), out3)]))

def S13(d):
    reset(d, world=(.006, .008, .013)); tile = mat("tile", (.62, .60, .52), .12, coat=.5, var=.12, vscale=2); dk = mat("tileg", (.03, .13, .11), .15, coat=.5)
    plane(20, 20, (0, 0, 0), mat("sfl", (.09, .09, .095), .25, var=.4, vscale=2)); box((12, .3, 8), (0, 1.6, 4), mat("grout", (.15, .14, .12), .9), 0)
    boxes([((.375, .03, .185), (-3.0 + i * .39 + (.195 if j % 2 else 0), 1.44, .1 + j * .2)) for i in range(16) for j in range(24) if not (j in (15, 16, 17, 18, 19, 20))], tile); boxes([((.375, .035, .185), (-3 + i * .39, 1.44, .1 + j * .2)) for i in range(16) for j in (15, 20)], dk)
    box((6.4, .05, .82), (0, 1.43, 3.62), dk, .01); text("TIMES SQUARE", .52, .015, (0, 1.39, 3.62), m=mat("tw", (.85, .80, .66), .2, coat=.5), bev=.004)
    st = mat("lock", (.10, .16, .15), .35, .6, coat=.3, var=.25, vscale=3); W, H = .74, .62; z0 = .12; tx, tz = 0, z0 + 2.5 * H
    for i in range(-3, 4):
        for j in range(5):
            x, z = i * W, z0 + (j + .5) * H
            if i == 0 and j == 2: continue
            box((W - .03, .60, H - .03), (x, 1.05, z), st, .015); box((W - .12, .02, H - .12), (x, .745, z), st, .012); cyl(.035, .03, (x + .24, .73, z), BRASS(), (pi / 2, 0, 0)); boxes([((.22, .01, .014), (x, .73, z + .17 + .035 * q)) for q in range(2)], BLACK())
    for s, c in (((.03, .6, H), (-W / 2 + .015, 1.05, tz)), ((.03, .6, H), (W / 2 - .015, 1.05, tz)), ((W, .6, .03), (0, 1.05, tz - H / 2 + .015)), ((W, .6, .03), (0, 1.05, tz + H / 2 - .015)), ((W, .03, H), (0, 1.34, tz))): box(s, c, mat('inner', (.30, .17, .07), .4, .5), .006)
    hinge = empty((-W / 2 + .03, .745, tz)); box((W - .05, .035, H - .05), (W / 2 - .03, 0, 0), st, .012, parent=hinge); box((W - .14, .02, H - .14), (W / 2 - .03, -.022, 0), st, .012, parent=hinge); cyl(.045, .03, (W / 2 - .03 + .24, -.03, 0), BRASS(), (pi / 2, 0, 0), hinge); boxes([((.22, .01, .014), (W / 2 - .03, -.036, .17 + .035 * q)) for q in range(2)], BLACK(), hinge); TO = 2.12
    anim(hinge, "rotation_euler", lambda t: (0, 0, -2.05 * back(seg(t, TO, TO + .55), .8)))
    k = empty((0, 0, 0), hinge); kk = empty((0, 0, 0), k); K = key(kk, s=.20); kk.rotation_euler = (0, 0, pi / 2)      # long axis into the lock
    anim(k, "location", lambda t: (W / 2 - .03 + .24, lerp(-1.1, -.20, out3(seg(t, .15, 1.0))), lerp(.10, 0, out3(seg(t, .15, 1.0))))); anim(k, "rotation_euler", lambda t: (0, lerp(0, pi / 2, io(seg(t, 1.25, 1.65))) + 3 * (1 - out3(seg(t, 0, .9))), 0))
    for i in range(3):
        for j in range(3): b = bundle((-.20 + .20 * i, .98 + .02 * i, tz - H / 2 + .035 + j * .034), .05 * (i - 1), .19)
    for i in range(2): b = bundle((-.12 + .22 * i, .93, tz - H / 2 + .137), .3 - .5 * i, .19)
    pl = mat("plate", (.75, .42, .22), .18, 1)
    for i, x in enumerate((-.17, .13)):
        p = empty((x, .92 + .02 * i, tz - H / 2 + .29)); p.rotation_euler = (1.25, 0, .16 - .3 * i); box((.25, .14, .014), (0, 0, 0), pl, .004, parent=p); boxes([((.20, .006, .004), (0, .05, .009)), ((.20, .006, .004), (0, -.05, .009)), ((.006, .10, .004), (-.10, 0, .009)), ((.006, .10, .004), (.10, 0, .009))], BLACK(), p); torus(.03, .005, (0, 0, .009), BLACK(), parent=p); text("001", .04, .002, (-.065, .025, .009), (0, 0, 0), BLACK(), p, bev=0)
    g = point((0, .84, tz + .17), 0, (1, .72, .36), .05); lit(g, lambda t: 9 * io(seg(t, TO, TO + .5)) + .8 * math.sin(20 * t) * seg(t, TO, TO + .3))
    area((-1.8, -2.2, 3.6), (0, 1, 1.6), 70, COOL, 1.6); area((2.0, -1.4, 3.0), (.1, .9, 1.7), 60, WARM, .9); spot((0, -1.5, 4.6), (0, 1.4, 3.3), 160, (.8, 1, .85), 60, .8, .2)
    camera(lambda t: path(t, [(0, (.35, -4.6, 2.35)), (1.15, (.62, -.40, 1.82), io), (1.95, (.58, -.45, 1.80)), (2.75, (.10, -1.15, 1.80), io), (4.6, (.02, -.50, 1.78), io), (6.7, (0, -.12, 1.74), lambda x: x)]), lambda t: path(t, [(0, (0, 1.4, 2.55)), (1.15, (.20, .72, tz), io), (1.95, (.20, .72, tz)), (2.75, (0, 1, tz), io), (6.7, (0, 1, tz - .06), io)]), 32, 2.4, focus=lambda t: path(t, [(0, (0, 1.0, 2.2)), (1.1, (.24, .58, tz), io), (2.0, (.24, .6, tz)), (2.75, (0, .92, tz), io)]))

def S14(d):
    reset(d, world2=NIGHT, strength=1.3); br = mat("bkw", (.17, .06, .04), .9, var=.45, vscale=2.2, bump=.6, bscale=10); wm = mat("frame", (.42, .38, .30), .6); gl = mat("glassw", (.03, .05, .09), .06, coat=1)
    box((9, .4, 13), (0, .2, 6.5), br, 0); boxes([((9, .16, .14), (0, -.04, z)) for z in (2.35, 5.05, 7.75, 10.45)], mat("ledge", (.30, .26, .21), .8)); LX = (-1.75, 0, 1.75); LZ = (1.2, 3.75, 6.4, 9.1)
    for x in LX:
        for z in LZ: plane(.92, 1.5, (x, -.012, z), mat("wlit2", (1, .58, .22), .5, emit=1.9) if (x, z) in ((-1.75, 6.4), (1.75, 3.75), (-1.75, 1.2)) else gl, (pi / 2, 0, 0)); boxes([((.09, .09, 1.66), (x - .5, -.03, z)), ((.09, .09, 1.66), (x + .5, -.03, z)), ((1.09, .09, .09), (x, -.03, z + .79)), ((1.2, .16, .10), (x, -.05, z - .80)), ((.92, .05, .05), (x, -.03, z)), ((.05, .05, 1.5), (x, -.03, z))], wm)
    box((.92, .1, 1.5), (0, -.02, 9.1), BLACK(), 0); boxes([((.05, .05, 1.5), (q, -.09, 9.1)) for q in (-.32, .32)], STEEL())
    sh = mat("sheet", (.78, .78, .76), .9, bump=.5, bscale=14)
    zt, pts = 8.6, []                               # knotted sheets
    for i in range(9): z = zt - i * .92; tube([(0, -.34 if i else -.05, z), (.07 * math.sin(i * 2), -.37, z - .3), (-.06 * math.cos(i), -.37, z - .62), (0, -.34, z - .92)], .062, sh, taper=[.55, 1.25, 1.2, .55]); ball(.105, (0, -.34, z), sh, sc=(1.1, 1, .8)); box((.13, .02, .22), (.07, -.38, z - .10), sh, .008, (0, .5 * (-1) ** i, 0))
    dun = mat("dungaree", (.05, .10, .22), .85, bump=.3, bscale=70); F = figure((0, 0, 0), pi, "top", dun, scarf=RED(), arms=[(-.1, -.2, 1.6), (.4, -.3, 1.2)])
    Z = lambda t: path(t, [(0, 7.35), (1.0, 6.15, io), (2.3, 5.75, lambda x: x), (3.2, 3.45, io), (5.6, 2.75, lambda x: x)]); anim(F["root"], "location", lambda t: (.02 + .10 * math.sin(2.1 * t), -.72, Z(t))); anim(F["root"], "rotation_euler", lambda t: (0, .10 * math.sin(2.1 * t + .6), pi + .25 * math.sin(1.7 * t)))
    arm_anim(F, 0, lambda t: (-.02, -.36, 1.55 + .07 * math.sin(7 * t)), dun)                                             # holds the rope (his left is +X when he faces the wall)
    wp = lambda t: (.42 + .20 * math.sin(10 * t) * -1, -.52, 1.18 + .13 * math.sin(5 * t)); arm_anim(F, 1, wp, dun); rg = box((.24, .05, .20), (0, 0, 0), WHITE(), .02, parent=F["root"]); anim(rg, "location", lambda t: add(wp(t), (0, -.07, 0)))
    plane(30, 30, (0, 0, 0), mat("asph", (.03, .032, .04), .25, var=.4, vscale=1.2)); box((12, 1.6, .12), (0, -.8, .06), mat("walk", (.14, .14, .14), .7, var=.2), .03)
    for i, (x, y, h) in enumerate(((-1.1, -2.2, "bowler"), (.95, -2.5, "fedora"), (-.05, -3.1, "bowler"))): f = figure((x, y, 0), pi + .2 * (i - 1), h, mat("p%d" % i, ((.10, .07, .05), (.06, .07, .09), (.13, .05, .05))[i], .8)); f["head"].rotation_euler = (-.55, 0, 0)
    sun((.45, .8, -.55), .75, (.45, .6, 1), 2); area((3.5, -4, 8.5), (0, 0, 6), 90, COOL, 2); area((-3.5, -5, 1), (0, -.5, 2.5), 90, WARM, 2)
    sp = spot((-4, -9, .5), (0, 0, 6), 5200, (1, .93, .75), 15, .25, .1); anim(sp, "rotation_quaternion", lambda t: aim_q((-4, -9, .5), (2.4 * math.sin(1.35 * t + 2.4), 0, 6.4 - .5 * t)))
    camera(lambda t: add((.9 * math.cos(.5 * t) + .15, -4.7 - .3 * seg(t, 2.3, 5), Z(t) + 1.55 + 1.1 * io(seg(t, 0, 1)) - 1.9 * io(seg(t, 2.2, 4))), (0, 0, 0)), lambda t: (0, -.4, Z(t) + .62), 33, 3.2, focus=lambda t: (0, -.7, Z(t) + 1))

def S15(d):
    reset(d, world2=NIGHT, strength=1.5); R = random.Random(3)
    n = 90; v = [(-32 + 64 * i / n, -16 + 70 * j / n, 0) for j in range(n + 1) for i in range(n + 1)]; v = [(x, y, .08 * math.sin(1.7 * x + .9 * y) + .06 * math.sin(2.9 * y - 1.1 * x) + .04 * math.sin(4.3 * x + 2)) for x, y, z in v]
    mesh("sea", v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat("sea", (.006, .020, .035), .12, bump=.5, bscale=3), True); rk = mat("rock", (.085, .080, .075), .9, var=.5, vscale=2, bump=.9, bscale=5)
    I = empty((0, 9, 0)); nn = 60; prof = [(4.6, -.3), (4.3, .35), (3.95, .8), (3.6, 1.25), (3.35, 1.45), (0.001, 1.5)]; v, f = [], []
    for q, (r, z) in enumerate(prof):
        for k in range(nn): a = 2 * pi * k / nn; w = 1 + (.10 * math.sin(3 * a + 1) + .07 * math.sin(7 * a + q) + R.uniform(-.045, .045)) * (q < 5); v.append((r * w * math.cos(a), r * w * math.sin(a) * .7, z + R.uniform(-.09, .09) * (0 < q < 4)))
    for q in range(5):
        for k in range(nn): f.append((q * nn + k, q * nn + (k + 1) % nn, (q + 1) * nn + (k + 1) % nn, (q + 1) * nn + k))
    mesh("isle", v, f, rk, parent=I); cw = mat("cell", (.42, .38, .30), .85, var=.25, vscale=2); box((4.2, 1.5, 1.15), (0, .1, 2.05), cw, .03, parent=I); box((4.35, 1.6, .10), (0, .1, 2.66), cw, .02, parent=I); box((1.4, 1.1, .7), (-2.2, -.7, 1.8), cw, .03, parent=I)
    lit_ = mat("wlit", (1, .60, .24), .5, emit=5); boxes([((.10, .02, .26), (-1.9 + i * .2, -.66, 1.88 + .42 * j)) for i in range(20) for j in range(2) if (i * 7 + j * 3) % 5], lit_, I); boxes([((.1, .02, .22), (-2.7 + i * .25, -1.26, 1.85)) for i in range(5)], lit_, I)
    lh = empty((2.45, -.5, 1.4), I); lathe([(.24, 0), (.15, 2.3), (.24, 2.32), (.24, 2.38), (.13, 2.39), (.13, 2.66), (.20, 2.68), (.001, 2.86)], cw, 28, parent=lh); ball(.12, (0, 0, 2.52), mat("lamp", (1, .9, .65), .4, emit=80), lh)
    bm = empty((0, 0, 2.52), lh); B = lathe([(.05, 0), (3.0, 40)], None, 28, rot=(0, pi / 2, 0), parent=bm); m = bpy.data.materials.new("beam"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, .85, .55, 1); em.inputs[1].default_value = 1.6; mx.inputs[0].default_value = .10; nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); B.data.materials.append(m)
    anim(bm, "rotation_euler", lambda t: (0, .04, 3.50 - .27 * t)); sl = spot((0, 0, 0), (1, 0, 0), 5000, (1, .85, .6), 14, .5, .1); sl.parent = bm
    ball(1.1, (-3.6, 34, 14), mat("moon", (.95, .92, .8), .5, emit=1.6, var=.25, vscale=1.2)); sun((.12, -.62, -.42), 1.6, (.55, .68, 1), 2); area((-7, -1, 6), (0, 9, 2), 1500, WARM, 4); area((8, 3, 5), (0, 9, 2), 900, COOL, 4)
    bs = empty(); T0 = 2.72; m = STEEL()                      # the bars drop with the word "Alcatraz"
    for i in range(7): cyl(.028, 2.6, (-.45 + i * .15, 0, 0), m, parent=bs, b=.3)
    for z in (-.55, .62): box((1.4, .045, .05), (0, 0, z), m, .01, parent=bs)
    c = lambda t: add(path(t, [(0, (2.2, -5.5, 3.9)), (2.6, (.25, -3.2, 2.35), io), (4, (.12, -2.9, 2.3), out3)]), shake(t, T0 + .12, .07, .4)); g = lambda t: path(t, [(0, (0, 9, 2.7)), (2.6, (.1, 9, 2.75), io)])
    def B_(t): p, q = Vector(c(t)), Vector(g(t)); d = (q - p).normalized(); return tuple(p + d * 1.05 + Vector((0, 0, 2.2 * (1 - bounce(seg(t, T0 - .12, T0 + .32))))))
    anim(bs, "location", B_); area((-.8, -4.5, 3.2), (.2, -2.2, 2.3), 14, WARM, .6); camera(c, g, 33, 8, focus=lambda t: path(t, [(0, (0, 7, 2)), (4, (0, 7, 2))]))

def S16(d):
    reset(d, world=(.006, .008, .014)); studio((.15, .022, .022)); Br = BRASS(); lathe([(.95, 0), (.95, .08), (.7, .16), (.2, .24), (.11, .4), (.085, 1.2), (.12, 1.3), (.075, 1.45), (.07, 3.0), (.13, 3.1), (.05, 3.35), (.09, 3.45), (.001, 3.55)], Br, 56)
    T1 = 2.78; tl = lambda t: path(t, [(0, .20), (T1, .20), (T1 + .28, -.36, out3), (T1 + .55, -.24, io), (T1 + .85, -.31, io), (9, -.31)]) + .008 * math.sin(3 * t); A = 1.12        # + = tower side (left) down
    bm = empty((0, 0, 3.05)); tube([(-A, 0, .0), (-.6, 0, .10), (0, 0, .13), (.6, 0, .10), (A, 0, 0)], .05, Br, bm); ball(.10, (0, 0, .10), Br, bm); anim(bm, "rotation_euler", lambda t: (0, -tl(t), 0))
    for s in (-1, 1): ball(.06, (s * A, 0, 0), Br, bm)
    end = lambda t, s: (s * A * math.cos(tl(t)), 0, 3.05 + s * A * math.sin(tl(t))); P = []
    for s in (-1, 1):
        p = empty(); anim(p, "location", lambda t, s=s: end(t, s)); sw = .05; anim(p, "rotation_euler", lambda t, s=s: (0, .12 * math.exp(-1.6 * max(0, t - T1)) * math.sin(9 * (t - T1)) * (t > T1), 0)); P.append(p)
        for a in range(3): b = 2 * pi * a / 3 + .5; tube([(0, 0, 0), (.27 * math.cos(b), .27 * math.sin(b), -.7), (.54 * math.cos(b), .54 * math.sin(b), -1.4)], .010, Br, p, smooth=False)
        lathe([(.001, -1.52), (.30, -1.50), (.50, -1.44), (.565, -1.38), (.55, -1.375), (.48, -1.42), (.28, -1.475), (.001, -1.49)], Br, 48, parent=p)
    tw = empty((0, 0, -1.47), P[0]); tower(None, tw, h=1.9, thick=1.7)
    k = empty(); K = key(k, s=.50); pan = lambda t: add(end(t, 1), (0, 0, -1.41))
    def kp(t):
        q = pan(t); return (q[0], -.02, .22 + max(q[2], q[2] + 3.6 * (1 - in3(seg(t, T1 - .72, T1))))) if t > T1 - .75 else (0, 0, -9)
    anim(k, "location", kp); anim(k, "rotation_euler", lambda t: (pi / 2 - .12 + lerp(6.2832, 0, seg(t, T1 - .72, T1)), -.10 + .10 * math.exp(-3 * max(0, t - T1)) * math.sin(14 * (t - T1)) * (t > T1), .10))
    anim(tw, "rotation_euler", lambda t: (0, -.10 * math.exp(-1.2 * max(0, t - T1)) * math.sin(8 * (t - T1)) * (t > T1), .4 + .12 * t))
    spot((-3, -5, 7), (-.6, 0, 2), 3200, WARM, 40, .7, .3); spot((3.6, -3, 6), (.9, 0, 1.6), 2400, WARM, 30, .6, .2); area((-5, 3, 3), (0, 0, 2), 380, COOL, 2.5); area((5, 3.5, 3.5), (0, 0, 2), 420, (1, .3, .16), 2.5); area((0, -6, 2.5), (0, 0, 1.8), 260, (1, .9, .8), 4)
    camera(lambda t: add(path(t, [(0, (-1.9, -4.2, 2.0)), (1.9, (-.35, -5.7, 2.15), io), (T1, (.1, -5.9, 2.2)), (4.9, (1.15, -2.9, 1.75), io)]), shake(t, T1, .07)), lambda t: path(t, [(0, (-.75, 0, 1.75)), (1.9, (0, 0, 1.85), io), (T1 + .2, (0, 0, 1.85)), (4.9, (.98, 0, 1.52), io)]), 34, 3.2, focus=lambda t: path(t, [(0, (-1, 0, 1.8)), (1.9, (0, 0, 2), io), (T1, (.4, -.2, 1.6)), (5, (1, -.2, 1.2), io)]))

def S17(d):
    reset(d, world=(.02, .022, .03)); ck = mat("cork", (.42, .24, .11), .95, bump=.8, bscale=55, col2=(.24, .12, .05), vscale=38); box((9, .2, 12), (0, .1, 0), ck, 0); W = mat("frame2", (.13, .055, .025), .4, coat=.4)
    def pin(x, z, y=-.06): ball(.055, (x, y - .08, z), RED(), sc=(1, .8, 1)); cyl(.018, .12, (x, y - .02, z), STEEL(), (pi / 2, 0, 0))
    ph = os.path.join(os.path.dirname(os.path.abspath(__file__)), "loop_frame.png"); PX, PZ, pw = 0, .55, 1.30; phh = pw * 16 / 9
    cd = empty((PX, -.05, PZ)); cd.rotation_euler = (0, .0, 0); box((pw + .20, .02, phh + .42), (0, 0, -.08), WHITE(), .008, parent=cd); im = img_mat("photo", ph, emit=1.0, rough=.35) if os.path.exists(ph) else RED()
    im.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)
    plane(pw, phh, (0, -.013, 0), im, (pi / 2, 0, 0), cd, uv=True); pin(PX, PZ + phh / 2 + .07)
    text("CASE 017", .34, .02, (0, -.09, 2.72), m=RED(), bev=.004)
    def card(x, z, w, h, r, lines, big=None):
        c = empty((x, -.03, z)); c.rotation_euler = (0, r, 0); box((w, .012, h), (0, 0, 0), PAPER(), .004, parent=c)
        if big: text(big[0], big[1], .006, (0, -.012, h * .12), m=RED(), parent=c, bev=.002)
        boxes([((w * q, .004, .018), (-(w * (.8 - q)) / 2, -.009, -h * .16 - .07 * i)) for i, q in enumerate(lines)], BLACK(), c)
    card(-1.24, 1.75, .78, .8, .10, (.8, .7, .5), ("1925", .30)); card(1.26, 1.55, .78, .85, -.08, (.8, .6, .75), ("$51,000", .19)); card(-1.25, -.55, .78, .85, -.07, (.7, .8, .4), ("1935", .30)); card(1.25, -.45, .78, .8, .09, (.8, .5, .7), ("20 YRS", .25))
    for x, z in ((-1.24, 2.08), (1.26, 1.9), (-1.25, -.2), (1.25, -.12)): pin(x, z)
    ps = [(-1.24, 2.08), (0, PZ + phh / 2 + .07), (1.26, 1.9), (1.25, -.12), (0, -1.45), (-1.25, -.2), (-1.24, 2.08)]
    for a, b in zip(ps, ps[1:]): tube([(a[0], -.13, a[1]), ((a[0] + b[0]) / 2, -.12, (a[1] + b[1]) / 2 - .07), (b[0], -.13, b[1])], .014, RED())
    pin(0, -1.45); k = empty((0, -.16, -1.45)); tube([(0, 0, 0), (0, 0, -.12), (0, 0, -.25)], .012, RED(), k); kk = empty((0, 0, -.63), k); kk.rotation_euler = (pi / 2, pi / 2, 0); key(kk, s=.40); anim(k, "rotation_euler", lambda t: (0, .20 * math.exp(-.5 * t) * math.cos(4 * t), 0))
    area((-2.6, -3.4, 3.4), (0, 0, .6), 120, WARM, 1.0); area((3.2, -2.6, -1.5), (0, 0, .3), 40, COOL, 1.5); area((0, -5, 0), (0, 0, .5), 45, WARM, 3)
    zf = 36.0; dist = phh * zf / 36
    camera(lambda t: path(t, [(0, (.7, -8.0, -.3)), (1.7, (.12, -6.7, .12), out3), (d - .05, (0, -.063 - dist * .985, PZ), lambda x: io(x))]), lambda t: path(t, [(0, (0, 0, .25)), (1.7, (0, 0, .35), out3), (d - .05, (0, 0, PZ), io)]), 36, 5.6, focus=lambda t: (0, -.06, .5))
