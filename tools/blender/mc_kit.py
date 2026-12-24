# The kitchens, where every fridge has been told it is an oven; and the goods lift, the same cab at both ends.
from mc_lib import *
S, B = Mesh('kit'), Mesh('kitx'); H = 3.2; X = 7.85; Z0, Z1 = -57.85, -36.15; r = np.random.default_rng(3); SS = '#aeb6b8'
def shell():
    M = S; D1, D2 = [(-.9, .9, 0, 2.3)], [(-.85, .85, 0, 2.4)]
    for s, p, a, b, ho in (('s', Z1, -X, X, D1), ('n', Z0, -X, X, D2), ('w', -X, Z0, Z1, []), ('e', X, Z0, Z1, [])):
        wall(M, s, p, a, b, 1.98, [(q[0], q[1], 0, 1.98) for q in ho], 'wtile', '#ffffff', 0, .15, .8, reveal=False); wall(M, s, p, a, b, H - 1.98, [(q[0], q[1], 1.98, q[3]) for q in ho], 'wall', '#ffffff', 1.98, .15, .8, reveal=False) if 0 else [onwall(M, s, p, u, v, 1.98, H, -.05, 0, 'wall', '#ffffff', 0) for u, v in ([(a, ho[0][0]), (ho[0][1], b)] if ho else [(a, b)])]; ho and onwall(M, s, p, ho[0][0], ho[0][1], ho[0][3], H, -.15, 0, 'wall', '#ffffff', 0)
        for u, v in ([(a, ho[0][0] - .02), (ho[0][1] + .02, b)] if ho else [(a, b)]): onwall(M, s, p, u, v, 1.97, 2.03, 0, .022, 'coat', '#1e3a2c', .008); onwall(M, s, p, u, v, 1.02, 1.07, 0, .004, 'coat', '#1e3a2c', 0); onwall(M, s, p, u, v, 0, .10, 0, .02, 'qtile', '#ffffff', .008)
        ho and [rev(M, s, p, q, .15) for q in ho]
    sheet(M, (-X, 0, Z1), (2 * X, 0, 0), (0, 0, Z0 - Z1), 'qtile', '#ffffff', 1.3, at=(-X, -Z1)); sheet(M, (-.92, .0, -35.83), (1.84, 0, 0), (0, 0, -.34), 'lino', '#ffffff', 1.4, at=(-.92, 35.83)); M.box((0, .003, -36.0), (1.80, .008, .055), 'brass', '#b8935a', .003); sheet(M, (-X, H, Z0), (2 * X, 0, 0), (0, 0, Z1 - Z0), 'ceil', '#ffffff', 1.2); M.b2((-8, H + .06, -58), (8, H + .3, -36), 'ceil', '#ffffff', 0); [sheet(M, (-w, 0.001, z + .15), (2 * w, 0, 0), (0, 0, -.3), 'steel', SS, 1) for z, w in ((-36, .9), (-58, .85))]
    for z in (-39.4, -44.5, -49.5, -54.8): grid(M, [[(x, y, z + d) for x in np.linspace(-X, X, 12)] for y, d in ((H, -.16), (H - .2, -.15), (H - .24, -.10), (H - .25, 0), (H - .24, .10), (H - .2, .15), (H, .16))], 'ceil', '#ffffff', (0, -1, 0), ang=70)
    # hoods over the ranges, joined to a square duct
    for z, x0, x1 in ((-42, -6.2, 3.6), (-47, -3.4, 6.2), (-52, -6.2, 3.6)):
        c, w = (x0 + x1) / 2, (x1 - x0) / 2; grid(M, [[(c + sx * (w - i), y, z + sz * (.72 - i)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))] for y, i in ((2.14, 0), (2.26, 0), (2.62, .40), (H, .40))], 'steel', SS, lambda p, c=c, z=z: np.array([p[0] - c, 0, (p[2] - z) * 6]), ang=30); M.b2((c - w + .03, 2.24, z - .69), (c + w - .03, 2.25, z + .69), 'dark', '#1a1c1d', 0); [M.b2((c + i - .012, 2.16, z - .69), (c + i + .012, 2.24, z + .69), 'steel', '#7d8688', 0) for i in np.arange(-w + .5, w - .2, .55)]
        M.tube([(x0 + .1, 2.06, z + .5), (x1 - .1, 2.06, z + .5)], .012, 8, 'steel', SS); [M.cyl((x, 2.06, z + .5), (x, 2.2, z + .5), .006, 6, 'steel', SS) for x in np.linspace(x0 + .2, x1 - .2, 5)]
        for x in np.arange(x0 + .4, x1 - .3, .46):
            if r.random() < .78: pan(M, x + r.uniform(-.06, .06), 2.05, z + .5, r.uniform(.09, .15), r.integers(3), r.uniform(-.3, .3))
    for x, z in ((-2.2, -38.2), (3.2, -38.2), (0, -55.6)): M.b2((x - .62, H - .10, z - .07), (x + .62, H - .02, z + .07), 'enamel', '#d8d8d0', .01); [M.cyl((x - .58, H - .12, z + q), (x + .58, H - .12, z + q), .014, 8, 'gloss', '#9aa09c') for q in (-.035, .035)]
    exitbox(M, 0, 2.62, -36.45, 0, H); exitbox(M, 0, 2.66, -57.5, 0, H); plate_(M, 'n', Z0, 1.42, 1.55, .10, 'b_lift'); plate_(M, 'n', Z0, -1.35, 1.35, .22, 'kick', .002, roll=.05); plate_(M, 's', Z1, 2.6, 1.55, .60, 'post3', .002); plate_(M, 's', Z1, -2.4, 1.5, .28, 'heat', .002, roll=-.04); plate_(M, 'w', -X, -43.2, 1.5, .6, 'post0', .002); framed(M, 'e', X, -41.1, 1.5, .5, 'fire', RED)
    for s, p, u in (('s', Z1, -1.0), ('s', Z1, .9), ('n', Z0, -.95), ('n', Z0, .85)): onwall(M, s, p, u, u + .1, 0, 2.44, 0, .03, 'steel', SS, .006)
    [M.tube([(sx * (X - .12), 2.9, Z0), (sx * (X - .12), 2.9, Z1)], .045, 10, 'steel', '#8a7a5a' if sx > 0 else '#9aa4a8', caps=False) for sx in (-1, 1)]; [M.tube([(sx * (X - .12), 2.9, z), (sx * (X - .12), .4, z)], .025, 8, 'steel', '#9aa4a8') for sx, z in ((-1, -46), (1, -49.5), (1, -40.6))]
def pan(M, x, y, z, R, k, rot):  # hangs by its handle
    P = Mesh('p'); m = 'steel'; t = (SS, '#b87a4a', '#3a3c3e')[k]; m = 'brass' if k == 1 else m; h = R * (.45 if k == 2 else .85); P.lathe([(R * .9, 0), (R, .012), (R * 1.03, h), (R * .98, h), (R * .92, .014)], 20, m, t, (0, -.20 - R, 0), (P2, 0, 0)); P.tube([(0, -.20, h * .8), (0, -.06, h * .8 + .01), (0, .0, .02)], .009, 7, 'steel', SS); P.tube([(0, -.01, .02), (0, .02, 0), (0, .0, -.015)], .004, 5, 'steel', SS); M.merge(P, (x, y, z), rot)
def pot(M, x, y, z, R, h, lid=True, t=SS): M.lathe([(R * .96, 0), (R, .012), (R, h), (R * 1.03, h + .004), (R * .97, h + .004), (R * .96, .02)], 24, 'steel', t, (x, y, z)); [M.tube([(x + s * R, y + h * .75, z - .05), (x + s * (R + .04), y + h * .77, z - .04), (x + s * (R + .04), y + h * .77, z + .04), (x + s * R, y + h * .75, z + .05)], .007, 6, 'steel', t) for s in (-1, 1)]; lid and M.lathe([(R * 1.02, 0), (R * .9, .018), (.02, .035), (.02, .05), (.03, .06), (.004, .075)], 22, 'steel', t, (x, y + h, z))
def counters():
    M = B
    for i, b in enumerate(bxs('counter')):
        x0, x1, z = b['x'] - b['hx'], b['x'] + b['hx'], b['z']; n = max(1, round((x1 - x0) / 1.0)); w = (x1 - x0) / n; M.b2((x0 + .03, .0, z - .33), (x1 - .03, .10, z + .33), 'dark', BLK, .004); M.b2((x0 + .01, .10, z - .36), (x1 - .01, .86, z + .36), 'steel', '#99a1a3', .004); M.b2((x0 - .01, .86, z - .41), (x1 + .01, .90, z + .41), 'steel', SS, .012)
        for k in range(n):
            a = x0 + k * w; kind = r.integers(4)
            for d in (1, -1):
                f = z + d * .36; q = lambda y0, y1, p0, p1, o0, o1, m='steel', t=SS, bv=.004: M.b2((p0, y0, f + d * o0), (p1, y1, f + d * o1), m, t, bv)
                if kind == 0: [q(.13 + j * .24, .35 + j * .24, a + .02, a + w - .02, 0, .018) for j in range(3)]; [M.tube([(a + .25 * w, .28 + j * .24, f + d * .018), (a + .27 * w, .28 + j * .24, f + d * .045), (a + .73 * w, .28 + j * .24, f + d * .045), (a + .75 * w, .28 + j * .24, f + d * .018)], .007, 6, 'steel', SS) for j in range(3)]
                elif kind == 1: q(.13, .66, a + .02, a + w - .02, 0, .022, 'dark', '#1d2022', .01); q(.20, .56, a + .14 * w, a + .86 * w, .022, .026, 'glass', '#ffffff', 0); M.tube([(a + .1 * w, .62, f + d * .022), (a + .12 * w, .62, f + d * .055), (a + .88 * w, .62, f + d * .055), (a + .9 * w, .62, f + d * .022)], .009, 7, 'steel', SS); q(.69, .84, a + .02, a + w - .02, 0, .018); [M.lathe([(.022, 0), (.022, .018), (.017, .022)], 12, 'dark', BLK, (a + w * t, .765, f + d * .018), (d * P2, 0, 0)) for t in (.2, .36, .52, .68, .84)]
                else: [q(.13, .84, a + .02 + e * w / 2, a + w / 2 - .01 + e * (w / 2 - .01), 0, .018) for e in (0, 1)]; [M.tube([(a + w * (.44 + .12 * e), .52, f + d * .018), (a + w * (.44 + .12 * e), .54, f + d * .042), (a + w * (.44 + .12 * e), .70, f + d * .042), (a + w * (.44 + .12 * e), .72, f + d * .018)], .007, 6, 'steel', SS) for e in (0, 1)]
            if kind == 1:  # iron rings on the range
                for e in (.28, .72):
                    for d in (-1, 1): c = (a + w * e, .90, z + d * .20); M.lathe([(.12, 0), (.125, .012), (.10, .018), (.095, .006)], 20, 'dark', '#1a1b1c', c); [M.strut((c[0] + .13 * math.cos(g), .925, c[2] + .13 * math.sin(g)), (c[0] + .03 * math.cos(g), .925, c[2] + .03 * math.sin(g)), .012, .014, 'dark', '#1a1b1c') for g in np.arange(4) * P2 + .78]
                    if r.random() < .6: R = r.uniform(.10, .17); pot(M, a + w * e, .932, z + r.choice([-1, 1]) * .19, R, R * r.uniform(1.0, 1.7), r.random() < .7)
        # gantry: posts, two shelves full of plates, and a solid back so that a child cannot see over
        for x in np.linspace(x0 + .03, x1 - .03, max(2, int((x1 - x0) / 1.6) + 1)): M.b2((x - .015, .9, z - .015), (x + .015, 1.5, z + .015), 'steel', SS, .003)
        M.b2((x0 + .02, .90, z - .004), (x1 - .02, 1.47, z + .004), 'steel', '#99a1a3', 0); M.b2((x0, 1.47, z - .22), (x1, 1.495, z + .22), 'steel', SS, .006); M.b2((x0, 1.19, z - .17), (x1, 1.21, z + .17), 'steel', SS, .004); x = x0 + .25
        while x < x1 - .25:
            k = r.integers(6); d = r.choice([-1, 1])
            if k == 0: [M.lathe([(.06, 0), (.12, .014), (.118, .016), (.06, .005)], 20, 'enamel', '#eeece2', (x, 1.495 + j * .013, z)) for j in range(r.integers(4, 14))]
            if k == 1: pot(M, x, 1.495, z, .14, r.uniform(.14, .26))
            if k == 2: [M.lathe([(.035, 0), (.07, .04), (.075, .07), (.07, .07), (.03, .008)], 16, 'enamel', '#e4e8e2', (x, 1.495 + j * .028, z)) for j in range(r.integers(2, 6))]
            if k == 3: M.b2((x - .18, 1.495, z - .14), (x + .18, 1.60, z + .14), 'steel', SS, .02)
            if k == 4: jar(M, x, 1.495, z, '#b8a07a', .07, .22)
            if k == 5: M.b2((x - .16, 1.495, z - .1), (x + .16, 1.68, z + .1), 'coat', ('#b9a47c', '#a8503a')[r.integers(2)], .004)
            for d in (-1, 1):
                q = r.integers(7)
                if q == 0: cups(M, x - .08, 1.21, z + d * .1, 2)
                if q == 1: [M.lathe([(.05, 0), (.10, .012), (.098, .014), (.05, .004)], 18, 'enamel', '#eeece2', (x, 1.21 + j * .012, z + d * .09)) for j in range(r.integers(3, 9))]
                if q == 2: M.quad((x, 1.265, z + d * .165), .40, .10, 'print', CARD['tins'], (0, 0 if d > 0 else np.pi, 0)); M.b2((x - .2, 1.21, z + d * .05 if d > 0 else z - .163), (x + .2, 1.315, z + .163 if d > 0 else z - .05), 'coat', '#c9b48a', .003)
                if q == 3: M.box((x, .915, z + d * .24), (.34, .025, .22), 'wood', OAK, .006, (0, r.uniform(-.3, .3), 0)); M.strut((x - .12, .935, z + d * .22), (x + .02, .935, z + d * .26), .012, .012, 'dark', BLK); M.box((x + .09, .932, z + d * .275), (.16, .004, .035), 'steel', SS, .001, (0, -.28, 0))
                if q == 4: M.lathe([(.05, 0), (.11, .05), (.13, .10), (.12, .10), (.05, .01)], 20, 'steel', SS, (x, .90, z + d * .22))
                if q == 5: loft(M, [((x + t, .945 + .03 * math.sin(math.pi * (t + .14) / .28), z + d * .22), .035 + .025 * math.sin(math.pi * (t + .14) / .28), .055 * (.4 + .6 * math.sin(math.pi * (t + .14) / .28))) for t in np.linspace(-.14, .14, 7)], 'cloth', '#a8743c', 12)
            x += r.uniform(.42, .7)
        dec(M, ((x0 + x1) / 2, .005, z), x1 - x0 + .5, 1.3, 'shade', 'u')
    # the steam comes from here: a cracked main across each gap
    for gx, z in ((5.6, -42), (-5.6, -47), (5.6, -52)):
        for s in (-1, 1): M.tube([(gx + s * .80, .5, z), (gx + s * .66, .5, z), (gx + s * .58, .44, z), (gx + s * .52, .34, z)], .038, 10, 'steel', '#9aa4a8'); M.lathe([(.055, 0), (.06, .01), (.06, .04), (.055, .05)], 12, 'brass', BRASS, (gx + s * .74, .5, z), (0, 0, s * P2)); M.lathe([(.05, 0), (.045, .03), (.02, .035)], 12, 'coat', RED, (gx + s * .74, .56, z), ang=30)
def fridges():
    M = B; plugs = {round(p['p'][2], 1) for p in LAY['plugs']}
    for i, b in enumerate(bxs('fridge')):
        s = 1 if b['x'] < 0 else -1; F = Mesh('f'); hx, hz = .5, .8  # local: front looks to +x
        F.b2((-.48, .10, -hz), (.40, 2., -hz + .06), 'steel', SS, .01); F.b2((-.48, .10, hz - .06), (.40, 2., hz), 'steel', SS, .01); F.b2((-.48, 1.80, -hz), (.42, 2., hz), 'steel', SS, .012); F.b2((-.48, .06, -hz), (.42, .22, hz), 'steel', SS, .01); F.b2((-.48, .1, -hz), (-.42, 2, hz), 'steel', SS, 0); [F.lathe([(.03, 0), (.03, .06)], 10, 'dark', BLK, (x, 0, z)) for x in (-.4, .34) for z in (-.7, .7)]
        c = '#%02x%02x%02x' % ((round(255 * i / 5),) * 3); [F.quad((-.10, 1.01, z), .70, 1.56, 'ember', [0, 0, 1, 1], (0, P2, 0), c, 0, 1.) for z in (-.37, .37)]
        for z in (-.37, .37):
            [F.b2((.36, y0, z - .37), (.42, y1, z + .37), 'steel', '#8d9597', .008) for y0, y1 in ((.23, .30), (1.71, 1.78))]; [F.b2((.36, .23, z + e * .34 - .03), (.42, 1.78, z + e * .34 + .03), 'steel', '#8d9597', .008) for e in (-1, 1)]; F.quad((.405, 1.0, z), .64, 1.44, 'glass', [0, 0, 1, 1], (0, P2, 0), ao=1.); e = -1 if z > 0 else 1; F.tube([(.42, .75, z + e * .32), (.47, .78, z + e * .32), (.47, 1.22, z + e * .32), (.42, 1.25, z + e * .32)], .011, 8, 'dark', BLK)
            for y in (.42, .72, 1.02, 1.32, 1.60):  # shelves with what is left of supper
                [F.cyl((-.05, y, z - .32 + k * .08), (.34, y, z - .32 + k * .08), .004, 5, 'dark', '#1a1614') for k in range(9)]; r.random() < .75 and F.b2((.02, y + .01, z - .22), (.30, y + r.uniform(.05, .16), z + r.uniform(.0, .24)), 'dark', '#120d0a', .03)
        F.b2((.42, 1.84, -.16), (.43, 1.95, .16), 'dark', BLK, .003); F.quad((.4315, 1.895, 0), .26, .08, 'lume', CARD['c_r'], (0, P2, 0), '#ff9a50', 0, 1.); r_ = CARD['hot']; F.quad((.4215, 1.89, -.55), .26, .0975, 'print', r_, (0, P2, .04)); r2 = CARD['soot']; F.quad((.424, 1.45, .0), .5, .66, 'decal', r2, (0, P2, 0)) if i % 2 else 0
        M.merge(F, (b['x'], 0, b['z']), 0 if s > 0 else np.pi); side = 'w' if s > 0 else 'e'; pl = -X if s > 0 else X; W = Mesh('w'); dec(M, wp(side, pl, b['z'], 2.55, .012), 2.2, 1.4, 'soot', side); dec(M, (b['x'] + s * .7, .005, b['z']), 1.4, 1.9, 'shade', 'u')
        if round(b['z'], 1) in plugs:  # a red socket at a child's height, and the cable to it
            z = b['z'] + 1.12; onwall(M, side, pl, z - .09, z + .09, .88, 1.16, 0, .09, 'coat', RED, .02); onwall(M, side, pl, z - .07, z + .07, 1.17, 1.24, 0, .05, 'enamel', '#e8e4d8', .008); M.tube([wp(side, pl, z, 1.24, .03), wp(side, pl, z, 1.98, .03)], .014, 7, 'steel', SS)
    M.b2((-7.6, 2.2, -58.1), (-7.5, 2.3, -58.0), 'dark', BLK, 0) if 0 else None
def rest():
    M = B
    for t in bxs('trolley'):  # tray racks
        T = Mesh('t'); [T.b2((x - .015, .12, z - .015), (x + .015, 1.0, z + .015), 'steel', SS, .003) for x in (-.37, .37) for z in (-.66, .66)]; [caster(T, x, z, .055) for x in (-.36, .36) for z in (-.64, .64)]; T.b2((-.4, .98, -.7), (.4, 1.0, .7), 'steel', SS, .005)
        for y in (.18, .34, .50, .66, .82): T.b2((-.35, y, -.66), (.35, y + .012, .66), 'steel', SS, .003); [T.b2((-.31, y + .012, z - .29), (.31, y + .03, z + .29), 'steel', '#8d9597', .006) for z in (-.33, .33)]; [T.lathe([(.05, 0), (.095, .016), (.05, .05), (.004, .062)], 14, 'steel', SS, (x, y + .03, z)) for x in (-.15, .15) for z in (-.45, -.2, .2, .45) if r.random() < .7]
        cups(T, -.2, 1.0, .1, 5); pot(T, .15, 1.0, -.4, .13, .22, t='#c9cdc8'); M.merge(T, (t['x'], 0, t['z']), t['yaw'] or 0); dec(M, (t['x'], .005, t['z']), 1.1, 1.7, 'shade', 'u')
    # the order screen on its arm over the third counter
    C = Mesh('s'); C.box((0, 0, 0), (1.06, .66, .07), 'dark', BLK, .012); C.quad((0, .01, .0362), .98, .551, 'order', [0, 0, 1, 1], ao=1.); C.strut((0, .1, -.05), (0, .1, -.05), .1, .1) if 0 else None; M.merge(C, (-3.4, 1.86, -51.9)); [M.cyl((-3.4 + q, 2.15, -51.93), (-3.4 + q, 2.3, -51.93), .012, 8, 'steel', SS) for q in (-.3, .3)]
    # sinks along the back, sacks, flour bins, the clock and a mop
    for x0, x1 in ((-5.9, -2.0), (2.0, 5.9)):
        z = Z0 + .32; M.b2((x0, .82, z - .30), (x1, .90, z + .32), 'steel', SS, .012); onwall(M, 'n', Z0, x0, x1, .90, 1.15, 0, .02, 'steel', SS, .004); [M.b2((x - .02, 0, z + .24), (x + .02, .82, z + .28), 'steel', SS, .003) for x in np.linspace(x0 + .05, x1 - .05, 4)]; M.b2((x0 + .05, .20, z - .28), (x1 - .05, .22, z + .28), 'steel', SS, .004)
        for q in (.25, .7): x = x0 + (x1 - x0) * q; M.b2((x - .30, .56, z - .2), (x + .30, .82, z + .22), 'steel', '#8d9597', .02); M.quad((x, .9012, z + .01), .54, .38, 'print', CARD['c_k'], (-P2, 0, 0), '#2a2e30'); M.tube([(x, .9, z - .24), (x, 1.22, z - .24), (x, 1.28, z - .16), (x, 1.24, z - .04), (x, 1.18, z - .03)], .012, 8, 'steel', SS); [M.lathe([(.02, 0), (.03, .02), (.01, .03)], 10, 'steel', SS, (x + s * .1, .92, z - .24)) for s in (-1, 1)]
        for k in range(4): sack(M, x0 + .3 + k * .6, .22, z, r)
    for x, z in ((-7.3, -41.0), (-7.2, -44.6), (7.3, -47.4)): M.lathe([(.22, 0), (.24, .02), (.25, .55), (.26, .56), (.24, .58), (.02, .62)], 22, 'enamel', '#d8d4c4', (x, 0, z)); sack(M, x, 0, z + .62, r, 1.3); dec(M, (x, .005, z + .3), .9, 1.5, 'shade', 'u')
    for x, z, s in ((-3.0, -38.6, 1.6), (4.2, -44.6, 1.9), (-1.0, -54.6, 1.7), (2.6, -49.5, 1.3), (-5.6, -45.4, 1.6), (5.4, -53.6, 1.5)): dec(M, (x, .004, z), s, s * .7, 'puddle', 'u', roll=x)
    for z in (-40, -45, -50, -55): M.b2((-.14, -.01, z - .14), (.14, .006, z + .14), 'steel', '#7d8688', .003); [M.b2((-.11, .006, z - .10 + k * .05), (.11, .007, z - .08 + k * .05), 'dark', BLK, 0) for k in range(5)]
    M.lathe([(.19, 0), (.195, .03), (.17, .05), (.17, .035)], 26, 'steel', SS, (0, 2.62, Z0), (P2, 0, 0), capt=False) if 0 else None
def sack(M, x, y, z, r, s=1.): loft(M, [((x + r.uniform(-.01, .01), y + h * s, z), a * s, b * s, 3) for h, a, b in ((0, .15, .11), (.03, .19, .14), (.18, .20, .15), (.34, .18, .13), (.42, .13, .07), (.46, .15, .03))], 'cloth', ('#c9b48a', '#d8ccb0', '#b8a07a')[r.integers(3)], 14, 75)
def cab(M, z, o):  # o: the side its door is on, +1 south
    X_ = 1.6; a, b = z - 1.8, z + 1.8; J = .85; f = 's' if o > 0 else 'n'; bk = 'n' if o > 0 else 's'; pf, pb = (b, a) if o > 0 else (a, b)
    [onwall(M, s, p, u, v, 0, 3., -.05, 0, 'wood', '#a87c50', 0) for s, p, u, v in (('w', -X_, a, b), ('e', X_, a, b), (bk, pb, -X_, X_))]; [onwall(M, f, pf, u, v, 0, 3., -.2, 0, 'steel', SS, 0) for u, v in ((-X_, -J), (J, X_))]; onwall(M, f, pf, -J, J, 2.4, 3., -.2, 0, 'steel', SS, 0)
    for s, p, u, v in (('w', -X_, a, b), ('e', X_, a, b), (bk, pb, -X_, X_)):
        onwall(M, s, p, u, v, 0, .92, 0, .018, 'steel', '#99a1a3', .004); onwall(M, s, p, u, v, .92, .98, 0, .03, 'brass', BRASS, .006); onwall(M, s, p, u, v, 1.9, 1.94, 0, .015, 'brass', BRASS, .004); n = 4; [onwall(M, s, p, u + (v - u) * k / n - .012, u + (v - u) * k / n + .012, .98, 1.9, 0, .012, 'wood', WOOD, .004) for k in range(n + 1)]; [onwall(M, s, p, u + .1, v - .1, y, y + .07, .02, .05, 'wood', WOOD, .012) for y in (.26, .60)]
    sheet(M, (-X_, .002, b), (2 * X_, 0, 0), (0, 0, a - b), 'steel', '#848d90', .8); [M.b2((x - .05, .002, zz - .008), (x + .05, .008, zz + .008), 'steel', '#99a1a3', .002, ) for x in np.arange(-1.4, 1.5, .28) for zz in np.arange(a + .14, b, .28)] if not LO else 0; sheet(M, (-X_, 2.98, a), (2 * X_, 0, 0), (0, 0, b - a), 'coat', '#d8d4c4', 1); sheet(M, (-.85, 0.001, pf + .2 * max(o, 0) + (0 if o > 0 else 0)), (1.7, 0, 0), (0, 0, -.2), 'steel', SS, 1) if o > 0 else sheet(M, (-.85, .001, pf), (1.7, 0, 0), (0, 0, -.2), 'steel', SS, 1)
    M.lathe([(.02, -.14), (.15, -.11), (.19, -.04), (.19, 0)], 22, 'lume', '#000000', (0, 2.98, z)) if 0 else None; V = Mesh('v'); V.lathe([(.02, -.13), (.14, -.10), (.18, -.03), (.18, 0)], 22, 'opal', '#101010', (0, 2.97, z), ang=80, ao=1.); M.merge(V); M.lathe([(.20, -.02), (.21, 0)], 22, 'brass', BRASS, (0, 2.975, z))
    e = pf - o * .001; s = 'e'; onwall(M, f, pf, 1.05, 1.32, 1.0, 1.62, 0, .02, 'brass', BRASS, .006); [M.lathe([(.034, 0), (.034, .012), (.026, .016), (.026, .024), (.02, .027)], 16, 'enamel' if k else 'lume', '#e8e4d8' if k else '#ffc060', wp(f, pf, 1.185, y, .02), (P2 if o < 0 else -P2, 0, 0)) for k, y in ((0, 1.46), (1, 1.32))]; plate_(M, f, pf, -1.2, 1.4, .24, 'kick', .002, roll=.06); dec(M, (0, .012, z), 3.1, 3.5, 'shade', 'u')
if __name__ == '__main__': shell(); counters(); fridges(); rest(); cab(B, -60, 1); [m.bake(22 if not LO else 10, 1.2, 0., .30) for m in (S, B)]; out('kit', [S, B])
