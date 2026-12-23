# Paint, soot, dust and contact shadow of the streets, straight from the layout. run after a layout change: node tools/blender/city_dump.mjs > tools/blender/city_layout.json; /opt/bl/v/bin/python tools/blender/city_ground.py
#   city_ground.webp  x -22..22, z -152..30.  R road paint / pale inlay   G soot   B dust and grit
#   city_ao.webp      the whole level (layout.bounds).  G contact shadow of everything that stands on the floor
import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as N
H = os.path.dirname(os.path.abspath(__file__)); OUT = f'{H}/../../assets/textures'; L = json.load(open(f'{H}/city_layout.json')); rng = np.random.default_rng(3)
X0, X1, Z0, Z1 = -22, 22, -152, 30; W, D = 1024, 4096; kx, kz = W / (X1 - X0), D / (Z1 - Z0); SS = 2
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def noise(h, w, beta, sx=1., sy=1.):
    fy, fx = np.meshgrid(np.fft.fftfreq(h) * h * sy, np.fft.fftfreq(w) * w * sx, indexing='ij'); r = np.hypot(fx, fy); r[0, 0] = 1; a = r ** (-beta / 2 - .5); a[0, 0] = 0; n = np.fft.ifft2(a * np.exp(2j * np.pi * rng.random((h, w)))).real; n -= n.min(); r = np.argsort(np.argsort(n.ravel())); return (r / r.size).reshape(h, w)
im = Image.new('L', (W * SS, D * SS)); d = ImageDraw.Draw(im); P = lambda x, z: ((x - X0) * kx * SS, (z - Z0) * kz * SS)
def rect(x0, x1, z0, z1, f=255): d.rectangle([*P(x0, z0), *P(x1, z1)], fill=f)
def ring(x, z, r, w, f=255, a=0, b=360): p, q = P(x - r, z - r), P(x + r, z + r); d.arc([*p, *q], a, b, fill=f, width=int(w * kx * SS))
# avenue: road |x| < 11.5
for s in (-1, 1): rect(min(s * 11.5, s * 11.2), max(s * 11.5, s * 11.2), -46, 28); rect(s * 10.7 - .06, s * 10.7 + .06, -38.6, 20)
for z in np.arange(-38, 20, 5.): [rect(x - .06, x + .06, z, z + 2.4) for x in (-5.4, 5.4)]
rect(-.22, -.10, -38.6, 20); rect(.10, .22, -38.6, 20)
for z0 in (21.2, -43.6):
    for x in np.arange(-10.6, 10.7, 1.06): rect(x - .27, x + .27, z0, z0 + 3.4)
rect(.4, 10.6, 20.2, 20.6); rect(-10.6, -.4, -39.4, -39.0)
f = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 120)
def word(x, z, s, yaw, sc=(1., 2.6)):
    t = Image.new('L', (700, 160)); ImageDraw.Draw(t).text((350, 80), s, font=f, fill=255, anchor='mm'); t = t.crop(t.getbbox()); h = int(1.0 * kz * SS * sc[1]); w = int(h * t.size[0] / t.size[1] / sc[1]); t = t.resize((w, h), Image.LANCZOS); t = t.rotate(yaw, expand=True); p = P(x, z); im.paste(255, (int(p[0] - t.size[0] / 2), int(p[1] - t.size[1] / 2)), t)
word(-8.1, 6, 'BUS', 180); word(8.1, -4, 'BUS', 0); word(-8.1, -32, 'BUS', 180); word(8.1, 14, 'BUS', 0)
for x, z, s in [(2.8, 12, -1), (2.8, -28, -1), (-2.8, -6, 1), (-2.8, -30, 1)]: d.polygon([P(x, z + s * 2.2), P(x - .5, z + s * .9), P(x - .14, z + s * .9), P(x - .14, z - s * 1.4), P(x + .14, z - s * 1.4), P(x + .14, z + s * .9), P(x + .5, z + s * .9)], fill=255)
# pavement strips: a pale line every 6 m and the guide strip for the blind
for s in (-1, 1): [rect(min(s * 11.5, s * 18), max(s * 11.5, s * 18), z - .1, z + .1, 200) for z in np.arange(-45, 28, 6.)]; [rect(s * 13.2 + o - .05, s * 13.2 + o + .05, -46, 28, 230) for o in (-.18, 0, .18)]
# plaza: rings round the fountain, rays, tram tracks
for r, w, v in [(5.2, .5, 255), (7.6, .18, 230), (11, .7, 255), (15.4, .18, 230), (19, .7, 255), (24, .2, 230)]: ring(0, -121, r, w, v)
for a in np.arange(0, 360, 15): t = np.radians(a); d.line([*P(5.2 * np.cos(t), -121 + 5.2 * np.sin(t)), *P(26 * np.cos(t), -121 + 26 * np.sin(t))], fill=210 if a % 45 else 255, width=int((.10 if a % 45 else .3) * kx * SS))
rect(-22, 22, -98, -97, 0); mark = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)).resize((W, D), Image.LANCZOS)) / 255.
z, x = np.meshgrid(Z0 + (np.arange(D) + .5) / kz, X0 + (np.arange(W) + .5) / kx, indexing='ij'); n1, n2, n3 = noise(D, W, 1.7, 1, .24), noise(D, W, 1.1, 1, .24), noise(D, W, .7, 1, .24)
def boxdist(b, x, z): c, s = np.cos(b['yaw']), np.sin(b['yaw']); dx, dz = x - b['x'], z - b['z']; lx, lz = dx * c - dz * s, dx * s + dz * c; qx, qz = np.abs(lx) - b['hx'], np.abs(lz) - b['hz']; return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0)
soot, dust = np.zeros((D, W)), np.zeros((D, W)); soot += ss(.62, 1, n1) * .45; dust += ss(.5, 1, 1 - n1) * .35 + ss(.7, 1, n2) * .2
low = [b for b in L['boxes'] if b['y'] - b['hy'] < .3]
for b in low:
    if not Z0 < b['z'] < Z1: continue
    q = boxdist(b, x, z)
    if b['kind'] == 'rubble': dust = np.maximum(dust, ss(3.6, .0, q + (n2 - .5) * 3.4)); 
    if b['kind'] in ('front', 'frontBay', 'arcadeFront', 'metroFront', 'arcWall'): dust = np.maximum(dust, ss(1.8, .0, q + (n2 - .5) * 1.8) * .75)
for X, Z, R in [(-2, 16, 5.5), (10.6, -16.6, 6), (-6.4, 21, 2.6), (.6, 10.2, 3), (12, -5.4, 2.6), (-9.4, -34, 3), (4.2, -37.8, 2.4), (-12.4, -117, 3.5), (9.6, -106.4, 3), (11.6, -128.4, 6), (-9, -132.4, 2.6), (3, -5, 2.2), (-13, 5, 1.8), (7, -20, 2.4), (-3, -26, 1.6), (0, -110, 2.4), (8, -138, 2.2), (-8, -120, 1.4)]: soot = np.maximum(soot, ss(1.05, .25, np.hypot(x - X, z - Z) / R + (n2 - .5) * .9 + (n3 - .5) * .15))
Image.fromarray((np.stack([mark, np.clip(soot, 0, 1), np.clip(dust * (.6 + .8 * n3), 0, 1)], -1) * 255).astype(np.uint8)).save(f'{OUT}/city_ground.webp', quality=74, method=6)
B = L['bounds']; w, h = 512, 2048; z, x = np.meshgrid(B['z0'] + (np.arange(h) + .5) / h * (B['z1'] - B['z0']), B['x0'] + (np.arange(w) + .5) / w * (B['x1'] - B['x0']), indexing='ij'); ao = np.ones((h, w))
for b in low:
    r = min(1.6, .35 + .45 * b['hy']); q = boxdist(b, x, z); k = .55 if b['kind'] in ('car', 'bus', 'truck', 'tram') else .72; ins = ss(-.45, -.05, q); ao = np.minimum(ao, 1 - (1 - ss(-.05, r, q) ** .6) * k * np.minimum(1, .5 + b['hy'])); ao = np.where(q < -.35, .12, ao)
Image.fromarray((np.stack([ao * 0, ao, ao * 0 + .5], -1) * 255).astype(np.uint8)).save(f'{OUT}/city_ao.webp', quality=82, method=6); print({f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in ('city_ground.webp', 'city_ao.webp')})
