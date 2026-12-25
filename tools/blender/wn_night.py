# The city round the hospital by night, with nothing burning in it: roofs under snow, black windows, the Exchange over all. Local: feet of the hospital at 0, looks to +z. Also wn_night.json: where a lamp could stand on a roof or a post. Run as said in wn_nkit.py
from wn_nkit import *
LO = 0; N, r = Mesh('n_city'), np.random.default_rng(21); RED = []; SN = '#c9d6ea'; WL = ('#4a4643', '#54443c', '#3f4348', '#5a5650', '#453a36', '#4c5054'); TX, TZ = -8., 295.6
def quad4(P, tint, uv): N.add([tuple(p) for p in P], [[0, 1, 2], [0, 2, 3]], 'night', tint, uv=[[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]], ao=1.)
def block(x0, x1, z0, z1, h, t, y=0., cap=True):  # walls that can be seen from the hospital, uv in metres; roof with snow
    o = r.integers(0, 50) * 3.; F = [((x1, z0), (x0, z0))]; (x0 + x1) / 2 > 3 and F.append(((x0, z0), (x0, z1))) ; (x0 + x1) / 2 < -3 and F.append(((x1, z1), (x1, z0)))
    (z0 + z1) / 2 < 20 and F.append(((x0, z1), (x1, z1)))
    for (a, b), (c, d) in F: L = abs(a - c) + abs(b - d); quad4([(a, y, b), (c, y, d), (c, h, d), (a, h, b)], t, [(o, h - y), (o + L, h - y), (o + L, 0), (o, 0)])
    if h < 60: quad4([(x0 - .3, h + .1, z1 + .3), (x1 + .3, h + .1, z1 + .3), (x1 + .3, h + .1, z0 - .3), (x0 - .3, h + .1, z0 - .3)], SN, [(0, 0)] * 4); quad4([(x1 + .3, h - .5, z0 - .3), (x0 - .3, h - .5, z0 - .3), (x0 - .3, h + .1, z0 - .3), (x1 + .3, h + .1, z0 - .3)], SN, [(0, 0)] * 4)
def gable(x0, x1, z0, z1, h, k, t):
    c = (x0 + x1) / 2; quad4([(x0 - .4, h - .1, z1), (c, h + k, z1), (c, h + k, z0 - .4), (x0 - .4, h - .1, z0 - .4)], SN, [(0, 0)] * 4); quad4([(c, h + k, z1), (x1 + .4, h - .1, z1), (x1 + .4, h - .1, z0 - .4), (c, h + k, z0 - .4)], SN, [(0, 0)] * 4); N.add([(x1, h, z0), (x0, h, z0), (c, h + k, z0)], [[0, 1, 2]], 'night', t, uv=[[(0, 0), (0, 0), (0, 0)]], ao=1.)
up = lambda x, z: 36 * (math.hypot(x, z) / 370) ** 1.35  # the town climbs away from the hospital
ST = 27.
g = 24; grid(N, [[(x, up(x, z) - .3, z) for x in np.linspace(-380, 380, g + 1)] for z in np.linspace(-200, 376, g + 1)], 'night', '#aebcd2', (0, 1, 0), UV=[[(0, 0)] * (g + 1)] * (g + 1), ao=1.)
for j in range(-5, 13):
    zc = 46 + j * ST
    for i in range(-13, 14):
        xc = i * ST + 6 * (j % 2); D_ = math.hypot(xc, zc)
        if D_ > 366 or zc < 30 and abs(xc) < 62 or abs(xc - TX) < 40 and abs(zc - TZ) < 40: continue
        k0, k1 = len(N.parts['night']), len(RED); t = math.hypot(xc - TX, zc - TZ); down_ = math.exp(-(t / 120) ** 2); near = zc < 110; m = 2 if r.random() < .55 and (D_ < 240 or not LO) else 1
        for q in range(m):
            for e in range(m if (near and not LO) else 1):
                w = (ST - 7) / m; d = (ST - 7) / (m if (near and not LO) else 1); x0 = xc - (ST - 7) / 2 + q * w + r.uniform(0, .5); z0 = zc - (ST - 7) / 2 + e * d; h = r.uniform(6, 13) if near else r.uniform(8, 19); h += down_ * r.uniform(4, 34) * (r.random() < .75); h = max(5, min(h, 23, 22 + 34 * zc / TZ - up(xc, zc) - 6)) if 30 < zc < TZ and abs(xc - TX * zc / TZ) < 42 else h; tt = WL[int(r.integers(6))]; x1, z1 = x0 + w - r.uniform(.3, 1.5), z0 + d - r.uniform(.2, 1.)
                if r.random() < .07: continue
                if h < 11 and r.random() < .5: block(x0, x1, z0, z1, h, tt); gable(x0, x1, z0, z1, h + .1, r.uniform(2., 3.6), tt); RED.append(((x0 + x1) / 2, h + 3.6, z0 + 1))
                else:
                    block(x0, x1, z0, z1, h, tt); RED.append((x0 + 1.5, h + 1.2, z0 + 1.2)); r.random() < .5 and RED.append((x1 - 1.5, h + 1.2, z0 + 1.2))
                    if h > 24: a = (x1 - x0) * .2; block(x0 + a, x1 - a, z0 + a, z1 - a, h * 1.18, tt, h); RED.append(((x0 + x1) / 2, h * 1.18 + 2.5, (z0 + z1) / 2)); h > 34 and N.b2(((x0 + x1) / 2 - .25, h * 1.18, (z0 + z1) / 2 - .25), ((x0 + x1) / 2 + .25, h * 1.18 + 9, (z0 + z1) / 2 + .25), 'night', '#30343a', 0)
                    elif r.random() < .6 and D_ < 260:
                        c = x0 + (x1 - x0) * r.uniform(.2, .8); s_ = z0 + (z1 - z0) * r.uniform(.3, .7)
                        if r.random() < .35: [N.b2((c + a * 1.1 - .1, h, s_ + b * 1.1 - .1), (c + a * 1.1 + .1, h + 2.6, s_ + b * 1.1 + .1), 'night', '#2a2c30', 0) for a in (-1, 1) for b in (-1, 1)]; N.lathe([(1.5, 0), (1.55, 2.6), (1.7, 2.62)], 10, 'night', '#4a3c32', (c, h + 2.6, s_), ao=1., capb=False); N.lathe([(1.75, 0), (.05, 1.5)], 10, 'night', SN, (c, h + 5.2, s_), ao=1.)
                        else: block(c - 1.6, c + 1.6, s_ - 1.4, s_ + 1.4, h + 2.2, tt, h)
        for a in (-1, 1): r.random() < .8 and RED.append((xc + a * (ST / 2 - 1.6), 5.2, zc - ST / 2 + 1.4))
        e = np.array([0, up(xc, zc), 0]); N.parts['night'][k0:] = [(q[0] + e, *q[1:4], q[4] + e, q[5]) for q in N.parts['night'][k0:]]; RED[k1:] = [(a, b + e[1], c) for a, b, c in RED[k1:]]
# hills all round, the bridge's towers, and the Exchange
grid(N, [[(390 * math.sin(a) * k, 30 * (y > 0) + (y * (.55 + .8 * float(fb(a * 5, 2.3)) + .25 * float(fb(a * 17, 7.1)))), 390 * math.cos(a) * k) for a in np.linspace(-2.7, 2.7, 130 if not LO else 40)] for k, y in ((.96, 0), (.975, 14), (.99, 25), (1.0, 32))], 'night', '#5f6f88', lambda p: (-p[0], 200, -p[2]), UV=[[(0, 0)] * 130] * 4, ao=1.)
for a, b, h, y in ((23, 23, 40, 0), (21, 21, 58, 40), (22.5, 12, 72, 57.5), (12, 9, 80, 72)): block(TX - a, TX + a, TZ - b, TZ + b, h, '#514c48', y); quad4([(TX + a + .3, h - .6, TZ - b - .3), (TX - a - .3, h - .6, TZ - b - .3), (TX - a - .3, h + .2, TZ - b - .3), (TX + a + .3, h + .2, TZ - b - .3)], SN, [(0, 0)] * 4)
for k in range(-5, 6): N.b2((TX + k * 4.1 - .5, 0, TZ - 23.5 + (abs(k) == 9)), (TX + k * 4.1 + .5, 40, TZ - 22.9), 'night', '#5c5650', 0)
N.b2((TX - 21.2, 60.8, TZ - 12.9), (TX + 21.2, 70.8, TZ - 12.2), 'night', '#0c0d10', 0); N.lathe([(1.2, 0), (.7, 10), (.15, 22)], 8, 'night', '#3a3e44', (TX, 80, TZ), ao=1.); RED += [(TX, 103, TZ), (TX - 11, 81, TZ - 9), (TX + 11, 81, TZ - 9), (TX - 22, 73, TZ - 12), (TX + 22, 73, TZ - 12), (TX - 20, 59, TZ - 21), (TX + 20, 59, TZ - 21)]
RED.sort(key=lambda p: math.dist(p, (TX, 80, TZ))); LO or json.dump([[round(float(v), 1) for v in p] for p in RED], open(os.path.join(TEX, 'wn_night.json'), 'w'), separators=(',', ':')); print('red', len(RED))
N.ao = {m: np.ones((len(q), 3)) for m, q in N.parts.items()}; out('night', [N], cell={})
