# The black hall: one seamless skin worn round like a river bed, and what it is worked with, set into its walls. Nothing in here has a name.
from ev_nkit import *
from mathutils import noise as MN
S = []; r = lines_(37)
def begin(n): M = Mesh(n); S.append(M); return M
fb = lambda x, y, z, o=3: sum(MN.noise(Vector((x * 2 ** i, y * 2 ** i, z * 2 ** i))) / 2 ** i for i in range(o))
X0, X1, Z0, Z1, H, T_ = 104., 136., -3.9, 38.3, 6., 3.4
DOOR = dict(n=(118.4, 121.6, 2.8), s=(107., 113., 3.2))
# where tooling sits: (side, along, height, radius, kind)
POCK = []
for sd, a0, a1 in (('w', Z0, Z1), ('e', Z0, Z1), ('n', X0, X1), ('s', X0, X1)):
    a = a0 + 2.2
    while a < a1 - 1.6:
        rd = r.uniform(.55, 1.05); y = r.uniform(1.25, 3.4); h = DOOR.get(sd)
        if not h or a < h[0] - 1.7 or a > h[1] + 1.7:
            POCK.append((sd, a, y, rd, int(r.integers(5))))
            if r.random() < .45: POCK.append((sd, a + rd * .9, 4.4 if y < 2.6 else 1.0, r.uniform(.35, .6), int(r.integers(5))))
        a += rd * 2 + r.uniform(.7, 2.0)
# ================================================================ the skin
M = begin('skin')
def face(V, nu, nv, uv, mat, tint, want, skip=None):  # a net of points turned so that it looks along `want`
    V = np.array(V); F, U = [], []; k = nu + 1
    a, b, c = V[(nv // 2) * k + nu // 2], V[(nv // 2) * k + nu // 2 + 1], V[(nv // 2 + 1) * k + nu // 2]; fl_ = np.cross(b - a, c - a) @ np.array(want, float) < 0
    for j in range(nv):
        for i in range(nu):
            if skip and skip(i, j): continue
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q[::-1] if fl_ else q; F.append([y * k + x for x, y in q]); U.append([uv(x, y) for x, y in q])
    M.add(V, F, mat, tint, uv=U, ang=80)
def flow(x, z):  # long scallops along the way things travel, deeper where the bed bends
    u = x - 120 - 1.6 * np.sin(z * .115 + .8) - .7 * np.sin(z * .31); return .050 * np.sin(u * 2.1 + .8 * np.sin(z * .42)) * np.exp(-(u / 11) ** 2) + .030 * fb(x * .55, z * .16, 1.3) + .012 * fb(x * 2.2, z * .7, 4.1)
def floorh(x, z):
    d = min(x - X0, X1 - x, z - Z0 if abs(x - 120) > 1.6 else 9, Z1 - z if abs(x - 110) > 3. else 9); g = min(1, max(0, z - Z0) / 1.2, max(0, Z1 - z) / 1.2); e = max(0, 1 - max(0, d) / 1.); return (flow(x, z) - .02) * (1 - .6 * e) * g + .24 * e ** 3
def ceilh(x, z): d = max(0, min(x - X0, X1 - x, z - Z0, Z1 - z)); return H - .22 - .16 * np.sin(x * .55 + .6 * np.sin(z * .2)) ** 2 - .10 * fb(x * .25, z * .1, 3) - .55 * max(0, 1 - d / 1.6) ** 2.2
def flat(st, h, mat, tint, up): nx, nz = int((X1 - X0) / st), int((Z1 - Z0) / st); xs, zs = np.linspace(X0, X1, nx + 1), np.linspace(Z0, Z1, nz + 1); face([(x, h(x, z), z) for z in zs for x in xs], nx, nz, lambda i, j: (xs[i] / T_, zs[j] / T_), mat, tint, (0, up, 0))
flat(.32 if not LO else 1., floorh, 'fnames', '#5c6066', 1); flat(.6 if not LO else 1.6, ceilh, 'worn', '#3c4046', -1)
def cuts(a, b, st, keep=()): c = sorted({a, b, *keep}); o = []; [o.extend(np.linspace(p, q, max(1, int(np.ceil((q - p) / st))) + 1)[:-1]) for p, q in zip(c[:-1], c[1:])]; return o + [b]
def skinw(sd, a0, a1):  # a bulge below the shoulder, pockets where tooling sits, rounded into floor and ceiling and corners
    h = DOOR.get(sd); A = cuts(a0, a1, .28 if not LO else 1., h[:2] if h else ()); Y = cuts(0., H, .24 if not LO else .7, h[2:] if h else ()); pl = dict(w=X0, e=X1, n=Z0, s=Z1)[sd]; s_ = dict(w=1, e=-1, n=1, s=-1)[sd]; P = [p for p in POCK if p[0] == sd]; V = []
    for y in Y:
        for a in A:
            d = .12 + .11 * np.sin(y * 1.15 + .6 * np.sin(a * .3)) ** 2 + .07 * fb(a * .35, y * .5, 7 + ord(sd)) + .030 * np.sin(y * 7.5 + 2.2 * fb(a * .2, y * .3, 2)) + .55 * max(0, (y - 4.7) / 1.3) ** 2.2 + .28 * max(0, 1 - y / .55) ** 2.4
            for e in (a - a0, a1 - a): d += .55 * max(0, 1 - e / .9) ** 2.6
            low = .015
            for _, pa, py, R_, k in P:
                q = np.hypot(a - pa, (y - py) * 1.05) / R_
                if q < 1.9: d += -.34 * np.exp(-(q * 1.12) ** 4) * min(1, R_ + .2) + .085 * np.exp(-((q - 1.16) / .20) ** 2); low = -.24
            if h: q = np.hypot(max(h[0] - a, a - h[1], 0), max(0, y - h[2])); d = d * min(1, q / .7) if q < .7 else d
            d = max(low, d); V.append((pl + s_ * d, y, a) if sd in 'we' else (a, y, pl + s_ * d))
    face(V, len(A) - 1, len(Y) - 1, lambda i, j: (A[i] / T_, Y[j] / T_), 'worn', '#50545a', dict(w=(1, 0, 0), e=(-1, 0, 0), n=(0, 0, 1), s=(0, 0, -1))[sd], (lambda i, j: h[0] - .01 < A[i] and A[i + 1] < h[1] + .01 and Y[j + 1] < h[2] + .01) if h else None)
for q in (('w', Z0, Z1), ('e', Z0, Z1), ('n', X0, X1), ('s', X0, X1)): skinw(*q)
def bore(x0, x1, z0, z1, h, tint):  # a throat with round shoulders
    R_, n = .34, 6; p = [(x0, 0), (x0, h * .4)] + [(x0 + R_ - R_ * np.cos(t), h - R_ + R_ * np.sin(t)) for t in np.linspace(0, P2, n)] + [(x1 - R_ + R_ * np.sin(t), h - R_ + R_ * np.cos(t)) for t in np.linspace(0, P2, n)] + [(x1, h * .4), (x1, 0)]; k = len(p); L_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p[:-1], p[1:])])]); zs = np.linspace(z0, z1, 5)
    V = np.array([(x, y, z) for z in zs for x, y in p]); F = [[j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i] for j in range(4) for i in range(k - 1)]; c = np.array([(x0 + x1) / 2, h / 2, 0]); q = V[F[0]]; g = np.cross(q[1] - q[0], q[2] - q[0]); F = [f[::-1] for f in F] if g[0] < 0 else F
    M.add(V, F, 'worn', tint, uv=[[(L_[v % k] / T_, zs[v // k] / T_) for v in f] for f in F], ang=80); fl(M, x0, x1, z0, z1, 0, 'fnames', '#5c6066', .5)
    for x, s in ((x0, 1), (x1, -1)):  # the corners the round shoulder leaves open, closed on the hall's side
        f = [(x, h, z0)] + [(x + s * (R_ - R_ * np.cos(t)), h - R_ + R_ * np.sin(t), z0) for t in np.linspace(0, P2, n)]; F = [[0, i, i + 1] for i in range(1, n)]; g = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])); M.add(np.array(f), F if g[2] < 0 else [q[::-1] for q in F], 'worn', tint)
bore(107.15, 112.85, 38.3, 39.42, 3.2, '#4a4e54')
for x in (107.0, 112.85): sheet(M, (x + .15, 0, 38.3), (-.15, 0, 0), (0, 3.2, 0), 'worn', '#4a4e54', 1)
M.bake(20 if not LO else 10, 1.8, None, .22)
# ================================================================ what sits in the pockets
M = begin('tooling'); ST, DKS = '#c9d2da', '#6a727a'
def needle(p, d, L_, r0=.012): d = np.array(d, float); d /= np.linalg.norm(d); M.cyl(p, np.array(p) + d * L_, r0, 7, 'chrome', ST, 0, .0012)
def spark_(p, c='cool', s=.012): M.sw(p, (s, s, s), c, 'lampE', b=s * .3)
for sd, a, y, R_, k in POCK:
    n = np.array(dict(w=(1, 0, 0), e=(-1, 0, 0), n=(0, 0, 1), s=(0, 0, -1))[sd], float); pl = dict(w=X0, e=X1, n=Z0, s=Z1)[sd]; o = np.array((pl, y, a) if sd in 'we' else (a, y, pl), float) - n * .10; u, v = np.cross((0, 1, 0), n), np.array([0, 1., 0]); pt = lambda x, h, d: o + u * x * R_ + v * h * R_ + n * d
    if k == 0:  # a flower of needles, all pointing at one place
        m = int(46 * R_) if not LO else 10; f = pt(0, 0, .42)
        for i in range(m): t = i * 2.39996; q = .22 + .62 * np.sqrt((i + .5) / m); b = pt(q * np.cos(t), q * np.sin(t), .02 + .16 * q * q); d = f - b; needle(b, d, np.linalg.norm(d) * r.uniform(.62, .93), .010 + .008 * q)
        M.cyl(pt(0, 0, 0), pt(0, 0, .07), .14, 20, 'chrome', DKS, .02, .06); spark_(f - n * .06)
    elif k == 1:  # leaves that lie over one another
        m = int(17 * R_) + 5
        for i in range(m): t = i / m * 6.28319; b, e = pt(.30 * np.cos(t), .30 * np.sin(t), .04), pt(.86 * np.cos(t + .42), .86 * np.sin(t + .42), .17 + .04 * (i % 2)); w = np.cross(e - b, n); w /= np.linalg.norm(w); c = (b + e) / 2 + n * .09; V = np.array([b - w * .025, b + w * .025, c - w * .085 * R_, c + w * .085 * R_, e, c + n * .02]); F = [[0, 1, 5], [0, 5, 2], [1, 3, 5], [2, 5, 4], [5, 3, 4], [1, 0, 2, 4, 3]]; g = np.cross(V[1] - V[0], V[5] - V[0]); M.add(V, F if g @ n > 0 else [q[::-1] for q in F], 'chrome', ST, ang=30)
        [M.cyl(pt(.12 * np.cos(i * 2.1), .12 * np.sin(i * 2.1), 0), pt(.09 * np.cos(i * 2.1), .09 * np.sin(i * 2.1), .22), .03, 12, 'chrome', ST, .01, .012) for i in range(3)]; spark_(pt(0, 0, .13), 'warm')
    elif k == 2:  # fingers in two rows that nearly touch
        m = int(13 * R_) + 4 if not LO else 5
        for i in range(m):
            x = -.78 + 1.56 * i / (m - 1); h = .74 * (1 - x * x * .8)
            for s in (-1, 1): P_ = [pt(x, s * h, .02), pt(x * .97, s * h * .9, .20), pt(x * .9, s * h * .45, .30 + .04 * np.sin(i)), pt(x * .85, s * .045, .25 + .04 * np.sin(i))]; M.tube(fillet(P_, .09, 4 if not LO else 2), .0115, 7, 'chrome', ST); LO or M.lathe([(.001, -.022), (.022, 0), (.001, .022)], 9, 'chrome', DKS, P_[2])
        spark_(pt(0, 0, .25)); spark_(pt(-.5, 0, .22), 'warm')
    elif k == 3:  # a coil round a stem
        P_ = [pt(.42 * np.cos(q * 40.8) * (1 - .5 * q), -.72 + 1.44 * q, .14 + .20 * np.sin(q * 40.8) * (1 - .4 * q)) for q in np.linspace(0, 1, 90 if not LO else 28)]; M.tube(P_, .013, 7, 'chrome', ST); [M.cyl(pt(0, h0, .12), pt(0, h1, .12), w0, 14, 'chrome', DKS, 0, w1) for h0, h1, w0, w1 in ((-.86, -.6, .02, .055), (-.6, -.1, .055, .035), (-.1, .5, .035, .045), (.5, .86, .045, .012))]
        [needle(pt(0, -.6 + i * .15, .12), u * np.cos(i * 2.4) + n * abs(np.sin(i * 2.4)) + v * .2, .30, .007) for i in range(9 if not LO else 3)]; spark_(pt(0, .1, .32))
    else:  # a bed of closed shapes, like stones
        m = int(9 * R_) + 3
        for i in range(m):
            t = i * 2.39996; q = .72 * np.sqrt((i + .3) / m); w = r.uniform(.07, .15) * R_ + .02; c = pt(q * np.cos(t), q * np.sin(t), .10 + r.uniform(0, .05)); M.lathe([(max(.001, w * np.cos(p)), w * .62 * np.sin(p)) for p in np.linspace(-1.5, 1.5, 9 if not LO else 5)], 16 if not LO else 8, 'chrome', (ST, DKS)[i % 3 == 0], c, (P2, np.arctan2(n[0], n[2]), 0)); LO or M.tube([c + n * w * .6, c + n * (w * .6 + .12) + v * .05, c + n * (w * .5 + .10) + v * .16 * R_], .0045, 5, 'chrome', ST)
        spark_(pt(0, 0, .28), 'warm', .009)
for i in range(150 if not LO else 30):  # threads that hang from the roof and end in the air
    x, z = r.uniform(X0 + 1.6, X1 - 1.6), r.uniform(Z0 + 1.6, Z1 - 1.6); L_ = r.uniform(.5, 2.4); y = ceilh(x, z) + .02; M.cyl((x, y, z), (x, y - L_, z), .0045, 5, 'chrome', DKS); M.lathe([(.001, -.09), (.012, -.03), (.007, .02), (.001, .05)], 8, 'chrome', ST, (x, y - L_, z)); i % 7 == 0 and spark_((x, y - L_ - .095, z), ('cool', 'warm')[i % 2], .008)
for x, z in ((109, 30), (127, 24), (114, 12), (129, 6)):  # the pools of light: a low lens in the bed
    y = floorh(x, z); M.lathe([(.34, -.02), (.30, .035), (.20, .055), (.17, .05)], 34, 'chrome', DKS, (x, y, z), capt=False); q = K.ATLAS['signs']['c_cool' if x in (109, 114) else 'c_warm']; m = [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]; M.add(np.array([(x + .172 * np.cos(t), y + .046, z + .172 * np.sin(t)) for t in np.arange(20) * .31416]), [list(range(20))[::-1]], 'lampE', '#ffffff', uv=[[m] * 20], ao=1.)
M.bake(8 if not LO else 5, .5, None, .35)
out('names', S)
