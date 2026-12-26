# The workshop at the north end: brick front with one wide arch, inside a brick vault on two arches; a bench, vices, limbs of machines being mended. Run as said in wh_kit.py
from wh_plan import *
S = []; x0, x1, z0, z1, H = ARCH['x0'], ARCH['x1'], ARCH['z0'], ARCH['z1'], 4.6; zm = (z0 + z1) / 2
def begin(n): M = Mesh(n); S.append(M); return M
BR, DB = '#ffffff', '#c89a84'; SPR, RAD = 2.0, 5.55  # springing of the vault, half its width
def arc(z, r=RAD, rise=2.5): t = np.clip((z - zm) / r, -1, 1); return SPR + rise * np.sqrt(np.maximum(0, 1 - t * t))
# ------- the front on the street
F = begin('front'); Q = Mesh('q'); W, h = 12., 6.8; c = 6.
wall(Q, 'n', 0, 0, W, h, [(c - 2, c + 2, 0, 3.4)], 'brickb', '#f0d8cc', 0, .22, 2.2)
def archring(M, cx, y, r, w, d0, d1, n, mat, t, a0=0., a1=np.pi, ry=None):
    ry = ry or r; A = np.linspace(a0, a1, n + 1); k = .94 if hi else 1.
    for a, b in zip(A[:-1], A[1:]): m = (a + b) / 2; a_, b_ = m + (a - m) * k, m + (b - m) * k; P = [(cx + (r + q) * np.cos(u), y + (ry + q) * np.sin(u)) for u, q in ((a_, 0), (a_, w), (b_, w), (b_, 0))]; V = [(p[0], p[1], d) for d in (d1, d0) for p in P]; M.add(np.array(V), [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], mat, t, ang=20)
archring(Q, c, 1.9, 5.05, .34, -.02, .10, 45 if hi else 14, 'brickb', '#d8a890', ry=2.75); archring(Q, c, 1.9, 5.45, .10, -.02, .15, 30 if hi else 12, 'stone', '#c8bfae', ry=3.12)
on = lambda a, b, y0, y1, d0, d1, mat='stone', t='#c8bfae', bev=.012: Q.b2((a, y0, d0), (b, y1, d1), mat, t, bev)
for a in (.25, 11.05): on(a, a + .7, 0, 1.9, -.02, .13, 'brickb', '#e8c8b8', .01); on(a - .06, a + .76, 1.80, 1.96, -.02, .19)
on(c - 2.25, c + 2.25, 3.4, 3.72, -.24, .10, 'metal', '#3c4644', .01); hi and [Q.lathe([(.03, 0), (.028, .012), (.001, .018)], 7, 'metal', '#4c5654', (c + x, 3.56, .10), (P2, 0, 0)) for x in np.linspace(-2.1, 2.1, 12)]
[on(u, v, 0, 3.4, -.24, .02, 'stone', '#b8b0a0') for u, v in ((c - 2.02, c - 1.98), (c + 1.98, c + 2.02))]
on(0, W, h - .5, h - .38, -.02, .08); on(0, W, h - .08, h + .06, -.3, .16)
for s in (-1, 1):  # sliding doors pushed aside on their rail
    a = c + s * 3.02; [on(a - .98 + .28 * i, a - .98 + .28 * i + .27, .06, 3.34, .12, .16, 'wood', ('#5a7a72', '#54726a')[i % 2], .006) for i in range(7)]; [on(a - .98, a + .98, y, y + .16, .16, .19, 'wood', '#4c6a62', .006) for y in (.35, 1.7, 3.0)]; [Q.strut((a + (x - .5) * 1.8, 1.0 + y * 1.35 - .5, .175), (a + (.5 - x) * 1.8, 2.36 + y * 1.35 - .5, .175), .14, .025, 'wood', '#4c6a62') for x, y in ((0, 0), (1, 1))] if hi else None; [Q.cyl((a + q * .7, 3.44, .14), (a + q * .7, 3.44, .18), .07, 12, 'metal', '#2a2e2e') for q in (-1, 1)]
Q.strut((c - 4.2, 3.50, .14), (c + 4.2, 3.50, .14), .03, .06, 'metal', '#2a2e2e'); on(c - 2, c + 2, -.01, .015, -.3, .02, 'metal', '#6a6c68', 0)
Q.bake(18 if hi else 8, 1.4, 0, .36); F.merge(Q, (x1, 0, z1), P2)
for z, a in ((z1, 1), (z0, -1)): sheet(F, *(((x0, 0, z), (14, 0, 0), (0, h, 0)) if a > 0 else ((x1, 0, z), (-14, 0, 0), (0, h, 0))), 'brickb', '#d8c0b4', 4)
sheet(F, (x0, h - .3, z1), (14, 0, 0), (0, 0, z0 - z1), 'tar', '#5a5854', 5)
# ------- inside: the vault runs from the street to the back wall, one arch of brick in the middle, one at the door
M = begin('works'); X = np.linspace(x0, x1, 15 if hi else 4); Z = np.array([zm + RAD * np.sin(t) for t in np.linspace(-P2, P2, 27 if hi else 15)])
s_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Z), np.diff(arc(Z))))]); V = [(x, arc(z) - .06 * (j in (0, len(Z) - 1)), z) for x in X for j, z in enumerate(Z)]; n = len(Z); M.add(np.array(V), [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(len(X) - 1) for j in range(n - 1)], 'brickb', '#ffffff', uv=[[(X[a] / TILE['brickb'], s_[b] / TILE['brickb']) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))] for i in range(len(X) - 1) for j in range(n - 1)], ang=60)
for sd, pl, zz in (('s', z1, 1), ('n', z0, -1)):
    wall(M, sd, pl, x0, x1, SPR, [], 'plas', '#d4ccba', 0, .1, 1.2 if hi else 4); e = zm + zz * (RAD - .035); M.b2((x0, SPR - .16, min(e, pl)), (x1, SPR, max(e, pl)), 'stone', '#b8b0a0', .012); onwall(M, sd, pl, x0, x1, 0, .9, 0, .01, 'plas', '#7c8a80', 0); onwall(M, sd, pl, x0, x1, .9, .93, 0, .012, 'plas', '#4c5a52', 0)
wall(M, 'w', x0, z0, z1, H, [], 'brickb', '#e0c4b6', 0, .1, 1.2 if hi else 4)
wall(M, 'e', x1 - .02, z0, z1, H, [(-112, -108, 0, 3.4)], 'brickb', '#e0c4b6', 0, .22, 1.2 if hi else 4)
for xr in (190.9, 197.0):
    A = np.linspace(0, np.pi, (31 if hi else 15)); 
    for a, b in zip(A[:-1], A[1:]):
        P = [(zm + (RAD - q) * np.cos(u), SPR + (2.5 - q) * np.sin(u)) for u, q in ((a, 0), (a, .30), (b, .30), (b, 0))]; V = [(x, y, z) for x in (xr, xr + .55) for z, y in P]; M.add(np.array(V), [[3, 2, 1, 0], [4, 5, 6, 7], [1, 5, 4, 0], [2, 6, 5, 1], [3, 7, 6, 2], [0, 4, 7, 3]], 'brickb', ('#d8ac98', '#cfa28e')[int(round(a * 9)) % 2], ang=20)
    for zz in (-1, 1): e = zm + zz * RAD; a, b = sorted((e - zz * .30, zm + zz * 6)); M.b2((xr, 0, a), (xr + .55, SPR - .14, b), 'brickb', '#d8b8a8', .012); M.b2((xr - .06, SPR - .16, a - .06 * (zz > 0)), (xr + .61, SPR, b + .06 * (zz < 0)), 'stone', '#c0b8a8', .012); M.b2((xr - .05, 0, a - .05 * (zz > 0)), (xr + .60, .28, b + .05 * (zz < 0)), 'stone', '#a8a090', .015)
FL = begin('works_floor'); fl(FL, x0, x1, z0, z1, 0, 'fconc', '#b8b2a4', 1.2); [FL.quad((x, .006, z), w, w, 'cards', CD[k], (-P2, a, 0)) for x, z, w, k, a in ((190, -108.3, 2.2, 'oil', 0), (187.2, -111, 1.6, 'stain0', 1), (194, -110.6, 2.6, 'stain1', 2), (195.6, -113.2, 1.3, 'oil', 3), (187, -106.8, 1.4, 'oil', 4), (192, -114, 1.8, 'stain0', 5))]
# lamps: enamel shades on chains
for x, z in ((193.4, -109), (188., -109)): M.cyl((x, 4.12, z), (x, arc(z) - .01, z), .008, 5, 'dark', '#1c1e20'); M.lathe([(.27, -.10), (.22, -.03), (.09, .05), (.05, .12), (.03, .14)], 24, 'metal', '#2f5a4a', (x, 4.0, z), capb=False, capt=False); M.lathe([(.262, -.098), (.21, -.036), (.08, .04)], 24, 'paint', '#efeade', (x, 4.0, z), capb=False, capt=False); lit(M, 'arch', lambda q: q.lathe([(.001, -.10), (.045, -.075), (.055, -.03), (.03, .03)], 12, 'coat', '#ffffff', (x, 4.0, z)), '#ffe2b4', .9)
# ------- the bench: 189.4, -107, 4.4 long
bx_, bz, T = 189.4, -107., .86; Q = Mesh('b'); [Q.b2((-2.2, T - .07, -.5 + .25 * i), (2.2, T, -.5 + .25 * i + .245), 'wood', ('#9a7a54', '#8c6c48', '#a4845c', '#947450')[i], .008) for i in range(4)]; [Q.b2((s * 1.95 - .05, 0, q * .42 - .05), (s * 1.95 + .05, T - .07, q * .42 + .05), 'wood', '#7a5c3e', .008) for s in (-1, 1) for q in (-1, 1)]; [Q.b2((-2., T - .20, q * .44 - .025), (2., T - .07, q * .44 + .025), 'wood', '#7a5c3e', .006) for q in (-1, 1)]; Q.b2((-2.05, .20, -.42), (2.05, .24, .42), 'wood', '#8a6a48', .006)
for x in (-1.9, 1.55): scan2(Q, 'bench_vice_01', (x + .15, T, .30), (0, 0, 0), 1., 1600)
part(Q, (-.95, T + .10, .02), (0, .10, P2 * .96), LEG('R'), 0); part(Q, (.95, T + .07, -.22), (0, .25, P2 * .96), ARM('L'), 0); part(Q, (.62, T + .13, .22), (0, .7, 0), ['head'], 0)
for n, x, z, a, s in (('combination_wrench', -.2, .34, .4, 1), ('tongue_groove_pliers', .15, .38, 1.9, 1), ('measuring_tape_01', 1.2, .36, .3, 1), ('can_rusted', 1.95, -.34, 0, 1), ('circuit_board', -.05, -.36, .2, 1), ('lightbulb_01', .3, -.40, 1, 1)): scan2(Q, n, (x, T, z), (0, a, 0), s, 420)
scan1(Q, 'vintage_oil_lamp', (-2.0, T, -.35), (0, 0, 0), 1.1, 600); [Q.box((x, T + .006, z), (.05, .012, .10), 'metal', '#a8acae', .003, rot=(0, a, 0)) for x, z, a in ((-.4, .40, .2), (-.33, .42, .5), (.55, .42, 1.2))]; scan1(Q, 'wooden_crate_02', (-1.1, .24, 0), (0, .1, 0), .72, 400); scan1(Q, 'wooden_bucket_02', (.2, .24, 0), (0, 0, 0), .9, 300); [part(Q, (.9 + .28 * k, .33, -.05), (0, .2 * k, P2 * .95), b, 1) for k, b in enumerate((['footL'], ['handR'], ['farmL']))]
M.merge(Q, (bx_, 0, bz), 0)
# ------- along the walls: shelves of tins, limbs on pegs, chains, a stove with its pipe, a machine sitting while it waits
def shelves(sd, pl, a, b, ys, d=.30): [onwall(M, sd, pl, a, b, y - .03, y, 0, d, 'wood', '#8a6c4a', .004) for y in ys]; [onwall(M, sd, pl, u - .02, u + .02, ys[0] - .3, ys[-1] + .35, 0, .04, 'wood', '#6e5438', 0) for u in np.linspace(a + .05, b - .05, 3)]; [M.strut(wp(sd, pl, u, y - .22, .02), wp(sd, pl, u, y - .04, d - .04), .03, .03, 'wood', '#6e5438') for y in ys for u in (a + .05, b - .05)]
shelves('s', z1, 185.0, 190.4, (1.15, 1.55, 1.95 - .07)); r = rg(8); TT = ('#7a3a2a', '#c8a038', '#3a5a6a', '#8a8e88', '#4c6a44', '#b8b0a0', '#a84c34')
for y in (1.15, 1.55, 1.88):
    x = 185.12
    while x < 190.2:
        k = r.random(); w = r.uniform(.07, .13)
        if k < .62: M.lathe([(w * .5, 0), (w * .52, .006), (w * .52, w * 1.15), (w * .48, w * 1.18), (.001, w * 1.17)], 12, 'metal', TT[int(r.integers(7))], (x + w / 2, y, z1 - .13 - r.uniform(0, .06)))
        elif k < .78: jar(M, x + w / 2, y, z1 - .15, TT[int(r.integers(7))], w * .4, .13)
        else: w = r.uniform(.2, .3); M.b2((x, y, z1 - .26), (x + w, y + r.uniform(.10, .18), z1 - .04), 'wood', ('#a08058', '#7a5f42')[int(r.integers(2))], .005)
        x += w + r.uniform(.015, .10) * (1 if hi else 4)
onwall(M, 'n', z0, 185.4, 190.4, .95, 1.9, .012, .03, 'wood', '#9c8058', .004)  # board with tools, each before its painted shape
for i, (n, a) in enumerate((('combination_wrench', 0), ('tongue_groove_pliers', 0), ('combination_wrench', 0), ('tongue_groove_pliers', 0), ('combination_wrench', 0))): scan2(M, n, (185.8 + .36 * i, 1.35, z0 + .05), (P2, 0, 0), 1.15, 260)
[(M.strut((187.8 + .3 * i, 1.75, z0 + .06), (187.8 + .3 * i, 1.25, z0 + .06), .03, .03, 'wood', '#a87c4c'), M.b2((187.72 + .3 * i, 1.72, z0 + .035), (187.88 + .3 * i, 1.79, z0 + .085), 'metal', '#5a6064', .004)) for i in range(4)]
[M.tube([(189.3 + .35 * i + .12 * np.cos(a), 1.5 + .16 * np.sin(a), z0 + .06 + .003 * a) for a in np.linspace(0, 19, 40 if hi else 9)], .010, 5, 'dark', ('#1c1e20', '#8a3a2a', '#2c4a5a')[i]) for i in range(3)]
for i, b in enumerate((ARM('L'), LEG('L'), ARM('R'), LEG('R'), ['farmL', 'handL'])): z = -114.8 + .95 * i; M.lathe([(.02, 0), (.02, .16), (.035, .17), (.001, .18)], 8, 'metal', '#8a9090', (x0, 2.72, z), (0, 0, -P2)); part(M, (x0 + .16, 2.62, z), (0, P2, 0), b, 0)
# the back corner: a stove, wood for it, a stool; wool of one colour on a nail above it
sx, sz = 185.0, -105.2; scan1(M, 'barrel_stove', (sx, 0, sz), (0, P2, 0), 1., 1800); M.tube([(sx - .1, 1.0, sz), (sx - .1, 3.0, sz), (sx - .35, 3.3, sz), (x0 - .1, 3.35, sz)], .075, 14, 'metal', '#3a3a38'); [M.lathe([(.082, 0), (.084, .02), (.082, .04)], 14, 'metal', '#4a4a48', (sx - .1, y, sz)) for y in (1.35, 2.1, 2.85)]; [M.cyl((184.12, .06 + .11 * j, -106.35 - .115 * i - .057 * (j % 2)), (184.50, .06 + .11 * j, -106.35 - .115 * i - .057 * (j % 2)), .055, 7 if hi else 5, 'wood', ('#c8a878', '#a88860', '#8a6c4a')[(i + j) % 3]) for j in range(5) for i in range(7 if hi else 4)]
scan2(M, 'wooden_stool_01', (186.2, 0, -104.9), (0, .5, 0), 1., 500); nz, ny = -106.75, 1.62; O_ = '#e0641c'; M.cyl((x0, ny + .10, nz), (x0 + .09, ny + .115, nz), .0045, 6, 'metal', '#8a9090'); r = rg(2)
for i in range(16 if hi else 5): w, l, d = r.uniform(.035, .07), r.uniform(.15, .20), r.uniform(.015, .055); M.tube([(x0 + d + .008 * np.sin(t * 3 + i), ny + .10 - l + l * np.cos(t), nz + w * np.sin(t) + r.normal(0, .002)) for t in np.linspace(0, 6.283, 19 if hi else 9)], .0055 if hi else .010, 4, 'wool', (O_, '#ea7428', '#cc5614')[i % 3])
M.tube([(x0 + .04, ny - .20, nz + .03), (x0 + .05, ny - .34, nz + .05), (x0 + .04, ny - .44, nz + .02), (x0 + .05, ny - .55, nz + .045)], .0055, 4, 'wool', O_)
Sit = {'thighL': (P2 * .95, 0, .05), 'thighR': (P2 * .95, 0, -.05), 'shinL': (-P2 * .95, 0, 0), 'shinR': (-P2 * .9, 0, 0), 'uarmL': (.35, 0, .1), 'farmL': (.9, 0, 0), 'spine': (-.05, 0, 0), 'head': (.25, .2, 0)}
from ev_nkit import mat4_, BODY
hips = EV.rig('sentinel', 0)[2]['hips'][1]; robot(M, mat4_((185.9, .52 - hips, -114.9), (0, np.pi + .5, 0)), [b for b in BODY if b not in ('uarmR', 'farmR', 'handR', 'padR', 'plate')], Sit, 0); M.b2((185.4, 0, -115.4), (186.4, .42, -114.6), 'wood', '#8a6a48', .012); scan1(M, 'wooden_crate_02', (188.2, 0, -115.3), (0, .1, 0), 1., 500); [part(M, (188.0 + .2 * k, .52, -115.3), (.3 * k, k, P2 * .9), b, 1) for k, b in enumerate((['padL'], ['handL'], ['footR'], ['bib']))]
scan1(M, 'hand_truck', (196.2, 0, -115.4), (0, 0, 0), 1., 700); scan1(M, 'barrel_03', (195.2, 0, -115.4), (0, 1, 0), .95, 600); scan1(M, 'Barrel_01', (194.5, 0, -115.45), (0, 2, 0), .9, 600); scan1(M, 'old_tyre', (193.4, 0, -104.6), (0, 0, 0), 1., 500); scan1(M, 'wooden_ladder', (192.4, 0, -115.7), (0, 0, 0), .9, 500); scan2(M, 'utility_box_01', (195.6, 1.1, z1 - .12), (0, np.pi, 0), 1., 500); scan1(M, 'wooden_broom', (196.3, 0, -104.25), (0, np.pi, 0), 1., 300)
coat(M, 's', z1, 194.2, 1.72, '#4a5a64', .95); coat(M, 's', z1, 194.8, 1.72, '#7a5a3a', .85)
M.strut((191.2, arc(-110.) - .33, -110.4), (191.2, 3.4, -110.4), .02, .02, 'metal', '#5a6064'); M.b2((191.05, 3.2, -110.52), (191.35, 3.45, -110.28), 'metal', '#a8742c', .02); [M.tube([(191.12 + .12 * s, 3.2, -110.4), (191.12 + .12 * s, 2.3 - .2 * s, -110.4)], .010, 4, 'metal', '#5a6064') for s in (0, 1)]; M.tube([(191.12, 2.32, -110.4), (191.12, 2.24, -110.4), (191.17, 2.18, -110.4), (191.12, 2.13, -110.4), (191.06, 2.17, -110.4)], .014, 7, 'metal', '#8a9090')
# ------- mornings
M = begin('d3_works'); Q = Mesh('t'); Q.b2((-1., .74, -.36), (1., .78, .36), 'wood', '#dcc094', .005); [Q.strut((s * .8, .74, q * .1), (s * .8, 0, q * .32), .05, .06, 'wood', '#b8966a') for s in (-1, 1) for q in (-1, 1)]; part(Q, (-.6, .86, 0), (0, .05, P2 * .96), LEG('L'), 0); M.merge(Q, (195.0, 0, -105.0), 0); [M.quad((192.0 + .5 * k, 1.5, z1 - .008), .36, .44, 'cards', CD[('pic2', 'pic1')[k]], (0, np.pi, .05), '#ffffff') for k in (0, 1)]; [M.lathe([(.085, 0), (.09, .01), (.09, .17), (.08, .175)], 12, 'metal', c, (192.2 + .22 * i, 0, z0 + .25), capt=False) for i, c in enumerate(('#2f6a78', '#c84c34', '#e0b040'))] if 0 else None
M = begin('d0_works'); [M.lathe([(.022, 0), (.022, .06 + .02 * i), (.004, .10)], 9, 'paint', '#ece2c8', (bx_ - .5 + .5 * i, T, bz + .30)) for i in range(3)]
out13('works', S, bake=['works', 'd3_works', 'd0_works'], rays=16, dist=1.6, floor=.36)
