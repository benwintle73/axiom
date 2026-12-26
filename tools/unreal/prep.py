"""street.glb + street.json -> pack/ for Unreal: one glb per material and 24 m of street (vertices already in the world, so every piece is placed at 0,0,0), PNG textures, scene.json.
The whole of chapter 1, the parts the game had switched off for the view as well. Sleeping machines and distant versions are left out.
CHAPTER=0 (or any other): the folder of that chapter, everything export.mjs wrote, nothing cut."""
import json, struct, os, re, shutil, numpy as np
from PIL import Image
CH = int(os.environ.get('CHAPTER', 1)); D = os.environ.get('UE_DIR', '/tmp/claude-0/s/231039325608/scratchpad/' + ('unreal/' if CH == 1 else f'ue{CH}/')); O = D + os.environ.get('PACKDIR', 'pack') + '/'; BOTS = os.environ.get('ROBOTS'); SRC = 'robots' if BOTS else 'street'  # ROBOTS=1 after the first run adds the posed machines to the same pack
if not BOTS: shutil.rmtree(O, ignore_errors=True); os.makedirs(O + 'mesh'); os.makedirs(O + 'tex')
R = os.environ.get('ASSETS', '/home/user/axiom-cold/assets/' if CH == 1 else f'/home/user/axiom-ue{CH}/assets/')
b = open(D + SRC + '.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = memoryview(b)[28 + n:]
CT = {5126: ('<f4', 4), 5125: ('<u4', 4), 5123: ('<u2', 2), 5121: ('u1', 1)}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t, s = CT[a['componentType']]; c = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0)
    if st and st != s * c: r = np.frombuffer(B[o:o + st * (a['count'] - 1) + s * c], 'u1'); r = np.lib.stride_tricks.as_strided(r, (a['count'], s * c), (st, 1)).copy().view(t)
    else: r = np.frombuffer(B[o:o + a['count'] * s * c], t).reshape(-1, c)
    return r.astype('f8') / {'u1': 255, '<u2': 65535}[t] if a.get('normalized') else r
def mat(nd):
    if 'matrix' in nd: return np.array(nd['matrix'], 'f8').reshape(4, 4).T
    M = np.eye(4); x, y, z, w = nd.get('rotation', [0, 0, 0, 1]); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(nd.get('scale', [1, 1, 1])); M[:3, 3] = nd.get('translation', [0, 0, 0]); return M
# the far towers stand where the rooms are: the game switches them off by zone, here the part of them inside a room is cut away
ROOMS = [((-11.8, -1, 27.1), (11.8, 9.8, 42)), ((-18.5, -1, -98.6), (18.5, 6.8, -51.9)), ((-15.6, -1, -222.6), (15.6, 6, -151.5))]
# each open place has its own skyline, and the game shows only one of them. Here both stand, so each is cut out of the other's streets
STREET = ((-31, -2, -56), (31, 200, 60)); SQUARE = ((-31, -2, -150), (31, 200, -97.2))
def cut(v, n, uv, col, T, rooms):
    A = np.c_[v, n, uv, col]; out = []; keep = np.ones(len(T), bool); base = len(A); extra = []
    for k, t in enumerate(T):
        polys = [A[t]]; hit = False
        for lo, hi in rooms:
            nxt = []
            for q in polys:
                if any(q[:, a].max() <= lo[a] or q[:, a].min() >= hi[a] for a in range(3)): nxt.append(q); continue
                rest = q; parts = []
                for a in range(3):
                    for lim, s in ((lo[a], 1), (hi[a], -1)):
                        if len(rest) < 3: continue
                        d = (rest[:, a] - lim) * s; IN, OUT = [], []
                        for i in range(len(rest)):
                            j = (i + 1) % len(rest); p, r, dp, dr = rest[i], rest[j], d[i], d[j]; (IN if dp >= 0 else OUT).append(p)
                            if dp == 0: OUT.append(p)
                            if dp * dr < 0: m = p + (r - p) * (dp / (dp - dr)); IN.append(m); OUT.append(m)
                        if len(OUT) >= 3 and (d < 0).any(): parts.append(np.array(OUT))
                        rest = np.array(IN) if (d > 0).any() else np.zeros((0, A.shape[1]))
                if len(rest) >= 3: hit = True; nxt += parts
                else: nxt.append(q)
            polys = nxt
        if hit: keep[k] = False; extra += polys
    T = T[keep].tolist(); o = base
    for q in extra: T += [[o, o + i, o + i + 1] for i in range(1, len(q) - 1)]; o += len(q)
    A = np.concatenate([A] + extra) if extra else A; return A[:, :3], A[:, 3:6], A[:, 6:8], A[:, 8:12], np.array(T, 'i8').reshape(-1, 3), int((~keep).sum())
P = {}; skipped = 0; cuts = {}
for nd in J['nodes']:
    if 'mesh' not in nd: continue
    nm = nd.get('name', '')
    if CH == 1 and (not nm.startswith(('V_', 'H_level_zone_')) or not BOTS and re.search(r'door_|back_flyer|armdoor', nm)): skipped += 1; continue  # doors and flying machines move: export_dyn.mjs has them
    M = mat(nd); N3 = np.linalg.inv(M[:3, :3]).T; flip = np.linalg.det(M[:3, :3]) < 0
    for p in J['meshes'][nd['mesh']]['primitives']:
        A = p['attributes']; v = acc(A['POSITION']) @ M[:3, :3].T + M[:3, 3]; k = J['materials'][p['material']]['name']
        if CH == 1 and k.startswith(('busy_', 'small_', 'home_', 'alive_', 'war_')): skipped += 1; continue  # the living street moves: export_dyn.mjs has it
        ix = acc(p['indices']).reshape(-1).astype('i8') if 'indices' in p else np.arange(len(v)); T = ix[:len(ix) // 3 * 3].reshape(-1, 3)
        if flip: T = T[:, ::-1]
        nrm = acc(A['NORMAL'])[:, :3] @ N3.T if 'NORMAL' in A else np.zeros_like(v); nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
        uv = acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else np.zeros((len(v), 2)); col = acc(A['COLOR_0']) if 'COLOR_0' in A else np.ones((len(v), 4)); col = np.c_[col, np.ones(len(v))] if col.shape[1] == 3 else col
        if CH == 1 and 'back_' in nm and not os.environ.get('NOCUT'):
            v, nrm, uv, col, T, h = cut(v, nrm, uv, col, T, ROOMS + ([STREET] if 'back_plaza' in nm else [SQUARE]))
            if h: cuts[k] = cuts.get(k, 0) + h
            if not len(T): continue
        c = v[T].mean(1); machine = 'SK_' in nm; far = np.abs(c[:, 0]) > 40
        ok = np.ones(len(c), bool)
        for q in np.unique(np.floor(c[ok, 2] / 24)).astype(int):
            s = ok & (np.floor(c[:, 2] / 24) == q); t = T[s]; u, inv = np.unique(t, return_inverse=True)
            P.setdefault((('bot_' if BOTS else 'machine_' if machine else '') + k, 'bot' if BOTS else 'far' if CH == 1 and (q < -10 or q > 2) else str(q + 10)), []).append((v[u], nrm[u], uv[u], col[u], inv.reshape(-1, 3)))
def write(path, V, N, U, C, T, mname):
    bufs = [V.astype('<f4'), N.astype('<f4'), U.astype('<f4'), C.astype('<f4'), T.astype('<u4').reshape(-1)]; views = []; ac = []; blob = b''
    for i, a in enumerate(bufs): views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, 'target': 34963 if i == 4 else 34962}); blob += a.tobytes(); ac.append({'bufferView': i, 'componentType': 5125 if i == 4 else 5126, 'count': len(a), 'type': ['VEC3', 'VEC3', 'VEC2', 'VEC4', 'SCALAR'][i], **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if i == 0 else {})})
    j = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': mname}], 'materials': [{'name': mname, 'doubleSided': False}], 'meshes': [{'name': mname, 'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2, 'COLOR_0': 3}, 'indices': 4, 'material': 0}]}], 'buffers': [{'byteLength': len(blob)}], 'bufferViews': views, 'accessors': ac}).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x4E4942) + blob)
pieces = []; tot = 0
for (k, c), L in sorted(P.items()):
    o = 0; TT = []
    for q in L: TT.append(q[4] + o); o += len(q[0])
    V, N, U, C = (np.concatenate([q[i] for q in L]) for i in range(4)); T = np.concatenate(TT); f = f'{k}__{c}'; write(O + f'mesh/{f}.glb', V, N, U, C, T, f); pieces.append({'file': f, 'mat': k if BOTS else k.replace('machine_', ''), 'tris': len(T), 'min': V.min(0).round(2).tolist(), 'max': V.max(0).round(2).tolist()}); tot += len(T)
S = json.load(open(D + SRC + '.json')); used = {p['mat'] for p in pieces}
if BOTS:
    for m in S['mats']: m['name'] = 'bot_' + m['name']
mats = [m for m in S['mats'] if m['name'] in used]; files = {}
for m in mats:
    for ch, t in m['tex'].items():
        u = t[0]
        if u.startswith('inline:'): src = D + u[7:] + '.png'
        else:
            q = re.search(r'/assets/([^?]+)', u); src = R + q[1] if q else None
        if not src or not os.path.exists(src): print('no texture', m['name'], ch, u[:80]); t[0] = None; continue
        nm = os.path.splitext(os.path.basename(src))[0]; t[0] = nm
        if nm not in files: files[nm] = ch; im = Image.open(src); im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').save(O + f'tex/{nm}.png')
L = json.load(open(D + 'lights.json'))
if BOTS: A = json.load(open(O + 'scene.json')); A['pieces'] += pieces; A['mats'] += mats; A['tex'].update(files); json.dump(A, open(O + 'scene.json', 'w'), indent=1)
else: json.dump({'pieces': pieces, 'mats': mats, 'tex': files, 'lights': L['lights'], 'start': L['start'], **({'chapter': CH, 'zones': L['zones'], 'looks': L['looks']} if CH != 1 else {})}, open(O + 'scene.json', 'w'), indent=1)
print('cut', cuts); print(len(pieces), 'pieces', tot, 'triangles', len(mats), 'materials', len(files), 'textures, left out', skipped, 'hidden'); print(files)
