# The town round the railway bridge: both banks of the river with their terraces, walls, boats and lamps, three more bridges, an elevated road, streets of houses to the edge of sight, and the lattice of the tower.
# Seen from the deck (y 8), from the roofs of the shops and, moved 129 m aside, from the mast at 120 m. Also paints tk_river.webp, what the water has to mirror. Run as said in tk_kit.py
# vertex alpha says what a face is: .1 offices  .3 flats, gallery side  .5 flats, balcony side  .7 houses and shops  .9 plain  1 a lamp (tint = its colour). uv: metres along, metres above the street
from tk_kit import *
r = np.random.default_rng(67); S_, N_, B_, T_w = Mesh('town_s'), Mesh('town_n'), Mesh('spans'), Mesh('tower'); C_ = 'city'; WAT = -4.; X0, X1, Z0, Z1 = -420, 420, -640, 330; LAMPS = []; ELEV = []
WALL = ['#8d8a84', '#a39c90', '#7c7f84', '#b3aca0', '#6f6a66', '#94867a', '#c2bdb2', '#7e746c', '#9aa0a2', '#65696e']; ROOF = ['#5c6f63', '#6e7272', '#565c60', '#75675e', '#4c5a55', '#7b7f80']; LAMPC = ['#ffc98a', '#eaf3ff', '#eaf3ff', '#ffd9a8']
def M_(z): return S_ if z > -75 else N_
def quad(M, P, tint, uv=None, a=.9): M.add([tuple(p) for p in P], [[0, 1, 2, 3]], C_, tint, uv=[uv or [(0, -1)] * 4], ao=a)
def bx(M, x0, x1, y0, y1, z0, z1, tint, roof=None, a=.9, o=0., sides='nsewu', kinds=None):  # box with facades
    F = dict(s=[(x0, z1), (x1, z1)], n=[(x1, z0), (x0, z0)], e=[(x1, z1), (x1, z0)], w=[(x0, z0), (x0, z1)])
    for s in sides:
        if s == 'u': quad(M, [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], roof or tint); continue
        (p, q), (u, v) = F[s]; L = abs(p - u) + abs(q - v); k = (kinds or {}).get(s, a); quad(M, [(p, y0, q), (u, y0, v), (u, y1, v), (p, y1, q)], tint, [(o, y0), (o + L, y0), (o + L, y1), (o, y1)] if k < .85 else None, k)
def lampq(M, c, d, tint): V, F = K._box(*[round(float(v), 4) for v in d], 0, 1); M.add(V, F, C_, tint, c, uv=[[(0, -1)] * len(f) for f in F], ao=1.)
near = lambda x, z: min(math.hypot(max(abs(x + 6) - 20, 0), max(-150 - z, z - 26, 0)), math.hypot(x, z + 205) - 45, math.hypot(max(abs(x + 6) - 24, 0), max(24 - z, z - 112, 0)))
def busy(x0, x1, z0, z1):  # ground that belongs to the places themselves, the river and the elevated road
    hit = lambda a, b, c, d: x1 > a and x0 < b and z1 > c and z0 < d
    return hit(-29, 17, 22, 112) or hit(-73, 14, 109, 206) or hit(-16, 4, -152, 28) or hit(-44, 44, -230, -149) or hit(-17, 17, -258, -224) or hit(-999, 999, -127.5, -22.5) or z1 > -151 and z0 < -134 and x1 > 44 and x0 < 999
def roofbits(M, x0, x1, z0, z1, h, d):  # tanks on legs, stair heads, air units, a mast, a billboard frame
    w, l = x1 - x0, z1 - z0
    if h > 11 and w > 6: a = x0 + w * r.uniform(.1, .5); b = z0 + l * r.uniform(.15, .5); bx(M, a, a + 3.2, h, h + 2.7, b, b + 4, '#9a968e', '#6e7272')
    if h > 13 and r.random() < .7 and d < 230:
        x, z = x0 + w * r.uniform(.55, .85), z0 + l * r.uniform(.3, .8); M.lathe([(1.05, 0), (1.05, 1.9), (.1, 2.35)], 10 if d < 90 else 6, C_, '#c4c8c4', (x, h + 1.5, z), ao=.9); [bx(M, x + a - .06, x + a + .06, h, h + 1.5, z + b - .06, z + b + .06, '#50565a', sides='nsew') for a in (-.75, .75) for b in (-.75, .75)]
    if d < 170: [bx(M, a, a + .9, h, h + 1.1, b, b + .5, '#b4b8b6') for a, b in ((x0 + r.uniform(.5, max(.6, w - 1.5)), z0 + r.uniform(.5, max(.6, l - 1.2))) for _ in range(int(r.integers(1, 5))))]
    if d < 200 and r.random() < .35: x, z = x0 + w * r.uniform(.2, .8), z0 + l * r.uniform(.2, .8); e = r.uniform(3, 6); bx(M, x - .04, x + .04, h, h + e, z - .04, z + .04, '#7a7e80', sides='nsew'); [bx(M, x - .6, x + .6, h + e - q, h + e - q + .05, z - .03, z + .03, '#7a7e80', sides='nsu') for q in (.2, .6, 1.)]
def building(x0, x1, z0, z1, h, kind, d, front):
    M = M_((z0 + z1) / 2); t = WALL[int(r.integers(len(WALL)))]; rf = ROOF[int(r.integers(len(ROOF)))]; o = float(r.integers(0, 90)) * 7.; back = dict(s='n', n='s', e='w', w='e')[front]; side = .7 if r.random() < .3 else .9
    kinds = {k: side for k in 'nsew'}; kinds[front] = {.5: .5, .3: .3}.get(kind, kind); kinds[back] = {.5: .3, .3: .5}.get(kind, kind)
    p = .9 if kind != .7 else 0; bx(M, x0, x1, 0, h, z0, z1, t, rf, kind, o, 'nsewu', kinds); ELEV.append((x0, x1, h, (z0 + z1) / 2, kind))
    if p and d < 260:  # parapet, seen as a thin rim
        e = .22; [bx(M, *q, t, t) for q in ((x0, x1, h, h + p, z1 - e, z1), (x0, x1, h, h + p, z0, z0 + e), (x0, x0 + e, h, h + p, z0 + e, z1 - e), (x1 - e, x1, h, h + p, z0 + e, z1 - e))] if not LO or d < 60 else None
    if kind == .7 and h < 10 and r.random() < .75:  # tiled roof over it
        k = min(x1 - x0, z1 - z0) * .28; e = .5; c = '#3c4247' if r.random() < .7 else '#5a4a44'
        if x1 - x0 > z1 - z0: m = (z0 + z1) / 2; quad(M, [(x0 - e, h, z1 + e), (x1 + e, h, z1 + e), (x1 + e, h + k, m), (x0 - e, h + k, m)], c); quad(M, [(x1 + e, h, z0 - e), (x0 - e, h, z0 - e), (x0 - e, h + k, m), (x1 + e, h + k, m)], c); [M.add([(x, h, z0), (x, h, z1), (x, h + k, m)], [[0, 1, 2]] if x > x0 else [[1, 0, 2]], C_, t, uv=[[(0, -1)] * 3], ao=.9) for x in (x0, x1)]
        else: m = (x0 + x1) / 2; quad(M, [(x1 + e, h, z1 + e), (x1 + e, h, z0 - e), (m, h + k, z0 - e), (m, h + k, z1 + e)], c); quad(M, [(x0 - e, h, z0 - e), (x0 - e, h, z1 + e), (m, h + k, z1 + e), (m, h + k, z0 - e)], c); [M.add([(x0, h, z), (x1, h, z), (m, h + k, z)], [[0, 1, 2]] if z > z0 else [[1, 0, 2]], C_, t, uv=[[(0, -1)] * 3], ao=.9) for z in (z0, z1)]
    elif d < 300 and not (LO and d > 70): roofbits(M, x0, x1, z0, z1, h, d)
    if kind in (.3, .5) and d < 75 and not LO:  # real balconies where one stands close
        for y in np.arange(3.1, h - 1.5, 3.1):
            for s, dp, op in ((front if kind == .5 else back, 1.2, 1), (back if kind == .5 else front, 1.1, 0)):
                q = dict(s=(x0, x1, z1, z1 + dp), n=(x0, x1, z0 - dp, z0), e=(x1, x1 + dp, z0, z1), w=(x0 - dp, x0, z0, z1))[s]; bx(M, q[0], q[1], y - .14, y, q[2], q[3], t); w = .08; R = dict(s=(q[0], q[1], q[3] - w, q[3]), n=(q[0], q[1], q[2], q[2] + w), e=(q[1] - w, q[1], q[2], q[3]), w=(q[0], q[0] + w, q[2], q[3]))[s]; bx(M, R[0], R[1], y, y + 1.05, R[2], R[3], '#b8b4aa' if op else '#8c9094')
    if d < 120 and h > 12 and r.random() < .5:  # lit sign up the corner or on the roof
        c = ['#ff5a4a', '#4fb8ff', '#ffd05a', '#5affb0', '#f4f7ff'][int(r.integers(5))]; e = r.uniform(3, 6); x = x1 + .5 if front in 'sn' else (x1 if front == 'e' else x0); z = (z1 if front == 's' else z0) if front in 'sn' else z1 + .5; lampq(M, (x, h - e / 2 - 1, z), (.9, e, .16) if front in 'ew' else (.16, e, .9), c); LAMPS.append((x, h - e / 2 - 1, z, c, e * .8))
def block(x0, x1, z0, z1):
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; d = max(0, near(cx, cz)); low = fb(cx * .011 + 3, cz * .011) < .43; far = d > 240
    if far and LO and r.random() < .25: return
    for row, (za, zb) in enumerate(((z0, cz - .4), (cz + .4, z1))):
        x = x0
        while x < x1 - 4:
            w = r.uniform(7, 12) if low else r.uniform(9, 18); w = w * (1.7 if far else 1.) * (1.5 if LO else 1.); w = w if x1 - x - w > 5 else x1 - x; a, b = x, x + w - (.4 if low else .7); x += w
            if busy(a, b, za, zb): continue
            q = r.random(); h = r.uniform(5.6, 9) if low and q < .85 else r.choice([12.4, 15.5, 18.6, 21.7, 24.8, 31., 37.2], p=[.2, .2, .2, .15, .12, .08, .05]); kind = .7 if h < 10 else r.choice([.1, .3, .5, .7], p=[.28, .22, .34, .16])
            riv = min(abs(zb + 22), abs(za + 128)) < 22; h = max(h, 18.6) if riv and h > 10 else h
            if near(cx, cz) < 26 and cz > -150: h = min(h, 15.5)
            if near(cx, cz) < 8 and cz > 20: h = min(h, r.choice([9.3, 12.4, 15.5]))
            e = r.uniform(0, 1.5); f = 's' if row else 'n'; f = ('n' if cz > -75 else 's') if riv else f; building(a, b, za + (e if not row else 0), zb - (e if row else 0), float(h), float(kind), max(0, near((a + b) / 2, (za + zb) / 2)), f)
BX, BZ = 52., 34.
xs = np.arange(X0, X1, BX); zs = [z for z in np.arange(-18., Z1, BZ)] + [z for z in np.arange(-132. - BZ, Z0, -BZ)]
for z in zs:
    for i, x in enumerate(xs): sh = 0; wide = 6 if i % 3 == 0 else 0; block(x + 4 + wide, x + BX - 3, z + 3.4, z + BZ - 3.4)
# streets: wet asphalt, pavements, middle lines, crossings; lamps on poles
for M, a, b in ((S_, -22.4, Z1), (N_, Z0, -127.6)):
    nx, nz = (12, 8) if not LO else (6, 4)
    for i in range(nx):
        for j in range(nz): u0, u1 = X0 + (X1 - X0) * i / nx, X0 + (X1 - X0) * (i + 1) / nx; v0, v1 = a + (b - a) * j / nz, a + (b - a) * (j + 1) / nz; quad(M, [(u0, -.02, v1), (u1, -.02, v1), (u1, -.02, v0), (u0, -.02, v0)], '#4a4c50')
def free(x, z, m=2.): return not busy(x - m, x + m, z - m, z + m)
def lamp_(x, z, tint, y=6.5, arm=1.2):
    M = M_(z); LAMPS.append((x + arm, y, z, tint, 1.)); D = near(x, z)
    if D < 150: bx(M, x - .06, x + .06, 0, y, z - .06, z + .06, '#5a6064', sides='nsew'); D < 60 and bx(M, x, x + arm, y - .02, y + .06, z - .04, z + .04, '#5a6064', sides='nsu')
    lampq(M, (x + arm, y - .06, z), (.7, .10, .26) if D < 150 else (.9, .3, .5), tint); D < 230 and pool.append((x + arm, z, tint, 6.))
pool = []
for z in zs:
    for i, x in enumerate(xs):
        for q in ((0, 1) if near(x, z) < 200 and not LO else (0,)):
            X, Z_ = x + 2 + 26 * q, z + 2.6
            if free(X, Z_) and r.random() < .93: lamp_(X, Z_, LAMPC[int(r.integers(4))])
        if i % 3 == 0 and near(x, z) < 330 and free(x + 2, z + 17, 5):  # avenue: a lamp more, lines, a crossing
            lamp_(x - 1.5, z + 17, '#ffc98a', 8., 1.8)
            for q in range(5): quad(M_(z), [(x + 3 - .08, .0, z + 6 + q * 5 + 2.6), (x + 3 + .08, .0, z + 6 + q * 5 + 2.6), (x + 3 + .08, .0, z + 6 + q * 5), (x + 3 - .08, .0, z + 6 + q * 5)], '#d8d8d0') if not LO else None
            for q in range(9): quad(M_(z), [(x - 3 + q * 1.2, .0, z + 5.6), (x - 3 + q * 1.2 + .5, .0, z + 5.6), (x - 3 + q * 1.2 + .5, .0, z + 2.6), (x - 3 + q * 1.2, .0, z + 2.6)], '#dcdcd4') if near(x, z) < 200 else None
for x, z, c, s in pool: e = 9.; M_(z).add([(x - e, .015, z + e), (x + e, .015, z + e), (x + e, .015, z - e), (x - e, .015, z - e)], [[0, 1, 2, 3]], 'pool', c, uv=[[(-1, -1), (1, -1), (1, 1), (-1, 1)]], ao=1.)
# the banks: flood wall, terrace by the water with a rail and low lamps, trees, and boats asleep at it
for s, z in ((1, -30.), (-1, -120.)):
    M = M_(z); q = lambda d0, d1: sorted((z + s * d0, z + s * d1)); n = 14 if not LO else 5
    for i in range(n):
        a, b = X0 + (X1 - X0) * i / n, X0 + (X1 - X0) * (i + 1) / n; z0, z1 = q(0, 6.); bx(M, a, b, WAT - 2, -2., z0, z1, '#8a8880', '#77756e', sides=('n' if s > 0 else 's') + 'u'); z0, z1 = q(6., 6.5); bx(M, a, b, -2., 1.6, z0, z1, '#9a978e', '#a8a59c', sides='nsu'); z0, z1 = q(6., 7.6); quad(M, [(a, .0, z1), (b, .0, z1), (b, .0, z0), (a, .0, z0)], '#6e6c66')
    for x in np.arange(-300 if not LO else -140, 300 if not LO else 140, 2. if not LO else 6.):
        zz = z + s * .35; D = abs(x + 6)
        if D < 170: bx(M, x - .03, x + .03, -2, -.95, zz - .03, zz + .03, '#3e4a4e', sides='nsew' if D < 50 else ('n' if s > 0 else 's'))
    for y in (-.95, -1.3, -1.65): bx(M, -300, 300, y - .025, y + .025, z + s * .35 - .025, z + s * .35 + .025, '#3e4a4e', sides='nsu')
    for i, x in enumerate(np.arange(-392, 400, 14.)):
        c = '#bfe0ff' if s > 0 else '#ffd6a0'; lampq(M, (x, -.35, z + s * 5.7), (.5, .16, .12), c); LAMPS.append((x, -.4, z + s * 5.7, c, 1.2)); M.add([(x - 3.4, -1.99, z + s * 3 + 3), (x + 3.4, -1.99, z + s * 3 + 3), (x + 3.4, -1.99, z + s * 3 - 3), (x - 3.4, -1.99, z + s * 3 - 3)], [[0, 1, 2, 3]], 'pool', c, uv=[[(-1, -1), (1, -1), (1, 1), (-1, 1)]], ao=1.)
        if s > 0: wz = z + s * 5.98
        else: wz = z + s * 5.98
        M.add([(x - 3 * s, -2, wz), (x + 3 * s, -2, wz), (x + 3 * s, 1.55, wz), (x - 3 * s, 1.55, wz)][::1 if s < 0 else 1], [[0, 1, 2, 3]] if s < 0 else [[0, 1, 2, 3]], 'pool', c, uv=[[(-1, -.75), (1, -.75), (1, 1), (-1, 1)]], ao=1.)
    for x in np.arange(-380, 390, 9.5 if not LO else 24):  # cherry trees along the wall
        X = x + r.uniform(-2, 2); zz = z + s * r.uniform(8.6, 9.6)
        if abs(X + 6) < 13 or r.random() < .15: continue
        h = r.uniform(3.4, 5.2); D = abs(X + 6); bx(M, X - .14, X + .14, 0, h * .6, zz - .14, zz + .14, '#2e2a26', sides='nsew'); k = 9 if D < 60 and not LO else 4 if D < 160 and not LO else 2
        for _ in range(k):
            c = np.array([X + r.normal(0, 1.5), h * .72 + r.uniform(-.4, 1.9), zz + r.normal(0, 1.1)]); R = r.uniform(.9, 1.6) * (1.35 if k < 9 else 1); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2 if D < 60 and not LO else 1, radius=1.); V = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); V = V * (R * (1 + .30 * (fb(V[:, 0] * 2.7 + c[0], V[:, 1] * 2.7 + V[:, 2] * 1.9) - .5) * 2))[:, None] * np.array([1.15, .78, 1.]); M.add(V, F, C_, ['#33422a', '#3b4a2c', '#2c3a27'][int(r.integers(3))], c, uv=[[(0, -2)] * 3 for _ in F], ao=.9, ang=80)
def boat(M, x, z, L, yaw=0., on=True):  # roofed pleasure boat: low hull, row of paper windows, lanterns under the eaves
    Q = Mesh('q'); w = 2.1; G = [[(a * L / 2 * k, y, b * w * k2) for a, b in ((-1, -.55), (-.9, -1), (.72, -1), (1, -.25), (1, .25), (.72, 1), (-.9, 1), (-1, .55), (-1, -.55))] for y, k, k2 in ((-.3, .93, .8), (.75, 1, 1.))]; grid(Q, G, C_, '#5c4a3a', lambda p: (p[0] * .1, 0, p[2]), UV=[[(0, -1)] * 9] * 2, ao=.9); quad(Q, [(-L / 2, .72, w), (L / 2 * .8, .72, w), (L / 2 * .8, .72, -w), (-L / 2, .72, -w)], '#6a5a48')
    a, b = -L * .40, L * .30; bx(Q, a, b, .72, 1.25, -1.7, 1.7, '#6b4a34', sides='nsew'); bx(Q, a, b, 1.95, 2.15, -1.7, 1.7, '#5a3f2e', sides='nsew')
    n = int((b - a) / 1.3); [lampq(Q, (a + (i + .5) * (b - a) / n, 1.6, 0), ((b - a) / n - .12, .68, 3.36), '#ffc27a') for i in range(n)]
    c = '#4a3c34'; quad(Q, [(a - .7, 2.1, 2.2), (b + .7, 2.1, 2.2), (b + .5, 2.75, 0), (a - .5, 2.75, 0)], c); quad(Q, [(b + .7, 2.1, -2.2), (a - .7, 2.1, -2.2), (a - .5, 2.75, 0), (b + .5, 2.75, 0)], c)
    for i in range(int(L / 1.1) if not LO else 5):
        X = a - .5 + i * (b - a + 1) / max(1, (int(L / 1.1) if not LO else 5) - 1); [Q.lathe([(.05, -.17), (.14, -.1), (.155, 0), (.14, .1), (.05, .17)], 8, C_, '#ff7a48', (X, 1.98, s * 2.12), ao=1.) for s in (-1, 1)]
    for m, q in Q.parts.items(): Q.parts[m] = [(P, N, np.tile([0, -1.], (3, 1)), C, e, o) for P, N, U, C, e, o in q]
    M.merge(Q, (x, WAT + .1, z), yaw); [LAMPS.append((x + q, WAT + 1.8, z, '#ffab66', 2.2)) for q in np.linspace(-L * .35, L * .3, 5)]
boat(S_, 26, -33.4, 21); boat(S_, 51, -33.2, 18); boat(S_, -44, -33.3, 20, np.pi); boat(N_, -34, -116.8, 19); boat(N_, 84, -116.6, 22, np.pi); [boat(M_(z), x, z, L) for x, z, L in ((-118, -33.4, 18), (150, -116.7, 20), (-96, -116.7, 20))]
# three more bridges: a tied arch to the east, a plain girder to the west, a cable bridge beyond; and the elevated road along the north bank
def span_deck(x, w, y, tint, lampc, step=15., h=1.5):
    bx(B_, x - w / 2, x + w / 2, y - h, y, -134, -16, tint, '#53565a', sides='ew'); quad(B_, [(x - w / 2, y, -16), (x + w / 2, y, -16), (x + w / 2, y, -134), (x - w / 2, y, -134)], '#53565a'); quad(B_, [(x - w / 2, y - h, -134), (x + w / 2, y - h, -134), (x + w / 2, y - h, -16), (x - w / 2, y - h, -16)], '#3a3d40')
    for s in (-1, 1):
        X = x + s * (w / 2 - .3); bx(B_, X - .06, X + .06, y + .95, y + 1.05, -134, -16, '#8a9496', sides='ewu'); [bx(B_, X - .05, X + .05, y, y + 1., z - .05, z + .05, '#8a9496', sides='ew') for z in np.arange(-132, -18, 2.4 if not LO else 8)]
        for z in np.arange(-126, -20, step): bx(B_, X - .07, X + .07, y, y + 7, z - .07, z + .07, '#6a7478', sides='nsew'); lampq(B_, (X - s * .9, y + 7, z), (1.6, .14, .3), lampc); LAMPS.append((X, y + 7, z, lampc, 1.6))
    for z in (-49, -75 - 26): bx(B_, x - w / 2 + 1, x + w / 2 - 1, WAT - 2, y - h, z - 1.6, z + 1.6, '#8c897f', '#8c897f', sides='nsew')
def arch(x, z0, z1, y, rise, tint, w=1., n=22):
    n = n if not LO else 10; P = [(x, y + rise * 4 * t * (1 - t), z0 + (z1 - z0) * t) for t in np.linspace(0, 1, n + 1)]; [B_.strut(a, b, w, 1.3, C_, tint, 0, (1, 0, 0) if 0 else (0, 1, 0), False) for a, b in zip(P, P[1:])]; [bx(B_, p[0] - .07, p[0] + .07, y - .5, p[1], p[2] - .07, p[2] + .07, tint, sides='nsew') for p in P[1:-1]]; return P
span_deck(112, 18, 5.2, '#4a7f8e', '#ffd9a0')
for x in (103.6, 120.4):
    for a, b in ((-124, -101), (-101, -49), (-49, -26)):
        P = arch(x, a, b, 5.2, 9 if b - a > 40 else 3.6, '#5b98a8'); 
        for p in P[1:-1:2]: lampq(B_, (p[0], p[1] - .85, p[2]), (.3, .10, .5), '#6fd6ff'); LAMPS.append((p[0], p[1], p[2], '#6fd6ff', .7))
[bx(B_, 103.6, 120.4, 5.2 + 9 * 4 * t * (1 - t) - .3, 5.2 + 9 * 4 * t * (1 - t) + .3, -101 + 52 * t - .3, -101 + 52 * t + .3, '#5b98a8') for t in (.3, .4, .5, .6, .7)]
span_deck(-150, 20, 5.6, '#9c4438', '#ffc98a', 18, 2.6)
span_deck(286, 22, 7.5, '#8f9aa6', '#eaf3ff', 21, 1.6)
for z in (-52, -98):
    for x in (277, 295): B_.strut((x, -4, z), (286 + (x - 286) * .55, 44, z), 1.6, 2., C_, '#aab4bc', 0, (0, 0, 1)); lampq(B_, (286 + (x - 286) * .55, 44.3, z), (.5, .4, .5), '#ff3a28')
    [bx(B_, 277, 295, y, y + 1.2, z - .6, z + .6, '#aab4bc') for y in (30, 43)]
    for x in (277, 295):
        for i in range(8): t = (i + 1) / 8; [B_.strut((286 + (x - 286) * .55, 43 - i * 1.6, z), (x, 7.6, z + s * 23 * t), .14, .14, C_, '#c4d0da', 0, (0, 1, 0), False) for s in (-1, 1)]
E0 = 50; EP = [(E0 + 6 * i, 13.4) for i in range(62)]; ez = -142.5
bx(B_, E0, X1, 11.6, 13.4, ez - 6.5, ez + 6.5, '#8e938f', '#4e5154', sides='nswu'); quad(B_, [(E0, 11.6, ez - 6.5), (X1, 11.6, ez - 6.5), (X1, 11.6, ez + 6.5), (E0, 11.6, ez + 6.5)], '#4a4d4c')
for s in (-1, 1): bx(B_, E0, X1, 13.4, 14.5, ez + s * 6.4 - .15, ez + s * 6.4 + .15, '#a7aba6', sides='nsu')
for x in np.arange(E0 + 8, X1, 26): bx(B_, x - 1, x + 1, 0, 9.8, ez - 1.1, ez + 1.1, '#8f918c', sides='nsew'); bx(B_, x - 1.1, x + 1.1, 9.8, 11.6, ez - 6, ez + 6, '#8f918c', sides='nsew')
for x in np.arange(E0 + 6, X1, 21): [(bx(B_, x - .06, x + .06, 13.4, 22, ez + s * 6.3 - .06, ez + s * 6.3 + .06, '#6e7678', sides='nsew'), lampq(B_, (x, 22, ez + s * 5.4), (.34, .12, 1.7), '#ffae5c'), LAMPS.append((x, 22, ez + s * 5.4, '#ffae5c', 1.8))) for s in (-1, 1)]
# ---- the tower: four legs that lean in, rings and crossed braces of round tube, up to its deck and on into the cloud
WH = '#c9d0d4'; hw = lambda y: 15.5 - 6.2 * (min(y, 118) / 118) ** .72 if y < 118.5 else 6. - 3.2 * (y - 118) / 90; CZ = -238.; c4 = lambda y, k, f=1.: np.array([(-1, 1, 1, -1)[k % 4] * hw(y) * f, y, CZ + (-1, -1, 1, 1)[k % 4] * hw(y) * f])
def tube(a, b, R, seg=10, tint=WH): T_w.cyl(a, b, R, seg if not LO else 4, 'iron', tint, capb=False, capt=False)
TOP = Mesh('towertop'); Y_ = [0, 13, 25, 37, 49, 61, 73, 85, 96, 107, 117.5]
def cage(M, Y, r0, r1, r2):
    t = lambda a, b, R, s=10: M.cyl(a, b, R, s if not LO else 4, 'iron', WH, capb=False, capt=False)
    for i, (a, b) in enumerate(zip(Y, Y[1:])):
        for k in range(4):
            t(c4(a, k), c4(b, k), r0, 14); 
            if a > 0 or 1: 
                if not (a == 0 and k == 2): t(c4(a, k), c4(b, k + 1), r1); t(c4(a, k + 1), c4(b, k), r1)
                else: t(c4(8.2, k), c4(b, k + 1), r1); t(c4(8.2, k + 1), c4(b, k), r1)
            t(c4(b, k), c4(b, k + 1), r1); m = (a + b) / 2; not LO and a > 0 and t((c4(a, k) + c4(b, k)) / 2, (c4(a, k + 1) + c4(b, k + 1)) / 2, r2)
cage(T_w, Y_, .55, .24, .13); cage(TOP, [130, 142, 154, 166, 178, 190, 202, 208], .34, .17, .1)
T_w.cyl((0, 6.4, CZ), (0, 117, CZ), 3.1, 20 if not LO else 10, 'wall', '#b9bdbc', capb=False); [T_w.cyl((0, y, CZ), (0, y + .5, CZ), 3.25, 20 if not LO else 8, 'iron', WH) for y in np.arange(13, 116, 12)]
[T_w.b2((s * 3.0 - .5, 6.4, CZ - .8), (s * 3.0 + .5, 117, CZ + .8), 'iron', '#8f989c', 0) for s in (-1, 1)]
TOP.lathe([(9.6, 118.6), (11.4, 122), (12.2, 126), (12.2, 129.4), (9.8, 131)], 36 if not LO else 16, 'iron', WH, (0, 0, CZ), ang=30); TOP.lathe([(12.24, 126.6), (12.24, 128.8)], 36 if not LO else 16, 'coat', '#101418', (0, 0, CZ), capb=False, capt=False); TOP.cyl((0, 131, CZ), (0, 206, CZ), 1.9, 12, 'wall', '#a9aeae'); TOP.cyl((0, 206, CZ), (0, 262, CZ), .9, 10, 'iron', WH, r2=.35)
for y, R in ((207, .5), (234, .4), (262, .4), (131.5, .4)): [lit(TOP, 'one', lambda q: q.box((math.cos(a) * (1.2 if y > 140 else 12.3), y, CZ + math.sin(a) * (1.2 if y > 140 else 12.3)), (R, R, R), 'coat', '#ffffff', 0), '#ff3a24') for a in (.8, 2.4, 3.9, 5.5)]
LAMPS.append((0, 90, CZ, '#cfe0ff', 9.))
# ---- from the mast one looks down on the street, the railway and the squares: a plain likeness of them for that height only
PL = Mesh('plan'); poolp = lambda x, z, c, e=8., y=.05: PL.add([(x - e, y, z + e), (x + e, y, z + e), (x + e, y, z - e), (x - e, y, z - e)], [[0, 1, 2, 3]], 'pool', c, uv=[[(-1, -1), (1, -1), (1, 1), (-1, 1)]], ao=1.)
quad(PL, [(-29, .02, 112), (17, .02, 112), (17, .02, 13), (-29, .02, 13)], '#4a4c4e'); quad(PL, [(-46, .02, -137), (46, .02, -137), (46, .02, -262), (-46, .02, -262)], '#4a4c4e')
for x0, x1, z0, z1, h, s in LAY['ROOFS']: bx(PL, x0, x1, 0, h, z0, z1, WALL[int(z0) % 10], ROOF[int(z1) % 6], .7)
bx(PL, -25, -13, 0, 7.6, 54, 70, '#4a3a48', '#5e6466'); lampq(PL, (-12.6, 5.3, 62), (.3, 1.8, 8.6), '#ff5a9a'); poolp(-9, 62, '#ff9ac0', 10)
[(lampq(PL, l['p'], (.5, 1.4, 1.0), l['color']), poolp(-6 + (l['p'][0] + 6) * .6, l['p'][2], l['color'], 7)) for l in LAY['lights'] if l['id'].startswith('ka') and l['id'][2:].isdigit()]
bx(PL, -13, 1, 6.7, 8, -138, 14, '#8a8880', '#4a4846'); [quad(PL, [(x - .1, 8.1, 14), (x + .1, 8.1, 14), (x + .1, 8.1, -138), (x - .1, 8.1, -138)], '#a8acae') for x in (-9.4, -8.2, -4.4, -3.2)]; bx(PL, LAY['TRAIN8']['x'] - 1.5, LAY['TRAIN8']['x'] + 1.5, 8.6, 11.7, -126.5, -26, '#c9cdcd', '#8d9294')
for x in (-12.86, .86):
    [bx(PL, x - .3, x + .3, y - .4, y + .4, -117.5, -12.5, '#4c6a5e') for y in (7.2, 17.2)]; Z_ = np.arange(-117.5, -12, 7.5); [bx(PL, x - .15, x + .15, 7.5, 17, z - .15, z + .15, '#4c6a5e', sides='nsew') for z in Z_]; [PL.strut((x, 7.5 if i % 2 else 17, a), (x, 17 if i % 2 else 7.5, b), .3, .3, C_, '#4c6a5e') for i, (a, b) in enumerate(zip(Z_, Z_[1:]))]
[bx(PL, -12.86, .86, 16.9, 17.3, z - .15, z + .15, '#4c6a5e') for z in np.arange(-117.5, -12, 7.5)]; [bx(PL, -13.6, 1.6, -5, 6.4, z - 1.7, z + 1.7, '#8c897f') for z in (-46, -84)]
for z0, z1, up in ((14, 26, 1), (-150, -138, 0)): quad(PL, [(-10.4, 0 if up else 8, z1), (-1.6, 0 if up else 8, z1), (-1.6, 8 if up else 0, z0), (-10.4, 8 if up else 0, z0)], '#8a8880')
[bx(PL, *q, '#b4b0a6') for q in ((-34, -10.4, 0, 12, -150.3, -149.7), (-1.6, 34, 0, 12, -150.3, -149.7), (-34.3, -33.7, 0, 12, -226, -150), (33.7, 34.3, 0, 12, -226, -150), (-34, 34, 0, 12, -226.3, -225.7))]
for i in range(3):
    for j, (a, b) in enumerate(((-32, -.8), (.8, 32))): quad(PL, [(a, .04, -176.5 - 25 * i + 25), (b, .04, -176.5 - 25 * i + 25), (b, .04, -200.5 - 25 * i + 25), (a, .04, -200.5 - 25 * i + 25)], '#c6c3bc' if (i + j) % 2 else '#7a7a78')
for l in LAY['lights']:
    if l['id'].startswith('sq'): lampq(PL, l['p'], (2.2, .3, 2.2), '#eef3ff'); poolp(l['p'][0] * .9, l['p'][2], '#dfe9ff', 13)
qr = np.random.default_rng(5); g_ = 30 if not LO else 62  # and the city goes on to where the haze closes
for x in np.arange(-1290, 1300, g_):
    for z in np.arange(-1500, 1100, g_):
        d = math.hypot(x, z + 200)
        if d > 1240 or (-420 < x < 420 and -640 < z < 330) or -150 < z < -8: continue
        w, l = qr.uniform(.45, .85, 2) * g_ * .5; h = 6 + 34 * qr.random() ** 3 * (1.3 if fb(x * .004 + 9, z * .004) > .55 else .5) + (qr.random() < .02) * 45; k = .1 if h > 24 else .5 if h > 12 else .7; X, Z = x + qr.uniform(-4, 4), z + qr.uniform(-4, 4); bx(PL, X - w, X + w, 0, h, Z - l, Z + l, WALL[int(qr.integers(10))], ROOF[int(qr.integers(6))], k, 0, 'u' + ('e' if x < 0 else 'w') + ('s' if z < -200 else 'n'))
[quad(PL, [(x, -.6, z + 130), (x + 130, -.6, z + 130), (x + 130, -.6, z), (x, -.6, z)], '#3c3e40') for x in np.arange(-1300, 1299, 130) for z in [*np.arange(-8, 1100, 130), *np.arange(-1450, -150, 130)]]
[bx(PL, s * 37.3 - 3.6, s * 37.3 + 3.6, 0, 4, z - 4.3, z + 4.3, '#77756e') for s, z in ((-1, -164), (1, -212))]; bx(PL, -13, 13, 0, 6.6, -252, -226.2, '#8a8f92', '#5c6266'); bx(PL, -3, 3, 0, 1, -191, -185, '#6c6b68', '#3a3e42')
# ---- water, finer where one looks down on it
W = Mesh('water'); gx = np.unique(np.concatenate([np.linspace(X0 * 1.6, -80, 10), np.linspace(-80, 80, 9), np.linspace(80, X1 * 1.6, 10)])); grid(W, [[(x, WAT, z) for x in gx] for z in np.linspace(-121, -29, 5)], 'river', '#ffffff', (0, 1, 0), ao=1.)
# ---- what the water mirrors: both banks in elevation, x -420..420, y -4..60; upper half of the picture the south bank, lower half the north. Windows are averaged, lamps kept
if not LO:
    from PIL import Image; from scipy import ndimage as nd; PW, PH_ = 2048, 256; lin = lambda c: srgb(c); im = np.zeros((2, PH_, PW, 3)); xi = lambda x: (x - X0) / (X1 - X0) * PW; yi = lambda y: PH_ - (y - WAT) / 64. * PH_; q = np.random.default_rng(4)
    for b in (0, 1):
        E_ = [e for e in ELEV if (e[3] > -75) == (b == 0) and abs(e[3] - (-22 if b == 0 else -128)) < 95]; E_.sort(key=lambda e: -abs(e[3] - (-22 if b == 0 else -128)))
        for x0, x1, h, z, k in E_:
            i0, i1, j = int(max(0, xi(x0))), int(min(PW, xi(x1))), int(max(0, yi(h))); fade = math.exp(-abs(z - (-22 if b == 0 else -128)) / 60.)
            if i1 <= i0: continue
            A = np.zeros((PH_ - j, i1 - i0, 3)) + np.array([.004, .005, .007]); y = np.arange(PH_ - j)[:, None] / PH_ * 64.; fl_ = (np.arange(PH_ - j) / PH_ * 64. / 3.1).astype(int); c = np.array(lin(['#ffcf96', '#e6f0ff'][int(q.random() < (.8 if k < .2 else .35))])); on = q.random((fl_.max() + 1, (i1 - i0) // 3 + 1)) < (.5 if k < .2 else .42); w = np.repeat(on[fl_], 3, 1)[:, :i1 - i0] * ((np.arange(PH_ - j) / PH_ * 64. % 3.1) > 1.2)[:, None]; A += w[..., None] * c * (.55 if k < .6 else .3) * (.35 + .65 * fade)
            im[b, j:, i0:i1] = A
        for x, y, z, c, s in LAMPS:
            bz = -26 if b == 0 else -124; D = abs(z - bz)
            if (z > -75) != (b == 0) or D > 70 or not X0 < x < X1: continue
            i, j = xi(x), yi(y); R = 1.3 + .5 * s
            if not 2 < j < PH_ - 2: continue
            yy, xx = np.mgrid[max(0, int(j) - 9):min(PH_, int(j) + 10), max(0, int(i) - 9):min(PW, int(i) + 10)]; im[b, yy, xx] += np.exp(-((xx - i) ** 2 + (yy - j) ** 2) / R ** 2)[..., None] * np.array(lin(c)) * (4. / (1 + D / 26))
        im[b] = im[b] + nd.gaussian_filter(im[b], (5, 5, 0)) * .5
    P_ = np.concatenate([im[0], im[1]]); P_ = np.sqrt(np.clip(P_ / 4., 0, 1)); I_ = Image.fromarray((P_ * 255).astype(np.uint8)); I_.save(os.path.join(TEX, 'tk_river.webp'), quality=88, method=6); I_.resize((1024, 256), Image.LANCZOS).save(os.path.join(TEX, '../mobile/textures/tk_river.webp'), quality=84, method=6); I_.save(os.environ['SHEET']) if os.environ.get('SHEET') else None
print('lamps', len(LAMPS), 'houses', len(ELEV)); OWNP = 'pool'; MINE.add('pool')
for M in (S_, N_, B_, W, PL): M.ao = {m: np.concatenate([[t[5] if t[5] >= 0 else .9] * 3 for t in q]) if q else np.ones(0) for m, q in M.parts.items()}
for M in (S_, N_, B_):  # lathes and struts carry no metres
    if C_ in M.parts: M.parts[C_] = [t if t[2].shape == (3, 2) and (t[5] < .85 and t[5] > 0 or (t[2][:, 1] < 0).all()) else (t[0], t[1], np.tile([0, -1.], (3, 1)), *t[3:]) for t in M.parts[C_]]
for M in (T_w, TOP): M.ao = {m: np.ones((len(q), 3)) for m, q in M.parts.items()}
out('town', [S_, N_, B_, T_w, TOP, W, PL])
