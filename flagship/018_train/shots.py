"""Case 018, the Great Train Robbery of 1963. Times inside a shot are local seconds."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from lib3d import *
import lib3d as L
HERE = os.path.dirname(os.path.abspath(__file__))
CUTS = {k: (a / 30, b / 30) for k, (a, b) in json.load(open(os.path.join(HERE, "timing.json")))["cuts"].items()}
NIGHT = [(0, (.10, .12, .23)), (.12, (.045, .065, .15)), (.4, (.014, .024, .065)), (1, (.005, .009, .025))]
DAWN = [(0, (.85, .46, .24)), (.12, (.55, .34, .32)), (.35, (.16, .20, .34)), (1, (.03, .05, .13))]
MOON = (.55, .70, 1)
def fields(haze=(.10, .12, .23), seed=1, gap=3.2, x1=26, y0=-14, y1=40, n=150, col=(.035, .060, .025)):
    plane(400, 400, (0, 0, -.02), hazy("field", col, haze, 14, 48)); R = random.Random(seed); g = mat("bush", tuple(c * .9 for c in col), .95, bump=1, bscale=7, var=.5)
    for _ in range(n):
        x = R.uniform(gap, x1) * R.choice((-1, 1)); y = R.uniform(y0, y1); s = R.uniform(.35, 1.0)
        if R.random() < .5: tree((x, y, 0), s * 1.7)
        else: ball(s * .8, (x, y, 0), g, sc=(1.5, 1, .7), n=14)
    for _ in range(9): ball(R.uniform(7, 12), (R.uniform(-45, 45), R.uniform(34, 58), -5.5), hazy("hill", tuple(c * .8 for c in col), haze, 10, 70), sc=(1.7, 1, 1), n=40)
def moon(loc=(-7, 40, 15), r=1.6): ball(r, loc, mat("moon", (.95, .92, .8), .5, emit=1.7, var=.2, vscale=1))
def beamcone(parent, ln=7, r1=1.5, a=.10, col=(1, .88, .62), e=1.2):
    m = bpy.data.materials.new("cone"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = e
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Max"].default_value = ln; mr.inputs["To Min"].default_value = a; mr.inputs["To Max"].default_value = 0
    nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    return lathe([(.06, 0), (r1, ln)], m, 36, rot=(pi / 2, 0, 0), parent=parent)       # shines toward -Y of the parent
def torch(parent, loc, e=260, ang=32, cone=True, ln=6):
    r = empty(loc, parent); cyl(.045, .26, (0, .10, 0), STEEL(), (pi / 2, 0, 0), r); ball(.045, (0, -.04, 0), mat("fl", (1, .92, .75), .3, emit=40), r); l = spot((0, 0, 0), (0, -1, 0), e, (1, .92, .75), ang, .6, .03); l.parent = r; l.location = (0, -.08, 0)
    if cone: beamcone(r, ln, ln * .23, .07 if ln > 3 else .13)
    return r

def S01(d):
    reset(d, world2=NIGHT, strength=1.9); fields(gap=2.6); moon(); track(-14, 46); v = 5.2; tr = empty(); anim(tr, "location", lambda t: (0, 4.2 - v * t, 0)); sp_ = lambda t: v * t; loco(tr, spin=sp_); coach(tr, (0, 6.2, 0), sp_); coach(tr, (0, 11.9, 0), sp_); coach(tr, (0, 17.6, 0), sp_)
    for x in (-.34, .34): s = spot((x, .1, .9), (x * 2, -8, .2), 1500, (1, .86, .6), 45, .7, .08); s.parent = tr
    sun((.5, .6, -.55), 1.6, MOON, 2); area((-4, -4, 3), (0, 2, 1), 260, WARM, 2).parent = tr; area((5, 3, 4), (0, 4, 1), 420, COOL, 3).parent = tr
    R = random.Random(6)                          # cash streaming off the train
    for i in range(130):
        o = note(bend=R.choice((.08, .14)), w=R.uniform(.26, .40)); x, y, z, s, p = R.uniform(-1.9, 1.9), R.uniform(-1.3, 13), R.uniform(1.0, 4.4), R.uniform(.2, 2.6), [R.uniform(0, 6) for _ in range(3)]
        if y < .6 and abs(x) < .7: x += 1.0 * (1 if x > 0 else -1)
        anim(o, "location", lambda t, x=x, y=y, z=z, s=s, p=p: (x * (1 + .12 * t) + .12 * math.sin(4 * t + p[0]), 4.2 + y - s * t, z + .16 * math.sin(5 * t + p[1]))); anim(o, "rotation_euler", lambda t, p=p: (p[0] + 5 * t, p[1] + 3 * t, p[2] + 2 * t))
    camera(lambda t: add(path(t, [(0, (-1.30, 1.55, .72)), (d, (-1.75, 1.55 - v * d - .7, .95), lambda x: x)]), (.012 * math.sin(47 * t), 0, .014 * math.sin(61 * t))), lambda t: (.02, 5.2 - v * t, 1.62), 25, 5.6, focus=lambda t: (0, 4.4 - v * t, 1.2))

WOODT = lambda: mat("ktable", (.23, .10, .042), .30, coat=.4, bump=.12, bscale=12, col2=(.12, .045, .02), vscale=2.5)
def ktable(z=.80, w=3.4, dp=3.0):
    box((w, dp, .09), (0, 0, z - .045), WOODT(), .03); [box((.14, .14, z - .09), (x * (w / 2 - .15), y * (dp / 2 - .15), (z - .09) / 2), WOODT(), .02) for x in (-1, 1) for y in (-1, 1)]
def kitchen(day=False):
    plane(30, 30, (0, 0, 0), mat("kfloor", (.20, .16, .12), .45, var=.35, vscale=1.2)); tl = mat("kt2", (.05, .07, .06), .4); boxes([((.55, .55, .004), (i * .56 - 5, j * .56 - 5, .002)) for i in range(19) for j in range(19) if (i + j) % 2], tl)
    w = mat("kwall", (.26, .29, .22), .85, var=.12, vscale=1); box((14, .2, 7), (0, 3.3, 3.5), w, 0); box((14, .06, .10), (0, 3.18, 1.35), WHITE(), .01); boxes([((.012, .02, 1.3), (x * .22, 3.19, .67)) for x in range(-24, 25)], mat("groove", (.13, .15, .11), .9))
    plane(1.5, 1.35, (-1.25, 3.19, 2.45), mat("knight", (.10, .16, .34), .3, emit=1.0) if not day else mat("kday", (.95, .60, .38), .3, emit=2.0), (pi / 2, 0, 0)); boxes([((1.62, .07, .07), (-1.25, 3.17, 2.45 + a)) for a in (-.70, 0, .70)] + [((.07, .07, 1.45), (-1.25 + a, 3.17, 2.45)) for a in (-.78, 0, .78)], WHITE())
    st = mat("stove", (.62, .60, .54), .25, coat=.6); box((.95, .6, 1.05), (1.45, 2.85, .52), st, .04); box((.7, .02, .45), (1.45, 2.54, .48), BLACK(), .02); boxes([((.62, .04, .03), (1.45, 2.52, .80))], STEEL()); [cyl(.05, .04, (1.15 + .2 * i, 2.54, .96), BLACK(), (pi / 2, 0, 0)) for i in range(4)]; lathe([(.001, 0), (.16, .01), (.19, .10), (.13, .22), (.05, .25), (.001, .27)], STEEL(), 30, (1.35, 2.8, 1.06))
    box((1.5, .28, .05), (1.45, 3.05, 2.35), WOODT(), .01); [cyl(.09, .22, (.95 + .24 * i, 3.02, 2.49), mat("tin%d" % i, c, .4, .3)) for i, c in enumerate(((.45, .05, .03), (.06, .18, .30), (.60, .42, .10), (.10, .24, .12)))]
def klamp(z=2.75, e=210, sw=None):
    p = empty((0, 0, 4.6)); q = z - 4.6; lathe([(.10, .30), (.13, .28), (.46, .0), (.44, -.01), (.10, .26)], mat("shade", (.42, .05, .03), .3, coat=.6), 48, (0, 0, q), parent=p); tube([(0, 0, q + .3), (0, 0, q + .8), (0, 0, 0)], .012, BLACK(), p); ball(.07, (0, 0, q + .03), mat("bulb", (1, .75, .42), .4, emit=30), p); l = point((0, 0, q - .06), e, WARM, .09, p)
    if sw: anim(p, "rotation_euler", sw)
    return l

def S02(d):
    reset(d, world=(.010, .013, .022)); kitchen(); ktable(); klamp(2.9, 230); G = game(None, (0, -.05, .80), .92); area((-3, -3.2, 2.8), (0, 0, .9), 120, COOL, 2); area((3, .5, 2.4), (0, 0, .9), 80, AMBER, 1.5)
    T = token("train"); T.scale = (1.5,) * 3; T.rotation_euler = (0, 0, pi / 2); anim(T, "location", lambda t: (path(t, [(.0, .62), (.35, .62), (.62, .42, io), (.80, .42), (1.06, .22, io), (1.2, .22), (1.46, .02, io)]), -.76, .852 + .09 * (abs(math.sin(pi * seg(t, .35, .62))) + abs(math.sin(pi * seg(t, .80, 1.06))) + abs(math.sin(pi * seg(t, 1.2, 1.46))))))
    token("pawn", None, (-.72, -.42, .852)).scale = (1.4,) * 3
    for i, (x, y) in enumerate(((-.10, -.28), (.16, -.20))):          # dice
        D = die(s=.15); t1 = .75 + .1 * i; anim(D, "location", lambda t, x=x, y=y, t1=t1, i=i: (lerp(x + 1.1, x, out3(t / t1)), lerp(y - .9 + i * .3, y, out3(t / t1)), .94 + .55 * abs(math.cos(min(t / t1, 1) * pi * 1.5)) * (1 - min(t / t1, 1)) ** 1.2)); anim(D, "rotation_euler", lambda t, t1=t1, i=i: ((1 - out3(t / t1)) * 13, (1 - out3(t / t1)) * (9 + i * 3), .4 + i + (1 - out3(t / t1)) * 6))
    for a, c in ((2.35, (.05, .06, .09)), (.80, (.09, .055, .035))): x, y = 2.0 * math.cos(a), 1.75 * math.sin(a) + .1; robber((x, y, .0), math.atan2(y, x) - pi / 2, [(-.25, -.62, .90), (.25, -.62, .90)], mat("c%.1f" % a, c, .8, bump=.2, bscale=90))
    # a finger comes down on the board and leaves a glowing print
    h = empty(); tube([(0, 0, 0), (.02, -.10, .10), (.05, -.40, .32), (.10, -.80, .55)], .055, SKIN(), h); ball(.052, (0, 0, 0), SKIN(), h); ball(.13, (.09, -.68, .47), SKIN(), h); tube([(.10, -.75, .50), (.25, -1.5, .75), (.4, -2.4, .9)], .15, COAT(), h); T0 = 1.80
    anim(h, "location", lambda t: add((.38, -.42, .905), (0, -.05 * 0, 0), vl((.5, -1.0, .8), (0, 0, 0), io(seg(t, T0 - .42, T0))) if t < T0 + .18 else vl((0, 0, 0), (.4, -1.2, .8), io(seg(t, T0 + .18, T0 + .62)))))
    f = fingerprint(None, (.38, -.42, .862), (-pi / 2, 0, .3), .21); show(f, lambda t: 0 if t < T0 + .16 else back(seg(t, T0 + .16, T0 + .42)))
    g = point((.38, -.42, .98), 0, (.1, .85, 1), .05); lit(g, lambda t: 1.6 * io(seg(t, T0 + .2, T0 + .5)))
    camera(lambda t: add(path(t, [(0, (.75, -2.15, 1.75)), (1.55, (.15, -2.45, 2.05), out3), (2.9, (.34, -1.15, 1.72), io)]), shake(t, T0, .012, .25)), lambda t: path(t, [(0, (.05, -.35, .86)), (1.55, (.02, -.10, .84), io), (2.6, (.36, -.36, .86), io)]), lambda t: path(t, [(0, 26.), (2.9, 30., io)]), 3.2, focus=lambda t: path(t, [(0, (.05, -.35, .9)), (1.6, (.1, -.3, .88)), (2.4, (.38, -.42, .87), io)]))

def S03(d):
    reset(d, world2=NIGHT, strength=2.0); fields(seed=5, gap=3.4, y0=-60, y1=30, n=300); moon((8, 44, 16)); v = 6.0; track(-62, 60); tr = empty(); Y = lambda t: 13.5 - v * t; anim(tr, "location", lambda t: (0, Y(t), 0)); sp_ = lambda t: v * t
    loco(tr, spin=sp_); coach(tr, (0, 6.2, 0), sp_, door=-1); coach(tr, (0, 11.9, 0), sp_); coach(tr, (0, 17.6, 0), sp_); sun((.55, .5, -.6), 1.9, MOON, 2)
    for x in (-.34, .34): s = spot((x, .1, .9), (x * 2, -8, .2), 1500, (1, .86, .6), 45, .7, .08); s.parent = tr
    q = area((-6, 3, 4), (0, 4, 1), 520, COOL, 3); q.parent = tr; q = area((-4, -3, 1.6), (0, 2, 1), 150, WARM, 2); q.parent = tr; q = area((-2.6, 7.6, 2.0), (0, 8.9, 1.1), 170, WARM, .8); q.parent = tr; point((-.35, 8.9, 1.55), 45, WARM, .08, tr)
    a = empty((-1.9, -.6, 0)); a.rotation_euler = (0, 0, -.32); text("1963", 1.75, .16, (0, 0, .78), m=WHITE(), parent=a, bev=.02); area((-4, -6, 3), (-1.9, -.6, .8), 420, WARM, 2)
    camera(lambda t: add(path(t, [(0, (-2.7, -5.0, .95)), (1.75, (-2.35, -4.2, 1.1), lambda x: x), (3.0, (-3.3, Y(3.0) - 2.9, 1.25), io), (4.4, (-3.7, Y(4.4) - 1.6, 1.55), lambda x: x), (5.6, (-3.1, Y(5.6) + 8.6, 1.35), io), (d, (-2.0, Y(d) + 8.9, 1.3), lambda x: x)]), (.008 * math.sin(41 * t), 0, .01 * math.sin(53 * t))),
           lambda t: path(t, [(0, (-1.75, 0, 1.25)), (1.75, (-1.35, 0, 1.3), lambda x: x), (3.0, (-.1, Y(3.0) + 1.0, 1.15), io), (4.4, (-.1, Y(4.4) + 1.9, 1.15), lambda x: x), (5.6, (0, Y(5.6) + 8.9, 1.12), io), (d, (0, Y(d) + 8.9, 1.12), lambda x: x)]), lambda t: path(t, [(0, 27.), (1.75, 27.), (3, 24., io), (d, 26., io)]), 5.6, focus=lambda t: path(t, [(0, (-1.9, -.7, .8)), (1.75, (-1.9, -.7, .8)), (3, (-.3, Y(3) + .5, 1.1), io), (4.4, (-.3, Y(4.4) + .8, 1.1), lambda x: x), (5.6, (-.4, Y(5.6) + 8.9, 1.1), io), (d, (-.4, Y(d) + 8.9, 1.1), lambda x: x)]))

def S04(d):
    reset(d, world2=NIGHT, strength=1.7); fields(seed=9, gap=2.2, n=110); moon((-6, 40, 13)); track(-10, 40); sun((.5, .6, -.6), 1.5, MOON, 2); h = 3.4; r, ((gl, ge, gc, gz), (rl, re_, rc, rz)) = signal(None, (1.15, 1.0, 0), h); SX = 1.15; TG, TR = 2.80, 4.62
    key_val(ge, lambda t: 9 * (1 - seg(t, TG, TG + .06))); key_val(re_, lambda t: (0 if t < TR else 12 * (1 if t > TR + .25 else (math.sin(90 * t) > 0))) + .03)
    a = point((SX, .45, gz), 60, gc, .12); lit(a, lambda t: 60 * (1 - seg(t, TG, TG + .08))); b = point((SX, .35, rz), 0, rc, .12); lit(b, lambda t: 0 if t < TR else 150 * (1 if t > TR + .25 else float(math.sin(90 * t) > 0)))
    g = glove(None, (0, 0, 0)); anim(g, "location", lambda t: path(t, [(1.85, (SX + 1.5, -.3, gz + 1.0)), (TG, (SX, .60, gz - .06), io), (9, (SX, .60, gz - .06))])); g.scale = (1.15,) * 3; anim(g, "rotation_euler", lambda t: (0, lerp(.9, .10, io(seg(t, 1.85, TG))), 0))
    bt = empty(); box((.34, .22, .40), (0, 0, 0), mat("batt", (.05, .10, .28), .35, coat=.5), .02, parent=bt); box((.35, .23, .10), (0, 0, .10), mat("battc", (.80, .50, .06), .4), .01, parent=bt); [cyl(.025, .06, (x, 0, .22), BRASS(), parent=bt) for x in (-.09, .09)]; text("6V", .15, .004, (0, -.112, -.07), m=WHITE(), parent=bt, bev=.001)
    anim(bt, "location", lambda t: path(t, [(3.2, (SX + 2.0, .1, rz - 1.3)), (3.95, (SX + .02, .80, rz - .62), io), (9, (SX + .02, .80, rz - .62))])); 
    for x, c in ((-.09, RED()), (.09, BLACK())): w = tube([(SX + x, .80, rz - .38), (SX + x * 3.4, .62, rz - .28), (SX + x * 3.0, .66, rz - .06), (SX + x * 1.0, .88, rz - .02)], .014, c); show(w, lambda t: float(t > 4.15))
    show(g, lambda t: float(t > 1.8)); show(bt, lambda t: float(t > 3.15))
    for x, y, rr in ((-.35, 2.0, .3), (2.35, 1.9, -.4)): robber((x, y, 0), rr, scale=1.1)
    area((-2.6, -3.2, 3.6), (SX, 1, 3.3), 170, COOL, 2); area((3.4, -2.2, 4.6), (SX, 1, 3.3), 120, WARM, 1)
    camera(lambda t: add(path(t, [(0, (-1.3, -5.4, .75)), (1.35, (-.6, -4.3, 1.8), lambda x: x), (2.5, (.70, -1.5, gz + .02), io), (3.2, (.80, -1.55, gz - .1), lambda x: x), (3.95, (1.0, -1.75, rz - .10), io), (4.45, (1.0, -1.80, rz - .10)), (d, (.85, -3.6, 2.7), io)]), shake(t, TG, .015, .2)), lambda t: path(t, [(0, (.75, 1, 2.35)), (1.35, (.95, 1, 2.8), lambda x: x), (2.5, (SX, 1, gz - .10), io), (3.2, (SX, 1, gz - .16)), (3.95, (SX, 1, rz - .20), io), (4.45, (SX, 1, rz - .20)), (d, (SX - .1, 1, rz - .5), io)]), 28, 3.2, focus=lambda t: (SX, .85, gz))

def S05(d):
    reset(d, world2=NIGHT, strength=1.5); fields(seed=11, gap=2.3); moon((7, 42, 14)); track(-10, 46); T1 = 1.05; Y = lambda t: .4 + 9 * (1 - min(t / T1, 1)) ** 2 * T1; tr = empty(); anim(tr, "location", lambda t: (0, Y(t), 0)); sp_ = lambda t: -Y(min(t, .5)); lo = loco(tr, spin=sp_); coach(tr, (0, 6.2, 0)); coach(tr, (0, 11.9, 0))
    for x in (-.34, .34): s = spot((x, .1, .9), (x * 2, -8, .2), 1100, (1, .86, .6), 45, .7, .08); s.parent = tr
    rl = area((1.5, -2.2, 3.6), (0, 3, .8), 520, (1, .04, .02), .8); sun((.5, .6, -.55), 1.3, MOON, 2); area((-5, -2, 3), (0, 3, 1), 260, COOL, 2); cab = point((0, 1.5, 1.66), 0, WARM, .05, tr); lit(cab, lambda t: 28 * (1 - seg(t, 2.95, 3.0)) if not 2.6 < t < 2.95 else 28 * float(math.sin(70 * t) > 0))
    cw = mat("cabw", (1, .70, .35), .5, emit=5); g1 = empty((0, 0, 0), lo)
    for x in (-.26, .26): p = box((.42, .012, .22), (x, .966, RT + .36 + .845), cw, .015, (-.30, 0, 0), g1)
    show(g1, lambda t: 1 if t < 2.6 or 2.6 <= t < 2.95 and math.sin(70 * t) > 0 else 0)
    R = random.Random(2); sm = mat("spark", (1, .55, .15), .5, emit=22)
    for i in range(90):                         # brake sparks
        t0 = R.uniform(0, .95); s = R.choice((-1, 1)); vx, vy, vz = R.uniform(.3, 2.0) * s, R.uniform(-2.5, .5), R.uniform(.5, 2.2); yy = R.choice((.95, 1.75, 4.6)); o = ball(R.uniform(.008, .02), (0, 0, -5), sm, n=8); anim(o, "location", lambda t, a=(t0, s, vx, vy, vz, yy): (a[1] * .5 + a[2] * (t - a[0]), Y(a[0]) + a[5] + a[3] * (t - a[0]), max(.05, .40 + a[4] * (t - a[0]) - 4.9 * (t - a[0]) ** 2)) if a[0] < t < a[0] + .5 else (0, 0, -5))
    for i, (x, y, t0) in enumerate(((-1.45, -.3, 1.25), (1.45, -.5, 1.4), (-1.75, 1.2, 1.5), (1.8, 1.4, 1.6))):   # the gang steps out
        s = 1 if x > 0 else -1; f = robber((0, 0, 0), 0, [(-.22, -.42, .95), (.22, -.42, .95)]); r = f["root"]; anim(r, "location", lambda t, x=x, y=y, t0=t0, s=s: (lerp(x + s * 1.6, x * .86, out3(seg(t, t0, t0 + .7))), y, .07 * abs(math.sin(13 * t)) * (1 - seg(t, t0 + .5, t0 + .7)))); r.rotation_euler = (0, 0, -s * 1.9)
        if i < 2: torch(r, (0, -.52, .97), 130, 30, False)
    camera(lambda t: add(path(t, [(0, (.9, -4.6, .60)), (1.1, (.55, -3.7, .85), out3), (3.9, (-.25, -3.2, 1.30), io)]), shake(t, .2, .03, .9)), lambda t: path(t, [(0, (0, 5, 1.2)), (1.1, (0, 1.0, 1.22), out3), (3.9, (0, 1.2, 1.12), io)]), 25, 4, focus=lambda t: (0, Y(t) + .3, 1.1))

def S06(d):
    reset(d, world2=NIGHT, strength=1.7); fields(seed=14, gap=6, n=110, y0=2); moon((-5, 42, 15)); track(-6, 40).location = (-2.4, 0, 0); tr = empty((-2.4, 0, 0)); coach(tr, (0, 3.4, 0), door=1); coach(tr, (0, 9.2, 0)); sun((.4, .6, -.6), 1.7, MOON, 2)
    truck((2.15, -1.2, 0), pi * .80); PT = [(-1.35, 5.2, 1.05), (-.55, 4.3, .92), (.12, 3.35, .92), (.62, 2.35, .92), (1.02, 1.35, .95), (1.45, .30, 1.15)]
    def P(u):
        u = max(0, min(len(PT) - 1.0001, u)); i = int(u); k = io(u - i); p = vl(PT[i], PT[i + 1], k); return (p[0], p[1], p[2] + .10 * math.sin(pi * (u - i)))
    per = .40; Rr = random.Random(3)
    for i in range(1, 5):
        p, a, b = PT[i], PT[i - 1], PT[i + 1]; th = math.atan2(b[1] - a[1], b[0] - a[0]); nx, ny = -math.sin(th), math.cos(th); s = 1; pos = (p[0] + nx * .50, p[1] + ny * .50, 0); face = math.atan2(-s * ny, -s * nx) + pi / 2; ch = -1 * s
        f = robber(pos, face, [(-.17, -.46, .84), (.17, -.46, .84)], mat("c%d" % i, ((.05, .06, .09), (.09, .055, .035), (.045, .06, .05), (.08, .075, .07))[i - 1], .8, bump=.2, bscale=90)); anim(f["root"], "rotation_euler", lambda t, face=face, i=i, ch=ch: (0, .05 * math.sin(2 * pi * t / per), face + .50 * ch * math.cos(2 * pi * t / per)))
    n = 0
    for j in range(-5, int(d / per) + 2):
        o = empty(); sack((0, 0, -.30), .80, o, j + 9); anim(o, "location", lambda t, j=j: P(t / per - j) if 0 < t / per - j < 5 else (0, 0, -6)); anim(o, "rotation_euler", lambda t, j=j: (.15 * math.sin(8 * t + j), .15 * math.cos(7 * t), 0))
    for i in range(13): sack((1.35 + Rr.uniform(-.40, .40), -.42 + Rr.uniform(-.7, .25), .70 + .28 * (i // 5)), .74, None, i)
    area((-2.4, -1.0, 3.2), (.6, 2.2, .8), 430, WARM, 1.2); area((-1, -4, 3), (.6, 1, .8), 220, COOL, 2); area((-4.4, 1.5, 3), (-2, 3, 1), 160, WARM, 1.5)
    camera(lambda t: path(t, [(0, (-2.05, .2, 1.45)), (d, (-1.75, -1.7, 1.95), io)]), lambda t: path(t, [(0, (-.10, 3.6, .92)), (d, (.75, 1.7, .72), io)]), 28, 4, focus=lambda t: (.6, 2.2, .9))

def S07(d):
    reset(d, world=(.010, .012, .020)); plane(30, 30, (0, 0, 0), mat("barn", (.16, .09, .045), .8, var=.5, vscale=1.4)); w = mat("plank", (.17, .085, .04), .85, var=.45, vscale=2, bump=.4, bscale=6); box((14, .2, 9), (0, 5, 4.5), w, 0); boxes([((.03, .04, 9), (x * .42, 4.88, 4.5)) for x in range(-14, 15)], BLACK()); R = random.Random(8)
    H = lambda x, y: 1.55 * math.exp(-(x * x + y * y) / 1.9); mound = [(x * .16, y * .16, max(-.02, H(x * .16, y * .16) - .05)) for y in range(-22, 23) for x in range(-22, 23)]; mesh("mound", mound, [(j * 45 + i, j * 45 + i + 1, (j + 1) * 45 + i + 1, (j + 1) * 45 + i) for j in range(44) for i in range(44)], mat("mnd", (.20, .27, .16), .9, var=.4, vscale=9), True)
    for i in range(560): a = R.uniform(0, 6.28); r = 2.3 * math.sqrt(R.random()); x, y = r * math.cos(a), r * math.sin(a); s = 2 * H(x, y) / 1.9; note((x, y, H(x, y) + .02 + R.uniform(0, .05)), (y * s * .7 + R.uniform(-.3, .3), -x * s * .7 + R.uniform(-.3, .3), R.uniform(0, 6)), .10, .42)
    for i in range(46): a = R.uniform(0, 6.28); r = 2.0 * math.sqrt(R.random()); x, y = r * math.cos(a), r * math.sin(a); b = bundle((x, y, H(x, y) - .02), R.uniform(0, 6), .40)
    for i in range(7): a = 2.2 + i * .9; sack((2.35 * math.cos(a), 2.0 * math.sin(a) + .3, 0), 1.0, None, i)
    for s, t0 in ((-1, .25), (1, .4)):
        f = robber((s * 1.05, 1.2, .55), s * .12, [(s * -.5, -.2, 1.5), (s * .5, -.2, 1.5)]); 
        for q in (0, 1): sx = -1 if q == 0 else 1; arm_anim(f, q, lambda t, sx=sx, t0=t0: vl((sx * .34, -.16, .6), (sx * .48, -.12, 1.62 + .08 * math.sin(16 * t)), back(seg(t, t0, t0 + .3))))
        anim(f["root"], "location", lambda t, s=s, t0=t0: (s * 1.05, 1.2, .55 + .16 * abs(math.sin(9 * (t - t0))) * (t > t0)))
    rain(70, ((-1.8, 1.8), (-2.0, 1.8), (-.2, 6.5)), 4, .40, 1.5); klamp(5.2, 700); area((-3, -4, 4), (0, 0, 1), 420, WARM, 2); area((4, -1, 4), (0, 0, 1), 320, COOL, 2)
    camera(lambda t: path(t, [(0, (.3, -2.6, .7)), (d, (-.1, -5.6, 2.55), out3)]), lambda t: path(t, [(0, (0, 0, 1.3)), (d, (0, 0, 1.35), out3)]), 27, 4, focus=lambda t: (0, -.6, 1.2))

def gang_table(n=4, reach=True):
    cs = ((.05, .06, .09), (.09, .055, .035), (.045, .06, .05), (.08, .075, .07)); F = []
    for i, a in enumerate((2.55, 1.98, 1.16, .59)[:n]): x, y = 2.05 * math.cos(a), 1.85 * math.sin(a) + .05; F.append((robber((x, y, 0), math.atan2(y, x) - pi / 2, [(-.24, -.55, .93), (.24, -.55, .93)], mat("c%d" % i, cs[i], .8, bump=.2, bscale=90), mask=False), x, y))
    return F
def S08(d):
    reset(d, world=(.010, .013, .022)); kitchen(); ktable(); klamp(2.75, 260); area((-3, -3.4, 3.0), (0, .3, 1), 150, COOL, 2); area((3.2, -.5, 2.6), (0, .5, 1), 90, AMBER, 1.5); area((0, -4.5, 2.6), (0, 1, 1.2), 70, WARM, 2); game(None, (0, .02, .80), .86); ketchup(None, (-1.22, -1.05, .80), .85).rotation_euler = (0, 0, -.35); F = gang_table()
    for i, (f, x, y) in enumerate(F):
        anim(f["head"], "rotation_euler", lambda t, i=i: (.12 + .05 * math.sin(2.1 * t + i), 0, .22 * math.sin(1.5 * t + 2 * i)))
        if i in (1, 2): arm_anim(f, i - 1, lambda t, i=i: vl((-.24 if i == 1 else .24, -.55, .93), (-.05 if i == 1 else .05, -.98, 1.02), io(seg(t, 1.6 + .7 * i, 2.0 + .7 * i)) * (1 - io(seg(t, 2.2 + .7 * i, 2.6 + .7 * i)))), mat("c%d" % i))
    T = token("train", None, (0, 0, 0)); T.scale = (1.2,) * 3; anim(T, "location", lambda t: (lerp(.35, .05, io(seg(t, 2.4, 2.8))), -.69, .84 + .08 * math.sin(pi * seg(t, 2.4, 2.8)))); T.rotation_euler = (0, 0, pi / 2)
    for i in range(5):                          # more cash thrown on the board on "real money"
        t0 = 3.85 + .12 * i; b = bundle(w=.30); x, y = -.24 + .13 * i, .15 - .06 * (i % 2); anim(b, "location", lambda t, x=x, y=y, t0=t0, i=i: (x, y + .9 * (1 - seg(t, t0, t0 + .32)), .86 + .02 * i + 1.0 * math.sin(pi * (.5 + .5 * seg(t, t0, t0 + .32)))) if t > t0 else (0, 0, -5)); b.rotation_euler = (0, 0, i * 1.1)
    camera(lambda t: path(t, [(0, (-1.75, -2.35, 1.25)), (1.7, (-.30, -3.7, 1.95), io), (3.0, (.05, -3.5, 2.05), lambda x: x), (d, (.12, -2.2, 2.25), io)]), lambda t: path(t, [(0, (-.95, -.3, 1.05)), (1.7, (0, .3, 1.02), io), (3.0, (0, .3, 1.0)), (d, (0, .05, .84), io)]), 26, 2.6, focus=lambda t: path(t, [(0, (-1.22, -1.15, 1.05)), (.55, (-1.22, -1.15, 1.05)), (1.5, (0, .3, 1.0), io), (d, (0, 0, .85), io)]))

def S09(d):
    reset(d, world=(.010, .013, .022)); kitchen(); ktable(); klamp(2.75, 240, lambda t: (.0, .16 * math.sin(5 * (t - 2.1)) * seg(t, 2.1, 2.3), 0)); area((-3, -3.4, 3.0), (0, .3, 1), 150, COOL, 2); area((3.2, -.5, 2.6), (0, .5, 1), 90, AMBER, 1.5); game(None, (.10, .25, .80), .72)
    r = empty((-.42, -1.02, .80)); r.rotation_euler = (0, 0, .16); box((.95, .30, .56), (0, 0, .28), mat("radio", (.30, .12, .045), .25, coat=.7, var=.3, vscale=3), .05, parent=r); cyl(.19, .02, (-.24, -.155, .29), mat("grille", (.55, .45, .26), .8, bump=1.2, bscale=90), (pi / 2, 0, 0), r); torus(.20, .014, (-.24, -.16, .29), BRASS(), (pi / 2, 0, 0), r)
    box((.40, .012, .20), (.22, -.152, .38), mat("dial", (1, .72, .32), .4, emit=2.6), .008, parent=r); boxes([((.006, .006, .05 + .03 * (i % 2)), (.05 + i * .034, -.161, .41)) for i in range(11)], BLACK(), r); nd = box((.010, .008, .17), (0, -.163, .38), RED(), 0, parent=r); anim(nd, "location", lambda t: (.20 + .10 * math.sin(2.3 * t) * math.exp(-t), -.163, .38)); [cyl(.045, .05, (.11 + .22 * i, -.17, .15), BRASS(), (pi / 2, 0, 0), r) for i in range(2)]; tube([(.42, .05, .54), (.50, .08, 1.0), (.60, .10, 1.45)], .008, STEEL(), r)
    for k in range(3):                       # sound rings
        o = torus(.2, .010, (-.24, -.18, .29), mat("ring", (1, .50, .14), .5, emit=2.2), (pi / 2, 0, 0), r); anim(o, "scale", lambda t, k=k: ((lambda u: (.9 + 1.1 * u,) * 2 + (max(.01, 1 - u),))((t * 1.6 + k / 3) % 1)) if t < 2.0 else (.001,) * 3)
    p = point((-.42, -1.5, 1.15), 14, AMBER, .1); F = gang_table(); T0 = 2.02
    for i, (f, x, y) in enumerate(F):
        rt = f["root"]; z0 = math.atan2(y, x) - pi / 2; s = 1; t0 = T0 + .07 * i
        anim(rt, "location", lambda t, x=x, y=y, t0=t0, i=i: (x + 6.5 * in3(seg(t, t0 + .12, t0 + 1.15)) * (1 if x > 0 or True else -1), y + .5 * seg(t, t0, t0 + .5), .14 * abs(math.sin(15 * (t - t0))) * (t > t0))); anim(rt, "rotation_euler", lambda t, z0=z0, t0=t0: (0, .22 * io(seg(t, t0 + .1, t0 + .4)), lerp(z0, 1.2, io(seg(t, t0, t0 + .22)))))
        anim(f["head"], "rotation_euler", lambda t, i=i, z0=z0: (.12 * (1 - seg(t, .6, .7)), 0, (.25 * math.sin(1.7 * t + i)) * (1 - seg(t, .55, .7)) + (-.4 if i > 1 else .4) * seg(t, .6, .75) * (1 - seg(t, 1.9, 2.1))))
    R = random.Random(3)
    for i in range(26):
        o = note(bend=.14, w=.32); a, sp = R.uniform(0, 6.28), R.uniform(.5, 1.7); vz = R.uniform(1.4, 3.0); w = [R.uniform(-6, 6) for _ in range(3)]; t0 = T0 + R.uniform(0, .25); anim(o, "location", lambda t, a=a, sp=sp, vz=vz, t0=t0: (.1 + math.cos(a) * sp * (t - t0), .25 + math.sin(a) * sp * (t - t0), .95 + vz * (t - t0) - 1.7 * (t - t0) ** 2) if t > t0 else (0, 0, -5)); anim(o, "rotation_euler", lambda t, w=w: tuple(q * t for q in w))
    camera(lambda t: add(path(t, [(0, (-.25, -2.55, 1.28)), (1.95, (-.15, -3.0, 1.45), lambda x: x), (2.45, (.15, -4.1, 1.9), io), (d, (.2, -4.2, 1.95), out3)]), shake(t, T0 + .05, .03, .6)), lambda t: path(t, [(0, (-.30, -1, 1.12)), (1.95, (-.15, -.6, 1.15), lambda x: x), (2.45, (.1, .3, 1.1), io)]), 26, 2.4, focus=lambda t: path(t, [(0, (-.4, -1.2, 1.1)), (1.85, (-.4, -1.2, 1.1)), (2.2, (.1, .5, 1.1), io)]))

def S10(d):
    reset(d, world2=NIGHT, strength=1.7); fields(seed=21, gap=3.4, n=130, y0=3); moon((6, 42, 13)); farmhouse((0, 7.5, 0)); sun((.4, .6, -.6), 1.5, MOON, 2); area((-5, 1, 4), (0, 7, 1.5), 420, COOL, 3); plane(1.4, 14, (0, 2, .004), mat("gravel", (.22, .19, .15), .95, var=.3, vscale=4)); point((0, 5.6, 2.0), 60, WARM, .1)
    cx, cy, cz = 0, -3.0, 1.55; TS, TO = 1.62, 3.42
    g = empty(); gl = glove(g, (0, 0, 0)); gl.scale = (1.3,) * 3; cv = [(x * .05, .02 * math.sin(x * 1.1 + y) + .015 * math.sin(y * 1.7), y * .05) for y in range(-7, 8) for x in range(-8, 9)]; mesh("cloth", cv, [(j * 17 + i, j * 17 + i + 1, (j + 1) * 17 + i + 1, (j + 1) * 17 + i) for j in range(14) for i in range(16)], mat("cloth", (.80, .76, .62), .95, bump=.4, bscale=30), True, g, (0, .09, .10))
    anim(g, "location", lambda t: (path(t, [(0, -.42), (.35, .30, io), (.70, -.22, io), (1.05, .40, io), (1.45, 1.6, io)]), cy + 1.15, 1.42 + path(t, [(0, .32), (.35, .16, io), (.70, -.02, io), (1.05, -.20, io), (1.45, -.7, io)])))
    m = empty(); box((.035, .035, .85), (0, 0, -.43), mat("matchw", (.72, .52, .28), .7), .005, parent=m); ball(.040, (0, 0, .02), mat("matchh", (.10, .02, .015), .8), m, (1, 1, 1.35)); h = empty((.02, .02, -.72), m); ball(.09, (0, .02, 0), SKIN(), h, (1, 1, 1.2)); tube([(-.06, .0, .03), (-.03, -.05, .06), (.0, -.045, .05)], .045, SKIN(), h); tube([(.02, .05, -.05), (.25, .15, -.5), (.6, .3, -1.1)], .13, COAT(), h)
    anim(m, "location", lambda t: add(path(t, [(1.0, (.65, cy + 1.35, .7)), (TS, (.03, cy + 1.35, 1.50), io), (9, (.03, cy + 1.35, 1.50))]), (.006 * math.sin(5 * t), 0, .006 * math.sin(7 * t)))); m.rotation_euler = (0, -.10, 0)
    fl = [(lathe([(.001, 0), (.045, .05), (.055, .10), (.036, .20), (.012, .30), (.001, .34)], mat("fo", (1, .36, .05), .5, emit=8), 24, (0, 0, 0), parent=m), 1.0), (lathe([(.001, .01), (.028, .04), (.034, .08), (.020, .15), (.001, .22)], mat("fi", (1, .80, .35), .5, emit=22), 24, (0, -.022, 0), parent=m), .9)]
    on = lambda t: 0 if t < TS or t > TO else back(seg(t, TS, TS + .22), 3) * (1 - .0 * t)
    for o, k in fl: anim(o, "scale", lambda t, k=k: tuple(max(1e-4, on(t) * q) for q in (1 + .10 * math.sin(23 * t), 1, 1 + .14 * math.sin(17 * t) + .06 * math.sin(41 * t)))); anim(o, "rotation_euler", lambda t: (.0, .10 * math.sin(9 * t) + .06 * math.sin(21 * t), 0))
    l = point((0, -.05, .14), 0, (1, .50, .16), .05, m); lit(l, lambda t: 26 * on(t) * (1 + .12 * math.sin(29 * t)))
    for i in range(12):
        o = ball(.035 + .006 * i, (0, 0, -5), mat("smoke", (.75, .72, .68), 1), n=16); t0 = TO + .045 * i; anim(o, "location", lambda t, t0=t0, i=i: (.05 + .06 * math.sin(5 * (t - t0) + i), cy + 1.35, 1.56 + .75 * (t - t0)) if t > t0 else (0, 0, -5)); show(o, lambda t, t0=t0: 0 if t < t0 else math.sin(pi * seg(t, t0, t0 + .8)) + 1e-3)
    camera(lambda t: path(t, [(0, (0, cy, 1.55)), (1.2, (0, cy, 1.55)), (d, (-.05, cy + .25, 1.55), io)]), lambda t: (0, 7, 1.62), 26, 2.6, focus=lambda t: path(t, [(0, (0, cy + 1.2, 1.5)), (2.6, (0, cy + 1.35, 1.5)), (3.3, (0, cy + 1.35, 1.5)), (3.9, (0, 6.3, 1.5), io)]))

def S11(d):
    reset(d, world2=DAWN, strength=1.05); fields((.85, .46, .24), 21, 3.6, n=130, y0=3, col=(.075, .095, .032)); farmhouse((0, 7.5, 0), False); sun((.75, .45, -.35), 3.6, (1, .66, .38), 3); area((-5, -1, 5), (0, 6, 1.5), 500, COOL, 4); plane(1.6, 16, (0, 1, .004), mat("gravel", (.34, .29, .22), .95, var=.3, vscale=4))
    for i, (x, y0, y1, rz, t0) in enumerate(((-1.15, -3.5, 3.4, pi - .35, 0), (1.45, -5.5, 2.3, pi + .30, .15))):
        c = police_car((0, 0, 0), rz); anim(c, "location", lambda t, x=x, y0=y0, y1=y1, t0=t0: (x, path(t, [(t0, y0), (t0 + .95, y1, out3)]), 0)); q = point((0, .1, 1.45), 0, (.08, .25, 1), .1, c); lit(q, lambda t, i=i: 150 * max(0, math.sin(11 * t + i * 1.6)) ** 2)
    for i, (x, t0) in enumerate(((-.28, 1.0), (.34, 1.2), (-.02, 1.55))):
        o = officer((0, 0, 0), pi); anim(o["root"], "location", lambda t, x=x, t0=t0, i=i: (x, path(t, [(t0, 2.7 - i * .75), (t0 + 2.0, 5.7 - i * .85, lambda q: q)]), .06 * abs(math.sin(9 * t + i)) if t > t0 else -4)); anim(o["root"], "rotation_euler", lambda t, i=i: (0, .05 * math.sin(9 * t + i), pi))
    camera(lambda t: path(t, [(0, (.55, -4.6, 1.0)), (d, (.05, -1.4, 1.75), io)]), lambda t: path(t, [(0, (0, 5, 1.5)), (d, (0, 6.5, 1.55), io)]), 25, 5, focus=lambda t: (0, 4.5, 1.2))

def evidence(night=True):
    kitchen(); ktable(); K = ketchup(None, (-.62, -.62, .80), 1.0); G = game(None, (.45, .22, .80), .62, cash=False); return K, G
def S17(d):
    reset(d, world=(.006, .008, .014)); evidence(); area((-3, -3.4, 3.0), (0, .3, 1), 42, COOL, 2.5); area((3.2, 1, 2.6), (0, .5, 1), 26, (.3, .45, 1), 1.5); o = officer((1.15, 1.95, 0), .55, [(-.20, -.52, 1.12), (.34, -.16, .60)]); r = torch(None, (.0, 0, 0), 2200, 20, True, 1.5); r.rotation_mode = 'QUATERNION'; src = (.62, 1.30, 1.32); r.location = src
    fr = spot((.75, -2.7, 1.75), (-.62, -.62, 1.10), 0, (1, .92, .75), 17, .5, .05); lit(fr, lambda t: 420 * io(seg(t, 1.25, 1.55)))
    tg = lambda t: path(t, [(0, (1.2, -1.2, .8)), (1.0, (-.2, -.1, .8), io), (1.45, (-.55, -.45, .9), io), (d, (-.62, -.60, 1.08), io)])
    anim(r, "rotation_quaternion", lambda t: (Vector(tg(t)) - Vector(src)).to_track_quat('-Y', 'Z'))
    camera(lambda t: path(t, [(0, (-.1, -4.0, 1.9)), (d, (-.35, -2.6, 1.45), io)]), lambda t: path(t, [(0, (.1, .4, 1.15)), (d, (-.35, -.2, 1.10), io)]), 26, 2.8, focus=lambda t: path(t, [(0, (0, .2, 1)), (d, (-.6, -.6, 1.1), io)]))

def S12(d):
    reset(d, world=(.004, .005, .012)); K, G = evidence(); uv = area((-1.6, -2.4, 2.4), (-.2, -.2, .9), 34, (.20, .22, 1), 1.2); area((2.4, -1.6, 2.4), (.3, 0, .9), 46, (.35, .15, 1), 1.2); area((-.2, 2.2, 2.6), (0, 0, .9), 40, (.4, .5, 1), 1.5); area((0, -3, 3), (0, 0, .9), 8, (1, .95, .9), 2)
    f = fingerprint(None, (-.62 - .012, -.62 - .182, .80 + .50 - .0), (0, 0, 0), .165, R=.17); f.location = (-.62, -.62 - .178, 1.02); 
    T1 = 2.62; show(f, lambda t: back(seg(t, .08, .42), 2.2)); p = point((-.62, -1.05, 1.05), 0, (.1, .85, 1), .05); lit(p, lambda t: 3.4 * io(seg(t, .1, .4)))
    P = [(.12, -.02, .3, .20), (.55, .12, -.4, .23), (.78, .42, .6, .20), (.32, .46, 1.2, .18), (.80, -.12, -.2, .19)]
    for i, (x, y, r, s) in enumerate(P): q = fingerprint(None, (x, y, .848), (-pi / 2, 0, r), s, seed=i + 3); show(q, lambda t, i=i: back(seg(t, T1 + .16 * i, T1 + .16 * i + .28), 2.2)); l = point((x, y, .98), 0, (.1, .85, 1), .05); lit(l, lambda t, i=i: 1.3 * io(seg(t, T1 + .16 * i, T1 + .16 * i + .3)))
    camera(lambda t: path(t, [(0, (-.40, -2.0, 1.16)), (2.0, (-.62, -1.72, 1.12), lambda x: x), (2.62, (.38, -1.35, 1.95), io), (d, (.44, -.95, 1.85), out3)]), lambda t: path(t, [(0, (-.60, -.62, 1.05)), (2.0, (-.62, -.62, 1.02)), (2.62, (.44, .12, .82), io), (d, (.45, .18, .82))]), 32, 3.2, focus=lambda t: path(t, [(0, (-.62, -.8, 1.03)), (2.0, (-.62, -.8, 1.03)), (2.62, (.45, .15, .85), io)]))

def S13(d):
    reset(d, world=(.010, .012, .020)); w = mat("pwall", (.30, .31, .30), .85, var=.25, vscale=1.2, bump=.2, bscale=6); inn = mat("pin", (.28, .23, .15), .85, var=.2); W, H = 1.62, 1.95; m = STEEL(); k = 0
    xs, zs = (-W / 2 - .06, W / 2 + .06), [0.15 + i * (H + .22) for i in range(4)][::-1]; plane(30, 30, (0, 0, 0), mat("pfl", (.10, .10, .11), .3, var=.3))
    for z in zs:
        for x in xs:
            box((W, .06, H), (x, 1.5, z + H / 2), inn, 0); box((W, 1.5, .05), (x, .75, z), inn, 0); live = k < 7; t0 = .10 + .20 * k
            if live:
                f = robber((x, .72, z + .03), .12 * (-1) ** k, [(-.30, -.20, .60), (.30, -.20, .60)], mat("c%d" % (k % 4), ((.05, .06, .09), (.09, .055, .035), (.045, .06, .05), (.08, .075, .07))[k % 4], .8, bump=.2, bscale=90), mask=False); anim(f["head"], "rotation_euler", lambda t, t0=t0: (.38 * io(seg(t, t0 + .1, t0 + .5)), 0, 0)); point((x, .45, z + H - .15), 26, WARM, .1)
            b = empty(); [cyl(.030, H, (-.66 + q * .22, 0, H / 2), m, parent=b, b=.2) for q in range(7)]; [box((W - .1, .05, .06), (0, 0, q), m, .01, parent=b) for q in (.35, H - .35)]
            anim(b, "location", lambda t, x=x, z=z, t0=t0, live=live: (x + (W * 1.0 * (1 - in3(seg(t, t0 - .16, t0))) if live else W * .86) * (1 if x > 0 else -1), .02, z)); k += 1
    for x in (-W - .12, 0, W + .12): box((.14, .5, 9.6), (x, .22, 4.8), w, .02)
    for x in (-1, 1): box((3, .5, 9.6), (x * (W + 1.6), .20, 4.8), w, .02)
    for z in zs + [zs[0] + H + .22]: box((9, .56, .20), (0, .20, z - .11), w, .02); boxes([((3.6, .03, .03), (0, -.42, z + .55))], m) if z < zs[0] + 1 else None
    area((-3, -5, 8), (0, 0, 4.6), 620, COOL, 2); area((3, -5, 3), (0, 0, 4), 380, WARM, 2); T0 = .1
    camera(lambda t: add(path(t, [(0, (.3, -5.8, 6.6)), (1.55, (.05, -7.6, 4.9), io), (d, (0, -8.6, 4.75), out3)]), *(shake(t, .10 + .20 * i, .022, .16) for i in range(7))), lambda t: path(t, [(0, (0, 0, 7.0)), (1.55, (0, 0, 4.75), io), (d, (0, 0, 4.7))]), 29, 5.6, focus=lambda t: (0, .3, 4.6))

def S14(d):
    reset(d, world=(.005, .006, .011)); plane(30, 30, (0, 0, 0), mat("dk", (.10, .095, .10), .45, var=.4, vscale=1.5)); spot((-1.0, -1.8, 5.5), (0, 0, .3), 1500, WARM, 24, .5, .12); area((3, -1, 2), (0, 0, .5), 60, COOL, 1.5); area((0, 3.5, 2.6), (0, 0, .6), 130, (.4, .5, 1), 1.5); p = empty((0, 0, .02)); k = sack((0, 0, 0), 1.9, p, 0)
    for c in list(k.children):
        if c.type == 'MESH' and len(c.data.vertices) > 700: bpy.data.objects.remove(c)
    m = mat("canvas", (.44, .37, .26), .95, bump=.6, bscale=26, var=.25, vscale=4); lathe([(.001, 0), (.20, .01), (.27, .07), (.285, .20), (.27, .36), (.22, .47), (.19, .55), (.21, .62), (.195, .62), (.17, .54), (.20, .44), (.24, .30), (.24, .10), (.001, .04)], m, 40, parent=k); text("MAIL", .20, .003, (0, -.284, .20), (pi / 2 - .05, 0, 0), RED(), k, bev=.0008)
    anim(p, "rotation_euler", lambda t: (0, path(t, [(.10, 0.), (.70, 2.55, io), (.95, 2.40, io), (9, 2.40)]) + .13 * math.sin(26 * t) * seg(t, .72, .8) * (1 - seg(t, 1.1, 1.3)), 0)); anim(p, "location", lambda t: (path(t, [(.1, 0.), (.7, -.35, io)]), 0, path(t, [(.1, .02), (.6, 1.85, io), (.9, 1.80, io), (9, 1.80)])))
    n = note(bend=.14, w=.55); T0 = .98; anim(n, "location", lambda t: (.42 + .22 * math.sin(3.6 * (t - T0)), -.05 - .30 * (t - T0), max(.06, .95 - .62 * (t - T0))) if t > T0 else (0, 5, -5)); anim(n, "rotation_euler", lambda t: (.35 * math.sin(3.6 * (t - T0) + 1), .3 * math.cos(3.6 * (t - T0)), .5 * (t - T0)))
    camera(lambda t: path(t, [(0, (.35, -3.9, 1.35)), (d, (-.1, -3.2, 1.15), io)]), lambda t: path(t, [(0, (0, 0, .75)), (.8, (0, 0, 1.05), io), (d, (.05, -.1, .92), io)]), 28, 2.8, focus=lambda t: (0, -.5, .9))

def S15(d):
    reset(d, world=(.008, .010, .018)); plane(40, 20, (0, 0, 0), mat("desk", (.16, .065, .03), .62, var=.5, vscale=1.0)); box((40, .2, 12), (0, 4.5, 6), mat("wall", (.055, .075, .10), .85, var=.15, vscale=.6), 0); X = (0, 1.9, 3.8, 6.3); tm = (.95, 1.80, 2.62); base = mat("plinth", (.05, .05, .055), .4, coat=.4)
    def plinth(x, r=.62): lathe([(r, 0), (r, .10), (r - .03, .13), (.001, .13)], base, 56, (x, 0, 0)); torus(r - .015, .012, (x, 0, .125), BRASS())
    for x in X[:3]: plinth(x)
    a = empty((X[0], 0, .13)); a.rotation_euler = (0, 0, -.62); a.scale = (.20,) * 3; q = empty((0, -3, 0), a); loco(q); tk = track(-3.0, 3.0, a)
    r, ((_, ge, _, gz), (_, re_, _, rz)) = signal(None, (0, 0, 0), 3.4); r.location = (X[1], 0, .13); r.scale = (.36,) * 3; r.rotation_euler = (0, 0, .25); re_.default_value = 12; ge.default_value = .02; point((X[1] + .1, -.35, 1.2), 5, (1, .04, .02), .05)
    c = police_car((X[2], 0, .13), -.62, s=.42); b = point((X[2], 0, .80), 0, (.08, .25, 1), .05); lit(b, lambda t: 9 * max(0, math.sin(12 * t)) ** 2)
    gm = mat("tick", (.08, .62, .20), .35, emit=.5)
    for x, t0, z in zip(X, tm, (.98, 1.68, 1.02)):             # planned: tick, tick, tick
        o = empty((x, -.1, z)); tube([(-.15, 0, .02), (-.04, 0, -.11), (.19, 0, .17)], .042, gm, o, smooth=False); show(o, lambda t, t0=t0: back(seg(t, t0, t0 + .22), 2.6))
    g = game(None, (X[3], .10, .0), .85, seed=5); P = [(-.25, -.30, .3, .30), (.30, -.02, -.5, .34), (-.10, .42, .9, .28), (.45, -.50, .2, .26)]; T1 = 4.36
    for i, (x, y, rr, s) in enumerate(P): q = fingerprint(None, (X[3] + x, .10 + y, .115), (-pi / 2, 0, rr), s, seed=i + 5); show(q, lambda t, i=i: back(seg(t, T1 + .10 * i, T1 + .10 * i + .25), 2.4)); l = point((X[3] + x, .1 + y, .30), 0, (.1, .85, 1), .05); lit(l, lambda t, i=i: 2.6 * io(seg(t, T1 + .1 * i, T1 + .1 * i + .3)))
    for x, t0 in zip(X[:3], (0, 0, 0)): spot((x - .8, -2.2, 3.6), (x, 0, .5), 520, WARM, 34, .6, .12); area((x + 1.2, 1.6, 1.6), (x, 0, .5), 28, COOL, .8)
    s = spot((X[3] - .6, -1.8, 4.2), (X[3], .1, 0), 700, WARM, 42, .6, .12); lit(s, lambda t: 700 * (1 - .72 * io(seg(t, T1 - .1, T1 + .3)))); area((X[3], -3, 2.4), (X[3], 0, 0), 30, COOL, 2)
    cx = lambda t: path(t, [(0, X[0] - .1), (1.18, X[0] + .1, lambda q: q), (1.68, X[1], io), (2.05, X[1] + .05), (2.52, X[2], io), (3.15, X[2] + .1, lambda q: q), (3.85, X[3], io), (d, X[3])])
    camera(lambda t: (cx(t) + .10, path(t, [(0, -2.6), (3.15, -2.6), (3.85, -2.6, io), (d, -1.75, io)]), path(t, [(0, 1.25), (3.15, 1.25), (3.85, 2.1, io), (d, 2.25, io)])), lambda t: (cx(t), 0, path(t, [(0, .52), (1.18, .52), (1.68, .86, io), (2.05, .86), (2.52, .54, io), (3.15, .54), (3.85, .0, io)])), 28, 3.6, focus=lambda t: (cx(t), -.05, path(t, [(0, .5), (3.15, .5), (3.85, .1, io)])))

def S16(d):
    def tail(p): tube([(0, 0, 0), (0, 0, -.12), (0, 0, -.25)], .012, RED(), p); q = empty((0, 0, -.62), p); q.rotation_euler = (pi / 2, 0, 0); game(q, (0, 0, 0), .33, cash=False); fingerprint(p, (0, -.03, -.62), (0, 0, .2), .42); anim(p, "rotation_euler", lambda t: (0, .16 * math.exp(-.5 * t) * math.cos(4 * t), 0))
    endboard(d, "CASE 018", (("1963", .30), ("2.6M", .30), ("30 YRS", .24), ("PRINTS", .24)), os.path.join(HERE, "loop_frame.png"), tail)
