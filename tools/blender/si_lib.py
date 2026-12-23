# Modelling helpers for the insides of chapter 2, on top of in_lib: rooms with real windows, cloth, furniture that fills its collision box, plants, lanterns.
# Every si_*.py is run as:  node tools/dev/inside/dump2.mjs /tmp/l2.json; /opt/bl/v/bin/python tools/blender/si_x.py /tmp/l2.json   and again with LO=1 for phones
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import in_lib as L, in_kit as K
from in_lib import *
K.ATLAS.clear(); K.ATLAS.update(json.load(open(os.path.join(TEX, 'si_atlas.json')))); DK_ = K.ATLAS['decals']
TILE.update(floor=2., wall=2.4, paper=1.1, roof=3., conc=3., print=1.)
LAY = L.LAYOUT; WIN = LAY['windows']; LO = K.LO
def out(n, S): write_glb(os.path.join(MODELS, f'si_{n}.glb.bin'), S)
def places(n, P): LO or open(os.path.join(MODELS, f'si_{n}.json'), 'w').write(json.dumps(P, separators=(',', ':')))
def bx(kind, i=0, x=None, z=None): Q = [b for b in LAY['boxes'] if b['kind'] == kind and (x is None or abs(b['x'] - x) < .3) and (z is None or abs(b['z'] - z) < .3)]; return Q[i]
# ---- sheets and rooms
def sheet(M, o, u, v, mat, tint, step=1., holes=(), at=(0, 0), bump=None, uvs=None):
    """grid from o along u and v (vectors), normal u x v, uv in metres. holes: rects (a, b, c, d) in metres along u and v"""
    o, u, v = (np.array(q, float) for q in (o, u, v)); W, H = np.linalg.norm(u), np.linalg.norm(v); T = TILE.get(mat, 1.); st = step * (1.7 if LO else 1)
    def cuts(n, ks): c = {0., n} | {float(np.clip(k, 0, n)) for k in ks}; c = sorted(c); r = []; [r.extend(np.linspace(a, b, max(1, int(np.ceil((b - a) / st - .01))) + 1)[:-1]) for a, b in zip(c[:-1], c[1:]) if b - a > 1e-4]; return r + [n]
    A, B = cuts(W, [k for h in holes for k in h[:2]]), cuts(H, [k for h in holes for k in h[2:]]); V = [o + u * a / W + v * b / H for b in B for a in A]; n = len(A); F, U = [], []
    if bump: nn = np.cross(u, v); nn /= np.linalg.norm(nn); V = [p + nn * bump(a / W, b / H) for p, (b, a) in zip(V, [(b, a) for b in B for a in A])]
    for j in range(len(B) - 1):
        for i in range(n - 1):
            x, y = (A[i] + A[i + 1]) / 2, (B[j] + B[j + 1]) / 2
            if any(h[0] < x < h[1] and h[2] < y < h[3] for h in holes): continue
            F.append([j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i]); q = lambda a, b: ((a + at[0]) / T, (b + at[1]) / T) if uvs is None else (uvs[0] + (uvs[2] - uvs[0]) * a / W, uvs[1] + (uvs[3] - uvs[1]) * b / H); U.append([q(A[i], B[j]), q(A[i + 1], B[j]), q(A[i + 1], B[j + 1]), q(A[i], B[j + 1])])
    return M.add(np.array(V), F, mat, tint, uv=U, ang=60) if F else M
AX = dict(n=((1, 0, 0), (0, 0, 1)), s=((-1, 0, 0), (0, 0, -1)), w=((0, 0, -1), (1, 0, 0)), e=((0, 0, 1), (-1, 0, 0)))  # wall on that side of the room: direction along it (left to right seen from inside), normal into the room
FC = dict(n='s', s='n', w='e', e='w')  # the side a card on that wall looks to
def wp(side, plane, a, y, d=0.):  # point on a wall: a = world coordinate along it, d = distance into the room
    n = AX[side][1]; return (a, y, plane + n[2] * d) if side in 'ns' else (plane + n[0] * d, y, a)
def onwall(M, side, plane, a0, a1, y0, y1, d0, d1, mat, tint, b=.006): p, q = np.array(wp(side, plane, a0, y0, d0)), np.array(wp(side, plane, a1, y1, d1)); return M.b2(np.minimum(p, q), np.maximum(p, q), mat, tint, b)
def wall(M, side, plane, a0, a1, h, holes=(), mat='wall', tint='#d8d2c4', y0=0., half=.12, step=1.1, trim=WHT, reveal=True):
    """inner face of a wall with holes [(a, b, y0, y1)], and the reveals as deep as half the wall"""
    u, n = (np.array(q, float) for q in AX[side]); s = u[0] + u[2]; s0 = a0 if s > 0 else a1; o = np.array(wp(side, plane, s0, y0)); H = [(min((p - s0) * s, (q - s0) * s), max((p - s0) * s, (q - s0) * s), c - y0, d - y0) for p, q, c, d in holes]; sheet(M, o, u * (a1 - a0), (0, h - y0, 0), mat, tint, step, H, (s0 * s, y0))
    if reveal:
        for p, q, c, d in H:
            P = lambda a, y, z: o + u * a + np.array([0, y, 0]) - n * z; up = (0, d - c, 0); sheet(M, P(p, c, 0), -n * half, up, 'wall', trim, 9); sheet(M, P(q, c, half), n * half, up, 'wall', trim, 9); sheet(M, P(p, d, half), u * (q - p), n * half, 'wall', trim, 9); c + y0 > .05 and sheet(M, P(p, c, 0), u * (q - p), -n * half, 'wall', trim, 9)
    return M
def casing(M, side, plane, a, b, y0, y1, w=.07, d=.018, tint=WHT, sill=True, half=.12):  # flat trim round an opening; stands out less than two centimetres
    for p, q in ((a - w, a), (b, b + w)): onwall(M, side, plane, p, q, max(0, y0 - (w if sill else 0)), y1 + w, 0, d, 'coat', tint, .004)
    onwall(M, side, plane, a - w, b + w, y1, y1 + w * 1.25, 0, d + .004, 'coat', tint, .004)
    if y0 > .05: onwall(M, side, plane, a - w - .02, b + w + .02, y0 - .035, y0, -half, .045, 'wood', '#cdb892', .006)
def window(M, side, plane, a, b, y0, y1, half=.12, cols=2, tint='#e9e8e2', case=True, dirt=.0):  # sash and glass in the middle of the wall
    P = lambda p, q, c, d, e=.022, t=tint: onwall(M, side, plane, p, q, c, d, -half - .001, -half + e * 2, 'coat', t, .004); w = .05; P(a, b, y0, y0 + w); P(a, b, y1 - w, y1); P(a, a + w, y0, y1); P(b - w, b, y0, y1); [P(a + (b - a) * i / cols - .02, a + (b - a) * i / cols + .02, y0, y1, .016) for i in range(1, cols)]; P(a, b, y0 + (y1 - y0) * .62 - .018, y0 + (y1 - y0) * .62 + .018, .016)
    f = FACE[FC[side]]; c = wp(side, plane, (a + b) / 2, (y0 + y1) / 2, -half + .012); M.quad(c, b - a - .06, y1 - y0 - .06, 'glass', [0, 0, 1, 1], f); case and casing(M, side, plane, a, b, y0, y1, half=half)
def curtain(M, side, plane, a, b, y0, y1, card=None, tint='#c9b48c', n=5, d=.07, amp=.028, gather=0.):  # hangs in folds just off the wall
    u, nn = (np.array(q, float) for q in AX[side]); s = u[0] + u[2]; W = b - a; k = 1 if not LO else .5; nx, ny = max(6, int(n * 8 * k)), 5; o = np.array(wp(side, plane, a if s > 0 else b, y0, d)); V, F, U = [], [], []; r = DK_[card] if card else None; ph = rng.random() * 6
    for j in range(ny + 1):
        for i in range(nx + 1): t, h = i / nx, j / ny; V.append(o + u * W * (.5 + (t - .5) * (1 - gather * np.sin(h * np.pi) * .6)) + np.array([0, (y1 - y0) * h, 0]) + nn * amp * np.sin(t * n * 6.283 + ph + .5 * np.sin(h * 3)) * (1 - .35 * h)); 
    for j in range(ny):
        for i in range(nx): F.append([j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i]); q = lambda i, j: (r[0] + (r[2] - r[0]) * i / nx, r[1] + (r[3] - r[1]) * j / ny) if r else (i / nx * W * 1.3 / .8, j / ny * (y1 - y0) / .8); U.append([q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)])
    return M.add(np.array(V), F, 'print' if card else 'cloth', '#ffffff' if card else tint, uv=U, ang=80)
def rod(M, side, plane, a, b, y, tint='#8c7a5c'): M.cyl(wp(side, plane, a, y, .07), wp(side, plane, b, y, .07), .012, 7, 'steel', tint); [M.cyl(wp(side, plane, p, y, 0), wp(side, plane, p, y, .075), .008, 5, 'steel', tint) for p in (a + .06, b - .06)]
def room(M, x0, x1, z0, z1, h, holes, mat='wall', tint='#ddd6c6', floor='floor', ftint='#ffffff', ceil='#e6e4dc', skirt='#e4e2da', half={}, dado=None, along='x'):
    """four inner faces, floor, ceiling, skirting. holes: {side: [(a, b, y0, y1)]}"""
    pl = dict(n=z0, s=z1, w=x0, e=x1); sp = lambda s: (x0, x1) if s in 'ns' else (z0, z1)
    for s in 'nswe':
        a, b = sp(s); H = holes.get(s, []); hf = half.get(s, .12)
        if dado: wall(M, s, pl[s], a, b, dado[0], [(p, q, c, min(d, dado[0])) for p, q, c, d in H if c < dado[0]], 'wall', dado[1], half=hf, reveal=False); wall(M, s, pl[s], a, b, h, [(p, q, max(c, dado[0]), d) for p, q, c, d in H], mat, tint, dado[0], hf, reveal=False); wall(M, s, pl[s], a, b, h, H, mat, tint, 0, hf) if 0 else [reveals(M, s, pl[s], q, hf) for q in H]
        else: wall(M, s, pl[s], a, b, h, H, mat, tint, half=hf)
        c = a
        for p, q in sorted([(p, q) for p, q, y, _ in H if y < .1]) + [(b, b)]:
            if p > c + .02: onwall(M, s, pl[s], c, p, 0, .11, 0, .014, 'coat', skirt, .004); dado and onwall(M, s, pl[s], c, p, dado[0] - .02, dado[0] + .03, 0, .014, 'coat', skirt, .004) if dado and not [1 for r in H if r[2] > .1 and r[2] < dado[0] + .1] else None
            c = q
    if floor: gfloor(M, x0 - .12, x1 + .12, z0 - .12, z1 + .12, .01, floor, ftint, along)
    sheet(M, (x0, h, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), 'wall', ceil, 1.4); return M
def reveals(M, side, plane, hole, half, trim=WHT): p, q, c, d = hole; E = .0005; wall(M, side, plane, p - E, q + E, d + E, [(p, q, c, d)], 'wall', trim, c - E, half)
def gfloor(M, x0, x1, z0, z1, y=.01, mat='floor', tint='#ffffff', along='x', step=.7):  # floor in metres, planks along x or z
    if along == 'x': return sheet(M, (x0, y, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), mat, tint, step, at=(x0, -z1))
    return sheet(M, (x1, y, z1), (0, 0, z0 - z1), (x0 - x1, 0, 0), mat, tint, step, at=(-z1, x1))
def sh(M, x, z, w, d, k='shade', y=.014, yaw=0, tint='#ffffff'): return dec(M, (x, y, z), w, d, k, 'u', yaw, 0, tint)  # soft contact shadow
def P_(M, c, w, h, card, face='s', roll=0, tilt=0, off=0.): f = FACE[face]; return M.quad(c, w, h, 'print', DK_[card], (f[0] + tilt, f[1], roll), '#ffffff', off)
def flat(M, x, y, z, w, d, card, yaw=0): P2_ = -P2; R = np.array(Matrix.Rotation(yaw, 3, 'Y')); r = DK_[card]; V = [R @ np.array(v) + (x, y, z) for v in ((-w / 2, 0, d / 2), (w / 2, 0, d / 2), (w / 2, 0, -d / 2), (-w / 2, 0, -d / 2))]; return M.add(V, [[0, 1, 2, 3]], 'print', '#ffffff', uv=[[(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]])
def asp(card, h): r = DK_[card]; return h * (r[2] - r[0]) / (r[3] - r[1])
def pic(M, side, plane, a, y, h, card, frame=None, roll=0., w=None):  # picture on a wall; frame = colour, None = pinned paper
    w = w or asp(card, h); f = FC[side]
    if frame: onwall(M, side, plane, a - w / 2 - .025, a + w / 2 + .025, y - h / 2 - .025, y + h / 2 + .025, 0, .022, 'wood', frame, .006); P_(M, wp(side, plane, a, y, .0235), w, h, card, f)
    else: P_(M, wp(side, plane, a, y, .007), w, h, card, f, roll); [M.lathe([(.006, 0), (.004, .008)], 6, 'gloss', '#c23a2c', wp(side, plane, a + s * w * .46, y + h * .46, .006), {'s': (P2, 0, 0), 'n': (-P2, 0, 0), 'e': (0, 0, -P2), 'w': (0, 0, P2)}[f]) for s in (-1, 1)]
# ---- soft things
def drapebox(M, x, z, hx, hz, y, card, over=.22, thick=.06, seed=1, tint='#ffffff', rot=0, sides='nswe', mat='print', amp=.016):  # cover lying on something hx x hz at height y, hanging down at the sides
    r = np.random.default_rng(seed); n = 12 if not LO else 7; ph = r.random(6) * 6; R = DK_[card] if card else None; ov = {s: over if s in sides else .01 for s in 'nswe'}; X = np.concatenate([[-hx - .012, -hx - .008], np.linspace(-hx + .02, hx - .02, n), [hx + .008, hx + .012]]); Z = np.concatenate([[-hz - .012, -hz - .008], np.linspace(-hz + .02, hz - .02, n), [hz + .008, hz + .012]]); V, U = [], []; m = len(X)
    for j, zz in enumerate(Z):
        for i, xx in enumerate(X):
            w = amp * (np.sin(xx * 9 + ph[0] + zz * 3) + np.sin(zz * 7 + ph[1] - xx * 4) + .6 * np.sin(xx * 17 + zz * 13 + ph[2])); q = thick + w; dx = dz = 0
            if i in (0, m - 1): q = -(ov['w'] if i == 0 else ov['e']); dx = .012 * np.sin(zz * 15 + ph[3]) 
            elif i in (1, m - 2): q = thick * .55
            if j in (0, m - 1): q = min(q, -(ov['n'] if j == 0 else ov['s'])) ; dz = .012 * np.sin(xx * 15 + ph[4])
            elif j in (1, m - 2): q = min(q, thick * .55)
            V.append((x + xx + dx, y + q, z + zz + dz)); U.append((i / (m - 1), j / (m - 1)) if R is None else (R[0] + (R[2] - R[0]) * (i / (m - 1) if not rot else j / (m - 1)), R[1] + (R[3] - R[1]) * (j / (m - 1) if not rot else i / (m - 1))))
    F = [[(j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1, j * m + i] for j in range(m - 1) for i in range(m - 1)]; return M.add(np.array(V), F, mat, tint, uv=[[U[v] for v in f] for f in F], ang=75)
def pillow(M, c, w, d, t=.11, tint='#ece6d8', rot=(0, 0, 0), mat='cloth'):
    n = 8 if not LO else 5; V, F = [], []
    for s in (1, -1):
        for j in range(n + 1):
            for i in range(n + 1): u, v = i / n * 2 - 1, j / n * 2 - 1; e = ((1 - u ** 4) * (1 - v ** 4)) ** .5; V.append((u * w / 2 * (1 - .06 * v * v), s * t / 2 * e, v * d / 2 * (1 - .06 * u * u)))
    q = (n + 1) ** 2
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F += [[a + n + 1, a + n + 2, a + 1, a], [q + a, q + a + 1, q + a + n + 2, q + a + n + 1]]
    return M.add(np.array(V), F, mat, tint, c, rot, 80)
def fold(M, x, y, z, w, d, n, tints, yaw=0): [M.box((x, y + .025 + i * .05, z), (w * rng.uniform(.93, 1), .048, d * rng.uniform(.93, 1)), 'cloth', tints[i % len(tints)], .02, rot=(0, yaw + rng.normal(0, .04), 0)) for i in range(n)]  # folded blankets
# ---- furniture, made to the size of its collision box
def sofa(M, b, tint, face='n', legs='#4a3626'):  # back stands on the side opposite `face`
    S = Mesh('s'); W, D = (b['hx'], b['hz']) if face in 'ns' else (b['hz'], b['hx']); H = b['hy'] * 2; S.b2((-W, .12, -D), (W, .42, D), 'cloth', tint, .05); S.b2((-W, .3, -D), (W, H, -D + .24), 'cloth', tint, .08); [S.b2((s * W, .12, -D), (s * (W - .19), .62, D), 'cloth', tint, .07) for s in (-1, 1)]; n = 2; w = (W - .2) * 2 / n
    for i in range(n): x = -W + .2 + w * (i + .5); S.b2((x - w / 2 + .008, .40, -D + .22), (x + w / 2 - .008, .54, D - .01), 'cloth', tint, .05); S.box((x, .68, -D + .29), (w - .03, .34, .14), 'cloth', tint, .06, rot=(-.14, 0, 0))
    [S.cyl((x, 0, z), (x, .13, z), .022, 8, 'wood', legs) for x in (-W + .1, W - .1) for z in (-D + .1, D - .1)]; M.merge(S, (b['x'], 0, b['z']), {'s': 0, 'n': np.pi, 'e': P2, 'w': -P2}[face]); sh(M, b['x'], b['z'], b['hx'] * 2.5, b['hz'] * 2.7)
def bed(M, b, card, head='n', wood='#8a6242', rot=0, sheetc='#e9e4d6', seed=1, over=.24, metal=False, low=False):  # head n or s
    x, z, hx, hz, H = b['x'], b['z'], b['hx'], b['hz'], b['hy'] * 2; s = -1 if head == 'n' else 1; m, t = ('steel', '#c3c8c8') if metal else ('wood', wood); [M.b2((x - hx, 0, z + q * hz - .03 * q - .03), (x + hx, .20 if 0 else (H + .22 if q == s else H - .12), z + q * hz - .03 * q + .03), m, t, .012) if not metal else [M.tube([(x - hx + .02, 0, z + q * (hz - .02)), (x - hx + .02, H + (.22 if q == s else 0), z + q * (hz - .02)), (x + hx - .02, H + (.22 if q == s else 0), z + q * (hz - .02)), (x + hx - .02, 0, z + q * (hz - .02))], .018, 8, m, t), [M.cyl((x + a, .3, z + q * (hz - .02)), (x + a, H + (.22 if q == s else 0), z + q * (hz - .02)), .008, 6, m, t) for a in np.linspace(-hx * .6, hx * .6, 4)]] for q in (-1, 1)]
    M.b2((x - hx + .02, .22, z - hz + .04), (x + hx - .02, .34, z + hz - .04), m, t, .01); M.b2((x - hx + .02, .34, z - hz + .05), (x + hx - .02, H - .08, z + hz - .05), 'cloth', sheetc, .05); drapebox(M, x, z - s * .18, hx - .01, hz - .26, H - .10, card, over, .07, seed, rot=rot, sides='we' + ('s' if s < 0 else 'n')); pillow(M, (x, H - .01, z + s * (hz - .27)), hx * 1.5, .40, .14, '#f0ece0', (.12 * -s, .08, 0)); sh(M, x, z, hx * 2.7, hz * 2.4)
def table(M, b, tint='#a87c50', legs=None, cloth_=None, apron=True, metal=False):
    x, z, hx, hz, H, y = b['x'], b['z'], b['hx'], b['hz'], b['hy'] * 2, b.get('yaw', 0); T_ = Mesh('t'); T_.b2((-hx, H - .035, -hz), (hx, H, hz), 'wood', tint, .008); [T_.b2((s * (hx - .04) - .03, 0, q * (hz - .04) - .03), (s * (hx - .04) + .03, H - .03, q * (hz - .04) + .03), 'steel' if metal else 'wood', legs or tint, .006) for s in (-1, 1) for q in (-1, 1)]
    if apron: [T_.b2((-hx + .06, H - .13, q * (hz - .05) - .012), (hx - .06, H - .03, q * (hz - .05) + .012), 'wood', legs or tint, .004) for q in (-1, 1)]; [T_.b2((s * (hx - .05) - .012, H - .13, -hz + .06), (s * (hx - .05) + .012, H - .03, hz - .06), 'wood', legs or tint, .004) for s in (-1, 1)]
    M.merge(T_, (x, 0, z), y); cloth_ and drapebox(M, x, z, hx, hz, H - .005, cloth_, .2, .012, 3, amp=.002); sh(M, x, z, hx * 2.6, hz * 2.8, yaw=y)
def wchair(M, x, z, yaw, tint='#a87c50', seat='#b0664a', fall=False):  # kitchen chair
    C = Mesh('c'); [C.strut((s * .18, 0, .18), (s * .17, .44, .16), .032, mat='wood', tint=tint) for s in (-1, 1)]; [C.strut((s * .19, 0, -.20), (s * .17, .88, -.21), .034, mat='wood', tint=tint) for s in (-1, 1)]; C.box((0, .45, -.01), (.40, .035, .40), 'wood', tint, .012); C.box((0, .475, -.01), (.36, .03, .36), 'cloth', seat, .014); [C.box((0, y, -.21), (.35, .06, .02), 'wood', tint, .006) for y in (.62, .74, .85)]; M.merge(C, (x, 0, z), yaw); sh(M, x, z, .62, .62, yaw=yaw)
def cups(M, x, y, z, n=1, tints=('#e6e0d0', '#7fa0a6', '#c46a48')):
    for i in range(n): p = (x + i * .11 + rng.normal(0, .008), y, z + rng.normal(0, .03)); M.lathe([(.030, 0), (.038, .02), (.040, .09), (.036, .09), (.034, .02)], 12, 'gloss', tints[i % len(tints)], p); LO or M.tube([(p[0] + .038, y + .07, p[2]), (p[0] + .066, y + .062, p[2]), (p[0] + .066, y + .03, p[2]), (p[0] + .038, y + .022, p[2])], .006, 5, 'gloss', tints[i % len(tints)])
def books(M, x, y, z, n, yaw=0, w=.2, d=.26): 
    for i in range(n): t = rng.uniform(.018, .042); c = ['#7a3830', '#3f5e70', '#cdbb92', '#536a50', '#b98a3c', '#6a4c66'][int(rng.integers(6))]; a = yaw + rng.normal(0, .12); M.box((x, y + t / 2, z), (w, t - .004, d), 'gloss', '#e6decb', 0, rot=(0, a, 0)); M.box((x, y + t - .002, z), (w + .012, .004, d + .012), 'cloth', c, 0, rot=(0, a, 0)); R = Rm((0, a, 0)); M.box(np.array((x, y + t / 2, z)) + R @ np.array([-w / 2 - .003, 0, 0]), (.006, t, d + .012), 'cloth', c, 0, rot=(0, a, 0)); y += t
    return y
def kettle(M, x, y, z, tint='#b8c0c0', yaw=0): K_ = Mesh('k'); K_.lathe([(.085, 0), (.10, .03), (.092, .10), (.05, .15), (.02, .158), (.018, .175), (.001, .18)], 18, 'steel', tint); K_.tube([(.08, .07, 0), (.13, .10, 0), (.15, .14, 0)], .013, 7, 'steel', tint); K_.tube([(-.07, .12, 0), (-.05, .22, 0), (.05, .22, 0), (.07, .12, 0)], .008, 6, 'dark', INK); M.merge(K_, (x, y, z), yaw)
def pot(M, x, y, z, r=.13, h=.14, tint='#8f999a', lid=True): M.lathe([(r * .92, 0), (r, .015), (r, h), (r - .008, h), (r - .01, .02)], 18, 'steel', tint, (x, y, z), capt=False); lid and M.lathe([(r + .006, 0), (r * .5, .025), (.02, .032), (.018, .05), (.001, .052)], 18, 'steel', tint, (x, y + h, z)); [M.box((x + s * (r + .02), y + h * .75, z), (.045, .012, .06), 'dark', INK, .004) for s in (-1, 1)]
def jar(M, x, y, z, tint, r=.04, h=.13): M.lathe([(r, 0), (r, h * .8), (r * .7, h * .88)], 12, 'gloss', tint, (x, y, z)); M.cyl((x, y + h * .87, z), (x, y + h, z), r * .8, 12, 'steel', '#c9b27a')
def lantern(M, x, y, z, tint='#a33a2a', s=1., hook=False, ring=True):  # storm lantern: the glass burns
    Q = Mesh('l'); Q.lathe([(.075, 0), (.08, .02), (.075, .055), (.04, .07)], 14, 'coat', tint); Q.lathe([(.035, .07), (.054, .115), (.05, .17), (.034, .205)], 12, 'lamp', '#ffffff', uv=None, capb=False, capt=False) if 0 else None; r = K.ATLAS['signs']['c_flame']; m = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    n = 10 if not LO else 6; pr = [(.034, .07), (.052, .115), (.05, .165), (.034, .205)]; V = [(q * np.cos(a), y_, q * np.sin(a)) for q, y_ in pr for a in np.arange(n) * 6.2832 / n]; F = [[i * n + (j + 1) % n, i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n] for i in range(3) for j in range(n)]; Q.add(np.array(V), F, 'lamp', '#ffffff', uv=[[m] * 4] * len(F), ao=1.)
    Q.lathe([(.05, .205), (.055, .22), (.03, .25), (.028, .28), (.001, .285)], 12, 'coat', tint); [Q.tube([(s_ * .07, .04, 0), (s_ * .085, .12, 0), (s_ * .07, .22, 0), (s_ * .03, .255, 0)], .007, 5, 'coat', tint) for s_ in (-1, 1)]; ring and Q.tube([(-.07, .21, 0), (-.075, .31, 0), (0, .37, 0), (.075, .31, 0), (.07, .21, 0)], .004, 4, 'steel', '#8a9090')
    for m_ in Q.parts: Q.parts[m_] = [(p * s, n_, u_, c, q * s, o) for p, n_, u_, c, q, o in Q.parts[m_]]
    M.merge(Q, (x, y, z), rng.random() * 3)
def candle(M, x, y, z, h=.10): M.lathe([(.018, 0), (.017, h), (.004, h - .004)], 9, 'gloss', '#efe6cf', (x, y, z)); M.sw((x, y + h + .014, z), (.009, .024, .009), 'flame')
def lampshade(M, l, tint='#c4622e', kind='work', top=3., cable=True):  # head for the lighting module's 'work' anchor, hung from the ceiling
    D = np.array(l['t'], float) - l['p']; D /= np.linalg.norm(D); p = np.array(l['p'], float); T_ = Mesh('h'); T_.lathe([(.05, 0), (.10, .03), (.215, .21), (.225, .24), (.212, .24), (.20, .215)], 20, 'dark', '#%02x%02x%02x' % tuple(int(int(tint[i:i + 2], 16) * .42) for i in (1, 3, 5)), (0, 0, -.22), (P2, 0, 0), capt=False); T_.cyl((0, 0, -.30), (0, 0, -.21), .045, 12, 'dark', INK)
    z = D; x = np.cross((0, 1, 0), z); x = np.array([1., 0, 0]) if np.linalg.norm(x) < .05 else x / np.linalg.norm(x); y = np.cross(z, x); R = np.stack([x, y, z], 1)
    for m, q in T_.parts.items(): M.parts.setdefault(m, []).extend((P @ R.T + p, N @ R.T, U, C, R @ c + p, a) for P, N, U, C, c, a in q)
    if cable: b = p - D * .2; M.tube([b + (0, .05, 0), b + (0, .2, 0), (b[0], top, b[2])], .009, 5, 'dark', INK); M.lathe([(.05, 0), (.03, .03)], 12, 'coat', '#d8d6cc', (b[0], top - .03, b[2]), (np.pi, 0, 0)) if 0 else M.cyl((b[0], top - .03, b[2]), (b[0], top, b[2]), .045, 12, 'coat', '#d8d6cc')
def lv(M, p, s, card, yaw=0, tilt=0, tint='#ffffff', ao=1., w=1., roll=0.):  # one leaf card standing on p. cards: 0 lettuce 1 tomato 2 beans 3 house plant 4 cherry 5 magnolia 6 green 7 reeds
    c, r = card % 4, card // 4; R = Rm((tilt, yaw, roll)); return M.quad(np.array(p, float) + R @ np.array([0, s / 2, 0]), s * w, s, 'leaf', [c * .25 + .002, .5 - r * .5 + .003, c * .25 + .248, .997 - r * .5], (tilt, yaw, roll), tint, ao=ao)
def plant(M, x, y, z, s=.5, n=3, card=3, potc='#b8674a', r=.09, h=.15, tint='#ffffff'): M.lathe([(r * .72, 0), (r, h), (r * 1.08, h), (r * 1.08, h + .02), (r * .9, h + .02), (r * .85, h - .02)], 14, 'coat', potc, (x, y, z)); a0 = rng.random() * 3; [lv(M, (x, y + h - .02, z), s * rng.uniform(.85, 1.1), card, a0 + i * np.pi / n, 0, tint) for i in range(n)]
def bottle(M, x, y, z, tint='#4d7a74', h=.26, r=.035): M.lathe([(r, 0), (r, h * .62), (r * .36, h * .78), (r * .34, h), (.001, h)], 12, 'gloss', tint, (x, y, z))
def boots(M, x, z, yaw=0, s=1., tint='#d8a52a', y=.01, h=.24):
    for e in (-1, 1): Q = Mesh('b'); loft(Q, [((0, h, -.03), .045, .05), ((0, h * .5, -.03), .042, .046), ((0, .07, -.02), .044, .06), ((0, .045, .05), .046, .045), ((0, .035, .12), .036, .03)], 'gloss', tint, 9); [Q.parts.__setitem__(m, [(p * s, n, u, c, q * s, o) for p, n, u, c, q, o in t]) for m, t in list(Q.parts.items())]; R = Rm((0, yaw, 0)); M.merge(Q, np.array((x, y, z)) + R @ np.array([e * .055 * s, 0, rng.normal(0, .02)]), yaw + rng.normal(0, .1))
def coat(M, side, plane, a, y, tint, l=.85, w=.20, hood=False):  # rain cape on a peg
    c = np.array(wp(side, plane, a, y, .09)); M.cyl(wp(side, plane, a, y + .03, 0), wp(side, plane, a, y + .045, .1), .009, 6, 'steel', '#b8a06a'); loft(M, [(c, .03, .03), (c - (0, .05, 0), .09, .05), (c - (0, .16, 0), w * .78, .066), (c - (0, l * .55, 0), w * .86, .062), (c - (0, l, 0), w, .07)], 'cloth', tint, 14, fold=lambda t, q: .16 * t * np.sin(q * 6 + a * 7), caps=False)
def splank(M, side, plane, a0, a1, y, d=.18, tint='#9c754c'): onwall(M, side, plane, a0, a1, y - .025, y, 0, d, 'wood', tint, .005); [onwall(M, side, plane, a - .012, a + .012, y - .14, y - .02, 0, .02, 'steel', '#7c8486', 0) for a in (a0 + .1, a1 - .1)]
def bag(M, c, yaw=0, tint='#b7a983', w=.52, d=.30, h=.15): return loft(M, [(np.array(c) + Rm((0, yaw, 0)) @ np.array([t * w / 2, 0, 0]), *q) for t, q in ((-1, (h * .22, d * .40, 3)), (-.86, (h * .44, d * .47, 3)), (-.3, (h * .52, d * .5, 3)), (.3, (h * .52, d * .5, 3)), (.86, (h * .44, d * .47, 3)), (1, (h * .22, d * .40, 3)))], 'cloth', tint, 10) if 0 else M.box(c, (w, h, d), 'cloth', tint, min(h, d) * .42 if not LO else .055, rot=(rng.normal(0, .03), yaw, rng.normal(0, .03)), seg=2 if not LO else 1)
def bags(M, b, tints=('#a89c7c', '#b3a686', '#968b6e', '#a29a84')):  # sandbag wall filling its box
    H, long, x = b['hy'] * 2, max(b['hx'], b['hz']), b['hx'] > b['hz']; th = min(b['hx'], b['hz']); S = Mesh('w'); ro = 7; h = H / ro; S.b2((-long + .12, 0, -th + .16), (long - .12, H - .1, th - .16), 'cloth', '#6c6450', .04)
    for r in range(ro):
        n = max(2, round(long * 2 / .52)); w = long * 2 / n
        for q in ((-1, 1) if r < ro - 1 else (0,)):
            for i in range(n + (r % 2)): u = -long + w * (i + (0 if r % 2 else .5)); u0, u1 = max(-long, u - w / 2), min(long, u + w / 2); u1 - u0 > .1 and bag(S, ((u0 + u1) / 2, h * (r + .5), q * (th - .15)), 0, tints[int(rng.integers(4))], u1 - u0 + .01, .32 if r < ro - 1 else th * 1.7, h * 1.16)
    M.merge(S, (b['x'], 0, b['z']), b['yaw'] + (0 if x else P2)); sh(M, b['x'], b['z'], b['hx'] * 2.5, b['hz'] * 2.5)
def chain(M, a, b, sag, cols=('#d2564a', '#e8b84a', '#5a93a6', '#7ca566', '#efe6d2', '#c67a9c'), p=.155, r=.085):  # paper chain
    a, b = np.array(a, float), np.array(b, float); n = int(np.linalg.norm(b - a) * 1.02 / p); d = (b - a) / np.linalg.norm(b - a); u = np.array([0, 1., 0]); w = np.cross(d, u); m = 10 if not LO else 6
    for i in range(n):
        t = (i + .5) / n; c = a + (b - a) * t - u * 4 * sag * t * (1 - t); e1, e2 = d, (u if i % 2 else w); e3 = np.cross(e1, e2); q = [c + e1 * r * np.cos(k) * 1.05 + e2 * r * .8 * np.sin(k) for k in np.arange(m) * 6.2832 / m]; V = [p_ + e3 * s * .017 for s in (-1, 1) for p_ in q]; F = [[k, (k + 1) % m, m + (k + 1) % m, m + k] for k in range(m)]; M.add(np.array(V), F, 'cloth', cols[int(rng.integers(len(cols)))], ang=80, ao=.92)
def sheets_line(M, a, b, y0, items, sag=.12):  # washing line: items = [(position 0..1, width, drop, card or tint)]
    a, b = np.array(a, float), np.array(b, float); M.hang(a, b, sag, .004, 10, mat='cloth', tint='#d8d2c0'); u = (b - a) / np.linalg.norm(b - a); nn = np.cross(u, (0, 1, 0))
    for t, w, h, c in items:
        card = c if c in DK_ else None; k = 7 if not LO else 4; V, F, U = [], [], []; r = DK_[card] if card else (0, 0, w / .8, h / .8); ph = rng.random() * 6
        for j in range(4):
            for i in range(k + 1): s = t + (i / k - .5) * w / np.linalg.norm(b - a); p = a + (b - a) * s; p[1] -= 4 * sag * s * (1 - s); V.append(p - (0, h * (1 - j / 3), 0) + nn * (1 - j / 3) * .06 * np.sin(i / k * 7 + ph)); U.append((r[0] + (r[2] - r[0]) * i / k, r[1] + (r[3] - r[1]) * j / 3))
        F = [[j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i] for j in range(3) for i in range(k)]; M.add(np.array(V), F, 'print' if card else 'cloth', '#ffffff' if card else c, uv=[[U[v] for v in f] for f in F], ang=80)
def L_(id): return next(l for l in LAY['lights'] if l['id'] == id)
