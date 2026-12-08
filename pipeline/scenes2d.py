"""Flat 2D story illustrations (code-drawn, no photos, no faces of real people: people are silhouettes).

scene(name, w, h, t=0.0) -> RGBA image. t animates fire, embers, lights, radar rings.
Drawn at 2x and scaled down for smooth edges.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 2


def _grad(w, h, top, bottom):
    a = np.linspace(0, 1, h)[:, None, None]
    g = np.array(top, np.float32) * (1 - a) + np.array(bottom, np.float32) * a
    return Image.fromarray(np.repeat(g, w, 1).astype(np.uint8), "RGB").convert("RGBA")


def _glow(img, xy, r, color, alpha):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r], fill=color + (alpha,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.45)))


def _person(d, x, y, s, color, pose="stand"):
    """Simple silhouette. (x, y) = feet. s = height in px."""
    hr = s * 0.075
    if pose == "crouch":
        d.ellipse([x - hr, y - s * 0.68 - hr, x + hr, y - s * 0.68 + hr], fill=color)
        d.polygon([(x - s * .12, y - s * .58), (x + s * .1, y - s * .6), (x + s * .2, y - s * .25), (x + s * .14, y), (x - s * .2, y), (x - s * .16, y - s * .3)], fill=color)
        d.line([(x + s * .05, y - s * .5), (x + s * .32, y - s * .34)], fill=color, width=int(s * .07))   # arm reaching out
        return (x + s * .34, y - s * .33)
    if pose == "sit":
        d.ellipse([x - hr, y - s * .62 - hr, x + hr, y - s * .62 + hr], fill=color)
        d.polygon([(x - s * .16, y - s * .52), (x + s * .16, y - s * .52), (x + s * .22, y), (x - s * .22, y)], fill=color)
        return None
    d.ellipse([x - hr, y - s * .92 - hr, x + hr, y - s * .92 + hr], fill=color)
    d.polygon([(x - s * .13, y - s * .82), (x + s * .13, y - s * .82), (x + s * .16, y - s * .42), (x + s * .09, y), (x - s * .09, y), (x - s * .16, y - s * .42)], fill=color)
    return None


def _bill(w, h, rot, tint=(120, 160, 110)):
    b = Image.new("RGBA", (w, h), tint + (255,)); d = ImageDraw.Draw(b)
    d.rectangle([3, 3, w - 4, h - 4], outline=(70, 100, 65), width=3)
    d.ellipse([w / 2 - h * .28, h * .22, w / 2 + h * .28, h * .78], outline=(70, 100, 65), width=3)
    d.text((8, 4), "100", fill=(60, 90, 55))
    return b.rotate(rot, expand=True, resample=Image.BICUBIC)


def cash_fire(W, H, t):
    w, h = W * SS, H * SS
    img = _grad(w, h, (14, 18, 38), (40, 28, 40))
    d = ImageDraw.Draw(img)
    rnd = random.Random(3)
    for _ in range(90):                                   # stars
        x, y = rnd.random() * w, rnd.random() * h * .45; r = rnd.choice([1, 1, 2, 3])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 230, 255, rnd.randint(90, 220)))
    d.polygon([(0, h * .62), (w * .18, h * .40), (w * .34, h * .55), (w * .55, h * .33), (w * .78, h * .52), (w, h * .42), (w, h), (0, h)], fill=(28, 30, 48))
    d.polygon([(0, h * .72), (w * .25, h * .58), (w * .5, h * .7), (w * .75, h * .6), (w, h * .7), (w, h), (0, h)], fill=(20, 20, 30))
    for x in (w * .07, w * .9):                           # pines
        for k in range(4):
            yy = h * .52 + k * h * .045; ww = w * (.03 + k * .018)
            d.polygon([(x, yy - h * .07), (x - ww, yy + h * .03), (x + ww, yy + h * .03)], fill=(12, 16, 22))
    d.rectangle([0, h * .82, w, h], fill=(16, 14, 20))
    fx, fy = w * .5, h * .84
    flick = 1 + 0.08 * math.sin(t * 13) + 0.05 * math.sin(t * 7.3)
    _glow(img, (fx, fy - h * .06), int(w * .42 * flick), (255, 140, 40), 110)
    d = ImageDraw.Draw(img)
    for i in range(9):                                    # pile of cash stacks
        bx = fx - w * .14 + (i % 5) * w * .065; by = fy - (i // 5) * h * .025
        img.alpha_composite(_bill(int(w * .09), int(h * .028), rnd.uniform(-18, 18)), (int(bx), int(by)))
    d = ImageDraw.Draw(img)
    for layer, (col, sc) in enumerate([((255, 90, 30), 1.0), ((255, 170, 40), .72), ((255, 235, 140), .42)]):
        pts = []
        for k in range(15):
            a = math.pi * k / 14
            rr = w * .13 * sc * (1 + .25 * math.sin(k * 2.1 + t * 9 + layer))
            hh = h * .26 * sc * flick * (0.5 + 0.5 * math.sin(a)) ** .6 * (1.2 if k in (5, 7, 9) else 1)
            pts.append((fx - math.cos(a) * rr, fy - math.sin(a) ** 1.4 * hh))
        d.polygon(pts, fill=col + (235,))
    for k in range(14):                                   # burning bills and embers rising
        p = ((t * .35 + k / 14) % 1)
        x = fx + math.sin(k * 3.7 + t * 2) * w * .12 * (0.4 + p); y = fy - h * .1 - p * h * .5
        if k % 3 == 0:
            b = _bill(int(w * .05), int(h * .016), k * 40 + t * 120, (150 + int(80 * p), 120, 70))
            b.putalpha(b.getchannel("A").point(lambda v: int(v * (1 - p))))
            img.alpha_composite(b, (int(x), int(y)))
        else:
            r = 3 + (k % 2) * 3; d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 190, 80, int(255 * (1 - p))))
    hand = _person(d, fx - w * .24, h * .84, h * .30, (8, 8, 12), "crouch")
    if hand:
        img.alpha_composite(_bill(int(w * .07), int(h * .022), -25), (int(hand[0] - 10), int(hand[1] - 20)))
    d = ImageDraw.Draw(img)
    _person(d, fx + w * .25, h * .84, h * .20, (10, 9, 14), "sit")          # small figure in a blanket
    d.polygon([(fx + w * .2, h * .84), (fx + w * .3, h * .84), (fx + w * .285, h * .74), (fx + w * .215, h * .74)], fill=(110, 50, 60))
    rim = Image.new("RGBA", img.size, (255, 120, 30, 0))
    return img.resize((W, H), Image.LANCZOS)


def phone_trace(W, H, t):
    w, h = W * SS, H * SS
    img = _grad(w, h, (6, 14, 24), (10, 28, 34)); d = ImageDraw.Draw(img)
    G = (70, 255, 150)
    for x in range(0, w, 40): d.line([(x, 0), (x, h)], fill=(20, 50, 45), width=1)
    for y in range(0, h, 40): d.line([(0, y), (w, y)], fill=(20, 50, 45), width=1)
    rnd = random.Random(5)
    for _ in range(60):                                   # city blocks
        x, y = rnd.random() * w, rnd.random() * h; s = rnd.randint(30, 90)
        d.rectangle([x, y, x + s, y + s * .7], outline=(30, 80, 65), width=2)
    towers = [(w * .18, h * .25), (w * .82, h * .3), (w * .5, h * .85)]
    tx, ty = w * .55, h * .5
    for (x, y) in towers:
        d.polygon([(x, y - 40), (x - 18, y + 20), (x + 18, y + 20)], outline=G, width=4)
        p = (t * .6) % 1
        for k in range(3):
            q = (p + k / 3) % 1; r = 60 + q * math.dist((x, y), (tx, ty)) * 1.05
            d.ellipse([x - r, y - r, x + r, y + r], outline=G + (int(200 * (1 - q)),), width=3)
    _glow(img, (tx, ty), 120, (255, 60, 60), 140); d = ImageDraw.Draw(img)
    for r in (50, 90):
        d.ellipse([tx - r, ty - r, tx + r, ty + r], outline=(255, 80, 80), width=4)
    d.line([(tx - 140, ty), (tx + 140, ty)], fill=(255, 80, 80), width=3); d.line([(tx, ty - 140), (tx, ty + 140)], fill=(255, 80, 80), width=3)
    d.ellipse([tx - 14, ty - 14, tx + 14, ty + 14], fill=(255, 70, 70))
    return img.resize((W, H), Image.LANCZOS)


def rooftop(W, H, t):
    w, h = W * SS, H * SS
    img = _grad(w, h, (10, 12, 26), (30, 30, 50)); d = ImageDraw.Draw(img)
    for i, a in enumerate((-.5, .35)):                    # searchlights
        ang = a + .15 * math.sin(t * 1.3 + i)
        x0, y0 = w * (.15 + .7 * i), h; x1, y1 = x0 + math.sin(ang) * h * 1.2, y0 - math.cos(ang) * h * 1.2
        beam = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(beam).polygon([(x0, y0), (x1 - 90, y1), (x1 + 90, y1)], fill=(220, 230, 255, 60))
        img.alpha_composite(beam.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    rnd = random.Random(8)
    x = 0
    while x < w:                                          # houses with lit windows
        bw = rnd.randint(180, 300); bh = rnd.randint(int(h * .16), int(h * .26))
        d.rectangle([x, h - bh, x + bw, h], fill=(22, 22, 34))
        d.polygon([(x - 10, h - bh), (x + bw / 2, h - bh - 60), (x + bw + 10, h - bh)], fill=(30, 26, 38))
        for yy in range(h - bh + 30, h - 40, 70):
            for xx in range(x + 20, x + bw - 40, 60):
                if rnd.random() < .45: d.rectangle([xx, yy, xx + 28, yy + 36], fill=(255, 205, 110))
        x += bw + rnd.randint(10, 40)
    rx, rb = w * .42, h * .30
    d.rectangle([rx, h - rb, rx + w * .2, h], fill=(18, 18, 28)); d.polygon([(rx - 20, h - rb), (rx + w * .1, h - rb - 90), (rx + w * .2 + 20, h - rb)], fill=(26, 22, 34))
    _person(d, rx + w * .14, h - rb - 30, h * .12, (4, 4, 8))
    blink = int(t * 3) % 2
    for i, c in enumerate([(255, 50, 50), (60, 90, 255)]):
        _glow(img, (w * (.3 + .4 * i), h * .95), 120, c, 160 if (i == blink) else 50)
    return img.resize((W, H), Image.LANCZOS)


SCENES = {"cash_fire": cash_fire, "phone_trace": phone_trace, "rooftop": rooftop}


def scene(name, W, H, t=0.0):
    return SCENES[name](W, H, t)
