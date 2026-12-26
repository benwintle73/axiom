"""What ch3_export.mjs wrote -> pack/ for Unreal: one glb per part of the place, material and 24 m; pictures; scene.json with lamps, looks and layout.
   UE_DIR=/somewhere/ python3 tools/unreal/ch3_prep.py      then prep_dyn.py (CHAPTER=3, same UE_DIR) for what moves
Pictures: v is turned over here (1 - v), so a shader reads uv as it comes. RAW: these carry numbers in uv, not places in a picture, and keep them."""
import json, os, re, shutil, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from packkit import write, Pictures
D = os.environ.get('UE_DIR', '/tmp/claude-0/s/231039325608/scratchpad/ue3/'); O = D + 'pack/'; ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); A = os.environ.get('ASSETS', ROOT + '/assets/')
shutil.rmtree(O, ignore_errors=True); [os.makedirs(O + d) for d in ('mesh', 'tex')]; S = json.load(open(D + 'scene_raw.json')); B = np.memmap(D + 'scene.bin', 'u1', 'r'); RAW = {'ml_strap', 'mt_fan', 'mt_pane', 'mt_dial'}
arr = lambda r, t='<f4', n=1: None if r is None else np.frombuffer(B[r[0]:r[0] + r[1] * 4], t).reshape(-1, n)
P = {}; total = 0; flat = 0
for q in S['scenery']:
    M = np.array(q['m'], 'f8').reshape(4, 4).T; assert np.linalg.det(M[:3, :3]) > 0, q['name']; V = arr(q['pos'], n=3) @ M[:3, :3].T + M[:3, 3]; N = arr(q['nrm'], n=3) @ np.linalg.inv(M[:3, :3]); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); U = arr(q['uv'], n=2).copy() if q['uv'] else np.zeros((len(V), 2)); C = arr(q['col'], n=4) if q['col'] else np.ones((len(V), 4)); T = arr(q['idx'], '<u4', 3).astype('i8'); total += len(T)
    if q['mat'] not in RAW: U[:, 1] = 1 - U[:, 1]
    e = V[T]; n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); flat += int((np.einsum('ij,ij->i', n, N[T].mean(1)) < -1e-9).sum())
    g = q['group']; fam = 'home' if g == 'mt_home' else g[3:] if g.startswith('ml_') else re.sub(r'_[^_]+$', '', q['name']); fam = {'all': 'station'}.get(fam, fam); z = np.floor(V[T][:, :, 2].mean(1) / 24).astype(int)
    for c in np.unique(z): t = T[z == c]; u, inv = np.unique(t, return_inverse=True); P.setdefault((fam, q['mat'], int(c) + 10, q['zone']), []).append((V[u], N[u], U[u], C[u], inv.reshape(-1, 3)))
pieces = []; tot = 0
for (f, m, c, zn), L in sorted(P.items()):
    o = 0; TT = []
    for q in L: TT.append(q[4] + o); o += len(q[0])
    V, N, U, C = (np.concatenate([q[i] for q in L]) for i in range(4)); T = np.concatenate(TT); n = f'{f}_{m}__{c}'; assert not any(p['file'] == n for p in pieces), n; write(O + f'mesh/{n}.glb', n, V, N, U, C, T); pieces.append({'file': n, 'mat': m, 'fam': f, 'zone': zn, 'tris': len(T), 'min': V.min(0).round(3).tolist(), 'max': V.max(0).round(3).tolist()}); tot += len(T)
assert tot == total, (tot, total); pic = Pictures(D, A, O + 'tex/', 'ch3_canvas'); ML = []
for m in S['mats']: t = {k: [pic.add(v, k), *(m.get('repeat') or [1, 1]), 0, 0] for k, v in m['tex'].items()}; ML.append({**{k: m.get(k) for k in ('name', 'type', 'color', 'emissive', 'ei', 'rough', 'metal', 'opacity', 'transparent', 'alphaTest', 'side', 'vc', 'clearcoat', 'normalScale')}, 'tex': t, 'mean': pic.mean(t['map'][0]) if 'map' in t else [1, 1, 1]})
for n, ch in (('ml_wet', 'aoMap'), ('ml_flow', 'aoMap'), ('mt_ground', 'aoMap'), ('city_noise', 'aoMap'), ('mt_cards', 'map'), ('mt_names', 'aoMap'), ('ml_atlas', 'map')): pic.add(f'textures/{n}.webp', ch)
at = json.load(open(A + 'textures/mt_atlas.json')); lum = [*S['soft']['mt'], *S['soft']['home']['home'], *[[l[0] - 16.5, l[1], l[2] - 43.4, *l[3:]] for l in S['soft']['home']['train']]]
json.dump({'chapter': 3, 'pieces': pieces, 'mats': ML, 'tex': pic.files, 'lights': S['raw'], 'lit': S['lights'], 'soft': lum, 'looks': S['looks'], 'start': S['layout']['start'], 'layout': S['layout'], 'atlas': {k: at['decals'][k] for k in ('dial', 'dep0', 'dep1')}, 'wet': [-19, 8, 38, 113], 'ground': [-31, -97, 77, 84], 'uv': 'turned'}, open(O + 'scene.json', 'w'))
by = {}
for p in pieces: by[p['fam']] = by.get(p['fam'], 0) + p['tris']
print(len(pieces), 'pieces', tot, 'triangles', len(ML), 'materials', len(pic.files), 'pictures', len(lum), 'soft lamps; triangles wound against their normal', flat, by)
