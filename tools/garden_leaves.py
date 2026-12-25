"""Leaf sheet of chapter 8, drawn leaf by leaf: lemon, privet, linden, cherry, lilac, ivy, rose, beds.  /opt/bl/v/bin/python tools/garden_leaves.py [preview.jpg]
gd_leaf.webp: colour + cut-out, 4 x 4 cells (src/level/garden/flora.js: LEAF)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); C = 1024; SS = 2; S = C * SS; rng = np.random.default_rng(8); U = lambda a, b: a + (b - a) * rng.random()
col = lambda c, k=1.: tuple(int(np.clip(v * k, 0, 255)) for v in c[:3]) + (255,)
def new(): im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def taper(d, p, q, w0, w1, c): p, q = np.array(p, float), np.array(q, float); t = q - p; l = np.hypot(*t) + 1e-6; n = np.array([-t[1], t[0]]) / l; d.polygon([tuple(v * S) for v in (p + n * w0 / C, q + n * w1 / C, q - n * w1 / C, p - n * w0 / C)], fill=c)
def leaf(d, p, an, ln, wd, c, peak=.45, tip=1., gloss=.0, vein=1.18, teeth=0., heart=0.):  # one leaf with two halves, a midrib, side veins and a streak of light
    e = np.array([np.cos(an), np.sin(an)]); n = np.array([-e[1], e[0]]); t = np.linspace(0, 1, 19); w = np.sin(np.pi * t ** (np.log(.5) / np.log(peak))) ** (.75 + .35 * tip) * wd
    if heart: w = np.maximum(w, wd * heart * np.exp(-((t - .10) / .13) ** 2)); w[0] = 0
    if teeth: w[1:-1] += (np.arange(17) % 2) * wd * teeth
    b = U(-.10, .10) * ln; M = [p + e * ln * q + n * b * q * q for q in t]; A = [m + n * k for m, k in zip(M, w)]; B = [m - n * k for m, k in zip(M, w)]
    d.polygon([tuple(v * S) for v in A + B[::-1]], fill=col(c, .90)); d.polygon([tuple(v * S) for v in A + M[::-1]], fill=col(c, 1.12))
    if gloss: G = [m + n * k * .62 for m, k in zip(M, w)]; H = [m + n * k * .28 for m, k in zip(M, w)]; d.polygon([tuple(v * S) for v in G[4:14] + H[4:14][::-1]], fill=col([v + gloss * 255 for v in col(c, 1.12)[:3]]))
    d.line([tuple(v * S) for v in M[:-1]], fill=col(c, vein * 1.12), width=max(2, int(ln * 34)))
    for q in (4, 7, 10, 13):
        for s in (-1, 1): d.line([tuple(M[q] * S), tuple((M[min(18, q + 2)] + n * s * w[min(18, q + 2)] * .82) * S)], fill=col(c, vein), width=2)
def twig(k, up=.10, spread=.42, bark=(96, 78, 54), n=7, w=7):
    im, d = new(); tw = [((.5, 1.), (.5 + U(-.04, .04), up))]
    for i in range(n): y = .92 - i * (.80 - up) / n; s = -1 if (i + k) % 2 else 1; l = spread * (1 - .45 * i / n) * U(.82, 1.1); tw.append(((.5, y), (.5 + s * l, y - l * U(.35, .8))))
    for i, (a, b) in enumerate(tw): taper(d, a, b, w if i == 0 else w * .6, 1.6, col(bark, U(.85, 1.1)))
    return im, d, tw
def spray(k, cols, ln, asp, dens=30, extra=None, order=None, **o):
    lf = {q: o.pop(q) for q in list(o) if q in ('peak', 'tip', 'gloss', 'teeth', 'heart', 'vein')}; im, d, tw = twig(k, **o); its = []
    for a, b in tw:
        a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)); an = np.arctan2(*(b - a)[::-1])
        for i in range(int(L * dens)): t = U(.10, 1.03); its.append((U(0, 1), a + (b - a) * t, an + (1 if i % 2 else -1) * U(.25, 1.25) * (1.15 - .6 * t), ln * U(.72, 1.15)))
    its.sort(key=lambda q: q[0]); m = 0
    for z, p, an, l in its:
        if extra and m < len(extra) and z > extra[m][0]: extra[m][1](d, tw); m += 1
        c = cols[int(rng.integers(len(cols)))]; leaf(d, p, an, l, l * asp * U(.88, 1.1), np.array(c) * (.55 + .52 * z), **lf)
    for q in (extra or [])[m:]: q[1](d, tw)
    return im
def ball(d, p, rx, ry, c, an=0., nip=False):  # a fruit: shaded from the lower left to the upper right
    a = np.linspace(0, 6.283, 40); R = np.array([[np.cos(an), -np.sin(an)], [np.sin(an), np.cos(an)]]); sh = lambda k, o: [tuple(((np.array([np.cos(q) * rx * k * (1 + (.10 if nip and abs(np.sin(q)) < .22 else 0)), np.sin(q) * ry * k]) @ R.T) + p + np.array(o)) * S) for q in a]
    for i in range(9): k = 1 - i * .095; d.polygon(sh(k, (rx * .032 * i, -ry * .045 * i)), fill=col(c, .60 + i * .062))
    d.polygon(sh(.16, (rx * .34, -ry * .42)), fill=col([v + 60 for v in c]))
def lemons(n):
    def one(d, tw): a, b = tw[int(rng.integers(1, len(tw)))]; a, b = np.array(a), np.array(b); p = a + (b - a) * U(.35, .8); p[0] = np.clip(p[0], .14, .86); q = p + [U(-.01, .01), U(.07, .11)]; taper(d, p, q, 3, 2.4, (96, 116, 50, 255)); ball(d, q + [0, .05], .046 * U(.9, 1.1), .062 * U(.9, 1.1), (238, 192, 36), U(-.3, .3), True)
    return [(.35 + .6 * i / n, one) for i in range(n)]
def bloom(d, p, r, n, cp, cc, rot=0., cup=.55):
    for i in range(n): leaf(d, p, rot + i * 6.283 / n + U(-.1, .1), r, r * cup * .55, np.array(cp) * U(.84, 1.06), peak=.62, tip=.4, vein=1.03)
    [ball(d, p + r * .17 * np.array([np.cos(a), np.sin(a)]), r * .05, r * .05, cc) for a in np.arange(7) * .9]; ball(d, p, r * .11, r * .11, cc)
def rose(d, p, r, c):
    for j in range(5):
        k = 1 - j * .19
        for i in range(7 - j): a = i * 6.283 / (7 - j) + j * 1.1; q = p + r * k * .42 * np.array([np.cos(a), np.sin(a)]); ball(d, q, r * k * .52, r * k * .46, np.array(c) * (.74 + j * .085 + U(-.03, .03)), a)
LEM = [(62, 104, 34), (74, 118, 38), (52, 92, 32), (94, 132, 48)]; PRI = [(56, 88, 32), (66, 102, 36), (48, 78, 30), (84, 116, 44)]; LIN = [(108, 136, 48), (92, 124, 42), (136, 152, 58), (150, 150, 52)]; LIL = [(74, 112, 52), (86, 126, 58), (64, 100, 48)]; CHE = [(92, 118, 44), (120, 128, 48), (166, 104, 42), (178, 82, 40), (84, 108, 42)]; IVY = [(46, 78, 34), (58, 92, 40), (72, 104, 46)]; GRN = [(80, 116, 46), (96, 132, 52), (68, 102, 42)]
def privet(k, tips=False):  # a square full of small leaves, for the faces of a cut hedge
    im, d = new(); its = [(U(0, 1), np.array([U(.04, .96), U(.04, .96)])) for _ in range(1500)]; its.sort(key=lambda q: q[0])
    for z, p in its: e = min(p[0], 1 - p[0], p[1], 1 - p[1]); l = U(.040, .062); c = np.array(PRI[int(rng.integers(4))]) * (.30 + .85 * z ** 1.4); leaf(d, p, U(0, 6.283), l * (1 if e > .06 else .8), l * .27, c, gloss=.05 if z > .7 else 0)
    return im
def panicle(cp):
    def f(d, tw):
        for a, b in tw[:4]:
            b = np.array(b); e = np.array([b[0] - .5, -.55]); e /= np.hypot(*e); b = np.clip(b, .12, .88)
            its = sorted((U(0, 1), U(0, 1), U(-1, 1)) for _ in range(150))
            for z, t, s in its: q = b + e * (t * .20 - .05) + np.array([-e[1], e[0]]) * s * .060 * (1 - t) ** .7; c = np.array(cp[int(rng.integers(len(cp)))]) * (.62 + .46 * z); r = U(.0085, .0125); [ball(d, q + r * .8 * np.array([np.cos(a), np.sin(a)]), r * .62, r * .62, c) for a in U(0, 1.5) + np.arange(4) * 1.571]
    return f
def border(kind):
    im, d = new(); P = [(204, 60, 48), (236, 196, 214), (120, 96, 190), (238, 178, 52)][kind]
    for k in range(17):
        x = U(.16, .84); t = np.array([np.clip(x + U(-.16, .16), .08, .92), U(.10, .56)]); m = np.array([(x + t[0]) / 2, .66]); taper(d, (x, 1.), m, 3.4, 3, col(GRN[k % 3], .8)); taper(d, m, t, 3, 2, col(GRN[k % 3]))
        for j in range(5): y = U(.56, .97); leaf(d, np.array([x + U(-.03, .03), y]), U(-2.9, -.2), U(.09, .17), U(.018, .034), np.array(GRN[int(rng.integers(3))]) * U(.6, 1.05), peak=.5)
        if kind == 2: [ball(d, t + [U(-.012, .012), j * .0115], .010 * U(.7, 1.1), .012, np.array(P) * U(.7, 1.2)) for j in range(17)]
        elif kind == 1: [bloom(d, np.clip(t + [U(-.05, .05), U(-.035, .035)], .04, .96), .024, 5, np.array(P) * U(.85, 1.05), (210, 190, 90), U(0, 3)) for _ in range(9)]
        else: bloom(d, t, U(.046, .066), 11 if kind == 3 else 6, np.array(P) * U(.85, 1.08), (150, 92, 30) if kind == 3 else (230, 200, 80), U(0, 3), .42 if kind == 3 else .9)
    return im
def ivy():
    im, d = new()
    for k in range(8): x = .10 + k * .115; P = [np.array([x + .03 * np.sin(t * 9 + k), t]) for t in np.linspace(0, U(.7, 1.), 24)]; [taper(d, a, b, 3, 3, col((92, 74, 52))) for a, b in zip(P, P[1:])]
    its = sorted(((U(0, 1), np.array([U(.05, .95), U(.02, .97) ** 1.15])) for _ in range(380)), key=lambda q: q[0])
    for z, p in its:
        if p[1] > .62 + .3 * np.sin(p[0] * 9) and U(0, 1) < .7: continue
        an = U(1.1, 2.0); l = U(.055, .085); c = np.array(IVY[int(rng.integers(3))]) * (.48 + .62 * z); [leaf(d, p, an + s, l * k, l * .22 * k, c, vein=1.35) for s, k in ((-1.1, .72), (1.1, .72), (-.55, .86), (.55, .86), (0, 1.))]
    return im
def climb():
    im = spray(2, GRN, .095, .33, 34, extra=[(.4 + .06 * i, lambda d, tw: rose(d, np.array([U(.16, .84), U(.14, .82)]), U(.044, .066), (224, 142, 146) if rng.random() < .75 else (238, 214, 200))) for i in range(9)], teeth=.05, n=9); return im
def grassy():  # long soft blades and seed heads, for edges and the stream
    im, d = new()
    for k in range(60): x = U(.2, .8); q = np.array([np.clip(x + U(-.32, .32), .03, .97), U(.06, .6)]); m = np.array([x * .7 + q[0] * .3, .55 + q[1] * .2]); c = np.array([(112, 138, 52), (134, 146, 66), (92, 124, 46)][k % 3]) * U(.62, 1.12); taper(d, (x, 1.), m, 4.4, 3.6, col(c)); taper(d, m, q, 3.6, .6, col(c, 1.1))
    return im
def fit(im, k=.92):  # the twig's foot stays on the lower edge, the tips keep clear of the others
    n = int(S * k); o = Image.new('RGBA', (S, S), (0, 0, 0, 0)); o.paste(im.resize((n, n), Image.LANCZOS), ((S - n) // 2, S - n)); return o
cells = [spray(0, LEM, .135, .24, 30, extra=lemons(5), gloss=.07, tip=.8), spray(1, LEM, .135, .24, 32, extra=lemons(2), gloss=.07, tip=.8), privet(0), privet(1),
         spray(0, LIN, .12, .43, 30, heart=.75, teeth=.05), spray(1, LIN, .12, .43, 32, heart=.75, teeth=.05), spray(0, CHE, .115, .24, 32, teeth=.05), spray(1, CHE, .115, .24, 30, teeth=.05),
         spray(0, LIL, .125, .36, 26, heart=.8, extra=[(.9, panicle([(168, 134, 206), (190, 156, 220), (146, 108, 188)]))]), spray(1, LIL, .125, .36, 28, heart=.8, extra=[(.9, panicle([(226, 220, 236), (240, 236, 244), (206, 196, 222)]))]), ivy(), climb(), border(0), border(1), border(2), border(3)]
def bleed(im):  # colour runs on under the cut-out, so that no dark rim shows
    im = im.resize((C, C), Image.LANCZOS); a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; acc, w = a[..., :3] * al, al.copy(); o = np.where(al > .5, a[..., :3], 0); done = al > .5
    for s in (2, 5, 12, 40): B, W = blur(acc, (s, s, 0)), blur(w, (s, s, 0)); ok = (W > .004) & ~done; o = np.where(ok, B / np.maximum(W, 1e-4), o); done = done | ok
    o = np.where(done, o, np.array((80, 104, 44.))); return Image.fromarray(np.concatenate([o, a[..., 3:]], -1).clip(0, 255).astype(np.uint8), 'RGBA')
cells = [fit(im) if i not in (2, 3, 10) else im for i, im in enumerate(cells)]; sheet = Image.new('RGBA', (4 * C, 4 * C)); [sheet.paste(bleed(im), (i % 4 * C, i // 4 * C)) for i, im in enumerate(cells)]; arr = np.asarray(sheet)
for d, s in (('hd/textures', 4096), ('mobile/textures', 1536)): im = Image.merge('RGBA', [Image.fromarray(arr[..., k]).resize((s, s), Image.LANCZOS) for k in range(4)]); p = f'{ROOT}/{d}/gd_leaf.webp'; im.save(p, quality=82, alpha_quality=80, method=4, exact=True); print(s, os.path.getsize(p) // 1024, 'KB')
if len(sys.argv) > 1: bg = Image.new('RGBA', sheet.size, (120, 140, 160, 255)); bg.alpha_composite(sheet); bg.convert('RGB').resize((1500, 1500), Image.LANCZOS).save(sys.argv[1])
