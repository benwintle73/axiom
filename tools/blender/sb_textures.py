# Tileable surfaces of Alder Reach (albedo, normal, ORM), 1024: board (painted lap boards), shingle (mossy slates), lawn (drowned grass), bark (cherry).
# run: /opt/bl/v/bin/python tools/blender/sb_textures.py [name ...]
import sys; import city_textures as ct
from city_textures import *
def save(name, alb, h, rough, bare, k=1., size=S):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k; n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); one = np.ones((S, S))
    p = lambda a, z=size: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).resize((z, z), Image.LANCZOS)
    p(alb).save(f'{OUT}/sb_{name}_a.webp', quality=74, method=6); p(n * .5 + .5).save(f'{OUT}/sb_{name}_n.webp', quality=62, method=6); p(np.stack([bare * one, rough * one, 0 * one], -1), 512).save(f'{OUT}/sb_{name}_o.webp', quality=62, method=6)
    print(name, 'mean', alb.mean().round(3), sum(os.path.getsize(f'{OUT}/sb_{name}_{q}.webp') for q in 'ano') // 1024, 'KB')
def board():  # 2.4 m. 15 lapped boards, white paint that has had one bad winter
    P = 15; yy = np.arange(S) * P / S; pl = yy.astype(int); t = (yy - pl)[:, None] * np.ones((1, S)); r = rng.random(P)[pl][:, None]  # t 0 = top of the board (under the lap above)
    fib = u(spec(.6, 6, ax=1.4, ay=.03)); big, mid, f = u(spec(1.8, 1)), u(spec(1.2, 6)), u(spec(.3, 60)); x = np.arange(S)[None] * np.ones((S, 1)); joint = np.zeros((S, S))
    for i in range(P): jx = rng.integers(0, S); joint[pl == i] = np.maximum(0, 1 - np.abs((x[pl == i] - jx + S / 2) % S - S / 2) / 1.6)
    lap = ss(.10, .0, t); lip = ss(.93, 1., t); fl = ss(.825, .86, u(spec(1.1, 3, ax=.7)) * .62 + fib * .26 + t * .16) # flakes start at the lower lip
    v = .84 + (r - .5) * .05 + (big - .5) * .06 + (fib - .5) * .05; run = u(spec(1.2, 2, ax=1., ay=.06)); a = C(1, 1, .985) * v[..., None]; a = mix(a, C(.70, .72, .62), ss(.62, 1, run * .6 + mid * .4) * .32); a = mix(a, C(.44, .39, .33) * (.7 + .6 * fib)[..., None], fl * .9); a *= (1 - .42 * lap - .5 * joint)[..., None]
    save('board', a, (1 - t) * -11 + lap * -3 + fib * .8 - fl * 1.2 - joint * 3 + lip * -3, .52 + (f - .5) * .1 + fl * .34 + lap * .2, fl * .95, .9)
def shingle():  # 2.4 m. slates in 12 courses, moss in the joints
    R, K = 12, 8; Y, X = np.mgrid[:S, :S]; row = Y * R // S; t = (Y * R / S) % 1; xs = (X * K / S + (row % 2) * .5 + rng.random(R)[row] * .12) % K; c = xs.astype(int); fx = xs % 1; r = rng.random((R, K))[row, c]; r2 = rng.random((R, K))[row, c]
    big, mid, f = u(spec(1.7, 1)), u(spec(1.1, 6)), u(spec(.5, 30)); w = (mid - .5) * .02; j = ss(.035, .012, np.minimum(fx, 1 - fx) + w); low = ss(.90 + r2 * .07, .97 + r2 * .03, t + w * 2); top = ss(.12, .0, t)
    v = .26 + (r - .5) * .11 + (mid - .5) * .07 + (f - .5) * .05; a = C(.93, .98, 1.04) * v[..., None]; a = mix(a, a * C(1.12, .98, .86), ss(.6, 1, r2) * .8); a *= (1 - .62 * j - .5 * top)[..., None]; moss = ss(.62, .82, big * .55 + mid * .25 + np.maximum(j, low) * .28); lich = ss(.90, .95, u(spec(1.0, 10)) + (r - .5) * .1)
    a = mix(a, C(.30, .36, .15) * (.5 + .8 * f)[..., None], moss * .85); a = mix(a, C(.62, .64, .55), lich * .55); save('shingle', a, t * 9 - j * 5 + (r - .5) * 5 + mid * 1.5 + moss * (3 + f * 4) + f, .60 + moss * .3 + (f - .5) * .12, moss * .8 + lich * .3, .75)
def lawn():  # 2.4 m. a good lawn after six months under water: long blades combed flat, silt, clover
    im = Image.new('RGB', (S * 2, S * 2), (54, 56, 36)); hm = Image.new('L', (S * 2, S * 2), 60); d, h = ImageDraw.Draw(im), ImageDraw.Draw(hm); fl = spec(2., 1, 5); pal = [(66, 82, 40), (84, 98, 48), (104, 112, 60), (122, 116, 72), (58, 72, 40), (96, 88, 58), (134, 132, 88)]
    for i in range(26000):
        x, y = rng.random(2) * S; a = fl[int(y), int(x)] * 1.1 + rng.normal(0, .5); l = 22 + 46 * rng.random(); k = i / 26000; c = np.array(pal[rng.integers(0, 7)]) * (.55 + .55 * k); c = tuple(int(q) for q in c); q = [(x, y)]
        for s in range(3): a += rng.normal(0, .18); q.append((q[-1][0] + np.cos(a) * l / 3, q[-1][1] + np.sin(a) * l / 3))
        for ox in (0, S):
            for oy in (0, S):
                p = [((px + ox - S * .5) * 1., (py + oy - S * .5) * 1.) for px, py in q]
                for sx in (0, S):
                    for sy in (0, S): pp = [(m + sx, n + sy) for m, n in p]; d.line(pp, fill=c, width=2); h.line(pp, fill=int(60 + 190 * k), width=2)
    cut = lambda q: np.asarray(q.crop((S // 2, S // 2, S // 2 + S, S // 2 + S))).astype(float) / 255
    a, z = cut(im) ** 1., cut(hm); big, mid = u(spec(1.8, 1)), u(spec(1.2, 6)); silt = ss(.55, .85, big * .7 + (1 - z) * .3 + (mid - .5) * .2); a = mix(a, C(.40, .35, .26) * (.75 + .4 * mid)[..., None], silt * .72); save('lawn', a, z * 6 + mid * 2, .82 - silt * .1, silt * .5, .7)
def bark():  # 1.2 m. cherry: dark satin bands, pale lenticels, lichen
    big, mid, f = u(spec(1.7, 1)), u(spec(1.2, 4)), u(spec(.4, 40)); band = u(spec(1.1, 3, ax=.12, ay=1.)); len_ = ss(.82, .9, u(spec(.7, 14, ax=.25, ay=1.)) * .7 + band * .3); crack = ss(.05, .0, np.abs(u(spec(1.5, 3, ax=1., ay=.35)) - .5)); li = ss(.74, .84, big * .7 + mid * .3)
    v = .20 + band * .10 + (mid - .5) * .06; a = C(1.05, .92, .84) * v[..., None]; a = mix(a, C(.46, .40, .34), len_ * .6); a *= (1 - .55 * crack)[..., None]; a = mix(a, C(.50, .54, .44) * (.7 + .5 * f)[..., None], li * .6); save('bark', a, band * 3 - crack * 6 + len_ * 2 + li * f * 4 + mid * 3, .74 + (f - .5) * .1, li * .5, .9, 512)
if __name__ == '__main__':
    for f in (board, shingle, lawn, bark):
        if len(sys.argv) < 2 or f.__name__ in sys.argv: f()
