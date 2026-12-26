"""Surface kit for the Unreal cars. A car's outer skin is one smooth mathematical body (class Skin in ue_car_*.py): fields blended with
curvature-continuous fillets. The skin is meshed finely, cut along shut lines measured on the surface, and every cut edge is rolled over and
folded back like pressed sheet metal. Normals come from the body itself, not from the triangles, so highlights run true.
Axes: x left, y up, z forward, metres, wheels on y 0 (as city_lib.py). Needs: pip install --target $UECAR_PY pyfqmr (MIT)."""
import os, sys, functools
import numpy as np
sys.path.insert(0, os.environ.get('UECAR_PY', '/tmp/claude-0/s/231039325608/scratchpad/carwork/py'))
from scipy.interpolate import BSpline, CubicSpline
import pyfqmr
WORK = os.environ.get('UECAR_WORK', '/tmp/claude-0/s/231039325608/scratchpad/carwork')
PI = np.pi
# ---------------------------------------------------------------- numbers
def smax(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h * h * h * k / 6
def smin(a, b, k): return -smax(-a, -b, k)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * t * (t * (6 * t - 15) + 10)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
class Crv:
    """smooth curve y(t) led by control points (cubic B-spline, so no overshoot), straight on past its ends"""
    def __init__(s, pts, n=90):
        p = np.array(pts, float); p = p[np.argsort(p[:, 0])]; k = min(3, len(p) - 1); m = len(p); kn = np.concatenate([[0] * k, np.linspace(0, 1, m - k + 1), [1] * k]); q = BSpline(kn, p, k)(np.linspace(0, 1, 3000)); s.a, s.b = q[0, 0], q[-1, 0]
        t = np.linspace(s.a, s.b, n); s.c = CubicSpline(t, np.interp(t, q[:, 0], q[:, 1])); s.d = s.c.derivative()
    def __call__(s, t): t = np.asarray(t, float); u = np.clip(t, s.a, s.b); r = s.c(u); o = t != u; return r + np.where(o, s.d(u) * (t - u), 0) if np.any(o) else r
    def slope(s, t): return s.d(np.clip(t, s.a, s.b))
_K = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1.]])
def grad(f, P, h=6e-4):  # four corners of a small tetrahedron
    G = np.zeros_like(P)
    for k in _K: G += k * f(P + k * h)[:, None]
    return G / (4 * h)
def onto(f, P, it=3):
    for _ in range(it): g = grad(f, P); P = P - g * (f(P) / np.maximum((g * g).sum(1), 1e-6))[:, None]
    return P
# ---------------------------------------------------------------- triangle meshes: V (n,3), T (m,3)
def compact(V, T, *A):
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; u, inv = np.unique(T, return_inverse=True); r = (V[u], inv.reshape(-1, 3)); return r + tuple(a[u] for a in A)
def weld(V, T, tol=1e-5):
    _, ix, inv = np.unique(np.round(V / tol).astype(np.int64), axis=0, return_index=True, return_inverse=True); return compact(V[ix], inv.ravel()[T])
def loops(T):
    """boundary loops, in the direction of their triangles"""
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); n = T.max() + 1 if len(T) else 0; k = E[:, 0].astype(np.int64) * n + E[:, 1]; r = E[:, 1].astype(np.int64) * n + E[:, 0]; B = E[~np.isin(k, r)]; nx = {}
    for a, b in B: nx.setdefault(int(a), []).append(int(b))
    out = []
    while nx:
        a = next(iter(nx)); L = [a]; c = a
        while True:
            q = nx.get(c)
            if not q: break
            b = q.pop(); q or nx.pop(c, None)
            if b == a: break
            L.append(b); c = b
        len(L) > 2 and out.append(L)
    return out
def pieces(T, n):
    """label of the connected piece of each vertex"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    i = np.concatenate([T[:, 0], T[:, 1]]); j = np.concatenate([T[:, 1], T[:, 2]]); return cc(coo_matrix((np.ones(len(i), 'i1'), (i, j)), (n, n)), directed=False)[1]
def tri_area(V, T): return np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2
def quads(nu, nv, cu=False, cv=False, flip=False):
    """triangles of a grid of nu x nv points (row major)"""
    I, J = np.meshgrid(np.arange(nu - (not cu)), np.arange(nv - (not cv)), indexing='ij'); I, J = I.ravel(), J.ravel(); a, b, c, d = I * nv + J, ((I + 1) % nu) * nv + J, ((I + 1) % nu) * nv + (J + 1) % nv, I * nv + (J + 1) % nv
    T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); return T[:, ::-1] if flip else T
# ---------------------------------------------------------------- the fine skin
def base_grid(F, cyc, zf, zr, half, name, step=.0085, y0=.55):
    """whole outer skin of field F as a closed fine mesh, seen from the line x 0, y cyc, zr..zf; `half` = (half width, half height)"""
    path = f'{WORK}/{name}.npz'
    if os.path.exists(path): q = np.load(path); return q['V'], q['T']
    th = np.linspace(-PI / 2, PI / 2, int(PI / 2 * (half[0] + half[1]) / step)); nz = int((zf - zr) / step); L = [(0, z, 0.) for z in np.linspace(zr, zf, nz)]
    def cap(z0, zd):  # directions over a flat end: along the side, then across it
        a = [(half[0], d) for d in np.linspace(0, zd, int(zd / step))[1:]] + [(r, zd) for r in np.linspace(half[0], 0, int(half[0] / step))[1:]]; return [np.arctan2(d, r) for r, d in a]
    rows = [(zr, -p) for p in cap(zr, .33)][::-1] + [(z, 0.) for _, z, _ in L] + [(zf, p) for p in cap(zf, .33)]; zc = np.array([r[0] for r in rows]); ps = np.array([r[1] for r in rows]); nr, nt = len(rows), len(th)
    Z, H = np.meshgrid(np.arange(nr), np.arange(nt), indexing='ij'); org = np.stack([np.zeros(nr * nt), np.full(nr * nt, cyc), zc[Z.ravel()]], 1); p = ps[Z.ravel()]; t = th[H.ravel()]
    # spread the angles so the points sit evenly on a box of the car's shape
    w, h = half; per = np.tan(t * .999) ; ang = np.arctan2(np.sin(t) * h * 1.15, np.cos(t) * w); D = np.stack([np.cos(ang) * np.cos(p), np.sin(ang) * np.cos(p), np.sin(p)], 1); D[np.abs(D) < 1e-12] = 0
    k = 6; ci, cj = np.unique(np.r_[np.arange(0, nr, k), nr - 1]), np.unique(np.r_[np.arange(0, nt, k), nt - 1]); sub = (ci[:, None] * nt + cj[None]).ravel(); O, Q = org[sub], D[sub]; lo, hi = np.zeros(len(sub)), np.full(len(sub), 1.7)
    for _ in range(16): m = (lo + hi) / 2; ins = F(O + Q * m[:, None]) < 0; lo = np.where(ins, m, lo); hi = np.where(ins, hi, m)
    from scipy.interpolate import RegularGridInterpolator as RG
    r = RG((ci, cj), ((lo + hi) / 2).reshape(len(ci), len(cj)))(np.stack([Z.ravel(), H.ravel()], 1))
    for _ in range(9):  # along the ray
        f0 = F(org + D * r[:, None]); d = (F(org + D * (r + 1e-3)[:, None]) - f0) / 1e-3; r = np.clip(r - np.clip(f0 / np.maximum(d, .25), -.03, .03), .05, 1.7)
    V = org + D * r[:, None]; V[:, 0] = np.abs(V[:, 0]); V[H.ravel() == 0, 0] = 0; V[H.ravel() == nt - 1, 0] = 0; T = quads(nr, nt); mp = np.arange(nr * nt)
    for i in range(nr):  # the rays crowd together at the middle of each end: use fewer of them there
        d = np.linalg.norm(V[i * nt + nt // 2 + 1] - V[i * nt + nt // 2]); k = 1
        while d * k < step * .4 and k < nt: k *= 2
        if k > 1: j = np.arange(nt); q = np.minimum(np.round(j / k).astype(int) * k, nt - 1); q[-1] = nt - 1; mp[i * nt + j] = i * nt + q
    V, T = compact(V, mp[T]); V, T = weld(V, T, 2e-5); n = len(V); M = V * (-1, 1, 1); V = np.concatenate([V, M]); T = np.concatenate([T, T[:, ::-1] + n]); V, T = weld(V, T, 2e-5)
    c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); g = grad(F, V[T].mean(1)); s = np.sign(np.median((c * g).sum(1))); T = T if s > 0 else T[:, ::-1]; np.savez(path, V=V.astype('f4'), T=T.astype('i4')); return V, T
# ---------------------------------------------------------------- cutting
_last = [None, None]
def skin_n(F, P):
    if _last[0] is not P: _last[:] = [P, unit(grad(F, P))]
    return _last[1]
def surf_d(raws, P, F, h=8e-4, rad=.02, clampg=.12):
    """raws: fields of space, > 0 inside the piece. Gives the distance to the edge measured along the skin (rounded corners `rad`) and the way outwards"""
    n = skin_n(F, P); D = None; Gt = None
    for g in raws:
        v = g(P); G = grad(g, P, h); G = G - n * (G * n).sum(1)[:, None]; l = np.maximum(np.linalg.norm(G, axis=1), clampg); v = v / l; G = G / l[:, None]
        if D is None: D, Gt = v, G
        else:
            r = rad; hh = np.maximum(r - np.abs(D - v), 0) / r; w = np.where(D < v, 1 - hh * hh * .5, hh * hh * .5); D = np.minimum(D, v) - hh ** 3 * r / 6; Gt = Gt * w[:, None] + G * (1 - w)[:, None]
    return D, unit(-Gt), n
def cut(V, T, dfun, F, off=0., snap=.33, seed=None):
    """keeps the part of the mesh where the distance is above `off`; the edge lies exactly on it"""
    d = dfun(V)[0] - off; near = np.abs(d[T]).min(1) < .05; keepT = (d[T] > 0).any(1); T = T[keepT]; V, T, d = compact(V, T, d)
    e = np.full(len(V), 1e9); L = np.linalg.norm(V[T] - V[np.roll(T, -1, 1)], axis=2)
    for i in range(3): np.minimum.at(e, T[:, i], L[:, i]); np.minimum.at(e, T[:, (i + 1) % 3], L[:, i])
    s = np.where(np.abs(d) < snap * e)[0]
    if len(s):
        P = V[s]
        for _ in range(3): q, o, _n = dfun(P); P = onto(F, P + o * np.clip(q - off, -.006, .006)[:, None], 1)
        V = V.copy(); V[s] = P; d[s] = 0
    sg = np.sign(d); a = sg[T]; full = (a >= 0).all(1) & (a > 0).any(1); mix = (a > 0).any(1) & (a < 0).any(1); M = T[mix]; new = [T[full]]
    if len(M):
        E = np.concatenate([M[:, [0, 1]], M[:, [1, 2]], M[:, [2, 0]]]); x = sg[E[:, 0]] * sg[E[:, 1]] < 0; K = np.sort(E, 1); key = K[:, 0].astype(np.int64) * len(V) + K[:, 1]; uk = np.unique(key[x]); A, B = (uk // len(V)).astype(int), (uk % len(V)).astype(int); t = d[A] / (d[A] - d[B]); P = V[A] + (V[B] - V[A]) * t[:, None]
        for _ in range(3): q, o, _n = dfun(P); P = onto(F, P + o * np.clip(q - off, -.004, .004)[:, None], 1)
        n0 = len(V); V = np.concatenate([V, P]); mid = np.where(x, n0 + np.searchsorted(uk, key), -1).reshape(3, -1).T; S = sg[M]
        for r in range(3):
            i, j, k = r, (r + 1) % 3, (r + 2) % 3; p, q, w = M[:, i], M[:, j], M[:, k]; mij, mjk, mki = mid[:, i], mid[:, j], mid[:, k]
            c = (S[:, i] > 0) & (S[:, j] < 0) & (S[:, k] < 0); new.append(np.stack([p, mij, mki], 1)[c])
            c = (S[:, i] < 0) & (S[:, j] > 0) & (S[:, k] > 0); new += [np.stack([mij, q, w], 1)[c], np.stack([mij, w, mki], 1)[c]]
            c = (S[:, i] == 0) & (S[:, j] > 0) & (S[:, k] < 0); new.append(np.stack([p, q, mjk], 1)[c]); c = (S[:, i] == 0) & (S[:, j] < 0) & (S[:, k] > 0); new.append(np.stack([p, mjk, w], 1)[c])
    T = np.concatenate(new); return compact(V, T)
def biggest(V, T, k=1, amin=2e-4):
    l = pieces(T, len(V))[T[:, 0]]; A = np.bincount(l, tri_area(V, T)); ok = [i for i in np.argsort(-A)[:k] if A[i] > amin]; return [compact(V, T[l == i]) for i in ok]
def thin_edges(V, T, tol, longest=.09):
    """fewer points along the edges: none is moved further than tol"""
    mp = np.arange(len(V))
    for L in loops(T):
        A = list(L)  # first drop nicks: tiny steps that turn back on themselves
        for _ in range(4):
            Q = V[A]; e0, e1 = Q - np.roll(Q, 1, 0), np.roll(Q, -1, 0) - Q; l0, l1 = np.linalg.norm(e0, axis=1), np.linalg.norm(e1, axis=1); co = (e0 * e1).sum(1) / np.maximum(l0 * l1, 1e-12); bad = ((co < .35) & (np.minimum(l0, l1) < .0045)) | (l0 < 4e-4); bad[1:] &= ~bad[:-1]
            if not bad.any() or len(A) - bad.sum() < 12: break
            for i in np.where(bad)[0]: mp[A[i]] = A[i - 1]
            A = [q for q, b in zip(A, bad) if not b]
        L = A; P = V[L]; n = len(L); a = 0; b = int(np.argmax(((P - P[0]) ** 2).sum(1))); keep = {a, b}
        def dp(i, j):
            st = [(i, j)]
            while st:
                i, j = st.pop(); m = np.arange(i + 1, j)
                if len(m) == 0: continue
                p, q = P[i], P[j % n]; d = q - p; l = max(np.linalg.norm(d), 1e-9); e = np.linalg.norm(np.cross(P[m] - p, d), axis=1) / l; w = int(np.argmax(e))
                if e[w] > tol: w = m[w]
                elif l > longest: w = m[len(m) // 2]
                else: continue
                keep.add(int(w)); st += [(i, int(w)), (int(w), j)]
        dp(a, b); dp(b, n); K = np.array(sorted(keep)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]); tot = s[-1]
        for i in range(n):
            if i not in keep: dd = np.abs(s[K] - s[i]); dd = np.minimum(dd, tot - dd); mp[L[i]] = L[K[int(np.argmin(dd))]]
    while (mp[mp] != mp).any(): mp = mp[mp]
    return compact(V, mp[T])
def heal(V, T, F, lim=.55):
    """thin triangles that ended up lying against the skin are folded away into a neighbour"""
    for _ in range(12):
        c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); g = grad(F, V[T].mean(1)); bad = np.where((unit(c) * unit(g)).sum(1) < lim)[0]
        if not len(bad): break
        L = loops(T); B = np.zeros(len(V), bool); L and B.__setitem__(np.concatenate([np.array(l) for l in L]), True); mp = np.arange(len(V)); used = np.zeros(len(V), bool); done = 0
        for f in bad:
            t = T[f]; e = sorted(((np.linalg.norm(V[t[i]] - V[t[(i + 1) % 3]]), t[i], t[(i + 1) % 3]) for i in range(3)), key=lambda q: q[0])
            for l, a, b in e:
                if B[a]: a, b = b, a
                if B[a] or used[a] or used[b]: continue
                mp[a] = b; used[a] = used[b] = True; done += 1; break
        if not done: break
        V, T = compact(V, mp[T])
    return V, T
def fewer(V, T, F, n, tol=1.5e-4, longest=.09, agg=5):
    """same surface with about n triangles, more where it bends; edges kept"""
    v, t = thin_edges(V, T, tol, longest)
    if len(t) < 4: v, t = thin_edges(V, T, tol / 4, longest)
    V, T = v, t
    if n < len(T):
        c = V.mean(0); v, t = V, T
        for g in (agg, agg + 2, agg + 4, agg + 6, agg + 8):
            m = pyfqmr.Simplify(); m.setMesh((v - c) * 100, t.astype('i4')); m.simplify_mesh(target_count=max(int(n), 4), aggressiveness=g, preserve_border=True, verbose=0); v, t, _ = m.getMesh(); v = np.array(v) / 100 + c; t = np.array(t)
            if len(t) < max(n, 4) * 1.25: break
        B = set(np.concatenate([np.array(l) for l in loops(t)]).tolist()) if len(t) else set(); inn = np.array([i not in B for i in range(len(v))])
        if inn.any(): v[inn] = onto(F, v[inn], 2)
        V, T = heal(*compact(v, t), F)
    return V, T
def iso(V, T, g, lev):
    """points where the function g crosses `lev` on the mesh, put in order along the longest line"""
    d = g - lev; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); m = d[E[:, 0]] * d[E[:, 1]] < 0; E = np.unique(np.sort(E[m], 1), axis=0)
    if len(E) < 8: return np.zeros((0, 3))
    t = d[E[:, 0]] / (d[E[:, 0]] - d[E[:, 1]]); return V[E[:, 0]] + (V[E[:, 1]] - V[E[:, 0]]) * t[:, None]
def even(V, T, F, tol, step, bend=.30, least=.10, fold=False):
    """a light mesh of even, well shaped triangles on the same surface, finer where it bends: with normals from the body it shades without ripples"""
    from shapely.geometry import Polygon; from scipy.spatial import cKDTree; import triangle as tr
    ctr = V[T]; c = np.cross(ctr[:, 1] - ctr[:, 0], ctr[:, 2] - ctr[:, 0]); n = unit(c); a = unit(c.sum(0)); v, t = thin_edges(V, T, tol, step * 1.15)
    if len(t) < 4: v, t = thin_edges(V, T, tol / 4, step)
    if np.percentile(n @ a, 1) > .18: X = unit(np.cross((0, 1, 0), a)) if abs(a[1]) < .95 else np.array([1., 0, 0]); X = unit(X - a * (X @ a)); Y = np.cross(a, X); f = lambda P: np.c_[P @ X, P @ Y]
    else: e = np.sign(V[:, 2].mean()); f = lambda P: np.c_[np.arctan2(P[:, 0], e * P[:, 2] - 1.15) * 1.0, P[:, 1]]  # unrolled round the corner of the car
    for _ in range(7):  # an outline that would cross itself is kept closer
        L = [l for l in loops(t) if len(l) > 2]; W = [v[l] for l in L]; u = [f(w) for w in W]; A = [abs(Polygon(q).area) for q in u]; o = int(np.argmax(A)) if A else 0
        if A and Polygon(u[o], [q for i, q in enumerate(u) if i != o]).is_valid: break
        tol *= .6; v, t = thin_edges(V, T, tol, step)
    else: from shapely.validation import explain_validity as ev; print('  no clean outline', len(L), [round(q, 4) for q in A], ev(Polygon(u[o], [q for i, q in enumerate(u) if i != o])), V.min(0).round(2), V.max(0).round(2)); return fewer(V, T, F, 40, tol, step)
    vs, sg, hs, k = [], [], [], 0
    for i, q in enumerate(u):
        vs.append(q); m = len(q); sg += [(k + j, k + (j + 1) % m) for j in range(m)]; k += m
        if i != o: w = Polygon(q).buffer(0).representative_point(); hs.append((w.x, w.y))
    d = dict(vertices=np.concatenate(vs), segments=np.array(sg)); hs and d.update(holes=np.array(hs)); area = step * step * .433; tree = cKDTree(f(V)); B = np.concatenate(W); nb = len(B)
    def lift(q): dd, ii = tree.query(q, k=4); w = 1 / np.maximum(dd, 1e-6); w /= w.sum(1, keepdims=True); return onto(F, (V[ii] * w[..., None]).sum(1), 2)
    if hasattr(F, 'folds') and (least < .3 or fold):  # rows of points along the folds, one row on each side and one in the middle
        X_ = []; bd = cKDTree(np.concatenate([w + (np.roll(w, -1, 0) - w) * q for w in W for q in np.linspace(0, 1, 9)[:-1]])); vk = np.concatenate(W)
        for g, k, end in F.folds():
            gv = g(V); far = np.abs(gv) > 3 * k
            for lv in (-.55 * k, 0., .55 * k):
                I = iso(V, T, gv, lv); I = I[I[:, 2] * end > 1.0] if end else I
                if len(I) < 8: continue
                ax = 0 if np.ptp(I[:, 0]) > np.ptp(I[:, 2]) else 2; cells = np.round(I[:, ax] / (step * .62)); keep_ = [np.where(cells == c)[0][np.argmin(np.abs(I[cells == c, ax] - c * step * .62))] for c in np.unique(cells)]; X_.append(I[keep_])
        if X_:
            X_ = np.concatenate(X_); X_ = X_[bd.query(X_)[0] > step * .16]; ok = []
            for i, p in enumerate(X_):
                if not ok or np.linalg.norm(X_[ok] - p, axis=1).min() > min(.020, step * .2): ok.append(i)
            q = f(X_[ok]); d['vertices'] = np.concatenate([d['vertices'], q])
    r = tr.triangulate(d, f'pq12YYa{area:.7f}')
    for _ in range(2):
        q = r['vertices']; P = np.concatenate([B, lift(q[nb:])]) if len(q) > nb else B; N = unit(grad(F, P)); t = r['triangles']; an = np.arccos(np.clip(np.min([(N[t[:, i]] * N[t[:, (i + 1) % 3]]).sum(1) for i in range(3)], 0), -1, 1)); want = area * np.clip((bend / np.maximum(an, 1e-3)) ** 2, least, 1)
        if _ == 1 or (an < bend).all(): break
        r = tr.triangulate(dict(vertices=q, triangles=t, segments=d['segments'], triangle_max_area=want[:, None], **({'holes': d['holes']} if hs else {})), 'rpq12YYa')
    c = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); fl = (c * N[t].sum(1)).sum(1) < 0; t = np.where(fl[:, None], t[:, ::-1], t); return compact(P, t)
# ---------------------------------------------------------------- shaded meshes: every corner its own normal where it must be
class Geo:
    """V, N (per vertex, split where needed), U, T, C (r dirt, g wear, b shade)"""
    def __init__(s, V, T, N=None, U=None): s.V = np.asarray(V, float); s.T = np.asarray(T, int); s.N = N; s.U = U; s.C = None
    def copy(s): g = Geo(s.V.copy(), s.T.copy(), None if s.N is None else s.N.copy(), None if s.U is None else s.U.copy()); g.C = None if s.C is None else s.C.copy(); return g
    def move(s, at=(0, 0, 0), R=None):
        if R is not None: s.V = s.V @ R.T; s.N = None if s.N is None else s.N @ R.T
        s.V = s.V + np.asarray(at, float); return s
    def mirror(s): s.V = s.V * (-1, 1, 1); s.N = s.N * (-1, 1, 1); s.T = s.T[:, ::-1]; return s
    def flip(s): s.T = s.T[:, ::-1]; s.N = -s.N; return s
def join(G):
    G = [g for g in G if g is not None and len(g.T)]; n = np.cumsum([0] + [len(g.V) for g in G]); r = Geo(np.concatenate([g.V for g in G]), np.concatenate([g.T + k for g, k in zip(G, n)]), np.concatenate([g.N for g in G]), np.concatenate([g.U for g in G]) if all(g.U is not None for g in G) else None)
    if all(g.C is not None for g in G): r.C = np.concatenate([g.C for g in G])
    return r
def smooth_N(V, T, ang=40):
    """splits the mesh where faces meet at more than `ang`, area weighted normals elsewhere"""
    c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fn = unit(c); a = np.linalg.norm(c, axis=1); m = len(T); vi = T.ravel(); fi = np.repeat(np.arange(m), 3); o = np.argsort(vi, kind='stable'); vi_, fi_ = vi[o], fi[o]; st = np.searchsorted(vi_, np.arange(len(V))); cnt = np.bincount(vi, minlength=len(V)); co = np.cos(np.radians(ang)); N = np.zeros((3 * m, 3)); mx = cnt.max() if len(cnt) else 0
    e1 = unit(V[T[:, [1, 2, 0]]] - V[T]); e2 = unit(V[T[:, [2, 0, 1]]] - V[T]); an = np.arccos(np.clip((e1 * e2).sum(2), -1, 1)).ravel()[o]
    for k in range(mx):  # k-th neighbour of each corner
        ok = cnt[vi] > k; j = st[vi[ok]] + k; f = fi_[j]; s = (fn[f] * fn[fi[ok]]).sum(1) > co; N[ok] += fn[f] * (an[j] * s)[:, None]
    N = unit(N); key = np.concatenate([vi[:, None], np.round(N * 500).astype(int)], 1); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); return Geo(V[vi[ix]], inv.ravel().reshape(-1, 3), N[ix])
def grid(P, cu=False, cv=False, flip=False, ang=60): P = np.asarray(P, float); return smooth_N(*weld(P.reshape(-1, 3), quads(P.shape[0], P.shape[1], cu, cv, flip)), ang=ang)
# ---------------------------------------------------------------- sheet metal
def roll(V, T, F, dfun, r=.0028, rows=3, flange=.018, more=()):
    """a cut piece of skin -> its face, the rolled edge, and the edge folded inwards by `flange`"""
    N = unit(grad(F, V)); G = [Geo(V, T, N)]
    if flange <= 0: return G[0]
    if rows == 1:  # light: one turned-in strip
        for L in loops(T): p = V[L]; d, t, n = dfun(p); G.append(Geo(np.concatenate([p, p + t * r - n * flange]), quads(2, len(L), cv=True), np.concatenate([n, unit(t + n * .3)])))
        return join(G)
    tail = []
    for L in loops(T):
        p = V[L]; d, t, n = dfun(p); e = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)); t2 = unit(np.cross(e, n)); t = np.where(((t * t2).sum(1) > .3)[:, None], t, t2); t = unit(t + .5 * np.roll(t, 1, 0) + .5 * np.roll(t, -1, 0)); t = unit(t - n * (t * n).sum(1)[:, None])
        a = np.linspace(0, PI / 2, rows + 1); P = [p + t * r * np.sin(x) - n * r * (1 - np.cos(x)) for x in a]; Q = [n * np.cos(x) + t * np.sin(x) for x in a]; P.append(P[-1] - n * flange); Q.append(t); m = len(L)
        if more: tail.append((p, t, n, L))
        G.append(Geo(np.concatenate(P), quads(len(P), m, cv=True), np.concatenate(Q)))
    if more:  # a closed box: steps (inset, depth) along the edge, then the back sheet
        W = V - N * more[-1][1]
        for p, t, n, L in tail:
            R = [p + t * r - n * (r + flange)] + [p - t * i - n * d for i, d in more]; W[L] = R[-1]; G.append(grid(np.array(R), cv=True, ang=30))
        G.append(Geo(W, T[:, ::-1], -N))
    return join(G)
def offset(g, d): return Geo(g.V + g.N * d, g.T, g.N, g.U)
def thick(V, T, F, h, r=.0012, rows=1):
    """a pane with thickness h: outer face on the skin, ground round edge, inner face"""
    N = unit(grad(F, V)); G = [Geo(V, T, N), Geo(V - N * h, T[:, ::-1], -N)]
    for L in loops(T):
        p, n = V[L], N[L]; e = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)); t = unit(np.cross(e, n)); a = np.linspace(0, PI, rows * 2 + 1); q = h / 2; P = [p - n * q + n * q * np.cos(x) + t * q * .7 * np.sin(x) for x in a]; G.append(Geo(np.concatenate(P), quads(len(P), len(L), cv=True), np.concatenate([unit(n * np.cos(x) + t * np.sin(x)) for x in a])))
    return join(G)
# ---------------------------------------------------------------- small parts
def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def frame(z, up=(0, 1, 0)): z = unit(np.array(z, float)); x = np.cross(up, z); x = np.array([1., 0, 0]) if np.linalg.norm(x) < 1e-6 else unit(x); return np.stack([x, np.cross(z, x), z], 1)
@functools.lru_cache(None)
def _rbox(sx, sy, sz, r, seg):
    """box with truly round edges, smooth normals, flat faces"""
    if r < .0011: v = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * (sx, sy, sz); return smooth_N(v, np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]), 30)
    r = min(r, sx / 2.001, sy / 2.001, sz / 2.001); h = np.array([sx, sy, sz]) / 2; a = np.sin(np.linspace(-PI / 4, PI / 4, seg + 1)) ; t = np.tan(np.linspace(-PI / 4, 0, seg // 2 + 1)); s = np.concatenate([t, -t[::-1]]); G = []  # each face: corner bands and a flat middle
    for ax in range(3):
        for sg in (-1, 1):
            b, c = (ax + 1) % 3, (ax + 2) % 3; n = len(s); u, v = np.meshgrid(s, s, indexing='ij'); D = np.zeros((n, n, 3)); D[..., ax] = sg; D[..., b] = u; D[..., c] = v; Nn = unit(D); half = len(t); su = np.where(np.arange(n) < half, -1, 1); C = np.zeros((n, n, 3)); C[..., ax] = sg * (h[ax] - r); C[..., b] = (su * (h[b] - r))[:, None]; C[..., c] = (su * (h[c] - r))[None]
            G.append(Geo((C + Nn * r).reshape(-1, 3), quads(n, n, flip=sg < 0), Nn.reshape(-1, 3)))
    return join(G)
def rbox(c, d, r=.004, seg=2, R=None): return _rbox(*[round(float(x), 5) for x in d], round(r, 5), seg if seg % 2 == 0 else seg + 1).copy().move(c, R)
def b2(lo, hi, r=.004, seg=2): lo, hi = np.array(lo, float), np.array(hi, float); return rbox((lo + hi) / 2, np.abs(hi - lo), r, seg)
def lathe(prof, seg=48, ang=35, axis='y', at=(0, 0, 0), arc=None):
    """profile (radius, height); round the y axis, or x"""
    p = np.array(prof, float); a = np.linspace(0, 2 * PI, seg, endpoint=False) if arc is None else np.linspace(*arc, seg); P = np.stack([p[:, None, 0] * np.cos(a), np.repeat(p[:, 1:], seg, 1), -p[:, None, 0] * np.sin(a)], 2); g = grid(P, cv=arc is None, flip=True, ang=ang)
    if axis == 'x': g.move(R=np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]).copy()); g.N *= 1
    return g.move(at)
def tube(pts, r, seg=8, caps=True, closed=False, sq=None):
    """round (or sq=(w,h) rounded square) bar along points"""
    P = np.array(pts, float); n = len(P); t = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else unit(np.gradient(P, axis=0)); u = np.cross(t[0], (0, 1, 0)); u = np.array([1., 0, 0]) if np.linalg.norm(u) < .1 else unit(u); r = np.broadcast_to(np.asarray(r, float), n); a = np.arange(seg) * 2 * PI / seg; S = np.stack([np.cos(a), np.sin(a)], 1)
    if sq: S = np.sign(S) * np.abs(S) ** .35 * np.array(sq); r = np.ones(n)
    Q = []
    for i in range(n): u = unit(u - t[i] * (u @ t[i])); w = np.cross(t[i], u); Q.append(P[i] + r[i] * (S[:, :1] * u + S[:, 1:] * w))
    g = grid(np.array(Q), cu=closed, cv=True, flip=True, ang=70 if not sq else 50)
    if caps and not closed: g = join([g] + [fan(Q[i], s) for i, s in ((0, -1), (n - 1, 1))])
    return g
def fan(P, s=1): P = np.array(P, float); n = len(P); T = np.stack([np.zeros(n - 2, int), np.arange(1, n - 1), np.arange(2, n)], 1); c = unit(np.cross(P[1] - P[0], P[n // 2] - P[0])); T = T if s > 0 else T[:, ::-1]; return Geo(P, T, np.repeat([c * s], n, 0))
def bez(P, n=16): P = np.array(P, float); k = min(3, len(P) - 1); m = len(P); return BSpline(np.concatenate([[0] * k, np.linspace(0, 1, m - k + 1), [1] * k]), P, k)(np.linspace(0, 1, n))
def plate(poly, h, r=.0015, rows=2, axis=2):
    """flat outline (counter clockwise, xy) with thickness h and rounded front edge; front at z = h"""
    from shapely.geometry import Polygon; import triangle as tr
    P = Polygon(poly).buffer(0); A = P.buffer(-r) if r else P; G = []
    def fill(Q, z, s):
        o = np.array(Q.exterior.coords)[:-1]; S = [o]; hs = []
        for q in Q.interiors: i = np.array(q.coords)[:-1]; S.append(i); w = Polygon(i).representative_point(); hs.append((w.x, w.y))
        v = np.concatenate(S); seg = []; k = 0
        for q in S: m = len(q); seg += [(k + i, k + (i + 1) % m) for i in range(m)]; k += m
        d = dict(vertices=v, segments=np.array(seg)); hs and d.update(holes=np.array(hs)); t = tr.triangulate(d, 'p'); v = t['vertices']; T = t['triangles']; return Geo(np.c_[v, np.full(len(v), z)], T if s > 0 else T[:, ::-1], np.repeat([[0, 0, float(s)]], len(v), 0))
    G.append(fill(A, h, 1)); rings = [A.exterior] + list(A.interiors)
    for q in rings:
        c = np.array(q.coords)[:-1]; area = np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]); c = c if (area > 0) == (q is A.exterior) else c[::-1]; e = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)); t = np.c_[e[:, 1], -e[:, 0]]; a = np.linspace(0, PI / 2, rows + 1); p = [np.c_[c + t * r * np.sin(x), np.full(len(c), h - r * (1 - np.cos(x)))] for x in a] + [np.c_[c + t * r, np.zeros(len(c))]]; n = [np.c_[t * np.sin(x), np.full(len(c), np.cos(x))] for x in a] + [np.c_[t, np.zeros(len(c))]]; G.append(Geo(np.concatenate(p), quads(len(p), len(c), cv=True), np.concatenate(n)))
    g = join(G); return g
def rrect(w, h, r, n=4, c=(0, 0)): return [(c[0] + sx * (w / 2 - r) + r * np.cos(a), c[1] + sy * (h / 2 - r) + r * np.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 1.5 * PI)) for a in a0 + np.linspace(0, PI / 2, n)]
# ---------------------------------------------------------------- texture coordinates in metres
def uv_box(g, scale=1.):
    """by the main direction of each connected panel's normals: metres, no stretch to speak of"""
    ax = np.argmax(np.abs(g.N), 1); f = np.sort(ax[g.T], 1)[:, 1]; K = np.concatenate([g.T.reshape(-1, 1), np.repeat(f, 3)[:, None]], 1); _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); v = K[ix, 0]; a = K[ix, 1]; P = g.V[v]; U = np.where((a == 0)[:, None], P[:, [2, 1]], np.where((a == 1)[:, None], P[:, [0, 2]], P[:, [0, 1]])) / scale; r = Geo(P, inv.ravel().reshape(-1, 3), g.N[v], U); r.C = None if g.C is None else g.C[v]; return r
def uv_one(g, ax, scale=1.): i = dict(x=[2, 1], y=[0, 2], z=[0, 1])[ax]; g.U = g.V[:, i] / scale; return g
# ---------------------------------------------------------------- shut lines
class Edge:
    """a region of the skin: called with points it answers (distance inside its edge along the skin, way out, normal)"""
    def __init__(s, F, *raws, rad=.02): s.F, s.raws, s.rad = F, raws, rad
    def __call__(s, P): return surf_d(s.raws, P, s.F, rad=s.rad)
class Not:
    def __init__(s, e): s.e = e
    def __call__(s, P): d, t, n = s.e(P); return -d, -t, n
class Grow:
    def __init__(s, e, o): s.e, s.o = e, o
    def __call__(s, P): d, t, n = s.e(P); return d + s.o, t, n
class All:
    """inside every one of them, corners rounded by `rad`"""
    def __init__(s, *es, rad=.004): s.es, s.rad = es, rad
    def __call__(s, P):
        D, G, n = s.es[0](P)
        for e in s.es[1:]: v, g, _ = e(P); r = s.rad; h = np.maximum(r - np.abs(D - v), 0) / r; w = np.where(D < v, 1 - h * h * .5, h * h * .5); D = np.minimum(D, v) - h ** 3 * r / 6; G = G * w[:, None] + g * (1 - w)[:, None]
        return D, unit(G), n
def Any(*es, rad=.004): return Not(All(*[Not(e) for e in es], rad=rad))
def ray(F, O, D, far=3., n=160):
    """first point where the ray enters the skin"""
    O, D = np.atleast_2d(np.array(O, float)), np.atleast_2d(np.array(D, float)); O, D = np.broadcast_arrays(O, D); m = len(O); t = np.linspace(0, far, n); hi = np.full(m, np.nan); f0 = F(O)
    for i in range(1, n): f = F(O + D * t[i]); q = np.isnan(hi) & (f <= 0) & (f0 > 0); hi[q] = t[i]; f0 = f
    lo = hi - t[1]
    for _ in range(24): c = (lo + hi) / 2; i = F(O + D * c[:, None]) <= 0; hi = np.where(i, c, hi); lo = np.where(i, lo, c)
    return O + D * hi[:, None]
class Car:
    """collects the parts: name -> pivot and [(material, Geo)]"""
    def __init__(s): s.parts = {}
    def part(s, n, pivot=(0, 0, 0), **k): s.parts.setdefault(n, dict(pivot=np.array(pivot, float), geo=[], **k)); return s
    def add(s, n, mat, g, **k):
        if g is not None and len(g.T): s.part(n); s.parts[n]['geo'].append((mat, g, k))
        return g
    def both(s, n, mat, g, **k):  # and its mirror; %s in the name becomes l (x > 0) and r
        s.add(n % 'l' if '%' in n else n, mat, g, **k); s.add(n % 'r' if '%' in n else n, mat, g.copy().mirror(), **k)
    def tris(s): return {n: sum(len(g.T) for _, g, _ in p['geo']) for n, p in s.parts.items()}
