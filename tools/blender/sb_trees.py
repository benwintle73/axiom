# Blossom trees, hedges, the conifer wall at the edge, reeds and bushes. Trunks fill the .56 m tree box up to 2 m. run: [LO=1] /opt/bl/v/bin/python tools/blender/sb_trees.py
from sb_lib import *
L = []
def new(n): m = M(n); L.append(m); return m
def limb(m, P, R, seg=8, tint='#ffffff'):
    P = np.array(P, float); n = len(P); seg = 4 if LO and max(R) < .12 else 5 if LO else seg; t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t[0], (0, 0, 1)); u /= np.linalg.norm(u); V, F, U = [], [], []; acc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / 1.2
    for i in range(n): u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u); V += [P[i] + R[i] * (1 + (.12 * np.sin(3 * a + i) if R[i] > .12 else 0)) * (np.cos(a) * u + np.sin(a) * w) for a in np.arange(seg) * 2 * np.pi / seg]
    for i in range(n - 1):
        for j in range(seg): k = (j + 1) % seg; c = max(.25, round(2 * np.pi * R[0] / 1.2 * 4) / 4) / seg; F.append([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j]); U.append([(j * c, acc[i]), ((j + 1) * c, acc[i]), ((j + 1) * c, acc[i + 1]), (j * c, acc[i + 1])])
    m.add(V, F, 'bark', tint, ang=80, uv=U)
def tree(name, sd, kinds, size, ncard, crown=(4.6, 3.4, 2.5), forks=5, spread=(.75, 1.05), bark='#ffffff', tint='#ffffff'):
    cl.rng = rng_ = np.random.default_rng(sd); m = new(name); R = lambda a, b: a + (b - a) * rng_.random(); tips = []; cy, cr, ch = crown
    lean = rng_.normal(0, .05, 2); T = [(0, -.1, 0), (0, .15, 0), (lean[0] * .5, .8, lean[1] * .5), (lean[0], 1.5, lean[1]), (lean[0] * 1.6, 2.1, lean[1] * 1.6)]; limb(m, T, [.36, .28, .235, .225, .21], 10, bark); base = V3(*T[-1])
    for k in range(6): a = k * 1.05 + R(0, .4); limb(m, [(.16 * np.cos(a), .35, .16 * np.sin(a)), (.28 * np.cos(a), .12, .28 * np.sin(a)), (.42 * np.cos(a), -.08, .42 * np.sin(a))], [.10, .09, .05], 5, bark) if not LO else 0
    def grow(p, d, r, l, lev):
        n = 5; P = [p]; q = p.copy(); e = d.copy()
        for i in range(1, n): e = e + rng_.normal(0, .16, 3) + np.array([0, .10 if lev < 2 else -.05, 0]); e /= np.linalg.norm(e); q = q + e * l / (n - 1); q[1] = max(q[1], 2.35); P.append(q.copy())
        limb(m, P, np.linspace(r, r * .55, n), 7 if lev < 1 else 5, bark) if not (LO and lev > 1) else None
        if lev >= 1: tips.extend([(P[i], lev) for i in ((2, 3, 4) if lev > 1 else (3, 4))])
        if lev < 2:
            for k in range(3 if lev == 0 else 3):
                s = P[4] if k == 0 else P[2 + k % 3 - (k == 2)]; f = e + rng_.normal(0, .55, 3) + np.array([0, .12, 0]); f /= np.linalg.norm(f); grow(s, f, r * .55, l * R(.6, .8), lev + 1)
    for k in range(forks): a = k * 2 * np.pi / forks + R(-.35, .35); s = R(*spread); grow(base + (0, -R(0, .3), 0), np.array([np.cos(a) * np.sin(s), np.cos(s), np.sin(a) * np.sin(s)]), .13, R(1.5, 2.0), 0)
    P = np.array([t[0] for t in tips]); C = V3(P[:, 0].mean(), cy - .5, P[:, 2].mean()); mx = np.percentile(np.linalg.norm((P - C) * (1, 1.2, 1), axis=1), 90)
    for i in range(ncard // 2 if LO else ncard):
        t = tips[rng_.integers(len(tips))]; p = t[0] + rng_.normal(0, .24, 3); p[1] = max(p[1], 2.25); o = (p - C) * (1, 1.2, 1); k = np.linalg.norm(o) / mx; n = o / (np.linalg.norm(o) + 1e-6) + (0, .45, 0); f = n * .5 + rng_.normal(0, .7, 3); s = size * R(.75, 1.3) * (1.3 if LO else 1); kd = kinds[rng_.integers(len(kinds))]; g = tint if isinstance(tint, str) else tint[rng_.integers(len(tint))]
        ao = np.clip(.42 + .55 * k + .12 * (p[1] - cy) / ch, .35, 1); m.leaf(p, n, s * (1.75 if kd.startswith('spray') else 1), kd, h=s * (.9 if kd.startswith('spray') else 1), ao=ao, face=f, tint=g, roll=R(-.5, .5) if kd.startswith('magn') else None)
    cl.rng = np.random.default_rng(sd + 100); return m
CH = ['cherry0', 'cherry1', 'cherry2', 'cherry0', 'cherry1', 'spray0', 'spray1']
tree('cherry0', 11, CH, .62, 860); tree('cherry1', 25, CH, .62, 860, (4.9, 3.2, 2.8), 4, (.55, .95)); tree('cherry2', 37, ['cherry2', 'cherry2', 'spray0', 'cherry0'], .62, 800, (4.4, 3.6, 2.2), 6, (.9, 1.15), tint=['#ffd9e0', '#ffe6ea', '#f7c6d2'])
tree('magnolia', 41, ['magnolia0', 'magnolia1'], .58, 680, (4.6, 2.9, 2.8), 5, (.5, .85), '#d8d4cc')
rng = cl.rng = np.random.default_rng(9)
def skin(m, o, u, w, h, n, kinds, size, tint='#ffffff', out=.03, ao0=.45, up=.15):  # leaf cards over a flat face
    o, u = V3(*o), V3(*u); f = np.cross(u, UP) if isinstance(up, float) else V3(0, 1, 0); v = UP if isinstance(up, float) else V3(*up); nx, ny = max(1, round(w / size / .62)), max(1, round(h / size / .62)); 
    if LO: nx, ny = max(1, round(nx * .7)), max(1, round(ny * .7)); size *= 1.35
    for i in range(nx):
        for j in range(ny): a, b = w * (i + .5 + rng.uniform(-.3, .3)) / nx, h * (j + .5 + rng.uniform(-.3, .3)) / ny; p = o + u * a + v * b + f * rng.uniform(out - .05, out); q = f + rng.normal(0, .22, 3); m.leaf(p, f + (0, .35, 0) + rng.normal(0, .2, 3), size * rng.uniform(.8, 1.15), kinds[rng.integers(len(kinds))], ao=np.clip(ao0 + .55 * b / h + rng.uniform(-.1, .1), .3, 1) if isinstance(up, float) else rng.uniform(.8, 1), face=q, tint=tint)
m = new('hedge'); HK = ['hedge0', 'hedge1']; m.b2((-2.14, -.05, -.38), (2.14, 1.16, .38), 'fabric', '#1c2412', 0)
for (o, u, w) in WALLS(4.34, .84).values(): skin(m, o, u, w, 1.2, 1, HK, .52)
skin(m, (-2.15, 1.20, .42), (1, 0, 0), 4.3, .84, 1, HK, .5, up=(0, 0, -1))
for n in range(2):  # the wall of conifers: 4 m of it, 5 m high, faces +z, front on z 0
    m = new(f'wall{n}'); m.b2((-2.02, -.1, -.5), (2.02, 4.5, -.10), 'fabric', '#121a10', 0); skin(m, (-2, -.05, -.02), (1, 0, 0), 4, 4.7, 1, ['conifer0', 'conifer1'], 1.0, ao0=.35)
    for i in range(7 if LO else 9): x = -1.9 + 3.8 * i / (6 if LO else 8); m.leaf((x + rng.normal(0, .1), 4.75 + rng.uniform(-.1, .45), -.25), (0, .5, 1), 1.0, f'conifer{i % 2}', h=1.3, roll=rng.normal(0, .12), face=(rng.normal(0, .3), 0, 1))
for n in range(2):
    m = new(f'reeds{n}'); [m.leaf((rng.normal(0, .35), .52 + .12 * n, rng.normal(0, .35)), (0, .8, .5), .7, f'reed{(i + n) % 2}', h=1.1 + .25 * n, roll=rng.normal(0, .08), face=(np.cos(i * 1.3), 0, np.sin(i * 1.3)), ao=.9) for i in range(4 if LO else 8)]
m = new('bush'); m.lathe([(.3, -.05), (.46, .3), (.36, .62), (.05, .75)], 7, 'fabric', '#1c2412')
for i in range(12 if LO else 30): t, h = rng.uniform(0, 6.28), rng.uniform(-.1, 1); d = V3(np.cos(t) * np.sqrt(1 - max(h, 0) ** 2), h, np.sin(t) * np.sqrt(1 - max(h, 0) ** 2)); m.leaf(V3(0, .38, 0) + d * (.5, .42, .5), d + (0, .3, 0), .5, ['green', 'hedge1', 'hedge0'][i % 3], face=d + rng.normal(0, .3, 3), ao=.55 + .4 * max(h, 0))
m = new('rosebush'); 
for i in range(14 if LO else 34): t, h = rng.uniform(0, 6.28), rng.uniform(0, 1); d = V3(np.cos(t) * np.sqrt(1 - h ** 2), h, np.sin(t) * np.sqrt(1 - h ** 2)); m.leaf(V3(0, .35, 0) + d * (.42, .55, .42), d + (0, .3, 0), .48, ['rose0', 'rose1', 'ivy'][i % 3], face=d + rng.normal(0, .3, 3), ao=.6 + .4 * h)
if __name__ == '__main__': bake_write('sb_trees', L, 20)
