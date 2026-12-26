# The end of the wet passage, and the shell of the white room with its round doorway and its slot. Run as said in wh_kit.py
from wh_kit import *
S = []
def begin(n): M = Mesh(n); S.append(M); return M
C0, R0 = '#ffffff', 29.7
# ---------------- the passage: x -2..2, z 30.6..46, 4 m high. One material turns from wet concrete to white (art_white.js), so pipes and brackets are of it as well
W = begin('way'); F = begin('way_floor'); P_ = 'pass13'; Zb = [45.9, 43.2, 40.5, 37.8, 35.1, 32.4]
for s, sd in ((-1, 'w'), (1, 'e')):
    wall(W, sd, s * 2., 30.6, 46., 4., [], P_, C0, 0, 0, .8, reveal=False); onwall(W, sd, s * 2., 30.6, 46, 0, .16, 0, .07, P_, '#c8c8c8', .03)
    for z in Zb: onwall(W, sd, s * 2., z - .16, z + .16, 0, 4., 0, .12, P_, '#e6e6e6', .035)
    for z in np.arange(31.8, 46, 1.35): hi and [W.lathe([(.022, -.004), (.018, .004), (.001, .005)], 8, P_, '#6a6a6a', (s * (1.997), y, z), (0, 0, s * P2)) for y in (.8, 2.2, 3.4)]  # holes the shuttering was held by
ceil(W, -2, 2, 30.6, 46, 4., P_, C0, .8); [W.b2((-2, 3.82, z - .16), (2, 4., z + .16), P_, '#e6e6e6', .03) for z in Zb]
for x, y, r_, t in ((-1.72, 3.52, .085, '#b8b8b4'), (-1.72, 3.28, .05, '#a8b0b0'), (-1.74, 3.12, .03, '#8a6a5a')):
    W.cyl((x, y, 30.7), (x, y, 46), r_, 14, P_, t); [W.cyl((x, y, z - .05), (x, y, z + .05), r_ * 1.35, 14, P_, t) for z in np.arange(31.4, 46, 2.7)]; [W.strut((x - .3, y - r_ - .01, z), (x + .1, y - r_ - .01, z), .04, .03, P_, '#7a7a7a') for z in np.arange(32.3, 46, 1.35 if hi else 2.7)]
for i in range(5 if hi else 2): W.hang((1.52 + .07 * i, 3.62, 30.7), (1.52 + .07 * i, 3.60, 46), .015, .017, 12, mat=P_, tint=('#4a4a4a', '#6a6a6a', '#3a3a3a')[i % 3])
[W.strut((1.42, 3.59, z), (2., 3.59, z), .05, .025, P_, '#8a8a8a') for z in np.arange(31.5, 46, 1.35)]
for z in np.arange(45.6, 30.8, -.5): F.b2((-1.86, -.02, z - .23), (-1.62, .012, z + .23), P_, '#5a5a5a', .004); hi and [F.b2((-1.84, .006, z - .21 + .07 * i), (-1.64, .016, z - .185 + .07 * i), P_, '#2a2a2a', 0) for i in range(6)]
F.add(*(lambda n, X, Z: (np.array([(x, .008 * np.sin(x * 2.1 + z) * 0, z) for z in Z for x in X]), [[j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1] for j in range(len(Z) - 1) for i in range(n - 1)]))(6, np.linspace(-2, 2, 6), np.linspace(30.6, 46, 18)), P_, '#d8d8d8')
for x, y, z, s in ((-1.9, 3.2, 42, 1), (1.9, 3.2, 34, -1)):  # bulkhead lamps
    Q = Mesh('l'); Q.b2((-.13, -.18, 0), (.13, .18, .05), P_, '#8a8c8c', .02); lit(Q, 'pass', lambda q: q.lathe([(.001, .13), (.07, .115), (.10, .05), (.10, 0)], 14, 'coat', '#ffffff', (0, 0, .05), (P2, 0, 0)), '#f1f6ff', .8); [Q.tube([(.115 * np.cos(a), .115 * np.sin(a), .04), (.08 * np.cos(a), .08 * np.sin(a), .17), (.0, .0, .195)], .007, 5, P_, '#5a5c5c') for a in np.arange(8) * np.pi / 4]; Q.lathe([(.115, 0), (.125, .02), (.115, .04)], 16, P_, '#7a7c7c', (0, 0, .05), (P2, 0, 0)); W.merge(Q, (x - s * .1, y, z), s * P2); W.cyl((x - s * .08, y + .18, z), (x - s * .08, 3.98, z), .016, 7, P_, '#7a7a7a')
# the way they came: a steel leaf, shut
W.b2((-2, 0, 45.8), (2, 4, 46), P_, '#d0d0d0', .01); W.b2((-.75, 0, 45.72), (.75, 2.3, 45.8), P_, '#5a6664', .02); [W.b2((a, 0, 45.66), (c, d, 45.82), P_, '#6a7472', .015) for a, c, d in ((-.87, -.75, 2.42), (.75, .87, 2.42))]; W.b2((-.87, 2.3, 45.66), (.87, 2.42, 45.82), P_, '#6a7472', .015); W.lathe([(.16, 0), (.18, .015), (.16, .03)], 22, P_, '#8a9290', (.1, 1.15, 45.62), (P2, 0, 0)); [W.strut((.1, 1.15, 45.61), (.1 + .16 * np.cos(a), 1.15 + .16 * np.sin(a), 45.61), .02, .02, P_, '#8a9290') for a in (0, 2.09, 4.19)]
# ---------------- a plate with a round hole, 1.3 m in radius, on either side of the doorway
def plate(M, z, sgn, X, H, mat, bend=False, n=64 if hi else 32):  # sgn +1: looks to +z
    A = np.arange(n) * 2 * np.pi / n + np.pi / n; I = [(1.3 * np.sin(a), 1.3 - 1.3 * np.cos(a)) for a in A]; O = []
    for a in A: dx, dy = np.sin(a), -np.cos(a); t = min(X / abs(dx) if abs(dx) > 1e-6 else 99, (H - 1.3) / dy if dy > 1e-6 else 99, 1.3 / -dy if dy < -1e-6 else 99); O.append((dx * t, 1.3 + dy * t))
    q = lambda x, y, k: (R0 * np.sin(x / R0), max(0, y), R0 * np.cos(x / R0)) if bend else (x, max(0, y), z)
    V = [q(x, y, 0) for x, y in I] + [q(x, y, 1) for x, y in O]; F_ = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]; F_ = F_ if sgn < 0 else [f[::-1] for f in F_]
    c = [q(sx * X, y, 1) for sx in (-1, 1) for y in (0, H)]; b = len(V); V += c  # the four corners the rays leave out
    for j, (sx, y) in enumerate(((-1, 0), (-1, H), (1, 0), (1, H))):
        L_ = [(np.hypot(O[i][0] - sx * X, O[i][1] - y), i) for i in range(n)]; side_ = [i for _, i in sorted(L_) if abs(O[i][0] - sx * X) < 1e-6][:1]; top_ = [i for _, i in sorted(L_) if abs(O[i][1] - y) < 1e-6][:1]
        if side_ and top_ and side_ != top_: f = [n + side_[0], n + top_[0], b + j]; p = np.array([V[i] for i in f]); nn = np.cross(p[1] - p[0], p[2] - p[0]); F_.append(f if nn[2] * (1 if not bend else 1) * sgn > 0 else f[::-1])
    M.add(np.array(V), F_, mat, C0, uv=lambda v, _: np.array([v[0], v[1]]) / TILE[mat], ang=20)
def tube_in(M, r_, z0, z1, mat, tint=C0, n=64 if hi else 32):  # inside of a pipe
    A = np.linspace(0, 2 * np.pi, n + 1); V = [(r_ * np.sin(a), 1.3 - r_ * np.cos(a), z) for z in (z0, z1) for a in A]; M.add(np.array(V), [[i, n + 1 + i, n + 2 + i, i + 1][::-1 if z1 < z0 else 1] for i in range(n)], mat, tint, ang=50)
    return V
plate(W, 30.6, 1, 2., 4., P_); D = begin('blank_door')
for a, b, r_, c in ((30.6, 30.47, 1.3, C0), (30.47, 30.13, 1.38, '#b8babc'), (30.13, 29.62, 1.3, C0)): tube_in(D, r_, a, b, 'plaster', c)
for z, s in ((30.47, -1), (30.13, 1)): A = np.linspace(0, 2 * np.pi, 49); D.add(np.array([(r_ * np.sin(a), 1.3 - r_ * np.cos(a), z) for r_ in (1.3, 1.38) for a in A]), [[i, i + 1, 50 + i, 49 + i][::-s] for i in range(48)], 'plaster', '#d0d2d2')
# ---------------- the shell: floor ring, a hollow where floor and wall meet, wall, roof; all round but for the doorway
B = begin('blank_shell'); nA = 96 if hi else 48; dA = 2 * np.pi / nA; XD = R0 * dA
def prof(a):
    d = abs((a + np.pi) % (2 * np.pi) - np.pi); c = .9 * float(np.clip((d - dA) / (3 * dA), 0, 1)); T_ = np.linspace(0, P2, 7 if hi else 4); P = [(25.6, 0), (27.4, 0), (R0 - .95, 0)] + [(R0 - c + c * np.sin(t), c - c * np.cos(t)) for t in T_] + [(R0, y) for y in (2., 4., 7., 10.)] + [(R0 * np.cos(t), 10. + 4.5 * np.sin(t)) for t in np.linspace(0, P2, 13 if hi else 8)[1:]]; return P
Pr = [prof(i * dA) for i in range(nA)]; nP = len(Pr[0]); V, U = [], []; s_ = [0]
for a, b in zip(Pr[nA // 2][:-1], Pr[nA // 2][1:]): s_.append(s_[-1] + np.hypot(b[0] - a[0], b[1] - a[1]))
for i in range(nA): V += [(r_ * np.sin(i * dA), y, r_ * np.cos(i * dA)) for r_, y in Pr[i]]
i4 = [k for k, (r_, y) in enumerate(Pr[nA // 2]) if y == 4.][0]
for part in ('floor', 'wall'):
    Fc, Uv = [], []
    for i in range(nA):
        j = (i + 1) % nA
        for k in range(nP - 1):
            if (k < 2) != (part == 'floor'): continue
            if part == 'wall' and (i == 0 or j == 0) and k < i4: continue  # the doorway's plate stands here
            f = [i * nP + k, j * nP + k, j * nP + k + 1, i * nP + k + 1]; Fc.append(f[::-1] if 1 else f); u = [(i * dA * R0, s_[k]), ((i + 1) * dA * R0, s_[k]), ((i + 1) * dA * R0, s_[k + 1]), (i * dA * R0, s_[k + 1])]; Uv.append([(a / TILE['plaster'], b / TILE['plaster']) if part == 'floor' else (a, b - s_[2]) for a, b in u][::-1])
    Vv = np.array(V); n0 = np.cross(Vv[Fc[0][1]] - Vv[Fc[0][0]], Vv[Fc[0][2]] - Vv[Fc[0][0]]); c0 = Vv[Fc[0]].mean(0); want = np.array([0, 7., 0]) - c0
    if n0 @ want < 0: Fc = [f[::-1] for f in Fc]; Uv = [u[::-1] for u in Uv]
    (F if 0 else B if part == 'wall' else begin('blank_ring')).add(Vv, Fc, 'shell' if part == 'wall' else 'plaster', C0, uv=Uv, ang=60)
Q = Mesh('p'); plate(Q, R0, -1, XD, 4., 'shell', True); B.merge(Q)
fl_ = Mesh('f'); fl_.add(np.array([(-XD, 0, R0 - .95), (XD, 0, R0 - .95), (XD, 0, R0 + .02), (-XD, 0, R0 + .02)]), [[3, 2, 1, 0]], 'plaster'); [S[k].merge(fl_) for k in range(len(S)) if S[k].name == 'blank_ring']
B.b2((-29.72, .30, -.33), (-29.50, .80, -.25), 'plaster', '#dcdede', .012); B.b2((-29.72, .30, .25), (-29.50, .80, .33), 'plaster', '#dcdede', .012); B.b2((-29.72, .74, -.33), (-29.50, .82, .33), 'plaster', '#dcdede', .012); B.b2((-29.72, .28, -.33), (-29.50, .37, .33), 'plaster', '#dcdede', .012); B.b2((-29.72, .37, -.25), (-29.66, .74, .25), 'dark', '#0c0d0e', 0)
out13('white', S, bake=['way', 'way_floor', 'blank_door'], rays=24, dist=1.4, ground=None)
