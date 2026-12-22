"""3D toolkit for the flagship Reels (Blender as a Python module, free). Miniature noir look.
Everything is modelled in code: no downloaded models, no photos, no real faces."""
import bpy, math, random, os
from mathutils import Vector, Matrix, Euler, Quaternion
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "Anton-Regular.ttf")
pi = math.pi

# ---------- easing ----------
def cl(x): return max(0.0, min(1.0, x))
def seg(t, a, b): return cl((t - a) / (b - a)) if b > a else float(t >= a)
def out3(x): return 1 - (1 - cl(x)) ** 3
def out5(x): return 1 - (1 - cl(x)) ** 5
def in3(x): return cl(x) ** 3
def io(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
def back(x, s=1.9): x = cl(x) - 1; return x * x * ((s + 1) * x + s) + 1
def bounce(x):
    x = cl(x)
    if x < 1 / 2.75: return 7.5625 * x * x
    if x < 2 / 2.75: x -= 1.5 / 2.75; return 7.5625 * x * x + .75
    if x < 2.5 / 2.75: x -= 2.25 / 2.75; return 7.5625 * x * x + .9375
    x -= 2.625 / 2.75; return 7.5625 * x * x + .984375
def lerp(a, b, k): return a + (b - a) * k
def vl(a, b, k): return tuple(lerp(p, q, k) for p, q in zip(a, b))
def path(t, keys):
    """keys [(time, value or tuple, ease)]: eased moves between keys"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a, *_), (t1, b, *e) in zip(keys, keys[1:]):
        if t <= t1:
            k = (e[0] if e else io)(seg(t, t0, t1))
            return vl(a, b, k) if isinstance(a, tuple) else lerp(a, b, k)
    return keys[-1][1]
def shake(t, t0, amp, dur=.45, f=31):
    if t < t0 or t > t0 + dur: return (0, 0, 0)
    k = amp * (1 - (t - t0) / dur) ** 2
    return (k * math.sin(f * (t - t0)), k * .4 * math.sin(f * 1.3 * (t - t0) + 1), k * math.cos(f * .9 * (t - t0)))
def add(*vs): return tuple(sum(c) for c in zip(*vs))

# ---------- scene ----------
class S:            # state of the shot being built
    dur = 1; frames = 30
def reset(dur, samples=16, world=(.010, .016, .032), strength=1.0, world2=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    s = bpy.context.scene; S.dur = dur; S.frames = max(1, round(dur * FPS)); S.mats = {}
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = samples
    c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.adaptive_min_samples = 6; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 6; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 30
    c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, 100
    s.render.fps = FPS; s.frame_start = 0; s.frame_end = S.frames - 1
    s.render.use_motion_blur = True; s.render.motion_blur_shutter = .45
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.compression = 15
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .4
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs[1].default_value = strength
    nt.links.new(bg.outputs[0], o.inputs[0])
    if world2:      # vertical sky gradient: list of (pos, colour), pos 0 horizon .. 1 zenith
        tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0])
        e = r.color_ramp.elements
        for i, (p, col) in enumerate(world2):
            x = e[i] if i < 2 else e.new(p); x.position = p; x.color = (*col, 1)
    else: bg.inputs[0].default_value = (*world, 1)
    return s

def link(o): bpy.context.scene.collection.objects.link(o); return o
def empty(loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new("e", None)); o.location = loc
    if parent: o.parent = parent
    return o

# ---------- materials ----------
def mat(name, col=(.5, .5, .5), rough=.5, metal=0, emit=0, bump=0, bscale=30, var=0, vscale=4, col2=None, coat=0, sss=0):
    if name in S.mats: return S.mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.1, .05, .03)
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit; m.cycles.emission_sampling = 'NONE'   # real lamps do the lighting
    tc = None
    if var or col2 or bump: tc = nt.nodes.new("ShaderNodeTexCoord")
    if var or col2:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = vscale; n.inputs["Detail"].default_value = 6; n.inputs["Roughness"].default_value = .65
        r = nt.nodes.new("ShaderNodeValToRGB"); c2 = col2 or tuple(c * (1 - var) for c in col)
        r.color_ramp.elements[0].position = .38; r.color_ramp.elements[1].position = .64
        r.color_ramp.elements[0].color = (*c2, 1); r.color_ramp.elements[1].color = (*col, 1)
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 4
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    S.mats[name] = m; return m
def img_mat(name, file, emit=0, rough=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(file); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit: nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
def hazy(name, base, haze, r0=16, r1=42):
    """ground that melts into the sky colour far away"""
    m = mat(name, base, .85, var=.3, vscale=.6); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; o = nt.nodes["Material Output"]
    g = nt.nodes.new("ShaderNodeNewGeometry"); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs["From Min"].default_value = r0; mr.inputs["From Max"].default_value = r1; e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*haze, 1); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(g.outputs["Position"], ln.inputs[0]); nt.links.new(ln.outputs["Value"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def IRON(): return mat("iron", (.20, .105, .055), .42, .55, bump=.25, bscale=25, col2=(.105, .05, .028), vscale=5)
def RUST(): return mat("rust", (.42, .13, .035), .8, .15, bump=.5, bscale=40, col2=(.13, .055, .03), vscale=6)
def BRASS(): return mat("brass", (.86, .55, .18), .22, 1, bump=.05, bscale=60)
def GOLD(): return mat("gold", (1, .66, .2), .2, 1)
def STEEL(): return mat("steel", (.42, .46, .5), .32, .9, bump=.08, bscale=50, var=.25, vscale=3)
def WOOD(): return mat("wood", (.20, .075, .03), .32, 0, coat=.35, bump=.12, bscale=14, col2=(.09, .03, .014), vscale=3)
def BLACK(): return mat("black", (.012, .012, .016), .42)
def COAT(): return mat("coat", (.022, .026, .040), .75, bump=.2, bscale=90)
def SKIN(): return mat("skin", (.80, .52, .36), .55, sss=.15)
def RED(): return mat("red", (.62, .018, .014), .5)
def PAPER(): return mat("paper", (.86, .78, .62), .8, var=.12, vscale=3)
def WHITE(): return mat("white", (.86, .84, .78), .7)
def LEATHER(): return mat("leather", (.26, .09, .035), .45, bump=.35, bscale=60, var=.4, vscale=5)
def GREEN(): return mat("noteg", (.10, .27, .13), .75)
def NOTE(): return mat("note", (.55, .66, .47), .75)
def GLOW(): return mat("glow", (1, .62, .24), .5, emit=9)

# ---------- meshes ----------
def mesh(name, v, f, m=None, smooth=False, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), mats=None, fm=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = rot
    for x in (mats or ([m] if m else [])): me.materials.append(x)
    if fm: me.polygons.foreach_set("material_index", fm)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if parent: o.parent = parent
    return o
CUBE_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def cube_v(sx, sy, sz, cx=0, cy=0, cz=0):
    x, y, z = sx / 2, sy / 2, sz / 2
    return [(cx + a * x, cy + b * y, cz + c * z) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def bevel(o, w, n=3):
    b = o.modifiers.new("b", 'BEVEL'); b.width = w; b.segments = n; b.limit_method = 'ANGLE'; b.harden_normals = False
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
def box(size, loc=(0, 0, 0), m=None, b=.02, rot=(0, 0, 0), parent=None):
    o = mesh("box", cube_v(*size), CUBE_F, m, loc=loc, rot=rot, parent=parent)
    return bevel(o, b) if b else o
def boxes(lst, m, parent=None, loc=(0, 0, 0)):
    v, f = [], []
    for (s, c) in lst:
        n = len(v); v += cube_v(*s, *c); f += [tuple(i + n for i in q) for q in CUBE_F]
    return mesh("boxes", v, f, m, parent=parent, loc=loc)
def lathe(prof, m=None, n=40, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, smooth=True, arc=2 * pi):
    v, f = [], []
    for r, z in prof:
        for k in range(n): a = arc * k / n; v.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for k in range(n): f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    if prof[0][0] > 1e-4: f.append(tuple(reversed(range(n))))
    if prof[-1][0] > 1e-4: f.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
    o = mesh("lathe", v, f, m, smooth, parent, loc, rot)
    if smooth:
        e = o.modifiers.new("es", 'EDGE_SPLIT'); e.split_angle = math.radians(38)
    return o
def cyl(r, h, loc=(0, 0, 0), m=None, rot=(0, 0, 0), parent=None, n=40, b=.12):
    e = min(r, h) * b
    return lathe([(r - e, -h / 2), (r - e * .3, -h / 2 + e * .3), (r, -h / 2 + e), (r, h / 2 - e), (r - e * .3, h / 2 - e * .3), (r - e, h / 2)], m, n, loc, rot, parent)
def ball(r, loc=(0, 0, 0), m=None, parent=None, sc=(1, 1, 1), n=28):
    o = lathe([(max(1e-5, r * math.sin(pi * i / 16)), -r * math.cos(pi * i / 16)) for i in range(17)], m, n, loc, parent=parent)
    o.modifiers.clear(); o.scale = sc; return o
def tube(pts, r, m=None, parent=None, cyclic=False, smooth=True, taper=None):
    c = bpy.data.curves.new("t", 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True; c.resolution_u = 8
    sp = c.splines.new('NURBS' if smooth else 'POLY'); sp.points.add(len(pts) - 1)
    for i, (p, q) in enumerate(zip(sp.points, pts)): p.co = (*q, 1); p.radius = taper[i] if taper else 1
    sp.use_cyclic_u = cyclic
    if smooth: sp.order_u = min(4, len(pts)); sp.use_endpoint_u = True
    o = link(bpy.data.objects.new("t", c))
    if m: c.materials.append(m)
    if parent: o.parent = parent
    return o
def torus(R, r, loc=(0, 0, 0), m=None, rot=(0, 0, 0), parent=None, sc=(1, 1, 1), n=48, k=14):
    v = [((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)) for a in (2 * pi * i / n for i in range(n)) for b in (2 * pi * j / k for j in range(k))]
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]
    o = mesh("torus", v, f, m, True, parent, loc, rot); o.scale = sc; return o
def text(s, size=1, ext=.08, loc=(0, 0, 0), rot=(pi / 2, 0, 0), m=None, parent=None, bev=.012, align='CENTER', valign='CENTER'):
    c = bpy.data.curves.new("tx", 'FONT'); c.body = s; c.size = size; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 2
    c.align_x = align; c.align_y = valign; c.font = bpy.data.fonts.load(FONT, check_existing=True)
    o = link(bpy.data.objects.new("tx", c)); o.location = loc; o.rotation_euler = rot
    if m: c.materials.append(m)
    if parent: o.parent = parent
    return o
def plane(sx, sy, loc=(0, 0, 0), m=None, rot=(0, 0, 0), parent=None, uv=False):
    o = mesh("pl", [(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)], [(0, 1, 2, 3)], m, parent=parent, loc=loc, rot=rot)
    if uv:
        u = o.data.uv_layers.new(name="uv")
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = c
    return o

# ---------- lights / camera ----------
def aim_q(frm, to, roll=0):
    d = Vector(to) - Vector(frm); q = d.to_track_quat('-Z', 'Y')
    return q @ Quaternion((0, 0, 1), roll)
def area(loc, to, energy, col=(1, 1, 1), size=2, sy=None, parent=None):
    l = bpy.data.lights.new("a", 'AREA'); l.energy = energy; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = link(bpy.data.objects.new("a", l)); o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = aim_q(loc, to)
    if parent: o.parent = parent
    return o
def spot(loc, to, energy, col=(1, 1, 1), ang=40, blend=.5, size=.15):
    l = bpy.data.lights.new("s", 'SPOT'); l.energy = energy; l.color = col; l.spot_size = math.radians(ang); l.spot_blend = blend; l.shadow_soft_size = size
    o = link(bpy.data.objects.new("s", l)); o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = aim_q(loc, to); return o
def point(loc, energy, col=(1, 1, 1), size=.1, parent=None):
    l = bpy.data.lights.new("p", 'POINT'); l.energy = energy; l.color = col; l.shadow_soft_size = size
    o = link(bpy.data.objects.new("p", l)); o.location = loc
    if parent: o.parent = parent
    return o
def sun(to, energy, col, ang=3):
    l = bpy.data.lights.new("sun", 'SUN'); l.energy = energy; l.color = col; l.angle = math.radians(ang)
    o = link(bpy.data.objects.new("sun", l)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = aim_q((0, 0, 0), to); return o
WARM, COOL, AMBER = (1, .72, .42), (.38, .58, 1), (1, .55, .2)

def anim(o, prop, fn, idx=-1):
    """bake fn(t) on every frame (so motion blur is right)"""
    for f in range(-1, S.frames + 1):
        v = fn(f / FPS)
        if idx >= 0:
            a = getattr(o, prop); a[idx] = v; o.keyframe_insert(prop, index=idx, frame=f)
        else:
            setattr(o, prop, v); o.keyframe_insert(prop, frame=f)
def show(o, fn):
    """fn(t) -> scale factor (0 hides)"""
    b = Vector(o.scale); anim(o, "scale", lambda t: tuple(max(1e-4, fn(t)) * c for c in b))
def lit(l, fn): 
    d = l.data
    for f in range(-1, S.frames + 1): d.energy = fn(f / FPS); d.keyframe_insert("energy", frame=f)
def camera(pos, tgt, lens=35, fstop=2.8, focus=None, roll=None):
    """pos(t), tgt(t): camera and target paths; focus(t) optional point to keep sharp"""
    c = bpy.data.cameras.new("c"); o = link(bpy.data.objects.new("c", c)); bpy.context.scene.camera = o; o.rotation_mode = 'QUATERNION'
    c.clip_end = 500; c.clip_start = .01; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36
    c.dof.use_dof = bool(fstop); c.dof.aperture_fstop = fstop or 8
    L = lens if callable(lens) else (lambda t: lens)
    prev = None
    for f in range(-1, S.frames + 1):
        t = f / FPS; p, q = pos(t), tgt(t); o.location = p; k = aim_q(p, q, roll(t) if roll else 0)
        if prev and prev.dot(k) < 0: k.negate()
        prev = k.copy(); o.rotation_quaternion = k; c.lens = L(t)
        fp = focus(t) if focus else q; c.dof.focus_distance = max(.02, (Vector(fp) - Vector(p)).length)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        c.keyframe_insert("lens", frame=f); c.dof.keyframe_insert("focus_distance", frame=f)
    return o

# ---------- models ----------
def tower(m=None, parent=None, loc=(0, 0, 0), h=10.0, thick=1.0):
    """Eiffel Tower lattice, h = total height (312 m)"""
    m = m or IRON(); k = h / 312.0; root = empty(loc, parent); v, f = [], []
    P = [(0, 62.5, 25), (28, 46.5, 21), (57, 34, 16.5), (85, 25.5, 13.5), (115, 19.3, 11), (138, 15.5, 11), (150, 13.8, 13.8), (200, 8.6, 8.6), (240, 6.2, 6.2), (276, 4.8, 4.8)]
    def pr(z):
        for (z0, o0, l0), (z1, o1, l1) in zip(P, P[1:]):
            if z <= z1: q = (z - z0) / (z1 - z0); return lerp(o0, o1, q), lerp(l0, l1, q)
        return P[-1][1:]
    def strut(a, b, w):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); s = d.cross(u); w *= thick / 2; n = len(v)
        for p in (a, b):
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v.append(tuple((p + u * x * w + s * y * w) * k))
        f.extend(tuple(i + n for i in q) for q in CUBE_F)
    def truss(lo, hi, wv, wb):      # 4 corners low, 4 corners high
        for i in range(4):
            j = (i + 1) % 4; strut(lo[i], hi[i], wv); strut(hi[i], hi[j], wb * 1.2); strut(lo[i], hi[j], wb); strut(lo[j], hi[i], wb)
    zs = [0, 9, 18, 27, 36, 46, 57, 66, 75, 84, 94, 104, 115, 126, 138]
    for z0, z1 in zip(zs, zs[1:]):
        (o0, l0), (o1, l1) = pr(z0), pr(z1)
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            c = lambda o, l, z: [(sx * o, sy * o, z), (sx * (o - l), sy * o, z), (sx * (o - l), sy * (o - l), z), (sx * o, sy * (o - l), z)]
            truss(c(o0, l0, z0), c(o1, l1, z1), 2.0, .85)
    zs = [138, 148, 158, 168, 178, 188, 198, 208, 218, 228, 238, 248, 258, 267, 276]
    for z0, z1 in zip(zs, zs[1:]):
        o0, o1 = pr(z0)[0], pr(z1)[0]; c = lambda o, z: [(o, o, z), (-o, o, z), (-o, -o, z), (o, -o, z)]
        truss(c(o0, z0), c(o1, z1), 1.7, .75)
    # arches under the first floor
    for side in range(4):
        R = Matrix.Rotation(side * pi / 2, 3, 'Z'); prev = None
        for i in range(25):
            a = pi * i / 24; x = -38.5 * math.cos(a); zz = 10 + 38 * math.sin(a); y = pr(max(0, zz))[0] - 1
            p = R @ Vector((x, y, zz)); q = R @ Vector((x * 1.09, pr(zz + 3)[0] - 1, 10 + 42 * math.sin(a)))
            if prev: strut(prev[0], p, 1.5); strut(prev[1], q, 1.5); strut(prev[0], q, .7); strut(p, q, .7)
            prev = (p, q)
    o = mesh("tower", v, f, m, parent=root)
    B = lambda w, hh, z: ((w * 2 * k, w * 2 * k, hh * k), (0, 0, z * k))
    L = [B(36.5, 3.2, 58), B(35, 5, 54), B(37.5, .8, 63), B(21.5, 2.6, 116.5), B(20, 4, 113), B(22, .6, 121), B(8, 2, 276), B(6.5, 6, 280), B(7.6, .8, 284)]
    for hw, z, zz in ((37.2, 60, 63), (21.7, 118, 121)):
        for i in range(17):
            u = -hw + 2 * hw * i / 16
            for a, b in ((u, hw), (u, -hw), (hw, u), (-hw, u)): L.append(((.5 * k, .5 * k, 4 * k), (a * k, b * k, (z + 1) * k)))
    boxes(L, m, root)
    lathe([(4.5 * k, 284 * k), (4.2 * k, 290 * k), (2.6 * k, 294 * k), (1 * k, 297 * k), (.6 * k, 312 * k)], m, 20, parent=root)
    st = mat("stone", (.42, .38, .32), .9, var=.3, vscale=8)
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)): box((29 * k, 29 * k, 5 * k), (sx * 50 * k, sy * 50 * k, 1 * k), st, .6 * k, parent=root)
    return root

HATS = {"top": [(.36, 0), (.37, .012), (.36, .03), (.22, .035), (.205, .06), (.20, .2), (.215, .36), (.21, .38), (.19, .385)],
        "bowler": [(.31, 0), (.325, .02), (.31, .045), (.225, .04), (.225, .10), (.205, .18), (.15, .235), (.07, .255), (.001, .26)],
        "fedora": [(.37, .0), (.38, .015), (.36, .035), (.235, .035), (.23, .10), (.215, .19), (.17, .235), (.09, .22), (.001, .20)]}
def figure(loc=(0, 0, 0), rz=0, hat="bowler", coat=None, scarf=None, stache=False, band=None, arms=None, hatm=None, parent=None, scale=1):
    """A chess-piece style character: no face. arms = [(hand xyz) left, right] in local space. Front is -Y."""
    r = empty(loc, parent); r.rotation_euler = (0, 0, rz); r.scale = (scale,) * 3; coat = coat or COAT(); r["h"] = 1
    lathe([(.30, .05), (.345, .06), (.35, .10), (.30, .40), (.262, .66), (.268, .86), (.262, .98), (.21, 1.07), (.10, 1.13), (.09, 1.20)], coat, 44, parent=r)
    for sx in (-1, 1): ball(.11, (sx * .13, -.13, .045), BLACK(), r, (.95, 1.45, .55))
    head = empty((0, 0, 1.33), r)
    ball(.195, (0, 0, 0), SKIN(), head, (1, 1, 1.12))
    if hat != 'top': ball(.05, (0, -.178, -.01), SKIN(), head)          # nose (the top-hat man stays faceless)
    mesh("shirt", [(-.075, -.262, 1.04), (.075, -.262, 1.04), (0, -.292, .80)], [(0, 2, 1)], WHITE(), parent=r)
    for i in range(3): ball(.017, (0, -.30 - .012 * i, .74 - .13 * i), BRASS(), r)
    if stache:
        for sx in (-1, 1): tube([(0, -.205, -.065), (sx * .06, -.215, -.085), (sx * .12, -.185, -.06), (sx * .145, -.165, -.025)], .024, stache if not isinstance(stache, bool) else BLACK(), head, taper=[1, 1.2, .7, .15])
    if scarf:
        torus(.125, .055, (0, 0, 1.115), scarf, parent=r, sc=(1.15, 1.1, .85)); box((.10, .035, .34), (.07, -.262, .94), scarf, .015, (-.10, .06, 0), r)
    h = empty((0, .0, .10), head); h.rotation_euler = (-.10, 0, 0)
    lathe(HATS[hat], hatm or BLACK(), 44, parent=h)
    torus(.21 if hat == "top" else .23, .016, (0, 0, .065), band or RED() if hat == "top" else band or BLACK(), parent=h, sc=(1, 1, 1.8))
    A = []
    for i, sx in enumerate((-1, 1)):
        hand = (arms or [(-.33, -.16, .56), (.33, -.16, .56)])[i]; sh = (sx * .235, 0, .98); el = ((sh[0] + hand[0]) / 2 + sx * .10, (sh[1] + hand[1]) / 2 + .03, (sh[2] + hand[2]) / 2 - .03)
        A.append((tube([sh, el, el, hand], .072, coat, r), ball(.068, hand, SKIN(), r)))
    r_ = dict(root=r, head=head, hat=h, arms=A); return r_
def arm_anim(fig, i, fn, coat=None):
    """replace arm i with one that moves: fn(t) -> hand position (local)"""
    t0, hand = fig["arms"][i]; bpy.data.objects.remove(t0); sx = -1 if i == 0 else 1; r = fig["root"]; sh = Vector((sx * .235, 0, .98)); coat = coat or COAT()
    up = lathe([(.074, 0), (.07, 1)], coat, 24, parent=r); lo = lathe([(.07, 0), (.066, 1)], coat, 24, parent=r); eb = ball(.072, (0, 0, 0), coat, r); sb = ball(.076, tuple(sh), coat, r)
    for o in (up, lo): o.rotation_mode = 'QUATERNION'
    def el(t):
        h = Vector(fn(t)); d = h - sh; L = .27; n = min(d.length / 2, L * .999); bend = math.sqrt(L * L - n * n); side = Vector((sx, .3, -.5)); side = (side - side.project(d)).normalized(); return sh + d / 2 + side * bend * .8
    def q(a, b): return (b - a).to_track_quat('Z', 'Y')
    up.location = sh; anim(up, "rotation_quaternion", lambda t: q(sh, el(t))); anim(up, "scale", lambda t: (1, 1, (el(t) - sh).length))
    anim(lo, "location", el); anim(lo, "rotation_quaternion", lambda t: q(el(t), Vector(fn(t)))); anim(lo, "scale", lambda t: (1, 1, (Vector(fn(t)) - el(t)).length))
    anim(eb, "location", el); anim(hand, "location", fn)

def key(parent=None, loc=(0, 0, 0), m=None, s=1.0):
    """Old brass key: long axis X, about 2.2 units long, centred"""
    m = m or BRASS(); r = empty(loc, parent); r.scale = (s,) * 3
    for a in (0, 2 * pi / 3, 4 * pi / 3): torus(.21, .062, (-.80 + .19 * math.cos(a + pi), .19 * math.sin(a + pi), 0), m, parent=r)
    rx = (0, pi / 2, 0)
    lathe([(.07, -.62), (.12, -.58), (.12, -.54), (.075, -.50), (.095, -.44), (.095, -.40), (.07, -.36), (.066, .88), (.05, .92), (.001, .925)], m, 32, rot=rx, parent=r)
    for x, w, h in ((.50, .10, .30), (.66, .10, .38), (.80, .09, .26)): box((w, h, .09), (x, -.03 - h / 2, 0), m, .012, parent=r)
    box((.34, .10, .075), (.66, -.10, 0), m, .012, parent=r); return r

_note = {}
def note_mesh(bend=.10, w=1.0):
    """an invented banknote (not a copy of any real one)"""
    kk = (round(bend, 2), w, id(S.mats))
    if kk in _note: return _note[kk]
    v, f, fm = [], [], []; nx, ny = 24, 10; W, H = w, w * .43
    for j in range(ny + 1):
        for i in range(nx + 1): x, y = i / nx - .5, j / ny - .5; v.append((x * W, y * H, bend * w * math.sin(x * 5.2 + y * .8)))
    for j in range(ny):
        for i in range(nx):
            f.append((j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i))
            edge = i in (1, nx - 2) and 1 <= j <= ny - 2 or j in (1, ny - 2) and 1 <= i <= nx - 2
            c = ((i - nx / 2 + .5) / 4.0) ** 2 + ((j - ny / 2 + .5) / 2.7) ** 2; sq = 3 <= i <= 5 and 3 <= j <= 6 or nx - 6 <= i <= nx - 4 and 3 <= j <= 6
            fm.append(1 if edge or .55 < c < 1.35 or c < .16 or sq else 0)
    me = bpy.data.meshes.new("note"); me.from_pydata(v, [], f); me.materials.append(NOTE()); me.materials.append(GREEN()); me.polygons.foreach_set("material_index", fm); me.polygons.foreach_set("use_smooth", [True] * len(f))
    _note[kk] = me; return me
def note(loc=(0, 0, 0), rot=(0, 0, 0), bend=.1, w=1.0, parent=None):
    o = link(bpy.data.objects.new("n", note_mesh(bend, w))); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o
def bundle(loc=(0, 0, 0), rz=0, w=1.0, parent=None):
    r = empty(loc, parent); r.rotation_euler = (0, 0, rz)
    box((w, w * .43, w * .16), (0, 0, w * .08), mat("noteside", (.50, .58, .43), .85, bump=.6, bscale=80), .006, parent=r)
    note((0, 0, w * .166), bend=0, w=w * .985, parent=r); box((w * .16, w * .438, w * .172), (0, 0, w * .083), PAPER(), .004, parent=r); return r
def rain(n, region, seed=1, w=.4, speed=1.2, t0=0, parent=None, up=False):
    """n banknotes tumbling down through region ((x0,x1),(y0,y1),(z0,z1))"""
    R = random.Random(seed); X, Y, Z = region
    for i in range(n):
        o = note(bend=R.choice((.06, .1, .14)), w=w * R.uniform(.85, 1.15), parent=parent)
        x, y, z = R.uniform(*X), R.uniform(*Y), R.uniform(*Z); a = [R.uniform(0, 6) for _ in range(3)]; s = [R.uniform(-2.6, 2.6) for _ in range(3)]; sp = speed * R.uniform(.75, 1.3); ph = R.uniform(0, 6); H = Z[1] - Z[0]
        d = 1 if up else -1
        def L(t, x=x, y=y, z=z, sp=sp, ph=ph): return (x + .25 * w * math.sin(2.2 * t + ph), y + .25 * w * math.cos(1.8 * t + ph), Z[0] + (z - Z[0] + d * sp * t) % H)
        # keyframes jump when a note wraps: keep the wrap outside the view by using a tall region
        anim(o, "location", L); anim(o, "rotation_euler", lambda t, a=a, s=s: tuple(p + q * t for p, q in zip(a, s)))

def building(w, d, h, style, seed):
    """style 'paris' or 'ny': one mesh with walls, lit and dark windows, roof"""
    R = random.Random(seed); v, f, fm = [], [], []
    def q(p, mi): n = len(v); v.extend(p); f.append((n, n + 1, n + 2, n + 3)); fm.append(mi)
    def bx(s, c, mi):
        n = len(v); v.extend(cube_v(*s, *c)); f.extend(tuple(i + n for i in x) for x in CUBE_F); fm.extend([mi] * 6)
    def facade(w, d, z0, z1, nx, ny, nz, lit):
        for side in range(4):
            W, D, n = ((w, d, nx), (d, w, ny))[side % 2]; M = Matrix.Rotation(side * pi / 2, 3, 'Z'); cw, ch = W / n, (z1 - z0) / nz
            for i in range(n):
                for j in range(nz):
                    x0, x1 = -W / 2 + cw * (i + .28), -W / 2 + cw * (i + .72); a, b = z0 + ch * (j + .22), z0 + ch * (j + .78); y = -D / 2 - .003
                    q([tuple(M @ Vector(p)) for p in ((x0, y, a), (x1, y, a), (x1, y, b), (x0, y, b))], 2 if R.random() < lit else 1)
    if style == 'paris':
        hb = h * .74; bx((w, d, hb), (0, 0, hb / 2), 0); bx((w * 1.04, d * 1.04, h * .03), (0, 0, hb), 0); facade(w, d, h * .04, hb, max(2, round(w / .11)), max(2, round(d / .11)), 4, .42)
        n = len(v); v.extend([(sx * w * a / 2, sy * d * a / 2, z) for z, a in ((hb + h * .015, 1), (h, .66)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); f.extend(tuple(i + n for i in x) for x in CUBE_F); fm.extend([3] * 6)
        for _ in range(3): bx((w * .09, d * .09, h * .22), (R.uniform(-.3, .3) * w, R.uniform(-.3, .3) * d, h * 1.02), 4)
    else:
        z = 0; ww, dd = w, d
        for fr in ((.55, 1), (.28, .76), (.17, .5)) if h > w * 1.6 else ((1, 1),):
            hh = h * fr[0]; ww, dd = w * fr[1], d * fr[1]; bx((ww, dd, hh), (0, 0, z + hh / 2), 0); bx((ww * 1.04, dd * 1.04, .03 * w), (0, 0, z + hh), 3)
            facade(ww, dd, z + hh * .03, z + hh * .97, max(2, round(ww / .13)), max(2, round(dd / .13)), max(2, round(hh / .17)), .36); z += hh
        if h > w * 2: bx((w * .05, w * .05, h * .16), (0, 0, z + h * .08), 3)
    wall = mat("paris", (.50, .41, .29), .85, var=.3, vscale=2) if style == 'paris' else mat("ny%d" % (seed % 3), ((.16, .09, .07), (.12, .12, .14), (.20, .15, .10))[seed % 3], .85, var=.35, vscale=2)
    me = bpy.data.meshes.new("bld"); me.from_pydata(v, [], f)
    for m in (wall, mat("wdark", (.02, .03, .05), .15), mat("wlit", (1, .60, .24), .5, emit=3.2), mat("slate", (.09, .11, .15), .55), mat("chim", (.35, .14, .07), .9)): me.materials.append(m)
    me.polygons.foreach_set("material_index", fm); return me
def put(me, loc, rz=0, s=1, parent=None):
    o = link(bpy.data.objects.new("i", me)); o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s,) * 3 if not isinstance(s, tuple) else s
    if parent: o.parent = parent
    return o
def tree(loc, s=1, parent=None):
    g = mat("leaf", (.05, .10, .035), .9, bump=.9, bscale=16, var=.4)
    if "treem" not in S.mats:
        a = ball(.5, (0, 0, .75), g); S.mats["treem"] = a.data; bpy.data.objects.remove(a)
    o = put(S.mats["treem"], add(loc, (0, 0, .75 * s)), random.random() * 6, s, parent); o.scale = (s, s, s * 1.15); return o
def puff(loc, t0, n=16, r=.35, m=None, seed=2):
    """stylised smoke burst"""
    R = random.Random(seed); m = m or mat("smoke", (.75, .72, .68), 1)
    for _ in range(n):
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.3, .8))).normalized(); s = R.uniform(.45, 1); o = ball(r * s, loc, m, n=20)
        anim(o, "location", lambda t, d=d, s=s: tuple(Vector(loc) + d * r * 3.0 * s * out3(seg(t, t0, t0 + .7)) + Vector((0, 0, .5 * r * seg(t, t0, t0 + 1.2)))))
        show(o, lambda t, s=s: 0 if t < t0 else back(seg(t, t0, t0 + .14)) * (1 - io(seg(t, t0 + .22 + .3 * s, t0 + .6 + .4 * s))))
def tag(txt, parent, w=1.5, h=.85, m=None, size=.62, ink=None):
    """price tag hanging from its hole at the origin; face looks to -Y"""
    r = empty((0, 0, 0), parent); m = m or PAPER(); c = .22 * h; t = .045
    pr = [(-w / 2, -h - .28), (w / 2, -h - .28), (w / 2, -c - .10), (w / 2 - c * 1.3, .12), (-w / 2 + c * 1.3, .12), (-w / 2, -c - .10)]; n = len(pr)
    v = [(x, y, z) for y in (-t / 2, t / 2) for x, z in pr]
    o = mesh("tag", v, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)], m, parent=r); bevel(o, .012, 2)
    torus(.055, .022, (0, -t / 2, 0), BRASS(), (pi / 2, 0, 0), r); torus(.055, .022, (0, t / 2, 0), BRASS(), (pi / 2, 0, 0), r)
    text(txt, size, .015, (0, -t / 2 - .012, -.28 - h * .40), m=ink or RED(), parent=r, bev=.004); text(txt, size, .015, (0, t / 2 + .012, -.28 - h * .40), (pi / 2, 0, pi), ink or RED(), r, bev=.004)
    return r
