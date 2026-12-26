# Helpers for chapter 14 (pw_front, pw_street, pw_home, pw_parts), on top of wn_okit. Print and leaves: pw_tex.py. Materials get pw_ in front (src/level/perfect/art_street.js).
# node tools/dev/pw_dump.mjs /tmp/l.json; SCAN=folder of scans /opt/bl/v/bin/python tools/blender/pw_front.py /tmp/l.json     and again with LO=1 for phones
# A front is drawn lying on z 0, x to the right as you look at it, z towards you; put() stands it on its street.
from wn_okit import *
PC, PL = (json.load(open(os.path.join(TEX, f'pw_{k}.json'))) for k in ('cards', 'leaf')); SG_ = K.ATLAS['signs']; REG[:] = ['one', 'street', 'eve', 'night', 'home', 'wall', 'bar', 'call', 'shop', 'cab']
OWN3 = dict(brick=2.5, buff=2.5, stone=2.4, terr=2.6, wood=1.6, paint=1.6, gloss=1., metal=1.6, fabric=.8, veneer=1.6, mirror=1., skin=1., soft=1., wool=.8, marble=1., parq=1., goods=1., lamp=1., pave=1.)
for T_ in (K.TILE, SI.TILE, TILE): T_.update(OWN3)
TO = dict(coat='paint', dark='paint', rubber='paint', enamel='gloss', brass='metal', steel='metal', cloth='fabric', blanket='fabric', print='cards'); NAMES = set(OWN3) | {'glass', 'win', 'cards', 'gcards', 'leaf', 'sign', 'scan', 'scang', 'far'}
BRS, IRN, GLD, CRM, WHI, TIM, OAK, GRN, NAV, RDD, TER, BUF, PST = '#d8ac62', '#2b3032', '#e6bc6c', '#efe6d2', '#f4f1ea', '#a8734a', '#b98a58', '#2f5a48', '#27405a', '#8e3a2c', '#c9805a', '#d9bd8c', '#e4dccb'
rr = np.random.default_rng
def pc(M, c, w, k, rot=(0, 0, 0), h=None, tint='#ffffff', off=0., mat='cards'): r = PC[k]; return M.quad(c, w, h or w * (r[3] - r[1]) / (r[2] - r[0]), mat, list(r), rot, tint, off, 1.)
def sg(M, c, w, k, off=0., rot=(0, 0, 0), tint='#ffffff'): r = SG_[k]; return M.quad(c, w, w * (r[3] - r[1]) / (r[2] - r[0]) * .75, 'sign', list(r), rot, tint, off, 1.)
def lf(M, p, s, k, yaw=0., tilt=0., w=1., tint='#ffffff', roll=0., ao=1.): r = PL[k]; R = Rm((tilt, yaw, roll)); h = s * (r[3] - r[1]) / (r[2] - r[0]); return M.quad(np.array(p, float) + R @ np.array([0, h / 2, 0]), s * w, h, 'leaf', list(r), (tilt, yaw, roll), tint, 0, ao)  # stands on p
def clump(M, p, s, k, n=4, seed=0, spread=.10, tilt=.30, tint='#ffffff', dy=0.): r = rr(seed + int(abs(p[0] * 31 + p[2] * 17))); n = n if not LO else max(2, n // 2); [lf(M, (p[0] + spread * math.sin(a), p[1] + dy, p[2] + spread * math.cos(a)), s * r.uniform(.85, 1.15), k if isinstance(k, str) else k[i % len(k)], a, tilt * r.uniform(.5, 1.3), 1., tint) for i, a in enumerate(np.arange(n) * 6.283 / n + r.uniform(0, 6))]
def glow(M, reg, fn, tint='#ffd9a0'): return lampof(M, reg, fn, tint)
def bulb(M, p, r=.05, reg='shop', tint='#ffd9a0'): glow(M, reg, lambda q: q.lathe([(.2 * r, -r), (.8 * r, -.6 * r), (r, 0), (.8 * r, .6 * r), (.2 * r, r)], 8, 'coat', '#ffffff', p), tint)
def bump(M, c, r, mat, tint, seg=10, sy=1., n=5): return M.lathe([(max(.001, r * math.sin(a)), -r * sy * math.cos(a)) for a in np.linspace(.12, 3.05, n if not LO else 4)], seg, mat, tint, c, ang=80)
def skin(M, x0, x1, y0, y1, holes, mat, tint, z=0., rev=.18, rmat=None, rtint=None, step=3.2, bottom=True):  # wall across z with openings and their reveals
    H = [(a - x0, b - x0, c - y0, d - y0) for a, b, c, d in holes]; sheet(M, (x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), mat, tint, step, H, (x0 + 40, y0)); T = TILE.get(rmat or mat, 1.)
    if rev:
        for a, b, c, d in holes:
            for P, w, hh in (([(a, c, z), (a, c, z - rev), (a, d, z - rev), (a, d, z)], rev, d - c), ([(b, c, z - rev), (b, c, z), (b, d, z), (b, d, z - rev)], rev, d - c), ([(a, d, z), (a, d, z - rev), (b, d, z - rev), (b, d, z)], b - a, rev), *([([(a, c, z - rev), (a, c, z), (b, c, z), (b, c, z - rev)], b - a, rev)] if bottom else [])): M.add(P, [[0, 1, 2, 3]], rmat or mat, rtint or tint, uv=[[(0, 0), (w / T, 0), (w / T, hh / T), (0, hh / T)]])
def room_(M, x, y, w, h, kind, k, z=-.18, u=.5, v=.30, zoom=1.):  # a pane with a room of that kind behind it, number k
    fu, fv = w / 4.2 * zoom, h / 3.2 * zoom; u0, v0 = min(max(u - fu / 2, .004), max(.004, .996 - fu)), min(max(v, .004), max(.004, .996 - fv)); return M.quad((x, y + h / 2, z), w, h, 'win', [kind + u0, k + v0, kind + min(u0 + fu, .996), k + min(v0 + fv, .996)], ao=1.)
def rectf(M, x0, x1, y0, y1, w, z0, z1, mat, tint, b=.006, sides='lrtb'):
    B = dict(l=(x0, x0 + w, y0, y1), r=(x1 - w, x1, y0, y1), t=(x0 + w, x1 - w, y1 - w, y1), b=(x0 + w, x1 - w, y0, y0 + w)); [M.b2((B[s][0], B[s][2], z0), (B[s][1], B[s][3], z1), mat, tint, b if not LO else 0) for s in sides]
def mould(M, x0, x1, prof, mat, tint, ends=True):  # moulding along x; prof = (y, z) from the bottom up, standing off the wall
    P = prof if not LO else [prof[0], *prof[2:-1:2], prof[-1]]; G = [[(x, y, z) for x in (x0, x1)] for y, z in P]; T = TILE.get(mat, 1.); acc = np.concatenate([[0], np.cumsum([math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(len(P) - 1)])]); V = np.array(G).reshape(-1, 3); M.add(V, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(P) - 1)], mat, tint, uv=[[(x0 / T, acc[i] / T), (x1 / T, acc[i] / T), (x1 / T, acc[i + 1] / T), (x0 / T, acc[i + 1] / T)] for i in range(len(P) - 1)], ang=30)
    if ends: c = [(P[-1][0], 0), (P[0][0], 0)]; [M.add([(x, y, z) for y, z in P + c], [list(range(len(P) + 2))[::(1 if s else -1)]], mat, tint, ang=20) for s, x in ((0, x0), (1, x1))]
def put(M, Q, side, plane, c, y=0.):  # w: a front that looks east, on x = plane; c = the middle, in world measure
    yaw = dict(w=P2, e=-P2, n=0., s=np.pi)[side]; M.merge(Q, (plane, y, c) if side in 'we' else (c, y, plane), yaw)
def sc_(M, n, at, yaw=0., s=1., tris=None, only=None, mat='scan', tint='#ffffff', rot=None, gain=1.): return scan(M, n, at, rot or (0, yaw, 0), s, tris, only, tint, mat, True, gain)
def fixw(M):
    for mat in list(M.parts): M.parts[mat] = [t if np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0]) @ t[1].mean(0) >= 0 else (t[0][::-1], t[1][::-1], t[2][::-1], *t[3:]) for t in M.parts[mat]]
def shade(M, rays=None, dist=1.4, floor=.34, ground=0., near=()):
    hide = {m: M.parts.pop(m) for m in ('cards', 'gcards', 'leaf', 'win', 'glass', 'lamp', 'sign', 'far') if m in M.parts}; T = [t for Q in near for m, q in Q.parts.items() if m not in ('leaf', 'glass', 'cards', 'win', 'lamp', 'sign') for t in q]
    if T: M.parts['zz'] = [(t[0], t[1], np.zeros((3, 2)), np.ones(3), t[4], 1.) for t in T]
    M.bake(rays or (22 if not LO else 10), dist, ground, floor); M.parts.pop('zz', None); M.ao.pop('zz', None)
    for m, q in hide.items(): M.parts[m] = q; M.ao[m] = np.array([[max(t[5], 0) if t[5] >= 0 else 1.] * 3 for t in q])
def out(n, S):
    S = [M for M in S if any(M.parts.values())]
    for M in S:
        fixw(M); A0 = getattr(M, 'ao', {}); M.ao = {}; parts, M.parts = M.parts, {}
        for m, q in parts.items():
            if not q: continue
            to = TO.get(m, m); assert to in NAMES, (M.name, m); A = np.asarray(A0[m]).reshape(-1, 3) if m in A0 else np.array([[t[5] if t[5] >= 0 else 1.] * 3 for t in q]); k = 'pw_' + to; assert len(A) == len(q) and all(np.isfinite(t[0]).all() and np.isfinite(t[1]).all() for t in q), (M.name, m, len(A), len(q))
            if k in M.parts: M.parts[k] += q; M.ao[k] = np.concatenate([M.ao[k], A])
            else: M.parts[k] = list(q); M.ao[k] = A
    write_glb(os.path.join(MODELS, f'pw_{n}.glb.bin'), S)
