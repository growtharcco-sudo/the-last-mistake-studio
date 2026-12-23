"""python flagship/render.py <case dir> <shot> <outdir> [a b | --stills t1 t2.. [--pct 40 --spp 12]]   frames are local to the shot"""
import sys, os, importlib.util, time, subprocess
if sys.argv[2] == "all":        # render.py <case> all <outdir> <a> <b>: global frame range, one process per shot
    import re, json
    J = os.path.join(sys.argv[1], "timing.json"); J = json.load(open(J)).get("cuts") if os.path.exists(J) else None
    src = open(os.path.join(sys.argv[1], "shots.py")).read(); a, b = int(sys.argv[4]), int(sys.argv[5]); T = [(m[0], round(float(m[1]) * 30), round(float(m[2]) * 30)) for m in re.findall(r"(S\d\d)=\(([\d.]+), ([\d.]+)\)", src)]
    if J: T = [(k, *v) for k, v in J.items()]
    for sh, x, y in T:
        if max(a, x) < min(b, y): subprocess.run([sys.executable, __file__, sys.argv[1], sh, sys.argv[3], str(max(a, x) - x), str(min(b, y) - x)], check=True)
    sys.exit()
case, shot, out = sys.argv[1:4]; rest = sys.argv[4:]
spec = importlib.util.spec_from_file_location("shots", os.path.join(case, "shots.py")); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
import bpy
a, b = M.CUTS[shot]; d = b - a; getattr(M, shot)(d); s = bpy.context.scene; os.makedirs(out, exist_ok=True)
def opt(k, v): return float(rest[rest.index(k) + 1]) if k in rest else v
if "--stills" in rest:
    s.render.resolution_percentage = int(opt("--pct", 35)); s.cycles.samples = int(opt("--spp", 12)); ts = []
    for x in rest[rest.index("--stills") + 1:]:
        if x.startswith("--"): break
        ts.append(float(x))
    fr = [round(t * 30) for t in ts]
else: fr = range(int(rest[0]), int(rest[1])) if rest else range(s.frame_end + 1)
g0 = round(a * 30)
for f in fr:
    p = os.path.join(out, (f"{shot}_{f:03d}.png" if "--stills" in rest else f"f{g0 + f:05d}.png"))
    t = time.time(); s.frame_set(f); s.render.filepath = os.path.abspath(p); bpy.ops.render.render(write_still=True); print(shot, f, round(time.time() - t, 1), "s", flush=True)
