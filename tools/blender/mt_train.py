# The two trains: cream over green, bronze trim, night line. Box 3 x 18.8 x 3.1, floor at .78. You see into them, not walk in. car: the one that stopped; home: the one somebody lives in (dark set: car as well; what they brought is mt_home 'trainlife')
from mt_lib import *
S = []
CREAM, GRN, FLOOR = '#e4d8b6', '#0f4b3b', .78
def car(name, door_open=()):
    M = Mesh(name); S.append(M); L_, X = 9.4, 1.5; B = []  # bays along z: (z0, z1, kind)
    z = -8.2
    for k in 'WDWWDWWDW': w = 1.36 if k == 'D' else 2.05; B.append((z, z + w, k)); z += w
    e = (16.4 - (z + 8.2)) / 1; B = [(a + (a + 8.2) / (z + 8.2) * e, b + (b + 8.2) / (z + 8.2) * e, k) for a, b, k in B]; st = 1.1 if not LO else 2.4
    def side(s, x, y0, y1, z0, z1, mat, tint, b=.0): M.b2((x - .025, y0, z0), (x + .025, y1, z1), mat, tint, b)
    prof = [(1.5, 2.44), (1.47, 2.64), (1.36, 2.84), (1.12, 2.99), (.72, 3.07), (0, 3.10)]; prof = [(-x, y) for x, y in prof] + [(x, y) for x, y in prof[::-1][1:]]; zz = np.linspace(-8.6, 8.6, 12 if not LO else 5)
    sf(M, [[(x, y, z) for x, y in prof] for z in zz], 'coat', '#7d8468', lambda p: (p[0], p[1] - 1.5, 0)); sf(M, [[(x * .95, y - .07, z) for x, y in prof] for z in zz], 'coat', '#d8d0b4', lambda p: (-p[0], 1.5 - p[1], 0)); [M.b2((x - .25, 3.0, z - .5), (x + .25, 3.10, z + .5), 'coat', '#6a7056', .03) for x in (0,) for z in np.arange(-7, 7.1, 2.8)]
    for s in (-1, 1):
        x = s * (X - .03)
        for i, (a, b, k) in enumerate(B):
            if k == 'W':
                side(s, x, .52, 1.36, a, b, 'coat', GRN); side(s, x, 2.18, 2.46, a, b, 'coat', CREAM); side(s, x, 1.36, 2.18, a, a + .16, 'coat', CREAM); side(s, x, 1.36, 2.18, b - .16, b, 'coat', CREAM); M.b2((x + s * .02 - .02, 1.33, a + .13), (x + s * .02 + .02, 1.39, b - .13), 'bronze', BRZ, .006); [M.b2((x - .02, 1.36, q - .02), (x + .02, 2.18, q + .02), 'bronze', BRZ, 0) for q in (a + .18, b - .18, (a + b) / 2)]; M.b2((x - .02, 2.14, a + .16), (x + .02, 2.19, b - .16), 'bronze', BRZ, 0); M.b2((x - .02, 1.94, a + .18), (x + .02, 1.965, b - .18), 'bronze', BRZ, 0)
                M.b2((x - s * .02 - .003, 1.38, a + .17), (x - s * .02 + .003, 2.16, b - .17), 'glass', '#ffffff', 0); M.b2((x - s * .05, .9, a), (x - s * .035, 1.34, b), 'wood', '#9a6236', 0)
            else:
                op = (s, i) in door_open; side(s, x, 2.18, 2.46, a, b, 'coat', CREAM); M.b2((x - .05, .50, a), (x + .03, .79, b), 'bronze', '#8a6430', .01)
                for h in (-1, 1): c = (a + b) / 2 + h * (.33 if not op else .92); xx = x - s * (.02 if not op else .055); M.b2((xx - .02, .80, c - .33), (xx + .02, 1.36, c + .33), 'coat', GRN, .008); M.b2((xx - .02, 1.36, c - .33), (xx + .02, 2.18, c - .22), 'coat', CREAM, 0); M.b2((xx - .02, 1.36, c + .22), (xx + .02, 2.18, c + .33), 'coat', CREAM, 0); M.b2((xx - .02, 2.04, c - .22), (xx + .02, 2.18, c + .22), 'coat', CREAM, 0); M.b2((xx - .004, 1.36, c - .22), (xx + .004, 2.04, c + .22), 'glass', '#ffffff', 0); M.b2((xx + s * .02 - .012, 1.05, c - h * .28 - .012), (xx + s * .02 + .012, 1.55, c - h * .28 + .012), 'bronze', '#c8924a', 0)
        M.b2((x + s * .02 - .012, .52, -8.6), (x + s * .02 + .012, .57, 8.6), 'bronze', BRZ, 0); M.b2((x + s * .02 - .012, 2.42, -8.6), (x + s * .02 + .012, 2.47, 8.6), 'bronze', BRZ, 0)
        for z0, z1 in ((-8.6, B[0][0]), (B[-1][1], 8.6)): side(s, x, .52, 1.36, z0, z1, 'coat', GRN); side(s, x, 1.36, 2.46, z0, z1, 'coat', CREAM)
        f = 'e' if s > 0 else 'w'; r = CARD['s_trains']
        for z in (B[3][0], ): dec(M, (x + s * .026, .95, z), .52, .52, 'n1' if name == 'carhome' else 'n2', f, 0, .004)
        [dec(M, (x + s * .026, .9, z), 1.2, .9, c, f, 0, .003) for z, c in ((-6, 'streak'), (2.4, 'streak'), (6.8, 'rust'))]
    for e in (-1, 1):  # noses: three panes, one great lamp, a bronze star line
        zf = e * 9.36; A = [(-1.47, -.76), (-1.30, -.30), (-.8, -.04), (0, .0), (.8, -.04), (1.30, -.30), (1.47, -.76)]
        def R(y, k=1.): return [(x * k, y, zf + e * d) for x, d in A]
        n_ = lambda p: (p[0] * .5, 0, e); sf(M, [R(.42), R(1.40)], 'coat', GRN, n_); sf(M, [R(2.24), R(2.46), [(x * .98, 2.66, zf + e * (d - .04)) for x, d in A], [(x * .9, 2.88, zf + e * (d - .16)) for x, d in A], [(x * .72, 3.02, zf + e * (d - .42)) for x, d in A], [(x * .3, 3.09, zf + e * (d - .75)) for x, d in A]], 'coat', '#8a9070', lambda p: (p[0] * .3, .6, e)); 
        for i in (0, 1, 2, 4, 5, 6) if 0 else (0, 1, 2, 4, 5, 6): p = R(0)[i]; M.b2((p[0] - .05, 1.38, p[2] - .05), (p[0] + .05, 2.28, p[2] + .05), 'coat', CREAM, .02)
        sf(M, [R(1.40, .985), R(2.24, .985)], 'pglass', '#ffffff', n_, ao=1.); [M.tube([(x, y, z + e * .02) for x, _, z in R(0)], .024, 6, 'bronze', BRZ, caps=False) for y in (1.40, 2.26, .62)]
        M.lathe([(.27, 0), (.27, .06), (.24, .10), (.21, .07), (.001, .05)], 26, 'bronze', '#c8924a', (0, .98, zf), (e * P2, 0, 0)); M.lathe([(.205, .075), (.12, .10), (.001, .11)], 20, 'gloss', '#d8dcc8', (0, .98, zf), (e * P2, 0, 0)); [(M.lathe([(.10, 0), (.10, .05), (.08, .06)], 16, 'bronze', BRZ, (s * .92, .80, zf - e * .06), (e * P2, 0, 0)), M.lathe([(.075, .055), (.001, .075)], 14, 'gloss', '#7a1a10', (s * .92, .80, zf - e * .06), (e * P2, 0, 0))) for s in (-1, 1)]
        M.b2((-.24, .28, zf - e * .3), (.24, .48, zf + e * .02), 'steel', '#4a4f50', .03); M.cyl((0, .38, zf), (0, .38, zf + e * .04), .15, 14, 'steel', '#6a7072'); r = CARD['s_trains']; P_(M, (0, 2.34, zf + e * .03), .62, .19, 's_trains', 's' if e > 0 else 'n'); M.b2((-1.40, .78, zf - e * 1.0), (1.40, 2.42, zf - e * .96), 'wood', '#6d4526', 0)
    # below
    M.b2((-1.28, .50, -8.8), (1.28, .78, 8.8), 'dark', '#141617', 0); M.b2((-1.36, .775, -8.5), (1.36, .79, 8.5), 'wood', '#5c3f28', 0)
    for zc_ in (-6.1, 6.1):
        M.b2((-1.05, .22, zc_ - 1.35), (1.05, .5, zc_ + 1.35), 'steel', '#2b2f30', .03); [M.cyl((s * .66, .36, zc_ + q), (s * .80, .36, zc_ + q), .36, 22, 'steel', '#5a5f60') for s in (-1, 1) for q in (-.85, .85)]; [M.b2((s * 1.02, .24, zc_ - 1.3), (s * 1.12, .42, zc_ + 1.3), 'steel', '#383d3e', .02) for s in (-1, 1)]; [[M.cyl((s * 1.07, .42 + k * .025, zc_ + q), (s * 1.07, .435 + k * .025, zc_ + q), .06, 8, 'steel', '#70767a') for k in range(4)] for s in (-1, 1) for q in (-.4, .4)]
    for z0, w in ((-3.2, 1.3), (-.6, 2.0), (2.6, 1.1)): M.b2((-1.1, .14, z0), (1.1, .5, z0 + w), 'steel', '#33393a', .03)
    # inside: long seats, poles, straps, two rows of lamps that have been out since October
    for s in (-1, 1):
        for a, b, k in B:
            if k == 'W': M.b2((s * 1.40, .82, a + .05), (s * .92, 1.18, b - .05), 'cloth', '#7a2f22', .05); M.b2((s * 1.42, 1.18, a + .05), (s * 1.26, 1.62, b - .05), 'cloth', '#7a2f22', .05); [M.b2((s * 1.42, .8, q - .02), (s * .9, 1.40, q + .02), 'bronze', BRZ, .01) for q in (a + .03, b - .03)]
        M.cyl((s * .62, 2.72, -8), (s * .62, 2.72, 8), .016, 6, 'bronze', '#c8924a')
        if not LO: [M.tube([(s * .62, 2.72, q), (s * .62, 2.52, q - .05), (s * .62, 2.42, q), (s * .62, 2.52, q + .05), (s * .62, 2.72, q)], .010, 4, 'wood', '#7a4a2a') for q in np.arange(-7, 7.1, .7)]
        for q in np.arange(-7, 7.1, 2.0): M.lathe([(.10, 0), (.12, .03), (.07, .10)], 10, 'gloss', '#d8d2ba', (s * .95, 2.88, q), (math.pi, 0, 0))
    [M.cyl((s * .62, .78, z), (s * .62, 2.72, z), .018, 7, 'bronze', '#c8924a') for s in (-1, 1) for z in [(a if q else b) for a, b, k in B if k == 'D' for q in (0, 1)][::1 if not LO else 2]]
    shade(M, 0, 0, 4.4, 21); mark(M, .4, 5, 2.4, 2.4, 'papers', 1, .80); return M, B
M, B = car('carhome', {(1, 4), (1, 1)}); car('car', {(-1, 4)})
# broken window and what the machines did to the other one
c = S[1]; [c.quad((-1.52, 1.76, z), 1.5, 1.2, 'decal', CARD['crack'], FACE['w']) for z in (-5, 3.6)]; litter(c, -2.2, -1.5, -6, 6, 40, 3, (.02, .07), '#a8bcb8')
open(os.path.join(MODELS, 'mt_bays.json'), 'w').write(json.dumps(B)); print([(round(a, 2), round(b, 2), k) for a, b, k in B]); [m.bake(20 if not LO else 12, 1.2, None, .3) for m in S]; out('train', S)
