# The painted ceilings of the Terminus: a night sky with trains among the stars. mt_sky (the hall, 60 x 24.4 m) and mt_nave (one long aisle, 20.9 x 45.2 m, seen again mirrored over the other).
# rgb = paint, alpha = 1 - gold leaf. run: /opt/bl/v/bin/python tools/blender/mt_sky.py [sky nave]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from in_tex import *
import math
def field(w, h, b, lo, ax=1, ay=1): k = 4; return np.asarray(Image.fromarray(u(spec(b, lo, 1e9, ax, ay, h // k, w // k)).astype(np.float32)).resize((w, h), Image.BICUBIC))
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
class Sky:
    def __init__(s, w, h, ppm, seed):  # w, h pixels at 2x
        s.w, s.h, s.k = w, h, ppm; s.r = np.random.default_rng(seed); s.paint = Image.new('RGBA', (w, h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.paint); s.gold = Image.new('L', (w, h), 0); s.g = ImageDraw.Draw(s.gold); s.glow = Image.new('RGB', (w // 8, h // 8)); s.gl = ImageDraw.Draw(s.glow)
    def P(s, q): return [(x * s.k, y * s.k) for x, y in q]
    def line(s, q, w, gold=True, c=None): (s.g if gold else s.d).line(s.P(q), fill=255 if gold else c, width=max(1, int(w * s.k)), joint='curve')
    def disc(s, x, y, r, c=None, gold=False, w=None):
        b = [(x - r) * s.k, (y - r) * s.k, (x + r) * s.k, (y + r) * s.k]; (s.g if gold else s.d).ellipse(b, fill=(255 if gold else c) if w is None else None, outline=(255 if gold else c) if w else None, width=int((w or 0) * s.k))
    def star(s, x, y, r, n=4, rot=0., thin=.16):
        q = []
        for i in range(n * 2): a = rot + i * math.pi / n; q.append((x + math.cos(a) * r * (1 if i % 2 == 0 else thin), y + math.sin(a) * r * (1 if i % 2 == 0 else thin)))
        s.g.polygon(s.P(q), fill=255)
    def halo(s, x, y, r, c, n=9):
        for i in range(n, 0, -1):
            q = r * i / n; f = (1 - i / (n + 1)) ** 1.6; s.gl.ellipse([(x - q) * s.k / 8, (y - q) * s.k / 8, (x + q) * s.k / 8, (y + q) * s.k / 8], fill=tuple(int(v * f) for v in c))
    # a deco cloud: stacked arcs with a gold rim
    def cloud(s, x, y, r, n=3, fl=1, c=('#2a5468', '#3a6a78', '#1d4358')):
        for i in range(n):
            cx, rr = x + fl * i * r * 1.15, r * (1 - .18 * abs(i - (n - 1) / 2))
            for j in range(4): q = rr * (1 - j * .22); b = [(cx - q) * s.k, (y - q) * s.k, (cx + q) * s.k, (y + q) * s.k]; col = tuple(int(v * 255) for v in hx(c[j % 3])); s.d.pieslice(b, 180, 360, fill=(*col, 235)); s.g.arc(b, 180, 360, fill=190, width=max(2, int(.028 * s.k)))
        s.line([(x - r, y), (x + fl * (n - 1) * r * 1.15 + fl * r, y)], .03)
    # a train on a curve. path: function t -> (x, y); cars along it from its end
    def train(s, path, L=6.4, cars=3, hue='#a8322c', cream='#a9713c', wd=.92):
        T = np.linspace(0, 1, 900); Q = np.array([path(t) for t in T]); acc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); at = lambda d: np.array([np.interp(d, acc, Q[:, 0]), np.interp(d, acc, Q[:, 1])]); tot = acc[-1]
        nrm = np.gradient(Q, axis=0); nrm = np.stack([-nrm[:, 1], nrm[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
        for e in (wd * .62, wd * .80): s.line([tuple(p) for p in (Q + nrm * e)[::6]], .035)
        for i in range(0, 900, 11): s.line([tuple(Q[i] + nrm[i] * wd * .56), tuple(Q[i] + nrm[i] * wd * .88)], .05)
        end = tot * .80
        for c in range(cars):
            d1 = end - c * (L * 1.04); d0 = d1 - L; m = 26; top, bot = [], []
            for i in range(m + 1):
                f = i / m; d = d0 + (d1 - d0) * f; p = at(d); q = at(d + .05) - at(d - .05); q /= np.linalg.norm(q) + 1e-9; n = np.array([-q[1], q[0]]); nose = 1.0
                if c == 0 and f > .70: nose = math.sqrt(max(0, 1 - ((f - .70) / .30) ** 2)) * .93 + .07
                if c == cars - 1 and f < .16: nose = math.sqrt(max(0, 1 - ((.16 - f) / .16) ** 2)) * .8 + .2
                top.append(p - n * wd / 2 * nose + n * (wd / 2) * (1 - nose) * .7); bot.append(p + n * wd / 2)
            rgb = lambda h: (*[int(v * 255) for v in hx(h)], 255); s.d.polygon(s.P(top + bot[::-1]), fill=rgb(hue)); s.d.polygon(s.P([t * .72 + b * .28 for t, b in zip(top, bot)] + [t * .28 + b * .72 for t, b in zip(top, bot)][::-1]), fill=rgb(cream)); s.line([tuple(p) for p in top], .045); s.line([tuple(p) for p in bot], .045); [s.line([tuple(t * k + b * (1 - k)) for t, b in zip(top, bot)], .022) for k in (.72, .28)]
            for i in range(9):
                f0 = .07 + i * .093; f1 = f0 + .066
                if c == 0 and f1 > .86 or c == cars - 1 and f0 < .1: continue
                def pt(f, k): j = f * m; a = min(int(j), m - 1); t = top[a] + (top[a + 1] - top[a]) * (j - a); b = bot[a] + (bot[a + 1] - bot[a]) * (j - a); return tuple(t * k + b * (1 - k))
                w_ = [pt(f0, .66), pt(f1, .66), pt(f1, .40), pt(f0, .40)]; s.d.polygon(s.P(w_), fill=(255, 226, 150, 255)); cx, cy = np.mean(w_, 0); s.halo(cx, cy, .7, (24, 15, 5), 5)
        p = at(end - .1); q = at(end + .1) - at(end - .1); q /= np.linalg.norm(q); n = np.array([-q[1], q[0]]); s.halo(p[0], p[1], 1.5, (110, 84, 40))
        [s.line([tuple(p + q * .3), tuple(p + q * (4.5 - abs(e) * 1.6) + n * e)], .022) for e in (-.9, -.45, 0, .45, .9)]
        for k in range(46): f = s.r.random() ** 1.3; o = at(max(0, end - cars * L * 1.04 - f * 7)) + s.r.normal(0, .12 + f * .5, 2); s.star(o[0], o[1], s.r.uniform(.05, .17) * (1.2 - f * .6), 4, s.r.random() * 2)
    # constellations drawn like a map of lines: 45 degrees only, a ring for every stop
    def lines(s, x, y, n, step, w=.035, big=.13):
        q = [(x, y)]; a = s.r.integers(8)
        for i in range(n): a = (a + s.r.choice([-1, 0, 0, 1])) % 8; l = step * s.r.uniform(.6, 1.3); x += math.cos(a * math.pi / 4) * l; y += math.sin(a * math.pi / 4) * l; q.append((x, y))
        s.line(q, w)
        for i, (px, py) in enumerate(q):
            if i % 3 == 0: s.star(px, py, big * 3.0, 8, 0, .3)
            else: s.disc(px, py, big, gold=True); s.disc(px, py, big * .55, (232, 224, 200, 255)); s.g.ellipse([(px - big * .5) * s.k, (py - big * .5) * s.k, (px + big * .5) * s.k, (py + big * .5) * s.k], fill=0)
    def done(s, name, out, edge, q=40):  # edge(x, y in metres) -> 0 at the crown .. 1 where the vault springs
        w, h = s.w, s.h; W2, H2 = w // 2, h // 2; Y, X = np.mgrid[:H2, :W2]; X, Y = X / s.k * 2, Y / s.k * 2; e = edge(X, Y); n1, n2, st = (np.asarray(Image.fromarray(f).resize((W2, H2))) for f in (field(W2, H2, 1.7, 2), field(W2, H2, 1.2, 9), field(W2, H2, .9, 12, 1, 5)))
        F = lambda *a: np.asarray(Image.fromarray(field(W2, H2, *a)).resize((W2, H2))); deep, mid_, low, hor = hx('#0c1638'), hx('#123058'), hx('#17546a'), hx('#4f8a84'); a = mix(np.ones((H2, W2, 3)) * deep, np.ones((H2, W2, 3)) * mid_, ss(.1, .55, e + (n1 - .5) * .5)); a = mix(a, low, ss(.45, .88, e + (n1 - .5) * .3)); a = mix(a, hor, ss(.80, 1.04, e + (n1 - .5) * .16) * .8); a *= (1 + (st - .5) * .34 + (n2 - .5) * .20)[..., None]
        milk = np.exp(-((n1 - .5) / .055) ** 2) * ss(.9, .3, e); a = mix(a, a + hx('#4a6a9a') * .55, milk * .55 * (.5 + n2)); dust = np.random.default_rng(7).random((H2, W2)); a = a + (dust > .9990)[..., None] * hx('#dfe6ea') * .75 * (.4 + milk[..., None])
        p = np.asarray(s.paint.resize((W2, H2), Image.LANCZOS)).astype(float) / 255; a = mix(a, p[..., :3] * (.86 + .28 * st[..., None]), p[..., 3]); gl = np.asarray(s.glow.resize((W2, H2), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))).astype(float) / 255; a = a + gl * 1.15
        g = np.asarray(s.gold.resize((W2, H2), Image.LANCZOS)).astype(float) / 255; worn = ss(.90, .72, n2 * .6 + F(.6, 30) * .4); g = g * (.45 + .55 * worn); a = mix(a, mix(np.ones_like(a) * hx('#d79b3c'), np.ones_like(a) * hx('#ffd98a'), n2), g)
        # thirty years of damp, and plaster that has let go
        f1, f2, ix = cells(500, 1024); cr = np.tile(ss(1.5, .3, f2 - f1), (H2 // 1024 + 1, W2 // 1024 + 1))[:H2, :W2] * ss(.70, .86, n1); a = mix(a, a * .42, cr * .7); damp = ss(.80, .97, F(2., 3)); a = mix(a, a * hx('#a08a68') + .035, damp * .6); ring = np.exp(-((damp - .4) / .12) ** 2); a = mix(a, np.ones_like(a) * hx('#b9ad92') * .8, ring * .30); lost = ss(.984, .989, F(1.5, 4)) * (1 - p[..., 3] * .85); a = mix(a, hx('#a79c86') * (.75 + .4 * st[..., None]), lost); g = g * (1 - lost); print(name, 'mean', a.mean((0, 1))); a = np.asarray(a, np.float32)
        im = np.concatenate([np.clip(a, 0, 1), 1 - g[..., None] * .92], -1); Image.fromarray((im * 255 + .5).astype('u1'), 'RGBA').resize(out, Image.LANCZOS).save(f'{OUT}/mt_{name}.webp', alpha_quality=30, quality=q, method=6, exact=True); print(name, os.path.getsize(f'{OUT}/mt_{name}.webp') // 1024, 'KB')
def scatter(s, W, H, n, big):
    for i in range(n): x, y = s.r.random() * W, s.r.random() * H; r = .05 + .20 * s.r.random() ** 4; s.star(x, y, r * 1.7, 4 if s.r.random() < .7 else 8, s.r.random() * .3, .2) if r > .07 else s.disc(x, y, r * .45, gold=True)
    for i in range(big): x, y = s.r.random() * W, s.r.random() * H; r = s.r.uniform(.35, .62); s.star(x, y, r, 8, 0, .24); s.star(x, y, r * .62, 8, math.pi / 8, .3); s.halo(x, y, r * 2.4, (26, 26, 22))
def border(s, W, H, sides):  # stepped gold band where the vault meets the wall
    for k in sides:
        for a, e in ((.18, .10), (.38, .04), (.95, .05)): s.line({'t': [(0, a), (W, a)], 'b': [(0, H - a), (W, H - a)], 'l': [(a, 0), (a, H)], 'r': [(W - a, 0), (W - a, H)]}[k], e)
        L_ = W if k in 'tb' else H; n = int(L_ / .62)
        for i in range(n): c = (i + .5) * L_ / n; f = lambda u_, v_: {'t': (c + u_, v_), 'b': (c + u_, H - v_), 'l': (v_, c + u_), 'r': (W - v_, c + u_)}[k]; s.g.polygon(s.P([f(-.24, .44), f(0, .90), f(.24, .44)]), outline=255, width=max(2, int(.03 * s.k))); s.disc(*f(0, .60), .045, gold=True)
def sky():
    W, H = 60., 24.4; k = 96.; s = Sky(int(W * k), int(H * k), k, 11); rot = lambda cx, cy, r, a0, a1: (lambda t: (cx + r * math.cos(a0 + (a1 - a0) * t), cy + r * math.sin(a0 + (a1 - a0) * t)))
    # the moon in the middle, rings of stations round it, the clock stands right below
    scatter(s, W, H, 900, 26); s.halo(30, 12.2, 7.5, (74, 76, 66), 14); [s.disc(30, 12.2, r, gold=True, w=.05) for r in (3.3, 4.1, 5.3)]; s.g.ellipse([(30 - 2.6) * k, (12.2 - 2.6) * k, (30 + 2.6) * k, (12.2 + 2.6) * k], fill=0); s.disc(30, 12.2, 2.7, (226, 218, 192, 255)); s.disc(30, 12.2, 2.72, gold=True, w=.09)
    for x, y, r in ((29.1, 11.3, .55), (30.9, 12.9, .75), (29.6, 13.5, .34), (31.2, 11.2, .30), (30.1, 12.1, .22)): s.disc(x, y, r, (196, 188, 166, 255)); s.disc(x + .06, y + .05, r * .82, (210, 203, 180, 255))
    for i in range(12): a = i * math.pi / 6; s.star(30 + 4.7 * math.cos(a), 12.2 + 4.7 * math.sin(a), .40 if i % 3 == 0 else .22, 8, 0, .3); s.line([(30 + 3.3 * math.cos(a), 12.2 + 3.3 * math.sin(a)), (30 + 4.1 * math.cos(a), 12.2 + 4.1 * math.sin(a))], .035)
    for i in range(48): a = i * math.pi / 24; r = 6.6 if i % 2 else 7.6; s.line([(30 + 5.3 * math.cos(a), 12.2 + 5.3 * math.sin(a)), (30 + r * math.cos(a), 12.2 + r * math.sin(a))], .03)
    for x, y in ((5, 6), (12, 19), (17, 4.6), (44, 4.4), (49, 19.6), (55, 8.5), (22, 20.4), (38, 20)): s.lines(x, y, 7, 1.7)
    for x, y, r in ((3, 22.6, 1.2), (15, 23, .95), (24, 22.9, .8), (41, 23, 1.0), (53, 22.7, 1.25)): s.cloud(x, y, r)
    s.train(lambda t: (2 + 25 * t, 15.5 - 6.4 * math.sin(t * 2.3) + 1.5 * t), 4.9, 3); s.train(lambda t: (58 - 25 * t, 9.2 + 6.0 * math.sin(t * 2.3)), 4.9, 3, '#1f5a50'); s.train(rot(30, 12.2, 9.6, 3.5, 5.6), 3.2, 3, '#b8862e', wd=.72)
    border(s, W, H, 'tb'); s.done('sky', (3072, 1249), lambda X, Y: np.abs(Y - H / 2) / (H / 2))
def nave():
    W, H = 20.9, 45.2; k = 112.; s = Sky(int(W * k), int(H * k), k, 23); scatter(s, W, H, 1000, 26)
    for x, y in ((4, 5), (15, 13), (5, 22), (15.6, 28), (4.4, 38), (14, 41), (10.5, 2.5)): s.lines(x, y, 8, 1.8)
    s.train(lambda t: (5.6 + 2.6 * math.sin(t * 3.4 + .4), 44 - 41 * t), 6.6, 4); s.train(lambda t: (15.9 - 2.6 * math.sin(t * 3.0 + .2), 1.5 + 36 * t), 6.0, 3, '#1f5a50') # two long trains passing
    s.halo(10.4, 22.4, 3.6, (60, 58, 46), 12); [s.disc(10.4, 22.4, r, gold=True, w=w) for r, w in ((1.75, .08), (2.1, .035), (2.5, .035))]; s.disc(10.4, 22.4, 1.7, (214, 160, 74, 255)); [s.disc(10.4, 22.4, 1.7 * f, gold=True, w=.03) for f in (.72, .4)]
    for i in range(32): a = i * math.pi / 16; r = 3.6 if i % 2 else 3.0; s.line([(10.4 + 2.5 * math.cos(a), 22.4 + 2.5 * math.sin(a)), (10.4 + r * math.cos(a), 22.4 + r * math.sin(a))], .035)
    border(s, W, H, 'lr'); s.done('nave', (1420, 3072), lambda X, Y: np.abs(X - W / 2) / (W / 2))
if __name__ == '__main__': todo = sys.argv[1:] or ['sky', 'nave']; 'sky' in todo and sky(); 'nave' in todo and nave()
