# The bare rock behind the wall: boulders, beds, stones, cable ducts, masts, sandbags, the pump house. Models lw_rridge: south, north (two halves, so that the one behind you is not drawn).
from lw_rkit import *
r = np.random.default_rng(21); P_ = LAY['PUMP']; S_, N_ = Mesh('south'), Mesh('north'); half = lambda z: S_ if z > -73 else N_; G0 = lambda x, z: float(gy(x, z))
for i, b in enumerate(boxes('rock12')): boulder(half(b['z']), b['x'], b['y'], b['z'], b['hx'] * 1.02, b['hy'], b['hz'] * 1.02, b['yaw'], i, 3 if not LO else 2)
KEEP = [(b['x'], b['z'], max(b['hx'], b['hz']) + .5) for b in LAY['boxes'] if b['kind'] in ('rock12', 'mast13')] + [(b['x'], b['z'], 2.3) for b in LAY['boxes'] if b['kind'] == 'bags12'] + [(84, -76, 6.2)]
free = lambda x, z, q=0.: all(math.hypot(x - a, z - b) > c + q for a, b, c in KEEP)
path = lambda z: 84 + 2.4 * math.sin(z * .045) if z > -62 or z < -92 else 91.6  # where the feet and the wheels went: past the pump house on its right
# beds of rock that stick out: high along the edges, where nobody can go, a hand high inside
for i in range(120 if not LO else 34):
    s = 1 if r.random() < .5 else -1; d = r.uniform(18.6, 24.5); x, z = 84 + s * d, r.uniform(-148, 0); k = int(r.integers(2, 5)) if not LO else 1; R = r.uniform(1.0, 2.8); y = min(G0(x + a * R * .8, z + b * R * .8) for a in (-1, 0, 1) for b in (-1, 0, 1)); top = G0(x, z)
    for j in range(k):
        t0 = y - .3 if j == 0 else top + .02 + j * .34 - .2; t1 = top + .2 + j * .34; plate(half(z), r, (x + j * .30 * s * r.uniform(.3, 1), (t0 + t1) / 2 if j == 0 else t0 + .15, z + r.uniform(-.3, .3)), R * (1 - .17 * j), max(.4, t1 - t0) if j == 0 else r.uniform(.3, .5))
for i in range(110 if not LO else 0):
    x, z = 84 + r.uniform(-17, 17), r.uniform(-148, -5)
    if free(x, z, .6) and abs(x - path(z)) > 2.2: y = G0(x, z); [plate(half(z), r, (x + j * .25, y - .02 + j * .06, z + j * .2), r.uniform(.5, 1.5) * (1 - .25 * j), r.uniform(.06, .12), tilt=.25) for j in range(int(r.integers(1, 3)))]
for i in range(620 if not LO else 46):  # stones: they lie where frost and boots have pushed them, at the foot of things and in the low places, not on the path
    if i % 3 and KEEP: a, b, c = KEEP[int(r.integers(len(KEEP)))]; t = r.uniform(0, 6.283); q = c + abs(r.normal(0, .8)) - .45; x, z = a + q * math.cos(t), b + q * math.sin(t)
    else: x, z = 84 + r.uniform(-19, 19), r.uniform(-148, 0)
    if abs(x - path(z)) < 1.5 or not (-149 < z < 0) or abs(x - 84) < 4.6 and abs(z + 76) < 3.6: continue
    s = (.05 + .28 * r.random() ** 3) * (2.2 if LO else 1); lump(half(z), r, (x, G0(x, z) + s * .28, z), (s, s * r.uniform(.45, .8), s * r.uniform(.6, 1.2)), 'rrock', ROK, 9 if not LO else 6, br=False)
for i in range(70 if not LO else 0):  # what the wall threw up here when it came down
    x, z = 84 + r.normal(0, 9), -abs(r.normal(0, 13)) - 1; s = .06 + .32 * r.random() ** 2.5
    if abs(x - 84) < 19 and abs(x - path(z)) > 1.2 and free(x, z): lump(S_, r, (x, G0(x, z) + s * .3, z), (s, s * .7, s * r.uniform(.6, 1.1)), tint=('#ece8e0', '#cfcbc3')[i % 2], n=9)
for i, b in enumerate(b for b in boxes('bags12') if b['z'] > -150): bags(half(b['z']), b, i)
# the duct: low kerbs with steel lids; where a lid is gone the cables lie open
def duct(pts, w=.30, lids=True, seed=0):
    P = [np.array(p, float) for p in pts]; q = np.random.default_rng(seed)
    for a, b in zip(P, P[1:]):
        L_ = np.linalg.norm(b - a); d = (b - a) / L_; s = np.array([d[1], -d[0]]); n = max(1, int(L_ / (1.6 if not LO else 6.5)))
        for k in range(n):
            u, v = a + d * L_ * k / n, a + d * L_ * (k + 1) / n; M = half((u[1] + v[1]) / 2); y0, y1 = G0(*u), G0(*v); A, B = np.array((u[0], y0, u[1])), np.array((v[0], y1, v[1])); S = np.array((s[0], 0, s[1])); yw = math.atan2(d[0], d[1]); pt = -math.atan2(y1 - y0, L_ / n)
            if LO: M.box((A + B) / 2 + (0, .02, 0), (w * 2 + .2, .24, L_ / n), 'steel', '#7b8387', 0, (pt, yw, 0)); continue
            for e in (-1, 1): M.box((A + B) / 2 + S * e * (w + .05) + (0, .02, 0), (.10, .26, L_ / n - .012), 'rwall', '#cfcfca', .012, (pt, yw, 0))
            open_ = q.random() < .16 and k
            for j in range(3): M.tube([A + S * (j - 1) * .15 + (0, .035, 0) - (B - A) * .02, (A + B) / 2 + S * ((j - 1) * .15 + q.normal(0, .02)) + (0, .04, 0), B + S * (j - 1) * .15 + (0, .035, 0) + (B - A) * .02], .03, 6, 'coat', ('#26292b', '#3a3022', '#1f2326')[j], caps=False) if open_ or j == 1 and k and 0 else None
            tl = (pt + q.normal(0, .006), yw + (q.normal(0, .012) if not open_ else q.uniform(.4, 1.)), q.normal(0, .01) + (0 if not open_ else .25)); c = (A + B) / 2 + (0, .162, 0) + (S * (w + .55) - (0, .02, 0) if open_ else 0)
            M.box(c, (w * 2 + .16, .018, L_ / n - .02), 'steel', ('#8d9599', '#858d91', '#959c9f')[k % 3], .003, tl)
duct([(75.8, -3), (75.0, -20.5), (71.2, -29), (70.6, -52), (74.5, -66), (77.6, -73)], seed=1); duct([(77.6, -79), (71.6, -88), (70.8, -98), (71.6, -126), (76.5, -141), (80.2, -149.6)], seed=2); duct([(88.6, -73.5), (97.8, -71.6)], seed=3); duct([(96.6, -112), (97.4, -117.6)], seed=4); LO or duct([(88.6, -78), (97.6, -84), (97.2, -100), (96.6, -112)], seed=5)
# masts: a tapering pole on a cast foot, rungs, stays, one head
for i, b in enumerate(boxes('mast13')):
    x, z = b['x'], b['z']; g = G0(x, z); M = half(z); l = LD[f'ri{i}']; p = np.array(l['p']); s = np.sign(p[0] - x); M.cyl((x, g - .4, z), (x, g + .16, z), .55, 8 if not LO else 6, 'rwall', '#c9c9c4', .02 if not LO else 0); M.cyl((x, g + .1, z), (x, g + 8.9, z), .13, 14 if not LO else 5, 'steel', GAL, r2=.075); M.strut((x, g + 8.75, z), (x + s * .62, g + 8.95, z), .07, .07, 'steel', GAL); flood(M, p, l['t'], 'ridge')
    if LO: continue
    M.cyl((x, g + .16, z), (x, g + .20, z), .30, 16, 'steel', '#7d8589'); bolts(M, [(x + .23 * math.cos(a), g + .20, z + .23 * math.sin(a)) for a in np.arange(6) * 1.047], (0, 1, 0), .022, .03, 'steel', '#a5abad'); [M.strut((x + .28 * math.cos(a), g + .2, z + .28 * math.sin(a)), (x + .11 * math.cos(a), g + .75, z + .11 * math.sin(a)), .02, .05, 'steel', GAL) for a in np.arange(4) * P2 + .4]; [M.cyl((x - .20, y, z), (x + .20, y, z), .010, 5, 'steel', GAL) for y in np.arange(g + 2.6, g + 8.6, .34)]; M.b2((x - .13, g + 1.05, z + .10), (x + .13, g + 1.55, z + .27), 'coat', '#59615f', .012); M.tube([(x, g + 1.05, z + .18), (x + .02, g + .5, z + .2), (x + .1, g + .02, z + .45), (x + .5 * s, g + .03, z + .9)], .022, 6, 'coat', '#1f2224')
    for a in np.arange(3) * 2.094 + i: q = (x + 3.1 * math.cos(a), z + 3.1 * math.sin(a)); gg = G0(*q); M.tube([(x, g + 7.4, z), (q[0], gg + .12, q[1])], .008, 4, 'steel', '#7d8589'); M.cyl((q[0], gg - .1, q[1]), (q[0] - .08 * math.cos(a), gg + .16, q[1] - .08 * math.sin(a)), .03, 8, 'steel', RST); lump(M, r, (q[0], gg, q[1]), (.2, .12, .2), tint='#cfcfca', n=10)
# ---- the pump house: one cast box, a steel door in its lee, pipes in and out
M = S_; x0, x1, z0, z1 = P_['x'] - P_['hx'], P_['x'] + P_['hx'], P_['z'] - P_['hz'], P_['z'] + P_['hz']; g = float(LAY['boxes'][[b['kind'] for b in LAY['boxes']].index('pump12')]['y'] - 2.7 + .6); T_ = g + P_['h']; st = .8 if not LO else 4.
W4 = lambda a, b, d, hole=None: None
def wall4(o, u, L_, n, hole=()):
    X = np.unique(np.concatenate([np.linspace(0, L_, max(2, int(L_ / st) + 1)), [h[k] for h in hole for k in (0, 1)]])); Y = np.unique(np.concatenate([np.linspace(-1., P_['h'], max(2, int(5.8 / st) + 1)), [h[k] for h in hole for k in (2, 3)]])); o, u = np.array(o, float), np.array(u, float); V, F, U, ix = [], [], [], {}
    for a in range(len(X) - 1):
        for c in range(len(Y) - 1):
            mx, my = (X[a] + X[a + 1]) / 2, (Y[c] + Y[c + 1]) / 2
            if any(h[0] < mx < h[1] and h[2] < my < h[3] for h in hole): continue
            q = [(a, c), (a + 1, c), (a + 1, c + 1), (a, c + 1)]; f = []
            for w in q:
                if w not in ix: ix[w] = len(V); V.append(o + u * X[w[0]] + (0, Y[w[1]], 0))
                f.append(ix[w])
            F.append(f); U.append([((X[w[0]] + o[0] + o[2] + .7) / 3, (Y[w[1]] + 1.1) / 3) for w in q])
    M.add(V, F, 'rwall', '#dcdcd6', uv=U)
DR = (3.8, 5.0, 0, 2.2)  # the door, seen from the north: from the east end
wall4((x0, g, z1), (1, 0, 0), x1 - x0, 0, [(6.2, 7.4, 2.6, 3.4)]); wall4((x1, g, z1), (0, 0, -1), z1 - z0, 0); wall4((x1, g, z0), (-1, 0, 0), x1 - x0, 0, [DR]); wall4((x0, g, z0), (0, 0, 1), z1 - z0, 0, [(1.0, 2.6, 2.7, 3.5)])
bbox(M, (x0 - .22, T_ - .02, z0 - .22), (x1 + .22, T_ + .30, z1 + .22), '#d2d2cc'); M.b2((x0 + .1, T_ + .3, z0 + .1), (x1 - .1, T_ + .34, z1 - .1), 'coat', '#3b4042', 0); bbox(M, (x0 + 1.2, T_ + .3, z0 + 1.6), (x0 + 2.4, T_ + .95, z0 + 2.8), '#cfcfca'); LO or M.b2((x0 + 1.1, T_ + .95, z0 + 1.5), (x0 + 2.5, T_ + 1.0, z0 + 2.9), 'steel', GAL, .01)
a, b = x1 - DR[1], x1 - DR[0]; M.b2((a, g - .3, z0 + .10), (b, g + 2.2, z0 + .17), 'steel', '#5f7068', .006)
for p, q in (((a - .1, g - .3, z0 - .03), (a + .02, g + 2.32, z0 + .2)), ((b - .02, g - .3, z0 - .03), (b + .1, g + 2.32, z0 + .2)), ((a - .1, g + 2.2, z0 - .03), (b + .1, g + 2.32, z0 + .2))): M.b2(p, q, 'steel', '#6b7a74', .008 if not LO else 0)
if not LO:
    [M.b2((a + .06, g + y, z0 + .06), (b - .06, g + y + .09, z0 + .105), 'steel', '#6a7a73', .008) for y in (.25, 1.05, 1.95)]; M.cyl((a + .14, g + 1.0, z0 + .03), (a + .14, g + 1.3, z0 + .03), .014, 8, 'steel', '#b4babb'); [M.cyl((b - .02, g + y, z0), (b - .02, g + y + .2, z0), .026, 8, 'steel', '#7a8580') for y in (.3, 1.1, 1.85)]; bbox(M, (a - .5, g - .5, z0 - 1.2), (b + .5, g + .015, z0 - .02), '#c6c6c0', .02); card_(M, (a + .5, g + .9, z0 + .055), .8, 'drip1', (0, np.pi, 0), h=1.3)
l = LD['pump']['p']; M.b2((l[0] - .16, l[1] - .1, z0 - .16), (l[0] + .16, l[1] + .1, z0 + .01), 'coat', '#4a5352', .02 if not LO else 0); lampof(M, 'one', lambda q: q.b2((l[0] - .13, l[1] - .17, z0 - .15), (l[0] + .13, l[1] - .09, z0 - .03), 'coat', '#ffffff', .01 if not LO else 0), '#ffc58a')
for (o, w, h, d) in (((x0 + 6.8, g + 3.0, z1), 1.2, .8, 0), ((x0, g + 3.1, z0 + 1.8), 1.6, .8, -P2)):  # louvres
    Q = Mesh('q'); Q.b2((-w / 2, -h / 2, -.16), (w / 2, h / 2, -.12), 'coat', '#22282a', 0); [Q.box((0, -h / 2 + .06 + i * h / 6, -.05), (w, .012, .13), 'steel', '#7f888b', 0, (.7, 0, 0)) for i in range(6 if not LO else 3)]; frame4(Q, -w / 2, w / 2, -h / 2, h / 2, -.02, .07, .05, 'steel', '#727b7e', .006 if not LO else 0); LO or Q.b2((-w / 2 - .07, -h / 2 - .07, -.07), (w / 2 + .07, -h / 2, .05), 'steel', '#727b7e', .006); turn(M, Q, o, (0, d, 0)); LO or card_(M, np.array(o) + np.array((math.sin(d), 0, math.cos(d))) * .03 - (0, h / 2 + .75, 0), w * .8, 'drip1', (0, d, 0), h=1.4)
for k, (z, h) in enumerate(((-74.2, .55), (-75.1, .55), (-77.4, 1.5))):  # suction and rising mains, down over the edge to the sea
    R = .19 if k < 2 else .12; y = g + h; e = [(x0 + .1, y, z), (x0 - 1.1, y, z), (x0 - 1.1 - .2 * k, G0(x0 - 1.4, z) + .30, z - .2)]; run = [(x, max(G0(x, z - .3 - .6 * k), .2) + .28, z - .3 - .6 * k) for x in ((78.2 - .2 * k, 74, 70, 66.5, 62, 57, 52, 48) if not LO else (78, 67, 60, 48))]; Q = fillet([np.array(p, float) for p in e + run], .35, 4) if not LO else e + run; M.tube(Q, R, 12 if not LO else 5, 'steel', ('#7f8a86', '#7a8581', '#8f979b')[k])
    if not LO: [M.cyl(np.array((x0 - q, y, z)), np.array((x0 - q - .05, y, z)), R + .075, 16, 'steel', '#6d7774') for q in (.0, .3, .36)]; [bbox(M, (x - .22, G0(x, z) - .4, z - .75 - .6 * k), (x + .22, G0(x, z - .3) + .16, z + .15 - .6 * k), '#c9c9c4', .02) for x in (74, 70) if k < 2]
if not LO: M.lathe([(.03, 0), (.20, 0), (.21, .02), (.20, .04), (.17, .04), (.17, .0)], 20, 'steel', '#8a2f24', (x0 - .72, g + 1.02, -74.2), capb=False, capt=False); [M.strut((x0 - .72, g + 1.02, -74.2), (x0 - .72 + .18 * math.cos(a), g + 1.03, -74.2 + .18 * math.sin(a)), .02, .02, 'steel', '#8a2f24') for a in np.arange(5) * 1.257]; M.cyl((x0 - .72, g + .7, -74.2), (x0 - .72, g + 1.05, -74.2), .03, 8, 'steel', '#a5abad'); [M.cyl((x0 + 7.9, y0_, z1 + .1), (x0 + 7.9, y1_, z1 + .1), .055, 10, 'steel', GAL) for y0_, y1_ in ((g - .3, T_),)]
for k, (x, z, s, c) in enumerate(((82, -83, 3.4, 'grit'), (87, -84, 2.6, 'salt'), (79, -30, 3., 'scorch'), (90, -46, 3.6, 'scorch'), (84, -60, 2.6, 'grit'), (92, -116, 3.4, 'scorch'), (81, -122, 2.8, 'scorch'), (86, -20, 3.8, 'grit'))):
    if LO: break
    n = 5; GG = [[(x + s * u, G0(x + s * u, z + s * v) + .025, z + s * v) for u in np.linspace(-.5, .5, n)] for v in np.linspace(-.5, .5, n)]; rc = RC[c]; grid(half(z), GG, 'rcards', '#ffffff', (0, 1, 0), [[(rc[0] + (rc[2] - rc[0]) * u, rc[1] + (rc[3] - rc[1]) * v) for u in np.linspace(0, 1, n)] for v in np.linspace(0, 1, n)])
for M, z0_, z1_ in ((S_, -86, 2), (N_, -149, -66)): shade(M, ground_tris(58, 110, z0_, z1_, 2.), rays=18 if not LO else 8, dist=1.5, floor=.28)
out('rridge', [S_, N_])
