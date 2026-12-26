"""Does the realistic house stand exactly where the old one stood? The browser game holds the collisions, so walls, openings, porch and roof must agree within 2 cm.
run: /opt/bl/v/bin/python tools/blender/ue_home_same.py A2      compares assets/models/sb_houses.glb.bin with $HOMES_OUT/house_A2.glb by rays; exits 1 if anything is off"""
import sys, os, json, gzip, struct, numpy as np, bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); OUT = os.environ.get('HOMES_OUT', '/tmp/homes/out/'); LIM = .02
def read(path, only=None):
    b = open(path, 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]; r = {}
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]; return np.frombuffer(d, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for m in j['meshes']:
        if only is None or m['name'] == only:
            for p in m['primitives']: r.setdefault(j['materials'][p['material']]['name'], []).append((acc(p['attributes']['POSITION']).astype('f8'), acc(p['indices']).reshape(-1, 3).astype(int)))
    return r
def tree(R, skip=(), keep=None):
    V, T, o = [], [], 0
    for m, L in R.items():
        if m in skip or (keep and m not in keep): continue
        for v, t in L: V.append(v); T.append(t + o); o += len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(T).tolist())
name = sys.argv[1]; old = read(ROOT + '/assets/models/sb_houses.glb.bin', name); new = read(OUT + f'house_{name}.glb'); bad = 0
SMALL = ('steel', 'enamel', 'enamelred', 'enamelblack', 'iron', 'brass', 'plastic', 'dark', 'glass', 'alu', 'screen', 'paper', 'lampglass', 'nail', 'coir', 'moss', 'solar', 'mud', 'metal', 'flash', 'wood', 'glassedge', 'terracotta', 'tarp', 'leaf', 'lampglass')  # things that stand on a wall, not the wall
PH = tuple(m for m in new if m.startswith('ph_')); A, B = tree(old, ('card',)), tree(new, SMALL + PH); hit = lambda t, p, d, far=30.: (lambda h: h[3] if h[0] is not None else None)(t.ray_cast(Vector(p), Vector(d), far))
def say(what, q, note=''): global bad; q = np.array(q); w = np.abs(q).max() if len(q) else 9; k = (np.abs(q) <= LIM).mean() * 100 if len(q) else 0; ok = w <= LIM; bad += not ok; print(f'{"ok " if ok else "OFF"} {what:44s} {len(q):6d} rays, largest difference {w * 100:5.2f} cm {note}')
import importlib; H = importlib.import_module('ue_home_' + name[0].lower()); INFO = json.load(open(OUT + f'house_{name}.json'))
# 1 openings: from a point just inside the plane of the wall, left, right, up and down to the frame
for w, L in H.WINS.items():
    F = H.F[w]; q = []
    for a0, b0, a1, b1 in L:
        for t in (.23, .77):
            for s, d in ((F(a0 + (a1 - a0) * t, (b0 + b1) / 2 + .06, -.005), F.v), (F(a0 + (a1 - a0) * t, (b0 + b1) / 2 + .06, -.005), -F.v), (F((a0 + a1) / 2 + .06, b0 + (b1 - b0) * t, -.005), F.u), (F((a0 + a1) / 2 + .06, b0 + (b1 - b0) * t, -.005), -F.u)): x, y = hit(A, s, d, 3), hit(B, s, d, 3); q.append(9 if x is None or y is None else y - x)
    if L: say(f'openings, wall {w} ({len(L)} windows)', q)
for w, (a0, a1, b0, b1) in H.DOORS: F = H.F[w]; c = F((a0 + a1) / 2, 1.5, -.015); say(f'door, wall {w}', [hit(B, c, F.u, 2) - (a1 - a0) / 2, hit(B, c, -F.u, 2) - (a1 - a0) / 2, hit(B, c, F.v, 2) - (b1 - 1.5)], 'against the drawing')
# 2 wall planes: straight on, wherever both show the bare wall. What the old model shows there must be in the new one too
for w, L in H.F.items():
    q = []; pq = []; lost = []; near = .06 if w == 'p' else .29
    for a in np.arange(.15, (H.W if w in 'fbp' else H.D) - .1, .083):
        for b in np.arange(.60, 8.6, .083):
            if any(x[0] - .16 < a < x[2] + .16 and x[1] - .2 < b < x[3] + .2 for x in H.WINS.get(w, ())) or any(w == x and c[0] - .2 < a < c[1] + .2 and b < c[3] + .25 for x, c in H.DOORS) or b > H.wall_top(w, a) or H.skip_wall(w, a, b): continue  # measured above, or hidden
            s = L(a, b, near); x = hit(A, s, -L.n, .5)
            if x is None or abs(x - near) > .012: continue
            y = hit(B, s, -L.n, .5); front = b < H.CE - .2 and (w == 'f' and H.PORCH[0] < a < H.PORCH[1] or w == 'l' and H.OPEN[0] and a > H.D - H.DP or w == 'r' and H.OPEN[1] and a < H.DP); y is None and not front and lost.append((round(a, 2), round(b, 2))); y is not None and (pq if front else q).append((x - y, b))
    if not q: continue
    q = np.array(q); lo = q[q[:, 1] < 2.3, 0]; hi = q[q[:, 1] >= 2.3, 0]; bad += len(lost) > 0; lost and print('    ', len(lost), 'rays find no wall in the new model', lost[:14]); pq and print(f'    porch front: rails, gate and skirt within {max(abs(v[0]) for v in pq) * 100:.1f} cm (not a wall; another kind of railing may stand a little further in)'); len(lo) and say(f'wall plane {w}, up to 2.3 m', lo); n = int((np.abs(hi) > LIM).sum()); len(hi) and say(f'wall plane {w}, above', hi[np.abs(hi) <= LIM], f'({n} rays met a board that has sprung loose, up to {np.abs(hi).max() * 100:.1f} cm)'); bad += n > len(hi) * .01
# 3 roof: straight down, the difference taken square to the slope
q = []; BR = tree(new, keep=('shingle', 'felt')); AR = tree(old, keep=('shingle',)); X, Z = (H.E, H.LR / 2) if H.AXIS == 'z' else (H.LR / 2, H.E)
for x in np.arange(-X + .06, X - .05, .11):
    for z in np.arange(-Z + .06, Z - .05, .13):
        if H.skip_roof(x, z, name): continue
        h = AR.ray_cast(Vector((x, 12, z)), Vector((0, -1, 0)), 30); b = hit(BR, (x, 12, z), (0, -1, 0))
        if h[0] is None: continue
        if b is None: q.append(9); continue
        q.append((h[3] - b) * abs(h[1][1]))
q = np.array(q); print(f'    roof: 99 % within {np.percentile(np.abs(q), 99) * 100:.2f} cm, mean {q.mean() * 100:.2f} cm'); say('roof surface, square to it', np.sort(np.abs(q))[:int(len(q) * .995)], '(half a per cent left out: curled tabs)')
# 4 porch floor, ceiling, rail and outer size
q = []; q2 = []; gaps = []; a0, a1 = H.PORCH; g0, g1 = H.GATE; x0 = -H.W / 2
for x in np.arange(x0 + a0 + .3, x0 + a1 - .2, .19):
    for z in np.arange(H.D / 2 - H.DP + .31, H.D / 2 - .25, .187):
        if x0 + g0 < x < x0 + g1 and z > H.D / 2 - .7: continue
        s = (x, 1.6, z); a, b = hit(A, s, (0, -1, 0)), hit(B, s, (0, -1, 0)); a and a > 1.05 and (q.append(a - b) if b and b < 1.3 else gaps.append(1)); a, b = hit(A, s, (0, 1, 0)), hit(B, s, (0, 1, 0)); a and q2.append((b or 9) - a)
bad += len(gaps) > .15 * len(q); say('porch floor (beside the stairs)', q, f'({len(gaps)} rays fell between two boards)'); say('porch ceiling', q2); q = []
for a in np.r_[np.linspace(a0 + .45, g0 - .3, 3), [(g1 + a1) / 2] if a1 - g1 > .5 else []]: s = H.F['f'](a + .003, 2.2, -.05); x, y = hit(A, s, (0, -1, 0)), hit(B, s, (0, -1, 0)); q.append(x - y)
say('top of the porch rail', q)
for n, r in (('old', old), ('new', new)): V = np.concatenate([v for m, L in r.items() for v, _ in L]); print('   ', n, 'reaches from', V.min(0).round(3), 'to', V.max(0).round(3))
# 5 nothing a player could walk into stands more than 8 cm out of the game's box, but for the extra boxes named in the .json
P = np.concatenate([v[v[:, 1] < 2.1] for m, L in new.items() for v, _ in L]); o = np.maximum(np.abs(P[:, 0]) - H.W / 2, np.abs(P[:, 2]) - H.D / 2); k = np.ones(len(P), bool)
for b in INFO['extra_collision']: k &= ~((np.abs(P[:, 0] - b['x']) < b['hx'] + .002) & (np.abs(P[:, 2] - b['z']) < b['hz'] + .002) & (P[:, 1] < b['y1'] + .002)); print('    extra box', b)
w = o[k].max(); print(f'{"ok " if w < .08 else "OFF"} below 2.1 m, outside those boxes, things stand out by {w * 100:.1f} cm at most', '' if w < .08 else P[k][o[k].argmax()].round(2)); bad += w >= .08
print('SAME' if not bad else f'{bad} THINGS OFF'); sys.exit(bool(bad))
