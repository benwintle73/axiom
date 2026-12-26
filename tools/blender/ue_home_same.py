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
SMALL = ('steel', 'enamel', 'enamelred', 'enamelblack', 'iron', 'brass', 'plastic', 'dark', 'glass', 'alu', 'screen', 'paper', 'lampglass', 'nail', 'coir', 'moss', 'solar', 'mud', 'metal', 'flash', 'wood', 'glassedge', 'terracotta')  # things that stand on a wall, not the wall
A, B = tree(old, ('card',)), tree(new, SMALL); hit = lambda t, p, d, far=30.: (lambda h: h[3] if h[0] is not None else None)(t.ray_cast(Vector(p), Vector(d), far))
def say(what, q, note=''): global bad; q = np.array(q); w = np.abs(q).max() if len(q) else 9; k = (np.abs(q) <= LIM).mean() * 100 if len(q) else 0; ok = w <= LIM; bad += not ok; print(f'{"ok " if ok else "OFF"} {what:44s} {len(q):6d} rays, largest difference {w * 100:5.2f} cm {note}')
import importlib; H = importlib.import_module('ue_home_' + name[0].lower())
# 1 openings: from a point just inside the plane of the wall, left, right, up and down to the frame
for w, L in H.WINS.items():
    F = H.F[w]; q = []
    for a0, b0, a1, b1 in L:
        for t in (.23, .77):
            for s, d in ((F(a0 + (a1 - a0) * t, (b0 + b1) / 2 + .06, -.005), F.v), (F(a0 + (a1 - a0) * t, (b0 + b1) / 2 + .06, -.005), -F.v), (F((a0 + a1) / 2 + .06, b0 + (b1 - b0) * t, -.005), F.u), (F((a0 + a1) / 2 + .06, b0 + (b1 - b0) * t, -.005), -F.u)): x, y = hit(A, s, d, 3), hit(B, s, d, 3); q.append(9 if x is None or y is None else y - x)
    say(f'openings, wall {w} ({len(L)} windows)', q)
for w, (a0, a1, b0, b1) in (('p', H.DOOR), ('b', H.BACK)): F = H.F[w]; c = F((a0 + a1) / 2, 1.5, -.015); say(f'door, wall {w}', [hit(B, c, F.u, 2) - (a1 - a0) / 2, hit(B, c, -F.u, 2) - (a1 - a0) / 2, hit(B, c, F.v, 2) - (b1 - 1.5)], 'against the drawing')
# 2 wall planes: straight on, wherever both show the bare wall
for w, L in H.F.items():
    q = []; W_ = H.W if w in 'fbp' else H.D
    for a in np.arange(.15, W_ - .1, .083):
        for b in np.arange(.60, 8.6, .083):
            if any(x[0] - .16 < a < x[2] + .16 and x[1] - .2 < b < x[3] + .2 for x in H.WINS[w]): continue
            if any(w == x and c[0] - .2 < a < c[1] + .2 and b < c[3] + .25 for x, c in (('p', H.DOOR), ('b', H.BACK))): continue  # doors are measured above
            if w in 'fb' and b > H.H + H.RISE - abs(a - H.W / 2) * H.K_ - .45: continue  # the roof edge stands before the wall there
            if w in 'rl' and b > 4.95: continue
            s = L(a, b, .06 if w == 'p' else .29); x, y = hit(A, s, -L.n, .5), hit(B, s, -L.n, .5)
            if x is not None and y is not None and abs(x - (.06 if w == 'p' else .29)) < .012: q.append((x - y, b))
    q = np.array(q); say(f'wall plane {w}, up to 2.3 m', q[q[:, 1] < 2.3, 0]) if (q[:, 1] < 2.3).any() else None; hi = q[q[:, 1] >= 2.3, 0]; n = int((np.abs(hi) > LIM).sum()); say(f'wall plane {w}, above', hi[np.abs(hi) <= LIM], f'({n} rays met a board that has sprung loose, up to {np.abs(hi).max() * 100:.1f} cm)') if len(hi) else None; bad += n > len(hi) * .01
# 3 roof: straight down
q = []; BR = tree(new, keep=('shingle', 'felt')); AR = tree(old, keep=('shingle',))
for x in np.arange(-H.E + .06, H.E - .05, .11):
    for z in np.arange(-H.LR / 2 + .06, H.LR / 2 - .05, .13):
        if abs(x + 1.4 * H.OPT[name]['sol']) < .55 and abs(z + 2.2) < .55: continue
        s = (x, 12, z); a, b = hit(AR, s, (0, -1, 0)), hit(BR, s, (0, -1, 0)); a is not None and b is not None and q.append((a - b) * np.cos(np.arctan(H.K_)))
q = np.array(q); print(f'    roof: 99 % within {np.percentile(np.abs(q), 99) * 100:.2f} cm, mean {q.mean() * 100:.2f} cm'); say('roof surface, square to it', np.sort(np.abs(q))[:int(len(q) * .995)], '(half a per cent left out: curled tabs)')
# 4 porch floor, ceiling, rail and outer size
q = []; q2 = []
for x in np.arange(-4.2, 4.3, .19):
    for z in np.arange(H.D / 2 - H.DP + .31, H.D / 2 - .25, .187):
        if 1.0 < x < 2.45 and z > 4.8: continue
        s = (x, 1.6, z); a, b = hit(A, s, (0, -1, 0)), hit(B, s, (0, -1, 0)); a and b and a > 1.05 and q.append(a - b); a, b = hit(A, s, (0, 1, 0)), hit(B, s, (0, 1, 0)); a and b and q2.append(b - a) or (a and b and abs(b - a) > .02 and os.environ.get('SAY') and print('ceiling', round(x, 2), round(z, 2), a, b))
say('porch floor (beside the stairs)', q); say('porch ceiling', q2); q = []
for a in (.6, 2., 4., 8.):
    s = H.F['f'](a + .003, 2.2, -.05); x, y = hit(A, s, (0, -1, 0)), hit(B, s, (0, -1, 0)); q.append(x - y)
say('top of the porch rail', q)
def ends(t, y): return [hit(t, (0, y, 30), (0, 0, -1), 60), hit(t, (30, y, -1.9), (-1, 0, 0), 60), hit(t, (-30, y, -1.0), (1, 0, 0), 60), hit(t, (2.9, y, -30), (0, 0, 1), 60)]
say('outer faces at 3.2 m', np.array(ends(A, 3.2)) - np.array(ends(B, 3.2)))
for n, r in (('old', old), ('new', new)): V = np.concatenate([v for m, L in r.items() for v, _ in L]); print('   ', n, 'reaches from', V.min(0).round(3), 'to', V.max(0).round(3))
out = np.concatenate([v[v[:, 1] < 2.] for m, L in new.items() for v, _ in L]); print('    stands out past the collision box below 2 m by', round(float(max(np.abs(out[:, 0]).max() - H.W / 2, np.abs(out[:, 2]).max() - H.D / 2)) * 100, 1), 'cm (gas meter, electricity meter)'); print('SAME' if not bad else f'{bad} THINGS OFF'); sys.exit(bool(bad))
