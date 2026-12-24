# Textures of chapter 7. snow: two relief maps that tile (fine crumb 1.6 m, wind-cut drifts 7 m). r, g = normal, b = height.
# run: PH=folder /opt/bl/v/bin/python tools/blender/sg_tex.py [snow drift ice sets]   writes the phone copies as well
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from in_tex import *
MOB = os.path.join(OUT, '../mobile/textures'); G_ = lambda: np.mgrid[:S, :S]
def rel(name, h, k, q=88):
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k; n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); hh = (h - h.min()) / (h.max() - h.min()); im = im8(np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, hh], -1)); im.save(f'{OUT}/sg_{name}_n.webp', quality=q, method=6); im.resize((512, 512), Image.LANCZOS).save(f'{MOB}/sg_{name}_n.webp', quality=80, method=6); print(name, 'slope', round(float(np.hypot(gx, gy).mean()), 3))
def snow():  # wind-packed crumb: soft lumps, small plates broken out of the crust, grains
    f1, f2, i = cells(2600); q = rng.random(2600); lump = ss(0, 6, f2 - f1) * q[i]; crust = ss(.52, .60, u(spec(1.5, 3))); g = u(spec(.35, 90)); m = u(spec(1.3, 4))
    rel('snow', blur(crust * 2.2 + m * 5.5 + lump * (1 - crust) * 1.5 + spec(1.6, 6, 60) * .8, 1.0) + g * 1.25, .62)
def drift():  # the wind cuts tongues and ripples into it: long in x, steep on the lee side
    y, x = G_(); w = spec(2.1, 1, 24, ax=.42) * 26; r = np.sin((y + w + spec(2.2, 1, 9) * 22) / S * 2 * np.pi * 26); rip = np.where(r > 0, r ** .8, -np.abs(r) ** 1.6); on = ss(.35, .75, u(spec(1.8, 1, 10)))
    tong = u(spec(1.75, 2, 60, ax=.30)); st = np.floor(tong * 5) / 5 + ss(.0, .35, tong * 5 % 1) / 5; rel('drift', blur(rip * 1.5 * on + st * 15 + spec(1.9, 1, 14, ax=.5) * 3.2, 1.6), .8)
def ice():  # creek ice: dark, milky veins, cracks, snow frozen in. albedo + relief
    f1, f2, i = cells(38); g1, g2, k = cells(210); cr = ss(2.6, .4, f2 - f1 + spec(1.4, 6) * 1.4) ; c2 = ss(1.4, .2, g2 - g1 + spec(1.2, 9) * .8) * (rng.random(210)[k] > .5); milk = u(spec(1.7, 1)); bub = ss(.93, .99, u(spec(.6, 40))) * ss(.5, .9, milk); f = u(spec(.5, 50))
    a = mix(C(.045, .075, .085), C(.42, .50, .54), ss(.45, 1, milk) * .7 + f * .06); a = mix(a, C(.72, .78, .82), np.clip(cr * .75 + c2 * .45 + bub * .5, 0, 1)); im = im8(a); im.save(f'{OUT}/sg_ice_a.webp', quality=80, method=6); im.resize((512, 512), Image.LANCZOS).save(f'{MOB}/sg_ice_a.webp', quality=76, method=6); rel('ice', milk * 5 - cr * 2.2 - c2 * 1.1 + f * .35 + blur(cr, 5) * 4, .5)

# ---- photographed sets (Poly Haven, CC0): 1k jpgs in the folder named by PH. Made paler and greyer, so that the tint of a model decides. o: r = where the paint is gone, g = roughness, b = metal
PHD = os.environ.get('PH', '/tmp/ph')
def ph(src, name, gain=.55, sat=.45, metal=0, bare=None, nk=1., rot=False):
    L_ = lambda k: np.asarray(Image.open(f'{PHD}/{src}_{k}.jpg').convert('RGB').resize((S, S), Image.LANCZOS)) / 255.; a, n, o = L_('a'), L_('n'), L_('o')
    if rot: a, o = np.rot90(a), np.rot90(o); n = np.rot90(n); n = np.stack([1 - n[..., 1], n[..., 0], n[..., 2]], -1)
    lin = a ** 2.2; g = lin @ np.array([.3, .59, .11]); b = bare(a) if bare else np.zeros((S, S)); c = g[..., None] + (lin - g[..., None]) * sat; c = c * gain / c.mean(); c = np.clip(c, 0, 1) ** (1 / 2.2); r = o[..., 1]
    if nk != 1: v = n * 2 - 1; v[..., :2] *= nk; v /= np.linalg.norm(v, axis=-1, keepdims=True); n = v * .5 + .5
    for q, im, ql in (('a', c, 80), ('n', n, 82), ('o', np.stack([b, r, np.full((S, S), float(metal))], -1), 66)): im = im8(im); im.save(f'{OUT}/sg_{name}_{q}.webp', quality=ql, method=6); im.resize((512, 512), Image.LANCZOS).save(f'{MOB}/sg_{name}_{q}.webp', quality=ql - 6, method=6)
    print(name, np.round(c.reshape(-1, 3).mean(0), 3), 'rough', round(float(r.mean()), 2))
def sets():
    ph('blue_painted_planks', 'lap', .50, .25, bare=lambda a: ss(.02, -.06, a[..., 2] - a[..., 0])); ph('stone_wall_04', 'stone', .30, .5, nk=1.3); ph('wood_planks_grey', 'grey', .22, .9, nk=1.2); ph('lichen_rock', 'rock', .16, .55, nk=1.3); ph('worn_corrugated_iron', 'iron', .34, .8, .7); ph('linoleum_brown', 'lino', .50, .15)
if __name__ == '__main__':
    for n in sys.argv[1:] or ['snow', 'drift', 'ice', 'sets']: globals()[n]()
