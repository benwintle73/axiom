# Modelling helpers for the Terminus on top of si_lib: vaults, arches, moon lamps, letters. World coordinates, uv in metres / TILE.
# run: node tools/blender/mt_dump.mjs /tmp/l3.json; /opt/bl/v/bin/python tools/blender/mt_x.py /tmp/l3.json   and again with LO=1 for phones
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import si_lib as SI, in_lib as L, in_kit as K
from si_lib import *
J_ = json.load(open(os.path.join(TEX, 'mt_atlas.json'))); K.ATLAS['decals'].clear(); K.ATLAS['decals'].update(J_['decals']); CARD = K.ATLAS['decals']; NAMES = J_['names']
TILE.update(verd=2.4, bronze=1.6, bed=2.4, floor=2.4, wash=.8, lume=1., globe=1., fan=1., dial=1., sky=1., nave=1.); LAY = L.LAYOUT; LO = K.LO
PALE, PALE2, VERD, GREEN, BRZ, IVORY = '#d9cfb8', '#c9bea4', '#123f33', '#0f5240', '#b07c3a', '#e6dcc2'
def out(n, S): write_glb(os.path.join(MODELS, f'mt_{n}.glb.bin'), S)
def places(n, P): LO or open(os.path.join(MODELS, f'mt_{n}.json'), 'w').write(json.dumps(P, separators=(',', ':')))
def bxs(kind, z=(-99, -13)): return [b for b in LAY['boxes'] if b['kind'] == kind and z[0] <= b['z'] <= z[1]]
LAMPS = []  # [x, y, z, reach, strength, channel 0 hall 1 A 2 B 3 C 4 lived in 5 always] : soft light worked out per vertex when the level loads
NAVE = [(-30, -24.6, .9), (-24.6, -5, 2.6), (-5, 15.4, 2.6), (15.4, 22.6, 1.1), (22.6, 30, 1.1)]
def hn(x):  # height of the long vaults
    for a, b, r in NAVE:
        if x <= b + 1e-6: return 8 + r * (1 - ((x - (a + b) / 2) / ((b - a) / 2)) ** 2)
    return 8.
hz = lambda z: 8 + 3.6 * (1 - ((z + 25) / 11) ** 2)  # height of the hall's vault
zc = lambda x, s=1: -25 - s * 11 * math.sqrt(max(0, 1 - (hn(x) - 8) / 3.6))  # where the two meet
def chan(x, z): return 0 if z > -30 else 1 if x < -12.5 else 2 if x < 9.9 else 3
def surf(M, G, mat, tint, UV=None, flip=False, ang=60, ao=None):  # grid of points [j][i]; normal = du x dv
    G = np.array(G, float); m, n = G.shape[:2]; V = G.reshape(-1, 3); F, U = [], []; T = TILE.get(mat, 1.)
    if UV is None: a = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); b = np.concatenate([np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)], 0); UV = np.stack([a, b], -1) / T
    UV = np.asarray(UV, float)
    for j in range(m - 1):
        for i in range(n - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; q = q[::-1] if flip else q; p = [G[a] for a in q]
            if np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[1])) < 1e-7: continue
            F.append([a * n + b for a, b in q]); U.append([tuple(UV[a]) for a in q])
    return M.add(V, F, mat, tint, uv=U, ang=ang, ao=ao)
def sf(M, G, mat, tint, to, UV=None, ang=60, ao=None):  # surf that faces `to`: a direction, or a function of the point
    G = np.array(G, float); j, i = (G.shape[0] - 1) // 2, (G.shape[1] - 1) // 2; n = np.zeros(3)
    for a, b in ((j, i), (0, 0), (G.shape[0] - 2, G.shape[1] - 2)):
        n = np.cross(G[a, b + 1] - G[a, b], G[a + 1, b] - G[a, b])
        if np.linalg.norm(n) > 1e-7: break
    d = np.array(to(G[a, b]) if callable(to) else to, float); return surf(M, G, mat, tint, UV, bool(n @ d < 0), ang, ao)
def band(M, P, side, w, depth, mat, tint, inn=(0, -1, 0), edge=None):  # a rib bent along points P: w across (direction side), standing `depth` out of the surface towards inn (direction, or function of the point)
    P = np.array(P, float); s = np.array(side, float); I = np.array([inn(p) for p in P] if callable(inn) else [inn] * len(P), float); I /= np.linalg.norm(I, axis=1, keepdims=True); a, b, c, d = P - s * w / 2, P - s * w / 2 + I * depth, P + s * w / 2 + I * depth, P + s * w / 2; k = len(P) // 2
    sf(M, [b, c], mat, tint, I[0]); sf(M, [a, b], mat, tint, -s); sf(M, [d, c], mat, tint, s)
    if edge: [M.tube(q, .032, 5, 'bronze', BRZ, caps=False) for q in (b, c)]
    return M
def globe(M, x, y, z, r, seg=20):  # a moon: milky glass, lit from inside. uv.x = 0 keeps the shader's region light
    pr = [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(.16, math.pi - .16, 11 if not LO else 7)]; n = seg if not LO else 12; V = [(q * math.cos(t), v, -q * math.sin(t)) for q, v in pr for t in np.arange(n) * 6.28319 / n]; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(pr) - 1) for j in range(n)]; F += [list(range(n))[::-1], list(range((len(pr) - 1) * n, len(pr) * n))]
    g = float(rng.uniform(.25, 1)); return M.add(np.array(V), F, 'globe', (g, g, g), (x, y, z), ang=80, uv=[[(.5, .5)] * len(f) for f in F], ao=1.)
def lume(M, c, d, tint, rot=(0, 0, 0), b=0): return M.box(c, d, 'lume', tint, b, rot, ao=1.)
def flame(M, c, d, tint='#ffb35c', rot=(0, 0, 0), b=0): return M.box(c, d, 'flame', tint, b, rot, ao=1.)
_F = {}
def letters(M, s, c, h, d=.05, face='s', mat='bronze', tint='#c8924a', font='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', tr=1.12):  # solid letters standing on a wall
    if s not in _F:
        cu = bpy.data.curves.new('t', 'FONT'); cu.font = bpy.data.fonts.load(font); cu.body = s; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 1.; cu.space_character = tr; cu.extrude = .5; cu.resolution_u = 3 if not LO else 1; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); V = np.array([v.co[:] for v in me.vertices]); F = [list(p.vertices) for p in me.polygons]; _F[s] = V, F; bpy.data.objects.remove(o)
    V, F = _F[s]; F = [f for f in F if not (V[f][:, 2].max() < -.49)]; k = h / .73; return M.add(V * (k, k, d) + (0, 0, d / 2), F, mat, tint, c, FACE[face], 30)
def shade(M, x, z, w, d, yaw=0, y=.012): return dec(M, (x, y, z), w, d, 'shade', 'u', yaw, 0)
def mark(M, x, z, w, d, card, yaw=0, y=.007, tint='#ffffff'): return dec(M, (x, y, z), w, d, card, 'u', yaw, 0, tint)
def ell(z0, z1, y0, rise, n): t = np.linspace(math.pi, 0, n + 1); return [((z0 + z1) / 2 + (z1 - z0) / 2 * math.cos(a), y0 + rise * math.sin(a)) for a in t]
def fan(M, side, plane, c, w, y0, top, d=.05, n=9, ch=0, rings=(.36, .68), at=lambda a, y: (a, y)):  # half-round window: glass sheet, bronze spokes and rings. top(a) = height of the arch at a (metres along the wall from c)
    R = lambda a, y, z=0.: np.array(wp(side, plane, c + a, y, z)); m = n * 6 if not LO else n * 2; T_ = np.linspace(math.pi, 0, m + 1); s = 1 if AX[side][0][0] + AX[side][0][2] > 0 else -1
    def rim(t):  # distance to the arch along direction t
        lo, hi = 0., w * 1.5
        for _ in range(26): mid = (lo + hi) / 2; a, y = mid * math.cos(t), mid * math.sin(t); (lo, hi) = (mid, hi) if abs(a) < w and y0 + y < top(a) else (lo, mid)
        return lo
    E = [rim(t) for t in T_]; hub = .10; k = [hub] + list(rings) + [1.]; P = lambda f, i, z: R(f * E[i] * math.cos(T_[i]), y0 + f * E[i] * math.sin(T_[i]), z); fs = np.linspace(hub, 1, 7 if not LO else 5)
    G = [[P(f, i, d * .4) for i in range(m + 1)] for f in fs]; UV = [[(i / m * n, f) for i in range(m + 1)] for f in fs]; sf(M, G, 'fan', '#ffffff', AX[side][1], UV, ao=1.)
    for f in k: M.tube([P(f, i, d) for i in range(m + 1)], .05 if f in (hub, 1.) else .028, 6, 'bronze', BRZ, caps=False)
    for i in range(n + 1): i = min(m, i * (m // n)); M.strut(P(hub, i, d), P(1, i, d), .045, .05, 'bronze', BRZ, up=AX[side][1])
    M.strut(R(-w - .1, y0, d), R(w + .1, y0, d), .10, .12, 'bronze', BRZ); return E
def bags2(M, b, seed=3):  # sandbags, cheaper than si_lib's
    global rng; H, lng, x = b['hy'] * 2, max(b['hx'], b['hz']), b['hx'] > b['hz']; th = min(b['hx'], b['hz']); S = Mesh('w'); r_ = np.random.default_rng(seed + abs(int(b['x'] * 7))); ro = 6; h = H / ro; T_ = ('#a08a5e', '#ac966a', '#8f7b54', '#9a8866'); S.b2((-lng + .12, 0, -th + .14), (lng - .12, H - .12, th - .14), 'cloth', '#5e5236', .04)
    for r in range(ro):
        n = max(2, round(lng * 2 / .54)); w = lng * 2 / n
        for q in ((-1, 1) if r < ro - 1 else (0,)):
            for i in range(n + (r % 2)): u_ = -lng + w * (i + (0 if r % 2 else .5)); a, c = max(-lng, u_ - w / 2), min(lng, u_ + w / 2); c - a > .1 and S.box(((a + c) / 2, h * (r + .5), q * (th - .17)), (c - a + .015, h * 1.18, .34 if r < ro - 1 else th * 1.6), 'cloth', T_[int(r_.integers(4))], .06 if not LO else .05, (r_.normal(0, .05), r_.normal(0, .05), r_.normal(0, .04)), ang=80)
    M.merge(S, (b['x'], 0, b['z']), b['yaw'] + (0 if x else P2)); shade(M, b['x'], b['z'], b['hx'] * 2.6, b['hz'] * 2.6)
Mesh.sw = lambda s, c, d, col, mat='lamp', rot=(0, 0, 0), b=0: s.box(c, d, 'flame', '#ffb35c', b, rot, ao=1.)
def lant(M, x, y, z, tint='#a33a2a', s=1., ch=4, reach=5., I=.8):  # storm lantern with its own light
    Q = Mesh('l'); n = 10 if not LO else 6; Q.lathe([(.075, 0), (.08, .02), (.075, .055), (.04, .07)], 14, 'coat', tint); Q.lathe([(.034, .07), (.052, .115), (.05, .165), (.034, .205)], 10, 'flame', '#ffb35c', capb=False, capt=False, ao=1.); Q.lathe([(.05, .205), (.055, .22), (.03, .25), (.028, .28), (.001, .285)], 12, 'coat', tint); [Q.tube([(a * .07, .04, 0), (a * .085, .12, 0), (a * .07, .22, 0), (a * .03, .255, 0)], .007, 5, 'coat', tint) for a in (-1, 1)]; Q.tube([(-.07, .21, 0), (-.075, .31, 0), (0, .37, 0), (.075, .31, 0), (.07, .21, 0)], .004, 4, 'steel', '#8a9090')
    for m in Q.parts: Q.parts[m] = [(p * s, n_, u_, c, q * s, o) for p, n_, u_, c, q, o in Q.parts[m]]
    M.merge(Q, (x, y, z), rng.random() * 3); LAMPS.append([x, y + .2, z, reach, I, ch])
def bulbs(M, a, b, sag, n, tint='#ffc06a', ch=4, r=.030, k=3):  # string of small warm lamps
    a, b = np.array(a, float), np.array(b, float); M.hang(a, b, sag, .007, 14 if not LO else 8, mat='dark', tint=INK)
    for i in range(n): t = (i + .5) / n; p = a + (b - a) * t; p[1] -= 4 * sag * t * (1 - t); M.cyl(p - (0, .035, 0), p, .013, 6, 'dark', INK); M.lathe([(.001, -.075), (r * .8, -.06), (r, -.035), (r * .5, .0)], 8 if not LO else 5, 'flame', tint, p - (0, .03, 0), ao=1.); i % k == 1 and LAMPS.append([*[round(float(v), 2) for v in p - (0, .1, 0)], 4.5, .5, ch])
def washing(M, a, b, items, sag=.14):  # line at y 3.6: items = [(position 0..1, width, drop, card or tint)]. it sways in the shader
    a, b = np.array(a, float), np.array(b, float); M.hang(a, b, sag, .006, 12, mat='cloth', tint='#d8d2c0'); L_ = np.linalg.norm(b - a); u = (b - a) / L_; nn = np.cross(u, (0, 1, 0))
    for t, w, h, c in items:
        card = c if c in CARD else None; k, m = (8, 5) if not LO else (4, 3); r = CARD[card] if card else (0, 0, w / .8, h / .8); ph = rng.random() * 6; G, UV = [], []
        for j in range(m + 1): f = 1 - j / m; G.append([a + (b - a) * (s := t + (i / k - .5) * w / L_) - (0, 4 * sag * s * (1 - s) + h * f, 0) + nn * f * .07 * math.sin(i / k * 7 + ph) for i in range(k + 1)]); UV.append([(r[0] + (r[2] - r[0]) * i / k, r[1] + (r[3] - r[1]) * j / m) for i in range(k + 1)])
        surf(M, G, 'washp' if card else 'wash', '#ffffff' if card else c, UV, ao=1., ang=80); [M.b2(*(lambda p: (p - .012, p + (.012, .035, .012)))(a + (b - a) * (t + q * w / L_ * .4) - (0, 4 * sag * t * (1 - t) + .01, 0)), 'wood', '#c9a878', 0) for q in (-1, 1)]
def shirt(M, a, b, t, tint, s=1., sag=.14): a, b = np.array(a, float), np.array(b, float); p = a + (b - a) * t; p[1] -= 4 * sag * t * (1 - t); u = (b - a) / np.linalg.norm(b - a); O = [(-.24, 0), (-.46, -.30), (-.34, -.40), (-.22, -.26), (-.22, -.72), (.22, -.72), (.22, -.26), (.34, -.40), (.46, -.30), (.24, 0), (.08, -.03), (-.08, -.03)]; V = [p + u * x * s + (0, y * s, 0) for x, y in O]; M.add(np.array(V), [[0, 1, 2, 3], [0, 3, 6, 9, 10, 11], [3, 4, 5, 6], [6, 7, 8, 9]], 'wash', tint, uv=[[(O[i][0], O[i][1]) for i in f] for f in ([0, 1, 2, 3], [0, 3, 6, 9, 10, 11], [3, 4, 5, 6], [6, 7, 8, 9])], ao=1.)
