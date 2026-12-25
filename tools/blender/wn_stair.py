# Sixty-two steps, dug by hand up through eleven years of packed snow and what came down with it: from a bricked-off passage of the station to the door of a laundry. Run as said in wn_okit.py
from wn_okit import *
A, F = Mesh('s_walls'), Mesh('s_steps'); r = np.random.default_rng(62); Z1, Z0, N_ = -52.2, -76.6, 62; run, rise = (Z1 - Z0) / N_, 12 / N_; hy = lambda z: float(np.clip((Z1 - z) / (Z1 - Z0), 0, 1)) * 12  # height of the flight
LG, TILE_, OLD = '#c9c2b2', '#cfcabc', '#8f887a'; XA, XB = 45.02, 49.98
# the lower room: tiled passage, half its ceiling propped
shell_(A, 'e', 50.0, -52.2, -44.98, 0., 4.4, (), 'tile', .1, True, TILE_) if 0 else sheet(A, (50.0, 0, -52.25), (0, 0, 7.25), (0, 4.4, 0), 'tile', TILE_, .9)
sheet(A, (50, 0, -45.), (-5.1, 0, 0), (0, 4.4, 0), 'tile', TILE_, .9); fl(F, 44.9, 50, -52.2, -45, 0., 'fquarry', '#d8d0c4', .8); ceil(A, 44.9, 50, -52.3, -45, 4.4, 'plaster', '#a09a8c', 1.)
for a in (44.98,): sheet(A, (a, 0, -44.99), (0, 0, 0.), (0, 1, 0), 'tile', TILE_, 9) if 0 else None
# packed snow, cut with spades: walls and vault of one skin, strata in it, cuts of the blade
def skin(z, u):  # u 0..1 from the foot of the west wall over the crown to the foot of the east wall
    y0 = hy(z); w0 = 2.46; top = 3.02; s = u * 3
    if s < 1: x, y = XA, y0 - .25 + (top - .55 + .25) * s
    elif s < 2: a = (s - 1) * math.pi; x, y = 47.5 - w0 * math.cos(a), y0 + top - .55 + .52 * math.sin(a) ** .7
    else: x, y = XB, y0 - .25 + (top - .55 + .25) * (3 - s)
    n = float(fb(z * .8 + u * 2, y * .9 + u * 9)); m = float(fb(z * 3.1, y * 2.6 + u * 7)); cut = .05 * abs(math.sin((y - y0 * .2) * 5.5 + z * 2.2)); d = .02 + .20 * n + .07 * m + cut * .6; foot = .22 * math.exp(-((y - y0 + .1) / .35) ** 2) if s < 1 or s > 2 else 0
    return (x + (d + foot if s < 1 else -(d + foot) if s > 2 else d * math.cos((s - 1) * math.pi)), y - (d * .8 if 1 <= s <= 2 else 0), z)
nz, nu = (118, 30) if not LO else (34, 12); ZS = np.linspace(-51.6, -76.9, nz); US = np.concatenate([np.linspace(0, .333, nu // 3 + 1)[:-1], np.linspace(.334, .666, nu // 3 + 1), np.linspace(.667, 1, nu // 3 + 1)[1:]])
G = [[skin(z, u) for u in US] for z in ZS]; grid(A, G, 'snow', '#dfe4ea', lambda p: np.array([47.5 - p[0], hy(p[2]) + 1.5 - p[1], 0]), ang=70)
# round its mouth: what is left of the wall that closed the passage
g0 = [skin(-51.6, u) for u in US if .30 <= u <= .70]; m_ = len(g0); grid(A, [[(45. + 5. * i / (m_ - 1), 4.42, -51.62) for i in range(m_)], [(q[0], (q[1] + 4.42) / 2, -51.62) for q in g0], [(q[0], q[1] - .05, -51.62) for q in g0]], 'brick', '#c0aca2', (0, 0, 1)); [A.b2((a, -.1, -52.7), (b, 4.42, -51.58), 'brick', '#c0aca2', .02) for a, b in ((44.62, 45.12), (49.88, 50.3))]
# strata: dark lines of soot and rubble standing in the wall
for k in range(150 if not LO else 34):
    z = r.uniform(-76, -52.4); s = r.choice([-1, 1]); y = hy(z) + (r.uniform(.05, .9) if r.random() < .6 else r.uniform(.9, 2.3)); x = (XB - .10) if s > 0 else (XA + .10); q = r.uniform(.10, .34); m, t = [('brick', '#b89a8e'), ('stone', '#a49b8b'), ('stone', '#8b8375')][int(r.integers(3))]; A.box((x - s * r.uniform(-.03, .06), y, z), (q * .7, q * r.uniform(.4, .7), q), m, t, .02, rot=(r.uniform(-.5, .5), r.uniform(0, 3), r.uniform(-.5, .5)))
for k in range(16 if not LO else 7):  # beams, pipes and laths that came down with it
    z = r.uniform(-75, -53.5); s = 1 if k % 2 else -1; y = hy(z) + r.uniform(.4, 2.2); x = 47.5 + s * 2.52; a = np.array([x, y, z]); b = a + (-s * r.uniform(.25, .55), r.uniform(-.5, .45), r.uniform(-.7, .7)); (A.strut(a, b, .09, .14, 'wood', '#6b5644', .01) if k % 3 else A.cyl(a, b, .03, 8, 'metal', '#6a5444'))
# frame of props every few metres: posts, a cap over them, wedges
for i, z in enumerate((-53.6, -57., -61., -65., -69., -73., -76.4)):
    y = hy(z); t = ('#7a6450', '#8a745c', '#6e5a48')[i % 3]
    for s in (-1, 1): x = 47.5 + s * 2.16; A.b2((x - .09, y - .4, z - .10), (x + .09, y + 2.62, z + .10), 'wood', t, .012); ledge(A, (x - .12, y - .02 + .16, z + .1), (x + .12, y - .02 + .16, z + .1), (0, 0, 1), 0, .22, .18, i, .1) if not LO else 0; LO or A.strut((x, y + 2.15, z), (x - s * .55, y + 2.62, z), .07, .09, 'wood', t)
    A.b2((47.5 - 2.4, y + 2.62, z - .11), (47.5 + 2.4, y + 2.84, z + .11), 'wood', t, .012); [A.b2((47.5 + s * (.6 + .5 * k), y + 2.84, z - .5), (47.5 + s * (.78 + .5 * k), y + 2.88, z + .9), 'wood', '#94806a', .004) for s in (-1, 1) for k in (range(3) if not LO else (1,))]; icicles(A, (45.4, y + 2.62, z + .1), (49.6, y + 2.62, z + .1), 9, .32, i)
# steps: granite where the old flight still is, planks and packed snow where it is not
for k in range(N_):
    z = Z1 - run * k; y = rise * (k + 1); kind = (k * 7 + k // 5) % 9; parts = 3 if not LO else 1
    for j in range(parts):
        a, b = XA + .05 + (4.9) * j / parts, XA + .05 + 4.9 * (j + 1) / parts; w = r.uniform(-.004, .004); F.b2((a + .003, y - rise - .16, z - run - .06), (b - .003, y + w, z + .012), 'fstone', ('#b7afa0', '#a69e8f', '#c0b8a8')[(j + k) % 3], .012)
    if kind in (2, 5, 8): F.b2((XA + .7 + .3 * (k % 3), y - .002, z - run + .04), (XB - .5 - .4 * (k % 2), y + .016, z - .03), 'wood', '#8a745c', .004) if not LO else 0
    if not LO or k % 2 == 0:  # trodden snow, more of it to the sides
        for s in (-1, 1): w = .75 + .6 * float(fb(k * .4, s * 3.)); a, b = (XA, XA + w) if s < 0 else (XB - w, XB); ledge(A, (a, y - .004, z - run + .02), (b, y - .004, z - run + .02), (0, 0, 1), 0, run - .05, .11 + .05 * r.random(), k * 2 + s, .3)
        k % 3 == 0 and not LO and cd(A, (47.4 + r.uniform(-.8, .8), y + .005, z - run / 2), run * 1.6, 'snowp', (-P2, 0, r.uniform(0, 6)), run * .95)
# the rope: hemp through iron rings, both hands' height, sagging between the props
RZ = [-51.2, -53.6, -57., -61., -65., -69., -73., -76.4, -78.6]
for s in (1,):
    P = []
    for a, b in zip(RZ[:-1], RZ[1:]):
        for t in np.linspace(0, 1, 9 if not LO else 4)[:-1]: z = a + (b - a) * t; P.append((47.5 + s * 2.02, hy(z) + .98 - .16 * math.sin(t * math.pi), z))
    P.append((47.5 + 2.02, 12.98, RZ[-1])); A.tube(P, .019, 7, 'fabric', '#a08c68'); LO or A.tube([np.array(p) + (.012 * math.cos(i * 2.1), .012 * math.sin(i * 2.1), 0) for i, p in enumerate(P)], .013, 5, 'fabric', '#8a7654')
    for z in RZ: A.tube([(47.5 + 2.02 + .035 * np.cos(a), hy(z) + .99 + .035 * np.sin(a), z) for a in np.linspace(0, 6.283, 9 if not LO else 5)], .008, 5, 'metal', '#5a5650'); A.strut((47.5 + 2.06, hy(z) + .99, z), (47.5 + 2.16, hy(z) + .99, z), .016, .016, 'metal', '#5a5650')
# lamps: a bulb in a cage on the wall, the cable that feeds them
LM = [lights()[k]['p'] for k in ('stLow', 'st58', 'st66', 'st74')]
for i, p in enumerate(LM):
    x, y, z = p; w = 49.95; A.b2((w - .14, y - .12, z - .10), (w + .02, y + .12, z + .10), 'wood', '#6b5644', .01); A.lathe([(.055, 0), (.05, .05), (.03, .07)], 10, 'coat', '#2b2d2c', (w - .14, y, z), (0, 0, P2)); lampof(A, 'fail' if i == 2 else 'one', lambda q: q.lathe([(.002, .15), (.035, .13), (.045, .09), (.025, .04), (.02, .0)][::-1], 10, 'coat', '#ffffff', (w - .19, y, z), (0, 0, P2)), '#ffdcae'); LO or [A.tube([(w - .20, y + .055 * np.cos(a), z + .055 * np.sin(a)), (w - .30, y + .062 * np.cos(a), z + .062 * np.sin(a)), (w - .37, y + .02 * np.cos(a), z + .02 * np.sin(a))], .004, 4, 'coat', '#2b2d2c') for a in np.arange(5) * 1.2566]
C_ = [(49.86, 3.35, -45.2), LM[0]]; [C_.append(((49.82, hy(z) + 2.42 + .05 * math.sin(z * 3), z))) for z in np.arange(-52, -78, -1.3 if not LO else -3)]; cable(A, [(a, b + (.14 if i == 1 else 0), c) for i, (a, b, c) in enumerate(C_)], .013)
# landing before the door
sheet(A, (XB + .02, 12, -80), (0, 0, 3.5), (0, 3.1, 0), 'brick', '#c0aca2', .8); sheet(A, (XA - .02, 12, -76.5), (0, 0, -3.5), (0, 3.1, 0), 'brick', '#c0aca2', .8); ceil(A, 45, 50, -80, -76.4, 15.08, 'plaster', '#8f887a', 1.); fl(F, 45, 50, -80, -76.6, 12., 'fstone', '#a79f90', .8); wall(A, 'n', -79.8, 45, 50, 15.1, [(46.7, 48.3, 12., 14.2)], 'brick', '#c0aca2', 12., .1, .8, reveal=False); dframe(A, 'n', -79.8, 46.7, 48.3, 12., 2.2, .10, .04, '#5d6a5c')
sheet(A, (45, 14.6, -76.75), (5, 0, 0), (0, .5, 0), 'brick', '#c0aca2', 1.); cd(A, (47.5, 14.52, -79.75), .95, 'd0'); heap(A, 45.5, -78.9, .9, .5, 3, 12., 'snow'); heap(A, 49.6, -77.4, .8, .4, 5, 12., 'snow'); scan(A, 'rusted_spade_01', (45.35, 12.0, -78.2), (-.22, P2, 0), 1., 700, mid=True); scan(A, 'wooden_bucket_02', (49.45, 12., -79.3), (0, .4, 0), 1., 900, mid=True); scan(A, 'vintage_oil_lamp', (45.5, 12., -79.45), (0, .4, 0), 1., 900, mid=True)
# foot of it: a mound that slid out, a spade, planks, a barrow of rubble, words
for s, x in ((-1, 45.3), (1, 49.6)): heap(A, x, -52.0, 1.15, .75, 7 + s, 0., 'snow'); [A.box((x - s * r.uniform(0, .8), .06, -51.6 + r.uniform(-.3, .9)), (.2, .11, .13), 'brick', '#b89a8e', .01, (r.uniform(-.2, .2), r.uniform(0, 3), .1)) for _ in range(9 if not LO else 4)]
[A.b2((49.72, .02 + .05 * k, -50.6), (49.95, .06 + .05 * k, -47.6 + .1 * k), 'wood', '#94806a', .004) for k in range(5)]; scan(A, 'rusted_spade_01', (45.7, 0, -51.2), (-.25, 2.2, 0), 1., 700, mid=True); scan(A, 'wooden_crate_02', (49.4, 0, -46.0), (0, .3, 0), 1., 700, mid=True); cd(A, (47.4, 1.75, -45.03), .75, 'nine', (0, np.pi, 0)); cd(A, (48.6, 1.6, -45.03), 1.6, 'damp', (0, np.pi, 0)); LO or [down(A, 46 + 1.1 * k, -49 + .7 * (k % 3), 1.5, ('snowp', 'dustp', 'puddle')[k % 3], .004 + .0005 * k, yaw=k) for k in range(4)]
A.bake(20 if not LO else 8, 1.3, None, .30); aofloor(F, [A]); out('stair', [A, F], cell=0)
