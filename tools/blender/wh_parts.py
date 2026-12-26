# What moves in chapter 13, by the names of src/level/white/moving.js: round, chair, lever, cable, flap, cake. Origins as there. And the heap the paper makes. Run as said in wh_kit.py
from wh_kit import *
S = []
def begin(n): M = Mesh(n); S.append(M); return M
G1, G2, G3 = '#8b9092', '#6f7476', '#a4a9aa'; sg = lambda n: n if hi else max(10, n // 2)
# the door: a plug of white plaster over steel, stepped rim, no handle. Its middle is 1.3 above its origin
D = begin('round'); c = (0, 1.3, 0)
D.lathe([(.001, -.15), (.30, -.15), (.31, -.142), (.32, -.15), (.86, -.15), (.875, -.135), (.89, -.15), (1.17, -.15), (1.18, -.13), (1.245, -.13), (1.25, -.10), (1.29, -.09), (1.295, 0), (1.29, .09), (1.25, .10), (1.245, .13), (1.18, .13), (1.17, .15), (.89, .15), (.875, .135), (.86, .15), (.32, .15), (.31, .142), (.30, .15), (.001, .15)], sg(96), 'plaster', '#ffffff', c, (P2, 0, 0), ang=28)
D.lathe([(1.296, -.07), (1.30, -.06), (1.30, .06), (1.296, .07)], sg(96), 'metal', '#c4c8ca', c, (P2, 0, 0)); [D.lathe([(.028, 0), (.028, .006), (.022, .011), (.001, .012)], 10, 'metal', '#b8bcbe', (1.03 * np.sin(a), 1.3 + 1.03 * np.cos(a), s * .15), (s * P2, 0, 0)) for a in np.arange(24 if hi else 0) * np.pi / 12 for s in (-1, 1)]
D.quad((-.30, 1.42, .152), .17, .08, 'cards', CD['km'], (0, 0, .06)); D.quad((-.02, 1.05, .1515), .9, .9, 'cards', CD['stain1'], (0, 0, 0), '#e8ecec')
# the chair: forty years of one gray. Seat .46, arms .70, its back to +z
M = begin('chair'); M.lathe([(.32, 0), (.32, .018), (.30, .034), (.14, .045), (.095, .07), (.085, .10)], sg(40), 'paint', G2, capt=False); [M.lathe([(.022, 0), (.022, .014), (.001, .016)], 6, 'metal', '#7c8082', (.26 * np.cos(a), .036, .26 * np.sin(a)), (0, a, 0)) for a in np.arange(6) * np.pi / 3 + .3]
M.lathe([(.075, .08), (.075, .24), (.082, .25), (.082, .28), (.055, .285), (.055, .36), (.10, .375), (.16, .39)], sg(24), 'paint', G2, capt=False); M.lathe([(.056, .29), (.0562, .355)], sg(24), 'metal', '#c4c8c8', capb=False, capt=False)
for a, b_ in (((-.27, .385, -.25), (.27, .41, .27)),): M.b2(a, b_, 'metal', '#5c6062', .006)
[M.strut((x, .395, -.24), (x, .395, .30), .045, .05, 'paint', G2) for x in (-.19, .19)]; [M.cyl((x, .34, z), (x, .40, z), .016, 8, 'metal', '#787c7e') for x in (-.19, .19) for z in (-.16, .16)]
def pad(c, d, rot=(0, 0, 0), t=G1, n=5):  # stitched cushion: dished where people sat
    X, Y = np.linspace(-1, 1, 15 if hi else 7), np.linspace(-1, 1, 15 if hi else 7); k = len(X); f = lambda x, y: (1 - abs(x) ** 5) ** .5 * (1 - abs(y) ** 5) ** .5; V = [(x * d[0] / 2, d[1] / 2 * f(x, y) - .022 * np.exp(-(x * x + y * y) * 2.2) + (.0045 * np.cos(y * n * np.pi) * (abs(x) < .93) if hi else 0), y * d[2] / 2) for y in Y for x in X]; F = [[j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1] for j in range(k - 1) for i in range(k - 1)]; M.add(np.array(V), F, 'cloth', t, c, rot, ang=70); M.box((np.array(c, float) - Rm(rot) @ np.array([0, .012, 0])), (d[0] * .985, d[1] * .55, d[2] * .985), 'cloth', G2, .012, rot=rot)
pad((0, .475, -.015), (.60, .09, .56)); M.b2((-.30, .405, -.29), (.30, .435, .27), 'paint', G2, .01); pad((0, .98, .315), (.56, .10, .62), (-P2 - .06, 0, 0), n=6); M.box((0, .97, .368), (.52, .60, .02), 'metal', G2, .008, rot=(-.06, 0, 0))
[M.tube([(x, .40, .26), (x, .52, .345), (x, .66, .365), (x, 1.24, .40)], .019, 10, 'paint', G2) for x in (-.17, .17)]; pad((0, 1.245, .355), (.34, .09, .13), (-P2 - .06, 0, 0), n=1)
for s in (-1, 1):
    M.tube([(s * .27, .40, .10), (s * .345, .41, .10), (s * .355, .47, .10), (s * .355, .66, .09)], .02, 10, 'paint', G2); M.tube([(s * .27, .40, -.12), (s * .345, .41, -.12), (s * .355, .47, -.13), (s * .355, .66, -.14)], .02, 10, 'paint', G2); M.b2((s * .355 - .032, .655, -.26), (s * .355 + .032, .672, .22), 'metal', '#8d9294', .006); M.box((s * .355, .692, -.02), (.078, .044, .48), 'cloth', G1, .018, seg=2 if hi else 1); M.box((s * .355, .7145, -.17), (.05, .002, .16), 'metal', '#a8acac', 0)
M.b2((.235, .605, -.045), (.322, .66, .045), 'metal', '#74787a', .006); M.lathe([(.022, 0), (.024, .006), (.016, .008), (.015, -.012), (.001, -.012)], 16, 'metal', '#c0a870', (.322, .632, 0), (0, 0, -P2)); M.b2((-.05, .30, .06), (.05, .385, .17), 'metal', '#5c6062', .008); hi and [M.tube([(-.10 + .2 * t + .01 * np.sin(t * 9), .4735 + .001 * i, -.15 + .1 * i + .02 * np.sin(t * 5 + i)) for t in np.linspace(0, 1, 7)], .0016, 3, 'dark', '#2c2e2e') for i in range(3)]
L_ = begin('lever'); L_.cyl((0, 0, -.02), (0, 0, .33), .014, 10, 'metal', '#8a8e90'); L_.cyl((0, 0, .315), (0, 0, .345), .019, 10, 'metal', '#5c6062'); L_.cyl((-.075, 0, .36), (.075, 0, .36), .0175, 12, 'paint', '#a03426', .005); [L_.lathe([(.001, 0), (.021, .004), (.021, .012), (.001, .016)], 12, 'metal', '#787c7e', (s * .075, 0, .36), (0, 0, -s * P2)) for s in (-1, 1)]; L_.b2((-.03, -.022, .02), (.03, .022, .05), 'metal', '#5c6062', .004)
C = begin('cable'); C.cyl((0, .272, 0), (.055, .272, 0), .019, 14, 'metal', '#b8bcbe', .003); C.cyl((.05, .272, 0), (.11, .272, 0), .014, 12, 'dark', '#1c1e20'); hi and [C.lathe([(.0205, -.002), (.0205, .002)], 14, 'metal', '#8c9092', (.012 + .008 * i, .272, 0), (0, 0, P2)) for i in range(4)]
t = np.linspace(0, 1, 46 if hi else 16); X = [(.10, .272, 0), (.19, .262, .005), (.26, .16, .02), (.30, -.10, .05), (.36, -.31, .10), (.50, -.346, .22), (.78, -.348, .24), (.96, -.348, .42), (.80, -.347, .62), (.60, -.346, .52), (.72, -.334, .34), (1.05, -.348, .30), (1.5, -.348, .55), (2.1, -.348, .5)]
def cr(P, n):  # a smooth line through points
    P = np.array([P[0]] + P + [P[-1]], float); o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-2]]
C.tube(cr(X, 6 if hi else 2), .0095, 8, 'dark', '#1c1e20'); C.lathe([(.016, 0), (.016, .07), (.010, .075)], 10, 'metal', '#a8acae', (2.1, -.348, .5), (0, 0, -P2))
A = begin('flap'); A.b2((-.015, -.17, -.23), (.015, .17, .23), 'plaster', '#f2f4f4', .008); A.b2((.012, -.10, -.17), (.022, .12, .17), 'plaster', '#e4e6e6', .008); A.cyl((0, .172, -.22), (0, .172, .22), .009, 8, 'metal', '#a8acae'); A.b2((.015, -.15, -.05), (.035, -.135, .05), 'metal', '#a0a4a6', .003)
# lemon, a little askew: it was carried here
K_ = begin('cake'); K_.lathe([(.10, -.018), (.105, -.012), (.17, .002), (.172, .007), (.10, .000), (.001, .0)], sg(36), 'paint', '#eceae0', (0, .0, 0)); r = rg(6); n = sg(44)
def ringed(rad, y0, y1, tint, wob, mat='paint', off=(0, 0), drip=0):
    a = np.arange(n) * 2 * np.pi / n; w = 1 + wob * (np.sin(a * 3 + 1) + .6 * np.sin(a * 7)); V, F = [], []; dr = drip * np.clip(np.sin(a * 5 + .7) + .5 * np.sin(a * 11), -.2, 2)
    for k, (q, y) in enumerate(((1., y0), (1.01, y0 + (y1 - y0) * .5), (1., y1 - .008), (.94, y1), (.5, y1 + .002), (.001, y1 + .003))): V += [(off[0] + rad * q * w_ * np.cos(b), y - (d if k == 0 else 0), off[1] + rad * q * w_ * np.sin(b)) for b, w_, d in zip(a, w, dr)]
    for k in range(5): F += [[k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n] for i in range(n)]
    K_.add(np.array(V), F, mat, tint, ang=60)
ringed(.118, .004, .046, '#d8a85a', .004); ringed(.116, .044, .053, '#f2e2a0', .012); ringed(.117, .050, .090, '#dcb064', .004); ringed(.123, .074, .100, '#f6eebc', .010, 'glassy' if 0 else 'paint', (.007, .004), .016)
[K_.lathe([(.001, 0), (.016, .003), (.017, .006), (.001, .008)], 10, 'paint', '#e8c83c', (.007 + .078 * np.cos(a), .100, .004 + .078 * np.sin(a)), (.5, a, 0)) for a in np.arange(7) * .8976 + .2]; [K_.box((.007 + r.normal(0, .045), .1035, r.normal(0, .045)), (.012, .0015, .002), 'paint', '#d8b428', 0, rot=(0, r.uniform(0, 3), 0)) for _ in range(26 if hi else 6)]
# the heap: sheets of one long strip, folded to and fro, in the order they come. How early each comes is written in v beyond 8 (art_white.js)
H = begin('heap'); r = rg(12); N = 900 if hi else 190; LP = .30; W_ = .42; T0 = []
def height(x, z): d = np.hypot((x + 27.4) / 2.35, z / 2.05); return .62 * np.clip(1 - d ** 1.7, 0, 1) + .05 * np.sin(x * 5) * np.cos(z * 4) * (d < 1)
for i in range(N):
    k = (i + .5) / N; a = r.uniform(0, 2 * np.pi); d = np.sqrt(r.random()); x, z = -27.4 + 2.3 * d * np.cos(a), 2.0 * d * np.sin(a); y = max(.012, height(x, z) * k ** .8 * r.uniform(.86, 1.02)); x = max(x, -29.42 + .2); yaw = r.uniform(0, 6.28); gx, gz = [(height(x + .1 * (q == 0), z + .1 * q) - height(x, z)) / .1 * k for q in (0, 1)]; m = int(r.integers(2, 6)) if hi else 2; Q = []; bow = r.uniform(.01, .07); lift = r.uniform(.004, .02)
    for f in range(m + 1): u = (f - m / 2) * LP * r.uniform(.72, 1.); Q.append((u, bow * np.sin(f / m * np.pi) + lift * (f % 2) * 3))
    V, F, U = [], [], []; s = np.array([np.cos(yaw), np.sin(yaw)]); t_ = np.array([-s[1], s[0]]); sub = 3 if hi else 1
    pts = []
    for f in range(m):
        for g in range(sub): t = g / sub; pts.append((Q[f][0] * (1 - t) + Q[f + 1][0] * t, Q[f][1] * (1 - t) + Q[f + 1][1] * t + .022 * np.sin(t * np.pi) * (1 if (f + i) % 2 else -.3), f + t))
    pts.append((*Q[m], m))
    for u, h_, f in pts:
        for w in (-.5, .5): p = s * u + t_ * w * W_; V.append((max(-29.45, x + p[0]), max(.006 + .006 * k, y + h_ + (gx * p[0] + gz * p[1]) * .8 + .012 * w * np.sin(u * 9 + i)), z + p[1])); U.append((w + .5, f + 16 * np.floor(k * 255)))
    F = [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(len(pts) - 1)]; H.add(np.array(V), F, 'paper', '#ffffff', uv=[[U[v] for v in f] for f in F], ang=40, ao=.55 + .45 * min(1, y / (height(x, z) * 1. + .02) * .9 + .1 * r.random()))
out13('parts', S, bake=['chair', 'round', 'lever', 'flap', 'cake'], rays=30, dist=.5, ground=None)
