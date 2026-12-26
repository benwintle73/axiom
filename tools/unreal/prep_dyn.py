"""dyn/dyn.bin + dyn.json -> pack/dyn/: one glb per moving thing, the hand with its joints, textures the game paints itself, dyn.json for look/dyn.py. Run after prep.py. CHAPTER as for the exporters."""
import json, os, re, shutil, struct, numpy as np
from PIL import Image
CH = int(os.environ.get('CHAPTER', 1)); D = os.environ.get('UE_DIR', '/tmp/claude-0/s/231039325608/scratchpad/' + ('unreal/' if CH == 1 else f'ue{CH}/')); O = D + 'pack/dyn/'; R = os.environ.get('ASSETS', '/home/user/axiom-ue/assets/' if CH == 1 else f'/home/user/axiom-ue{CH}/assets/'); shutil.rmtree(O, ignore_errors=True); os.makedirs(O + 'tex')
J = json.load(open(D + 'dyn/dyn.json')); B = open(D + 'dyn/dyn.bin', 'rb').read()
arr = lambda r, t='<f4', n=1: None if r is None else np.frombuffer(B, t, r[1], r[0]).reshape(-1, n)
def write(path, name, V, N, U, C, T, skin=None, nj=17, more=()):
    blob = b''; views = []; ac = []
    def add(a, ct, ty, tgt=34962, mm=False):
        nonlocal blob; blob += b'\0' * (-len(blob) % 4); views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, **({'target': tgt} if tgt else {})}); blob += a.tobytes(); ac.append({'bufferView': len(views) - 1, 'componentType': ct, 'count': len(a), 'type': ty, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if mm else {})}); return len(ac) - 1
    at = {'POSITION': add(V.astype('<f4'), 5126, 'VEC3', mm=True), 'NORMAL': add(N.astype('<f4'), 5126, 'VEC3'), 'TEXCOORD_0': add(U.astype('<f4'), 5126, 'VEC2')}
    for i, u in enumerate(more): at[f'TEXCOORD_{i + 1}'] = add(u.astype('<f4'), 5126, 'VEC2')
    if C is not None: at['COLOR_0'] = add(C.astype('<f4'), 5126, 'VEC4')
    nodes = [{'mesh': 0, 'name': name}]; roots = [0]; ex = {}
    if skin: # joints all sit at the origin: a joint's transform is then exactly the matrix the game sends
        at['JOINTS_0'] = add(skin[0].astype('u1'), 5121, 'VEC4'); at['WEIGHTS_0'] = add(skin[1].astype('<f4'), 5126, 'VEC4'); I = add(np.tile(np.eye(4, dtype='<f4').reshape(1, 16), (nj + 1, 1)), 5126, 'MAT4', None); nodes[0]['skin'] = 0; nodes += [{'name': 'root', 'children': list(range(2, 2 + nj))}] + [{'name': f'j{i}'} for i in range(nj)]; roots.append(1); ex['skins'] = [{'joints': list(range(1, 2 + nj)), 'inverseBindMatrices': I, 'skeleton': 1}]
    ix = add(T.astype('<u4').reshape(-1), 5125, 'SCALAR', 34963)
    j = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': roots}], 'nodes': nodes, 'materials': [{'name': 'm_' + name}], 'meshes': [{'name': name, 'primitives': [{'attributes': at, 'indices': ix, 'material': 0}]}], 'buffers': [{'byteLength': len(blob) + (-len(blob) % 4)}], 'bufferViews': views, 'accessors': ac, **ex}).encode(); j += b' ' * (-len(j) % 4); blob += b'\0' * (-len(blob) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + blob)
S = json.load(open(D + 'pack/scene.json')); files = {}; out = []; tris = 0
def tex(path, ch):
    if not path: return None
    n = os.path.splitext(os.path.basename(path))[0]
    if n not in files and (S.get('chapter') or n not in S['tex']): # a chapter of its own keeps its scenery's pictures elsewhere
        im = Image.open(D + path if os.path.exists(D + path) else R + path); im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').save(O + f'tex/{n}.png'); files[n] = ch
    return n
def raw(r, n, ch): im = np.frombuffer(B, 'u1', r['px'][1], r['px'][0]).reshape(r['h'], r['w'], 4); Image.fromarray(im, 'RGBA').save(O + f'tex/{n}.png'); files[n] = ch; return n
for m in J['list']:
    V, N, U, C, T = arr(m['pos'], n=3), arr(m['nrm'], n=3), arr(m['uv'], n=2), arr(m['col'], n=4), arr(m['idx'], '<u4', 3); N = N if N is not None else np.tile([0, 0, 1.], (len(V), 1)); U = U if U is not None else np.zeros((len(V), 2)); q = m['mat']
    skin = None; root = q['type'] == 'MeshBasicMaterial' and q.get('vc') and C is not None and m['key'].startswith(('w_home_', 'w_busy_', 'w_war_')) # painted light: kept as its square root, so that 8 bits are enough in the dark
    if root: assert C[:, :3].max() <= 1, (m['key'], C.max()); C = np.c_[np.sqrt(np.maximum(C[:, :3], 0)), C[:, 3]]
    if 'skin' in m: skin = (arr(m['skin'], 'u1', 4), arr(m['weight'], n=4)); nj = m.get('joints', 17); assert skin[0].max() < nj, skin[0].max(); skin = (skin[0] + 1, skin[1])
    write(O + m['key'] + '.glb', m['key'], V, N, U, C, T, skin, nj if skin else 17); tris += len(T); t = {k: tex(v, k) for k, v in q['tex'].items()}
    if q.get('rawMap'): t['map'] = raw(q['rawMap'], 'fx_' + m['key'], 'map')
    if q.get('rawNrm'): t['normalMap'] = raw(q['rawNrm'], 'fx_' + m['key'] + '_n', 'normalMap')
    out.append({'key': m['key'], 'tris': len(T), 'min': V.min(0).tolist(), 'max': V.max(0).tolist(), 'mat': {**{k: q.get(k) for k in ('name', 'type', 'color', 'emissive', 'ei', 'rough', 'metal', 'transparent', 'additive', 'alphaTest', 'vc', 'normalScale', 'clearcoat', 'flipY', 'side')}, 'tex': t}, **({'joints': m['joints']} if 'joints' in m else {}), **({'flipY': 1} if q.get('rawMap') else {})})
# steam, snow and dust: a heap of small cards. Where each one flies is worked out by its material (look/ch0.py) from the seeds in its texture coordinates, exactly as in the browser
cards = {}
for n, c in J.get('cards', {}).items():
    s = np.c_[arr(c['position'], n=3), arr(c['sd'], n=4)] if n == 'motes' else arr(c['aS'], n=4); k = len(s); q = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], 'f4'); s4 = np.repeat(s, 4, 0); U = np.tile(q, (k, 1)); V = np.c_[U * .01, np.repeat(np.arange(k) * 1e-4, 4)]; T = (np.arange(k)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3)
    pairs = [s4[:, i:i + 2] for i in range(0, 6 if n == 'motes' else 4, 2)]; C = np.ones((k * 4, 4)); C[:, 3] = s4[:, 6] if n == 'motes' else 1
    write(O + f'card_{n}.glb', 'card_' + n, V, np.tile([0, 0, 1.], (k * 4, 1)), U, C, T, more=pairs); cards[n] = {'n': k, **({'gaps': c['gaps']} if 'gaps' in c else {})}
raw(J['noise'], 'fx_noise', 'noise')
if CH != 1: Image.open(R + 'textures/city_noise.webp').convert('RGB').save(O + 'tex/city_noise.png'); files['city_noise'] = 'noise'  # what the game's own surfaces are worn with
for n in ('leather', 'cloth', 'metal'): Image.open(R + f'hd/textures/grain_{n}.webp').convert('RGB').save(O + f'tex/grain_{n}.png'); files['grain_' + n] = 'grain'
for n, d in (('flame', 'fire/flame.png'), ('smoke', 'fire/smoke.png')):
    f = os.path.dirname(D.rstrip('/')) + '/' + d
    if os.path.exists(f): shutil.copy(f, O + f'tex/fx_{n}.png'); files['fx_' + n] = 'book'
    else: print('no flipbook', n)
json.dump({'list': out, 'tex': files, 'spots': J['spots'], **({'cards': cards} if cards else {})}, open(O + 'dyn.json', 'w')); print(len(out), 'meshes', tris, 'triangles', files)
