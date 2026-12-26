# The wall from the sea and from behind, the drain through it, and the pieces of it that fall. Models lw_rwall (stands still) and lw_rslabs (slab_*, crack*, gateleaf, ramp12, each round its own pivot in moving.js).
from lw_rkit import *
NAMES.add('scards'); SC = json.load(open(os.path.join(TEX, 'lw_scards.json')))
WM = lambda p: (p[0], p[1]); X0, X1 = 66., 102.; FRONT = 10.; r = np.random.default_rng(3)
front = lambda x, y: (x, y, FRONT + float(lean(y))); back = lambda x, y: (x, y, 2.)
def ej(i, y, s):  # how a break runs along the upright line i, and along the level line j
    if i in (2, 4) and y <= 16.01: return 0.
    f = np.sin(np.pi * ((y % 8) / 8 if 0 < y < 40 else 0)); v = .75 * f * (float(fb(y * .55 + i * 7.1, s * 3.3 + 1)) - .5) * 1.5; return -abs(v) - .0 if i == 0 else abs(v) if i == 6 else v
def el(j, x, s):
    if j in (0, 5) or j == 2 and 78 <= x <= 90: return 0.
    return .8 * np.sin(np.pi * ((x % 6) / 6)) * (float(fb(x * .6 + j * 5.7, s * 2.9 + 4)) - .5) * 1.5
def outline(i, j, s, n):  # the four edges of one piece, as rows of points (x, y)
    U = np.linspace(0, 1, n + 1); xa, ya = X0 + 6 * i, 8. * j; up = lambda k: [(X0 + 6 * k + ej(k, ya + 8 * u, s), ya + 8 * u) for u in U]; al = lambda k: [(xa + 6 * u, 8 * k + el(k, xa + 6 * u, s)) for u in U]; return up(i), up(i + 1), al(j), al(j + 1)
def coons(i, j, s, n):
    L_, R_, B, T_ = (np.array(e) for e in outline(i, j, s, n)); U = np.linspace(0, 1, n + 1); G = np.zeros((n + 1, n + 1, 2))
    for b, v in enumerate(U):
        for a, u in enumerate(U): G[b, a] = (1 - u) * L_[b] + u * R_[b] + (1 - v) * B[a] + v * T_[a] - ((1 - u) * (1 - v) * B[0] + u * (1 - v) * B[-1] + (1 - u) * v * T_[0] + u * v * T_[-1])
    return G
N = 8 if not LO else 2; CAP = lambda x, y, z: (x, y, z)
def piece(M, i, j, sides, off=(0, 0, 0)):
    o = np.array(off, float); F, B = coons(i, j, 0, N), coons(i, j, 1, N); a = lambda G, f: [[np.array(f(*p)) - o for p in row] for row in G]; uv = lambda k: (lambda p: (p[0] + o[0] + k, p[1] + o[1])); g = 60
    grd(M, a(F, front), 'rwall', (0, 0, 1), uv=uv(0), ang=g); grd(M, a(B, back), 'rwall', (0, 0, -1), uv=uv(300 * 0), ang=g)
    if j == 4: grd(M, [[np.array((X0 + 6 * (i + u), 40, z)) - o for u in (0, 1)] for z in np.linspace(2, FRONT + .95, 3)], 'rwall', (0, 1, 0), uv=lambda p: (p[0] + o[0], p[2] + o[2]))
    gate = j == 2 and i in (2, 3)
    if gate: grd(M, [[np.array((X0 + 6 * (i + u), 16, z)) - o for u in (0, 1)] for z in np.linspace(2, FRONT + float(lean(16)), 4)], 'rwall', (0, -1, 0), uv=lambda p: (p[0] + o[0], p[2] + o[2]))
    for q in ((1,) if j < 2 and i == 1 else (0,) if j < 2 and i == 4 else ()): grd(M, [[np.array((X0 + 6 * (i + q), 8 * j + 8 * v, 2 + (FRONT + float(lean(8 * j + 8 * v)) - 2) * w)) - o for w in np.linspace(0, 1, 4)] for v in (0, .5, 1)], 'rwall', (1 if q else -1, 0, 0), uv=lambda p: (p[2] + o[2], p[1] + o[1]))
    if not sides: return
    K_ = 7 if not LO else 2; Ea, Eb = outline(i, j, 0, N), outline(i, j, 1, N)
    for e, (A, B_, d) in enumerate(zip(Ea, Eb, ((-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0)))):
        if e == 3 and j == 4 or e == 2 and gate or j < 2 and (e == 1 and i == 1 or e == 0 and i == 4): continue
        G = []
        for k, (p, q) in enumerate(zip(A, B_)):
            row = []
            for w in np.linspace(0, 1, K_ + 1): P = np.array(front(*p)) * (1 - w) + np.array(back(*q)) * w; h = .55 * (float(fb(P[2] * .8 + e * 3, P[0] * .7 + P[1] * .8)) + .5 * float(fb(P[2] * 2.7, P[0] * 2 + P[1] * 2.3)) - .3) * math.sin(math.pi * w) ** .4 * (.25 + math.sin(math.pi * k / N) ** .5); row.append(P - np.array(d) * h - o)
            G.append(row)
        ax = 1 if e < 2 else 0; grd(M, G, 'rwall', d, '#e2ded6', lambda p: (p[2], p[ax]), 30, True)
        for b in range(9 if not LO else 2):  # iron that held it
            t = r.uniform(.08, .92); w = r.uniform(.08, .92); k = int(t * N); P = np.array(G[k][int(w * K_)]); D_ = np.array(d, float); L_ = r.uniform(.35, 1.1); s = r.normal(0, .22, 3); C_ = [P - D_ * .25, P + D_ * L_ * .5, P + D_ * L_ + s * (1, 1, 1) * L_]; n0 = len(M.parts['rwall']); M.tube(fillet(C_, .2, 3) if not LO else C_, .022 if not LO else .035, 5 if not LO else 3, 'rwall', RST); q_ = M.parts['rwall']
            for z in range(n0, len(q_)): t_ = q_[z]; q_[z] = (*t_[:2], np.tile([[BR + 200., 0.]], (3, 1)), *t_[3:])
S_ = []
W = Mesh('whole')  # as it stands: one piece, drawn while nothing has broken
for j in range(5):
    for i in range(6):
        if j < 2 and i in (2, 3): continue
        piece(W, i, j, False); M = Mesh(f'slab_{i}_{j}'); c = (X0 + 6 * (i + .5), 8 * (j + .5), 6.); piece(M, i, j, True, c); M.ao = {m: np.full((len(q), 3), .92) for m, q in M.parts.items()}; S_.append(M)
def run(M, G, w0, w1, tint, d=.02):  # a crack: a dark ribbon with a chipped pale lip on one side
    G = np.array(G); n = len(G); t = np.gradient(G, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; s = np.stack([-t[:, 1], t[:, 0]], 1); w = np.linspace(w0, w1, n) * r.uniform(.55, 1.45, n); f = lambda P, e: [(P[k][0], P[k][1], 4.0 + float(lean(P[k][1])) + e) for k in range(n)]
    grd(M, [f(G - s * w[:, None] / 2, d), f(G + s * w[:, None] / 2, d)], 'rwall', (0, 0, 1), '#23262a', lambda p: (p[0], p[1]), br=True); LO or grd(M, [f(G + s * w[:, None] / 2, d), f(G + s * (w * r.uniform(.8, 1.5, n))[:, None], d)], 'rwall', (0, 0, 1), '#fffaf0', lambda p: (p[0], p[1]), br=True)
for c in range(3):
    M = Mesh(f'crack{c}')
    def fork(x, y, a, L_, w, lev):
        P = [(x, y)]; k = max(3, int(L_ / (.9 if not LO else 2.6)))
        for q in range(k): a_ = a + r.normal(0, .42); x, y = x + math.sin(a_) * L_ / k, y - math.cos(a_) * L_ / k; P.append((float(np.clip(x, -17.6, 17.6)), max(1.4, min(39.8, y))))
        if len(P) > 1: run(M, P, w, w * .25, 0)
        if lev < 2:
            for q in range((5, 2)[lev] if not LO else 1): i = int(r.integers(1, len(P) - 1)); fork(*P[i], a + r.choice([-1, 1]) * r.uniform(.5, 1.1), L_ * r.uniform(.22, .45), w * .5, lev + 1)
    for z in range(c + 1): fork((c - 1) * 6 + (z - c / 2) * 5., 39.7, r.uniform(-.12, .12), (17, 26, 25)[c] + r.uniform(0, 3), .10 + .06 * c, 0)
    M.ao = {m: np.ones((len(q), 3)) for m, q in M.parts.items()}; S_.append(M)
# the gate's leaves: sixteen metres of steel, each a slab with the frame of its ribs shown to the sea
G_ = Mesh('gateleaf'); b = .03 if not LO else 0; G_.b2((-4, -7.9, -.75), (4, 7.9, .52), 'steel', '#767d80', .04 if not LO else 0)
for y in np.linspace(-7.5, 7.5, 6): G_.b2((-3.9, y - .22, .5), (3.9, y + .22, .75), 'steel', '#858c8f', b)
for x in (-3.7, -1.25, 1.25, 3.7): G_.b2((x - .2, -7.8, .5), (x + .2, 7.8, .72), 'steel', '#7c8386', b)
if not LO:
    for x in (-3.7, -1.25, 1.25, 3.7): bolts(G_, [(x + e, y + f, .72) for y in np.linspace(-7.2, 7.2, 13) for e in (-.11, .11) for f in (0,)], (0, 0, 1), .035, .03, 'steel', '#8f9699')
    for i in range(3): card_(G_, (-2.4 + 2.4 * i, -5.2 + i, .532), 1.8, f'rust{i}', h=4.6)
shade(G_, dist=1.); S_.append(G_)
# after it: the doors lie in the gap and the ground between them can be walked on; what came down with them lies on both sides
R_ = Mesh('ramp12'); C = np.array((84., 1.9, 6.)); zz = np.linspace(-7.6, 8.4, 9 if not LO else 5); top = lambda x, z: float(max(gy(x, z), gy(x, z - .7) if 0 < z < 3 else 0)) + .045
if not LO: [r.uniform() for _ in range(32)]  # keeps what is drawn after this where it was
r1 = np.random.default_rng(71); LIE = -300.  # the piece from over the gate, on its back, foot to the sea: broken in a dozen plates, each lying as the ground lets it
def wob(p, k=.16): return np.array(p) + k * np.array([float(fb(p[0] * 1.7 + 3, p[1] * 1.7)) - .5 + .6 * (float(fb(p[0] * 5.1, p[1] * 5.1 + 7)) - .5), float(fb(p[0] * 1.7 + 41, p[1] * 1.7 + 9)) - .5 + .6 * (float(fb(p[0] * 5.1 + 20, p[1] * 5.1)) - .5)])
def cut(P, q, n):  # what is left of a convex outline on the far side of a line
    O = []
    for i in range(len(P)):
        a_, b_ = P[i], P[(i + 1) % len(P)]; da, db = (a_ - q) @ n, (b_ - q) @ n
        if da >= 0: O.append(a_)
        if da * db < 0: O.append(a_ + (b_ - a_) * da / (da - db))
    return O
RIM = [np.array(p) for p in ((-6.1, -6.4), (-4.2, -7.7), (1.6, -7.2), (4.9, -7.8), (6.2, -5.2), (5.9, 1.8), (6.3, 6.6), (3.8, 8.3), (-.6, 7.6), (-4.4, 8.4), (-6.2, 6.2), (-5.8, .4))]; SEED = np.array([(-4.2, -5.4), (.4, -5.6), (4.4, -4.6), (-3.4, -1.6), (1.4, -2.0), (4.8, .2), (-4.6, 2.4), (-.8, 1.8), (2.6, 3.4), (-3.4, 6.0), (.8, 6.2), (4.9, 5.6)])
gt = lambda x, z: top(84 + x, 6 + z) - 1.9 - .03; LUV = lambda p: (84 + p[0] + 3 * LIE, 1.2 + 8.4 - p[2]); IRON = []
def iron(P, rad=.018):
    n0 = len(R_.parts['rwall']); R_.tube(P, rad if not LO else .03, 5 if not LO else 3, 'rwall', RST); q_ = R_.parts['rwall']; q_[n0:] = [(*t_[:2], np.tile([[BR + 200., 0.]], (3, 1)), *t_[3:]) for t_ in q_[n0:]]
for i, c in enumerate(SEED):
    P = RIM
    for j, d in enumerate(SEED):
        if j != i: P = cut(P, (c + d) / 2, (c - d) / np.linalg.norm(c - d))
    P = np.array(P); g = np.mean(P, 0); rim = []
    for k in range(len(P)):
        a_, b_ = P[k], P[(k + 1) % len(P)]; m = max(1, int(np.linalg.norm(b_ - a_) / (.28 if not LO else 1.6)))
        for e in range(m): q = wob(a_ + (b_ - a_) * e / m, .55); rim.append(q + (g - q) / np.linalg.norm(g - q) * r1.uniform(.012, .05))
    rim = np.array(rim); H_ = np.array([gt(*q) for q in rim]); X_ = np.c_[rim, np.ones(len(rim))]; f = np.linalg.lstsq(X_, H_, rcond=None)[0]; f[:2] += r1.normal(0, .006, 2); f[2] += min(.05, max(0., np.max(H_ - X_ @ f)) * .7) + r1.uniform(.0, .035); y = lambda q: float(f[0] * q[0] + f[1] * q[1] + f[2]); print('plate', i, 'over the floor', [round(float(v), 3) for v in np.quantile(X_ @ f - H_, (0, .5, 1))]); n = len(rim)
    IN = [np.array(q) + (g - q) / np.linalg.norm(g - q) * (r1.uniform(.02, .10) if not LO else .05) for q in rim]; T_ = [np.array((q[0], y(q), q[1])) for q in IN]; M_ = Mesh('q'); w_ = np.array([(g[0], y(g), g[1])])
    F_ = [[k, n, (k + 1) % n] for k in range(n)]; V_ = [*T_, w_[0]]; nrm = lambda V, h: np.cross(V[h[1]] - V[h[0]], V[h[2]] - V[h[0]]); F_ = [h if nrm(V_, h)[1] > 0 else h[::-1] for h in F_]
    R_.add(V_, F_, 'rwall', CON, uv=[[tuple(np.array(LUV(V_[v])) / 3) for v in h] for h in F_], ang=10)
    lip = [np.array((q[0], y(q) - r1.uniform(.015, .055), q[1])) for q in rim]; mid = [p + np.array((r1.normal(0, .035), -.24, r1.normal(0, .035))) for p in lip]; low = [p + np.array((r1.normal(0, .06), -.62, r1.normal(0, .06))) for p in lip]
    rows = [T_, lip, mid, low] if not LO else [T_, lip, low]; V = [p for q in rows for p in q]; F = []
    for a_ in range(len(rows) - 1):
        for k in range(n): h = [a_ * n + k, a_ * n + (k + 1) % n, (a_ + 1) * n + (k + 1) % n, (a_ + 1) * n + k]; m_ = np.mean([V[v] for v in h], 0) - w_[0]; m_[1] = 0; F.append(h if nrm(V, h) @ m_ > 0 else h[::-1])
    R_.add(V, F, 'rwall', '#a9aaa6', uv=[[((V[v][0] + V[v][2]) / 3 + BR, V[v][1] / 3) for v in h] for h in F], ang=28)
    for k in range(0, n, 2 if not LO else 3):  # iron: along the rim it stands out bent, across the cracks it still holds
        q = rim[k]; d = (q - g) / np.linalg.norm(q - g); out_ = min(np.linalg.norm(q - (a_ := RIM[j_]) - np.clip((q - a_) @ (b_ := RIM[(j_ + 1) % 12] - a_) / (b_ @ b_), 0, 1) * b_) for j_ in range(12)) < .4; p0 = np.array((q[0] - d[0] * .1, y(q) - r1.uniform(.12, .2), q[1] - d[1] * .1))
        if out_ and r1.random() < .9: L_ = r1.uniform(.35, 1.1); up_ = r1.uniform(.0, .55) if abs(q[0]) > 4.8 else -.10; iron([p0, p0 + (d[0] * (.1 + L_ * .4), .0, d[1] * (.1 + L_ * .4)), p0 + (d[0] * L_ + r1.normal(0, .08), up_ * L_, d[1] * L_ + r1.normal(0, .08))])
        elif not LO and not out_ and r1.random() < .3: iron([p0 + (0, .06, 0), p0 + (d[0] * .2, .075, d[1] * .2), p0 + (d[0] * .42, .05, d[1] * .42)], .014)
for k in range(150 if not LO else 0):  # chips along the cracks and round the rim
    c, d = SEED[r1.integers(12)], SEED[r1.integers(12)]
    if np.linalg.norm(c - d) > 5.5 or (c == d).all(): continue
    t = (c - d)[::-1] * (1, -1) / np.linalg.norm(c - d); q = wob((c + d) / 2 + t * r1.uniform(-2.2, 2.2), .55) + r1.normal(0, .12, 2); w = .03 + .10 * r1.random() ** 3; lump(R_, r1, (q[0], gt(*q) + .03 + w * .3, q[1]), (w, w * .5, w * .8), tint='#d6d2ca', n=8)
for k in range(9 if not LO else 0): q = (r1.uniform(-5, 5), r1.uniform(4.2, 8.0)); w = r1.uniform(.7, 1.5); g_ = f'weed{k % 4}'; c_ = SC[g_]; R_.quad((q[0], gt(*q) + .085, q[1]), w, w * (c_[3] - c_[1]) / (c_[2] - c_[0]) * 1.3, 'scards', list(c_), (-P2 + r1.normal(0, .03), r1.uniform(0, 6), 0), '#ffffff', 0., 1.)
def slabat(x, z, w, h, t, rot, tint='#e8e4dc'):  # broken block with one cast face left on it
    y = float(gy(84 + x, np.clip(6 + z, -140, 100))) - 1.9; k = 4 if not LO else 1; Q = Mesh('q'); n = 12 if not LO else 7; a = np.arange(n) * 6.283 / n + r.uniform(-.2, .2, n); q = r.uniform(.72, 1.08, n); O = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6 * w / 2 * q, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 * h / 2 * q], 1); u0 = np.array((84 + x, 20 + z)); A = [(p[0], 0, p[1]) for p in O]; m = [(p[0] * r.uniform(.9, 1.12), -t * .5, p[1] * r.uniform(.9, 1.12)) for p in O]; B = [(p[0] * r.uniform(.8, 1.), -t, p[1] * r.uniform(.8, 1.)) for p in O]
    Q.add([*A], [list(range(n))[::-1]], 'rwall', CON, uv=[[tuple((O[i] + u0) / 3) for i in range(n)][::-1]]); V = [*A, *m, *B]; F = [[k_ * n + i, k_ * n + (i + 1) % n, k_ * n + n + (i + 1) % n, k_ * n + n + i] for k_ in range(2) for i in range(n)] + [[2 * n + i for i in range(n)]]; Q.add(V, F, 'rwall', tint, uv=[[((V[v][0] + V[v][2]) / 3 + BR, V[v][1] / 3) for v in f] for f in F], ang=25)
    for i in range(6 if not LO else 0): p = np.array(m[int(r.integers(n))]); d = p / (np.linalg.norm(p) + 1e-6); n0 = len(Q.parts['rwall']); Q.tube([p * .9, p + d * .4, p + d * .8 + r.normal(0, .2, 3)], .022, 5, 'rwall', RST); q_ = Q.parts['rwall']; q_[n0:] = [(*t_[:2], np.tile([[BR + 200., 0.]], (3, 1)), *t_[3:]) for t_ in q_[n0:]]
    turn(R_, Q, (x, y + abs(math.sin(rot[0])) * h * .32 + abs(math.sin(rot[2])) * w * .32 + t * .35, z), rot)
for i in range(16 if not LO else 7):  # the great pieces: none stands where somebody has to walk
    s = 1 if i % 2 else -1; x = s * r.uniform(8.6, 15.6); z = -9 + 21 * ((i * .618) % 1); slabat(x, z, r.uniform(2.6, 5.2), r.uniform(2.4, 4.6), r.uniform(.7, 1.5), (r.uniform(-.55, .55), r.uniform(0, 6), r.uniform(-.5, .5) - s * .15))
for i in range(150 if not LO else 22):
    s = 1 if r.random() < .5 else -1; x = s * (6.5 + 11.2 * r.random() ** .7); z = r.uniform(-12, 15) ; q = (.12 + .75 * r.random() ** 3) * (1.6 if LO else 1); lump(R_, r, (x, float(gy(84 + x, 6 + z)) - 1.9 + q * .3, z), (q, q * r.uniform(.5, .9), q * r.uniform(.6, 1.2)), tint=('#ece8e0', '#d6d2ca', '#bdb9b2')[i % 3])
zt = ground_tris(64, 104, -8, 22) - C - (0, .12, 0); wd = R_.parts.pop('scards', None); shade(R_, zt, dist=2.2)
if wd: R_.parts['scards'] = wd; R_.ao['scards'] = np.ones((len(wd), 3))
S_.append(R_)
NK.LO = LO
# ---- what stands: long runs of wall, the ends of it beside the gap, the drain, what hangs on it
A_, B_ = Mesh('west'), Mesh('east'); ys = [-4, 0, 1.2, 2, 2.6, 4, 7, 12, 20, 30, 40] if not LO else [-4, 2, 8, 24, 40]
def run_(M, a, b, y0=-4., step=6.):
    xs = np.unique(np.concatenate([[a, b], np.arange(math.ceil(a / step) * step, b, step)])); Y = sorted({y0} | {y for y in ys if y > y0}); grd(M, [[front(x, y) for x in xs] for y in Y], 'rwall', (0, 0, 1), uv=WM); grd(M, [[back(x, y) for x in xs] for y in Y if y > -5], 'rwall', (0, 0, -1), uv=lambda p: (p[0] + 1.5, p[1])); grd(M, [[(x, 40, z) for x in xs] for z in (2, 6, FRONT + .95)], 'rwall', (0, 1, 0), uv=lambda p: (p[0], p[2]))
st = 6. if not LO else 18.
run_(A_, -200, -1.9, step=st); run_(A_, -1.9, 1.9, 4.9, st); run_(A_, 1.9, 33, step=st); run_(B_, 33, 66, step=st); run_(B_, 102, 220, step=st)
for x, s in ((-1.9, 1), (1.9, -1)): grd(A_, [[(x, y, z) for z in (4, 6, 8, 10)] for y in (.5, 2, 3.4, 4.9)], 'rwall', (s, 0, 0), '#c8c8c4', lambda p: (p[2], p[1]))
grd(A_, [[(x, 4.9, z) for z in (4, 7, FRONT + float(lean(4.9)))] for x in (-1.9, 0, 1.9)], 'rwall', (0, -1, 0), '#b8b8b4', lambda p: (p[0], p[2])); grd(A_, [[(x, y, 4.0) for x in (-1.9, 0, 1.9)] for y in (.5, 2.8, 4.9)], 'rwall', (0, 0, 1), '#8a8c8c', lambda p: (p[0], p[1]))
for x, i, s in ((66., 0, 1), (102., 6, -1)):  # torn ends: always there, seen only when the piece between them is gone
    G = []; m = 26 if not LO else 7
    for y in np.linspace(0, 40, m):
        q = []
        for w in np.linspace(0, 1, 9 if not LO else 4): z = 2 + (FRONT + float(lean(y)) - 2) * w; e = ej(i, y, 1) * (1 - w) + ej(i, y, 0) * w; h = .7 * (float(fb(z * .8 + 3, y * .8 + i)) + .4 * float(fb(z * 2.9, y * 2.7)) - .25) * math.sin(math.pi * w) ** .5; q.append((x + e - s * (h + .02), y, z))
        G.append(q)
    grd(B_, G, 'rwall', (s, 0, 0), '#e2ded6', lambda p: (p[2], p[1]), 30, True)
    for b in range(46 if not LO else 6): y, z = r.uniform(3, 39), r.uniform(2.6, 9.6); L_ = r.uniform(.4, 1.5); P = np.array((x - s * .5, y, z)); n0 = len(B_.parts['rwall']); B_.tube([P, P + (s * (L_ * .6 + .5), 0, 0), P + (s * (L_ + .5), r.normal(0, .3), r.normal(0, .3))], .024 if not LO else .04, 5 if not LO else 3, 'rwall', RST); q_ = B_.parts['rwall']; q_[n0:] = [(*t_[:2], np.tile([[BR + 200., 0.]], (3, 1)), *t_[3:]) for t_ in q_[n0:]]
for M, x in ((A_, -40), (A_, 2), (B_, 42)):  # the lights' seats and the pipe their current comes up in
    M.b2((x - .55, 39.86, 9.6), (x + .55, 40.05, 11.75), 'steel', GAL, .01); LO or [M.strut((x + s * .45, 39.86, 11.7), (x + s * .45, 38.6, FRONT + float(lean(38.6))), .07, .07, 'steel', GAL) for s in (-1, 1)]
    if not LO: M.tube(fillet([(x + .3, 40.04, 10.6), (x + .3, 40.10, 6.6)], .1), .05, 6, 'coat', '#2c2f32')
A_.tube([(x, 40.10, 6.6) for x in (-42.4, 0, 33)], .06, 6 if not LO else 4, 'coat', '#2c2f32', caps=False); B_.tube([(x, 40.10, 6.6) for x in (33, 42.4)], .06, 6 if not LO else 4, 'coat', '#2c2f32')
for k, x in enumerate((-44.35, -44.0, -43.65) if not LO else (-44.,)): Y = np.array([40.12, 40.12, 39, 22, 3.2]); A_.tube([(x, 40.12, 6.7), (x, 40.12, 11.08)] + [(x, y, FRONT + float(lean(y)) + .07) for y in (39.6, 22, 3, 1.6)], .055, 6 if not LO else 4, 'steel', GAL)
if not LO: [A_.b2((-44.55, y - .04, FRONT + float(lean(y))), (-43.45, y + .04, FRONT + float(lean(y)) + .13), 'steel', '#767d80', .006) for y in np.arange(3, 39, 3.)]
for i in range(18 if not LO else 0):  # weep pipes on a line, and what has run out of them
    x = -57 + i * 9; M = A_ if x < 33 else B_
    if 66 < x < 102: continue
    z = FRONT + float(lean(11.2)); M.cyl((x, 11.2, z - .1), (x, 11.12, z + .24), .11, 12, 'steel', RST, r2=.11); M.cyl((x, 11.121, z + .235), (x, 11.12, z + .243), .085, 12, 'coat', '#1c1f20'); card_(M, (x + .1, 9.0, FRONT + float(lean(9.0)) + .03), 1.2, f'rust{i % 3}', (.026, 0, 0), h=4.4); card_(M, (x - .2, 7.4, FRONT + float(lean(7.4)) + .035), 1.7, f'drip{i % 3}', (.026, 0, 0), h=7.6)
for i in (0, 1): l = LD[f'gt{i}']; p = l['p']; flood(B_, p, l['t'], 'wall', 1.3, .7); B_.strut((p[0], p[1] - .6, FRONT + .2), (p[0], p[1] - .6, p[2]), .16, .16, 'steel', GAL); B_.b2((p[0] - .3, p[1] - 1., FRONT + .3), (p[0] + .3, p[1] - .2, FRONT + .42), 'steel', GAL, .01); LO or B_.tube([(p[0] + .1, p[1] - .6, FRONT + .45)] + [(p[0] + .1, y, FRONT + float(lean(y)) + .05) for y in (17.4, 28, 39.8)], .04, 6, 'steel', GAL)
for M in (A_, B_):
    M.ao = {m: np.array([[min(1., .5 + .5 * float(sm(1.0, 4.4, p[1]))) if m == 'rwall' else 1. for p in t[0]] for t in q]) for m, q in M.parts.items()}
W.ao = {m: np.array([[min(1., .5 + .5 * float(sm(1.0, 4.4, p[1]))) for p in t[0]] for t in q]) for m, q in W.parts.items()}
out('rwall', [A_, B_, W]); out('rslabs', S_)
