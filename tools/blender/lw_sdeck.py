# The back of the big machine: deck (zero = middle of the deck's top; x -11..11, z -16..16, front rail at -z), nest, wheel12, post12. The plating draws itself from where it is (lwDeck in art_sea.js). Models lw_sdeck.
from lw_skit import *
r = np.random.default_rng(29); K_ = lambda a, b: a if not LO else b; M = Mesh('deck'); HX, HZ = 11, 16; HS = [(0, 2, 2.2, 3.0, 1.7), (-8.4, -6.4, 1.1, 1.6, 1.3), (8, 5, 1.2, 1.4, 1.2)]
warp = lambda x, z: .022 * (float(fb(x * .45 + 7, z * .45 + 3, 3)) - .62) - .012 * (abs(math.sin(math.pi * x / 2)) < .02)
X, Z = np.linspace(-HX, HX, K_(45, 12)), np.linspace(-HZ, HZ, K_(65, 17)); grd(M, [[(x, min(.012, warp(x, z)), z) for x in X] for z in Z], 'sdeck', (0, 1, 0), '#ffffff', None, 80)
for s in (-1, 1):  # rim: plate box with a rolled top, stays inside, skirt outside
    for a, b in (((s * HX - .2, -.6, -HZ - .2), (s * HX + .2, 1.02, HZ + .2)), ((-HX, -.6, s * HZ - .2), (HX, 1.02, s * HZ + .2))): M.b2(a, b, 'sdeck', '#ffffff', K_(.03, 0))
    M.tube([(s * HX, 1.03, -HZ), (s * HX, 1.03, HZ)], .10, K_(8, 4), 'sdeck', '#ffffff'); M.tube([(-HX, 1.03, s * HZ), (HX, 1.03, s * HZ)], .10, K_(8, 4), 'sdeck', '#ffffff')
    for t in np.arange(-HZ + 1, HZ, K_(2, 8)): M.add([(s * (HX - .2), 0, t - .03), (s * (HX - .55), 0, t - .03), (s * (HX - .2), .75, t - .03), (s * (HX - .2), 0, t + .03), (s * (HX - .55), 0, t + .03), (s * (HX - .2), .75, t + .03)], [[0, 1, 2], [2, 1, 0], [3, 5, 4], [4, 5, 3], [1, 4, 5, 2], [2, 5, 4, 1]], 'sdeck', '#ffffff', ang=20)
    for t in np.arange(-HX + 1, HX, K_(2, 8)): abs(t) > 1.2 and M.add([(t - .03, 0, s * (HZ - .2)), (t - .03, 0, s * (HZ - .55)), (t - .03, .75, s * (HZ - .2)), (t + .03, 0, s * (HZ - .2)), (t + .03, 0, s * (HZ - .55)), (t + .03, .75, s * (HZ - .2))], [[0, 1, 2], [2, 1, 0], [3, 5, 4], [4, 5, 3], [1, 4, 5, 2], [2, 5, 4, 1]], 'sdeck', '#ffffff', ang=20)
    # a rail of old cable on bent posts
    P = [(s * HX, z_) for z_ in np.linspace(-HZ + .2, HZ - .2, K_(9, 4))]; T = [np.array((x, 1.0, z_)) for x, z_ in P]; q = [t + (r.normal(0, .05), .62 + r.normal(0, .04), r.normal(0, .08)) for t in T]; [M.strut(a, b, .05, .05, 'srust', '#7a6a5c') for a, b in zip(T, q)]; [M.hang(a, b, .10 + .08 * r.random(), .014, K_(9, 3), mat='steel', tint='#6b625a') for a, b in zip(q, q[1:])]
    if s > 0: T = [np.array((x, 1.0, HZ)) for x in np.linspace(-HX + .2, HX - .2, K_(7, 4))]; q = [t + (r.normal(0, .08), .62 + r.normal(0, .04), r.normal(0, .05)) for t in T]; [M.strut(a, b, .05, .05, 'srust', '#7a6a5c') for a, b in zip(T, q)]; [M.hang(a, b, .10 + .08 * r.random(), .014, K_(9, 3), mat='steel', tint='#6b625a') for a, b in zip(q, q[1:])]
for x, z, a, b, h in HS:  # housings: louvres, a lid with bolts, a lamp that has not burned for years
    M.b2((x - a, -.05, z - b), (x + a, h, z + b), 'sdeck', '#ffffff', K_(.05, 0)); M.b2((x - a - .06, h - .02, z - b - .06), (x + a + .06, h + .06, z + b + .06), 'sdeck', '#ffffff', K_(.02, 0)); M.b2((x - a - .10, -.02, z - b - .10), (x + a + .10, .07, z + b + .10), 'sdeck', '#ffffff', K_(.02, 0))
    for s in (-1, 1):
        w = b * .72; xx = x + s * a; M.b2((min(xx, xx + s * .03), .28, z - w), (max(xx, xx + s * .03), h - .22, z + w), 'coat', '#14181a', 0); n = K_(int((h - .5) / .10), 3)
        for i in range(n): y = .32 + i * (h - .56) / n; M.strut((xx + s * .045, y + .03, z - w), (xx + s * .045, y + .03, z + w), .012, (h - .56) / n * .95, 'srust', '#7f8884', up=(s * .9, .6, 0))
        for zz in (z - w, z + w): M.b2((min(xx, xx + s * .07), .22, zz - .05), (max(xx, xx + s * .07), h - .16, zz + .05), 'srust', '#7f8884', K_(.01, 0))
    if not LO:
        for zz in np.arange(z - b + .2, z + b, .36): [M.cyl((x + s * (a - .06), h + .055, zz), (x + s * (a - .06), h + .085, zz), .026, 6, 'srust', '#7a6a5c') for s in (-1, 1)]
        M.lathe([(.30, 0), (.34, .02), (.34, .06), (.10, .10), (0, .10)], 20, 'srust', '#7f8884', (x + a * .3, h + .05, z - b * .4)); M.b2((x - a * .5 - .2, h + .06, z + b * .2), (x - a * .5 + .2, h + .16, z + b * .2 + .55), 'srust', '#7f8884', .02)
# pipes from house to house, scuppers in the rim, the lid over the way down, rungs, a mast that broke
pipe = lambda P, R_: M.tube(fillet([np.array(v, float) for v in P], .18, K_(4, 1)), R_, K_(9, 5), 'srust', '#76726a'); pipe(((-2.1, .16, 1.0), (-5.6, .16, 1.0), (-5.6, .16, -5.6), (-7.4, .16, -5.6)), .09); pipe(((2.1, .20, 3.4), (4.6, .20, 3.4), (4.6, .20, 5.2), (6.9, .20, 5.2)), .11); LO or pipe(((-2.1, .13, 1.35), (-4.2, .13, 1.35), (-4.2, .13, 10.9), (-10.7, .13, 10.9)), .05)
if not LO: [M.b2((x - .14, 0, z - .05), (x + .14, .30, z + .05), 'srust', '#7a6a5c', .01) for x, z in ((-3.4, 1.0), (-4.8, 1.0), (3.4, 3.4))]; [M.b2((-5.74, 0, z - .05), (-5.46, .28, z + .05), 'srust', '#7a6a5c', .01) for z in (-1, -3.6)]
for s in (-1, 1):
    for z in np.arange(-13, 14, K_(5.2, 13)): M.b2((s * 10.42 - .20, -.01, z - .34), (s * 10.42 + .20, .012, z + .34), 'coat', '#0e1113', 0); [M.b2((s * 10.42 - .20, .006, z - .33 + i * .094), (s * 10.42 + .20, .026, z - .33 + i * .094 + .03), 'srust', '#76726a', 0) for i in range(K_(8, 0))]
hx, hz = 0, 13.6; M.lathe([(.62, 0), (.66, .10), (.66, .16), (.60, .20), (.20, .25), (0, .25)], K_(28, 10), 'srust', '#7f8884', (hx, 0, hz)); M.lathe([(.80, 0), (.80, .05), (.70, .06)], K_(28, 10), 'sdeck', '#ffffff', (hx, 0, hz)); M.tube([(hx + .26 * math.cos(a), .33, hz + .26 * math.sin(a)) for a in np.linspace(0, 6.283, K_(20, 7))], .020, K_(7, 4), 'smetal', '#8a5a48'); M.cyl((hx, .2, hz), (hx, .34, hz), .035, 8, 'smetal', '#8a5a48'); [M.strut((hx + .26 * math.cos(a), .33, hz + .26 * math.sin(a)), (hx, .33, hz), .022, .022, 'smetal', '#8a5a48') for a in (0, 2.09, 4.19)]
M.cyl((7.4, 0, -11.2), (7.4, .9, -11.2), .09, K_(12, 5), 'srust', '#76726a'); M.cyl((7.4, .16, -10.9), (6.2, .20, -4.4), .07, K_(12, 5), 'srust', '#76726a'); LO or M.hang((7.4, .9, -11.2), (10.8, 1.0, -13), .3, .012, 10, mat='steel', tint='#6b625a')
for i in range(K_(70, 8)):  # what the wind brought: bits of shell, weed, a float, bones as thin as straws
    x, z = r.uniform(-10.3, 10.3), r.uniform(-15.3, 15.3)
    if any(abs(x - a) < c + .4 and abs(z - b) < d + .4 for a, b, c, d, _ in HS) or math.hypot(x, z + 14) < 2.4: continue
    if i % 4: s = r.uniform(.012, .04); M.box((x, s * .4, z), (s * 2, s, s * 1.5), 'coat', ('#b9b6a8', '#8e8b7e', '#4a4c46')[i % 3], 0, (r.normal(0, .3), r.uniform(0, 3), 0))
    else: cd_(M, (x, .024, z), r.uniform(.7, 1.5), f'weed{i % 4}', (-P2, r.uniform(0, 6.28), 0))
# what carries the deck: eight metres of works between it and the body, flared at the top, drawn in at the waist, plated and ribbed, with ducts down its sides
PR = [(-.55, 10.95, 15.95), (-1.5, 10.3, 15.2), (-2.7, 8.3, 12.9), (-6.4, 7.8, 12.2), (-9.9, 9.0, 13.2)]
for s in (-1, 1):
    U = np.linspace(-1, 1, K_(17, 5)); grd(M, [[(s * a, y, u * b) for u in U] for y, a, b in PR], 'sdeck', (s, 0, 0), '#ffffff', None, 25); grd(M, [[(u * a, y, s * b) for u in U] for y, a, b in PR], 'sdeck', (0, 0, s), '#ffffff', None, 25)
    for u in np.linspace(-1, 1, K_(13, 5)): Q = [np.array((s * (a + .12), y, u * b)) for y, a, b in PR]; [M.strut(p, q, .20, .34, 'sdeck', '#ffffff', 0) for p, q in zip(Q, Q[1:])]
    for u in np.linspace(-1, 1, K_(9, 4)): Q = [np.array((u * a, y, s * (b + .12))) for y, a, b in PR]; [M.strut(p, q, .20, .34, 'sdeck', '#ffffff', 0) for p, q in zip(Q, Q[1:])]
    for z0, z1, y in ((-11, 3, -3.6), (-4, 11.5, -5.2), (-11.5, 11, -8.0)): pipe(((s * 8.0, y, z0), (s * 8.75, y, z0), (s * 8.75, y, z1), (s * 8.0, y, z1)), .22)
    if not LO: [(M.b2((min(s * 7.9, s * 8.5), -6.2, z - .7), (max(s * 7.9, s * 8.5), -4.6, z + .7), 'srust', '#7f8884', .04), [M.b2((min(s * 8.5, s * 8.54), -6.0 + i * .2, z - .55), (max(s * 8.5, s * 8.54), -5.9 + i * .2, z + .55), 'coat', '#14181a', 0) for i in range(7)]) for z in (-7.2, 1.4, 8.2)]
LO or (M.lathe([(0, -.16), (.11, -.12), (.16, 0), (.11, .12), (0, .16)], 16, 'coat', '#b0562c', (-9.4, .15, 12.3)), coil(M, 9.2, 0, 12.6, .36, 4, .026, 5, '#6d675c')); shade(M, None, K_(20, 8), 1.6, .32)
# ---- a dent with a nest in it
N = Mesh('nest'); n = K_(26, 9); A = np.arange(n + 1) * 6.2832 / n; pr = [(.70, .004), (.64, .035), (.56, .085), (.46, .125), (.38, .115), (.28, .055), (.14, .030), (.0, .026)]
grd(N, [[(R_ * (1 + .07 * math.sin(a * 3 + 1) + .05 * math.sin(a * 7)) * math.cos(a), y + (.020 * float(fb(a * 3, R_ * 9, 3)) if .02 < R_ < .66 else 0), R_ * (1 + .07 * math.sin(a * 3 + 1) + .05 * math.sin(a * 7)) * math.sin(a)) for a in A] for R_, y in pr], 'cloth', (0, 1, 0), '#7e705a', lambda p: (p[0], p[2]), 80)
for i in range(K_(5, 2)): cd_(N, (.02 * i, .055 + .024 * i, -.01 * i), 1.42 - .06 * i, 'straw', (-P2 + .05 * (i % 3 - 1), i * 1.3, 0))
for i in range(K_(150, 10)): a = r.uniform(0, 6.283); q = r.uniform(.36, .66); p = np.array((q * math.cos(a), .05 + .09 * math.exp(-((q - .46) / .1) ** 2) + r.uniform(0, .02), q * math.sin(a))); b = a + P2 + r.normal(0, .5); l = r.uniform(.08, .24); d = np.array((math.cos(b), r.normal(0, .14), math.sin(b))) * l / 2; N.strut(p - d, p + d, .0045, .0045, 'coat', ('#b9a06a', '#93805a', '#cbb98a', '#6e5f42', '#8a5240')[int(r.integers(5))])
for i in range(K_(12, 2)): a = r.uniform(0, 6.283); q = r.uniform(.1, .42); N.box((q * math.cos(a), .06 + .10 * q, q * math.sin(a)), (.13, .035, .10), 'cloth', ('#c9c4b4', '#a3604c', '#6b7a86', '#b8b2a0')[i % 4], K_(.014, 0), (r.normal(0, .25), a, r.normal(0, .25)))
LO or [N.strut((.5 * math.cos(a), .13, .5 * math.sin(a)), (.62 * math.cos(a + .2), .16, .62 * math.sin(a + .2)), .018, .002, 'coat', '#dfe3e2') for a in (.4, 2.1, 3.0, 5.2)]; shade(N, None, K_(30, 8), .3, .38)
# ---- the hand wheel and the stand it turns on, a grating to look down through
W = Mesh('wheel12'); W.lathe([(.42 + .030 * math.cos(a), .030 * math.sin(a)) for a in np.linspace(-math.pi, math.pi, K_(13, 7))], K_(48, 16), 'smetal', '#8f3b2a', rot=(P2, 0, 0), ang=60, capb=False, capt=False)
for i in range(5): a = i * 1.2566 + .3; W.strut((.05 * math.cos(a), .05 * math.sin(a), 0), (.40 * math.cos(a), .40 * math.sin(a), 0), .040, .024, 'smetal', '#7c3527', K_(.008, 0)); 
if not LO: [W.lathe([(.032, -.0), (.040, .02), (.040, .05), (.032, .07)], 10, 'smetal', '#7c3527', (.42 * math.cos(a), .42 * math.sin(a), 0), (0, 0, a - P2)) for a in np.arange(10) * .6283]
W.lathe([(.09, -.05), (.10, -.03), (.10, .04), (.06, .07), (.03, .08), (0, .08)], K_(20, 8), 'smetal', '#6d6a64', rot=(P2, 0, 0)); W.cyl((.30, .29, .02), (.30, .29, .15), .020, K_(12, 5), 'smetal', '#b0a690'); shade(W, None, K_(24, 8), .3, .5)
P = Mesh('post12'); P.lathe([(.20, 0), (.20, .03), (.09, .06), (.07, .16), (.065, .80), (.10, .92), (.10, .98)], K_(18, 7), 'srust', '#8a8f8a'); P.b2((-.12, .96, -.14), (.12, 1.26, .06), 'srust', '#8a8f8a', K_(.02, 0)); P.cyl((0, 1.12, .0), (0, 1.12, .10), .045, K_(12, 6), 'smetal', '#8a9294'); LO or [P.cyl((.15 * math.cos(a), .02, .15 * math.sin(a)), (.15 * math.cos(a), .055, .15 * math.sin(a)), .018, 6, 'smetal', '#8a9294') for a in np.arange(6) * 1.047]
LO or (P.b2((-.10, 1.262, -.12), (.10, 1.268, .04), 'smetal', '#b08d4a', 0), P.lathe([(.055, 0), (.055, .016), (.045, .018)], 18, 'smetal', '#b08d4a', (0, 1.268, -.04)))
P.b2((-.80, .004, -1.50), (.80, .010, -.30), 'coat', '#07090a', 0)
for a, b in (((-.86, 0, -1.56), (-.80, .045, -.24)), ((.80, 0, -1.56), (.86, .045, -.24)), ((-.86, 0, -1.56), (.86, .045, -1.50)), ((-.86, 0, -.30), (.86, .045, -.24))): P.b2(a, b, 'srust', '#8a8f8a', K_(.006, 0))
[P.b2((x - .004, .010, -1.5), (x + .004, .040, -.3), 'smetal', '#7e8688', 0) for x in np.linspace(-.76, .76, K_(39, 11))]; [P.b2((-.8, .028, z - .004), (.8, .038, z + .004), 'smetal', '#7e8688', 0) for z in np.linspace(-1.4, -.4, K_(11, 3))]; shade(P, None, K_(20, 8), .5, .45); out('sdeck', [M, N, W, P])
