"""People for chapter 2, step 2: clothes. A garment starts as a distance field round the body (so much looser than the arms, a skirt that flares so), becomes a clean quad shell,
is cut open at hem, cuffs, neck and front, given a little too much cloth, and dropped on the body by the cloth solver: that is where every fold comes from. Hard things are lofted by hand.
A person is a list of parts, each with a fine mesh (for the bake), a light one (for the game) and weights to 19 bones + 8 cloth bones + 1 prop."""
import bpy, bmesh, math, os, time
import numpy as np
from mathutils import Vector, Matrix
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
import scipy.sparse as sp
from folk_body import body, BONES
D = bpy.data; T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:5.1f}]', *a, flush=True); FAST = bool(os.environ.get('FAST'))
CLOTH = ['skFL', 'skL', 'skBL', 'skBR', 'skR', 'skFR', 'tail', 'tail2']; ALL = BONES + CLOTH + ['prop']; I = {b: i for i, b in enumerate(ALL)}; NB = len(ALL)
ANG = dict(skFL=-32, skL=-90, skBL=-148, skBR=148, skR=90, skFR=32)  # degrees round the body, 0 = front, + = right
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def smin(*d, k=.03):
    r = d[0]
    for q in d[1:]: h = np.clip(.5 + .5 * (q - r) / k, 0, 1); r = q * (1 - h) + r * h - k * h * (1 - h)
    return r
def smax(a, b, k=.02): return -smin(-a, -b, k=k)
def rows(p, z):  # table [(z, a, b, ...)] -> columns at z, eased
    p = np.array(sorted(p), float); return [np.interp(z, p[:, 0], p[:, i]) for i in range(1, p.shape[1])]
def loft_sdf(q, table):  # table rows: z, centre x, centre y, rx, ry
    cx, cy, rx, ry = rows(table, q.z); return (np.sqrt(((q.x - cx) / rx) ** 2 + ((q.y - cy) / ry) ** 2) - 1) * np.minimum(rx, ry)
def seg(q, a, b, ra, rb=None):  # capsule with two radii
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; t = np.clip(((q.x - a[0]) * d[0] + (q.y - a[1]) * d[1] + (q.z - a[2]) * d[2]) / (d @ d), 0, 1); return np.sqrt((q.x - a[0] - d[0] * t) ** 2 + (q.y - a[1] - d[1] * t) ** 2 + (q.z - a[2] - d[2] * t) ** 2) - (ra + ((ra if rb is None else rb) - ra) * t)
def ball(q, c, r): r = np.broadcast_to(np.asarray(r, float), 3); return (np.sqrt(((q.x - c[0]) / r[0]) ** 2 + ((q.y - c[1]) / r[1]) ** 2 + ((q.z - c[2]) / r[2]) ** 2) - 1) * r.min()
def along(p, a, b): d = np.asarray(b, float) - a; return ((p - a) @ d) / (d @ d)
class Q:  # points with coordinates and lazily measured distances to parts of the body
    def __init__(s, P, pts, shape=None): s.P = P; s.p = pts.reshape(-1, 3); s.shape = shape or s.p.shape[:1]; s.x, s.y, s.z = (s.p[:, i].reshape(s.shape) for i in range(3)); s.c = {}
    def __getattr__(s, n):
        if n[0] == '_' or n not in s.P.tree: raise AttributeError(n)
        if n not in s.c:
            d, i = s.P.tree[n].query(s.p, workers=3, distance_upper_bound=.42); m = np.isfinite(d); d = np.where(m, d, .42); a, ia = s.P.tree['body'].query(s.p[m], workers=3) if n != 'body' else (d[m], i[m]); sgn = np.einsum('ij,ij->i', s.p[m] - s.P.sp[ia], s.P.sn[ia]); d[m] = np.where(sgn < 0, -d[m], d[m]); s.c[n] = d.reshape(s.shape)
        return s.c[n]
def nets(F, o, h):  # naive surface nets: one vertex per crossed cell, quads only
    S = F < 0; n = np.array(F.shape); c = np.zeros(n - 1, np.int8)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1): c += S[dx:n[0] - 1 + dx, dy:n[1] - 1 + dy, dz:n[2] - 1 + dz]
    act = np.argwhere((c > 0) & (c < 8)); idx = -np.ones(n - 1, np.int64); idx[tuple(act.T)] = np.arange(len(act)); acc = np.zeros((len(act), 3)); cnt = np.zeros(len(act)); i, j, k = act.T
    for ax in range(3):
        u, v = [a for a in range(3) if a != ax]
        for du in (0, 1):
            for dv in (0, 1):
                a = act.copy(); a[:, u] += du; a[:, v] += dv; b = a.copy(); b[:, ax] += 1; fa, fb = F[tuple(a.T)], F[tuple(b.T)]; m = (fa < 0) != (fb < 0); t = fa[m] / (fa[m] - fb[m]); p = a[m].astype(float); p[:, ax] += t; acc[m] += p; cnt[m] += 1
    v = acc / cnt[:, None] * h + o; f = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3; sl = [slice(None)] * 3; a = [slice(None)] * 3; a[ax] = slice(0, -1); b = [slice(None)] * 3; b[ax] = slice(1, None); m = S[tuple(a)] != S[tuple(b)]; e = np.argwhere(m); e = e[(e[:, u] > 0) & (e[:, w] > 0) & (e[:, u] < n[u] - 1) & (e[:, w] < n[w] - 1)]; r = []
        for du, dw in ((-1, -1), (0, -1), (0, 0), (-1, 0)): g = e.copy(); g[:, u] += du; g[:, w] += dw; r.append(idx[tuple(g.T)])
        q = np.stack(r, 1); flip = ~S[tuple(e.T)]; q[flip] = q[flip][:, ::-1]; f.append(q)
    return v, np.concatenate(f)
def adj(n, f):
    a = np.concatenate([f[:, [i, (i + 1) % f.shape[1]]] for i in range(f.shape[1])]); A = sp.coo_matrix((np.ones(len(a) * 2), (np.r_[a[:, 0], a[:, 1]], np.r_[a[:, 1], a[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; return A
def edges_open(f):  # border edges, directed as in their face
    e = np.concatenate([f[:, [i, (i + 1) % f.shape[1]]] for i in range(f.shape[1])]); k = np.sort(e, 1); _, inv, c = np.unique(k, axis=0, return_inverse=True, return_counts=True); return e[c[inv.ravel()] == 1]
def mesh_of(o): m = o.data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float), [tuple(p.vertices) for p in m.polygons]
def obj(v, f, name='o', smooth=True):
    me = D.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], [tuple(int(i) for i in q) for q in f]); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if smooth: me.shade_smooth()
    return o
def only(o): [q.select_set(False) for q in bpy.context.selected_objects]; o.select_set(True); bpy.context.view_layer.objects.active = o
def apply(o, kind, **k): m = o.modifiers.new('m', kind); [setattr(m, a, b) for a, b in k.items()]; only(o); bpy.ops.object.modifier_apply(modifier='m'); return o

class Person:
    def __init__(s, id, **k):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.id = id; s.b = b = body(**k); s.j = b['j']; s.v, s.W = b['v'], np.zeros((len(b['v']), NB)); s.W[:, :19] = b['w']; s.parts = []; s.rng = np.random.default_rng(abs(hash(id)) % 999); s.h = .0105 * (b['v'][:13380, 2].max() / 1.7) * (1.35 if FAST else 1)
        tri = np.array([t for f, g in zip(b['f'], b['tag']) if g == 0 for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]); s.tri = tri; w = b['w']; g = {'arms': [6, 7, 10, 11], 'hands': [8, 12], 'legs': [13, 14, 16, 17], 'feet': [15, 18], 'head': [3, 4], 'skull': [4], 'torso': [0, 1, 2, 5, 9], 'thighs': [13, 16]}
        a, bb, c = (s.v[tri[:, i]] for i in range(3)); nr = np.cross(bb - a, c - a); ar = np.linalg.norm(nr, axis=1) / 2; nr /= np.maximum(ar[:, None] * 2, 1e-12); rep = np.maximum(1, (ar / 3e-5).astype(int)); ti = np.repeat(np.arange(len(tri)), rep); r = np.random.default_rng(1).random((len(ti), 2)); fl = r.sum(1) > 1; r[fl] = 1 - r[fl]
        pts = a[ti] + (bb - a)[ti] * r[:, :1] + (c - a)[ti] * r[:, 1:]; vn = np.zeros_like(s.v); [np.add.at(vn, tri[:, i], nr * ar[:, None]) for i in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); s.vn = vn; bc = 1 - r.sum(1); s.sp = pts; s.sn = vn[tri[ti, 0]] * bc[:, None] + vn[tri[ti, 1]] * r[:, :1] + vn[tri[ti, 2]] * r[:, 1:]; s.tree = {'body': cKDTree(pts)}; pw = w[tri[ti]].mean(1)
        for n, ix in g.items(): m = pw[:, ix].sum(1) > .5; s.tree[n] = cKDTree(pts[m])
        s.vt = cKDTree(s.v[:13380]); s.col = []; o = obj(s.v[:13380], tri, 'collide'); s.collider(o); s.bodyO = o; s.hip = s.j['thighR'][2]; s.r = s.hip * .19
        for n, an in ANG.items(): t = math.radians(an); s.j[n] = np.array([math.sin(t) * s.r, s.j['hips'][1] + math.cos(t) * s.r * .8, s.hip + .05])
        s.j['tail'] = s.j['neck'] + [0, .09, -.02]; s.j['tail2'] = s.j['neck'] + [0, .11, -.2]; s.j['prop'] = s.j['knkR']
        P = s.v[:13380]; m = s.h * 5; lo, hi = P.min(0) - .16, P.max(0) + .16; lo[2] = -.03; lo[1] = min(lo[1], -.34); s.lo = lo; s.n = np.ceil((hi - lo) / s.h).astype(int); s.gridQ = None
    def grid(s):
        if s.gridQ is None: g = np.stack(np.meshgrid(*[s.lo[i] + np.arange(s.n[i]) * s.h for i in range(3)], indexing='ij'), -1); s.gridQ = Q(s, g.astype(float), g.shape[:3])
        return s.gridQ
    def q(s, p): return Q(s, np.asarray(p, float))
    def collider(s, o, t=.0025): m = o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = t; o.collision.cloth_friction = 4; s.col.append(o); o.hide_render = True
    def shell(s, fn, keep=None, relax=6, h=None):
        """fn(q) -> distance field. keep(q) -> > 0 where the cloth stays. Returns v, f with clean cut edges"""
        g = s.grid(); F = fn(g); v, f = nets(F, s.lo, s.h); A = adj(len(v), f); dg = np.asarray(A.sum(1)).ravel(); Fg = np.stack(np.gradient(F, s.h), 0)
        at = lambda a, p: map_coordinates(a, ((p - s.lo) / s.h).T, order=1, mode='nearest')
        for _ in range(relax):
            v = v * .5 + (A @ v / dg[:, None]) * .5; 
            for _ in range(2): d = at(F, v); gr = np.stack([at(Fg[i], v) for i in range(3)], 1); v = v - gr * (d / np.maximum((gr ** 2).sum(1), .1))[:, None]
        if keep is not None:
            k = keep(s.q(v)); m = (k > 0)[f].all(1); f = f[m]
            u = np.unique(f); re = -np.ones(len(v), int); re[u] = np.arange(len(u)); v, f = v[u], re[f]
            for _ in range(3):  # slide the ragged border to the exact cut, then even it out
                e = edges_open(f); b = np.unique(e); p = v[b]; k0 = keep(s.q(p)); gr = np.stack([(keep(s.q(p + np.eye(3)[i] * .002)) - k0) / .002 for i in range(3)], 1); st = gr * (k0 / np.maximum((gr ** 2).sum(1), .2))[:, None]; L = np.linalg.norm(st, axis=1, keepdims=True); st *= np.minimum(1, s.h * 1.5 / np.maximum(L, 1e-9)); v[b] -= st
                nb = {}; [(nb.setdefault(a, []).append(c), nb.setdefault(c, []).append(a)) for a, c in e]; v2 = v.copy()
                for _ in range(4):
                    for a, l in nb.items(): v2[a] = v[a] * .5 + v[l].mean(0) * .5
                    v = v2.copy()
        # keep the largest piece only
        n, lab = sp.csgraph.connected_components(adj(len(v), f), False); 
        if n > 1: c = np.bincount(lab); m = c[lab] >= c.max() * .3; f = f[m[f[:, 0]]]; u = np.unique(f); re = -np.ones(len(v), int); re[u] = np.arange(len(u)); v, f = v[u], re[f]
        return v, f
    def drape(s, v, f, grow=.05, bend=.4, stiff=15, frames=36, pin=None, mass=.25, press=0, damp=4, gravity=1, selfc=False, pinK=1.):
        n_ = normals(v, f); v = v + n_ * (.0022 * (np.sin(v[:, 0] * 61 + v[:, 2] * 37) * np.sin(v[:, 1] * 53 - v[:, 2] * 71) + .6 * np.sin(v[:, 0] * 113 + v[:, 1] * 97 + v[:, 2] * 131)))[:, None]; o = obj(v, f, 'cloth')  # a little unevenness, or perfect cloth never buckles
        if pin is not None: g = o.vertex_groups.new(name='pin'); w = np.clip(pin(s.q(v)), 0, 1); [g.add([int(i)], float(w[i]), 'REPLACE') for i in np.nonzero(w > .01)[0]]
        m = o.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = 5 if FAST else 7; c.mass = mass; c.tension_stiffness = c.compression_stiffness = stiff; c.shear_stiffness = stiff * .4; c.bending_stiffness = bend; c.air_damping = damp; c.tension_damping = c.compression_damping = 12; c.shear_damping = 12; c.bending_damping = 2; c.effector_weights.gravity = gravity; c.time_scale = 1
        if pin is not None: c.vertex_group_mass = 'pin'; c.pin_stiffness = pinK
        if press: c.use_pressure = True; c.uniform_pressure_force = press
        k = m.collision_settings; k.collision_quality = 3; k.distance_min = .003; k.use_self_collision = selfc; k.self_distance_min = .003; m.point_cache.frame_end = frames + 2; sc = bpy.context.scene; sc.frame_end = frames
        for fr, g_ in ((1, 0), (frames * .6, -grow)): c.shrink_min = g_; c.keyframe_insert('shrink_min', frame=fr)
        for i in range(1, frames + 1): sc.frame_set(i)
        dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); a = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3).astype(float); D.objects.remove(o); sc.frame_set(1); bad = ~np.isfinite(a).all(1); a[bad] = v[bad]; return a
    def wt(s, p, bones=None, k=14, smooth=0, f=None):
        d, i = s.vt.query(p, k=k, workers=3); w = 1 / (d + .012) ** 2; W = np.einsum('ij,ijk->ik', w, s.W[i]); W /= W.sum(1, keepdims=True)
        if bones: m = np.zeros(NB); m[[I[b] for b in bones]] = 1; W = W * m + 1e-6 * m; W /= W.sum(1, keepdims=True)
        if smooth and f is not None:
            A = adj(len(p), np.asarray(f)); dg = np.maximum(np.asarray(A.sum(1)).ravel(), 1)[:, None]
            for _ in range(smooth): W = W * .4 + (A @ W) / dg * .6
        return W
    def skirt(s, p, W, top, full, leg=0.):  # hand the cloth below the hips to six hanging bones; leg: how much stays on the thigh
        a = np.degrees(np.arctan2(p[:, 0], p[:, 1] - s.j['hips'][1])); k = 1 - sm(p[:, 2], full, top); S = np.zeros_like(W); n = list(ANG); A = np.array([ANG[b] for b in n])
        df = np.abs((a[:, None] - A + 180) % 360 - 180); w = np.clip(1 - df / 62, 0, 1) ** 1.5; w /= w.sum(1, keepdims=True); S[:, [I[b] for b in n]] = w; hip = np.zeros(NB); hip[0] = 1; low = p[:, 2] < s.j['hips'][2] + .1; k = k * (1 - np.minimum(1, W[:, [I[b] for b in ('uarmL', 'farmL', 'handL', 'uarmR', 'farmR', 'handR')]].sum(1) * 2))
        L = W.copy(); L[:, [I['shinL'], I['shinR'], I['footL'], I['footR']]] = 0; L /= np.maximum(L.sum(1, keepdims=True), 1e-6); return W * (1 - k)[:, None] + (S * (1 - leg) + L * leg) * k[:, None]
    def part(s, name, v, f, W, mat, tris, sub=1, thick=0, tex=1., wrap=0, two=True, ridge=False, keepnorm=False, **m):
        """v, f: fine mesh. thick: a turned edge along every opening. tris: how many the light model may have. mat: (kind, colour, ...) for folk_paint"""
        o = obj(v, f, name); 
        if W is not None: s.setw(o, W)
        if thick: apply(o, 'SOLIDIFY', thickness=thick, offset=-1, use_rim=True, use_rim_only=True)
        lo = o.copy(); lo.data = o.data.copy(); lo.name = name + '_lo'; bpy.context.scene.collection.objects.link(lo)
        if sub and not FAST: apply(o, 'SUBSURF', levels=sub)
        o.data.shade_smooth(); apply(lo, 'TRIANGULATE'); n = len(lo.data.polygons)
        if n > tris: apply(lo, 'DECIMATE', ratio=tris / n)
        lo.data.shade_smooth(); lo.hide_render = True; s.parts.append(dict(name=name, hi=o, lo=lo, mat=mat, tex=tex, m=m)); log(s.id, name, len(o.data.polygons), '->', len(lo.data.polygons)); return o
    def setw(s, o, W):
        W = np.where(W < .02, 0, W); 
        for b in range(NB):
            i = np.nonzero(W[:, b] > 0)[0]
            if len(i): g = o.vertex_groups.new(name=ALL[b]); [g.add([int(a)], float(W[a, b]), 'REPLACE') for a in i]
    def garment(s, name, fn, keep, mat, tris, sim={}, skirt=None, bones=None, thick=.006, solid=True, relax=6, **k):
        v, f = s.shell(fn, keep, relax); log(name, 'shell', len(v)); v = s.drape(v, f, **sim) if sim is not None else v; A = adj(len(v), f); dg = np.asarray(A.sum(1)).ravel()[:, None]; v = v * .7 + (A @ v) / dg * .3; W = s.wt(v, bones, smooth=5, f=f)
        if skirt: W = s.skirt(v, W, *skirt)
        s.part(name, v, f, W, mat, tris, thick=thick, **k); g = dict(v=v, f=f, W=W)
        if solid: s.collider(obj(v, f, name + '_c'))
        return g
    def patch(s, g, name, keep, mat, tris, off=.004, thick=.004, sim=None, **k):  # a piece laid on a garment: pockets, bands, plackets, a tabard
        v, f = g['v'], g['f']; m = (keep(s.q(v)) > 0)[f].all(1); f = f[m]; u = np.unique(f); re = -np.ones(len(v), int); re[u] = np.arange(len(u)); v, f, W = v[u].copy(), re[f], g['W'][u]
        for _ in range(3): e = edges_open(f); b = np.unique(e); p = v[b]; k0 = keep(s.q(p)); gr = np.stack([(keep(s.q(p + np.eye(3)[i] * .002)) - k0) / .002 for i in range(3)], 1); st = gr * (k0 / np.maximum((gr ** 2).sum(1), .2))[:, None]; L = np.linalg.norm(st, axis=1, keepdims=True); v[b] -= st * np.minimum(1, s.h * 1.2 / np.maximum(L, 1e-9))
        n = normals(v, f); A = adj(len(v), f); dg = np.asarray(A.sum(1)).ravel()[:, None]
        for _ in range(3): n = (A @ n) / dg
        v = v + n / np.linalg.norm(n, axis=1, keepdims=True) * off
        if sim: v = s.drape(v, f, **sim)
        s.part(name, v, f, W, mat, tris, thick=off + thick, **k); return dict(v=v, f=f, W=W)
    # ---- hard things: rows of sections as in the machine kit. bone: one name, or a function(points) -> weights
    def hard(s, name, v, f, bone, mat, tris, sub=0, bevel=0, **k):
        o = obj(v, f, 't'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        if bevel: apply(o, 'BEVEL', width=bevel, segments=2, limit_method='ANGLE', angle_limit=math.radians(40))
        v, f = mesh_of(o); D.objects.remove(o); W = np.zeros((len(v), NB)); 
        if callable(bone): W = bone(v)
        else: W[:, I[bone]] = 1
        o = s.part(name, v, f, W, mat, tris, sub=sub, **k)
        for q in (o, s.parts[-1]['lo']): q.data.set_sharp_from_angle(angle=math.radians(k.get('sharp', 42)))
        return o
    def move(s, bone, p): return np.asarray(p, float) + s.j[bone]
def normals(v, f):
    f = np.asarray(f); n = np.zeros_like(v); a = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, -1]] - v[f[:, 1]]); [np.add.at(n, f[:, i], a) for i in range(f.shape[1])]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def frame(d, up=(0, 1, 0)):
    d = np.asarray(d, float); d = d / np.linalg.norm(d); u = np.asarray(up, float); u = u - d * (u @ d); u = u if np.linalg.norm(u) > 1e-4 else np.array([1., 0, 0]) - d * d[0]; u /= np.linalg.norm(u); return np.cross(u, d), u, d
def cat(p, n):
    p = np.asarray(p, float); m = len(p); o = []
    for q in np.linspace(0, m - 1, n):
        i = min(int(q), m - 2); t = q - i; a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)]; o.append(b + (c - b) * t if m == 2 else .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def loft(secs, nu=20, nv=10, up=(0, 1, 0), caps=True):  # rows (x, y, z, r sideways, r along up[, power])
    R = cat([tuple(q) + ((2.,) if len(q) < 6 else ()) for q in secs], nv); C = R[:, :3]; dr = np.gradient(C, axis=0); a = np.linspace(0, 2 * math.pi, nu, endpoint=False); o = []
    for i, r in enumerate(R): x, u, _ = frame(dr[i], up); c, k = np.sin(a), np.cos(a); p = 2 / r[5]; o.append(C[i] + np.outer(np.sign(c) * abs(c) ** p * r[3], x) + np.outer(np.sign(k) * abs(k) ** p * r[4], u))
    f = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu)]; f += [tuple(range(nu))[::-1], tuple(range((nv - 1) * nu, nv * nu))] if caps else []; return np.concatenate(o), f
def lathe(prof, c, axis, n=20):
    x, y, d = frame(axis, (0, 0, 1) if abs(np.asarray(axis, float)[2]) < .8 else (0, 1, 0)); a = np.linspace(0, 2 * math.pi, n, endpoint=False); v = np.concatenate([np.asarray(c, float) + np.outer(np.cos(a) * r, x) + np.outer(np.sin(a) * r, y) + d * h for r, h in prof]); m = len(prof); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]; f += [tuple(range(n))[::-1]] if prof[0][0] > 1e-5 else []; f += [tuple(range((m - 1) * n, m * n))] if prof[-1][0] > 1e-5 else []; return v, f
def box(c, h, rot=None):
    v = np.array([[x * h[0], y * h[1], z * h[2]] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); v = v @ np.asarray(rot).T if rot is not None else v; return v + np.asarray(c, float), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def cyl(a, b, r, r2=None, n=14, ch=.12): a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); r2 = r if r2 is None else r2; c = min(r, r2) * ch; return lathe([(r - c, 0), (r, c), (r2, L - c), (r2 - c, L)], a, b - a, n)
def tube(p, r, nu=8, nv=14): r = [r] * len(p) if np.isscalar(r) else r; return loft([tuple(q) + (a, a, 2) for q, a in zip(p, r)], nu, nv, (.13, .7, .31))
def join(*l):
    v, f, n = [], [], 0
    for a, b in l: v.append(np.asarray(a)); f += [tuple(i + n for i in q) for q in b]; n += len(a)
    return np.concatenate(v), f
def mirror(p): v = p[0] * [-1, 1, 1]; return v, [q[::-1] for q in p[1]]
