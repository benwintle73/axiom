# Frost for chapter 7: feathers of ice growing out of one corner in bands. run: /opt/bl/v/bin/python tools/blender/sg_frost.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from in_tex import *
MOB = os.path.join(OUT, '../mobile/textures'); n = 2048; im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); r = np.random.default_rng(5)
def feather(x, y, a, L_, w, dep):
    st = 13; k = int(L_ / st); P = [(x, y)]
    for i in range(k):
        a += r.normal(0, .035); x += st * np.cos(a); y += st * np.sin(a); P.append((x, y)); t = i / k
        if dep and i > 1: [feather(x, y, a + s * r.normal(.95, .08), L_ * (.42 if dep > 1 else .30) * (1 - t) ** .7 * r.uniform(.6, 1.1), w * .55, dep - 1) for s in (-1, 1) if r.random() < .93]
    len(P) > 1 and d.line(P, fill=int(min(255, 120 + 60 * w)), width=max(1, round(w)), joint='curve')
for j, R in enumerate([0, 330, 640, 930, 1230, 1560, 1900]):
    m = 5 + j * 4
    for i in range(m): a = (i + r.uniform(.1, .9)) / m * np.pi / 2; feather(R * np.cos(a), R * np.sin(a), a + r.normal(0, .2), r.uniform(330, 520), 4.2, 2)
a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)) / 255.; y, x = np.mgrid[:1024, :1024] / 1024.; q = np.hypot(x, y); g = N.gaussian_filter(a, 5); band = .5 + .5 * np.cos((q + .02 * np.sin(np.arctan2(y, x) * 9)) * 2 * np.pi / .155); al = np.clip(a * 1.1 + g * .55 + .14 + .44 * band ** 5, 0, 1) * ss(1.06, .74, q + .10 * g); rgb = np.stack([.86 + .14 * a, .91 + .09 * a, .97 + .03 * a], -1); o = im8(np.concatenate([rgb, al[..., None]], -1))
o.save(f'{OUT}/sg_frost.webp', quality=72, method=6, exact=True); o.resize((512, 512), Image.LANCZOS).save(f'{MOB}/sg_frost.webp', quality=72, method=6, exact=True); b = Image.new('RGBA', o.size, (60, 50, 44, 255)); b.alpha_composite(o); b.save('/tmp/claude-0/s/231039325608/scratchpad/frost.png')
