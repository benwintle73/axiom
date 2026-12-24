# Ward 6: room, windows, eleven beds, nurse's desk, television, medicine cupboard, the white city outside.
from mc_lib import *
X0, X1, Z0, Z1, H = -6.85, 6.85, 2.15, 21.85, 3.4; S, B, O = Mesh('ward'), Mesh('wardx'), Mesh('outw'); Wn = LAY['windows']
def shell():
    M = S; ho = lambda q, a, b: [(p, r, a, b) for p, r in q]
    face(M, 'n', Z0, X0, X1, H, [(-.9, .9, 0, 2.3)]); face(M, 's', Z1, X0, X1, H, ho(Wn['south'], .95, 3.05)); face(M, 'w', X0, Z0, Z1, H, ho(Wn['west'], 1.15, 3.05)); face(M, 'e', X1, Z0, Z1, H)
    [sash(M, 's', Z1, a, b, .95, 3.05, seed=i) for i, (a, b) in enumerate(Wn['south'])]; [sash(M, 'w', X0, a, b, 1.15, 3.05, seed=i + 3) for i, (a, b) in enumerate(Wn['west'])]
    sheet(M, (X0, .0, Z1), (X1 - X0, 0, 0), (0, 0, Z0 - Z1), 'lino', '#ffffff', 1.4, at=(X0, -Z1)); sheet(M, (-.92, .0, 2.17), (1.84, 0, 0), (0, 0, -.34), 'lino', '#ffffff', 1.4, at=(-.92, -2.17)); M.box((0, .003, 2.0), (1.80, .008, .055), 'brass', '#b8935a', .003); sheet(M, (X0, H, Z0), (X1 - X0, 0, 0), (0, 0, Z1 - Z0), 'ceil', '#ffffff', 1.2)
    M.b2((-7, H + .06, 2), (7, H + .3, 22), 'ceil', '#ffffff', 0)
    # downstand beams with a rounded nose, cornice
    for z in (5.3, 8.7, 12.0, 15.6, 19.0): grid(M, [[(x, y, z + d) for x in np.linspace(X0, X1, 12)] for y, d in ((H, -.17), (H - .22, -.16), (H - .27, -.12), (H - .28, 0), (H - .27, .12), (H - .22, .16), (H, .17))], 'ceil', '#ffffff', lambda p, z=z: (0, -1, 0), ang=70)
    for s, pl, a, b in (('n', Z0, X0, X1), ('s', Z1, X0, X1), ('w', X0, Z0, Z1), ('e', X1, Z0, Z1)): grid(M, [[wp(s, pl, q, y, d) for q in np.linspace(a, b, 14)] for y, d in ((H - .15, 0), (H - .14, .018), (H - .11, .022), (H - .06, .05), (H - .02, .10), (H, .11))], 'ceil', '#ffffff', AX[s][1], ang=70)
    for k, z in enumerate((17.6, 11.6, 5.6)): [opal(M, x, 2.92, z, H, .17, .12 + .25 * k + .1 * j) for j, x in enumerate((-3.1, 3.1))]
    # door architrave, brass plate, exit, clock, television
    for p, q in ((-1.02, -.9), (.9, 1.02)): onwall(M, 'n', Z0, p, q, 0, 2.38, 0, .035, 'wood', WOOD, .01)
    onwall(M, 'n', Z0, -1.06, 1.06, 2.3, 2.44, 0, .045, 'wood', WOOD, .012); plate_(M, 'n', Z0, 1.42, 1.5, .10, 'b_w6'); exitbox(M, 0, 2.60, Z0 + .10, 0, H)
    M.lathe([(.23, 0), (.235, .03), (.20, .055), (.20, .04)], 28, 'wood', WOOD, (-1.75, 2.72, Z0), (P2, 0, 0), capt=False); M.quad((-1.75, 2.72, Z0 + .042), .40, .40, 'dial', [0, 0, 1, 1], ao=1.)
    T = Mesh('t'); T.box((0, 0, 0), (1.02, .62, .05), 'dark', BLK, .010); T.box((0, 0, -.04), (.6, .4, .05), 'dark', BLK, .01); T.quad((0, .008, .0262), .97, .546, 'tv', [0, 0, 1, 1], ao=1.); T.box((.44, -.295, .026), (.03, .008, .004), 'lume', '#5a0a06', 0); P = Mesh('p')
    for t in list(T.parts): P.parts.setdefault(t, [])
    R = Rm((.16, 0, 0)); [P.parts[m].extend((p @ R.T, n @ R.T, u_, c, R @ q, a) for p, n, u_, c, q, a in t) for m, t in T.parts.items()]; M.merge(P, (3.4, 2.42, Z0 + .42), 0); M.tube([(3.4, 2.42, Z0 + .36), (3.4, 2.44, Z0 + .18), (3.4, 2.44, Z0)], .02, 8, 'dark', BLK); M.b2((3.3, 2.3, Z0), (3.5, 2.58, Z0 + .02), 'dark', BLK)
    # walls: the nurse's board, fire map, posters, drawings at the height of whoever drew them
    framed(M, 'n', Z0, 5.15, 1.72, .72, 'beds', '#b9bcb8'); framed(M, 'n', Z0, -3.05, 1.62, .55, 'fire', RED); plate_(M, 'n', Z0, -4.3, 1.7, .62, 'post1', .002); plate_(M, 'n', Z0, -4.95, 1.66, .34, 'cal', .006)
    plate_(M, 'e', X1, 4.0, 1.72, .60, 'post0', .002); plate_(M, 'e', X1, 21.1, 1.7, .62, 'post3', .002); plate_(M, 'w', X0, 3.3, 1.7, .62, 'post2', .002)
    for z, c, r in ((3.1, 'kid0', .03), (3.55, 'kid3', -.04), (4.95, 'kid2', .02)): plate_(M, 'e', X1, z, 1.02 if z < 4 else 1.72, .27, c, .001, roll=r)
    for z, c in ((8.6, 'photo0'), (12.0, 'photo2')): plate_(M, 'e', X1, z, 1.3, .16, c, .001, roll=.05)
    # sink with long hospital taps
    x, z = -4.35, Z0; loft(M, [((x, y, z + d), a, b, 3.2) for y, d, a, b in ((.60, .16, .14, .12), (.64, .20, .23, .17), (.76, .23, .27, .22), (.80, .23, .28, .225))], 'enamel', '#eeeeea', 24, caps=True); M.lathe([(.05, 0), (.045, .02), (.045, .1), (.03, .12)], 10, 'enamel', '#eeeeea', (x, .5, z + .17)); M.tube([(x, .5, z + .17), (x, .36, z + .17), (x, .30, z + .12), (x, .30, z)], .024, 9, 'steel', STEEL)
    for s in (-1, 1): M.tube([(x + s * .09, 1.02, z), (x + s * .09, 1.02, z + .09)], .014, 8, 'steel', STEEL); M.box((x + s * .13, 1.045, z + .10), (.13, .012, .02), 'steel', STEEL, .005, (0, 0, s * .2))
    M.tube([(x, 1.02, z + .03), (x, 1.02, z + .12), (x, 1.05, z + .19), (x, 1.01, z + .22), (x, .97, z + .225)], .012, 9, 'steel', STEEL); M.tube([(x - .09, 1.02, z + .05), (x + .09, 1.02, z + .05)], .013, 8, 'steel', STEEL); onwall(M, 'n', Z0, x - .42, x + .42, .80, 1.42, 0, .012, 'wtile', '#ffffff', 0); onwall(M, 'n', Z0, x + .52, x + .66, 1.2, 1.4, 0, .10, 'enamel', PALE, .02)
    [radiator(M, 'w', X0, (a + b) / 2, 14, .72) for a, b in Wn['west']]; [radiator(M, 's', Z1, x, 14, .62) for x in (-5.2, 5.2, 2.6)]; radiator(M, 'e', X1, 3.35, 12)
    # paper chains: from beam to beam and to the lamps
    for a, b, s in (((X0 + .1, 3.05, 8.7), (0, 3.08, 12), .5), ((0, 3.08, 12), (X1 - .1, 3.05, 8.7), .5), ((X0 + .1, 3.05, 15.6), (0, 3.08, 12), .5), ((0, 3.08, 12), (X1 - .1, 3.05, 15.6), .5), ((-6.6, 3.0, Z0 + .1), (-1.2, 2.95, Z0 + .1), .28), ((1.2, 2.98, Z0 + .1), (6.6, 3.0, Z0 + .1), .22)): chain(M, a, b, s, p=.12, r=.062)
    M.cyl((X0, 2.2, Z0 + .06), (X0, 2.2, Z1), .0, 3) if 0 else None
def bed_(n, blanket, seed, who=True, up=False):  # local: along x, head at -x. Fills 2.2 x 1 x .8
    M = Mesh('b'); r = np.random.default_rng(seed); fr = CREAM
    for x, h in ((-1.05, 1.06), (1.05, .90)):
        M.tube([(x, .10, -.44), (x, h - .10, -.44), (x, h - .03, -.41), (x, h, -.34), (x, h, .34), (x, h - .03, .41), (x, h - .10, .44), (x, .10, .44)], .019, 10, 'enamel', fr); M.tube([(x, .52, -.44), (x, .52, .44)], .013, 8, 'enamel', fr); [M.tube([(x, .52, z), (x, h, z)], .009, 7, 'enamel', fr, caps=False) for z in np.linspace(-.30, .30, 5)]; [caster(M, x, z, .055, 0, .3 * z) for z in (-.44, .44)]
    [M.b2((-1.04, .36, z - .012), (1.04, .42, z + .012), 'enamel', fr, .004) for z in (-.44, .44)]; [M.b2((x - .012, .37, -.43), (x + .012, .40, .43), 'enamel', fr, 0) for x in np.linspace(-.8, .8, 5)]; [M.lathe([(.022, 0), (.026, .012), (.018, .03), (.004, .036)], 10, 'brass', BRASS, (x, h - .005, z)) for x, h in ((-1.05, 1.06), (1.05, .90)) for z in (-.36, .36)] if not LO else 0
    # mattress with rounded edges, tucked sheet
    loft(M, [((x, .52, 0), a, b, 5) for x, a, b in ((-1.02, .40, .06), (-1.0, .43, .085), (0, .435, .09), (1.0, .43, .085), (1.02, .40, .06))], 'cloth', SHEET, 20) if 0 else M.box((0, .52, 0), (2.02, .19, .88), 'cloth', SHEET, .045, seg=3)
    nx, nz = (44, 26) if not LO else (18, 12); top = .625; ph = r.random(8) * 6.28; lie = r.uniform(-.06, .06); kn = r.choice([-1, 1])
    def body(x, z):  # who lies under it, on one side with the knees drawn up
        if not who: return 0.
        g = lambda a, b, s, t, h: h * math.exp(-((x - a) / s) ** 2 - ((z - b) / t) ** 2); q = 0
        q = max(0) if 0 else (lambda v: sum(k ** 5 for k in v) ** .2)([g(-.44, lie, .27, .19, .19), g(-.16, lie, .32, .17, .145), g(.12, lie - kn * .02, .28, .19, .19), g(.42, lie + kn * .10, .30, .13, .125), g(.70, lie - kn * .01, .28, .11, .10), g(.90, lie - kn * .05, .12, .12, .10)]) if not up else max(g(.15, -.09, .5, .07, .13), g(.15, .10, .5, .07, .13), g(.80, -.10, .10, .06, .17), g(.80, .11, .10, .06, .17), g(-.40, 0, .42, .27, .215)); return q
    G, U = [], []; xa = -.60 if not up else -.40
    for i in range(nx + 1):
        x = xa + (1.0 - xa) * i / nx; row, ur = [], []
        for j in range(nz + 1):
            t = j / nz * 2 - 1; s = t * .68; az = min(abs(s), .455); z = math.copysign(az, s); over = max(0, abs(s) - .455); b = body(x, z * .92); fold_ = .010 * math.sin(x * 11 + z * 9 + ph[0]) * math.sin(z * 7 - x * 3 + ph[1]) + .006 * math.sin(x * 23 - z * 17 + ph[2]) + (.012 * math.sin((x - z * 1.4) * 19 + ph[3]) * min(1, b * 5)); edge = 1 - .55 * ss_(.36, .455, abs(z)); y = top + (b * edge) + fold_ + .012
            if over: y = top - .02 - over * (1.0 + .10 * math.sin(x * 8 + ph[4 + (t > 0)])); z = math.copysign(.458 + .016 * math.sin(x * 14 + ph[6 + (t > 0)]) * min(1, over * 8) + .01, s)
            row.append((x, y, z)); ur.append((x / .8, s / .8))
        G.append(row); U.append(ur)
    card = CARD.get(blanket)
    if card: U = [[(card[0] + (card[2] - card[0]) * (j / nz), card[1] + (card[3] - card[1]) * (i / nx)) for j in range(nz + 1)] for i in range(nx + 1)]
    grid(M, G, 'print' if card else 'blanket', '#ffffff' if card else blanket, lambda p: (0, 1, 0), U, 75)
    # the sheet turned down over the blanket
    grid(M, [[(q[0] + d, q[1] + e, q[2] * k) for q in G[a]] for a, d, e, k in ((0, .0, -.015, 1.0), (0, -.014, .008, 1.012), (0, .0, .022, 1.016), (3 if not LO else 1, .0, .020, 1.018), (6 if not LO else 2, .0, .016, 1.018), (6 if not LO else 2, .008, .004, 1.012))], 'cloth', SHEET, (0, 1, 0), ang=75)
    if up: pillow(M, (-.80, .92, 0), .52, .74, .17, SHEET, (0, 0, -.95)); pillow(M, (-.74, .78, 0), .46, .70, .15, '#dfe3e2', (0, 0, -.7))
    else: pillow(M, (-.80, .685, r.uniform(-.02, .02)), .46, .70, .15, SHEET, (0, r.uniform(-.08, .08), -.10))
    if who and not up:  # only hair to see: they all face away
        hz = lie + kn * .03; col = ('#4a3a2c', '#b9b4aa', '#2a221d', '#8a8780', '#6b4a30', '#c9c4ba')[seed % 6]; E = [((-.80 + .118 * math.cos(a), .775 + .02 * math.sin(a), hz), .100 * math.sin(a) ** .8 + .002, .104 * math.sin(a) ** .8 + .002) for a in np.linspace(3.13, .01, 11)]; loft(M, E, 'hair', col, 22, 80, False, fold=lambda i, a: .035 * math.sin(a * 9 + i * 5) * math.sin(i * 3.1) + .02 * math.sin(a * 17 + i * 13))
    if n: M.quad((1.075, .74, 0), .001, .001, 'print', CARD['c_w'], (0, P2, 0)); B_ = Mesh('c'); B_.box((0, 0, 0), (.012, .30, .22), 'steel', STEEL, .004); B_.quad((.0075, -.01, 0), .185, .25, 'print', CARD['chart'], (0, P2, 0)); B_.box((.01, .14, 0), (.014, .02, .08), 'steel', STEEL, .003); M.merge(B_, (1.085, .70, .16))
    for z in (-.3, .3): pass
    dec(M, (0, .006, 0), 2.5, 1.35, 'shade', 'u'); return M
def ss_(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def locker(seed):  # local: against a wall at -z... front looks to +z, .52 x .48 x .78
    M = Mesh('l'); r = np.random.default_rng(seed); M.b2((-.26, .08, -.24), (.26, .74, .22), 'enamel', '#dcd8c6', .012); M.b2((-.27, .74, -.245), (.27, .775, .245), 'wood', OAK, .008); M.b2((-.235, .56, .215), (.235, .72, .232), 'enamel', '#e6e2d2', .008); M.b2((-.235, .11, .215), (.235, .545, .232), 'enamel', '#e6e2d2', .008); [M.tube([(-.05, y, .232), (-.045, y, .25), (.045, y, .25), (.05, y, .232)], .005, 6, 'steel', STEEL) for y in (.64, .46)]; [caster(M, x, z, .032) for x in (-.22, .22) for z in (-.2, .18)]
    y = .776; k = seed % 5; M.lathe([(.028, 0), (.034, .10), (.031, .10), (.026, .008)], 14, 'glass', '#ffffff', (.12, y, .06), capt=False)
    if k in (0, 3): tub_flowers(M, -.12, y, -.06, 1.1)
    if k in (1, 4): books(M, -.10, y, -.03, 3, .3, .13, .19); M.box((-.10, y + .10, -.02), (.12, .02, .03), 'dark', '#4a3a2a', .006, (0, .5, 0))
    if k in (2, 0): M.lathe([(.034, 0), (.04, .02), (.04, .085), (.036, .085), (.034, .02)], 14, 'enamel', ('#7fa0a6', '#c46a48')[seed % 2], (-.04, y, .12)); M.tube([(-.08, y + .07, .12), (-.105, y + .06, .12), (-.105, y + .03, .12), (-.08, y + .02, .12)], .006, 6, 'enamel', ('#7fa0a6', '#c46a48')[seed % 2])
    if k == 3: M.lathe([(.07, 0), (.10, .03), (.095, .03), (.06, .01)], 18, 'enamel', '#e8e4d8', (-.02, y, .10)); [M.lathe([(.004, 0), (.03, .012), (.036, .034), (.026, .058), (.006, .064)], 12, 'coat', c, (-.02 + a, y + .012, .10 + b)) for a, b, c in ((-.03, 0, '#d8802c'), (.035, .02, '#d8802c'), (.0, -.03, '#9a2f2a'))]
    if k in (1, 2): M.box((.10, y + .08, -.12), (.15, .16, .004), 'coat', '#e8e4d8', 0, (-.2, .1, 0)); M.quad((.10, y + .08, -.1175), .14, .15, 'print', CARD[('photo2', 'photo4', 'kid2')[seed % 3]], (-.2, .1, 0))
    return M
def beds():
    cols = ['#9db4bb', '#c9b98f', '#8fa88f', 'quilt', '#b7a3a0', '#9db4bb', 'tartan', '#c9b98f', '#a8b0c0', '#8fa88f', '#b7a3a0']; i = 0
    for b in bxs('bed'):
        mum = b['id'] == 'R4'; yaw = 0 if b['x'] < -4 else np.pi; k = _bed(i, cols[i], mum); B.merge(k, (b['x'], 0, b['z']), yaw if b['id'] != 'S' else 0); i += 1
        if b['id'] != 'S':
            s = 'w' if b['x'] < 0 else 'e'; pl = X0 if b['x'] < 0 else X1; num = int(b['id'][1]) + 1 if b['x'] < 0 else 10 - int(b['id'][1]); wz = b['z']
            plate_(S, s, pl, wz, 1.98, .15, f'n{num}', back=False); onwall(S, s, pl, wz - 1.25, wz + 1.25, 1.42, 1.56, 0, .035, 'enamel', '#e4e2d8', .008)  # bed-head trunking: gas, sockets, a lamp on an arm
            for d, c in ((-.62, '#f0efe8'), (-.5, '#f0efe8'), (.46, '#d9dcd8'), (.6, '#c9d8e4')): onwall(S, s, pl, wz + d - .04, wz + d + .04, 1.45, 1.53, .034, .042, 'coat', c, .003)
            e = 1 if s == 'w' else -1; S.lathe([(.022, 0), (.022, .05), (.012, .055)], 10, 'steel', STEEL, wp(s, pl, wz + .6, 1.49, .04), (0, 0, -e * P2)); S.tube([wp(s, pl, wz - .3, 1.56, .03), wp(s, pl, wz - .3, 1.76, .06), wp(s, pl, wz - .2, 1.86, .22), wp(s, pl, wz - .15, 1.84, .30)], .008, 7, 'steel', STEEL); S.lathe([(.055, 0), (.05, .03), (.025, .07), (.012, .085)], 14, 'enamel', '#d8d4c4', wp(s, pl, wz - .15, 1.76, .32), (0, 0, e * .5), capb=False)
    r = np.random.default_rng(4)
    for i, b in enumerate(bxs('locker')): B.merge(locker(i * 7 + 3), (b['x'], 0, b['z']), P2 if b['x'] < 0 else -P2)
    for x, z, y in ((-6.5, 10.05, .4), (6.5, 15.5, 1.), (-6.5, 18.6 + .3, .2)): drip(B, x, z, y)
    # curtains between the beds, drawn back to the wall
    for sgn, pl, side in ((-1, X0, 'w'), (1, X1, 'e')):
        for z in (4.3, 7.7 if sgn > 0 else 0, 11.1 if sgn > 0 else 0, 14.5 if sgn > 0 else 0, 17.9 if sgn > 0 else 0):
            if not z: continue
            z += .0; M = B; n = 60 if not LO else 22; w = .62; x0 = pl - sgn * .05; M.tube([(pl, 2.55, z), (pl - sgn * 2.6, 2.55, z)], .010, 7, 'steel', STEEL); M.cyl((pl - sgn * 2.6, 2.55, z), (pl - sgn * 2.6, H, z), .006, 6, 'steel', STEEL)
            G = [[(x0 - sgn * (w * i / n) * (1 - .16 * math.sin(math.pi * k)), .38 + 2.15 * k, z + (.055 - .02 * k) * math.sin(i / n * 7 * 6.283 + .6 * math.sin(k * 3 + z))) for i in range(n + 1)] for k in np.linspace(0, 1, 7)]
            for d in (1, -1): grid(M, G, 'cloth', '#9fb5aa', (0, 0, d), ang=80)
    # tied curtains at the windows
    for side, pl, q, y0 in (('w', X0, Wn['west'], 1.05), ('s', Z1, Wn['south'], .85)):
        for k, (a, b) in enumerate(q):
            onw = lambda t, y, d: wp(side, pl, t, y, d); B.tube([onw(a - .24, 3.2, .09), onw(b + .24, 3.2, .09)], .011, 8, 'brass', BRASS); [B.lathe([(.012, 0), (.022, .012), (.018, .03), (.004, .038)], 8, 'brass', BRASS, onw(t, 3.2, .09), (0, 0, 0)) for t in (a - .24, b + .24)]
            for s, e in ((1, a - .20), (-1, b + .20)):
                n = 30 if not LO else 12; G = []
                for h in np.linspace(0, 1, 9): w = .27 - .15 * math.exp(-((h - .36) / .13) ** 2) + (.03 if h < .2 else 0); G.append([onw(e + s * (w * i / n), y0 + (3.2 - y0) * h, .085 + .026 * math.sin(i / n * 4.5 * 6.283 + h * .8 + k)) for i in range(n + 1)])
                for sgn in (1, -1): grid(B, G, 'cloth', '#b7a27a', np.array(AX[side][1]) * sgn, ang=80)
                onwall(B, side, pl, e + s * .13 - .075, e + s * .13 + .075, y0 + (3.2 - y0) * .34, y0 + (3.2 - y0) * .38, .05, .12, 'cloth', '#8a6f48', .012)
def _bed(i, c, mum): return bed_(True, c if not mum else '#c9b98f', i + 1, who=True, up=mum)
def desk():
    b = bxs('desk')[0]; x, z = b['x'], b['z']; M = B; M.b2((x - 1.5, 0, z + .42), (x + 1.5, 1.02, z + .47), 'wood', OAK, .006) if 0 else None
    M.b2((x - 1.48, .06, z - .47), (x + 1.48, 1.0, z - .43), 'wood', WOOD, .006); [M.b2((x + s * 1.46 - .02, .06, z - .46), (x + s * 1.46 + .02, 1.0, z + .44), 'wood', WOOD, .006) for s in (-1, 1)]; M.b2((x - 1.5, 0, z - .45), (x + 1.5, .07, z + .42), 'dark', BLK, .004)
    for i in range(4): a = x - 1.42 + i * .7175; [M.b2((p, c, z - .484), (q, d, z - .468), 'wood', WOOD, .005) for p, q, c, d in ((a, a + .69, .90, .97), (a, a + .69, .10, .18), (a, a + .07, .18, .90), (a + .62, a + .69, .18, .90))]
    M.b2((x - 1.5, 1.0, z - .5), (x + 1.5, 1.04, z - .16), 'wood', OAK, .012); M.b2((x - 1.46, .74, z - .3), (x + 1.46, .775, z + .5), 'wood', OAK, .008); [M.b2((x + s * 1.02 - .34, .10, z - .02), (x + s * 1.02 + .34, .74, z + .44), 'wood', WOOD, .006) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(3): M.b2((x + s * 1.02 - .31, .12 + k * .205, z + .436), (x + s * 1.02 + .31, .31 + k * .205, z + .456), 'wood', OAK, .006); M.tube([(x + s * 1.02 - .06, .22 + k * .205, z + .456), (x + s * 1.02 - .05, .22 + k * .205, z + .478), (x + s * 1.02 + .05, .22 + k * .205, z + .478), (x + s * 1.02 + .06, .22 + k * .205, z + .456)], .006, 6, 'brass', BRASS)
    # banker's lamp, telephone, papers, mug, screen
    lx = x + .95; M.lathe([(.09, 0), (.092, .012), (.06, .026), (.016, .04), (.012, .30)], 18, 'brass', BRASS, (lx, 1.04, z - .33)); M.tube([(lx, 1.33, z - .33), (lx, 1.42, z - .32), (lx, 1.45, z - .25)], .010, 8, 'brass', BRASS); G = [[(lx + a, 1.44 - .10 * (1 - math.cos(t)) + .02, z - .22 + .085 * math.sin(t)) for a in (-.17, .17)] for t in np.linspace(-1.5, 1.5, 11)]
    for d in (1, -1): grid(M, G, 'gloss', '#0f5a3c', lambda p, d=d: np.array([0, (p[1] - 1.36) * d, (p[2] - (z - .22)) * d]))
    M.box((lx, 1.395, z - .22), (.26, .02, .03), 'desk', '#ffffff', .008); M.quad((lx, 1.0415, z - .22), .001, .001, 'print', CARD['c_w'], (-P2, 0, 0))
    P = Mesh('ph'); P.box((0, .03, 0), (.20, .06, .22), 'dark', BLK, .02, (.12, 0, 0)); P.box((0, .085, -.05), (.23, .035, .05), 'dark', BLK, .014); [P.box((s * .095, .075, -.05), (.05, .04, .055), 'dark', BLK, .014) for s in (-1, 1)]; [P.box(((i % 3 - 1) * .035, .066 - .004 * (i // 3), .02 + (i // 3) * .024), (.022, .008, .016), 'enamel', '#d8d4c4', .002, (.12, 0, 0)) for i in range(12)]; M.merge(P, (x - 1.15, .775, z + .12), .2); M.tube([(x - 1.25, .82, z + .10), (x - 1.32, .79, z + .22), (x - 1.28, .785, z + .34), (x - 1.4, .78, z + .4)], .006, 6, 'dark', BLK)
    r = np.random.default_rng(8); [M.box((x - .1 + r.uniform(-.5, .5), .778 + .003 * i, z + .12 + r.uniform(-.12, .16)), (.21, .003, .29), 'coat', '#ebe8dc', 0, (0, r.uniform(-.5, .5), 0)) for i in range(9)]; M.quad((x - .1, .81, z + .16), .20, .27, 'print', CARD['chart'], (-P2, .25, 0)); M.box((x + .42, .79, z + .1), (.24, .03, .32), 'dark', '#5a2f2a', .008, (0, -.1, 0)); cups(M, x + .62, .776, z + .30, 1, ('#c46a48',)); M.lathe([(.035, 0), (.04, .09), (.036, .09)], 12, 'enamel', TEAL, (x - .62, 1.04, z - .34)); [M.cyl((x - .62 + .01 * i, 1.06, z - .34), (x - .62 + .03 * (i - 1.5), 1.21, z - .34 + .012 * (i % 2)), .004, 6, 'coat', c) for i, c in enumerate(('#c8503e', '#345a8a', '#d9a93c', '#2a2a2a'))]; M.box((x + .30, 1.05, z - .34), (.22, .02, .30), 'coat', '#ebe8dc', .004, (0, .3, 0))
    M.box((x + .1, .99, z + .02), (.42, .27, .02), 'dark', BLK, .008, (-.1, 0, 0)); M.box((x + .1, .82, z - .02), (.05, .10, .03), 'dark', BLK, .004); M.box((x + .1, .782, z - .01), (.20, .012, .14), 'dark', BLK, .004)
    # chair with a cardigan over its back
    C = Mesh('c'); C.lathe([(.26, 0), (.26, .0), (.03, .05), (.03, .38)], 10, 'dark', BLK) if 0 else [C.strut((0, .10, 0), (.26 * math.cos(a), .07, .26 * math.sin(a)), .035, .03, 'dark', BLK) for a in np.arange(5) * 1.2566]; [caster(C, .26 * math.cos(a), .26 * math.sin(a), .03) for a in np.arange(5) * 1.2566]; C.cyl((0, .1, 0), (0, .42, 0), .025, 10, 'steel', STEEL); C.box((0, .46, 0), (.46, .08, .44), 'cloth', '#4a6a72', .035, seg=2); C.box((0, .78, .21), (.42, .40, .06), 'cloth', '#4a6a72', .028, (.12, 0, 0), seg=2); C.b2((-.03, .42, .19), (.03, .66, .22), 'steel', STEEL, .004)
    n = 18 if not LO else 9; [grid(C, [[(-.25 + .5 * i / n, .60 + .40 * k, .235 + .05 * k * d + d * (.028 + .01 * math.sin(i * 1.7 + k * 3))) for i in range(n + 1)] for k in np.linspace(0, 1, 5)], 'cloth', '#7a3f4a', (0, 0, d), ang=80) for d in (1, -1)]; M.merge(C, (x - .2, 0, z + 1.0), .35)
def rest():
    M = B; c = bxs('chair')[0]; W = Mesh('w')  # the armchair he slept in: wooden arms, a blanket slipped to one side
    [W.strut((s * .30, 0, -.26), (s * .29, .62, -.25), .04, .035, 'wood', WOOD, .006) for s in (-1, 1)]; [W.strut((s * .30, 0, .28), (s * .28, 1.02, .36), .04, .035, 'wood', WOOD, .006) for s in (-1, 1)]; [W.box((s * .295, .63, .0), (.06, .028, .60), 'wood', WOOD, .01) for s in (-1, 1)]; W.box((0, .40, .0), (.54, .15, .56), 'cloth', '#8a4a34', .05, (.06, 0, 0), seg=3); W.box((0, .76, .30), (.54, .58, .14), 'cloth', '#8a4a34', .05, (-.16, 0, 0), seg=3); [W.b2((-.28, y, z), (.28, y + .05, z + .03), 'wood', WOOD, .005) for y, z in ((.27, -.27), (.27, .28))]
    n = 22 if not LO else 10; r = np.random.default_rng(3); G = [[(-.10 + .52 * i / n + .03 * math.sin(k * 5), .50 + .014 * math.sin(i / n * 11 + k * 4) + (.34 * ss_(.55, 1, k)) - (.40 * ss_(.60, 1.0, i / n) * (1 - .8 * ss_(.55, .95, k))), -.24 + .52 * k + .012 * math.sin(i * .7)) for i in range(n + 1)] for k in np.linspace(0, 1, 9)]; [grid(W, [[(p[0], p[1] + d * .008, p[2]) for p in q] for q in G], 'blanket', '#c9b98f', (0, d, 0), ang=80) for d in (1, -1)]; M.merge(W, (c['x'], 0, c['z']), np.pi + c['yaw']); dec(M, (c['x'], .006, c['z']), 1.0, 1.0, 'shade', 'u')
    # Mum's heart pump
    p = bxs('pump')[0]; Q = Mesh('q'); [Q.strut((0, .08, 0), (.26 * math.cos(a), .06, .26 * math.sin(a)), .03, .022, 'steel', STEEL) for a in np.arange(5) * 1.2566]; [caster(Q, .26 * math.cos(a), .26 * math.sin(a), .032) for a in np.arange(5) * 1.2566]; Q.cyl((0, .06, 0), (0, 1.3, 0), .018, 12, 'steel', STEEL); Q.box((0, 1.12, .02), (.36, .30, .22), 'enamel', '#e2e0d4', .035, seg=3); Q.box((0, .74, .0), (.30, .22, .20), 'enamel', '#c9ccc2', .025, seg=2); Q.quad((-.02, 1.15, .1315), .24, .16, 'lume', CARD['pump'], (0, 0, 0), '#ffffff', 0, 1.); Q.lathe([(.026, 0), (.028, .016), (.022, .022)], 16, 'dark', BLK, (.125, 1.19, .13), (P2, 0, 0)); [Q.lathe([(.010, 0), (.010, .006)], 10, 'lume' if i == 0 else 'coat', ('#4dff8a', '#d8a93c', '#b03a2a')[i], (.125, 1.13 - i * .03, .131), (P2, 0, 0)) for i in range(3)]
    Q.lathe([(.055, 0), (.06, .02), (.06, .12), (.05, .14)], 18, 'glass', '#ffffff', (-.09, .86, .08)); Q.lathe([(.05, .0), (.05, .07)], 16, 'gloss', '#8a1f22', (-.09, .87, .08)); Q.tube([(-.14, 1.30, 0), (-.13, 1.27, 0), (0, 1.29, 0), (.13, 1.27, 0), (.14, 1.30, 0)], .008, 7, 'steel', STEEL); M.merge(Q, (p['x'], 0, p['z']), -.7)
    for d, col in ((0, '#c9d4d6'), (.03, '#a83a34')): M.tube([(p['x'] - .1 - d, .92, p['z'] + .08), (p['x'] - .22, .66 + d, p['z'] + .3), (p['x'] - .30 - d, .60, p['z'] + .58), (p['x'] - .45, .76, p['z'] + .85 + d), (p['x'] - .62, .82, p['z'] + 1.02 + d)], .008, 7, 'gloss', col)
    # medicine cupboard: oak and glass
    q = bxs('cupboard')[0]; q = next(k for k in bxs('cupboard') if k['z'] > 20); x, z = q['x'], q['z']; M.b2((x - .9, .0, z - .27), (x + .9, .10, z + .3), 'wood', WOOD, .006); [M.b2((x + s * .87 - .03, .1, z - .28), (x + s * .87 + .03, 1.94, z + .3), 'wood', WOOD, .006) for s in (-1, 0, 1)]; M.b2((x - .94, 1.92, z - .32), (x + .94, 2.0, z + .3), 'wood', WOOD, .016); M.b2((x - .9, .1, z + .26), (x + .9, 1.92, z + .3), 'wood', WOOD, 0); [M.b2((x - .87, y, z - .24), (x + .87, y + .025, z + .27), 'wood', OAK, .004) for y in (.12, .82, 1.18, 1.54)]
    for s in (-1, 1):
        a, b_ = (x - .84, x - .03) if s < 0 else (x + .03, x + .84); M.b2((a, .14, z - .295), (b_, .80, z - .27), 'wood', OAK, .008); [M.b2((p_, c_, z - .295), (q_, d_, z - .27), 'wood', OAK, .006) for p_, q_, c_, d_ in ((a, a + .06, .84, 1.90), (b_ - .06, b_, .84, 1.90), (a, b_, .84, .90), (a, b_, 1.84, 1.90))]; M.quad(((a + b_) / 2, 1.37, z - .283), b_ - a - .11, .95, 'glass', [0, 0, 1, 1], (0, np.pi, 0), ao=1.); M.lathe([(.014, 0), (.02, .012), (.004, .026)], 10, 'brass', BRASS, (b_ - .03 if s < 0 else a + .03, 1.2, z - .295), (-P2, 0, 0))
    r = np.random.default_rng(12); [bottle(M, x + sx, y, z + .02 + r.uniform(-.08, .12), ('#5a3a1c', '#4d7a74', '#c9cdc8', '#7a5a2c', '#2f4a6a')[r.integers(5)], r.uniform(.12, .26), r.uniform(.02, .04)) for y in (.845, 1.205, 1.565) for sx in np.concatenate([np.linspace(-.78, -.1, 7), np.linspace(.1, .78, 7)]) if r.random() < .82]
    # mobile screen, folded, and a linen basket in the corner
    for i in range(3): a = (-1) ** i * .32; o = np.array([5.35 + i * .02, 0, 19.9]) if 0 else None
    M.lathe([(.24, 0), (.27, .3), (.28, .62), (.27, .62), (.25, .3)], 20, 'cloth', '#b9a880', (6.35, .0, 21.35)); pillow(M, (6.35, .60, 21.35), .5, .5, .24, SHEET, (.1, .4, .1)); fold(M, -6.45, 0.0, 20.95, .0, .0, 0, ('#ffffff',)) if 0 else None
    for x, z, w, d in ((-1.2, 9.5, .9, .3), (1.6, 16.4, 1.1, .35), (.3, 5.5, .9, .3), (-2.6, 14.2, 1.0, .3)): dec(M, (x, .005, z), w, d, 'scuff', 'u', roll=x)
def outside():  # a city under snow with no lights, seen from the first floor: pale roofs, dark windows. Drawn with its own light (material `out`)
    M = O; r = np.random.default_rng(11); sn, wl, dk = '#b9cdf0', ('#2a3648', '#323f52', '#263142', '#3a4459'), '#10161f'
    M.b2((-60, -5.2, -30), (7.4, -5, 90), 'out', '#7f95bd', 0); [None for _ in ()]
    N_ = 24; grid(M, [[(150 * math.cos(a) * math.cos(e), 150 * math.sin(e) - 8, 10 + 150 * math.sin(a) * math.cos(e)) for a in np.linspace(0, 2 * np.pi, N_ + 1)] for e in np.linspace(-.05, 1.2, 6)], 'out', '#8fa3c4', lambda p: -p, ao=1.)  # the sky
    def house(x0, x1, z0, z1, h, tone, roof='gable', ch=2, face_='e'):
        M.b2((x0, -5, z0), (x1, h, z1), 'out', tone, 0); w = x1 - x0; d = z1 - z0; along = d > w
        if roof == 'gable':
            k = min(w, d) * .32; c = (x0 + x1) / 2 if along else (z0 + z1) / 2; e = .35
            P = [[(x0 - e, h - .1, z) for z in (z0 - e, z1 + e)], [(c, h + k, z) for z in (z0 - e, z1 + e)], [(x1 + e, h - .1, z) for z in (z0 - e, z1 + e)]] if along else [[(x, h - .1, z0 - e) for x in (x0 - e, x1 + e)], [(x, h + k, c) for x in (x0 - e, x1 + e)], [(x, h - .1, z1 + e) for x in (x0 - e, x1 + e)]]
            grid(M, P, 'out', sn, (0, 1, 0), ang=20, ao=1.); G = [((c, h + k), (x0, h), (x1, h))] if along else [((c, h + k), (z0, h), (z1, h))]
            for v in ((z0, z1) if along else (x0, x1)): (a, b_), (p, q), (s, t) = G[0]; V = [(p, q, v), (s, t, v), (a, b_, v)] if along else [(v, q, p), (v, t, s), (v, b_, a)]; [M.add(np.array(V), [f], 'out', tone, ao=1.) for f in ([0, 1, 2], [2, 1, 0])]
        else: M.b2((x0 - .1, h, z0 - .1), (x1 + .1, h + .22, z1 + .1), 'out', sn, .05); M.b2((x0, h, z0), (x1, h + .5, z0 + .25), 'out', tone, 0)
        for i in range(ch): cx, cz = r.uniform(x0 + .8, x1 - .8), r.uniform(z0 + .8, z1 - .8); M.b2((cx - .35, h, cz - .35), (cx + .35, h + min(w, d) * .32 + 1.1, cz + .35), 'out', tone, 0); M.b2((cx - .4, h + min(w, d) * .32 + 1.1, cz - .4), (cx + .4, h + min(w, d) * .32 + 1.24, cz + .4), 'out', sn, .03)
        fl = int((h + 4) / 2.9)
        for f in range(fl):
            y = h - 1.9 - f * 2.9
            if y < -4.5: continue
            for t in np.arange(z0 + 1.1, z1 - .9, 2.0): 
                if x1 < 0: M.quad((x1 + .02, y, t), .85, 1.35, 'out', [0, 0, 1, 1], (0, P2, 0), dk, 0, 1.); M.b2((x1, y - .74, t - .5), (x1 + .12, y - .66, t + .5), 'out', sn, 0)
            for t in np.arange(x0 + 1.1, x1 - .9, 2.0):
                if z0 > 22: M.quad((t, y, z0 - .02), .85, 1.35, 'out', [0, 0, 1, 1], (0, np.pi, 0), dk, 0, 1.); M.b2((t - .5, y - .74, z0 - .12), (t + .5, y - .66, z0), 'out', sn, 0)
    house(-34, -23, -26, -4, 3.4, wl[0], 'gable', 3); house(-32, -20, -2, 14, 1.0, wl[1], 'gable', 3); house(-37, -25, 16, 32, 4.6, wl[2], 'gable', 4); house(-19, -6, 40, 50, 2.2, wl[3], 'gable', 3); house(-4, 10, 42, 54, 5.2, wl[0], 'gable', 4); house(12, 24, 38, 50, 1.4, wl[1], 'gable', 3); house(-16, -10, 24, 32, -1.6, wl[1], 'flat', 1)
    for i in range(34): a = r.uniform(-.5, 2.1); d = r.uniform(58, 86); x, z = -d * math.sin(a), 12 + d * math.cos(a); w = r.uniform(4, 9); h = r.uniform(4, 13) if i % 5 else r.uniform(15, 24); M.b2((x - w, -6, z - w), (x + w, h, z + w), 'out', ('#3d4a63', '#46546e', '#38455c')[i % 3], 0); M.b2((x - w - .1, h, z - w - .1), (x + w + .1, h + .5, z + w + .1), 'out', '#8ea3cb', 0)
    # church, bare trees, lamp posts that do not burn
    M.b2((-52, -5, 34), (-46, 12, 40), 'out', wl[2], 0); M.lathe([(4.4, 0), (.05, 13)], 8, 'out', '#8ea3cb', (-49, 12, 37), ao=1.)
    def tree(x, z, h):
        def br(p, a, l, w, n):
            q = p + np.array([math.sin(a[1]) * math.cos(a[0]), math.cos(a[1]), math.sin(a[1]) * math.sin(a[0])]) * l; M.cyl(p, q, w, 5, 'out', '#1c2430', r2=w * .7, ao=1.); M.cyl(p + (0, w * .6, 0), q + (0, w * .5, 0), w * .7, 4, 'out', sn, ao=1.) if a[1] > .5 and n < 3 else 0
            if n: [br(q, (a[0] + r.uniform(-1.6, 1.6) + i * 2.1, a[1] + r.uniform(.15, .55)), l * r.uniform(.6, .8), w * .62, n - 1) for i in range(3 if n > 1 else 2)]
        br(np.array([x, -5., z]), (0, .03), h * .38, .16, 4 if not LO else 3)
    tree(-13.5, 9, 9); tree(-15.5, 17.5, 8); tree(2.5, 31, 9.5); tree(-6, 33, 8)
    for x, z in ((-11.5, 4.5), (-11.5, 21), (-3, 28.5), (8, 29)): M.cyl((x, -5, z), (x, -.4, z), .05, 6, 'out', '#1c2430', ao=1.); M.b2((x - .28, -.46, z - .14), (x + .28, -.34, z + .14), 'out', '#1c2430', 0); M.b2((x - .28, -.34, z - .14), (x + .28, -.27, z + .14), 'out', sn, .03)
which = sys.argv[2] if len(sys.argv) > 2 else 'all'
shell(); beds(); desk(); rest(); outside(); [m.bake(26 if not LO else 10, 1.2, 0., .30) for m in (S, B)]; out('ward', [S, B, O])
