# Helpers for chapter 10's street, hotel and hill (wn_stair, wn_hotel, wn_regent, wn_street, wn_hill, wn_far, wn_things), on top of the hospital's wn_nkit.
# node tools/dev/wn_dump_street.mjs /tmp/l.json; SCAN=folder of scans /opt/bl/v/bin/python tools/blender/wn_regent.py /tmp/l.json     and again with LO=1 for phones
from wn_nkit import *
import wn_nkit as NK, gzip
NPANE = {k: list(CD[k]) for k in ('frost0', 'frost1')}; OC = json.load(open(os.path.join(TEX, 'wn_ocards.json'))); CD.clear(); CD.update(OC); CARD.clear(); CARD.update(OC)
EV.SR.clear(); EV.SR.update(json.load(open(os.path.join(TEX, 'wn_oscan.json')))); REG[:] = ['one', 'h0', 'h1', 'h2', 'h3', 'h4', 'h5', 'stove', 'car6', 'posts', 'fail']  # the same list stands in art_old.js
FOLD.update(print='ocards', frost='ocards', decal='ocards', cards='ocards', scan='oscan', lamp='olamp', concrete='stone'); OWN2 = dict(ofrost=1., obuff=2.5, odam=1.3, otin=1.2, foak=2.2, oclap=2.0, ofar=1., fwet=2.4)
for T_ in (K.TILE, SI.TILE, TILE): T_.update(OWN2)
MINE.update(OWN2, ('ocards', 'oscan', 'olamp', 'osnow')); FOLD.pop('concrete')
_ic = icicles
def icicles(M, a, b, n=20, l=.35, seed=0): return _ic(M, a, b, n if LO else max(2, int(n * .8)), l, abs(int(seed)))
SM = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def lying(f):  # what lies on the ground out of doors is drawn with the ground's own snow
    def g(M, *a, **k):
        n = len(M.parts.get('snow', [])); r = f(M, *a, **k); q = M.parts.get('snow', [])
        if len(q) > n: M.parts.setdefault('osnow', []).extend(q[n:]); del q[n:]
        if not q: M.parts.pop('snow', None)
        return r
    return g
skirt_in, skirt = skirt, lying(skirt)
road = lambda z: 12 + np.clip((z + 106) / -84, 0, 1)
hillx = lambda z: float(np.interp(-z, 190 + np.arange(150), LAY['hillX']))
def lights(): return {l['id']: l for l in LAY['lights']}
# ---- models of earlier chapters, read back from their file
_gl = {}
def glb(file, mesh, lo=None):  # {material: (P, N, U, C)} as triangles
    lo = LO if lo is None else lo; p = os.path.join(MODELS, file + ('_lo' if lo else '') + '.glb.bin'); key = (p, mesh)
    if key in _gl: return _gl[key]
    b = gzip.decompress(open(p, 'rb').read()); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + l]); B_ = b[28 + l:]; DT = {5126: '<f4', 5122: '<i2', 5123: '<u2', 5121: 'u1', 5120: 'i1', 5125: '<u4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(DT[a['componentType']]); n = NC[a['type']]; st = v.get('byteStride', 0) or t.itemsize * n; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); r = np.ndarray((a['count'], n), t, B_, o, (st, t.itemsize)).copy(); return r / float(np.iinfo(t).max) if a.get('normalized') else r
    R = {}
    for m in j['meshes']:
        if m['name'] != mesh: continue
        for q in m['primitives']: a = q['attributes']; I = acc(q['indices']).ravel().astype(int); f = lambda k, d: acc(a[k])[I][:, :d].reshape(-1, 3, d).astype(float); R[j['materials'][q['material']]['name']] = (f('POSITION', 3), f('NORMAL', 3), f('TEXCOORD_0', 2), acc(a['COLOR_0'])[I].reshape(-1, 3, 4).astype(float))
    assert R, (file, mesh); _gl[key] = R; return R
def lay_(M, R, at, yaw=0., s=1., to={}, tint={}, drop=()):  # to: other material names; tint: linear factor per material
    A = Rm((0, yaw, 0)); s = np.ones(3) * np.array(s)
    for m, (P, N, U, C) in R.items():
        if m in drop: continue
        q = M.parts.setdefault(to.get(m, m), []); P2_ = (P * s) @ A.T + np.array(at, float); n = N / s; n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; n = n @ A.T; c = np.clip(C[:, 0, :3] * np.sqrt(np.array(tint.get(m, 1.))), 0, 1)
        q.extend((P2_[i], n[i], U[i], c[i], P2_[i].mean(0), -1) for i in range(len(P2_)))
def tri_(Q, skip=('ocards', 'cards', 'print', 'frost', 'lamp', 'ice', 'snow')): L_ = [t[0] for m, q in Q.parts.items() if m not in skip for t in q]; return np.array(L_)
def blanket(M, Q, t=.18, step=.14, ymin=-1e9, up=.30, seed=0, mat='snow', wind=(.5, .35), clip=None, skip=None, at=(0, 0, 0), yaw=0., brk=.30):  # the snow that has come down on Q: thick in the middle of what looks up, gone at its edges
    T = tri_(Q, skip) if skip else tri_(Q); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); bvh = K.BVHTree.FromPolygons([tuple(v) for v in T.reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(T) * 3, 3)]); step *= 1.9 if LO else 1; x0, x1, z0, z1 = clip or (lo[0], hi[0], lo[2], hi[2]); e = .015
    X, Z = np.linspace(x0 + e, x1 - e, max(3, int((x1 - x0) / step) + 2)), np.linspace(z0 + e, z1 - e, max(3, int((z1 - z0) / step) + 2)); H = np.full((len(Z), len(X)), np.nan)
    for j, z in enumerate(Z):
        for i, x in enumerate(X):
            r = bvh.ray_cast(K.Vector((x, hi[1] + 1, z)), K.Vector((0, -1, 0)))
            if r[0] is not None and abs(r[1][1]) > up and r[0][1] > ymin: H[j, i] = r[0][1]
    ok = ~np.isnan(H); G = np.where(ok, H, 0.); from scipy import ndimage as ND; sx, sz = X[1] - X[0], Z[1] - Z[0]
    flat = ok.copy(); g = np.where(ok, H, -99.); flat &= (g - ND.minimum_filter(g, 3, mode='constant', cval=-99.)) < brk; d = ND.distance_transform_edt(np.pad(flat, 1), sampling=(sz, sx))[1:-1, 1:-1]
    W = ND.gaussian_filter(ok.astype(float), 1.0); S_ = np.where(ok, ND.gaussian_filter(G, 1.0) / np.maximum(W, 1e-3), 0); f = np.sqrt(np.clip(1 - (1 - np.clip(d / (t * 1.7), 0, 1)) ** 2, 0, 1)); xx, zz = np.meshgrid(X, Z); n = fb(xx * 1.7 + seed * 3.3, zz * 1.7 + seed); Y = np.where(ok, np.maximum(G - .004, G * (1 - f) + S_ * f) + t * f * (.62 + .7 * n), 0); F = []
    for j in range(len(Z) - 1):
        for i in range(len(X) - 1):
            q = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
            if all(ok[a] for a in q) and max(G[a] for a in q) - min(G[a] for a in q) < brk * 1.4 + .25 * sx and max(Y[a] - G[a] for a in q) > .012: F.append([a * len(X) + b for a, b in q])
    if not F: return
    V = np.stack([xx, Y, zz], -1).reshape(-1, 3); V = V @ Rm((0, yaw, 0)).T + np.array(at, float); use = sorted({v for f in F for v in f}); k = {v: i for i, v in enumerate(use)}; M.add(V[use], [[k[v] for v in f] for f in F], mat, SNW, ang=80)
def pack(M, x, z, y0, y1, r, seed=0, a0=2.3, w=1.15, t=.05, top=1.):  # snow driven against the north-west of a post
    n = max(2, int((y1 - y0) / (.22 if not LO else 1.1))); k = 5 if not LO else 3; G = [[(lambda a, h: (x + (r - .006 + h) * math.cos(a), y, z - (r - .006 + h) * math.sin(a)))(a0 + w * u * (.7 + .5 * float(fb(y * 1.3 + seed, 3.))), t * (1 - u * u) * (.35 + 1.1 * float(fb(y * 2.1 + seed, 1.7))) * (1. if 0 < j < n else .2)) for u in np.linspace(-1, 1, k)] for j, y in enumerate(np.linspace(y0, y0 + (y1 - y0) * top, n + 1))]
    grid(M, G, 'snow', SNW, (math.cos(a0), 0, -math.sin(a0)), ang=80)
def card3(M, c, w, k, yaw=0., h=None, tint='#ffffff', roll=0., pitch=0.): return cd(M, c, w, k, (pitch, yaw, roll), h, tint)
def pane(M, c, w, h, k=0, yaw=0., dark=False, flip=False):  # black glass with frost, not to be seen through
    P = NPANE['frost%d' % (k % 2)]; m = [.5, .012, .5, .012]; return M.quad(c, w, h, 'pane', m if dark else [P[2], P[1], P[0], P[3]] if flip else P, (0, yaw, 0), ao=1.)
def place(M, Q, at, yaw=0.): M.merge(Q, at, yaw)
def split(S, name, f):  # one mesh into two by a function of the middle of its triangles
    A, B = Mesh(name + '0'), Mesh(name + '1'); A.ao, B.ao = {}, {}
    for m, q in S.parts.items():
        a = np.asarray(S.ao[m]).reshape(-1, 3) if hasattr(S, 'ao') else np.ones((len(q), 3)); w = np.array([bool(f(t[0].mean(0))) for t in q])
        for X, k in ((A, w), (B, ~w)):
            if k.any(): X.parts[m] = [q[i] for i in np.flatnonzero(k)]; X.ao[m] = a[k]
    return [X for X in (A, B) if X.parts]
def tree(M, at, H=8., seed=0, snow=True, tint='#4a4038'):  # bare, eleven winters unpruned, a line of snow on every limb that lies
    r = np.random.default_rng(seed); lev_ = 3 if not LO else 2
    def limb(p, d, L_, R, lev):
        n = (4 if lev < 2 else 3) if not LO else 2; P = [np.array(p, float)]; e = np.array(d, float)
        for i in range(n): e = e + r.normal(0, .13 if lev else .05, 3) + (0, .06 if lev < 2 else -.02, 0); e /= np.linalg.norm(e); P.append(P[-1] + e * L_ / n)
        rr = np.linspace(R, R * (.60 if lev < lev_ else .25), n + 1); k = (8, 6, 4, 3)[lev] if not LO else (5, 4, 3, 3)[lev]; t = np.gradient(np.array(P), axis=0); V = []; u = np.cross(t[0], (0, 0, 1.) if abs(t[0][2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u)
        for i in range(n + 1): q = t[i] / np.linalg.norm(t[i]); u = u - q * (u @ q); u /= np.linalg.norm(u); w = np.cross(q, u); V += [P[i] + rr[i] * (np.cos(a) * u + np.sin(a) * w) for a in np.arange(k) * 2 * np.pi / k]
        M.add(V, [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(n) for j in range(k)], 'wood', tint, ang=80)
        if snow and lev and abs(e[1]) < .86 and (not LO or lev == 1):
            s = np.cross(P[-1] - P[0], (0, 1, 0)); s /= np.linalg.norm(s) + 1e-9; h = [.03 + .8 * x for x in rr]; G = [[P[i] + s * w * (rr[i] * 1.05) + np.array([0, rr[i] * (.45 if w else .9) + (0 if w else h[i] * (.6 + .8 * r.random())), 0]) for i in range(n + 1)] for w in (-1, 0, 1)]; grid(M, G, 'snow', SNW, (0, 1, 0), ang=80)
        if lev < lev_:
            for c in range((5, 3, 3)[lev] if lev or not LO else 4): i = n if c == 0 and lev else int(r.integers(max(1, n - 1), n + 1)); a = r.uniform(0, 6.28) if lev else c * 1.257 + r.uniform(-.4, .4); s = r.uniform(.5, .95); f = e * math.cos(s) + np.array([math.cos(a), .15, math.sin(a)]) * math.sin(s); limb(P[i], f / np.linalg.norm(f), L_ * r.uniform(.55, .8), rr[i] * r.uniform(.55, .72), lev + 1)
    limb(at, (r.normal(0, .05), 1, r.normal(0, .05)), H * .36, H * .018 + .03, 0)
def out(n, S, cell=None): S = [M for M in S if M.parts]; NK.out(n, S, cell)
