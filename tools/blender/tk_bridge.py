# The railway bridge: brick and concrete approaches, forty-four steps at either end, a riveted lattice bridge over the river, two tracks in ballast, a walkway of iron plate, wires, cabinets, a trolley, rails. Run as said in tk_kit.py
from tk_kit import *
A, D, F = Mesh('b_iron'), Mesh('b_deck'), Mesh('b_floor'); r = np.random.default_rng(3); DK = 8.; XW, XE = -12.4, .4; TW, TE = -12.86, .86; G1, G2, RST = '#4c6a5e', '#3f594f', '#6a5044'; CON, BRI = '#a9a59b', '#b09a8c'; ZP = [-20, -50, -80, -110]; TOPY = 17.2
# floors
fl(F, XW + .15, -1.95, -138, 14, DK, 'fball', '#ffffff', 2. if not LO else 6.); fl(F, -1.95, XE - .15, -138, 14, DK + .001, 'fdeck', '#8d9490', 2. if not LO else 6.)
fl(F, -13.6, 1.8, 13.9, 26, 0, 'fasph', '#ffffff', 2.); fl(F, -13.6, 1.8, -150.3, -137.9, 0, 'fplaza', '#b8b8b4', 2.)
# tracks: sleepers, chairs, rails, guard rails on the bridge itself
for c in (-8.8, -3.8):
    for z in np.arange(-137.6, 13.8, .62 if not LO else 1.24):
        j = r.normal(0, .012); D.b2((c - 1.0 + j, DK - .10, z - .11), (c + 1.0 + j, DK + .035, z + .11), 'plas' if c < -5 else 'wood', '#a8a49a' if c < -5 else '#5a4a3c', .012)
        if not LO: [D.b2((c + s * .57 - .12, DK + .03, z - .07), (c + s * .57 + .12, DK + .055, z + .07), 'iron', RST, 0) for s in (-1, 1)]
    for s in (-1, 1):
        for zz in np.arange(-138, 14, 19 if not LO else 38):
            q = min(14, zz + (19 if not LO else 38)); x = c + s * .57; D.b2((x - .012, DK + .05, zz + .01), (x + .012, DK + .15, q - .01), 'iron', '#5e4436', 0); D.b2((x - .034, DK + .145, zz + .01), (x + .034, DK + .185, q - .01), 'metal', '#c4c8ca', .006); D.b2((x - .06, DK + .04, zz + .01), (x + .06, DK + .058, q - .01), 'iron', '#5e4436', 0)
        x = c + s * .36; not LO and D.b2((x - .03, DK + .04, -114), (x + .03, DK + .15, -16), 'iron', '#6a4a38', 0)
D.b2((-2.16, DK - .05, -138), (-1.94, DK + .06, 14), 'wall', '#9a968c', .01)  # cable trough with its lids
if not LO: [D.b2((-2.17, DK + .058, z), (-1.93, DK + .075, z + .96), 'plas', '#a29e94', .006) for z in np.arange(-138, 13.5, 1.)]
[D.b2((-1.9, DK - .01, z - .02), (.22, DK + .008, z + .02), 'metal', '#8a9490', 0) for z in np.arange(-136, 14, 2.4 if not LO else 7.2)]
# parapets: plate iron over the river, concrete on land
def para(x, s, z0, z1, iron):  # s: which side of it is the deck (+1 deck to the east)
    if iron:
        A.b2((x - .012, DK - .3, z0), (x + .012, DK + 1.04, z1), 'iron', G1, 0); A.b2((x - .14, DK + 1.02, z0), (x + .14, DK + 1.10, z1), 'iron', G2, .02); [A.b2((x - .07, DK + y, z0), (x + .07, DK + y + .03, z1), 'iron', G2, 0) for y in (.02, .52)]
        for z in np.arange(z0 + .75, z1, 1.5 if not LO else 3.75):
            A.b2((x - .11, DK, z - .012), (x + .11, DK + 1.02, z + .012), 'iron', G2, 0); A.b2((x - .05, DK, z - .05), (x + .05, DK + 1.02, z + .05), 'iron', G1, 0)
            for q in (-1, 1): rivets(A, (x + s * .013, DK + .1, z + q * .09), (x + s * .013, DK + .98, z + q * .09), (s, 0, 0), .13, tint=G1)
    else:
        G = [(-.15, 0), (-.13, .06), (-.10, .10), (-.10, .92), (-.15, .96), (-.15, 1.08), (-.13, 1.10), (.13, 1.10), (.15, 1.08), (.15, .96), (.10, .92), (.10, .10), (.13, .06), (.15, 0)]
        for z in np.arange(z0, z1 - .1, 4.):
            q = min(z1, z + 4); Q = Mesh('q'); Q.extrude([(a, b) for a, b in G][::-1], q - z - .02, 'wall', CON); D.merge(Q, (x, DK, (z + q) / 2)); 
        n = abs(z1 - z0); side = 'w' if s > 0 else 'e'; drips(D, side, x + s * .10, z0, z1, DK + .93, .9, int(n / 5), int(z0) + 200, w=1.1)
        [D.b2((x - .14, DK - 1.2, z0), (x + .14, DK, z1), 'wall', CON, 0)]
for x, s in ((XW, 1), (XE, -1)): para(x, s, -138, -118, False); para(x, s, -118, -13, True); para(x, s, -13, 14, False)
for z, n in ((14, -1), (-138, 1)):
    for a, b in ((XW, -10.), (-2., XE)): D.b2((a, DK - .5, z - .15), (b, DK + 1.1, z + .15), 'wall', CON, .02); D.b2((a - .02, DK + 1.04, z - .18), (b + .02, DK + 1.12, z + .18), 'wall', '#bdb9ae', .02)
# the lattice: two planes outside the parapets, panels of 7.5 m, posts that stand on the deck every thirty
PZ = np.arange(-117.5, -12, 7.5)
for x, s in ((TW, 1), (TE, -1)):
    for y, h in ((7.1, .9), (TOPY, .62)):
        for a, b in zip(PZ[:-1], PZ[1:]):
            A.b2((x - .24, y - h / 2, a), (x - .20, y + h / 2, b), 'iron', G1, 0); A.b2((x + .20, y - h / 2, a), (x + .24, y + h / 2, b), 'iron', G1, 0); [A.b2((x - .30, y + q * h / 2 - .012, a), (x + .30, y + q * h / 2 + .012, b), 'iron', G2, 0) for q in (-1, 1)]
            for q in (-1, 1): rivets(A, (x + s * .24, y + q * (h / 2 - .07), a), (x + s * .24, y + q * (h / 2 - .07), b), (s, 0, 0), .22, .016, G1)
    for i, z in enumerate(PZ):
        lattice(A, (x, 7.5, z), (x, TOPY - .3, z), .34, .26, G1, up=(1, 0, 0) if 1 else 0, n=14); P_g = [(-.62, -.1), (.62, -.1), (.62, .55), (.32, 1.05), (-.32, 1.05), (-.62, .55)]
        for y, f in ((7.55, 1), (TOPY - .3, -1)):
            Q = Mesh('q'); Q.extrude([(a, b * f) for a, b in P_g][::f], .016, 'iron', G2); [A.merge(Q, (x + q * .25, y, z), P2) for q in (-1, 1)]
            if not LO: [rivets(A, (x + s * .262, y + f * .1, z + a), (x + s * .262, y + f * (.95 if abs(a) < .4 else .55), z + a), (s, 0, 0), .11, .016, G1) for a in (-.5, -.25, .25, .5)]
    for i, (a, b) in enumerate(zip(PZ[:-1], PZ[1:])):
        lattice(A, (x - .09, 7.6, a), (x - .09, TOPY - .35, b), .30, .13, G1, n=16, up=(1, 0, 0)); lattice(A, (x + .09, TOPY - .35, a), (x + .09, 7.6, b), .30, .13, G1, n=16, up=(1, 0, 0))
        c = (a + b) / 2; y = (7.6 + TOPY - .35) / 2; A.b2((x - .17, y - .3, c - .3), (x + .17, y + .3, c + .3), 'iron', G2, .0)
for z in ZP:
    for x, X in ((-12, TW), (0, TE)):  # posts: exactly where one bumps into them
        for q in (-1, 1): A.b2((x - .3, DK, z + q * .48 - .015), (x + .3, TOPY, z + q * .48 + .015), 'iron', G1, 0); A.b2((x + q * .27 - .012, DK, z - .48), (x + q * .27 + .012, TOPY, z + .48), 'iron', G1, 0) if LO else [A.b2((x + q * .27 - .012, DK, z + p - .07), (x + q * .27 + .012, TOPY, z + p + .07), 'iron', G1, 0) for p in (-.41, .41)]
        if not LO:
            for q in (-1, 1):
                n = 13; [A.strut((x + q * .28, DK + .4 + (TOPY - DK - .8) * i / n, z + (.38 if i % 2 else -.38)), (x + q * .28, DK + .4 + (TOPY - DK - .8) * (i + 1) / n, z + (-.38 if i % 2 else .38)), .07, .010, 'iron', G2, 0, (1, 0, 0), False) for i in range(n)]
                for p in (-.41, .41): rivets(A, (x + q * .282, DK + .1, z + p), (x + q * .282, DK + 4, z + p), (q, 0, 0), .16, .016, G1)
        A.b2((x - .36, DK - .02, z - .56), (x + .36, DK + .16, z + .56), 'iron', G2, .02); s = np.sign(X - x)
        [A.b2((min(x, X), y - .15, z - .2), (max(x, X), y + .15, z + .2), 'iron', G2, 0) for y in (DK + 5.2, TOPY - .1)]; card(A, 'w' if x < -5 else 'e', x + (.29 if x < -5 else -.29), z, DK + 1.75, .52, 'ashi', d=.01) if z in (-20, -110) else None
    for y in (TOPY - .25, TOPY - 1.35): A.strut((-12, y, z - .2), (0, y, z - .2), .10, .16, 'iron', G1); A.strut((-12, y, z + .2), (0, y, z + .2), .10, .16, 'iron', G1)
    n = 10
    for q in (-.2, .2): [A.strut((-12 + 12 * i / n, TOPY - (.25 if i % 2 else 1.35), z + q), (-12 + 12 * (i + 1) / n, TOPY - (1.35 if i % 2 else .25), z + q), .09, .012, 'iron', G2, 0, (0, 0, 1), False) for i in range(n)]
    for x, e in ((-11.8, 1), (-.2, -1)): A.strut((x, TOPY - 3.4, z), (x + e * 2.4, TOPY - 1.35, z), .30, .14, 'iron', G1, 0, (0, 1, 0), False)
for i, z in enumerate(np.arange(-117.5, -20, 15)): [lattice(A, (TW, TOPY + .1, z + (0 if q else 15)), (TE, TOPY + .1, z + (15 if q else 0)), .22, .10, G2, n=12) for q in (0, 1)]; A.strut((TW, TOPY, z), (TE, TOPY, z), .24, .2, 'iron', G1)
# under it: cross beams, stone piers in the river
[A.b2((TW, 6.65, z - .16), (TE, 7.7, z + .16), 'iron', G2, 0) for z in np.arange(-117.5, -12, 3.75 if not LO else 7.5)]; [A.b2((x - .15, 6.9, -118), (x + .15, 7.85, -13), 'iron', G2, 0) for x in (-9.5, -8.1, -4.5, -3.1)]
for z in (-46, -84):
    for a, b, y0, y1 in ((-14.4, 2.4, -6, -1.2), (-13.6, 1.6, -1.2, 6.2)): D.b2((a, y0, z - 1.7), (b, y1, z + 1.7), 'wall', '#8e8a80', .3)
    [D.lathe([(1.7, -6), (1.7, -1.2), (.9, -.2)], 14, 'wall', '#8e8a80', (x, 0, z)) for x in (-14.4, 2.4)]
# approaches on land: walls of concrete between brick-coloured pilasters, arches one can see into
for z0, z1 in ((-12.8, 14.), (-138., -117.6)):
    for x, sd in ((XW - .02, 'e'), (XE + .02, 'w')):
        n = 3; w = (z1 - z0) / n; H = [(z0 + w * (i + .22), z0 + w * (i + .78), -.5, 4.6) for i in range(n)]; side = 'w' if sd == 'w' else 'e'; wall(D, side, x, z0, z1, DK, H, 'plas', BRI, 0, .5, 2.5)
        for p, q, c, d in H: s = 1 if sd == 'w' else -1; D.b2((x - s * 2.6 - .02, 0, p), (x - s * 2.6 + .02, d, q), 'shut', '#6a7276', 0); [D.b2((min(x, x - s * 2.6), 0, a - .05), (max(x, x - s * 2.6), d, a + .05), 'plas', BRI, 0) for a in (p, q)]; D.b2((min(x, x - s * 2.6), d, p), (max(x, x - s * 2.6), d + .06, q), 'plas', BRI, 0)
        drips(D, side, x, z0, z1, DK - .1, 3., 6, int(z0) + 300, w=2.2)
for z, sd in ((13.98, 'n'), (-137.98, 's')):  # end walls beside the steps
    for a, b in ((-13.4, -10.4), (-1.6, 1.4)): wall(D, sd, z, a, b, DK, [], 'plas', BRI, 0, .3, 2.5); drips(D, sd, z, a, b, DK - .2, 2.6, 2, int(a) + 40)
# steps, with yellow edges, walls with coping and pipe rails, tactile paving at both ends
for S, up in (((14, 26), 1), ((-150, -138), 0)):
    n = 44; run = 12 / n; rise = DK / n
    for i in range(n):
        y = (i + 1) * rise if up else DK - (i + 1) * rise; za, zb = (S[1] - (i + 1) * run, S[1] - i * run)
        if LO: grid(F, [[(-10, y, zb), (-2, y, zb)], [(-10, y, za), (-2, y, za)]], 'fplaza', '#aaa69c', (0, 1, 0)); e, f = (y - rise, zb) if up else (y, za); grid(D, [[(-10, e, f), (-2, e, f)], [(-10, e + rise if up else e - rise, f), (-2, e + rise if up else e - rise, f)]], 'wall', '#8e8a80', (0, 0, 1 if up else -1)); continue
        grid(F, [[(x, y, z) for x in np.linspace(-10, -2, 5)] for z in (zb, za)], 'fplaza', '#aaa69c', (0, 1, 0)); f, e = (zb, y - rise) if up else (za, y - rise); q = 1 if up else -1
        grid(D, [[(x, v, f) for x in np.linspace(-10, -2, 5)] for v in (e, e + rise)], 'wall', '#8e8a80', (0, 0, q)); D.b2((-9.98, y - .02, f - q * .045), (-2.02, y + .004, f + q * .004), 'coat', '#c9a22c' if i in (0, 1, n - 1, n - 2) else '#77756e', 0)
    for x, s in ((-10.2, 1), (-1.8, -1)):
        D.b2((x - .2, 0, S[0]), (x + .2, DK + 1.04, S[1]), 'plas', '#b4aea2', .02); D.b2((x - .25, DK + 1.0, S[0] - .04), (x + .25, DK + 1.1, S[1] + .04), 'wall', '#c0bcb0', .02); sd = 'w' if s > 0 else 'e'; drips(D, sd, x + s * .2, S[0], S[1], DK + 1., 2.6, 5, int(x) + 70)
        P = [(x + s * .29, (0 if up else DK) + .9, S[1] - .1), (x + s * .29, (DK if up else 0) + .9, S[0] + .1)]; [D.tube([np.array(p) + (0, h, 0) for p in P], .021, 8, 'metal', '#b9bfc0') for h in (0, -.22)]
        for k in range(8): t = (k + .5) / 8; p = np.array(P[0]) * (1 - t) + np.array(P[1]) * t; D.tube([p + (-s * .1, -.22, 0), p + (0, -.22, 0), p], .012, 5, 'metal', '#b9bfc0')
    for zz, y in (((26.0, 0), (13.6, DK)) if up else ((-137.6, DK), (-150.0, 0))):
        if y == 0: D.b2((-9.9, .0, (S[1] if up else S[0]) - (0 if up else .32)), (-2.1, .012, (S[1] if up else S[0]) + (.0 if not up else 0) + .001), 'coat', '#c9a22c', 0)
        else: Q_ = (13.35, 13.75) if up else (-137.75, -137.35); D.b2((-9.9, DK, Q_[0]), (-2.1, DK + .014, Q_[1]), 'coat', '#b8942a', 0); not LO and [D.lathe([(.022, .014), (.014, .022)], 6, 'coat', '#c9a22c', (x, DK, z)) for x in np.arange(-9.85, -2.1, .16) for z in np.linspace(Q_[0] + .06, Q_[1] - .06, 3)]
# lamps: on brackets from the lattice where the light is; the same, dead, along the front half; one at the steps
def bracket(z, reg):
    A.tube(fillet([(TE - .2, DK + 5.4, z), (TE - .2, DK + 6.5, z), (.1, DK + 6.55, z)], .5, 6), .035, 8, 'iron', G2); D.lathe([(.03, .20), (.10, .16), (.20, .03), (.21, 0), (.19, .0)][::-1], 16, 'coat', '#dcdcd4', (.1, DK + 6.1, z)); D.cyl((.1, DK + 6.28, z), (.1, DK + 6.56, z), .02, 6, 'iron', G2); lit(D, reg, lambda q: q.lathe([(.01, -.05), (.10, -.035), (.155, .012), (.15, .03)], 12, 'coat', '#ffffff', (.1, DK + 6.1, z), capt=False), '#e8f2ff')
[bracket(z, 'west') for z in (-98, -114, -132)]; [bracket(z, 'dead') for z in (-35, -65)]
D.b2((-2.02, 5.72, 19.7), (-1.94, 6.16, 20.3), 'coat', '#5a6064', .02); lit(D, 'nishi', lambda q: q.b2((-2.10, 5.78, 19.76), (-2.02, 6.10, 20.24), 'coat', '#ffffff', .02), '#e8f2ff')
# wires: carrier, droppers, contact wire over both tracks; feeders on insulators outside
for c in (-8.8, -3.8):
    Z_ = [13.] + ZP + [-137.]
    for a, b in zip(Z_[:-1], Z_[1:]):
        A.hang((c, 14.8, a), (c, 14.8, b), .9, .009, 9, seg=4, mat='rubber', tint='#ffffff'); A.tube([(c, 13.2, a), (c, 13.2, b)], .008, 4, 'rubber', '#ffffff', caps=False); [A.tube([(c, 13.2, a + (b - a) * t), (c, 14.8 - 3.6 * t * (1 - t), a + (b - a) * t)], .004, 3, 'rubber', '#ffffff', caps=False) for t in (np.linspace(.1, .9, 7) if not LO else ())]
    for z in ZP: A.tube([(c - 1.5, 15.85, z), (c - 1.5, 13.6, z), (c, 13.25, z)], .02, 6, 'metal', '#9aa2a4'); A.lathe([(.03, 0), (.06, .02), (.03, .05), (.06, .07), (.03, .10), (.06, .12), (.03, .15)], 8, 'gloss', '#6a4a36', (c, 14.85, z)); A.tube([(c, 14.98, z), (c, 15.85, z)], .012, 5, 'metal', '#9aa2a4')
for x in (TW - .5, TE + .5):
    for y in (13.2, 14.1, 15.):
        for a, b in zip([13., *ZP], [*ZP, -137.]): A.hang((x, y, a), (x, y, b), .55, .012, 8, seg=4, mat='rubber', tint='#ffffff')
        [(A.b2((min(x, x + .5 * np.sign(-6 - x)), y - .16, z - .03), (max(x, x + .5 * np.sign(-6 - x)), y - .1, z + .03), 'iron', G2, 0), A.lathe([(.03, -.1), (.055, -.07), (.03, -.04), (.055, -.01), (.02, .0)], 8, 'gloss', '#cfd2cc', (x, y, z))) for z in ZP]
for z, s in ((13.4, 1), (-137.4, -1)):  # end masts of the wires, out of the way
    for x in (TW - .1, TE + .1): A.cyl((x, 0, z), (x, 16.6, z), .16, 12, 'metal', '#9aa19e')
    A.b2((TW - .1, 15.9, z - .08), (TE + .1, 16.1, z + .08), 'metal', '#9aa19e', 0); A.b2((TW - .1, 15.0, z - .05), (TE + .1, 15.1, z + .05), 'metal', '#9aa19e', 0)
[D.tube([(.2, DK + y, 14), (.2, DK + y, -138)], .022, 5, 'rubber', '#ffffff', caps=False) for y in (.62, .70, .78)]
# signs
for z in (-38, -92): cd(D, (TE - .26, DK + 2.2, z), 1.9, 'sumida', (0, -P2, 0)); D.b2((TE - .25, DK + 1.92, z - .97), (TE - .21, DK + 2.48, z + .97), 'coat', '#9aa09c', .006)
# cabinets, trolleys, rails: sizes from the layout
for i, b in enumerate(boxes('sigbox', f=lambda b: b['z'] < 26)):
    (x0, y0, z0), (x1, y1, z1) = lo_hi(b); t = ('#8f9690', '#9aa3a6', '#7d857c')[i % 3]; D.b2((x0 + .03, y0 + .12, z0 + .03), (x1 - .03, y1 - .06, z1 - .03), 'iron', t, .02); D.b2((x0, y1 - .07, z0), (x1, y1, z1), 'iron', t, .025); D.b2((x0 + .02, y0, z0 + .02), (x1 - .02, y0 + .14, z1 - .02), 'wall', '#8a867c', .02)
    for s, X in ((1, x1 - .03), (-1, x0 + .03)):
        for a, c in ((z0 + .07, (z0 + z1) / 2 - .015), ((z0 + z1) / 2 + .015, z1 - .07)): D.b2((min(X, X + s * .018), y0 + .2, a), (max(X, X + s * .018), y1 - .12, c), 'iron', t, .006); [D.b2((min(X, X + s * .026), y0 + .28 + k * .035, a + .08), (max(X, X + s * .026), y0 + .295 + k * .035, c - .08), 'iron', '#50564f', 0) for k in range(6 if not LO else 0)]
        D.b2((min(X, X + s * .05), y0 + .72, (z0 + z1) / 2 - .06), (max(X, X + s * .05), y0 + .80, (z0 + z1) / 2 - .03), 'metal', '#b9bdbc', .006); card(D, 'w' if s > 0 else 'e', X, (z0 + z1) / 2 + .32 * (1 if i % 2 else -1), y0 + .96, .34, ('volt', 'bunden')[i % 2], d=.02)
    pipe(D, [(x0 + .2, y0 + .1, z0 + .02), (x0 + .2, y0 + .1, z0 - .4), (x0 + .2, y0 - .05, z0 - .42)], .035, '#5a5e5c', 'coat', flange=9)
for i, b in enumerate(boxes('trolley')):
    (x0, y0, z0), (x1, y1, z1) = lo_hi(b); c = (x0 + x1) / 2
    for z in (z0 + .5, z1 - .5): D.cyl((c - .72, y0 + .33, z), (c + .72, y0 + .33, z), .035, 8, 'metal', '#8a8e8c'); [D.lathe([(.17, 0), (.17, .02), (.15, .03), (.15, .09), (.05, .1)], 16, 'iron', '#5c4a3e', (c + s * .56, y0 + .355, z), (0, 0, -s * P2)) for s in (-1, 1)]
    D.b2((x0, y0 + .46, z0), (x1, y0 + .56, z1), 'iron', '#a8842c', .01); [D.b2((x0 + .03, y0 + .56, z0 + .02 + k * .28), (x1 - .03, y0 + .60, z0 + .28 + k * .28), 'wood', '#6d5a46', .006) for k in range(12)]
    for x, z in ((x0 + .05, z0 + .05), (x1 - .05, z0 + .05), (x0 + .05, z1 - .05), (x1 - .05, z1 - .05)): D.cyl((x, y0 + .56, z), (x, y1, z), .022, 8, 'coat', '#a8842c')
    D.tube([(x0 + .05, y1, z0 + .05), (x1 - .05, y1, z0 + .05)], .02, 8, 'coat', '#a8842c'); D.b2((x0 + .15, y0 + .6, z0 + .3), (x0 + .75, y0 + .86, z0 + 1.1), 'coat', '#8a2c22', .02); D.b2((x0 + .15, y0 + .85, z0 + .3), (x0 + .75, y0 + .88, z0 + 1.1), 'metal', '#9a9e9c', .01); [D.cyl((x0 + .95 + .13 * k, y0 + .64, z0 + .4), (x0 + .95 + .13 * k, y0 + .64 + .0 * k, z0 + 2.2), .035, 8, 'metal', '#8f7a5c') for k in range(4)]
    loft(D, [((c, y0 + .74, z), .72 * k, .15 * k + .02) for z, k in ((z1 - 1.5, .5), (z1 - 1.3, .95), (z1 - .9, 1.), (z1 - .5, .97), (z1 - .25, .5))], 'fabric', '#35618a', 16, fold=lambda t, a: .07 * math.sin(a * 7 + t * 9))
for b in boxes('rails11'):
    (x0, y0, z0), (x1, y1, z1) = lo_hi(b); [D.b2((x0, y0 + k * .32, z), (x1, y0 + k * .32 + .13, z + .16), 'wood', '#5a4a3a', .01) for k in range(3) for z in (z0 + .3, (z0 + z1) / 2, z1 - .5)]
    for k in range(3):
        for j in range(5): x = x0 + .12 + j * .19; y = y0 + .13 + k * .32; D.b2((x - .06, y, z0), (x + .06, y + .02, z1), 'iron', '#7a4a34', 0); D.b2((x - .01, y, z0), (x + .01, y + .13, z1), 'iron', '#7a4a34', 0); D.b2((x - .034, y + .11, z0), (x + .034, y + .16, z1), 'iron', '#7a4a34', .005)
if not LO:  # small litter of years
    for _ in range(40): x, z = r.uniform(-1.8, .1), r.uniform(-136, 12); D.box((x, DK + .012, z), (r.uniform(.03, .1), .02, r.uniform(.03, .12)), 'ball', '#8a867c', .005, (0, r.uniform(0, 3), 0))
    for _ in range(9): down(D, r.uniform(-1.5, 0), r.uniform(-130, 10), r.uniform(.5, 1.2), 'stain', DK + .006 + _ * .0004)
for M, n, d, fr in ((A, 14 if not LO else 7, 1.2, .35), (D, 18 if not LO else 8, 1.3, .3)): M.bake(n, d, None, fr)
aofloor(F, [D], 14 if not LO else 8, 1.4, .35)
out('bridge', [A, D, F], cell=None)
