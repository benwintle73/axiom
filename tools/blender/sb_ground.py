# What lies on the ground of Alder Reach under the water: R road paint, G silt, B fallen petals. x -45..45, z -45..61, image down = +z.
# run: /opt/bl/v/bin/python tools/blender/sb_ground.py   (reads the layout through node)
import json, subprocess, city_atlas as ca
from city_atlas import *
W, H = 1440, 1696; K = 16.; X0, Z0 = -45, -45; rng = np.random.default_rng(3); ca.rng = rng
L = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "import('%s').then(m=>console.log(JSON.stringify(m.layout.boxes)))" % os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src/level/suburb/layout.js'))]))
px = lambda x, z: ((x - X0) * K, (z - Z0) * K); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); R_ = lambda x0, z0, x1, z1, v=255: d.rectangle([*px(x0, z0), *px(x1, z1)], fill=v)
for z in np.arange(-41, 60, 3.2):
    if not (1 < z < 15 or -37.5 < z < -31 or -29.5 < z < -26 or 41 < z < 46): R_(-.07, z, .07, z + 1.5)
for x in np.arange(-44, 44, 3.2):
    if abs(x) > 7: R_(x, 7.93, x + 1.5, 8.07)
for x in np.arange(-4.2, 4.2, 1.05): R_(x, 13.6, x + .55, 16.2); R_(x, -.4, x + .55, 2.2); R_(x, -37.4, x + .55, -34.6)
for s in (-1, 1): R_(s * 4.2 - .3 if s > 0 else -4.45, 17, 4.35 if s > 0 else -4.35, 41); R_(s * 4.4 - .05, -30, s * 4.4 + .05, -2)
def word(t, x, z, w, h):
    f = F('Black', 100); b = f.getbbox(t); q = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(q).text((-b[0], -b[1]), t, font=f, fill=255); q = q.resize((int(w * K), int(h * K)), Image.LANCZOS); im.paste(q, tuple(int(v) for v in px(x - w / 2, z - h / 2)), q)
word('SLOW', 2.3, 43.6, 2.8, 3.2); word('SCHOOL', 0, -28, 6.4, 3)
n = u(noise(H, W, 1.1, 8)); paint = np.asarray(im.filter(ImageFilter.GaussianBlur(.5))).astype(float) / 255 * (.45 + .55 * ss(.12, .4, n))
zz, xx = np.mgrid[:H, :W]; x = X0 + xx / K; z = Z0 + zz / K; big, mid = u(noise(H, W, 1.8)), u(noise(H, W, 1.2, 4)); silt = ss(.45, .95, big * .55 + mid * .35); edge = np.minimum(np.abs(np.abs(x) - 4.6), np.where(np.abs(x) > 5, np.minimum(np.abs(z - 3.6), np.abs(z - 12.4)), 99)); silt = np.maximum(silt * .8, ss(1.1, 0, edge + (mid - .5)) * .8)
pet = np.zeros((H, W))
for b in L:
    r = np.hypot(np.maximum(np.abs(x - b['x']) - b['hx'], 0), np.maximum(np.abs(z - b['z']) - b['hz'], 0))
    if b['kind'] == 'tree': pet = np.maximum(pet, ss(4.6, .6, r + (mid - .5) * 3))
    elif b['y'] - b['hy'] < .3 and b['kind'] in ('house', 'homeWall', 'schoolWing', 'hedge', 'fence', 'bank', 'edge'): silt = np.maximum(silt, ss(.9, 0, r + (mid - .5) * .5) * .75)
pet = np.maximum(pet, ss(.66, .95, big[::-1] * .5 + mid * .5) * .5)
Image.fromarray((np.clip(np.stack([paint, silt, pet], -1), 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/sb_ground.webp', quality=74, method=6); print(os.path.getsize(f'{OUT}/sb_ground.webp') // 1024, 'KB')
