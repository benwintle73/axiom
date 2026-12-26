"""How high the first thing is that rain meets, over all of Blackout. roofs.py PACK OUT.png: x -24..24, z -154..46, 512 x 2048, height in two bytes (R high, G low), metres = v/65535*24-1"""
import sys, json, struct, numpy as np
from PIL import Image
PACK, OUT = sys.argv[1:3]; X0, X1, Z0, Z1, W, H = -24., 24., -154., 46., 512, 2048; top = np.full((H, W), -1., 'f4')
SKIP = ('decal', 'leaf', 'lamp', 'blink', 'neon', 'win', 'casing', 'hole', 'hull', 'weapon', 'bot_', 'pulse', 'craze', 'mat_4', 'mat_6')
def geo(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; out = []
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0) or np.dtype(t).itemsize * k; r = np.lib.stride_tricks.as_strided(np.frombuffer(B, t, offset=o, count=(a['count'] - 1) * st // np.dtype(t).itemsize + k), (a['count'], k), (st, np.dtype(t).itemsize)); return r.copy()
    for m in j['meshes']:
        for p in m['primitives']: out.append((acc(p['attributes']['POSITION']).astype('f4'), acc(p['indices']).reshape(-1, 3)))
    assert all('rotation' not in x and 'matrix' not in x and 'scale' not in x for x in j['nodes']), f; return out
n = 0; S = json.load(open(PACK + '/scene.json')); sx, sz = W / (X1 - X0), H / (Z1 - Z0)
for p in S['pieces']:
    if p['mat'].startswith(SKIP) or any(k in p['mat'] for k in SKIP) or p['max'][0] < X0 or p['min'][0] > X1 or p['max'][2] < Z0 or p['min'][2] > Z1: continue
    for v, t in geo(f"{PACK}/mesh/{p['file']}.glb"):
        T = v[t]; a = np.stack([(T[..., 0] - X0) * sx, (T[..., 2] - Z0) * sz], -1); lo, hi = a.min(1), a.max(1); d = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]); ok = (hi[:, 0] > 0) & (lo[:, 0] < W) & (hi[:, 1] > 0) & (lo[:, 1] < H) & (np.abs(d) > 1e-5)
        for q, y, l, h, D in zip(a[ok], T[ok][..., 1], lo[ok], hi[ok], d[ok]):
            x0, x1, z0, z1 = max(0, int(np.ceil(l[0] - .5))), min(W - 1, int(np.floor(h[0] - .5))), max(0, int(np.ceil(l[1] - .5))), min(H - 1, int(np.floor(h[1] - .5)))
            if x1 < x0 or z1 < z0: continue
            gx, gz = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(z0, z1 + 1) + .5); b1 = ((gx - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (gz - q[0, 1])) / D; b2 = ((q[1, 0] - q[0, 0]) * (gz - q[0, 1]) - (gx - q[0, 0]) * (q[1, 1] - q[0, 1])) / D; i = (b1 >= -1e-4) & (b2 >= -1e-4) & (b1 + b2 <= 1.0001)
            s = top[z0:z1 + 1, x0:x1 + 1]; yy = y[0] + b1 * (y[1] - y[0]) + b2 * (y[2] - y[0]); s[i] = np.maximum(s[i], yy[i]); n += 1
from scipy.ndimage import grey_opening
top = grey_opening(top, size=(3, 3)); top = np.clip(top, -1, 23); v = np.round((top + 1) / 24 * 65535).astype('u4'); im = np.zeros((H, W, 3), 'u1'); im[..., 0] = v >> 8; im[..., 1] = v & 255; Image.fromarray(im).save(OUT)
print('triangles', n, 'open to the sky', round(float((top < .5).mean()), 3)); Image.fromarray((np.clip(top / 12, 0, 1) * 255).astype('u1')).rotate(90, expand=True).save(OUT.replace('.png', '_look.png'))
