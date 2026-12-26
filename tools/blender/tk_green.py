# The green road: meadow, asphalt with its verges, fences, two gateposts, a culvert, the line shack on its rise, a pole line, the hills round it. Run as said in tk_kit.py
from tk_kit import *
r = np.random.default_rng(77); hi = not LO; GR = LAY['grid']; HG = np.array(GR['h']).reshape(GR['nz'], GR['nx']); FR = LAY['far']; HF = np.array(FR['h']).reshape(FR['nz'], FR['nx']); F, T, O = Mesh('g_floor'), Mesh('g_far'), Mesh('g_things')
def samp(H, g, x, z): u, v = np.clip((x - g['x0']) / g['st'], 0, g['nx'] - 1.001), np.clip((z - g['z0']) / g['st'], 0, g['nz'] - 1.001); i, j = int(u), int(v); a, b = u - i, v - j; return float(H[j, i] * (1 - a) * (1 - b) + H[j, i + 1] * a * (1 - b) + H[j + 1, i] * (1 - a) * b + H[j + 1, i + 1] * a * b)
def gy(x, z): v = samp(HG, GR, x, z); t = min(1, max(0, (4.6 - math.hypot(x - 119, z - 56)) / 1.4)); t = t * t * (3 - 2 * t); return v + (4.1 - v) * t  # level under the shack (the same line is asked for in height.js)
def land(M, X, Z, mat, tint, h=gy, tone=None, T_=2.4, skip=None):
    P = np.array([[(x, h(x, z), z) for x in X] for z in Z]); gx = np.gradient(P[:, :, 1], X, axis=1) if len(X) > 1 else 0; gz = np.gradient(P[:, :, 1], Z, axis=0); N = np.stack([-gx, np.ones_like(gx), -gz], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); c0 = np.array(srgb(tint)); c1 = np.sqrt(np.clip(c0, 0, 1)); U = P[:, :, [0, 2]] * [1 / T_, -1 / T_]; A = [[], [], [], []]
    for j in range(len(Z) - 1):
        for i in range(len(X) - 1):
            if skip and skip((X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2): continue
            for q in (((j, i), (j + 1, i), (j + 1, i + 1)), ((j, i), (j + 1, i + 1), (j, i + 1))): ([a.append([B[k] for k in q]) for a, B in zip(A, (P, N, U))], A[3].append(c1))
    raw(M, mat, *[np.array(a) for a in A])
# where one walks: finer by the road, joined on the same lines
st = 1. if hi else 3.; xr = [80.6, 81.6, 85, 88.4, 89.4]; XL = np.concatenate([np.linspace(55, 78, int(23 / st) + 1), [79, 79.8, 80.6]] if hi else [np.linspace(55, 78, 9), [80.6]]); XR = np.concatenate([[89.4, 90.2, 91], np.linspace(92, 145, int(53 / st) + 1)] if hi else [[89.4], np.linspace(92, 145, 19)]); ZZ = np.linspace(-60, 70, int(130 / st) + 1)
gt = lambda x, z: np.array([1, 1, 1]) * (.72 + .5 * float(fb(x * .11, z * .11))) * (np.array([1.12, 1., .8]) if fb(x * .05 + 40, z * .05) > .55 else np.array([.92, 1.02, .85]))
land(F, XL, ZZ, 'flawn', '#c8cfae', tone=gt); land(F, XR, ZZ, 'flawn', '#c8cfae', tone=gt); land(F, np.array(xr), ZZ if hi else np.linspace(-60, 70, 40), 'fasph', '#d2d0c8', tone=lambda x, z: np.ones(3) * (.80 + .35 * float(fb(x * .5, z * .09)) - (.12 if abs(abs(x - 85) - 1.9) < .7 else 0)))
for s in (-1, 1): X = sorted((85 + s * 4.35, 85 + s * 5.5)); land(F, np.linspace(*X, 4 if hi else 2), ZZ, 'fball', '#b8ae98', h=lambda x, z: gy(x, z) + (.022 if abs(abs(x - 85) - 4.9) < .4 else -.02), T_=1.5)
Q = lambda z0, z1, x, w, t: O.add([(x - w, gy(x, z1) + .006, z1), (x + w, gy(x, z1) + .006, z1), (x + w, gy(x, z0) + .006, z0), (x - w, gy(x, z0) + .006, z0)], [[0, 1, 2, 3]], 'coat', t)
for z in np.arange(-60, 70, 2.): [Q(z, z + 2, 85 + s * .16, .055, '#b8963a') for s in (-1, 1)]; [r.random() < .93 and Q(z, z + 2, 85 + s * 3.95, .06, '#c0beb4') for s in (-1, 1)]
if hi:  # tar in the cracks, a patch
    for _ in range(16): x, z = r.uniform(81.2, 88.6), r.uniform(-58, 66); P = [(x, z)]; [P.append((P[-1][0] + r.normal(0, .5), P[-1][1] + r.uniform(.4, 1.1))) for _ in range(int(r.integers(4, 11)))]; [O.add([(a - .03, gy(a, b) + .004, b), (c - .03, gy(c, d) + .004, d), (c + .03, gy(c, d) + .004, d), (a + .03, gy(a, b) + .004, b)], [[0, 1, 2, 3]], 'coat', '#141517') for (a, b), (c, d) in zip(P, P[1:]) if 80.8 < a < 89.2 and 80.8 < c < 89.2 and d < 70]
# the hills, with a hole where the meadow lies
fx, fz = FR['x0'] + np.arange(FR['nx']) * 5., FR['z0'] + np.arange(FR['nz']) * 5.; k = 1 if hi else 2; ft = lambda x, z: np.ones(3) * (.55 + .7 * float(fb(x * .03, z * .03))) * np.array([.95, 1., .78]); land(T, fx[::k], fz[::k], 'lawn', '#a9b48c', h=lambda x, z: samp(HF, FR, x, z) - (.0 if (x < 56 or x > 144 or z < -59 or z > 69) else .5), tone=ft, T_=2.4, skip=lambda x, z: 60 < x < 140 and -55 < z < 65)
for za, zb in ((-290, -60), (70, 300)):  # the road goes on
    Z = np.linspace(za, zb, int((zb - za) / 5) + 1); hh = lambda x, z: samp(HF, FR, 85, z) + .06; land(T, np.array([80.6, 85, 89.4]), Z, 'lawn', '#5a5c5e', h=hh); [T.add([(x - .06, hh(x, b) + .02, b), (x + .06, hh(x, b) + .02, b), (x + .06, hh(x, a) + .02, a), (x - .06, hh(x, a) + .02, a)], [[0, 1, 2, 3]], 'coat', t) for a, b in zip(Z, Z[1:]) for x, t in ((84.84, '#b8963a'), (85.16, '#b8963a'))]
# fences: split posts, three wires, a rail; each piece inside its box
for b in boxes('fence11'):
    x, z0, z1 = b['x'], b['z'] - b['hz'], b['z'] + b['hz']; T3 = np.linspace(z0 + .06, z1 - .06, 4 if hi else 3); [O.box((x, gy(x, z) + .50, z), (.10, 1.24, .10), 'wood', ('#7d7264', '#6a6054', '#8a7f70')[int(r.integers(3))], .015, (r.normal(0, .02), r.uniform(-.2, .2), r.normal(0, .02))) for z in T3]
    for h in (.95, .62, .30):
        for a, c in zip(T3, T3[1:]): O.strut((x, gy(x, a) + h + r.normal(0, .02), a - .05), (x, gy(x, c) + h + r.normal(0, .02), c + .05), .045, .11, 'wood', ('#857a6a', '#746a5c')[int(r.integers(2))], .008)
for b in boxes('gatepost11'):  # laid field stone, a cap, iron hooks and a gate folded back along the fence line
    (x0, y0, z0), (x1, y1, z1) = lo_hi(b); g = gy(b['x'], b['z']); yb = y1; s = 1 if b['x'] > 85 else -1; O.b2((x0 + .05, g - .3, z0 + .05), (x1 - .05, yb - .16, z1 - .05), 'wall', '#6f6a60', .02)
    y = g - .1
    while y < yb - .32:
        h = r.uniform(.17, .30)
        for ax, si in ((0, -1), (0, 1), (2, -1), (2, 1)):
            e = -.58
            while e < .5: w = min(r.uniform(.24, .55), .58 - e); c = [b['x'], y + h / 2, b['z']]; c[ax] += si * .56; c[2 - ax] += e + w / 2; d = [0, h - .02, 0]; d[ax] = .10; d[2 - ax] = w - .02; O.box(c, d, 'wall', ('#a39a8a', '#8b8478', '#b4a996', '#7d7a74')[int(r.integers(4))], .025) if hi or r.random() < .4 else None; e += w
        y += h
    O.b2((x0 - .04, yb - .16, z0 - .04), (x1 + .04, yb, z1 + .04), 'wall', '#b4ada0', .03); [O.cyl((b['x'] - s * .55, g + h, b['z']), (b['x'] - s * .72, g + h, b['z']), .02, 8, 'iron', '#4b4744') for h in (.5, 1.2)]
beam_y = max(b['y'] + b['hy'] for b in boxes('gatepost11')) - .75; O.tube([(80.5, beam_y, -50), (83, beam_y + .06, -50.02), (87, beam_y + .05, -49.98), (89.5, beam_y, -50)], .11, 12, 'wood', '#7d6f5c'); [O.tube([(x, beam_y - .08, -50), (x, beam_y - .42, -50)], .010, 5, 'iron', '#4b4744') for x in (84.2, 85.8)]; O.b2((83.9, beam_y - .80, -50.03), (86.1, beam_y - .42, -49.97), 'wood', '#6a5d4c', .01)
# the culvert under the road at z -8: corrugated pipe, wing walls of concrete, stones, a trickle
zc = -8.
for s in (-1, 1):
    x = 85 + s * 6.1; g = gy(85 + s * 6.4, zc); O.b2((min(x, x - s * .28), g - .8, zc - 1.5), (max(x, x - s * .28), g + .16, zc + 1.5), 'wall', '#a8a59a', .03); O.lathe([(.44, 0), (.44, .24), (.39, .24), (.39, 0)], 22 if hi else 10, 'iron', '#8b8f8c', (x - s * .02, g - .26, zc), (0, 0, -s * P2), capb=False, capt=False); O.lathe([(.39, .02), (.004, .02)], 16, 'dark', '#050607', (x - s * .0, g - .26, zc), (0, 0, -s * P2)); card(O, 'w' if s > 0 else 'e', x, zc, g - .3, 1.6, 'drip', .8, d=.004)
    for _ in range(26 if hi else 6): e = r.uniform(.2, 2.2); q = zc + r.normal(0, .7); X = x + s * e; R = r.uniform(.09, .26); O.box((X, gy(X, q) + R * .2, q), (R * 2, R * 1.2, R * 1.7), 'wall', ('#9a948a', '#7d7a74', '#b4ada0')[int(r.integers(3))], R * .4, tuple(r.uniform(-.4, .4, 3)), seg=2)
for z in (-9.7, -6.3): [O.box((85 + s * 5.0, gy(85 + s * 5., z) + .42, z), (.10, .9, .10), 'wood', '#d8d5c8', .01) for s in (-1, 1)]; [O.box((85 + s * 5.0, gy(85 + s * 5., z) + .72, z), (.106, .12, .106), 'coat', '#c9a22c', .0) for s in (-1, 1)]
# the line shack: boards outside, boards inside, tin roof
B0 = 4.1; x0, x1, z0, z1, H = 116.8, 121.2, 53.8, 58.2, 2.6
def boards(sd, pl, a, b, y0, y1, tints, w=.20, hole=None):
    u = a
    while u < b - .01:
        e = min(b, u + w); m = (u + e) / 2; t = tints[int(r.integers(len(tints)))]; S = [(y0, y1)] if not (hole and hole[0] < m < hole[1]) else [p for p in ((y0, hole[2]), (hole[3], y1)) if p[1] - p[0] > .02]; [onwall(O, sd, pl, u + .004, e - .004, p, q, 0, .025 + .004 * float(r.random()), 'wood', t, .003) for p, q in S]; u = e
OUTS, INS = ('#8c8274', '#7a7064', '#9a9080', '#6d655a'), ('#a88e6c', '#9c8260', '#b49a76'); wd = .2 if hi else .55
for sd, pl, a, b, hole in (('e', x0 - .2, z0 - .2, z1 + .2, (55.2, 56.4, 0, B0 + 2.)), ('w', x1 + .2, z0 - .2, z1 + .2, (55.4, 56.6, B0 + 1.1, B0 + 1.9)), ('s', z0 - .2, x0 - .2, x1 + .2, None), ('n', z1 + .2, x0 - .2, x1 + .2, None)): boards(sd, pl, a, b, B0 - .5, B0 + H, OUTS, wd, hole)
for sd, pl, a, b, hole in (('w', x0 + .175, z0 + .2, z1 - .2, (55.2, 56.4, 0, B0 + 2.)), ('e', x1 - .175, z0 + .2, z1 - .2, (55.4, 56.6, B0 + 1.1, B0 + 1.9)), ('n', z0 + .175, x0 + .2, x1 - .2, None), ('s', z1 - .175, x0 + .2, x1 - .2, None)): boards(sd, pl, a, b, B0, B0 + H, INS, wd, hole)
[O.b2(p, q, 'wood', '#5f564a', .006) for p, q in (((x0 - .24, B0, 55.12), (x0 + .22, B0 + 2.06, 55.2)), ((x0 - .24, B0, 56.4), (x0 + .22, B0 + 2.06, 56.48)), ((x0 - .24, B0 + 2., 55.12), (x0 + .22, B0 + 2.08, 56.48)), ((x0 - .22, B0 - .12, 55.2), (x0 + .22, B0 + .01, 56.4)))]
O.b2((x1 - .02, B0 + 1.1, 55.4), (x1 + .02, B0 + 1.9, 56.6), 'tk_glass', '#ffffff', 0); [O.b2((x1 - .2, p, q), (x1 + .24, u, v), 'wood', '#5f564a', .005) for p, u, q, v in ((B0 + 1.04, B0 + 1.1, 55.34, 56.66), (B0 + 1.9, B0 + 1.96, 55.34, 56.66), (B0 + 1.1, B0 + 1.9, 55.34, 55.4), (B0 + 1.1, B0 + 1.9, 56.6, 56.66))]; [O.b2((x1 - .03, B0 + 1.1, z), (x1 + .03, B0 + 1.9, z + .03), 'wood', '#5f564a', 0) for z in (55.78, 56.18)]
Qd = Mesh('q'); [Qd.b2((k * .2 + .005, .02, -.02), (k * .2 + .195, 1.96, .02), 'wood', OUTS[k % 4], .003) for k in range(6)]; [Qd.b2((.03, y, .02), (1.17, y + .13, .05), 'wood', '#6d655a', .005) for y in (.25, 1.55)]; M = Mesh('m'); turn(M, Qd, (x0 - .27, B0, 56.45), (0, -1.45, 0)); O.merge(M)
for k in range(11 if hi else 3): w = 4.9 / (11 if hi else 3); O.b2((x0 + .2, B0 - .04, z0 + .2 + k * 4. / (11 if hi else 3)), (x1 - .2, B0 + .002 + .003 * (k % 2), z0 + .2 + (k + 1) * 4. / (11 if hi else 3) - .006), 'wood', INS[k % 3], .002)
zm = 56.
for s in (-1, 1): q = [(116.45, 6.72, zm + s * 2.62), (121.55, 6.72, zm + s * 2.62), (121.55, 7.62, zm), (116.45, 7.62, zm)]; O.add(q, [[0, 1, 2, 3][::s], [3, 2, 1, 0][::s]], 'corr', '#9a7f6c'); [O.b2((x, 6.60, min(zm + s * 2.55, zm)), (x + .06, 6.70, max(zm + s * 2.55, zm)), 'wood', '#5f564a', 0) for x in (116.6, 119, 121.3)]
O.tube([(116.45, 7.63, zm), (121.55, 7.63, zm)], .06, 8, 'metal', '#8f8a84'); [O.add([(x, 6.65, zm - 2.3), (x, 6.65, zm + 2.3), (x, 7.55, zm)], [[0, 1, 2], [2, 1, 0]], 'wood', '#7a7064') for x in (116.62, 121.38)]; O.b2((117., 6.62, 54), (121., 6.68, 58), 'wood', '#8a7a62', 0)
# inside: bench with a field telephone, a stove, shelf, bunk, lamp, coat hook  (all along the back wall)
O.b2((118.2, B0 + .72, 57.35), (120.9, B0 + .78, 57.98), 'wood', '#8a7050', .008); [O.b2((x, B0, z), (x + .08, B0 + .72, z + .08), 'wood', '#6d5a42', .005) for x in (118.25, 120.8) for z in (57.38, 57.88)]; O.b2((119.2, B0 + .78, 57.5), (119.55, B0 + .98, 57.72), 'coat', '#3d4a34', .02); O.tube([(119.22, B0 + 1.02, 57.6), (119.28, B0 + 1.05, 57.6), (119.48, B0 + 1.05, 57.6), (119.54, B0 + 1.02, 57.6)], .028, 8, 'dark', '#141517'); O.tube([(119.4, B0 + .85, 57.72), (119.6, B0 + .8, 57.9), (120.2, B0 + 1.2, 58.0), (120.4, B0 + 2.5, 58.0)], .008, 5, 'rubber', '#ffffff')
O.b2((118.6, B0 + 1.5, 57.75), (120.6, B0 + 1.53, 58.0), 'wood', '#8a7050', .005); [O.lathe([(.05, 0), (.055, .02), (.055, .13), (.05, .14)], 14 if hi else 7, 'coat', t, (x, B0 + 1.53, 57.88)) for x, t in ((118.8, '#8a3a2c'), (118.95, '#c9b48c'), (119.4, '#3d5a6a'), (120.1, '#8a3a2c'), (120.35, '#c9c4b0'))]
O.lathe([(.05, -.34), (.09, -.30), (.09, -.22), (.05, -.20)], 14, 'iron', '#4b4744', (119, 6.52, 56)); lit(O, 'one', lambda q: q.lathe([(.05, -.2), (.075, -.14), (.05, -.06)], 14, 'coat', '#ffffff', (119, 6.52, 56)), '#ffc07a'); O.lathe([(.04, -.05), (.16, -.04), (.05, .02)], 14, 'iron', '#4b4744', (119, 6.52, 56)); O.tube([(119, 6.54, 56), (119, 6.62, 56)], .006, 4, 'metal', '#8f9393')
# pole line up to the shack; only one wire
PO = [(95.5, -44), (95.8, -16), (96, 12), (97, 38), (114.2, 52.5)]
for x, z in PO: g = gy(x, z); O.cyl((x, g - .4, z), (x + .05, g + 7.2, z), .13, 12 if hi else 6, 'wood', '#6d6254', r2=.10); O.b2((x - .55, g + 6.6, z - .05), (x + .55, g + 6.72, z + .05), 'wood', '#6d6254', .006); [O.lathe([(.02, 0), (.04, .02), (.045, .07), (.02, .11)], 8, 'gloss', '#7fa89a', (x + q, g + 6.72, z)) for q in (-.45, .45)]
for (a, b), (c, d) in zip(PO, PO[1:]): [O.hang((a + q, gy(a, b) + 6.82, b), (c + q, gy(c, d) + 6.82, d), .7, .008, 9 if hi else 5, seg=3, mat='rubber', tint='#ffffff') for q in (-.45, .45)]
O.hang((114.2, gy(114.2, 52.5) + 6.8, 52.5), (116.7, 6.7, 54.2), .1, .008, 5, seg=3, mat='rubber', tint='#ffffff')
O.bake(14 if hi else 7, 1.0, None, .32); out('green', [F, T, O])
