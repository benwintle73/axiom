# The cut at the end of the ridge, the rock round it, the white dome, the island's flanks, the room behind the gate. Models lw_rpass: pass, mass, dome (ridge), lobby (lobby).
from lw_rkit import *
r = np.random.default_rng(33); TP = 16.; C_ = (84., -216.6); RAD = 30.; Z1 = -185.9; WL, WR = 81.9, 86.1; DZ, DY = LAY['DUCT']['z'], TP + .42
A = Mesh('pass'); n3 = lambda a, b, c: float(fb(a, b, c))
# ---- the left side: rock as the saws left it above, broken below, never nearer than the plane
def rockwall(zs, ys, fx, d, edge=None):
    G = []
    for y in ys:
        row = []
        for z in zs:
            b = y * .93 + z * .16; q = b * 1.15; k = q - math.floor(q); q2 = .16 + .26 * float(h2(math.floor(q), 3.)) * (1. if .1 < k < .9 else .3) + .42 * (n3(z * .55, y * .7, 3) - .35); e = 1. if edge is None else max(float(sm(TP + 2.25, TP + 2.9, y)), float(min(1, min(abs(z - w) for w in edge) / .5))); row.append((fx + d * max(0., q2) * e, y, z))
        G.append(row)
    return G
st = .38 if not LO else 2.6; za, zb = -180.5, -182.7; Y = np.linspace(TP - .1, 23.6, int(8.7 / st) + 1); Ylo = np.linspace(TP + 2.2, 23.6, max(3, int(6.4 / st) + 1))
for z0_, z1_, ys, ed in ((-151.7, za, Y, (za,)), (za, zb, Ylo, (za, zb)), (zb, Z1, Y, (zb,))): grd(A, rockwall(np.linspace(z0_, z1_, max(2, int(abs(z1_ - z0_) / st) + 1)), ys, WL, -1, ed), 'rrock', (1, 0, 0), ang=34)
# the service panel in it: white, one hole at the foot, forty centimetres
pz = sorted({za, zb, DZ - .205, DZ + .205, DZ - .25, DZ + .25}); py = [TP - .1, DY - .205, DY + .205, TP + 1.2, TP + 2.2]
for a, b in zip(pz, pz[1:]):
    for c, d in zip(py, py[1:]):
        if abs((a + b) / 2 - DZ) < .205 and abs((c + d) / 2 - DY) < .205: continue
        grd(A, [[(WL, y, z) for z in (a, b)] for y in (c, d)], 'rwhite', (1, 0, 0), '#e4e8e8', lambda p: (p[2], p[1]))
for q in (((WL - .02, TP + 2.18, za - 2.24), (WL + .03, TP + 2.24, za + .04)), ((WL - .02, TP - .1, za), (WL + .03, TP + 2.24, za + .05)), ((WL - .02, TP - .1, zb - .05), (WL + .03, TP + 2.24, zb))): A.b2(*q, 'steel', '#a9b0b2', .006 if not LO else 0)
# thirty yards of steel duct, its joints every four feet
nd = 22 if not LO else 5; X = np.linspace(WL + .0, WL - 27.3, nd + 1); h_ = .205
for k, (a, b) in enumerate(zip(X, X[1:])):
    for y0, z0, y1, z1, d in ((-h_, -h_, -h_, h_, (0, 1, 0)), (h_, -h_, h_, h_, (0, -1, 0)), (-h_, -h_, h_, -h_, (0, 0, 1)), (-h_, h_, h_, h_, (0, 0, -1))): grd(A, [[(x, DY + y0, DZ + z0) for x in (a, b)], [(x, DY + y1, DZ + z1) for x in (a, b)]], 'steel', d, ('#a8afb2', '#9aa2a5', '#b0b7b9')[k % 3], lambda p: (p[0], p[1] + p[2]), ao=max(.30, .92 - .035 * k * 22 / nd))
    if not LO:
        x = b + .01; w = .012; [A.b2(p, q, 'steel', '#c2c8c9', 0, ao=.6) for p, q in (((x - .012, DY - h_, DZ - h_), (x + .012, DY - h_ + w, DZ + h_)), ((x - .012, DY + h_ - w, DZ - h_), (x + .012, DY + h_, DZ + h_)), ((x - .012, DY - h_, DZ - h_), (x + .012, DY + h_, DZ - h_ + w)), ((x - .012, DY - h_, DZ + h_ - w), (x + .012, DY + h_, DZ + h_)))]
grd(A, [[(X[-1], DY + y, DZ + z) for z in (-h_, h_)] for y in (-h_, h_)], 'steel', (1, 0, 0), '#6d7578', lambda p: (p[1], p[2]), ao=.4)
# ---- the right side: one white panel, thirty-four metres without a seam; it runs round into the front of the gate
zs = np.linspace(-151.7, Z1, 18 if not LO else 5); grd(A, [[(WR, y, z) for z in zs] for y in ((TP - .1, 16.5, 17.4, 19, 21.5, 24) if not LO else (TP - .1, 24))], 'rwhite', (-1, 0, 0), '#ffffff', lambda p: (p[2], p[1])); A.b2((WR, 23.9, -186.0), (WR + 1.1, 24.02, -151.6), 'rwhite', '#ffffff', .02 if not LO else 0); grd(A, [[(x, y, -151.65) for x in (WR, WR + 1.1)] for y in (TP - .1, 20, 24)], 'rwhite', (0, 0, 1), '#ffffff', lambda p: (p[0], p[1]))
def holed(M, z, d, x0, x1, y1, hx0, hx1, hy, mat='rwhite', tint='#ffffff', uvk=0):
    xs = sorted({x0, hx0, hx1, x1} | set(np.linspace(x0, x1, 11 if not LO else 3))); ys = sorted({TP - .1, hy, y1} | set(np.linspace(TP - .1, y1, 9 if not LO else 2)))
    for a, b in zip(xs, xs[1:]):
        for c, e in zip(ys, ys[1:]):
            if hx0 - .001 < (a + b) / 2 < hx1 + .001 and (c + e) / 2 < hy: continue
            grd(M, [[(x, y, z) for x in (a, b)] for y in (c, e)], mat, (0, 0, d), tint, lambda p: (p[0], p[1]))
holed(A, Z1, 1, 77.75, 90.25, 24., 83.05, 84.95, TP + 3)
A.b2((77.75, 23.98, -187.3), (90.25, 24.0, Z1), 'rwhite', '#ffffff', 0)
for x, d in ((83.05, 1), (84.95, -1)): grd(A, [[(x, y, z) for z in (Z1, -186.13, -186.60, -186.9)] for y in (TP - .1, 17.5, TP + 3)], 'rwhite', (d, 0, 0), '#dfe4e4', lambda p: (p[2], p[1]))
grd(A, [[(x, TP + 3, z) for z in (Z1, -186.4, -186.9)] for x in (83.05, 84.95)], 'rwhite', (0, -1, 0), '#dfe4e4', lambda p: (p[0], p[2]))
if not LO: [A.b2(p, q, 'coat', '#2a2e30', 0) for p, q in (((84.93, TP, -186.62), (84.96, TP + 3, -186.10)), ((83.04, TP, -186.62), (83.07, TP + 3, -186.10)))]  # the slot the door runs in, and its rubber
# floor of the cut: poured, worn in the middle, a drain along the left side
xs = np.linspace(80.2, 87.6, 9 if not LO else 3); zs = np.linspace(-149.6, Z1 - 1.2, 38 if not LO else 7); grd(A, [[(x, TP, z) for x in xs] for z in zs], 'rfloor', (0, 1, 0), '#d6d8d6', lambda p: (p[0], p[2]))
if not LO:
    for k in range(27): z = -152.6 - k * 1.22; A.b2((82.02, TP + .001, z - 1.2), (82.24, TP + .014, z), 'steel', ('#7f878a', '#8a9295')[k % 2], .003) if k != 24 else None; [A.b2((82.05 + j * .034, TP + .013, z - 1.14), (82.064 + j * .034, TP + .0155, z - .06), 'coat', '#1b1f21', 0) for j in range(5)]
for i, b in enumerate(b for b in boxes('bags12') if b['z'] < -150): bags(A, b, 30 + i)
for (i, x, d) in ((0, 82.1, 1), (1, 85.9, -1)):  # lamps on the walls
    p = LD[f'pa{i}']['p']; x = WL if d > 0 else WR; A.b2(*[tuple(q) for q in np.sort(np.array([(x, p[1] - .09, p[2] - .5), (x + d * .10, p[1] + .09, p[2] + .5)]), 0)], 'coat', '#c9cfcf', .02 if not LO else 0); lampof(A, 'dome', lambda k: k.b2(*[tuple(q) for q in np.sort(np.array([(x + d * .02, p[1] - .115, p[2] - .46), (x + d * .115, p[1] - .06, p[2] + .46)]), 0)], 'coat', '#ffffff', 0), '#e6efff')
p = LD['over']['p']; A.b2((83.2, p[1] - .02, Z1), (84.8, p[1] + .10, Z1 + .26), 'rwhite', '#ffffff', .02 if not LO else 0); lampof(A, 'dome', lambda k: k.b2((83.26, p[1] - .035, Z1 + .05), (84.74, p[1] - .02, Z1 + .22), 'coat', '#ffffff', 0), '#f2f6ff')
for x, z in LAY['POSTS']:  # the housings of the gate's own guns, empty: somebody can stand behind one
    if LO: A.b2((x - .2, TP, z - .2), (x + .2, TP + 1.3, z + .2), 'rwhite', '#dfe4e4', 0); continue
    A.b2((x - .27, TP, z - .27), (x + .27, TP + .05, z + .27), 'steel', '#7f888b', .008); A.b2((x - .2, TP + .05, z - .2), (x + .2, TP + 1.16, z + .2), 'rwhite', '#e2e6e6', .035, seg=3); A.b2((x - .215, TP + 1.18, z - .215), (x + .215, TP + 1.33, z + .215), 'rwhite', '#e2e6e6', .035, seg=3); A.b2((x - .18, TP + 1.15, z - .18), (x + .18, TP + 1.19, z + .18), 'coat', '#22272a', 0); A.b2((x - .06, TP + .62, z + .195), (x + .06, TP + 1.02, z + .204), 'coat', '#2a2f32', .004); lampof(A, 'dome', lambda k: k.b2((x - .012, TP + .30, z + .198), (x + .012, TP + .50, z + .206), 'coat', '#ffffff', 0), '#cfe0ff'); bolts(A, [(x + a * .235, TP + .05, z + b * .235) for a in (-1, 1) for b in (-1, 1)], (0, 1, 0), .016, .014, 'steel', '#a5abad')
if not LO:
    for x, y, z, s, k, h in ((81.96, 17.6, -181.3, .5, 'drip0', 1.4), (86.09, 22.2, -158.6, 1.1, 'drip1', 3.4), (86.09, 21.8, -171.4, .9, 'drip2', 4.2), (86.09, 22.6, -181.8, 1.3, 'drip0', 2.8), (86.09, 18.0, -165.2, 1.2, 'scorch', 1.1), (86.09, 17.3, -176.7, .8, 'scorch', .8)): card_(A, (x, y, z), s, k, (0, P2 if x < 84 else -P2, 0), h=h)
    for x, z, s, k in ((84.6, -156, 2.6, 'grit'), (83.3, -166.5, 2.2, 'scorch'), (84.4, -175, 2.4, 'grit'), (84., -182.6, 1.8, 'scrape'), (84.8, -169, 1.6, 'scorch')): card_(A, (x, TP + .006 + s * .001, z), s, k, (-P2, r.uniform(0, 6), 0))
    for i in range(130): s = 1 if i % 4 else -1; x = WL + .12 + abs(r.normal(0, .3)) if s > 0 else WR - .1 - abs(r.normal(0, .15)); z = r.uniform(-184, -151); q = .03 + .16 * r.random() ** 3; lump(A, r, (x, TP + q * .35, z), (q, q * .7, q), 'rrock', n=9, br=False)
for x, y, z, q in ((81.3, 23.35, -152.1, .95), (80.2, 23.0, -152.6, .8), (81.4, 23.45, -153.8, .75), (79.0, 22.7, -152.5, .7), (81.2, 22.3, -151.95, .7), (81.3, 23.5, -156.4, .6)): lump(A, r, (x, y, z), (q, q * .62, q * .8), 'rrock', n=11, br=False)  # loose blocks on the corner of the cut
shade(A, None, 18 if not LO else 8, 1.7, .3)
# ---- the island round it: what the ridge's own ground does not cover
B = Mesh('mass'); g0 = lambda x, z: float(gy(np.clip(x, 46, 124), np.clip(z, -149.4, 0)))
def beds(x, z, h, a=1.15):  # the top of the land breaks in steps along its beds, as the ridge does
    t = h + .16 * x + .10 * z; q = t / a; f = q - math.floor(q); return (math.floor(q) + float(sm(.62, .98, f))) * a - .16 * x - .10 * z
def high(x, z):  # the land north of the ridge
    d = x - 84; s = 23.5 - 1.9 * float(sm(4, 16, abs(d))) + 6.5 * (n3(x * .085 + 9, z * .11, 4) - .5) * float(sm(1.5, 9, abs(d))) - 2.6 * abs(n3(x * .24, z * .19 + 4, 3) - .5); L_ = s - 30 * float(sm(26, 52, -d) if d < 0 else sm(9, 38, d)); L_ -= 30 * float(sm(-196, -226, z)); q = math.hypot(x - C_[0], z - C_[1]); D_ = 16.4 + 1.4 * (n3(x * .3, z * .3, 3) - .5) - 24 * float(sm(31.5, 58, q)) ; return beds(x, z, max(L_, D_, -4.)) if abs(d) > 11 else max(L_, D_, -4.)
s = 1.9 if not LO else 8.
for a, b, d in ((-1, 26., -1), (1, 24.5, 1)):
    near = WL - .7 if d < 0 else WR + 1.05; far = 26. if d < 0 else 146.; n = int(abs(far - near) / s); xs = near + (far - near) * np.linspace(0, 1, n) ** 1.25; zs = np.concatenate([np.linspace(-152.2, -196, int(44 / s)), np.linspace(-199, -282, int(83 / (s * 1.6)))]); G = [[(x, high(x, z) if i or z < -187 else (23.6 if d < 0 else 23.9), z) for i, x in enumerate(xs)] for z in zs]
    if d > 0: G = [[(x, min(y, 23.9) if x < 90 else y, z) for x, y, z in q] for q in G]
    G = [[(x + (.9 * min(1., i / 8) * (n3(z * .4, y * .5, 2) - .5) if i > 3 else 0), y, z) for i, (x, y, z) in enumerate(q)] for q in G]; G = [[(x, y - 2.5, z - .12) for x, y, z in G[0]]] + G; grd(B, G, 'rrock', (0, 1, 0), ang=36)
    ys = np.linspace(0, 1, 15 if not LO else 4); F_ = [[(x if d > 0 or i else WL - .02, (lambda lo, hi: lo + (hi - lo) * v)(min(g0(x, -149.4), high(x, -152.2)) - .6, high(x, -152.2) - .3 if i > 3 else high(x, -152.2) if i else (23.6 if d < 0 else 23.9)), -152.2 + ((1 - v) * (1.2 + 1.6 * n3(x * .5, v * 3, 3)) + .55 * (h2(math.floor(v * 7.3 + x * .12), 5.) - .5)) * (min(1., abs(x - near) / 2.5))) for i, x in enumerate(np.concatenate([[near], near + (far - near) * np.linspace(0, 1, (46 if not LO else 9)) ** 1.25][1:] if False else [near + (far - near) * np.linspace(0, 1, (46 if not LO else 9)) ** 1.25]))] for v in ys]; grd(B, F_, 'rrock', (0, 0, 1), ang=34)
zs = np.arange(-152, 2.1, 6. if not LO else 14.)
for xs, sg in ((np.concatenate([[46.6], np.arange(42, -70, -7. if not LO else -18.)]), -1), (np.concatenate([[123.4], np.arange(127, 172, 7. if not LO else 16.)]), 1)):
    G = []
    for z in zs: q = np.linspace(0, 1, len(xs)); e = g0(xs[0], z) - .5; G.append([(x + (2.5 * (n3(x * .2, z * .2, 2) - .5) if i else 0), max(-4., e * (1 - float(sm(0, 1, u)) ** .9) + (2.2 + 4.5 * float(sm(-110, 0, z))) * math.sin(math.pi * min(1, u * 1.15)) * (n3(x * .09, z * .09, 4) + .15) - 5.5 * float(sm(.72, 1, u))), z) for i, (x, u) in enumerate(zip(xs, q))])
    grd(B, G, 'rrock', (0, 1, 0), ang=36)
B.ao = {m: np.ones((len(q), 3)) for m, q in B.parts.items()}
# ---- the dome: half a sphere, exact, and the slot of light at its foot
E = Mesh('dome'); na, nb = (72, 18) if not LO else (28, 7); el = np.linspace(-.12, P2, nb + 1); E.add([(C_[0] + RAD * math.cos(max(e, 0)) * math.cos(a), TP + (RAD * math.sin(e) if e > 0 else -3.6), C_[1] + RAD * math.cos(max(e, 0)) * math.sin(a)) for e in el for a in np.arange(na) * 2 * np.pi / na], [[j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na] for j in range(nb) for i in range(na)], 'rdome', '#ffffff', ang=80)
def ring(k):
    a = np.arange(na + 1) * 2 * np.pi / na; grd(k, [[(C_[0] + R_ * math.cos(t), y, C_[1] + R_ * math.sin(t)) for t in a] for R_, y in ((RAD + .03, 17.05), (RAD + .03, 17.22))], 'coat', lambda p: (p[0] - C_[0], 0, p[2] - C_[1]), '#ffffff')
lampof(E, 'dome', ring, '#dfeaff'); E.ao = {m: np.ones((len(q), 3)) for m, q in E.parts.items()}
# ---- the white room
W = Mesh('lobby'); N = Mesh('names'); a0, a1, zf, ze, TT = 79., 89., -186.9, -203.7, 20.; rc = .9; k = 8 if not LO else 3; cv = .55; T2 = np.linspace(0, P2, k + 1); base = []
ring_ = [(a0 + rc - rc * math.cos(t), zf - rc + rc * math.sin(t)) for t in T2[::-1]] + [(a0, z) for z in np.linspace(zf - rc, ze + rc, 12 if not LO else 3)[1:-1]] + [(a0 + rc - rc * math.cos(t), ze + rc - rc * math.sin(t)) for t in T2]; left = [(x, z) for x, z in ring_]; right = [(168 - x, z) for x, z in left]
ys = ([TP, TP + .12, TP + .5, TP + 1.4, TP + 2.4, TT - cv] if not LO else [TP, TT - cv]); mid = np.array((84., -195.3))
for R_ in (left, right): grd(W, [[(x, y, z) for x, z in R_] for y in ys], 'rwhite', lambda p: (84 - p[0], 0, -195.3 - p[2]), '#ffffff', lambda p: (p[0] + p[2], p[1]), 80)
off = lambda R_, d: [(x + (84 - x) * 0 + d * nx, z + d * nz) for (x, z), (nx, nz) in zip(R_, nrm)]
for R_ in (left, right):  # the hollow between wall and ceiling
    s_ = 1 if R_ is left else -1; nrm = [(s_ * (math.cos(t)), -math.sin(t)) for t in T2[::-1]] + [(s_, 0)] * ((12 if not LO else 3) - 2) + [(s_ * math.cos(t), math.sin(t)) for t in T2]; grd(W, [[(x + nx * cv * (1 - math.cos(t)), TT - cv + cv * math.sin(t), z + nz * cv * (1 - math.cos(t))) for (x, z), (nx, nz) in zip(R_, nrm)] for t in np.linspace(0, P2, 6 if not LO else 3)], 'rwhite', lambda p: (84 - p[0], -.5, -195.3 - p[2]), '#ffffff', lambda p: (p[0] + p[2], p[1]), 80)
def endwall(z, d, hole=None):
    x0, x1 = a0 + rc, a1 - rc
    if hole:
        xs = sorted({x0, *hole, x1} | set(np.linspace(x0, x1, 9 if not LO else 2))); [grd(W, [[(x, y, z) for x in p] for y in q], 'rwhite', (0, 0, d), '#ffffff', lambda p: (p[0], p[1])) for p in zip(xs, xs[1:]) for q in zip(ys2, ys2[1:]) if not (hole[0] - .01 < sum(p) / 2 < hole[1] + .01 and sum(q) / 2 < TP + 3)]
    grd(W, [[(x, TT - cv + cv * math.sin(t), z + d * cv * (1 - math.cos(t))) for x in np.linspace(x0, x1, 3)] for t in np.linspace(0, P2, 6 if not LO else 3)], 'rwhite', (0, -.5, d), '#ffffff', lambda p: (p[0], p[1]), 80)
ys2 = sorted({TP, TP + 1.4, TP + 3, TT - cv}); endwall(zf, -1, (83.05, 84.95)); endwall(ze, 1)
# the far wall: one sheet of turned steel with a round hole in it
cy = TP + 1.3; R0 = 1.31; m = 64 if not LO else 24; H = TT - cv
def edge(t):  # out from the hole's middle to the wall's outline
    c, s = math.cos(t), math.sin(t); q = min((x1_ - 84) / abs(c) if abs(c) > 1e-6 else 1e9, ((H - cy) / s if s > 1e-6 else (TP - cy) / s if s < -1e-6 else 1e9)); return (84 + c * q, cy + s * q)
x1_ = a1 - rc; ang_ = sorted(set(np.arange(m) * 2 * np.pi / m) | {math.atan2(H - cy, x1_ - 84), math.pi - math.atan2(H - cy, x1_ - 84), 2 * np.pi + math.atan2(TP - cy, x1_ - 84), math.pi + math.atan2(cy - TP, x1_ - 84)}); ang_.append(ang_[0] + 2 * np.pi); rr = (0, .10, .11, .5, 1.) if not LO else (0, 1.)
grd(W, [[(84 + (R0 * math.cos(t)) * (1 - u) + (edge(t)[0] - 84) * u, cy + (R0 * math.sin(t)) * (1 - u) + (edge(t)[1] - cy) * u, ze) for t in ang_] for u in rr], 'steel', (0, 0, 1), '#d2d8da', lambda p: (p[0], p[1]))
C2 = [(R0 * math.cos(t), R0 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, m + 1)]
for z0_, z1_, t_ in ((ze, -204.35, '#c3c9cb'),): grd(W, [[(84 + c, max(TP, cy + s_), z) for c, s_ in C2] for z in (z0_, z1_)], 'steel', lambda p: (84 - p[0], cy - p[1], 0), t_, lambda p: (p[2], p[0]), 80)
W.lathe([(R0, -.0), (R0 + .02, .035), (R0 + .16, .035), (R0 + .18, .0)], m, 'steel', '#c9cfd0', (84, cy, ze), (P2, 0, 0), ang=30, capb=False, capt=False)
# past the door, two metres of white that belong to the next place
grd(W, [[(84 + c * 1.0, max(TP, cy + s_), z) for c, s_ in C2] for z in (-204.35, -205.2, -206.8)], 'rwhite', lambda p: (84 - p[0], cy - p[1], 0), '#ffffff', lambda p: (p[2], p[0]), 80); W.add([(84, cy, -206.8)] + [(84 + c, max(TP, cy + s_), -206.8) for c, s_ in C2[:-1]], [[0, 1 + i, 1 + (i + 1) % m] for i in range(m)], 'rwhite', '#ffffff')
grd(W, [[(x, TT, z) for x in np.linspace(a0 + cv, a1 - cv, 7 if not LO else 2)] for z in np.linspace(zf - cv, ze + cv, 9 if not LO else 2)], 'rwhite', (0, -1, 0), '#ffffff', lambda p: (p[0], p[2])); lampof(W, 'dome', lambda q: q.b2((83.94, TT - .012, -202.6), (84.06, TT - .002, -188.0), 'coat', '#ffffff', 0), '#eef4ff')
grd(W, [[(x, TP, z) for x in np.linspace(a0, a1, 5 if not LO else 2)] for z in np.linspace(zf + .7, ze - .0, 7 if not LO else 2)], 'rstill', (0, 1, 0), '#ffffff', lambda p: (p[0], p[2]))
card_(N, (84.02, TP + 3.08, ze + .012), 3.3, 'names', (0, 0, .012)); card_(N, (85.66, TP + .86, ze + .012), .21, 'sun', (0, 0, -.1)); shade(W, None, 16 if not LO else 8, 1.6, .45); N.ao = {q: np.ones((len(v), 3)) for q, v in N.parts.items()}
out('rpass', [A, B, E, W, N])
