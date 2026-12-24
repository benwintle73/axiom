# Modelling helpers for St Columb's Hospital on top of si_lib. World coordinates, uv in metres / TILE. Everything is looked at from 1.15 m.
# run: node tools/blender/mc_dump.mjs /tmp/l0.json; /opt/bl/v/bin/python tools/blender/mc_x.py /tmp/l0.json   and again with LO=1 for phones
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import si_lib as SI, in_lib as L, in_kit as K
from si_lib import *
J_ = json.load(open(os.path.join(TEX, 'mc_atlas.json'))); D_ = K.ATLAS['decals']; D_.clear(); D_.update(J_['decals']); CARD = D_
TILE.update(wall=2.4, ceil=2.4, lino=2., brick=1.05, qtile=1.2, wtile=1.2, green=1.6, enamel=1.6, pfloor=2.4, brass=1.6, blanket=.8, print=1., opal=1., lume=1., tv=1., order=1., ember=1., out=1., needle=1., dial=1.); LAY = L.LAYOUT; LO = K.LO; P2 = np.pi / 2
CREAM, PALE, TEAL, DKG, WOOD, OAK, STEEL, IRON, BRASS, SHEET, RED, BLK = '#e9e2cc', '#f1eee4', '#7fa39a', '#2a3a30', '#6b452a', '#a87c50', '#b9c0c2', '#4a5054', '#c79a4e', '#e9e7df', '#a8322a', '#15171a'
def out(n, S): write_glb(os.path.join(MODELS, f'mc_{n}.glb.bin'), S)
def bxs(kind): return [b for b in LAY['boxes'] if b['kind'] == kind]
def grid(M, G, mat, tint, to, UV=None, ang=60, ao=None):  # grid of points [j][i] that faces `to` (direction, or function of the point)
    G = np.array(G, float); m, n = G.shape[:2]; V = G.reshape(-1, 3); F, U = [], []; T = TILE.get(mat, 1.); k = np.zeros(3)
    if UV is None: a = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); b = np.concatenate([np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)], 0); UV = np.stack([a, b], -1) / T
    UV = np.asarray(UV, float)
    for a, b in (((m - 1) // 2, (n - 1) // 2), (0, 0), (m - 2, n - 2)):
        k = np.cross(G[a, b + 1] - G[a, b], G[a + 1, b] - G[a, b])
        if np.linalg.norm(k) > 1e-7: break
    flip = k @ np.array(to(G[a, b]) if callable(to) else to, float) < 0
    for j in range(m - 1):
        for i in range(n - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; q = q[::-1] if flip else q; p = [G[a] for a in q]
            if np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[1])) < 1e-7: continue
            F.append([a * n + b for a, b in q]); U.append([tuple(UV[a]) for a in q])
    return M.add(V, F, mat, tint, uv=U, ang=ang, ao=ao)
def face(M, side, plane, a0, a1, h, holes=(), half=.15, y0=0., mat='wall', skirt=True, step=.8, rail=None):
    """one painted wall with its openings, coved lino skirting. The paint (green gloss below, white above) is in the material, by height"""
    wall(M, side, plane, a0, a1, h, holes, mat, '#ffffff', y0, half, step, reveal=False); [rev(M, side, plane, q, half) for q in holes]
    if skirt and y0 < .05:
        c = a0
        for p, q in sorted([(p, q) for p, q, y, _ in holes if y < .1]) + [(a1, a1)]:
            if p > c + .03: G = [[wp(side, plane, a, y, d) for a in np.linspace(c, p, max(2, int((p - c) / 1.2) + 2))] for y, d in ((.012, .045), (.022, .022), (.05, .010), (.13, .009), (.134, .0))]; grid(M, G, 'coat', '#27332b', AX[side][1], ang=80)
            c = q
def rev(M, side, plane, hole, half):  # plaster turned into the opening
    p, q, c, d = hole; w = lambda a, y, z: wp(side, plane, a, y, -z); mid = np.array(w((p + q) / 2, (c + d) / 2, half / 2)); to = lambda x: mid - x
    for A in ([[w(p, y, z) for z in (0, half)] for y in np.linspace(c, d, 4)], [[w(q, y, z) for z in (0, half)] for y in np.linspace(c, d, 4)], [[w(a, d, z) for z in (0, half)] for a in (p, q)]): grid(M, A, 'wall', '#ffffff', to)
    if c > .05: grid(M, [[w(a, c, z) for z in (0, half)] for a in (p, q)], 'wall', '#ffffff', to)
def sash(M, side, plane, a, b, y0, y1, half=.15, seed=0, snow=True):  # tall sash window: box frame, two sashes with bars, stone sill, frost, and snow lying outside
    P = lambda p, q, c, d, e0=.06, e1=.10, t=PALE: onwall(M, side, plane, p, q, c, d, -e1, -e0, 'coat', t, .004); f = FACE[FC[side]]; m = (y0 + y1) / 2 + .06; c = (a + b) / 2
    for p, q in ((a, a + .05), (b - .05, b)): P(p, q, y0, y1, .035, .13)
    P(a, b, y1 - .05, y1, .035, .13); P(a, b, y0, y0 + .035, .035, .13)
    for (u0, u1, e) in ((y0 + .035, m + .02, .055), (m - .02, y1 - .05, .085)):
        P(a + .05, b - .05, u0, u0 + .045, e, e + .032); P(a + .05, b - .05, u1 - .04, u1, e, e + .032); P(a + .05, a + .09, u0, u1, e, e + .032); P(b - .09, b - .05, u0, u1, e, e + .032); P(c - .011, c + .011, u0, u1, e + .004, e + .028); v = (u0 + u1) / 2; P(a + .05, b - .05, v - .011, v + .011, e + .004, e + .028)
        M.quad(wp(side, plane, c, v, -e - .016), b - a - .12, u1 - u0 - .04, 'glass', [0, 0, 1, 1], f, ao=1.)
        r = CARD['frost']; [M.quad(wp(side, plane, c + s * (b - a - .1) / 4, w, -e - .012), (b - a - .13) / 2, (u1 - u0 - .05) / 2, 'frost', [r[0], r[1], r[2], r[3]] if (s > 0) ^ ((seed + i) % 2 == 0) else [r[2], r[1], r[0], r[3]], f, ao=1.) for s in (-1, 1) for i, w in enumerate(((u0 + v) / 2, (v + u1) / 2)) if i == 0 or (seed + int(s)) % 3]
    onwall(M, side, plane, c - .05, c + .05, m + .02, m + .035, -.052, -.03, 'brass', BRASS, .003); [onwall(M, side, plane, c + s * .24 - .03, c + s * .24 + .03, y0 + .075, y0 + .09, -.05, -.02, 'brass', BRASS, .003) for s in (-1, 1)]
    onwall(M, side, plane, a - .06, b + .06, y0 - .045, y0, -half, .06, 'wood', '#cfc4aa', .010)
    for p, q in ((a - .085, a), (b, b + .085)): onwall(M, side, plane, p, q, y0, y1 + .08, 0, .02, 'coat', PALE, .005)
    onwall(M, side, plane, a - .105, b + .105, y1, y1 + .11, 0, .03, 'coat', PALE, .006)
    if snow: n = 7; grid(M, [[wp(side, plane, a + (b - a) * i / n, y0 + .02 + z[1] * (.7 + .3 * math.sin(i * 1.9 + seed)), z[0]) for i in range(n + 1)] for z in ((-.13, .075), (-.18, .10), (-.25, .06), (-.27, -.05))], 'out', '#cfdcf2', (0, 1, 0), ao=1.)
def opal(M, x, y, z, top, r=.155, k=0., chain_=False):  # schoolhouse globe on a rod. k: its own number, so that they do not all strike at once
    V = Mesh('v'); V.lathe([(.045, -.98 * r), (.55 * r, -.86 * r), (.88 * r, -.5 * r), (r, -.05 * r), (.95 * r, .35 * r), (.70 * r, .72 * r), (.42 * r, .90 * r)], 24, 'opal', '#%02x%02x%02x' % ((int(255 * k),) * 3), (x, y, z), ang=80, ao=1., capt=False); M.merge(V)
    M.lathe([(.42 * r, .86 * r), (.52 * r, .93 * r), (.50 * r, 1.12 * r), (.2 * r, 1.32 * r), (.012, 1.4 * r)], 18, 'brass', BRASS, (x, y, z), ang=50); M.cyl((x, y + 1.3 * r, z), (x, top - .03, z), .009, 8, 'brass', BRASS); M.lathe([(.055, -.035), (.06, -.02), (.05, 0)], 16, 'brass', BRASS, (x, top, z), capt=False)
def radiator(M, side, plane, a, n=12, h=.68, y=.10, tint=CREAM):  # cast iron, three columns deep, feet, valve and pipe
    w = .062; a0 = a - n * w / 2
    for i in range(n):
        c = a0 + (i + .5) * w
        for d in ((.055, .105, .155) if not LO else (.105,)):
            r = .019 if not LO else .05; M.tube([wp(side, plane, c, y + .05, d), wp(side, plane, c, y + h - .05, d)], r, 7, 'enamel', tint, caps=False)
        for yy in (y + .045, y + h - .045): G = Mesh('g'); G.box((0, 0, 0), (.058, .062, .15) if side in 'ns' else (.15, .062, .058), 'enamel', tint, .02, seg=2); M.merge(G, wp(side, plane, c, yy, .105))
    for i in (0, n - 1): c = a0 + (i + .5) * w; [onwall(M, side, plane, c - .02, c + .02, 0, y + .03, d - .015, d + .015, 'enamel', tint, .006) for d in (.055, .155)]
    e = a0 - .03; M.tube([wp(side, plane, e + .04, y + .05, .105), wp(side, plane, e - .05, y + .05, .105), wp(side, plane, e - .05, 0, .105)], .013, 8, 'brass', '#b08a52'); M.lathe([(.022, 0), (.026, .02), (.018, .05), (.02, .055), (.02, .075), (.004, .08)], 10, 'dark', BLK, wp(side, plane, e - .05, y + .06, .105))
def plate_(M, side, plane, a, y, h, card, d=.004, back=True, roll=0.):  # picture, plate or paper on a wall, with thickness
    w = asp(card, h); back and onwall(M, side, plane, a - w / 2 + .002, a + w / 2 - .002, y - h / 2 + .002, y + h / 2 - .002, 0, d, 'brass' if card.startswith('b_') else 'coat', BRASS if card.startswith('b_') else '#d8d4c8', 0); f = FACE[FC[side]]; M.quad(wp(side, plane, a, y, d + .0015), w, h, 'print', CARD[card], (f[0], f[1], roll), '#ffffff', 0); return w
def framed(M, side, plane, a, y, h, card, tint=WOOD, w=.03): W = asp(card, h); plate_(M, side, plane, a, y, h, card, .008); [onwall(M, side, plane, p, q, c, d, 0, .022, 'wood', tint, .005) for p, q, c, d in ((a - W / 2 - w, a + W / 2 + w, y + h / 2, y + h / 2 + w), (a - W / 2 - w, a + W / 2 + w, y - h / 2 - w, y - h / 2), (a - W / 2 - w, a - W / 2, y - h / 2, y + h / 2), (a + W / 2, a + W / 2 + w, y - h / 2, y + h / 2))]
def exitbox(M, x, y, z, yaw=0, top=None, both=True):  # green glass box with the running man
    B = Mesh('b'); B.box((0, 0, 0), (.46, .19, .07), 'coat', '#c9ccc6', .008); r = CARD['exit']
    for s in ((1, -1) if both else (1,)): B.quad((0, 0, s * .0365), .43, .158, 'lume', r, (0, 0 if s > 0 else np.pi, 0), '#c4ffd8', ao=1.)
    top and [B.cyl((q, .09, 0), (q, top - y, 0), .005, 6, 'steel', STEEL) for q in (-.17, .17)]; M.merge(B, (x, y, z), yaw)
def lagged(M, P, r=.07, tint='#cfcabb', bands=True):  # pipe in painted cloth, tin bands
    P = np.array(P, float); M.tube(P, r, 12, 'cloth', tint, caps=False)
    if bands and not LO:
        for a, b in zip(P[:-1], P[1:]):
            n = int(np.linalg.norm(b - a) / 1.3); [M.cyl(a + (b - a) * (i + .5) / n - (b - a) / np.linalg.norm(b - a) * .02, a + (b - a) * (i + .5) / n + (b - a) / np.linalg.norm(b - a) * .02, r + .004, 12, 'steel', STEEL) for i in range(n)]
def caster(M, x, z, r=.05, y=0., yaw=0): R = Rm((0, yaw, 0)) @ np.array([.018, 0, 0]); M.cyl((x - R[0], y + r, z - R[2]), (x + R[0], y + r, z + R[2]), r, 14, 'dark', '#1c1d1f', .008); M.box((x, y + r * 1.25, z), (.05, r * 1.7, .035), 'steel', STEEL, .006, (0, yaw, 0))
def drip(M, x, z, yaw=0, bag=True):  # stand with a bag of water in it
    [M.strut((x, .07, z), (x + .24 * math.cos(yaw + i * 1.2566), .06, z + .24 * math.sin(yaw + i * 1.2566)), .022, .018, 'steel', STEEL) for i in range(5)]; [caster(M, x + .24 * math.cos(yaw + i * 1.2566), z + .24 * math.sin(yaw + i * 1.2566), .028) for i in range(5)]; M.cyl((x, .06, z), (x, 1.95, z), .011, 10, 'steel', STEEL); M.tube([(x - .12, 1.98, z), (x - .10, 1.92, z), (x, 1.95, z), (x + .10, 1.92, z), (x + .12, 1.98, z)], .006, 6, 'steel', STEEL)
    if bag: loft(M, [((x + .11, 1.90 - t * .26, z), a, b) for t, a, b in ((0, .03, .006), (.08, .055, .016), (.5, .06, .026), (.9, .056, .024), (1, .02, .008))], 'gloss', '#dfe8ea', 12); M.tube([(x + .11, 1.64, z), (x + .11, 1.5, z), (x + .05, 1.2, z + .05), (x + .02, .95, z + .08)], .004, 5, 'gloss', '#dfe8ea')
def tub_flowers(M, x, y, z, s=1.): jar(M, x, y, z, '#a9c4c0', .035 * s, .13 * s); r = np.random.default_rng(int(abs(x * 77 + z * 31))); [(M.tube([(x, y + .1 * s, z), (x + a * .5, y + .22 * s, z + b * .5), (x + a, y + h, z + b)], .003, 4, 'coat', '#4d6b40', caps=False), M.lathe([(.004, -.01), (.022 * s, .0), (.026 * s, .012), (.012 * s, .022), (.002, .024)], 8, 'coat', c, (x + a, y + h, z + b))) for a, b, h, c in ((r.uniform(-.07, .07) * s, r.uniform(-.07, .07) * s, r.uniform(.24, .32) * s, ('#c8503e', '#d9a93c', '#d8d4cc', '#b06a8c')[i % 4]) for i in range(6))]
