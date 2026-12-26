"""What ch2_export.mjs wrote -> pack/ for Unreal. One glb per family of models, material and 24 m of ground; textures; the water's own files; scene.json with lamps, lanterns and the place of every model.
   UE_DIR=/somewhere/ python3 tools/unreal/ch2_prep.py      then prep_dyn.py (same UE_DIR) for what moves
Pictures: v is turned over here (1 - v), so every shader on the Unreal side reads uv as it comes; normal maps need their green turned, as usual."""
import json, os, re, shutil, struct, math, numpy as np
from PIL import Image, ImageDraw
D = os.environ.get('UE_DIR', '/tmp/claude-0/s/231039325608/scratchpad/ue2c/'); O = D + 'pack/'; ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); A = os.environ.get('ASSETS', ROOT + '/assets/')
shutil.rmtree(O, ignore_errors=True); [os.makedirs(O + d) for d in ('mesh', 'tex', 'water')]
S = json.load(open(D + 'scene_raw.json')); B = np.memmap(D + 'scene.bin', 'u1', 'r'); assert not S['wrong'], S['wrong']
arr = lambda r, t='<f4', n=1: None if r is None else np.frombuffer(B[r[0]:r[0] + r[1] * 4], t).reshape(-1, n)
# which kind of thing a model is: what is swapped for a scan later is swapped by family
FAM = [('car', r'^city_vehicles/'), ('tree', r'(cherry|magnolia|/tree[ABC])'), ('green', r'(bush|hedge|/reeds|/wall\d)'), ('house', r'^sb_houses/|sb_props/far|si_roof/(sunk|steeple)'), ('fence', r'sb_props/(fence|perimeter|bank$)'), ('inside', r'^si_(homes|school|tunnel)/'), ('roof', r'^si_roof/roof'), ('street', r'/(pole|lamp|lampost|wires|shelter|cabinet|skip|sandbags|bench)'), ('made', r'^made'), ('prop', r'.')]
fam = lambda t: next(f for f, r in FAM if re.search(r, t)); OWN = {'ground_road': 'ground', 'ground_path': 'ground', 'ground_lawn': 'ground', 'life_rafts': 'raft', 'life_cloth': 'cloth', 'life_float': 'float'}
def write(path, name, V, N, U, C, T, ex=()):
    bufs = [(V, 'VEC3', 'POSITION'), (N, 'VEC3', 'NORMAL'), (U, 'VEC2', 'TEXCOORD_0')] + [(e, 'VEC2', f'TEXCOORD_{i + 1}') for i, e in enumerate(ex)] + ([(C, 'VEC4', 'COLOR_0')] if C is not None else []) + [(T, 'SCALAR', None)]; blob = b''; views = []; ac = []; at = {}
    for i, (a, ty, nm) in enumerate(bufs): a = a.astype('<u4').reshape(-1) if nm is None else a.astype('<f4'); views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, 'target': 34962 if nm else 34963}); blob += a.tobytes(); ac.append({'bufferView': i, 'componentType': 5126 if nm else 5125, 'count': len(a), 'type': ty, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if i == 0 else {})}); nm and at.update({nm: i})
    j = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}], 'materials': [{'name': name}], 'meshes': [{'name': name, 'primitives': [{'attributes': at, 'indices': len(bufs) - 1, 'material': 0}]}], 'buffers': [{'byteLength': len(blob)}], 'bufferViews': views, 'accessors': ac}).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x4E4942) + blob)
P = {}; cutsW = []; total = 0; W = S['layout']['water']; mats = {m['name']: m for m in S['mats']}
for q in S['scenery']:
    M = np.array(q['m'], 'f8').reshape(4, 4).T; V = arr(q['pos'], n=3) @ M[:3, :3].T + M[:3, 3]; N = arr(q['nrm'], n=3) @ np.linalg.inv(M[:3, :3]); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); U = arr(q['uv'], n=2).copy() if q['uv'] else np.zeros((len(V), 2)); U[:, 1] = 1 - U[:, 1]; C = arr(q['col'], n=4) if q['col'] else np.ones((len(V), 4)); T = arr(q['idx'], '<u4', 3).astype('i8'); ex = None; total += len(T); assert np.linalg.det(M[:3, :3]) > 0
    if q['ex']:
        e = arr(q['ex'], n=3 if q['name'] == 'life_float' else 2)
        if q['name'] == 'life_float': V = V + np.c_[e[:, 0], np.full(len(e), W - .03), e[:, 1]]; ex = np.c_[e[:, :2], e[:, 2], e[:, 2] * 0]  # x and z of its middle, then its phase
        else: ex = np.c_[e, e * 0]
    if q['mat'] == 'sb_rubber': k = np.einsum('ij,ij->i', np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), N[T].mean(1)) < 0; T = np.where(k[:, None], T[:, [0, 2, 1]], T) # the overhead lines are wound inwards: the page draws both sides, Unreal does not
    tag = np.zeros(len(T), 'i4'); tags = ['made']
    if q['parts']:
        k = 0
        for n, _, ni, _at in q['parts']:
            f = fam(n); f in tags or tags.append(f); tag[k:k + ni // 3] = tags.index(f); k += ni // 3
        assert k == len(T), q['name']
    else: tags = [OWN[q['name']]]
    if q['mat'] not in ('sb_leafs', 'si_leaf', 'sb_raft', 'sb_cloth', 'sb_float') and not mats[q['mat']]['transparent']: # where solid things stand in the water
        y = V[T][:, :, 1]; hit = (y.min(1) < W) & (y.max(1) > W)
        for t in V[T[hit]]:
            p = [t[i] + (t[(i + 1) % 3] - t[i]) * ((W - t[i][1]) / (t[(i + 1) % 3][1] - t[i][1])) for i in range(3) if (t[i][1] < W) != (t[(i + 1) % 3][1] < W)]
            if len(p) == 2: cutsW.append((p[0][0], p[0][2], p[1][0], p[1][2]))
    z = np.floor(V[T][:, :, 2].mean(1) / 24).astype(int)
    for g in np.unique(tag):
        for c in np.unique(z[tag == g]):
            t = T[(tag == g) & (z == c)]; u, inv = np.unique(t, return_inverse=True); low = q['name'].startswith('below_')
            P.setdefault((('below' if low else 'top' if q['zone'] == 'roof' and tags[g] == 'inside' else tags[g]), q['mat'], int(c) + 10, q['zone']), []).append((V[u], N[u], U[u], C[u], inv.reshape(-1, 3), None if ex is None else ex[u]))
pieces = []; tot = 0
for (f, m, c, zn), L in sorted(P.items()):
    o = 0; TT = []
    for q in L: TT.append(q[4] + o); o += len(q[0])
    V, N, U, C = (np.concatenate([q[i] for q in L]) for i in range(4)); T = np.concatenate(TT); ex = [np.concatenate([q[5] for q in L])[:, i:i + 2] for i in (0, 2)] if L[0][5] is not None else []; n = f"{f}_{m}__{c}{'r' if zn == 'roof' else 't' if zn == 'tunnel' else ''}"; write(O + f'mesh/{n}.glb', n, V, N, U, C, T, ex); pieces.append({'file': n, 'mat': m, 'fam': f, 'zone': zn, 'tris': len(T), 'min': V.min(0).round(2).tolist(), 'max': V.max(0).round(2).tolist()}); tot += len(T)
assert tot == total, (tot, total)
# ---- textures
files = {}
def tex(u, ch):
    src = D + u if u.startswith('ch2_canvas') else A + u; n = os.path.splitext(os.path.basename(src))[0]
    if n not in files: files[n] = ch; im = Image.open(src); im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').save(O + f'tex/{n}.png')
    return n
def mean_of(n): a = np.asarray(Image.open(O + f'tex/{n}.png').convert('RGB').resize((256, 256)), 'f8') / 255; return [round(float(v), 4) for v in np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).reshape(-1, 3).mean(0)]
used = {p['mat'] for p in pieces}; ML = []
for m in S['mats']:
    if m['name'] not in used: continue
    t = {k: [tex(v, k), *(m.get('repeat') or [1, 1]), 0, 0] for k, v in m['tex'].items()}; mean = mean_of(t['map'][0]) if 'map' in t else [1, 1, 1]; ML.append({**{k: m.get(k) for k in ('name', 'type', 'color', 'emissive', 'ei', 'rough', 'metal', 'opacity', 'transparent', 'alphaTest', 'side', 'vc', 'clearcoat', 'normalScale')}, 'tex': t, 'mean': mean})
for n in ('sb_ground', 'sb_pane', 'city_rooms', 'city_noise'): tex(f'textures/{n}.webp', 'aoMap' if n in ('sb_ground', 'city_noise') else 'map')
# ---- the water: sheets, a fine patch that follows the eye, where its edge is, what floats along it
gx, gz = np.meshgrid(np.linspace(-84, 84, 337), np.linspace(-66, 63, 259)); V = np.c_[gx.ravel(), np.full(gx.size, W), gz.ravel()]; i = (np.arange(258)[:, None] * 337 + np.arange(336)).ravel(); write(O + 'water/water_sheet.glb', 'water_sheet', V, np.tile([0, 1., 0], (len(V), 1)), V[:, [0, 2]], None, np.concatenate([np.c_[i, i + 337, i + 1], np.c_[i + 1, i + 337, i + 338]])) # half a metre a cell: the picture water_mask.png cuts the houses out, and the end in the tunnel can sink
for q in S['water']: V = arr(q['pos'], n=3); T = arr(q['idx'], '<u4', 3); write(O + f"water/{q['name']}.glb", q['name'], V, np.tile([0, 1., 0], (len(V), 1)), V[:, [0, 2]], None, T)
G = 320; g = np.linspace(-14, 14, G + 1); X, Z = np.meshgrid(g, g); V = np.c_[X.ravel(), np.zeros(X.size), Z.ravel()]; i = np.arange(G * (G + 1)).reshape(G, G + 1)[:, :-1].ravel(); write(O + 'water/water_patch.glb', 'water_patch', V, np.tile([0, 1., 0], (len(V), 1)), np.c_[X.ravel() / 28 + .5, Z.ravel() / 28 + .5], None, np.concatenate([np.c_[i, i + G + 1, i + 1], np.c_[i + 1, i + G + 1, i + G + 2]]))
def quads(name, n, box): # n loose quads; the shader puts each one in its place. The box only tells the engine how far they go
    c = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], 'f8'); U = np.tile(c * .5 + .5, (n, 1)); I = np.c_[np.repeat(np.arange(n), 4) + .5, np.repeat(np.full(n, n), 4)]; V = np.repeat(np.random.default_rng(3).uniform(-1, 1, (n, 3)) * box, 4, 0) + np.c_[np.tile(c, (n, 1)) * .01, np.zeros(4 * n)]; k = np.arange(n)[:, None] * 4; write(O + f'water/{name}.glb', name, V, np.tile([0, 0, 1.], (4 * n, 1)), U, None, np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), [I])
for n, c, b in (('q_petals', 420, (13, 3.5, 13)), ('q_near', 80, (6, 2, 6)), ('q_dust', 260, (3, 1.5, 3)), ('q_drips', 108, (5, 3, 13)), ('q_wisps', 40, (24, 3, 24))): quads(n, c, b)
x0, z0, x1, z1, px = -84, -66, 84, 63, .1; w, h = round((x1 - x0) / px), round((z1 - z0) / px); K = 4 # drawn four times finer, then averaged
wet = Image.new('L', (w * K, h * K), 0); d = ImageDraw.Draw(wet); at = lambda x, z: ((x - x0) / px * K, (z - z0) / px * K); top = next(q for q in S['water'] if q['name'] == 'water_top')
for t in arr(top['pos'], n=3)[arr(top['idx'], '<u4', 3)]: d.polygon([at(p[0], p[2]) for p in t], 255)
wet = np.asarray(wet.resize((w, h), Image.BOX), 'f4') / 255; line = Image.new('L', (w, h), 0); d = ImageDraw.Draw(line)
for a, b, c, e in cutsW: d.line([((a - x0) / px, (b - z0) / px), ((c - x0) / px, (e - z0) / px)], 255)
edge = (np.asarray(line) > 0) | (wet < .5); R = 25; big = 1e6; f = np.where(edge, 0, big).astype('f4'); shift = lambda a, k, ax: np.roll(a, k, ax)
for ax in (0, 1): f = np.min([shift(f, k, ax) + k * k for k in range(-R, R + 1)], 0)
dist = np.minimum(np.sqrt(f) * px, 2.5); trees = [(p['m'][12], p['m'][14]) for p in S['placed'] if re.search(r'sb_trees/(cherry|magnolia)', p['model'])]; zz, xx = np.mgrid[0:h, 0:w]; xx = x0 + (xx + .5) * px; zz = z0 + (zz + .5) * px; crown = np.zeros((h, w), 'f4')
for x, z in trees: crown = np.maximum(crown, np.clip(1.25 - np.hypot(xx - x, zz - z) / 4.2, 0, 1))
Image.fromarray(np.dstack([dist / 2.5 * 255, wet * 255, crown * 255]).round().clip(0, 255).astype('u1'), 'RGB').save(O + 'water/water_mask.png')
rng = np.random.default_rng(2066); lit = []; ok = (wet > .99) & (np.abs(xx) < 44) & (zz < 60) & (zz > -44)
for b in S['layout']['boxes']: # nothing drifts about inside a car, a shed or a boat
    if b['kind'] in ('car', 'van', 'shed', 'rowboat', 'skip'): c, n = math.cos(b.get('yaw') or 0), math.sin(b.get('yaw') or 0); u, v = xx - b['x'], zz - b['z']; ok &= ~((np.abs(u * c - v * n) < b['hx'] + .02) & (np.abs(u * n + v * c) < b['hz'] + .02))
def scatter(kind, n, lo, hi, s0, s1, w_=None):
    m = ok & (dist >= lo) & (dist < hi); p = (np.ones_like(dist) if w_ is None else w_) * m; idx = rng.choice(p.size, n, p=(p / p.sum()).ravel().astype('f8') / (p / p.sum()).ravel().astype('f8').sum()); [lit.append([kind, round(float(xx.flat[i] + rng.uniform(-.05, .05)), 3), round(float(zz.flat[i] + rng.uniform(-.05, .05)), 3), round(float(rng.uniform(0, 360)), 1), round(float(rng.uniform(s0, s1)), 3)]) for i in idx]
for a in (('leaf', 5200, .02, .35, .7, 1.4), ('leaf', 1600, .3, 2.5, .7, 1.4, crown + .05), ('petal', 6000, .02, .5, .8, 1.3, crown * 3 + .3), ('petal', 5000, .4, 2.6, .8, 1.3, crown), ('twig', 900, .03, .5, .6, 1.5), ('twig', 260, .4, 2.5, .6, 1.5, crown + .05), ('bark', 420, .03, .6, .6, 1.4), ('bottle', 60, .05, .6, .9, 1.1), ('can', 46, .05, .6, .9, 1.1), ('carton', 34, .06, .8, .9, 1.1)): scatter(*a)
# what floats, as one mesh per kind and 24 m: TEXCOORD_1 is the middle of the thing (x, z), TEXCOORD_2 its phase and how heavy it lies; the shader lets each ride the waves on its own
def lathe(prof, k=9): # (radius, along) turned round x: a bottle, a can, a twig
    a = np.arange(k) / k * 2 * math.pi; V = np.array([[l, r * math.cos(t), r * math.sin(t)] for r, l in prof for t in a]); T = [q for i in range(len(prof) - 1) for j in range(k) for q in ((i * k + j, i * k + (j + 1) % k, (i + 1) * k + j), (i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))]; return V, np.array(T), np.array([[i / (len(prof) - 1), j / k] for i in range(len(prof)) for j in range(k)])
def sheet(w, d, curl, nx=4, nz=2): X, Z = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(-1, 1, nz + 1)); V = np.c_[X.ravel() * w / 2, curl * ((X.ravel() ** 2) * .7 + (Z.ravel() ** 2) * .5 - .25), Z.ravel() * d / 2]; i = (np.arange(nz)[:, None] * (nx + 1) + np.arange(nx)).ravel(); return V, np.concatenate([np.c_[i, i + nx + 1, i + 1], np.c_[i + 1, i + nx + 1, i + nx + 2]]), np.c_[X.ravel() * .5 + .5, Z.ravel() * .5 + .5]
def box(w, h, d): V = np.array([[x, y, z] for x in (-w / 2, w / 2) for y in (-h / 2, h / 2) for z in (-d / 2, d / 2)]); q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; V2 = np.concatenate([V[list(f)] for f in q]); return V2, np.concatenate([[[4 * i, 4 * i + 1, 4 * i + 2], [4 * i, 4 * i + 2, 4 * i + 3]] for i in range(6)]), np.tile([[0, 0], [1, 0], [1, 1], [0, 1]], (6, 1)).astype(float)
KIND = {'leaf': (sheet(.085, .055, .010), .004), 'petal': (sheet(.021, .016, .0035, 2, 2), .003), 'twig': (lathe([(.0005, -.11), (.0032, -.10), (.0028, 0), (.0021, .07), (.0005, .12)], 5), .001), 'bark': (sheet(.09, .035, .006, 3, 2), .003), 'bottle': (lathe([(.001, -.115), (.028, -.113), (.033, -.10), (.033, .035), (.027, .06), (.013, .085), (.013, .103), (.015, .104), (.015, .115), (.001, .116)], 14), -.006), 'can': (lathe([(.001, -.061), (.026, -.061), (.033, -.054), (.033, .054), (.026, .061), (.001, .060)], 14), -.004), 'carton': (box(.19, .065, .065), -.008)}
LIT = {}; litter = []
for k, x, z, yaw, s in lit: LIT.setdefault((k, int(math.floor(z / 24)) + 10), []).append((x, z, math.radians(yaw), s))
for (k, c), L in sorted(LIT.items()):
    (v, t, u), up = KIND[k]; VV, NN, UU, TT, E1, E2 = [], [], [], [], [], []
    fn = np.zeros_like(v); f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); [np.add.at(fn, t[:, i], f) for i in range(3)]
    if (k in ('bottle', 'can', 'twig') and (fn[:, 1:] * v[:, 1:]).sum() < 0) or (k in ('leaf', 'petal', 'bark') and fn[:, 1].sum() < 0) or (k == 'carton' and (fn * v).sum() < 0): t = t[:, ::-1]; fn = -fn
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    for i, (x, z, a, s) in enumerate(L): R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); VV.append(v * s @ R.T + [x, W + up, z]); NN.append(fn @ R.T); UU.append(u); TT.append(t + i * len(v)); E1.append(np.tile([x, z], (len(v), 1))); E2.append(np.tile([(i * .618034) % 1 * 40, i % 8], (len(v), 1)))
    n = f'litter_{k}__{c}'; VV = np.concatenate(VV); write(O + f'water/{n}.glb', n, VV, np.concatenate(NN), np.concatenate(UU), None, np.concatenate(TT), [np.concatenate(E1), np.concatenate(E2)]); litter.append({'file': n, 'kind': k, 'n': len(L), 'min': VV.min(0).round(3).tolist()})
# small ripples as wind makes them, one tile 3 m, slope in red and green (.5 = level, one unit = +-.25), height in blue: a sum of waves with whole numbers of crests, so it closes on itself
n = 1024; kx = np.fft.fftfreq(n, 3 / n) * 2 * math.pi; KX, KZ = np.meshgrid(kx, kx); k = np.hypot(KX, KZ) + 1e-9; spec = np.where((k > 8) & (k < 420), k ** -1.75 * np.exp(-(9 / k) ** 2), 0) * (.35 + .65 * ((KX * .86 + KZ * .5) / k) ** 2); r = np.random.default_rng(7); F = spec * (r.normal(size=(n, n)) + 1j * r.normal(size=(n, n))); hh = np.fft.ifft2(F).real; gx, gz = np.fft.ifft2(1j * KX * F).real, np.fft.ifft2(1j * KZ * F).real; m = np.sqrt((gx ** 2 + gz ** 2).mean()); q = .07 / m
Image.fromarray((np.dstack([gx * q / .5 + .5, gz * q / .5 + .5, hh / hh.std() * .16 + .5]) * 255).clip(0, 255).round().astype('u1'), 'RGB').save(O + 'water/ripples.png')
# scum: red small bubbles in rafts, green pollen and dust in threads, blue clouds of silt. Tile 1.6 m (red, green), 1 to 1 for blue at any scale
def cloud(lo, hi, p, seed): r = np.random.default_rng(seed); f = np.fft.fftfreq(n, 1 / n); X, Z = np.meshgrid(f, f); d = np.hypot(X, Z) + 1e-9; h = np.fft.ifft2(np.where((d >= lo) & (d <= hi), d ** -p, 0) * (r.normal(size=(n, n)) + 1j * r.normal(size=(n, n)))).real; return (h - h.mean()) / h.std()
r = np.random.default_rng(11); bub = np.zeros((n, n), 'f4'); mass = cloud(2, 40, 1.5, 12)
for _ in range(26000):
    x, z = r.integers(0, n, 2)
    if mass[z, x] < .55 + r.uniform(-.2, .5): continue
    R = min(9, 1.6 + r.exponential(1.5)); k = int(R) + 2; yy, xx2 = np.mgrid[-k:k + 1, -k:k + 1]; d = np.hypot(xx2, yy); b = np.exp(-((d - R) / .8) ** 2) * .85 + (d < R) * .16; iz, ix = np.ix_((np.arange(-k, k + 1) + z) % n, (np.arange(-k, k + 1) + x) % n); bub[iz, ix] = np.maximum(bub[iz, ix], b)
wx, wz = cloud(2, 14, 1.8, 13) * 22, cloud(2, 14, 1.8, 14) * 22; yy, xx2 = np.mgrid[0:n, 0:n]; film = cloud(3, 400, 1.15, 15)[(yy + wz).astype(int) % n, (xx2 + wx).astype(int) % n]
Image.fromarray(np.dstack([bub * 255, (film * .22 + .4).clip(0, 1) * 255, (cloud(1, 200, 1.7, 16) * .2 + .5).clip(0, 1) * 255]).round().astype('u1'), 'RGB').save(O + 'water/scum.png')
json.dump({'level': W, 'low': -8, 'rect': [x0, z0, x1, z1], 'reach': 2.5, 'dry': S['layout']['dry'], 'litter': litter, 'sim': [320, 28]}, open(O + 'water/water.json', 'w'))
Lk = S['looks']; json.dump({'chapter': 2, 'pieces': pieces, 'mats': ML, 'tex': files, 'lights': S['raw'], 'lit': S['lights'], 'lanterns': S['lanterns'], 'start': S['layout']['start'], 'looks': {k: Lk['LOOKS'][k] for k in ('tunnel', 'suburb', 'roof')}, 'skies': {k: Lk['SKIES'][k] for k in ('suburb', 'roof')}, 'layout': S['layout'], 'placed': S['placed'], 'uv': 'turned'}, open(O + 'scene.json', 'w'))
print(len(pieces), 'pieces', tot, 'triangles', len(ML), 'materials', len(files), 'textures; edge lines', len(cutsW), 'litter', len(lit), 'trees', len(trees)); by = {}
for p in pieces: by[p['fam']] = by.get(p['fam'], 0) + p['tris']
print(by)
