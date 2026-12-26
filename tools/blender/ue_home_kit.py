"""Kit for the realistic houses of the Unreal suburb: a bag of triangles by material, wall and roof frames, swept boards, noise and the weather pass.
Axes as in the game: y up, metres, a house looks to +z, its middle on the ground is the origin.
What every vertex carries (the Unreal material reads the same):
  TEXCOORD_0  metres on the surface, u along the grain. Divide by the size of the scan.
  TEXCOORD_1  x: a chance number per part (board, tab, brick) 0..1    y: place on the part, 0 lower edge .. 1 upper edge
  COLOR_0     linear  r: dirt (streaks, soot, dust)  g: damage (paint gone to the wood, granules gone, rust)  b: wet  a: moss and algae
Silt from the flood is not in the vertices: it follows the height (TIDE below) inside the material."""
import numpy as np, json, os
TIDE = 1.05; UP = np.array([0., 1, 0]); A = lambda *v: np.array(v, 'f8'); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
class Frame:  # a: along (to the right seen from outside), b: up, d: outwards
    def __init__(s, o, u, v=UP, name=''): s.o, s.u, s.v = A(*o), unit(A(*u)), unit(A(*v)); s.n = np.cross(s.u, s.v); s.name = name
    def __call__(s, a, b, d): return s.o + np.multiply.outer(np.asarray(a, 'f8'), s.u) + np.multiply.outer(np.asarray(b, 'f8'), s.v) + np.multiply.outer(np.asarray(d, 'f8'), s.n)
    def at(s, a, b, d=0): return Frame(s(a, b, d), s.u, s.v, s.name)
    def turn(s, deg, axis='v'):  # the frame swung about its own up axis (a door ajar), its along axis (a flap) or its outward axis (a thing hanging crooked)
        t = np.radians(deg); c, k = np.cos(t), np.sin(t)
        if axis == 'v': return Frame(s.o, s.u * c - s.n * k, s.v, s.name)
        if axis == 'n': return Frame(s.o, s.u * c + s.v * k, s.v * c - s.u * k, s.name)
        return Frame(s.o, s.u, s.v * c + s.n * k, s.name)
def _hash(i, j, k, seed): n = (i * 374761393 + j * 668265263 + k * 1274126177 + seed * 974711) & 0x7fffffff; n = ((n ^ (n >> 13)) * 1103515245) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
def noise(P, f=1., seed=0, oct=1):  # value noise, about 0..1, middle .5
    P = np.atleast_2d(np.asarray(P, 'f8')); r = 0; amp = 1.; tot = 0
    for o in range(oct):
        q = P * f * 2 ** o + 1000; i = np.floor(q).astype('i8'); t = q - i; t = t * t * (3 - 2 * t); v = 0
        for c in range(8): a, b, d = c & 1, c >> 1 & 1, c >> 2 & 1; v = v + _hash(i[:, 0] + a, i[:, 1] + b, i[:, 2] + d, seed + o) * (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if d else 1 - t[:, 2])
        r = r + v * amp; tot += amp; amp *= .5
    return r / tot
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, 'f8') - a) / (b - a), 0, 1))
class Bag:
    def __init__(s, seed=1): s.P = {}; s.rng = np.random.default_rng(seed); s.zone = 'out'; s.nv = 0; s.streaks = []; s.runs = []; s.green = []; s.gaps = []; s.boxes = []  # runs: dark water marks on a roof (frame, a0, a1, top, length, strength); gaps: between tabs; boxes: what stands out past the browser game's collision box
    def r(s, a=0., b=1.): return a + (b - a) * s.rng.random()
    def add(s, mat, V, T, uv, var=None, h=.5, dmg=0., zone=None, dirt=0., wall=None):
        V = np.asarray(V, 'f8').reshape(-1, 3); T = np.asarray(T, 'i8').reshape(-1, 3); n = len(V); k = lambda x: np.broadcast_to(np.asarray(x, 'f8'), (n,)).copy()
        s.P.setdefault(mat, []).append((V, T, np.asarray(uv, 'f8').reshape(-1, 2), k(s.r() if var is None else var), k(h), k(dmg), k(dirt), zone or s.zone, wall)); s.nv += n; return s
    # a profile (k,2) in the plane (x, y) pushed along stations. pos (m,3); X, Y (3,) or (m,3). The seam lies at the first point: put it on an edge nobody sees
    def sweep(s, mat, prof, pos, X, Y, closed=True, caps=True, uo=None, scale=None, h=None, **k):
        prof = np.asarray(prof, 'f8'); pos = np.asarray(pos, 'f8'); m = len(pos); X = np.broadcast_to(X, (m, 3)); Y = np.broadcast_to(Y, (m, 3)); var = k.pop('var', None); var = s.r() if var is None else var
        q = np.concatenate([prof, prof[:1]]) if closed else prof; n = len(q); w = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pos, axis=0), axis=1))]); sc = np.ones(m) if scale is None else np.asarray(scale)
        V = pos[:, None] + (q[None, :, :1] * X[:, None] + q[None, :, 1:] * Y[:, None]) * sc[:, None, None]; uo = (s.r(0, 9), s.r(0, 9)) if uo is None else uo
        U = np.stack(np.broadcast_arrays(L[:, None] + uo[0], w[None] + uo[1]), -1); i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); T = np.concatenate([np.c_[i, i + 1, i + n + 1], np.c_[i, i + n + 1, i + n]])
        H = np.tile(np.full(n, .5) if h is None else (np.r_[h, h[:1]] if closed else np.asarray(h)), m)
        ax = np.cross(X[0], Y[0]); area = np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1]) if closed else 1
        fwd = (pos[-1] - pos[0]) if np.linalg.norm(pos[-1] - pos[0]) > 1e-9 else pos[1] - pos[0]
        if (ax @ fwd) * (area if closed else 1) > 0: T = T[:, ::-1]
        T = T[:, ::-1]; s.add(mat, V, T, U, var, H, **k)
        if closed and caps:
            for e, j in ((0, 0), (1, m - 1)):
                c = V[j, :-1]; mid = c.mean(0); C = np.r_[c, mid[None]]; kk = len(c); t = np.c_[np.arange(kk), (np.arange(kk) + 1) % kk, np.full(kk, kk)]; nn = np.cross(C[t[:, 0]] - mid, C[t[:, 1]] - mid).sum(0); out = pos[j] - pos[j - 1 if e else 1]
                if nn @ out < 0: t = t[:, ::-1]
                pu = np.r_[prof, prof.mean(0)[None]] * sc[j]; s.add(mat, C, t, pu + uo, var, .5, **k)
        return s
    # a box in a frame with worn edges. axis: which way its grain runs ('a', 'b' or 'd'); bend: how far it bows in the middle
    def box(s, F, a0, a1, b0, b1, d0, d1, mat, bev=.0025, axis=None, step=.35, bend=(0, 0), wob=0., **k):
        S = dict(a=(a0, a1), b=(b0, b1), d=(d0, d1)); axis = axis or max(S, key=lambda q: S[q][1] - S[q][0]); (p0, p1) = S[axis]; X, Y = [q for q in 'abd' if q != axis]; ex = dict(a=F.u, b=F.v, d=F.n); L = p1 - p0; m = max(2, int(round(L / step)) + 1); t = np.linspace(0, 1, m); C = np.zeros((m, 3)); ix = 'abd'.index
        w, h = S[X][1] - S[X][0], S[Y][1] - S[Y][0]; C[:, ix(axis)] = p0 + L * t; arch = 4 * t * (1 - t); nn = (noise(np.c_[t * L * 1.3, np.full(m, s.r(0, 99)), np.zeros(m)], 1, 5) - .5) * 2 * wob; C[:, ix(X)] = S[X][0] + w / 2 + arch * bend[0] + nn; C[:, ix(Y)] = S[Y][0] + h / 2 + arch * bend[1]
        b = min(bev, w * .3, h * .3); w /= 2; h /= 2; R = [(-w, -h + b), (-w + b, -h), (w - b, -h), (w, -h + b), (w, h - b), (w - b, h), (-w + b, h), (-w, h - b)] if b > 1e-5 else [(-w, -h), (w, -h), (w, h), (-w, h)]; pos = F.o + C[:, :1] * F.u + C[:, 1:2] * F.v + C[:, 2:] * F.n
        return s.sweep(mat, R, pos, ex[X], ex[Y], **k)
    def tube(s, mat, pts, r, k=8, closed=False, **kw):  # a round thing along a path
        P = np.asarray(pts, 'f8'); T = unit(np.gradient(P, axis=0)); X = np.cross(T, UP); bad = np.linalg.norm(X, axis=1) < .2; X[bad] = np.cross(T[bad], A(1, 0, 0)); X = unit(X)
        for i in range(1, len(X)):
            X[i] = unit(X[i - 1] - T[i] * (X[i - 1] @ T[i]))
        Y = np.cross(T, X); t = np.arange(k) / k * 2 * np.pi; r = np.broadcast_to(r, (len(P),)); return s.sweep(mat, np.c_[np.cos(t), np.sin(t)], P, X, Y, scale=r, **kw)
    def lathe(s, mat, prof, c, axis=UP, k=20, **kw):  # (radius, height) from the bottom to the top round an axis
        prof = np.asarray(prof, 'f8'); ax = unit(np.asarray(axis, 'f8')); X = unit(np.cross(ax, A(0, 0, 1) if abs(ax[2]) < .9 else A(1, 0, 0))); Y = np.cross(ax, X); t = np.linspace(0, 2 * np.pi, k + 1); R = np.cos(t)[:, None] * X + np.sin(t)[:, None] * Y; V = np.asarray(c, 'f8') + prof[:, 0][:, None, None] * R[None] + prof[:, 1][:, None, None] * ax; n = k + 1; m = len(prof); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]; i = (np.arange(m - 1)[:, None] * n + np.arange(k)).ravel(); T = np.concatenate([np.c_[i, i + 1, i + n + 1], np.c_[i, i + n + 1, i + n]]); return s.add(mat, V, T, np.stack(np.broadcast_arrays(t[None] * max(prof[:, 0].max(), .01), L[:, None]), -1), **kw)
    def grid(s, mat, V, uv, flip=False, **k):  # a sheet of points (m, n, 3)
        m, n = V.shape[:2]; i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); T = np.concatenate([np.c_[i, i + 1, i + n + 1], np.c_[i, i + n + 1, i + n]]); T = T[:, ::-1] if flip else T; s.add(mat, V, T, uv, **k); return s
    def sheet(s, F, a0, a1, b0, b1, d, mat, step=.5, holes=(), back=False, bow=0., **k):  # a flat face with holes in a frame
        cut = lambda lo, hi, e: np.unique(np.round(np.concatenate([np.linspace(x, y, max(1, int(np.ceil((y - x) / step))) + 1) for x, y in zip(e[:-1], e[1:])]), 5)); A_ = cut(a0, a1, sorted({a0, a1} | {float(np.clip(q[i], a0, a1)) for q in holes for i in (0, 2)})); B_ = cut(b0, b1, sorted({b0, b1} | {float(np.clip(q[i], b0, b1)) for q in holes for i in (1, 3)})); a, b = np.meshgrid(A_, B_, indexing='ij'); n = len(B_); ca, cb = (A_[:-1] + A_[1:]) / 2, (B_[:-1] + B_[1:]) / 2; keep = np.ones((len(ca), len(cb)), bool)
        for q in holes: keep &= ~((ca[:, None] > q[0]) & (ca[:, None] < q[2]) & (cb[None] > q[1]) & (cb[None] < q[3]))
        i = (np.arange(len(ca))[:, None] * n + np.arange(len(cb)))[keep]; T = np.concatenate([np.c_[i, i + n, i + n + 1], np.c_[i, i + n + 1, i + 1]]); T = T[:, ::-1] if back else T; x = np.clip((a - a0) / max(a1 - a0, 1e-6), 0, 1); y = np.clip((b - b0) / max(b1 - b0, 1e-6), 0, 1); return s.add(mat, F(a.ravel(), b.ravel(), (d + bow * 16 * x * (1 - x) * y * (1 - y)).ravel()), T, np.c_[a.ravel(), b.ravel()], **k)
    def solid(s, mat, V, F, uv=None, turn=False, **k):  # loose polygons, for odd shapes. turn: the grain runs across the first edge
        V = np.asarray(V, 'f8')
        for f in F:
            p = V[list(f)]; e = unit(p[1] - p[0]); n = unit(np.cross(p[1] - p[0], p[-1] - p[0])); g = np.cross(n, e); q = p - p[0]; s.add(mat, p, [[0, i, i + 1] for i in range(1, len(f) - 1)], (np.c_[q @ g, q @ e] if turn else np.c_[q @ e, q @ g]) + (s.r(0, 9), s.r(0, 9)) if uv is None else uv, **k)
        return s
    def tris(s): return {m: sum(len(p[1]) for p in L) for m, L in s.P.items()}
def load_gltf(path):  # one of the CC0 models: vertices, normals dropped, uv, triangles, by material
    j = json.load(open(path)); D = os.path.dirname(path); B = [open(os.path.join(D, b['uri']), 'rb').read() for b in j['buffers']]; ty = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; nc = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); n = nc[a['type']]; return np.frombuffer(B[v['buffer']], ty[a['componentType']], a['count'] * n, o).reshape(-1, n)
    out = {}
    def rot(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    def go(i, M, t):
        n = j['nodes'][i]; R = rot(n.get('rotation', (0, 0, 0, 1))) * np.array(n.get('scale', (1, 1, 1))); t2 = M @ np.array(n.get('translation', (0, 0, 0))) + t; M2 = M @ R
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']: V = acc(p['attributes']['POSITION']) @ M2.T + t2; U = acc(p['attributes']['TEXCOORD_0']); out.setdefault(j['materials'][p['material']]['name'], []).append((V, acc(p['indices']).reshape(-1, 3).astype('i8'), U.astype('f8')))
        [go(c, M2, t2) for c in n.get('children', [])]
    [go(i, np.eye(3), np.zeros(3)) for i in j['scenes'][0]['nodes']]; return out
# ---- lap boards. Every board has its own butt, bow, lean and length. holes [(a0,b0,a1,b1)] are cut out of it; ends(b) -> (a0, a1) for gables
def siding(s, F, b0, b1, a0, a1, holes=(), ends=None, e=.13, mat='siding', gone=(), loose=(), face=.0095, nails=True, wall=None):
    n = int(np.ceil((b1 - b0) / e - 1e-6)); rng = s.rng; prev = []; wall = wall or F.name; sag = s.r(0, 99)
    for c in range(n):
        y0 = b0 + c * e; y1 = min(y0 + e, b1); lim = ends or (lambda b: (a0, a1)); l0, l1 = lim(y0); 
        if l1 - l0 < .06: continue
        cuts = sorted({l0, l1} | {float(np.clip(q[i], l0, l1)) for q in holes for i in (0, 2) if q[1] < y1 and q[3] > y0}); runs = []
        for x0, x1 in zip(cuts[:-1], cuts[1:]):
            if x1 - x0 < .004: continue
            m = (x0 + x1) / 2; cov = [(q[1], q[3]) for q in holes if q[0] < m < q[2] and q[1] < y1 and q[3] > y0]; lo, hi = y0, y1
            for p, q in cov: lo, hi = (max(lo, q), hi) if p <= lo + 1e-6 else (lo, min(hi, p))
            if hi - lo < .006: runs.append(None); continue
            if runs and runs[-1] and abs(runs[-1][2] - lo) < 1e-6 and abs(runs[-1][3] - hi) < 1e-6 and abs(runs[-1][1] - x0) < 1e-6: runs[-1][1] = x1
            else: runs.append([x0, x1, lo, hi])
        joints = []
        for R in [q for q in runs if q]:
            x0, x1, lo, hi = R; J = [x0]
            while x1 - J[-1] > 4.3:
                for _ in range(9):
                    x = J[-1] + rng.uniform(1.9, 4.2)
                    if x < x1 - .5 and all(abs(x - p) > .35 for p in prev): break
                if x > x1 - .5: break
                J.append(x)
            J.append(x1); joints += J[1:-1]
            for g0, g1 in zip(J[:-1], J[1:]):
                if any(p <= c < q and u0 < (g0 + g1) / 2 < u1 for p, q, u0, u1 in gone): continue
                gap = .0011; p0 = g0 + (gap if g0 > x0 else 0); p1 = g1 - (gap if g1 < x1 else 0); L = p1 - p0; m = max(2, int(np.ceil(L / .14)) + 1); t = np.linspace(0, 1, m); v = s.r(); f = face + rng.normal(0, .0011); lift = rng.normal(0, .0009); lean = rng.normal(0, .0011)
                # profile: hidden back, butt, face, top under the next board. (out, share of the way up)
                full = [(-.004, 0.), (f - .0022, 0.), (f - .0005, .010), (f, .024), (.0062 + (f - face), .36), (.0022, .72), (-.0035, 1.06)]
                q0, q1 = (lo - y0) / e, (hi - y0) / e; pr = np.array(full); yy = pr[:, 1]; dd = pr[:, 0]
                if q0 > .001: dq = np.interp(q0, yy[2:], dd[2:]); pr = np.array([(-.004, q0), (dq, q0)] + [tuple(p) for p in pr if p[1] > q0 + .02]); 
                if q1 < .999: dq = np.interp(q1, pr[1:, 1], pr[1:, 0]) if len(pr) > 2 else 0; pr = np.array([tuple(p) for p in pr if p[1] < q1 - .02] + [(dq, q1), (-.004, q1)])
                k = len(pr); yb = y0 + pr[:, 1] * e; X0 = np.full(k, p0); X1 = np.full(k, p1)
                if ends: E = np.array([ends(b) for b in yb]); X0 = np.maximum(X0, E[:, 0]); X1 = np.maximum(np.minimum(X1, E[:, 1]), X0 + .001)
                a = X0[None] + (X1 - X0)[None] * t[:, None]; wx = F(a.mean(1), y0, 0); nz = noise(np.c_[a.mean(1) * .9, np.full(m, c * 1.7), np.full(m, sag)], 1, 3) - .5; cup = noise(np.c_[a.mean(1) * 3.1, np.full(m, c * 2.3), np.full(m, sag)], 1, 4) - .5
                low = 1 - np.clip(pr[:, 1], 0, 1); d = pr[:, 0][None] + (nz[:, None] * .0022 + cup[:, None] * .0012 + lift) * low[None]; dy = (nz * .0024 + lean * (t - .5) * 2)[:, None] * (low > .6)[None] * (0 if q0 > .001 else 1)
                for lc, la, amt, side in loose:  # a board sprung from its nails at one end
                    if lc == c and g0 <= la <= g1: tt = np.clip((a.mean(1) - la) / (g1 - la), 0, 1) if side > 0 else np.clip((la - a.mean(1)) / (la - g0 + 1e-6), 0, 1); d = d + (amt * tt ** 1.7)[:, None] * (.35 + .65 * low[None]); dy = dy - (amt * .5 * tt ** 2)[:, None]
                V = F(a.ravel(), (yb[None] + dy).ravel(), d.ravel()); uo = (s.r(0, 9), s.r(0, 9)); w = np.r_[0, np.cumsum(np.hypot(np.diff(pr[:, 0]), np.diff(yb)))]; U = np.stack([a + uo[0], np.broadcast_to(w[None] + uo[1], a.shape)], -1); i = (np.arange(m - 1)[:, None] * k + np.arange(k - 1)).ravel(); T = np.concatenate([np.c_[i, i + k, i + k + 1], np.c_[i, i + k + 1, i + 1]]); end = np.minimum(a - a[:1], a[-1:] - a); s.add(mat, V, T, U, v, np.tile(np.clip(pr[:, 1], 0, 1), m), (np.exp(-end / .05) * .25 + rng.normal(0, .07)).ravel(), wall=wall)
                for j, sg in ((0, -1), (m - 1, 1)):  # the sawn ends
                    c_ = V.reshape(m, k, 3)[j]; t_ = [[0, x, x + 1] for x in range(1, k - 1)]; s.add(mat, c_, t_ if sg < 0 else [q[::-1] for q in t_], np.c_[d[j], yb] + uo, v, np.clip(pr[:, 1], 0, 1), .35, wall=wall)
                if nails and q0 < .01 and q1 > .5:  # nail heads, one at every stud, a little above the butt; some proud
                    st = np.arange(np.ceil((p0 + .02) / .406), np.floor((p1 - .02) / .406) + 1) * .406
                    for x in np.r_[st, [p0 + .03, p1 - .03]]:
                        y = y0 + .026 + rng.normal(0, .004); x = x + rng.normal(0, .008); dn = np.interp(x, a.mean(1), np.array([np.interp((y - y0) / e, pr[1:, 1], q[1:]) for q in d])) + .0006 + max(0, rng.normal(0, .0005)); g = np.arange(6) / 6 * 6.283; R = .0036; C = np.r_[F(x + R * np.cos(g), y + R * np.sin(g), np.full(6, dn - .0004)), F([x], [y], [dn + .0008])]
                        if ends and not (E[:, 0].max() + .02 < x < E[:, 1].min() - .02): continue
                        s.add('nail', C, [[z, (z + 1) % 6, 6] for z in range(6)], C[:, :2], dmg=s.r(.1, .8), wall=wall)
        prev = joints
# ---- shingles. R: frame whose b axis runs up the slope. L wide, H up; sagf(a, b) moves the whole sheet; gone(a, b) -> True where the tabs are lost
def shingles(s, R, L, H, sagf, gone, side, n=None, ends=None, e0=.143):
    n = n or int(round(H / e0)); e = H / n; rng = s.rng
    for c in range(n):
        y0 = c * e; lo, hi = (0., L) if ends is None else ends(y0 + e * .5)
        # the strip under the teeth, broken where shingles are lost
        x = np.arange(lo, hi + .0001, (hi - lo) / max(1, round((hi - lo) / .11))); nx = len(x); ed = rng.normal(0, .0014, nx) + (noise(np.c_[x * 1.1, np.full(nx, c * 3.3), x * 0], 1, 8) - .5) * .004
        cs = np.array([(0, -.004), (0, .0036), (.012, .0034), (e * .55, .0012), (e * 1.04, -.0035)]); P = np.stack([np.stack([x, y0 + ed * (1 if r < 3 else 0) + cs[r, 0], cs[r, 1] + (rng.normal(0, .0007, nx) if r < 3 else 0) + sagf(x, np.full(nx, y0 + cs[r, 0]))], -1) for r in range(5)]); ok = ~np.array([gone((x[i] + x[i + 1]) / 2, y0 + e * .5) for i in range(nx - 1)])
        T = [];
        for r in range(4):
            i = np.flatnonzero(ok); T.append(np.c_[r * nx + i, r * nx + i + 1, (r + 1) * nx + i + 1]); T.append(np.c_[r * nx + i, (r + 1) * nx + i + 1, (r + 1) * nx + i])
        uo = (s.r(0, 9), s.r(0, 9)); PP = P.reshape(-1, 3); var = np.tile(.30 + .4 * noise(np.c_[x * 1.05, np.full(nx, c * 9.1), x * 0], 1, 9), 5); s.add('shingle', R(PP[:, 0], PP[:, 1], PP[:, 2]), np.concatenate(T), PP[:, :2] + uo, var, np.repeat([0, 0, .1, .5, 1.], nx), zone='roof' + side)
        a = lo - s.r(0, .1)
        while a < hi - .02:  # the teeth of the upper layer
            w = rng.uniform(.095, .27); g = rng.uniform(.045, .15); p0, p1 = max(a, lo), min(a + w, hi); a += w + g
            if p1 - p0 < .035 or gone((p0 + p1) / 2, y0 + e * .5): continue
            m = max(3, int(round((p1 - p0) / .068)) + 1); t = np.linspace(0, 1, m); ta, tb = rng.uniform(-.008, .014), rng.uniform(-.008, .014); rows = np.array([0., 0, .009, .05, .10, e * 1.02]); hh = np.array([.0005, .0072, .0074, .0052, .0032, -.0012]); age = rng.random(); curl = (rng.exponential(.0016) + (rng.uniform(.006, .016) if age > .965 else 0)); cc = rng.normal(0, .0016); lift = rng.normal(0, .0006); slip = -rng.uniform(.01, .05) if age < .006 else 0; tw = rng.normal(0, .0018)
            X = p0 + (p1 - p0) * t[None] + (rows / e)[:, None] * (ta * (1 - t) - tb * t)[None]; f = np.exp(-rows / .035)[:, None]; Y = y0 + slip + rows[:, None] + (tw * (t - .5) * 2)[None] * f + rng.normal(0, .0008, (len(rows), m)) * (rows < .02)[:, None]; Z = hh[:, None] + f * (curl + cc * (t - .5) * 2 + curl * 1.2 * np.abs(t - .5) * 2 + lift)[None] * np.where(hh > .001, 1, .8)[:, None] + sagf(X.ravel(), Y.ravel()).reshape(X.shape)
            v = np.clip(rng.normal(.5, .24), 0, 1); uo = (s.r(0, 9), s.r(0, 9)); k = len(rows); i = (np.arange(k - 1)[:, None] * m + np.arange(m - 1)).ravel(); T = np.concatenate([np.c_[i, i + 1, i + m + 1], np.c_[i, i + m + 1, i + m]]); s.add('shingle', R(X.ravel(), Y.ravel(), Z.ravel()), T, np.c_[X.ravel() + uo[0], Y.ravel() + uo[1]], v, np.repeat([0, 0, .05, .4, .7, 1], m), max(0, rng.normal(0, .12)) + (curl > .006) * .3, zone='roof' + side)
            s.gaps += [(R, p0 - .004, y0), (R, p1 + .004, y0)]
            for j, sg in ((0, -1), (m - 1, 1)):  # its sides, 4 mm thick
                top = np.c_[X[1:, j], Y[1:, j], Z[1:, j]]; bot = top - (0, 0, .0052); V = np.r_[bot, top]; q = len(top); z = np.arange(q - 1); t_ = np.concatenate([np.c_[z, z + 1, z + q + 1], np.c_[z, z + q + 1, z + q]]); s.add('shingle', R(V[:, 0], V[:, 1], V[:, 2]), t_ if sg > 0 else t_[:, ::-1], V[:, 1:] + uo, v, .1, .2, zone='roof' + side)
    return e
def moss(s, P, n, w, h, th):  # many small cushions at once. P (k,3) on the roof, n its normal; w along the lap, h up the slope, th thick (k,)
    P = np.asarray(P, 'f8'); k = len(P); rng = s.rng; X = unit(np.cross(n, UP) if abs(n[1]) < .99 else A(0, 0, 1.)); Y = np.cross(n, X); Y = Y * np.sign(Y[1] or 1); t = np.arange(6) / 6 * 2 * np.pi + rng.uniform(0, 1, (k, 1)); V = []; H = []
    for rad, up, hh in ((1., -.10, .0), (.66, .72, .6)): j = rng.normal(1, .17, (k, 6)) * rad; z = th[:, None] * (up + rng.normal(0, .13, (k, 6)) * (up > 0)) - (.003 if up < 0 else 0); V.append(P[:, None] + (np.cos(t) * j * w[:, None] / 2)[..., None] * X + (np.sin(t) * j * h[:, None] / 2)[..., None] * Y + z[..., None] * n); H.append(np.full((k, 6), hh))
    V = np.concatenate(V + [(P + n * (th * rng.uniform(.8, 1.15, k))[:, None])[:, None]], 1); H = np.concatenate(H + [np.ones((k, 1))], 1); i = np.arange(6); i2 = (i + 1) % 6; T = np.concatenate([np.c_[i, i2, i2 + 6], np.c_[i, i2 + 6, i + 6], np.c_[i + 6, i2 + 6, np.full(6, 12)]]); T = T if np.cross(X, Y) @ n > 0 else T[:, ::-1]
    q = V.reshape(-1, 3); return s.add('moss', q, (T[None] + np.arange(k)[:, None, None] * 13).reshape(-1, 3), np.c_[q @ X, q @ Y], np.repeat(rng.random(k), 13), H.ravel(), zone='moss')
def mossfield(a, b, SL, seed, shade): M = len(a); return noise(np.c_[a * .5, b * .5, np.full(M, 7.)], 1, seed, 3) + .32 * noise(np.c_[a * 2.5, b * 2.5, b * 0], 1, seed + 1) - .42 * b / SL - shade
def mossy(s, R, LR, SL, n, e, N, gone, sagf, seed=41, shade=0.):  # moss sits in the laps and between the tabs, in clumps of many small cushions, thick at the eave, thinner up the slope
    rng = s.rng; kids = 7; M = max(60, N // kids * 9); c = rng.integers(0, n, M); a = rng.uniform(.05, LR - .05, M); b = c * e; G = [q for q in s.gaps if q[0] is R]
    if G: g = np.array([q[1:] for q in G]); j = rng.integers(0, len(g), M * 2 // 5); a[:len(j)] = g[j, 0]; b[:len(j)] = g[j, 1] + rng.uniform(.01, .10, len(j))
    f = mossfield(a, b, SL, seed, shade); s.green.append((R, LR, SL, seed, shade, 0.)); wash = np.zeros(M, bool)
    for q in s.runs:
        if q[0] is R: wash |= (a > q[1] - .03) & (a < q[2] + .03) & (b < q[3]) & (b > q[3] - q[4])  # what washes off zinc and lead keeps moss away
    ok = np.argsort(-(f + rng.uniform(0, .20, M) - wash * .5))[:max(1, N // kids)]; cutf = f[ok].min(); s.green[-1] = s.green[-1][:5] + (float(np.percentile(f[ok], 12)),); big = 1 + 1.6 * np.clip(f[ok] - cutf, 0, .6); inl = ok >= M * 2 // 5
    A0 = np.repeat(a[ok], kids); B0 = np.repeat(b[ok], kids); bg = np.repeat(big, kids); il = np.repeat(inl, kids); m = len(A0); along, across = rng.normal(0, .030, m) * bg, rng.normal(0, .0045, m); A_ = A0 + np.where(il, along, across * .7); B_ = B0 + np.where(il, across + .004 * bg * rng.random(m), along * .8)
    w = np.clip(rng.lognormal(np.log(.022), .38, m) * bg, .008, .06); h = w * rng.uniform(.42, .75, m); w, h = np.where(il, w * 1.3, h * 1.05), np.where(il, h, w * 1.3); keep = np.array([.01 < y < SL - .05 and .02 < x < LR - .02 and not gone(x, y) for x, y in zip(A_, B_)]); A_, B_, w, h = A_[keep], B_[keep], w[keep], h[keep]
    len(A_) and moss(s, R(A_, B_, .0045 + sagf(A_, B_)), R.n, w, h, np.minimum(w, h) * rng.uniform(.30, .55, len(A_)))
# ---- weather: what rain, sun, shade and the flood did, from where a thing stands and which way it looks
def weather(s, frames, south=A(-1, 0, 0), north=A(1, 0, 0), cover=None):
    """streaks: (wall name, a0, a1, top, length, strength). cover(P) -> 0..1, how sheltered a place is"""
    out = {}
    for m, L in s.P.items():
        V = np.concatenate([q[0] for q in L]); off = np.cumsum([0] + [len(q[0]) for q in L]); T = np.concatenate([q[1] + o for q, o in zip(L, off)]); U, var, h, dmg, dirt = (np.concatenate([q[i] for q in L]) for i in range(2, 7)); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, i], fn) for i in range(3)]; N = unit(N)
        zone = np.concatenate([np.full(len(q[0]), {'out': 0, 'in': 1, 'moss': 4}.get(q[7], 2)) for q in L]); y = V[:, 1]; up = np.clip(N[:, 1], 0, 1); so, no = np.clip(N @ south, 0, 1), np.clip(N @ north, 0, 1); sh = np.zeros(len(V)) if cover is None else cover(V); op = 1 - sh; big, mid, fine = noise(V, .55, 21, 3), noise(V, 2.3, 22, 3), noise(V, 9, 23, 2)
        g = dmg + op * (.50 * so + .12 * np.clip(N[:, 2], 0, 1) + .02 * no + .16 * np.clip(-N[:, 2], 0, 1) + .42 * up) + .34 * ss(1.25, .5, y) + (big - .5) * .6 + (mid - .5) * .35 + .06
        d = dirt + .10 + .30 * ss(1.5, .4, y) + (mid - .5) * .35 + .18 * sh + .22 * up * op; w = .15 + .5 * up * op + .9 * ss(.75, .28, y) + (big - .5) * .5; a = op * (.42 * no * ss(4.5, .3, y) + .05) + .55 * ss(.95, .45, y) * (.35 + .65 * no) + .35 * up * op * (.4 + .6 * (V @ north > 0)) + (big - .5) * .6 - .12
        for wn, a0, a1, top, ln, st in s.streaks:
            F = frames[wn]; q = V - F.o; aa, dd = q @ F.u, q @ F.n; on = (np.abs(dd) < .12) & (y < top + .01) & (y > top - ln) & (aa > a0 - .08) & (aa < a1 + .08)
            if on.any(): f = (1 - (top - y[on]) / ln) ** 1.3; e = np.minimum(1, np.minimum(aa[on] - a0 + .08, a1 + .08 - aa[on]) / .08); ends = np.exp(-np.minimum(np.abs(aa[on] - a0), np.abs(aa[on] - a1)) / .10); d[on] += st * f * e * (.35 + .65 * ends); a[on] += .25 * st * f * e
        r = zone == 2
        if r.any(): nr = V[r] @ north > 0; g[r] = dmg[r] + .25 + (big[r] - .5) * .9 + .12 * ~nr; g[r] = g[r] if m in ('shingle', 'felt', 'moss') else dmg[r]; d[r] = (dirt[r] if m == 'flash' else 0) + .16 + (big[r] - .5) * .7 + (mid[r] - .5) * .4; w[r] = .35 + (mid[r] - .5) * .5; a[r] = np.where(nr, .50, .02) + (big[r] - .5) * 1.5 + (mid[r] - .5) * .8 + np.where(nr, .30, .16) * ss(7.2, 5.1, y[r])
        if r.any() and m in ('shingle', 'felt'):
            for R, LR_, SL_, seed, shade, cf in s.green:  # a green film where the cushions are, and round them
                q = V - R.o; aa, bb, dd = q @ R.u, q @ R.v, q @ R.n; on = r & (np.abs(dd) < .06) & (aa > -.1) & (aa < LR_ + .1) & (bb > -.1) & (bb < SL_ + .1)
                if on.any(): a[on] = .58 + (mossfield(aa[on], bb[on], SL_, seed, shade) - cf) * 2.1 + (mid[on] - .5) * .25
        if r.any():
            for R, a0, a1, top, ln, st in s.runs:
                q = V - R.o; aa, bb, dd = q @ R.u, q @ R.v, q @ R.n; w_ = a1 - a0; on = r & (np.abs(dd) < .06) & (bb < top) & (bb > top - ln) & (aa > a0 - .12) & (aa < a1 + .12)
                if on.any() and m in ('shingle', 'felt'): t = (top - bb[on]) / ln; wv = aa[on] + (noise(np.c_[bb[on] * 2.2, bb[on] * 0, bb[on] * 0 + a0], 1, 51) - .5) * .09; e = ss(a0 - .07, a0 + .03, wv) * ss(a1 + .07, a1 - .03, wv); n_ = noise(np.c_[wv * 21, bb[on] * .7, bb[on] * 0], 1, 52, 2); d[on] += st * e * (1 - t) ** .8 * (.35 + 1.1 * n_); a[on] -= .5 * e * (1 - t)
        i = zone == 1
        if i.any(): g[i] = dmg[i] + (big[i] - .5) * .2; d[i] = dirt[i] + .12 + .25 * (mid[i]) + .4 * ss(1.3, 1.0, y[i]); w[i] = .7 * ss(1.0, .5, y[i]); a[i] = .25 * ss(1.4, .9, y[i]) * big[i]
        i = zone == 4
        if i.any(): g[i] = big[i]; d[i] = .2; w[i] = .4; a[i] = 1
        out[m] = (V, T, U, np.c_[var, h], np.clip(np.c_[d, g, w, a], 0, 1))
    return out
