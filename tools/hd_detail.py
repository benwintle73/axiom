"""Close-up grain for hands and guns, desktop only, from CC0 scans.  python -I tools/hd_detail.py <folder of scans>
hd/textures/grain_{leather,cloth,metal}.webp: red, green = slope, blue = height around .5"""
import sys, os
import numpy as np
from PIL import Image
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/hd/textures'); os.makedirs(OUT, exist_ok=True); S = 1024
def rd(n, m, mode): return Image.open(f'{SRC}/{n}/{m}.jpg').convert(mode).resize((S, S), Image.LANCZOS)
for name, scan, use in (('leather', 'brown_leather', 'nor'), ('cloth', 'rough_linen', 'nor'), ('metal', 'blue_metal_plate', 'rough')):
    if use == 'nor': n = np.asarray(rd(scan, 'nor', 'RGB'), np.float32) / 127.5 - 1; xy = n[..., :2]; h = np.asarray(rd(scan, 'disp', 'L'), np.float32) / 255
    else:  # scratches and handling marks live in the roughness of a painted plate
        h = np.asarray(rd(scan, 'arm', 'RGB'), np.float32)[..., 1] / 255; xy = np.stack([np.roll(h, 1, 1) - np.roll(h, -1, 1), np.roll(h, 1, 0) - np.roll(h, -1, 0)], -1) * 2
    flat = lambda a: a - np.asarray(Image.fromarray(np.float32(a)).resize((40, 40), Image.BOX).resize((S, S), Image.BICUBIC))  # only the fine part
    h = flat(h); h = h / (3.2 * h.std() + 1e-5) * .5 + .5; xy = np.stack([flat(xy[..., i]) for i in (0, 1)], -1); xy = xy / (3.2 * xy.std() + 1e-5) * .5 + .5
    Image.fromarray(np.uint8(np.clip(np.dstack([xy, h]), 0, 1) * 255)).save(f'{OUT}/grain_{name}.webp', quality=84, method=5); print(name, os.path.getsize(f'{OUT}/grain_{name}.webp') // 1024, 'KB')
