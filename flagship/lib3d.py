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
def text(s, size=1, ext=.08, loc=(0, 0, 0), rot=(pi / 2, 0, 0), m=None, parent=None, bev=.012, align='CENTER', valign='CENTER', font=None):
    c = bpy.data.curves.new("tx", 'FONT'); c.body = s; c.size = size; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 2
    c.align_x = align; c.align_y = valign; c.font = bpy.data.fonts.load(font or FONT, check_existing=True)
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

# ================= added for case 018 =================
HATS["beanie"] = [(.208, -.07), (.222, -.06), (.222, .0), (.212, .08), (.16, .17), (.08, .205), (.001, .21)]
HATS["bobby"] = [(.30, -.02), (.31, -.005), (.29, .02), (.225, .03), (.222, .10), (.205, .22), (.16, .31), (.09, .365), (.03, .375), (.03, .41), (.001, .42)]
def robber(loc=(0, 0, 0), rz=0, arms=None, coat=None, mask=True, **k):
    f = figure(loc, rz, "beanie", coat, scarf=RED(), arms=arms, stache=False, **k); h = f["head"]
    for c in list(h.children):
        if c.type == 'MESH' and abs(c.location.y + .178) < .01 and c.location.x == 0: bpy.data.objects.remove(c)      # no nose
    if mask: lathe([(.150, -.175), (.185, -.12), (.206, -.05), (.208, -.02), (.200, -.018)], RED(), 40, parent=h)
    return f
def officer(loc=(0, 0, 0), rz=0, arms=None, **k): return figure(loc, rz, "bobby", mat("navy", (.018, .028, .075), .7, bump=.2, bscale=90), arms=arms, hatm=mat("navyh", (.012, .018, .05), .5), **k)
def sack(loc=(0, 0, 0), s=1.0, parent=None, seed=0):
    m = mat("canvas", (.44, .37, .26), .95, bump=.6, bscale=26, var=.25, vscale=4); r = empty(loc, parent); r.scale = (s,) * 3; r.rotation_euler = (0, 0, seed * 1.7)
    o = lathe([(.001, 0), (.20, .01), (.27, .07), (.285, .20), (.25, .36), (.15, .47), (.075, .52), (.07, .55), (.13, .62), (.12, .64), (.001, .60)], m, 30, parent=r); o.scale = (1, .82 + .1 * math.sin(seed), 1)
    torus(.078, .018, (0, 0, .535), RED(), parent=r); return r
def track(y0, y1, parent=None):
    r = empty((0, 0, 0), parent); st = mat("rail", (.30, .29, .28), .25, .95, var=.2)
    n = 5; v = [(x, y, z) for y in (y0, y1) for x, z in ((-1.25, 0), (-.85, .16), (.85, .16), (1.25, 0))]; mesh("ballast", v, [(i, i + 1, i + 5, i + 4) for i in range(3)], mat("ballast", (.11, .105, .10), .95, bump=1, bscale=9, var=.5, vscale=9), parent=r)
    boxes([((1.5, .16, .07), (0, y0 + .22 + i * .46, .185)) for i in range(int((y1 - y0) / .46))], mat("sleeper", (.075, .05, .035), .9, var=.4), r)
    for x in (-.46, .46): boxes([((.03, y1 - y0, .10), (x, (y0 + y1) / 2, .27)), ((.075, y1 - y0, .025), (x, (y0 + y1) / 2, .325))], st, r)
    return r
RT = .3375      # rail top
def bogie(parent, y, m, spin=None):
    for dy in (-.42, .42):
        for x in (-.46, .46):
            w = cyl(.21, .09, (x, y + dy, RT + .21), STEEL(), (0, pi / 2, 0), parent, 28); w.rotation_mode = 'ZYX'
            if spin: anim(w, "rotation_euler", lambda t: (0, pi / 2, spin(t) / .21))
    box((.10, 1.35, .16), (-.56, y, RT + .24), m, .03, parent=parent); box((.10, 1.35, .16), (.56, y, RT + .24), m, .03, parent=parent)
def loco(parent=None, loc=(0, 0, 0), spin=None, lamp=True):
    """1960s style green diesel, front at -Y, about 6 long, stands on the rails"""
    r = empty(loc, parent); g = mat("lgreen", (.018, .105, .055), .22, .1, coat=.7, var=.12, vscale=1); k = mat("lgrey", (.10, .105, .11), .5); rd = mat("lred", (.50, .02, .015), .4); cr = mat("lcream", (.72, .66, .50), .4); z = RT + .36
    box((1.12, 4.7, .98), (0, 3.45, z + .49), g, .10, parent=r); box((1.06, .85, .74), (0, .72, z + .37), g, .13, parent=r)                   # body and nose
    box((1.08, .34, .30), (0, 1.13, z + .82), g, .06, (-.30, 0, 0), r); n = lathe([(.60, 0), (.60, 4.5)], k, 40, (0, 1.25, z + .74), (-pi / 2, 0, 0), r); n.scale = (.93, .50, 1)
    for x in (-.26, .26): box((.44, .02, .24), (x, .985, z + .845), mat("glass", (.05, .07, .1), .05), .02, (-.30, 0, 0), r)
    boxes([((1.135, 4.6, .035), (0, 3.45, z + .40)), ((1.075, .87, .03), (0, .72, z + .40))], cr, r); box((1.10, .16, .20), (0, .30, z - .10), rd, .02, parent=r); box((.9, 4.6, .3), (0, 3.2, z - .13), k, .04, parent=r)
    for x in (-.36, .36): cyl(.05, .20, (x, .18, z - .08), STEEL(), (pi / 2, 0, 0), r); cyl(.12, .04, (x, .07, z - .08), STEEL(), (pi / 2, 0, 0), r)
    L = mat("hl2", (1, .86, .60), .3, emit=30)
    for x, zz in ((-.34, .22), (.34, .22), (0, .60)): cyl(.095, .06, (x, .285, z + zz), k, (pi / 2, 0, 0), r); cyl(.075, .03, (x, .25, z + zz), L if lamp else WHITE(), (pi / 2, 0, 0), r)
    for x in (-.28, .28): box((.30, .02, .16), (x * .0 + (x > 0) * .0, .285, z + .40), WHITE(), .01, parent=r) if x > 0 else None
    text("1M62", .15, .004, (0, .270, z + .40), m=BLACK(), parent=r, bev=.001)
    for i in range(5): box((.02, .5, .32), (-.565, 2.0 + i * .75, z + .68), k, .01, parent=r); box((.02, .5, .32), (.565, 2.0 + i * .75, z + .68), k, .01, parent=r)
    bogie(r, 1.35, k, spin); bogie(r, 5.0, k, spin); return r
def coach(parent=None, loc=(0, 0, 0), spin=None, door=None):
    """maroon mail coach, 5.4 long; door=+1 or -1: big open lit door on that side"""
    r = empty(loc, parent); g = mat("maroon", (.17, .012, .018), .25, .1, coat=.6, var=.12, vscale=1); k = mat("lgrey", (.10, .105, .11), .5); z = RT + .30; Lg = 5.4; o = mat("cinner", (.42, .30, .17), .7); H = 1.10
    for s in (-1, 1):
        if s == door: box((.05, 1.75, H), (s * .56, .88, z + H / 2), g, .02, parent=r); box((.05, 1.75, H), (s * .56, Lg - .88, z + H / 2), g, .02, parent=r); box((.05, 1.95, .14), (s * .56, Lg / 2, z + H - .07), g, .01, parent=r)
        else: box((.05, Lg, H), (s * .56, Lg / 2, z + H / 2), g, .02, parent=r)
        ys = (.55, 1.25, Lg - 1.25, Lg - .55); boxes([((.02, .34, .26), (s * .582, y, z + .74)) for y in ys], mat("wlit", (1, .60, .24), .5, emit=3.2), r)
        tx = text("MAIL", .30, .004, (s * .592, 1.0, z + .32), (pi / 2, 0, s * pi / 2), GOLD(), r, bev=.001)
        boxes([((.012, Lg, .03), (s * .588, Lg / 2, z + .52))], GOLD(), r) if s != door else None
    for y in (.03, Lg - .03): box((1.12, .05, H), (0, y, z + H / 2), g, .02, parent=r)
    box((1.12, Lg, .06), (0, Lg / 2, z), k, .01, parent=r); n = lathe([(.60, 0), (.60, Lg)], k, 40, (0, 0, z + H - .02), (-pi / 2, 0, 0), r); n.scale = (.95, .38, 1); box((.9, Lg - .4, .16), (0, Lg / 2, z - .1), k, .03, parent=r)
    if door: 
        plane(1.05, Lg, (0, Lg / 2, z + .04), o, parent=r); point((door * .1, Lg / 2, z + .95), 22, WARM, .1, r); R = random.Random(4); i = 0
        for y in (Lg / 2 - .62, Lg / 2, Lg / 2 + .62):
            for zz, xx in ((.03, -.22 * door), (.42, -.25 * door), (.03, .22 * door)): sack((xx, y + R.uniform(-.05, .05), z + zz), .80, r, i); i += 1
    bogie(r, .95, k, spin); bogie(r, Lg - .95, k, spin); return r
def truck(loc=(0, 0, 0), rz=0):
    r = empty(loc); r.rotation_euler = (0, 0, rz); g = mat("army", (.075, .085, .035), .7, var=.3, vscale=2); c = mat("tarp", (.12, .125, .07), .95, bump=.6, bscale=10, var=.3); box((1.2, .95, .95), (0, -1.05, .95), g, .10, parent=r); box((.8, .75, .55), (0, -1.75, .75), g, .10, parent=r); box((1.3, 2.5, .12), (0, .65, .62), g, .02, parent=r)
    for s in (-1, 1): box((.05, 2.5, .42), (s * .62, .65, .86), g, .01, parent=r); box((.9 * .55, .02, .30), (s * .27, -1.53, 1.15), mat("glass", (.05, .07, .1), .05), .01, parent=r)
    n = lathe([(.66, 0), (.66, 2.4), (.62, 2.4), (.62, 0)], c, 40, (0, -.55, 1.08), (-pi / 2, 0, 0), r); n.scale = (1, .95, 1)
    for s in (-1, 1):
        for y in (-1.6, .3, 1.35): cyl(.32, .20, (s * .58, y, .32), BLACK(), (0, pi / 2, 0), r); cyl(.15, .22, (s * .58, y, .32), g, (0, pi / 2, 0), r)
        cyl(.10, .05, (s * .30, -2.14, .80), mat("hl2", (1, .86, .60), .3, emit=30), (pi / 2, 0, 0), r)
    return r
def police_car(loc=(0, 0, 0), rz=0, parent=None, s=1.0):
    r = empty(loc, parent); r.rotation_euler = (0, 0, rz); r.scale = (s,) * 3; b = mat("pcar", (.02, .025, .035), .15, .2, coat=1); w = mat("pwhite", (.78, .78, .76), .25, coat=.8); gl = mat("glass", (.05, .07, .1), .05)
    box((1.0, 2.5, .42), (0, 0, .50), b, .12, parent=r); box((.90, 1.25, .42), (0, .18, .88), b, .14, parent=r); box((.78, 1.29, .24), (0, .18, .92), gl, .06, parent=r); box((.94, .84, .25), (0, .18, .92), gl, .05, parent=r); box((1.012, .95, .30), (0, .18, .50), w, .02, parent=r)
    for q in (-1, 1): text("POLICE", .20, .004, (q * .512, .18, .50), (pi / 2, 0, q * pi / 2), BLACK(), r, bev=.001)
    for q in (-1, 1):
        for y in (-.78, .80): cyl(.24, .16, (q * .46, y, .24), BLACK(), (0, pi / 2, 0), r); cyl(.13, .175, (q * .46, y, .24), STEEL(), (0, pi / 2, 0), r)
        cyl(.10, .05, (q * .34, -1.25, .55), mat("hl2", (1, .86, .60), .3, emit=30), (pi / 2, 0, 0), r); cyl(.05, .04, (q * .38, 1.25, .55), mat("tl", (1, .05, .02), .3, emit=6), (pi / 2, 0, 0), r)
    box((.95, .05, .10), (0, -1.28, .36), STEEL(), .02, parent=r); lathe([(.09, 0), (.09, .10), (.06, .15), (.001, .16)], mat("blu", (.08, .25, 1), .2, emit=14), 24, (0, .1, 1.09), parent=r); return r
def signal(parent=None, loc=(0, 0, 0), h=3.4):
    """two-lamp colour light signal facing -Y; returns root, (green lens, red lens)"""
    r = empty(loc, parent); k = mat("sigk", (.02, .02, .024), .45); cyl(.07, h, (0, .12, h / 2), mat("post", (.55, .55, .52), .6, var=.3), parent=r, b=.05); box((.56, .12, 1.12), (0, 0, h), k, .05, parent=r); out = []
    for i, (z, c) in enumerate(((h + .27, (.05, 1, .28)), (h - .27, (1, .035, .02)))):
        cyl(.19, .05, (0, -.075, z), k, (pi / 2, 0, 0), r); hood = lathe([(.185, 0), (.20, .30), (.19, .30), (.175, 0)], k, 40, (0, -.08, z), (pi / 2, 0, 0), r)
        m = bpy.data.materials.new("lens"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*[q * .35 for q in c], 1); b.inputs["Roughness"].default_value = .15; b.inputs["Emission Color"].default_value = (*c, 1); m.cycles.emission_sampling = 'NONE'
        l = lathe([(.155, 0), (.12, .035), (.001, .05)], m, 36, (0, -.095, z), (pi / 2, 0, 0), r); out.append((l, b.inputs["Emission Strength"], c, z))
    return r, out
def key_val(sock, fn):
    for f in range(-1, S.frames + 1): sock.default_value = fn(f / FPS); sock.keyframe_insert("default_value", frame=f)
def glove(parent=None, loc=(0, 0, 0)):
    r = empty(loc, parent); m = mat("glove", (.13, .055, .025), .5, bump=.35, bscale=50, var=.3); box((.30, .10, .30), (0, 0, 0), m, .05, parent=r)
    for i, (x, l) in enumerate(((-.115, .24), (-.04, .29), (.04, .28), (.115, .22))): tube([(x, 0, .10), (x * 1.08, -.01, .15 + l * .6), (x * 1.12, -.03, .15 + l)], .042, m, r)
    tube([(.12, 0, -.05), (.22, -.01, .02), (.25, -.03, .12)], .045, m, r); lathe([(.14, -.30), (.15, -.28), (.13, -.12), (.14, -.10)], m, 28, parent=r).scale = (1.05, .5, 1); return r
def fingerprint(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0, m=None, R=None, seed=1):
    """glowing ridge pattern, 1 wide and 1.35 high, flat in XZ facing -Y (or wrapped round a cylinder of radius R)"""
    r = empty(loc, parent); r.rotation_euler = rot; rn = random.Random(seed); m = m or mat("uv", (.03, .62, 1), .5, emit=3.6)
    def P(x, z):
        x, z = x * s, z * s; return (x, 0, z) if not R else (R * math.sin(x / R), R - R * math.cos(x / R), z)
    for i in range(9):
        a, b = .055 + .055 * i, .075 + .072 * i; cz = .06 - .012 * i; n = 40; br = [rn.uniform(0, 2 * pi) for _ in range(1 + i // 3)]; seg_ = []
        for k in range(n + 1):
            t = 2 * pi * k / n; w = 1 + .05 * math.sin(3 * t + i * .8); x, z = a * w * math.cos(t), cz + b * w * math.sin(t)
            if any(abs((t - q + pi) % (2 * pi) - pi) < .16 for q in br):
                if len(seg_) > 2: tube(seg_, .0125 * s, m, r, smooth=False)
                seg_ = []
            else: seg_.append(P(x, z))
        if len(seg_) > 2: tube(seg_, .0125 * s, m, r, smooth=False)
    return r
def die(loc=(0, 0, 0), parent=None, s=.16):
    r = empty(loc, parent); r.rotation_mode = 'XYZ'; box((s, s, s), (0, 0, 0), mat("dice", (.80, .77, .68), .25, coat=.6), s * .14, parent=r); q = s * .27; h = s * .5
    F = {1: [(0, 0)], 2: [(-q, -q), (q, q)], 3: [(-q, -q), (0, 0), (q, q)], 4: [(-q, -q), (q, q), (-q, q), (q, -q)], 5: [(-q, -q), (q, q), (-q, q), (q, -q), (0, 0)], 6: [(-q, -q), (q, q), (-q, q), (q, -q), (-q, 0), (q, 0)]}
    for n, f in ((6, lambda a, b: (a, b, h)), (1, lambda a, b: (a, b, -h)), (2, lambda a, b: (a, -h, b)), (5, lambda a, b: (a, h, b)), (3, lambda a, b: (h, a, b)), (4, lambda a, b: (-h, a, b))):
        for a, b in F[n]: ball(s * .085, f(a, b), RED(), r, n=12)
    return r
def game(parent=None, loc=(0, 0, 0), s=1.0, cash=True, seed=3):
    """an invented property game (not a copy of any real board): 2 x 2, top at z = .05"""
    r = empty(loc, parent); r.scale = (s,) * 3; R = random.Random(seed); box((2, 2, .05), (0, 0, .025), mat("bd", (.62, .55, .40), .55, var=.08, vscale=2), .012, parent=r); plane(1.42, 1.42, (0, 0, .0515), mat("bdc", (.035, .16, .15), .6, var=.15, vscale=2), parent=r)
    cols = [mat("b%d" % i, c, .5) for i, c in enumerate(((.55, .03, .02), (.85, .42, .04), (.05, .20, .50), (.09, .33, .12), (.42, .08, .34), (.80, .70, .15)))]; ln = []
    for side in range(4):
        M = Matrix.Rotation(side * pi / 2, 3, 'Z')
        for i in range(7):
            x = -.71 + .203 * (i + .5); p = M @ Vector((x, -.77, .0525)); d = (.17, .075) if side % 2 == 0 else (.075, .17); boxes([((d[0] * 1.13, d[1] * 3.7, .004) if side % 2 == 0 else (d[0] * 3.7, d[1] * 1.13, .004), tuple(M @ Vector((x, -.855, .0525))))], cols[(side * 3 + i * 5 + i // 2) % 6], r)
        for i in range(8): p = M @ Vector((-.71 + .203 * i, -.855, .0525)); ln.append((((.008, .29, .003) if side % 2 == 0 else (.29, .008, .003)), tuple(p)))
        p = M @ Vector((0, -.71, .0525)); ln.append((((2, .008, .003) if side % 2 == 0 else (.008, 2, .003)), tuple(p)))
    boxes(ln, BLACK(), r); text("?", .62, .006, (0, 0, .056), (0, 0, 0), GOLD(), r, bev=.002)
    for (cx, cy) in ((-.855, -.855), (.855, .855), (.855, -.855), (-.855, .855)): lathe([(.11, 0), (.11, .006), (.001, .006)], GOLD(), 30, (cx, cy, .05), parent=r)
    hs = mat("house", (.85, .84, .78), .3, coat=.5); ht = mat("hotel", (.02, .10, .32), .3, coat=.5)
    for x, y, m in ((-.60, -.77, hs), (-.52, -.77, hs), (.20, -.77, ht), (.77, -.40, hs), (.77, -.32, hs), (.77, .35, ht), (-.77, .30, hs), (-.77, .40, hs), (.42, .77, hs)): box((.062, .062, .05), (x, y, .077), m, .004, parent=r); mesh("rf", [(-.036, -.036, 0), (.036, -.036, 0), (.036, .036, 0), (-.036, .036, 0), (0, -.036, .035), (0, .036, .035)], [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5)], m, parent=r, loc=(x, y, .102))
    if cash:
        for i in range(26): a = R.uniform(0, 6.28); d = R.uniform(.05, .5); note((d * math.cos(a), d * math.sin(a), .058 + .004 * i), (0, 0, R.uniform(0, 6)), .03, .34, r)
        for x, y in ((-1.28, -.35), (-1.25, .1), (1.28, .3), (1.25, -.15), (.3, 1.25), (-.25, 1.27)): bundle((x, y, 0), R.uniform(-.4, .4) + (0 if abs(y) > 1 else pi / 2), .34, r); bundle((x + .02, y, .055), R.uniform(-.4, .4) + (0 if abs(y) > 1 else pi / 2), .34, r)
    return r
def token(kind, parent=None, loc=(0, 0, 0)):
    r = empty(loc, parent); b = BRASS() if kind != "pawn" else STEEL()
    if kind == "pawn": lathe([(.07, 0), (.075, .015), (.05, .04), (.03, .10), (.028, .14), (.045, .15), (.028, .16)], b, 28, parent=r); ball(.045, (0, 0, .19), b, r)
    else: box((.09, .20, .05), (0, 0, .065), b, .01, parent=r); cyl(.04, .13, (0, -.03, .11), b, (pi / 2, 0, 0), r); box((.09, .07, .10), (0, .065, .13), b, .008, parent=r); cyl(.014, .06, (0, -.075, .165), b, parent=r); [cyl(.028, .10, (0, y, .028), b, (0, pi / 2, 0), r) for y in (-.07, 0, .07)]
    return r
def ketchup(parent=None, loc=(0, 0, 0), s=1.0):
    r = empty(loc, parent); r.scale = (s,) * 3; g = mat("ketch", (.48, .012, .008), .10, coat=1, sss=.1); lathe([(.001, 0), (.15, 0), (.17, .02), (.172, .40), (.16, .48), (.10, .60), (.062, .70), (.058, .82), (.001, .82)], g, 48, parent=r); lathe([(.075, .80), (.078, .81), (.078, .92), (.07, .94), (.001, .94)], WHITE(), 40, parent=r); lathe([(.1735, .10), (.1745, .105), (.1745, .335), (.1735, .34)], mat("label", (.80, .74, .58), .6), 48, parent=r)
    for i, c in enumerate("KETCHUP"): a = (i - 3) * .235; text(c, .082, .0015, (.1765 * math.sin(a), -.1765 * math.cos(a), .27), (pi / 2, 0, a), RED(), r, bev=.0004)
    return r
def farmhouse(loc=(0, 0, 0), lit_=True, parent=None):
    """front faces -Y, about 5 wide, 3.4 high"""
    r = empty(loc, parent); w = mat("fwall", (.60, .56, .47), .9, var=.22, vscale=1.6, bump=.4, bscale=8); sl = mat("froof", (.075, .06, .055), .8, var=.4, vscale=4, bump=.7, bscale=7); fr = WHITE(); gl = mat("fw_on", (1, .60, .24), .5, emit=3.5) if lit_ else mat("fw_off", (.025, .035, .05), .08)
    box((4.6, 2.4, 2.1), (0, 0, 1.05), w, .02, parent=r); mesh("gable", [(-2.3, -1.2, 2.1), (-2.3, 1.2, 2.1), (-2.3, 0, 3.3), (2.3, -1.2, 2.1), (2.3, 1.2, 2.1), (2.3, 0, 3.3)], [(0, 2, 1), (3, 4, 5)], w, parent=r)
    for s in (-1, 1): box((4.9, 1.86, .09), (0, s * .72, 2.66), sl, .015, (s * -.785 * 1.0 if False else (-1 if s > 0 else 1) * .785, 0, 0), r)
    for x in (-1.7, 1.7): box((.42, .5, 1.1), (x, .1, 3.4), mat("fch", (.25, .10, .06), .9, var=.4), .02, parent=r); cyl(.09, .22, (x, .1, 4.05), mat("fch"), parent=r)
    for x, z in ((-1.5, .95), (1.5, .95), (-1.5, 1.75), (0, 1.75), (1.5, 1.75)): h = .62 if z < 1.5 else .46; plane(.66, h, (x, -1.206, z), gl, (pi / 2, 0, 0), r); boxes([((.76, .05, .05), (x, -1.21, z + h / 2)), ((.80, .09, .05), (x, -1.22, z - h / 2)), ((.05, .05, h), (x - .35, -1.21, z)), ((.05, .05, h), (x + .35, -1.21, z)), ((.03, .04, h), (x, -1.21, z)), ((.66, .04, .03), (x, -1.21, z))], fr, r)
    box((.72, .06, 1.25), (0, -1.21, .63), mat("fdoor", (.05, .12, .09), .4, coat=.4), .02, parent=r); boxes([((.08, .08, 1.35), (-.40, -1.21, .67)), ((.08, .08, 1.35), (.40, -1.21, .67)), ((.90, .08, .08), (0, -1.21, 1.33))], fr, r); ball(.03, (.26, -1.26, .62), BRASS(), r); return r
def endboard(d, case, cards, photo, extra=None):
    """corkboard finish that pushes into the photo of frame 0 (the loop)"""
    reset(d, world=(.02, .022, .03)); box((9, .2, 12), (0, .1, 0), mat("cork", (.42, .24, .11), .95, bump=.8, bscale=55, col2=(.24, .12, .05), vscale=38), 0)
    def pin(x, z, y=-.06): ball(.055, (x, y - .08, z), RED(), sc=(1, .8, 1)); cyl(.018, .12, (x, y - .02, z), STEEL(), (pi / 2, 0, 0))
    PZ, pw = .55, 1.30; ph = pw * 16 / 9; cd = empty((0, -.05, PZ)); box((pw + .20, .02, ph + .42), (0, 0, -.08), WHITE(), .008, parent=cd); im = img_mat("photo", photo, emit=1.0, rough=.35); plane(pw, ph, (0, -.013, 0), im, (pi / 2, 0, 0), cd, uv=True); pin(0, PZ + ph / 2 + .07)
    P = [(-1.24, 1.75), (1.26, 1.55), (1.25, -.45), (-1.25, -.55)]; Rr = (.10, -.08, .09, -.07)
    for (x, z), rr, (t, sz) in zip(P, Rr, cards):
        c = empty((x, -.03, z)); c.rotation_euler = (0, rr, 0); box((.78, .012, .82), (0, 0, 0), PAPER(), .004, parent=c); text(t, sz, .006, (0, -.012, .10), m=RED(), parent=c, bev=.002); boxes([((.78 * q, .004, .018), (-(.78 * (.8 - q)) / 2, -.009, -.13 - .07 * i)) for i, q in enumerate((.8, .7, .5))], BLACK(), c); pin(x, z + .34)
    ps = [(P[0][0], P[0][1] + .34), (0, PZ + ph / 2 + .07), (P[1][0], P[1][1] + .34), (P[2][0], P[2][1] + .34), (0, -1.45), (P[3][0], P[3][1] + .34), (P[0][0], P[0][1] + .34)]
    for a, b in zip(ps, ps[1:]): tube([(a[0], -.13, a[1]), ((a[0] + b[0]) / 2, -.12, (a[1] + b[1]) / 2 - .07), (b[0], -.13, b[1])], .014, RED())
    pin(0, -1.45)
    if extra: extra(empty((0, -.16, -1.45)))
    area((-2.6, -3.4, 3.4), (0, 0, .6), 120, WARM, 1.0); area((3.2, -2.6, -1.5), (0, 0, .3), 40, COOL, 1.5); area((0, -5, 0), (0, 0, .5), 45, WARM, 3); dist = ph
    camera(lambda t: path(t, [(0, (.7, -8.0, -.3)), (1.6, (.12, -6.7, .12), out3), (d - .05, (0, -.063 - dist * .985, PZ), io)]), lambda t: path(t, [(0, (0, 0, .25)), (1.6, (0, 0, .35), out3), (d - .05, (0, 0, PZ), io)]), 36, 5.6, focus=lambda t: (0, -.06, .5))

# ================= added for case 019 =================
SCRIPT = os.path.join(HERE, "fonts", "Lora-Italic.ttf")
HATS["cap"] = [(.215, -.03), (.225, -.02), (.24, .04), (.25, .08), (.20, .13), (.10, .15), (.001, .155)]
HATS["kepi"] = [(.215, -.04), (.222, -.03), (.215, .06), (.20, .17), (.195, .18), (.001, .18)]
HATS["beret"] = [(.205, -.01), (.212, .0), (.31, .05), (.30, .10), (.14, .135), (.02, .14), (.018, .175), (.001, .18)]
def visor(f, m=None): o = lathe([(.001, 0), (.17, .0), (.17, .018), (.001, .018)], m or BLACK(), 30, (0, -.17, -.035), (.25, 0, 0), f["hat"]); o.scale = (1.05, .85, 1); return f
def nomouth(f):
    for c in list(f["head"].children):
        if c.type == 'MESH' and abs(c.location.y + .178) < .01 and c.location.x == 0: bpy.data.objects.remove(c)
    return f
def peruggia(loc=(0, 0, 0), rz=0, arms=None, smock=True, **k):
    f = figure(loc, rz, "cap", mat("smock", (.80, .78, .72), .85, bump=.35, bscale=22) if smock else mat("pcoat", (.10, .065, .045), .8, bump=.2, bscale=90), scarf=RED(), stache=mat("stp", (.05, .028, .015), .7), arms=arms, hatm=mat("capm", (.07, .055, .05), .85), band=mat("capm"), **k); return visor(f, mat("capm"))
def gendarme(loc=(0, 0, 0), rz=0, arms=None, **k): return visor(figure(loc, rz, "kepi", mat("navy", (.018, .028, .075), .7, bump=.2, bscale=90), arms=arms, hatm=mat("navyh", (.012, .018, .05), .5), band=RED(), stache=mat("stg", (.10, .05, .025), .8), **k))
def painting(parent=None, loc=(0, 0, 0), w=1.0, frame=True, img=None, m=None, glow=.12):
    """w wide, 1.45 w high, faces -Y. returns root, [frame sides]"""
    r = empty(loc, parent); h = w * 1.45; box((w, .03 * w, h), (0, .02 * w, 0), mat("panel", (.16, .085, .04), .8), .004, parent=r)
    if img:
        if "mona" not in S.mats: S.mats["mona"] = img_mat("mona", img, emit=glow, rough=.38)
        m = S.mats["mona"]
    plane(w, h, (0, 0, 0), m, (pi / 2, 0, 0), r, uv=True); F = []
    if frame:
        g = GOLD(); g2 = mat("gold2", (.62, .36, .10), .38, 1, bump=.5, bscale=30); t = .13 * w
        for sx, sz, L in ((0, 1, w + 2 * t), (0, -1, w + 2 * t), (1, 0, h), (-1, 0, h)):
            e = empty((sx * (w / 2 + t / 2), 0, sz * (h / 2 + t / 2)), r); v = sx != 0
            box((t if v else L, .10 * w, L if v else t), (0, 0, 0), g2, .02 * w, parent=e); box((t * .35 if v else L * .985, .13 * w, L if v else t * .35), (sx * t * .25, 0, sz * t * .25), g, .015 * w, parent=e); box((t * .18 if v else L * .86, .12 * w, L if v else t * .18), (-sx * t * .36, 0, -sz * t * .36), g, .008 * w, parent=e); F.append(e)
    return r, F
def art(i, parent=None, loc=(0, 0, 0), w=.8, rz=0):
    """background pictures: invented blurry landscapes"""
    c = (((.30, .22, .10), (.05, .08, .10)), ((.12, .22, .28), (.30, .24, .14)), ((.34, .12, .06), (.06, .04, .03)), ((.16, .24, .10), (.42, .38, .24)), ((.40, .32, .22), (.10, .06, .08)))[i % 5]; r, _ = painting(parent, loc, w, True, m=mat("art%d" % (i % 5), c[0], .5, col2=c[1], vscale=3.2)); r.rotation_euler = (0, 0, rz); r.scale = (1, 1, (.62, 1.0, .78)[i % 3]); return r
def wall_long(x0, x1, y=0, skip=(0,), h=5.2, col=(.26, .030, .034)):
    """gallery wall along X, front at y"""
    box((x1 - x0, .2, h), ((x0 + x1) / 2, y + .1, h / 2), mat("gwall", col, .85, var=.14, vscale=1.2, bump=.15, bscale=60), 0); g = mat("gold2", (.62, .36, .10), .38, 1, bump=.5, bscale=30); cr = mat("cream", (.62, .55, .42), .6); wd = mat("dado", (.10, .045, .022), .4, coat=.3)
    box((x1 - x0, .08, .75), ((x0 + x1) / 2, y - .03, .375), wd, 0); box((x1 - x0, .12, .06), ((x0 + x1) / 2, y - .05, .78), g, .01); box((x1 - x0, .30, .28), ((x0 + x1) / 2, y - .10, h - .5), cr, .04); box((x1 - x0, .36, .06), ((x0 + x1) / 2, y - .12, h - .70), g, .01)
def parquet():
    plane(60, 40, (0, 0, 0), mat("parq", (.27, .125, .05), .22, var=.35, vscale=1.2, coat=.5)); boxes([((60, .008, .002), (0, -14 + i * .32, .001)) for i in range(60)] + [((.008, .32, .002), (-9 + ((i * 7) % 18) + (j % 3) * .33, -13.84 + j * .32, .001)) for j in range(58) for i in range(18)], mat("gapm", (.05, .022, .01), .8))
def hooks(z, w, parent=None, y=0): 
    out = []
    for sx in (-1, 1):
        for sz in (-1, 1): e = empty((sx * w * .36, y, z + sz * w * .5), parent); cyl(.035, .03, (0, -.015, 0), BRASS(), (pi / 2, 0, 0), e, 20); tube([(0, -.02, 0), (0, -.13, -.01), (0, -.15, .05)], .014, BRASS(), e); out.append(e)
    return out
def palace(y=9, parent=None):
    """a long French palace front (simplified)"""
    r = empty((0, y, 0), parent); st = mat("pstone", (.58, .49, .35), .85, var=.18, vscale=1.4, bump=.2, bscale=9); lt = mat("pstone2", (.70, .62, .47), .8); gl = mat("pglass", (.05, .075, .11), .1); sl = mat("slate", (.09, .11, .15), .55); B, G, W = [], [], []
    B.append(((26, 2, 3.6), (0, 1, 1.8))); [W.append(((26.1, 2.16, .10), (0, 1, z))) for z in (.35, 1.95, 3.6)]
    for i in range(-14, 15):
        x = i * .9
        if abs(x) < 1.6: continue
        G.append(((.46, .05, .95), (x, -.01, 1.05))); G.append(((.44, .05, .95), (x, -.01, 2.75))); W += [((.60, .09, .07), (x, -.03, 1.60)), ((.60, .09, .07), (x, -.03, 3.30)), ((.09, .12, 3.1), (x + .45, -.03, 1.95)), ((.58, .10, .06), (x, -.03, 2.22))]
    boxes(B, st, r); boxes(G, gl, r); boxes(W, lt, r); mesh("roof", [(-13.1, -.1, 3.65), (13.1, -.1, 3.65), (13.1, 2.1, 3.65), (-13.1, 2.1, 3.65), (-12.7, .55, 4.8), (12.7, .55, 4.8), (12.7, 1.5, 4.8), (-12.7, 1.5, 4.8)], CUBE_F, sl, parent=r)
    box((3.1, 2.5, 4.5), (0, .8, 2.25), st, .02, parent=r); mesh("pav", [(-1.62, -.55, 4.5), (1.62, -.55, 4.5), (1.62, 2.1, 4.5), (-1.62, 2.1, 4.5), (-1.0, .1, 6.1), (1.0, .1, 6.1), (1.0, 1.5, 6.1), (-1.0, 1.5, 6.1)], CUBE_F, sl, parent=r); box((3.3, 2.7, .14), (0, .8, 4.5), lt, .02, parent=r); box((2.15, 1.6, .10), (0, .8, 6.12), lt, .02, parent=r)
    for x in (-1.25, -.72, .72, 1.25): cyl(.10, 3.7, (x, -.62, 1.95), lt, parent=r, b=.1)
    mesh("ped", [(-1.6, -.80, 3.85), (1.6, -.80, 3.85), (0, -.80, 4.55), (-1.6, -.3, 3.85), (1.6, -.3, 3.85), (0, -.3, 4.55)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], lt, parent=r); box((1.0, .06, 1.9), (0, -.46, 1.05), mat("pdoor", (.05, .10, .08), .4, coat=.4), .02, parent=r); box((.03, .08, 1.9), (0, -.48, 1.05), BLACK(), 0, parent=r); [ball(.04, (x, -.51, 1.0), BRASS(), r) for x in (-.09, .09)]; plane(.8, .7, (0, -.47, 2.7), gl, (pi / 2, 0, 0), r)
    for i in range(3): box((3.4 - .0 * i, .35 + .3 * (3 - i), .10), (0, -.75 - .15 * (3 - i), .05 + .10 * i), lt, .015, parent=r)
    return r
def trunk(parent=None, loc=(0, 0, 0), w=1.35, d=.72, h=.62):
    """old travelling trunk: root, lid (rotate X negative to open), front panel"""
    r = empty(loc, parent); m = mat("trunkw", (.20, .10, .045), .55, var=.4, vscale=3, bump=.25, bscale=12); b = mat("trunkb", (.045, .035, .03), .4, .6); t = .04
    for s_, c in (((w, d, t), (0, 0, t / 2)), ((w, t, h), (0, d / 2, h / 2)), ((t, d, h), (-w / 2, 0, h / 2)), ((t, d, h), (w / 2, 0, h / 2))): box(s_, c, m, .012, parent=r)
    f = empty((0, -d / 2, h / 2), r); box((w, t, h), (0, 0, 0), m, .012, parent=f); [box((.09, .02, h + .01), (x, -.025, 0), b, .008, parent=f) for x in (-w * .34, w * .34)]; box((.16, .04, .16), (0, -.03, h * .30), BRASS(), .015, parent=f); [box((.10, .06, .10), (sx * (w / 2 - .03), -.005, sz * (h / 2 - .04)), BRASS(), .015, parent=f) for sx in (-1, 1) for sz in (-1, 1)]
    lid = empty((0, d / 2, h), r); box((w + .02, d + .02, .10), (0, -d / 2, .05), m, .035, parent=lid); [box((.09, d + .04, .11), (x, -d / 2, .055), b, .012, parent=lid) for x in (-w * .34, w * .34)]; plane(w - .1, d - .1, (0, -d / 2, -.002), mat("lining2", (.42, .30, .20), .9), (pi, 0, 0), lid); return r, lid, f
def envelope(parent=None, loc=(0, 0, 0), s=1.0, front=True):
    r = empty(loc, parent); r.scale = (s,) * 3; box((1.0, .03, .62), (0, 0, 0), PAPER(), .008, parent=r)
    if front: boxes([((.34 - .06 * i, .004, .014), (.02, -.0175, .02 - .075 * i)) for i in range(3)], mat("blue", (.02, .05, .25), .6), r); box((.13, .006, .16), (.38, -.018, .19), RED(), .002, parent=r); text("5", .09, .002, (.38, -.022, .19), m=WHITE(), parent=r, bev=.0004); [torus(.085, .005, (.27, -.019, .18), BLACK(), (pi / 2, 0, 0), r)]
    else: tube([(-.49, -.018, .30), (0, -.02, -.04), (.49, -.018, .30)], .004, mat("fold", (.45, .38, .27), .9), r, smooth=False); lathe([(.001, 0), (.085, 0), (.09, .012), (.075, .022), (.001, .02)], RED(), 30, (0, -.016, -.03), (pi / 2, 0, 0), r)
    return r
def magnifier(parent=None, loc=(0, 0, 0)): r = empty(loc, parent); torus(.15, .02, (0, 0, .18), BRASS(), (pi / 2, 0, 0), r); cyl(.14, .012, (0, 0, .18), mat("lensm", (.45, .62, .72), .05, coat=1), (pi / 2, 0, 0), r); cyl(.025, .26, (0, 0, -.09), WOOD(), parent=r); return r
