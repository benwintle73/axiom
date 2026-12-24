# The long corridor, the waiting hall with its tired tree, four side rooms.
from mc_lib import *
S, B, O = Mesh('corr'), Mesh('corrx'), Mesh('outc'); H = 3.; Wn = LAY['windows']['hall']; X = 2.05
ROOMS = [('w', -7.8, 'linen', 'b_linen'), ('e', -3.8, 'bath', 'b_bath'), ('w', -29.8, 'store', 'b_store'), ('e', -25.8, 'xray', 'b_xray')]
def shell():
    M = S; ho = {'w': {}, 'e': {}}
    dr = lambda s, a, b: [(z - .8, z + .8, 0, 2.3) for q, z, *_ in ROOMS if q == s and a < z < b]
    for s, x in (('w', -X), ('e', X)):
        for a, b in ((-13.15, 1.85), (-35.85, -21.85)): face(M, s, x, a, b, H, dr(s, a, b))
    face(M, 's', 1.85, -X, X, H, [(-.9, .9, 0, 2.3)]); face(M, 'n', -35.85, -X, X, H, [(-.9, .9, 0, 2.3)])
    for a, b in ((-6.85, -X), (X, 6.85)): face(M, 'n', -21.85, a, b, H); face(M, 's', -13.15, a, b, H)
    face(M, 'e', 6.85, -21.85, -13.15, H); face(M, 'w', -6.85, -21.85, -13.15, H, [(p, q, .8, 2.75) for p, q in Wn]); [sash(M, 'w', -6.85, a, b, .8, 2.75, seed=i + 7) for i, (a, b) in enumerate(Wn)]
    sheet(M, (-X, 0, 1.85), (2 * X, 0, 0), (0, 0, -37.7), 'lino', '#ffffff', 1.4, at=(-X, -1.85)); [sheet(M, (a, 0, -13.15), (6.85 - X, 0, 0), (0, 0, -8.7), 'lino', '#ffffff', 1.4, at=(a, 13.15)) for a in (-6.85, X)]
    M.b2((-7, H + .06, -36), (7, H + .3, 2), 'ceil', '#ffffff', 0); sheet(M, (-X, H, -35.85), (2 * X, 0, 0), (0, 0, 37.7), 'ceil', '#ffffff', 1.2); [sheet(M, (a, H, -21.85), (6.85 - X, 0, 0), (0, 0, 8.7), 'ceil', '#ffffff', 1.2) for a in (-6.85, X)]
    for z in (-3.7, -9.2, -13.15, -21.85, -26.2, -31.2): grid(M, [[(x, y, z + d) for x in np.linspace(-X, X, 6)] for y, d in ((H, -.16), (H - .17, -.15), (H - .22, -.10), (H - .23, 0), (H - .22, .10), (H - .17, .15), (H, .16))], 'ceil', '#ffffff', (0, -1, 0), ang=70)
    # rounded pilasters where the corridor opens into the hall
    for sx in (-1, 1):
        for z, e in ((-13.15, -1), (-21.85, 1)): M.tube([(sx * X, .0, z), (sx * X, H, z)], .055, 14, 'wall', '#ffffff')
    for sx in (-1, 1):  # oak rail for hands and trolleys, on brass brackets; lower steel guard
        s = 'w' if sx < 0 else 'e'
        for a, b in ((-13.0, 1.8), (-35.8, -22.0)):
            c = a
            for p, q in sorted([(z - .95, z + .95) for k, z, *_ in ROOMS if k == s and a < z < b]) + [(b, b)]:
                if p - c > .5:
                    n = max(2, int((p - c) / 1.2)); onwall(M, s, sx * X, c + .04, p - .04, .84, .95, .045, .085, 'wood', WOOD, .016); [onwall(M, s, sx * X, c + .3 + (p - c - .6) * i / (n - 1) - .02, c + .3 + (p - c - .6) * i / (n - 1) + .02, .87, .92, 0, .05, 'brass', BRASS, .006) for i in range(n)]
                c = q
    for z, k in zip((-1.5, -6.6, -11.6, -17.5, -23.6, -28.6, -33.8), (.1, .22, .34, .46, .58, .7, .82)): opal(M, 0, 2.66, z, H, .14, k)
    # ceiling services: lagged heating pipes and a tray of cables on hangers, all the way to the kitchens
    for x, r, y in ((-1.62, .075, 2.80), (-1.40, .055, 2.82)): lagged(M, [(x, y, 1.8), (x, y, -35.8)], r)
    M.b2((1.32, 2.83, -35.8), (1.72, 2.838, 1.8), 'steel', '#8d9698', 0); [M.b2((x - .004, 2.83, -35.8), (x + .004, 2.88, 1.8), 'steel', '#8d9698', 0) for x in (1.32, 1.72)]; [M.tube([(1.36 + i * .055, 2.858 + .008 * (i % 3), 1.8 - k * 3.76) if True else 0 for k in range(11)], .016 + .004 * (i % 2), 6, 'dark', ('#1c1d20', '#3a3c40', '#6a2f28', '#23303c')[i % 4], caps=False) for i in range(6)]
    for i in range(14 if not LO else 7): z = .4 - i * (2.75 if not LO else 5.5); [M.cyl((x, 2.8, z), (x, H, z), .006, 5, 'steel', STEEL) for x in (-1.75, -1.27, 1.30, 1.74)]; M.b2((-1.76, 2.70, z - .015), (-1.26, 2.72, z + .015), 'steel', STEEL, 0); M.b2((1.29, 2.815, z - .02), (1.75, 2.83, z + .02), 'steel', STEEL, 0)
    for z, t in ((-1.4, 0), (-12.6, 0), (-22.4, 0), (-35.0, 0)): exitbox(M, 0, 2.52 if z > -13 or z < -30 else 2.5, z, 0, H)
    # door frames: wood, brass plates at a grown-up's height, kick guards
    for (s, z, _, c) in ROOMS:
        x = -X if s == 'w' else X; [onwall(M, s, x, p, q, 0, 2.38, 0, .03, 'wood', WOOD, .008) for p, q in ((z - .9, z - .8), (z + .8, z + .9))]; onwall(M, s, x, z - .94, z + .94, 2.3, 2.42, 0, .038, 'wood', WOOD, .01); plate_(M, s, x, z + (1.32 if s == 'w' else -1.32), 1.55, .09, c)
        D = Mesh('d'); D.box((.40, 1.14, 0), (.80, 2.26, .045), 'wood', WOOD, .006); [D.box((.40, y, e * .024), (.60, h, .012), 'wood', '#5a3822', .006) for y, h in ((.55, .75), (1.55, .9)) for e in (-1, 1)]; [D.lathe([(.026, 0), (.03, .02), (.012, .03), (.012, .055)], 10, 'brass', BRASS, (.72, 1.0, e * .022), (e * P2, 0, 0)) for e in (1, -1)]; D.box((.40, .16, 0), (.76, .26, .052), 'steel', STEEL, .003)
        sx = -1 if s == 'w' else 1; M.merge(D, (sx * (2.38), 0, z - .78 if s == 'w' else z + .78), 0 if sx > 0 else np.pi) if 0 else M.merge(D, (sx * 2.37, 0, z - .77), (-.12 if s == 'e' else np.pi + .12))
    for s, p, q in (('s', 1.85, 1), ('n', -35.85, -1)): [onwall(M, s, p, a, b, 0, 2.38, 0, .035, 'wood', WOOD, .01) for a, b in ((-1.02, -.9), (.9, 1.02))]; onwall(M, s, p, -1.06, 1.06, 2.3, 2.44, 0, .045, 'wood', WOOD, .012)
    plate_(M, 'n', -35.85, 1.5, 1.5, .10, 'b_kit'); plate_(M, 's', 1.85, 1.48, 1.5, .10, 'b_w6')
    # on the walls
    W = lambda s, a, y, h, c, r=0., d=.003: plate_(M, s, -X if s == 'w' else X, a, y, h, c, d, roll=r)
    W('w', -5.4, 1.75, .30, 'dir2'); W('e', -7.6, 1.78, .34, 'dir2'); W('e', -29.8, 1.75, .32, 'dir4'); W('w', -26.4, 1.75, .30, 'dir1'); W('e', -9.6, 1.62, .62, 'post2'); W('w', -2.2, 1.6, .60, 'post3'); W('w', -34.3, 1.62, .60, 'post0'); W('e', -33.4, 1.6, .60, 'post1'); framed(M, 'e', X, -22.9, 1.6, .52, 'fire', RED); framed(M, 'w', -X, -11.6, 1.6, .52, 'fire', RED)
    for z, c, r in ((-1.2, 'kid4', .03), (-1.7, 'kid1', -.05), (-10.3, 'kid3', .04)): W('e' if z < -5 else 'w', z if z > -5 else -11.6, 1.05 if z > -5 else 1.25, .26, c, r)
    [radiator(M, s, sx * X, z, 12, .62) for s, sx, z in (('w', -1, -5.2), ('e', 1, -11.4), ('w', -1, -24.6), ('e', 1, -31.6))]
    for s, x, z in (('e', X, -1.2), ('w', -X, -32.6)): firehose(M, s, x, z)
    for s, x, z in (('w', -X, -9.6), ('e', X, -34.6)): extinguisher(M, s, x, z)
    for a, b, s in (((-1.95, 2.9, -13.3), (0, 2.75, -17.5), .22), ((1.95, 2.9, -13.3), (0, 2.75, -17.5), .22), ((-1.95, 2.9, -21.7), (0, 2.75, -17.5), .22), ((1.95, 2.9, -21.7), (0, 2.75, -17.5), .22), ((-6.7, 2.85, -13.4), (-2.1, 2.85, -13.4), .3), ((2.1, 2.85, -21.6), (6.7, 2.85, -21.6), .3)): chain(M, a, b, s, p=.12, r=.06)
def firehose(M, side, x, z):
    onwall(M, side, x, z - .36, z + .36, .95, 1.75, 0, .05, 'coat', RED, .01); C = Mesh('c'); C.lathe([(.05, 0), (.05, .02), (.28, .02), (.29, .035), (.05, .035)], 26, 'coat', RED); C.lathe([(.05, .13), (.28, .13), (.29, .145), (.05, .145)], 26, 'coat', RED); [C.tube([(r * math.cos(a), .04 + k * .034 + .0, r * math.sin(a)) for a in np.linspace(0, 6.283, 22)], .017, 6, 'dark', '#3a3634', caps=False) for k in range(3) for r in (.25, .215)]; n = AX[side][1]; Q = Mesh('q'); R = Rm((0, 0, -P2 if side == 'w' else P2))
    for m, t in C.parts.items(): Q.parts.setdefault(m, []).extend((p @ R.T, nn @ R.T, u_, c, R @ q, a) for p, nn, u_, c, q, a in t)
    M.merge(Q, wp(side, x, z, 1.38, .05)); M.tube([wp(side, x, z + .2, 1.2, .12), wp(side, x, z + .3, .9, .13), wp(side, x, z + .24, .70, .12), wp(side, x, z + .16, .82, .12)], .017, 7, 'dark', '#3a3634'); M.tube([wp(side, x, z + .16, .82, .12), wp(side, x, z + .13, .98, .12)], .018, 8, 'brass', BRASS)
def extinguisher(M, side, x, z): c = np.array(wp(side, x, z, .55, .11)); M.lathe([(.07, 0), (.08, .01), (.08, .40), (.07, .45), (.03, .48), (.03, .53)], 18, 'coat', RED, c, ang=50); M.box(c + (0, .55, 0), (.05, .03, .14), 'dark', BLK, .008); M.tube([c + (0, .52, .04), c + (.02, .46, .10), c + (.0, .2, .105)], .011, 7, 'dark', BLK); onwall(M, side, x, z - .05, z + .05, .62, .92, 0, .03, 'steel', STEEL, .004)
def wheelchair(fold_=0.):
    C = Mesh('w'); st = '#9aa4a8'
    for s in (-1, 1):
        x = s * .27; C.merge(ring_(.30, .017, 'dark', BLK), (x + s * .05, .30, .12)); C.merge(ring_(.27, .008, 'steel', st), (x + s * .085, .30, .12)); C.cyl((x, .30, .12), (x + s * .07, .30, .12), .02, 10, 'steel', st); [C.cyl((x + s * .05, .30, .12), (x + s * .05, .30 + .29 * math.sin(a), .12 + .29 * math.cos(a)), .0025, 4, 'steel', st) for a in np.arange(14) * .4488]
        C.tube([(x, .14, -.38), (x, .48, -.32), (x, .50, .22), (x, .96, .30), (x, .97, .42)], .012, 8, 'steel', st); C.tube([(x, .50, -.20), (x, .70, -.18), (x, .70, .20)], .012, 8, 'steel', st); C.box((x, .715, -.0), (.05, .03, .32), 'dark', '#2a2422', .01); C.cyl((x, .97, .42), (x, .97, .52), .016, 9, 'dark', BLK); C.merge(ring_(.07, .014, 'dark', BLK, 12), (x, .075, -.34)); C.box((x - s * .10, .12, -.46), (.15, .012, .13), 'dark', BLK, .004)
    n = 8; [grid(C, [[(-.26 + .52 * i / n, .50 - .05 * math.sin(math.pi * i / n) + d * .004, z) for i in range(n + 1)] for z in (-.28, -.05, .2)], 'cloth', '#3a2320', (0, d, 0)) for d in (1, -1)]; [grid(C, [[(-.26 + .52 * i / n, y, .235 + (y - .5) * .17 + .05 * math.sin(math.pi * i / n) + d * .004) for i in range(n + 1)] for y in (.54, .75, .94)], 'cloth', '#3a2320', (0, 0, d)) for d in (1, -1)]; return C
def ring_(R, r, mat, tint, n=24): M = Mesh('r'); M.tube([(0, R * math.sin(a), R * math.cos(a)) for a in np.linspace(0, 2 * np.pi, n + 1)], r, 7, mat, tint, caps=False); return M
def gurney():
    G = Mesh('g'); [G.tube([(x, .12, -.85), (x, .52, -.7), (x, .56, .7), (x, .12, .85)], .016, 8, 'steel', STEEL) for x in (-.26, .26)]; [G.strut((-.26, .54, z), (.26, .54, z), .03, .03, 'steel', STEEL) for z in (-.6, 0, .6)]; [caster(G, x, z, .06) for x in (-.26, .26) for z in (-.85, .85)]; [G.cyl((x, .55, z), (x, .74, z), .02, 9, 'steel', STEEL) for x in (-.2, .2) for z in (-.6, .6)]; G.box((0, .75, 0), (.64, .03, 1.95), 'steel', STEEL, .008); G.box((0, .81, 0), (.62, .10, 1.92), 'dark', '#2b3a3a', .035, seg=3); [G.tube([(s * .33, .75, -.6), (s * .36, .98, -.55), (s * .36, .98, .45), (s * .33, .75, .5)], .012, 8, 'steel', STEEL) for s in (-1, 1)]; pillow(G, (0, .91, -.72), .44, .32, .11, SHEET)
    n = 18 if not LO else 9; r = np.random.default_rng(6); [grid(G, [[(-.40 + .80 * i / n, (.872 + .012 * math.sin(i * 2.1 + k * 5) + .02 * math.sin(k * 14)) if .1 < i / n < .9 else .872 - (.26 if (i == 0 or i == n) else .1), -.42 + 1.32 * k + .02 * math.sin(i)) for i in range(n + 1)] for k in np.linspace(0, 1, 12)], 'cloth', '#dfe3e2', (0, d, 0), ang=80) for d in (1,)]; return G
def hall():
    M = B
    for b in bxs('seats'):  # bentwood rows on iron frames
        x, z = b['x'], b['z']; f = 1 if z > -17.5 else -1; C = Mesh('s')
        for i in range(4):
            c = -1.125 + i * .75; n = 12 if not LO else 6; P = [(.02, .43, -.30), (.0, .455, -.28), (.0, .43, -.05), (.0, .42, .10), (.0, .45, .19), (.0, .56, .235), (.0, .78, .27), (.0, .86, .30)]
            for d in (1, -1): grid(C, [[(c + .33 * t, y + .010 * (1 - t * t) * -1 + d * .006, z_ + (d * .006)) for t in np.linspace(-1, 1, 5)] for _, y, z_ in P], 'wood', OAK, lambda p, d=d: np.array([0, .6 * d, -.8 * d]), ang=80)
        for c in (-1.5, -.75, 0, .75, 1.5): C.tube([(c, 0, -.28), (c, .40, -.22), (c, .42, .12), (c, .0, .30)], .016, 8, 'dark', '#20262a'); C.tube([(c, .42, .12), (c, .85, .30)], .014, 8, 'dark', '#20262a'); C.tube([(c, .42, -.24), (c, .62, -.24), (c, .63, .16)], .012, 8, 'dark', '#20262a')
        C.strut((-1.5, .40, .0), (1.5, .40, .0), .04, .03, 'dark', '#20262a'); M.merge(C, (x, 0, z), 0 if f > 0 else np.pi); dec(M, (x, .005, z), 3.4, 1.1, 'shade', 'u')
    # a coat, a bear and a paper left behind
    M.merge(bear(), (4.2, .46, -15.62), 0); M.box((-5.2, .468, -15.6), (.30, .012, .40), 'coat', '#d8d2c0', .002, (0, .4, 0)); [M.quad((-3.9 + .0, .46, -19.35), .001, .001, 'print', CARD['c_w'])]
    # the tree: rings of fir branches, a tin bucket, a star, paper and glass
    t = bxs('tree')[0]; x, z = t['x'] - .05, t['z']; r = np.random.default_rng(5); M.lathe([(.17, 0), (.21, .28), (.22, .29), (.20, .29), (.18, .05)], 18, 'coat', '#8a3a30', (x, 0, z)); M.cyl((x, .1, z), (x, 1.95, z), .028, 8, 'wood', WOOD, r2=.008); M.lathe([(.18, .24), (.01, .27)], 12, 'coat', '#3a2c20', (x, 0, z)); ry = CARD['pine']
    for i in range(15 if not LO else 8):
        k = i / (14 if not LO else 7); y = .42 + k * 1.42; L_ = .66 * (1 - k) ** .85 + .12; n = int(9 - 4 * k)
        for j in range(n):
            a = j / n * 6.283 + i * 1.1 + r.uniform(-.2, .2); l = L_ * r.uniform(.85, 1.12); w = l * .52; dr = -.34 - .22 * (1 - k) + r.uniform(-.08, .08); Q = Mesh('q'); v = np.array([[0, 0, -w / 2], [l * .55, l * .55 * dr * .7, -w / 2], [l, l * dr * 1.25, -w / 2], [0, .02, w / 2], [l * .55, .02 + l * .55 * dr * .7, w / 2], [l, l * dr * 1.25, w / 2]]); u0, v0, u1, v1 = ry; um = (u0 + u1) / 2
            Q.add(v, [[3, 4, 1, 0], [4, 5, 2, 1]], 'needle', '#ffffff', uv=[[(u0, v1), (um, v1), (um, v0), (u0, v0)], [(um, v1), (u1, v1), (u1, v0), (um, v0)]], ang=60, ao=.35 + .65 * k); M.merge(Q, (x, y, z), a)
            if j % 3 == i % 3 and k < .95: c = ('#c23a30', '#d8a63c', '#4d7fb0', '#d8d4cc')[(i + j) % 4]; q = (x + math.cos(a) * l * .86, y + l * dr * .98 - .05, z - math.sin(a) * l * .86); M.lathe([(.003, -.034), (.026, -.022), (.034, 0), (.026, .022), (.008, .034), (.008, .046)], 10, 'gloss', c, q)
    S5 = [(.10 * math.cos(P2 + i * .6283) * (1 if i % 2 == 0 else .42), .10 * math.sin(P2 + i * .6283) * (1 if i % 2 == 0 else .42)) for i in range(10)]; M.extrude(S5, .012, 'brass', BRASS, (x, 2.0, z), (0, P2 + .1, 0)); chain(M, (x - .5, .75, z + .2), (x - .1, 1.25, z + .35), .08, p=.08, r=.036); chain(M, (x - .1, 1.25, z + .35), (x - .3, 1.55, z - .1), .05, p=.08, r=.036); dec(M, (x, .005, z), 1.5, 1.5, 'shade', 'u'); [M.box((x - .45 + .28 * i, .07 + .02 * i, z + .32 - .5 * (i % 2)), (.22, .14 + .04 * i, .18), 'coat', ('#4d7fb0', '#c23a30', '#d8a63c')[i], .004, (0, .4 * i, 0)) for i in range(3)]
    # tea hatch and noticeboard on the east wall, a wheeled bed waiting by the west windows
    onwall(M, 'e', 6.85, -21.2, -19.0, 0, .98, 0, .55, 'wood', WOOD, .01); onwall(M, 'e', 6.85, -21.25, -18.95, .98, 1.03, 0, .62, 'wood', OAK, .01); M.lathe([(.16, 0), (.17, .02), (.16, .04), (.16, .38), (.12, .44), (.03, .46), (.03, .49)], 22, 'steel', STEEL, (6.45, 1.03, -20.6), ang=50); M.tube([(6.29, 1.12, -20.6), (6.22, 1.12, -20.6), (6.22, 1.08, -20.6)], .010, 8, 'brass', BRASS); cups(M, 6.4, 1.03, -20.0, 7); onwall(M, 'e', 6.85, -16.0, -14.0, 1.15, 2.05, 0, .025, 'wood', OAK, .006); onwall(M, 'e', 6.85, -15.94, -14.06, 1.21, 1.99, .02, .03, 'cloth', '#6b7a5a', 0)
    for z, y, h, c, r in ((-15.7, 1.62, .42, 'post0', .02), (-15.25, 1.55, .30, 'heat', -.05), (-14.8, 1.66, .28, 'kick', .06), (-14.35, 1.6, .34, 'cal', 0), (-14.85, 1.34, .16, 'photo4', .1), (-15.3, 1.32, .15, 'photo0', -.08)): plate_(M, 'e', 6.85, z, y, h, c, .031, False, r)
    plate_(M, 'n', -21.85, -4.4, 2.15, .26, 'dir3'); plate_(M, 's', -13.15, 4.4, 2.15, .26, 'dir3'); radiator(M, 'n', -21.85, 4.6, 16); radiator(M, 's', -13.15, -4.6, 16); [radiator(M, 'w', -6.85, (a + b) / 2, 14, .58) for a, b in Wn]; plate_(M, 's', -13.15, -3.0, 1.6, .6, 'post2', .002); plate_(M, 'n', -21.85, 3.1, 1.6, .6, 'post3', .002)
    M.merge(gurney(), (-5.9, 0, -17.6), .06); M.merge(wheelchair(), (5.7, 0, -13.75), 2.7); dec(M, (-5.9, .005, -17.6), 1.5, 2.6, 'shade', 'u')
    # corridor furniture, all against the walls and out of the porters' way
    M.merge(wheelchair(), (-1.66, 0, -1.0), 1.75); M.merge(wheelchair(), (1.62, 0, -24.0), -1.4) if 0 else None; drip(M, 1.72, -13.9, .7) if 0 else drip(M, -1.75, -34.9, .7)
    for s, x, a, w in (('e', 1.78, -9.3, .9), ('w', -1.78, -23.4, .8)): sx = 1 if x > 0 else -1; M.b2((x - .24, .40, a - w / 2), (x + .24, .45, a + w / 2), 'wood', OAK, .012); [M.strut((x + i * .2, 0, a + j * (w / 2 - .08)), (x + i * .2, .4, a + j * (w / 2 - .08)), .04, .04, 'wood', WOOD) for i in (-1, 1) for j in (-1, 1)]; dec(M, (x, .005, a), .8, w + .4, 'shade', 'u')
    bucket(M, 1.7, -32.75); M.cyl((1.75, .2, -32.75), (1.98, 1.45, -32.6), .012, 7, 'wood', OAK); r = np.random.default_rng(2)
    for z in (-3, -8, -14.5, -17, -20, -25, -30, -34): dec(M, (r.uniform(-.8, .8), .004, z), 1.3, .4, 'scuff', 'u', roll=P2 + r.uniform(-.3, .3))
def bucket(M, x, z, y=0): M.lathe([(.11, 0), (.145, .26), (.15, .265), (.14, .265), (.105, .02)], 18, 'steel', '#9aa4a8', (x, y, z)); M.tube([(x - .145, .25 + y, z), (x - .1, .36 + y, z + .06), (x + .1, .36 + y, z + .06), (x + .145, .25 + y, z)], .004, 5, 'steel', STEEL)
def bear():
    M = Mesh('b'); t = '#a8743c'; ball = lambda c, a, b, col=t: loft(M, [((c[0], c[1] + b * math.cos(q), c[2]), a * math.sin(q) + .001, a * math.sin(q) + .001) for q in np.linspace(3.1, .04, 8)], 'cloth', col, 14, 80, False)
    ball((0, .09, 0), .075, .09); ball((0, .21, -.01), .06, .058); [ball((s * .045, .26, -.005), .022, .022) for s in (-1, 1)]; ball((0, .20, -.06), .026, .022, '#d8b888'); [ball((s * .02, .222, -.062), .006, .006, '#101010') for s in (-1, 1)]; [M.tube([(s * .05, .15, -.02), (s * .10, .09, -.06)], .024, 8, 'cloth', t) for s in (-1, 1)]; [M.tube([(s * .04, .03, -.04), (s * .06, .025, -.14)], .028, 8, 'cloth', t) for s in (-1, 1)]; return M
def rooms():
    M = B
    for s, z, kind, _ in ROOMS:
        sx = -1 if s == 'w' else 1; far, near = sx * 5.45, sx * 2.35; o = 'e' if s == 'w' else 'w'; x0, x1 = sorted((far, near)); face(M, s, far, z - 2.25, z + 2.25, H); face(M, o, near, z - 2.25, z + 2.25, H, [(z - .8, z + .8, 0, 2.3)]); face(M, 'n', z - 2.25, x0, x1, H); face(M, 's', z + 2.25, x0, x1, H)
        a, b = sorted((near, sx * 2.05)); fl = 'lino'; sheet(M, (x0, 0, z + 2.25), (x1 - x0, 0, 0), (0, 0, -4.5), fl, '#ffffff', 1.4, at=(x0, -z - 2.25)); sheet(M, (a, 0, z + .8), (b - a, 0, 0), (0, 0, -1.6), fl, '#ffffff', 1.4, at=(a, -z - .8)); sheet(M, (x0, H, z - 2.25), (x1 - x0, 0, 0), (0, 0, 4.5), 'ceil', '#ffffff', 1.2)
        M.cyl((sx * 3.9, H - .25, z), (sx * 3.9, H, z), .006, 6, 'dark', BLK); M.lathe([(.12, 0), (.10, .03), (.03, .10), (.02, .13)], 16, 'enamel', '#4a6a5a', (sx * 3.9, H - .38, z), capb=False)
        cx, cz = sx * 5.1, z + 1.4  # what the layout calls a cupboard: open shelves, .6 deep 1.4 long 1.9 high
        [M.b2((cx - .28, 0, cz + q * .69 - .02), (cx + .28, 1.9, cz + q * .69 + .02), 'wood', '#cfc4a4', .005) for q in (-1, 1)]; ys = (.08, .52, .96, 1.40, 1.87); [M.b2((cx - .28, y, cz - .68), (cx + .28, y + .025, cz + .68), 'wood', '#cfc4a4', .004) for y in ys]; dec(M, (cx, .005, cz), 1.0, 1.9, 'shade', 'u'); r = np.random.default_rng(int(abs(z * 10)))
        for y in ys[:-1]:
            for q in np.linspace(-.5, .5, 4):
                if kind in ('linen', 'bath') : [M.box((cx - sx * .02 + r.uniform(-.02, .02), y + .055 + k * .058, cz + q), (.44, .052, .27), 'cloth', (SHEET, '#dfe3e2', '#c9d4d0', '#d8ccb4')[r.integers(4)], .018, (0, r.uniform(-.05, .05), 0), seg=2) for k in range(r.integers(2, 6))]
                elif kind == 'xray': M.box((cx, y + .18, cz + q), (.36, .30, .20 + r.uniform(0, .06)), 'coat', ('#b9a47c', '#8a9a94', '#c9c0a8')[r.integers(3)], .004, (0, r.uniform(-.06, .06), 0))
                else: (M.box((cx, y + .13, cz + q), (.40, .22, .26), 'coat', '#b08a58', .004, (0, r.uniform(-.1, .1), 0)) if r.random() < .6 else [jar(M, cx - .1 + .1 * k, y + .025, cz + q, '#9ab0aa', .045, .17) for k in range(3)])
        if kind == 'linen': [M.lathe([(.26, 0), (.29, .3), (.30, .66), (.29, .66), (.27, .05)], 18, 'cloth', '#b9a880', (sx * 3.2, 0, z + q)) for q in (1.8, 1.15)]; [pillow(M, (sx * 3.2, .64, z + q), .52, .5, .24, SHEET, (.1, q, .1)) for q in (1.8, 1.15)]; [fold_stack(M, sx * 4.4, .0, z - 1.85, k) for k in range(3)]; plate_(M, 'n', z - 2.25, sx * 3.2, 1.3, .3, 'heat', .002)
        if kind == 'bath':
            T = Mesh('t'); loft(T, [((0, y, 0), a, b_, 3.4) for y, a, b_ in ((.17, .24, .60), (.22, .30, .68), (.40, .34, .76), (.56, .36, .80), (.60, .40, .84), (.62, .39, .83))], 'enamel', '#f0eee6', 28, caps=False); loft(T, [((0, y, 0), a, b_, 3.4) for y, a, b_ in ((.62, .39, .83), (.60, .35, .79), (.42, .32, .74), (.26, .24, .62), (.24, .05, .2))], 'enamel', '#f4f2ea', 28, caps=False); [T.lathe([(.03, 0), (.045, .02), (.03, .10), (.05, .19)], 10, 'brass', BRASS, (i * .22, 0, j * .56)) for i in (-1, 1) for j in (-1, 1)]; [T.tube([(i * .08, 0, -.86), (i * .08, .72, -.86), (i * .08, .74, -.74)], .013, 8, 'brass', BRASS) for i in (-1, 1)]; M.merge(T, (sx * 4.3, 0, z - 1.35), P2); onwall(M, 'n', z - 2.25, x0, x1, 0, 1.5, 0, .015, 'wtile', '#ffffff', 0); onwall(M, s, far, z - 2.25, z + .6, 0, 1.5, 0, .015, 'wtile', '#ffffff', 0); M.b2((sx * 3.1 - .2, .42, z + 1.7), (sx * 3.1 + .2, .45, z + 2.1), 'wood', OAK, .01); [M.strut((sx * 3.1 + i * .15, 0, z + 1.9 + j * .15), (sx * 3.1 + i * .15, .42, z + 1.9 + j * .15), .03, .03, 'wood', OAK) for i in (-1, 1) for j in (-1, 1)]; dec(M, (sx * 4.3, .005, z - 1.35), 2.0, 1.2, 'shade', 'u')
        if kind == 'store': M.merge(wheelchair(), (sx * 4.7, 0, z - 1.5), 2.4); M.merge(wheelchair(), (sx * 3.6, 0, z - 1.75), 2.9); [drip(M, sx * (3.0 + .35 * i), z + 1.9 - .1 * i, i, False) for i in range(3)]; bucket(M, sx * 4.4, z + 1.7)
        if kind == 'xray': M.b2((sx * 4.6 - .35, .72, z - 2.0), (sx * 4.6 + .35, .76, z - .6), 'wood', OAK, .01); [M.strut((sx * 4.6 + i * .3, 0, z - 1.3 + j * .62), (sx * 4.6 + i * .3, .72, z - 1.3 + j * .62), .05, .05, 'wood', WOOD) for i in (-1, 1) for j in (-1, 1)]; onwall(M, 'n', z - 2.25, sx * 3.7 - .5, sx * 3.7 + .5, 1.2, 1.85, 0, .10, 'enamel', '#dcdcd4', .01); xrays(M, sx * 3.7, z - 2.25 + .102); M.merge(gurney(), (sx * 3.2, 0, z + 1.4), .1)
def fold_stack(M, x, y, z, k): [M.box((x - .5 + k * .55, .05 + i * .075, z), (.46, .07, .36), 'blanket', ('#9db4bb', '#c9b98f', '#8fa88f')[k], .02, (0, .03 * (i % 3 - 1), 0), seg=2) for i in range(4 + 2 * k)]
def xrays(M, x, z):  # a chest and two hands clipped to a dead light box
    for s in (-1, 1): M.quad((x + s * .24, 1.52, z), .42, .54, 'print', CARD['c_k'], ao=1.)
    [M.tube([(x - .24 + q * .03, 1.36 + i * .05, z + .002), (x - .24 + q * .12, 1.38 + i * .052, z + .002), (x - .24 + q * .15, 1.34 + i * .05, z + .002)], .006, 4, 'coat', '#8f9ca4') for i in range(7) for q in (-1, 1)]; M.tube([(x - .24, 1.30, z + .002), (x - .24, 1.74, z + .002)], .011, 5, 'coat', '#a4b0b8'); [M.tube([(x + .24, 1.40, z + .002), (x + .24 + a * .05, 1.52, z + .002), (x + .24 + a * .11, 1.62 + .06 * (1 - abs(a)), z + .002)], .008, 5, 'coat', '#8f9ca4') for a in (-1, -.5, 0, .5, 1)]
def outside():
    M = O; sn = '#b9cdf0'; N_ = 14; grid(M, [[(-11 - 90 * math.cos(e) * math.cos(a), 90 * math.sin(e) - 8, -17 + 90 * math.cos(e) * math.sin(a)) for a in np.linspace(-1.55, 1.55, N_)] for e in np.linspace(-.05, 1.3, 5)], 'out', '#8fa3c4', lambda p: np.array([1., 0, 0]), ao=1.); M.b2((-60, -5.2, -60), (-7.2, -5, 20), 'out', '#7f95bd', 0)
    M.b2((-26, -5, -34), (-17, 4.4, -2), 'out', '#2a3648', 0); M.b2((-26.3, 4.4, -34.3), (-16.7, 4.7, -1.7), 'out', sn, .05)
    for y in (2.6, -.4, -3.4):
        for z in np.arange(-32.5, -3, 2.3): M.quad((-16.98, y, z), 1.05, 1.7, 'out', [0, 0, 1, 1], (0, P2, 0), '#10161f', 0, 1.); M.b2((-17, y - .92, z - .6), (-16.85, y - .84, z + .6), 'out', sn, 0); M.b2((-17.0, y - .85, z - .02), (-16.95, y + .85, z + .02), 'out', '#3a4459', 0)
if __name__ == '__main__': shell(); hall(); rooms(); outside(); [m.bake(22 if not LO else 10, 1.2, 0., .30) for m in (S, B)]; out('corr', [S, B, O])
