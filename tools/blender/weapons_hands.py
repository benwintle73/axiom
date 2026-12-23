# Kade's left hand + forearm: worn fingerless work glove, bare dirty fingertips, a turn of tape, a canvas jacket sleeve (the right is mirrored at runtime). Built as a signed distance field in a half-curled rest pose:
# a fine version carries leather folds, seams and stitching for the bake, a coarse version is the skinned game mesh.
# Canonical frame, mm: wrist at origin, fingers +y, back of hand +z, thumb +x.
from weapons_lib import *
from scipy.ndimage import map_coordinates
import json

FING = ['index', 'middle', 'ring', 'pinky']
MCP = np.array([(31, 92, 0), (10.5, 97, 3), (-10, 93, 2), (-28.5, 85, -2)], float)
LEN = np.array([(47, 29, 24), (51, 33, 25), (47, 31, 25), (38, 25, 22)], float)
RAD = np.array([(11.6, 11.0, 10.3, 9.2), (11.7, 11.1, 10.4, 9.3), (11.2, 10.7, 10.0, 9.0), (10.4, 9.7, 9.0, 8.2)])
REST = [(28, 38, 22), (30, 40, 22), (32, 42, 22), (34, 42, 22)]; SPREAD = [12, 3, -7, -16]
TH = np.array([(24, 24, -9), (47, 60, -21), (62, 93, -30)], float); TLEN = 29.; TRAD = (15.5, 13.6, 12.4, 10.6)


def rot(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def skeleton():
    """Rest joints, flexion axes (positive = curl towards the palm), dorsal directions."""
    sk = {}
    for i, n in enumerate(FING):
        M = rot((0, 0, 1), -SPREAD[i]); ax = M @ np.array([-1., 0, 0]); d = M @ np.array([0, 1., 0]); p = MCP[i].copy(); J = [p.copy()]; D = []; a = 0
        for k in range(3): a += REST[i][k]; dd = rot(ax, a) @ d; D.append(np.cross(dd, -ax) * -1); p = p + dd * LEN[i][k]; J.append(p.copy())
        sk[n] = dict(J=np.array(J), ax=ax, dor=[np.cross(ax, (J[k + 1] - J[k]) / LEN[i][k]) * -1 for k in range(3)], r=RAD[i], ab=np.array([0, 0, 1.]))
    d0, d1 = TH[1] - TH[0], TH[2] - TH[1]; pad = np.array([-.62, .1, -.78]); u = d1 / np.linalg.norm(d1); pad -= u * (pad @ u); pad /= np.linalg.norm(pad); ax = np.cross(u, pad)
    d2 = rot(ax, 16) @ u; sk['thumb'] = dict(J=np.array([TH[0], TH[1], TH[2], TH[2] + d2 * TLEN]), ax=ax, dor=[-pad] * 3, r=TRAD, ab=pad)
    return sk


SK = skeleton()
_rng = np.random.default_rng(7); _lat = _rng.random((32, 32, 32)).astype(np.float32)
def _sm(q):
    i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); i %= 32; j = (i + 1) % 32; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _lat[(j if a else i)[..., 0], (j if b else i)[..., 1], (j if c else i)[..., 2]] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return r
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def gauss(x, s): return np.exp(-(x / s) ** 2)


def cap(p, a, b, ra, rb, sq=(1, 1, 1)):  # tapered capsule, optionally squashed in space
    s = np.array(sq); p, a, b = p * s, np.asarray(a, float) * s, np.asarray(b, float) * s; ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)


def finger_sdf(p, n):
    s = SK[n]; J = s['J']; d = None
    for k in range(3):
        c = cap(p, J[k], J[k + 1], s['r'][k], s['r'][k + 1]); d = c if d is None else smin(d, c, 5)
        d = smin(d, np.linalg.norm(p - J[k] - s['dor'][min(k, 2)] * 1.6, axis=-1) - s['r'][k] * .98, 5)  # knuckle
    return d


def palm_sdf(p):
    d = None
    for i in range(4):
        w = np.array([(16, 4, 1), (6, 2, 3), (-6, 2, 3), (-16, 4, 0)][i], float); c = cap(p, w, MCP[i] + (0, -3, -2), 17, 13.4); d = c if d is None else smin(d, c, 13)
    d = smin(d, cap(p, (-21, 16, -8), (-27, 70, -8), 14, 12.5), 12)              # heel of the hand
    d = smin(d, cap(p, TH[0] + (-4, -6, 0), TH[1], 17.5, TRAD[1] + 1), 12)            # thumb base
    d = smin(d, cap(p, (30, 58, -8), (44, 62, -16), 10, 9), 14)                       # web
    d = smin(d, cap(p, (0, 8, 0), (0, -30, 0), 23, 22, (.76, 1, 1.02)), 12)      # wrist
    return smin(d, cap(p, (0, -34, 0), (0, -70, 0), 25.5, 29, (.80, 1, .98)), 9)   # flared cuff


def sdf(p, fine=False):
    """returns distance, plus masks for the bake when fine"""
    pal = palm_sdf(p); d = pal; own = np.full(p.shape[:-1], -1); best = np.full(p.shape[:-1], 1e9); fd = {}
    for i, n in enumerate(FING + ['thumb']): f = finger_sdf(p, n); fd[n] = f; own = np.where(f < best, i, own); best = np.minimum(best, f)
    d = smin(pal, best, 9); sd = np.sort(np.stack([fd[n] for n in FING], -1), -1); al = np.min([np.linalg.norm(p - MCP[i], axis=-1) for i in range(4)], 0); al = np.clip((al - 15) / 9, 0, 1) * np.clip((pal - best - 1) / 6, 0, 1)
    d = np.maximum(d, (3.6 * al - (sd[..., 1] - sd[..., 0])) * .5 - (1 - al) * 6)  # keep neighbouring fingers apart so they never weld together
    h = np.zeros_like(d); seam = np.zeros_like(d); pad = np.zeros_like(d); bare = np.zeros_like(d); nail = np.zeros_like(d); wob = _sm(p * .11) - .5; w2 = _sm(p * .23 + 9) - .5
    for i, n in enumerate(FING + ['thumb']):
        m = (own == i) & (best < pal + 6)
        if not m.any(): continue
        s = SK[n]; J = s['J']; q = p[m]; hh = np.zeros(len(q)); sm = np.zeros(len(q)); pd = np.zeros(len(q)); j = wob[m]; j2 = w2[m]
        for k in range(3):
            dirv = (J[k + 1] - J[k]) / np.linalg.norm(J[k + 1] - J[k]); prev = (J[k] - J[k - 1]) / np.linalg.norm(J[k] - J[k - 1]) if k else dirv; b = dirv + prev; b /= np.linalg.norm(b); r = q - J[k]; a = r @ b + j * 5; z = (r @ s['dor'][k]) / s['r'][k]; up = np.clip(z * 1.6, 0, 1); dn = np.clip(-z * 1.6, 0, 1); A = .8 if k else .45
            hh += A * up * gauss(a, 8.5) * np.cos(a * 2 * np.pi / 5.2 + j2 * 3) * .8; hh -= dn * (1.5 * gauss(a, 1.3) + .7 * gauss(a - 6, 1.1) + .7 * gauss(a + 6, 1.1)) * (1 if k else .6)
            if fine:
                t = r @ dirv; L = np.linalg.norm(J[k + 1] - J[k]); on = (t > (-4 if k else 6)) & (t < L + (12 if k == 2 else 0)); lat = np.cross(dirv, s['dor'][k]); side = np.abs(r @ lat) / s['r'][k]; zz = r @ s['dor'][k] + 1.5
                g = gauss(zz, .75) * (side > .5) * on; sm = np.maximum(sm, g); st = gauss(np.abs(zz) - 1.9, .55) * (side > .5) * on * (np.sin(t * 2 * np.pi / 3.1) > -.2); hh += -.75 * g + .28 * st
                pd = np.maximum(pd, np.clip((-zz - 1.5) / 1.0, 0, 1) * on * (t > 3))
        # the glove stops half way down the second bone (the thumb's last one); a rolled hem, then skin and a nail
        kc, tc = (2, 2.) if n == 'thumb' else (1, 8.); dc = (J[kc + 1] - J[kc]) / np.linalg.norm(J[kc + 1] - J[kc]); tt = (q - J[kc]) @ dc - tc + j * 1.6; b = np.clip(tt / .9 + .5, 0, 1); far = np.clip(-((q - J[1]) @ ((J[2] - J[1]) / np.linalg.norm(J[2] - J[1]))) - 4, 0, 1); b = b * (1 - far); hh = hh * (1 - .55 * b) + 1.0 * gauss(tt + 1.6, 1.5) - .9 * b; bare[m] = np.maximum(bare[m], b); sm *= 1 - b; pd *= 1 - b
        d2 = (J[3] - J[2]) / np.linalg.norm(J[3] - J[2]); r2 = q - J[2]; L2 = np.linalg.norm(J[3] - J[2]); u2 = (r2 @ d2 - L2 * .80) / (s['r'][3] * .98); l2 = np.cross(d2, s['dor'][2]); v2 = (r2 @ l2) / (s['r'][3] * .80); up2 = (r2 @ s['dor'][2]) > s['r'][3] * .25; e2 = (np.abs(u2) ** 3 + np.abs(v2) ** 3) ** (1 / 3)
        nl = np.clip((1 - e2) * 9, 0, 1) * up2; nail[m] = np.maximum(nail[m], nl); hh += .35 * nl - .55 * gauss(e2 - 1.04, .07) * up2 - .5 * nl * np.clip(np.abs(u2) * 0 + 1 - e2, 0, 1)
        h[m] += hh; seam[m] = np.maximum(seam[m], sm); pad[m] = np.maximum(pad[m], pd)
    hand = np.clip((best - pal + 4) / 8, 0, 1)
    # leather folds: stretched, warped ridges. strongest around the wrist, softer over the back of the hand
    y = p[..., 1]; wr = gauss(y - 2, 17); q = np.stack([p[..., 0] * .045, y * .125 + wob * 1.7, p[..., 2] * .05], -1); rid = 1 - np.abs(2 * _sm(q) - 1); rid = np.clip(rid, 0, 1) ** 3
    soft = 1 - .85 * bare; h += (rid - .35) * (.3 + 1.9 * wr + .75 * hand) * soft
    q = np.stack([(p[..., 0] + y * .5) * .16 + w2, (y - p[..., 0] * .3) * .10, p[..., 2] * .12], -1); rid2 = np.clip(1 - np.abs(2 * _sm(q + 5) - 1), 0, 1) ** 4; h += (rid2 - .3) * .26 * soft
    h += 1.3 * gauss(y + 66, 3.2) + .9 * gauss(y + 57, 1.6) - 1.1 * gauss(y + 48, 1.3)
    if fine:
        q = np.stack([p[..., 0] * .33 + w2 * 2, y * .33, p[..., 2] * .33], -1); cr = np.abs(2 * _sm(q + 3) - 1); h -= .15 * gauss(cr, .10); q = p * .75 + 1; cr = np.abs(2 * _sm(q) - 1); h -= .06 * gauss(cr, .12)
        for x0, x1 in ((21, 21), (.3, 0), (-19.5, -19)):  # back-of-hand points
            g = gauss(p[..., 0] - (x0 + (x1 - x0) * y / 90), .7) * hand * (p[..., 2] > 4) * (y > 22) * (y < 84); h -= .8 * g; seam = np.maximum(seam, g)
        g = gauss(p[..., 2] + 9 + wob * 2, .8) * hand * (y > 12) * (y < 84) * (p[..., 0] < 0); h -= .8 * g; seam = np.maximum(seam, g); pad = np.maximum(pad, hand * np.clip((-p[..., 2] - 10) / 1.5, 0, 1) * (y > 10))
    return (d - h, seam, pad, bare, nail) if fine else d - h * .85


def nets(vox, fine, lo=(-56, -72, -112), hi=(96, 158, 36)):
    """Naive surface nets."""
    ax = [np.arange(a, b, vox) for a, b in zip(lo, hi)]; shape = [len(a) for a in ax]; D = np.empty(shape, np.float32)
    if fine:  # coarse field everywhere, detailed field only in a narrow band
        cs = [np.linspace(a[0], a[-1], n // 5 + 2) for a, n in zip(ax, shape)]; C = sdf(np.stack(np.meshgrid(*cs, indexing='ij'), -1))
        for s in range(0, shape[0], 24):
            P = np.stack(np.meshgrid(ax[0][s:s + 24], ax[1], ax[2], indexing='ij'), -1); q = [(P[..., a] - cs[a][0]) / (cs[a][1] - cs[a][0]) for a in range(3)]; d = map_coordinates(C, q, order=1, mode='nearest'); m = np.abs(d) < 5.5; d[m] = sdf(P[m], True)[0]; D[s:s + 24] = d
    else:
        for s in range(0, shape[0], 24): D[s:s + 24] = sdf(np.stack(np.meshgrid(ax[0][s:s + 24], ax[1], ax[2], indexing='ij'), -1))
    I = D < 0; c = np.zeros([n - 1 for n in shape], int); acc = np.zeros((*c.shape, 3)); cnt = np.zeros(c.shape)
    corner = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda o: tuple(slice(o[a], shape[a] - 1 + o[a]) for a in range(3))
    for a in range(3):
        for o in corner:
            if o[a]: continue
            e = list(o); e[a] = 1; d0, d1 = D[sl(o)], D[sl(e)]; x = (d0 < 0) != (d1 < 0); t = np.where(x, d0 / np.where(x, d0 - d1, 1), 0)
            for b in range(3): acc[..., b] += x * (o[b] + (t if b == a else 0))
            cnt += x
    m = cnt > 0; idx = np.full(c.shape, -1); idx[m] = np.arange(m.sum()); V = (np.argwhere(m) + acc[m] / cnt[m][:, None]) * vox + np.array(lo); F = []
    for a in range(3):
        b, e = (a + 1) % 3, (a + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[a] = slice(0, -1); s1[a] = slice(1, None); x = I[tuple(s0)] != I[tuple(s1)]; q = np.argwhere(x); q = q[(q[:, b] > 0) & (q[:, e] > 0) & (q[:, b] < shape[b] - 1) & (q[:, e] < shape[e] - 1)]
        eb, ee = np.eye(3, dtype=int)[b], np.eye(3, dtype=int)[e]; quad = np.stack([idx[tuple((q - o).T)] for o in (eb + ee, ee, 0 * eb, eb)], 1); fl = I[tuple(q.T)]; quad[~fl] = quad[~fl][:, ::-1]; F.append(quad)
    F = np.concatenate(F); return V, F[(F >= 0).all(1)]


def mesh(name, V, F):
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.validate(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def project(P, n, it=30):  # march points along -n on to the smooth hand
    P = np.array(P, float); n = np.asarray(n, float)
    for _ in range(it): P -= n * np.clip(sdf(P), -4, 12)[:, None] * .8
    return P


def grad(P, e=.6): return (lambda g: g / np.linalg.norm(g, axis=1, keepdims=True))(np.stack([sdf(P + d) - sdf(P - d) for d in np.eye(3) * e], 1))


def plate(name, o, u, v, outline, mat, bone, h=2.6, lift=0, sag=.35, raise_=None):
    """Armour shell that follows the glove: outline (u,v mm) around o, projected along the plate normal, then given a stepped profile."""
    o, u, v = (np.asarray(a, float) for a in (o, u, v)); u = u / np.linalg.norm(u); v = v - u * (u @ v); v = v / np.linalg.norm(v); n = np.cross(u, v); pts = []
    out = np.array(outline, float); c = out.mean(0); dense = []
    for i in range(len(out)):  # rounded, evenly subdivided outline
        a, b = out[i], out[(i + 1) % len(out)]; L = np.linalg.norm(b - a); r = min(.32, 1.8 / L); dense += [a + (b - a) * t for t in np.linspace(r, 1 - r, max(2, int(L / 4)))]
    dense = np.array(dense); m = len(dense); prof = [(1.0, -1.2), (1.0, h * .55), (.985, h * .8), (.95, h), (.80, h)]; prof += [(.77, h + raise_ * .7), (.73, h + raise_), (.45, h + raise_), (.15, h + raise_)] if raise_ else [(.5, h), (.15, h)]
    base = {}; V = []
    for k, hh in prof:
        q = c + (dense - c) * k; P = o + n * 14 + q[:, :1] * u + q[:, 1:] * v; S_ = project(P, n); mid = S_ @ n; S_ += np.outer((np.mean(mid) - mid) * sag, n); V.append(S_ + n * (hh + lift))
    V = np.concatenate(V); F = [(r * m + k, r * m + (k + 1) % m, (r + 1) * m + (k + 1) % m, (r + 1) * m + k) for r in range(len(prof) - 1) for k in range(m)] + [tuple(range((len(prof) - 1) * m, len(prof) * m))]
    ob = new(name, V, F, mat, 'plates'); ob['bone'] = bone; return ob, o + n * (h + lift), n


def armour():
    obs = []; N_ = 40
    def add(o, bone, mat=None): o['bone'] = bone; o['mat'] = mat or o['mat']; obs.append(o); return o
    # ---- canvas sleeve: loose, bunched where the arm bends, a doubled cuff over the glove
    rad = lambda y: (lambda t: (34.5 + 18 * t ** .75, 30 + 18 * t ** .75))(max(0, (-y - 50) / 322)); rings = []
    for y in np.linspace(-78, -372, 84):
        rx, rz = rad(y); R = []; amp = .10 + .13 * min(1, (-y - 78) / 40)
        for k in range(N_):
            a = 2 * math.pi * k / N_; c, s_ = math.cos(a), math.sin(a); q = np.array([c * 1.15 + 3, y * .043 + .55 * math.sin(a * 2 + y * .02) + 1.1 * _sm(np.array([[c * 1.3 + 5, y * .02, s_ * 1.3 + 5]]))[0], s_ * 1.15 + 3]); f = (1 - abs(2 * _sm(q[None])[0] - 1)) ** 1.6; q2 = q * 2.3 + 7; f2 = 1 - abs(2 * _sm(q2[None])[0] - 1); k_ = 1 + (f - .45) * amp + (f2 - .5) * .035; R.append((c * rx * k_, y, s_ * rz * k_))
        rings.append(R)
    add(loft('sleeve', rings, 'rubber', 0, 1, 'plates'), 'forearm', 'sleeve')
    cuff = []
    for y, g in ((-66, -3.4), (-54, -3), (-51.5, -.8), (-51.5, 1.2), (-53.5, 2.8), (-62, 3.0), (-72, 3.3), (-78, 3.2), (-80.5, 1.6), (-81, -2)):
        rx, rz = rad(y); cuff.append([(math.cos(a) * (rx + g + .9 * math.sin(a * 3 + y * .05)), y + 1.6 * math.sin(a * 2 + 1), math.sin(a) * (rz + g + .8 * math.sin(a * 4 + 1))) for a in np.linspace(0, 2 * math.pi, N_, endpoint=False)])
    add(loft('cuff', cuff, 'rubber', 0, 1, 'plates'), 'forearm', 'sleeve')
    a = math.radians(62); rx, rz = rad(-66); c = Vector((math.cos(a) * (rx + 3.2), -66, math.sin(a) * (rz + 3.2))); nn = Vector((math.cos(a) / rx, 0, math.sin(a) / rz)).normalized(); add(lathe('button', c, nn, [(-1, 6.4), (1.8, 6.4), (2.6, 5.4), (1.7, 4.2), (1.7, .1)], 'dark', 20, .2, 1, 'plates'), 'forearm')
    # ---- two turns of cloth tape round the wrist, laid on the real surface
    for y0, y1, tl, up in ((-24, -8, .10, .7), (-13, 3, -.07, 1.3)):
        rg = []
        for i, y in enumerate(np.linspace(y0, y1, 6)):
            A = np.linspace(0, 2 * math.pi, 44, endpoint=False); D = np.stack([np.cos(A), 0 * A, np.sin(A)], 1); P = np.array([0, y, -1.]) + D * 48; P[:, 1] += D[:, 0] * 34 * tl
            for _ in range(40): P -= D * np.clip(sdf(P) - up - .5, -3, 9)[:, None] * .7
            rg.append(P)
        rg = [rg[0] - 0.0] + rg + [rg[-1]]
        for k, e in ((0, -1), (-1, 1)): c = rg[k].mean(0); rg[k] = c + (rg[k] - c) * .94 + np.array([0, e * .4, 0])
        add(loft('tape', [r.tolist() for r in rg], 'black', 0, 1, 'plates'), 'auto', 'tape')
    return obs


BONES = ['hand', 'forearm'] + [f'{n}{k}' for n in ['thumb'] + FING for k in (1, 2, 3)]


def weights(V):
    """vertex x bone matrix for the glove"""
    W = np.zeros((len(V), len(BONES))); pal = palm_sdf(V); F = FING + ['thumb']; fd = np.stack([finger_sdf(V, n) for n in F], 1); own = fd.argmin(1); ss = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
    for i, n in enumerate(F):
        m = own == i; q = V[m]; J = SK[n]['J']; bl = np.zeros((m.sum(), 3))
        for k in range(3):
            d = J[k + 1] - J[k]; d = d / np.linalg.norm(d); pv = (J[k] - J[k - 1]) / np.linalg.norm(J[k] - J[k - 1]) if k else d; b = d + pv; b /= np.linalg.norm(b); r = SK[n]['r'][k]; t = (q - J[k]) @ b; bl[:, k] = ss((t + r * (.95 if k == 0 else .7)) / (r * (1.7 if k == 0 else 1.4)))
        near = ss(1 - (fd[m, i] - 1) / 9) if n != 'thumb' else ss(1 - (fd[m, i] - 1) / 12); bl[:, 0] *= near; bl[:, 1] *= bl[:, 0]; bl[:, 2] *= bl[:, 1]
        c = [BONES.index(f'{n}{k}') for k in (1, 2, 3)]; ix = np.where(m)[0]; W[ix, 0] = 1 - bl[:, 0]; W[ix, c[0]] = bl[:, 0] - bl[:, 1]; W[ix, c[1]] = bl[:, 1] - bl[:, 2]; W[ix, c[2]] = bl[:, 2]
    f = ss((8 - V[:, 1]) / 40); W[:, 1] = W[:, 0] * f; W[:, 0] *= 1 - f; return W


def leather(sleeve=None):
    """bake material for glove (reads seam / pad vertex attributes) or storm sleeve cloth"""
    mat = bpy.data.materials.new('leather'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); g = N(nt); geo = g.add('ShaderNodeNewGeometry'); P = geo.outputs['Position']; mm = g.scale(P, 1000.)
    AO = lambda d, ins=False: g.add('ShaderNodeAmbientOcclusion', {'Distance': d}, samples=10, inside=ins).outputs['AO']; ao, cav = AO(.02), AO(.0025); ridge = g.sub(1., AO(.0018, True)); big, mid, fine = g.noise(P, 35., 4.), g.noise(P, 160., 4., .6), g.noise(P, 900., 2.)
    at = lambda n: g.add('ShaderNodeAttribute', attribute_name=n).outputs['Fac']; seam, pad, bare, nail = (at('seam'), at('pad'), at('bare'), at('nail')) if not sleeve else (0., 0., 0., 0.)
    if sleeve == 'tape':
        w1 = g.add('ShaderNodeTexWave', {'Vector': mm, 'Scale': .30, 'Distortion': .3}, bands_direction='X').outputs[1]; w2 = g.add('ShaderNodeTexWave', {'Vector': mm, 'Scale': .30, 'Distortion': .3}, bands_direction='Y').outputs[1]; h = g.mul(g.plus(w1, w2), .06); f = g.ss(g.plus(mid, g.mul(big, .4)), .66, .84); col = g.mix(f, (.33, .325, .30), (.13, .115, .095)); r = g.plus(.52, g.mul(g.sub(mid, .5), .3))
    elif sleeve:
        w1 = g.add('ShaderNodeTexWave', {'Vector': mm, 'Scale': .36, 'Distortion': .4}, bands_direction='Y').outputs[1]; w2 = g.add('ShaderNodeTexWave', {'Vector': mm, 'Scale': .36, 'Distortion': .4}, bands_direction='DIAGONAL').outputs[1]; h = g.mul(g.plus(w1, w2), .09); fade = g.ss(g.plus(g.sub(1., AO(.006, True)), g.mul(g.sub(mid, .5), .5)), .25, .6)
        col = g.mix(big, (.052, .056, .030), (.098, .100, .056)); col = g.mix(g.mul(fade, .6), col, (.19, .185, .12)); col = g.mix(g.mul(g.ss(g.noise(P, 22., 5., .65), .54, .70), .6), col, (.030, .026, .020)); r = g.plus(.80, g.mul(g.sub(mid, .5), .2))
    else:
        vo = g.add('ShaderNodeTexVoronoi', {'Vector': mm, 'Scale': .85}, feature='DISTANCE_TO_EDGE').outputs[0]; grain = g.ss(vo, .0, .16); h = g.plus(g.mul(grain, .055), g.mul(fine, .02)); st = g.add('ShaderNodeTexVoronoi', {'Vector': mm, 'Scale': 1.1}, feature='SMOOTH_F1').outputs[0]; h = g.fmix(pad, h, g.mul(g.ss(st, .5, .1), .16))
        rub = g.ss(g.plus(ridge, g.plus(g.mul(g.sub(mid, .5), .5), g.mul(g.sub(big, .5), .5))), .42, .72)
        col = g.mix(big, (.040, .023, .014), (.080, .047, .028)); col = g.mix(g.mul(rub, .55), col, (.23, .150, .095)); col = g.mix(g.mul(pad, .8), col, (.105, .078, .055)); col = g.mix(g.mul(seam, .8), col, (.010, .010, .010))
        r = g.plus(.44, g.mul(g.sub(big, .5), .30)); r = g.plus(r, g.mul(g.sub(mid, .5), .16)); r = g.plus(r, g.mul(rub, .12)); r = g.fmix(g.mul(pad, .85), r, .62); r = g.fmix(seam, r, .7)
        red = g.noise(P, 70., 3.); sk = g.mix(g.ss(red, .35, .7), (.44, .235, .150), (.50, .215, .140)); sk = g.mix(g.mul(nail, .75), sk, (.56, .36, .275)); sk = g.mix(g.mul(g.ss(g.plus(g.mul(mid, .7), g.mul(big, .5)), .56, .78), .55), sk, (.085, .058, .042)); col = g.mix(bare, col, sk); r = g.fmix(bare, r, g.fmix(nail, .52, .32)); pores = g.ss(vo, .0, .20); h = g.fmix(bare, h, g.mul(g.mul(pores, .022), g.sub(1., nail)))
    dirt = g.mul(g.sub(1., g.ss(cav, .4, 1.)), .72); col = g.mix(dirt, col, (.010, .009, .008)); r = g.mx(g.plus(r, g.mul(dirt, .2)), .2)
    bp = g.add('ShaderNodeBump', {'Strength': 1., 'Distance': .001, 'Height': h}); orm = g.add('ShaderNodeCombineColor', {0: ao, 1: r, 2: 0.}).outputs[0]; out = g.add('ShaderNodeOutputMaterial'); img = g.add('ShaderNodeTexImage')
    return mat, dict(col=g.add('ShaderNodeEmission', {'Color': col}), orm=g.add('ShaderNodeEmission', {'Color': orm}), nrm=g.add('ShaderNodeBsdfDiffuse', {'Normal': bp.outputs[0]}), out=out, img=img)


def build(fine=True, vox=2.6, fvox=.75):
    """returns (game mesh in metres with vertex groups, led, high mesh or None)"""
    V, F = nets(vox, False); low = mesh('glove', V, F); W = weights(V); hi = None
    if fine:
        HV, HF = nets(fvox, True); _, sm, pd, br, nl = [np.concatenate(a) for a in zip(*[sdf(HV[i:i + 200000], True) for i in range(0, len(HV), 200000)])]; hi = mesh('glove_hi', HV, HF)
        for n, a in (('seam', sm), ('pad', pd), ('bare', br), ('nail', nl)): hi.data.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', a.astype(np.float32))
        hi.data.transform(Matrix.Scale(S, 4))
    for i, b in enumerate(BONES):
        g = low.vertex_groups.new(name=b)
        for w in np.unique(np.round(W[:, i], 2)):
            if w > .01: g.add(np.where(np.round(W[:, i], 2) == w)[0].tolist(), float(w), 'REPLACE')
    dm = low.modifiers.new('d', 'DECIMATE'); dm.ratio = min(1, 16000 / tri_count([low])); bpy.context.view_layer.objects.active = low; bpy.ops.object.modifier_apply(modifier='d'); low.data.polygons.foreach_set('use_smooth', [True] * len(low.data.polygons))  # silhouette-preserving, keeps skin weights
    low.data.transform(Matrix.Scale(S, 4)); arm = armour(); led = None; lst = []
    for o in arm:
        if o['bone'] == 'auto':
            WW = weights(np.array([v.co for v in o.data.vertices]))
            for i, b in enumerate(BONES[:2]):
                g = o.vertex_groups.new(name=b); [g.add([j], float(WW[j, i]), 'REPLACE') for j in range(len(WW))]
        else: g = o.vertex_groups.new(name=o['bone']); g.add(range(len(o.data.vertices)), 1, 'REPLACE')
        o.data.transform(Matrix.Scale(S, 4))
        lst.append(o)
    return low, lst, led, hi


def skeleton_json(): return {'rest': REST, 'fingers': {n: dict(J=(SK[n]['J'] * S).tolist(), ax=SK[n]['ax'].tolist(), ab=SK[n]['ab'].tolist(), r=[float(r) * S for r in SK[n]['r']]) for n in SK}}


if __name__ == '__main__':
    reset(); low, arm, led, hi = build(); print('hand', tri_count([low]), 'sleeve', tri_count(arm), 'high', tri_count([hi])); lm = leather(); M_ = {'sleeve': leather('sleeve'), 'tape': leather('tape')}; pm = preview_materials(); low.hide_render = True
    def lit(m):  # same colour nodes under real light
        mat, d = m; nt = mat.node_tree; b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(d['col'].inputs['Color'].links[0].from_socket, b.inputs['Base Color']); nt.links.new(d['nrm'].inputs['Normal'].links[0].from_socket, b.inputs['Normal']); b.inputs['Roughness'].default_value = .5; nt.links.new(b.outputs[0], d['out'].inputs[0]); return mat
    for o in arm: o.data.materials.clear(); o.data.materials.append(lit(M_[o['mat']]) if o['mat'] in M_ else pm[o['mat']]); finish(o)
    hi.data.materials.append(lit(lm))
    for n, c, t in (('back', (-.12, -.12, .32), (.0, .03, 0)), ('thumb', (.35, .0, .10), (.0, .03, -.02)), ('palm', (.05, -.1, -.38), (0, .05, 0))): preview(f'{TMP}/h_{n}.png', c, t, 38, (640, 540), 24)
