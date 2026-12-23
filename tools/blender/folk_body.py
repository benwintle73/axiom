"""People for chapter 2, step 1: a body. Starts from the MakeHuman base mesh and shape targets (both CC0), mixed to an age, build and face, then re-boned to our 19 bones with the fingers posed.
Data (41 MB, not kept here): FOLK_MH=.../src/mpfb/data of https://github.com/makehumancommunity/mpfb2 (assets CC0)
Space: metres, Z up, the person faces +Y, their right side is +X (in the game: faces -Z, right +X, Y up), as for the machines"""
import os, json, gzip, math, functools
import numpy as np
MH = os.environ.get('FOLK_MH', '/tmp/folk_mh/src/mpfb/data')
BONES = ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'uarmL', 'farmL', 'handL', 'clavR', 'uarmR', 'farmR', 'handR', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR']
PARENT = [-1, 0, 1, 2, 3, 2, 5, 6, 7, 2, 9, 10, 11, 0, 13, 14, 0, 16, 17]
GE = {'pelvis': 'hips', 'spine_01': 'spine', 'spine_02': 'spine', 'spine_03': 'chest', 'neck_01': 'neck', 'head': 'head', **{f'{a}_{s}': f'{b}{s.upper()}' for s in 'lr' for a, b in (('clavicle', 'clav'), ('upperarm', 'uarm'), ('lowerarm', 'farm'), ('hand', 'hand'), ('thigh', 'thigh'), ('calf', 'shin'), ('foot', 'foot'), ('ball', 'foot'))}}
FING = ['thumb', 'index', 'middle', 'ring', 'pinky']
@functools.lru_cache(None)
def base():
    v, vt, f, ft, g, grp = [], [], [], [], [], ''
    for l in open(f'{MH}/3dobjs/base.obj'):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): grp = l.split()[1]
        elif l.startswith('f '): q = [p.split('/') for p in l.split()[1:]]; f.append([int(p[0]) - 1 for p in q]); ft.append([int(p[1]) - 1 for p in q]); g.append(grp)
    return np.array(v), np.array(vt), f, ft, g
@functools.lru_cache(None)
def target(name):
    p = f'{MH}/targets/{name}.target.gz'
    if not os.path.exists(p): return None
    a = np.array([[float(x) for x in l.split()] for l in gzip.open(p, 'rt') if l.strip() and l[0] != '#']); return (a[:, 0].astype(int), a[:, 1:]) if len(a) else None
def mix(v, lo, hi, m, M):  # one slider -> [(name, weight)]
    t = min(1, max(0, (v - m) / (M - m))); return [(n, w) for n, w in ((lo, 1 - t), (hi, t)) if n and w > 1e-3]
def shape(age=.6, gender=1, weight=.5, muscle=.5, height=.5, race=dict(caucasian=1), face={}):
    """age: .5 = 25 years, 1 = 90, .19 = 10. gender: 0 woman, 1 man"""
    v = base()[0].copy(); G = mix(gender, 'female', 'male', 0, 1); A = mix(age, 'baby', 'child', 0, .1875) if age < .1875 else mix(age, 'child', 'young', .1875, .5) if age < .5 else mix(age, 'young', 'old', .5, 1); U = mix(muscle, 'minmuscle', 'averagemuscle', 0, .5) if muscle < .5 else mix(muscle, 'averagemuscle', 'maxmuscle', .5, 1); W = mix(weight, 'minweight', 'averageweight', 0, .5) if weight < .5 else mix(weight, 'averageweight', 'maxweight', .5, 1); H = [('minheight', 1 - height * 2)] if height < .49 else [('maxheight', height * 2 - 1)] if height > .51 else []
    def put(n, w):
        t = target(n); 
        if t is None: print('no target', n) if 'macro' not in n else None; return
        v[t[0]] += t[1] * w
    for g, wg in G:
        for a, wa in A:
            for r, wr in race.items(): put(f'macrodetails/{r}-{g}-{a}', wg * wa * wr)
            for u, wu in U:
                for w, ww in W:
                    put(f'macrodetails/universal-{g}-{a}-{u}-{w}', wg * wa * wu * ww)
                    for h, wh in H: put(f'macrodetails/height/{g}-{a}-{u}-{w}-{h}', wg * wa * wu * ww * wh)
    for n, w in face.items(): put(n, w)
    return v
def groups(): return json.load(open(f'{MH}/mesh_metadata/basemesh_vertex_groups.json'))
def R(axis, a):
    x, y, z = axis / np.linalg.norm(axis); c, s = math.cos(a), math.sin(a); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
def body(fingers=(18, 22), grip=None, tall=1.0, **k):
    """-> dict(v, f, uv (per corner), w [n x 19], j {bone: head}, tips, eyes). fingers: how far each joint is curled beyond rest (left, right), degrees; or a list of 5 per hand"""
    raw = shape(**k); g = groups(); cen = lambda n: raw[g[n][0][0]:g[n][0][1] + 1].mean(0); S = .1 * tall; T = lambda p: np.stack([-p[..., 0], p[..., 2], p[..., 1]], -1) * S
    fl = T(raw[:13380])[:, 2].min(); V = T(raw); V[:, 2] -= fl; C = lambda n: T(cen(n)) - np.array([0, 0, fl]); n = len(V)
    wj = json.load(open(f'{MH}/rigs/standard/weights.game_engine.json'))['weights']; W = np.zeros((n, 19)); fw = {}
    for b, l in wj.items():
        if not l: continue
        a = np.array(l); i = a[:, 0].astype(int); m = GE.get(b); fw[b] = (i, a[:, 1]); s = b[-1].upper(); np.add.at(W[:, BONES.index(m or 'hand' + s)], i, a[:, 1])
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
    J = dict(hips=C('joint-pelvis'), spine=C('joint-spine-3'), chest=C('joint-spine-2'), neck=C('joint-neck'), head=C('joint-head')); 
    for s in 'lr':
        q = s.upper()
        for b, c in (('clav', 'clavicle'), ('uarm', 'shoulder'), ('farm', 'elbow'), ('hand', 'hand'), ('thigh', 'upper-leg'), ('shin', 'knee'), ('foot', 'ankle')): J[b + q] = C(f'joint-{s}-{c}')
        # fingers: rotate each joint about the axis across the palm
        fj = {(f, i): C(f'joint-{s}-finger-{a + 1}-{i}') for a, f in enumerate(FING) for i in (1, 2, 3, 4)}; across = fj['index', 1] - fj['pinky', 1]; along = fj['middle', 1] - J['hand' + q]; palm = np.cross(across, along) * (1 if s == 'l' else -1); palm /= np.linalg.norm(palm)  # out of the back of the hand
        cu = fingers[0 if s == 'l' else 1]; cu = [cu] * 5 if np.isscalar(cu) else cu; P = {}; M = {}
        for a, f in enumerate(FING):
            RR, off = np.eye(3), np.zeros(3)
            for i in (1, 2, 3):
                p = fj[f, i]; d = fj[f, i + 1] - p; ax = np.cross(palm, d) if f != 'thumb' else np.cross(palm * .5 - across / np.linalg.norm(across) * .85, d); ax = -ax / np.linalg.norm(ax); r = R(-ax, math.radians(cu[a] * (1 if f != 'thumb' else .55 + .2 * i)))  # towards the palm
                p2 = RR @ p + off; RR = RR @ r; off = p2 - RR @ p; M[f'{f}_0{i}_{s}'] = (RR.copy(), off.copy())
        acc = np.zeros((n, 3)); aw = np.zeros(n)
        for b, (r, o) in M.items(): i, w = fw[b]; acc[i] += (V[i] @ r.T + o) * w[:, None]; aw[i] += w
        V = np.where(aw[:, None] > 0, acc + V * (1 - np.clip(aw, 0, 1))[:, None], V); tip = [M[f'{f}_03_{s}'][0] @ fj[f, 4] + M[f'{f}_03_{s}'][1] for f in FING]; J['tips' + q] = np.array(tip); J['palm' + q] = palm; J['knk' + q] = (fj['index', 1] + fj['pinky', 1]) / 2; J['toe' + q] = C(f'joint-{s}-foot-2') if s else 0
    J['eyeL'], J['eyeR'] = C('joint-l-eye'), C('joint-r-eye'); J['mouth'] = C('joint-mouth'); J['jaw'] = C('joint-jaw'); J['crown'] = V[V[:13380, 2].argmax()].copy()
    v0, vt, f, ft, gr = base(); F, UV, tag = [], [], []
    for a, b, c in zip(f, ft, gr):
        if c == 'body' or c in ('helper-l-eye', 'helper-r-eye'): F.append(a); UV.append(vt[b]); tag.append(1 if 'eye' in c else 0)
    return dict(v=V, f=F, uv=UV, tag=np.array(tag), w=W, j=J, raw=raw, scale=S, floor=fl, grp=g)
