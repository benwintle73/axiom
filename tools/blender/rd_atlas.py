# What is written beside the road and on the train: guide signs, mile markers, school bus lettering, stencils. Font: Overpass (OFL), the letters of American road signs.
# run: FONT=folder with o600.ttf ... /opt/bl/v/bin/python tools/blender/rd_atlas.py   -> assets/textures/rd_atlas.webp, rd_atlas.json (and the phone copy)
import os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/../../assets/textures'; FD = os.environ['FONT']; rng = np.random.default_rng(5)
F = lambda w, s: ImageFont.truetype(f'{FD}/o{w}.ttf', s); G, W, Y, K = (0, 92, 62), (236, 238, 232), (242, 168, 20), (20, 20, 20); Q = []
def new(w, h, c, r=16, line=None, lw=7):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], r, fill=c)
    if line: d.rounded_rectangle([7, 7, w - 8, h - 8], max(2, r - 5), outline=line, width=lw)
    return im, d
def tx(d, x, y, s, w, z, c, a='mm', tr=0):
    f = F(w, z)
    if not tr: return d.text((x, y), s, font=f, fill=c, anchor=a)
    L = sum(f.getlength(q) + tr for q in s) - tr; x -= L / 2 if a[0] == 'm' else 0
    for q in s: d.text((x, y), q, font=f, fill=c, anchor='l' + a[1]); x += f.getlength(q) + tr
def shield(d, x, y, s, n):  # interstate
    P = [(-.50, -.36), (-.34, -.5), (-.16, -.42), (0, -.5), (.16, -.42), (.34, -.5), (.50, -.36), (.52, .02), (.34, .34), (0, .56), (-.34, .34), (-.52, .02)]; q = lambda k: [(x + a * s * k, y + b * s * k) for a, b in P]; d.polygon(q(1.), fill=W); d.polygon(q(.93), fill=(18, 62, 140)); d.polygon([(x - .465 * s, y - .17 * s), (x + .465 * s, y - .17 * s), (x + .465 * s, y - .33 * s), (x + .32 * s, y - .455 * s), (x + .15 * s, y - .39 * s), (x, y - .455 * s), (x - .15 * s, y - .39 * s), (x - .32 * s, y - .455 * s), (x - .465 * s, y - .33 * s)], fill=(178, 32, 40)); d.line([(x - .47 * s, y - .16 * s), (x + .47 * s, y - .16 * s)], fill=W, width=max(2, int(s * .03))); tx(d, x, y + .12 * s, n, 800, int(s * .48), W)
def arrow(d, x, y, s): d.polygon([(x + s * a, y + s * b) for a, b in ((.5, -.5), (.5, .1), (.3, -.1), (-.32, .5), (-.5, .32), (.1, -.3), (-.1, -.5))], fill=W)
def worn(im, k, rust=.0, bands=True):  # thirty years outside
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; n = np.asarray(Image.fromarray((rng.random((max(2, h // 24), max(2, w // 24))) * 255).astype(np.uint8)).resize((w, h), 3)).astype(float) / 255; m = np.asarray(Image.fromarray((rng.random((3, max(2, w // 7))) * 255).astype(np.uint8)).resize((w, h), 3)).astype(float) / 255; f = np.asarray(Image.fromarray((rng.random((h // 3 + 1, w // 3 + 1)) * 255).astype(np.uint8)).resize((w, h), 3)).astype(float) / 255
    y = np.linspace(0, 1, h)[:, None]; g = np.clip((m - .45) * 2.2, 0, 1) * (.25 + .75 * y) * bands; s = (1 - k * .55 * g - k * .25 * n)[..., None]; a[..., :3] = a[..., :3] * s + np.array([60, 66, 48]) * (1 - s) * .6
    r = np.clip((n * .7 + f * .4 - (1 - rust)) * 7, 0, 1)[..., None]; a[..., :3] = a[..., :3] * (1 - r) + np.array([86, 44, 22]) * (.7 + .5 * f[..., None]) * r; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
def add(n, im): Q.append((n, im))
im, d = new(760, 330, G, 26, W); shield(d, 120, 92, 118, '90'); tx(d, 200, 92, 'EAST', 700, 66, W, 'lm'); tx(d, 60, 200, 'Snoqualmie Pass', 700, 64, W, 'lm'); tx(d, 60, 274, 'Ellensburg', 700, 64, W, 'lm'); tx(d, 700, 200, '19', 700, 64, W, 'rm'); tx(d, 700, 274, '75', 700, 64, W, 'rm'); add('dist', worn(im, .5, .22))
im, d = new(640, 330, G, 26, W); tx(d, 48, 84, 'Quarry Road', 700, 70, W, 'lm'); tx(d, 48, 168, 'Freight Yards', 700, 70, W, 'lm'); tx(d, 48, 262, 'EXIT', 700, 56, W, 'lm'); tx(d, 190, 262, 'ONLY', 700, 56, W, 'lm'); arrow(d, 560, 250, 96); add('exit', worn(im, .55, .25))
im, d = new(260, 96, G, 14, W, 5); tx(d, 130, 50, 'EXIT 34', 700, 54, W); add('tab', worn(im, .4, .15))
im, d = new(420, 520, Y, 20, K); [tx(d, 210, 92 + i * 86, t, 800, 66, K) for i, t in enumerate(['CHAINS', 'REQUIRED', 'BEYOND', 'THIS'])]; tx(d, 210, 440, 'POINT', 800, 66, K); add('chains', worn(im, .5, .2))
im, d = new(300, 380, W, 16, K); tx(d, 150, 70, 'SPEED', 700, 60, K); tx(d, 150, 128, 'LIMIT', 700, 60, K); tx(d, 150, 250, '70', 700, 178, K); add('speed', worn(im, .6, .25))
for n, k in (('m1', '34'), ('m2', '41'), ('m3', '47')): im, d = new(120, 330, G, 10, W, 4); tx(d, 60, 54, 'MILE', 600, 38, W); [tx(d, 60, 140 + 118 * i, c, 700, 128, W) for i, c in enumerate(k)]; add(n, worn(im, .4, .2))
im, d = new(330, 330, (0, 0, 0, 0), 4); d.polygon([(165, 4), (326, 165), (165, 326), (4, 165)], fill=Y); d.polygon([(165, 18), (312, 165), (165, 312), (18, 165)], outline=K, width=6); d.line([(165, 248), (165, 170), (196, 140), (196, 96)], fill=K, width=22, joint='curve'); d.polygon([(196, 60), (164, 110), (228, 110)], fill=K); add('curve', worn(im, .4, .2))
im, d = new(900, 420, (226, 214, 188), 6); d.rectangle([14, 14, 885, 405], outline=(150, 42, 30), width=8); tx(d, 450, 96, 'CEDAR FALLS', 900, 108, (150, 42, 30)); tx(d, 450, 196, 'DINER', 900, 118, (40, 66, 74)); tx(d, 450, 296, 'PIE  -  COFFEE  -  DIESEL', 700, 52, (60, 50, 40)); tx(d, 450, 358, 'NEXT EXIT  2 MILES', 700, 46, (60, 50, 40)); add('diner', worn(im, .95, .33))
im, d = new(700, 110, (0, 0, 0, 0)); tx(d, 350, 60, 'SCHOOL BUS', 900, 104, K, tr=6); add('school', im)
im, d = new(860, 80, (0, 0, 0, 0)); tx(d, 430, 44, 'ALDER REACH SCHOOL DISTRICT 7', 700, 50, K, tr=2); add('district', im)
im, d = new(150, 90, (0, 0, 0, 0)); tx(d, 75, 50, '31', 900, 88, K); add('n31', im)
def stencil(n, lines, w, h, z, c): im, d = new(w, h, (0, 0, 0, 0)); [tx(d, w / 2, h * (i + .55) / len(lines), t, 900, z, c, tr=3) for i, t in enumerate(lines)]; a = np.asarray(im).copy(); f = rng.random((h // 4 + 1, w // 4 + 1)); f = np.asarray(Image.fromarray((f * 255).astype(np.uint8)).resize((w, h), 3)); a[..., 3] = (a[..., 3] * np.clip((f / 255. - .18) * 5, 0, 1)).astype(np.uint8); add(n, Image.fromarray(a, 'RGBA'))
stencil('forty', ['FORTY ABOARD', 'KNOCK FIRST'], 520, 170, 68, (226, 218, 198)); stencil('hot', ['DO NOT', 'SHOOT THIS'], 420, 190, 62, (226, 200, 160)); stencil('water', ['DRINKING WATER'], 640, 100, 74, (40, 66, 92)); stencil('brake', ['BRAKE'], 260, 90, 74, (226, 60, 36)); stencil('okoro', ['OKORO FREIGHT', 'SEATTLE  WASH.'], 520, 150, 56, (228, 214, 180)); stencil('pin', ['PULL PIN'], 330, 90, 70, (236, 170, 40))
im, d = new(300, 150, (232, 234, 230), 12, (24, 52, 110), 5); tx(d, 150, 26, 'WASHINGTON', 700, 24, (24, 52, 110)); tx(d, 150, 88, 'FRK 0090', 800, 50, (24, 40, 96)); add('plate', worn(im, .4, .15))
for n, a, b in (('tape', (200, 32, 24), (232, 232, 226)),): im, d = new(480, 48, a, 0); [d.rectangle([i * 120 + 60, 0, i * 120 + 119, 47], fill=b) for i in range(4)]; add(n, im)
S = 2048; V = 1536; T = Image.new("RGBA", (S, V), (0, 0, 0, 0)); top = np.full(S, 6); R = {}
for n, im in sorted(Q, key=lambda q: (-q[1].size[1], -q[1].size[0])):
    w, h = im.size; y, x = min((top[x:x + w + 8].max(), x) for x in range(6, S - w - 8, 4)); y = int(y); assert y + h < V - 4, n; top[x:x + w + 8] = y + h + 8; T.paste(im, (x, y)); R[n] = [round(v, 5) for v in (x / S, 1 - (y + h) / V, (x + w) / S, 1 - y / V)]
a = np.asarray(T).astype(float); b = np.asarray(Image.fromarray((np.concatenate([a[..., :3] * a[..., 3:] / 255, a[..., 3:]], 2)).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(6))).astype(float); k = a[..., 3:] / 255; a[..., :3] = a[..., :3] * k + (1 - k) * b[..., :3] / np.maximum(b[..., 3:] / 255, .02); T = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')  # colour runs out under the clear parts: no dark rims
T.save(OUT + '/rd_atlas.webp', quality=88, method=6, exact=True); T.resize((S // 2, V // 2), 1).save(OUT + '/../mobile/textures/rd_atlas.webp', quality=82, method=6, exact=True); json.dump(R, open(OUT + '/rd_atlas.json', 'w'), separators=(',', ':')); print(top.max(), os.path.getsize(OUT + '/rd_atlas.webp')); T.convert('RGB').save(os.environ.get('SEE', '/tmp/rd.png'))
