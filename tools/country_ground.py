"""Ground layers for the open country, from CC0 photo scans (Poly Haven).  python -I tools/country_ground.py <folder of scans>
Writes mc4_g<i>_a (colour) and mc4_g<i>_n (red, green = bump, blue = height), 1024 px on desktop and 512 on phones. land.js stacks them into two texture arrays."""
import sys, os
import numpy as np
from PIL import Image
SRC, ROOT = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
# scan, mean colour it is moved towards (linear), how far
LAYERS = [('leafy_grass', (.085, .125, .030), .55), ('forest_ground_04', (.100, .070, .040), .35), ('brown_mud_02', (.120, .085, .055), .4), ('rock_face_03', (.200, .185, .160), .5), ('river_small_rocks', (.190, .180, .160), .4), ('gravel_road', (.190, .170, .145), .4), ('withered_grass', (.215, .175, .085), .5)]
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, 1) ** (1 / 2.4) - .055); tot = [0, 0]
for i, (n, to, k) in enumerate(LAYERS):
    rd = lambda m, mode='RGB': np.asarray(Image.open(f'{SRC}/{n}/{m}.jpg').convert(mode).resize((1024, 1024), Image.LANCZOS), np.float32) / 255
    a, nor, arm, h = lin(rd('diff')), rd('nor'), rd('arm'), rd('disp', 'L'); a = a * (.6 + .4 * arm[..., :1]); m = a.mean((0, 1)); a = a * (1 + (np.float32(to) / m - 1) * k); lo, hi = np.percentile(h, 1), np.percentile(h, 99); h = np.clip((h - lo) / max(hi - lo, 1e-3), 0, 1); print(i, n, np.round(m, 3), '->', np.round(a.mean((0, 1)), 3), 'rough %.2f' % arm[..., 1].mean())
    A, N = Image.fromarray(np.uint8(srgb(np.clip(a, 0, 1)) * 255 + .5)), Image.fromarray(np.uint8(np.stack([nor[..., 0], nor[..., 1], h], -1) * 255 + .5))
    for j, (d, s) in enumerate((('hd/textures', 1024), ('textures', 512))):
        for im, c, q in ((A, 'a', 88), (N, 'n', 88)): p = f'{ROOT}/{d}/mc4_g{i}_{c}.webp'; im.resize((s, s), Image.LANCZOS).save(p, quality=q, method=5); tot[j] += os.path.getsize(p)
print('KB', [t // 1024 for t in tot])
