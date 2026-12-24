"""The morning sky from a CC0 capture (Poly Haven, kloppenheim_06_puresky, 8K).  python -I tools/country_sky.py <file.hdr>
Upper half only, turned so that its glow stands at the sun of the layout. Stored as (value / 6) ^ (1 / 2.4); day.js undoes that. Prints the colours the haze should have."""
import sys, os
import numpy as np
from PIL import Image
def read(p):
    f = open(p, 'rb')
    while f.readline().strip() != b'': pass
    l = f.readline().split(); h, w = int(l[1]), int(l[3]); d = f.read(); o = 0; out = np.empty((h // 2 + 64, w, 4), np.uint8)
    for y in range(len(out)):
        o += 4; row = bytearray()
        while len(row) < w * 4:
            n = d[o]
            if n > 128: row += d[o + 1:o + 2] * (n - 128); o += 2
            else: row += d[o + 1:o + 1 + n]; o += n + 1
        out[y] = np.frombuffer(bytes(row), np.uint8).reshape(4, w).T
    return out[..., :3] * np.exp2(out[..., 3:].astype(np.float32) - 136), h
AZ_SUN, AZ_SRC, ROOT = 115., 218., os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
a, H = read(sys.argv[1]); w = a.shape[1]; a = np.roll(a, int(round((AZ_SUN - AZ_SRC) / 360 * w)), 1); a = a[:H // 2]
rng = np.random.default_rng(1); e = np.clip(a / 6, 0, 1) ** (1 / 2.4) * 255 + rng.normal(0, .45, a.shape)
im = Image.fromarray(np.uint8(np.clip(e + .5, 0, 255)))
for dirn, W in (('hd/textures', 8192), ('textures', 3072)): os.makedirs(f'{ROOT}/{dirn}', exist_ok=True); p = f'{ROOT}/{dirn}/mc4_sky.webp'; im.resize((W, W // 4), Image.LANCZOS).save(p, quality=90, method=5); print(W, os.path.getsize(p) // 1024, 'KB')
el = lambda d: int(H // 2 - d / 180 * H)
for d in (1, 4, 10, 20, 40, 80): print('el', d, *[np.round(np.median(a[el(d + 1):el(d) + 1, int(max(0, (z - 12) / 360 * w)):int((z + 12) / 360 * w)], (0, 1)), 2) for z in (25, 115, 205, 295)])
