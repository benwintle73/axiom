# Alder Reach's additions to city_lib: its atlases, walls with holes, windows, roof slopes, leaf clouds. Same rules: Y up, metres, vertex colour rgb = sqrt(linear tint), a = AO.
import city_lib as cl; from city_lib import *
SB = json.load(open(os.path.join(TEX, 'sb_atlas.json'))); cl.TILE.update(board=2.4, shingle=2.4, bark=1.2, dglass=1.); SOFT = ('leafs', 'card', 'mark', 'glass', 'win', 'warm'); cl.CARDS = SOFT
UP = np.array([0., 1, 0]); r_ = lambda a, b: a + (b - a) * rng.random(); V3 = lambda *a: np.array(a, float)
class M(Mesh):
    def bake(s, *a, **k):
        soft = {m: s.parts.pop(m) for m in list(s.parts) if m in SOFT}; Mesh.bake(s, *a, **k) if s.parts else setattr(s, 'ao', {}); s.parts.update(soft)
        for m, q in soft.items(): s.ao[m] = np.array([[t[5] if t[5] >= 0 else 1.] * 3 if np.ndim(t[5]) == 0 else t[5] for t in q], float)
        return s
    # rectangle with holes. o: left bottom corner seen from outside, u: to the right. holes [(a0,b0,a1,b1)]
    def face(s, o, u, w, h, mat, tint, holes=(), b0=0., **k):
        o, u = V3(*o), V3(*u); T = cl.TILE.get(mat, 1.); A = sorted({0., w} | {float(np.clip(q[i], 0, w)) for q in holes for i in (0, 2)}); B = sorted({b0, h} | {float(np.clip(q[i], b0, h)) for q in holes for i in (1, 3)}); step = 1e9 if LO else 2.6
        def cut(X): 
            o_ = [X[0]]
            for x in X[1:]: n = max(1, int(np.ceil((x - o_[-1]) / step - 1e-6))); p = o_[-1]; o_ += [p + (x - p) * i / n for i in range(1, n + 1)]
            return o_
        A, B = cut(A), cut(B); off = rng.random() * 3 if mat != 'board' else rng.random() * 2; V, F, ix = [], [], {}
        def vi(a, b): return ix.setdefault((round(a, 4), round(b, 4)), len(ix))
        for a, a2 in zip(A[:-1], A[1:]):
            for b, b2 in zip(B[:-1], B[1:]):
                if any(q[0] - 1e-6 <= a and a2 <= q[2] + 1e-6 and q[1] - 1e-6 <= b and b2 <= q[3] + 1e-6 for q in holes): continue
                F.append([vi(a, b), vi(a2, b), vi(a2, b2), vi(a, b2)])
        P = list(ix); V = [o + u * a + UP * b for a, b in P]; return s.add(V, F, mat, tint, uv=[[((P[i][0]) / T + off, (P[i][1] + o[1]) / T) for i in f] for f in F], **k) if F else s
    def poly(s, o, u, pts, mat, tint, **k):  # polygon in the plane of a wall, ccw from outside
        o, u = V3(*o), V3(*u); T = cl.TILE.get(mat, 1.); return s.add([o + u * a + UP * b for a, b in pts], [list(range(len(pts)))], mat, tint, uv=[[(a / T, (b + o[1]) / T) for a, b in pts]], **k)
    def ob(s, o, u, a0, a1, b0, b1, d0, d1, mat='paint', tint='#ffffff', skip='', **k):  # box in wall coordinates: along, up, out
        o, u = V3(*o), V3(*u); n = np.cross(u, UP); C = [o + u * a + UP * b + n * d for d in (d0, d1) for b in (b0, b1) for a in (a0, a1)]; F = dict(o=[4, 5, 7, 6], i=[1, 0, 2, 3], t=[6, 7, 3, 2], b=[0, 1, 5, 4], r=[5, 1, 3, 7], l=[0, 4, 6, 2]); return s.add(C, [f for q, f in F.items() if q not in skip], mat, tint, **k)
    def slope(s, A, B, C, D, mat='shingle', tint='#ffffff', th=.14, trim='#ffffff', under=True, seg=3.):  # A B eave left to right seen from outside, C D ridge right to left
        A, B, C, D = (V3(*p) for p in (A, B, C, D)); L = np.linalg.norm(B - A); H = np.linalg.norm(D - A - (B - A) * ((D - A) @ (B - A)) / L ** 2); T = cl.TILE.get(mat, 1.); e = (B - A) / L; q = lambda p: ((p - A) @ e / T, np.linalg.norm((p - A) - e * ((p - A) @ e)) / T); n = np.cross(B - A, D - A); n /= np.linalg.norm(n)
        nx = 1 if LO else max(1, round(L / seg)); ny = 1 if LO else max(1, round(H / seg)); V = []; F = []
        for j in range(ny + 1):
            for i in range(nx + 1): a = A + (D - A) * j / ny; b = B + (C - B) * j / ny; V.append(a + (b - a) * i / nx)
        for j in range(ny):
            for i in range(nx): k = j * (nx + 1) + i; F.append([k, k + 1, k + nx + 2, k + nx + 1] if np.linalg.norm(V[k + nx + 2] - V[k + nx + 1]) > 1e-4 else [k, k + 1, k + nx + 1])
        off = rng.random() * 2; s.add(V, F, mat, tint, uv=[[(q(V[i])[0] + off, q(V[i])[1]) for i in f] for f in F]); W = [A, B, C, D] if np.linalg.norm(C - D) > 1e-4 else [A, B, C]; X = [p - n * th for p in W]; m = len(W)
        if under: s.add(X, [list(range(m))[::-1]], 'paint', trim)
        s.add(W + X, [[i, i + m, (i + 1) % m + m, (i + 1) % m] for i in range(m)], 'paint', trim); return s
    def solar(s, A, B, C, D, na, nb, a0=.12, a1=.88, b0=.2, b1=.86):
        A, B, C, D = (V3(*p) for p in (A, B, C, D)); n = np.cross(B - A, D - A); n /= np.linalg.norm(n); P = lambda a, b: A + (B - A) * a + ((D - A) * (1 - a) + (C - B) * a) * b + n * .07; r = SB['cards']['solar']; g = .004
        for i in range(na):
            for j in range(nb):
                q = [P(a0 + (a1 - a0) * (i + x) / na, b0 + (b1 - b0) * (j + y) / nb) for x, y in ((g, g * 2), (1 - g, g * 2), (1 - g, 1 - g * 2), (g, 1 - g * 2))]; s.add(q, [[0, 1, 2, 3]], 'card', '#ffffff', uv=[[(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]], ao=1.)
        q = [P(a, b) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; s.add(q + [p - n * .08 for p in q], [[i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4] for i in range(4)], 'metal', '#8a9094'); return s
    def quad(s, c, w, h, mat, rect, rot=(0, 0, 0), tint='#ffffff', off=0, ao=1., R=None, bend=0, sheet=None):  # atlas picture facing +z before rot
        r = SB[sheet or ('leaves' if mat == 'leafs' else 'cards')][rect] if isinstance(rect, str) else rect; V = [(-w / 2, -h / 2, off), (w / 2, -h / 2, off), (w / 2, h / 2, off), (-w / 2, h / 2, off)]; return s.add(V, [[0, 1, 2, 3]], mat, tint, c, rot, uv=[[(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]], ao=ao)
    def pic(s, o, u, a, b, w, h, rect, d=.006, mat='card', tint='#ffffff', ao=1.):  # picture on a wall, centre (a, b)
        o, u = V3(*o), V3(*u); n = np.cross(u, UP); r = SB['cards'][rect]; c = o + u * a + UP * b + n * d; V = [c + u * x * w / 2 + UP * y * h / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return s.add(V, [[0, 1, 2, 3]], mat, tint, uv=[[(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]], ao=ao)
    def leaf(s, p, n, w, rect, h=None, tint='#ffffff', ao=1., roll=None, face=None):  # one leaf card at p, facing `face` (default n), shaded with normal n
        h = h or w; f = V3(*(n if face is None else face)); f /= np.linalg.norm(f); a = np.cross(UP, f); a = V3(1, 0, 0) if np.linalg.norm(a) < .1 else a / np.linalg.norm(a); b = np.cross(f, a); t = rng.random() * 6.28 if roll is None else roll; a, b = a * np.cos(t) + b * np.sin(t), b * np.cos(t) - a * np.sin(t); r = SB['leaves'][rect]; p = V3(*p); n = V3(*n); n /= np.linalg.norm(n); q = [p - a * w / 2 - b * h / 2, p + a * w / 2 - b * h / 2, p + a * w / 2 + b * h / 2, p - a * w / 2 + b * h / 2]; U = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]; col = np.sqrt(np.clip(srgb(tint) * (1 + rng.normal(0, .05)), 0, 1)); N = np.array([n, n, n])
        for i in ((0, 1, 2), (0, 2, 3)): s.parts.setdefault('leafs', []).append((np.array([q[k] for k in i]), N, np.array([U[k] for k in i]), col, p, float(ao)))
        return s
    # window in a wall: casing, sill, sash and a room behind the glass. real: only the outer half of the reveal and the casing, for walls you can look through
    def window(s, o, u, a0, b0, a1, b1, trim='#f2f0ea', cell=1., lamp=0., grime=.75, real=False, bars=(2, 2), head=True, deep=.08, seed=None, sill=True):
        t = .10; rv = .12 if real else deep; k = dict(mat='paint', tint=trim)
        s.ob(o, u, a0 - t, a0, b0 - .02, b1 + t, 0, .035, skip='i', **k); s.ob(o, u, a1, a1 + t, b0 - .02, b1 + t, 0, .035, skip='i', **k); s.ob(o, u, a0, a1, b1, b1 + t, 0, .035, skip='ilr', **k)
        if head and not LO: s.ob(o, u, a0 - t - .03, a1 + t + .03, b1 + t, b1 + t + .045, 0, .05, skip='i', **k)
        if sill: s.ob(o, u, a0 - t - .03, a1 + t + .03, b0 - .07, b0, -.02, .05, skip='i', **k)
        O, U_ = V3(*o), V3(*u); n = np.cross(U_, UP); C = lambda a, b, d: O + U_ * a + UP * b + n * d
        for p, q in (((a0, b0), (a1, b0)), ((a1, b0), (a1, b1)), ((a1, b1), (a0, b1)), ((a0, b1), (a0, b0))): s.add([C(*p, 0), C(*q, 0), C(*q, -rv), C(*p, -rv)], [[0, 1, 2, 3]], 'paint', trim)
        if real: return s
        sd = rng.integers(1, 255) / 255 if seed is None else seed; s.add([C(a0, b0, -rv), C(a1, b0, -rv), C(a1, b1, -rv), C(a0, b1, -rv)], [[0, 1, 2, 3]], 'win', V3(1. if cell == 1. else (cell / 8 + .02), lamp, grime) ** 2, uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]], ao=sd)
        nx, ny = bars; w = .035
        for i in range(0 if not LO else 1, nx + (0 if LO else 1)): x = np.clip(a0 + (a1 - a0) * i / nx, a0 + w / 2, a1 - w / 2); s.ob(o, u, x - w / 2, x + w / 2, b0, b1, -rv, -rv + .03, skip='itb', **k)
        for j in range(0 if not LO else 1, ny + (0 if LO else 1)): y = np.clip(b0 + (b1 - b0) * j / ny, b0 + w / 2, b1 - w / 2); s.ob(o, u, a0, a1, y - w / 2, y + w / 2, -rv, -rv + (.035 if j != ny / 2 else .05), skip='ilr', **k)
        return s
    def door(s, o, u, a0, a1, h, rect='door0', tint='#6a8a86', trim='#f2f0ea', deep=.07, b0=0.):
        s.ob(o, u, a0 - .11, a0, b0, h + .11, 0, .035, 'paint', trim, skip='i'); s.ob(o, u, a1, a1 + .11, b0, h + .11, 0, .035, 'paint', trim, skip='i'); s.ob(o, u, a0, a1, h, h + .11, 0, .035, 'paint', trim, skip='ilr'); s.ob(o, u, a0, a1, b0, h, -deep - .01, -deep, 'paint', trim, skip='iltbr') ; return s.pic(o, u, (a0 + a1) / 2, (b0 + h) / 2, a1 - a0, h - b0, rect, -deep + .004, tint=tint, ao=.8)
    def warm(s, c, d, col=(1, 1, 1), rot=(0, 0, 0)): F = cl._box(*[round(float(x), 5) for x in d], 0, 1); return s.add(F[0], F[1], 'warm', V3(*col), c, rot, uv=lambda v, n: (0, 0), ao=1.)
WALLS = lambda W, D: dict(f=((-W / 2, 0, D / 2), (1, 0, 0), W), r=((W / 2, 0, D / 2), (0, 0, -1), D), b=((W / 2, 0, -D / 2), (-1, 0, 0), W), l=((-W / 2, 0, -D / 2), (0, 0, 1), D))
def bake_write(name, L, rays=26, dist=1.6, ground=0., floor=.25):
    for m in L: m.bake(rays, dist, ground, floor)
    write_glb(f'{MODELS}/{name}.glb.bin', L)
