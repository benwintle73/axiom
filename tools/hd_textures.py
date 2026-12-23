"""Desktop surfaces from CC0 photo scans (Poly Haven, 2K).  python -I tools/hd_textures.py <folder of scans> [name...]
Each set keeps the colour balance of the drawn one it replaces, so tints, lights and baked bounce still fit.
_o: red = dirt that ignores the tint, green = roughness, blue = HEIGHT (none of these is metal)."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from multiprocessing import Pool
SRC = sys.argv[1]; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); OUT = ROOT + '/hd/textures'; S = 2048
# name: scan, quarter turns, how much of the scan's own colour stays, contrast
SETS = {'city_asphalt': ('asphalt_02', 0, .5, 1.15), 'city_paving': ('large_floor_tiles_02', 0, .6, 1.1), 'city_concrete': ('dirty_concrete', 0, .8, 1.1), 'city_stone': ('concrete_wall_007', 0, .7, 1.15), 'city_wood': ('wood_floor_worn', 0, .9, 1.0), 'city_tile': ('long_white_tiles', 1, .8, 1.0), 'city_fabric': ('rough_linen', 0, .0, 1.2)}
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, 1) ** (1 / 2.4) - .055)
def rd(n, m, q, mode='RGB'):
    im = Image.open(f'{SRC}/{n}/{m}.jpg').convert(mode).resize((S, S), Image.LANCZOS); return np.asarray(im.rotate(90 * q), np.float32) / 255
def one(name):
    scan, q, keep, con = SETS[name]; a = lin(rd(scan, 'diff', q)); nor = rd(scan, 'nor', q) * 2 - 1; arm = rd(scan, 'arm', q); h = rd(scan, 'disp', q, 'L')
    if q % 4 == 1: nor = np.stack([-nor[..., 1], nor[..., 0], nor[..., 2]], -1)  # the bumps turn with the picture
    old = lin(np.asarray(Image.open(f'{ROOT}/textures/{name}_a.webp').convert('RGB').resize((256, 256)), np.float32) / 255).mean((0, 1)); l = a @ np.float32([.2126, .7152, .0722]); m = l.mean()
    hue = a / np.maximum(l, 1e-4)[..., None]; hue = 1 + (hue / hue.mean((0, 1)) - 1) * keep; v = np.clip(l / m, .02, 6) ** con; v /= v.mean(); v *= .72 + .28 * arm[..., 0]
    if name == 'city_paving': j = np.clip((np.percentile(h, 6) - h) / .04 + .3, 0, 1); v *= 1 - .65 * j  # dirt in the joints
    out = hue * v[..., None]; out *= old / out.mean((0, 1))
    lo = np.asarray(Image.fromarray(np.uint8(np.clip(v / v.max() * 255, 0, 255))).filter(ImageFilter.GaussianBlur(6)), np.float32); lo /= lo.mean(); bare = np.clip((.8 - lo) * 1.6, 0, .8)
    lo_h, hi_h = np.percentile(h, 1), np.percentile(h, 99.5); h = np.clip((h - lo_h) / max(hi_h - lo_h, 1e-3), 0, 1)
    p = lambda x: Image.fromarray(np.uint8(np.clip(x, 0, 1) * 255 + .5)); os.makedirs(OUT, exist_ok=True)
    p(srgb(np.clip(out, 0, 1))).save(f'{OUT}/{name}_a.webp', quality=86, method=4); p(nor * .5 + .5).save(f'{OUT}/{name}_n.webp', quality=84, method=4); p(np.stack([bare, arm[..., 1], h], -1)).save(f'{OUT}/{name}_o.webp', quality=78, method=4)
    return name, scan, 'rough %.2f' % arm[..., 1].mean(), 'bare %.2f' % bare.mean(), sum(os.path.getsize(f'{OUT}/{name}_{k}.webp') for k in 'ano') // 1024, 'KB'
if __name__ == '__main__':
    with Pool(2) as P:
        for r in P.imap(one, [n for n in SETS if not sys.argv[2:] or n in sys.argv[2:]]): print(*r)
