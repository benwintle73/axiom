# The door in the rock with what belongs to it, the outfall, the loose boulders; the small hall, the passage behind it, and the leaves that hang in this half of the map. World coordinates.
from ev_old_lib import *
S = []; H = 2.6
def begin(n): M = Mesh(n); S.append(M); return M
GREY, SIDE = '#7f8b8f', '#c9c6b4'
# ================================================================ the rock face with a doorway cut into it
M = begin('rockdoor'); st = .12 if not LO else .5; X0, X1 = -7.4, 7.4; us = sorted(set(np.round(np.concatenate([np.arange(X0, X1 + .01, st), [-1.03, 1.03, -1.16, 1.16]]), 3))); vs = sorted(set(np.round(np.concatenate([np.arange(-.3, 9.3, st), [3.42, 3.55]]), 3)))
def zf(x, y):  # how far out the rock stands
    a = fb(np.float64(x * .55 + 3), np.float64(y * .42 + 1), 3) - .5; b = np.abs(fb(np.float64(x * 1.3 + y * .5 + 9), np.float64(y * 1.1 - x * .35 + 4), 3) - .5); c = fb(np.float64(x * 4.3), np.float64(y * 4.1), 2) - .5; q = (y + x * .16 + a * 1.2) * 1.25 ; bed = np.floor(q); f = q - bed; blk = np.floor(x * .62 + h2(bed, 1.) * 5 + c * .15); k = h2(bed, blk) - .5; k2 = h2(bed + 1, np.floor(x * .62 + h2(bed + 1, 1.) * 5 + c * .15)) - .5; k = k * (1 - sm_(.80, .98, f)) + k2 * sm_(.80, .98, f)
    e = sm_(.0, 1.1, max(abs(x) - 1.1, y - 3.5, 0)); return 59.42 + e * (a * 1.5 + b * .9 + k * .95) + c * .12 + .10 * k * (1 - e) - .10 * max(0, y - 5.2) ** 1.25 + .22 * sm_(3.4, 4.3, y) * sm_(6.5, 4.5, y) * sm_(2.6, 1.2, abs(x))
def sm_(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
ruv = lambda u, v, p: ((abs(p[0]) + p[2] * .6) / 2.6, (p[1] + p[2] * .35) / 2.6)
grid(M, lambda x, y: (x + .10 * (fb(np.float64(y * 1.7), np.float64(x * 1.7), 2) - .5) * (abs(x) > 1.2), y, zf(x, y)), us, vs, 'cliff', '#c4c0b8', ruv, 62, lambda u, v: not (abs(u) < 1.03 and v < 3.42), tone=lambda u, v: 1 - .25 * sm_(1.5, 0, v) + .15 * (h2(np.floor(u * 3), np.floor(v * 3)) - .5))
ys = [q for q in vs if -.3 <= q <= 3.42] + [3.42]; ys = sorted(set(ys)); cut = lambda y, d: .018 * np.sin(y * 23 + d * 9) + .02 * (h2(np.floor(y * 6), np.floor(d * 8)) - .5)
for s in (-1, 1): ds = np.linspace(0, 1, 9 if not LO else 3); grid(M, lambda d, y: (s * (1.03 + cut(y, d) * (0 < d)), y, zf(s * 1.03, y) * (1 - d) + 57.98 * d), ds, ys, 'cliff', '#b4b0a8', lambda u, v, p: (p[2] / 2.6, p[1] / 2.6), 25, flip=s > 0, tone=lambda u, v: 1 - .3 * u)
xs = np.linspace(-1.05, 1.05, 13 if not LO else 4); grid(M, lambda x, d: (x, 3.42 + cut(x, d) + .05 * d, zf(x, 3.42) * (1 - d) + 58.80 * d), xs, np.linspace(0, 1, 6), 'cliff', '#a8a49c', lambda u, v, p: (p[0] / 2.6, p[2] / 2.6), 25, flip=True)
grid(M, lambda x, y: (x, y, 58.88 + cut(x * 1.3, y) * .8), xs, np.linspace(2.28, 3.5, 9 if not LO else 3), 'cliff', '#bcb8b0', lambda u, v, p: (p[0] / 2.6, p[1] / 2.6), 22); grid(M, lambda x, d: (x, 2.285, 58.89 - d * .85), xs, np.linspace(0, 1, 5), 'cliff', '#a8a49c', lambda u, v, p: (p[0] / 2.6, p[2] / 2.6), 25, flip=True)
# its two shoulders: rock over the steep part of the ground either side, down to where snow can lie again
def flank(s):
    us, zs = np.linspace(0, 1, 76 if not LO else 20), np.linspace(58.9, 67.6, 54 if not LO else 16); X = np.linspace(3.0, 10.4, 240); prof = []
    for z in np.arange(58.3, 68.3, .1): Y = np.maximum.accumulate(gy(s * X, 0 * X + z)); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]); prof.append((np.interp(us * L[-1], L, X), np.interp(us * L[-1], L, Y)))
    XX, YY = (np.array([p[q] for p in prof]) for q in (0, 1)); ker = np.ones(5) / 5; XX, YY = (np.apply_along_axis(lambda c: np.convolve(np.pad(c, 2, 'edge'), ker, 'valid'), 0, A) for A in (XX, YY)); zz = np.arange(58.3, 68.3, .1); zz = zz[:len(XX)]
    def P(u, z):  # along the slope itself, so that the steep part has as many points as the flat
        i = int(np.argmin(np.abs(us - u))); at = lambda A, k: float(np.interp(z, zz, A[:, np.clip(k, 0, len(us) - 1)])); x, y = at(XX, i), at(YY, i); dx, dy = at(XX, i + 2) - at(XX, i - 2), at(YY, i + 2) - at(YY, i - 2); l = np.hypot(dx, dy) + 1e-6; nx, ny = -dy / l, dx / l
        n = fb(np.float64(z * .55 + 7 * s), np.float64(y * .42 + 2), 3) - .5; m = np.abs(fb(np.float64(z * 1.2 + y * .5 + 3 * s), np.float64(y * 1.0 - z * .3), 3) - .5); c = fb(np.float64(z * 3.9), np.float64(y * 3.7), 2) - .5; q = (y + z * .14 + n * 1.3) * 1.15; b = np.floor(q); f = q - b
        K = lambda b_: h2(b_, np.floor(z * .55 + h2(b_, 2.) * 5 + c * .2)) - .5; t = sm_(.78, .98, f); k = K(b) * (1 - t) + K(b + 1) * t; w = sm_(.45, .85, dy / l) * sm_(0., .05, u) * sm_(67.4, 65.6, z); o = -.45 + w * (.80 + n * 1.1 + m * .8 + k * .75 + c * .12)
        return s * (x + nx * o), y + ny * o, z + .25 * w * (n + .2)
    grid(M, P, us, zs, 'cliff', '#c4c0b8', lambda u, v, p: (p[2] / 2.6, (p[1] + abs(p[0]) * .5) / 2.6), 62, flip=s > 0, tone=lambda u, v: 1 + .15 * (h2(np.floor(u * 9), np.floor(v * 3)) - .5))
for s in (-1, 1): flank(s)
# snow on every ledge of it, drifts in the corners, ice under the brow
cap(M, X0 + .3, X1 - .3, 56.6, 59.0, lambda x, z: 9.0 + .2 * np.sin(x), .5, .4, 3); V_ = rs(4)
cap(M, -1.3, 1.3, 58.7, 59.62, lambda x, z: 3.60 + .34 * (59.5 - z) + .10 * np.sin(x * 2.3 + 1) + .05 * np.sin(x * 6.1), .17, .12, 21); icicles(M, (-1.0, 3.47, 59.40), (1.0, 3.47, 59.42), 34, .42, 2); icicles(M, (-3.0, 4.4, 59.75), (-1.2, 3.75, 59.6), 22, .5, 7); icicles(M, (1.2, 3.75, 59.6), (2.8, 4.5, 59.8), 18, .45, 8)
for s in (-1, 1): bank(M, (s * 1.0, 59.40), (s * 3.6, 59.50), (0, 1), 1.0, .34, None, 11 + s, .12, .02)
# a slice of a small house let into it: sill, boards, casing, a post either side and a beam
M.b2((-1.04, -.06, 57.9), (1.04, .035, 59.02), 'stone', '#a9a59c', .012); [hboards(M, 's' if 0 else 'n', 58.12, a, b, .03, 2.30, .115, '#b4bcb4', mat='bead', seed=3 + int(b), lens=(9, 10)) for a, b in ((-1.04, -.62), (.62, 1.04))]; frame9(M, 'n', 58.12, -.56, .56, 2.12, '#e6e2d6', .10, .03, .03); jambs(M, 'x', 0, 58, .56, .125, 2.115, .0, '#e6e2d6')
for s in (-1, 1): bbox(M, (s * .95 - .07, .03, 58.15), (s * .95 + .07, 2.17, 58.29), '#a89880'); bbox(M, (s * .95 - .085, .03, 58.135), (s * .95 + .085, .13, 58.305), '#94846c'); beam(M, (s * .93, 1.84, 58.22), (s * .62, 2.17, 58.22), .07, .07, '#a89880')
bbox(M, (-1.03, 2.16, 58.135), (1.03, 2.31, 58.305), '#a89880'); 
# mat, scraper, two crates of nothing much, a shovel left against the post
Q = Mesh('m'); Q.b2((-.40, 0, -.25), (.40, .016, .25), 'cloth', '#3a2c20', .004); lay(Q, 0, .0175, 0, .80, .50, 'mat', mat='print'); r = rs(6); 
if not LO: V, F = [], []; [(V.extend([(x, .012, z), (x + .004, .012, z), (x + .002 + a, .026, z + b)]), F.append([len(V) - 3, len(V) - 2, len(V) - 1])) for x, z, a, b in zip(r.uniform(-.395, .39, 900), r.uniform(-.245, .245, 900), r.normal(0, .004, 900), r.normal(0, .004, 900))]; Q.add(V, F + [f[::-1] for f in F], 'cloth', '#8a6538', ao=.8)
M.merge(Q, (0, .035, 58.72), .03); M.b2((-.90, .035, 58.93), (-.60, .05, 58.99), 'steel', '#4a4c4e', .002); M.b2((-.89, .05, 58.955), (-.61, .12, 58.963), 'steel', '#6a6460', 0)
Q = Mesh('s'); Q.cyl((0, .28, 0), (0, 1.18, 0), .016, 9, 'wood', '#b08858'); Q.b2((-.055, 1.16, -.014), (.055, 1.20, .014), 'wood', '#a07848', .008); Q.add([(-.11, .32, .0), (.11, .32, .0), (.12, .02, .035), (-.12, .02, .035), (0, .30, .03), (0, .02, .055)], [[0, 4, 5, 3], [4, 1, 2, 5], [3, 5, 4, 0], [5, 2, 1, 4]], 'steel', '#6f7678', ang=60); turn(M, None, None, lambda t: t.merge(Q)) if 0 else M.merge(Q, (.72, .035, 58.98), .25)
# the lamp over it, and the bell: a brass plate with a button that somebody keeps bright
l = LT['door']; lampshade(M, dict(p=l['p'], t=l['t']), '#4a6a62', cable=False); M.tube(fillet([(0, 3.04, 58.88), (0, 3.10, 59.02), (0, 2.98, 59.06), (0, 2.90, 58.99)], .05, 6), .011, 8, 'dark', '#1c2224'); M.lathe([(.06, 0), (.055, .014), (.02, .022)], 16, 'dark', '#1c2224', (0, 3.04, 58.88), (P2, 0, 0)); bx_, by, bz = LAY['DOOR']['bell']; M.b2((bx_ - .032, by - .058, 58.898), (bx_ + .032, by + .058, 58.908), 'steel', BRASS, .004); M.lathe([(.022, 0), (.021, .006), (.014, .010)], 18, 'steel', '#b89448', (bx_, by, 58.907), (P2, 0, 0)); M.lathe([(.0125, 0), (.0125, .010), (.009, .014), (.001, .015)], 16, 'gloss', '#efe6cc', (bx_, by, 58.914), (P2, 0, 0)); [screw(M, (bx_, by + s * .046, 58.908), .005, 'n', '#8a7440') for s in (-1, 1)]
cable(M, [(bx_, by + .05, 58.90), (bx_ + .045, by + .30, 58.905), (bx_ + .05, 2.2, 58.905)], .004, '#2a2622'); M.bake(14, 1.2, None, .34)
# ================================================================ loose boulders, each to its box
M = begin('rocks9')
def boulder(b, i):  # three blocks of one stone that frost has split, standing in the snow, all inside the box
    r = rs(i + 70); c, s_ = np.cos(b['yaw']), np.sin(b['yaw']); t = ('#96928a', '#8a8782', '#a09a8e')[i % 3]; top, low = b['y'] + b['hy'], b['y'] - b['hy'] - .9
    for k, (u, v, fx, fz, ft) in enumerate(((-.16, .05, .84, .95, 1.), (.46, -.12, .56, .80, .78), (.10, .42, .62, .58, .56))):
        h = b['hy'] * 2 * ft; y1 = top - b['hy'] * 2 * (1 - ft); lx, lz = u * b['hx'], v * b['hz']; hy = (y1 - low) / 2; crock(M, b['x'] + c * lx + s_ * lz, low + hy, b['z'] - s_ * lx + c * lz, b['hx'] * fx, hy, b['hz'] * fz, b['yaw'] + r.normal(0, .12), i * 5 + k + 2, (4 if k == 0 else 3) if not LO else 2, mul(t, 1 - .06 * k), .42)
for i, b in enumerate(of('rock')): boulder(b, i); g = b['y'] - b['hy'] + .35; [crock(M, b['x'] + np.cos(a) * (b['hx'] + .25), float(gy(b['x'] + np.cos(a) * (b['hx'] + .25), b['z'] + np.sin(a) * (b['hz'] + .2))) + .05, b['z'] + np.sin(a) * (b['hz'] + .2), q, q * .7, q * .9, a, i * 3 + k, 2) for k, (a, q) in enumerate(((i * 1.3, .28), (i * 1.3 + 2.2, .19), (i * 2.1 + 4, .34)))]
M.bake(8, 1., None, .5)
# ================================================================ the outfall: poured concrete, a rusted grating, warm water that has never frozen
M = begin('outfall9'); CO = '#a8a294'; WET = '#6c675c'; zf_ = 62.4
def slab_(lo, hi, tint=CO, n=5, mat='conc', seed=0, wet=None):  # a poured block, its faces a little uneven, darker where it is wet
    lo, hi = np.array(lo, float), np.array(hi, float); m = (n if not LO else 2)
    for ax in range(3):
        for s in (0, 1):
            u, v = [(1, 2), (2, 0), (0, 1)][ax]; A_, B_ = np.linspace(lo[u], hi[u], max(2, int((hi[u] - lo[u]) / .35 * m / 5) + 2)), np.linspace(lo[v], hi[v], max(2, int((hi[v] - lo[v]) / .35 * m / 5) + 2))
            def f(a, b): p = np.zeros(3); p[ax] = (lo, hi)[s][ax]; p[u], p[v] = a, b; e = min(a - lo[u], hi[u] - a, b - lo[v], hi[v] - b); p[ax] += (1 if s else -1) * (.025 * (fb(np.float64(a * 3 + ax), np.float64(b * 3 + seed), 2) - .5) if e > .01 else -.012); return p
            grid(M, f, A_, B_, mat, tint, lambda a, b, p: ((p[0] + p[2]) / 3, p[1] / 3) if ax != 1 else (p[0] / 3, p[2] / 3), 40, flip=not s, tone=(lambda a, b: wet(*((lambda q: (q[0], q[1], q[2]))({ax: (lo, hi)[s][ax], u: a, v: b})))) if wet else None)
wet = lambda x, y, z: 1 - .55 * sm_(1.9, .2, y) + .18 * (fb(np.float64(x * 2 + z), np.float64(y * .7), 2) - .5)
slab_((55.6, 1.4, 60.0), (60.4, 4.6, zf_), wet=wet, seed=1); slab_((54.3, -.5, 60.0), (55.7, 4.0, zf_ + .02), wet=wet, seed=2); slab_((60.3, -.5, 60.0), (61.7, 4.0, zf_ + .02), wet=wet, seed=3); slab_((55.45, 4.55, 59.9), (60.55, 4.78, zf_ + .18), '#b0aa9c', seed=4); [slab_((a, 3.95, 59.9), (b, 4.14, zf_ + .16), '#b0aa9c', seed=5) for a, b in ((54.2, 55.62), (60.38, 61.8))]
slab_((55.6, -.4, 60.6), (60.4, .30, 63.35), '#5d594f', wet=lambda *p: .8, seed=6); M.b2((55.7, .29, 60.0), (60.3, .34, 63.38), 'dark', '#0e1210', 0) if 0 else None
M.add([(55.7, .2, 60.9), (60.3, .2, 60.9), (60.3, 1.42, 60.9), (55.7, 1.42, 60.9)], [[0, 1, 2, 3]], 'dark', '#050607', ao=.3); [grid(M, lambda d, y: (x, y, zf_ - d), np.linspace(0, 1.5, 4), np.linspace(.25, 1.4, 4), 'moss', '#56553f', flip=x < 58, tone=lambda u, v: 1 - .6 * u) for x in (55.7, 60.3)]; M.add([(55.7, 1.4, zf_), (60.3, 1.4, zf_), (60.3, 1.4, 60.9), (55.7, 1.4, 60.9)], [[3, 2, 1, 0]], 'moss', '#3f3e30', ao=.5)
for x in np.arange(55.86, 60.3, .155 if not LO else .31): M.cyl((x, .26, 62.05), (x, 1.42, 62.05), .015, 7, 'rust', '#c9a184') if not (57.55 < x < 58.0) else (x < 57.7 and M.tube([(x, 1.42, 62.05), (x + .02, 1.0, 62.10), (x + .16, .62, 62.34), (x + .22, .44, 62.62)], .015, 7, 'rust', '#b98a6c'))
[M.b2((55.7, y, 62.03), (60.3, y + .05, 62.075), 'rust', '#c9a184', .004) for y in (.42, .86, 1.28)]; [M.b2((x - .05, .25, 62.0), (x + .05, 1.4, 62.1), 'rust', '#a87e62', .006) for x in (55.75, 60.25)]; [M.lathe([(.022, 0), (.018, .014), (.005, .018)], 6, 'rust', '#a87e62', (x, y, 62.1), (P2, 0, 0)) for x in (55.75, 60.25) for y in (.5, .9, 1.25)]
[stick(M, 'n', zf_ + .012, x, y, w, h, n, d=.018) for x, y, w, h, n in ((56.4, 2.5, .9, 1.9, 'streak'), (57.7, 2.7, .8, 2.2, 'streak'), (59.3, 2.4, 1.0, 1.9, 'rust'), (60.0, 3.2, .7, 1.4, 'streak'), (58.4, 1.75, 2.2, .55, 'algae'), (56.5, 1.70, 1.6, .5, 'algae'), (59.6, 1.72, 1.5, .5, 'algae'), (57.9, 3.6, 1.0, 1.0, 'crack'), (55.0, 1.0, 1.35, 1.1, 'algae'), (61.0, 1.0, 1.35, 1.1, 'algae'), (55.0, 2.6, .8, 2.0, 'streak'), (61.1, 2.5, .8, 2.0, 'rust'))]
cap(M, 55.4, 60.6, 59.9, 62.35, lambda x, z: 4.78 + 0 * x, .34, .3, 5); [cap(M, a, b, 59.9, 62.3, lambda x, z: 4.14 + 0 * x, .28, .3, 6 + int(a)) for a, b in ((54.15, 55.5), (60.5, 61.85))]; icicles(M, (60.5, 4.0, 62.55), (61.8, 3.98, 62.55), 14, .5, 4); icicles(M, (54.2, 3.98, 62.55), (55.4, 4.0, 62.55), 14, .5, 5)
# stones the water has rounded, and ferns: the only green for a hundred miles
r = rs(12)
# they lie where the water left them: three heaps and a few strays, most of them half in the ground, one side of the pool nearly bare
heaps = [(2.75, 4.1, .55, 20), (.35, 4.4, .42, 15), (1.35, 4.9, .30, 7), (4.05, 3.6, .25, 5)]; at_ = [(r.normal(a, w), R + r.normal(0, .55), k) for a, R, w, n_ in heaps for k in range(n_ if not LO else n_ // 2)] + [(r.uniform(0, 6.283), r.uniform(3.4, 7.2), 9) for _ in range(9 if not LO else 4)]
for i, (a, R_, k) in enumerate(at_):
    x, z = 58 + np.cos(a) * R_ * 1.05, 66.4 + np.sin(a) * R_ * (1. + .1 * np.sin(a * 3))
    if z < 63.2 and abs(x - 58) < 2.6 or z < 62.8: continue
    q = r.uniform(.42, .80) if k == 0 else r.uniform(.24, .44) if k < 3 else .07 + .22 * r.random() ** 2; sq = r.uniform(.5, .85); crock(M, x, float(gy(x, z)) + q * sq * r.uniform(-.62, .25), z, q * r.uniform(.8, 1.35), q * sq, q * r.uniform(.7, 1.05), r.uniform(0, 6), 40 + i, 3 if q > .4 and not LO else 2 if q > .2 else 1, ('#4e4b45', '#5b574f', '#45463c', '#6a655b')[i % 4], .55)
# snow blown against the box, deepest in its corners
for k, (a, b, n_, w, h) in enumerate((((53.7, 62.42), (55.65, 62.42), (0, 1), 1.5, .85), ((62.3, 62.42), (60.35, 62.42), (0, 1), 1.7, 1.05))): bank(M, a, b, n_, w, h, None, 60 + k, .22, .02)
for i in range(30 if not LO else 13):
    s = -1 if i % 2 else 1; t = r.random(); x, z = 58 + s * r.uniform(2.5, 3.9), 62.7 + t * 5.2
    if i % 7 == 0: x, z = 58 + s * r.uniform(1.4, 3.4), 70.2 + r.uniform(0, .6)
    fern(M, x, float(gy(x, z)) - .02, z, r.uniform(.42, .82), 9, i, ('#5f8a3a', '#6f9440', '#4f7a38')[i % 3])
[fern(M, x, y, 62.42, .3, 6, 60 + i, '#5f8a3a') for i, (x, y) in enumerate(((56.1, 1.42), (57.2, 1.40), (59.5, 1.41), (60.1, 1.44), (55.75, 2.2), (60.32, 1.9)))]; M.bake(10, 1.2, None, .34)
# ================================================================ the small hall. Built round 0: x across, z -2.6..2.6, the way out at +z; set down twice
M = begin('hall9'); W, Z = 1.35, 2.48; SAGE, D_ = '#a9b49a', 1.02
for sd, pl, a, b, ho in (('w', -W, -Z, Z, []), ('e', W, -Z, Z, []), ('n', -Z, -W, W, [(-.56, .56, 0, 2.12)]), ('s', Z, -W, W, [(-.56, .56, 0, 2.12)])):
    hl = [(p, q, c, min(d, D_)) for p, q, c, d in ho]; wall(M, sd, pl, a, b, D_, hl, 'bead', SAGE, 0, .1, .6, reveal=False); wall(M, sd, pl, a, b, H, [(p, q, D_, d) for p, q, c, d in ho], 'wpap', '#d3d8d2', D_, .1, .6, reveal=False)
    for p, q in ([(a, b)] if not ho else [(a, -.66), (.66, b)]):
        onwall(M, sd, pl, p, q, 0, .17, 0, .018, 'coat', '#8f9a82', .004); onwall(M, sd, pl, p, q, .17, .19, 0, .012, 'coat', '#8f9a82', .004); onwall(M, sd, pl, p, q, D_ - .03, D_ + .035, 0, .02, 'coat', '#8f9a82', .006); onwall(M, sd, pl, p, q, D_ + .035, D_ + .052, 0, .042, 'coat', '#8f9a82', .005); skirt(M, sd, pl, p, q, .015, .30)
    onwall(M, sd, pl, a, b, H - .09, H, 0, .045, 'coat', TRIM, .010); onwall(M, sd, pl, a, b, H - .13, H - .09, 0, .02, 'coat', TRIM, .005)
    ho and frame9(M, sd, pl, -.56, .56, 2.12, '#8f9a82', .10, .024)
boards(M, -W, W, -Z - .12, Z + .12, 'z', .125, '#b58e66', seed=11, d=.10, wear=lambda x, z: 1.12 if abs(x) < .4 else .92, step=.7); sheet(M, (-W, H, -Z), (2 * W, 0, 0), (0, 0, 2 * Z), 'bead', '#dedacb', .7); [jambs(M, 'x', 0, s * 2.6, .56, .125, 2.115, 0, '#8f9a82') for s in (-1, 1)]
M.lathe([(.11, 0), (.10, .02), (.03, .03)][::-1] if 0 else [(.03, -.03), (.10, -.02), (.11, 0)], 20, 'steel', BRASS, (0, H, 0))
# the light: a pressed glass bowl, on for whoever is expected
n = 20 if not LO else 9; r_ = K.ATLAS['signs']['c_warm']; mm = ((r_[0] + r_[2]) / 2, (r_[1] + r_[3]) / 2); pr = [(.012, -.155), (.06, -.15), (.105, -.12), (.125, -.075), (.115, -.03)]; V = [(q * np.cos(a), H + h_, q * np.sin(a)) for q, h_ in pr for a in np.arange(n) * 6.2832 / n]; M.add(np.array(V), [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j][::-1] for i in range(4) for j in range(n)], 'opal', '#ffffff', uv=[[mm] * 4] * (4 * n), ang=80, ao=1.); M.lathe([(.001, -.17), (.010, -.165), (.008, -.15)], 10, 'steel', BRASS, (0, H, 0))
# a runner that has been walked on by one person at a time
grid(M, lambda u, v: (u * .40, .010 + .003 * np.sin(v * 9 + u * 2) + .004 * (abs(u) > .97), v), np.linspace(-1, 1, 7), np.linspace(-1.75, 1.75, 15), 'print', '#e6dcc8', lambda u, v, p: (lambda r: (r[0] + (r[2] - r[0]) * ((v + 1.75) / 3.5 * 2 % 1.0001), r[1] + (r[3] - r[1]) * (u + 1) / 2))(DK_['rug1']), flip=True) if 0 else [lay(M, 0, .012 + .0005 * k, s * .88, 1.72, .80, 'rug1', P2, 'print', '#d8ccb8') for k, s in enumerate((-1, 1))]; M.b2((-.405, .002, -1.745), (.405, .0105, 1.745), 'cloth', '#4a2a24', .003)
# the left wall: a rail of hooks with things on it, a bench with boots under it
onwall(M, 'w', -W, -1.45, .35, 1.58, 1.70, 0, .020, 'wood', '#c08e5c', .006); onwall(M, 'w', -W, -1.5, .40, 1.82, 1.845, 0, .20, 'wood', '#c08e5c', .006); [onwall(M, 'w', -W, a - .012, a + .012, 1.70, 1.82, 0, .14, 'wood', '#b08050', .004) for a in (-1.40, -.55, .30)]
for i, a in enumerate((-1.25, -.90, -.55, -.20, .15)): M.tube([wp('w', -W, a, 1.655, .02), wp('w', -W, a, 1.635, .060), wp('w', -W, a, 1.66, .085), wp('w', -W, a, 1.69, .085)], .0065, 7, 'steel', BRASS); M.tube([wp('w', -W, a, 1.62, .02), wp('w', -W, a, 1.595, .04), wp('w', -W, a, 1.61, .055)], .005, 6, 'steel', BRASS)
SP.coat(M, 'w', -W, -1.25, 1.655, '#525c64', .92, .20, True); SP.coat(M, 'w', -W, -.55, 1.655, '#6b4a3c', .86, .19, False); loft(M, [(np.array(wp('w', -W, .15, 1.60, .06)), .03, .03), (np.array(wp('w', -W, .15, 1.40, .06)), .035, .06), (np.array(wp('w', -W, .15, 1.05, .06)), .03, .075), (np.array(wp('w', -W, .15, .86, .06)), .035, .085)], 'cloth', '#9a8860', 12, caps=True)
M.lathe([(.145, 0), (.15, .008), (.10, .02), (.095, .09), (.06, .105), (.001, .108)], 18, 'cloth', '#6f6252', (-W + .12, 1.845, -1.0)); M.box((-W + .11, 1.89, -.20), (.18, .09, .30), 'cloth', '#7a3a32', .03); M.box((-W + .11, 1.955, -.22), (.16, .045, .24), 'cloth', '#c9b48a', .02)
M.b2((-W + .01, .42, -1.30), (-W + .30, .455, .0), 'wood', '#c08e5c', .008); [M.b2((-W + .02, 0, a - .018), (-W + .28, .42, a + .018), 'wood', '#b08050', .005) for a in (-1.24, -.06)]; M.b2((-W + .02, .14, -1.24), (-W + .27, .16, -.06), 'wood', '#b08050', .004); boots(M, -W + .16, -1.05, P2, 1., '#3a2c22', .16, .24); boots(M, -W + .16, -.76, P2, .92, '#5a4a30', .16, .22); boots(M, -W + .16, -.42, P2, .62, '#b83a2a', .16, .20); pillow(M, (-W + .155, .485, -.95), .27, .46, .07, '#8a9a6a', (0, 0, 0))
# the right wall: umbrella stand, a shelf for letters under a small glass, pictures, the switch, the box the bell rings in
x = W - .16; M.lathe([(.105, 0), (.11, .02), (.10, .03), (.105, .30), (.125, .46), (.13, .47), (.118, .465), (.10, .30)], 22, 'gloss', '#5f7f86', (x, 0, 1.78), capt=False); M.lathe([(.112, .16), (.1135, .20), (.1135, .24), (.112, .28)], 22, 'gloss', '#c9b27a', (x, 0, 1.78), capb=False, capt=False)
for i, (a, t, c) in enumerate(((.5, .12, '#26303a'), (2.5, .10, '#6a2a2a'), (4.4, .14, '#3a4a34'))): p = np.array((x + .03 * np.cos(a), .06, 1.78 + .03 * np.sin(a))); d = np.array((np.cos(a) * t, 1, np.sin(a) * t)); d /= np.linalg.norm(d); M.cyl(p, p + d * .62, .012, 9, 'cloth', c, r2=.026); M.cyl(p + d * .62, p + d * .70, .008, 8, 'steel', '#8a8f90'); q = p + d * .70; M.tube([q, q + d * .07, q + d * .115 + (.03 * np.cos(a + 1), 0, .03 * np.sin(a + 1)), q + d * .09 + (.065 * np.cos(a + 1), 0, .065 * np.sin(a + 1)), q + d * .05 + (.07 * np.cos(a + 1), 0, .07 * np.sin(a + 1))], .0095, 8, 'wood', ('#5a3820', '#9a6a3c', '#2a2420')[i])
M.b2((W - .24, .82, .55), (W, .85, 1.25), 'wood', '#c08e5c', .008); [M.strut((W - .02, .60, a), (W - .20, .82, a), .025, .025, 'wood', '#b08050', .003) for a in (.65, 1.15)]; M.b2((W - .235, .74, .58), (W - .22, .82, 1.22), 'wood', '#b08050', .003); M.lathe([(.05, 0), (.085, .012), (.09, .024), (.08, .016), (.001, .01)], 20, 'gloss', '#c9bfa6', (W - .13, .85, 1.08)); M.tube([(W - .13 + np.cos(a) * .012, .872, 1.08 + np.sin(a) * .014) for a in np.linspace(0, 6.28, 9)], .002, 5, 'steel', BRASS); M.cyl((W - .13, .872, 1.094), (W - .13, .866, 1.14), .002, 5, 'steel', BRASS); [M.box((W - .13 + i * .004, .853 + i * .004, .72 + i * .012), (.11, .003, .17), 'gloss', c, 0, rot=(0, .1 * i, 0)) for i, c in enumerate(('#e6dcc0', '#d6c8a4', '#eee8da'))]
onwall(M, 'e', W, .72, 1.10, 1.30, 1.82, 0, .022, 'wood', '#9a7448', .008); onwall(M, 'e', W, .755, 1.065, 1.335, 1.785, .015, .0225, 'mirr', '#c8d2d4', 0); pic(M, 'e', W, -.55, 1.62, .40, 'scape', '#6a4428'); pic(M, 'e', W, -1.15, 1.70, .24, 'photo1', '#8a6a3c'); pic(M, 'e', W, -1.15, 1.40, .24, 'photo2', '#8a6a3c'); pic(M, 'e', W, -.02, 1.66, .26, 'photo0', '#3a2a20'); onwall(M, 'e', W, -.60 - .5, -.60 + .5, .16, .72, .05, .06, 'coat', '#d6d0bc', 0) if 0 else None
[onwall(M, 'e', W, -1.32 + i * .085, -1.32 + i * .085 + .062, .14, .76, .035, .125, 'coat', '#d8d2be', .016) for i in range(13)]; onwall(M, 'e', W, -1.36, -.20, .20, .23, .07, .10, 'coat', '#d8d2be', .006); onwall(M, 'e', W, -1.36, -.20, .66, .69, .07, .10, 'coat', '#d8d2be', .006); M.cyl((W - .08, 0, -.17), (W - .08, .22, -.17), .011, 8, 'steel', '#b9b4a4'); M.lathe([(.022, 0), (.022, .05), (.012, .06)], 12, 'gloss', '#2a2420', (W - .08, .23, -.17))
onwall(M, 'e', W, 2.02, 2.10, 1.17, 1.29, 0, .010, 'steel', BRASS, .003); onwall(M, 'e', W, 2.054, 2.066, 1.225, 1.25, .010, .022, 'gloss', '#e6dcc0', .002); onwall(M, 'e', W, 1.86, 2.10, 2.12, 2.30, 0, .07, 'wood', '#a87848', .008); [M.lathe([(.012, 0), (.036, .010), (.04, .022), (.001, .034)], 16, 'steel', BRASS, wp('e', W, a, 2.07, .05), (0, 0, P2)) for a in (1.92, 2.04)]
outlet(M, 'e', W, .25, .30); sh(M, -W + .16, -.65, .5, 1.6, y=.006); sh(M, x, 1.78, .5, .5, y=.006); lay(M, 0, .0065, 1.95, 1.2, .8, 'dust', .4); M.bake(16, 1.0, 0, .36)
# ================================================================ the passage: painted boards on frames, a floor that goes down, and the ice that stands behind them
M = begin('way9'); WX = 1.5; A0, A1 = 22.2, 46.68; fy = lambda z: 4 * np.clip((z - 26) / 20, 0, 1); PT = '#a7ab95'; cy = lambda z: fy(z) + 2.72
fl_ = lambda x, z: fy(z); boards(M, -WX, WX, 21.8, 46.92, 'x', .152, '#b0987a', fl_, 5, 1.6, (2.9, 3.3), wear=lambda x, z: 1.18 if abs(x - .05) < .36 else .94, under=False, d=.15)
grid(M, lambda x, z: (x, fy(z) - .014, z), (-WX, WX), list(np.arange(21.8, 47, 1.)) + [46.92], 'dark', '#15110d', flip=True)
gone = {'w': (7, 34, 35, 36, 78, 121), 'e': (19, 52, 53, 98, 99, 100, 139)}; short = {'w': {8: 1.2, 33: .8, 37: 1.6, 77: 1.9}, 'e': {51: 1.0, 54: 1.5, 97: 1.3, 101: .6}}
for sd, pl in (('w', -WX), ('e', WX)):
    def sk(i, a, sd=sd): return True if i in gone[sd] else (0, fy(a) + short[sd][i]) if i in short[sd] else False
    vboards(M, sd, pl, A0, A1, lambda a: fy(a) - .02, lambda a: cy(a) + .02, .15, PT, seed=21 + (sd == 'e'), skip=sk, step=1.0, warp=.0015, d=.09); BK = .20
    grid(M, lambda a, h: (pl + (.014 if sd == 'e' else -.014), fy(a) + h, a), sorted(set([A0 + g * (A1 - A0) / 163 for G_ in gone[sd] for g in (G_, G_ + 1)] + list(np.arange(A0, A1, .8)) + [A1])), [-.05, 2.78], 'bead', '#5d6054', lambda u, v, p: (p[2] / 1.3, p[1] / 1.3), 60, keep=lambda u, v: not any(A0 + g * (A1 - A0) / 163 < u < A0 + (g + 1) * (A1 - A0) / 163 for g in gone[sd]), flip=sd == 'w')
    zs = np.arange(A0, A1 + .01, .20 if not LO else .7); hs = np.linspace(-.05, 2.75, 15 if not LO else 5); q = -1 if sd == 'w' else 1
    grid(M, lambda a, h: (pl + q * (.17 - .16 * max(0, fb(np.float64(a * 1.6), np.float64(h * 1.4 + q), 3) - .45)), fy(a) + h, a), zs, hs, 'glac', '#dfe9f0', lambda u, v, p: (p[2] / 3.1, p[1] / 3.1), 60, keep=(lambda u, v: any(abs(u - (A0 + (g + .5) * (A1 - A0) / 163)) < .32 for g in gone[sd])), flip=sd == 'w')
    for a in np.arange(A0 + .4, A1, .8): bbox(M, (pl + (.02 if q > 0 else -.12), fy(a) - .02, a - .03), (pl + (.12 if q > 0 else -.02), cy(a), a + .03), '#9a8a70', .004) if any(abs(a - (A0 + (g + .5) * (A1 - A0) / 163)) < .5 for g in gone[sd]) else None
    def runl(y0, y1, d0, d1, mat, tint, seg=2.0):
        for a in np.arange(A0, A1 - .01, seg):
            b = min(A1, a + seg); n_ = 1 if sd == 'w' else -1; x0_, x1_ = sorted((pl + n_ * d0, pl + n_ * d1)); M.strut(((x0_ + x1_) / 2, fy(a) + (y0 + y1) / 2, a), ((x0_ + x1_) / 2, fy(b) + (y0 + y1) / 2, b), abs(x1_ - x0_), y1 - y0, mat, tint, .004 if not LO else 0)
    runl(0, .16, 0, .022, 'coat', '#6f7868'); runl(1.02, 1.12, 0, .026, 'coat', '#7d8672'); runl(2.56, 2.66, 0, .03, 'coat', '#7d8672')
    r = rs(31 + (sd == 'e'))
    for i in range(20):  # what comes through the joins
        a = A0 + .5 + r.random() * (A1 - A0 - 1); h_ = r.uniform(.7, 1.7); y = fy(a) + r.choice((h_ / 2 - .05, 2.62 - h_ / 2, 1.4)); stick(M, sd, pl, a, y, r.uniform(.35, .8), h_, 'frost', d=.009 + .0006 * i, roll=r.choice((0, np.pi)), ao=.95)
    for g in gone[sd]: a = A0 + (g + .5) * (A1 - A0) / 163; [stick(M, sd, pl, a + s * .24, fy(a) + 1.2 + s * .2, .5, 2.3, 'frost', d=.022, ao=1.) for s in (-1, 1)]; stick(M, sd, pl, a, fy(a) + .13, 1.1, .32, 'rime', d=.028)
    [stick(M, sd, pl, a, fy(a) + .22, 1.7, .42, 'grime', d=.024) for a in np.arange(A0 + .8, A1, 1.6)]; [stick(M, sd, pl, a, fy(a) + 2.2, .8, .9, n_, d=.0135) for a, n_ in zip(r.uniform(A0 + 1, A1 - 1, 7), ('damp', 'streak', 'damp', 'streak', 'rust', 'damp', 'streak'))]
# frames of old timber every three meters, boards over the head, a pipe rail for one hand
fr = [23.2, 26.2, 29.2, 32.2, 35.2, 38.2, 41.2, 44.2]
for i, z in enumerate(fr):
    for s in (-1, 1): bbox(M, (s * (WX - .055) - .055, fy(z) - .02, z - .07), (s * (WX - .055) + .055, cy(z) - .16, z + .07), '#b0a28a', .012); beam(M, (s * (WX - .10), cy(z) - .62, z), (s * (WX - .55), cy(z) - .17, z), .08, .08, '#a89a82'); [M.lathe([(.011, 0), (.009, .007), (.003, .009)], 6, 'steel', '#5a5650', (s * (WX - .112), fy(z) + h_, z + .02), (0, 0, s * P2)) for h_ in (.4, 1.4, 2.2)]
    bbox(M, (-WX, cy(z) - .17, z - .08), (WX, cy(z) - .01, z + .08), '#b0a28a', .012); icicles(M, (-1.3, cy(z) - .17, z + .05), (1.3, cy(z) - .17, z + .05), 5 if i % 2 else 9, .13, i)
grid(M, lambda x, z: (x, cy(z), z), np.linspace(-WX, WX, 4), np.arange(A0 - .02, A1 + .3, .81), 'bead', '#8f9078', lambda u, v, p: (u / 1.26, v / 1.26), flip=False); [stick for _ in ()]
zz = [24.0, 26.4] + [q + .3 for q in fr[2:]] + [46.4]; M.tube([(1.38, fy(z) + .98, z) for z in np.arange(23.4, 46.4, .8)], .021, 10, 'wood', '#a8723c'); [(M.tube([(1.5, fy(z) + .90, z), (1.40, fy(z) + .90, z), (1.38, fy(z) + .96, z)], .008, 6, 'steel', '#4a4c4e'), M.lathe([(.028, 0), (.028, .006)], 10, 'steel', '#4a4c4e', (1.5, fy(z) + .90, z), (0, 0, P2))) for z in np.arange(23.8, 46.3, 1.9)]
# three bulbs in cages on a cable that was meant to be temporary
for z in (42, 34, 26):
    y = LT[f'way{z}']['p'][1]; M.lathe([(.055, 0), (.055, .03), (.035, .05), (.032, .10)][::-1] if 0 else [(.030, -.09), (.034, -.05), (.055, -.03), (.055, 0)], 14, 'dark', '#22262a', (0, cy(z), z)); SP.bulb(M, 0, y - .02 - .07, z, 1.3); LO or [M.tube([(.045 * np.cos(a), cy(z) - .03, z + .045 * np.sin(a)), (.062 * np.cos(a), y - .06, z + .062 * np.sin(a)), (.03 * np.cos(a), y - .135, z + .03 * np.sin(a)), (0, y - .145, z)], .0025, 4, 'steel', '#8f8a7c') for a in np.arange(6) * 1.047]
P = [(.0, cy(46.4) - .02, 46.6)]; 
for z in np.arange(45.6, 22.6, -.8): P.append((.12 + .03 * np.sin(z * 2.2), cy(z) - (.022 if int(z) % 3 else .07), z))
M.tube(P, .007, 6, 'dark', '#1b1c1e'); [M.b2((.09, cy(z) - .016, z - .012), (.15, cy(z) - .001, z + .012), 'steel', '#8f8a7c', .002) for z in np.arange(45, 23, -3.2)]
# the two ends
for pl, sd, y, hole in ((A1, 's', 4., (-.56, .56, 4., 6.12)), (22.2, 'n', 0., (-.70, .70, 0., 2.12))):
    top = 2.74 if y else 2.74; vboards(M, sd, pl, -WX, WX, y - .02, y + top, .15, PT, [hole], seed=40 + int(y), d=.08); frame9(M, sd, pl, hole[0], hole[1], 2.12, '#7d8672', .10, .026, y); [stick(M, sd, pl, a, y + 1.3, .7, 2.2, 'frost', d=.012) for a in ((-1.2, 1.25) if y else (-1.3,))]; [skirt(M, sd, pl, p, q, y, .4) for p, q in ((-WX, hole[0] - .1), (hole[1] + .1, WX))]
stick(M, 'w', -WX, 44.6, fy(44.6) + 1.62, .30, .40, 'sheet1', 'print', .012, .02); [M.b2((-1.40, fy(z), z - .14), (-1.10, fy(z) + .22, z + .22), 'wood', '#a98a62', .008) for z in (24.4,)]; lay(M, 0, .006, 24.6, 2.2, 2.0, 'dust'); jambs(M, 'x', 0, 22, .70, .205, 2.115, 0, '#7d8672'); M.bake(14, 1.1, None, .32)
# ================================================================ leaves
M = begin('front'); doorleaf(M, 1.08, 2.10, GREY, .05, ((.15, .62), (.74, 1.38), (1.50, 1.98)), light=(1.50, 1.98)); M.b2((-.46, .02, .025), (.46, .13, .028), 'steel', BRASS, 0); M.b2((-.13, 1.03, .024), (.13, 1.09, .030), 'steel', BRASS, .003); M.b2((-.115, 1.045, .030), (.115, 1.078, .034), 'steel', '#a88a48', .002); M.bake(10, .4, None, .5)
M = begin('frontIn'); doorleaf(M, 1.08, 2.10, '#e2dcc8', .045, ((.15, .80), (.98, 1.94))); M.tube([(-.10, 1.72, .024), (-.10, 1.69, .06), (-.10, 1.72, .07)], .005, 6, 'steel', BRASS); M.bake(10, .4, None, .5)
M = begin('shopE'); doorleaf(M, 1.36, 2.10, '#7a8c86', .045, ((.15, .74), (.90, 1.94)), light=(1.10, 1.94), cols=2); M.bake(10, .4, None, .5)
M = begin('knob'); doorleaf(M, 1.20, 2.10, '#a8794c', .045, ((.15, .74), (.90, 1.95)), mat='wood', cols=2); M.bake(10, .4, None, .5)
out('door', S)
