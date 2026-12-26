# Helpers for the bridge half of chapter 11 (tk_town, tk_bridge, tk_eight, tk_lord, tk_square, tk_kappa, tk_mast, tk_green, tk_parts). World coordinates, metres, y up.
# node tools/dev/tk_dump.mjs /tmp/l11.json; SCAN=folder of scans /opt/bl/v/bin/python tools/blender/tk_town.py /tmp/l11.json     and again with LO=1 for phones
import os, sys, json, time, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ev_nkit import raw, tray, turn, pipe, bolts, bundle, thin, fl, ceil, ibeam
from sg_lib import fb, h2
from mc_lib import *
import in_kit as K
t0 = time.time(); CD = json.load(open(os.path.join(TEX, 'tk_cards.json'))); L2 = json.load(open(os.path.join(TEX, 'tk_lcards.json'))); K.ATLAS['signs'] = json.load(open(os.path.join(TEX, 'city_atlas.json')))['signs']
OWN = dict(ball=1.5, plaza=2.4, wall=3., plas=3., iron=2., corr=1.6, shut=1.6, tile=2.4, lawn=2.4, tread=1., city=1., river=1.); [T_.update(OWN) for T_ in (K.TILE, SI.TILE, TILE)]
MINE = set(OWN) | {'cards', 'sign', 'lamp', 'lino', 'fball', 'fplaza', 'fasph', 'fdeck', 'flino', 'flawn', 'lord', 'show'}
OWN.update(lino=2., fball=1.5, fplaza=2.4, fasph=2.4, fdeck=2., flino=2., flawn=2.4, lord=2.); [T_.update(OWN) for T_ in (K.TILE, SI.TILE, TILE)]
OWN.update(lap=2.0, ced=1.13, kawa=2.16, tata=1.8, glaz=1., ftata=1.8, fced=1.13, stuc=3.); [T_.update(OWN) for T_ in (K.TILE, SI.TILE, TILE)]; MINE |= {'lap', 'ced', 'kawa', 'tata', 'glaz', 'ftata', 'fced', 'lcards', 'lsign', 'lshow', 'goods', 'pane', 'stuc'}
REG = ['one', 'neg', 'nishi', 'west', 'oshi', 'dead', 'beam', 'relay', 'night', 'morning', 'sig', 'hand']  # whose power the glass of a lamp or a sign follows; same list in art_bridge.js
FOLD = dict(coat='paint', dark='paint', gloss='paint', enamel='paint', steel='metal', cloth='fabric', brass='metal', stone='wall')
if LO: FOLD.update(metal='paint', steel='paint', brass='paint', wood='paint', fabric='paint', rubber='paint', cloth='paint', tread='iron', plas='wall', shut='corr')
def boxes(*kinds, f=lambda b: True): return [b for b in LAY['boxes'] if b['kind'] in kinds and f(b)]
def lo_hi(b): return (b['x'] - b['hx'], b['y'] - b['hy'], b['z'] - b['hz']), (b['x'] + b['hx'], b['y'] + b['hy'], b['z'] + b['hz'])
def lum(M, P, reg, tint='#ffffff', gain=1.):  # what P (a mesh) holds shines with that region
    c = np.sqrt(np.clip(srgb(tint) * gain, 0, 1))
    for m, q in P.parts.items():
        for t in q: Pp, N, U, C, ce, ao = t; M.parts.setdefault('lamp', []).append((Pp, N, np.tile([REG.index(reg) + .5, .5], (3, 1)), c, ce, 1.))
def lit(M, reg, fn, tint='#ffffff', gain=1.): Q = Mesh('q'); fn(Q); lum(M, Q, reg, tint, gain)
def tubelamp(M, a, b, reg, r=.016, tint='#e8f2ff'): lit(M, reg, lambda q: q.cyl(a, b, r, 8, 'coat'), tint)
def cd(M, c, w, card, rot=(0, 0, 0), h=None, tint='#ffffff', off=0., reg=None):  # card lying on something; with reg: a lit sign (its region is written into u)
    two = card in L2; r = list((L2 if two else CD)[card]); h = h or w * (r[3] - r[1]) / (r[2] - r[0]) * (1.03125 if two else 1)
    if reg: k = 2. * REG.index(reg); r[0] += k; r[2] += k
    return M.quad(c, w, h, ('l' if two else '') + ('sign' if reg else 'cards'), r, rot, tint, off, 1.)
def card(M, side, plane, a, y, w, k, h=None, d=.006, roll=0., tint='#ffffff', reg=None): f = FACE[FC[side]]; return cd(M, wp(side, plane, a, y, d), w, k, (f[0], f[1], roll), h, tint, 0., reg)
def down(M, x, z, w, k, y, d=None, yaw=0, tint='#ffffff'): return cd(M, (x, y, z), w, k, (-P2, yaw, 0), d, tint)
def boxsign(M, c, w, h, t, card_, reg, yaw=0., sides=2, frame='#3a3c40', vert=None):  # acrylic light box in a tin frame; yaw 0: looks to +z (and -z)
    Q = Mesh('q'); Q.box((0, 0, 0), (w + .06, h + .06, t), 'coat', frame, .012); [cd(Q, (0, 0, s * (t / 2 + .004)), w, card_, (0, 0 if s > 0 else np.pi, 0), h, reg=reg) for s in ((1, -1) if sides == 2 else (1,))]; M.merge(Q, c, yaw)
def post(M, x, z, y0, y1, r=.05, tint='#8a9092', mat='coat', seg=10): return M.cyl((x, y0, z), (x, y1, z), r, seg, mat, tint)
def plane(M, o, u, v, mat, tint='#ffffff', step=1.4, holes=()): return sheet(M, o, u, v, mat, tint, step * (1.8 if LO else 1), holes, (o[0] + o[2], o[1]))
def drips(M, side, plane_, a0, a1, y, h=1.6, n=3, seed=0, k='drip', w=1.4, d=.008):  # runs of dirt under an edge
    r = np.random.default_rng(seed); [card(M, side, plane_, r.uniform(a0 + .5, max(a0 + .51, a1 - .5)), y - h * s / 2, min(w * s, a1 - a0), k, h * s, d + .001 * i) for i, s in enumerate(r.uniform(.6, 1.2, n if not LO else max(1, n // 2)))]
def out(n, S, cell=None):
    for M in S:
        for m in list(M.parts):
            to = m
            for _ in range(3): to = FOLD.get(to, to)
            if to == m: continue
            if m == 'rubber': M.parts[m] = [(P, N, U, np.asarray(C) * np.sqrt(np.array(srgb('#1d1f21'))), *q) for P, N, U, C, *q in M.parts[m]]
            k = len(M.parts.get(to, [])); M.parts.setdefault(to, []).extend(M.parts.pop(m)); A = getattr(M, 'ao', None)
            if A is not None and m in A: a = np.ravel(A.pop(m)); h = np.ravel(A.get(to, np.zeros(0))); h = h if len(h) == 3 * k else np.ones(3 * k); A[to] = np.concatenate([h, a])
    if LO and cell:
        for M in S: c = cell.get(M.name, 0) if isinstance(cell, dict) else cell; k = sum(map(len, M.parts.values())); c and hasattr(M, 'ao') and thin(M, c); c and print('thin', M.name, k, sum(map(len, M.parts.values())))
    for M in S:
        for m, q in M.parts.items(): bad = [t for t in q if not (np.isfinite(t[0]).all() and np.isfinite(t[1]).all() and np.isfinite(t[2]).all())]; bad and print('BAD', M.name, m, len(bad), bad[0][0])
        if hasattr(M, 'ao'):
            for m, q in M.parts.items(): k = len(q); h = np.ravel(M.ao.get(m, np.zeros(0))); M.ao[m] = np.concatenate([h, np.array([[1.] * 3 if t[5] < 0 else [t[5]] * 3 for t in q[len(h) // 3:]]).ravel()]) if len(h) < 3 * k else h
        for k in list(M.parts):
            if k in MINE:
                M.parts['tk_' + k] = M.parts.pop(k)
                if hasattr(M, 'ao'): M.ao['tk_' + k] = M.ao.pop(k)
    write_glb(os.path.join(MODELS, f'tk_{n}.glb.bin'), S); print('seconds', round(time.time() - t0))
def rivets(M, a, b, n, step=.12, r=.013, tint='#5d6b64', mat='iron'):  # a row of domed heads on a face, a -> b
    if LO: return
    a, b, n = (np.array(v, float) for v in (a, b, n)); k = max(1, int(np.linalg.norm(b - a) / step)); [M.cyl(p, p + n * r * .7, r, 5, mat, tint, r2=r * .5, capb=False) for p in (a + (b - a) * (i + .5) / k for i in range(k))]
def lattice(M, a, b, w, h, tint, mat='iron', n=None, up=(0, 1, 0), plate=.012, web=.05):  # built-up riveted member: two channels held together by crossed bars, open to the eye. w across, h along `up`
    a, b, u = (np.array(v, float) for v in (a, b, up)); d = b - a; L = np.linalg.norm(d); z = d / L; u = np.array((1., 0, 0)) if abs(u @ z) > .99 else u; x = np.cross(u, z); x /= np.linalg.norm(x); u = np.cross(z, x)
    if LO: return M.strut(a, b, w, h, mat, tint, 0, tuple(u))
    for s in (-1, 1): M.strut(a + x * s * (w / 2 - plate / 2), b + x * s * (w / 2 - plate / 2), plate, h, mat, tint, 0, tuple(u)); [M.strut(a + x * s * (w / 2 - .035) + u * q * (h / 2 - plate / 2), b + x * s * (w / 2 - .035) + u * q * (h / 2 - plate / 2), .07, plate, mat, tint, 0, tuple(u)) for q in (-1, 1)]
    n = n or max(2, int(L / (w * 1.1)))
    for q in (-1, 1):
        for i in range(n): p0, p1 = a + d * i / n, a + d * (i + 1) / n; s = 1 if i % 2 else -1; e = u * q * (h / 2); M.strut(p0 + x * s * (w / 2 - .03) + e, p1 - x * s * (w / 2 - .03) + e, web, .008, mat, tint, 0, tuple(u), False)
def aofloor(F, others, rays=20, dist=1.3, floor=.30):  # floors take their shade from everything that stands on them
    T = [t[0] for M in others for m, q in M.parts.items() if m not in ('cards', 'sign', 'lcards', 'lsign', 'lamp', 'glass') for t in q]
    V = np.concatenate(T); bvh = K.BVHTree.FromPolygons([tuple(v) for v in V], [(i, i + 1, i + 2) for i in range(0, len(V), 3)]); i = np.arange(rays) + .5; ph = i * 2.399963; ct = np.sqrt(1 - i / rays); st = np.sqrt(1 - ct ** 2); D = np.stack([st * np.cos(ph), ct, st * np.sin(ph)], 1); memo = {}; F.ao = {}
    for m, q in F.parts.items():
        A = np.ones((len(q), 3))
        for t, tr in enumerate(q):
            for j in range(3):
                p = tr[0][j]; key = tuple(np.round(p, 2))
                if key not in memo: c = tr[4]; o = K.Vector(p + (c - p) * .04 + (0, .012, 0)); s = sum((1 - r[3] / dist) ** .8 for r in (bvh.ray_cast(o, K.Vector(d), dist) for d in D) if r[0] is not None); memo[key] = max(floor, 1 - s / rays)
                A[t, j] = memo[key]
        F.ao[m] = A
def bush(M, x, z, y0, rx, h, rz, seed=0, dens=260, tints=('#3f5a2c', '#4c6a34', '#35502a', '#5a7440')):  # clipped shrub: a dark body under many small leaves
    r = np.random.default_rng(seed); nu, nv = (18, 8) if not LO else (9, 4); f = lambda u, v: (lambda a, b, k: (x + rx * k * math.cos(a) * math.cos(b) ** .6, y0 + h * k * max(0, math.sin(b)) ** .7, z + rz * k * math.sin(a) * math.cos(b) ** .6))(u * 2 * np.pi, v * P2, .92 + .16 * float(fb(3 * math.cos(u * 6.283) + seed, 3 * math.sin(u * 6.283) + v * 4)))
    grid(M, [[f(u, v) for u in np.linspace(0, 1, nu + 1)] for v in np.linspace(0, .999, nv)], 'coat', '#1f2c18' if not LO else tints[0], lambda p: (p[0] - x, p[1] - y0 + .1, p[2] - z), ang=80)
    if LO: return
    for _ in range(int(dens * (rx * rz + h * (rx + rz)) * 1.2)):
        p = np.array(f(r.random(), r.random() ** 1.3)); n = np.array([(p[0] - x) / rx, (p[1] - y0) / h + .2, (p[2] - z) / rz]); n /= np.linalg.norm(n); a = n + r.normal(0, .55, 3); a /= np.linalg.norm(a); u = np.cross(a, r.normal(0, 1, 3)); u /= np.linalg.norm(u); v = np.cross(a, u); s = r.uniform(.028, .05); p = p + n * r.uniform(-.01, .04); M.add([p - u * s, p - v * s * .55 + a * .006, p + u * s, p + v * s * .55 + a * .006], [[0, 1, 2, 3]], 'coat', tints[int(r.integers(4))], ao=float(np.clip(.45 + .55 * (p[1] - y0) / h, 0, 1)))
def disclamp(M, p, rad, reg, h=.35, tint='#eef3ff'):  # big flat lamp looking down
    x, y, z = p; M.lathe([(rad * .3, h), (rad * .55, h * .92), (rad * .98, .10), (rad, .04), (rad, -.02), (rad * .95, -.02)], 32, 'coat', '#c9cccb', p, capb=False, ang=35); lit(M, reg, lambda q: q.lathe([(.01, -.03), (rad * .6, -.024), (rad * .94, .0)], 28, 'coat', '#ffffff', p, capt=False), tint)
def cabin(M, F, x, z0, z1, y, h, reg='one'):  # inside of a lift: steel panels, rail, buttons, lit ceiling; hw 1.6
    w = 1.6; [onwall(M, 'w' if s < 0 else 'e', x + s * w, a, b, y + .10, y + h - .10, 0, .02, 'metal', '#aeb2b1', .008) for s in (-1, 1) for a, b in zip(np.linspace(z0, z1, 4)[:-1] + .01, np.linspace(z0, z1, 4)[1:] - .01)]; [onwall(M, 'n', z0, a, b, y + .10, y + h - .10, 0, .02, 'metal', '#aeb2b1', .008) for a, b in zip(np.linspace(x - w, x + w, 4)[:-1] + .01, np.linspace(x - w, x + w, 4)[1:] - .01)]
    [M.b2(p, q, 'coat', '#2a2d30', 0) for p, q in (((x - w - .03, y, z0 - .03), (x - w, y + h, z1)), ((x + w, y, z0 - .03), (x + w + .03, y + h, z1)), ((x - w, y, z0 - .03), (x + w, y + h, z0)))]; fl(F, x - w, x + w, z0, z1 + .2, y + .001, 'flino', '#5a5d60', 2.); M.b2((x - w, y + h - .06, z0), (x + w, y + h, z1), 'coat', '#c9ccca', 0); [lit(M, reg, lambda q: q.b2((x + s * .75 - .42, y + h - .075, z0 + .5), (x + s * .75 + .42, y + h - .058, z1 - .5), 'coat', '#ffffff', 0), '#ffe6c0', .35) for s in (-1, 1)]
    for s in (-1, 1): M.tube([(x + s * (w - .09), y + .92, z0 + .12), (x + s * (w - .09), y + .92, z1 - .3)], .02, 9, 'metal', '#d5d8d8'); [M.tube([(x + s * w, y + .92, z), (x + s * (w - .09), y + .92, z)], .012, 6, 'metal', '#d5d8d8') for z in (z0 + .4, z1 - .7)]
    M.tube([(x - w + .1, y + .92, z0 + .09), (x + w - .1, y + .92, z0 + .09)], .02, 9, 'metal', '#d5d8d8'); onwall(M, 'e', x + w, z1 - .42, z1 - .16, y + .8, y + 1.9, .02, .04, 'metal', '#c4c8c7', .006); [M.lathe([(.026, 0), (.026, .008), (.018, .012)], 12, 'coat', '#e6e2d4', (x + w - .042, y + 1.05 + .12 * k, z1 - .29), (0, 0, P2)) for k in range(3)]; onwall(M, 'e', x + w, z1 - .38, z1 - .20, y + 1.62, y + 1.78, .04, .045, 'coat', '#101214', 0); card(M, 'n', z0, x, y + 1.62, .5, 'teiin', d=.024)
def liftfront(M, x, z, y, h, wtop, reg):  # doorway of the lift seen from outside (looks to +z): steel jambs, sign, lantern
    for a, b in ((-1.34, -1.1), (1.1, 1.34)): onwall(M, 'n', z, x + a, x + b, y, y + 2.54, 0, .09, 'metal', '#9da2a1', .012)
    onwall(M, 'n', z, x - 1.1, x + 1.1, y + 2.3, y + 2.54, 0, .09, 'metal', '#9da2a1', .012); boxsign(M, (x, y + 2.84, z + .09), 2.3, .40, .12, 'elev', reg, sides=1); onwall(M, 'n', z, x + 1.5, x + 1.66, y + 1.0, y + 1.36, 0, .025, 'metal', '#c4c8c7', .006); lit(M, 'one', lambda q: q.lathe([(.03, 0), (.028, .01)], 12, 'coat', '#ffffff', (x + 1.58, y + 1.2, z + .025), (P2, 0, 0)), '#ffb060'); card(M, 'n', z, x - 1.72, y + 1.6, .56, 'teiin')
