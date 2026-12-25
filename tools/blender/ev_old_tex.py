# Surfaces of chapter 9's older rooms: photographed sets (Poly Haven, CC0) made paler so that a model's tint decides, and two drawn ones: a printed wallpaper and deep blue ice.
# run: PH=folder /opt/bl/v/bin/python tools/blender/ev_old_tex.py [sets paper glac]   writes the phone copies as well
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sg_tex import *
def put(name, a=None, n=None, o=None, sz=1024, mob=512, qa=82):
    for k, im, q in (('a', a, qa), ('n', n, 84), ('o', o, 66)):
        if im is None: continue
        im = im8(im); z = sz if k != 'o' else min(sz, 512); im.resize((z, z), Image.LANCZOS).save(f'{OUT}/ev_{name}_{k}.webp', quality=q, method=6); im.resize((mob if k != 'o' else 256,) * 2, Image.LANCZOS).save(f'{MOB}/ev_{name}_{k}.webp', quality=q - 6, method=6)
    print(name, [os.path.getsize(f'{OUT}/ev_{name}_{k}.webp') // 1024 for k in 'ano' if os.path.exists(f'{OUT}/ev_{name}_{k}.webp')])
def photo(src, name, gain=.5, sat=.45, nk=1., bare=None, rot=False, ctr=1., rough=(0, 1), flat=0.):
    """gain: mean linear brightness, ctr: contrast round it, flat: how much of the slow changes of tone is taken out so that repeats do not show"""
    L_ = lambda k: np.asarray(Image.open(f'{PHD}/{src}_{k}.jpg').convert('RGB').resize((S, S), Image.LANCZOS)) / 255.; a, n, o = L_('a'), L_('n'), L_('o')
    b = bare(a) if bare else np.zeros((S, S)); lin = a ** 2.2
    if flat: low = blur(lin, (90, 90, 0)); lin = lin * (1 - flat + flat * lin.mean((0, 1)) / low)
    if rot: lin, o, b = np.rot90(lin), np.rot90(o), np.rot90(b); n = np.rot90(n); n = np.stack([1 - n[..., 1], n[..., 0], n[..., 2]], -1)
    g = lin @ np.array([.3, .59, .11]); c = g[..., None] + (lin - g[..., None]) * sat; c = np.clip(c / c.mean(), 1e-4, None) ** ctr; c = np.clip(c * gain / c.mean(), 0, 1) ** (1 / 2.2)
    if nk != 1: v = n * 2 - 1; v[..., :2] *= nk; v /= np.linalg.norm(v, axis=-1, keepdims=True); n = v * .5 + .5
    r = np.clip(rough[0] + (rough[1] - rough[0]) * o[..., 1], .04, 1); put(name, c, n, np.stack([b, r, 0 * r], -1))
def sets():
    photo('weathered_planks', 'fl', .30, .26, 1.3, rot=True, ctr=.9, rough=(-.10, 1.05)); photo('oak_wood_planks', 'gr', .42, .30, 1.4, ctr=1.25, flat=.5); photo('rough_wood', 'beam', .30, .32, 1.2, rot=True, ctr=.9)
    photo('distressed_painted_planks', 'bead', .52, .45, 1.35, bare=lambda a: blur(ss(.04, .16, a[..., 0] - a[..., 2]), 1), ctr=.95)
    photo('concrete_wall_006', 'conc', .30, .8, 1.3, flat=.4); photo('factory_brick', 'brick', .34, .6, 1.3, flat=.4); photo('worn_mossy_plasterwall', 'moss', .34, 1.3, 1.3, flat=.3); photo('painted_plaster_wall', 'plast', .60, .3, 1.5, ctr=1.5, flat=.5); photo('rusty_metal_04', 'rust', .22, .9, 1.2, flat=.3)
    photo('green_metal_rust', 'gmet', .46, .0, 1.2, bare=lambda a: blur(ss(.0, .10, a[..., 0] - a[..., 1]), 1), ctr=.9, flat=.3)
def cliff(): photo('cliff_side', 'cliff', .30, .22, 1.6, ctr=.95, flat=.4)
def paper():  # .54 m across: a printed sprig between soft stripes, faded, with the joins and the glue showing
    yy, xx = np.mgrid[:S, :S] / S; k = 2; im = Image.new('L', (S * k, S * k), 0); d = ImageDraw.Draw(im); im2 = Image.new('L', (S * k, S * k), 0); d2 = ImageDraw.Draw(im2)
    def sprig(cx, cy, s, f):
        for ox in (-S * k, 0, S * k):
            for oy in (-S * k, 0, S * k):
                X, Y = cx * S * k + ox, cy * S * k + oy; P = [(X + f * s * (.32 * np.sin(t * 3.0)), Y + s * (1.0 - 2.0 * t)) for t in np.linspace(0, 1, 24)]; d.line(P, fill=255, width=9, joint='curve')
                for i in range(3, 22, 3):
                    p = P[i]; sd = 1 if i % 2 else -1; a = -1.57 + sd * (1.0 - i * .012); l = s * (.34 - i * .008); q = [(p[0] + np.cos(a) * l * t - np.sin(a) * l * .22 * np.sin(np.pi * t) * w, p[1] + np.sin(a) * l * t + np.cos(a) * l * .22 * np.sin(np.pi * t) * w) for w in (1, -1) for t in (np.linspace(0, 1, 9) if w > 0 else np.linspace(1, 0, 9))]; d.polygon(q, fill=255)
                for (i, r) in ((23, .17), (13, .12)):
                    p = P[i]; 
                    for a in np.arange(5) * 1.2566: d2.ellipse([p[0] + np.cos(a) * s * r - s * r * .62, p[1] + np.sin(a) * s * r - s * r * .62, p[0] + np.cos(a) * s * r + s * r * .62, p[1] + np.sin(a) * s * r + s * r * .62], fill=235)
                    d2.ellipse([p[0] - s * r * .5, p[1] - s * r * .5, p[0] + s * r * .5, p[1] + s * r * .5], fill=90)
    for i in range(4):
        for j in range(3): sprig((i + .5) / 4, (j + .5 * (i % 2) + .25) / 3, S * k * .105, 1 if (i + j) % 2 else -1)
    lf, fw = (np.asarray(q.resize((S, S), Image.LANCZOS)) / 255. for q in (im, im2)); age, fib = u(spec(1.8, 1)), u(spec(.5, 60)); worn = ss(.35, .85, u(spec(1.1, 8))); ink = .55 + .45 * worn
    st = ss(.10, .06, np.abs(xx * 4 % 1 - .0 - (xx * 4 % 1 > .5))) ; ln = ss(.022, .014, np.abs(np.abs((xx * 4 + .5) % 1 - .5) - .13))
    a = C(.80, .75, .60); a = mix(a, C(.72, .69, .53), st * .55); a = mix(a, C(.50, .50, .36), ln * .6 * ink); a = mix(a, C(.36, .43, .31), np.clip(lf, 0, 1) * .85 * ink); a = mix(a, C(.62, .30, .25), np.clip(fw, 0, 1) * .8 * ink); a = a * (.90 + .14 * age)[..., None] * (.97 + .05 * fib)[..., None]; a = mix(a, a * C(.86, .76, .58), ss(.7, 1, age) * .5)
    seam = ss(.0022, .0008, np.abs(xx - .5 / S)) * .5; h = lf * .5 + fw * .5 + blur(fib, .6) * .5 + u(spec(1.6, 2)) * 3 - seam * 1.5; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .4, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .4; n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); put('wpap', a, n * .5 + .5, np.stack([0 * xx, .74 + .14 * age - fw * .06, 0 * xx], -1))
def glac():  # 5 m of old ice pressed against a pane: white fractures, trains of bubbles, dark clear depth. a.rgb = what comes through it
    W_ = lambda q, k: N.map_coordinates(q.astype(float), [(np.mgrid[:S, :S][0] + wy * k) % S, (np.mgrid[:S, :S][1] + wx * k) % S], order=0 if q.dtype != float else 1, mode='wrap'); wx, wy = spec(1.6, 2), spec(1.6, 2); f1, f2, i = cells(16); g1, g2, k = cells(70); f1, f2, g1, g2 = (W_(q, 34) for q in (f1, f2, g1, g2)); i, k = (W_(q, 34).astype(int) for q in (i, k)); w = spec(1.5, 4); big = u(spec(2.1, 1)); layer = u(spec(1.7, 1, 40, ax=.25)); cr = ss(4, .2, f2 - f1 + w * 3.5) * ss(.25, .7, u(spec(1.3, 3))) * (.35 + .65 * rng.random(16)[i]); hair = ss(1.6, .2, g2 - g1 + w * .6) * (rng.random(70)[k] > .5); feather = ss(46, 0, f2 - f1) * ss(.4, .9, u(spec(1.0, 10)))
    bub = np.zeros((S, S)); im = Image.new('L', (S * 2, S * 2)); d = ImageDraw.Draw(im)
    for _ in range(150):
        x, y = rng.random(2) * S * 2; n = rng.integers(4, 26); a = rng.normal(0, .25)
        for j in range(n): r = rng.uniform(1, 6) * (1 - j / n * .5); X, Y = x + np.sin(a) * j * 24 + rng.normal(0, 3), y - j * 24; [d.ellipse([X + ox - r, Y + oy - r * 1.5, X + ox + r, Y + oy + r * 1.5], fill=int(rng.integers(90, 255))) for ox in (0, S * 2) for oy in (0, S * 2)]
    bub = np.asarray(im.resize((S, S), Image.LANCZOS)) / 255.; depth = ss(.1, .95, big * .7 + layer * .3)
    a = mix(C(.020, .085, .175), C(.16, .42, .62), depth); a = mix(a, C(.40, .68, .82), feather * .35 + ss(.72, .95, layer) * .28); a = mix(a, C(.80, .93, .98), np.clip(cr * .75 + hair * .4 + bub * .55, 0, 1)); h = blur(big * 18 + cr * -3, 2) + hair * -.6 + u(spec(1.2, 12)) * 1.2; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .8, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .8; n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); put('glac', a, n * .5 + .5, None, qa=86)
if __name__ == '__main__':
    for n in sys.argv[1:] or ['sets', 'cliff', 'paper', 'glac']: globals()[n]()
