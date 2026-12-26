# Chapter 9's older rooms on top of chapter 7's helpers, with their own sheet of cards. Run every ev_*.py of this set as:
# node tools/dev/ev_dump.mjs /tmp/l9.json; /opt/bl/v/bin/python tools/blender/ev_x.py /tmp/l9.json   and again with LO=1 for phones
import si_lib as SL, in_kit as K, json, os, sys
import sg_lib_part as SP
from sg_lib_part import *
K.ATLAS.clear(); K.ATLAS.update(json.load(open(os.path.join(TEX, 'ev_old.json')))); SL.DK_ = SP.DK_ = DK_ = K.ATLAS['decals']
for T_ in (CL.TILE, SL.TILE, K.TILE): T_.update(flf=1.35, concf=3., fl=1.35, gr=1.6, beam=1.5, bead=1.26, conc=3., brick=1.05, moss=2.6, plast=2.4, rust=1.4, gmet=1.6, wpap=.54, glac=5., rock=2.2, cliff=2.6, snow=1.64, lino=1.2, green=1.)
GR = LAY['grid']; _H = np.array(GR['h']).reshape(GR['nz'], GR['nx'])
def gy(x, z): u, v = np.clip((np.asarray(x, float) - GR['x0']) / GR['st'], 0, GR['nx'] - 1.001), np.clip((np.asarray(z, float) - GR['z0']) / GR['st'], 0, GR['nz'] - 1.001); i, j = u.astype(int), v.astype(int); f, g = u - i, v - j; return (_H[j, i] * (1 - f) + _H[j, i + 1] * f) * (1 - g) + (_H[j + 1, i] * (1 - f) + _H[j + 1, i + 1] * f) * g
SP.gy = gy; B = LAY['boxes']; LT = {l['id']: l for l in LAY['lights']}; DO = LAY['doors']; BRASS, IRON, TRIM = '#c9a85a', '#33373a', '#e9e4d4'
def of(k, zone=None): return [b for b in B if b['kind'] == k and (zone is None or zone(b))]
def rs(seed): return np.random.default_rng(seed)
def out(n, S):
    for M in S:  # what was put on after the baking is lit in full
        if hasattr(M, 'ao'):
            for m, q in M.parts.items(): k = sum(len(t[0]) for t in q); h = np.ravel(M.ao.get(m, np.zeros(0))); M.ao[m] = np.concatenate([h, np.ones(k - len(h))]) if len(h) < k else h
    write_glb(os.path.join(MODELS, f'ev_{n}.glb.bin'), S)
def mul(c, k): return np.clip(srgb(c) * k, 0, 1)
def turn(M, a, b, fn):  # build something with one surface and give it another
    t = Mesh('t'); fn(t); [M.parts.setdefault(b if m == a else m, []).extend(q) for m, q in t.parts.items()]; return M
def beam(M, a, b, w, h, tint='#b8a68c', up=(0, 1, 0), bev=.012): return turn(M, 'wood', 'beam', lambda t: t.strut(a, b, w, h, 'wood', tint, bev if not LO else 0, up))
def bbox(M, lo, hi, tint='#b8a68c', b=.01): return turn(M, 'wood', 'beam', lambda t: t.b2(lo, hi, 'wood', tint, b))
# ---- boards laid one by one: every one has its own piece of the picture, its own tone, a rounded edge and a gap
def _strips(M, mat, L, T_, slot, down, bev=.006):
    """L: [(p0, p1, w vector (unit), n, w0, w1, k, (r, g, b) or tint)] p0..p1 middle line pieces, k = board in the picture. Each piece: face and two rounded edges"""
    bk = {}
    for it in L: bk.setdefault(it[7], []).append(it)
    for tint, Q in bk.items():
        V, F, U = [], [], []
        for P, wv, n, w0, w1, k, u0 in ((q[0], q[1], q[2], q[3], q[4], q[5], q[6]) for q in Q):
            s = len(V); m = len(P); a = slot(k); du = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / T_ + u0; wide = (w1 - w0); X = [(w0, -down, a[0]), (w0 + bev, 0, a[0] + (a[1] - a[0]) * bev / wide), (w1 - bev, 0, a[1] - (a[1] - a[0]) * bev / wide), (w1, -down, a[1])] if not LO else [(w0, 0, a[0]), (w1, 0, a[1])]
            for i in range(m): V += [P[i] + wv * x + n * d for x, d, _ in X]
            c = len(X)
            for i in range(m - 1):
                for j in range(c - 1): F.append([s + i * c + j, s + i * c + j + 1, s + (i + 1) * c + j + 1, s + (i + 1) * c + j]); U.append([(du[i], X[j][2]), (du[i], X[j + 1][2]), (du[i + 1], X[j + 1][2]), (du[i + 1], X[j][2])])
        if mat == 'bead': U = [[(b, a) for a, b in q] for q in U]  # this picture's boards stand upright, the others lie
        V = np.array(V); f = F[0]; nn = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); mid = Q[0][2]
        if LO and nn @ mid < 0 or not LO and np.cross(V[F[1][1]] - V[F[1][0]], V[F[1][2]] - V[F[1][0]]) @ mid < 0: F = [f[::-1] for f in F]; U = [q[::-1] for q in U]
        M.add(V, F, mat, tint, uv=U, ang=30)
def flslot(k): k %= 9; return (1 - .048 - (k + 1) / 9 + .006, 1 - .048 - k / 9 - .006)
def beslot(k): k %= 14; return (k / 14 + .006, (k + 1) / 14 - .004)
def tones(tint, n=6, d=.16, seed=0): r = rs(seed); return [tuple(np.round(mul(tint, 1 + d * (i / (n - 1) * 2 - 1)) * (1 + r.normal(0, .03, 3)), 3)) for i in range(n)]
def boards(M, x0, x1, z0, z1, along='x', w=.15, tint='#c9b9a2', yf=None, seed=0, step=1.2, lens=(1.8, 4.4), gap=.0035, wear=None, mat='flf', y=0., d=.16, holes=(), under=True):
    """floor; yf(x, z) its height, wear(x, z) -> factor for the tone, holes [(x0, x1, z0, z1)]"""
    r = rs(seed); yf = yf or (lambda x, z: 0.); a0, a1, b0, b1 = (x0, x1, z0, z1) if along == 'x' else (z0, z1, x0, x1); n = max(1, round((b1 - b0) / w)); w = (b1 - b0) / n; T5 = tones(tint, 7, d, seed); L = []; pos = lambda a, b, dy=0: np.array((a, y + yf(a, b) + dy, b) if along == 'x' else (b, y + yf(b, a) + dy, a)); wv = np.array((0, 0, 1.) if along == 'x' else (1., 0, 0)); H = [(h if along == 'x' else (h[2], h[3], h[0], h[1])) for h in holes]
    if LO: w0 = w; st = 2.4
    for i in range(n):
        b = b0 + (i + .5) * w; a = a0 - r.random() * lens[1]
        while a < a1:
            l = r.uniform(*lens); p, q = max(a0, a), min(a1, a + l); a += l
            if q - p < .02: continue
            cut = [(p, q)]
            for h in H:
                if h[2] < b < h[3]: cut = [c for s, e in cut for c in ((s, min(e, h[0])), (max(s, h[1]), e)) if c[1] - c[0] > .02]
            for s, e in cut:
                m = max(1, int(np.ceil((e - s) / (step if not LO else 3.)))); dy = r.normal(0, .0012); A_ = np.linspace(s + gap / 2, e - gap / 2, m + 1); k = int(r.integers(9)); u0 = r.random(); t = int(r.integers(7))
                if wear and not LO:
                    for j in range(m): f = wear(*((((A_[j] + A_[j + 1]) / 2), b) if along == 'x' else (b, (A_[j] + A_[j + 1]) / 2))); L.append((np.array([pos(A_[j], b, dy), pos(A_[j + 1], b, dy)]), wv, np.array((0, 1., 0)), -w / 2 + gap / 2, w / 2 - gap / 2, k, u0 + (A_[j] - s) / 1.35, tuple(np.round(np.array(T5[t]) * round(f * 10) / 10, 3))))
                else: L.append((np.array([pos(q_, b, dy) for q_ in A_]), wv, np.array((0, 1., 0)), -w / 2 + gap / 2, w / 2 - gap / 2, k, u0, T5[t]))
    _strips(M, mat, L, 1.35, flslot, .010, .005)
    if under and not LO:
        nn = max(1, int((a1 - a0) / 2)); [M.add([pos(p, b0, -.012), pos(p, b1, -.012), pos(q, b1, -.012), pos(q, b0, -.012)], [[0, 1, 2, 3] if along == 'x' else [0, 3, 2, 1]], 'dark', '#15110d', ao=.4) for p, q in zip(np.linspace(a0, a1, nn + 1)[:-1], np.linspace(a0, a1, nn + 1)[1:]) if not H]
def vboards(M, side, plane, a0, a1, y0, y1, w=.14, tint='#b9c0ae', holes=(), mat='bead', seed=0, d=.07, gap=.004, skip=None, T=None, step=9., warp=.0, off=0.):
    """upright boards on a wall. y0, y1: numbers or functions of a. skip(i, a) -> True: that one is gone, or (from, to) a piece of it is left"""
    r = rs(seed); f0, f1 = (f if callable(f) else (lambda a, f=f: f) for f in (y0, y1)); n = max(1, round((a1 - a0) / w)); w = (a1 - a0) / n; N_ = np.array(AX[side][1], float); wv = np.abs(np.array(AX[side][0], float)); T5 = tones(tint, 7, d, seed); L = []; slot, T_ = (flslot, 1.35) if mat == 'fl' else (beslot, 1.26)
    if mat in ('gr', 'beam'): slot = lambda k: (k * .137 % 1, k * .137 % 1 + w / 1.6); T_ = 1.6
    for i in range(n):
        a = a0 + (i + .5) * w; lo, hi = f0(a), f1(a); s = skip(i, a) if skip else False
        if s is True: continue
        seg = [(lo, hi)] if not s else [(max(lo, s[0]), min(hi, s[1]))]
        for p, q, c, e in holes:
            if p - w * .3 < a < q + w * .3: seg = [t for g in seg for t in ((g[0], min(g[1], c)), (max(g[0], e), g[1])) if t[1] - t[0] > .02]
        k = int(r.integers(14)); u0 = r.random(); t = T5[int(r.integers(7))]; dd = abs(r.normal(0, warp)) if warp else 0
        for g0, g1 in seg: m = max(1, int(np.ceil((g1 - g0) / step))); L.append((np.array([wp(side, plane, a, y, off + dd * (.3 + .7 * j / m)) for j, y in enumerate(np.linspace(g0, g1, m + 1))], float), wv, N_, -w / 2 + gap / 2, w / 2 - gap / 2, k, u0, t))
    _strips(M, mat, L, T_, slot, *((.004, .004) if mat == 'bead' else (.010, .006)))
def hboards(M, side, plane, a0, a1, y0, y1, w=.15, tint='#c9b9a2', holes=(), mat='fl', seed=0, d=.12, gap=.004, lens=(1.6, 4.2), off=0., skip=None):
    r = rs(seed); n = max(1, round((y1 - y0) / w)); w = (y1 - y0) / n; N_ = np.array(AX[side][1], float); T5 = tones(tint, 7, d, seed); L = []; wv = np.array((0, 1., 0)); slot = flslot if mat == 'fl' else beslot
    for i in range(n):
        y = y0 + (i + .5) * w; a = a0 - r.random() * lens[1]
        while a < a1:
            l = r.uniform(*lens); p, q = max(a0, a), min(a1, a + l); a += l
            seg = [(p, q)] if q - p > .02 else []
            for h in holes:
                if h[2] - w * .3 < y < h[3] + w * .3: seg = [t for g in seg for t in ((g[0], min(g[1], h[0])), (max(g[0], h[1]), g[1])) if t[1] - t[0] > .02]
            if skip and skip(i, (p + q) / 2): continue
            for s, e in seg: m = max(1, int(np.ceil((e - s) / 1.6))) if not LO else 1; L.append((np.array([wp(side, plane, c, y, off) for c in np.linspace(s + gap / 2, e - gap / 2, m + 1)], float), wv, N_, -w / 2 + gap / 2, w / 2 - gap / 2, int(r.integers(9)), r.random(), T5[int(r.integers(7))]))
    _strips(M, mat, L, 1.35, slot, .010, .005)
def grid(M, f, us, vs, mat, tint='#ffffff', uv=None, ang=60, keep=None, flip=False, tone=None):
    """a surface f(u, v) -> point, over two lists of parameters. uv(u, v, p); keep(u, v) of a cell's middle; tone(u, v) -> factor"""
    n = len(us); V = np.array([f(a, b) for b in vs for a in us], float); T_ = K.TILE.get(mat, 1.); F, U, C_ = [], [], []
    for j in range(len(vs) - 1):
        for i in range(n - 1):
            u, v = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
            if keep and not keep(u, v): continue
            q = [j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i]; c = [(us[i], vs[j]), (us[i + 1], vs[j]), (us[i + 1], vs[j + 1]), (us[i], vs[j + 1])]; w = [uv(*c[k], V[q[k]]) for k in range(4)] if uv else [(a / T_, b / T_) for a, b in c]
            F.append(q[::-1] if flip else q); U.append(w[::-1] if flip else w); C_ += [tone(u, v) if tone else 1] * 2
    n0 = len(M.parts.get(mat, [])); M.add(V, F, mat, tint, uv=U, ang=ang)
    if tone: P = M.parts[mat]; P[n0:] = [(a, b, c, np.clip(d * np.sqrt(k), 0, 1), e, o) for (a, b, c, d, e, o), k in zip(P[n0:], C_)]
    return M
# ---- small things
def crock(M, x, y, z, hx, hy, hz, yaw=0, seed=0, n=3, tint='#b8b4ac', cut=.30): return turn(M, 'rock', 'cliff', lambda t: SP.rock(t, x, y, z, hx, hy, hz, yaw, seed, n, False, tint, cut))
def card(M, c, w, h, name, rot=(0, 0, 0), mat='print', tint='#ffffff', off=0., ao=.95): return M.quad(c, w, h, mat, DK_[name], rot, tint, off, ao)
def lay(M, x, y, z, w, d, name, yaw=0, mat='decal', tint='#ffffff', ao=.9):  # lies flat, its top away from +z
    R = Rm((0, yaw, 0)); r = DK_[name]; V = [R @ np.array(v, float) + (x, y, z) for v in ((-w / 2, 0, d / 2), (w / 2, 0, d / 2), (w / 2, 0, -d / 2), (-w / 2, 0, -d / 2))]; return M.add(V, [[0, 1, 2, 3]], mat, tint, uv=[[(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]], ao=ao)
def stick(M, side, plane, a, y, w, h, name, mat='decal', d=.004, roll=0., tint='#ffffff', ao=.95): f = FACE[FC[side]]; return M.quad(wp(side, plane, a, y, d), w, h, mat, DK_[name], (f[0], f[1], roll), tint, 0, ao)
def dial(M, side, plane, a, y, w, name, d):  # a round face cut out of its square card
    f = FACE[FC[side]]; r = DK_[name]; t = np.linspace(0, 2 * P2 * 2, 33)[:-1]; c, q = np.cos(t), np.sin(t); return M.add([(w / 2 * i, w / 2 * j, 0) for i, j in zip(c, q)], [list(range(32))], 'print', '#ffffff', wp(side, plane, a, y, d), (f[0], f[1], 0), uv=[[(r[0] + (r[2] - r[0]) * (.5 + .5 * i), r[1] + (r[3] - r[1]) * (.5 + .5 * j)) for i, j in zip(c, q)]], ao=.95)
def skirt(M, side, plane, a0, a1, y=0., h=.5, k=.5, n=2.):  # dirt that gathers where a wall meets a floor
    m = max(1, round((a1 - a0) / n)); w = (a1 - a0) / m; [stick(M, side, plane, a0 + (i + .5) * w, y + h / 2, w, h, 'grime', d=.003 + .001 * (i % 2)) for i in range(m)]
def screw(M, c, r=.006, side=None, tint='#a8a69c'):
    if LO: return
    rot = {'n': (P2, 0, 0), 's': (-P2, 0, 0), 'w': (0, 0, -P2), 'e': (0, 0, P2), None: (0, 0, 0)}[side]; M.lathe([(r, 0), (r * .9, r * .35), (r * .3, r * .5)], 7, 'steel', tint, c, rot)
def cable(M, P, r=.004, tint='#1c1d1f', mat='dark', seg=6, rad=.05, n=5): M.tube(fillet(P, rad, n if not LO else 3), r, seg, mat, tint)
def curl(p, R, n=2.4, y=.006, seed=0, k=26): r = rs(seed); return [np.array(p) + (np.cos(t) * R * (1 + .08 * np.sin(t * 2.3 + seed)), y + .004 * t, np.sin(t) * R * (1 + .06 * np.sin(t * 1.7))) for t in np.linspace(0, 6.283 * n, k)]
def spool(M, c, r=.05, h=.06, tint='#b87444', rot=(0, 0, 0), flange='#d8d4c4'): M.lathe([(r, 0), (r, .005), (r * .5, .006)], 18, 'gloss', flange, c, rot, capt=False); R = Rm(rot); c2 = np.array(c) + R @ np.array((0, .006, 0)); M.lathe([(r * .78, 0), (r * .8, h * .2), (r * .79, h * .6), (r * .78, h - .012)], 18, 'cloth', tint, c2, rot, capb=False, capt=False); M.lathe([(r * .5, 0), (r, .001), (r, .006), (r * .3, .006)], 18, 'gloss', flange, np.array(c) + R @ np.array((0, h - .006, 0)), rot, capb=False)
def mug(M, x, y, z, tint='#e6e0d0', yaw=0., s=1., full=True, rim=None):
    R = Rm((0, yaw, 0)); r = .041 * s; h = .095 * s; M.lathe([(r * .82, 0), (r * .96, .006), (r, .02), (r, h - .003), (r * .97, h), (r * .90, h - .003), (r * .88, .02)], 20, 'gloss', tint, (x, y, z), capt=False); full and M.lathe([(r * .89, h * .62), (.001, h * .62)], 20, 'gloss', '#2a170c', (x, y, z), capb=False, capt=False); M.tube([np.array((x, y, z)) + R @ np.array((np.cos(t) * .026 * s + r * .95, h * .5 + np.sin(t) * .030 * s, 0)) for t in np.linspace(P2, -P2, 7)], .0055 * s, 7, 'gloss', tint)
def pcb(M, x, y, z, w=.13, d=.09, yaw=0., k=0, seed=0):
    r = rs(seed + 7); Q = Mesh('p'); Q.b2((-w / 2, 0, -d / 2), (w / 2, .0016, d / 2), 'gloss', '#1d4a34' if k == 0 else '#1c2f55', 0); lay(Q, 0, .0022, 0, w, d, f'pcb{k}', mat='print')
    for _ in range(9 if not LO else 2): a, b = r.uniform(-.4, .4) * w, r.uniform(-.36, .36) * d; s = r.random(); (Q.b2((a - .012, .002, b - .012), (a + .012, .006, b + .012), 'dark', '#17181a', .001) if s < .4 else Q.cyl((a, .002, b), (a, .002 + r.uniform(.008, .018), b), .0045, 9, 'gloss', ('#2a4a8a', '#1a1a1c', '#8a6a2a')[int(r.integers(3))]) if s < .75 else Q.b2((a - .018, .002, b - .004), (a + .018, .012, b + .004), 'gloss', '#d8d4c4', .001))
    M.merge(Q, (x, y, z), yaw)
def vise(M, x, y, z, yaw=0., tint='#4a6a78', s=1.):
    Q = Mesh('v'); q = s; Q.lathe([(.075 * q, 0), (.075 * q, .018), (.045 * q, .03), (.04 * q, .05)], 14, 'gmet', tint); Q.b2((-.045 * q, .045, -.10 * q), (.045 * q, .10 * q, .08 * q), 'gmet', tint, .008); Q.b2((-.065 * q, .10 * q, -.03 * q), (.065 * q, .165 * q, .015 * q), 'gmet', tint, .008); Q.b2((-.065 * q, .055 * q, .055 * q), (.065 * q, .165 * q, .10 * q), 'gmet', tint, .008); [Q.b2((-.066 * q, .135 * q, a * q), (.066 * q, .168 * q, b * q), 'steel', '#8f959a', .002) for a, b in ((.012, .020), (.050, .058))]
    Q.cyl((0, .085 * q, .08 * q), (0, .085 * q, .19 * q), .013 * q, 10, 'steel', '#9aa0a2'); Q.cyl((-.085 * q, .085 * q, .18 * q), (.085 * q, .085 * q, .18 * q), .006 * q, 8, 'steel', '#b0b4b4'); [Q.lathe([(.001, -.01), (.010, -.004), (.010, .004), (.001, .01)], 8, 'steel', '#b0b4b4', (e * .085 * q, .085 * q, .18 * q), (0, 0, P2)) for e in (-1, 1)]; Q.b2((-.03 * q, .10 * q, -.13 * q), (.03 * q, .14 * q, -.05 * q), 'steel', '#7d8488', .006); M.merge(Q, (x, y, z), yaw)
def irons(M, x, y, z, yaw=0., col='#c9762a'):  # soldering station: box with a dial, holder, iron in it, sponge
    Q = Mesh('i'); Q.b2((-.075, 0, -.06), (.075, .095, .06), 'coat', '#3a4650', .008); Q.b2((-.066, .012, .058), (.066, .084, .063), 'gloss', '#20262c', .002); Q.lathe([(.016, 0), (.016, .012), (.013, .016)], 14, 'dark', '#101214', (.03, .042, .063), (P2, 0, 0)); Q.lathe([(.005, 0), (.004, .004)], 8, 'gloss', '#d83a20', (-.035, .042, .063), (P2, 0, 0)); Q.b2((.13, 0, -.05), (.22, .012, .06), 'steel', '#5a6064', .003); Q.tube([(.175 + .022 * np.cos(t), .055 + t * .0052, .0 + .022 * np.sin(t)) for t in np.linspace(0, 25 if not LO else 0.1, 60 if not LO else 2)], .0022, 5, 'steel', '#b0b4b4') if not LO else None; Q.b2((.135, .012, .02), (.175, .024, .055), 'cloth', '#d8b84a', .004); a = np.array((.175, .035, -.005)); b = np.array((.215, .235, .05)); d = (b - a) / np.linalg.norm(b - a); Q.cyl(a, a + d * .06, .0035, 7, 'steel', '#9aa0a2'); Q.cyl(a + d * .06, a + d * .075, .012, 10, 'steel', '#8f959a'); Q.cyl(a + d * .075, a + d * .19, .0115, 10, 'gloss', col, r2=.0095)
    Q.tube([a + d * .19, a + d * .25, (.25, .14, .16), (.20, .008, .20), (.02, .008, .16), (-.05, .008, .10), (-.05, .02, .064)], .0035, 6, 'dark', '#17181a'); M.merge(Q, (x, y, z), yaw)
def scope(M, x, y, z, yaw=0., k=0, tint='#b9b4a2', w=.32, h=.24, d=.38):
    Q = Mesh('o'); Q.b2((-w / 2, .02, -d / 2), (w / 2, .02 + h, d / 2), 'coat', tint, .012); Q.b2((-w / 2 + .01, .03, d / 2 - .002), (w / 2 - .01, .01 + h, d / 2 + .006), 'gloss', '#4b5256', .004); [Q.cyl((a * w * .4, 0, b * d * .4), (a * w * .4, .022, b * d * .4), .014, 8, 'dark', '#141516') for a in (-1, 1) for b in (-1, 1)]
    sw, sh_ = w * .52, h * .66; cx, cy = -w * .19, .02 + h * .55; Q.b2((cx - sw / 2 - .012, cy - sh_ / 2 - .012, d / 2), (cx + sw / 2 + .012, cy + sh_ / 2 + .012, d / 2 + .018), 'dark', '#1a1c1e', .006); card(Q, (cx, cy, d / 2 + .0195), sw, sh_, f'scope{k}', mat='oscr', ao=1.)
    for i in range(3):
        for j in range(4 if not LO else 2): a, b = w * .16 + i * w * .125, .02 + h * (.86 - j * .23); s = .011 if (i + j) % 3 else .016; Q.lathe([(s, 0), (s, .012), (s * .85, .017)], 14, 'dark' if (i + j) % 2 else 'steel', '#1b1d1f' if (i + j) % 2 else '#c0c2be', (a, b, d / 2 + .006), (P2, 0, 0)); LO or Q.b2((a - .001, b, d / 2 + .02), (a + .001, b + s * .8, d / 2 + .0245), 'gloss', '#f0ece0', 0)
    [Q.lathe([(.009, 0), (.009, .014), (.006, .015)], 10, 'steel', '#c9ccca', (cx + a, .043, d / 2 + .004), (P2, 0, 0)) for a in (-.05, 0, .05)]; Q.tube([(-w / 2 - .012, .16, -d * .25), (-w / 2 - .03, .20, 0), (-w / 2 - .012, .16, d * .25)], .008, 7, 'dark', '#17181a')
    LO or [Q.b2((-w * .3 + i * .03, h + .0195, -d * .3), (-w * .3 + i * .03 + .012, h + .0215, d * .15), 'dark', '#0c0d0e', 0) for i in range(8)]; M.merge(Q, (x, y, z), yaw)
def psu(M, x, y, z, yaw=0., tint='#8a9490'): Q = Mesh('u'); Q.b2((-.11, .012, -.13), (.11, .17, .13), 'coat', tint, .008); Q.b2((-.10, .022, .128), (.10, .16, .134), 'gloss', '#d8d4c8', .003); card(Q, (-.05, .11, .1355), .075, .075, 'meter'); card(Q, (.05, .11, .1355), .075, .075, 'gauge'); [Q.lathe([(.010, 0), (.010, .018), (.007, .020)], 10, 'gloss', c, (a, .045, .134), (P2, 0, 0)) for a, c in ((-.065, '#1a1a1c'), (-.02, '#b8281c'), (.03, '#1a1a1c'), (.07, '#1a1a1c'))]; M.merge(Q, (x, y, z), yaw)
def goose(M, x, y, z, yaw=0., tint='#3d5148', lit=False, reach=.34, h=.42):  # clamp lamp on two arms
    Q = Mesh('g'); Q.lathe([(.075, 0), (.075, .014), (.02, .024)], 16, 'coat', tint); Q.cyl((0, .02, 0), (-.03, h * .78, 0), .006, 7, 'steel', '#a8acaa'); Q.cyl((.012, .02, 0), (-.018, h * .78, 0), .003, 6, 'steel', '#a8acaa'); Q.lathe([(.014, -.012), (.014, .012)], 10, 'dark', '#1b1d1f', (-.024, h * .78, 0), (P2, 0, 0)); Q.cyl((-.024, h * .78, 0), (reach * .75, h, 0), .006, 7, 'steel', '#a8acaa'); Q.lathe([(.075, 0), (.072, .02), (.045, .07), (.028, .10), (.026, .125)], 18, 'coat', tint, (reach * .80, h - .10, 0), (0, 0, .30), capb=False); Q.lathe([(.072, .002), (.069, .02), (.042, .068), (.001, .07)], 18, 'gloss', '#efece0', (reach * .80, h - .10, 0), (0, 0, .30), capb=False, capt=False, ang=60); lit and SL_bulb(Q, reach * .81, h - .095, 0, .9); M.merge(Q, (x, y, z), yaw)
def SL_bulb(M, x, y, z, s=1.): SP.bulb(M, x, y, z, s)
def shade(M, x, y, z, top, tint='#35504a', r=.20, cord=True, seed=0):  # enamel shade; its bulb hangs just inside. y = height of the light
    M.lathe([(r, 0), (r * .985, .006), (r * .96, .022), (r * .60, .095), (r * .30, .135), (.045, .16), (.040, .21), (.030, .225)], 28, 'gloss', tint, (x, y - .02, z), capb=False); M.lathe([(r * .985, .001), (r * .945, .022), (r * .585, .090), (r * .28, .128), (.03, .14)], 28, 'gloss', '#f2eee2', (x, y - .02, z), capb=False, capt=False, ang=60) ; f = M.parts['gloss']; SP.bulb(M, x, y - .005, z, 1.25)
    if cord: M.cyl((x, y + .20, z), (x, top, z), .0045, 6, 'dark', '#2a2622'); M.lathe([(.045, 0), (.045, .012), (.015, .03)][::-1] if 0 else [(.015, 0), (.045, .018), (.045, .03)], 14, 'gloss', '#d8d2c0', (x, top - .03, z))
def outlet(M, side, plane, a, y=.32, plug=False, tint='#e6e0cc'):
    onwall(M, side, plane, a - .038, a + .038, y - .06, y + .06, 0, .008, 'gloss', tint, .003); f = FC[side]
    for dy in (.026, -.026): [onwall(M, side, plane, a + s * .008 - .0018, a + s * .008 + .0018, y + dy - .002, y + dy + .010, .006, .0088, 'dark', '#0c0c0c', 0) for s in (-1, 1)]; LO or M.lathe([(.0035, 0), (.0035, .001)], 7, 'dark', '#0c0c0c', wp(side, plane, a, y + dy - .010, .0082), {'n': (P2, 0, 0), 's': (-P2, 0, 0), 'w': (0, 0, -P2), 'e': (0, 0, P2)}[side])
    screw(M, wp(side, plane, a, y, .008), .004, side)
def doorleaf(M, w, h, tint, t=.045, panels=((.16, .80), (.98, 1.90)), knob=BRASS, light=None, cols=2, hinge=-1, plate=True, mat='coat', key=True):
    """a panelled leaf standing on y 0 round its own middle, x along, both faces alike; the knob on the side away from the hinge. light: (y0, y1) glass with bars instead of the top panels"""
    b = .004 if not LO else 0; e = t / 2; st, W = .11, w / 2; pw = (w - 2 * st - (cols - 1) * .09) / cols; xs = [(-W + st + i * (pw + .09), -W + st + i * (pw + .09) + pw) for i in range(cols)]; P_ = [p for p in panels if not (light and p[1] > light[0])]
    ys = sorted([(p[0], p[1]) for p in P_] + ([light] if light else [])); y = .006
    M.b2((-W, .006, -e), (-W + st, h, e), mat, tint, b); M.b2((W - st, .006, -e), (W, h, e), mat, tint, b)
    for q0, q1 in ys + [(h, h)]: M.b2((-W + st - .002, y, -e + .0006), (W - st + .002, q0, e - .0006), mat, tint, 0 if LO else .002); y = q1
    for q0, q1 in ys:
        L_ = light and q0 == light[0]; [M.b2((xs[i][1], q0 - .002, -e + .001), (xs[i + 1][0], q1 + .002, e - .001), mat, tint, 0) for i in range(cols - 1) if not L_]
        for x0, x1 in (xs if not L_ else [(-W + st, W - st)]):
            for s in (-1, 1):
                if not LO: [M.strut(a, c, .012, .012, mat, tint, .003, up=(0, 0, 1)) for a, c in (((x0, q0 + .005, s * (e - .008)), (x1, q0 + .005, s * (e - .008))), ((x0, q1 - .005, s * (e - .008)), (x1, q1 - .005, s * (e - .008))), ((x0 + .005, q0, s * (e - .008)), (x0 + .005, q1, s * (e - .008))), ((x1 - .005, q0, s * (e - .008)), (x1 - .005, q1, s * (e - .008))))]
            if L_:
                M.quad(((x0 + x1) / 2, (q0 + q1) / 2, 0), x1 - x0, q1 - q0, 'oglas', [0, 0, 1, 1]); [M.b2(((x0 + x1) / 2 - .011, q0, -e + .008), ((x0 + x1) / 2 + .011, q1, e - .008), mat, tint, b)]; M.b2((x0, (q0 + q1) / 2 - .011, -e + .008), (x1, (q0 + q1) / 2 + .011, e - .008), mat, tint, b)
            else: M.b2((x0, q0, -e + .014), (x1, q1, e - .014), mat, tint, 0); M.b2((x0 + .035, q0 + .035, -e + .005), (x1 - .035, q1 - .035, e - .005), mat, tint, .012 if not LO else 0)
    kx = -hinge * (W - .065)
    for s in (-1, 1):
        if plate: M.b2((kx - .024, .88, s * e - .001), (kx + .024, 1.10, s * e + s * .004), 'steel', knob, .002)
        M.lathe([(.024, 0), (.022, .006), (.010, .010), (.009, .030), (.020, .038), (.029, .050), (.030, .060), (.024, .070), (.001, .074)], 20, 'steel', knob, (kx, 1.02, s * e), (s * P2, 0, 0))
        if key: M.b2((kx - .003, .905, s * (e + .004)), (kx + .003, .93, s * (e + .0046)), 'dark', '#0b0b0b', 0)
        LO or [M.lathe([(.004, 0), (.003, .002)], 6, 'steel', '#8a7440', (kx, y_, s * (e + .004)), (s * P2, 0, 0)) for y_ in (.893, 1.087)]
        [M.cyl((hinge * W, y_, s * (e - .002)), (hinge * W, y_ + .09, s * (e - .002)), .007, 8, 'steel', knob) for y_ in (.18, h - .30)] if s == 1 else None
    return M
def frame9(M, side, plane, a, b, h, tint=TRIM, w=.09, d=.022, y=0., cap=True):  # flat casing with a head, round a door
    for p, q in ((a - w, a), (b, b + w)): onwall(M, side, plane, p, q, y, y + h + .001, 0, d, 'coat', tint, .004); onwall(M, side, plane, p - .004, q + .004, y, y + .20, 0, d + .008, 'coat', tint, .004)
    onwall(M, side, plane, a - w - .01, b + w + .01, y + h, y + h + w + .02, 0, d + .004, 'coat', tint, .004); cap and onwall(M, side, plane, a - w - .03, b + w + .03, y + h + w + .02, y + h + w + .045, 0, d + .03, 'coat', tint, .005)
def jambs(M, axis, x, z, w, t, h, y=0., tint=TRIM):  # lining of a doorway in a wall of thickness 2t. axis 'x': the doorway runs along x at z
    for s in (-1, 1): p, q = ((x + s * w - .001 - (.03 if s < 0 else 0), y, z - t - .003), (x + s * w + .001 + (.03 if s > 0 else 0), y + h, z + t + .003)) if axis == 'x' else ((x - t - .003, y, z + s * w - .001 - (.03 if s < 0 else 0)), (x + t + .003, y + h, z + s * w + .001 + (.03 if s > 0 else 0))); M.b2(p, q, 'coat', tint, 0)
    M.b2(*(((x - w - .03, y + h, z - t - .003), (x + w + .03, y + h + .03, z + t + .003)) if axis == 'x' else ((x - t - .003, y + h, z - w - .03), (x + t + .003, y + h + .03, z + w + .03))), 'coat', tint, 0)
def fern(M, x, y, z, s=.5, n=9, seed=0, tint='#5f8a3a', wet=1.):
    r = rs(seed + 31); n = n if not LO else 5
    for i in range(n):
        a = i * 2.4 + r.normal(0, .3); l = s * r.uniform(.7, 1.15); up = r.uniform(.5, .95); m = 13 if not LO else 5; t = np.linspace(0, 1, m); P = np.stack([np.cos(a) * l * t * (1 - .12 * t), l * up * (t - .95 * t ** 2.3), np.sin(a) * l * t * (1 - .12 * t)], 1) + (x, y, z); V, F = [], []; side_ = np.array((-np.sin(a), 0, np.cos(a)))
        for j in range(1, m):
            d = P[j] - P[j - 1]; w = l * .21 * np.sin(np.pi * min(1, (t[j] * .86 + .13))) ** .8
            for q in (-1, 1): k = len(V); b = P[j - 1] * .6 + P[j] * .4; e = b + side_ * q * w + d * .9 - (0, w * .28, 0); V += [P[j - 1] + d * .1, b + side_ * q * w * .45 - d * .12, e, b + side_ * q * w * .5 + d * .78]; F += [[k, k + 1, k + 2, k + 3] if q > 0 else [k + 3, k + 2, k + 1, k]]
        M.add(np.array(V), F, 'green', mul(tint, r.uniform(.6, 1.25)), ang=20, ao=.85); LO or M.tube(P, .0022, 3, 'green', '#6a5a30')
def glow(M, prof, n, at=(0, 0, 0), rot=(0, 0, 0), sw='c_warm', mat='lamp'):  # turned piece that shines in one colour
    r = K.ATLAS['signs'][sw]; m = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2); n = n if not LO else max(8, n // 2); V = [(q * np.cos(a), h, q * np.sin(a)) for q, h in prof for a in np.arange(n) * 6.2832 / n]; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j][::-1] for i in range(len(prof) - 1) for j in range(n)]; M.add(np.array(V), F, mat, '#ffffff', at, rot, uv=[[m] * 4] * len(F), ang=70, ao=1.)
# ---- what the three of them were building: white shells over dark frames, near enough to people
WHT_, FR = '#e9e6dc', '#2b2e31'
def ell(c, rx, ry, rz, n=9, lo=-1., hi=1.): return [(np.array(c, float) + (0, ry * t, 0), max(.004, rx * np.sqrt(max(0, 1 - t * t))), max(.004, rz * np.sqrt(max(0, 1 - t * t)))) for t in np.sin(np.linspace(np.arcsin(lo), np.arcsin(hi), n))]
def rhead(M, x, y, z, yaw=0., tilt=0., eyes=True, openb=False, tint=WHT_, s=1.):  # stands on its neck. 24 cm high
    Q = Mesh('h'); Q.lathe([(.045 * s, 0), (.045 * s, .035 * s), (.036 * s, .04 * s), (.036 * s, .06 * s)], 14, 'dark', FR); loft(Q, [((0, .05 * s, -.005), .045 * s, .05 * s), ((0, .065 * s, 0), .066 * s, .074 * s), ((0, .11 * s, .004), .078 * s, .092 * s), ((0, .16 * s, 0), .080 * s, .094 * s), ((0, .205 * s, -.006), .070 * s, .083 * s), ((0, .235 * s, -.012), .046 * s, .056 * s), ((0, .247 * s, -.016), .012 * s, .016 * s)], 'gloss', tint, 24)
    loft(Q, [((0, .085 * s, .058 * s), .046 * s, .036 * s, 2.6), ((0, .12 * s, .066 * s), .058 * s, .036 * s, 2.6), ((0, .165 * s, .064 * s), .058 * s, .036 * s, 2.6), ((0, .195 * s, .050 * s), .044 * s, .036 * s, 2.6)], 'gloss', '#17191b', 20)
    if eyes: [(Q.lathe([(.0165 * s, 0), (.0165 * s, .004), (.012 * s, .006)], 18, 'steel', '#8f9496', (e * .026 * s, .142 * s, .0985 * s), (P2, 0, 0)), Q.lathe([(.011 * s, .004), (.009 * s, .007), (.001, .008)], 14, 'gloss', '#c9d6da', (e * .026 * s, .142 * s, .0985 * s), (P2, 0, 0))) for e in (-1, 1)]
    [Q.lathe([(.02 * s, 0), (.02 * s, .010), (.014 * s, .013)], 14, 'dark', FR, (e * .076 * s, .135 * s, 0), (0, 0, -e * P2)) for e in (-1, 1)]; LO or [Q.tube([(e * .02, .02, -.03), (e * .035, -.02, -.05), (e * .06, .004, -.09), (e * .12, .004, -.10)], .003, 5, 'dark', c) for e, c in ((-1, '#8a2a22'), (1, '#1a1a1c'), (-.4, '#2a4a7a'))]
    M.merge(tilted(Q, tilt), (x, y, z), yaw)
def tilted(Q, a, ax=0, piv=(0, 0, 0)):
    if not a: return Q
    R = Rm((a, 0, 0) if ax == 0 else (0, 0, a)); p = np.array(piv, float)
    for m in Q.parts: Q.parts[m] = [((t[0] - p) @ R.T + p, t[1] @ R.T, t[2], t[3], (t[4] - p) @ R.T + p, t[5]) for t in Q.parts[m]]
    return Q
def limb(M, a, b, r0, r1, tint=WHT_, bulge=1.18):  # one shelled bone with dark ends
    a, b = np.array(a, float), np.array(b, float); d = b - a; f = lambda t: a + d * t; loft(M, [(f(.10), r0 * .55, r0 * .55), (f(.12), r0 * .92, r0 * .92), (f(.30), r0 * bulge, r0 * bulge), (f(.60), (r0 + r1) / 2 * 1.06, (r0 + r1) / 2 * 1.06), (f(.87), r1 * .95, r1 * .95), (f(.90), r1 * .55, r1 * .55)], 'gloss', tint, 16); M.cyl(a, f(.12), r0 * .55, 12, 'dark', FR); M.cyl(f(.88), b, r1 * .55, 12, 'dark', FR)
def joint(M, c, r, ax=(1, 0, 0)): a = np.array(ax, float) * r * .9; c = np.array(c, float); M.cyl(c - a, c + a, r, 16, 'dark', FR); M.cyl(c - a * 1.12, c + a * 1.12, r * .55, 12, 'steel', '#9aa0a2')
def rhand(M, c, d, up=(0, 1, 0), s=1., curl_=.25, right=1, shell=True):  # c wrist, d the way the fingers point, up the back of the hand
    c, d, u = np.array(c, float), np.array(d, float), np.array(up, float); d /= np.linalg.norm(d); u -= d * (u @ d); u /= np.linalg.norm(u); w = np.cross(d, u) * right; P = lambda x, y, z: c + (w * x + d * y + u * z) * s
    M.cyl(P(0, -.01, 0), P(0, .02, 0), .022 * s, 12, 'dark', FR); loft(M, [(P(0, .02, 0), .018 * s, .015 * s, 3), (P(0, .04, .002), .034 * s, .018 * s, 3), (P(0, .085, .003), .040 * s, .017 * s, 3), (P(0, .10, .001), .038 * s, .012 * s, 3)], 'gloss' if shell else 'dark', WHT_ if shell else FR, 14)
    for i, l in enumerate((.072, .082, .076, .060)):
        x = -.030 + i * .020; a = curl_ * (1 + .15 * i); p = P(x, .098, 0); q0 = p
        for k, f in enumerate((.45, .32, .23)): t = a * (k + 1); q1 = q0 + (d * np.cos(t) - u * np.sin(t)) * l * f * s; M.cyl(q0, q1, .0082 * s * (1 - .08 * k), 9 if not LO else 5, 'dark' if k % 2 else 'gloss', FR if k % 2 else WHT_); q0 = q1
    q0 = P(-.036, .045, -.004); [M.cyl(p, q, .0092 * s, 9 if not LO else 5, m, t) for p, q, m, t in ((q0, P(-.066, .070, -.012), 'gloss', WHT_), (P(-.066, .070, -.012), P(-.074, .100, -.020), 'dark', FR))]
def rarm(M, a, b, c, s=1., right=1, up=(0, 1, 0), curl_=.25): limb(M, a, b, .042 * s, .036 * s); joint(M, b, .034 * s, np.cross(np.array(b, float) - a, np.array(up, float)) / (np.linalg.norm(np.cross(np.array(b, float) - a, np.array(up, float))) + 1e-9)); limb(M, b, c, .036 * s, .026 * s); d = np.array(c, float) - b; rhand(M, c, d, up, s, curl_, right)
def rtorso(M, x, y, z, yaw=0., open_=True, h=.46):  # from the hips up to the neck, the front panel off
    Q = Mesh('t'); prof = [(0, .105, .075), (.05, .125, .088), (.16, .150, .100), (.28, .185, .118), (.36, .190, .115), (.41, .150, .092), (.44, .070, .062)]
    t = np.linspace(0, 6.2832, 41 if not LO else 17); q = lambda a, v: (np.interp(v, range(7), [p[1] for p in prof]) * np.sign(np.sin(a)) * abs(np.sin(a)) ** .82, np.interp(v, range(7), [p[0] for p in prof]), np.interp(v, range(7), [p[2] for p in prof]) * np.sign(np.cos(a)) * abs(np.cos(a)) ** .82); keep = (lambda a, v: not (1.3 < v < 4.7 and (a < .78 or a > 5.5))) if open_ else None
    grid(Q, q, t, np.linspace(0, 6, 25 if not LO else 7), 'gloss', WHT_, None, 50, keep=keep); grid(Q, lambda a, v: tuple(np.array(q(a, v)) * (.94, 1, .94)), t, np.linspace(0, 6, 13 if not LO else 7), 'dark', '#1d2022', None, 50, keep=keep, flip=True)
    if open_:
        Q.b2((-.03, .06, -.03), (.03, .40, .02), 'steel', '#7d8488', .004); [Q.b2((-.10, y_, -.02), (.10, y_ + .02, .04), 'steel', '#8f959a', .003) for y_ in (.12, .22, .32)]; pcb(Q, 0, 0, 0) if 0 else Q.b2((-.055, .235, .042), (.055, .315, .046), 'gloss', '#1d4a34', 0); card(Q, (0, .275, .0465), .105, .075, 'pcb0'); Q.cyl((-.06, .15, .05), (.06, .15, .05), .026, 14, 'steel', '#b0762e'); [Q.tube([(a, .13, .05), (a * 1.3, .20, .085), (a * .9, .27, .07), (a * .6, .33, .05)], .0045, 6, 'dark', c) for a, c in ((-.08, '#a83226'), (.08, '#26447a'), (.06, '#c9a22a'), (-.05, '#1a1a1c'))]
    [joint(Q, (s * .195, .355, 0), .042, (1, 0, 0)) for s in (-1, 1)]; Q.cyl((0, .42, 0), (0, .485, 0), .038, 14, 'dark', FR); Q.lathe([(.10, -.03), (.10, .0)], 18, 'dark', FR); M.merge(Q, (x, y, z), yaw)
