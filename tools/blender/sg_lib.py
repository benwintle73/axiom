# Chapter 7 on top of chapter 2's room helpers, with its own sheet of cards. Run every sg_*.py as:
# node tools/dev/signal_dump.mjs /tmp/l7.json; /opt/bl/v/bin/python tools/blender/sg_x.py /tmp/l7.json   and again with LO=1 for phones
import si_lib as SL, in_kit as K, json, os
from si_lib import *
import city_lib as CL
K.ATLAS.clear(); K.ATLAS.update(json.load(open(os.path.join(TEX, 'sg_atlas.json')))); SL.DK_ = DK_ = K.ATLAS['decals']
for T_ in (CL.TILE, SL.TILE): T_.update(lap=1.3, snow=1.64, ice=1., frost=1., stone=2.6, grey=1.6, rock=2.2, iron=2., lino=1.2, floor=2., wall=2.4)
GND = LAY['land']
def out(n, S): write_glb(os.path.join(MODELS, f'sg_{n}.glb.bin'), S)
def lay(c, w, d, card, yaw=0): return c  # (kept free)
def hung(M, x, y, z, top, tint='#3d5148', r=.17, cord='#1c1e20'):  # enamel shade on a cord with a bulb
    M.cyl((x, y + .16, z), (x, top, z), .006, 5, 'dark', cord); M.cyl((x, top - .03, z), (x, top, z), .05, 12, 'coat', '#d8d6cc'); M.lathe([(r, 0), (r * .96, .02), (r * .42, .12), (.035, .17), (.03, .21)], 20, 'coat', tint, (x, y, z), capb=False); M.lathe([(r * .94, .004), (r * .92, .02), (r * .39, .115), (.03, .16)][::-1], 20, 'gloss', '#efece0', (x, y, z), capb=False, capt=False); M.lathe([(.001, .015), (.028, .035), (.032, .06), (.018, .10), (.014, .13)], 10, 'lamp', '#ffffff', (x, y, z), uv=None) if 0 else bulb(M, x, y + .02, z)
def bulb(M, x, y, z, s=1.):
    r = K.ATLAS['signs']['c_warm']; m = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2); n = 10 if not LO else 6; pr = [(.004, 0), (.024, .012), (.031, .036), (.022, .066), (.013, .092)]; V = [(q * s * np.cos(a) + x, y + h * s, q * s * np.sin(a) + z) for q, h in pr for a in np.arange(n) * 6.2832 / n]; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j][::-1] for i in range(4) for j in range(n)]; M.add(np.array(V), F, 'lamp', '#ffffff', uv=[[m] * 4] * len(F), ao=1.)
def cage(M, x, y, z): M.lathe([(.07, 0), (.075, -.015), (.05, -.03)], 14, 'steel', '#6c7472', (x, y, z)); bulb(M, x, y - .13, z, 1.1); LO or [M.tube([(x + .05 * np.cos(a), y - .03, z + .05 * np.sin(a)), (x + .062 * np.cos(a), y - .10, z + .062 * np.sin(a)), (x + .02 * np.cos(a), y - .165, z + .02 * np.sin(a)), (x, y - .17, z)], .003, 4, 'steel', '#59605e') for a in np.arange(6) * 1.047]
def desklamp(M, x, y, z, yaw=0, tint='#2f5d4c'):
    Q = Mesh('d'); Q.lathe([(.08, 0), (.08, .015), (.02, .03)], 16, 'coat', tint); Q.tube([(0, .02, 0), (-.05, .22, 0), (.04, .40, 0), (.10, .42, 0)], .008, 6, 'steel', '#c9b27a'); Q.lathe([(.075, 0), (.07, .02), (.03, .09), (.02, .11)], 16, 'coat', tint, (.14, .345, 0), (0, 0, .35), capb=False); bulb(Q, .13, .335, 0, .8); M.merge(Q, (x, y, z), yaw)
def radiator(M, side, plane, a, w=.9, h=.6): [onwall(M, side, plane, a - w / 2 + i * .085, a - w / 2 + i * .085 + .06, .12, .12 + h, .03, .13, 'coat', '#d6d4c8', .014) for i in range(int(w / .085))]; onwall(M, side, plane, a - w / 2 - .06, a + w / 2 + .06, .17, .20, .06, .09, 'coat', '#d6d4c8', .006)
def door(M, w=1.0, h=2.08, tint='#6d8a7c', glass=False, plate=None, wood=False, planks=False):  # leaf around its own middle, x along, 5 cm thick; y 0 = floor
    m = 'wood' if wood else 'coat'; M.b2((-w / 2, .012, -.022), (w / 2, h, .022), m, tint, .005); hx = w / 2 - .11
    for e in (-1, 1):
        if planks: [M.b2((-w / 2 + .01 + i * (w - .02) / 6, .02, e * .021), (-w / 2 + .01 + (i + .94) * (w - .02) / 6, h - .01, e * .030), m, tint, .004) for i in range(6)]; [M.b2((-w / 2 + .04, y, e * .029), (w / 2 - .04, y + .12, e * .045), m, tint, .005) for y in (.3, 1.6)]
        else: M.b2((-hx, .16, e * .02), (hx, .92, e * .030), m, tint, .009); (M.b2((-hx, 1.05, e * .02), (hx, h - .13, e * .026), 'gloss', '#93a6a4', .003) if glass else M.b2((-hx, 1.05, e * .02), (hx, h - .13, e * .030), m, tint, .009))
        x = w / 2 - .07; M.b2((x - .025, .93, e * .021), (x + .025, 1.10, e * .031), 'steel', '#b9a878', .003); M.cyl((x, 1.03, e * .03), (x, 1.03, e * .072), .010, 8, 'steel', '#c9b27a'); M.b2((x - .11, 1.018, e * .060), (x + .012, 1.042, e * .078), 'steel', '#c9b27a', .005)
    if plate: r = DK_[plate]; M.quad((0, 1.62, .031), .30, .30 * (r[3] - r[1]) / (r[2] - r[0]), 'print', r)
    return M

# ---- the field: height of the ground, snow lying on things, banks against walls, icicles, rocks
GR = LAY['grid']; GH = np.array(GR['h']).reshape(GR['nz'], GR['nx'])
def gy(x, z): u, v = np.clip(np.asarray(x, float) - GR['x0'], 0, GR['nx'] - 1.001), np.clip(np.asarray(z, float) - GR['z0'], 0, GR['nz'] - 1.001); i, j = u.astype(int), v.astype(int); f, g = u - i, v - j; return (GH[j, i] * (1 - f) + GH[j, i + 1] * f) * (1 - g) + (GH[j + 1, i] * (1 - f) + GH[j + 1, i + 1] * f) * g
def h2(a, b): s = np.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - np.floor(s)
def vn(x, y): i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (h2(i, j) * (1 - u) + h2(i + 1, j) * u) * (1 - v) + (h2(i, j + 1) * (1 - u) + h2(i + 1, j + 1) * u) * v
def fb(x, y, n=3): return sum(vn(x * 2.03 ** k + 17 * k, y * 2.03 ** k + 9 * k) * .5 ** k for k in range(n)) / sum(.5 ** k for k in range(n))
def cap(M, x0, x1, z0, z1, f, t=.2, step=.4, seed=0, over=.05, rough=.35, yaw=0, at=None, mat='snow', tint='#ffffff'):  # snow lying on a surface f(x, z): thick in the middle, rounded over the edge
    step *= 1.8 if LO else 1; W, D = x1 - x0, z1 - z0; nx, nz = max(4, int(W / step)), max(4, int(D / step)); e = min(.42, t * 1.1 / max(.01, min(W, D))); ax = lambda n, L_: np.unique(np.concatenate([[0, min(.3, t * .12 / L_), min(.35, t * .5 / L_)], np.linspace(min(.36, t * 1.2 / L_), 1 - min(.36, t * 1.2 / L_), max(2, n - 3)), [1 - min(.35, t * .5 / L_), 1 - min(.3, t * .12 / L_), 1]]))
    U, V_ = ax(nx, W), ax(nz, D); u, v = np.meshgrid(U, V_); dx, dz = np.minimum(u, 1 - u) * W, np.minimum(v, 1 - v) * D; r = lambda d: np.sqrt(np.clip(1 - (1 - np.clip(d / (t * 1.2), 0, 1)) ** 2, 0, 1)); x, z = x0 + u * W, z0 + v * D; k = r(dx) * r(dz); n = fb(x * .9 + seed * 7.3, z * .9 + seed * 3.1); hh = t * k * (1 - rough + 2 * rough * n); o = over * np.sin(np.clip(k, 0, 1) * 3.14) ; X = x + o * np.sign(u - .5) * (dx < t); Z = z + o * np.sign(v - .5) * (dz < t); y = f(x, z) + hh - .012 * (k < .01)
    P = np.stack([X, y, Z], -1).reshape(-1, 3); a, b = len(V_), len(U)
    if at is not None: c, s = np.cos(yaw), np.sin(yaw); P = np.stack([P[:, 0] * c + P[:, 2] * s + at[0], P[:, 1] + at[1], -P[:, 0] * s + P[:, 2] * c + at[2]], -1)
    F = [[j * b + i, (j + 1) * b + i, (j + 1) * b + i + 1, j * b + i + 1] for j in range(a - 1) for i in range(b - 1)]; M.add(P, F, mat, tint, ang=80)
def flatcap(M, x0, x1, z0, z1, y, t=.12, **k): cap(M, x0, x1, z0, z1, lambda x, z: np.zeros_like(x) + y, t, **k)
def bank(M, a, b, n, w=1.4, h=.7, y=None, seed=0, step=.5, lift=.0):  # drift against a wall that runs a -> b; n = way out of it
    a, b, n = np.array(a, float), np.array(b, float), np.array(n, float); L_ = np.linalg.norm(b - a); nu, nv = max(3, int(L_ / step / (1.8 if LO else 1))), 7 if not LO else 5; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv) ** 1.3); ww = w * (.7 + .6 * vn(u * L_ * .5 + seed, u * 0 + seed)); P = a + (b - a) * u[..., None] + n * (v * ww)[..., None]; e = np.sqrt(np.clip(np.minimum(u, 1 - u) * L_ / .8, 0, 1)); hh = h * e * (.45 + .9 * vn(u * L_ * .62 + 3 * seed, u * 0 + 5.1)) * ((1 - v) ** 1.8 + .10 * np.sin(v * 3.14)); g = gy(P[..., 0], P[..., 1]) if y is None else y; V = np.stack([P[..., 0], g + hh + lift - .05 * (v > .98), P[..., 1]], -1).reshape(-1, 3); F = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]; q = np.cross(V[1] - V[0], V[nu] - V[0]); M.add(V, F if q[1] > 0 else [f[::-1] for f in F], 'snow', '#ffffff', ang=80)
def icicles(M, a, b, n=20, l=.35, seed=0):
    r = np.random.default_rng(seed + 5); a, b = np.array(a, float), np.array(b, float)
    for t in r.random(n if not LO else n // 3): p = a + (b - a) * t; q = l * r.uniform(.15, 1) ** 1.6 * (1.2 - .5 * r.random()); w = .008 + q * .035; M.lathe([(.001, -q), (w * .45, -q * .5), (w, -.02), (w * 1.3, .02)], 6 if not LO else 4, 'ice', '#e6f2f8', p, capt=False)
def rock(M, x, y, z, hx, hy, hz, yaw=0, seed=0, n=3, snow=True, tint='#b8b4ac', cut=.30):  # boulder that fills its box, snow on what looks up
    import bmesh, bpy; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=(n + 1 if not LO else n), radius=1); V = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); D = V.copy(); s = seed * 4.7; V = np.sign(V) * np.abs(V) ** .86; V[:, 0] *= 1 - .30 * np.clip(V[:, 1], 0, 1) * (1 + .6 * np.sin(s)); V[:, 2] *= 1 - .34 * np.clip(V[:, 1], 0, 1); V /= np.abs(V).max(0); s = seed * 4.7; k = 1 + .62 * (fb(D[:, 0] * 1.3 + s, D[:, 1] * 1.3 + D[:, 2] * 1.1 + s, 3) - .5) + .34 * (np.abs(fb(D[:, 2] * 2.6 + s, D[:, 0] * 2.6 - D[:, 1] * 2.2, 2) - .5) - .12); V = V * k[:, None] * (hx, hy, hz); c, q = np.cos(yaw), np.sin(yaw); P = np.stack([V[:, 0] * c + V[:, 2] * q + x, V[:, 1] + y, -V[:, 0] * q + V[:, 2] * c + z], -1); M.add(P, F, 'rock', tint, ang=34)
    if snow: N_ = D / np.linalg.norm(D * (1 / hx, 1 / hy, 1 / hz), axis=1)[:, None]; up = D[:, 1] + .22 * (fb(D[:, 0] * 3 + s, D[:, 2] * 3) - .5); T_ = np.clip((up - cut) / .30, 0, 1); T_ = T_ * T_ * (3 - 2 * T_); P2_ = P + np.stack([P[:, 0] - x, 0 * T_, P[:, 2] - z], -1) * .015 + np.stack([0 * T_, T_ * min(.24, hy * .22) - (1 - np.clip((up - cut + .1) / .1, 0, 1)) * .1, 0 * T_], -1); G_F = [f for f in F if up[f].max() > cut]; M.add(P2_, G_F, 'snow', '#ffffff', ang=80)

def case(M, b, face, seed=0, wood='#7a5a3a', cards=('books', 'files0', 'books', 'files2'), n=5):  # open bookcase against a wall, filled
    r = np.random.default_rng(seed); al = b['hx'] > b['hz']; W = max(b['hx'], b['hz']); D = min(b['hx'], b['hz']); Q = Mesh('c'); H = b['hy'] * 2; Q.b2((-W, 0, -D), (-W + .035, H, D), 'wood', wood, .004); Q.b2((W - .035, 0, -D), (W, H, D), 'wood', wood, .004); Q.b2((-W, 0, -D), (W, H, -D + .02), 'wood', '#5f452c', 0); Q.b2((-W - .02, H, -D), (W + .02, H + .03, D + .02), 'wood', wood, .005)
    for k in range(n):
        y = .06 + k * (H - .08) / n; Q.b2((-W + .03, y - .03, -D), (W - .03, y, D), 'wood', wood, .003); x = -W + .05
        while x < W - .15:
            q = r.random(); w = min(W - .05 - x, r.uniform(.35, .75))
            if q < .66: c = DK_[cards[int(r.integers(len(cards)))]]; f = r.random() * .5; u0 = c[0] + (c[2] - c[0]) * f; h = min(.29, (H - .1) / n - .05); u1 = min(c[2], u0 + (c[3] - c[1]) * w / h); w = (u1 - u0) / (c[3] - c[1]) * h; zz = D - .05 - r.random() * .05; Q.add([(x, y, zz), (x + w, y, zz), (x + w, y + h, zz), (x, y + h, zz)], [[0, 1, 2, 3]], 'print', '#e8e2d8', uv=[[(u0, c[1]), (u1, c[1]), (u1, c[3]), (u0, c[3])]], ao=.8); Q.b2((x, y, -D + .03), (x + w, y + h * .82, zz - .004), 'cloth', '#8a7a60', 0)
            elif q < .8: Q.b2((x, y, -D + .04), (x + w * .8, y + r.uniform(.12, .24), D - .04), 'cloth', ('#9b8460', '#6a6f5e', '#8a5a44')[int(r.integers(3))], .008)
            elif q < .9: Q.lathe([(.05, 0), (.07, .06), (.05, .15), (.06, .17)], 12, 'gloss', ('#a8b8b4', '#b06a44', '#5f7d8a')[int(r.integers(3))], (x + .1, y, 0)); w = .25
            x += w + .03
    yaw = dict(s=0, n=np.pi, e=P2, w=-P2)[face]; M.merge(Q, (b['x'], 0, b['z']), yaw); sh(M, b['x'], b['z'], b['hx'] * 2 + .5, b['hz'] * 2 + .5)
def armchair(M, b, tint):
    Q = Mesh('a'); Q.b2((-.32, .16, -.30), (.32, .42, .38), 'cloth', tint, .05); Q.box((0, .64, -.32), (.66, .62, .18), 'cloth', tint, .06, rot=(-.14, 0, 0)); [Q.b2((s * .42 - .07 * (s > 0) - .03, .12, -.36), (s * .42 + .07 * (s < 0) + .03, .60, .36), 'cloth', tint, .05) for s in (-1, 1)]; [Q.cyl((s * .33, 0, t * .3), (s * .33, .15, t * .3), .02, 7, 'wood', '#4a3626') for s in (-1, 1) for t in (-1, 1)]; pillow(Q, (.02, .50, -.12), .4, .14, .36, '#c9a86a', (.35, .1, 0)); M.merge(Q, (b['x'], 0, b['z']), b['yaw']); sh(M, b['x'], b['z'], 1.3, 1.3)
def drawers(M, b, face, tint='#8a6242'): Q = Mesh('d'); Q.b2((-.55, .06, -.24), (.55, .85, .22), 'wood', tint, .008); [(Q.b2((s * .27 - .25, .12 + k * .24, .215), (s * .27 + .25, .34 + k * .24, .235), 'wood', '#99704c', .006), Q.lathe([(.012, 0), (.018, .02), (.001, .03)], 8, 'steel', '#c9b27a', (s * .27, .23 + k * .24, .235), (P2, 0, 0))) for s in (-1, 1) for k in range(3)]; M.merge(Q, (b['x'], 0, b['z']), dict(s=0, n=np.pi, e=P2, w=-P2)[face]); sh(M, b['x'], b['z'], 1.6, 1)
def rnd(M, c, r_, y, tint): M.lathe([(r_, y - .035), (r_ + .01, y - .02), (r_, y)], 28, 'wood', tint, (c[0], 0, c[1])); M.cyl((c[0], .06, c[1]), (c[0], y - .03, c[1]), .05, 10, 'wood', '#6d4a30'); M.lathe([(.28, 0), (.24, .04), (.05, .10)], 16, 'wood', '#6d4a30', (c[0], 0, c[1])); sh(M, *c, r_ * 2.6, r_ * 2.6)

# ---- a padded winter coat hanging by its loop from a peg: hood, slack shoulders, two sleeves, zip, flaps, cuffs, folds that deepen to the hem
def coat(M, side, plane, a, y, tint, l=.85, w=.20, hood=True):
    sg = 1 if side in 'ne' else -1; ph = a * 7.3 + y; n = 28 if not LO else 12; c0 = np.array([int(tint[i:i + 2], 16) for i in (1, 3, 5)]); shade = lambda k: '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c0 * k, 0, 255)); T = TILE.get('cloth', 1.)
    pt = lambda u, v, d: wp(side, plane, a + u, y + v, d)
    def skin(rows, col, fold=0., quilt=0., open_=False, mat='cloth', e=2.4):  # rows: (u, v, depth, half width, half depth)
        q = np.linspace(0, 2 * np.pi, n, endpoint=False); V, F, U = [], [], []; m = len(rows); acc = 0
        for i, (u, v, d, ru, rd) in enumerate(rows):
            t = i / (m - 1); f = 1 + fold * t ** 1.4 * (np.sin(q * 5 + ph + t * 1.6) * .6 + np.sin(q * 9 + ph * 2.1) * .4) + quilt * (1 if i % 2 else -1); cs, sn = np.cos(q), np.sin(q); X, Z = np.sign(cs) * np.abs(cs) ** (2 / e) * ru * f, np.sign(sn) * np.abs(sn) ** (2 / e) * rd * f
            V += [pt(u + p, v, max(.004, d + z)) for p, z in zip(X, Z)]
        per = 2 * np.pi * max(r[3] for r in rows) * .8 / T
        for i in range(m - 1):
            for k in range(n):
                k1 = (k + 1) % n; f = [i * n + k, i * n + k1, (i + 1) * n + k1, (i + 1) * n + k]; uv = [(k / n * per, -rows[i][1] / T), ((k + 1) / n * per, -rows[i][1] / T), ((k + 1) / n * per, -rows[i + 1][1] / T), (k / n * per, -rows[i + 1][1] / T)]
                F.append(f if sg > 0 else f[::-1]); U.append(uv if sg > 0 else uv[::-1])
        M.add(V, F, mat, col, ang=75, uv=U)
        for i, up in ((0, 1), (m - 1, -1)):
            R_ = [i * n + k for k in range(n)]; M.add([V[k] for k in R_], [list(range(n)) if (up > 0) == (sg < 0) else list(range(n))[::-1]], mat, col if up > 0 else '#15181a', ang=20)
    def grow(keys, m): K_ = np.array(keys, float); t = np.linspace(0, 1, m); s = np.linspace(0, 1, len(K_)); return [tuple(np.interp(t, s, K_[:, j]) for j in range(K_.shape[1])) for t in t]
    W = w / .20; hem = -l * .93; lean = .012 * np.sin(ph)
    M.cyl(wp(side, plane, a, y + .03, 0), wp(side, plane, a, y + .045, .1), .009, 8, 'steel', '#b8a06a')
    body = [(0, .02, .07, .035, .022), (0, -.005, .075, .085 * W, .045), (0, -.035, .08, .135 * W, .060), (lean, -.075, .083, .180 * W, .068), (lean, -.14, .086, .200 * W, .076), (lean, -.24, .09, .198 * W, .084), (lean * 1.4, -.36, .092, .190 * W, .086), (lean * 1.6, -.5, .094, .192 * W, .086), (lean * 2, hem * .82, .096, .204 * W, .088), (lean * 2, hem + .03, .098, .212 * W, .090), (lean * 2, hem, .098, .206 * W, .085)]
    skin(body, tint, .17, .012 if not LO else 0)
    for s in (-1, 1):
        k = .5 + .5 * np.sin(ph * 3 + s); skin(grow([(s * .150 * W, -.075, .085, .050, .050), (s * .200 * W, -.17, .10, .062, .062), (s * .226 * W, -.32, .112 + .02 * k, .058, .060), (s * .222 * W, -.48, .125 + .02 * k, .053, .055), (s * .206 * W, -.62 - .03 * k, .135 + .02 * k, .046, .049)], 11 if not LO else 5), shade(.94), .10, .035)
        v = -.62 - .03 * k; skin([(s * .206 * W, v + .012, .135 + .02 * k, .044, .046), (s * .205 * W, v - .02, .137 + .02 * k, .041, .043), (s * .204 * W, v - .05, .138 + .02 * k, .042, .044)], shade(.55))
    if hood: skin([(0, .035, .085, .045, .03), (0, .02, .105, .095, .05), (0, -.02, .125, .118, .058), (0, -.07, .138, .115, .052), (0, -.12, .142, .085, .038), (0, -.155, .14, .035, .018)], shade(1.08), .14, 0, e=2.)
    f = lambda v: np.interp(-v, [-r[1] for r in body], [r[2] + r[4] for r in body])
    zs = np.linspace(-.15, hem + .02, 9); ln = lambda v: lean * np.interp(-v, [.1, l], [1, 2])
    M.tube([pt(ln(v), v, f(v) + .004) for v in zs], .011, 6, 'cloth', shade(.62)); LO or M.tube([pt(ln(v), v, f(v) + .0145) for v in zs], .0035, 5, 'steel', '#a9a48f')
    for s in (-1, 1): v = hem * .66; M.box(pt(lean * 1.7 + s * .098 * W, v, f(v) + .003), (.10 * W, .045, .016) if side in 'ns' else (.016, .045, .10 * W), 'cloth', shade(.8), .006); LO or M.lathe([(.007, 0), (.006, .004)], 8, 'steel', '#8f8a78', pt(lean * 1.7 + s * .098 * W, v - .006, f(v) + .012), {'n': (P2, 0, 0), 's': (-P2, 0, 0), 'w': (0, 0, -P2), 'e': (0, 0, P2)}[side])
