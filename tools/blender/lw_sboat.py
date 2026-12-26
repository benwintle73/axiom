# The old boat: hull, wheelhouse, hatch, mast; and her hold. The bow looks to +x. Models lw_sboat: boat, hold.
from lw_skit import *
r = np.random.default_rng(8); M = Mesh('boat'); D = 2.2; ZC = 153.5; HB = 3.62
def hb(s, y):  # half breadth: s 0 stern .. 1 stem
    f = np.clip((s - .865) / .135, 0, 1); q = 1 - f ** (1.25 - .35 * np.clip((3.2 - y) / 4, 0, 1)); a = .92 + .08 * float(sm(0, .12, s)); low = np.clip((3.2 - y) / 4.4, 0, 1); return HB * a * max(q, .012) * (1 - .55 * low ** 2.4) * (1 - .28 * low * f)
xs = lambda s, y: 95.86 + .5 * np.clip((1.5 - y) / 3, 0, 1) + s * (121.1 - 95.86 - 1.7 * np.clip((3.2 - y) / 3.4, 0, 1) - .5 * np.clip((1.5 - y) / 3, 0, 1)); sheer = lambda x: 3.2 + .34 * float(sm(112.5, 121, x)) + .10 * float(sm(99, 95.9, x))
ns = 44 if not LO else 14; S_ = np.unique(np.concatenate([np.linspace(0, .86, int(ns * .6)), np.linspace(.86, 1, int(ns * .4))])); LV = [(0, 1.), (.10, 1), (.16, .9), (.30, 0), (.5, 0), (.62, 0), (.72, 0), (.85, 0), (1, 0)] if not LO else [(0, 1), (.13, 1), (.62, 0), (1, 0)]
lev = lambda t, s: sheer(xs(s, 3.2)) * (1 - t) - 1.0 * t
for sd in (-1, 1):
    n = 13 if not LO else 5; T_ = np.linspace(0, 1, n); row = lambda t: [(xs(s, lev(t, s)), lev(t, s), ZC + sd * hb(s, lev(t, s))) for s in S_]; k0 = .19
    for a, b, tint, m in ((0, k0, '#f4f3ea', 'spaint'), (k0, .66, GRN, 'spaint'), (.66, 1., '#6a3a30', 'spaint')):
        U = np.linspace(a, b, max(2, int(n * (b - a)) + 2)); grd(M, [row(t) for t in U], m, (0, -.15, sd), tint, lambda p: (p[0], p[1] * 1.02), 50)
    for t, w in ((k0, .075), (.02, .06)): P = [(x, y, z + sd * .02) for x, y, z in row(t)]; M.tube(P, w, 6 if not LO else 4, 'wood', '#5a4c3a')  # rubbing strakes
    # inside of the bulwark, its frames, and the rail that hands have worn
    rin = lambda y: [(x, y if y < 3 else sheer(x) - .03, ZC + sd * max(0.02, hb(s, y) - .13)) for x, s in ((min(xs(s, y), 120.75), s) for s in S_)]; grd(M, [rin(D - .02), rin(3.2)], 'spaint', (0, 0, -sd), '#dfe0d6', lambda p: (p[0], p[1]))
    RL = [(xs(s, 3.2), sheer(xs(s, 3.2)) + .015, ZC + sd * max(0., hb(s, 3.2) - .05)) for s in S_]
    for k, (a, b) in enumerate(zip(RL, RL[1:])): M.strut(a, b, .27, .07, 'wood', ('#a8906c', '#9c8462', '#b29a76')[k // 4 % 3], .012 if not LO else 0)
    if not LO:
        for x in np.arange(96.6, 120, .82): s = (x - 95.86) / (121.1 - 95.86); h_, h0 = hb(s, 3.2) - .17, hb(s, D) - .17; M.strut((x, D, ZC + sd * h0), (x, sheer(x) - .03, ZC + sd * h_), .09, .10, 'splain', '#c4c5ba', .008) if h0 > .3 else None
        for x in (102.6, 109.9, 114.8): z = ZC + sd * 3.46; M.b2((x - .16, sheer(x) + .05, z - .05), (x + .16, sheer(x) + .09, z + .05), 'steel', RST, .01); [M.cyl((x + e * .08, sheer(x) + .08, z), (x + e * .08, sheer(x) + .20, z), .028, 10, 'steel', '#7d6a58') for e in (-1, 1)]; M.tube([(x + .24 * math.cos(t) * (1 if i % 2 else .5), sheer(x) + .13 + .012 * i / 6, z + .06 * math.sin(t)) for i, t in enumerate(np.arange(22) * .7)], .013, 5, 'coat', ROPE)
        for i, x in enumerate((99, 104.6, 107.8, 112.4, 116.4)): R_ = .27; c = np.array((x, 1.95 - .1 * (i % 2), ZC + sd * (hb((x - 95.86) / 25.24, 1.9) + .13))); M.lathe([(R_ * .55 + .09 * math.cos(a), .09 * math.sin(a)) for a in np.linspace(-math.pi, math.pi, 11)], 20, 'rubber', '#1d1e1f', tuple(c + (0, 0, 0)), (P2, 0, 0), 60, capb=False, capt=False); M.tube([c + (0, R_ * .62, 0), (x, sheer(x) + .06, ZC + sd * 3.6), (x, sheer(x) + .06, ZC + sd * 3.44), (x, sheer(x) - .3, ZC + sd * 3.40)], .011, 5, 'coat', ROPE)  # tyres
q = [[(xs(0, y), y, ZC + v * hb(0, y)) for v in np.linspace(-1, 1, 7 if not LO else 2)] for y in ((3.3, 2.5, 1.7, .9, 0, -1) if not LO else (3.3, 1.2, -1))]; grd(M, q, 'spaint', (-1, 0, 0), GRN, lambda p: (p[2], p[1])); grd(M, [[(96.0, y, ZC + v * 3.3) for v in (-1, 0, 1)] for y in (D - .02, 3.28)], 'spaint', (1, 0, 0), '#dfe0d6', lambda p: (p[2], p[1])); M.b2((95.76, 3.28, ZC - 3.36), (96.06, 3.35, ZC + 3.36), 'wood', '#a08862', .012 if not LO else 0); cd_(M, (xs(0, 2.6) - .04, 2.55, ZC), 1.9, 'num', (0, -P2, 0))
M.strut((121.12, 3.62, ZC), (119.55, -.4, ZC), .17, .24, 'wood', '#4c4236', .02 if not LO else 0); M.strut((120.55, 3.58, ZC), (121.75, 3.98, ZC), .20, .20, 'wood', '#6e5e48', .02 if not LO else 0)  # stem
# deck: planks, each its own piece of the tree
w = .155 if not LO else .5; z = ZC - 3.5
while z < ZC + 3.5:
    zz = z + w / 2; dz = abs(zz - ZC); s1 = 1.
    for s in np.linspace(.8, 1, 60):
        if hb(s, D) - .10 < dz: s1 = s; break
    x, x1 = 96.0, min(120.6, xs(s1, 3.2)); x += r.uniform(-2.5, 0) if not LO else 0
    while x < x1:
        L_ = r.uniform(4.5, 7.5) if not LO else 30; a, b = max(96.0, x), min(x1, x + L_); g = r.uniform(.78, 1.12); lum = '#%02x%02x%02x' % tuple(int(np.clip(v * g, 0, 255)) for v in (128, 112, 90)); b - a > .1 and M.b2((a + .003, D - .03, z + (.004 if not LO else 0)), (b - .003, D + (r.normal(0, .0012) if not LO else 0), z + w - (.004 if not LO else 0)), 'wood', lum, .002 if not LO else 0); x += L_
    z += w
grd(M, [[(x, D - .012, z_) for x in (96, 118.4)] for z_ in (ZC - 3.45, ZC + 3.45)], 'coat', (0, 1, 0), '#1c1a18')
# ---- wheelhouse
x0, x1, z0, z1, T0_ = 96.72, 100.48, 151.62, 155.38, D + 2.42; wy = (D + 1.12, D + 1.98); holes = dict(e=[(.22, 1.18, *wy), (1.40, 2.36, *wy), (2.58, 3.54, *wy)], n=[(.35, 1.45, *wy), (2.45, 3.4, *wy)], s=[(.36, 1.31, *wy), (2.31, 3.4, *wy)], w=[(1.4, 2.36, *wy)])
for k, o, u, to in (('e', (x1, 0, z1), (0, 0, -1), (1, 0, 0)), ('n', (x1, 0, z0), (-1, 0, 0), (0, 0, -1)), ('s', (x0, 0, z1), (1, 0, 0), (0, 0, 1)), ('w', (x0, 0, z0), (0, 0, 1), (-1, 0, 0))):
    L_ = 3.76; panel(M, o, u, L_, D, T0_, holes[k], 'spaint', '#f2f1e8', to); inn = np.array(o, float) - np.array(to) * .07; panel(M, inn, u, L_, D, T0_, holes[k], 'wood', '#6f5a3e', tuple(-v for v in to)); u_ = np.array(u, float); t_ = np.array(to, float)
    for h in holes[k]:
        for (a, b), (c, d) in ((h[:2], (h[2] - .05, h[2] + .02)), (h[:2], (h[3] - .02, h[3] + .05)), ((h[0] - .05, h[0] + .02), h[2:]), ((h[1] - .02, h[1] + .05), h[2:])): p = np.array(o, float) + u_ * a - t_ * .08 + (0, c, 0); p2 = np.array(o, float) + u_ * b + t_ * .03 + (0, d, 0); M.b2(np.minimum(p, p2), np.maximum(p, p2), 'spaint', '#5d8a74', .006 if not LO else 0)
        G = [[np.array(o, float) + u_ * a - t_ * .02 + (0, y, 0) for a in h[:2]] for y in h[2:]]; grd(M, G, 'sglass', to, '#ffffff')
    if not LO: [M.b2(np.minimum(np.array(o) + u_ * a - t_ * .0 + (0, D, 0), np.array(o) + u_ * (a + .07) + t_ * .022 + (0, T0_, 0)), np.maximum(np.array(o) + u_ * a - t_ * 0. + (0, D, 0), np.array(o) + u_ * (a + .07) + t_ * .022 + (0, T0_, 0)), 'spaint', '#5d8a74', .005) for a in (0, L_ - .07)]
M.b2((x0 - .22, T0_, z0 - .22), (x1 + .34, T0_ + .09, z1 + .22), 'spaint', '#cfd0c6', .02 if not LO else 0); M.b2((x0, D, z0), (x1, D + .02, z1), 'wood', '#5c4c38', 0); M.b2((x1 - .62, D, z0 + .5), (x1 - .12, D + .98, z1 - .5), 'wood', '#6b553c', .02 if not LO else 0); lampof(M, 'lamps', lambda q: q.lathe([(.05, 0), (.07, .05), (.05, .10), (0, .11)], 8, 'coat', '#ffffff', (98.4, T0_ - .22, ZC)), '#a86428')
lampof(M, 'lamps', lambda q: [q.b2((x1 - .60, D + .985, ZC + z_ - .13), (x1 - .30, D + .992, ZC + z_ + .13), 'coat', '#ffffff', 0) for z_ in (-.75, .1)], '#2a5a4a')
if not LO:
    M.lathe([(.36 + .022 * math.cos(a), .022 * math.sin(a)) for a in np.linspace(-math.pi, math.pi, 9)], 28, 'wood', '#7d5c38', (x1 - .82, D + 1.12, ZC), (0, 0, P2), 60, capb=False, capt=False)
    for a in np.arange(8) * math.pi / 4: M.cyl((x1 - .82, D + 1.12, ZC), (x1 - .82, D + 1.12 + .47 * math.cos(a), ZC + .47 * math.sin(a)), .013, 6, 'wood', '#7d5c38')
    door = (x0 - .001, 0, 0); M.b2((99.2, D + .03, z1 + .005), (99.95, D + 1.0, z1 + .035), 'spaint', '#5d8a74', .008); M.cyl((99.3, D + .95, z1 + .04), (99.3, D + .95, z1 + .09), .022, 10, 'steel', '#b08d4a')
    # roof: rail, a pipe with its hat, horn, dead lamp, a ring somebody painted
    for zz in (z0 - .05, z1 + .05): M.tube([(x0 + .1, T0_ + .34, zz), (x1 + .1, T0_ + .34, zz)], .018, 6, 'steel', GAL); [M.cyl((x, T0_ + .08, zz), (x, T0_ + .34, zz), .014, 6, 'steel', GAL) for x in np.linspace(x0 + .1, x1 + .1, 5)]
    M.cyl((97.4, T0_, 152.3), (97.4, T0_ + .95, 152.3), .075, 14, 'steel', '#4a3a30'); M.lathe([(.14, 0), (.14, .015), (.02, .10)], 14, 'steel', '#4a3a30', (97.4, T0_ + 1.0, 152.3)); M.lathe([(.03, 0), (.035, .2), (.11, .34)], 14, 'steel', '#a8853e', (99.7, T0_ + .2, 154.6), (0, 0, -P2)); M.b2((98.1, T0_ + .09, 154.1), (99.0, T0_ + .32, 154.9), 'spaint', '#b8bab0', .02)
    tor = lambda c, R_, r_, tint, a0, a1, rot: M.tube([np.array(c) + Rm(rot) @ np.array((R_ * math.cos(a), R_ * math.sin(a), 0)) for a in np.linspace(a0, a1, 7)], r_, 10, 'coat', tint)
    for k in range(4): tor((x1 + .06, D + .72, 153.02 + .02), .27, .055, ('#cfc8b4', '#a8452c')[k % 2], k * P2, (k + 1) * P2, (0, P2, 0))
hurricane(M, LD['hur0']['p'], hook=(100.62, D + 2.44, 151.3)); hurricane(M, LD['hur1']['p'], hook=(112.6, D + 2.5, 153.36)); p = LD['hur2']['p']; hurricane(M, p, hook=(p[0], p[1] + .36, p[2] + .02)); M.cyl((104, D, 156.88), (104, D + 2.5, 156.84), .028, 8 if not LO else 5, 'wood', '#8f7a58'); M.strut((104, p[1] + .37, 156.86), (104, p[1] + .37, 156.36), .03, .03, 'wood', '#8f7a58'); p = LD['bow']['p']; hurricane(M, p, hook=(p[0], p[1] + .30, p[2])); M.strut((p[0] + .32, D, ZC), (p[0] + .32, p[1] + .42, ZC), .16, .16, 'wood', '#5a4c3a', .02 if not LO else 0); M.strut((p[0] + .32, p[1] + .32, ZC), (p[0] - .06, p[1] + .32, ZC), .05, .05, 'wood', '#5a4c3a')
# ---- the hatch: coaming, boards, a canvas thrown half over it, a board for the plate
hx, hz = 107.4, 153.5; box_(M, hx, D, hz, 2.6, .50, 2.2, 0, '#7d6a50', 4, False, 2)
for i in range(6 if not LO else 1): n = 6 if not LO else 1; M.b2((hx - 1.34, D + .50, hz - 1.14 + i * 2.28 / n + .004), (hx + 1.34, D + .555, hz - 1.14 + (i + 1) * 2.28 / n - .004), 'wood', ('#8c7656', '#7f6b4e', '#98825f')[i % 3], .006 if not LO else 0)
M.b2((hx - .42, D + .555, hz - .36), (hx + .42, D + .608, hz + .36), 'wood', '#a88c62', .008 if not LO else 0)
nx, nz = (26, 22) if not LO else (6, 5); u, v = np.linspace(0, 1, nx), np.linspace(0, 1, nz); G = [[(hx + .52 + a * 1.25, D + .566 + .016 * float(fb(a * 5 + 2, b * 5, 3)) - (max(0, a * 1.25 + .52 - 1.35) * 1.4) - (max(0, abs(b * 2.7 - 1.35) - 1.15) * 1.7), hz - 1.35 + b * 2.7 + .04 * math.sin(a * 9)) for a in u] for b in v]; grd(M, G, 'cloth', (0.2, 1, 0), '#5b6250', lambda p: (p[0], p[2]))
for i, (dx, dz) in enumerate(((-.9, -.75), (-1.05, .5), (.35, -.9), (-.6, .85), (.2, .9))):  # mugs, tins with a candle end, a knife
    x, z, y = hx + dx, hz + dz, D + .558
    if i % 2: tin(M, x, y, z, i, yaw=i)
    else: M.lathe([(.034, 0), (.038, .01), (.040, .085), (.036, .085), (.033, .012), (0, .012)], 14 if not LO else 6, 'coat', ('#c8cabf', '#5a7484', '#b56a4a')[i // 2], (x, y, z)); LO or M.tube([(x + .038, y + .065, z), (x + .066, y + .055, z), (x + .064, y + .03, z), (x + .037, y + .022, z)], .005, 5, 'coat', ('#c8cabf', '#5a7484', '#b56a4a')[i // 2])
M.strut((hx + .02, D + .612, hz + .26), (hx + .17, D + .612, hz + .30), .012, .02, 'wood', '#4c3626'); M.strut((hx + .17, D + .612, hz + .30), (hx + .36, D + .612, hz + .345), .003, .026, 'steel', '#c9cdce')
# ---- mast, boom, stays
MX = 112.6; M.lathe([(.17, 0), (.165, 3), (.14, 7), (.10, 9.3), (.04, 9.4)], 16 if not LO else 6, 'wood', '#8d7350', (MX, D, ZC)); M.lathe([(.23, 0), (.23, .12), (.18, .16)], 14 if not LO else 6, 'steel', RST, (MX, D, ZC)); M.strut((MX - .2, D + 2.55, ZC), (101.6, D + 3.75, ZC + .1), .15, .15, 'wood', '#836a4a', .03 if not LO else 0); top = np.array((MX, D + 8.6, ZC))
rig = [((MX, D + 8.6, ZC), (120.9, 3.62, ZC)), ((MX, D + 8.6, ZC), (x0 + .2, T0_ + .12, ZC)), ((MX, D + 7.4, ZC), (102.2, D + 3.72, ZC + .1))] + [((MX, D + 8.1, ZC), (MX + e, 3.3, ZC + s * 3.5)) for s in (-1, 1) for e in (-1.1, .9)]
for a, b in rig: M.tube([a, b], .011 if not LO else .02, 5 if not LO else 3, 'steel', '#6b7175', caps=False)
if not LO:
    for s in (-1, 1): [M.cyl((MX + e, 3.32, ZC + s * 3.5), tuple(np.array((MX + e, 3.32, ZC + s * 3.5)) * .93 + np.array((MX, D + 8.1, ZC)) * .07), .024, 8, 'steel', RST) for e in (-1.1, .9)]
    for c in ((MX - .3, D + 7.1, ZC), (102.6, D + 3.4, ZC + .1), (MX + .25, D + 6.4, ZC)): M.lathe([(.02, -.09), (.07, -.05), (.075, .05), (.02, .09)], 10, 'wood', '#4c3d2c', c); M.tube([c, (c[0] + .05, D + 1.15, c[2] + .16)], .010, 5, 'coat', ROPE)
    M.b2((MX - .06, D + 1.0, ZC - .28), (MX + .06, D + 1.08, ZC + .28), 'wood', '#5a4c3a', .01); [M.tube([(MX + .08 * math.cos(t), D + 1.12 - .012 * i, ZC + s * .2 + .05 * math.sin(t)) for i, t in enumerate(np.arange(20) * .8)], .010, 5, 'coat', ROPE) for s in (-1, 1)]
    M.hang((MX, D + 3.4, ZC), (x1, T0_ + .1, z0 + .3), .55, .006, 16, mat='dark', tint='#1d1f20')
# ---- things along the rails: boxes to sit on, coils, a net on its drum, floats, chain
fish = ['#4a7a94', '#8f9a92', '#b2683c', '#4a7a94', '#9aa08e']
for i, (x, z, yw) in enumerate(((102.1, 156.55, .05), (106.0, 156.62, -.04), (109.4, 156.6, .06), (110.3, 150.45, .03), (104.9, 150.42, -.05), (102.2, 150.5, .1), (114.0, 156.5, .08))):
    k = (2, 1, 1, 2, 1, 1, 1)[i]
    for j in range(k):
        if LO: M.box((x, D + .17 + .30 * j, z), (.78, .30, .46), 'coat', fish[(i + j) % 5], 0, (0, yw, 0)); continue
        Q = Mesh('q'); c = fish[(i + 2 * j) % 5]; b = .30; Q.b2((-.39, 0, -.23), (.39, .02, .23), 'coat', c, 0); [Q.box((0, b / 2, s * .222), (.78, b, .016), 'coat', c, .005) for s in (-1, 1)]; [Q.box((s * .382, b / 2, 0), (.016, b, .44), 'coat', c, .005) for s in (-1, 1)]; [Q.box((0, b - .012, s * .236), (.80, .03, .02), 'coat', c, .006) for s in (-1, 1)]; [Q.box((s * .396, b - .012, 0), (.02, .03, .49), 'coat', c, .006) for s in (-1, 1)]
        if j == k - 1: Q.box((0, b + .012, 0), (.86, .022, .44), 'wood', '#957d5a', .005, (0, r.normal(0, .05), 0))
        turn(M, Q, (x + r.normal(0, .02), D + .306 * j, z), (0, yw + r.normal(0, .03), 0))
for i, (x, z) in enumerate(((116.6, 151.6), (116.9, 155.2), (101.2, 156.7), (113.2, 150.6))): coil(M, x, D, z, .28, 5, .024, i)
Q = Mesh('q'); Q.lathe([(.44, -.62), (.44, -.58), (.30, -.56), (.33, -.3), (.35, 0), (.32, .3), (.30, .56), (.44, .58), (.44, .62)], 20 if not LO else 8, 'cloth', '#3f5a48', (0, .52, 0), (0, 0, P2), 35); [Q.strut((s * .68, 0, e * .3), (s * .68, .55, 0), .06, .06, 'steel', RST) for s in (-1, 1) for e in (-1, 1)]
if not LO: [Q.tube([(u_, .52 + .345 * math.cos(t), .345 * math.sin(t)) for u_, t in ((-.52 + .035 * i, i * .9 + k) for i in range(30))], .010, 4, 'coat', '#4d6b56') for k in range(5)]; [Q.lathe([(0, -.07), (.05, -.05), (.06, 0), (.05, .05), (0, .07)], 10, 'coat', '#b8623a', (-.4 + .2 * i, .84 + .03 * (i % 2), .10 * (i % 3) - .1), (0, 0, P2 + .3 * i)) for i in range(5)]
turn(M, Q, (115.4, D, 150.85), (0, .04, 0))
if not LO:
    for i in range(26): t = i * .062; c = np.array((117.7 + t, D + .03 + .002 * (i % 2), 154.4 - .35 * math.sin(t * 3))); M.lathe([(.032 + .009 * math.cos(a), .009 * math.sin(a)) for a in np.linspace(-math.pi, math.pi, 7)], 10, 'steel', '#5d4636', tuple(c), (0, 0, 0) if i % 2 else (P2, .5, 0), 60, capb=False, capt=False)
    M.strut((103.3, D + .02, 150.25), (107.2, D + .9, 150.2), .035, .035, 'wood', '#9a8560'); M.lathe([(.12, 0), (.15, .28), (.145, .28), (.115, .012), (0, .012)], 16, 'steel', '#8f979a', (112.0, D, 156.2)); coil(M, 108.0, D, 150.4, .2, 3, .018, 9, '#6d7c86')
    M.b2((116.9, D, 150.9), (117.7, D + .5, 151.3), 'wood', '#6e5b42', .01)
# wet strands and foam where hull meets water
shade(M, None, 18 if not LO else 8, 1.5, .34)
# =================================================== the hold
H = Mesh('hold'); a0, a1, b0, b1, hh = 96.15, 111.85, 168.15, 173.85, 2.35; pl = .22 if not LO else 1.15
def side(z, s):  # planking on ribs, curving in at the foot
    n = int(2.4 / pl) + 1; Y = np.linspace(0, hh, n + 1); off = lambda y: s * .34 * max(0, 1 - y / .7) ** 2
    for i in range(n):
        x = a0 + (r.uniform(-3, 0) if not LO else 0)
        while x < a1: L_ = r.uniform(3.5, 6) if not LO else 20; u0, u1 = max(a0, x), min(a1, x + L_); g = r.uniform(.75, 1.1); (u1 - u0 > .05) and grd(H, [[(u_, y, z + off(y) + s * .001 * (i % 2)) for u_ in (u0 + .002, u1 - .002)] for y in (Y[i] + .003, Y[i + 1] - .003)], 'wood', (0, 0, s), '#%02x%02x%02x' % tuple(int(v * g) for v in (112, 92, 70)), lambda p: (p[0], p[1] + i * .37)); x += L_
    grd(H, [[(u_, y, z - s * .02 + off(y)) for u_ in (a0, a1)] for y in Y], 'coat', (0, 0, s), '#17130f')
    for x in np.arange(a0 + .5, a1, .78 if not LO else 2.6): P = [np.array((x, y, z + off(y) + s * .05)) for y in ((0, .18, .4, .7, 1.4, hh) if not LO else (0, .5, hh))]; [H.strut(p, q, .11, .12, 'wood', '#6d5840', .012 if not LO else 0) for p, q in zip(P, P[1:])]
    H.b2((a0, 1.62, z + s * .10 - .03), (a1, 1.80, z + s * .10 + .03), 'wood', '#79634a', .01 if not LO else 0)
side(b0, 1); side(b1, -1)
for x, s in ((a0, 1), (a1, -1)):
    n = 25 if not LO else 5; Z = np.linspace(b0, b1, n + 1)
    for i in range(n): g = r.uniform(.75, 1.1); grd(H, [[(x, y, z_) for z_ in (Z[i] + .003, Z[i + 1] - .003)] for y in (0, hh)], 'wood', (s, 0, 0), '#%02x%02x%02x' % tuple(int(v * g) for v in (106, 88, 66)), lambda p: (p[1], p[2] + i * .3))
    H.b2((min(x, x + s * .06), 1.1, b0), (max(x, x + s * .06), 1.24, b1), 'wood', '#6d5840', .01 if not LO else 0); grd(H, [[(x - s * .01, y, z_) for z_ in (b0, b1)] for y in (0, hh)], 'coat', (s, 0, 0), '#17130f')
z = b0
while z < b1:  # floor
    x = a0 + (r.uniform(-4, 0) if not LO else 0); w = .19 if not LO else .95
    while x < a1: L_ = r.uniform(3, 6) if not LO else 20; g = r.uniform(.72, 1.1); u0, u1 = max(a0, x), min(a1, x + L_); u1 - u0 > .05 and H.b2((u0 + .003, -.03, z + .004), (u1 - .003, 0, min(z + w, b1) - .004), 'wood', '#%02x%02x%02x' % tuple(int(v * g) for v in (100, 84, 64)), .002 if not LO else 0); x += L_
    z += w
grd(H, [[(x, -.012, z_) for x in (a0, a1)] for z_ in (b0, b1)], 'coat', (0, 1, 0), '#120f0c'); HA = (109.7, 111.4, 169.45, 170.95)  # way up
for i in range(26 if not LO else 5):
    n = 26 if not LO else 5; zz0, zz1 = b0 + (b1 - b0) * i / n, b0 + (b1 - b0) * (i + 1) / n
    for u0, u1 in (((a0, HA[0]), (HA[1], a1)) if HA[2] - .1 < (zz0 + zz1) / 2 < HA[3] + .1 else ((a0, a1),)): g = r.uniform(.75, 1.1); grd(H, [[(x, hh - .001, z_) for x in np.linspace(u0, u1, 3)] for z_ in (zz0 + .003, zz1 - .003)], 'wood', (0, -1, 0), '#%02x%02x%02x' % tuple(int(v * g) for v in (108, 90, 68)), lambda p: (p[0] + i, p[2]))
for x in np.arange(a0 + .9, a1, 1.56): 
    if not HA[0] - .1 < x < HA[1] + .1: H.b2((x - .08, hh - .17, b0), (x + .08, hh - .002, b1), 'wood', '#66513a', .012 if not LO else 0)
hx0, hx1, hz0, hz1 = HA
for p, q in (((hx0 - .06, hh - .1, hz0 - .06), (hx1 + .06, hh + .55, hz0)), ((hx0 - .06, hh - .1, hz1), (hx1 + .06, hh + .55, hz1 + .06)), ((hx0 - .06, hh - .1, hz0), (hx0, hh + .55, hz1)), ((hx1, hh - .1, hz0), (hx1 + .06, hh + .55, hz1))): H.b2(p, q, 'wood', '#7d674a', 0)
lampof(H, 'one', lambda q: q.b2((hx0, hh + .55, hz0), (hx1, hh + .56, hz1), 'coat', '#ffffff', 0), '#101a2c')  # the evening, up there
for e in (-.24, .24): H.strut((110.95, 0, 170.2 + e), (110.35, hh + .5, 170.2 + e), .07, .035, 'wood', '#8a7454', .006 if not LO else 0)
for i in range(9): t = (i + .7) / 9.4; H.strut((110.95 - .6 * t, (hh + .5) * t, 169.96), (110.95 - .6 * t, (hh + .5) * t, 170.44), .06, .028, 'wood', '#96805e', .004 if not LO else 0)
for i in (0, 1):  # two bare bulbs on flex
    p = LD[f'ho{i}']['p']; H.cyl((p[0], p[1] + .07, p[2]), (p[0], p[1] + .14, p[2]), .024, 10 if not LO else 5, 'dark', '#1c1a18'); lampof(H, 'hold', lambda q: q.lathe([(0, -.05), (.024, -.036), (.032, -.006), (.022, .035), (.014, .07)], 12 if not LO else 6, 'coat', '#ffffff', tuple(p)), '#ffc27a'); H.tube([(p[0], p[1] + .14, p[2]), (p[0] + .02, hh - .02, p[2]), (p[0] + .6, hh - .03, p[2] + 1.4), (p[0] + 1.0, hh - .04, b1 - .2)], .006, 4, 'dark', '#1c1a18')
# the cot
c = LAY['boxes'][[k['kind'] for k in LAY['boxes']].index('cot12')]; x, z, w, d = c['x'], c['z'], c['hx'], c['hz']
for s in (-1, 1): H.strut((x - w, .36, z + s * d), (x + w, .36, z + s * d), .045, .045, 'wood', '#8f7a58', .008 if not LO else 0); [H.strut((x + e * w * .8 - .2, 0, z + s * d), (x + e * w * .8 + .2, .36, z - s * d), .035, .035, 'wood', '#8f7a58') for e in (-1, 1)]
n = 14 if not LO else 4; G = [[(x + u_ * w, .37 - .05 * (1 - v ** 2), z + v * d) for u_ in np.linspace(-1, 1, n)] for v in np.linspace(-1, 1, 7 if not LO else 3)]; grd(H, G, 'cloth', (0, 1, 0), '#6b6a50', lambda p: (p[0], p[2])); G = [[(x - .45 + u_ * 1.42, .40 + .07 * math.sin(math.pi * min(1, max(0, v))) + .05 * float(fb(u_ * 6, v * 6, 3)), z - .47 + v * .95) for u_ in np.linspace(0, 1, 18 if not LO else 5)] for v in np.linspace(0, 1, 14 if not LO else 4)]; grd(H, G, 'cloth', (0, 1, 0), '#7a4a3a', lambda p: (p[0], p[2])); H.box((x - .78, .46, z), (.36, .12, .62), 'cloth', '#b8b2a0', .05 if not LO else 0, (0, .06, .05), seg=2)
# a box with cells on it
c = LAY['boxes'][[k['kind'] for k in LAY['boxes']].index('cells')]; x, z = c['x'], c['z']; box_(H, x, 0, z, .98, .42, .68, 0, '#8a7454', 11, True)
for i, (dx, dz, yw) in enumerate(((-.28, -.05, .05), (-.05, .08, -.1), (.20, -.02, .12))): 
    Q = Mesh('q'); Q.b2((-.075, 0, -.05), (.075, .155, .05), 'coat', ('#3f6b4c', '#3f6b4c', '#4a7a94')[i], .008 if not LO else 0); Q.b2((-.078, .155, -.053), (.078, .175, .053), 'coat', '#23282a', .005 if not LO else 0); [Q.cyl((s * .045, .175, 0), (s * .045, .19, 0), .010, 8 if not LO else 4, 'steel', '#c4a05a') for s in (-1, 1)]; LO or Q.b2((-.05, .05, .0505), (.05, .11, .052), 'coat', '#d0ccb8', 0); lampof(Q, 'one', lambda k: k.b2((.052, .12, .05), (.062, .13, .0525), 'coat', '#ffffff', 0), '#2ce070' if i != 2 else '#e0902c'); turn(H, Q, (x + dx, .44, z + dz), (0, yw, 0))
# a crate for a table: scissors, lint, a lamp with a shade; and shelves of tins
c = [k for k in LAY['boxes'] if k['kind'] == 'crate12']; A, B_ = c[0], c[1]; x, z = A['x'], A['z']; box_(H, x, 0, z, A['hx'] * 2, .76, A['hz'] * 2, 0, '#8d7656', 12, True, 3); y = .782; H.b2((x - .72, y, z - .5), (x + .72, y + .006, z + .5), 'cloth', '#c9c6b8', 0); H.b2((x - .55, y + .006, z - .3), (x - .13, y + .15, z), 'coat', '#c9ccc4', .012 if not LO else 0); H.b2((x - .55, y + .15, z - .32), (x - .13, y + .165, z - .29), 'coat', '#c9ccc4', 0); [H.b2((x - .34 - a, y + .07 - b, z + .001), (x - .34 + a, y + .07 + b, z + .004), 'coat', '#a8302c', 0) for a, b in ((.045, .014), (.014, .045))]
for i in range(5 if not LO else 2): H.cyl((x + .05 + .09 * i, y + .035, z - .30 + .05 * (i % 2)), (x + .05 + .09 * i, y + .035, z - .21 + .05 * (i % 2)), .034, 12 if not LO else 5, 'cloth', '#d8d5c8')
if not LO:
    for i, (dx, dz) in enumerate(((.46, .1), (.54, .16), (.40, .22))): H.lathe([(.022, 0), (.024, .07), (.012, .085), (.012, .10), (0, .10)], 10, 'coat', ('#6b3a1c', '#8a9a8a', '#6b3a1c')[i], (x + dx, y + .006, z + dz))
    [H.strut((x - .02, y + .012, z + .16 + .03 * s), (x + .16, y + .012, z + .16 - .03 * s), .010, .003, 'steel', '#c9cdce') for s in (-1, 1)]; H.lathe([(.11, 0), (.14, .05), (.135, .05), (.105, .006), (0, .006)], 18, 'steel', '#b9bebe', (x + .1, y + .006, z + .36))
x, z = B_['x'], B_['z']; box_(H, x - .02, 0, z, 1.96, .52, 1.16, 0, '#84704f', 13, True, 2); box_(H, x - .45, .54, z - .05, .92, .40, .86, .04, '#93805d', 14, False, 2); box_(H, x + .5, .54, z + .06, .80, .40, .80, -.05, '#7c694b', 15, False, 2)
for i in range(46 if not LO else 10): e = i % 2; k = i // 2; cx, cz = (x - .45, z - .05) if not e else (x + .5, z + .06); tin(H, cx - .33 + .095 * (k % 8) + (.0 if not e else .05), .54 + .10 + .118 * (2 if k >= 16 else 1), cz - .28 + .10 * (k // 8 % 3) + r.normal(0, .004), i * 7 // 3, yaw=r.uniform(0, 6)) if not (e and k % 8 > 6) else None
for i in range(7 if not LO else 0): tin(H, x - .78 + .10 * i + r.normal(0, .01), 0 if i > 4 else .94, z - .62 if i > 4 else z - .42 + .09 * (i % 2), i, yaw=i) if i > 4 else None
# loose: ballast stones, sacks, oilskins on nails, coils, a mug
for i, (px, pz) in enumerate(((97.0, 172.9), (97.6, 173.2), (97.2, 172.3), (106.7, 168.7), (107.3, 168.75))): H.box((px, .17, pz), (.62, .34, .44), 'cloth', ('#7d7058', '#8a7c62', '#6e6450')[i % 3], .15 if not LO else 0, (0, i * .7, .04), seg=3)
for i, px in enumerate((102.6, 103.1, 106.4)):
    G = [[(px + (u_ - .5) * (.30 + .22 * v), 1.66 - 1.05 * v, b0 + .15 + .05 * math.sin(u_ * 9 + i) * v + .05) for u_ in np.linspace(0, 1, 12 if not LO else 4)] for v in np.linspace(0, 1, 8 if not LO else 3)]; grd(H, G, 'cloth', (0, 0, 1), ('#b08a2c', '#3d4a3a', '#8f6a2a')[i], lambda p: (p[0], p[1])); H.cyl((px, 1.68, b0 + .1), (px, 1.70, b0 + .2), .01, 5, 'steel', GAL)
coil(H, 100.2, 0, 168.75, .3, 6, .024, 20); coil(H, 107.9, 0, 173.2, .24, 4, .02, 21); LO or H.lathe([(.034, 0), (.038, .01), (.040, .085), (.036, .085), (.033, .012), (0, .012)], 14, 'coat', '#5a7484', (103.1, 0, 172.5)); shade(H, None, 18 if not LO else 8, 1.4, .30); out('sboat', [M, H])
