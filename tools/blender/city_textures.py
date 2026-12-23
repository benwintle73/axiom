# Tileable surfaces of the city (albedo, normal, ORM). ORM.r = "bare" mask: dirt, soot, chips, where the vertex tint must not apply.
# run: /opt/bl/v/bin/python tools/blender/city_textures.py [name ...]
import numpy as np, os, sys
from scipy import ndimage as N
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/textures'); os.makedirs(OUT, exist_ok=True)
S = 1024; rng = np.random.default_rng(17)
def spec(beta, lo=1, hi=1e9, ax=1., ay=1.):
    f = np.fft.fftfreq(S) * S; fx, fy = np.meshgrid(f * ax, f * ay); r = np.hypot(fx, fy); r[0, 0] = 1
    a = r ** (-beta / 2 - .5) * (r >= lo) * (r <= hi); a[0, 0] = 0; n = np.fft.ifft2(a * np.exp(2j * np.pi * rng.random((S, S)))).real; return (n - n.mean()) / n.std()
def u(n): r = np.empty(n.size, np.float32); r[np.argsort(n.ravel())] = np.linspace(0, 1, n.size); return r.reshape(n.shape)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cells(n):
    p = rng.random((n, 2)) * S; P = np.concatenate([p + [i * S, j * S] for i in (-1, 0, 1) for j in (-1, 0, 1)]); y, x = np.mgrid[:S, :S]
    d, i = cKDTree(P).query(np.stack([x.ravel(), y.ravel()], 1), k=2, workers=2); return d[:, 0].reshape(S, S), d[:, 1].reshape(S, S), (i[:, 0] % n).reshape(S, S)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)
def C(*c): return np.array(c, float)[None, None] * np.ones((S, S, 1))
def cracks(n, w=2.2, keep=.5, warp=6):
    a, b, _ = cells(n); q = spec(1.2, 4) * warp; e = np.abs(N.map_coordinates(b - a, np.mgrid[:S, :S] + q, order=1, mode='wrap')); return ss(w, .2, e) * ss(keep, keep + .15, u(spec(1.6, 1)))
def save(name, alb, h, rough, metal, bare, k=1., size=S):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k
    n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    p = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    p(alb).save(f'{OUT}/city_{name}_a.webp', quality=80, method=5); p(n * .5 + .5).save(f'{OUT}/city_{name}_n.webp', quality=80, method=5)
    p(np.stack([bare * np.ones((S, S)), rough * np.ones((S, S)), metal * np.ones((S, S))], -1)).save(f'{OUT}/city_{name}_o.webp', quality=68, method=5)
    print(name, 'mean', (alb.mean() if alb.ndim else 0).round(3), sum(os.path.getsize(f'{OUT}/city_{name}_{q}.webp') for q in 'ano') // 1024, 'KB')
def stone():  # 2.4 m. honed pale limestone, no joints: the models carry the joints
    big, mid, f = u(spec(1.9, 1)), u(spec(1.2, 6)), u(spec(.3, 80)); a1, _, i = cells(700); r = rng.random(700)[i]; pore = ss(1. + r * 4, r * 3, a1) * (r > .6); vein = ss(.035, .0, np.abs(u(spec(1.8, 2, ax=.6)) - .5)) * ss(.4, .8, mid)
    v = .80 + (big - .5) * .08 + (mid - .5) * .05 + (f - .5) * .025 - pore * .16 - vein * .07; run = u(spec(1.1, 1, ax=1., ay=.05)); soot = ss(.72, 1, u(spec(1.6, 1)) * .6 + run * .4)
    a = mix(C(1, .985, .95) * v[..., None], C(.93, .90, .84) * v[..., None], ss(.4, 1, mid)); a = mix(a, a * C(.62, .58, .55), soot * .55); save('stone', a, mid * 1.6 + f * .5 - pore * 1.6, .62 + (f - .5) * .12 - (big - .5) * .1 + soot * .2, 0, soot * .7 + pore * .3)
def paving():  # 2.4 m. large pale granite slabs, 1.2 x .6, half bond, dark joints
    y, x = np.mgrid[:S, :S]; row = y // (S // 4); xs = (x + (row % 2) * S // 4) % (S // 2); ys = y % (S // 4); e = np.minimum(np.minimum(xs, S // 2 - 1 - xs), np.minimum(ys, S // 4 - 1 - ys)).astype(float); idx = (row * 2 + ((x + (row % 2) * S // 4) // (S // 2)) % 2).astype(int); q = rng.random(8)[idx]
    e2 = e + spec(1., 20) * .5; j = ss(3.2, 1.6, e2); bev = ss(1.5, 8, e2); a1, a2, i = cells(16000); g = rng.random(16000)[i]; big, mid = u(spec(1.8, 1)), u(spec(1.1, 5)); cr = cracks(4, 2., .62)
    v = (.40 + (q - .5) * .09) * (.84 + .32 * g) * (.88 + .24 * mid); v = v * (1 - .75 * j) * (1 - .55 * cr); dirt = ss(.6, 1, u(spec(1.5, 1)) + j * .25) ; a = mix(C(1, .99, .965) * v[..., None], C(.78, .70, .60) * v[..., None], dirt * .5)
    save('paving', a, bev * 5 + (rng.normal(0, .3, (S, S)) * .5) + mid * 1.2 - cr * 4 + (q - .5) * 1.5, .60 + (g - .5) * .25 + j * .25 + dirt * .1, 0, j, .8)
def asphalt():  # 2.4 m
    f1, f2, i = cells(26000); r = rng.random(26000); st = ss(0, 3.2, f2 - f1) * ss(.12, .35, r[i]); big, mid = u(spec(1.8, 1)), u(spec(1.1, 5)); tone = .11 + r[i] * .13
    v = (.07 + (tone - .07) * st) * (.8 + .4 * big) * (.9 + .2 * mid); cr = cracks(6, 3, .45); v *= 1 - .6 * cr; a = np.stack([v, v, v * 1.03], -1); a = mix(a, a * C(1.12, 1.0, .88), ss(.6, 1, mid)); save('asphalt', a, st * 1.6 + mid * 3 + big * 3 - cr * 5, .74 + (1 - st) * .16 - r[i] * st * .2, 0, cr, .75)
def concrete():  # 2.4 m. broken cast concrete with stones showing
    big, mid, f = u(spec(1.8, 1)), u(spec(1.1, 6)), u(spec(.1, 100)); a1, a2, i = cells(1500); r = rng.random(1500)[i]; agg = ss(.52, .62, u(spec(1.5, 3))); st = ss(1, 5, a2 - a1) * (r > .35) * agg; cr = cracks(9, 2.4, .5)
    v = .44 + (big - .5) * .16 + (mid - .5) * .12 + (f - .5) * .07; v = v * (1 - agg * .18) + st * (r - .55) * .30; v *= 1 - .5 * cr; a = mix(C(1, .97, .92) * v[..., None], C(.95, .86, .76) * v[..., None], ss(.5, 1, mid) * .6); save('concrete', a, mid * 5 + f * .8 + st * 3.2 - agg * 2.4 - cr * 5, .86 + (f - .5) * .1, 0, agg * .5)
def metal():  # 1.6 m. brushed, anodised: architectural metalwork
    br = u(spec(.5, 6, ax=1, ay=.02)); big = u(spec(1.9, 1)); f = u(spec(.3, 60)); dust = ss(.65, 1, u(spec(1.4, 1))); v = .62 + (br - .5) * .07 + (big - .5) * .06; a = np.stack([v, v * .995, v * .985], -1); a = mix(a, a * C(.66, .60, .54), dust * .5)
    save('metal', a, (br - .5) * .35 + big * .4, .34 + (br - .5) * .10 + dust * .28 + (f - .5) * .04, .95 - dust * .4, dust * .5, 1., 512)
def paint():  # 1.6 m. smooth lacquer under a night of ash: vehicles, machines, kiosks
    big, f = u(spec(1.9, 1)), u(spec(.3, 60)); dust = ss(.55, 1, u(spec(1.3, 2)) * .75 + f * .25); im = Image.new('L', (S * 3, S * 3)); d = ImageDraw.Draw(im)
    for _ in range(130):
        x, y = S + rng.random(2) * S; t = rng.normal(0, .35) + (np.pi / 2 if rng.random() < .25 else 0); l = rng.random() ** 2 * 230; w = int(1 + 2 * (rng.random() < .15)); val = int(70 + 185 * rng.random())
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): d.line([x + ox, y + oy, x + ox + np.cos(t) * l, y + oy + np.sin(t) * l], fill=val, width=w)
    sc = np.asarray(im)[S:2 * S, S:2 * S] / 255.; ch = ss(.965, .975, u(spec(1.2, 3)) * .6 + u(spec(.4, 24)) * .4); v = .86 + (big - .5) * .03
    a = C(1, 1, 1) * v[..., None]; a = mix(a, C(.52, .49, .46), dust * .16); a = mix(a, C(.20, .20, .21), ch); a = mix(a, C(.7, .7, .7), sc * .35); save('paint', a, big * .5 - sc * .7 - ch * 1.2, .24 + dust * .24 + sc * .16 + ch * .3, ch * .4, np.clip(dust * .12 + ch + sc * .3, 0, 1), 1., 512)
def char():  # 1.6 m. steel after a fire: scale, heat blues and bare rust
    big, mid, f = u(spec(1.8, 1)), u(spec(1.2, 4)), u(spec(.4, 40)); fl = ss(.55, .62, u(spec(1.3, 5))); v = .10 + mid * .10 + (f - .5) * .05; a = np.stack([v * 1.02, v, v * .99], -1); a = mix(a, C(.34, .17, .09) * (.6 + .8 * f)[..., None], ss(.62, .9, big) * .75); a = mix(a, C(.42, .41, .40) * (.8 + .4 * f)[..., None], fl * ss(.35, .1, big) * .7)
    save('char', a, fl * 1.8 + mid * 2.5 + f * .8, .72 + (f - .5) * .2 - fl * .1, .35 * (1 - ss(.6, .9, big)), .4, 1., 512)
def wood():  # 1.6 m. slatted oak, 16 boards running along u
    P = 16; h = S // P; y = np.arange(S) % h; pl = np.arange(S) // h; e = np.minimum(y, h - 1 - y)[:, None] * np.ones((1, S)); tone = (.82 + .36 * rng.random(P))[pl][:, None]; fib = u(spec(.5, 8, ax=1.6, ay=.03)); g = u(spec(1.4, 3, ax=1.2, ay=.06)); gap = ss(3., 1., e)
    v = (.40 + (g - .5) * .16 + (fib - .5) * .12) * tone; a = np.stack([v * 1.16, v * .84, v * .54], -1) * (1 - .85 * gap)[..., None]; save('wood', a, fib * 1.4 + ss(1, 6, e) * 4, .52 + (fib - .5) * .2 + gap * .2, 0, .15, .8, 512)
def fabric():  # .8 m. plain weave: awnings, seats, bags
    y, x = np.mgrid[:S, :S]; k = 2 * np.pi / 16; w = np.where(((x // 8) + (y // 8)) % 2 == 0, np.abs(np.sin(x * k)), np.abs(np.sin(y * k))); big, m = u(spec(1.7, 1)), u(spec(.8, 8)); v = .62 + (w - .5) * .16 + (big - .5) * .14 + (m - .5) * .1; fold = spec(2.2, 1, 9); a = C(1, 1, 1) * v[..., None]; save('fabric', a, w * 1.6 + fold * 9, .9, 0, .1 + .3 * ss(.7, 1, big), .7, 512)
def tile():  # 1.2 m. glazed wall tile, .3 x .1, straight stack: metro, kitchens, shop fronts
    y, x = np.mgrid[:S, :S]; w, h = S // 4, S // 12; H = h * 12; ys = (y * H // S) % h; xs = x % w; e = np.minimum(np.minimum(xs, w - 1 - xs), np.minimum(ys, h - 1 - ys)).astype(float); idx = (np.minimum(y * H // S // h, 11) * 4 + x // w).astype(int); q = rng.random(48)[idx]; j = ss(2.6, 1.4, e); bev = ss(1.5, 7, e); f = u(spec(1.6, 3)); d = ss(.6, 1, u(spec(1.4, 1)))
    v = .82 + (q - .5) * .07 + (f - .5) * .03; a = C(.97, 1, .985) * v[..., None]; a = mix(a, C(.34, .33, .31), j); a = mix(a, a * C(.72, .68, .62), d * .4); t = rng.normal(0, .010, 48)[idx] * xs + rng.normal(0, .02, 48)[idx] * ys; save('tile', a, bev * 3.5 + f * 1.4 + t, .12 + j * .7 + d * .22 + (f - .5) * .05, 0, j, .8, 512)
if __name__ == '__main__':
    for f in (stone, paving, asphalt, concrete, metal, paint, char, wood, fabric, tile):
        if len(sys.argv) < 2 or f.__name__ in sys.argv: f()
