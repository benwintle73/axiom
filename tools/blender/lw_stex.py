# Pictures for chapter 12's beach and boats: lw_shingle_a / _n (wet black stones, 1.6 m; blue of _n is height) and lw_scards (weed, straw, labels, a number). /opt/bl/v/bin/python tools/blender/lw_stex.py [folder for a proof]
import numpy as np, json, os, sys; from PIL import Image, ImageDraw, ImageFilter
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/textures/'); S = 1024; r = np.random.default_rng(5)
def noise(n, c, o=5):  # tiles
    a = np.zeros((n, n)); k = np.fft.fftfreq(n) * n; q = np.hypot(k[:, None], k[None]); f = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * np.where((q > c * .5) & (q < c * 2 ** o), 1 / np.maximum(q, 1) ** 1.35, 0)).real; f -= f.min(); return f / f.max()
H = noise(S, 6) * 3.; C = np.ones((S, S, 3)) * np.array([.17, .165, .155]) * (.6 + .8 * noise(S, 40))[..., None]
PAL = np.array([[.20, .215, .235], [.25, .26, .27], [.16, .17, .19], [.30, .30, .29], [.23, .20, .18], [.19, .22, .20], [.36, .35, .33], [.27, .19, .15]]); P = np.array([.27, .2, .22, .1, .08, .07, .03, .03]); fine = noise(S, 90, 3); vein = noise(S, 14, 4)
def stone(R, z):
    cx, cy = r.uniform(0, S, 2); a = r.uniform(0, np.pi); e = r.uniform(.55, .95); n = int(R * 1.15) + 2; yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; u = (xx * np.cos(a) + yy * np.sin(a)) / R; v = (-xx * np.sin(a) + yy * np.cos(a)) / (R * e); t = np.arctan2(v, u); w = 1 + .07 * np.sin(2 * t + r.uniform(0, 6)) + .05 * np.sin(3 * t + r.uniform(0, 6)); d = np.hypot(u, v) / w; k = d < 1
    h = z + R * r.uniform(.30, .48) * np.sqrt(np.clip(1 - d ** 2.6, 0, 1)); iy, ix = (int(cy) + yy) % S, (int(cx) + xx) % S; top = k & (h > H[iy, ix]); i, j = iy[top], ix[top]; H[i, j] = h[top]; c = PAL[r.choice(8, p=P)] * r.uniform(.75, 1.25); q = c * (.78 + .44 * fine[i, j])[:, None]; vv = np.abs(vein[(i + int(cx)) % S, j] - .5); q = np.where(((vv < .005) & (R > 20) & (c.sum() * 100 % 1 < .22))[:, None], .55, q); C[i, j] = q * (1 - .55 * d[top] ** 7)[:, None]
for N, a, b, z in ((5200, 6, 13, 0), (1500, 12, 22, 1.5), (330, 22, 38, 2), (34, 44, 70, 1), (2200, 5, 11, 4)):
    for _ in range(N): stone(r.uniform(a, b), z + r.uniform(0, 3))
low = sum(np.roll(np.roll(H, i, 0), j, 1) for i in range(-12, 13, 4) for j in range(-12, 13, 4)) / 49; C *= np.clip(.75 + (H - low) * .045, .3, 1.1)[..., None]
gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2; n = np.stack([-gx, gy, np.ones_like(gx) * 1.1], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); hh = (H - np.percentile(H, 1)) / (np.percentile(H, 99) - np.percentile(H, 1)); N = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(hh, 0, 1)], -1)
u8 = lambda a: (np.clip(a, 0, 1) * 255).astype('u1'); Image.fromarray(u8(C ** (1 / 1.35))).save(T + 'lw_shingle_a.webp', quality=86); Image.fromarray(u8(N)).save(T + 'lw_shingle_n.webp', quality=90)
# ---- cards
B = Image.new('RGBA', (S, S), (60, 58, 40, 0)); R = {}
def put(n, x, y, im): B.paste(im, (x, y)); w, h = im.size; R[n] = [(x + 2) / S, 1 - (y + h - 2) / S, (x + w - 2) / S, 1 - (y + 2) / S]
def lay(w, h, fn, k=2, base=(50, 46, 26)): im = Image.new('RGBA', (w * k, h * k), (*base, 0)); fn(ImageDraw.Draw(im), w * k, h * k); return im.resize((w, h), 1)
def ribbon(d, p, w0, w1, c): 
    p = np.array(p, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-6; m = np.stack([-t[:, 1], t[:, 0]], 1); s = np.linspace(0, 1, len(p)); w = (w0 * (1 - s) + w1 * s) * (.75 + .25 * np.sin(s * 23 + p[0, 0])); a, b = p + m * w[:, None] / 2, p - m * w[:, None] / 2
    for i in range(len(p) - 1): f = .75 + .5 * abs(np.sin(i * .35 + p[0, 1])); d.polygon([tuple(a[i]), tuple(a[i + 1]), tuple(b[i + 1]), tuple(b[i])], fill=(*[int(min(255, v * f)) for v in c], 255))
def walk(x, y, a, n, st, cur): 
    o = [(x, y)]
    for _ in range(n): a += r.normal(0, cur); x += np.cos(a) * st; y += np.sin(a) * st; o.append((x, y))
    return o
WD = [(74, 66, 30), (58, 50, 24), (44, 46, 24), (86, 62, 30), (38, 36, 22)]
def weed(n, dens):
    def f(d, w, h):
        for i in range(dens): c = WD[int(r.integers(5))]; x = r.uniform(.12, .88) * w; y = h * (.5 + r.normal(0, .13)); ribbon(d, walk(x, y, r.choice([0, np.pi]) + r.normal(0, .5), int(r.integers(16, 40)), 6, .16), r.uniform(5, 17), 3, c)
        for i in range(dens // 2): x, y = r.uniform(.1, .9) * w, h * (.5 + r.normal(0, .15)); q = r.uniform(4, 9); d.ellipse([x - q, y - q, x + q, y + q * .8], fill=(92, 80, 40, 255))
    return f
for i, (dn) in enumerate((46, 60, 30, 80)): put(f'weed{i}', 0, i * 140, lay(560, 136, weed(i, dn)))
def frond(d, w, h):
    for i in range(9): ribbon(d, walk(w * (.5 + r.normal(0, .06)), h * .03, np.pi / 2 + r.normal(0, .12), 60, h * .9 / 60, .07), 15, 4, WD[int(r.integers(5))])
for i in range(3): put(f'hang{i}', 580 + i * 140, 0, lay(136, 420, frond))
def straw(d, w, h):
    for i in range(420): a = r.uniform(0, 6.283); q = r.uniform(.12, .40) * w; c = [(176, 156, 104), (140, 120, 76), (196, 184, 150), (96, 84, 56)][int(r.integers(4))]; x, y = w / 2 + q * np.cos(a), h / 2 + q * np.sin(a); b = a + np.pi / 2 + r.normal(0, .5); l = r.uniform(18, 60); d.line([(x - np.cos(b) * l, y - np.sin(b) * l), (x + np.cos(b) * l, y + np.sin(b) * l)], fill=(*c, 255), width=int(r.integers(2, 6)))
put('straw', 580, 440, lay(300, 300, straw, base=(140, 120, 76)))
def lab(c, k): 
    def f(d, w, h): d.rectangle([0, 0, w, h], fill=(*c, 255)); d.rectangle([0, h * .12, w, h * .17], fill=(228, 216, 180, 255)); d.rectangle([0, h * .83, w, h * .88], fill=(228, 216, 180, 255)); [d.ellipse([w * (.25 + .5 * j) - h * .22, h * .28, w * (.25 + .5 * j) + h * .22, h * .72], fill=(*k, 255)) for j in (0, 1)]; [d.ellipse([w * (.25 + .5 * j) - h * .02, h * .30, w * (.25 + .5 * j) + h * .20, h * .52], fill=tuple(min(255, v + 40) for v in k) + (255,)) for j in (0, 1)]
    return f
for i, (c, k) in enumerate((((120, 40, 30), (222, 150, 60)), ((40, 74, 60), (210, 196, 120)), ((44, 58, 92), (190, 80, 60)))): put(f'label{i}', 0, 570 + i * 80, lay(256, 76, lab(c, k)))
def foam(d, w, h):
    for i in range(1500): x, y = r.uniform(0, w), h * (.5 + r.normal(0, .13) + .1 * np.sin(i)); q = abs(r.normal(0, 7)) + 2; d.ellipse([x - q, y - q, x + q, y + q], outline=(210, 216, 214, 150), width=2)
put('foam', 270, 570, lay(300, 100, foam, base=(210, 216, 214)))
from PIL import ImageFont
def num(d, w, h): d.text((w * .5, h * .5), '4 1 7', fill=(222, 222, 210, 235), anchor='mm', font=ImageFont.load_default(size=h * .8))
im = lay(256, 100, num, base=(222, 222, 210)); a = np.asarray(im).copy(); m = np.asarray(Image.fromarray((r.random((25, 64)) * 255).astype('u1')).resize((256, 100), 3)); a[..., 3] = np.where(m > 70, a[..., 3], a[..., 3] // 6); put('num', 270, 690, Image.fromarray(a))
def rope(d, w, h):
    for i in range(int(w / 9)): d.line([(i * 9 - 8, h), (i * 9 + 14, 0)], fill=(60, 52, 38, 255), width=3)
put('rope', 0, 830, lay(512, 40, rope, base=(120, 106, 78))); Q = np.asarray(B.crop((0, 830, 512, 870))).copy(); Q[..., 3] = 255; Q[..., :3] = np.where(Q[..., :3].sum(-1, keepdims=True) > 190, np.array([124, 110, 82]), Q[..., :3]); B.paste(Image.fromarray(Q), (0, 830))
B.save(T + 'lw_scards.webp', quality=90, exact=True); json.dump({k: [round(x, 5) for x in v] for k, v in R.items()}, open(T + 'lw_scards.json', 'w'))
if len(sys.argv) > 1: G = Image.new('RGB', (2048, 1024)); G.paste(Image.open(T + 'lw_shingle_a.webp').convert('RGB'), (0, 0)); K = Image.new('RGBA', (S, S), (90, 94, 98, 255)); K.alpha_composite(B); G.paste(K.convert('RGB'), (1024, 0)); G.save(sys.argv[1] + '/stex.jpg')
