# Inside modelling helpers on top of in_kit: rubble, lofted bodies, wall panels, signs, placement list.
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import in_kit as K
from in_kit import *
P2 = np.pi / 2; WHT, PAL, GRY, DK, INK, TEAL, SAND, BRASS, RED, YEL, STN = '#e4e6e3', '#c9cdca', '#8d9496', '#2a2e31', '#14171a', '#0f6b67', '#cbbfa8', '#b58a4a', '#a62a1c', '#dba52a', '#d8d4ca'
LAYOUT = json.load(open(next(a for a in sys.argv if a.endswith('.json')))) if any(a.endswith('.json') for a in sys.argv) else None
def boxes(*kinds, z=None): return [b for b in LAYOUT['boxes'] if (b['kind'] in kinds or not kinds) and (z is None or z[0] <= b['z'] <= z[1])]
FACE = dict(s=(0, 0, 0), n=(0, np.pi, 0), e=(0, P2, 0), w=(0, -P2, 0), u=(-P2, 0, 0), d=(P2, 0, 0))  # side a card looks to: s = +z
def dec(M, c, w, h, card, face='s', roll=0, off=.006, tint='#ffffff'):
    if face == 'u':
        R = np.array(Matrix.Rotation(roll, 3, 'Y')) @ Rm((-P2, 0, 0)); r = K.ATLAS['decals'][card]; V = [R @ np.array(v) + np.array(c) + (0, off, 0) for v in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]; return M.add(V, [[0, 1, 2, 3]], 'decal', tint, uv=[[(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]], ao=1.)
    f = FACE[face]; return M.quad(c, w, h, 'decal', card, (f[0], f[1], roll), tint, off)
def name(M, c, h, card, face='s', tint='#ffffff', off=.012): r = K.ATLAS['decals'][card]; return dec(M, c, h * (r[2] - r[0]) / (r[3] - r[1]), h, card, face, 0, off, tint)  # cut letters, height given
def neon(M, c, h, card, face='s', tint='#ffd9a0', off=.02):  # the same letters, lit
    r = K.ATLAS['decals'][card]; f = FACE[face]; return M.quad(c, h * (r[2] - r[0]) / (r[3] - r[1]), h, 'neon', list(r), f, tint, off)
def scr(M, c, w, h, card, face='s', bez='#101316', d=.05, mat='sign', tilt=0, b=.02):  # framed screen or lightbox; c = centre of its back
    f = FACE[face]; R = Rm((tilt, f[1], 0)); c = np.array(c, float); M.box(c + R @ np.array([0, 0, d / 2]), (w + b * 2, h + b * 2, d), 'dark', bez, .008, rot=(tilt, f[1], 0)); M.quad(c + R @ np.array([0, 0, d + .004]), w, h, mat, card, (tilt, f[1], 0)); return M
def loft(M, secs, mat, tint, seg=12, ang=60, caps=True, fold=None, **k):  # secs: (centre, rx, rz[, squareness]) rings across the path; first ring's x axis is kept level
    P = np.array([s[0] for s in secs], float); n = len(P); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; seg = seg if not LO else max(6, int(seg * .6)); V, F, U = [], [], []; T = TILE.get(mat, 1.); acc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / T; x0 = np.array([1., 0, 0])
    for i in range(n):
        x = x0 - t[i] * (x0 @ t[i]); x /= np.linalg.norm(x) + 1e-9; y = np.cross(t[i], x); e = 2 / (secs[i][3] if len(secs[i]) > 3 else 2)
        for j in range(seg): a = j * 2 * np.pi / seg; q = 1 + (fold(i / (n - 1), a) if fold else 0); c, s = np.cos(a), np.sin(a); V.append(P[i] + x * secs[i][1] * q * np.sign(c) * abs(c) ** e + y * secs[i][2] * q * np.sign(s) * abs(s) ** e)
    for i in range(n - 1):
        for j in range(seg): q = (j + 1) % seg; F.append([i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j]); r = max(secs[i][1], secs[i][2]) * 2 * np.pi / seg / T; U.append([(j * r, acc[i]), ((j + 1) * r, acc[i]), ((j + 1) * r, acc[i + 1]), (j * r, acc[i + 1])])
    if caps: F += [list(range(seg))[::-1], list(range((n - 1) * seg, n * seg))]; U += [[(V[v][0] / T, V[v][2] / T) for v in f] for f in F[-2:]]
    return M.add(V, F, mat, tint, ang=ang, uv=U, **k)
def hull(P):
    bm = bmesh.new(); [bm.verts.new(p) for p in P]; r = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.dissolve_limit(bm, angle_limit=.12, verts=bm.verts[:], edges=bm.edges[:]); bm.verts.index_update(); V = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return V, F
def chunk(M, c, d, tint='#b9b4a8', rot=None, n=None, mat='concrete', r=None):  # broken block: hull of points near a box surface
    r = r or rng; n = n or (9 if LO else 18); q = r.uniform(-1, 1, (n, 3)); q /= np.maximum(np.abs(q).max(1, keepdims=True), 1e-6); q *= r.uniform(.72, 1, (n, 1)); V, F = hull(q * np.array(d) / 2); return M.add(V, F, mat, tint, c, rot if rot is not None else tuple(r.uniform(-3, 3, 3)), 25)
def rebar(M, c, d, l=.8, r=.011):  # bent bar sticking out of a break
    c, d = np.array(c, float), np.array(d, float); d /= np.linalg.norm(d); P = [c - d * .1]; 
    for i in range(5): d = d + rng.normal(0, .22, 3); d /= np.linalg.norm(d); P.append(P[-1] + d * l / 5)
    return M.tube(P, r, 5, 'steel', '#7a5a44')
def plate(M, c, sx, sz, t, rot, top='#d8d4ca', topmat='stone', bars=6, jag=.12, under='#aaa598', n=5):  # broken floor plate: ragged outline, finish on top, concrete edge, bars
    o = []; R = Rm(rot); c = np.array(c, float); ed = [(-1, -1, 1, 0), (1, -1, 0, 1), (1, 1, -1, 0), (-1, 1, 0, -1)]
    for x, z, dx, dz in ed:
        for i in range(n): q = i / n * 2; j = rng.uniform(-1, .3) * jag * (0 if i == 0 and rng.random() < .5 else 1); X, Z = (x + dx * q) * sx / 2, (z + dz * q) * sz / 2; o.append((X + (dz != 0) * np.sign(x) * j, Z + (dx != 0) * np.sign(z) * j))
    o = np.array(o); m = len(o); V = np.concatenate([[(x, t / 2, z) for x, z in o], [(x * rng.uniform(.96, 1.0), -t / 2, z * rng.uniform(.96, 1.0)) for x, z in o]])
    M.add(V[:m], [list(range(m))[::-1]], topmat, top, c, rot); M.add(V, [list(range(m, 2 * m))] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)], 'concrete', under, c, rot, 25)
    for _ in range(bars if not LO else bars // 2): i = int(rng.integers(m)); p = (V[i] + V[(i + 1) % m] + V[m + i]) / 3; d = np.array([p[0] / sx, 0, p[2] / sz]); rebar(M, c + R @ p, R @ d, rng.uniform(.3, .9))
    return M
def pile(M, b, seed=1, tints=('#b9b4a8', '#cfcabd', '#a39e92'), core=3, small=26, slabs=2):  # fills a layout rubble box, stays inside it
    global rng; keep = K.rng; K.rng = rng_ = np.random.default_rng(seed); globals()['rng'] = rng_; L = Mesh('p'); hx, hy, hz = b['hx'], b['hy'], b['hz']; H = hy * 2
    for i in range(core): t = (i + .5) / core * 2 - 1; chunk(L, (t * hx * (1 - 1 / core), H * .42, rng.uniform(-.1, .1) * hz), (2 * hx / core * 1.25, H * .92 * rng.uniform(.8, 1.05), hz * 2.05), tints[i % 3], (0, rng.uniform(-.12, .12), rng.uniform(-.12, .12)), 40 if not LO else 16)
    for i in range(slabs): plate(L, (rng.uniform(-.5, .5) * hx, H * rng.uniform(.62, .9), 0), hx * 1.3, hz * 1.7, .16, (rng.uniform(-.35, .35), rng.uniform(-.4, .4), rng.uniform(-.3, .3)), bars=4, n=3)
    for i in range(small if not LO else small // 2): s = rng.uniform(.08, .36); e = rng.choice(4); x, z = [(rng.uniform(-1, 1), 1), (rng.uniform(-1, 1), -1), (1, rng.uniform(-1, 1)), (-1, rng.uniform(-1, 1))][e]; chunk(L, (x * hx * .98, s * .3, z * hz * .98), (s * 1.3, s * .8, s), tints[i % 3], n=9)
    M.merge(L, (b['x'], b['y'] - b['hy'], b['z']), b['yaw']); K.rng = keep; globals()['rng'] = keep; return M
def litter(M, x0, x1, z0, z1, n, seed=1, s=(.03, .16), tint='#b9b4a8', free=()):  # loose bits, never tall enough to be in the way
    r = np.random.default_rng(seed); done = 0
    while done < (n if not LO else n // 3):
        x, z, q = r.uniform(x0, x1), r.uniform(z0, z1), s[0] + (s[1] - s[0]) * r.random() ** 2.5; done += 1
        if any(abs(x - a) < c and abs(z - b) < d for a, b, c, d in free): continue
        chunk(M, (x, q * .28, z), (q * 1.4, q * .7, q), tint, (0, r.uniform(0, 6), 0), 8, r=r)
    return M
def panels(M, face, plane, a0, a1, y0, y1, w=1.2, mat='coat', tint=WHT, th=.04, gap=.006, b=.008, rows=1, miss=(), jit=.0):  # cladding on a wall. face = side it looks to, plane = coordinate of the wall face
    n = max(1, round((a1 - a0) / w)); s = 1 if face in 'se' else -1; seen = 0
    for i in range(n):
        for j in range(rows):
            if (i, j) in miss: continue
            p, q = a0 + (a1 - a0) * i / n + gap / 2, a0 + (a1 - a0) * (i + 1) / n - gap / 2; u, v = y0 + (y1 - y0) * j / rows + gap / 2, y0 + (y1 - y0) * (j + 1) / rows - gap / 2; t = th + rng.uniform(-jit, jit)
            lo, hi = ((p, u, plane), (q, v, plane + s * t)) if face in 'sn' else ((plane, u, p), (plane + s * t, v, q)); M.b2(np.minimum(lo, hi), np.maximum(lo, hi), mat, tint, b)
    return M
def leafs(M, c, r, n, cards=(0, 0, 2), size=.6, seed=1, tint='#ffffff', flat=0):  # crown of leaf cards
    q = np.random.default_rng(seed); n = n if not LO else max(3, n * 2 // 3)
    for i in range(n):
        k = cards[i % len(cards)]; a = q.random() * 6.283; e = q.uniform(-.5, 1.2); d = np.array([np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e)]); p = np.array(c) + d * np.array(r) * q.uniform(.55, 1); s = size * q.uniform(.8, 1.25); u0, v0 = (k % 2) * .5, .5 - (k // 2) * .5
        M.quad(p, s, s, 'leaf', [u0 + .004, v0 + .004, u0 + .496, v0 + .496], (q.uniform(-.7, .3) - flat, P2 - a + q.normal(0, .5), q.uniform(-.6, .6)), tint, ao=float(np.clip(.55 + .5 * d[1], .35, 1)))
    return M
def bakez(M, occ=(), rays=20, dist=1.4, ground=0., floor=.3):  # bake with solid boxes that belong to other meshes
    for b in occ: M.box((b['x'], b['y'], b['z']), (b['hx'] * 2 - .1, b['hy'] * 2 - .1, b['hz'] * 2 - .1), 'occ', b=0, rot=(0, b.get('yaw', 0), 0))
    M.bake(rays, dist, ground, floor); M.parts.pop('occ', None); M.ao.pop('occ', None); return M
class Place(dict):  # prop placements read by inside.js: zone -> [name, x, y, z, yaw, sx, sy, sz]
    def __call__(s, zone, name, x, y, z, yaw=0, sx=1, sy=1, sz=1): s.setdefault(zone, []).append([name] + [round(float(v), 3) for v in (x, y, z, yaw, sx, sy, sz)])
def places(n, P): LO or open(os.path.join(MODELS, f'in_{n}.json'), 'w').write(json.dumps(P, separators=(',', ':')))
def out(n, S): write_glb(os.path.join(MODELS, f'in_{n}.glb.bin'), S)
def fillet(P, r, n=5):  # round the corners of a polyline
    P = [np.array(p, float) for p in P]; o = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]): u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); q = min(r, lu * .45, lv * .45); s, e = b + u / lu * q, b + v / lv * q; o += [(1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, n)]
    return o + [P[-1]]
