"""word timings from the narration, then big kinetic captions"""
import json, re, numpy as np, soundfile as sf, cv2
from PIL import Image, ImageDraw, ImageFont
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Anton-Regular.ttf")
def words(case):
    cap = json.load(open(f"{case}/captions.json")); tm = json.load(open(f"{case}/timing.json"))["times"]; a, sr = sf.read(f"{case}/voice.flac"); a = a if a.ndim == 1 else a.mean(1)
    h = int(sr * .01); env = np.sqrt(np.convolve(a ** 2, np.ones(h * 2) / (h * 2), "same"))[::h]; out = []
    for line, (t0, t1) in zip(cap, tm):
        toks = []
        for w in line.split():
            hi = w.startswith("*"); w = w.lstrip("*"); end = bool(re.search(r"[.,?:]+$", w)); core = re.sub(r"[.,?:]+$", "", w)
            show, _, spoken = core.partition("|"); toks.append([show + ("?" if w.endswith("?") else ""), len((spoken or show).replace("_", "")) + 1.6, hi, end])
        cl, cur = [], []
        for k in toks:
            cur.append(k)
            if k[3]: cl.append(cur); cur = []
        if cur: cl.append(cur)
        i0, i1 = int(t0 * 100), int(t1 * 100); e = env[i0:i1]; q = e < .012; runs, s = [], None       # quiet stretches = clause breaks
        for i, v in enumerate(list(q) + [False]):
            if v and s is None: s = i
            if not v and s is not None:
                if s > 8 and i < len(e) - 8: runs.append((i - s, s, i))
                s = None
        n = len(cl) - 1; W = [sum(k[1] for k in c) for c in cl]; tot = sum(W); cuts = []
        from itertools import combinations
        def cost(cb):
            f = [c[1] for c in cb] + [len(e)]; g = [0] + [c[2] for c in cb]; L = [y - x for x, y in zip(g, f)]; sp = sum(L)
            return sum(abs(l - w / tot * sp) for l, w in zip(L, W)) - .55 * sum(c[0] for c in cb) if min(L) > 12 else 1e9
        cand = sorted(sorted(runs, reverse=True)[:12], key=lambda r: r[1])
        cuts = list(min(combinations(cand, n), key=cost)) if len(cand) >= n else [(0, int(sum(W[:j + 1]) / tot * len(e)),) * 1 + (int(sum(W[:j + 1]) / tot * len(e)),) for j in range(n)]
        b = [0] + [c[2] for c in cuts]; f = [c[1] for c in cuts] + [len(e)]; grp = []
        for c, x, y, w in zip(cl, b, f, W):
            t = x
            for k in c: d = (y - x) * k[1] / w; grp.append([k[0].upper(), t0 + t / 100, t0 + (t + d) / 100, k[2], k[3]]); t += d
        out.append(grp)
    return out
SZ = 104; FT = ImageFont.truetype(F, SZ); FT.size
RED, CREAM, YEL = (235, 38, 30), (255, 250, 238), (255, 205, 60)
_c = {}
def sprite(w, col):
    if (w, col) not in _c:
        x0, y0, x1, y1 = FT.getbbox(w); p = 26; im = Image.new("RGBA", (x1 + 2 * p, SZ + 60 + p), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((p, 8), w, font=FT, fill=(0, 0, 0, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255))
        a = np.array(im)[..., 3]; a = np.maximum(a, (cv2.GaussianBlur(np.roll(a, 8, 0), (0, 0), 7) * .75).astype(np.uint8)); im = Image.fromarray(np.dstack([np.zeros((*a.shape, 3), np.uint8), a]), "RGBA"); ImageDraw.Draw(im).text((p, 8), w, font=FT, fill=col + (255,)); _c[(w, col)] = np.array(im)
    return _c[(w, col)]
def groups(ph, maxw=930):
    G = []
    for g in [ph]:
        cur = []
        for k in g:
            wd = sum(FT.getlength(q[0]) + 26 for q in cur) + FT.getlength(k[0])
            if cur and (wd > maxw or len(cur) >= 3 or cur[-1][4]): G.append(cur); cur = []
            cur.append(k)
        if cur: G.append(cur)
    return G
def over(img, sp, cx, cy, s=1.0, al=1.0):
    if s != 1: sp = cv2.resize(sp, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    h, w = sp.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2); X0, Y0, X1, Y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if X1 <= X0 or Y1 <= Y0: return
    q = sp[Y0 - y:Y1 - y, X0 - x:X1 - x]; a = q[..., 3:4].astype(np.float32) * (al / 255); r = img[Y0:Y1, X0:X1]; r[:] = (r * (1 - a) + q[..., :3] * a + .5).astype(np.uint8)
def draw(img, G, t, y=1470):
    for i, g in enumerate(G):
        a = g[0][1] - .04; b = min(g[-1][2] + .35, G[i + 1][0][1] - .04) if i + 1 < len(G) else g[-1][2] + .2
        if not a <= t < b: continue
        ws = [FT.getlength(k[0]) for k in g]; x = 540 - (sum(ws) + 26 * (len(g) - 1)) / 2
        for k, w in zip(g, ws):
            q = t - k[1] + .04
            if q >= 0:
                p = min(1, q / .13); s = 1 + .28 * (1 - p) ** 2 * (1 if q > .033 else .3) + (.05 if k[1] <= t < k[2] else 0); over(img, sprite(k[0], RED if k[3] else CREAM), x + w / 2, y, s, min(1, .4 + q / .06))
            x += w + 26
        return
