# Helpers for the newer half of chapter 9 (ev_week, ev_shaft, ev_names, ev_libr, ev_rooms, ev_parts): machine parts taken from the game's own robots, scanned things, trays, cables, rails.
# node tools/dev/ev_dump.mjs /tmp/l9.json; SCAN=folder of scans /opt/bl/v/bin/python tools/blender/ev_week.py /tmp/l9.json     and again with LO=1 for phones
import os, sys, json, struct, time
from gd_lib import *
import in_kit as K, si_lib as SL
K.ATLAS.clear(); K.ATLAS.update(json.load(open(os.path.join(TEX, 'si_atlas.json')))); SL.DK_ = K.ATLAS['decals']; PR = json.load(open(os.path.join(TEX, 'evn_print.json'))); SR = json.load(open(os.path.join(TEX, 'evn_scan.json'))); SCAN = os.environ.get('SCAN', '/tmp/scan'); t0 = time.time()
from PIL import Image
for T_ in (K.TILE, SL.TILE): T_.update(hfloor=3.2, hwall=3.2, plate=2.6, deck=2.4, plaster=2.6, boards=1.7, louvre=1.3, worn=3.4, fweek=3.2, fshaft=2.4, fland=2.6, froom=1.7, flib=2., fkit=1.2, fnames=3.4, ceil=2.4, skin=1., lacq=1., chrome=1., ink=1., steelb=1.6)
WH, GR1, GR2, GR3, DK1, BLK, OR = '#e6e8e8', '#b9bdbf', '#83888c', '#55595e', '#2b2e32', '#131416', '#ff7a1c'
MINE = set('shade steel ceil fnames fweek fland fshaft froom flib fkit hfloor hwall plate deck plaster boards louvre worn steelb skin lacq chrome ink rub scan'.split())
THIN = {('week', 'benches'): .045, ('week', 'racks'): .045, ('week', 'c_top'): .04, ('shaft', 'walls'): .10, ('shaft', 'well'): .12, ('shaft', 'own_line0'): .11, ('shaft', 'own_line1'): .11, ('shaft', 'own_line2'): .11, **{('parts', f'tool{k}'): .022 for k in range(5)}}
def thin(M, cell):
    for m, q in M.parts.items():
        if m.startswith(('decal', 'print', 'evprint', 'scan')) or not q: continue
        a = M.ao.get(m); a = None if a is None else np.asarray(a).reshape(-1, 3); P = np.stack([t[0] for t in q]); size = np.ptp(P.reshape(-1, 3), 0); big = np.linalg.norm(P - P[:, [1, 2, 0]], axis=2).max(1) > cell * 7
        G_ = np.round(P / cell).astype(np.int64); key = G_.reshape(-1, 3); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); n = np.bincount(inv); C_ = np.stack([np.bincount(inv, P.reshape(-1, 3)[:, i]) / n for i in range(3)], 1)[inv].reshape(P.shape); I = inv.reshape(-1, 3)
        ok = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); s = np.sort(I, 1); _, first = np.unique(s, axis=0, return_index=True); one = np.zeros(len(I), bool); one[first] = True; keep = big | ok & one
        M.parts[m] = [(q[i][0] if big[i] else C_[i], *q[i][1:]) for i in np.flatnonzero(keep)]
        if a is not None and len(a) == len(q): M.ao[m] = a[keep].ravel()
def out(n, S):
    if 1:
        for M in S:
            c = (THIN if LO else {('shaft', 'own_line0'): .026, ('shaft', 'own_line1'): .026, ('shaft', 'own_line2'): .026, ('shaft', 'walls'): .016}).get((n, M.name), 0); k = sum(map(len, M.parts.values())); c and hasattr(M, 'ao') and thin(M, c); c and print('thin', M.name, k, sum(map(len, M.parts.values())))
    for M in S:
        for m, q in M.parts.items(): bad = [t for t in q if not (np.isfinite(t[0]).all() and np.isfinite(t[1]).all() and np.isfinite(t[2]).all())]; bad and print("BAD", M.name, m, len(bad), bad[0][0])
    for M in S:
        if hasattr(M, 'ao'):
            for m, q in M.parts.items(): k = sum(1 for _ in q); h = np.ravel(M.ao.get(m, np.zeros(0))); M.ao[m] = np.concatenate([h, np.array([[1.] * 3 if t[5] < 0 else [t[5]] * 3 for t in q[len(h) // 3:]]).ravel()]) if len(h) < 3 * k else h
    for M in S:
        for k in list(M.parts):
            if k == 'evprint': M.parts['evn_print'] = M.parts.pop(k); M.ao['evn_print'] = M.ao.pop(k)
            if k in MINE: M.parts['evn_' + k] = M.parts.pop(k); M.ao['evn_' + k] = M.ao.pop(k)
    write_glb(os.path.join(MODELS, f'ev_{n}.glb.bin'), S); print('seconds', round(time.time() - t0))
def raw(M, mat, P, N, U, C, ao=-1):  # triangles as they are: P, N n x 3 x 3, U n x 3 x 2, C n x 3 (sqrt of linear colour)
    q = M.parts.setdefault(mat, []); c = P.mean(1); q.extend((P[i], N[i], U[i], C[i], c[i], ao) for i in range(len(P)))
def mat4_(at=(0, 0, 0), rot=(0, 0, 0), s=1.): A = np.eye(4); A[:3, :3] = Rm(rot) * (np.array(s) if np.ndim(s) else s); A[:3, 3] = at; return A
def lines_(n=0): return np.random.default_rng(n)
# ---- the game's own machines, bone by bone, coloured by their own paint
_rb = {}
def rig(kind='sentinel', lod=0):
    if (kind, lod) in _rb: return _rb[kind, lod]
    b = open(os.path.join(MODELS, f'enemy_{kind}.glb'), 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + l]); B_ = b[28 + l:]; DT = {5126: '<f4', 5122: '<i2', 5123: '<u2', 5121: 'u1', 5120: 'i1', 5125: '<u4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(DT[a['componentType']]); n = NC[a['type']]; st = v.get('byteStride', 0) or t.itemsize * n; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); r = np.stack([np.frombuffer(B_, t, n, o + k * st) for k in range(a['count'])]) if st != t.itemsize * n else np.frombuffer(B_, t, n * a['count'], o).reshape(-1, n)
        return r / float(np.iinfo(t).max) if a.get('normalized') else r
    img = lambda k: np.asarray(Image.open(os.path.join(MODELS, f'enemy_{kind}_{k}.webp')).convert('RGB')) / 255.; col, orm = img('col'), img('orm'); H, W = col.shape[:2]; H2, W2 = orm.shape[:2]
    mech = json.loads(next(n for n in j['nodes'] if n.get('extras', {}).get('mech'))['extras']['mech']); names = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]; R = {n: [] for n in names}
    bind = np.stack([np.linalg.inv(m.reshape(4, 4).T)[:3, 3] for m in np.asarray(acc(j['skins'][0]['inverseBindMatrices']), float)]); away = np.array([np.array(mech['at'][n], float) - bind[i] if n in mech['at'] else np.zeros(3) for i, n in enumerate(names)])  # loose plates are stored away from the body
    for p in j['meshes'][lod]['primitives']:
        a = p['attributes']; P, N, J, I = acc(a['POSITION']), acc(a['NORMAL']), acc(a['JOINTS_0']), acc(p['indices']).reshape(-1, 3); m = j['materials'][p['material']]['name'].split('.')[0]; U = acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(P), 2)); 
        u = U[I].mean(1); px, py = np.clip((u[:, 0] * W).astype(int), 0, W - 1), np.clip((u[:, 1] * H).astype(int), 0, H - 1); c = col[py, px]; q = orm[np.clip((u[:, 1] * H2).astype(int), 0, H2 - 1), np.clip((u[:, 0] * W2).astype(int), 0, W2 - 1)]; lin = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); lum = lin @ np.array([.3, .59, .11]); jn = J[I[:, 0], 0].astype(int)
        for k in np.unique(jn):
            for mt, f in ((('eye', None),) if m != 'body' else (('steel', q[:, 2] > .5), ('lacq', (q[:, 2] <= .5) & (lum > .28)), ('skin', (q[:, 2] <= .5) & (lum <= .28)))):
                s = jn == k; s = s if f is None else s & f
                if s.any(): R[names[k]].append((mt, P[I[s]] + away[k], N[I[s]], np.zeros((s.sum(), 3, 2)), np.sqrt(np.clip(lin[s] * (1. if mt != 'steel' else 1.25), .004, 1))))
    _rb[kind, lod] = (R, mech['parent'], {k: np.array(v) for k, v in mech['at'].items()}); return _rb[kind, lod]
BODY = ['hips', 'spine', 'chest', 'neck', 'head', 'plate', 'eyeL', 'bib', 'clavL', 'uarmL', 'farmL', 'handL', 'clavR', 'uarmR', 'farmR', 'handR', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR', 'padL', 'padR', 'cuisL', 'cuisR']
ARM = lambda s: ['uarm' + s, 'farm' + s, 'hand' + s]; LEG = lambda s: ['thigh' + s, 'cuis' + s, 'shin' + s, 'foot' + s]
def robot(M, base, bones=BODY, pose={}, lod=0, eyes=False, kind='sentinel', tint=None):  # base: 4x4 applied to the model (origin between its feet, looking to -z)
    R, par, at = rig(kind, lod if not LO else 1); G_ = {}
    def g(b):
        if b in G_: return G_[b]
        p = par.get(b); A = g(p) if p else np.eye(4); r = pose.get(b)
        if r is not None: T1, T2 = np.eye(4), np.eye(4); T1[:3, 3] = at[b]; T2[:3, 3] = -at[b]; Q = np.eye(4); Q[:3, :3] = Rm(r); A = A @ T1 @ Q @ T2
        G_[b] = A; return A
    for b in bones:
        A = base @ g(b); L_ = A[:3, :3]; n_ = L_ / np.cbrt(max(1e-9, abs(np.linalg.det(L_))))
        for mt, P, N, U, C in R.get(b, ()):
            if mt == 'eye':
                if not eyes: mt, C = 'ink', C * 0 + .1
                else: r = K.ATLAS['signs'][eyes]; mt = 'lamp'; U = U * 0 + np.array([(r[0] + r[2]) / 2, (r[1] + r[3]) / 2])
            raw(M, mt, P @ L_.T + A[:3, 3], N @ n_.T, U, C if tint is None or mt == 'eye' else C * tint)
def part(M, at, rot, bones, lod=1, kind='sentinel', s=1., root=None):  # one limb with its first joint at `at`
    c = rig(kind)[2][root or bones[0]]; T2 = np.eye(4); T2[:3, 3] = -c; robot(M, mat4_(at, rot, s) @ T2, bones, lod=lod, kind=kind)
# ---- scans
_sc = {}
def load(name, tris=None, only=None):
    key = (name, tris, only)
    if key in _sc: return _sc[key]
    bpy.ops.wm.read_factory_settings(use_empty=True); so = os.dup(1); dn = os.open(os.devnull, os.O_WRONLY); os.dup2(dn, 1)
    try: bpy.ops.import_scene.gltf(filepath=f'{SCAN}/{name}/m.gltf')
    finally: os.dup2(so, 1); os.close(so); os.close(dn)
    O = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'Icosphere' and (only is None or any(w in o.name for w in only.split('|')))]; n = sum(len(o.data.polygons) for o in O); want = tris if not LO else max(60, (tris or n) // 4); r = SR.get(name); P, N, U = [], [], []
    for o in O:
        if want and want < n:
            m = o.modifiers.new('d', 'DECIMATE'); m.ratio = max(.004, want / n)
        dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); W = np.array(o.matrix_world); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; lt = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('loops', lt); lv_ = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv_)
        cn = np.empty(len(me.corner_normals) * 3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3) @ np.linalg.inv(W[:3, :3]); cn /= np.linalg.norm(cn, axis=1, keepdims=True) + 1e-9; uv = np.zeros(len(me.loops) * 2)
        if me.uv_layers.active: me.uv_layers.active.data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2); f = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); P.append(f(co[lv_[lt]]).reshape(-1, 3, 3)); N.append(f(cn[lt]).reshape(-1, 3, 3)); U.append(uv[lt].reshape(-1, 3, 2))
    P, N, U = map(np.concatenate, (P, N, U)); U = np.clip(U, .002, .998) * np.array([r[2], r[3]]) + np.array(r[:2]) if r else U; _sc[key] = (P, N, U); return _sc[key]
def scan(M, name, at=(0, 0, 0), rot=(0, 0, 0), s=1., tris=None, only=None, tint='#ffffff', mat='scan', mid=False, gain=1.):  # y up, front to +z. mid: sits on the middle of its own footprint
    P, N, U = load(name, tris, only); R = Rm(rot); S = np.ones(3) * np.array(s); o = np.array([(P[..., 0].min() + P[..., 0].max()) / 2, P[..., 1].min(), (P[..., 2].min() + P[..., 2].max()) / 2]) if mid else 0; n = N / S; n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)
    raw(M, mat, ((P - o) * S) @ R.T + np.array(at, float), n @ R.T, U, np.tile(np.sqrt(srgb(tint) * gain), (len(P), 1)))
def pr(M, c, w, card, rot=(0, 0, 0), h=None, tint='#ffffff', off=0., ao=1.): r = PR[card]; h = h or w * (r[3] - r[1]) / (r[2] - r[0]); return M.quad(c, w, h, 'evprint', list(r), rot, tint, off, ao)
# ---- metalwork
def ibeam(M, a, b, h=.3, w=.16, mat='plate', tint=GR2, up=(0, 1, 0)):
    a, b = np.array(a, float), np.array(b, float); u = np.array(up, float); M.strut(a, b, .014, h, mat, tint, 0, up, False); [M.strut(a + u * s * (h / 2 - .008), b + u * s * (h / 2 - .008), w, .016, mat, tint, 0, up) for s in (-1, 1)]
def bolts(M, pts, n, r=.014, h=.010, mat='steel', tint='#9ea3a6'):  # hexagon heads standing on a face
    if LO: return
    d = np.array(n, float); [M.cyl(p, np.array(p, float) + d * h, r, 6, mat, tint) for p in pts]
def bundle(M, pts, n=5, r=.012, spread=.035, seed=0, tints=(BLK, '#1d1f22', '#3a3d40', '#8d2f1e', '#b9bdbf'), seg=5, mat='dark'):
    q = lines_(seed); P = np.array(fillet([np.array(p, float) for p in pts], .16, 5 if not LO else 3)); n = n if not LO else max(1, n // 3)
    for i in range(n): o = q.normal(0, spread * .5, 3); w = q.normal(0, spread * .22, (len(P), 3)); M.tube(P + o + w, r * q.uniform(.75, 1.25), seg, mat, tints[int(q.integers(len(tints)))])
def tray(M, a, b, w=.32, n=7, top=None, step=2.4, seed=0, tint='#a9adaf', cables=True):  # ladder tray with cables in it, hung from `top`
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; s = np.cross(d, (0, 1, 0)); s /= np.linalg.norm(s)
    for q in (-1, 1): M.strut(a + s * q * w / 2, b + s * q * w / 2, .012, .075, 'steel', tint)
    for t in np.arange(.15, L, .32 if not LO else 1.4): p = a + d * t; M.strut(p - s * w / 2, p + s * w / 2, .028, .012, 'steel', tint, caps=False)
    if top is not None: [(M.cyl(a + d * t + s * q * (w / 2 + .012), (a + d * t + s * q * (w / 2 + .012)) * (1, 0, 1) + (0, top, 0), .006, 5, 'steel', tint), None) for t in np.arange(.4, L, step) for q in (-1, 1)]; [M.strut(a + d * t - s * (w / 2 + .03) - (0, .045, 0), a + d * t + s * (w / 2 + .03) - (0, .045, 0), .04, .02, 'steel', tint) for t in np.arange(.4, L, step)]
    if cables:
        r_ = lines_(seed + 5); m = n if not LO else 3; k = max(3, int(L / 1.2)) if not LO else 3
        for i in range(m): o = (i + .5) / m * w * .86 - w * .43; P = [a + d * L * j / k + s * (o + r_.normal(0, .012)) + np.array([0, .02 + r_.uniform(0, .03), 0]) for j in range(k + 1)]; M.tube(P, r_.uniform(.009, .021) * (1.5 if LO else 1), 6, 'dark', (BLK, '#1b1d20', '#34373b', '#94979a', '#7a2f20')[int(r_.integers(5))])
def pipe(M, pts, r=.05, tint=GR1, mat='steel', flange=2.5, seg=12, clamp=None):
    P = [np.array(p, float) for p in pts]; M.tube(fillet(P, r * 3.2, 6), r, seg, mat, tint)
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b - a); d = (b - a) / L
        for t in np.arange(flange * .5, L - r * 4, flange) if not LO else (): c = a + d * t; M.cyl(c - d * .022, c + d * .022, r * 1.55, seg, mat, tint, .004)
def lightp(M, c, w, d, mat='lamp_week', sw='c_white', frame=WH, h=.10, face='d', baff=0):  # luminous panel: a tray with a set-in opal sheet
    r = K.ATLAS['signs'][sw]; m = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]; c = np.array(c, float); R = Rm(FACE[face]); q = lambda v: c + R @ np.array(v, float); f = FACE[face]
    for s in (-1, 1): M.box(q((s * (w / 2 + .02), 0, -h / 2 + .01)), (.04, d + .08, h + .02), 'coat', frame, .005, rot=f); M.box(q((0, s * (d / 2 + .02), -h / 2 + .01)), (w, .04, h + .02), 'coat', frame, .005, rot=f)
    M.quad(q((0, 0, -.018)), w, d, mat, [m[0], m[1], m[0], m[1]], f)
    for i in range(1, baff + 1): M.box(q((0, -d / 2 + d * i / (baff + 1), -.004)), (w, .010, .03), 'coat', frame, 0, rot=f)
def counter(M, c, digits, w=.62, rot=(0, 0, 0), tint=DK1):  # wheels with figures behind a slot
    n = len(digits); h = w / n * 1.32; Q = Mesh('c'); Q.b2((-w / 2 - .05, -h / 2 - .05, -.12), (w / 2 + .05, h / 2 + .05, -.012), 'coat', tint, .012); [Q.b2((-w / 2 - .05, s * (h / 2 + .01) - .02 * (s < 0) - .02 * (s > 0) + .01 * s, -.012), (w / 2 + .05, s * (h / 2 + .05), .02), 'steel', GR2, .004) for s in (-1, 1)]
    for i, k in enumerate(digits): x = -w / 2 + w * (i + .5) / n; pr(Q, (x, 0, -.004), w / n * .92, k if len(k) > 1 else 'n' + k, h=h)
    turn(M, Q, c, rot)
def turn(M, Q, at, rot=(0, 0, 0), s=1.):  # add another mesh turned any way
    R = Rm(rot); at = np.array(at, float)
    for m, q in Q.parts.items(): M.parts.setdefault(m, []).extend(((P * s) @ R.T + at, N @ R.T, U, C, R @ (c * s) + at, a) for P, N, U, C, c, a in q)
def frame4(M, x0, x1, y0, y1, z, w, d, mat='coat', tint=WH, b=.01):  # frame round an opening in a wall across z
    M.b2((x0 - w, y0, z - d), (x0, y1 + w, z + d), mat, tint, b); M.b2((x1, y0, z - d), (x1 + w, y1 + w, z + d), mat, tint, b); M.b2((x0, y1, z - d), (x1, y1 + w, z + d), mat, tint, b)
def crate(M, x, y, z, w, h, d, yaw=0, tint=GR1, mat='coat'):  # open tote with a rim
    Q = Mesh('k'); t = .012; Q.b2((-w / 2, 0, -d / 2), (w / 2, t, d / 2), mat, tint, 0); [Q.b2((s * w / 2 - t * (s > 0), 0, -d / 2), (s * w / 2 + t * (s < 0), h, d / 2), mat, tint, .003) for s in (-1, 1)]; [Q.b2((-w / 2, 0, s * d / 2 - t * (s > 0)), (w / 2, h, s * d / 2 + t * (s < 0)), mat, tint, .003) for s in (-1, 1)]; [Q.b2((s * w / 2 - .012, h - .025, -d / 2 - .01), (s * w / 2 + .012, h, d / 2 + .01), mat, tint, .003) for s in (-1, 1)]; [Q.b2((-w / 2 - .01, h - .025, s * d / 2 - .012), (w / 2 + .01, h, s * d / 2 + .012), mat, tint, .003) for s in (-1, 1)]; M.merge(Q, (x, y, z), yaw)
def scara(M, at, yaw, pose=(.6, 1.4, .3), s=1., tint=WH, joint=DK1, tool=0, up=0.):  # small jointed bench arm: base, two links, wrist, a tool. Returns nothing; for company, not for play
    Q = Mesh('s'); Q.lathe([(.075, 0), (.08, .012), (.066, .03), (.058, .11), (.062, .12)], 18, 'coat', tint); Q.lathe([(.05, .12), (.052, .125), (.052, .16), (.045, .17)], 18, 'dark', joint); a, b, c = pose; p0 = np.array([0, .165, 0]); L1, L2 = .30, .27; d1 = np.array([0, np.cos(a), np.sin(a)]); p1 = p0 + d1 * L1; d2 = np.array([0, np.cos(a + b), np.sin(a + b)]); p2 = p1 + d2 * L2; d3 = np.array([0, np.cos(a + b + c), np.sin(a + b + c)]); p3 = p2 + d3 * .10
    for p, r in ((p0, .046), (p1, .040), (p2, .030)): Q.cyl(p - (.052 * r / .046, 0, 0), p + (.052 * r / .046, 0, 0), r, 16, 'dark', joint, .006); [Q.cyl(p + (q * .052 * r / .046, 0, 0), p + (q * (.052 * r / .046 + .012), 0, 0), r * .72, 14, 'coat', tint, .004) for q in (-1, 1)]
    loft(Q, [(p0, .036, .040, 2.6), (p0 + d1 * L1 * .3, .032, .036, 2.6), (p1, .026, .030, 2.6)], 'coat', tint, 12); loft(Q, [(p1, .026, .030, 2.6), (p1 + d2 * L2 * .4, .022, .026, 2.6), (p2, .018, .021, 2.6)], 'coat', tint, 12); Q.cyl(p2, p3, .016, 10, 'steel', GR1)
    if tool == 0: [Q.strut(p3 + (q * .012, 0, 0), p3 + d3 * .06 + (q * .020, 0, 0), .008, .014, 'steel', GR1) for q in (-1, 1)]; Q.box(p3, (.05, .02, .03), 'dark', joint, .004)
    elif tool == 1: Q.cyl(p3, p3 + d3 * .09, .010, 8, 'steel', '#c9cdd0', 0, .002)
    else: Q.lathe([(.022, 0), (.026, .02), (.014, .04)], 12, 'dark', joint, p3); Q.cyl(p3, p3 + d3 * .05, .007, 8, 'steel', '#d8a060')
    LO or Q.tube(fillet([p0 + (.03, -.02, -.03), p0 + d1 * L1 * .5 + (.045, 0, -.05), p1 + (.045, 0, -.045), p1 + d2 * L2 * .6 + (.035, 0, -.03), p2 + (.02, 0, -.02)], .05, 5), .006, 5, 'dark', BLK); turn(M, Q, at, (up, yaw, 0), s)
def cover_tint(k): return ['#e6e8e8', '#dfe2e3', '#eceeee'][k % 3]
def steps(M, x0, x1, za, zb, n, y0, y1, mat, tint, nose=None, nt='#6a6e72'):  # flight from za up to zb
    d = (zb - za) / n; h = (y1 - y0) / n
    for i in range(n):
        z, y = za + d * i, y0 + h * i; sheet(M, (x0, y, z), (x1 - x0, 0, 0), (0, h, 0), mat, tint, 1.2) if d < 0 else sheet(M, (x1, y, z), (x0 - x1, 0, 0), (0, h, 0), mat, tint, 1.2)
        q = sorted((z, z + d)); sheet(M, (x0, y + h, q[1]), (x1 - x0, 0, 0), (0, 0, q[0] - q[1]), mat, tint, 1.2)
        if nose: M.b2((x0 + .03, y + h - .035, z - np.sign(d) * .012), (x1 - .03, y + h + .004, z + np.sign(d) * .045), nose, nt, .003)
def fl(M, x0, x1, z0, z1, y, mat, tint='#ffffff', step=1.): return sheet(M, (x0, y, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), mat, tint, step, at=(x0, -z1))
def ceil(M, x0, x1, z0, z1, y, mat, tint='#ffffff', step=1.2, holes=()): return sheet(M, (x0, y, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), mat, tint, step, holes)
def merge_down(M, Q, x, z, top, sink=.0): y = min(t[0][:, 1].min() for q in Q.parts.values() for t in q); M.merge(Q, (x, top - y - sink, z), 0)
