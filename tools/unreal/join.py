"""join.py DIR: every glTF thing in DIR (props.py) as one mesh standing on the ground; `modular_*` and sets give one mesh a piece. DIR/out/*.glb + out.json (materials with their pictures)"""
import sys, os, json, struct, numpy as np
D = sys.argv[1]; O = D + '/out'; os.makedirs(O, exist_ok=True); OUT = {}; SETS = ('modular_', 'wine_bottles', 'compost_bags', 'dry_branches')
CT = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; PAIR = ('metal_trash_can', 'fire_hydrant', 'exterior_aircon_unit', 'vintage_suitcase')  # a clean one and a worn one side by side
FIRE = {'platform_bottom': -.08, 'railing_bottom': .69, 'stairs': 2.4, 'platform_middle': 3.93, 'railing_middle': 4.64, 'platform_railing': 4.9}  # the kit comes pulled apart: these heights put it together
NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def mat(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.get('rotation', (0, 0, 0, 1)); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get('scale', (1, 1, 1))); M[:3, 3] = n.get('translation', (0, 0, 0)); return M
def write(f, prims):
    b = b''; V = []; A = []; P = []
    def add(a, t, tgt, mm=False):
        nonlocal b
        b += b'\0' * (-len(b) % 4); V.append({'buffer': 0, 'byteOffset': len(b), 'byteLength': a.nbytes, 'target': tgt}); b += a.tobytes(); A.append({'bufferView': len(V) - 1, 'componentType': 5126 if a.dtype == np.float32 else 5125, 'count': len(a), 'type': t, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if mm else {})}); return len(A) - 1
    for k, (v, n, u, t) in enumerate(prims): P.append({'attributes': {'POSITION': add(v.astype('f4'), 'VEC3', 34962, True), 'NORMAL': add(n.astype('f4'), 'VEC3', 34962), 'TEXCOORD_0': add(u.astype('f4'), 'VEC2', 34962)}, 'indices': add(t.astype('u4').ravel(), 'SCALAR', 34963), 'material': k})
    n = os.path.basename(f)[:-4]; J = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': n}], 'meshes': [{'name': n, 'primitives': P}], 'materials': [{'name': f'{n}_s{k}'} for k in range(len(prims))], 'buffers': [{'byteLength': len(b)}], 'bufferViews': V, 'accessors': A}).encode(); J += b' ' * (-len(J) % 4); b += b'\0' * (-len(b) % 4)
    open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(b)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(b), b'BIN\0') + b)
for name in sorted(os.listdir(D)):
    f = f'{D}/{name}/{name}.gltf'
    if not os.path.exists(f): continue
    J = json.load(open(f)); B = [open(f'{D}/{name}/' + q['uri'], 'rb').read() for q in J['buffers']]
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype('<' + CT[a['componentType']]); c = NC[a['type']]; st = v.get('byteStride', 0) or t.itemsize * c; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.lib.stride_tricks.as_strided(np.frombuffer(B[v['buffer']], 'u1', offset=o)[:st * (a['count'] - 1) + t.itemsize * c], (a['count'], t.itemsize * c), (st, 1)).copy().view(t).reshape(a['count'], c)
    parts = []
    def walk(i, M):
        n = J['nodes'][i]; M = M @ mat(n)
        if 'mesh' in n: parts.append((n['name'], n['mesh'], M))
        for c in n.get('children', []): walk(c, M)
    for i in J['scenes'][J.get('scene', 0)]['nodes']: walk(i, np.eye(4))
    img = lambda t: t and f'{D}/{name}/' + J['images'][J['textures'][t['index']]['source']]['uri']
    groups = {n: [(n, m, M)] for n, m, M in parts} if name.startswith(SETS) else {name: parts}
    if name in PAIR: groups = {name + '_a': [q for q in parts if q[2][0, 3] > 0], name + '_b': [q for q in parts if q[2][0, 3] <= 0]}
    if name == 'modular_fire_escape':
        L = []
        for n, m, M in parts:
            k = n.replace(name + '_', '')
            if k in FIRE: M = M.copy(); M[1, 3] = FIRE[k]; L.append((n, m, M))
        groups['fire_escape'] = L
    for g, ps in groups.items():
        by = {}
        for _, m, M in ps:
            N = np.linalg.inv(M[:3, :3]).T; turn = np.linalg.det(M[:3, :3]) < 0
            for p in J['meshes'][m]['primitives']:
                a = p['attributes']; v = acc(a['POSITION']) @ M[:3, :3].T + M[:3, 3]; n = acc(a['NORMAL']) @ N.T; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); u = acc(a['TEXCOORD_0']).astype(float); u = np.c_[u[:, 0], 1 - u[:, 1]]; t = acc(p['indices']).reshape(-1, 3).astype(int); by.setdefault(p.get('material', 0), []).append((v, n, u, t[:, ::-1] if turn else t))
        prims = []; mats = []
        for k, L in by.items():
            o = 0; T = []
            for q in L: T.append(q[3] + o); o += len(q[0])
            prims.append([np.concatenate([q[i] for q in L]) for i in range(3)] + [np.concatenate(T)]); m = J['materials'][k]; b = m.get('pbrMetallicRoughness', {}); mats.append(dict(name=m['name'], a=img(b.get('baseColorTexture')), o=img(b.get('metallicRoughnessTexture')), n=img(m.get('normalTexture')), mode=m.get('alphaMode', 'OPAQUE'), col=b.get('baseColorFactor', [1, 1, 1, 1])))
        lo = np.min([q[0].min(0) for q in prims], 0); hi = np.max([q[0].max(0) for q in prims], 0); c = np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2])
        for q in prims: q[0] = q[0] - c
        write(f'{O}/{g}.glb', prims); OUT[g] = dict(size=(hi - lo).round(3).tolist(), tris=int(sum(len(q[3]) for q in prims)), mats=mats); print(g, OUT[g]['size'], OUT[g]['tris'], [m['mode'][0] for m in mats])
json.dump(OUT, open(O + '/out.json', 'w'), indent=1); print('JOINED', len(OUT))
