"""our own simplified, toy-like version of the Mona Lisa (a public domain painting)"""
import cairocffi as cairo, numpy as np, cv2, math, os
W, H = 1000, 1450; layers = []
def new(): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)
def arr(s): return np.frombuffer(bytes(s.get_data()), np.uint8).reshape(H, W, 4).astype(np.float32) / 255
canvas = np.zeros((H, W, 3), np.float32)
def comp(s, blur=0):
    global canvas
    a = arr(s)
    if blur: a = cv2.GaussianBlur(a, (0, 0), blur)
    canvas = canvas * (1 - a[..., 3:]) + a[..., :3]
def poly(c, pts, col, al=1, smooth=True):
    c.move_to(*pts[0]); n = len(pts)
    if smooth:
        c.new_path(); m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); c.move_to(*m(pts[-1], pts[0]))
        for i in range(n): p, q = pts[i], m(pts[i], pts[(i + 1) % n]); x0, y0 = c.get_current_point(); c.curve_to(x0 + 2 / 3 * (p[0] - x0), y0 + 2 / 3 * (p[1] - y0), q[0] + 2 / 3 * (p[0] - q[0]), q[1] + 2 / 3 * (p[1] - q[1]), *q)
    else: [c.line_to(*p) for p in pts[1:]]
    c.close_path(); c.set_source_rgba(*col, al); c.fill()
def ell(c, x, y, rx, ry, col, al=1, rot=0): c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.set_source_rgba(*col, al); c.fill()
s, c = new(); g = cairo.LinearGradient(0, 0, 0, H); [g.add_color_stop_rgb(p, *q) for p, q in ((0, (.45, .56, .50)), (.22, (.66, .69, .52)), (.42, (.60, .56, .34)), (.62, (.36, .28, .14)), (1, (.12, .08, .04)))]; c.set_source(g); c.paint(); comp(s)
s, c = new(); poly(c, [(-60, 470), (40, 300), (110, 200), (170, 290), (240, 240), (330, 380), (380, 560), (-60, 600)], (.34, .46, .44)); poly(c, [(620, 540), (680, 330), (760, 230), (820, 300), (900, 180), (1060, 330), (1060, 600), (640, 610)], (.32, .43, .42)); comp(s, 9)
s, c = new(); poly(c, [(-60, 620), (60, 480), (170, 450), (290, 540), (360, 700), (-60, 760)], (.44, .40, .20)); poly(c, [(640, 640), (740, 500), (880, 470), (1060, 520), (1060, 780), (660, 780)], (.40, .37, .19)); comp(s, 6)
s, c = new(); c.set_line_cap(1); c.set_source_rgb(.72, .60, .34); c.set_line_width(26); c.move_to(20, 880); c.curve_to(260, 800, 60, 700, 210, 660); c.curve_to(300, 630, 130, 590, 170, 540); c.stroke(); c.set_source_rgb(.50, .62, .58); c.set_line_width(34); c.move_to(1010, 640); c.curve_to(850, 600, 960, 540, 800, 520); c.stroke(); comp(s, 4)
s, c = new(); c.set_source_rgb(.25, .17, .08); c.rectangle(0, 900, W, 46); c.fill(); comp(s, 2)
s, c = new(); poly(c, [(500, 150), (350, 190), (300, 340), (292, 560), (255, 740), (420, 800), (600, 800), (748, 740), (712, 560), (700, 340), (650, 190)], (.075, .045, .03)); comp(s, 5)      # hair and veil
s, c = new(); poly(c, [(300, 700), (190, 800), (110, 1000), (70, 1480), (930, 1480), (890, 1000), (815, 800), (700, 700), (500, 760)], (.085, .075, .045)); comp(s, 4)                    # dress
s, c = new(); poly(c, [(425, 560), (410, 690), (330, 760), (420, 890), (580, 890), (670, 760), (590, 690), (575, 560)], (.80, .60, .36)); comp(s, 5)                                         # neck, chest
s, c = new(); poly(c, [(330, 775), (420, 905), (500, 925), (580, 905), (670, 775), (690, 830), (590, 960), (410, 960), (310, 830)], (.13, .10, .055)); comp(s, 2)
s, c = new(); ell(c, 500, 410, 142, 196, (.88, .69, .43)); comp(s, 3)
s, c = new(); ell(c, 604, 440, 62, 170, (.52, .32, .14), .42); ell(c, 500, 590, 95, 32, (.50, .30, .13), .45); ell(c, 440, 350, 80, 80, (1, .88, .62), .45); comp(s, 22)
s, c = new()
for x in (440, 562): ell(c, x, 392, 38, 17, (.93, .84, .66)); ell(c, x + 3, 393, 16, 16, (.16, .09, .04)); ell(c, x + 9, 387, 4, 4, (.95, .9, .8)); c.set_source_rgba(.30, .17, .08, .9); c.set_line_width(6); c.arc(x, 402, 40, math.pi * 1.12, math.pi * 1.88); c.stroke()
c.set_line_cap(1); c.set_source_rgba(.50, .29, .13, .8); c.set_line_width(7); c.move_to(512, 395); c.curve_to(520, 440, 528, 455, 512, 470); c.curve_to(502, 478, 490, 476, 484, 468); c.stroke(); comp(s, 1.6)
s, c = new(); c.set_line_cap(1); c.set_source_rgb(.55, .22, .13); c.set_line_width(9); c.move_to(444, 516); c.curve_to(475, 534, 525, 536, 562, 508); c.stroke(); poly(c, [(462, 522), (500, 534), (545, 520), (505, 550)], (.66, .30, .19)); comp(s, 2)
s, c = new()
for x, k in ((330, 1), (670, -1)):
    for i in range(9): c.set_source_rgba(.20, .11, .05, .28); c.set_line_width(4); c.move_to(x + k * (8 + i * 5), 330); c.curve_to(x - k * 14 + k * i * 5, 480, x + k * 30 + k * i * 3, 600, x - k * 25 + k * i * 7, 760); c.stroke()
comp(s, 2)
s, c = new(); poly(c, [(110, 1010), (250, 960), (400, 1110), (620, 1130), (640, 1230), (380, 1270), (140, 1250)], (.36, .24, .08)); poly(c, [(890, 1000), (760, 960), (600, 1090), (430, 1170), (450, 1260), (700, 1290), (900, 1240)], (.40, .27, .09)); comp(s, 6)
s, c = new(); poly(c, [(560, 1130), (440, 1150), (330, 1190), (318, 1222), (420, 1240), (600, 1240)], (.86, .66, .40)); [poly(c, [(420 - i * 8, 1158 + i * 21), (330 - i * 5, 1186 + i * 18), (312, 1204 + i * 16), (330, 1212 + i * 16), (430, 1184 + i * 20)], (.88 - .03 * i, .68 - .03 * i, .42 - .03 * i)) for i in range(4)]; ell(c, 545, 1190, 85, 44, (.86, .66, .40), 1, -.2); comp(s, 3)
rng = np.random.default_rng(1); n = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 2) * .035; canvas = np.clip(canvas * (1 + n[..., None]), 0, 1)
cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mona.png"), (canvas * 255).astype(np.uint8))      # cairo is BGRA already
