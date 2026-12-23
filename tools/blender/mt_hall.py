# The Terminus as it was built in 2061 and as it stands dark: vaults, columns, walls, windows, tunnels, stairs, signal box, kiosks, benches, clock, the four rooms, rails. Chunks: hall (z > -36), west, mid, east, bore.
from mt_lib import *
S = {n: Mesh(n) for n in ('hall', 'west', 'mid', 'east', 'bore')}; HL, WE, MI, EA, BO = S.values(); at = lambda x, z: BO if z < -76 or x > 30.1 else HL if z > -35.9 else WE if x < -5.2 else MI if x < 15.2 else EA
Z0, ZS = -75.7, -14.2; COL = [(b['x'], b['z']) for b in bxs('column')]; ROWS = sorted({x for x, _ in COL})
# ---------------------------------------------------------------- vaults
def vaults():
    lo = 1.7 if LO else 1.
    for i, (a, b, r) in enumerate(NAVE):
        big = r > 2; M = [WE, WE, MI, EA, EA][i]; nx = max(4, int((b - a) / (1.05 * lo))); X = np.linspace(a, b, nx + 1); nz = int(41 / (1.3 * lo)); mat = 'nave' if big else 'tile'; tint = '#ffffff' if big else '#d6cda8'
        # from the north wall to the groin
        G = [[(x, hn(x), Z0 + (zc(x) - Z0) * t) for x in X] for t in np.linspace(0, 1, nz + 1)]; UV = [[((x - a) / (b - a) if i != 2 else 1 - (x - a) / (b - a), (z + 76) / 45.2) for x, y, z in row] for row in G] if big else None; sf(M, G, mat, tint, (0, -1, 0), UV)
        if big:  # past the hall it dives in again and ends in the south window
            G = [[(x, hn(x), zc(x, -1) + (ZS - zc(x, -1)) * t) for x in X] for t in np.linspace(0, 1, 6 if not LO else 4)]; UV = [[((x - a) / (b - a), .16 - (z + 25) / 90 * 1.) for x, y, z in row] for row in G]; sf(HL, G, mat, tint, (0, -1, 0), UV)
        # the hall's own vault between the two groins (small aisles: only from the north groin to the south wall)
        n2 = int(22 / (1.2 * lo)); G = [[(x, hz(z), z) for x in X for z in [zc(x) + ((zc(x, -1) if big else ZS) - zc(x)) * t]] for t in np.linspace(0, 1, n2 + 1)]; sf(HL, G, 'sky', '#ffffff', (0, -1, 0), [[((x + 30) / 60, (z + 36) / 22) for x, y, z in row] for row in G])
        # gilded mouldings where they meet
        for s in ((1, -1) if big else (1,)): Q = [(x, hn(x) - .03, zc(x, s)) for x in np.linspace(a + .05, b - .05, nx * 2 + 1)]; HL.tube(Q, .085, 6, 'bronze', '#c08a42', caps=False); HL.tube([(x, y - .02, z + s * .16) for x, y, z in Q], .035, 5, 'bronze', '#c08a42', caps=False)
        for z in (-36.05, -44, -52, -60, -68, Z0 + .3):  # ribs
            P = [(x, hn(x) + .02, z) for x in np.linspace(a + .4, b - .4, nx * 2 + 1)]; band(M if z < -37 else HL, P, (0, 0, 1), .62 if big else .5, .24, 'stone', PALE, edge=big and not LO)
        if big and not LO:  # small bronze stars down the ribs
            for z in (-44, -52, -60, -68): [M.lathe([(.13, 0), (.10, .03), (.03, .06)], 8, 'bronze', '#d09a4c', (x, hn(x) - .22, z), (math.pi, 0, 0)) for x in np.linspace(a + 2, b - 2, 9)]
    for x in ROWS + [-29.86, 29.86]: P = [(x, hz(z) + .02, z) for z in np.linspace(-35.7, ZS - .2, 31 if not LO else 16)]; band(HL, P, (1, 0, 0), .7 if abs(x) < 29 else .3, .28, 'stone', PALE, edge=True)
# ---------------------------------------------------------------- columns, arches along the platforms
def column(M, x, z, first):
    C = Mesh('c'); C.b2((-.45, 0, -.45), (.45, .30, .45), 'verd', VERD, .03); C.b2((-.43, .30, -.43), (.43, .36, .43), 'bronze', BRZ, .02); n = 32 if not LO else 16; sq = 5
    loft(C, [((0, .36, 0), .40, .40, sq), ((0, 1.55, 0), .40, .40, sq)], 'verd', VERD, 20, caps=False); C.b2((-.42, 1.54, -.42), (.42, 1.62, .42), 'bronze', BRZ, .02)
    flute = lambda t, a: -.055 * (abs(math.cos(a * 8)) ** .6) if not LO else 0
    loft(C, [((0, y, 0), r, r, 3.2) for y, r in ((1.62, .405), (2.6, .398), (3.7, .388), (4.86, .378))], 'stone', PALE, n * 2 if not LO else 14, fold=flute, caps=False, ang=45)
    C.lathe([(.44, 0), (.46, .04), (.44, .09), (.47, .13), (.44, .17)], 20, 'bronze', BRZ, (0, 4.84, 0)); loft(C, [((0, 5.0, 0), .40, .40, 4), ((0, 5.2, 0), .43, .43, 4.5), ((0, 5.42, 0), .52, .50, 6)], 'stone', PALE2, 24, caps=False)
    if not LO: [C.b2((s * .10 + dx, 5.03, e * .40 - .01), (s * .10 + dx + .03, 5.36, e * .455 + .01), 'bronze', '#c8924a', .01) for e in (-1, 1) for dx in (-.26, 0, .26) for s in (0,)]
    C.b2((-.54, 5.42, -.50), (.54, 5.56, .50), 'stone', PALE, .03)
    for s in (-1, 1):  # moon lamps on both platform sides
        C.tube([(s * .36, 3.72, 0), (s * .62, 3.70, 0), (s * .80, 3.82, 0), (s * .80, 4.02, 0)], .028, 7, 'bronze', BRZ); C.lathe([(.05, 0), (.13, .03), (.15, .07), (.10, .09)], 14, 'bronze', BRZ, (s * .80, 4.0, 0)); globe(C, s * .80, 4.29, 0, .235); C.lathe([(.07, 0), (.05, .03), (.012, .09)], 10, 'bronze', BRZ, (s * .80, 4.50, 0)); C.lathe([(.09, 0), (.09, .05)], 12, 'bronze', BRZ, (s * .37, 3.72, 0), (0, 0, -s * P2)); LAMPS.append([x + s * .80, 4.29, z, 7.5, .55, chan(x + s * .8, z)])
    M.merge(C, (x, 0, z)); shade(M, x, z, 1.9, 1.9)
def arches():
    for x in ROWS:
        zs = sorted(z for a, z in COL if a == x); zs = [Z0 - .45] + zs
        for z0, z1 in zip(zs[:-1], zs[1:]):
            M = at(x, (z0 + z1) / 2); a, b = z0 + .45, z1 - .45; n = (18 if z1 - z0 < 10 else 30) if not LO else 10; E = ell(a, b, 5.56, 2.02, n)
            for s in (-1, 1): sf(M, [[(x + s * .40, y, z) for z, y in E], [(x + s * .40, 8.12, z) for z, y in E]], 'stone', PALE, (s, 0, 0)); band(M, [(x + s * .40, y + .16, z) for z, y in E], (0, 1, 0) if 0 else (1, 0, 0), .001, .0, 'stone', PALE) if 0 else M.tube([(x + s * .41, y + .30, z) if 1 else 0 for z, y in ell(a - .0, b, 5.56, 2.02, n)], .03, 5, 'bronze', BRZ, caps=False); sf(M, [[(x + s * .47, y, z) for z, y in E], [(x + s * .47, y + .22, z) for z, y in E]], 'verd', VERD, (s, 0, 0)); sf(M, [[(x + s * .40, y + .22, z) for z, y in E], [(x + s * .47, y + .22, z) for z, y in E]], 'verd', VERD, (0, 1, 0))
            sf(M, [[(x - .47, y, z) for z, y in E], [(x + .47, y, z) for z, y in E]], 'stone', PALE2, lambda p: (0, -1, 0) if abs(p[2] - (z0 + z1) / 2) < 2 else (0, -.2, (z0 + z1) / 2 - p[2])); M.b2((x - .52, 7.96, z0), (x + .52, 8.14, z1), 'stone', PALE, .02); [M.b2((x + s * .52 - .015, 8.0, z0), (x + s * .52 + .015, 8.06, z1), 'bronze', BRZ, 0) for s in (-1, 1)]
        [M_.b2((x - .43, 5.5, z - .43), (x + .43, 8.0, z + .43), 'stone', PALE, .02) for z in zs[1:] for M_ in [at(x, z)]]
        for z in zs[1:]:  # a gilt wheel over every column
            for s in (-1, 1): at(x, z).lathe([(.30, 0), (.30, .02), (.24, .045), (.20, .02), (.09, .02), (.07, .05), (.001, .055)], 20, 'bronze', '#c8924a', (x + s * .43, 6.9, z), (0, 0, -s * P2))
        at(x, -75.4).b2((x - .43, 0, -75.72), (x + .43, 5.56, -75.60), 'stone', PALE, .01)
# ---------------------------------------------------------------- outer walls
def skin(M, side, plane, a0, a1, holes, top, piers, posters=()):  # tiled base, bronze rail, stone above up to top(a). holes [(a, b, y1)]
    st = 1.3 if not LO else 2.2; A = sorted({a0, a1} | {k for h in holes for k in h[:2]}); 
    def seg(p, q, y0):
        n = max(1, int((q - p) / st)); X = np.linspace(p, q, n + 1); W = lambda x, y, d=0.: wp(side, plane, x, y, d); nn = AX[side][1]
        if y0 < 2.4: sf(M, [[W(x, y, .03) for x in X] for y in (.22, 1.2, 2.3)], 'tile', GREEN, nn); onwall(M, side, plane, p, q, 0, .22, 0, .05, 'verd', VERD, .01); onwall(M, side, plane, p, q, 2.3, 2.42, 0, .05, 'bronze', BRZ, .01); onwall(M, side, plane, p, q, .22, .25, 0, .04, 'bronze', BRZ, 0); yb = 2.42
        else: yb = y0
        m = 4 if not LO else 3; sf(M, [[W(x, yb + (max(yb + .01, top(x)) - yb) * t) for x in X] for t in np.linspace(0, 1, m + 1)], 'stone', PALE, nn)
    for p, q in zip(A[:-1], A[1:]):
        h = next((h for h in holes if h[0] <= (p + q) / 2 <= h[1]), None); seg(p, q, h[2] if h else 0)
    for a in piers: onwall(M, side, plane, a - .42, a + .42, .0, 7.6, 0, .05, 'stone', PALE2, .015); onwall(M, side, plane, a - .5, a + .5, 7.55, 8.0, 0, .05, 'stone', PALE, .02); onwall(M, side, plane, a - .44, a + .44, 2.28, 2.44, 0, .062, 'bronze', BRZ, .01)
    f = FC[side]
    for a, y, w, card in posters: h = w * (CARD[card][3] - CARD[card][1]) / (CARD[card][2] - CARD[card][0]); onwall(M, side, plane, a - w / 2 - .09, a + w / 2 + .09, y - h / 2 - .09, y + h / 2 + .09, .02, .055, 'bronze', BRZ, .01); P_(M, wp(side, plane, a, y, .058), w, h, card, f)
def moon(M, side, plane, a, y, r=.21): p = np.array(wp(side, plane, a, y, .34)); M.tube([wp(side, plane, a, y - .42, .0), wp(side, plane, a, y - .42, .2), wp(side, plane, a, y - .36, .34), wp(side, plane, a, y - .24, .34)], .024, 6, 'bronze', BRZ); M.lathe([(.05, 0), (.12, .03), (.10, .06)], 12, 'bronze', BRZ, p - (0, .26, 0)); globe(M, *p, r); LAMPS.append([*[round(float(v), 2) for v in p], 7., .9, chan(p[0], p[2])])
def walls():
    pz = [-36, -44, -52, -60, -68, -74.9]
    skin(WE, 'w', -29.7, Z0, -36, [], lambda z: 8.02, pz[1:], [(-40, 4.2, 1.5, 'p_sea'), (-47.4, 4.2, 1.5, 'p_open'), (-56.6, 4.2, 1.5, 'p_ask'), (-71.4, 4.2, 1.5, 'p_fest')]); skin(EA, 'e', 29.7, Z0, -36, [(-52, -45, 4.4)], lambda z: 8.02, [-36.6, -43.9, -53.2, -60, -68, -74.9], [(-40, 4.2, 1.5, 'p_fest'), (-56.4, 4.2, 1.5, 'p_sea'), (-71.6, 4.2, 1.5, 'p_open')])
    [moon(WE, 'w', -29.7, z, 4.2) for z in (-36.6, -44, -52, -60, -68)]; [moon(EA, 'e', 29.7, z, 4.2) for z in (-36.6, -60, -68)]
    skin(HL, 'w', -29.7, -36, -21.4, [], hz, [-36]); skin(HL, 'e', 29.7, -36, -21.4, [], hz, [-36])
    for s, pl in (('w', -29.7), ('e', 29.7)): skin(HL, s, pl, -21.4, ZS, [(-21.4, ZS, 3.5)], hz, []); fan(HL, s, pl, -25, 7.4, 5.2, lambda a: hz(-25 + a) - .75, n=9)
    # south: two great windows over the rooms, tall ones over the aisles
    skin(HL, 's', ZS, -29.7, 29.7, [(-29.7, -8, 3.5), (8, 29.7, 3.5), (-1.95, 1.95, 3.02)], lambda x: hn(x) if -24.6 < x < 15.4 else 8.02, [-6.9, 6.9]); [fan(HL, 's', ZS, (a + b) / 2, (b - a) / 2 - 1.5, 5.3, lambda x, a=a, b=b: hn((a + b) / 2 + x) - .7, n=11) for a, b, r in NAVE if r > 2]
    for c, w in ((19, 2.4), (26.3, 2.4), (-27.3, 1.6)): fan(HL, 's', ZS, c, w, 5.3, lambda x, w=w: 5.3 + 1.0 * w * math.sqrt(max(0, 1 - (x / w) ** 2)), n=5)
    [HL.b2((x - .42, 3.5, ZS - .01), (x + .42, 8.0, ZS - .06), 'stone', PALE2, .015) for x in ROWS]
    # north: the two mouths of the tunnels, with the names in bronze
    skin(MI, 'n', Z0, -5, 15.4, [(3, 10, 4.8)], hn, []); skin(WE, 'n', Z0, -29.7, -5, [(-20, -13, 4.8)], hn, []); skin(EA, 'n', Z0, 15.4, 29.7, [], hn, [22.6]); [fan(M, 'n', Z0, (a + b) / 2, 6.8, 6.35, lambda x, a=a, b=b: hn((a + b) / 2 + x) - .55, n=11, rings=(.5,)) for M, (a, b, r) in ((WE, NAVE[1]), (MI, NAVE[2]))]
    for M, x, s, n in ((WE, -16.5, 'WEST LINE', 1), (MI, 6.5, 'NORTH LINE', 2)):
        [M.b2((x + e * 3.5 - (.0 if e > 0 else .62), 0, Z0), (x + e * 3.5 + (.62 if e > 0 else 0), 4.8, Z0 + .05), 'verd', VERD, .012) for e in (-1, 1)]; M.b2((x - 4.12, 4.8, Z0), (x + 4.12, 5.62, Z0 + .10), 'verd', VERD, .02); [M.b2((x - 4.2, y, Z0), (x + 4.2, y + .07, Z0 + .14), 'bronze', BRZ, .012) for y in (4.78, 5.58)]; letters(M, s, (x, 5.21, Z0 + .11), .46, .06, tint='#f0b45c'); [M.b2((x + e * 3.5 - .035, 0, Z0 - .28), (x + e * 3.5 + .035, 4.8, Z0 + .07), 'bronze', BRZ, .01) for e in (-1, 1)]
        for e in (-1, 1): M.lathe([(.34, 0), (.34, .03), (.28, .05)], 24, 'bronze', BRZ, (x + e * 4.6, 5.2, Z0 + .02), (P2, 0, 0)); dec(M, (x + e * 4.6, 5.2, Z0 + .075), .52, .52, f'n{n}', 's')
        moon(M, 'n', Z0, x - 5.1, 3.9); moon(M, 'n', Z0, x + 5.1, 3.9)
    letters(EA, 'STREET', (29.62, 5.02, -48.5), .5, .06, 'w'); EA.b2((29.6, 4.4, -52.5), (29.7, 4.62, -44.5), 'verd', VERD, .02); EA.b2((29.56, 4.60, -52.6), (29.7, 4.68, -44.4), 'bronze', BRZ, .01); [EA.b2((29.6, 0, z - .3), (29.7, 4.4, z + .3), 'verd', VERD, .015) for z in (-52.32, -44.68)]; dec(EA, (29.64, 3.5, -43.6), .7, .7, 'n3', 'w', 0, .01)
    HL.b2((-4.9, 3.86, ZS - .05), (4.9, 5.02, ZS), 'verd', VERD, .012); letters(HL, 'TERMINUS', (0, 4.44, ZS - .05), .78, .10, 'n', tint='#f0b45c'); [HL.b2((-4.95, y, ZS - .09), (4.95, y + .07, ZS), 'bronze', BRZ, .01) for y in (3.82, 4.99)]
# ---------------------------------------------------------------- floor, rails
def floors():
    for M, x0, x1, z0, z1 in ((HL, -30, 30, -36, -14), (WE, -30, -5, -76, -36), (MI, -5, 15.4, -76, -36), (EA, 15.4, 30, -76, -36)): gfloor(M, x0, x1, z0, z1, 0., 'floor', '#ffffff', 'x', 1.5)
    for x in (-16.5, 6.5): gfloor(BO, x - 3.6, x + 3.6, -96, -76, 0., 'bed', '#8d8574', 'x', 1.2)
    gfloor(BO, 30, 45, -52.1, -44.9, 0., 'floor', '#ffffff', 'x', 1.5); gfloor(HL, -.95, .95, -14.05, -13.9, 0., 'floor')
    for x in (-16.5, 6.5):
        for s in (-1, 1):
            n = 16 if not LO else 7
            for i in range(n): z0, z1 = -96 + 64.2 * i / n, -96 + 64.2 * (i + 1) / n; M = at(x, (z0 + z1) / 2); M.b2((x + s * .72 - .10, 0, z0), (x + s * .72 + .10, .003, z1), 'dark', '#0d0e0e', 0); M.b2((x + s * .72 - .035, 0, z0), (x + s * .72 + .035, .012, z1), 'steel', '#c3beb2', 0)
        [at(x, z).b2((x - 1.25, 0, z - .11), (x + 1.25, .006, z + .11), 'wood', '#4c3c2c', 0) for z in np.arange(-75, -53, 1.0 if not LO else 2.)] if 0 else None
# ---------------------------------------------------------------- tunnels and stairs
def bores():
    for x in (-16.5, 6.5):
        A = [(-3.5, 0), (-3.5, 1.2), (-3.5, 2.5), (-3.28, 3.3), (-2.7, 4.02), (-1.6, 4.55), (0, 4.76), (1.6, 4.55), (2.7, 4.02), (3.28, 3.3), (3.5, 2.5), (3.5, 1.2), (3.5, 0)]; zz = np.linspace(-96, -75.95, 14 if not LO else 7); sf(BO, [[(x + a, y, z) for a, y in A] for z in zz], 'concrete', '#a09582', lambda p: (x - p[0], 1.8 - p[1], 0)); sf(BO, [[(x + a * .999, y, Z0 - .02) for a, y in A], [(x + a, 4.8 if 0 < i < 12 else y, Z0 - .02) if y > 2.6 else (x + a, y, Z0 - .02) for i, (a, y) in enumerate(A)]], 'verd', VERD, (0, 0, 1))
        for z in np.arange(-95, -76.5, 2.0 if not LO else 4.): band(BO, [(x + a, y, z) for a, y in A], (0, 0, 1), .30, .09, 'concrete', '#b5a890', lambda p: (x - p[0], 1.8 - p[1], 0))
        for i, (y, r, c) in enumerate(((1.7, .05, '#2a2c2c'), (1.86, .035, '#7a3c2a'), (2.0, .035, '#2a2c2c'), (2.14, .05, '#3d5148'))): [BO.tube([(x + s * (3.36), y - .03 * (j % 2), z) for j, z in enumerate(np.linspace(-96, -76, 11))], r, 5, 'dark' if c == '#2a2c2c' else 'coat', c) for s in ((-1, 1) if i % 2 == 0 else (1,))]
        BO.b2((x - 3.6, 0, -96.02), (x + 3.6, 4.8, -95.98), 'dark', '#020303', 0, ao=.05); lume(BO, (x - 2.6, 2.7, -88), (.10, .22, .22), '#ff3018'); lume(BO, (x + 2.9, 2.6, -93.4), (.10, .16, .16), '#ff3018'); LAMPS.append([x - 2.4, 2.7, -88, 6., .8, 5]); BO.b2((x - 3.3, 2.4, -88.2), (x - 2.62, 3.0, -87.8), 'dark', INK, .02)
        for k in range(2): globe(BO, x + (-1) ** k * 3.2, 3.2, -80.5 - k * 7, .14); LAMPS.append([x + (-1) ** k * 2.9, 3.1, -80.5 - k * 7, 7., .8, chan(x, -80)])
        mark(BO, x, -80, 3, 3, 'stain', 1); mark(BO, x + 1, -86, 3, 3, 'gravel', 1); litter(BO, x - 3, x + 3, -95, -77, 36, int(x) + 40, (.03, .16), '#8d8574')
    # stairs to the street: shut in by rubble, a little night coming down
    for s, z in ((1, -52.0), (-1, -45.0)):
        n = 'n' if s > 0 else 's'; X = np.linspace(30, 45, 9 if not LO else 6); sf(BO, [[(x, y, z) for x in X] for y in (.2, 1.4, 2.7, 4.2)], 'tile', '#d8d3bb', (0, 0, s)); BO.b2((30, 0, z), (45, .2, z + s * .05), 'verd', VERD, .01); BO.b2((30, 2.3, z), (45, 2.46, z + s * .04), 'tile', GREEN, 0); BO.b2((30, 4.16, z), (45, 4.24, z + s * .05), 'bronze', BRZ, .01); [moon(BO, n, z, x, 3.2, .17) for x in (34, 40)]; [P_(BO, (x, 1.75, z + s * .03), .84, 1.2, c, 's' if s > 0 else 'n') for x, c in ((36.4, 'p_open'), (38.0, 'p_ask'))]
    sf(BO, [[(x, 4.2 + .18 * math.sin(math.pi * (z + 52) / 7), z) for z in np.linspace(-52, -45, 7)] for x in np.linspace(30, 45.4, 8)], 'tile', '#c9c6ae', (0, -1, 0))
    for i in range(15): BO.b2((44.86 + i * .30, 0, -51.9), (45.4 + i * .30, .02 + (i + 1) * .165, -45.1), 'stone', '#c9bea4', .012); BO.b2((44.85 + i * .30, (i + 1) * .165, -51.9), (44.90 + i * .30, .03 + (i + 1) * .165, -45.1), 'bronze', BRZ, 0)
    for z in (-51.8, -48.5, -45.2): BO.tube([(44.7, .95, z), (45.2, 1.0, z), (49.4, 3.4, z)], .035, 8, 'bronze', BRZ); [BO.cyl((x, max(0, (x - 44.9) * .55), z), (x, 1.0 + (x - 45.2) * .57, z), .02, 6, 'bronze', BRZ) for x in (45, 46.4, 47.8)]
    for s, z in ((1, -52.05), (-1, -44.95)): sf(BO, [[(x, y0 + (x - 45) * .5 * (y0 < 1), z) for x in (45, 47, 49.6)] for y0 in (0, 6.4)], 'tile', '#d8d3bb', (0, 0, s))
    for i in range(26 if not LO else 12): x = 46.4 + rng.random() * 3; chunk(BO, (x, (x - 45) * .55 + rng.random() * (x - 45.6) * .9, -51.4 + rng.random() * 5.8), (rng.uniform(.5, 1.4), rng.uniform(.4, .9), rng.uniform(.5, 1.3)), ['#9c9484', '#b3aa98', '#7d7669'][i % 3])
    lume(BO, (49.9, 5.3, -48.4), (.02, 1.5, 5.4), '#2c4a66'); LAMPS.append([48.6, 4.9, -48.4, 13., 1.1, 6]); BO.b2((45, 6.2, -52.2), (50, 6.4, -44.8), 'concrete', '#6a6458', 0); BO.b2((50.0, 0, -52.3), (50.1, 6.4, -44.7), 'concrete', '#4a463e', 0); mark(BO, 38, -48.5, 4, 4, 'dustd', 1); mark(BO, 43, -47.5, 3, 3, 'gravel', 1); litter(BO, 38, 44.6, -51.6, -45.4, 50, 12, (.03, .2), '#a79f8e'); mark(BO, 33.4, -50, 1.6, 1.6, 'papers', 1)
# ---------------------------------------------------------------- the four rooms along the south wall
ROOM = [(-30, -20, 's_lost', '#cfc4a6'), (-20, -8, 's_works', '#b9b79e'), (8, 20, 's_wait', '#bcc3b4'), (20, 30, 's_buffet', '#d6c49a')]
def rooms():
    for a, b, sg, tint in ROOM:
        c = (a + b) / 2; p, q = a + 2.4, b - 2.4; i0, i1 = a + (.15 if a > -30 else .3), b - (.15 if b < 30 else .3); zf = -21.4
        for s in 'sew': pl = dict(s=ZS, e=i1, w=i0)[s]; A, B = (i0, i1) if s == 's' else (zf + .15, ZS); st = 1.2; sf(HL, [[wp(s, pl, x, y, .0) for x in np.linspace(A, B, max(2, int((B - A) / st)) + 1)] for y in (1.3, 2.2, 3.2)], 'coat', tint, AX[s][1]); sf(HL, [[wp(s, pl, x, y, .012) for x in np.linspace(A, B, max(2, int((B - A) / st)) + 1)] for y in (0, .7, 1.3)], 'tile', GREEN, AX[s][1]); onwall(HL, s, pl, A, B, 1.28, 1.34, 0, .03, 'bronze', BRZ, 0)
        sf(HL, [[(x, 3.2, z) for x in np.linspace(i0, i1, 7)] for z in np.linspace(zf, ZS, 5)], 'coat', '#ddd6c2', (0, -1, 0)); [HL.b2((x - .06, 3.08, zf), (x + .06, 3.2, ZS), 'coat', '#cfc6ac', .01) for x in np.linspace(i0, i1, 6)[1:-1]]; HL.b2((a, 3.5, zf - .15), (b, 3.54, ZS), 'concrete', '#9a917e', 0)
        # front: tiled piers, bronze frame, name on enamel, balustrade above
        for x0, x1 in ((max(a, -29.7), p), (q, min(b, 29.7))): 
            for z, f in ((zf - .15, -1), (zf + .15, 1)): sf(HL, [[(x, y, z + f * .02) for x in np.linspace(x0, x1, 3)] for y in (.24, 1.3, 2.5)], 'tile', GREEN, (0, 0, f)); HL.b2((x0, 0, z), (x1, .24, z + f * .05), 'verd', VERD, .01)
        [HL.b2((x - .07, 0, zf - .20), (x + .07, 2.56, zf + .20), 'bronze', BRZ, .015) for x in (p, q)]; HL.b2((p, 2.44, zf - .20), (q, 2.56, zf + .20), 'bronze', BRZ, .015); HL.b2((max(a, -29.7), 2.5, zf - .17), (min(b, 29.7), 3.36, zf + .15), 'stone', PALE, .01); HL.b2((max(a, -29.7), 3.36, zf - .26), (min(b, 29.7), 3.54, zf + .15), 'stone', PALE2, .03); HL.b2((max(a, -29.7), 3.34, zf - .22), (min(b, 29.7), 3.38, zf - .15), 'bronze', BRZ, 0)
        r = CARD[sg]; h = .46; w = h * (r[2] - r[0]) / (r[3] - r[1]); HL.b2((c - w / 2 - .04, 2.93 - h / 2 - .04, zf - .20), (c + w / 2 + .04, 2.93 + h / 2 + .04, zf - .165), 'bronze', BRZ, .01); P_(HL, (c, 2.93, zf - .204), w, h, sg, 'n')
        n = int((b - a) / (.18 if not LO else .5)); HL.b2((max(a, -29.7), 4.38, zf - .20), (min(b, 29.7), 4.45, zf - .10), 'bronze', BRZ, .015); HL.b2((max(a, -29.7), 3.62, zf - .18), (min(b, 29.7), 3.65, zf - .12), 'bronze', BRZ, 0); [HL.b2((x - .012, 3.54, zf - .163), (x + .012, 4.40, zf - .137), 'bronze', BRZ, 0) for x in np.linspace(max(a, -29.6), min(b, 29.6), n)]
        [(HL.b2((x - .12, 3.54, zf - .27), (x + .12, 4.55, zf - .03), 'stone', PALE, .02), globe(HL, x, 4.78, zf - .15, .19), LAMPS.append([x, 4.78, zf - .15, 7., .45, 0])) for x in (max(a, -29.4) if a != 20 else 20, min(b, 29.4)) if x not in (20.0001,)]
        for x in (c - 2.6, c + 2.6): HL.lathe([(.16, 0), (.16, .03), (.05, .05)], 12, 'bronze', BRZ, (x, 3.2, -17.4), (math.pi, 0, 0)); HL.cyl((x, 2.98, -17.4), (x, 3.16, -17.4), .02, 6, 'bronze', BRZ); globe(HL, x, 2.84, -17.4, .16); LAMPS.append([x, 2.8, -17.4, 6., 1.2, 0])
    for x, s in ((-7.85, 1), (7.85, -1)):  # the outer sides of the two rooms next to the lock
        Zs = np.linspace(-21.55, ZS, 7); sf(HL, [[(x + s * .02, y, z) for z in Zs] for y in (.22, 1.2, 2.3)], 'tile', GREEN, (s, 0, 0)); sf(HL, [[(x, y, z) for z in Zs] for y in (2.3, 3.5)], 'stone', PALE, (s, 0, 0)); HL.b2((x - .02, 0, -21.55), (x + s * .05, .22, ZS), 'verd', VERD, .01); HL.b2((x - .02, 2.3, -21.55), (x + s * .05, 2.42, ZS), 'bronze', BRZ, .01); HL.b2((x - .05, 3.36, -21.6), (x + s * .1, 3.54, ZS), 'stone', PALE2, .02); HL.b2((x - .03, 4.38, -21.5), (x + .05, 4.45, ZS), 'bronze', BRZ, .01); [HL.b2((x - .012, 3.54, z - .012), (x + .012, 4.4, z + .012), 'bronze', BRZ, 0) for z in np.linspace(-21.4, ZS, 40 if not LO else 14)]
    # middle: the pressure lock, and what a hall needs
    HL.b2((-1.95, 0, ZS - .06), (-1.3, 3.0, ZS), 'verd', VERD, .012); HL.b2((1.3, 0, ZS - .06), (1.95, 3.0, ZS), 'verd', VERD, .012); r = CARD['s_lock']; w = .42 * (r[2] - r[0]) / (r[3] - r[1]); P_(HL, (0, 3.28, ZS - .05), w, .42, 's_lock', 'n'); HL.b2((-w / 2 - .05, 3.02, ZS - .046), (w / 2 + .05, 3.54, ZS), 'bronze', BRZ, .01); moon(HL, 's', ZS, -2.5, 3.0, .19); moon(HL, 's', ZS, 2.5, 3.0, .19)
    onwall(HL, 's', ZS, -6.5, -3.1, 1.0, 2.76, 0, .05, 'bronze', BRZ, .01); P_(HL, (-4.8, 1.88, ZS - .055), 3.2, 1.55, 'map', 'n')
    # departures, hanging over the way to the trains
    for x in (-1.6, 1.6): HL.cyl((x, 5.9, -33.2), (x, hz(-33.2), -33.2), .035, 8, 'bronze', BRZ)
    HL.b2((-1.92, 4.36, -33.36), (1.92, 6.0, -33.04), 'dark', '#141718', .03); HL.b2((-2.0, 5.96, -33.42), (2.0, 6.08, -32.98), 'bronze', BRZ, .02); HL.b2((-2.0, 4.30, -33.42), (2.0, 4.40, -32.98), 'bronze', BRZ, .02); globe(HL, -3.9, 5.2, -33.2, .001) if 0 else None
# ---------------------------------------------------------------- the hall's furniture
def clock():
    M = HL; z = -26.4; M.b2((-.6, 0, z - .6), (.6, .34, z + .6), 'verd', VERD, .03); M.b2((-.52, .34, z - .52), (.52, .42, z + .52), 'bronze', BRZ, .02); M.b2((-.46, .42, z - .46), (.46, 1.25, z + .46), 'verd', VERD, .03); M.b2((-.5, 1.25, z - .5), (.5, 1.36, z + .5), 'bronze', BRZ, .02)
    loft(M, [((0, 1.36, z), .34, .34, 3), ((0, 1.6, z), .24, .24, 2.4), ((0, 2.9, z), .20, .20, 2.4), ((0, 3.12, z), .30, .30, 3)], 'bronze', '#a87638', 28, fold=lambda t, a: -.07 * abs(math.cos(a * 6)) ** .6 if not LO else 0, caps=False); M.lathe([(.27, 0), (.30, .04), (.27, .08)], 18, 'bronze', '#c8924a', (0, 1.62, z)); M.b2((-.44, 3.10, z - .44), (.44, 3.22, z + .44), 'bronze', BRZ, .03)
    M.b2((-.58, 3.22, z - .58), (.58, 4.42, z + .58), 'bronze', '#a87638', .07); 
    for f, d in (('n', (0, 0, -1)), ('s', (0, 0, 1)), ('e', (1, 0, 0)), ('w', (-1, 0, 0))): c = np.array((0, 3.82, z)) + np.array(d) * .585; r = CARD['dial']; F_ = FACE[f]; M.quad(c + np.array(d) * .012, 1.0, 1.0, 'dial', [0, 0, 1, 1], F_); M.lathe([(.50, 0), (.55, .0), (.55, .035), (.505, .05), (.50, .02)], 30, 'bronze', '#c8924a', c, {'n': (-P2, 0, 0), 's': (P2, 0, 0), 'e': (0, 0, -P2), 'w': (0, 0, P2)}[f], capb=False, capt=False); LAMPS.append([*(c + np.array(d) * .5), 5.5, .8, 0])
    M.lathe([(.66, 0), (.62, .06), (.36, .22), (.14, .30), (.06, .46), (.001, .62)], 4, 'bronze', BRZ, (0, 4.42, z), (0, math.pi / 4, 0), ang=20); globe(M, 0, 4.98, z, .13); LAMPS.append([0, 5., z, 9., 1.2, 0])
    M.tube([(0, 2.42, z - .2), (0, 2.5, z - .5), (0, 2.42, z - .72), (0, 2.28, z - .74)], .03, 7, 'bronze', BRZ); mark(M, 0, z, 2.2, 2.2, 'shade')
def ringlamp(x, z=-25., y=6.4):  # chandelier: a bronze hoop of moons
    M = HL; t = hz(z); M.cyl((x, y + .5, z), (x, t, z), .03, 7, 'bronze', BRZ); M.lathe([(.30, 0), (.22, .10), (.04, .16)], 16, 'bronze', BRZ, (x, t, z), (math.pi, 0, 0)); n = 40 if not LO else 20
    for r, dy in ((1.75, 0), (1.05, .42)): M.tube([(x + r * math.cos(a), y + dy, z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)], .055, 7, 'bronze', BRZ, caps=False); k = 10 if r > 1.2 else 6; [(globe(M, x + r * math.cos(a), y + dy - .22, z + r * math.sin(a), .19, 16), M.lathe([(.10, 0), (.05, .05)], 10, 'bronze', BRZ, (x + r * math.cos(a), y + dy - .06, z + r * math.sin(a)))) for a in np.arange(k) * 2 * math.pi / k]; [M.cyl((x + r * math.cos(a), y + dy, z + r * math.sin(a)), (x + .05 * math.cos(a), y + 1.5, z + .05 * math.sin(a)), .013, 5, 'bronze', BRZ) for a in np.arange(5) * 2 * math.pi / 5]
    globe(M, x, y + .30, z, .34); LAMPS.append([x, y + .1, z, 15., 6.5, 0])
def pendant(x, z, ch):  # the big moons
    M = at(x, z); t = hn(x) - .2; y = 6.2; r = .62; M.cyl((x, y + r, z), (x, t, z), .035, 8, 'bronze', BRZ); M.lathe([(.26, 0), (.20, .10), (.04, .16)], 14, 'bronze', BRZ, (x, t, z), (math.pi, 0, 0)); globe(M, x, y, z, r, 28); M.lathe([(.30, 0), (.26, .08), (.10, .16), (.035, .3)], 18, 'bronze', BRZ, (x, y + r - .07, z)); M.tube([(x + (r + .03) * math.cos(a), y, z + (r + .03) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 29 if not LO else 15)], .026, 6, 'bronze', BRZ, caps=False)
    for a in np.arange(4) * P2 + .4: M.tube([(x + (r + .03) * math.cos(b) * math.cos(a), y + (r + .03) * math.sin(b), z + (r + .03) * math.cos(b) * math.sin(a)) for b in np.linspace(-1.35, 1.25, 11 if not LO else 6)], .016, 5, 'bronze', BRZ, caps=False)
    M.lathe([(.001, 0), (.05, .03), (.11, .07)], 10, 'bronze', BRZ, (x, y - r - .10, z)); LAMPS.append([x, y, z, 15., 6.5, ch])
def bench(M, b):  # two rows of warm slats back to back on bronze ends
    x, z, H = b['x'], b['z'], .95; B = Mesh('b'); n = 5 if not LO else 3
    for s in (-1, 1):
        for i in range(n): d = .06 + i * .36 / n; B.b2((s * d, .425, -1.27), (s * (d + .34 / n), .455, 1.27), 'wood', '#9a6236', .008)
        for i in range(4): y = .52 + i * .108; B.box((s * (.055 - .006 * i), y, 0), (.022, .092, 2.54), 'wood', '#a56b3c', .006, rot=(0, 0, s * .06))
        for q in (-1.2, 0, 1.2): B.b2((s * .05, .37, q - .035), (s * .43, .425, q + .035), 'bronze', BRZ, .01); B.tube([(s * .36, .40, q), (s * .40, .2, q), (s * .43, .0, q)], .026, 6, 'bronze', BRZ)
    for q in (-1.2, 1.2): B.b2((-.045, 0, q - .035), (.045, H, q + .035), 'bronze', BRZ, .015); [B.tube([(s * .06, .72, q), (s * .30, .70, q), (s * .42, .62, q), (s * .42, .42, q)], .022, 6, 'bronze', BRZ) for s in (-1, 1)]
    M.merge(B, (x, 0, z), b['yaw']); shade(M, x, z, 1.5, 3.2)
def crates(M, b, i):
    x, z, hx, hz_, H = b['x'], b['z'], b['hx'], b['hz'], b['hy'] * 2; C = Mesh('c')
    def box_(cx, cz, w, d, y, h, t):
        C.b2((cx - w / 2 + .02, y, cz - d / 2 + .02), (cx + w / 2 - .02, y + h, cz + d / 2 - .02), 'wood', t, 0)
        for e in (-1, 1):
            for k in (0, 1, 2): C.b2((cx - w / 2, y + .02 + k * h / 3, cz + e * d / 2 - .012), (cx + w / 2, y + (k + 1) * h / 3 - .012, cz + e * d / 2 + .012), 'wood', t, .005); C.b2((cx + e * w / 2 - .012, y + .02 + k * h / 3, cz - d / 2), (cx + e * w / 2 + .012, y + (k + 1) * h / 3 - .012, cz + d / 2), 'wood', t, .005)
            [C.b2((cx + q * (w / 2 - .06) - .05, y, cz + e * d / 2 - .02), (cx + q * (w / 2 - .06) + .05, y + h, cz + e * d / 2 + .022), 'wood', '#6e5232', .005) for q in (-1, 1)]
    T_ = ['#8a6a42', '#9b7a4e', '#7b6040']; h = H / 2; box_(-hx * .5, 0, hx - .04, hz_ * 2 - .03, 0, H, T_[i % 3]); box_(hx * .5, -.02, hx - .04, hz_ * 2 - .06, 0, h, T_[(i + 1) % 3]); box_(hx * .48, .05, hx * .92, hz_ * 1.7, h, h - .02, T_[(i + 2) % 3]); M.merge(C, (x, 0, z), b['yaw']); shade(M, x, z, hx * 2.6, hz_ * 3, b['yaw'])
def planter(b):
    x, z = b['x'], b['z']; M = HL; M.b2((x - 1.6, 0, z - .6), (x + 1.6, .14, z + .6), 'verd', VERD, .02); M.b2((x - 1.55, .14, z - .55), (x + 1.55, .70, z + .55), 'stone', PALE, .02); M.b2((x - 1.6, .68, z - .6), (x + 1.6, .80, z - .46), 'verd', VERD, .02); M.b2((x - 1.6, .68, z + .46), (x + 1.6, .80, z + .6), 'verd', VERD, .02); [M.b2((x + s * 1.53 - .07, .68, z - .5), (x + s * 1.53 + .07, .80, z + .5), 'verd', VERD, .02) for s in (-1, 1)]; M.b2((x - 1.5, .60, z - .48), (x + 1.5, .70, z + .48), 'dark', '#1d1711', 0); [M.lathe([(.16, 0), (.16, .015), (.05, .03)], 14, 'bronze', BRZ, (x + dx, .42, z + s * .55), (s * P2, 0, 0)) for dx in (-1, 0, 1) for s in (-1, 1)]; shade(M, x, z, 4, 2)
def kiosk(b, sg):
    x, z, hx, hz_, H = b['x'], b['z'], b['hx'], b['hz'], b['hy'] * 2; M = at(x, z); M.b2((x - hx, 0, z - hz_), (x + hx, .16, z + hz_), 'verd', VERD, .02); M.b2((x - hx + .03, .16, z - hz_ + .03), (x + hx - .03, 1.02, z + hz_ - .03), 'coat', GREEN, .02); M.b2((x - hx, 1.02, z - hz_), (x + hx, 1.08, z + hz_), 'wood', '#8a5a34', .015); M.b2((x - hx + .05, 1.08, z - hz_ + .05), (x + hx - .05, 2.1, z + hz_ - .05), 'dark', '#11181a', 0); M.b2((x - hx, 2.1, z - hz_), (x + hx, 2.62, z + hz_), 'coat', GREEN, .03)
    n = 11 if not LO else 5
    for f, (w, d, n_) in dict(s=(hx, hz_, (0, 1)), n=(hx, hz_, (0, -1)), e=(hz_, hx, (1, 0)), w=(hz_, hx, (-1, 0))).items():
        c = np.array((x + n_[0] * d, 0, z + n_[1] * d)); t = np.array((abs(n_[1]), 0, abs(n_[0]))); nn = np.array((n_[0], 0, n_[1])); [M.box(c + (0, 1.13 + (i + .5) * .95 / n, 0) - nn * .035, (.0 + abs(t[0]) * (2 * w - .3) + abs(nn[0]) * .03, .95 / n * .86, abs(t[2]) * (2 * w - .3) + abs(nn[2]) * .03), 'coat', '#8c8f80', 0, rot=(.25 * nn[2], 0, -.25 * nn[0])) for i in range(n)]
        r = CARD[sg]; h = .34; ww = h * (r[2] - r[0]) / (r[3] - r[1]); P_(M, c + (0, 2.36, 0) + nn * .008, ww, h, sg, f); [M.b2(c + t * q * (w - .3) + (0, .3, 0) - t * .28 - nn * .02, c + t * q * (w - .3) + (0, .9, 0) + t * .28 + nn * .004, 'coat', '#1a6350', .012) for q in (-1, 0, 1) if abs(q * (w - .3)) < w]
    for sx in (-1, 1):
        for sz in (-1, 1): M.cyl((x + sx * (hx - .05), .16, z + sz * (hz_ - .05)), (x + sx * (hx - .05), 2.6, z + sz * (hz_ - .05)), .05, 10, 'bronze', BRZ)
    M.b2((x - hx - .14, 2.6, z - hz_ - .14), (x + hx + .14, 2.70, z + hz_ + .14), 'bronze', BRZ, .03); M.lathe([(1.5, 0), (1.42, .10), (1.05, .34), (.55, .50), (.16, .56), (.12, .70), (.001, .78)], 20, 'bronze', '#7e8f6e', (x, 2.70, z)); globe(M, x, 3.62, z, .2); LAMPS.append([x, 3.7, z, 6., .8, chan(x, z)]); shade(M, x, z, hx * 2.7, hz_ * 2.7)
def signal(b):
    x, z, hx, hz_, H = b['x'], b['z'], b['hx'], b['hz'], b['hy'] * 2; M = MI; M.b2((x - hx, 0, z - hz_), (x + hx, .2, z + hz_), 'verd', VERD, .02); 
    for s, (pl, a0, a1) in dict(n=(z + hz_, x - hx, x + hx), s=(z - hz_, x - hx, x + hx), w=(x + hx, z - hz_, z + hz_), e=(x - hx, z - hz_, z + hz_)).items():  # seen from outside: a wall whose room is the station
        nn = AX[s][1]; sf(M, [[wp(s, pl, a, y, -.0) for a in np.linspace(a0, a1, 4)] for y in (.2, .7, 1.25)], 'tile', GREEN, nn); onwall(M, s, pl, a0, a1, 1.22, 1.34, -.04, .05, 'bronze', BRZ, .015); onwall(M, s, pl, a0 + .05, a1 - .05, 1.34, 2.42, -.12, -.08, 'glass', '#ffffff', 0) if 0 else None; k = max(2, round((a1 - a0) / .95)); [onwall(M, s, pl, a - .03, a + .03, 1.32, 2.46, -.08, .02, 'bronze', BRZ, .006) for a in np.linspace(a0 + .03, a1 - .03, k + 1)]; onwall(M, s, pl, a0, a1, 1.84, 1.87, -.06, .0, 'bronze', BRZ, 0); onwall(M, s, pl, a0, a1, 2.42, 3.0, -.04, .03, 'coat', GREEN, .01); f = FC[s]; n_ = np.array(nn, float); c = np.array(wp(s, pl, (a0 + a1) / 2, 1.88, -.05)); M.quad(c, a1 - a0 - .1, 1.12, 'pane', [0, 0, (a1 - a0) / 1.9, 1], FACE[f], ao=1.)
        r = CARD['s_box']; h = .36; w = h * (r[2] - r[0]) / (r[3] - r[1]); s in 'ns' and P_(M, wp(s, pl, x, 2.72, .036), w, h, 's_box', f)
    M.b2((x - hx - .22, 3.0, z - hz_ - .22), (x + hx + .22, 3.12, z + hz_ + .22), 'bronze', '#7e8f6e', .03); M.b2((x - hx + .2, 3.12, z - hz_ + .2), (x + hx - .2, 3.3, z + hz_ - .2), 'bronze', '#7e8f6e', .05); M.cyl((x + 1.8, 3.2, z), (x + 1.8, 4.6, z), .05, 8, 'steel', '#3b3f40'); [M.lathe([(.14, 0), (.16, .04), (.10, .2)], 12, 'dark', INK, (x + 1.8, 4.0 + k * .36, z + .06), (P2, 0, 0)) for k in range(2)]; shade(M, x, z, hx * 2.5, hz_ * 2.6)
    lume(M, (x + 1.8, 4.0, z + .1), (.12, .12, .04), '#ff3018'); LAMPS.append([x + 1.8, 4., z + .5, 5., .5, 5])
def switchp(M, side, plane, a, no):  # the platform's switch: marble plate, bronze frame, big knife blades. the lever itself moves, see mt_kit
    onwall(M, side, plane, a - .42, a + .42, .75, 2.05, 0, .05, 'verd', VERD, .015); onwall(M, side, plane, a - .46, a + .46, 2.03, 2.10, 0, .06, 'bronze', BRZ, .01); onwall(M, side, plane, a - .46, a + .46, .72, .79, 0, .06, 'bronze', BRZ, .01); f = FC[side]; dec(M, wp(side, plane, a, 1.86, .056), .24, .24, f'n{no}', f, 0, .004)
    for q in (-.16, .16): onwall(M, side, plane, a + q - .03, a + q + .03, .92, 1.02, .05, .13, 'bronze', '#c8924a', .006); onwall(M, side, plane, a + q - .03, a + q + .03, 1.52, 1.62, .05, .13, 'bronze', '#c8924a', .006)
    p, q = np.array(wp(side, plane, a, 2.05, .03)), np.array(wp(side, plane, a, 4.0 if side != 'n' else 2.4, .03)); M.cyl(p, q, .03, 7, 'bronze', BRZ); onwall(M, side, plane, a + .24, a + .34, .84, .94, .05, .07, 'lume', '#ff3018', 0); LAMPS.append([*wp(side, plane, a + .2, 1.0, .35), 2.4, .5, 5])
def buffer(b): x, z = b['x'], b['z']; M = at(x, z); M.b2((x - 1.5, .55, z - .42), (x + 1.5, 1.05, z - .22), 'coat', '#8e2a1e', .03); [M.b2((x + s * 1.35 - .12, 0, z - .3), (x + s * 1.35 + .12, 1.2, z + .5), 'steel', '#4a4f50', .02) for s in (-1, 1)]; [M.strut((x + s * .8, .9, z - .2), (x + s * .8, 0, z + .5), .12, .12, 'steel', '#4a4f50') for s in (-1, 1)]; [(M.cyl((x + s * .72, .80, z - .5), (x + s * .72, .80, z - .2), .10, 14, 'steel', '#c3beb2'), M.cyl((x + s * .72, .80, z - .5), (x + s * .72, .80, z - .46), .2, 18, 'dark', '#1a1c1c')) for s in (-1, 1)]; dec(M, (x, .80, z - .421), 1.0, .125, 'hazard', 'n', 0, .004); lume(M, (x, 1.12, z), (.12, .12, .12), '#ff3018'); M.b2((x - .1, 1.0, z - .1), (x + .1, 1.06, z + .1), 'dark', INK, 0); LAMPS.append([x, 1.2, z, 3.4, .45, 5]); shade(M, x, z, 3.8, 1.8)
def furniture():
    clock(); [ringlamp(x) for x in (-14, 14)]; [pendant(x, z, c) for x, c in ((-14.8, 1), (5.2, 2), (19, 3)) for z in (-44, -60)]
    for x, z in COL: column(at(x, z), x, z, z == -36)
    [bench(at(b['x'], b['z']), b) for b in bxs('benchSeat')]; [crates(at(b['x'], b['z']), b, i) for i, b in enumerate(bxs('crates'))]; [planter(b) for b in bxs('planter')]; [bags2(at(b['x'], b['z']), b) for b in bxs('sandbags')]; [kiosk(b, s) for b, s in zip(sorted(bxs('kiosk'), key=lambda b: b['x']), ('s_news', 's_tick'))]; signal(bxs('signal')[0]); [buffer(b) for b in bxs('buffer')]
    switchp(WE, 'w', -29.7, -62, 1); switchp(MI, 's', -61.6 - 0, -5, 2) if 0 else switchp(MI, 'n', -61.6, -5, 2); switchp(EA, 'e', 29.7, -66, 3)
    # platform names under the arches
    for x, z, sg, M in ((-10.6, -36.02, 's_west', HL), (2.0, -36.02, 's_mid', HL), (19.0, -36.02, 's_east', HL)):
        r = CARD[sg]; h = .50; w = h * (r[2] - r[0]) / (r[3] - r[1]); y = 6.3 if x != 19 else 6.3; [M.cyl((x + s * w * .4, y + .3, z), (x + s * w * .4, hn(x + s * w * .4) - .2, z), .018, 6, 'bronze', BRZ) for s in (-1, 1)]; M.b2((x - w / 2 - .06, y - .31, z - .06), (x + w / 2 + .06, y + .31, z + .06), 'bronze', BRZ, .02); [P_(M, (x, y, z + s * .065), w, h, sg, f) for s, f in ((1, 's'), (-1, 'n'))]
def names():  # the slab. The writing is drawn by life.js on top
    b = bxs('names')[0]; x, z = b['x'], b['z']; M = HL; M.b2((x - 1.5, 0, z - .2), (x + 1.5, .10, z + .2), 'verd', VERD, .02); M.b2((x - 1.48, .10, z - .19), (x + 1.48, 2.66, z + .19), 'stone', '#e2dac6', .02); M.b2((x - 1.5, 2.64, z - .2), (x + 1.5, 2.70, z + .2), 'bronze', BRZ, .012); [M.b2((x + s * 1.49 - .02, .1, z - .2), (x + s * 1.49 + .02, 2.66, z + .2), 'bronze', BRZ, .008) for s in (-1, 1)]; shade(M, x, z, 3.7, 1.3)
    sf(M, [[(x + a, y, z + .195) for a in (-1.4, 1.4)] for y in (.3, 2.5)], 'verd', VERD, (0, 0, 1)); P_(M, (x, 1.45, z + .2), 2.5, 1.2, 'map', 's')
def dirt():
    r = np.random.default_rng(12); K_ = ('dustd', 'gravel', 'stain', 'dustd', 'crack')
    for i in range(70): x, z = r.uniform(-28, 28), r.uniform(-75, -32); c = K_[i % 5]; w = r.uniform(1.4, 3.4); mark(at(x, z), x, z, w, w, c, r.random() * 6, .005 + (i % 6) * .0006)
    for x, z in ((-22, -40.6), (-8, -55), (2.6, -39), (11.8, -52.4), (24.4, -47), (18, -65), (-26, -67), (-1.8, -44)): mark(at(x, z), x, z, 1.7, 1.7, 'papers', r.random() * 6, .009)
    for i in range(26): x, z = r.uniform(-28, 28), r.uniform(-75, -31); w = r.uniform(1.0, 2.0); mark(at(x, z), x, z, w, w, 'papers', r.random() * 6, .009)
    for x, z in [(c[0], c[1]) for c in COL if c[1] < -40][::2]:  # what the wind from the tunnels left against the columns
        for i in range(7 if not LO else 3): a, d = r.random() * 6.3, r.uniform(.55, 1.0); at(x, z).box((x + d * math.cos(a), .03, z + d * math.sin(a)), (.21, .004, .297), 'cloth', '#c9c2ac', 0, (r.normal(0, .25), r.random() * 6, r.normal(0, .25)))
    for i in range(22): x, z = r.uniform(-28, 28), r.uniform(-75, -36.5); litter(at(x, z), x - 1.2, x + 1.2, z - 1.2, z + 1.2, 9, i, (.02, .13), '#b5aa92')
    for s, pl, z in (('w', -29.7, -49.6), ('w', -29.7, -65.4), ('e', 29.7, -57.8), ('e', 29.7, -73), ('w', -29.7, -33)): [dec(at(pl, z), wp(s, pl, z + d, 5.6 - abs(d), .012), 2.2, 3.4, c, FC[s]) for d, c in ((-.6, 'rust'),)]
    for x, z in ((-22.4, -46), (-20.4, -66), (3.2, -58), (17, -50)): pass
def baskets():  # luggage of the last evening
    for x, z, y, c in ((-2.9, -46.2, .5, '#6a3a2c'), (-2.6, -46.9, 1.1, '#3c5a58'), (13.4, -57.4, .2, '#9a7a44'), (-25.4, -52.2, 2.1, '#4a4038'), (24.2, -41.8, .4, '#6d2d2a'), (9.7, -36.4, 1.9, '#38485a')): M = at(x, z); C = Mesh('s'); C.b2((-.33, .03, -.11), (.33, .50, .11), 'coat', c, .035); C.b2((-.34, .24, -.115), (.34, .27, .115), 'bronze', BRZ, 0); C.tube([(-.1, .5, 0), (-.09, .57, 0), (.09, .57, 0), (.1, .5, 0)], .014, 5, 'dark', INK); M.merge(C, (x, 0, z), y); shade(M, x, z, 1., .5, y)
if __name__ == '__main__':
    vaults(); arches(); walls(); floors(); bores(); rooms(); furniture(); names(); dirt(); baskets(); [m.bake(20 if not LO else 14, 1.7, None, .3) for m in S.values()]; out('hall', list(S.values())); places('lamps', LAMPS); print('lamps', len(LAMPS))
