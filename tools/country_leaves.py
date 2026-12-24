"""Leaf sheet for the open country: pine twigs, birch sprays, fern, reed, flowers, drawn needle by needle and leaf by leaf.  python tools/country_leaves.py
mc4_leaf.webp: colour + cut-out. 4 columns x 4 rows; the cells are listed in src/level/country/flora.js (CELL)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); C = 1024; SS = 2; rng = np.random.default_rng(4); U = lambda a, b: a + (b - a) * rng.random()
def col(c, k=1.): return tuple(int(np.clip(v * k, 0, 255)) for v in c) + (255,)
def new(): im = Image.new('RGBA', (C * SS, C * SS), (0, 0, 0, 0)); return im, ImageDraw.Draw(im), C * SS
def taper(d, p, q, w0, w1, c):
    w0, w1 = w0 * SS, w1 * SS
    p, q = np.array(p, float), np.array(q, float); t = q - p; l = np.hypot(*t) + 1e-6; n = np.array([-t[1], t[0]]) / l; d.polygon([tuple(p + n * w0 / 2), tuple(q + n * w1 / 2), tuple(q - n * w1 / 2), tuple(p - n * w0 / 2)], fill=c)
def pine(old):
    im, d, S = new(); stems = [((.5, 1.0), (.5, .10), 1.)]
    for k in range(15): y = .93 - k * .054; s = -1 if k % 2 else 1; l = .42 * (1 - .62 * k / 15) * U(.82, 1.1); stems.append(((.5, y), (.5 + s * l, y - l * U(.45, .75)), .7))
    items = []
    for (a, b, w) in stems:
        a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)); n = int(L * 400); ang = np.arctan2(*(b - a)[::-1]); taper(d, a * S, b * S, 11 * w, 4, col((92, 66, 44), U(.8, 1.1)))
        for i in range(n): t = U(.05, 1.02); p = a + (b - a) * t; s = rng.choice((-1, 1)); an = ang + s * U(.35, 1.05) * (1 - .45 * t); ln = U(.062, .100) * (1 - .25 * t); items.append((U(0, 1), p, an, ln, t))
    items.sort(key=lambda i: i[0])
    for z, p, an, ln, t in items: b = .52 + .62 * z; c = (74, 98, 42) if not old else (92, 100, 46); c = c if rng.random() > .05 else (132, 104, 52); q = p + ln * np.array([np.cos(an), np.sin(an)]); m = p + ln * .5 * np.array([np.cos(an + .06), np.sin(an + .06)]); taper(d, p * S, m * S, 3.4, 3.6, col(c, b)); taper(d, m * S, q * S, 3.6, .9, col(c, b * 1.16))
    return im
def leafshape(d, S, p, an, ln, wd, c, vein):
    e = np.array([np.cos(an), np.sin(an)]); n = np.array([-e[1], e[0]]); ts = np.linspace(0, 1, 15); w = np.sin(np.pi * ts ** .72) * (1 - .25 * ts) * wd; w[1:-1] += (np.arange(13) % 2) * wd * .07; A = [p + e * ln * t + n * k for t, k in zip(ts, w)]; B = [p + e * ln * t - n * k for t, k in zip(ts, w)]
    d.polygon([tuple(v * S) for v in A + B[::-1]], fill=c); d.polygon([tuple(v * S) for v in A + [p + e * ln * t for t in ts[::-1]]], fill=col(c[:3], 1.13)); d.line([tuple(p * S), tuple((p + e * ln * .92) * S)], fill=vein, width=4)
    for t in (.25, .42, .58, .72):
        for s in (-1, 1): a = p + e * ln * t; d.line([tuple(a * S), tuple((a + e * ln * .15 + n * s * wd * .62) * S)], fill=vein, width=2)
def birch(k0):
    im, d, S = new(); tw = [((.5, 1.0), (.5 + U(-.05, .05), .22))]
    for k in range(6): y = .86 - k * .115; s = -1 if k % 2 else 1; l = U(.24, .36) * (1 - .07 * k); tw.append(((.5, y), (.5 + s * l, y - l * U(.3, .8))))
    its = []
    for a, b in tw:
        a, b = np.array(a), np.array(b); taper(d, a * S, b * S, 6, 2, col((86, 58, 42))); L = np.hypot(*(b - a)); an = np.arctan2(*(b - a)[::-1])
        for i in range(int(L * 34)): t = U(.12, 1.04); its.append((U(0, 1), a + (b - a) * t, an + rng.choice((-1, 1)) * U(.4, 1.5), U(.075, .115)))
    its.sort(key=lambda i: i[0])
    for z, p, an, ln in its: c = np.array([(118, 142, 44), (98, 130, 40), (142, 152, 50)][rng.integers(3)]) * (.62 + .48 * z); taper(d, p * S, (p + .02 * np.array([np.cos(an), np.sin(an)])) * S, 3, 2, col((120, 110, 60))); leafshape(d, S, p + .018 * np.array([np.cos(an), np.sin(an)]), an, ln, ln * .36, col(c), col(c, 1.3))
    return im
def fern(dry):
    im, d, S = new(); base = (104, 132, 44) if not dry else (150, 104, 52); taper(d, (.5 * S, S), (.5 * S, .05 * S), 9, 2, col((96, 86, 44)))
    for k in range(19):
        t = k / 19; y = .90 - t ** .92 * .86; l = .45 * (1 - t) ** .82 * min(1, .55 + t * 3.2) + .012
        for s in (-1, 1):
            a = np.array([.5, y]); an = .30 + .45 * t; e = np.array([s * np.cos(an), -np.sin(an)]); taper(d, a * S, (a + e * l) * S, 4, 1.4, col(base, .8))
            nl = 7 + int(l * 26)
            for j in range(nl): u = (j + .5) / nl; q = a + e * l * u; w = .050 * (1 - u * .80) * (.45 + l * 1.5); c = col(base, U(.72, 1.18)); [leafsimple(d, S, q, np.arctan2(e[1], e[0]) + v * 1.15, w, c) for v in (-1, 1)]
    return im
def leafsimple(d, S, p, an, ln, c): e = np.array([np.cos(an), np.sin(an)]); n = np.array([-e[1], e[0]]); d.polygon([tuple(p * S), tuple((p + e * ln * .45 + n * ln * .22) * S), tuple((p + e * ln) * S), tuple((p + e * ln * .45 - n * ln * .22) * S)], fill=c)
def reed():
    im, d, S = new()
    for k in range(15):
        x = U(.18, .82); q = np.array([x + U(-.16, .16), U(.03, .35)]); c = (142, 132, 74) if rng.random() < .55 else (110, 128, 58); b = U(.7, 1.15); m = np.array([(x + q[0]) / 2 + U(-.02, .02), .55]); taper(d, (x * S, S), m * S, 7, 5.5, col(c, b)); taper(d, m * S, q * S, 5.5, 1.5, col(c, b * 1.1))
        for j in range(3): y = U(.4, .85); a = np.array([x + (m[0] - x) * (1 - y) * 2, y]); s = rng.choice((-1, 1)); e = a + np.array([s * U(.10, .24), -U(.14, .3)]); h = (a + e) / 2 + np.array([s * .02, -.05]); taper(d, a * S, h * S, 6, 7, col(c, b)); taper(d, h * S, e * S, 7, 1, col(c, b * 1.12))
        if rng.random() < .7:
            for j in range(80): p = q + np.array([U(-.022, .022), U(-.02, .13)]) ; leafsimple(d, S, p, -np.pi / 2 + U(-.7, .7), U(.018, .04), col((132, 100, 70), U(.7, 1.25)))
    return im
def flowers(kind):
    im, d, S = new()
    for k in range(9):
        x = U(.25, .75); q = np.array([U(.10, .90), U(.10, .5)]); taper(d, (x * S, S), ((x + q[0]) / 2 * S, .62 * S), 4, 4, col((92, 122, 44))); taper(d, ((x + q[0]) / 2 * S, .62 * S), q * S, 4, 3, col((102, 132, 50)))
        for j in range(2): p = np.array([x + (q[0] - x) * .4, U(.65, .9)]); leafshape(d, S, p, U(-2.6, -.5), U(.07, .12), .014, col((92, 126, 46), U(.8, 1.1)), col((130, 150, 80)))
        pc = [(236, 232, 214), (232, 196, 52), (140, 110, 196)][kind]; r = U(.035, .052) * (.7 if kind == 2 else 1); n = 11 if kind != 2 else 7; o = U(0, 1)
        for j in range(n): an = o + j * 2 * np.pi / n; leafshape(d, S, q, an, r, r * .20, col(pc, U(.86, 1.05)), col(pc, .9))
        d.ellipse([*((q - r * .27) * S), *((q + r * .27) * S)], fill=col((206, 152, 34) if kind != 1 else (150, 104, 26)))
    return im
def dead():
    im, d, S = new()
    def g(p, an, l, w, n):
        q = p + l * np.array([np.cos(an), np.sin(an)]); taper(d, p * S, q * S, w, w * .6, col((116, 98, 80), U(.7, 1.1)))
        if n: [g(p + (q - p) * U(.45, 1), an + s * U(.25, .8), l * U(.5, .75), w * .55, n - 1) for s in (-1, 1, rng.choice((-1, 1)))]
    g(np.array([.5, 1.]), -np.pi / 2, .42, 14, 4); return im
cells = [pine(0), pine(0), pine(1), pine(1), birch(0), birch(1), birch(2), birch(3), fern(0), fern(0), fern(1), reed(), flowers(0), flowers(1), flowers(2), dead()]
# colour bleeds out under the cut so that far away no dark edge appears; coverage is kept in the smaller sizes by the cut in flora.js
def blur(x, r):
    for _ in range(3): # three box blurs are as good as a round one
        for ax in (0, 1): p = np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode='edge').cumsum(ax, dtype=np.float64); n = x.shape[ax]; x = ((np.take(p, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(p, range(0, n), ax)) / (2 * r + 1)).astype(np.float32)
    return x
def bleed(im):
    a = np.asarray(im, np.float32); al = a[..., 3:] / 255; h = C; f = lambda x: x.reshape(h, SS, h, SS, -1).mean((1, 3)); acc, w = f(a[..., :3] * al), f(al); al = w; rgb = acc / np.maximum(w, 1e-4); a = np.concatenate([rgb, al * 255], -1); out, ow = acc.copy(), w.copy()
    for r in (2, 6, 18, 60): f = np.clip(1 - ow, 0, 1); ba, bw = blur(acc, r), blur(w, r); k = f * (bw > 1e-4); out += ba / np.maximum(bw, 1e-4) * k; ow += k
    rgb = np.where(al > .999, rgb, out / np.maximum(ow, 1e-3)); m = (acc.sum((0, 1)) / w.sum()); rgb = np.where(ow > .5, rgb, m); return Image.fromarray(np.uint8(np.clip(np.concatenate([rgb, a[..., 3:]], -1), 0, 255)))
# birch bark: pale paper with dark cross marks and rough black patches
def bark():
    n = 1024; im = Image.new('RGB', (n, n), (206, 200, 188)); d = ImageDraw.Draw(im); H = Image.new('L', (n, n), 150); e = ImageDraw.Draw(H)
    for k in range(900): x, y = U(0, n), U(0, n); w = U(20, 190); b = U(.86, 1.08); [d.line([(x + o, y), (x + w + o, y + U(-3, 3))], fill=tuple(int(min(255, v * b)) for v in (210, 200, 184)), width=int(U(1, 7))) for o in (0, -n)]
    for k in range(420): x, y, w, h = U(0, n), U(0, n), U(8, 80) * U(.4, 1), U(1.5, 5); c = int(U(38, 92)); [(d.ellipse([x + o, y, x + w + o, y + h], fill=(c, int(c * .9), int(c * .8))), e.ellipse([x + o, y, x + w + o, y + h], fill=80)) for o in (0, -n)]
    for k in range(9):
        cx, cy = U(0, n), U(0, n)
        for j in range(150): x, y = cx + rng.normal(0, 46), cy + rng.normal(0, 24) - abs(rng.normal(0, 10)); r = U(3, 15); c = int(U(22, 62)); [(d.ellipse([x + o, y - r * .5, x + r * 2 + o, y + r * .5], fill=(c, int(c * .92), int(c * .85))), e.ellipse([x + o, y - r * .5, x + r * 2 + o, y + r * .5], fill=int(U(60, 220)))) for o in (0, -n, n)]
    im, H = im.filter(ImageFilter.GaussianBlur(.8)), np.asarray(H.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255; gx, gy = np.roll(H, -1, 1) - np.roll(H, 1, 1), np.roll(H, -1, 0) - np.roll(H, 1, 0); N = np.stack([-gx * 3, gy * 3, np.ones_like(H)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); return im, Image.fromarray(np.uint8(N * 127 + 128))
import sys; ph = Image.open((sys.argv + ['/home/user/hd_src/ph'])[1] + '/pine_bark/diff.jpg'), Image.open((sys.argv + ['/home/user/hd_src/ph'])[1] + '/pine_bark/nor.jpg')
for name, (a, b) in (('birch', bark()), ('pine', ph)):
    for d, z in (('hd/textures', 1024), ('textures', 512)): [im.convert('RGB').resize((z, z), Image.LANCZOS).save(f'{ROOT}/{d}/mc4_{name}_{k}.webp', quality=84, method=5) for k, im in (('a', a), ('n', b))]
sheet = Image.new('RGBA', (4096, 4096)); [sheet.paste(bleed(im), (i % 4 * 1024, i // 4 * 1024)) for i, im in enumerate(cells)]
for d, s in (('hd/textures', 4096), ('textures', 1536)):
    arr = np.asarray(sheet); im = Image.merge('RGBA', [Image.fromarray(arr[..., k]).resize((s, s), Image.LANCZOS) for k in range(4)]); p = f'{ROOT}/{d}/mc4_leaf.webp'; im.save(p, quality=82, alpha_quality=80, method=4, exact=True); print(s, os.path.getsize(p) // 1024, 'KB')
bg = Image.new('RGBA', sheet.size, (120, 140, 160, 255)); bg.alpha_composite(sheet); bg.convert('RGB').resize((1400, 1400)).save('/tmp/claude-0/s/231039325608/scratchpad/leaf.jpg')
