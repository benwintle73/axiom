# The eight commuter cars on the bridge, one mesh in world positions (moving.js slides it). Walls, panes, doors and seats stand exactly where layout.js has their boxes. Run as said in tk_kit.py
from tk_kit import *
E = Mesh('eight'); T = LAY['TRAIN8']; X, HX, FY, L_ = T['x'], T['hx'], T['floor'], 12.5; r = np.random.default_rng(8); STL, IN_, GRN, DRK = '#c9cdcd', '#dcd9cc', '#7fae2c', '#2b2f33'; TOPW = FY + 2.4
YC = FY + 2.4
def skin(s, z0, z1, y0, y1, outer=STL, beads=True):  # side panel: steel outside, cream inside
    x = X + s * HX; E.b2((x + s * .045 - .012, y0, z0), (x + s * .045 + .012, y1, z1), 'metal', outer, 0); E.b2((x - s * .05 - .01, y0, z0), (x - s * .05 + .01, y1, z1), 'coat', IN_, 0)
    for a, b in ((y0, y0 + .012), (y1 - .012, y1)): E.b2((x - .05, a, z0), (x + .05, b, z1), 'coat', '#8c9092', 0)
    if beads and not LO:
        for y in np.arange(y0 + .12, y1 - .05, .115 if y1 - y0 > .6 else .16): E.b2((x + s * .056 - .004, y, z0 + .01), (x + s * .056 + .004, y + .022, z1 - .01), 'metal', outer, .003)
def leaf(s, z0, z1, off=0.):  # half a sliding door with its window
    x = X + s * (HX - .005 + off); w0, w1 = z0 + .11, z1 - .11; ya, yb = FY + .95, FY + 1.86; o = 'metal'
    for a, b, c, d in ((z0, w0, FY, FY + 1.98), (w1, z1, FY, FY + 1.98), (w0, w1, FY, ya), (w0, w1, yb, FY + 1.98)): E.b2((x - .018, c, a), (x + .018, d, b), o, STL, 0); 
    E.b2((x + s * .019 - .002, FY + .05, z0 + .012), (x + s * .019 + .002, ya - .06, z1 - .012), 'coat', GRN, 0); E.b2((x + s * .019 - .002, yb + .03, z0 + .012), (x + s * .019 + .002, FY + 1.95, z1 - .012), 'coat', GRN, 0); E.b2((x - .003, ya, w0), (x + .003, yb, w1), 'tk_glass', '#ffffff', 0)
    [E.b2((x - .024, c, a), (x + .024, d, b), 'dark', DRK, 0) for a, b, c, d in ((w0 - .02, w0, ya - .02, yb + .02), (w1, w1 + .02, ya - .02, yb + .02), (w0, w1, ya - .02, ya), (w0, w1, yb, yb + .02))]; z = z1 - .012 if off is not None else 0; E.b2((x - .022, FY, z), (x + .022, FY + 1.98, z + .012), 'dark', DRK, 0)
def bogie(z):
    for q in (-.95, .95):
        E.cyl((X - .60, 8.60, z + q), (X + .60, 8.60, z + q), .065, 8, 'iron', '#4a4744'); [E.lathe([(.44, 0), (.44, .025), (.41, .04), (.41, .10), (.30, .115), (.12, .10), (.12, .16)], 24 if not LO else 12, 'iron', '#6a5448', (X + s * .54, 8.625, z + q), (0, 0, -s * P2)) for s in (-1, 1)]
    for s in (-1, 1): E.b2((X + s * .86 - .07, 8.52, z - 1.35), (X + s * .86 + .07, 8.74, z + 1.35), 'iron', '#4b4e4c', .03); E.b2((X + s * .86 - .10, 8.30, z - .3), (X + s * .86 + .10, 8.60, z + .3), 'iron', '#3f4240', .03); [E.lathe([(.11, 0), (.11, .30)], 10, 'dark', '#1b1c1d', (X + s * .86, 8.70, z + q)) for q in (-.2, .2)]; [E.b2((X + s * .86 - .12, 8.48, z + q - .15), (X + s * .86 + .12, 8.74, z + q + .15), 'iron', '#55524c', .03) for q in (-.95, .95)]
    E.b2((X - .8, 8.52, z - .2), (X + .8, 8.72, z + .2), 'iron', '#3f4240', .02)
for i in range(8):
    a = T['z1'] - i * T['len']; b = a - L_; m = (a + b) / 2; reg = 'west' if i > 3 else 'dead'; D = [(b + d - .65, b + d + .65) for d in (2.3, 6.25, 10.2)]
    # floor, sill, gear below
    E.b2((X - HX, FY - .10, b), (X + HX, FY - .012, a), 'coat', '#5c6062', 0); fl(E, X - HX + .05, X + HX - .05, b, a, FY, 'lino', '#8f938c', 3.); [E.b2((X - HX, FY - .24, z - .05), (X + HX, FY - .10, z + .05), 'iron', '#3f4240', 0) for z in np.arange(b + .3, a, 1.5)]
    for s in (-1, 1): E.b2((X + s * (HX + .045) - .03, FY - .26, b), (X + s * (HX + .045) + .03, FY + .004, a), 'metal', '#a2a6a6', .008)
    for z in (b + 2.3, a - 2.3): bogie(z)
    q = b + 4.5
    while q < a - 4.7: w = r.uniform(.5, 1.0); h = r.uniform(.32, .5); s = r.choice([-1, 1]); E.b2((X + s * .2 - .75, FY - .26 - h, q), (X + s * .2 + .75, FY - .26, q + w), 'iron', ('#5a5e5c', '#6a6d69', '#4a4e4e')[int(r.integers(3))], .02); q += w + r.uniform(.08, .25)
    [E.tube([(X + s * 1.18, FY - .32, b + .2), (X + s * 1.18, FY - .32, a - .2)], .03, 6, 'iron', '#3a3c3b') for s in (-1, 1)]
    # sides
    for s in (1, -1):
        opened = [1] if s > 0 else []; e = b
        for k, (p, n) in enumerate(D + [(a, a)]):
            if p > e:
                skin(s, e, p, FY, FY + .95); skin(s, e, p, FY + 1.9, YC, beads=False); x = X + s * HX
                for z0, z1 in ([(e, p)] if p - e < 1.9 else [(e, (e + p) / 2 - .05), ((e + p) / 2 + .05, p)]): z0 += .10; z1 -= .10; E.b2((x - .004, FY + .97, z0), (x + .004, FY + 1.88, z1), 'tk_glass', '#ffffff', 0); [E.b2((x - .05, c, u), (x + .05, d, v), 'dark', DRK, 0) for u, v, c, d in ((z0 - .03, z0, FY + .95, FY + 1.9), (z1, z1 + .03, FY + .95, FY + 1.9), (z0, z1, FY + .95, FY + .98), (z0, z1, FY + 1.87, FY + 1.9))]
                for z0, z1 in ((e, e + .07), (p - .07, p)) + ((((e + p) / 2 - .05, (e + p) / 2 + .05),) if p - e >= 1.9 else ()): E.b2((x - .055, FY + .95, z0), (x + .055, FY + 1.9, z1), 'metal', STL, 0)
            if k < 3:
                c = (p + n) / 2
                for z0, z1, t in ((p, c, -1), (c, n, 1)): leaf(s, z0 + (.62 * t if k in opened else 0), z1 + (.62 * t if k in opened else 0), -.03 if k in opened else 0)
                skin(s, p, n, FY + 1.98, YC, beads=False); [E.b2((X + s * HX - .06, FY, z - .02), (X + s * HX + .06, FY + 2., z + .02), 'metal', '#dfe2e0', .006) for z in (p, n)]; E.b2((X + s * (HX - .07), FY + 1.98, p - .05), (X + s * (HX - .16), FY + 2.24, n + .05), 'coat', IN_, .015); E.b2((X + s * HX - .05, FY - .004, p), (X + s * HX + .05, FY + .006, n), 'metal', '#c9a22c' if k in opened else '#9a9e9e', 0)
                # grips by the door
                [E.tube([(X + s * (HX - .10), FY + .4, z), (X + s * (HX - .16), FY + .5, z), (X + s * (HX - .16), FY + 1.8, z), (X + s * (HX - .10), FY + 1.9, z)], .014, 7, 'metal', '#dfe2e0') for z in (p - .10, n + .10)]
                if k in opened: card(E, 'w' if s > 0 else 'e', X + s * (HX + .06), p - .75 if s > 0 else n + .75, FY + 2.12, .5, 'joko', d=.004); card(E, 'e' if s > 0 else 'w', X + s * (HX - .16), c, FY + 2.11, .42, 'joko', d=.004)
            e = n
        cd(E, (X + s * (HX + .062), FY + 2.14, D[2 if s > 0 else 0][0] - 1.0 if s > 0 else D[0][1] + 1.), .62, 'kaiso', (0, s * P2, 0), reg=reg)
    # ends
    for z, f, end in ((a, 1, i == 0), (b, -1, i == 7)):
        for x0, x1 in ((X - HX, X - .5), (X + .5, X + HX)):
            w0, w1 = x0 + .16, x1 - .14
            if end:
                for u, v, c, d in ((x0, w0, FY, YC), (w1, x1, FY, YC), (w0, w1, FY, FY + 1.05), (w0, w1, FY + 1.85, YC)): E.b2((u, c, z - .05), (v, d, z + .05), 'metal', STL, .0)
                E.b2((w0, FY + 1.05, z - .004), (w1, FY + 1.85, z + .004), 'tk_glass', '#ffffff', 0); E.b2((x0, FY + .72, z + f * .05 - .004), (x1, FY + .92, z + f * .05 + .004), 'coat', GRN, 0)
                c = (x0 + x1) / 2; E.lathe([(.12, 0), (.12, .02), (.10, .03)], 16, 'metal', '#8f9394', (c, FY + .5, z + f * .05), (f * P2, 0, 0)); lit(E, 'dead', lambda q: q.lathe([(.095, .031), (.05, .036)], 14, 'coat', '#ffffff', (c, FY + .5, z + f * .05), (f * P2, 0, 0)), '#fff4d8')
            else: E.b2((x0, FY, z - .05), (x1, YC, z + .05), 'metal', '#b9bdbd', 0); E.b2((x0, FY, z - f * .056 - .006), (x1, YC, z - f * .056 + .006), 'coat', IN_, 0)
        E.b2((X - .5, FY + 2, z - .05), (X + .5, YC, z + .05), 'metal', STL, 0); [E.b2((X + s * .5 - .03, FY, z - .07), (X + s * .5 + .03, FY + 2.03, z + .07), 'metal', '#dfe2e0', .008) for s in (-1, 1)]
        if end:
            cd(E, (X, FY + 2.2, z + f * .056), .8, 'kaisoc', (0, 0 if f > 0 else np.pi, 0), reg='dead' if i == 0 else 'west'); [lit(E, 'dead' if i == 0 else 'west', lambda q: q.b2((X + s * 1.05 - .09, FY + 2.10, z + f * .05), (X + s * 1.05 + .09, FY + 2.18, z + f * .075), 'coat', '#ffffff', 0), '#ff3020') for s in (-1, 1)]
            E.b2((X - .3, FY - .62, z + f * .0), (X + .3, FY - .30, z + f * .42), 'iron', '#4a4744', .03); E.b2((X - 1.35, FY - .5, z - .03), (X + 1.35, FY - .1, z + .03), 'iron', '#4b5152', .02)
            for k in range(3): zz = z + f * (.2 + .3 * k); y = 8 + .8 - .28 * k; E.b2((X - .5, y - .04, zz - .15), (X + .5, y, zz + .15), 'tread', '#b8bcba', .006); [E.b2((X + s * .48 - .012, 8, zz - .02), (X + s * .48 + .012, y, zz + .02), 'metal', '#9a9e9c', 0) for s in (-1, 1)]
    if i < 7:
        E.b2((X - .55, FY - .06, b - .5), (X + .55, FY + .004, b), 'tread', '#a8acaa', 0)
        for s in (-1, 1):
            n = 7 if not LO else 1
            for k in range(n): z = b - .5 * (k + .5) / n; E.b2((X + s * .6 - .05 - .03 * (k % 2), FY, z - .25 / n), (X + s * .6 + .05 + .03 * (k % 2), FY + 2.2, z + .25 / n), 'rubber', '#ffffff', 0)
        E.b2((X - .66, FY + 2.16, b - .5), (X + .66, FY + 2.24, b), 'rubber', '#ffffff', 0)
    # roof: shallow vault with ribs, air units, a current collector on two of them; ceiling with tubes, racks, straps
    n = 9 if not LO else 4; G = [[(X + (HX + .05) * math.sin(t), YC + .02 + .33 * math.cos(t) ** .7 if abs(t) < P2 - .01 else YC, z) for t in np.linspace(-P2, P2, n + 1)] for z in (b, a)]; grid(E, G, 'iron', '#8d9294', (0, 1, 0), ang=60); [E.add([(X + (HX + .05) * math.sin(t), YC + (.02 + .33 * max(0, math.cos(t)) ** .7 if abs(t) < P2 - .01 else 0), z) for t in np.linspace(-P2, P2, n + 1)], [list(range(n + 1))[::q]], 'iron', '#8d9294') for z, q in ((a, -1), (b, 1))]
    if not LO: [E.b2((X - .9, YC + .30, z - .015), (X + .9, YC + .345, z + .015), 'iron', '#7d8284', 0) for z in np.arange(b + .5, a, .9)]
    for z in (b + 3.4, a - 3.4): E.b2((X - .85, YC + .28, z - 1.1), (X + .85, YC + .56, z + 1.1), 'iron', '#a2a6a6', .05); not LO and [E.b2((X - .7, YC + .56, z - .95 + k * .2), (X + .7, YC + .575, z - .87 + k * .2), 'dark', DRK, 0) for k in range(10)]
    if i in (2, 5):
        z = m; K1, K2, K3 = (X, YC + .42, z + .75), (X, YC + .95, z - .55), (X, 13.17, z + .35); [E.tube([(X + s * .45, *K1[1:]), (X + s * .3, *K2[1:]), (X + s * .42, *K3[1:])], .022, 7, 'metal', '#7a5a4a') for s in (-1, 1)]; [E.tube([(X - .72, 13.02, z + .35 + o), (X - .55, 13.17, z + .35 + o), (X + .55, 13.17, z + .35 + o), (X + .72, 13.02, z + .35 + o)], .02, 7, 'metal', '#8f9394') for o in (-.13, .13)]; [E.lathe([(.05, 0), (.09, .03), (.05, .06), (.09, .09), (.04, .12)], 10, 'gloss', '#cfd2cc', (X + s * .55, YC + .3, z + o)) for s in (-1, 1) for o in (-.7, .7)]
    grid(E, [[(X + x, y, z) for x, y in ((-HX + .05, YC - .30), (-1.12, YC - .10), (-.7, YC - .03), (.7, YC - .03), (1.12, YC - .10), (HX - .05, YC - .30))] for z in (b + .05, a - .05)], 'coat', '#e2dfd4', (0, -1, 0), ang=70); E.b2((X - .14, YC - .06, b + .1), (X + .14, YC - .03, a - .1), 'metal', '#9a9e9e', 0)
    for s in (-1, 1):
        for z0 in np.arange(b + .5, a - .6, 2.4): x = X + s * .62; E.b2((x - .05, YC - .055, z0), (x + .05, YC - .025, min(a - .2, z0 + 2.1)), 'coat', '#e8e6dc', 0); lit(E, reg, lambda q: q.b2((x - .034, YC - .068, z0 + .03), (x + .034, YC - .05, min(a - .2, z0 + 2.1) - .03), 'coat', '#ffffff', 0), '#eef4ff', .55)
    for s in (-1, 1):
        x = X + s * .98; E.tube([(x, FY + 1.86, b + .3), (x, FY + 1.86, a - .3)], .013, 6, 'metal', '#dfe2e0')
        for z in np.arange(b + .55, a - .4, .30 if not LO else .9):
            j = r.normal(0, .05); E.b2((x - .012, FY + 1.60, z - .016), (x + .012, FY + 1.86, z + .016), 'coat', '#c9c5b6', 0); not LO and E.tube([(x + j * .3 + .055 * math.sin(t), FY + 1.55 - .055 * math.cos(t), z) for t in np.linspace(.25, 6.03, 9)], .009, 5, 'coat', '#e8e4d8')
        for d in (4.28, 8.23):  # seats: cushion, back, side panels, rack above
            z = b + d; w = 1.22; x = X + s * 1.1; E.b2((x - .24, FY + .30, z - w), (x + .24, FY + .46, z + w), 'fabric', '#3f7a4a', .04); E.b2((x + s * .12, FY + .46, z - w), (x + s * .27, FY + .93, z + w), 'fabric', '#3f7a4a', .03); E.b2((x - .1, FY + .0, z - w), (x + .25, FY + .30, z + w), 'coat', '#8a8e8c', .01)
            if not LO: [E.b2((x - .245, FY + .455, z - w + k * w * 2 / 5 - .006), (x + .12, FY + .466, z - w + k * w * 2 / 5 + .006), 'fabric', '#1f3f26', 0) for k in range(1, 5)]
            for q in (-1, 1): E.b2((x - .27, FY + .3, z + q * (w + .025) - .02), (x + .27, FY + 1.0, z + q * (w + .025) + .02), 'coat', '#d2cfc2', .02); E.tube(fillet([(x - .25, FY + 1.0, z + q * (w + .03)), (x - .25, FY + 1.75, z + q * (w + .03)), (x + s * .1, FY + 1.88, z + q * (w + .03))], .08, 4), .014, 7, 'metal', '#dfe2e0')
            [E.tube([(X + s * (HX - .10 - k * .075), FY + 1.93, z - w), (X + s * (HX - .10 - k * .075), FY + 1.93, z + w)], .008, 5, 'metal', '#c4c8c8') for k in range(5 if not LO else 1)]
    bx_ = X + HX  # wooden steps at the open door
    z = b + 6.25; E.b2((bx_ + .02, 8.0, z - .6), (bx_ + .58, 8.32, z + .6), 'wood', '#6a563e', .01); E.b2((bx_ + .02, 8.32, z - .6), (bx_ + .58, 8.36, z + .6), 'wood', '#8a7454', .008); E.b2((bx_ - .05, 8.0, z - .6), (bx_ + .15, 8.68, z + .6), 'wood', '#6a563e', .01); E.b2((bx_ - .05, 8.68, z - .6), (bx_ + .15, 8.72, z + .6), 'wood', '#8a7454', .008); [E.b2((bx_ + p, y, z - .6), (bx_ + p + .03, y + .006, z + .6), 'coat', '#c9a22c', 0) for p, y in ((.54, 8.36), (.12, 8.72))]
    i % 2 and [cd(E, (X + s * (HX + .064), FY + .55, b + r.uniform(1, 11)), 1.1, 'drip', (0, s * P2, 0), .9) for s in (-1, 1)]
hx, hz = LAY['HANDLE8']; E.b2((X + HX + .04, 9.05, hz - .16), (X + HX + .10, 9.70, hz + .16), 'iron', '#8a8e8c', .01); card(E, 'w', X + HX + .06, hz, 9.92, .46, 'hand', d=.006)
E.bake(18 if not LO else 7, 1.3, 7.9, .30)
out('eight', [E], cell=None)
