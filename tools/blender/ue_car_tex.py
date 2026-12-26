"""Pictures for the Unreal cars, into $UECAR_WORK/tex: tyre, number plates, cabin screens drawn here; leather, carpet and cloth from Poly Haven scans (CC0, see docs/CREDITS.md) put in $UECAR_WORK/ph."""
from ue_car_lib import WORK, os, np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter
O = WORK + '/tex'; S = WORK + '/ph'; os.makedirs(O, exist_ok=True); FN = '/usr/share/fonts/opentype/inter/Inter-%s.otf'; font = lambda w, s: ImageFont.truetype(FN % w, s); rng = np.random.default_rng(3)
def normal(h, sx, sy):  # height in metres, metres per pixel -> picture (+y up)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * sx); gy = np.gradient(h, axis=0) / sy; n = np.stack([-gx, gy, np.ones_like(h)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); return Image.fromarray(((n * .5 + .5) * 255 + .5).astype('u1'))
def noise(h, w, s): a = gaussian_filter(rng.normal(size=(h, w)), s, mode='wrap'); return a / a.std()
def tyre():
    W, H = 4096, 1024; row = lambda v: (1 - v) * H; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    # tread: sipes on every pitch
    n = 68
    for i in range(n * 2):
        x = i * W / n / 2; v = lambda q: .5 + .22 * q / .88
        for a, b, k in ((-.30, -.20, 1), (-.115, -.005, -1), (.005, .115, 1), (.20, .30, -1), (-.60, -.51, -1), (.51, .60, 1)):
            for w in range(-1, 2): P = [(x + W * w + k * t * 26 + 3.5 * np.sin(t * 9), row(v(a + (b - a) * t))) for t in np.linspace(0, 1, 9)]; d.line(P, fill=255, width=2 if i % 2 else 4)
        if i % 2 == 0:
            for sg in (-1, 1): d.line([(x + 14, row(v(sg * .66))), (x + 20, row(v(sg * .92)))], fill=200, width=2)
    tread = -np.asarray(im, float) / 255 * .0022
    # side walls: rings, fine hatch, raised lettering
    wall = Image.new('L', (W, H), 0); d = ImageDraw.Draw(wall); y = lambda t, s=1: row(.72 + .28 * t if s > 0 else .28 - .28 * t)
    for s in (1, -1):
        for t, w, c in ((.06, 3, 130), (.10, 2, 90), (.66, 3, 150), (.70, 2, 90), (.93, 5, 200)): d.line([(0, y(t, s)), (W, y(t, s))], fill=c, width=w)
        for x in range(0, W, 7): d.line([(x, y(.72, s)), (x, y(.80, s))], fill=46, width=2)
    def text(x, t, tx, w, size, c=255, gap=0):
        f = font(w, size); L = int(sum(f.getlength(q) + gap for q in tx)); g = Image.new('L', (L + 20, size * 2), 0); e = ImageDraw.Draw(g); q = 10
        for ch in tx: e.text((q, size * .3), ch, fill=c, font=f); q += f.getlength(ch) + gap
        g = g.crop((0, g.getbbox()[1], g.width, g.getbbox()[3])).rotate(180, expand=True); wall.paste(g, (int(x - g.width / 2) % W, int(y(t) - g.height / 2)), g)
    for x in (W * .14, W * .64): text(x, .40, 'VANTERRA', 'Black', 92, gap=22)
    for x in (W * .39, W * .89): text(x, .34, 'NORTHLINE HX4', 'ExtraBoldItalic', 50, gap=8); text(x, .52, '235/45 R19  99W', 'Bold', 40, gap=5)
    for x, tx in ((W * .27, 'TUBELESS  STEEL BELTED RADIAL'), (W * .765, 'MAX LOAD 775 kg AT 340 kPa'), (W * .02, 'TREADWEAR 480  TRACTION A')): text(x, .60, tx, 'Medium', 17, 190, 2)
    wl = gaussian_filter(np.asarray(wall, float) / 255, .7) * .00075; h = tread + wl + noise(H, W, 1.2) * .000018 + noise(H, W, 9) * .00003; normal(h, .00053, .0004).save(O + '/tyre_n.png')
    a = np.full((H, W), .028) + noise(H, W, 14) * .004 + noise(H, W, 1) * .003; a += np.where(wl > .0002, .010, 0); a -= np.where(tread < -.0005, .03, 0); v = 1 - (np.arange(H) + .5)[:, None] / H; tr = np.abs(v - .5) < .17; a = np.where(tr, a + .010 + .005 * noise(H, W, 3), a); dust = np.clip(noise(H, W, 40) * .5 + .4, 0, 1) * np.where(tr, .35, .55); a = a[..., None] * (1, .985, .96) + dust[..., None] * np.array([.020, .017, .013]); s = np.clip(a, 0, 1) ** (1 / 2.2); Image.fromarray((s * 255).astype('u1')).save(O + '/tyre_c.jpg', quality=90); r = np.clip(.80 + noise(H, W, 6) * .03 - np.where(wl > .0002, .10, 0) + np.where(tr, .06, 0), 0, 1); Image.fromarray((r * 255).astype('u1')).save(O + '/tyre_r.jpg', quality=88)
def plate(name, num, st='09', yr='65'):
    W, H = 1024, 512; y, x = np.mgrid[0:H, 0:W] / H; base = np.stack([np.interp(y, [0, .45, 1], q) for q in ([.62, .90, .93], [.75, .91, .92], [.84, .90, .88])], 2)
    for k, (c, o, a, s) in enumerate((((.55, .68, .75), .60, .16, 1), ((.40, .56, .58), .74, .12, 7), ((.22, .40, .38), .86, .09, 3))):  # three ridges of hills
        r = np.random.default_rng(s); l = o - a * sum(np.abs(((x[0] * f + r.random()) % 1) - .5) * 2 / (i + 1.3) for i, f in enumerate((1.4, 3.1, 7.3, 17, 41))) / 1.7; m = np.clip((y - l) * 90, 0, 1)[..., None]; base = base * (1 - m * .55) + np.array(c) * m * .55
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype('u1')); hh = Image.new('L', (W, H), 0); d, e = ImageDraw.Draw(im), ImageDraw.Draw(hh); f = font('Bold', 62); L = sum(f.getlength(c) + 18 for c in 'CASCADIA'); q = (W - L) / 2
    for c in 'CASCADIA': d.text((q, 30), c, font=f, fill='#1d3f66'); q += f.getlength(c) + 18
    f = font('SemiBold', 250); tx = Image.new('L', (1600, 330), 0); t = ImageDraw.Draw(tx); q = 20
    for c in num: t.text((q, 0), c, font=f, fill=255); q += (f.getlength(c) + 10) if c != ' ' else 70
    b = tx.getbbox(); tx = tx.crop(b).resize((880, 262), Image.LANCZOS); hh.paste(tx, (72, 142)); im.paste(Image.new('RGB', (880, 262), '#16283c'), (72, 142), tx)
    for x0, c, s in ((40, '#c8541f', st), (884, '#d9b21c', yr)): d.rounded_rectangle([x0, 424, x0 + 100, 484], 8, fill=c); d.text((x0 + 50, 454), s, font=font('Bold', 40), fill='#101010', anchor='mm')
    e.rounded_rectangle([12, 12, W - 12, H - 12], 34, outline=255, width=9); n = noise(H, W, 50) * .5 + noise(H, W, 3) * .25; g = np.asarray(im, float) * (1 - .06 * np.clip(n, 0, 2))[..., None]; low = np.clip((y - .75) * 2, 0, 1)[..., None] * np.clip(noise(H, W, 14) * .3 + .35, 0, 1)[..., None]; g = g * (1 - low) + np.array([96, 88, 76]) * low; Image.fromarray(np.clip(g, 0, 255).astype('u1')).save(f'{O}/{name}_c.jpg', quality=92); normal(gaussian_filter(np.asarray(hh, float) / 255, 2.6) * .0013, .0003, .0003).save(f'{O}/{name}_n.png')
def screens():
    W = 1024; im = Image.new('RGB', (W, W), '#07090c'); d = ImageDraw.Draw(im); r = np.random.default_rng(8); my = int(W * .72); d.rectangle([0, 0, W, my], fill='#0d1217')
    for i in range(26): a = r.random() * W * 1.3 - 100; d.line([(a, 0), (a + r.normal() * 60 + 120, my)], fill='#1c262f', width=int(r.choice([3, 5, 9])))
    for i in range(17): a = r.random() * my * 1.2 - 60; d.line([(0, a), (W, a - 90 + r.normal() * 30)], fill='#1c262f', width=int(r.choice([3, 5, 8])))
    d.polygon([(700, 0), (W, 0), (W, my), (880, my), (820, 480), (742, 300)], fill='#0f2230'); d.line([(330, my), (352, 560), (470, 470), (505, 300), (610, 210), (640, 0)], fill='#2f7fb8', width=15, joint='curve'); d.ellipse([452, 444, 492, 484], fill='#e8eef2')
    d.rounded_rectangle([28, 28, 300, 190], 18, fill='#151c22'); d.text((50, 44), '18:52', font=font('Medium', 62), fill='#dfe6ea'); d.text((52, 128), '46°F  Rain', font=font('Regular', 30), fill='#8fa0aa'); d.rounded_rectangle([28, my - 92, W - 28, my - 22], 20, fill='#151c22')
    for i in range(7): x = 100 + i * 137; d.ellipse([x - 13, my - 70, x + 13, my - 44], outline='#7f8f99', width=4)
    d.rectangle([0, my + 4, W, W], fill='#050608'); d.text((90, my + 60), '0', font=font('Medium', 150), fill='#e4eaed'); d.text((208, my + 158), 'mph', font=font('Regular', 34), fill='#7e8b93'); d.text((700, my + 60), '61%', font=font('Medium', 74), fill='#cfd8dc'); d.rounded_rectangle([700, my + 158, 950, my + 172], 7, fill='#20282d'); d.rounded_rectangle([700, my + 158, 852, my + 172], 7, fill='#49a072'); [d.text((420 + i * 54, my + 96), c, font=font('SemiBold', 48), fill='#dfe6ea' if c == 'P' else '#4a545a') for i, c in enumerate('PRND')]; im.save(O + '/screen_c.jpg', quality=90)
def scans():
    def gray(src, dst, mean, tint, con=1.):
        a = np.asarray(Image.open(f'{S}/{src}').convert('L'), float) / 255; a = a / a.mean(); a = 1 + (a - 1) * con; s = np.clip(a[..., None] * mean * np.array(tint), 0, 1); Image.fromarray((s * 255).astype('u1')).save(f'{O}/{dst}', quality=90)
    cp = lambda s, d, q=90: Image.open(f'{S}/{s}').convert('RGB').save(f'{O}/{d}', quality=q); gray('brown_leather_Diffuse.jpg', 'leather_c.jpg', .47, (1.02, 1., .96), .6); cp('brown_leather_nor_gl.jpg', 'leather_n.jpg', 93); cp('brown_leather_Rough.jpg', 'leather_r.jpg'); gray('dirty_carpet_Diffuse.jpg', 'carpet_c.jpg', .13, (1, 1, 1.02), .8); cp('dirty_carpet_nor_gl.jpg', 'carpet_n.jpg'); cp('fabric_pattern_07_nor_gl.jpg', 'cloth_n.jpg'); gray('dirty_carpet_Diffuse.jpg', 'cloth_c.jpg', .74, (1.02, 1., .96), .18)
def grime():
    """one square metre, tiling. Red: at which amount of film each speck shows. Green: runs that rain washed clean. Blue: at which wear each chip or scratch shows"""
    W = 2048; r = np.random.default_rng(21); im = Image.new('L', (W, W), 255); d = ImageDraw.Draw(im)
    def wrap(f, x, y, m): [f(x + a * W, y + b * W) for a in (-1, 0, 1) for b in (-1, 0, 1) if -m < x + a * W < W + m and -m < y + b * W < W + m]
    n = 70000; X, Y = r.random(n) * W, r.random(n) * W; T = np.sort(r.random(n) ** .8)[::-1] * 215 + 25; R = .45 + r.exponential(.55, n)
    for x, y, t, q in zip(X, Y, T, R): wrap(lambda a, b: d.ellipse([a - q, b - q * 1.15, a + q, b + q * 1.15], fill=int(t)), x, y, 6)
    red = gaussian_filter(np.asarray(im, float), .55, mode='wrap'); g = np.zeros((W, W)); yy = np.arange(W)
    for _ in range(150):  # each run: a wandering line, narrow at the top, that ends in nothing
        x0, y0, L, w, k = r.random() * W, r.random() * W, r.uniform(.12, .55) * W, r.uniform(1.2, 4.5), r.uniform(.3, 1); s = np.arange(int(L)); x = x0 + np.cumsum(gaussian_filter(r.normal(size=len(s)), 14)) * 1.1; f = k * np.minimum(1, s / 40) * np.clip((1 - s / L) * 2.5, 0, 1)
        for o in range(-8, 9): np.maximum.at(g, ((y0 + s).astype(int) % W, (x.astype(int) + o) % W), f * np.exp(-((o + x.astype(int) - x) / w) ** 2))
    b = Image.new('L', (W, W), 255); d = ImageDraw.Draw(b)
    for _ in range(420):
        x, y, q, t = r.random() * W, r.random() * W, .8 + r.exponential(1.0), int(r.uniform(.12, 1) * 235); a = np.linspace(0, 2 * np.pi, 8)[:-1]; k = q * r.uniform(.6, 1.3, 7); wrap(lambda u, v: d.polygon([(u + c, v + e) for c, e in zip(k * np.cos(a), k * np.sin(a))], fill=t), x, y, 12)
    for _ in range(34):  # families of fine scratches
        x, y, an, L, t = r.random() * W, r.random() * W, r.normal() * .22, r.uniform(80, 380), r.uniform(.42, .9)
        for _ in range(r.integers(4, 22)): u, v, l = x + r.normal() * 46, y + r.normal() * 24, L * r.uniform(.2, 1); c = int(min(1, t + r.uniform(0, .25)) * 235); wrap(lambda p, q: d.line([(p, q), (p + l * np.cos(an), q + l * np.sin(an))], fill=c, width=1), u, v, 420)
    Image.fromarray(np.stack([red, gaussian_filter(g, .8, mode='wrap') * 255, np.asarray(b, float)], 2).clip(0, 255).astype('u1')).save(O + '/grime_m.png')
    # dots of the black window border: solid at the top, gone at the bottom. One tile is 20 mm of edge and 16 mm of glass
    n = 128; y, x = np.mgrid[0:n, 0:n * 5 // 4] / n; a = np.zeros(y.shape)
    for i, (c, q) in enumerate(((.10, .135), (.32, .105), (.54, .078), (.74, .054), (.91, .034))):
        for k in range(-1, 7): a = np.maximum(a, np.clip((q - np.hypot(x - (k + .5 * (i % 2)) * .25, y - c)) * n / 1.5 + .5, 0, 1))
    a = np.maximum(a, np.clip((.05 - y) * n, 0, 1)); q = np.zeros((*a.shape, 4)); q[..., 3] = a; Image.fromarray((q * 255).astype('u1')).save(O + '/frit_a.png')
if __name__ == '__main__': grime(); tyre(); plate('plate', 'BKR 4172'); plate('plate_b', 'CLV 7306', '04', '66'); plate('plate_c', 'T62 918K', '11', '65'); plate('plate_d', 'C83 047N', '02', '66'); screens(); scans(); print(sorted(os.listdir(O)))
