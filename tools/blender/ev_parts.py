# Everything in the newer half that moves: each rigid piece around its own joint. y up; limbs point along +z; doors stand in the plane of x with their hinge or middle at 0.
from ev_nkit import *
S = []
def begin(n): M = Mesh(n); S.append(M); return M
LQ = '#e2e4e3'
# ================ the assembly arm. armturn: origin = middle of the base on the floor. armup: origin = shoulder. armelbow, armfore: origin = elbow. armhand: origin = wrist, tool along +z
M = begin('armturn'); M.lathe([(.58, 1.30), (.60, 1.315), (.60, 1.345), (.56, 1.36), (.50, 1.365)], 40, 'steel', GR2); M.lathe([(.50, 1.36), (.50, 1.42), (.47, 1.44)], 40, 'lacq', LQ, capb=False)
bolts(M, [(.55 * np.cos(a), 1.355, .55 * np.sin(a)) for a in np.arange(20) * .31416], (0, 1, 0), .016, .014)
for s in (-1, 1):
    loft(M, [((s * .30, 1.38, 0), .10, .34, 3.2), ((s * .30, 1.48, 0), .095, .30, 3), ((s * .29, 1.56, 0), .09, .235, 2.4), ((s * .285, 1.70, 0), .085, .13, 2.2), ((s * .285, 1.755, 0), .06, .05, 2)], 'lacq', LQ, 28); M.cyl((s * .20, 1.55, 0), (s * .44, 1.55, 0), .155, 32, 'steel', GR2, .012); M.cyl((s * .44, 1.55, 0), (s * .60, 1.55, 0), .125, 28, 'dark', DK1, .018); [M.lathe([(.128, 0), (.134, .006), (.128, .012)], 28, 'dark', BLK, (s * (.47 + i * .024), 1.55, 0), (0, 0, P2), capb=False, capt=False) for i in range(5)]
    bolts(M, [(s * .44, 1.55 + .14 * np.sin(a), .14 * np.cos(a)) for a in np.arange(8) * .785 + .4], (s, 0, 0), .011, .010)
M.box((0, 1.47, -.30), (.42, .20, .22), 'lacq', LQ, .04); M.box((0, 1.60, -.33), (.20, .10, .14), 'dark', DK1, .02); bundle(M, [(-.10, 1.40, -.42), (-.16, 1.62, -.50), (-.17, 1.80, -.30), (-.17, 1.74, -.05), (-.17, 1.62, .06)], 6, .015, .05, 2); pr(M, (0, 1.47, -.412), .15, 'tag3', (0, np.pi, 0))
def drum(M, x0, x1, r, mat='steel', t=GR2, seg=30, z=0, y=0): M.cyl((x0, y, z), (x1, y, z), r, seg, mat, t, .012)
M = begin('armup'); drum(M, -.195, .195, .20, 'lacq', LQ, 36); loft(M, [((0, 0, .02), .165, .185, 3), ((0, .005, .30), .150, .165, 3.2), ((0, .012, .75), .125, .135, 3.2), ((0, .010, 1.45), .108, .115, 3.2), ((0, .004, 1.90), .118, .125, 3), ((0, 0, 2.06), .110, .150, 2.6)], 'lacq', LQ, 32)
for s in (-1, 1): loft(M, [((s * .150, 0, 1.86), .045, .10, 2.8), ((s * .235, 0, 2.02), .05, .15, 2.4), ((s * .245, 0, 2.20), .05, .165, 2.1), ((s * .245, 0, 2.33), .045, .09, 2)], 'lacq', LQ, 22); M.cyl((s * .285, 0, 2.2), (s * .325, 0, 2.2), .115, 26, 'steel', GR2, .008); bolts(M, [(s * .325, .088 * np.sin(a), 2.2 + .088 * np.cos(a)) for a in np.arange(6) * 1.047], (s, 0, 0), .012, .010)
M.box((0, -.005, .52), (.262, .20, .10), 'dark', DK1, .01); M.box((0, 0, 1.55), (.230, .245, .07), 'dark', DK1, .01); [M.cyl((s * .07, -.15, .10), (s * .055, -.155, .95), .032, 14, 'steel', GR2, .004) for s in (-1, 1)]; [M.cyl((s * .055, -.155, .95), (s * .05, -.148, 1.55), .017, 12, 'chrome', '#eef0f2') for s in (-1, 1)]; M.box((0, -.145, 1.58), (.17, .06, .08), 'steel', GR2, .01)
bundle(M, [(-.17, .06, .06), (-.185, .10, .35), (-.160, .09, .9), (-.145, .08, 1.5), (-.19, .13, 1.9), (-.17, .16, 2.12)], 5, .014, .04, 4); [M.box((-.155 + .01 * (z > 1), .085, z), (.05, .085, .04), 'steel', GR3, .006) for z in (.42, .95, 1.42)]; pr(M, (.1355, .02, .98), .16, 'req', (0, P2, 0))
M = begin('armelbow')  # its own piece, so that it can go dark: a joint that runs too hot, in a cage
n = 26 if not LO else 14; pf = [(-.185, .20), (-.16, .232), (-.06, .240), (.06, .240), (.16, .232), (.185, .20)]; V = [(x, r * np.sin(a), r * np.cos(a)) for x, r in pf for a in np.arange(n) * 6.28319 / n]; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(5) for j in range(n)]; M.add(np.array(V), [f[::-1] for f in F], 'evn_hot', '#ffffff', uv=[[(0, 0)] * 4] * len(F), ao=1.)
for x in (-.19, .19): M.cyl((x - .012, 0, 0), (x + .012, 0, 0), .245, 32, 'steel', '#7a7f83', .004)
for x in (-.115, -.04, .04, .115): M.tube([(x, .250 * np.sin(a), .250 * np.cos(a)) for a in np.linspace(0, 6.283, 33)], .009, 6, 'dark', '#3a2a20', caps=False)
for a in np.arange(8) * .7854: M.strut((-.19, .256 * np.sin(a), .256 * np.cos(a)), (.19, .256 * np.sin(a), .256 * np.cos(a)), .022, .012, 'steel', '#6a6e72', .002, up=(0, np.sin(a), np.cos(a)))
M = begin('armfore'); drum(M, -.13, .13, .13, 'steel', GR3, 24); loft(M, [((0, 0, .20), .105, .12, 2.6), ((0, 0, .34), .125, .135, 3), ((0, 0, .62), .115, .120, 3.2), ((0, 0, 1.2), .086, .090, 3), ((0, 0, 1.72), .068, .072, 2.6), ((0, 0, 1.84), .074, .078, 2.2)], 'lacq', LQ, 28); M.lathe([(.125, 0), (.135, .01), (.135, .05), (.122, .06)], 28, 'dark', DK1, (0, 0, .32), (P2, 0, 0)); M.lathe([(.082, 0), (.09, .008), (.09, .05), (.082, .058)], 24, 'dark', DK1, (0, 0, 1.26), (P2, 0, 0)); M.box((0, .15, .52), (.15, .10, .34), 'dark', DK1, .03); [M.box((0, .203, .40 + i * .045), (.12, .012, .014), 'steel', GR3, .002) for i in range(6)]
for s in (-1, 1): M.strut((s * .062, 0, 1.80), (s * .066, 0, 2.03), .028, .115, 'lacq', LQ, .008); M.cyl((s * .05, 0, 2.0), (s * .095, 0, 2.0), .062, 20, 'steel', GR2, .006)
bundle(M, [(.09, .20, .52), (.13, .15, .75), (.10, .10, 1.25), (.085, .10, 1.7), (.06, .13, 1.98)], 4, .012, .035, 7)
M = begin('armhand'); M.cyl((-.045, 0, 0), (.045, 0, 0), .058, 20, 'dark', DK1, .006); M.lathe([(.050, .02), (.056, .05), (.056, .12), (.07, .13), (.07, .155), (.05, .16)], 24, 'steel', GR2, (0, 0, 0), (P2, 0, 0)); M.box((0, 0, .20), (.24, .075, .085), 'lacq', LQ, .012)
for s in (-1, 1): M.box((s * .085, 0, .285), (.022, .060, .10), 'steel', GR2, .004); M.strut((s * .085, 0, .32), (s * .035, 0, .45), .020, .055, 'steel', GR1, .003); M.strut((s * .035, 0, .445), (s * .022, 0, .53), .016, .045, 'rub', BLK, .003); M.cyl((s * .085, -.035, .32), (s * .085, .035, .32), .014, 10, 'steel', '#cfd3d6')
M.cyl((0, .075, .14), (0, .090, .34), .024, 14, 'dark', DK1, .003); M.cyl((0, .090, .34), (0, .072, .46), .013, 12, 'steel', '#c98a5a'); M.cyl((0, .072, .46), (0, .066, .505), .004, 6, 'steel', '#e8c8a0'); bundle(M, [(0, .11, .16), (.03, .17, .10), (.02, .14, -.06)], 3, .009, .02, 9); M.sw((0, -.040, .20), (.10, .008, .03), 'white')
for q_ in M.parts.values(): q_[:] = [(P * .80, N, U, C, c * .80, a) for P, N, U, C, c, a in q_]
# ================ the four sliding benches of the shaft, 4.4 x 1.5 x 1.05, along x
def plinth(M, k):
    HX, HZ, H = 2.2, .75, 1.05; M.b2((-HX, 0, -HZ + .10), (HX, .10, HZ - .10), 'dark', BLK, .01)
    for x in (-1.75, 1.75): [M.cyl((x, .06, s * .62 - .05), (x, .06, s * .62 + .05), .058, 18, 'steel', '#c3c7ca', .006) for s in (-1, 1)]; M.box((x, .10, 0), (.30, .08, 1.46), 'steel', GR3, .01)
    if k < 2:
        M.b2((-HX, H - .06, -HZ), (HX, H, HZ), 'steel', '#aab0b4', .008); [M.b2((-HX + .02, H - .004, z - .012), (HX - .02, H + .003, z + .012), 'dark', BLK, 0) for z in np.linspace(-.6, .6, 6)]
        for x in np.linspace(-2.05, 2.05, 5): [M.b2((x - .05, .10, z - .05), (x + .05, H - .06, z + .05), 'plate', GR2, .006) for z in (-.66, .66)]
        M.b2((-HX + .05, .30, -HZ + .05), (HX - .05, .33, HZ - .05), 'plate', GR3, .004); [M.b2((-HX + .08 + i * 1.02, .36, -.70), (-HX + .08 + i * 1.02 + .98, .96, .70), 'lacq' if (i + k) % 2 else 'plate', (LQ, GR2)[(i + k) % 2 == 0], .012) for i in range(4)]
        for i in range(4):
            for z in (-.706, .706):
                x = -HX + .57 + i * 1.02; LO or [M.box((x, .46 + j * .055, z), (.70, .016, .010), 'dark', BLK, 0) for j in range(4 + 3 * (i % 2))]; M.box((x + .34, .88, z), (.12, .025, .02), 'steel', '#c8ccd0', .004)
    elif k == 2:  # no top any more: ribs that hold things
        for x in np.linspace(-2.12, 2.12, 15): loft(M, [((x, .10, -.60), .022, .05, 3), ((x, .55, -.66), .024, .075, 3), ((x, .97, -.70), .024, .05, 3)], 'dark', '#1f2226', 10); loft(M, [((x, .10, .60), .022, .05, 3), ((x, .55, .66), .024, .075, 3), ((x, .97, .70), .024, .05, 3)], 'dark', '#1f2226', 10); M.tube(fillet([(x, .95, -.70), (x, .78 - .1 * np.cos(x), 0), (x, .95, .70)], .5, 9), .022, 8, 'steel', '#8f969b')
        for z in (-.72, .72): M.cyl((-HX, .98, z), (HX, .98, z), .032, 14, 'steel', '#c3c8cb')
        M.b2((-HX + .1, .12, -.42), (HX - .1, .60, .42), 'plate', GR3, .05)
    else:  # one smooth body, grown rather than built
        n = 24; [loft(M, [((x0 + (x1 - x0) * t, .56 + .02 * np.sin(t * 9), 0), a, b, 3.4) for t, a, b in zip(np.linspace(0, 1, 9), [.30, .42, .455, .46, .46, .46, .455, .42, .30], [.42, .62, .70, .72, .73, .72, .70, .62, .42])], 'worn', '#8f98a2', n) for x0, x1 in ((-HX, HX),)] if 0 else None
        V, F = [], []; nx, na = (44, 28) if not LO else (18, 14)
        for i in range(nx + 1):
            t = i / nx; x = -HX + 2 * HX * t; e = min(1, (1 - abs(2 * t - 1) ** 7)) ** .5; w = .73 * (.80 + .20 * e) + .02 * np.sin(x * 5.2); 
            for j in range(na): a = j / na * 6.28319; c, s_ = np.cos(a), np.sin(a); V.append((x, .56 + .47 * np.sign(s_) * abs(s_) ** .55 * (.75 + .25 * e) - .045 * np.exp(-(((x * 1.6) % 1.) - .5) ** 2 * 26) * (s_ > .5), w * np.sign(c) * abs(c) ** .55))
        for i in range(nx):
            for j in range(na): F.append([i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j])
        F += [list(range(na))[::-1], list(range(nx * na, (nx + 1) * na))]; M.add(np.array(V), F, 'worn', '#aab2ba', ang=65)
def bench(k):
    M = begin(f'slide{k}'); plinth(M, k); r = lines_(70 + k); H = 1.05
    if k == 0:  # a hunter, nearly done, in clamps
        robot(M, mat4_((.35, H + .30, 0), (0, P2, 0), 1.16), ['body', 'back', 'scapL', 'scapR', 'rump', 'head', 'aFL', 'bFL', 'cFL', 'aFR', 'bFR', 'aBR', 'bBR'], {}, 0, kind='hunter') if 0 else None
        c = rig('hunter')[2]['body']; T = np.eye(4); T[:3, 3] = -c; robot(M, mat4_((-.55, H + .34, 0), (0, -P2, 0), 1.16) @ T, ['body', 'back', 'scapL', 'scapR', 'rump', 'head', 'aFL', 'bFL', 'cFL', 'aFR', 'aBL', 'bBL', 'cBL', 'aBR', 'bBR'], {'aFL': (1.25, 0, .0), 'bFL': (-1.3, 0, 0), 'aBL': (1.1, 0, 0), 'bBL': (-1.5, 0, 0), 'aFR': (1.2, 0, 0), 'aBR': (1.1, 0, 0), 'bBR': (-1.4, 0, 0), 'head': (.35, 0, 0)}, kind='hunter')
        for x in (-.75, .35): [M.strut((x, H, z), (x, H + .30, z * .62), .035, .05, 'steel', GR2, .004) for z in (-.38, .38)]; M.box((x, H + .02, 0), (.10, .04, .9), 'steel', GR3, .006)
        [part(M, (1.15 + .26 * i, H + .06, -.18 + .1 * (i % 2)), (0, r.normal(0, .05), P2), b, 0, 'hunter', 1.16) for i, b in enumerate((['bFR', 'cFR'], ['cBR'], ['tail']))]; scara(M, (1.95, H, .42), 2.6, (.3, 1.5, .5)); scara(M, (.95, H, -.55), -.9, (.5, 1.3, .4), tool=1)
    if k == 1:  # two at once, from the inside out
        for q, x in enumerate((-1.05, .95)):
            c = rig('hunter')[2]['body']; T = np.eye(4); T[:3, 3] = -c; robot(M, mat4_((x, H + .36, .05), (0, P2 * (1 if q else -1), .0), 1.16) @ T, ['body', 'rump', 'aFL', 'aFR', 'bFL', 'aBL', 'aBR'] + (['scapL', 'scapR'] if q else []), {'aFL': (1.2, 0, 0), 'bFL': (-1.2, 0, 0)}, kind='hunter')
        for i, x in enumerate((-2.0, -.05, .1, 2.0)): scara(M, (x, H, (-.52, .5)[i % 2]), (.4, 2.6, -.6, 3.5)[i], (.35 + .1 * i, 1.5, .5), tool=i % 3, tint='#c9ced1')
        M.b2((-2.1, H, -.70), (2.1, H + .05, -.60), 'steel', GR3, .005); M.strut((-2.1, H + .62, -.66), (2.1, H + .62, -.66), .06, .04, 'steel', GR2, .004); [M.strut((x, H, -.66), (x, H + .62, -.66), .04, .04, 'steel', GR2, .004) for x in (-2.05, 0, 2.05)]; M.quad((0, H + .598, -.66), 4.0, .035, 'lamp', [.970, .955, .972, .957], FACE['d'])
    if k == 2:  # limbs only, held in the ribs, eight to a side
        for i, x in enumerate(np.linspace(-1.8, 1.8, 9 if not LO else 5)): part(M, (x, 1.02 + .02 * np.sin(i * 2), -.42), (P2 * .92, 0, 0), ['aFL', 'bFL', 'cFL'] if i % 2 else ['aBR', 'bBR', 'cBR'], 0, 'hunter', 1.16)
        for i, x in enumerate(np.linspace(-1.95, 1.95, 12 if not LO else 6)): M.tube(fillet([(x, .96, .70), (x + .03, 1.28 + .06 * np.sin(i * 1.7), .50), (x - .05, 1.20, .10 + .05 * np.cos(i))], .12, 6), .011, 7, 'steel', '#d3d8db'); M.cyl((x - .05, 1.20, .10 + .05 * np.cos(i)), (x - .055, 1.13, .03 + .05 * np.cos(i)), .006, 6, 'chrome', '#ffffff', 0, .001)
    if k == 3:  # what it makes now: a row of closed shapes, half sunk in the body, and hair-thin tools standing over them
        for i, x in enumerate((-1.45, -.5, .45, 1.4)):
            loft(M, [((x + t * .36, 1.02 + .06 * (1 - t * t), 0), .165 * (1 - t * t) ** .5 + .006, .30 * (1 - t ** 2) ** .5 + .006, 2.1) for t in np.linspace(-.985, .985, 13)], 'chrome', '#9fa8b0', 26); M.lathe([(.05, 0), (.056, .008), (.03, .012)], 20, 'dark', BLK, (x + .12, 1.225, 0)); M.sw((x + .12, 1.238, 0), (.012, .004, .012), 'cool')
            for j in range(7 if not LO else 3): a = j * .897 + i; p = np.array([x + .43 * np.cos(a), .98, .52 * np.sin(a)]); q = np.array([x + .10 * np.cos(a + .5), 1.27, .13 * np.sin(a + .5)]); M.tube([p, p + (0, .24, 0), (p + q) / 2 + (0, .30, 0), q], .0055, 6, 'chrome', '#dfe4e8')
for k in range(4): bench(k)
# ================ five kinds of small bright tool, 0.2 to 0.5 m, travelling along -z, one material
def tool(k):
    M = begin(f'tool{k}'); C_ = 'evn_river'; T_ = '#eef1f4'; sg = 8
    if k == 0:  # a stem with six needles for legs and a pair of tweezers in front
        M.lathe([(.004, -.10), (.018, -.07), (.024, 0), (.016, .06), (.004, .11)], sg, C_, T_, rot=(P2, 0, 0)); [M.tube([(s * .012, 0, z), (s * .07, .05, z - .01), (s * .11, -.10, z - .03)], .0035, 4, C_, T_, False) for s in (-1, 1) for z in (-.05, 0, .05)]; [M.tube([(s * .008, 0, -.09), (s * .022, .004, -.15), (s * .003, 0, -.21)], .004, 4, C_, T_, False) for s in (-1, 1)]
    if k == 1:  # a turning ring with a spike through it
        n = 14; M.tube([(.075 * np.cos(a), .075 * np.sin(a), 0) for a in np.linspace(0, 6.283, n + 1)], .007, 5, C_, T_, False); M.lathe([(.001, -.20), (.007, -.10), (.013, 0), (.007, .06), (.003, .16)], 7, C_, T_, rot=(-P2, 0, 0)); [M.strut((0, 0, 0), (.072 * np.cos(a), .072 * np.sin(a), 0), .006, .004, C_, T_) for a in (.5, 2.6, 4.7)]
    if k == 2:  # pincers on a long neck
        M.tube([(0, -.05, .22), (0, .015, .12), (0, .02, 0), (0, -.005, -.10)], .007, 6, C_, T_); M.box((0, -.005, -.11), (.036, .016, .03), C_, T_, .004); [M.tube([(s * .014, -.005, -.12), (s * .045, -.005, -.16), (s * .038, -.005, -.21), (s * .005, -.005, -.25)], .0055, 5, C_, T_) for s in (-1, 1)]; M.lathe([(.012, -.012), (.017, 0), (.012, .012)], 7, C_, T_, (0, .02, .02)); [M.tube([(0, .01, .05), (s * .06, .03, .07), (s * .10, -.08, .09)], .003, 4, C_, T_, False) for s in (-1, 1)]
    if k == 3:  # a spool with a bundle of hairs that reaches ahead
        M.lathe([(.032, -.03), (.034, -.026), (.014, -.018), (.014, .018), (.034, .026), (.032, .03)], 9, C_, T_, rot=(0, 0, P2)); [M.tube([(.018 * np.cos(a), .018 * np.sin(a), 0), (.034 * np.cos(a), .034 * np.sin(a), -.09), (.012 * np.cos(a + .6), .012 * np.sin(a + .6), -.24)], .0025, 3, C_, T_, False) for a in np.arange(7) * .8976]; [M.tube([(s * .03, 0, 0), (s * .07, .02, .04), (s * .08, -.09, .06)], .0032, 4, C_, T_, False) for s in (-1, 1)]
    if k == 4:  # a flat blade that swims, with fine ribs
        V = []; n = 9
        for i in range(n): t = i / (n - 1); z = -.22 + .44 * t; w = .046 * np.sin(np.pi * min(1, t * .97 + .02)) ** .7 + .001; V += [(-w, .01 * np.sin(t * 6), z), (0, .01 * np.sin(t * 6) + .012 * np.sin(np.pi * t), z), (w, .01 * np.sin(t * 6), z), (0, .01 * np.sin(t * 6) - .008 * np.sin(np.pi * t), z)]
        M.add(np.array(V), [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(n - 1) for j in range(4)], C_, T_, ang=70); [M.tube([(0, 0, z), (s * .06, .025, z + .02), (s * .095, -.015, z + .06)], .0028, 4, C_, T_, False) for s in (-1, 1) for z in (-.08, .0, .08)]
    z = (-.02, .0, .02, .0, -.06)[k]; y = (.026, .016, .036, .036, .015)[k]; M.lathe([(.001, -.006), (.006, 0), (.001, .006)], 5, 'evn_riverl', '#ffffff', (0, y, z))
K.LO, lo_ = False, LO; lk = K.lo_seg; K.lo_seg = lambda s, r: s
for k in range(5): tool(k)
K.LO, K.lo_seg = lo_, lk
# ================ doors
M = begin('lateL')  # half of the wide door, 1.5 x 2.9, its meeting edge at x = 0, reaching to -x; the other half is this one turned round
M.b2((-1.52, .01, -.07), (-.012, 2.90, .07), 'lacq', LQ, .008); [(M.b2((-1.44, y0, s * .066), (-.10, y1, s * .084), 'coat', WH, .010), None) for s in (-1, 1) for y0, y1 in ((.10, .92), (1.0, 1.9), (1.98, 2.80))]; M.b2((-.022, .01, -.055), (0, 2.90, .055), 'rub', BLK, .003); M.b2((-1.52, .01, -.085), (0, .055, .085), 'steel', GR1, .004); [M.b2((-.075, .12, s * .070), (-.045, 2.78, s * .078), 'steel', GR2, .002) for s in (-1, 1)]
M = begin('slot'); M.b2((-.08, .01, -1.05), (.08, 2.02, 1.05), 'steel', '#a9afb3', .01); [M.b2((s * .078, .08 + i * .24, -1.0), (s * .096, .29 + i * .24, 1.0), 'plate', GR1, .012) for s in (-1, 1) for i in range(8)]; M.b2((-.085, .0, -1.05), (.085, .05, 1.05), 'rub', BLK, .01); [M.b2((s * .096, .02, z - .025), (s * .108, 2.0, z + .025), 'steel', GR2, .003) for s in (-1, 1) for z in (-.7, .7)]; bolts(M, [(-.108, y, z) for z in (-.7, .7) for y in np.arange(.2, 2, .24)], (-1, 0, 0), .010, .006)
def pdoor(n, tint, glass, plate_):  # hinge at x = 0, leaf to +x, 0.96 x 2.05
    M = begin(n); D = Mesh('d'); w, h = .955, 2.045; D.b2((0.004, .008, -.019), (w, h, .019), 'wood', tint, .003)
    for e in (-1, 1): [D.b2((a, c, e * .016), (b, d, e * .027), 'wood', tint, .004) for a, b, c, d in ((.004, .115, .008, h), (w - .115, w, .008, h), (.115, w - .115, h - .13, h), (.115, w - .115, .008, .22), (.115, w - .115, .92, 1.06), (w / 2 - .05, w / 2 + .05, .22, .92))]; D.b2((w - .095, .93, e * .026), (w - .045, 1.13, e * .031), 'steel', '#a8935c', .003); D.lathe([(.009, 0), (.009, .025), (.024, .032), (.028, .045), (.022, .058), (.001, .062)], 16, 'steel', '#c0a868', (w - .07, 1.05, e * .030), (e * P2, 0, 0))
    [D.cyl((.0, y - .05, -.022), (.0, y + .05, -.022), .008, 8, 'steel', '#9a8a60') for y in (.25, 1.05, 1.82)]; M.merge(D)
    if plate_: [pr(M, (.48 + dx, y, .0295), w_, c, (0, 0, r_)) for dx, y, w_, c, r_ in ((0, 1.62, .19, 'storks', .03), (-.18, 1.42, .16, 'post0', -.06), (.20, 1.40, .15, 'post1', .08))]
pdoor('herDoor', '#c9d2cc', False, True); pdoor('kitDoor', '#d8cfb8', False, False)
# ================ things that hands are put on
M = begin('handle')  # origin: middle of the axle. Up at rest; it is pulled down towards the room (+z)
M.cyl((-.085, 0, 0), (.085, 0, 0), .030, 22, 'steel', '#d3d7da', .004); [M.cyl((s * .062, 0, 0), (s * .080, 0, 0), .050, 24, 'evn_red', '#ffffff', .004) for s in (-1, 1)]; [M.tube([(s * .070, 0, 0), (s * .070, .11, .012), (s * .070, .235, .040)], .0105, 14, 'evn_red', '#ffffff') for s in (-1, 1)]; M.cyl((-.105, .240, .042), (.105, .240, .042), .0195, 22, 'evn_red', '#ffffff', .007); [M.cyl((s * .0805, 0, 0), (s * .090, 0, 0), .016, 6, 'steel', '#e4e7ea', .002) for s in (-1, 1)]
M = begin('toaster')  # 0.30 x 0.19 x 0.18, slots along x, lever at +x. Stands on its feet at y = 0
loft(M, [((x, .100, 0), .082 * q, .078 * q, 4.2) for x, q in ((-.148, .80), (-.144, .93), (-.132, 1.), (.132, 1.), (.144, .93), (.148, .80))], 'chrome', '#cfd3d6', 36, 40)
M.b2((-.142, .012, -.074), (.142, .034, .074), 'dark', BLK, .006); [M.box((x, .006, z), (.022, .012, .022), 'rub', BLK, .003) for x in (-.11, .11) for z in (-.055, .055)]; [M.b2((-.105, .1795, z - .0135), (.105, .1835, z + .0135), 'dark', '#0b0b0c', .001) for z in (-.030, .030)]; [M.b2((-.112, .180, z - .020), (.112, .184, z - .0145), 'chrome', '#e8ebee', .001) for z in (-.030, .030, .0645, .0045)]; M.b2((.145, .05, -.010), (.153, .150, .010), 'dark', BLK, .003); M.box((.166, .135, 0), (.034, .014, .042), 'dark', BLK, .006); M.lathe([(.016, 0), (.015, .012), (.001, .014)], 18, 'dark', BLK, (.146, .062, .045), (0, 0, -P2)); 
M.tube(fillet([(-.146, .03, -.03), (-.21, .008, -.05), (-.30, .006, -.02), (-.40, .006, -.10), (-.50, .006, -.20), (-.56, .03, -.30), (-.56, .22, -.325)], .06, 6), .0042, 7, 'dark', '#2c211a'); M.box((-.56, .24, -.320), (.034, .046, .030), 'dark', '#2c211a', .006)
def bulb_(M, mat, g=1.):  # origin: middle of the glass
    n = 18 if not LO else 9; pb = [(.0135, .062), (.0145, .049), (.026, .022), (.031, 0), (.0285, -.021), (.018, -.035), (.004, -.040)]; V = [(q * g * np.cos(a), y * g, q * g * np.sin(a)) for q, y in pb for a in np.arange(n) * 6.28319 / n]; r_ = K.ATLAS['signs']['c_warm']; m_ = ((r_[0] + r_[2]) / 2, (r_[1] + r_[3]) / 2); M.add(np.array(V), [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(6) for j in range(n)], mat, '#ffffff', uv=[[m_] * 4] * (6 * n), ao=1.)
M = begin('kitbulb'); bulb_(M, 'lampkit')  # only what shines: cord, holder and the cold glass under it belong to the room
M = begin('candleJar')  # stands at y = 0; the wick ends at y = .098
M.lathe([(.036, 0), (.040, .006), (.040, .092), (.034, .100), (.035, .112), (.038, .114)], 26, 'evn_glassj', '#ffffff', capt=False); M.lathe([(.0375, .004), (.0375, .066), (.030, .070), (.008, .067), (.001, .067)], 24, 'evn_wax', '#ffffff'); M.tube([(0, .066, 0), (.001, .084, 0), (.004, .098, .001)], .0014, 5, 'dark', '#1a1410'); [M.lathe([(.0385, .098 + i * .005), (.0395, .100 + i * .005), (.0385, .102 + i * .005)], 26, 'evn_glassj', '#ffffff', capb=False, capt=False) for i in range(2)]
M = begin('counter')  # frame of the six wheels: r .075, .078 wide, .09 apart; its middle at 0, the reading side +z
M.b2((-.33, .098, -.12), (.33, .135, .115), 'steel', '#8f9498', .008); M.b2((-.33, -.135, -.12), (.33, -.098, .115), 'steel', '#8f9498', .008); [M.b2((s * .315 - .018, -.13, -.12), (s * .315 + .018, .13, .115), 'steel', '#8f9498', .008) for s in (-1, 1)]; M.b2((-.32, -.12, -.122), (.32, .12, -.108), 'dark', BLK, .002); [M.b2((-.225 + i * .09 + .0405, -.10, -.10), (-.225 + i * .09 + .0495, .10, .062), 'dark', '#1a1c1e', .001) for i in range(-1, 6)]
[M.b2((-.30, s * .078 - .022, .064), (.30, s * .078 + .022, .092), 'dark', '#202326', .003) for s in (-1, 1)]; M.cyl((-.30, 0, 0), (.30, 0, 0), .012, 10, 'steel', GR1); bolts(M, [(x, y, .115) for x in (-.315, .315) for y in (-.108, .108)], (0, 0, 1), .011, .006); M.cyl((0, -.13, -.04), (0, -.52, -.04), .017, 12, 'steel', GR1); M.lathe([(.06, 0), (.06, .010), (.022, .018)], 18, 'steel', GR1, (0, -.53, -.04)); bundle(M, [(.2, -.12, -.10), (.2, -.30, -.13), (.05, -.50, -.10)], 3, .006, .012, 3)
M = begin('speaker')  # on a wall behind it (-z): 0.20 wide, 0.26 high, middle of its back at 0
M.b2((-.10, -.13, 0), (.10, .13, .075), 'wood', '#6a4a32', .010); M.b2((-.086, -.050, .070), (.086, .116, .079), 'cloth', '#a89468', .003); M.lathe([(.060, 0), (.062, .003), (.056, .005)], 26, 'steel', '#8a7a54', (0, .033, .078), (P2, 0, 0)) if 0 else None; [M.b2((-.086, -.050 + i * .0277, .078), (.086, -.044 + i * .0277, .083), 'wood', '#6a4a32', .002) for i in range(7)]; M.lathe([(.017, 0), (.015, .016), (.001, .018)], 18, 'dark', '#2b211a', (-.045, -.090, .075), (P2, 0, 0)); M.lathe([(.017, 0), (.015, .016), (.001, .018)], 18, 'dark', '#2b211a', (.045, -.090, .075), (P2, 0, 0)); M.sw((0, -.090, .077), (.008, .008, .004), 'amber'); M.tube(fillet([(-.06, .128, .02), (-.06, .19, .008), (-.06, .60, .006), (-.06, 1.28, .006)], .03, 4), .003, 5, 'dark', '#3a2c20')
M = begin('tapwater')  # the stream: from y = 0 (the mouth) to y = -.30; it narrows and twists as it falls
n, k = 10, 15; V, U = [], []
for i in range(k): t = i / (k - 1); r = .0075 * (1 - .38 * t ** .6); V += [((r * (1 + .28 * np.sin(2 * a + t * 9))) * np.cos(a), -t * .3, (r * (1 + .28 * np.sin(2 * a + t * 9))) * np.sin(a)) for a in np.arange(n) * 6.28319 / n]; U += [(j / n, t) for j in range(n)]
M.add(np.array(V), [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n][::-1] for i in range(k - 1) for j in range(n)], 'evn_stream', '#ffffff', uv=[[U[v] for v in [i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n][::-1]] for i in range(k - 1) for j in range(n)], ang=80, ao=1.)
for M in S: M.bake(24 if not LO else 12, .7, None, floor=.30)
out('parts', S)
