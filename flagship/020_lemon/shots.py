"""Case 020, the lemon juice robber, Pittsburgh 1995. Times inside a shot are local seconds."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib3d import *
HERE = os.path.dirname(os.path.abspath(__file__)); CCTV = os.path.join(HERE, "cctv.png")
CUTS = {k: (a / 30, b / 30) for k, (a, b) in json.load(open(os.path.join(HERE, "timing.json")))["cuts"].items()}; CUTS["CAM"] = (0, .2)
DAY = [(0, (.86, .80, .70)), (.12, (.55, .68, .80)), (.35, (.22, .42, .68)), (1, (.06, .16, .40))]; DUSK = [(0, (1.0, .50, .24)), (.10, (.75, .38, .34)), (.30, (.26, .24, .44)), (1, (.05, .07, .20))]
walk = lambda t, f=9: abs(math.sin(f * t))
YEL = lambda: mat("lem", (.95, .66, .035), .38, bump=.5, bscale=46, coat=.35)
JUICE = lambda: mat("juice", (1, .60, .03), .05, coat=1, emit=.12)
JK = lambda: mat("jacket", (.05, .30, .30), .55, bump=.25, bscale=40, coat=.15)

def lemon(parent=None, loc=(0, 0, 0), s=1.0, rot=(0, 0, 0)):
    r = empty(loc, parent); r.scale = (s,) * 3; r.rotation_euler = rot
    lathe([(.001, -.68), (.07, -.67), (.10, -.61), (.16, -.55), (.31, -.42), (.42, -.22), (.455, 0), (.42, .22), (.31, .42), (.17, .54), (.10, .60), (.05, .64), (.001, .645)], YEL(), 44, parent=r).modifiers.clear(); return r
def half(parent=None, loc=(0, 0, 0), s=1.0, up=True):
    """half a lemon, cut face looks to +Z"""
    r = empty(loc, parent); r.scale = (s,) * 3
    lathe([(.001, -.68), (.07, -.67), (.10, -.61), (.16, -.55), (.31, -.42), (.42, -.22), (.455, 0), (.44, .012)], YEL(), 44, parent=r).modifiers.clear(); cyl(.445, .02, (0, 0, .004), mat("pith", (.95, .90, .70), .6), parent=r)
    pulp = mat("pulp", (1, .74, .10), .12, coat=1, bump=.5, bscale=26, emit=.12)
    for i in range(9):
        a0, a1 = 2 * pi * i / 9 + .06, 2 * pi * (i + 1) / 9 - .06; am = (a0 + a1) / 2; c = (.05 * math.cos(am), .05 * math.sin(am)); pts = [c] + [(.375 * math.cos(a0 + (a1 - a0) * k / 7), .375 * math.sin(a0 + (a1 - a0) * k / 7)) for k in range(8)]; n = len(pts)
        bevel(mesh("sg", [(x, y, .010) for x, y in pts] + [(x, y, .030) for x, y in pts], [tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], pulp, parent=r), .012, 2)
    return r
def drops(n, src, t0, seed=1, v=1.6, up=1.6, g=7, size=.05, rate=0.0, floor=None):
    R = random.Random(seed)
    for i in range(n):
        o = ball(size * R.uniform(.5, 1.3), (0, 0, 0), JUICE(), n=14); a = R.uniform(0, 2 * pi); q = v * R.uniform(.25, 1); w = up * R.uniform(.3, 1.2); ti = t0 + rate * i; s = src(ti) if callable(src) else src
        def L(t, a=a, q=q, w=w, ti=ti, s=s):
            u = t - ti
            if u < 0: return (0, 0, -40)
            z = s[2] + w * u - g / 2 * u * u
            return (s[0] + q * math.cos(a) * u, s[1] + q * math.sin(a) * u, z if floor is None else max(z, floor))
        anim(o, "location", L)

def hairdo(f, m, tilt=-.62, seed=2):
    """swap the hat for short hair: a cap of soft lumps with the forehead free"""
    for c in list(f["hat"].children): bpy.data.objects.remove(c)
    h = f["hat"]; h.location = (0, .006, 0); h.rotation_euler = (tilt, 0, 0); A = [pi * .50 * i / 10 for i in range(11)]
    lathe([(max(.001, .226 * math.sin(a)), .250 * math.cos(a)) for a in A] + [(.196, -.004)], m, 40, parent=h).modifiers.clear(); R = random.Random(seed)
    for i in range(46): a = math.acos(1 - R.random() * .98); b = R.uniform(0, 2 * pi); ball(R.uniform(.030, .046), (.212 * math.sin(a) * math.cos(b), .212 * math.sin(a) * math.sin(b), .236 * math.cos(a)), m, h, n=12)
def wheel(loc=(0, 0, 0), rz=0, arms=None, wet=0, coat=None, brow=0, smile=1, **k):
    """the robber: dark hair, teal windbreaker, a face with eyes. wet: juice on the face"""
    f = figure(loc, rz, "beanie", coat or JK(), arms=arms, hatm=mat("hair", (.030, .018, .012), .9, bump=.9, bscale=34), band=mat("hair"), **k); h = f["head"]; hairdo(f, mat("hair"))
    for sx in (-1, 1): ball(.045, (sx * .195, .01, .0), SKIN(), h, (.5, 1, 1.3))
    E, B = [], []; wm = mat("eyew", (.92, .90, .86), .15, coat=1); bm = mat("pup", (.01, .008, .008), .06, coat=1)
    for sx in (-1, 1):
        e = empty((sx * .072, -.166, .050), h); ball(.040, (0, 0, 0), wm, e, (1, .55, 1.2)); p = empty((0, 0, 0), e); ball(.021, (0, -.018, 0), bm, p, (1, .6, 1.15)); E.append((e, p)); b = empty((sx * .074, -.182, .122), h); tube([(-.045, .008, 0), (0, -.004, .010), (.045, .008, 0)], .011, mat("hair"), b); b.rotation_euler = (0, sx * brow, 0); B.append(b)
    M = tube([(-.075, -.176, -.075), (-.03, -.192, -.10), (.03, -.192, -.10), (.075, -.176, -.075)] if smile > 0 else [(-.055, -.178, -.102), (-.02, -.190, -.088), (.02, -.190, -.088), (.055, -.178, -.102)], .009, mat("mouth", (.20, .03, .025), .6), h); f.update(eyes=E, brows=B, mouth=M)
    if wet:
        g = ball(.199, (0, 0, 0), mat("wetskin", (.88, .60, .30), .10, coat=1, sss=.1), h, (1, 1, 1.12)); f["wet"] = g; R = random.Random(5); D = []
        for i in range(15):
            a = R.uniform(-1.25, 1.25); z = R.uniform(-.13, .10); rr = .200 * math.sqrt(max(.1, 1 - (z / .224) ** 2)); p = (rr * math.sin(a), -rr * math.cos(a), z)
            if abs(abs(p[0]) - .072) < .045 and z > .0 or abs(p[0]) < .05 and z > -.05: continue
            D.append(ball(.0115 * R.uniform(.6, 1.4), p, JUICE(), h, (.85, .55, 1.5), n=12))
        f["drops"] = D
    return f
def eyes(f, fn):       # fn(t) -> openness 0..1.4
    for e, p in f["eyes"]: anim(e, "scale", lambda t: (1 + .12 * max(0, fn(t) - 1), 1, max(.10, fn(t))))
def look(f, fn):
    for e, p in f["eyes"]: anim(p, "location", lambda t: (fn(t)[0], -.004, fn(t)[1]))
def brows(f, fn):      # fn(t) -> (raise, tilt)
    for b, sx in zip(f["brows"], (-1, 1)): anim(b, "location", lambda t, sx=sx: (sx * .074, -.182, .122 + fn(t)[0])); anim(b, "rotation_euler", lambda t, sx=sx: (0, sx * fn(t)[1], 0))
blink = lambda t, ts=(1.0,): 1 - max([math.sin(pi * seg(t, x, x + .16)) for x in ts] + [0])
NAVY = lambda: mat("navy", (.018, .032, .10), .7, bump=.2, bscale=90)
def cop(loc=(0, 0, 0), rz=0, arms=None, **k):
    f = visor(figure(loc, rz, "kepi", NAVY(), arms=arms, hatm=mat("navyh", (.012, .020, .06), .5), band=mat("bnd", (.03, .035, .05), .3, coat=.6), stache=mat("stg", (.10, .05, .025), .8), **k)); f["hat"].scale = (1.12, 1.12, .72); lathe([(.045, 0), (.03, .012), (.001, .016)], GOLD(), 6, (0, -.225, .10), (pi / 2, 0, 0), f["hat"]); lathe([(.05, 0), (.035, .012), (.001, .016)], GOLD(), 6, (-.12, -.262, .86), (pi / 2, 0, 0), f["root"]); return f
def cctv(loc, tgt, s=1.0, wall=(0, .35, .1)):
    r = empty(loc); w = mat("camw", (.62, .64, .66), .35, coat=.4); r.scale = (s,) * 3; b = empty((0, 0, 0), r); b.rotation_mode = 'QUATERNION'
    box((.24, .52, .22), (0, 0, 0), w, .035, parent=b); box((.29, .60, .03), (0, -.03, .135), w, .012, parent=b); cyl(.085, .08, (0, -.29, 0), BLACK(), (pi / 2, 0, 0), b); cyl(.062, .02, (0, -.335, 0), mat("lens", (.03, .05, .12), .03, coat=1), (pi / 2, 0, 0), b); led = ball(.026, (.085, -.262, .07), mat("led", (1, .03, .02), .3, emit=26), b, n=12); tube([(0, 0, .12), (0, wall[1] * .4, .32), wall], .035, w, r); cyl(.10, .05, wall, w, (pi / 2, 0, 0), r)
    anim(b, "rotation_quaternion", lambda t: (Vector(tgt(t)) - Vector(loc)).to_track_quat('-Y', 'Z')); return r
def instcam(parent=None, loc=(0, 0, 0), s=1.0):
    """an invented 90s instant camera, lens faces -Y"""
    r = empty(loc, parent); r.scale = (s,) * 3; g = mat("camb", (.05, .055, .065), .45); g2 = mat("camg", (.55, .56, .55), .5)
    box((.62, .42, .30), (0, .02, -.10), g, .05, parent=r); box((.62, .30, .26), (0, .06, .15), g2, .05, parent=r); cyl(.13, .10, (-.03, -.22, -.08), BLACK(), (pi / 2, 0, 0), r); cyl(.085, .03, (-.03, -.28, -.08), mat("lens", (.03, .05, .12), .03, coat=1), (pi / 2, 0, 0), r); torus(.105, .012, (-.03, -.272, -.08), STEEL(), (pi / 2, 0, 0), r); fl = box((.22, .02, .11), (.16, -.10, .17), mat("flash", (.85, .88, .95), .15, coat=1), .01, parent=r); box((.10, .02, .08), (-.18, -.10, .17), BLACK(), .01, parent=r); box((.50, .02, .03), (0, -.20, -.215), BLACK(), .004, parent=r); cyl(.035, .03, (.22, -.20, .02), RED(), (pi / 2, 0, 0), r); return r
def empty_pic(parent, w=.80, dev=None):
    """what the test photo shows: a kitchen wall, a lamp, nobody"""
    r = empty((0, -.012, .07), parent); plane(w, w, (0, 0, 0), mat("pw", (.40, .44, .33), .5, emit=.12), (pi / 2, 0, 0), r); boxes([((.006, .002, w), (-w / 2 + w * (i + .5) / 9, -.002, 0)) for i in range(9)], mat("pws", (.27, .31, .22), .6), r); box((w * .30, .003, w * .24), (-w * .24, -.003, w * .20), WHITE(), .002, parent=r); plane(w * .26, w * .20, (-w * .24, -.006, w * .20), mat("sea", (.18, .36, .52), .5, emit=.1), (pi / 2, 0, 0), r); mesh("lampf", [(w * .12, -.004, w * .30), (w * .34, -.004, w * .30), (w * .28, -.004, w * .5), (w * .18, -.004, w * .5)], [(0, 1, 2, 3)], mat("lampr", (.55, .08, .04), .5, emit=.2), parent=r); box((w, .003, w * .10), (0, -.003, -w * .45), mat("pwd", (.22, .12, .06), .6), 0, parent=r)
    if dev:
        c = plane(w * 1.002, w * 1.002, (0, -.009, 0), None, (pi / 2, 0, 0), r); m = bpy.data.materials.new("dev"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.10, .115, .11, 1); b.inputs["Roughness"].default_value = .2; c.data.materials.append(m); key_val(b.inputs["Alpha"], dev)
    return r
def polaroid(parent=None, loc=(0, 0, 0), s=1.0, dev=None, pic=True):
    r = empty(loc, parent); r.scale = (s,) * 3; box((.94, .018, 1.12), (0, 0, 0), mat("card", (.88, .87, .83), .55), .010, parent=r)
    if pic: empty_pic(r, .80, dev)
    return r
def mug(parent=None, loc=(0, 0, 0), s=1.0):
    """a security camera print of his face"""
    r = empty(loc, parent); r.scale = (s,) * 3; box((.98, .014, 1.16), (0, 0, 0), WHITE(), .006, parent=r)
    if "cctvp" not in S.mats: S.mats["cctvp"] = img_mat("cctvp", CCTV, emit=.05, rough=.95)
    plane(.90, .90, (0, -.009, .08), S.mats["cctvp"], (pi / 2, 0, 0), r, uv=True); return r

# ---------- places ----------
def bank():
    plane(40, 40, (0, 0, 0), mat("marble", (.52, .47, .40), .12, var=.25, vscale=1.4, coat=.6)); boxes([((.8, .8, .002), ((i + j % 2 * .5) * 1.6 - 9, j * .8 - 8, .001)) for i in range(12) for j in range(14)], mat("marble2", (.13, .10, .085), .12, coat=.6)); w = mat("bwall", (.40, .31, .20), .8, var=.1); wd = mat("dado", (.12, .05, .022), .35, coat=.4)
    box((16, .2, 6), (0, 4.0, 3), w, 0); boxes([((.42, .30, 5.2), (x, 3.85, 2.6)) for x in (-5.4, -3.2, 3.2, 5.4)], mat("cream", (.66, .59, .46), .55)); box((16, .34, .5), (0, 3.85, 5.1), mat("cream"), .04)
    box((6.2, .7, 1.05), (0, 2.5, .52), wd, .03); box((6.4, .85, .07), (0, 2.5, 1.08), mat("ctop", (.05, .07, .06), .1, coat=1), .02); boxes([((1.7, .06, .72), (x, 2.13, .55)) for x in (-2.05, 0, 2.05)], mat("panel2", (.20, .09, .04), .4, coat=.3)); boxes([((.05, .05, .95), (x, 2.55, 1.55)) for x in (-3.0, -1.0, 1.0, 3.0)] + [((6.1, .05, .06), (0, 2.55, 2.02))], BRASS()); text("BANK", .85, .05, (0, 3.80, 3.25), m=GOLD(), bev=.01); cyl(.42, .06, (0, 3.80, 4.25), WHITE(), (pi / 2, 0, 0)); torus(.42, .04, (0, 3.78, 4.25), BRASS(), (pi / 2, 0, 0)); boxes([((.03, .02, .30), (0, 3.74, 4.38)), ((.22, .02, .03), (.10, 3.74, 4.25))], BLACK())
    figure((-1.95, 3.0, .15), 0, "bowler", mat("tl1", (.30, .07, .09), .8), hatm=mat("th", (.20, .10, .04), .9)); figure((2.0, 3.0, .15), 0, "bowler", mat("tl2", (.10, .16, .30), .8), hatm=mat("th2", (.08, .05, .03), .9))
    for x in (-2.6, 2.6): lathe([(.20, 0), (.27, .40), (.26, .42), (.001, .40)], mat("pot", (.45, .17, .07), .6), 30, (x * 1.15, 1.6, 0)); [tube([(x * 1.15, 1.6, .4), (x * 1.15 + .25 * math.cos(a), 1.6 + .25 * math.sin(a), 1.0), (x * 1.15 + .6 * math.cos(a), 1.6 + .6 * math.sin(a), 1.05)], .05, mat("leaf", (.06, .22, .08), .5), taper=[.5, 1.2, .1]) for a in (i * .8 for i in range(8))]
    area((0, -1, 5.6), (0, 1, 0), 235, (1, .88, .70), 5); area((0, 1.2, 4.6), (0, 4, 2.6), 105, WARM, 3); area((-3.4, -4.5, 3), (0, 0, 1.2), 150, COOL, 2.5); area((2.6, -4, 2.2), (0, 0, 1.2), 90, WARM, 1.5)
def kset():
    plane(30, 30, (0, 0, 0), mat("kfloor", (.42, .37, .28), .3, var=.2, vscale=1.2, coat=.3)); boxes([((.55, .55, .004), (i * .56 - 5, j * .56 - 5, .002)) for i in range(19) for j in range(19) if (i + j) % 2], mat("kt2", (.10, .20, .17), .3, coat=.3)); w = mat("kwall", (.40, .44, .33), .85, var=.1, vscale=1); box((14, .2, 7), (0, 2.6, 3.5), w, 0); boxes([((.035, .012, 6), (x * .34, 2.494, 3.4)) for x in range(-18, 19)], mat("kws", (.27, .31, .22), .9)); box((14, .06, .12), (0, 2.48, 1.05), WHITE(), .01); box((14, .05, 1.0), (0, 2.49, .5), mat("kdado", (.60, .57, .47), .7), 0)
    box((1.0, .05, .78), (-1.15, 2.47, 2.35), WHITE(), .01); plane(.86, .64, (-1.15, 2.44, 2.35), mat("sea", (.18, .36, .52), .5, emit=.2), (pi / 2, 0, 0)); mesh("hill", [(-1.58, 2.43, 2.03), (-.72, 2.43, 2.03), (-.72, 2.43, 2.20), (-1.0, 2.43, 2.33), (-1.3, 2.43, 2.18), (-1.58, 2.43, 2.28)], [(0, 1, 2, 3, 4, 5)], mat("hillg", (.12, .28, .12), .8)); box((.95, .55, 1.95), (1.75, 2.15, .98), mat("fridge", (.68, .66, .58), .25, coat=.7), .08); box((.05, .06, .5), (1.40, 1.84, 1.25), STEEL(), .015)
    p = empty((0, 0, 0)); lathe([(.10, .30), (.13, .28), (.46, .0), (.44, -.01), (.10, .26)], mat("shade", (.55, .07, .035), .3, coat=.6), 48, (0, .9, 2.95), parent=p); tube([(0, .9, 3.2), (0, .9, 4), (0, .9, 6)], .012, BLACK(), p); ball(.07, (0, .9, 2.97), mat("bulb", (1, .75, .42), .4, emit=30), p); point((0, .9, 2.86), 190, WARM, .1); area((-2.8, -3.4, 2.8), (0, 0, 1), 150, (1, .86, .66), 2); area((2.8, -3.0, 2.0), (0, 0, 1), 80, COOL, 2)
def table(y=-.62, w=1.9, z=.62): box((w, .75, .07), (0, y, z), WOOD(), .03); [cyl(.04, z, (sx * (w / 2 - .12), y + sy * .28, z / 2), WOOD()) for sx in (-1, 1) for sy in (-1, 1)]
def bowl(loc): lathe([(.10, 0), (.22, .05), (.31, .16), (.30, .165), (.20, .07), (.001, .04)], mat("bowlm", (.10, .22, .42), .2, coat=.8), 40, loc); [lemon(None, (loc[0] + a, loc[1] + b, loc[2] + c), .20, (r, 1.4, r)) for a, b, c, r in ((-.10, .02, .15, .3), (.10, -.04, .15, 1.4), (0, .10, .15, 2.3), (0, 0, .27, .8))]
def bridge(y, m, half_=9.0, z=1.0, H=4.2):
    for x in (-half_ * .5, half_ * .5):
        for dy in (-.45, .45): box((.34, .20, H), (x, y + dy, H / 2), m, .03)
        for q in (.55, .80, .97): box((.26, .9, .16), (x, y, H * q), m, .02)
    for dy in (-.45, .45):
        f = lambda x: z + .35 + (H - z - .35) * (x / (half_ * .5)) ** 2 if abs(x) <= half_ * .5 else max(z, H - (H - z) * (abs(x) - half_ * .5) / (half_ * .5)); P_ = [(-half_ + half_ * i / 24, y + dy, f(-half_ + half_ * i / 24)) for i in range(49)]; tube(P_, .055, m, smooth=False); boxes([((.030, .030, max(.02, p[2] - z)), (p[0], p[1], (p[2] + z) / 2)) for p in P_[1:-1]], m)
    box((half_ * 2.6, 1.0, .16), (0, y, z), m, .02); box((half_ * 2.6, .8, .02), (0, y, z + .09), mat("road", (.08, .08, .085), .9), 0)
def skyline(y0, seed=4, n=26, w=26):
    R = random.Random(seed); T = [building(R.uniform(1.0, 1.5), 1.1, h, 'ny', i) for i, h in enumerate((3.0, 4.2, 5.5, 6.8, 2.6, 3.6))]
    for i in range(n): x = -w / 2 + w * i / (n - 1) + R.uniform(-.3, .3); k = math.exp(-(x / 6) ** 2); put(R.choice(T[1:4] if R.random() < k else (T[0], T[4], T[5])), (x, y0 + R.uniform(0, 2.4), .1), 0, 1 + .25 * k)
    g = mat("tglass", (.05, .09, .14), .1, coat=1); box((1.5, 1.4, 7.6), (.8, y0 + .6, 3.8), g, .02)                      # a glass castle tower, in the spirit of the city
    for sx in (-1, 1):
        for sy in (-1, 1): box((.26, .26, 8.2), (.8 + sx * .66, y0 + .6 + sy * .6, 4.1), g, .01); lathe([(.20, 0), (.001, .75)], g, 4, (.8 + sx * .66, y0 + .6 + sy * .6, 8.2), (0, 0, pi / 4), smooth=False)
    lathe([(.75, 0), (.001, 1.5)], g, 4, (.8, y0 + .6, 7.6), (0, 0, pi / 4), smooth=False)

# ---------- shots ----------
def grin(f, ts=(1.0,)): eyes(f, lambda t: 1.08 * blink(t, ts))
def S01(d, still=False):
    reset(d, world=(.05, .05, .055)); bank(); Y = lambda t: -.55 - .42 * t
    F = wheel(wet=1, arms=[(-.32, -.36, 1.12), (.36, -.18, .62)]); r = F["root"]; mv = lambda t: seg(t, .5, .8); anim(r, "location", lambda t: (0, Y(t), .05 * walk(t, 8.4) * mv(t))); anim(r, "rotation_euler", lambda t: (0, .05 * math.sin(8.4 * t) * mv(t), 0)); anim(F["head"], "rotation_euler", lambda t: (-.03, .05 * math.sin(2.1 * t), path(t, [(1.9, 0.), (2.3, .55, io), (3.0, .55), (3.4, -.45, io), (4.1, -.45), (4.4, 0., io)]))); grin(F, (.75, 2.0, 3.2)); brows(F, lambda t: (.022 + .018 * math.sin(3.3 * t), .15))
    lemon(r, (-.33, -.44, 1.22), .22, (.3, .5, 0)); sack((.40, -.24, .02), .92, r, 1)
    h = lambda t: (0, Y(t), 1.35)
    for p, s in (((-1.62, 1.15, 2.62), 1.25), ((1.62, 1.15, 2.55), 1.25), ((-1.95, -.9, 2.95), 1.1), ((1.95, -.9, 2.95), 1.1)): cctv(p, h, s, (0, .5, .6))
    area((-1.1, -4.6, 1.9), (0, -1, 1.35), 46, WARM, .8)
    camera(lambda t: path(t, [(0, (.05, -1.86, 1.38)), (.45, (.05, -1.98, 1.39), lambda x: x), (2.2, (.25, -4.55, 1.62), io), (d, (-.10, -6.1, 1.75), lambda x: x)]), lambda t: path(t, [(0, (-.07, Y(0), 1.24)), (.45, (-.07, Y(.45), 1.24)), (2.2, (0, Y(2.2), 1.42), io), (d, (0, Y(d) + .3, 1.48), lambda x: x)]), 27, 3.4, focus=lambda t: (0, Y(t) - .2, 1.35))

def S02(d):
    reset(d, world=(.03, .022, .006)); plane(30, 30, (0, 0, -1.25), mat("yf", (.30, .16, .012), .25, coat=.6)); box((30, .2, 20), (0, 5, 5), mat("yb", (.36, .20, .02), .9), 0); T0 = .42
    a, b = empty(), empty(); half(a, (0, 0, 0), 1.9); half(b, (0, 0, 0), 1.9)            # two halves, cut faces together
    zz = lambda t: 2.6 * (1 - out3(seg(t, -.05, .22))) + .05 * math.sin(5 * t)
    for o, s in ((a, -1), (b, 1)): anim(o, "location", lambda t, s=s: (s * .90 * out3(seg(t, T0, T0 + .5)), 0, zz(t))); anim(o, "rotation_euler", lambda t, s=s: (0, -s * pi / 2, s * 1.30 * back(seg(t, T0, T0 + .55), 1.2) + .12 * t))
    drops(70, (0, -.1, 0), T0, 3, 3.6, 3.0, 5, .085); area((-3, -4, 4), (0, 0, 0), 420, (1, .90, .72), 2); area((3.5, -3, 1), (0, 0, 0), 160, WARM, 2); area((0, 3.5, 4), (0, 0, .4), 420, (1, .8, .4), 3)
    camera(lambda t: add((0, path(t, [(0, -5.3), (T0, -5.0), (d, -4.7, out3)]), .55), shake(t, T0, .05, .4)), lambda t: (0, 0, .12), 29, 4, focus=lambda t: (0, -.5, 0))

def S03(d):
    reset(d, world2=DUSK, strength=.95); HZ = (1.0, .50, .24); plane(400, 400, (0, 0, -.25), hazy("river", (.05, .07, .11), HZ, 24, 70)); S.mats["river"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .12; gd = mat("bridgey", (.90, .52, .04), .45, coat=.3); bridge(5.5, gd); bridge(11.5, gd); skyline(17)
    st = mat("quay", (.34, .30, .26), .85, var=.25, vscale=1.4, bump=.2, bscale=9); box((30, 5, .5), (0, -4.6, .0), st, .02); boxes([((.05, .05, .85), (x * .6, -2.25, .68)) for x in range(-20, 21)] + [((30, .07, .07), (0, -2.25, z)) for z in (1.12, .62)], BLACK()); y4 = empty((0, 1.2, 0)); text("1995", 2.35, .24, (0, 0, 2.0), m=WHITE(), parent=y4, bev=.02); anim(y4, "location", lambda t: (0, 1.2, lerp(-4.2, 0, back(seg(t, .55, 1.0), 1.1)) - 5.0 * in3(seg(t, 2.1, 2.7))))
    G = .25; W = wheel((-.40, -4.35, G), .55, arms=[(-.30, -.16, .58), (.30, -.16, .58)]); P_ = figure((.55, -4.25, G), -.75, "cap", mat("pj", (.24, .10, .05), .8, bump=.2, bscale=60), stache=mat("st2", (.10, .06, .03), .8), hatm=mat("pc", (.10, .11, .13), .8), band=mat("pc"), arms=[(-.38, -.42, 1.12), (.28, -.2, .6)]); visor(P_, mat("pc"))
    anim(P_["root"], "rotation_euler", lambda t: (0, -.16 * io(seg(t, 2.9, 3.4)), -.75 - .25 * io(seg(t, 2.9, 3.4)))); anim(P_["root"], "location", lambda t: (.55 - .10 * io(seg(t, 2.9, 3.4)), -4.25, G)); lm = lemon(P_["root"], (-.40, -.50, 1.24), .20, (.3, .5, 0)); anim(P_["head"], "rotation_euler", lambda t: (.05 * math.sin(11 * t) * seg(t, 3.3, 3.4), 0, .1)); eyes(W, lambda t: (1 + .40 * back(seg(t, 4.25, 4.45))) * blink(t, (2.9, 3.8))); look(W, lambda t: (.010 * io(seg(t, 3.0, 3.2)), 0)); brows(W, lambda t: (.045 * io(seg(t, 4.2, 4.4)), .1)); anim(W["head"], "rotation_euler", lambda t: (0, 0, .28 * io(seg(t, 3.0, 3.4))))
    sun((-.35, .9, -.28), 1.6, (1, .55, .30), 4); area((-2.6, -7.6, 3.4), (0, -4.3, 1.4), 190, WARM, 1.6); area((3, -6.6, 2.4), (0, -4.3, 1.4), 90, COOL, 2); area((0, -5, 6), (0, 1.5, 2.6), 260, WARM, 3)
    camera(lambda t: path(t, [(0, (-.30, -3.5, 2.3)), (2.0, (.05, -3.7, 2.35), lambda x: x), (3.1, (.10, -7.3, 1.80), io), (d, (.06, -6.75, 1.72), lambda x: x)]), lambda t: path(t, [(0, (0, 5, 2.9)), (2.0, (0, 5, 2.7), lambda x: x), (3.1, (.06, -4.3, 1.62), io), (d, (.05, -4.3, 1.58))]), 27, 4, focus=lambda t: path(t, [(0, (0, 5, 2.5)), (.9, (0, 1.2, 2.2), io), (2.2, (0, 1.2, 2)), (3.0, (0, -4.5, 1.6), io)]))

def S04(d):
    reset(d, world=(.012, .014, .022)); plane(30, 30, (0, 0, 0), mat("desk", (.17, .070, .032), .5, var=.5, vscale=1.1, coat=.2)); box((40, .2, 12), (0, 3.2, 6), mat("wall", (.06, .12, .12), .85, var=.15, vscale=.6), 0)
    pp = empty((0, 0, 1.30)); pp.rotation_euler = (-.10, 0, .06); box((1.5, .02, 1.9), (0, 0, 0), PAPER(), .006, parent=pp); [tube([(a, .22, 0), (a * .6, .16, 1.0), (0, .12, 2.5)], .03, WOOD()) for a in (-.6, .6)]; box((1.4, .16, .06), (0, .02, .34), WOOD(), .01); ink = mat("burnt", (.22, .075, .015), .8)
    for i, (s, z) in enumerate((("HIDDEN", .42), ("MESSAGE", .02))):
        for j, ch in enumerate(s): o = text(ch, .36, .002, ((j - (len(s) - 1) / 2) * .185 - .05, -.014, z), m=ink, parent=pp, bev=.0005, font=SCRIPT); tx = 1.0 + .07 * j + .28 * i; show(o, lambda t, tx=tx: back(seg(t, tx, tx + .16), 1.2))
    cd = empty(); cyl(.07, .55, (0, 0, -.28), WHITE(), parent=cd); ball(.06, (0, 0, .08), mat("fo", (1, .55, .15), .5, emit=16), cd, (.7, .7, 1.7)); l = point((0, -.05, .14), 34, (1, .58, .24), .05, cd); anim(cd, "location", lambda t: path(t, [(0, (-.95, -.55, 1.15)), (.75, (-.75, -.42, 1.35), io), (1.9, (.75, -.42, 1.12), lambda x: x), (2.5, (1.5, -.5, .7), io)]))
    X = 3.3; F = wheel((X, 0, 0), 0, wet=1, arms=[(-.30, -.42, 1.02), (.32, -.18, .60)]); h = F["head"]; T1 = 4.45; half(F["root"], (-.32, -.48, 1.10), .20).rotation_euler = (.9, 0, .2); show(h, lambda t: 1 - seg(t, T1, T1 + .12)); eyes(F, lambda t: 1.05 * blink(t, (3.4, 4.1))); brows(F, lambda t: (.03, .12)); arm_anim(F, 0, lambda t: vl((-.30, -.42, 1.02), (-.16, -.36, 1.34), .5 - .5 * math.cos(11 * seg(t, 2.6, 4.2) * (4.2 - 2.6))), JK()); hb = [c for c in F["root"].children if c.type == 'EMPTY' and c.name.startswith('e') and c is not h]
    for c in hb[-1:]: anim(c, "location", lambda t: add(vl((-.30, -.42, 1.02), (-.16, -.36, 1.34), .5 - .5 * math.cos(11 * seg(t, 2.6, 4.2) * (4.2 - 2.6))), (0, -.05, .05)))
    lathe([(.112, 1.20), (.10, 1.205), (.001, 1.15)], mat("inside", (.01, .03, .03), .9), 30, parent=F["root"]); R = random.Random(2)
    for i in range(22): o = ball(.028 * R.uniform(.6, 1.6), (0, 0, 0), JUICE(), n=10); a = R.uniform(0, 6.28); e = R.uniform(-.8, 1.2); q = R.uniform(.35, .8); anim(o, "location", lambda t, a=a, e=e, q=q: (X + q * math.cos(a) * math.cos(e) * out3(seg(t, T1, T1 + .7)), -q * abs(math.sin(a)) * math.cos(e) * out3(seg(t, T1, T1 + .7)), 1.36 + q * math.sin(e) * out3(seg(t, T1, T1 + .7)))); show(o, lambda t: (1 - seg(t, T1 + .35, T1 + .85)) if t >= T1 else 0)
    spot((-1.4, -3.4, 3.8), (0, 0, 1.2), 330, WARM, 40, .6, .12); area((1.6, -3, 1.6), (0, 0, 1), 40, COOL, 1.4); spot((X - 1.3, -3.4, 3.6), (X, 0, 1.2), 620, WARM, 40, .6, .12); area((X + 2.0, -2.4, 1.8), (X, 0, 1.2), 70, COOL, 1.4); area((X - .3, 2.4, 3.2), (X, 0, 1.3), 90, AMBER, 1.2)
    cx = lambda t: path(t, [(0, -.05), (2.2, .05, lambda q: q), (2.85, X, io)])
    camera(lambda t: (cx(t) + .10, path(t, [(0, -3.7), (2.2, -3.2, lambda x: x), (2.85, -2.75, io), (d, -2.25, lambda x: x)]), 1.42), lambda t: (cx(t), 0, path(t, [(0, 1.18), (2.2, 1.20), (2.85, 1.13, io)])), 28, 3.2, focus=lambda t: (cx(t), -.12, 1.3))

def S05(d):
    reset(d, world=(.03, .03, .032)); kset(); table(); bowl((.55, -.62, .655)); F = wheel((-.05, .12, 0), .0, arms=[(-.30, -.52, 1.10), (.32, -.42, .74)], smile=-1); lm = empty((-.30, -.58, 1.24), F["root"]); lemon(lm, (0, 0, 0), .26, (0, .3, 0)); anim(lm, "rotation_euler", lambda t: (0, 0, 1.6 * t)); anim(F["head"], "rotation_euler", lambda t: (.05, path(t, [(.4, 0.), (.9, .22, io), (1.6, .22), (2.1, -.05, io)]), path(t, [(.2, -.45), (1.6, -.45), (2.1, 0., io)]))); eyes(F, lambda t: path(t, [(.5, 1.), (.9, .5, io), (1.7, .5), (2.1, 1.1, io)]) * blink(t, (.3,))); brows(F, lambda t: path(t, [(.4, (.01, 0.)), (.9, (-.012, -.25), io), (1.7, (-.012, -.25)), (2.1, (.035, .1), io)])); look(F, lambda t: (-.012 * (1 - seg(t, 1.8, 2.0)), .004))
    for i, (x, z, s) in enumerate(((.42, 1.75, .42), (-.52, 1.92, .30), (.05, 2.12, .34))): q = text("?", s, .05, (0, 0, 0), m=RED(), bev=.008); anim(q, "location", lambda t, x=x, z=z, i=i: (x, 0, z + .04 * math.sin(4 * t + i))); anim(q, "rotation_euler", lambda t, i=i: (pi / 2, .2 * math.sin(3 * t + i), 0)); show(q, lambda t, i=i: back(seg(t, .85 + .13 * i, 1.1 + .13 * i), 2.4) * (1 - seg(t, 1.75, 1.9)))
    ic = instcam(None, (-.62, -.66, .84), .62); ic.rotation_euler = (0, 0, .3); show(ic, lambda t: 1); anim(ic, "location", lambda t: (-.62, -.66, .84 + .14 * math.sin(pi * seg(t, 2.30, 2.55))))
    camera(lambda t: path(t, [(0, (.35, -3.5, 1.55)), (1.7, (.15, -3.05, 1.5), lambda x: x), (d, (-.25, -2.75, 1.42), io)]), lambda t: path(t, [(0, (.02, 0, 1.25)), (1.7, (0, 0, 1.28)), (d, (-.18, -.1, 1.14), io)]), 28, 2.8, focus=lambda t: (-.1, -.15, 1.3))

def S06(d):
    reset(d, world=(.03, .03, .032)); kset(); F = wheel((0, .1, 0), 0, wet=1, smile=-1, arms=[(-.3, -.3, .7), (.3, -.3, .7)]); h = F["head"]; TB, TS_ = 2.0, 2.85
    sq = lambda t: (.022 * math.sin(38 * t) * math.sin(pi * seg(t, .6, 1.9)))
    H = lambda t: path(t, [(0, (.30, -.34, 1.70)), (.55, (.10, -.20, 1.88), io), (1.75, (.10, -.20, 1.88)), (2.05, (.62, -.30, 1.45), out3), (2.7, (.55, -.35, 1.5)), (3.1, (.32, -.80, 1.22), io), (d, (.40, -.82, 1.16))]); arm_anim(F, 1, lambda t: add(H(t), (sq(t), 0, -.10)), JK()); arm_anim(F, 0, lambda t: path(t, [(0, (-.30, -.30, .72)), (1.8, (-.30, -.30, .72)), (2.05, (-.62, -.30, 1.45), out3), (2.7, (-.55, -.35, 1.5)), (3.1, (-.30, -.80, 1.20), io), (3.4, (-.44, -.80, 1.28), io), (d, (-.26, -.82, 1.2), io)]), JK())
    hl = half(F["root"], (0, 0, 0), .34); anim(hl, "location", lambda t: add(H(t), (sq(t), -.02, .0)) if t < 1.85 else add(vl(H(1.85), (.9, -.7, -.5), 1), (0, 0, 0)) if t > 2.6 else (H(1.85)[0] + 1.6 * (t - 1.85), -.4, H(1.85)[2] + 1.5 * (t - 1.85) - 4 * (t - 1.85) ** 2)); anim(hl, "rotation_euler", lambda t: (pi - .25, .2 + 7 * max(0, t - 1.85), 0)); anim(hl, "scale", lambda t: (.34 + .4 * sq(t), .34, .34))
    show(F["wet"], lambda t: seg(t, .75, .9)); [show(q, lambda t, i=i: back(seg(t, .9 + .06 * i, 1.05 + .06 * i))) for i, q in enumerate(F["drops"])]; drops(30, (.09, -.12, 1.84), .62, 5, .22, .1, 6, .034, .036)
    eyes(F, lambda t: path(t, [(.5, 1.15), (.75, .12, io), (1.75, .5, io), (1.98, 1.4, back), (2.12, .10, io), (3.2, .10), (3.5, .32, io)])); brows(F, lambda t: path(t, [(.4, (.03, .1)), (.75, (-.02, -.2), io), (1.98, (.05, .2)), (2.12, (-.028, -.5), io)])); anim(h, "rotation_euler", lambda t: (path(t, [(.3, 0.), (.65, -.20, io), (1.8, -.20), (2.0, .05, io)]), 0, .22 * math.sin(21 * t) * seg(t, 2.02, 2.1) * (1 - seg(t, 2.75, 2.95)) + .30 * math.sin(4.2 * (t - 2.9)) * seg(t, 2.9, 3.1))); anim(F["root"], "location", lambda t: (.02 * math.sin(40 * t) * seg(t, 2.0, 2.05) * (1 - seg(t, 2.6, 2.8)), .1 - .25 * io(seg(t, 2.8, 3.8)), .14 * abs(math.sin(13 * t)) * seg(t, 2.0, 2.05) * (1 - seg(t, 2.6, 2.75))))
    wm = bpy.data.materials["wetskin"].node_tree.nodes["Principled BSDF"]; key_val(wm.inputs["Base Color"], lambda t: (*vl((.88, .60, .30), (.80, .13, .06), io(seg(t, 1.95, 2.15)) * (1 - .55 * io(seg(t, 2.8, 3.4)))), 1))
    st = mat("steam", (.92, .92, .92), .9, emit=.25)
    for i in range(12): o = ball(.07, (0, 0, 0), st, n=14); ti = 2.02 + .05 * i; s = -1 if i % 2 else 1; anim(o, "location", lambda t, ti=ti, s=s, i=i: (s * (.22 + .55 * max(0, t - ti)), .05, 1.45 + .75 * max(0, t - ti) + .02 * i)); show(o, lambda t, ti=ti: math.sin(pi * seg(t, ti, ti + .55)) * 1.1)
    camera(lambda t: add(path(t, [(0, (.30, -2.7, 1.62)), (1.8, (.05, -1.95, 1.58), io), (2.05, (0, -2.4, 1.52), out3), (d, (-.12, -2.75, 1.50), lambda x: x)]), shake(t, 2.0, .03, .6)), lambda t: path(t, [(0, (.03, 0, 1.45)), (1.8, (.02, 0, 1.47)), (d, (0, 0, 1.28), io)]), 28, 2.8, focus=lambda t: path(t, [(0, (0, -.1, 1.4)), (2.85, (0, -.1, 1.4)), (3.15, (0, -1.45, 1.4), io), (3.45, (0, -.3, 1.4), io), (d, (0, -1.3, 1.4), io)]))

def S07(d):
    reset(d, world=(.03, .03, .032)); kset(); F = wheel((.05, .30, 0), 0, wet=1, arms=[(-.3, -.3, .7), (.3, -.3, .7)]); TF = .92; cm = empty(); instcam(cm, (0, 0, 0), .52)
    CP = lambda t: path(t, [(0, (-.16, -.62, 1.18)), (.45, (-.16, -.72, 1.36), io), (TF + .1, (-.16, -.72, 1.36)), (1.6, (-.42, -.55, .95), io)])
    anim(cm, "location", CP); cm.rotation_euler = (.0, 0, pi - .28); [arm_anim(F, i, lambda t, sx=sx: tuple(Vector(CP(t)) - Vector((.05, .30, 0)) + Vector((sx * .17, .02, -.04))), JK()) for i, sx in enumerate((-1, 1))]; eyes(F, lambda t: path(t, [(0, .35), (.5, .35), (.8, .9, io), (TF + .03, 1.), (TF + .10, .08, io), (1.5, .08), (1.8, 1.1, io)])); brows(F, lambda t: (.02, -.05)); anim(F["head"], "rotation_euler", lambda t: (.02, 0, path(t, [(0, .12), (1.3, .12), (1.7, 0., io)])))
    l = point((-.1, -1.0, 1.6), 0, (.85, .92, 1), .12); lit(l, lambda t: 900 * seg(t, TF - .02, TF + .02) * (1 - seg(t, TF + .06, TF + .28)))
    P = polaroid(None, (0, 0, 0), 1, dev=lambda t: 1 - io(seg(t, 1.75, 2.45))); anim(P, "location", lambda t: path(t, [(1.12, (-.40, -.78, .95)), (1.38, (-.38, -.95, 1.12), io), (1.85, (.0, -1.75, 1.42), io), (d, (.0, -1.78, 1.42))])); anim(P, "rotation_euler", lambda t: (-.03, .10 * math.exp(-3 * max(0, t - 1.8)) * math.sin(12 * t), path(t, [(1.12, pi), (1.85, 2 * pi, io)]))); anim(P, "scale", lambda t: (path(t, [(1.10, .0001), (1.2, .30), (1.4, .34), (1.85, .78, io)]),) * 3)
    camera(lambda t: path(t, [(0, (.45, -2.9, 1.55)), (1.2, (.15, -2.85, 1.50), lambda x: x), (1.9, (0, -3.05, 1.42), io), (d, (0, -2.82, 1.42), lambda x: x)]), lambda t: path(t, [(0, (0, 0, 1.30)), (1.2, (0, 0, 1.30)), (1.9, (0, -1.7, 1.33), io)]), 28, 2.8, focus=lambda t: path(t, [(0, (0, 0, 1.35)), (1.3, (0, 0, 1.35)), (1.8, (0, -1.8, 1.4), io)]))

def S08(d):
    reset(d, world=(.02, .016, .006)); plane(30, 30, (0, 0, 0), mat("sfl", (.16, .10, .03), .3, var=.3, vscale=2, coat=.4)); rm, ry = mat("ray1", (.80, .48, .05), .9, emit=.35), mat("ray2", (.95, .70, .16), .9, emit=.5); hub = empty((0, 2.4, 1.6))
    for i in range(20): a0, a1 = 2 * pi * i / 20, 2 * pi * (i + 1) / 20; mesh("ray", [(0, 0, 0), (9 * math.cos(a0), 0, 9 * math.sin(a0)), (9 * math.cos(a1), 0, 9 * math.sin(a1))], [(0, 1, 2)], (rm, ry)[i % 2], parent=hub)
    anim(hub, "rotation_euler", lambda t: (0, .28 * t, 0)); F = wheel((0, 0, 0), 0, wet=1, arms=[(-.34, -.2, .62), (.34, -.2, .62)]); up = lambda t: back(seg(t, .02, .32)); arm_anim(F, 1, lambda t: vl((.34, -.2, .62), (.40, -.18, 1.50), up(t)), JK()); arm_anim(F, 0, lambda t: vl((-.34, -.2, .62), (-.36, -.10, .70), up(t)), JK()); P = polaroid(F["root"], (0, 0, 0), .52); anim(P, "location", lambda t: add(vl((.34, -.2, .62), (.40, -.18, 1.50), up(t)), (.02, -.03, .30))); anim(P, "rotation_euler", lambda t: (0, .10 * math.sin(7 * t), 0)); eyes(F, lambda t: 1.15 * blink(t, (.75,))); brows(F, lambda t: (.045 * up(t), .2)); anim(F["head"], "rotation_euler", lambda t: (-.08, .06 * math.sin(7 * t), -.12)); anim(F["root"], "location", lambda t: (0, 0, .10 * math.sin(pi * seg(t, 1.30, 1.62))))
    R = random.Random(8)
    for i in range(46): o = box((.07, .004, .045), (0, 0, 0), (YEL(), WHITE(), RED(), JK())[i % 4], 0); x, y, z, s = R.uniform(-1.5, 1.5), R.uniform(-1.0, .9), R.uniform(1.6, 3.8), R.uniform(3, 8); anim(o, "location", lambda t, x=x, y=y, z=z, s=s: (x + .1 * math.sin(s * t), y, z - 1.05 * t)); anim(o, "rotation_euler", lambda t, s=s: (s * t, s * .7 * t, s))
    area((-2.4, -4, 3.4), (0, 0, 1.2), 230, WARM, 1.4); area((2.6, -3, 1.8), (0, 0, 1.2), 90, COOL, 1.6); area((0, 1.8, 3.4), (0, 0, 1.4), 120, AMBER, 1.5)
    camera(lambda t: path(t, [(0, (-.25, -3.7, 1.15)), (.5, (.05, -3.2, 1.18), out3), (d, (.12, -2.9, 1.22), lambda x: x)]), lambda t: (.08, 0, 1.28), 28, 3.2, focus=lambda t: (0, -.2, 1.35))

def bankfront(x, y, m, name="BANK"):
    r = empty((x, y, 0)); lt = mat("cream", (.72, .65, .52), .6); box((3.6, 2, 3.6), (0, 1, 1.8), m, .02, parent=r); box((3.9, 2.3, .22), (0, 1, 3.7), lt, .03, parent=r); box((3.7, .10, .75), (0, -.05, 3.05), mat("sgn", (.03, .10, .16), .6), .02, parent=r); text(name, .62, .04, (0, -.12, 3.05), m=GOLD(), parent=r, bev=.006); [cyl(.13, 2.45, (q, -.28, 1.36), lt, parent=r, b=.1) for q in (-1.45, -.70, .70, 1.45)]; box((1.0, .06, 2.0), (0, -.02, 1.1), mat("bdoor", (.05, .035, .025), .3, coat=.5), .02, parent=r); boxes([((.04, .10, 1.9), (0, -.03, 1.1))], BRASS(), r); [box((.62, .05, 1.25), (q, -.02, 1.35), mat("pglass", (.05, .075, .11), .1), .01, parent=r) for q in (-1.08, 1.08)]; [box((3.6 - .0 * i, .9 - .3 * i, .07), (0, -.35, .035 + .07 * i), lt, .01, parent=r) for i in range(2)]; return r
def S09(d):
    X = lambda t: path(t, [(0, -3.6), (.45, -2.9, io), (1.85, 2.0, lambda x: x), (2.45, 2.55, out3)])
    reset(d, world2=DAY, strength=1.0); plane(400, 400, (0, 0, -.02), hazy("ground", (.26, .25, .24), (.86, .80, .70), 18, 60)); boxes([((.012, 3.6, .003), (-14 + i * .8, -1.0, 0)) for i in range(36)] + [((30, .012, .003), (0, -2.8 + .9 * i, 0)) for i in range(5)], mat("joint", (.12, .11, .10), .9)); box((60, 5, .02), (0, -5.6, -.008), mat("road", (.07, .07, .075), .9), 0); box((60, .2, .10), (0, -3.0, .03), mat("kerb", (.45, .43, .40), .8), .02)
    bankfront(-2.9, 1.2, mat("bk1", (.42, .17, .10), .85, var=.2, vscale=3, bump=.3, bscale=14)); bankfront(2.9, 1.2, mat("bk2", (.36, .37, .36), .85, var=.2, vscale=3, bump=.3, bscale=14)); T = [building(2.0, 1.6, h, 'ny', i) for i, h in enumerate((5.2, 6.4, 4.6))]; [put(T[i % 3], (-10.5 + 2.1 * i, 5.6 + (i % 2) * .8, 0)) for i in range(11)]; [tree((x, -2.2, 0), 1.2) for x in (-5.6, 5.8)]; [cctv((x, .95, 2.55), lambda t: (X(t), -.9, 1.3), 1.1, (0, .28, .2)) for x in (-1.5, 1.5)]
    F = wheel(wet=1, arms=[(-.30, -.16, .60), (.32, -.16, .60)]); r = F["root"]; mv = lambda t: 1 - seg(t, 2.1, 2.45); anim(r, "location", lambda t: (X(t), -.95, .07 * walk(t, 11) * mv(t))); anim(r, "rotation_euler", lambda t: (0, .07 * math.sin(11 * t) * mv(t), path(t, [(0, 0.), (.35, pi / 2 - .25, io), (1.95, pi / 2 - .25), (2.45, 0., io)]))); arm_anim(F, 0, lambda t: (-.32, -.05 - .20 * math.sin(11 * t) * mv(t), .62), JK()); [sack((.38, .02, .0), .85, r, 1)]; q = sack((-.38, .02, .0), .85, r, 2); show(q, lambda t: back(seg(t, 1.75, 2.0))); grin(F, (.6, 2.9)); brows(F, lambda t: (.02 + .03 * io(seg(t, 2.65, 2.85)), .15)); anim(F["head"], "rotation_euler", lambda t: (0, 0, path(t, [(.5, 0.), (.8, -.9, io), (1.8, -.9), (2.3, 0., io)])))
    sun((.45, .72, -.55), 3.6, (1, .90, .74), 2); area((3.6, -5.5, 3), (2.5, -1, 1.2), 160, WARM, 2)
    camera(lambda t: path(t, [(0, (-3.1, -6.0, 1.5)), (1.9, (1.6, -5.9, 1.55), io), (2.6, (2.5, -5.0, 1.55), io), (d, (2.55, -3.2, 1.45), io)]), lambda t: path(t, [(0, (-2.7, 0, 1.62)), (1.9, (2.0, 0, 1.58), io), (2.6, (2.55, -.9, 1.45), io), (d, (2.55, -.95, 1.28), io)]), 27, 4, focus=lambda t: (X(t), -1.1, 1.3))

def CAM(d):          # the view from the bank's security camera, used on screens and prints
    reset(d, world=(.05, .05, .055)); bank(); F = wheel((0, .6, 0), .12, wet=1, arms=[(-.34, -.2, .62), (.34, -.2, .62)]); sack((.42, .4, .0), .9, None, 1); brows(F, lambda t: (.03, .15)); F["head"].rotation_euler = (-.30, .06, -.10); area((-.8, -2.2, 2.6), (0, .6, 1.4), 90, (1, 1, 1), 1); bpy.context.scene.render.resolution_y = 1080
    camera(lambda t: (.20, -.78, 1.98), lambda t: (.02, .6, 1.17), 30, None)
def screen(w, parent, loc, i=0):
    r = empty(loc, parent); box((w * 1.16, .5 * w, w * 1.10), (0, .26 * w, 0), mat("mon", (.09, .095, .10), .5), .04, parent=r); box((w * 1.04, .03, w * .98), (0, -.0, 0), BLACK(), .02, parent=r)
    if "cctvs" not in S.mats: S.mats["cctvs"] = img_mat("cctvs", CCTV, emit=1.0, rough=.2)
    plane(w * .94, w * .88, (0, -.018, 0), S.mats["cctvs"], (pi / 2, 0, 0), r, uv=True); ball(.018 * w, (w * .50, -.03, -w * .47), mat("led", (1, .03, .02), .3, emit=26), r, n=10); return r
def S10(d):
    reset(d, world=(.006, .008, .014)); box((20, .2, 14), (0, 1.2, 2), mat("dkw", (.03, .035, .045), .8), 0); W = []
    for j in range(5):
        for i in range(3): r = screen(1.0, None, ((i - 1) * 1.24, 0, (j - 2) * 1.18 + 1.6), i); t0 = .02 + .10 * (abs(i - 1) + abs(j - 2)); show(r, lambda t, t0=t0: 1); r.rotation_euler = (0, 0, -.10 * (i - 1))
    area((0, -4, 4), (0, 0, 1.6), 60, COOL, 3); point((0, -.9, 1.6), 20, (.75, .85, 1), .4)
    camera(lambda t: path(t, [(0, (0, -1.02, 1.62)), (.35, (0, -1.15, 1.62), lambda x: x), (1.35, (.15, -5.2, 1.75), io), (d, (.2, -5.6, 1.8), lambda x: x)]), lambda t: (0, 0, 1.6), 28, 4, focus=lambda t: (0, 0, 1.6))

def S11(d):
    reset(d, world=(.010, .013, .024)); smallwall((.16, .18, .26)); box((2.4, .8, .62), (0, .9, .31), WOOD(), .03); tv = empty((0, .75, 1.32)); bd = mat("tvb", (.10, .075, .06), .4, coat=.3); box((1.75, .85, 1.35), (0, .25, 0), bd, .07, parent=tv); box((1.42, .04, 1.12), (-.08, -.18, .02), BLACK(), .06, parent=tv); [cyl(.045, .05, (.76, -.19, z), STEEL(), (pi / 2, 0, 0), tv) for z in (.35, .18)]; boxes([((.10, .02, .02), (.76, -.18, -.05 - .06 * i)) for i in range(7)], BLACK(), tv); [tube([(0, .2, .67), (s * .25, .2, 1.05), (s * .55, .2, 1.45)], .012, STEEL(), tv) for s in (-1, 1)]
    sc = empty((-.08, -.205, .02), tv); plane(1.30, 1.0, (0, 0, 0), mat("nbg", (.03, .10, .32), .3, emit=1.4), (pi / 2, 0, 0), sc); ph = empty((.26, -.008, .10), sc); S.mats["cctvn"] = img_mat("cctvn", CCTV, emit=1.2, rough=.3); plane(.62, .62, (0, 0, 0), S.mats["cctvn"], (pi / 2, 0, 0), ph, uv=True); show(ph, lambda t: back(seg(t, .88, 1.15), 1.6)); box((1.30, .006, .20), (0, -.010, -.36), mat("nred", (.75, .02, .015), .4, emit=1.2), 0, parent=sc); text("11:00 NEWS", .17, .001, (0, -.016, -.36), m=mat("nw", (1, .98, .92), .5, emit=1.6), parent=sc, bev=0)
    hd = empty((-.36, -.008, .02), sc); cm = mat("anch", (.55, .30, .16), .5, emit=.6); ball(.10, (0, 0, .16), cm, hd, (1, .06, 1.2)); ball(.21, (0, .001, -.12), mat("ancs", (.10, .02, .04), .6, emit=.7), hd, (1, .03, .85)); ball(.105, (0, .003, .21), mat("anch2", (.08, .04, .02), .6, emit=.4), hd, (1.05, .05, .95)); anim(hd, "rotation_euler", lambda t: (0, .05 * math.sin(9 * t), 0)); l = area((0, .30, 1.35), (0, -3, .8), 60, (.55, .70, 1), 1.0); lit(l, lambda t: 62 + 16 * math.sin(23 * t) + 10 * math.sin(41 * t))
    pn = empty((1.02, .55, .64)); pc = mat("phone", (.62, .03, .02), .25, coat=.8); box((.30, .34, .10), (0, 0, .05), pc, .03, parent=pn); cyl(.09, .02, (0, -.03, .105), WHITE(), parent=pn); hs = empty((0, .05, .17), pn); tube([(-.19, 0, -.03), (-.12, 0, .05), (.12, 0, .05), (.19, 0, -.03)], .032, pc, hs); [ball(.055, (s * .19, 0, -.03), pc, hs, (1, 1, .7)) for s in (-1, 1)]; rg = lambda t: seg(t, 2.15, 2.2); anim(hs, "location", lambda t: (0, .05, .17 + .06 * abs(math.sin(31 * t)) * rg(t))); anim(pn, "rotation_euler", lambda t: (0, .06 * math.sin(47 * t) * rg(t), 0)); point((.9, -.6, 1.1), 7, (1, .5, .3), .1)
    A = figure((-.72, -1.85, 0), pi - .2, "fedora", mat("v1", (.09, .06, .10), .8), hatm=mat("v1h", (.05, .04, .06), .8), scale=.9); anim(A["root"], "location", lambda t: (-.72, -1.85, .10 * math.sin(pi * seg(t, 1.45, 1.70)))); arm_anim(A, 0, lambda t: vl((-.33, -.16, .56), (-.36, -.52, 1.30), back(seg(t, 1.5, 1.75))), mat("v1")); area((-3, -2.5, 3), (0, 0, 1), 150, AMBER, 1.2); area((2.5, -4.5, 3.0), (0, 0, 1.2), 90, COOL, 2)
    camera(lambda t: path(t, [(0, (.5, -3.9, 1.50)), (1.6, (.25, -3.5, 1.48), lambda x: x), (d, (.20, -2.35, 1.40), io)]), lambda t: path(t, [(0, (-.05, .5, 1.22)), (1.6, (0, .5, 1.22)), (d, (.12, .5, 1.12), io)]), 28, 3.2, focus=lambda t: (0, .5, 1.3))
def smallwall(col): plane(20, 20, (0, 0, 0), mat("rfl", (.20, .10, .045), .5, var=.4, vscale=1.4)); boxes([((.012, 14, .003), (-5 + i * .30, 0, .0015)) for i in range(34)], mat("gapm", (.05, .022, .01), .8)); box((14, .2, 8), (0, 2.6, 4), mat("rw", col, .9, var=.12, vscale=1), 0); boxes([((.05, .012, 7), (-6 + i * .5, 2.495, 3.6)) for i in range(25)], mat("rws", tuple(c * 1.4 for c in col), .9)); box((14, .06, .2), (0, 2.48, .10), WHITE(), .01)

def S12(d):
    reset(d, world2=[(0, (.10, .12, .24)), (.2, (.03, .05, .13)), (1, (.008, .012, .04))], strength=.8); plane(200, 200, (0, 0, 0), mat("grass", (.045, .075, .05), .95, var=.4, vscale=2)); box((3.2, 9, .02), (0, -4.6, .01), mat("path", (.20, .19, .18), .8, var=.3), 0); sd = mat("siding", (.42, .45, .46), .8); box((7.5, 3, 3.4), (0, 2.6, 1.7), sd, 0); boxes([((7.52, .03, .02), (0, 1.09, .2 + .18 * i)) for i in range(18)], mat("sdl", (.22, .24, .26), .9)); mesh("roof", [(-4.1, .7, 3.4), (4.1, .7, 3.4), (4.1, 4.4, 3.4), (-4.1, 4.4, 3.4), (-4.1, 2.6, 5.2), (4.1, 2.6, 5.2)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (0, 4, 3)], mat("rooff", (.10, .06, .055), .9))
    box((2.4, 1.3, .22), (0, .5, .11), mat("porch", (.34, .33, .31), .8), .02); box((1.0, .06, 2.05), (0, 1.07, 1.25), mat("inlit", (1, .72, .36), .5, emit=1.6), 0); [box((.12, .14, 2.2), (s * .56, 1.05, 1.3), WHITE(), .01) for s in (-1, 1)]; box((1.24, .18, .12), (0, 1.05, 2.42), WHITE(), .01); [(box((1.1, .06, 1.0), (x, 1.06, 1.8), mat("wl", (1, .62, .26), .5, emit=1.2), 0), boxes([((.05, .1, 1.1), (x + q, 1.03, 1.8)) for q in (-.55, 0, .55)] + [((1.2, .1, .05), (x, 1.03, 1.8 + q)) for q in (-.5, 0, .5)], WHITE())) for x in (-2.3, 2.3)]
    F = wheel((0, .42, .22), 0, arms=[(-.3, -.2, .6), (.3, -.2, .6)], smile=-1); hu = lambda t: back(seg(t, 1.45, 1.75)); [arm_anim(F, i, lambda t, sx=sx: vl((sx * .30, -.2, .62), (sx * .50, -.14, 1.50), hu(t)), JK()) for i, sx in enumerate((-1, 1))]; eyes(F, lambda t: path(t, [(0, .9), (1.4, .9), (1.6, 1.45, back)]) * blink(t, (.5,))); brows(F, lambda t: (.05 * hu(t), .2)); anim(F["head"], "rotation_euler", lambda t: (0, 0, path(t, [(.2, -.5), (.7, .5, io), (1.3, 0., io)])))
    lm = lemon(None, (0, 0, 0), .20); anim(lm, "location", lambda t: (.34, .15, .82) if t < 1.55 else (.34 + .25 * (t - 1.55), .15 - .8 * (t - 1.55), max(.06, .82 - 4.5 * (t - 1.55) ** 2))); anim(lm, "rotation_euler", lambda t: (.5 + 6 * max(0, t - 1.55), .5, 0))
    for s in (-1, 1): c = police_car((s * 2.15, -2.35, 0), pi - s * .55, None, .95); anim(c, "location", lambda t, s=s: (s * lerp(5.5, 1.62, out3(seg(t, .0 + .12 * (s > 0), .85))), lerp(-3.6, -2.0, out3(seg(t, 0, .85))), 0))
    for s, t0 in ((-1, .8), (1, 1.0)): G = cop(arms=[(-.22, -.46, 1.10), (.22, -.46, 1.10)]); anim(G["root"], "location", lambda t, s=s, t0=t0: (s * path(t, [(t0, 1.9), (t0 + .6, .92, out3)]), path(t, [(t0, -2.0), (t0 + .6, -.75, out3)]), .06 * walk(t, 13) * (1 - seg(t, t0 + .45, t0 + .6)))); G["root"].rotation_euler = (0, 0, pi + s * .55)
    for s, col, ph in ((-1, (.05, .15, 1), 0), (1, (1, .04, .03), pi)): l = point((s * 1.9, -1.6, 1.7), 0, col, .25); lit(l, lambda t, ph=ph: 330 * max(0, math.sin(15 * t + ph)) * seg(t, .1, .4))
    sp = spot((.6, -7, 3.4), (0, .4, 1.3), 0, (1, .96, .88), 15, .4, .1); lit(sp, lambda t: 2300 * seg(t, 1.42, 1.5)); area((0, -7, 5), (0, 0, 1), 160, COOL, 4)
    camera(lambda t: add(path(t, [(0, (.5, -7.4, 1.5)), (1.4, (.2, -6.3, 1.5), lambda x: x), (d, (0, -4.3, 1.45), io)]), shake(t, 1.45, .02, .3)), lambda t: path(t, [(0, (0, .4, 1.7)), (1.4, (0, .4, 1.65)), (d, (0, .4, 1.42), io)]), 28, 4, focus=lambda t: (0, .2, 1.4))

def S13(d):
    reset(d, world=(.008, .010, .016)); plane(20, 20, (0, 0, 0), mat("sfl", (.13, .14, .14), .4, var=.4, vscale=2)); box((14, .2, 8), (0, 2.4, 4), mat("cw", (.16, .20, .19), .9, var=.2, vscale=1.2), 0); box((2.6, .06, 1.1), (0, 2.28, 1.95), BLACK(), .02); plane(2.45, .95, (0, 2.24, 1.95), mat("mirr", (.06, .09, .12), .05, coat=1), (pi / 2, 0, 0)); box((2.1, .85, .07), (0, -.55, .66), mat("tabm", (.20, .21, .22), .35, .5), .02); [cyl(.04, .64, (sx * .9, -.55 + sy * .3, .32), STEEL()) for sx in (-1, 1) for sy in (-1, 1)]
    F = wheel((0, .25, 0), 0, arms=[(-.3, -.42, .74), (.3, -.42, .74)], smile=-1); T1, T2 = 1.80, 2.85; D = figure((-1.02, .10, 0), .95, "fedora", mat("trench", (.24, .165, .085), .8, bump=.2, bscale=80), arms=[(-.28, -.24, .6), (.28, -.40, .8)], hatm=mat("fh", (.10, .06, .035), .7), stache=mat("st2", (.10, .06, .03), .8)); G = cop((1.05, .45, 0), -.8, arms=[(-.2, -.3, .85), (.2, -.3, .85)])
    arm_anim(D, 1, lambda t: path(t, [(0, (.26, -.30, .70)), (.35, (.30, -.62, .92), io), (1.0, (.30, -.62, .92)), (1.4, (.26, -.30, .70), io)]), mat("trench"))
    for i, (x, rz, t0) in enumerate(((-.42, .14, .35), (.02, -.06, .60), (.46, -.18, .85))): m = mug(None, (0, 0, 0), .42); m.rotation_mode = 'XYZ'; anim(m, "location", lambda t, x=x, t0=t0: path(t, [(t0, (-1.0, -.45, 1.15)), (t0 + .30, (x, -.62, .71), io)])); anim(m, "rotation_euler", lambda t, rz=rz, t0=t0: (path(t, [(t0, -.4), (t0 + .3, -pi / 2 + .55, io)]), 0, rz + 2 * (1 - seg(t, t0, t0 + .3)))); show(m, lambda t, t0=t0: seg(t, t0 - .05, t0 + .05))
    eyes(F, lambda t: path(t, [(0, 1.), (T1, 1.), (T1 + .15, 1.55, back), (T2, 1.55), (T2 + .1, 1.25)]) * blink(t, (.5, 2.4, 4.2))); look(F, lambda t: (0, path(t, [(.4, 0.), (.6, -.014, io), (T1, -.014), (T1 + .1, 0.)]))); brows(F, lambda t: path(t, [(T1, (0., 0.)), (T1 + .15, (.06, .15), back), (T2, (.06, .15)), (T2 + .15, (.045, .45), io)])); anim(F["head"], "rotation_euler", lambda t: (path(t, [(.4, 0.), (.6, .30, io), (T1, .30), (T1 + .15, -.10, back)]), 0, .10 * math.sin(9 * t) * seg(t, T2, T2 + .2)))
    mo = ball(.045, (0, -.176, -.095), mat("mouthd", (.09, .012, .012), .6), F["head"], (1, .4, 1.2)); show(mo, lambda t: (.8 + .35 * abs(math.sin(10.5 * t))) * seg(t, T1, T1 + .1) if t < T2 or t < 4.6 else .6); show(F["mouth"], lambda t: 1 - seg(t, T1, T1 + .05)); [arm_anim(F, i, lambda t, sx=sx: path(t, [(T2, (sx * .30, -.42, .74)), (T2 + .28, (sx * .60, -.34, 1.38), back), (3.6, (sx * .60, -.34, 1.38)), (3.8, (sx * .52, -.46, 1.52), io), (d, (sx * .60, -.34, 1.38))]), JK()) for i, sx in enumerate((-1, 1))]
    R = random.Random(12)
    for i in range(30):
        x, y = R.uniform(-1.35, 1.35), R.uniform(-1.5, .9); ti = 3.62 + R.uniform(0, .65); o = lemon(None, (0, 0, 0), .20); fl = .80 if abs(x) < 1.0 and -.95 < y < -.15 else .10; h0 = 3.6; tf = math.sqrt(2 * (h0 - fl) / 11); a = R.uniform(0, 6)
        def L(t, x=x, y=y, ti=ti, fl=fl, tf=tf, h0=h0): u = t - ti; return (x, y, 9) if u < 0 else (x, y, h0 - 5.5 * u * u) if u < tf else (x + .25 * (u - tf) * (1 if x > 0 else -1), y, fl + max(0, 1.3 * (u - tf) - 5.5 * (u - tf) ** 2))
        anim(o, "location", L); anim(o, "rotation_euler", lambda t, a=a: (a + 5 * t, a, 3 * t))
    lathe([(.10, .30), (.13, .28), (.46, .0), (.44, -.01), (.10, .26)], mat("shade", (.05, .10, .09), .3, coat=.6), 48, (0, -.2, 2.85)); tube([(0, -.2, 3.1), (0, -.2, 4), (0, -.2, 6)], .012, BLACK()); point((0, -.2, 2.78), 230, WARM, .1); area((-2.4, -3.6, 2.2), (0, 0, 1.2), 90, COOL, 1.4); area((1.6, -3.8, 1.6), (0, 0, 1.2), 60, WARM, 1)
    camera(lambda t: add(path(t, [(0, (.35, -3.9, 1.75)), (1.6, (.15, -3.5, 1.65), lambda x: x), (2.1, (0, -2.3, 1.45), io), (2.8, (0, -2.2, 1.45), lambda x: x), (3.5, (0, -3.6, 1.50), io), (d, (0, -3.9, 1.52), lambda x: x)]), shake(t, T2, .02, .4)), lambda t: path(t, [(0, (0, -.1, 1.08)), (1.6, (0, -.1, 1.08)), (2.1, (0, 0, 1.24), io), (2.8, (0, 0, 1.24)), (3.5, (0, 0, 1.18), io)]), 28, 3, focus=lambda t: (0, 0, 1.35))

def S14(d):
    reset(d, world=(.012, .013, .020)); plane(40, 20, (0, 0, 0), mat("desk", (.17, .070, .032), .55, var=.5, vscale=1.0, coat=.1)); box((40, .2, 12), (4, 3.6, 6), mat("wall", (.05, .10, .12), .85, var=.15, vscale=.6), 0); base = mat("plinth", (.05, .05, .055), .4, coat=.4); X = (0, 2.4, 4.8, 7.6)
    for x in X[1:3]: lathe([(.66, 0), (.66, .10), (.63, .13), (.001, .13)], base, 56, (x, 0, 0)); torus(.645, .012, (x, 0, .125), BRASS())
    P = polaroid(None, (X[0], 0, 1.02), 1.25); anim(P, "rotation_euler", lambda t: (-.06, .03 * math.sin(3 * t), .10 * math.sin(1.6 * t))); q = text("?", 1.0, .10, (0, 0, 0), m=RED(), bev=.015); anim(q, "location", lambda t: (X[0] + .05, -.30, 1.10 + .03 * math.sin(6 * t))); anim(q, "rotation_euler", lambda t: (pi / 2, 0, .25 * math.sin(3 * t))); show(q, lambda t: back(seg(t, 1.55, 1.80), 2.4))
    fb = empty((X[1], 0, .52)); fb.rotation_euler = (0, 0, -.35); box((.72, .42, .74), (0, 0, 0), mat("fbx", (.62, .50, .16), .5, coat=.3), .015, parent=fb); box((.725, .425, .20), (0, 0, .10), RED(), .015, parent=fb); text("FILM", .22, .004, (0, -.216, .10), m=WHITE(), parent=fb, bev=.001); text("INSTANT", .11, .003, (0, -.214, -.16), m=BLACK(), parent=fb, bev=.0005); drip = [ball(.05, (-.25 + .16 * i, -.22, -.30 - .03 * (i % 2)), mat("goo", (.10, .13, .05), .1, coat=1), fb, (1, .4, 1.4)) for i in range(4)]; anim(fb, "rotation_euler", lambda t: (0, .10 * math.sin(30 * (t - 4.1)) * math.exp(-5 * max(0, t - 4.1)) * (t > 4.1), -.35 + .1 * t))
    ic = instcam(None, (X[2], 0, .62), 1.5); anim(ic, "rotation_euler", lambda t: (0, .08 * math.sin(34 * (t - 5.1)) * math.exp(-5 * max(0, t - 5.1)) * (t > 5.1), .35 - .1 * (t - 5)));
    for i in range(7): o = torus(.05 + .012 * (i % 3), .018, (0, 0, 0), STEEL(), n=20, k=8); a = i * .9; anim(o, "location", lambda t, a=a: (X[2] + 1.0 * math.cos(a) * out3(seg(t, 5.1, 5.6)), -.35 * abs(math.sin(a * 2)) - .3, .8 + .9 * abs(math.sin(a)) * out3(seg(t, 5.1, 5.6)) - .9 * in3(seg(t, 5.45, 5.9)) * .8)); anim(o, "rotation_euler", lambda t, a=a: (5 * t, 3 * t + a, 0)); show(o, lambda t: seg(t, 5.08, 5.16))
    for x, t0, z in ((X[1], 4.42, 1.28), (X[2], 5.40, 1.42)): o = empty((x + .02, -.45, z)); [tube([(-.15 * s, 0, -.15), (.15 * s, 0, .15)], .045, RED(), o, smooth=False) for s in (-1, 1)]; show(o, lambda t, t0=t0: back(seg(t, t0, t0 + .2), 2.6))
    F = wheel((X[3], 0, 0), -.10, wet=1, arms=[(-.3, -.3, .7), (.3, -.3, .7)]); TF = 6.55; cp = (X[3] + .50, -.22, 1.52); c = instcam(None, cp, .50); c.rotation_euler = (0, 0, pi + .55); arm_anim(F, 1, lambda t: (.44, -.24, 1.45), JK()); eyes(F, lambda t: path(t, [(6.0, .10), (TF, .10), (6.85, .10), (7.1, .6, io)])); brows(F, lambda t: (.02, -.2)); anim(F["head"], "rotation_euler", lambda t: (0, .05 * math.sin(3 * t), -.25)); l = point((X[3] + .62, .20, 1.62), 0, (.85, .92, 1), .06); lit(l, lambda t: 420 * seg(t, TF - .02, TF + .02) * (1 - seg(t, TF + .08, TF + .35)))
    ar = tube([(X[3] + .62, .15, 1.62), (X[3] + .85, 1.3, 1.85), (X[3] + .95, 2.6, 2.1)], .028, mat("beam", (1, .85, .2), .4, emit=5)); c_ = ar.data; c_.bevel_factor_mapping_end = 'SPLINE'
    for f in range(-1, S.frames + 1): c_.bevel_factor_end = seg(f / FPS, 6.45, 6.8); c_.keyframe_insert("bevel_factor_end", frame=f)
    wb = empty((X[3] + .55, 3.0, 2.2)); box((4.2, .10, 3.6), (0, .05, -.2), mat("kwall", (.40, .44, .33), .85), 0, parent=wb); boxes([((.05, .012, 3.6), (-2 + i * .4, -.006, -.2)) for i in range(11)], mat("kws", (.27, .31, .22), .9), wb); anim(wb, 'location', lambda t: (X[3] + .55, 3.0, 2.2 if t > 5.72 else 30)); tg = torus(.42, .035, (.42, -.05, -.05), RED(), (pi / 2, 0, 0), wb); show(tg, lambda t: back(seg(t, 6.72, 6.95), 2))
    for x in X: spot((x - 1.0, -3.0, 4.0), (x, 0, .9), 640, WARM, 42, .6, .12); area((x + 1.6, -2.2, 1.6), (x, 0, .9), 40, COOL, 1.0)
    area((X[3], .8, 4.4), (X[3] + .4, 3, 2), 160, WARM, 1.5)
    cx = lambda t: path(t, [(0, X[0]), (2.95, X[0] + .1, lambda q: q), (3.75, X[1], io), (4.72, X[1] + .08, lambda q: q), (5.10, X[2], io), (5.75, X[2] + .05), (6.25, X[3] + .16, io), (d, X[3] + .20)])
    camera(lambda t: (cx(t) + .05, path(t, [(0, -3.6), (2.9, -3.0, lambda x: x), (3.75, -3.3, io), (5.75, -3.2), (6.25, -3.3, io), (d, -2.95, lambda x: x)]), path(t, [(0, 1.25), (5.75, 1.20), (6.25, 1.60, io)])), lambda t: (cx(t), 0, path(t, [(0, .95), (2.95, .95), (3.75, .74, io), (5.75, .84), (6.25, 1.32, io)])), 28, 3.8, focus=lambda t: (cx(t), -.15, 1))

def S15(d):
    reset(d, world=(.008, .010, .018)); plane(20, 20, (0, 0, 0), mat("sfl", (.13, .14, .15), .45, var=.4, vscale=2)); w = mat("cblk", (.23, .26, .28), .9, var=.2, vscale=1.4); box((12, .2, 8), (0, 2.4, 4), w, 0); boxes([((12, .02, .02), (0, 2.29, .4 * i)) for i in range(16)] + [((.02, .02, .4), ((i + (j % 2) * .5) * .9 - 5, 2.29, .4 * j + .2)) for i in range(12) for j in range(16)], mat("cjn", (.10, .115, .125), .95)); box((1.9, .75, .10), (.0, 1.75, .55), mat("bedm", (.30, .30, .28), .9), .03); box((.5, .5, .14), (-.62, 1.75, .66), WHITE(), .05)
    F = wheel((0, .55, 0), 0, arms=[(-.28, -.42, 1.02), (.28, -.42, 1.02)], coat=mat("orng", (.72, .20, .02), .8, bump=.2, bscale=80), smile=-1); eyes(F, lambda t: 1 * blink(t, (.2, 1.3))); brows(F, lambda t: (.02, .45)); anim(F["head"], "rotation_euler", lambda t: (.12 * io(seg(t, .7, 1.2)), .10 * io(seg(t, .7, 1.2)), 0)); b = STEEL(); gt = empty(); [cyl(.045, 4.4, (-2.1 + .42 * i, 0, 2.2), b, parent=gt) for i in range(11)]; [box((4.6, .10, .09), (0, 0, z), b, .01, parent=gt) for z in (.35, 2.55)]; T1 = .50; anim(gt, "location", lambda t: (lerp(4.6, .21, in3(seg(t, 0, T1))), 0, 0)); area((-2.2, -3.6, 3.4), (0, .5, 1.2), 210, COOL, 1.4); area((2.0, -3.2, 2.2), (0, .5, 1.2), 90, WARM, 1.2); spot((.4, 1.2, 5), (0, .6, 0), 260, COOL, 40, .5, .1)
    camera(lambda t: add(path(t, [(0, (.2, -3.3, 1.45)), (d, (0, -2.8, 1.42), out3)]), shake(t, T1, .05, .45)), lambda t: (0, .4, 1.42), 28, 3.4, focus=lambda t: (0, .3, 1.35))

def sci(loc, rz, hair, arms, st=False): f = figure(loc, rz, "beanie", mat("lab", (.80, .80, .78), .8, bump=.15, bscale=60), hatm=hair, band=hair, arms=arms, stache=st); hairdo(f, hair, -.5, 4); [torus(.052, .009, (s * .068, -.185, .045), BLACK(), (pi / 2, 0, 0), f["head"]) for s in (-1, 1)]; tube([(-.02, -.195, .05), (0, -.2, .055), (.02, -.195, .05)], .008, BLACK(), f["head"]); return f
def S17(d):
    reset(d, world=(.02, .02, .022)); smallwall((.30, .24, .16)); bb = empty((0, 2.2, 2.02)); box((3.5, .08, 2.75), (0, 0, 0), mat("board", (.025, .075, .055), .8, var=.3, vscale=1.5), .01, parent=bb); [box(s, c, WOOD(), .02, parent=bb) for s, c in (((3.7, .14, .10), (0, 0, 1.41)), ((3.7, .20, .10), (0, -.03, -1.41)), ((.10, .14, 2.9), (1.80, 0, 0)), ((.10, .14, 2.9), (-1.80, 0, 0)))]; ch, cy_, cr_ = mat("chalk", (.88, .88, .82), .95, emit=.25), mat("chalky", (1, .74, .12), .95, emit=.4), mat("chalkr", (.95, .22, .14), .95, emit=.35)
    def bar(x, h, m, lab, t0, num):
        e = empty((x, -.055, -.92), bb); o = box((.62, .02, h), (0, 0, h / 2), m, 0, parent=e); anim(e, "scale", lambda t: (1, 1, max(.001, back(seg(t, t0, t0 + .5), .8)))); a = text(num, .50, .003, (x, -.07, -.92 + h + .27), m=ch, parent=bb, bev=.0008); show(a, lambda t: back(seg(t, t0 + .35, t0 + .55))); b = text(lab, .235, .003, (x, -.06, -1.13), m=ch, parent=bb, bev=.0005); show(b, lambda t: seg(t, t0 - .1, t0 + .02))
    bar(-.66, .20, ch, "REAL SCORE", 3.45, "12"); bar(.66, 1.03, cy_, "THEIR GUESS", 4.12, "62"); tube([(-1.35, -.055, -.92), (1.35, -.055, -.92)], .012, ch, bb, smooth=False)
    ln = empty((0, -.055, 0), bb); lm = lemon(bb, (0, -.16, .10), .75, (0, .5, 0)); show(lm, lambda t: back(seg(t, 1.15, 1.45), 1.6) * (1 - io(seg(t, 3.05, 3.3)))); anim(lm, "rotation_euler", lambda t: (0, .5 + .10 * math.sin(4 * t), 0)); bl = empty((0, -.10, .95), bb); [tube([(.55 * math.cos(a), 0, .55 * math.sin(a) - .85), (.80 * math.cos(a), 0, .80 * math.sin(a) - .85)], .016, cy_, bl, smooth=False) for a in (i * pi / 6 for i in range(12))]; show(bl, lambda t: back(seg(t, 2.15, 2.4)) * (1 - seg(t, 3.0, 3.2)))
    A = sci((-1.24, .55, 0), .55, mat("h1", (.30, .27, .24), .9), [(-.30, -.2, .6), (.30, -.3, .8)]); B = sci((1.30, .55, 0), -.55, mat("h2", (.14, .07, .03), .9), [(-.3, -.3, .8), (.3, -.2, .6)]); arm_anim(A, 1, lambda t: path(t, [(.9, (.30, -.3, .8)), (1.2, (.34, -.40, 1.45), back), (2.9, (.34, -.40, 1.45)), (3.3, (.30, -.3, .8), io)]), mat("lab")); arm_anim(B, 0, lambda t: path(t, [(3.9, (-.3, -.3, .8)), (4.2, (-.34, -.30, 1.55), back)]), mat("lab")); [anim(f["head"], "rotation_euler", lambda t, s=s: (-.10 * seg(t, 1.0, 1.3), .06 * math.sin(3 * t + s), s * (.25 + .6 * io(seg(t, 1.0, 1.4))))) for f, s in ((A, -1), (B, 1))]
    area((-2.6, -3, 4), (0, 1.6, 1.8), 260, (1, .88, .70), 2.4); area((2.8, -3.4, 2.6), (0, .6, 1.2), 110, COOL, 1.8); area((0, .8, 4.4), (0, 2.3, 1.6), 90, WARM, 2.4)
    camera(lambda t: path(t, [(0, (.35, -4.2, 1.65)), (2.8, (.05, -3.6, 1.72), lambda x: x), (3.6, (0, -3.2, 1.85), io), (d, (0, -2.75, 1.86), lambda x: x)]), lambda t: path(t, [(0, (0, 1, 1.50)), (2.8, (0, 1, 1.55)), (3.6, (0, 1.8, 1.62), io)]), 28, 5, focus=lambda t: path(t, [(0, (0, .6, 1.4)), (1.1, (0, 1.6, 1.6), io), (d, (0, 2.1, 1.7))]))

def S18(d):
    reset(d, world=(.010, .011, .018)); plane(20, 20, (0, 0, 0), mat("desk", (.17, .070, .032), .5, var=.5, vscale=1.1, coat=.2)); P = polaroid(None, (0, 0, .02), 1.3); TL = .55; anim(P, "location", lambda t: (0, .12, lerp(2.6, .03, in3(seg(t, 0, TL))) + .10 * math.sin(pi * seg(t, TL, TL + .18)))); anim(P, "rotation_euler", lambda t: (-pi / 2 + .5 * (1 - seg(t, 0, TL)), 0, lerp(-2.4, .10, out3(seg(t, 0, TL + .1))))); half(None, (-.98, .62, .20), .46).rotation_euler = (-.55, .25, 0); lemon(None, (.98, .72, .20), .46, (pi / 2, .3, .5)); lemon(None, (.92, -.88, .17), .38, (pi / 2, 0, 2.0)); T1 = 2.42; R = random.Random(3); [ball(.05 * R.uniform(.5, 1.2), (R.uniform(-1.2, 1.2), R.uniform(-1.3, 1.3), .012), JUICE(), sc=(1, 1, .3), n=16) for i in range(16)]
    st = empty((0, 0, 0)); st.rotation_euler = (0, 0, .20); box((1.36, .40, .012), (0, 0, 0), RED(), .02, parent=st); box((1.28, .33, .016), (0, 0, .001), PAPER(), .012, parent=st); text("LAST MISTAKE", .27, .006, (0, 0, .012), (0, 0, 0), RED(), st, bev=.001); anim(st, "location", lambda t: (.02, -.42, lerp(2.2, .085, in3(seg(t, T1 - .16, T1))) if t > T1 - .16 else -5))
    spot((-1.6, -1.8, 3.8), (0, 0, 0), 420, WARM, 44, .6, .12); area((2.2, 1.6, 2.2), (0, 0, 0), 60, COOL, 1.2); area((0, 2.4, 1.6), (0, 0, 0), 30, AMBER, 1)
    camera(lambda t: add(path(t, [(0, (.25, -1.9, 3.1)), (TL, (.2, -1.8, 2.95), lambda x: x), (d, (0, -1.35, 2.45), io)]), shake(t, TL, .03, .3), shake(t, T1, .04, .35)), lambda t: (0, -.12, 0), 28, 3.6, focus=lambda t: (0, 0, .05))

def S16(d):
    def tail(p): tube([(0, 0, 0), (0, 0, -.12), (0, 0, -.22)], .012, RED(), p); lemon(p, (0, 0, -.52), .42); anim(p, "rotation_euler", lambda t: (0, .16 * math.exp(-.5 * t) * math.cos(4 * t), 0))
    endboard(d, "CASE 020", (("1995", .30), ("LEMON", .27), ("PHOTO", .27), ("24.5", .30)), os.path.join(HERE, "loop_frame.png"), tail)
