# Modelling helpers for Line 4 and the power station, on top of si_lib: vaults, iron rings, rubble, valves, gauges, lamps.
# Every ml_*.py is run as:  node tools/dev/line/dump3.mjs /tmp/l3.json; /opt/bl/v/bin/python tools/blender/ml_x.py /tmp/l3.json   and again with LO=1 for phones
import si_lib as SI, in_lib as IL
from si_lib import *
A_ = json.load(open(os.path.join(TEX, 'ml_atlas.json'))); K.ATLAS.clear(); K.ATLAS.update(signs={}, decals=A_); SI.DK_ = DK_ = A_
TILE.update(bolt=1.6, enam=1.6, brick=2.4, iron=1.6, bed=2.4, cfloor=2.4, wfloor=2.4, moq=.8, cheq=.8, concrete=2.4, flood=1., water=1.); BR, CRM, GRNP, PLUM = '#b58a4a', '#a99f82', '#3b7260', '#4a2230'
HI = not LO; T2 = 2 * np.pi
def out(n, S): write_glb(os.path.join(MODELS, f'ml_{n}.glb.bin'), S)
def glow(M, c, d, col, mat='glowA', rot=(0, 0, 0)): V, F = K._box(*[round(float(x), 5) for x in d], 0, 1); return M.add(V, F, mat, col, c, rot, ao=1.)
def arch(W, t, off=0., y0=3.1, h=1.9):  # point and inward normal of the vault. t 0..1 from the west springing over the crown to the east. |x/W|^3 + ((y-3.1)/1.9)^2 = 1
    a = np.pi * np.clip(t, 0, 1); c, s = np.cos(a), np.sin(a); x = -W * np.sign(c) * abs(c) ** (2 / 3); y = y0 + h * s; n = np.array([-3 * np.sign(x) * (abs(x) / W) ** 2 / W, -2 * (y - y0) / h ** 2]); l = np.linalg.norm(n); n = n / l if l > 1e-6 else np.array([0, -1.]); return np.array([x, y]) - n * off, n
def section(W, n=14, off=0., wall=(0, 1.05, 2.1), h=1.9):  # west floor, up, over, down
    P = [(np.array([-W - off, y]), np.array([1., 0])) for y in wall] + [arch(W, i / n, off, h=h) for i in range(n + 1)] + [(np.array([W + off, y]), np.array([-1., 0])) for y in wall[::-1]]; return P
def shell(M, W, z0, z1, mat, tint, n=14, step=.9, off=0., holes=None, bump=.0, h=1.9, only=None, wall=(0, 1.05, 2.1), cutz=(), seed=0):
    """inside of a vaulted tunnel. holes(x, y, z) -> True leaves a cell out"""
    P = section(W, n if HI else max(8, n * 2 // 3), off, wall, h); st = step * (1.6 if LO else 1); zs = sorted({z0, z1, *[c for c in cutz if z0 < c < z1]}); Z = []; [Z.extend(np.linspace(a, b, max(1, int(np.ceil((b - a) / st))) + 1)[:-1]) for a, b in zip(zs[:-1], zs[1:])]; Z = np.array(Z + [z1]); acc = np.concatenate([[0], np.cumsum([np.linalg.norm(b[0] - a[0]) for a, b in zip(P[:-1], P[1:])])]); T = TILE.get(mat, 1.); r = np.random.default_rng(seed + 7); m = len(P); V = []
    for z in Z:
        for p, nn in P: q = bump * (np.sin(z * 1.3 + p[0]) * np.sin(p[1] * 1.7 + z * .6) + r.normal(0, .35)) * (1 if .1 < p[1] else 0); V.append((p[0] + nn[0] * q, p[1] + nn[1] * q, z))
    F, U = [], []
    for j in range(len(Z) - 1):
        for i in range(m - 1):
            c = (P[i][0] + P[i + 1][0]) / 2
            if (only and not only(c[0], c[1])) or (holes and holes(c[0], c[1], (Z[j] + Z[j + 1]) / 2)): continue
            a = j * m + i; F.append([a, a + 1, a + m + 1, a + m]); U.append([(Z[j] / T, acc[i] / T), (Z[j] / T, acc[i + 1] / T), (Z[j + 1] / T, acc[i + 1] / T), (Z[j + 1] / T, acc[i] / T)])
    V = np.array(V); f = F[0]; w = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])[:2] @ P[f[0] % m][1]
    if w < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
    return M.add(V, F, mat, tint, uv=U, ang=50)
def hoop(M, W, z, w, d, mat, tint, off=0., n=14, keep=None, wall=(0, 1.05, 2.1), h=1.9, flange=None):  # rib standing d into the room from the surface at `off`
    P = section(W, n if HI else 9, off, wall, h); T = TILE.get(mat, 1.); V, F, U = [], [], []; acc = 0
    for i, (p, nn) in enumerate(P):
        if i: acc += np.linalg.norm(p - P[i - 1][0])
        q = p + nn * d; V += [(*p, z - w / 2), (*q, z - w / 2), (*q, z + w / 2), (*p, z + w / 2)]; U.append(acc / T)
    for i in range(len(P) - 1):
        c = (P[i][0] + P[i + 1][0]) / 2
        if keep and not keep(c[0], c[1]): continue
        a, b = i * 4, i * 4 + 4; o = np.array([d, w, d]) / T; e = 0
        for k in range(3): F.append([a + k, b + k, b + k + 1, a + k + 1]); U_ = (e, e + o[k]); e += o[k]; uvs = [(U[i], U_[0]), (U[i + 1], U_[0]), (U[i + 1], U_[1]), (U[i], U_[1])]; hoop.u.append(uvs)
    us, hoop.u = hoop.u, []; V = np.array(V); f = F[1]; w = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])[:2] @ P[f[0] // 4][1]
    if w < 0: F = [f[::-1] for f in F]; us = [u[::-1] for u in us]
    M.add(V, F, mat, tint, uv=us, ang=30)
    if flange: hoop(M, W, z, flange, .022, mat, tint, off - d + .022, n, keep, wall, h)
    return M
hoop.u = []
def bolt(M, p, n, r=.026, h=.03, mat='iron', tint='#8a7a68'):  # hexagonal head on a surface with normal n
    if LO: return
    mat = 'bolt'
    n = np.array(n, float); n /= np.linalg.norm(n); x = np.cross(n, (0, 0, 1)) if abs(n[2]) < .9 else np.cross(n, (0, 1, 0)); x /= np.linalg.norm(x); y = np.cross(n, x); p = np.array(p, float); V = [p + n * q + (x * np.cos(a) + y * np.sin(a)) * r for q in (0, h) for a in np.arange(6) * T2 / 6]; F = [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [list(range(6, 12))]; M.add(np.array(V), F, mat, tint, ang=20)
def rivets(M, a, b, n, nrm, r=.018, tint='#9a9a90', mat='iron'): 
    if HI: a, b = np.array(a, float), np.array(b, float); [bolt(M, a + (b - a) * (i + .5) / n, nrm, r, r * .7, mat, tint) for i in range(n)]
def bulk(M, l, tint='#5c6660', cage=True):  # oval bulkhead lamp behind a wire guard; the light set draws the glass at p, so everything here stays behind it
    D = np.array(l['t'], float) - l['p']; 
    if l['type'] == 'wall': D[1] = 0 if abs(D[1]) < 9 else D[1]
    D /= np.linalg.norm(D); p = np.array(l['p'], float); w = p - D * .22; M.cyl(w, p - D * .02, .20, 18, 'iron', tint, .02); M.cyl(p - D * .03, p + D * .0, .165, 18, 'steel', '#9a9c94', .008); 
    if cage: x = np.cross((0, 1, 0), D); [M.tube([p + (x * np.cos(a) + np.array([0, 1, 0]) * np.sin(a)) * .17 * q + D * h for q, h in ((1, -.02), (.95, .06), (.5, .10), (-.5, .10), (-.95, .06), (-1, -.02))], .007, 5, 'steel', '#8a8c84') for a in (0, 1.047, 2.094)]
    M.b2(np.minimum(w - .1, w + .1) + (0, .02, 0), np.maximum(w - .1, w + .1), 'iron', tint, .01) if 0 else None
def wheel(M, c, r, n, tint='#8e2f22', sp=5, t=.014, mat='enam'):  # hand wheel with its axis along n
    n = np.array(n, float); n /= np.linalg.norm(n); x = np.cross(n, (0, 1, 0)) if abs(n[1]) < .9 else np.cross(n, (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(n, x); c = np.array(c, float); m = 20 if HI else 10; P = lambda a, q=1.: c + (x * np.cos(a) + y * np.sin(a)) * r * q; M.tube([P(a) for a in np.linspace(0, T2, m + 1)], t, 7, mat, tint, caps=False); [M.strut(P(a, .15), P(a, .97), t * 1.5, t, mat, tint) for a in np.arange(sp) * T2 / sp]; M.cyl(c - n * .03, c + n * .03, r * .17, 10, mat, tint, .006)
def flangep(M, c, n, r, w=.035, tint='#5a6a62', bolts=8, mat='iron'):  # pipe flange
    n = np.array(n, float); n /= np.linalg.norm(n); c = np.array(c, float); [M.cyl(c + n * s * .002, c + n * s * (w + .002), r * 1.32, 20, mat, tint, .006) for s in (-1, 1)]; x = np.cross(n, (0, 1, 0)) if abs(n[1]) < .9 else np.cross(n, (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(n, x); [bolt(M, c + n * s * (w + .002) + (x * np.cos(a) + y * np.sin(a)) * r * 1.17, n * s, .13 * r if r < .2 else .03, .022, 'steel', '#8d8d84') for s in (-1, 1) for a in np.arange(bolts) * T2 / bolts]
def pipe(M, P, r, tint, seg=12, fl=(), bend=.0, mat='iron'): Q = fillet(P, bend, 7) if bend else P; M.tube(Q, r, seg, mat, tint, caps=False); [flangep(M, c, n, r, tint=tint, mat=mat) for c, n in fl]; return M
def gauge(M, NE, c, r, card, face='s', depth=.05, tilt=0., rim=BR, val=.0, big=False, k=0):  # brass gauge; its needle is drawn by works.js: NE collects [x, y, z, yaw, tilt, r, kind]
    f = FACE[face][1]; R = Rm((tilt, f, 0)); c = np.array(c, float); n = R @ np.array([0, 0, 1.]); M.cyl(c, c + n * depth, r * 1.08, 28 if r > .3 else 20, 'steel', rim, .008); m = 24 if HI else 14; rr = DK_[card]; cu, cv, hu, hv = (rr[0] + rr[2]) / 2, (rr[1] + rr[3]) / 2, (rr[2] - rr[0]) / 2 * .97, (rr[3] - rr[1]) / 2 * .97; a = np.arange(m) * T2 / m; V = [(r * np.cos(t), r * np.sin(t), 0) for t in a]; M.add(np.array(V) @ R.T + c + n * (depth + .003), [list(range(m))], 'dial', '#ffffff', uv=[[(cu + hu * np.cos(t), cv + hv * np.sin(t)) for t in a]], ao=1.)
    M.tube([c + n * (depth + .004) + R @ np.array([r * 1.02 * np.cos(t), r * 1.02 * np.sin(t), 0]) for t in np.linspace(0, T2, m + 1)], r * .06 + .004, 6, 'steel', rim, caps=False); p = c + n * (depth + .012); NE.append([*[round(float(v), 4) for v in p], round(float(f), 4), tilt, r, k])
def crate(M, b, tint='#9b8058', lid=True, top=None):  # plank crate filling its box
    C_ = Mesh('c'); hx, hy, hz = b['hx'], b['hy'], b['hz']; t = .022; n = max(3, round(hy * 2 / .17)); C_.b2((-hx + .05, .03, -hz + .05), (hx - .05, hy * 2 - .04, hz - .05), 'dark', '#1c1712', 0)
    for i in range(n):
        y0, y1 = hy * 2 * i / n + .004, hy * 2 * (i + 1) / n - .004
        for s in (-1, 1): q = '#%02x%02x%02x' % tuple(int(np.clip(int(tint[j:j + 2], 16) * rng.uniform(.8, 1.12), 0, 255)) for j in (1, 3, 5)); C_.b2((-hx + .03, y0, s * hz - s * t * 1.6), (hx - .03, y1, s * hz - s * t * .6), 'wood', q, .003); C_.b2((s * hx - s * t * 1.6, y0, -hz + .03), (s * hx - s * t * .6, y1, hz - .03), 'wood', q, .003)
    [C_.b2((sx * hx - sx * .07, 0, sz * hz - sz * .035), (sx * hx, hy * 2, sz * hz + sz * .0), 'wood', tint, .004) for sx in (-1, 1) for sz in (-1, 1)]; [C_.b2((sx * hx - sx * .035, 0, sz * hz - sz * .07), (sx * hx, hy * 2, sz * hz), 'wood', tint, .004) for sx in (-1, 1) for sz in (-1, 1)]
    m = max(3, round(hz * 2 / .18)); [C_.b2((-hx, hy * 2 - .025, -hz + hz * 2 * i / m + .003), (hx, hy * 2, -hz + hz * 2 * (i + 1) / m - .003), 'wood', tint, .004) for i in range(m)] if lid else None
    M.merge(C_, (b['x'], 0, b['z']), b.get('yaw', 0)); sh(M, b['x'], b['z'], hx * 2.7, hz * 2.7, yaw=b.get('yaw', 0))
def drum(M, b, tint='#8a7048'):  # cable drum on its side cheeks, axis x, filling its box
    R, w = b['hy'], b['hx'] * 2; D_ = Mesh('d'); [D_.lathe([(R, 0), (R, .06)], 26, 'wood', tint, (s * w / 2 - (.06 if s > 0 else 0), R, 0), (0, 0, -P2), 20) for s in (-1, 1)]; m = 9 if HI else 4; w2 = w - .16
    for i in range(m): x = -w2 / 2 + w2 * (i + .5) / m; D_.tube([(x, R + R * .74 * np.cos(a), R * .74 * np.sin(a)) for a in np.linspace(0, T2, 25)], w2 / m * .52, 6, 'dark', '#202427', caps=False)
    [D_.cyl((s * (w / 2 + .0), R, 0), (s * (w / 2 + .012), R, 0), R * .14, 12, 'steel', '#6c6a62') for s in (-1, 1)]; D_.tube([(w2 * .3, R * .30, R * .72), (w2 * .3, .05, R * .9), (w2 * .1, .03, R * 1.25), (-w2 * .3, .03, R * 1.5)], .03, 7, 'dark', '#202427'); M.merge(D_, (b['x'], 0, b['z']), b.get('yaw', 0)); sh(M, b['x'], b['z'], b['hx'] * 2.8, b['hz'] * 2.6)
def strap(M, a, b, r, tint, phase=0., mat='strap', seg=5, n=2):  # something that hangs from a and swings: uv = (phase, distance below the hook)
    a, b = np.array(a, float), np.array(b, float); T_ = Mesh('s'); T_.tube([a + (b - a) * i / n for i in range(n + 1)], r, seg, 'x', tint); hangfix(M, T_, a[1], phase, mat)
def hangfix(M, T_, y0, phase, mat='strap'):
    for m, q in T_.parts.items():
        for P, N, U, C, c, o in q: M.parts.setdefault(mat, []).append((P, N, np.stack([np.full(3, phase % 8), np.maximum(0, y0 - P[:, 1])], 1), C, c, o))
def earth(M, x0, x1, z0, z1, H, mat, tint, n=(22, 26), seed=1, foot=.8, core=None):  # mass of fallen ground: steep at the edges, H high inside
    r = np.random.default_rng(seed); nx, nz = n if HI else (n[0] // 2, n[1] // 2); g = lambda a, b: a + (b - a) * np.linspace(0, 1, 60); ph = r.random(8) * 6; V, F, U = [], [], []; T = TILE.get(mat, 1.)
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / nz; x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * v; e = min(min(u, 1 - u) * (x1 - x0) if core != 'w' else (1 - u) * (x1 - x0), min(v, 1 - v) * (z1 - z0)); w = .5 * np.sin(x * 1.9 + ph[0] + z) + .4 * np.sin(z * 2.3 + ph[1] - x) + .25 * np.sin(x * 4.7 + z * 3.9 + ph[2]) + r.normal(0, .16); h = foot * min(1, e / .12) + (H - foot) * np.clip(e / 1.7 + .13 * w, 0, 1) ** .75; h = 0 if e < 1e-6 else h; V.append((x + (.10 * w if e > .01 else 0), min(H, h), z + (.10 * r.normal() if e > .01 else 0)))
    for j in range(nz):
        for i in range(nx): a = j * (nx + 1) + i; f = [a, a + nx + 1, a + nx + 2, a + 1]; F.append(f); q = np.abs(np.cross(np.subtract(V[f[1]], V[f[0]]), np.subtract(V[f[3]], V[f[0]]))); ax = [(2, 1), (0, 2), (0, 1)][int(np.argmax(q * (1, 1.2, 1)))]; U.append([(V[k][ax[0]] / T, V[k][ax[1]] / T) for k in f])
    return M.add(np.array(V), F, mat, tint, uv=U, ang=38)
def blockb(M, c, d, rot, tint='#ffffff', bricks=True):  # lump of brickwork that fell in one piece
    V, F = hull(np.array([(sx * d[0] / 2 * rng.uniform(.75, 1), sy * d[1] / 2 * rng.uniform(.8, 1), sz * d[2] / 2 * rng.uniform(.75, 1)) for sx in (-1, -.3, .4, 1) for sy in (-1, 1) for sz in (-1, .2, 1)])); return M.add(V, F, 'brick' if bricks else 'concrete', tint, c, rot, 25)
def lantern(M, x, y, z, tint='#a33a2a', s=1., hook=False, ring=True):  # storm lantern: the glass burns
    Q = Mesh('l'); Q.lathe([(.075, 0), (.08, .02), (.075, .055), (.04, .07)], 14, 'coat', tint); Q.lathe([(.035, .07), (.054, .115), (.05, .17), (.034, .205)], 12, 'glowA', '#ff9a3c', capb=False, capt=False); Q.lathe([(.05, .205), (.055, .22), (.03, .26), (.035, .275), (.012, .30)], 12, 'coat', tint)
    [Q.tube([(e * .072, .05, 0), (e * .082, .14, 0), (e * .06, .24, 0), (e * .03, .265, 0)], .006, 5, 'coat', tint) for e in (-1, 1)]; ring and Q.tube([(.075 * np.cos(a), .25 + .10 * np.sin(a), .0) for a in np.linspace(0, np.pi, 9)], .004, 4, 'steel', '#9a9c94'); [Q.tube([(.057 * np.cos(a), h, .057 * np.sin(a)) for a in np.linspace(0, T2, 11)], .003, 4, 'steel', '#9a9c94', caps=False) for h in (.10, .17)]
    for m, q in Q.parts.items(): M.parts.setdefault(m, []).extend((P * s + (x, y, z), N, U, C, c * s + (x, y, z), a) for P, N, U, C, c, a in q)
    return sh(M, x, z, .45 * s, .45 * s, y=y + .004)
import gzip, struct
def _zz(d): d = d.astype('i8'); return ((d << 1) ^ (d >> 63)).astype('u4')
def _planes(a, n): return b''.join(((a >> (8 * k)) & 255).astype('u1').tobytes() for k in range(n))
def out(n, S, extra=None):  # small file: whole numbers, differences between neighbours, one stream per byte. src/level/metro/line/pack.js reads it
    head, body, tot = dict(m=[], x=extra or {}), bytearray(), 0
    for M in S:
        e = dict(n=M.name, p=[]); head['m'].append(e)
        for m, q in M.parts.items():
            if not q: continue
            P = np.concatenate([t[0] for t in q]); N = np.concatenate([t[1] for t in q]); U = np.concatenate([t[2] for t in q]); C = np.repeat(np.array([t[3] for t in q]), 3, 0); A = M.ao[m].reshape(-1) if hasattr(M, 'ao') and m in M.ao else np.ones(len(P)); atl = m in ('decal', 'print', 'dial', 'strap'); us = 16384 if atl and m != 'strap' else 1024
            if not atl: U = U - np.floor(U.min(0))
            col = (np.clip(C, 0, 1) * 255 + .5).astype('i8'); pal, ci = np.unique(col, axis=0, return_inverse=True); ci = ci.ravel(); a = np.round(np.clip(A, 0, 1) * 63).astype('i8') * 4
            o = P.min(0); st = max(2e-4, float((P.max(0) - o).max()) / 65500); p = np.round((P - o) / st).astype('i8'); l = np.abs(N).sum(1, keepdims=True); k = N / np.maximum(l, 1e-9); sg = np.where(k[:, :2] >= 0, 1., -1.); oc = np.where(k[:, 2:3] >= 0, k[:, :2], (1 - np.abs(k[:, 1::-1])) * sg); oc = np.round(oc * 63).astype('i8') + 64; uv = np.round(U * us).astype('i8')
            rec = np.concatenate([p, oc, uv, ci[:, None], a[:, None]], 1); _, ix, inv = np.unique(rec, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); order = np.argsort(ix); rank = np.empty_like(order); rank[order] = np.arange(len(order)); ix = ix[order]; I = rank[inv]; r = rec[ix]; T = I.reshape(-1, 3); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; I = T.ravel()
            hw = np.maximum.accumulate(np.concatenate([[-1], I[:-1]])) + 1; d = np.diff(r, axis=0, prepend=0); n1 = len(r); big = len(pal) > 255; assert len(pal) < 65536
            for c in range(3): body += _planes(_zz(d[:, c]), 3)
            for c in (3, 4): body += _planes(_zz(d[:, c]), 1)
            for c in (5, 6): body += _planes(_zz(d[:, c]), 3)
            body += _planes(r[:, 7], 2) + r[:, 8].astype('u1').tobytes() + _planes(_zz(hw - I), 3); tot += len(T)
            e['p'].append(dict(m=m, v=n1, i=len(I), o=[round(float(x), 4) for x in o], s=st, u=us, c=pal.ravel().tolist()))
        print(f'{M.name:12s} {sum(M.tris().values()):7d}', M.tris())
    js = json.dumps(head, separators=(',', ':')).encode(); path = os.path.join(MODELS, f'ml_{n}{"_lo" if LO else ""}.bin'); open(path, 'wb').write(gzip.compress(struct.pack('<I', len(js)) + js + bytes(body), 9, mtime=0)); print(path, tot, 'tris', round(os.path.getsize(path) / 1e6, 3), 'MB')
def face(V, F, d):  # turn every face so that it looks along d
    V = np.array(V, float); d = np.array(d, float); return [f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ d >= 0 else f[::-1] for f in F]
