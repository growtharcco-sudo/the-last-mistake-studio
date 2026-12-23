"""frames + captions + graphics + sound -> video.   python edit.py <frames dir> <mix.wav> <out.mp4> [step] | --stills t1 t2 .. --out x.png"""
import sys, os, subprocess, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import captions as C
from PIL import Image, ImageDraw, ImageFont
import json
W, H, FPS = 1080, 1920, 30; J = json.load(open(HERE + '/timing.json')); NF = J['frames']; CS = {k: v[0] / 30 for k, v in J['cuts'].items()}; END = CS['S16']
CUT = [v for v in CS.values() if v > 0]
P = C.words(HERE); G = [C.groups(p) for p in P]
G[3] = [g for g in ([k for k in g if k[0] != '1963'] for g in G[3]) if g]          # this word already stands in the scene in 3D
def F(s): return ImageFont.truetype(C.F, s)
cl = lambda x: max(0., min(1., x)); out3 = lambda x: 1 - (1 - cl(x)) ** 3
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / (W * .78), (yy - H * .47) / (H * .68)); VG = np.clip(1.03 - .34 * np.clip(r - .45, 0, 1) ** 1.5 / .4, .55, 1.0)
low = np.clip((yy - 1330) / 160, 0, 1) * np.clip((1900 - yy) / 330, 0, 1); VG = (VG * (1 - .20 * low))[..., None].astype(np.float32)      # a soft shade behind the captions
def rgba(txt, size, col, stroke=8, pad=30):
    f = F(size); x0, y0, x1, y1 = f.getbbox(txt, stroke_width=stroke); im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = (pad - x0, pad - y0)
    d.text(o, txt, font=f, fill=(0, 0, 0, 255), stroke_width=stroke, stroke_fill=(0, 0, 0, 255)); a = np.array(im)[..., 3]; a = np.maximum(a, (cv2.GaussianBlur(np.roll(a, 10, 0), (0, 0), 9) * .7).astype(np.uint8))
    im = Image.fromarray(np.dstack([np.zeros((*a.shape, 3), np.uint8), a]), "RGBA"); ImageDraw.Draw(im).text(o, txt, font=f, fill=col + (255,)); return np.array(im)
def stamp(txt, size, ang, col=C.RED):
    f = F(size); w = int(f.getlength(txt)); im = Image.new("RGBA", (w + 150, int(size * 1.25) + 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im); b = (18, 18, im.width - 18, im.height - 18); d.rounded_rectangle(b, 20, fill=(18, 8, 8, 150), outline=col + (255,), width=13); d.text((75, 30), txt, font=f, fill=col + (255,)); return np.array(im.rotate(ang, Image.BICUBIC, expand=True))
HD = rgba("CASE 018", 42, C.RED, 5, 16), rgba("THE LAST MISTAKE", 42, C.CREAM, 5, 16)
S20 = stamp("30 YEARS EACH", 138, 7); L1, L2 = rgba("THE LAST MISTAKE", 148, C.RED, 10), rgba("FOLLOW  @thelastmistakefiles", 58, C.CREAM, 7)
_n = {}
def money(v, col=C.YEL, pre="£", size=170):
    s = f"{pre}{v:,.0f}" if pre else f"{v:.0f} SACKS"
    if s not in _n: _n[s] = rgba(s, size, col, 12)
    return _n[s]
def w_at(i, word): return next(k[1] for k in P[i] if k[0].startswith(word))
TS, TM, TY = w_at(6, "120"), w_at(7, "£2.6"), w_at(15, "THIRTY")
def pop(img, sp, cx, cy, q, s=1.0, al=1.0):
    k = out3(q / .16); C.over(img, sp, cx, cy, s * (1 + .55 * (1 - k)), al * cl(q / .07))
def grade(im):
    if im.shape[1] != W: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    q = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = cv2.subtract(q, (205, 205, 205, 0)); b = cv2.addWeighted(cv2.GaussianBlur(b, (0, 0), 5), .55, cv2.GaussianBlur(b, (0, 0), 19), .70, 0)
    im = cv2.add(im, cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)); return np.clip(im * VG + .5, 0, 255).astype(np.uint8)
def compose(im, t, first=None):
    im = grade(im)
    for c in CUT:                                              # tiny punch-in on every cut
        if 0 <= t - c < .20:
            s = 1 + .055 * (1 - out3((t - c) / .20)); M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H * .45 * (1 - s)]]); im = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if t < END:
        C.over(im, HD[0], 60 + HD[0].shape[1] / 2 - 16, 168); C.over(im, HD[1], W - 60 - HD[1].shape[1] / 2 + 16, 168)
    e6, e7, e13 = CS['S07'] - .04, CS['S08'] - .04, CS['S14'] - .04
    if TS <= t < e6: q = t - TS; pop(im, money(120 * out3(q / .85), pre="", size=190), 540, 440, q, 1.0, cl((e6 - t) / .1))
    if TM <= t < e7: q = t - TM; pop(im, money(2600000 * out3(q / 1.15)), 540, 420, q, 1.0, cl((e7 - t) / .1))
    if TY <= t < e13: q = t - TY; k = cl(q / .13); C.over(im, S20, 540 + (6 * math.sin(90 * q) * (1 - cl(q / .3)) if q > .13 else 0), 420, 2.1 - 1.1 * k * k, cl(q / .06))
    if t >= END:
        a = cl(((NF / FPS - .68) - t) / .22)
        if t > END + .12 and a > 0: pop(im, L1, 540, 330, t - END - .12, 1, a); pop(im, L2, 540, 1640, t - END - .4, 1, a) if t > END + .4 else None
    for g in G: C.draw(im, g, t, 1470) if a_(t) > 0 else None
    if first is not None and t > NF / FPS - .30: k = out3((t - (NF / FPS - .30)) / .27); im = cv2.addWeighted(im, 1 - k, first, k, 0)      # lands on frame 0: a clean loop
    return im
def a_(t): return t < NF / FPS - .55
def load(d, f):
    im = cv2.imread(os.path.join(d, f"f{f:05d}.png")); return None if im is None else im[..., ::-1].copy()
if __name__ == "__main__":
    d = sys.argv[1]
    if "--stills" in sys.argv:
        i = sys.argv.index("--stills"); ts = [float(x) for x in sys.argv[i + 1:sys.argv.index("--out")]]; ims = []
        for t in ts:
            f = round(t * FPS); im = load(d, f); n = 0
            while im is None and n < 6: n += 1; im = load(d, f - n)
            ims.append(cv2.resize(compose(im if im is not None else np.zeros((H, W, 3), np.uint8), t), (270, 480), interpolation=cv2.INTER_AREA))
        c = 8; R = [np.hstack(ims[k:k + c] + [np.zeros_like(ims[0])] * (c - len(ims[k:k + c]))) for k in range(0, len(ims), c)]; cv2.imwrite(sys.argv[-1], np.vstack(R)[..., ::-1]); sys.exit()
    wav, out = sys.argv[2:4]; step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    first = compose(load(d, 0), 0.0)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "16", "-preset", "slow" if step == 1 else "veryfast", "-profile:v", "high", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    last = None
    for f in range(NF):
        if f % step == 0 or last is None:
            im = load(d, f)
            if im is None:
                if step == 1: raise SystemExit(f"frame {f} is missing")
                im = last
            last = im
        p.stdin.write(compose(last, f / FPS, first).tobytes())
    p.stdin.close(); p.wait(); print("wrote", out)
