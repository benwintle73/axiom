"""dyn/dyn.bin + dyn.json -> pack/dyn/: one glb per moving thing, the hand with its joints, textures the game paints itself, dyn.json for look/dyn.py. Run after prep.py."""
import json, os, re, shutil, struct, numpy as np
from PIL import Image
D = os.environ.get('UE_DIR', '/tmp/claude-0/s/231039325608/scratchpad/unreal/'); O = D + 'pack/dyn/'; R = os.environ.get('ASSETS', '/home/user/axiom-ue/assets/'); shutil.rmtree(O, ignore_errors=True); os.makedirs(O + 'tex')
J = json.load(open(D + 'dyn/dyn.json')); B = open(D + 'dyn/dyn.bin', 'rb').read()
arr = lambda r, t='<f4', n=1: None if r is None else np.frombuffer(B, t, r[1], r[0]).reshape(-1, n)
def write(path, name, V, N, U, C, T, skin=None):
    blob = b''; views = []; ac = []
    def add(a, ct, ty, tgt=34962, mm=False):
        nonlocal blob; blob += b'\0' * (-len(blob) % 4); views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, **({'target': tgt} if tgt else {})}); blob += a.tobytes(); ac.append({'bufferView': len(views) - 1, 'componentType': ct, 'count': len(a), 'type': ty, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if mm else {})}); return len(ac) - 1
    at = {'POSITION': add(V.astype('<f4'), 5126, 'VEC3', mm=True), 'NORMAL': add(N.astype('<f4'), 5126, 'VEC3'), 'TEXCOORD_0': add(U.astype('<f4'), 5126, 'VEC2')}
    if C is not None: at['COLOR_0'] = add(C.astype('<f4'), 5126, 'VEC4')
    nodes = [{'mesh': 0, 'name': name}]; roots = [0]; ex = {}
    if skin: # the hand's colours ride along as uvs, a skinned mesh loses the real ones; joints all sit at the origin: a joint's transform is then exactly the matrix the game sends
        nj = 17; at['TEXCOORD_1'] = add(C[:, :2].astype('<f4'), 5126, 'VEC2'); at['TEXCOORD_2'] = add(np.stack([C[:, 2], C[:, 2]], 1).astype('<f4'), 5126, 'VEC2'); at['JOINTS_0'] = add(skin[0].astype('u1'), 5121, 'VEC4'); at['WEIGHTS_0'] = add(skin[1].astype('<f4'), 5126, 'VEC4'); I = add(np.tile(np.eye(4, dtype='<f4').reshape(1, 16), (nj + 1, 1)), 5126, 'MAT4', None); nodes[0]['skin'] = 0; nodes += [{'name': 'root', 'children': list(range(2, 2 + nj))}] + [{'name': f'j{i}'} for i in range(nj)]; roots.append(1); ex['skins'] = [{'joints': list(range(1, 2 + nj)), 'inverseBindMatrices': I, 'skeleton': 1}]
    ix = add(T.astype('<u4').reshape(-1), 5125, 'SCALAR', 34963)
    j = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': roots}], 'nodes': nodes, 'materials': [{'name': 'm_' + name}], 'meshes': [{'name': name, 'primitives': [{'attributes': at, 'indices': ix, 'material': 0}]}], 'buffers': [{'byteLength': len(blob) + (-len(blob) % 4)}], 'bufferViews': views, 'accessors': ac, **ex}).encode(); j += b' ' * (-len(j) % 4); blob += b'\0' * (-len(blob) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
S = json.load(open(D + 'pack/scene.json')); files = {}; out = []; tris = 0
def tex(path, ch):
    if not path: return None
    n = os.path.splitext(os.path.basename(path))[0]
    if n not in S['tex'] and n not in files:
        im = Image.open(R + path); im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').save(O + f'tex/{n}.png'); files[n] = ch
    return n
def raw(r, n, ch): im = np.frombuffer(B, 'u1', r['px'][1], r['px'][0]).reshape(r['h'], r['w'], 4); Image.fromarray(im, 'RGBA').save(O + f'tex/{n}.png'); files[n] = ch; return n
for m in J['list']:
    V, N, U, C, T = arr(m['pos'], n=3), arr(m['nrm'], n=3), arr(m['uv'], n=2), arr(m['col'], n=4), arr(m['idx'], '<u4', 3); N = N if N is not None else np.tile([0, 0, 1.], (len(V), 1)); U = U if U is not None else np.zeros((len(V), 2)); q = m['mat']
    skin = None
    if 'skin' in m: skin = (arr(m['skin'], 'u1', 4), arr(m['weight'], n=4)); assert skin[0].max() < 17, skin[0].max(); skin = (skin[0] + 1, skin[1])
    write(O + m['key'] + '.glb', m['key'], V, N, U, C, T, skin); tris += len(T); t = {k: tex(v, k) for k, v in q['tex'].items()}
    if q.get('rawMap'): t['map'] = raw(q['rawMap'], 'fx_' + m['key'], 'map')
    if q.get('rawNrm'): t['normalMap'] = raw(q['rawNrm'], 'fx_' + m['key'] + '_n', 'normalMap')
    out.append({'key': m['key'], 'tris': len(T), 'min': V.min(0).tolist(), 'max': V.max(0).tolist(), 'mat': {**{k: q.get(k) for k in ('name', 'type', 'color', 'emissive', 'ei', 'rough', 'metal', 'transparent', 'additive', 'alphaTest', 'vc', 'normalScale', 'clearcoat', 'flipY')}, 'tex': t}, **({'flipY': 1} if q.get('rawMap') else {})})
raw(J['noise'], 'fx_noise', 'noise')
for n in ('leather', 'cloth', 'metal'): Image.open(R + f'hd/textures/grain_{n}.webp').convert('RGB').save(O + f'tex/grain_{n}.png'); files['grain_' + n] = 'grain'
for n, d in (('flame', 'fire/flame.png'), ('smoke', 'fire/smoke.png')):
    f = os.path.dirname(D.rstrip('/')) + '/' + d
    if os.path.exists(f): shutil.copy(f, O + f'tex/fx_{n}.png'); files['fx_' + n] = 'book'
    else: print('no flipbook', n)
json.dump({'list': out, 'tex': files, 'spots': J['spots']}, open(O + 'dyn.json', 'w')); print(len(out), 'meshes', tris, 'triangles', files)
