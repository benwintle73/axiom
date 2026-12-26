# What the lanes half of chapter 11 has in common (tk_lanes, tk_konbini, tk_oba, tk_under, tk_lparts), on top of tk_kit.py
from tk_kit import *
import re
hi = not LO; r = np.random.default_rng(47)
def take(names, G):  # small machines and cars of the kitchen street, standing in this half as well: their power comes from Negishi
    S_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tk_kappa.py')).read(); [exec(re.search(rf'^def {n}\(.*?(?=^\S)', S_, re.S | re.M).group(0).replace("'nishi'", "'neg'").replace('global G; ', ''), G) for n in names]
if LO: FOLD.pop('plas', None)  # plaster keeps its own picture here: whole houses are made of it
_add = Mesh.add
def soft(s, V, F, mat, tint='#ffffff', *a, **k):  # old wood is grey-brown: the scans are red enough already
    if mat in ('ced', 'lap', 'fced', 'wood'): c = [int(tint[i:i + 2], 16) for i in (1, 3, 5)]; g = .35 * c[0] + .5 * c[1] + .15 * c[2]; q = .42 if mat != 'wood' else .75; tint = '#%02x%02x%02x' % tuple(int(min(255, g + (v - g) * q)) for v in c)
    return _add(s, V, F, mat, tint, *a, **k)
Mesh.add = soft
take(['ac', 'wheel', 'kei', 'crates', 'vend'], globals())
SG = {'w': 1, 'e': -1, 'n': 1, 's': -1}; YAW = {'n': 0, 'w': P2, 's': np.pi, 'e': -P2}  # a thing built looking to +z, turned to stand against that wall
def at(M, Q, sd, pl, u, y, d, k=1.): M.merge(Q, wp(sd, pl, u, y, d), YAW[sd]) if k == 1 else turn(M, Q, wp(sd, pl, u, y, d), (0, YAW[sd], 0), k)
def lgt(M, sd, pl, a, b, y0, y1, d, reg, tint='#ffffff', gain=1.): lit(M, reg, lambda q: onwall(q, sd, pl, a, b, y0, y1, d, d + .012, 'coat', '#ffffff', 0), tint, gain)
def pot(M, x, z, y, R, h, plant=0, tint='#9a5a3c'):
    M.lathe([(R * .7, 0), (R, h), (R * 1.08, h), (R * 1.08, h + .02), (R * .9, h + .02), (R * .88, h - .03), (.004, h - .03)], 14 if hi else 6, 'plas', tint, (x, y, z))
    n = (26 if plant == 0 else 14) if hi else 9; S_ = 1 if hi else 1.5
    for i in range(n):
        a = i * 2.4 + r.random(); L = r.uniform(.5, 1.) * (h * 1.5 + .12); t = r.uniform(.15, 1.1) if plant != 1 else r.uniform(.02, .35); d = np.array([math.cos(a) * math.sin(t), math.cos(t), math.sin(a) * math.sin(t)]); o = np.array([x, y + h - .02, z]) + np.array([math.cos(a), 0, math.sin(a)]) * R * .4; e = o + d * L; w = np.cross(d, (0, 1, .1)); w = w / np.linalg.norm(w) * L * (.16 if plant == 0 else .05 if plant == 1 else .22) * S_; m = o + d * L * .55 + (0, .03, 0); g = ('#3f5a2c', '#4c6a34', '#2f4a28', '#6a7f44')[int(r.integers(4))]
        M.add([o, m - w, e, m + w], [[0, 1, 2, 3], [3, 2, 1, 0]], 'coat', g, ao=r.uniform(.6, 1.))
        if plant == 2 and i % 3 == 0 and hi: M.lathe([(.004, -.012), (.03, 0), (.022, .014), (.004, .02)], 6, 'coat', ('#6a78c8', '#a878c0', '#e0d8ec')[i // 3 % 3], e); [M.lathe([(.004, -.012), (.03, 0), (.020, .015)], 4, 'coat', ('#6a78c8', '#a878c0', '#e0d8ec')[i // 3 % 3], e + r.normal(0, .035, 3)) for _ in range(2)]
def bike(M, p, yaw, t='#3a5a8a'):  # town bicycle with a basket, along x, 1.8 long
    Q = Mesh('b'); k = 26 if hi else 9
    for x in (-.56, .56): Q.tube([(x + .33 * math.cos(a), .33 + .33 * math.sin(a), 0) for a in np.linspace(0, 6.283, k)], .017, 6 if hi else 3, 'rubber', '#ffffff', caps=False); Q.cyl((x, .33, -.05), (x, .33, .05), .025, 8, 'metal', '#b4b8b6'); hi and [Q.tube([(x, .33, 0), (x + .32 * math.cos(a), .33 + .32 * math.sin(a), 0)], .0022, 3, 'metal', '#c4c8c6') for a in np.arange(0, 6.28, .449)]; Q.tube([(x + .37 * math.cos(a), .33 + .37 * math.sin(a), 0) for a in np.linspace(.3 if x > 0 else .2, 2.6 if x > 0 else 3., 8)], .022, 5, 'metal', '#aeb2b0')
    T = lambda *P, R=.016, c=t: Q.tube(P, R, 7 if hi else 4, 'gloss', c); T((.56, .33, 0), (.46, .62, 0), (.40, .92, 0)); T((.44, .68, 0), (.10, .46, 0), (-.06, .30, 0), R=.021); T((-.06, .30, 0), (-.18, .78, 0)); T((-.06, .30, 0), (-.56, .33, 0), R=.010); T((-.17, .72, 0), (-.56, .33, 0), R=.010); Q.tube([(.24, 1.03, -.26), (.38, 1.0, -.14), (.41, .97, 0), (.38, 1.0, .14), (.24, 1.03, .26)], .012, 7, 'metal', '#c4c8c6'); [Q.cyl((.24, 1.03, s * .26), (.12, 1.03, s * .28), .017, 7, 'rubber', '#ffffff') for s in (-1, 1)]
    Q.b2((-.30, .80, -.085), (-.05, .86, .085), 'rubber', '#ffffff', .03); Q.cyl((-.06, .30, -.06), (-.06, .30, .06), .085, 14, 'metal', '#9a9e9c'); [Q.b2((-.09 + s * .05, .30 - s * .16 - .012, s * .10 - .04), (.0 + s * .05, .30 - s * .16 + .012, s * .10 + .04), 'rubber', '#ffffff', 0) for s in (-1, 1)]; Q.b2((-.80, .70, -.07), (-.36, .715, .07), 'metal', '#aeb2b0', .003); Q.tube([(-.42, .33, .06), (-.40, .02, .13)], .010, 5, 'metal', '#aeb2b0')
    for y in ((.72, .80, .88, .96) if hi else (.80, .96)): Q.tube([(.45, y, -.15), (.70, y, -.17), (.70, y, .17), (.45, y, .15), (.45, y, -.15)], .004, 4, 'metal', '#c4c8c6', caps=False)
    hi and [Q.cyl((x, .72, z), (x, .96, z), .003, 4, 'metal', '#c4c8c6') for x in (.45, .57, .70) for z in (-.16, -.05, .05, .16)]; Q.cyl((.52, .66, 0), (.60, .66, 0), .035, 10, 'metal', '#d5d8d8'); turn(M, Q, p, (0, yaw, 0), 1.)
def lantern(M, p, card_, reg, R=.20, h=.52, flat=False):  # paper lantern, ribs and black rings
    x, y, z = p; prof = [(R * .62, 0), (R * .86, h * .10), (R, h * .35), (R, h * .65), (R * .86, h * .90), (R * .62, h)]; [M.lathe([(R * .64, q), (R * .64, q + .035)], 14 if hi else 6, 'coat', '#141210', (x, y, z)) for q in (-.035, h)]; k = L2[card_]; n = 20 if hi else 8; j = 2. * REG.index(reg); V, F, U = [], [], []
    for i in range(n + 1): a = i * 2 * np.pi / n; [V.append((x + q * math.cos(a), y + e, z + q * math.sin(a))) for q, e in prof]
    m = len(prof)
    for i in range(n):
        for l in range(m - 1): F.append([i * m + l, i * m + l + 1, (i + 1) * m + l + 1, (i + 1) * m + l]); u = [(1 - (((i + d) * 2 / n) % 1.0001)) for d in (0, 1)]; u[1] = 0. if u[1] > u[0] else u[1]; X = lambda q: k[0] + j + (k[2] - k[0]) * q; Y = lambda l: k[1] + (k[3] - k[1]) * prof[l][1] / h; U.append([(X(u[0]), Y(l)), (X(u[0]), Y(l + 1)), (X(u[1]), Y(l + 1)), (X(u[1]), Y(l))])
    M.add(np.array(V), F, 'lsign', '#ffffff', uv=U, ang=80, ao=1.)
def bays(a, b, w): n = max(1, round((b - a) / w)); e = np.linspace(a, b, n + 1); return list(zip(e[:-1], e[1:]))
def hangcloth(M, sd, pl, a, b, y0, y1, d, card_, n=3, tint='#ffffff'):  # curtain in a doorway: cards on a gently folded sheet, both sides
    k = L2[card_]; m = n * (8 if hi else 3); V, U, F = [], [], []; s = {'n': 1, 's': -1, 'w': -1, 'e': 1}[sd]
    for i in range(m + 1):
        t = i / m; u = a + (b - a) * (t if s > 0 else 1 - t)
        for q, y in enumerate((y1, (y0 + y1) / 2, y0)): V.append(wp(sd, pl, u, y + .012 * q * math.sin(t * 9), d + .022 * q * math.sin(t * np.pi * 2 * n * 1.25))); U.append((k[0] + (k[2] - k[0]) * t, k[3] - (k[3] - k[1]) * q / 2))
    for i in range(m):
        for q in range(2): f = [i * 3 + q, i * 3 + q + 1, (i + 1) * 3 + q + 1, (i + 1) * 3 + q]; F += [f, f[::-1]]
    M.add(np.array(V), F, 'lcards', tint, uv=[[U[v] for v in f] for f in F], ang=70); M.tube([wp(sd, pl, a - .1, y1, d), wp(sd, pl, b + .1, y1, d)], .014, 7, 'wood', '#8a6a48')
def gauge(M, p, rot, R=.07): M.lathe([(R, 0), (R, .03), (R * .9, .035), (R * .88, .028), (.004, .028)], 18, 'metal', '#b8944a', p, rot); M.lathe([(R * .86, .029), (.004, .030)], 16, 'coat', '#e8e4d8', p, rot, capb=False)
def porch(M, F, x, out=True, reg='one'):  # her porch: cell x +-1.65, z 141.5..144.5, 2.5 high; doors are models
    a, b, z0, z1, H = x - 1.5, x + 1.5, 141.5, 144.42, 2.5
    wall(M, 'w', a, z0, z1, H, [], 'plas', '#b09a72', 0, .1, 1.); wall(M, 'e', b, z0, z1, H, [], 'plas', '#b09a72', 0, .1, 1.); wall(M, 's', z1, a, b, H, [(x - .8, x + .8, 0, 2.0)], 'plas', '#a89068', 0, .1, 1.); wall(M, 'n', z0 + .04, a, b, H, [(x - .8, x + .8, .45, 2.45)], 'plas', '#a89068', 0, .1, 1.); plane(M, (a, H - .02, z0), (b - a, 0, 0), (0, 0, z1 - z0), 'ced', '#7a5a3c', 1.); fl(F, a, b, 142.6, z1 + .2, .002, 'fplaza', '#8a867a', .7); fl(F, a, b, z0 - .1, 142.62, .45, 'fced', '#8a6040', .8); M.b2((a, .10, 142.58), (b, .30, 142.60), 'ced', '#5a3e28', 0); M.b2((a, .30, 142.56), (b, .448, 142.68), 'wood', '#6d4a30', .012); M.b2((x - .5, 0, 142.70), (x + .5, .17, 142.98), 'wood', '#7a5638', .01)
    for sd, pl, u0, u1 in (('w', a, z0, z1), ('e', b, z0, z1)): onwall(M, sd, pl, u0, u1, 0, .55, 0, .018, 'ced', '#6a4c32', 0); onwall(M, sd, pl, u0, u1, .55, .60, 0, .03, 'wood', '#5a3e28', .004); onwall(M, sd, pl, u0, u1, 2.06, 2.13, 0, .025, 'wood', '#5a3e28', .004); [onwall(M, sd, pl, u - .05, u + .05, 0, H, 0, .03, 'wood', '#5a3e28', .004) for u in (u0 + .05, (u0 + u1) / 2, u1 - .05)]
    for sd, pl, e in (('s', z1, 0), ('n', z0 + .04, .45)): [onwall(M, sd, pl, p, q, y0, y1, -.1, .035, 'wood', '#5a3e28', .004) for p, q, y0, y1 in ((x - .88, x - .8, e, 2.08 + e), (x + .8, x + .88, e, 2.08 + e), (x - .88, x + .88, 2.0 + e, 2.08 + e * .9))]
    [M.b2((a, H - .09, z), (b, H - .02, z + .05), 'wood', '#5a3e28', 0) for z in np.arange(z0 + .4, z1, .5)]
    Q = Mesh('q'); Q.b2((-.45, 0, -.17), (.45, .78, .17), 'wood', '#7a5638', .006); [Q.b2((s * .23 - .20, .06, .17), (s * .23 + .20, .73, .182), 'ced', '#8a6444', 0) for s in (-1, 1)]; pot(Q, .22, 0, .78, .07, .11, 1, '#3a5a6a'); Q.b2((-.32, .78, -.08), (-.08, .80, .08), 'coat', '#c8b89a', .003); M.merge(Q, (a + .19, 0, 143.32), P2)  # shoe cupboard
    M.lathe([(.11, 0), (.13, .02), (.12, .45), (.13, .46), (.115, .46), (.10, .03), (.004, .03)], 16, 'plas', '#4a6272', (b - .22, 0, 144.1)); [M.tube([(b - .22 + .05 * k, .04, 144.1), (b - .25 + .07 * k, .75, 144.12 + .03 * k), (b - .25 + .07 * k, .84, 144.12), (b - .21 + .07 * k, .87, 144.12), (b - .18 + .07 * k, .82, 144.12)], .014 if k else .02, 7, 'fabric', ('#28405e', '#6a2a2c', '#22262a')[k + 1]) for k in (-1, 0, 1)]
    for k, (dx, t) in enumerate(((-.42, '#2a2422'), (.35, '#7a4a34'))): [M.b2((x + dx + s * .06 - .045, .004, 143.12), (x + dx + s * .06 + .045, .03, 143.36), 'coat', t, .01) or [M.b2((x + dx + s * .06 - .045, .03, 143.12), (x + dx + s * .06 + .045, .075, 143.21), 'coat', t, .02)] for s in (-1, 1)]
    M.cyl((x, 2.48, 143.2), (x, 2.32, 143.2), .004, 4, 'dark', '#15130f'); M.lathe([(.16, 0), (.165, .02), (.09, .10), (.03, .13)], 18, 'gloss', '#d8dcd4', (x, 2.2, 143.2), capb=False); lit(M, reg, lambda q: q.lathe([(.004, -.05), (.03, -.04), (.035, 0), (.02, .03)], 10, 'coat', '#ffffff', (x, 2.21, 143.2)), '#ffd09a', .6); card(M, 'e', b, 143.0, 1.52, .32, 'scroll', d=.02); drips(M, 'e', b, z0, z1, 2.4, 1., 1, 5)
    if not out: return
    wall(M, 'n', 144.62, x - 2., x + 2., 2.6, [(x - .8, x + .8, 0, 2.0)], 'ced', '#6a5038', 0, .1, 1.); [onwall(M, 'n', 144.62, u - .03, u + .03, 0, 2.6, 0, .03, 'wood', '#4a3626', 0) for u in (x - 1.97, x - 1.3, x + 1.3, x + 1.97)]; [onwall(M, 'n', 144.62, p, q, y0, y1, -.1, .05, 'wood', '#4a3626', .005) for p, q, y0, y1 in ((x - .9, x - .8, 0, 2.1), (x + .8, x + .9, 0, 2.1), (x - .95, x + .95, 2.0, 2.1))]
    M.b2((x - 1., 0, 144.6), (x + 1., .10, 145.0), 'wall', '#9a968c', .015); onwall(M, 'n', 144.62, x + 1.04, x + 1.16, 1.42, 1.72, 0, .022, 'wood', '#a87c4c', .006); card(M, 'n', 144.62, x + 1.10, 1.57, .11, 'sakurai', d=.025); onwall(M, 'n', 144.62, x + 1.38, x + 1.68, 1.0, 1.28, 0, .12, 'gloss', '#7a2a22', .015); onwall(M, 'n', 144.62, x + 1.42, x + 1.64, 1.20, 1.225, .12, .125, 'dark', '#120e0c', 0); onwall(M, 'n', 144.62, x + 1.05, x + 1.13, 1.22, 1.32, 0, .03, 'coat', '#d8d4c4', .006)
    Q = Mesh('l'); Q.b2((-.11, -.16, -.11), (.11, -.14, .11), 'wood', '#3a2a1e', 0); Q.b2((-.13, .14, -.13), (.13, .17, .13), 'wood', '#3a2a1e', 0); [Q.b2((sx * .10 - .012, -.15, sz * .10 - .012), (sx * .10 + .012, .15, sz * .10 + .012), 'wood', '#3a2a1e', 0) for sx in (-1, 1) for sz in (-1, 1)]; lum(Q, (lambda q: (q.b2((-.09, -.13, -.09), (.09, .13, .09), 'coat', '#ffffff', 0), q)[1])(Mesh('i')), reg, '#ffcf96', .30); M.merge(Q, (x, 2.30, 145.02)); M.b2((x - .02, 2.47, 144.6), (x + .02, 2.50, 145.05), 'wood', '#3a2a1e', 0)
