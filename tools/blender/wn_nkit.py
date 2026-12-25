# Helpers for chapter 10's hospital (wn_front, wn_plant, wn_ward, wn_hall, wn_day, wn_roof, wn_parts).
# node tools/dev/wn_dump.mjs /tmp/l10.json; SCAN=folder of scans /opt/bl/v/bin/python tools/blender/wn_front.py /tmp/l10.json     and again with LO=1 for phones
import os, sys, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ev_nkit as EV, sg_lib as SG
from ev_nkit import raw, mat4_, load, scan, turn, pipe, bolts, bundle, thin, steps, fl, ceil, ibeam
from sg_lib import fb, h2, cap, flatcap, bank, icicles
from mc_lib import *
from mc_lib import sash as sash_
import mc_lib as MC, in_kit as K
CD = json.load(open(os.path.join(TEX, 'wn_cards.json'))); EV.SR.clear(); EV.SR.update(json.load(open(os.path.join(TEX, 'wn_scan.json')))); t0 = time.time()
K.ATLAS['signs'] = json.load(open(os.path.join(TEX, 'city_atlas.json')))['signs']; CARD.update({k: v for k, v in CD.items()})
OWN = dict(brick=2.5, stone=2.4, peel=2.6, chess=1.3, quarry=1.8, fquarry=1.8, brickw=2.5, fchess=1.3, fward=2., fstone=2.4, ftar=3., fsnow=1.64, snow=1.64, ice=1., plaster=2.6, boards=1.7, lino=2., rust=2., tar=3., ward=2.)
for T_ in (K.TILE, SI.TILE, TILE): T_.update(OWN)
MINE = set(OWN) | {'pane', 'cards', 'scan', 'lamp', 'sheet', 'night', 'figs'}
FOLD = dict(coat='paint', dark='paint', gloss='paint', enamel='paint', green='paint', rubber='paint', brass='metal', steel='metal', cloth='fabric', blanket='fabric', print='cards', frost='cards', decal='cards')
REG = ['one', 'w0', 'w1', 'w2', 'w3', 'w4', 'w5', 'plant', 'night', 'morning', 'fire', 'echo', 'ember']  # whose power a lamp's glass follows; same list in art_new.js
GR = LAY['grid']; GH = np.array(GR['h']).reshape(GR['nz'], GR['nx'])
def gy(x, z): u, v = np.clip((np.asarray(x, float) - GR['x0']) / GR['st'], 0, GR['nx'] - 1.001), np.clip((np.asarray(z, float) - GR['z0']) / GR['st'], 0, GR['nz'] - 1.001); i, j = u.astype(int), v.astype(int); f, g = u - i, v - j; return (GH[j, i] * (1 - f) + GH[j, i + 1] * f) * (1 - g) + (GH[j + 1, i] * (1 - f) + GH[j + 1, i + 1] * f) * g
SG.gy = gy; BRK, STN, PNT, IRN, SNW = '#d8c8c0', '#ece6da', '#c6c2b2', '#3b4143', '#ffffff'
def boxes(kind, y=None): return [b for b in LAY['boxes'] if b['kind'] == kind and (y is None or abs(b['y'] - y) < 3)]
def light(id): return next(l for l in LAY['lights'] if l['id'] == id)
def cd(M, c, w, card, rot=(0, 0, 0), h=None, tint='#ffffff', off=0., ao=1.): r = CD[card]; h = h or w * (r[3] - r[1]) / (r[2] - r[0]); return M.quad(c, w, h, 'cards', list(r), rot, tint, off, ao)
def card(M, side, plane, a, y, w, k, h=None, d=.004, roll=0., tint='#ffffff'): f = FACE[FC[side]]; return cd(M, wp(side, plane, a, y, d), w, k, (f[0], f[1], roll), h, tint)
def down(M, x, z, w, k, y, d=None, yaw=0, tint='#ffffff'): return cd(M, (x, y, z), w, k, (-P2, yaw, 0), d, tint)
def lampof(M, reg, fn, tint='#ffffff'):  # whatever fn draws into a mesh of its own shines with that region
    Q = Mesh('q'); fn(Q); c = np.sqrt(srgb(tint))
    for m, q in Q.parts.items():
        for t in q: P, N, U, C, ce, ao = t; M.parts.setdefault('lamp', []).append((P, N, np.tile([REG.index(reg) + .5, .5], (3, 1)), np.tile(c, (3, 1)) if np.ndim(C) == 2 else c, ce, 1.))
def ledge(M, a, b, n, d0, d1, t=.10, seed=0, step=.35, y=None, over=.03, mat='snow'):  # snow on a shelf that runs a -> b and is d0..d1 deep along n
    a, b, n = (np.array(v, float) for v in (a, b, n)); L_ = np.linalg.norm(b - a); k = max(2, int(L_ / step / (2.6 if LO else 1))); s = np.linspace(0, 1, k + 1); q = [(0, 1.05), (.35, 1.), (.72, .82), (.95, .42), (1.0, -.10)] if not LO else [(0, 1.), (.7, .82), (1., -.1)]
    G = []
    for u, h in q:
        row = []
        for i, w in enumerate(s): p = a + (b - a) * w; v = .62 + .76 * float(fb((p[0] + p[2]) * 1.3 + seed * 3.7, seed * 1.9 + p[1])); e = 1. if 0 < i < k else .55; row.append(p + n * (d0 + (d1 + over - d0) * u) + np.array([0, t * h * v * (e if h > 0 else 1), 0]))
        G.append(row)
    return grid(M, G, mat, SNW, lambda x: n * .3 + np.array([0, 1., 0]), ang=80)
def skirt(M, P, w=.35, h=.22, seed=0, step=.4, y=None):  # snow gathered round the foot of something: P = closed outline (x, z), anticlockwise from above or not
    P = [np.array(p, float) for p in P]; c = sum(P) / len(P); pts = []
    for a, b in zip(P, P[1:] + P[:1]): k = max(1, int(np.linalg.norm(b - a) / step / (2 if LO else 1))); pts += [a + (b - a) * i / k for i in range(k)]
    pts.append(pts[0]); G = [[], [], [], []]
    for p in pts:
        o = (p - c) / (np.linalg.norm(p - c) + 1e-6); v = .6 + .8 * float(fb(p[0] * 1.1 + seed, p[1] * 1.1))
        for j, (r, u) in enumerate(((-.04, 1.), (.25, .72), (.62, .28), (1.1, -.55))): q = p + o * w * r * v; g = float(gy(q[0], q[1])) if y is None else y; G[j].append((q[0], g + h * u * v - .01, q[1]))
    return grid(M, G, 'snow', SNW, lambda x: np.array([0, 1., 0]), ang=80)
def rect(x, z, hx, hz, yaw=0): c, s = np.cos(yaw), np.sin(yaw); return [(x + u * hx * c + v * hz * s, z - u * hx * s + v * hz * c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def plane(M, o, u, v, mat, tint='#ffffff', step=1.4, holes=(), at=None): return sheet(M, o, u, v, mat, tint, step * (2.2 if LO else 1), holes, at if at is not None else (o[0] + o[2], o[1]))
def out(n, S, cell=None):
    for M in S:
        for m in list(M.parts):
            to = FOLD.get(m)
            if to: k = len(M.parts.get(to, [])); M.parts.setdefault(to, []).extend(M.parts.pop(m)); A = getattr(M, 'ao', None); 
            if to and A is not None and m in A: a = np.ravel(A.pop(m)); h = np.ravel(A.get(to, np.zeros(0))); h = h if len(h) == 3 * k else np.ones(3 * k); A[to] = np.concatenate([h, a])
    if LO and cell:
        for M in S: c = cell.get(M.name, 0) if isinstance(cell, dict) else cell; k = sum(map(len, M.parts.values())); c and hasattr(M, 'ao') and thin(M, c); c and print('thin', M.name, k, sum(map(len, M.parts.values())))
    for M in S:
        for m, q in M.parts.items(): bad = [t for t in q if not (np.isfinite(t[0]).all() and np.isfinite(t[1]).all() and np.isfinite(t[2]).all())]; bad and print('BAD', M.name, m, len(bad), bad[0][0])
        if hasattr(M, 'ao'):
            for m, q in M.parts.items(): k = len(q); h = np.ravel(M.ao.get(m, np.zeros(0))); M.ao[m] = np.concatenate([h, np.array([[1.] * 3 if t[5] < 0 else [t[5]] * 3 for t in q[len(h) // 3:]]).ravel()]) if len(h) < 3 * k else h
        for k in list(M.parts):
            if k in MINE:
                M.parts['wn_' + k] = M.parts.pop(k)
                if hasattr(M, 'ao'): M.ao['wn_' + k] = M.ao.pop(k)
        print(M.name, sum(map(len, M.parts.values())), {k: len(v) for k, v in M.parts.items()})
    write_glb(os.path.join(MODELS, f'wn_{n}.glb.bin'), S); print('seconds', round(time.time() - t0))
# ---- things modelled for the same house in the prologue, taken over as they are: one function out of a script that would build its whole room when imported
_w = [(CD['white'][0] + CD['white'][2]) / 2, (CD['white'][1] + CD['white'][3]) / 2]; CARD.clear(); CARD.update(CD); CARD.update({k: _w * 2 for k in ('c_w', 'c_k', 'c_r', 'c_y')}); [CARD.setdefault(a, CD[b]) for a, b in (('hot', 'fill'), ('photo', 'kid0'), ('photo2', 'kid1'), ('photo4', 'kid2'))]
FOLD.update(lume='paint', opal='paint', leaf='cards', hair='fabric', out='snow', desk='paint', glass='paint', ember='paint', flame='paint')
def take(file, name, *subs, end=None, **ns):
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), file + '.py')).read(); a = s.index(f'def {name}('); q = s.find('\n', a); L = s[a:].split('\n'); out_ = [L[0]]
    for l in L[1:]:
        if l and not l[0].isspace(): break
        out_.append(l)
    t = '\n'.join(out_)
    if end: t = t[:t.index(end)] + 'return M'
    for x, y in subs: assert x in t, (name, x[:40]); t = t.replace(x, y)
    g = {**globals(), **ns}; exec(t, g); return g[name]
def cable(M, pts, r=.012, tint='#191a1c'): M.tube(fillet([np.array(p, float) for p in pts], .10, 4), r, 6, 'coat', tint)
def shade_(M, p, top, reg, r=.19, tint='#2f4a40', cord='#1c1e20', s=1.):  # enamel shade on a cord; the bulb follows its region
    x, y, z = p; M.cyl((x, y + .20, z), (x, top, z), .007, 5, 'dark', cord); M.lathe([(.055, -.03), (.055, 0)], 12, 'coat', '#c8c4b4', (x, top, z)); M.lathe([(r, 0), (r * 1.02, .012), (r * .95, .03), (r * .42, .13), (.038, .18), (.032, .24), (.012, .25)], 22, 'coat', tint, (x, y, z), capb=False); M.lathe([(r * .98, .004), (r * .92, .03), (r * .39, .122), (.03, .17)][::-1], 22, 'coat', '#d9d6c8', (x, y, z), capb=False, capt=False)
    lampof(M, reg, lambda q: q.lathe([(.002, -.030), (.026, -.018), (.036, .008), (.030, .038), (.016, .075)], 10, 'coat', '#ffffff', (x, y + .02, z), capt=False), '#ffdcae')
def globe(M, p, top, reg, r=.155):  # schoolhouse globe on a rod, as forty years ago; browner
    x, y, z = p; lampof(M, reg, lambda q: q.lathe([(.045, -.98 * r), (.55 * r, -.86 * r), (.88 * r, -.5 * r), (r, -.05 * r), (.95 * r, .35 * r), (.70 * r, .72 * r), (.42 * r, .90 * r)], 24, 'coat', '#ffffff', (x, y, z), ang=80, capt=False), '#c9a877'); M.lathe([(.42 * r, .86 * r), (.52 * r, .93 * r), (.50 * r, 1.12 * r), (.2 * r, 1.32 * r), (.012, 1.4 * r)], 18, 'steel', '#7a6238', p, ang=50); M.cyl((x, y + 1.3 * r, z), (x, top - .03, z), .009, 8, 'steel', '#7a6238'); M.lathe([(.055, -.035), (.06, -.02), (.05, 0)], 16, 'steel', '#7a6238', (x, top, z), capt=False)
def shell_(M, side, plane_, a0, a1, y, h, holes=(), mat='peel', half=.15, skirt_=True, tint='#ffffff', step=.9):  # painted wall from a floor at height y; holes in room heights
    wall(M, side, plane_, a0, a1, y + h, [(p, q, c + y, d + y) for p, q, c, d in holes], mat, tint, y, half, step, reveal=False)
    for p, q, c, d in holes:
        w = lambda a, v, z: wp(side, plane_, a, v + y, -z); mid = np.array(w((p + q) / 2, (c + d) / 2, half / 2)); to = lambda x: mid - x
        for A in ([[w(p, v, z) for z in (0, half)] for v in np.linspace(c, d, 4)], [[w(q, v, z) for z in (0, half)] for v in np.linspace(c, d, 4)], [[w(a, d, z) for z in (0, half)] for a in (p, q)]) + (([[w(a, c, z) for z in (0, half)] for a in (p, q)],) if c > .05 else ()): grid(M, A, mat, tint, to)
    if skirt_:
        c = a0
        for p, q in sorted([(p, q) for p, q, u, _ in holes if u < .1]) + [(a1, a1)]:
            if p > c + .03: grid(M, [[wp(side, plane_, a, y + v, d) for a in np.linspace(c, p, max(2, int((p - c) / 1.2) + 2))] for v, d in ((.004, .04), (.02, .022), (.11, .016), (.13, .0))], 'coat', '#2a2f2b', AX[side][1], ang=80)
            c = q
def dframe(M, side, plane_, a, b, y, h, w=.09, d=.03, tint='#8f8a78', half=.15):  # steel or wood casing round a doorway, both edges of it
    for p, q, c, e in ((a - w, a, 0, h + w), (b, b + w, 0, h + w), (a, b, h, h + w)): onwall(M, side, plane_, p, q, y + c, y + e, 0, d, 'coat', tint, .006)
def landing(M, F, at, yaw, w, d, h=3.):  # a stair landing with one door. Local: the door in the wall at z 0, room behind it down to z -d. Built twice of each, the same to the last nail
    Q, G = Mesh('q'), Mesh('g'); a = w / 2; y0 = at[1]; D = [(-.9, .9, 0, 2.3)]
    q = lambda m: (m.merge if False else None)
    for s, p, u, v, ho in (('s', 0., -a, a, D), ('n', -d, -a, a, []), ('w', -a, -d, 0., []), ('e', a, -d, 0., [])): shell_(Q, s, p, u, v, 0., h, ho, 'peel', .10)
    fl(G, -a, a, -d, 0, 0, 'fchess', '#ffffff', .5); fl(G, -.9, .9, 0, .16, .001, 'fchess', '#ffffff', 1.); ceil(Q, -a, a, -d, 0, h, 'plaster', '#c4beb0', 1.2)
    dframe(Q, 's', 0., -.9, .9, 0., 2.3, .10, .03, '#5d6a5c'); globe(Q, (0, 2.62, -d / 2), h, 'one', .14)
    # the flight itself is walled up behind a folding grille: steps go up into rubble and ice
    Q.b2((-1.2, .0, -d + .005), (1.2, 2.3, -d + .02), 'coat', '#0b0c0d', 0); n = 11 if not LO else 7
    for k in range(6): Q.b2((-1.18, .0, -d + .02 + .0), (1.18, .19 * (k + 1), -d + .20 - .028 * k), 'stone', ('#8d877a', '#7d776b')[k % 2], .006)
    for k in range(n): x = -1.15 + 2.3 * k / (n - 1); Q.strut((x, .02, -d + .26), (x, 2.28, -d + .26), .022, .03, 'coat', '#4a4e4c')
    for k in range(n - 1): x = -1.15 + 2.3 * k / (n - 1); e = 2.3 / (n - 1); [Q.strut((x, y, -d + .275), (x + e, y + .44, -d + .275), .012, .02, 'coat', '#5a5e5a') for y in ((.12, .94, 1.74) if not LO else (.5, 1.5))]; [Q.strut((x + e, y, -d + .29), (x, y + .44, -d + .29), .012, .02, 'coat', '#5a5e5a') for y in ((.12, .94, 1.74) if not LO else (.5, 1.5))]
    Q.b2((-1.26, 0, -d), (-1.16, 2.4, -d + .32), 'coat', '#5d6a5c', .01); Q.b2((1.16, 0, -d), (1.26, 2.4, -d + .32), 'coat', '#5d6a5c', .01); Q.b2((-1.26, 2.3, -d), (1.26, 2.42, -d + .32), 'coat', '#5d6a5c', .01); chain_ = [(-.12, 1.10, -d + .32), (0, 1.02, -d + .33), (.12, 1.10, -d + .32)]; Q.tube(chain_, .014, 6, 'steel', '#8a8478'); Q.b2((-.035, .93, -d + .31), (.035, 1.02, -d + .34), 'steel', '#a5824a', .006)
    for s, sg in (('w', 1), ('e', -1)):  # oak rail along both sides, hydrant cabinet, radiator
        p = -a if s == 'w' else a; Q.tube([wp(s, p, -.35, .92, .07), wp(s, p, -d + .55, .92, .07)], .024, 9, 'wood', '#7a5434'); [Q.tube([wp(s, p, z, .84, .0), wp(s, p, z, .84, .07), wp(s, p, z, .90, .07)], .009, 6, 'steel', '#7a6238') for z in np.linspace(-.6, -d + .8, 4)]
    x = a; onwall(Q, 'e', x, -d * .5 - .32, -d * .5 + .32, 1.25, 2.05, 0, .10, 'coat', '#8a2c24', .012); onwall(Q, 'e', x, -d * .5 - .26, -d * .5 + .26, 1.31, 1.99, .10, .106, 'coat', '#1b2024', 0); Q.lathe([(.19, 0), (.21, .02), (.21, .05), (.19, .07)], 20, 'fabric', '#a59a80', wp('e', x, -d * .5, 1.65, .085), (0, 0, P2)) if 0 else None
    radiator(Q, 'w', -a, -d * .5, 10, tint='#b4ae9c'); card(Q, 's', 0., -1.62, 1.62, .62, 'dir1', d=.006); card(Q, 'w', -a, -d * .5, 1.75, .42, 'post1', d=.006); card(Q, 'e', a, -d + .75, 1.7, .55, 'fire', d=.006)
    for k, (u, v, s, c) in enumerate(((.7, -1.3, 1.2, 'snowp'), (-1.2, -d + 1.1, 1.4, 'dustp'), (1.3, -d + .9, 1.2, 'rubble'))): down(Q, u, v, s, c, .004 + k * .0004, s, k * 1.3)
    for u, v in ((1.55, -d + .45), (-1.6, -d + .5)): [Q.box((u + .13 * k, .05 + .03 * (k % 2), v + .1 * (k % 2)), (.20, .09, .10), 'stone', '#8c8272', .01, (k * .3, k * 1.1, .2)) for k in range(3)]
    Q.bake(22 if not LO else 10, 1.2, 0., .28); M.merge(Q, at, yaw); F.merge(G, at, yaw)
    for T_, S_ in ((M, Q),):  # AO was baked in the small room: hand it over triangle by triangle
        for m, q in S_.parts.items(): n = len(q); A = np.ravel(S_.ao[m]).reshape(n, 3).mean(1); L_ = T_.parts[m]; [L_.__setitem__(len(L_) - n + i, (*L_[len(L_) - n + i][:5], float(A[i]))) for i in range(n)]
def aofloor(F, others, rays=20, dist=1.3, floor=.30):  # floors take their shade from everything that stands on them
    T = [t[0] for M in others for m, q in M.parts.items() if m not in ('cards', 'print', 'decal', 'frost', 'lamp') and not m.startswith('f') or m == 'fabric' for t in q if len(t)] if 0 else [t[0] for M in others for m, q in M.parts.items() if m not in ('cards', 'print', 'decal', 'frost', 'lamp') for t in q]
    V = np.concatenate(T); bvh = K.BVHTree.FromPolygons([tuple(v) for v in V], [(i, i + 1, i + 2) for i in range(0, len(V), 3)]); i = np.arange(rays) + .5; ph = i * 2.399963; ct = np.sqrt(1 - i / rays); st = np.sqrt(1 - ct ** 2); D = np.stack([st * np.cos(ph), ct, st * np.sin(ph)], 1); memo = {}; F.ao = {}
    for m, q in F.parts.items():
        A = np.ones((len(q), 3))
        for t, tr in enumerate(q):
            for j in range(3):
                p = tr[0][j]; key = tuple(np.round(p, 2))
                if key not in memo: c = tr[4]; o = K.Vector(p + (c - p) * .04 + (0, .012, 0)); s = sum((1 - r[3] / dist) ** .8 for r in (bvh.ray_cast(o, K.Vector(d), dist) for d in D) if r[0] is not None); memo[key] = max(floor, 1 - s / rays)
                A[t, j] = memo[key]
        F.ao[m] = A
def heap(M, x, z, r, h, seed, y0, mat='snow', flat=None): # a little drift on the floor; flat = (nx, nz, plane): cut off at a wall
    G = []
    for v in (.001, .3, .6, .85, 1.):
        row = []
        for a in np.linspace(0, 2 * np.pi, 17 if not LO else 9): px, pz = x + r * v * math.cos(a), z + r * v * math.sin(a) * .8; pz = min(pz, flat) if flat is not None else pz; row.append((px, y0 + h * (1 - v ** 1.5) * (.6 + .6 * float(fb(seed + math.cos(a) + v, math.sin(a) * 2))) - (.01 if v > .98 else 0), pz))
        G.append(row)
    return grid(M, G, mat, SNW, (0, 1, 0), ang=80)
def lift_dead(B, S, side, plane_, z, y0, k=0): # elevator front that has not moved since; local along the wall
    ow = lambda M, a, b, c, d, e, f, m, t, bv=.006: onwall(M, side, plane_, a, b, y0 + c, y0 + d, e, f, m, t, bv)
    for a, c in ((-1.10, -.88), (.88, 1.10)): ow(S, z + a, z + c, 0, 2.42, 0, .31, 'stone', '#a39a88', .02)
    ow(S, z - 1.10, z + 1.10, 2.28, 2.62, 0, .31, 'stone', '#a39a88', .02); ow(S, z - 1.16, z + 1.16, 2.62, 2.70, 0, .37, 'stone', '#b0a896', .02); ow(B, z - .88, z + .88, 0, 2.28, 0, .19, 'coat', '#060606', 0)
    for s in (-1, 1): a, c = sorted((z + s * (.004 + (.10 if k and s > 0 else 0)), z + s * .88)); ow(B, a, c, 0, 2.28, .19, .22, 'steel', '#7c6640'); [ow(B, a + .10, c - .10, p, q, .218, .232, 'steel', '#94794a', .008) for p, q in ((.18, .72), (.80, 1.5), (1.58, 2.14))]
    f = FACE[FC[side]]; card(B, side, plane_, z + .1, y0 + 1.42, .40, 'ooo', d=.236, roll=.05 - k * .14); cd(B, wp(side, plane_, z, y0 + 2.45, .315), .30, 'dial', (f[0], f[1], 0)); ow(B, z + 1.22, z + 1.34, 1.05, 1.30, 0, .02, 'steel', '#8a7044', .004)
def pic_(M, side, plane_, a, y, w, k, roll=0.): # card on a sheet with thickness
    r_ = CD[k]; h = w * (r_[3] - r_[1]) / (r_[2] - r_[0]); card(M, side, plane_, a, y, w, k, d=.010, roll=roll); onwall(M, side, plane_, a - w / 2 + .012, a + w / 2 - .012, y - h / 2 + .012, y + h / 2 - .012, 0, .007, 'coat', '#8a8474', 0)
