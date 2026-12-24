"""Shared kit for AXIOM's machines: hard-surface parts, procedural paint baked to one atlas, rigid one-bone skinning, two detail levels, GLB.
Model space: metres, Z up, the machine faces +Y, its right side is +X (in the game: faces -Z, right +X, Y up). Every part belongs to exactly one bone.
Right-side parts are built once and mirrored after the UV layout, so left and right share texels.  ENEMY_WORK=dir  FAST=1 for a quick look"""
import bpy, bmesh, math, os, json, time
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont
WORK = os.environ.get('ENEMY_WORK', '/tmp/enemy_work'); os.makedirs(WORK, exist_ok=True); FAST = bool(os.environ.get('FAST')); T0 = time.time()
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); D = bpy.data
log = lambda *a: print(f'[{time.time() - T0:5.1f}]', *a, flush=True)
V = lambda *a: Vector(a[0] if len(a) == 1 else a)
def cat(p, n):  # Catmull-Rom through rows of numbers
    p = np.asarray(p, float); m = len(p); o = []
    for q in np.linspace(0, m - 1, n):
        i = min(int(q), m - 2); t = q - i; a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)]
        if m == 2: o.append(b + (c - b) * t); continue
        o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def frame(d, up=(0, 1, 0)):  # columns: side, up, direction
    d = V(d).normalized(); u = V(up); u = u - d * u.dot(d); u = (V(1, 0, 0) - d * d.x if u.length < 1e-4 else u).normalized(); return Matrix((u.cross(d), u, d)).transposed()

class Kit:
    def __init__(s, name, bones, shift={}):  # bones: {name: (parent, head)}   shift: where detachable parts stand while the paint is baked
        bpy.ops.wm.read_factory_settings(use_empty=True); s.name = name; s.bones = {b: (p, V(h)) for b, (p, h) in bones.items()}; s.shift = {b: V(v) for b, v in shift.items()}; s.parts = []; s.grooves = []; s.decals = []; s.tint = {}; s.clean = 1  # clean: how much street is left on it, 1 = all
    def add(s, v, f, bone, mat, bevel=0, seg=1, mir=False, small=False, sharp=36, tex=1, xf=None):
        """mir: also build the mirrored twin (bone ...R -> ...L). small: left out of the far model. tex: texel density"""
        me = D.meshes.new('p'); me.from_pydata([tuple(a) for a in v], [], [tuple(int(i) for i in q) for q in f]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if xf is not None: bm.transform(xf)
        bm.to_mesh(me); bm.free(); o = D.objects.new(f'p{len(s.parts)}', me); bpy.context.scene.collection.objects.link(o)
        if bevel: m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(38); m.use_clamp_overlap = True; dg = bpy.context.evaluated_depsgraph_get(); n = D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = n; me = n
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(sharp)); s.parts.append(dict(o=o, bone=bone, mat=mat, mir=mir, small=small, tex=tex)); return o
    # ---- shapes. secs: rows of (x, y, z, rx, ry[, power]) = superellipse sections, first radius sideways, second along `up`
    def _rows(s, secs, nv, up, arc, nu, closed):
        secs = [tuple(q) + ((2.4,) if len(q) < 6 else ()) for q in secs]; R = cat(secs, nv); C = R[:, :3]; dr = np.gradient(C, axis=0); a = np.radians(np.linspace(arc[0], arc[1], nu, endpoint=not closed)); o = []
        for i, r in enumerate(R):
            F = frame(dr[i], up); c, k = np.sin(a), np.cos(a); p = 2 / r[5]; x = np.sign(c) * abs(c) ** p * r[3]; y = np.sign(k) * abs(k) ** p * r[4]; o.append(np.array([list(V(C[i]) + F.col[0] * X + F.col[1] * Y) for X, Y in zip(x, y)]))
        return np.array(o), C
    def loft(s, secs, bone, mat, nu=20, nv=8, up=(0, 1, 0), caps=True, **k):
        g, C = s._rows(secs, nv, up, (0, 360), nu, True); n, m = g.shape[:2]; f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
        if caps: f += [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]
        return s.add(g.reshape(-1, 3), f, bone, mat, **k)
    # an open plate that wraps part of the way round: angle 0 is `up` (forward by default), positive to the right
    def shell(s, secs, bone, mat, arc=(-110, 110), th=.006, nu=16, nv=9, up=(0, 1, 0), **k):
        o, C = s._rows(secs, nv, up, arc, nu, False); i_ = [tuple(q[:3]) + (q[3] - th, q[4] - th) + tuple(q[5:]) for q in secs]; i, _ = s._rows(i_, nv, up, arc, nu, False); n, m = o.shape[:2]; N = n * m; v = np.concatenate([o.reshape(-1, 3), i.reshape(-1, 3)]); f = []
        for a in range(n - 1):
            for b in range(m - 1): p = a * m + b; f += [(p, p + 1, p + m + 1, p + m), (N + p, N + p + m, N + p + m + 1, N + p + 1)]
            p = a * m; q = p + m - 1; f += [(p, p + m, N + p + m, N + p), (q, N + q, N + q + m, q + m)]
        for b in range(m - 1): p = b; q = (n - 1) * m + b; f += [(p, N + p, N + p + 1, p + 1), (q, q + 1, N + q + 1, N + q)]
        return s.add(v, f, bone, mat, **k)
    # a moulded cover: like shell, but its two side edges may run anywhere (rows of (from, to) degrees, one per section) and every edge rolls softly inwards
    def cover(s, secs, arcs, bone, mat, th=.007, roll=.006, nu=24, nv=22, up=(0, 1, 0), ends=(1, 1), sides=1, **k):
        secs = [tuple(q) + ((2.4,) if len(q) < 6 else ()) for q in secs]; e_ = lambda n: np.unique(np.concatenate([np.linspace(0, 1, n), [.004, .012, .025, .975, .988, .996]])); vs, us = e_(nv), e_(nu); m0 = len(secs); A0 = np.asarray(arcs, float); K = 40 * (m0 - 1) + 1; pick = lambda P: np.array([np.interp(vs, np.linspace(0, 1, K), c) for c in cat(P, K).T]).T
        R = pick(secs); A = pick(A0) if A0.ndim > 1 else np.repeat(A0[None], len(vs), 0); C = R[:, :3]; dr = np.gradient(C, vs, axis=0); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); O, I = [], []
        for i, r in enumerate(R):
            F = frame(dr[i], up); lo, hi = A[i]; w = max(hi - lo, 0); rad = (r[3] + r[4]) / 2; W = math.radians(w) * rad
            for u in us:
                a = math.radians(lo + w * u); c, q = math.sin(a), math.cos(a); p = 2 / r[5]; du = min(u, 1 - u) * W if sides and w < 359.9 else 9; dv = min(vs[i] * L if ends[0] else 9, (1 - vs[i]) * L if ends[1] else 9)
                if w > 354: du = 9 if w >= 359.9 else roll + (du - roll) * (360 - w) / 6 if du < roll else du
                d = 0
                for t in (du, dv): t = min(max(t / roll, 0), 1); d = max(d, 1 - math.sqrt(max(0, 1 - (1 - t) ** 2)))
                for G, e in ((O, d * th * .9), (I, th)): X = math.copysign(abs(c) ** p, c) * (r[3] - e); Y = math.copysign(abs(q) ** p, q) * (r[4] - e); G.append(V(C[i]) + F.col[0] * X + F.col[1] * Y)
        n, m = len(vs), len(us); N = n * m; v = O + I; f = []
        for a in range(n - 1):
            for b in range(m - 1): p = a * m + b; f += [(p, p + 1, p + m + 1, p + m), (N + p, N + p + m, N + p + m + 1, N + p + 1)]
            p = a * m; q = p + m - 1; f += [(p, p + m, N + p + m, N + p), (q, N + q, N + q + m, q + m)]
        for b in range(m - 1): p = b; q = (n - 1) * m + b; f += [(p, N + p, N + p + 1, p + 1), (q, q + 1, N + q + 1, N + q)]
        return s.add(v, f, bone, mat, sharp=k.pop('sharp', 50), **k)
    def box(s, c, h, bone, mat, bevel=.004, rot=None, taper=1, **k):
        v = [V(x * h[0] * (taper if z > 0 else 1), y * h[1] * (taper if z > 0 else 1), z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; M = Matrix.Translation(V(c)) @ (rot.to_4x4() if rot else Matrix()); return s.add(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], bone, mat, bevel=bevel, xf=M, **k)
    # outline in one plane pushed out along another axis. plane 'yz' -> extruded in x, etc.
    def prism(s, pts, a, b, bone, mat, plane='yz', bevel=.004, **k):
        I = dict(yz=(1, 2, 0), xz=(0, 2, 1), xy=(0, 1, 2))[plane]; n = len(pts); v = []
        for e in (a, b):
            for p in pts: q = [0, 0, 0]; q[I[0]], q[I[1]], q[I[2]] = p[0], p[1], e; v.append(q)
        return s.add(v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], bone, mat, bevel=bevel, **k)
    # turned part: (radius, height) pairs along an axis
    def lathe(s, prof, c, axis, bone, mat, n=20, a0=0, a1=360, **k):
        F = frame(axis, (0, 0, 1) if abs(V(axis).normalized().z) < .9 else (0, 1, 0)); full = abs(a1 - a0) >= 360; A = np.radians(np.linspace(a0, a1, n, endpoint=not full)); v = [V(c) + F.col[0] * (r * math.cos(t)) + F.col[1] * (r * math.sin(t)) + F.col[2] * h for r, h in prof for t in A]; m = len(prof); w = n if full else n - 1
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(w)]
        if full and prof[0][0] > 1e-5: f.append(tuple(range(n))[::-1])
        if full and prof[-1][0] > 1e-5: f.append(tuple(range((m - 1) * n, m * n)))
        return s.add(v, f, bone, mat, **k)
    def cyl(s, a, b, r, bone, mat, r2=None, n=14, ch=.15, **k):
        a, b = V(a), V(b); L = (b - a).length; r2 = r if r2 is None else r2; c = min(r, r2) * ch; return s.lathe([(r - c, 0), (r, c), (r2, L - c), (r2 - c, L)], a, b - a, bone, mat, n=n, **k)
    def ring(s, c, axis, R, r, bone, mat, n=24, m=8, a0=0, a1=360, flat=1, **k):  # torus or part of one
        p = [(R + r * math.cos(t), r * flat * math.sin(t)) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]; p.append(p[0]); F = frame(axis, (0, 0, 1) if abs(V(axis).normalized().z) < .9 else (0, 1, 0)); full = abs(a1 - a0) >= 360; A = np.radians(np.linspace(a0, a1, n, endpoint=not full)); v = [V(c) + F.col[0] * (x * math.cos(t)) + F.col[1] * (x * math.sin(t)) + F.col[2] * h for t in A for x, h in p[:-1]]; w = n if full else n - 1
        f = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(w) for j in range(m)]; f += [] if full else [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]; return s.add(v, f, bone, mat, **k)
    def tube(s, pts, r, bone, mat, n=8, nv=12, **k): return s.loft([tuple(p) + (r, r, 2) for p in pts], bone, mat, nu=n, nv=nv, up=(.13, .7, .31), **k)
    def ball(s, c, r, bone, mat, n=16, sq=(1, 1, 1), **k): a = np.linspace(-90, 90, n // 2 + 1); o = s.lathe([(max(r * math.cos(math.radians(t)), 0), r * math.sin(math.radians(t))) for t in a], (0, 0, 0), (0, 0, 1), bone, mat, n=n, xf=Matrix.Translation(V(c)) @ Matrix.Diagonal((*sq, 1)), **k); return o
    def joint(s, c, axis, r, w, bone, **k):  # exposed hinge: dark drum, steel cheeks, a cap screw
        c = V(c); a = V(axis).normalized(); s.lathe([(r * .82, -w), (r * .82, w)], c, a, bone, 'dark', **k)
        for q in (-1, 1): s.lathe([(r, 0), (r, w * .22), (r * .86, w * .34), (r * .55, w * .34), (r * .5, w * .22), (r * .28, w * .22), (r * .26, w * .40), (0, w * .40)], c + a * q * w * .9, a * q, bone, 'steel', **k)
    def piston(s, a, b, r, bone, t=.55, **k): a, b = V(a), V(b); m = a.lerp(b, t); s.cyl(a, m, r, bone, 'dark', n=10, **k); s.cyl(m, b, r * .55, bone, 'steel', n=8, **k); s.ball(a, r * 1.25, bone, 'steel', n=8, **k); s.ball(b, r * 1.15, bone, 'steel', n=8, **k)
    # paint details, in model space. groove: a cut line where a plane meets the surface, only inside a sphere. decal: printed text or marks, projected along an axis
    def groove(s, p, n, c, r, w=.0011): s.grooves.append((V(p), V(n).normalized(), V(c), r, w))
    def decal(s, img, c, w, h, axis='y', col=(.03, .035, .04), side=1): s.decals.append((img, V(c), w, h, axis, col, side))

# ---------------------------------------------------------------- paint: (colour, roughness, metal, wear, under-colour)
PAINT = dict(shell=((.74, .73, .69), .34, 0, 1, (.07, .075, .08)), accent=((.11, .27, .21), .38, 0, 1, (.45, .45, .44)), dark=((.030, .034, .040), .46, .25, .7, (.30, .31, .32)), steel=((.42, .43, .45), .30, 1, .3, (.62, .62, .62)), rubber=((.016, .017, .018), .78, 0, 0, (.03, .03, .03)), glass=((.006, .008, .011), .07, 0, 0, (.1, .1, .1)),
             copper=((.50, .22, .09), .36, 1, .2, (.7, .4, .2)), signal=((.62, .10, .035), .42, 0, 1, (.10, .10, .10)), armour=((.085, .095, .105), .40, .55, 1.2, (.46, .46, .46)), grey=((.30, .31, .31), .42, 0, 1, (.07, .075, .08)),
             gloss=((.84, .85, .86), .15, 0, .30, (.12, .125, .13)), piano=((.010, .011, .013), .11, 0, .25, (.06, .06, .065)))  # moulded white and black, lacquered
def paint(name, kit):
    m = D.materials.new('b_' + name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); L = T.links; col, rough, metal, wear, under = kit.tint.get(name, PAINT.get(name, PAINT['dark']))
    def N(t, **k): n = T.nodes.new('ShaderNode' + t); [setattr(n, a, b) for a, b in k.items()]; return n
    def put(sock, v): L.new(v, sock) if hasattr(v, 'links') else setattr(sock, 'default_value', v)
    def M(op, a, b=0., c=None, clamp=False): n = N('Math', operation=op, use_clamp=clamp); put(n.inputs[0], a); put(n.inputs[1], b); c is None or put(n.inputs[2], c); return n.outputs[0]
    def step(x, a, b): n = N('MapRange', interpolation_type='SMOOTHSTEP'); put(n.inputs[0], x); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return n.outputs[0]
    def mix(f, a, b): n = N('Mix', data_type='RGBA'); put(n.inputs[0], f); put(n.inputs[6], (*a, 1) if isinstance(a, tuple) else a); put(n.inputs[7], (*b, 1) if isinstance(b, tuple) else b); return n.outputs[2]
    def vec(op, a, b, o=0): n = N('VectorMath', operation=op); put(n.inputs[0], a); put(n.inputs[1], b); return n.outputs[o]
    P = N('TexCoord').outputs['Object']; geo = N('NewGeometry')
    def noise(sc, det=4, st=(1, 1, 1)): n = N('TexNoise'); mp = N('Mapping'); L.new(P, mp.inputs[0]); mp.inputs['Scale'].default_value = st; L.new(mp.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = sc / kit.scale; n.inputs['Detail'].default_value = det; return n.outputs[0]
    bv = N('Bevel', samples=4); bv.inputs[0].default_value = .0035 * kit.scale; edge = M('SUBTRACT', 1., vec('DOT_PRODUCT', bv.outputs[0], geo.outputs['Normal'], 1)); ao = N('AmbientOcclusion', samples=4 if FAST else 8); ao.inputs['Distance'].default_value = .07 * kit.scale; occ = M('SUBTRACT', 1., ao.outputs['AO'])
    fine, mid, big = noise(70, 6), noise(16, 5), noise(4.5, 3); up = N('SeparateXYZ'); L.new(P, up.inputs[0])
    w = M('MULTIPLY', step(M('ADD', M('MULTIPLY', step(edge, .012, .12), .75), M('MULTIPLY', M('SUBTRACT', mid, .5), 1.5)), .52, .68), min(1, wear)); chips = M('MULTIPLY', step(M('MULTIPLY', fine, M('ADD', M('ADD', M('MULTIPLY', mid, .9), .06), M('MULTIPLY', edge, .5))), .50, .53), .75 * min(1, wear)); w = M('MAXIMUM', w, chips)
    height = M('MULTIPLY', chips, -.35); base = mix(step(big, .3, .7), col, tuple(c * .88 for c in col))
    for img, c, sw, sh, ax, ink, side in kit.decals:
        t = N('TexImage', extension='CLIP', interpolation='Cubic'); t.image = img; q = N('SeparateXYZ'); L.new(vec('SUBTRACT', P, tuple(c)), q.inputs[0]); h, d = {'y': (0, 1), 'x': (1, 0), 'z': (0, 1)}[ax]; flip = {'y': -side, 'x': side, 'z': 1}[ax]; vv = q.outputs[1] if ax == 'z' else q.outputs[2]
        cb = N('CombineXYZ'); put(cb.inputs[0], M('MULTIPLY_ADD', q.outputs[h], flip / sw, .5)); put(cb.inputs[1], M('MULTIPLY_ADD', vv, 1 / sh, .5)); L.new(cb.outputs[0], t.inputs[0]); nn = N('SeparateXYZ'); L.new(geo.outputs['Normal'], nn.inputs[0]); depth = q.outputs[2] if ax == 'z' else q.outputs[d]
        k = M('MULTIPLY', t.outputs['Color'], M('MULTIPLY', M('GREATER_THAN', M('MULTIPLY', nn.outputs[2 if ax == 'z' else d], side), .25), M('LESS_THAN', M('ABSOLUTE', depth), .09 * kit.scale)))
        if name in ('shell', 'accent', 'grey', 'armour', 'gloss'): base = mix(M('MULTIPLY', k, step(fine, .30, .42)), base, ink)
    cut = 0.
    if name in ('shell', 'accent', 'armour', 'dark', 'grey', 'gloss', 'piano'):
        for p, n, c, r, gw in kit.grooves: d = M('ABSOLUTE', vec('DOT_PRODUCT', vec('SUBTRACT', P, tuple(p)), tuple(n), 1)); g = M('MULTIPLY', M('SUBTRACT', 1., step(d, gw * .6, gw * 1.5)), M('LESS_THAN', vec('LENGTH', vec('SUBTRACT', P, tuple(c)), (0, 0, 0), 1), r)); cut = M('MAXIMUM', cut, g)
        if kit.grooves: height = M('SUBTRACT', height, M('MULTIPLY', cut, 1.6))
    c = mix(w, base, under); grime = M('MULTIPLY', step(M('ADD', occ, M('MULTIPLY', M('SUBTRACT', mid, .5), .7)), .16, .85), .82, clamp=True); low = M('MULTIPLY', step(M('ADD', up.outputs[2], M('MULTIPLY', mid, -.25 * kit.scale)), kit.dust, 0.), .55); soot = M('MULTIPLY', step(M('MULTIPLY', noise(3.2, 6, (1.4, 1.4, .5)), M('ADD', big, .5)), .56, .80), .62)
    if kit.clean < 1: grime, low, soot = (M('MULTIPLY', q, kit.clean) for q in (grime, low, soot))
    c = mix(grime, c, (.030, .026, .022)); c = mix(M('MULTIPLY', low, .8), c, (.12, .105, .088)); c = mix(soot, c, (.018, .017, .017)); c = mix(M('MULTIPLY', cut, .9), c, (.008, .008, .009))
    ro = M('ADD', rough, M('MULTIPLY', M('SUBTRACT', mid, .5), .22 if name not in ('gloss', 'piano') else .05)); ro = M('MAXIMUM', ro, M('MULTIPLY', M('MAXIMUM', M('MAXIMUM', grime, soot), low), .8)); ro = M('ADD', M('MULTIPLY', w, .06), ro, clamp=True); me = M('MULTIPLY', M('ADD', metal, M('MULTIPLY', w, .55 if name != 'rubber' else 0)), M('SUBTRACT', 1., M('MULTIPLY', grime, .8)), clamp=True)
    orm = N('CombineColor'); L.new(M('POWER', ao.outputs['AO'], .8), orm.inputs[0]); L.new(ro, orm.inputs[1]); L.new(me, orm.inputs[2]); out = N('OutputMaterial'); E = {}
    for k, q in (('col', c), ('orm', orm.outputs[0])): e = N('Emission'); put(e.inputs[0], q); E[k] = e.outputs[0]
    b = N('Bump'); b.inputs['Strength'].default_value = .6; b.inputs['Distance'].default_value = .0012 * kit.scale; put(b.inputs['Height'], M('ADD', height, M('MULTIPLY', fine, .05))); L.new(bv.outputs[0], b.inputs['Normal']); df = N('BsdfDiffuse'); L.new(b.outputs[0], df.inputs['Normal']); E['nrm'] = df.outputs[0]; return dict(m=m, T=T, out=out.inputs[0], **E)
def text(lines, w=1024, h=256, bold=True):  # white on black, any size; lines: [(text, size, x, y)] in pixels
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); f = next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(p))
    for q in lines:
        if callable(q): q(d); continue
        t, s, x, y = q; ft = ImageFont.truetype(f, s); 
        for ch in t: d.text((x, y), ch, 255, font=ft); x += ft.getlength(ch) + s * .10
    p = f'{WORK}/t{abs(hash(str([q if not callable(q) else id(q) for q in lines]))) % 10 ** 9}.png'; im.convert('RGB').save(p); i = D.images.load(p); i.colorspace_settings.name = 'Non-Color'; return i

def active(objs):
    objs = objs if isinstance(objs, list) else [objs]; [o.select_set(False) for o in bpy.context.selected_objects]; [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; return objs[0]
def join(objs, name):
    o = active(objs)
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; return o
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def build(kit, size, near, far, scale=1, dust=.35, extras={}, q=(68, 70, 74)):
    """UVs, bake, mirror, near and far models of about so many triangles, armature, assets/models/enemy_<name>.glb + three webp"""
    kit.scale, kit.dust = scale, dust; size = S0 = size // 2 if FAST else size; sh = {}; sc = bpy.context.scene
    for p in kit.parts:
        o = p['o']; o.data.transform(Matrix.Translation(kit.shift.get(p['bone'], V(0, 0, 0)))); g = o.vertex_groups.new(name=p['bone']); g.add(range(len(o.data.vertices)), 1., 'REPLACE'); a = o.data.attributes.new('far', 'FLOAT', 'POINT'); a.data.foreach_set('value', [0. if p['small'] else 1.] * len(o.data.vertices))
        if p['mat'] not in sh: sh[p['mat']] = paint(p['mat'], kit) if p['mat'] not in ('glow', 'heat') else dict(m=D.materials.new(p['mat']))
        o.data.materials.append(sh[p['mat']]['m'])
    solid = [p for p in kit.parts if p['mat'] not in ('glow', 'heat')]; lit = [p for p in kit.parts if p['mat'] in ('glow', 'heat')]
    for p in kit.parts: p['o'].data.uv_layers.new(name='UVMap')
    for p in solid:
        active(p['o']); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0, area_weight=.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    active([p['o'] for p in solid]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for p in solid:
        k = p['tex'] * (.6 if p['small'] else 1); u = np.empty(len(p['o'].data.loops) * 2, np.float32); L = p['o'].data.uv_layers[0].data; L.foreach_get('uv', u); L.foreach_set('uv', u * k)
    active([p['o'] for p in solid]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.0022, shape_method='AABB' if FAST or len(solid) > 400 else 'CONVEX'); bpy.ops.object.mode_set(mode='OBJECT'); log('uv', len(solid), 'parts')
    dup = [];
    for p in solid: o = p['o'].copy(); o.data = p['o'].data.copy(); sc.collection.objects.link(o); dup.append(o)
    baker = join(dup, 'baker')  # one object: baking part by part is a hundred times slower
    twins = []
    for p in kit.parts:
        if not p['mir']: continue
        o = p['o'].copy(); o.data = p['o'].data.copy(); sc.collection.objects.link(o); o.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); o.data.flip_normals(); g = o.vertex_groups[0]; g.name = p['bone'][:-1] + 'L' if p['bone'].endswith('R') else p['bone']; twins.append(o)
    for p in kit.parts: p['o'].hide_render = True
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; b = sc.render.bake; b.margin = 5; b.margin_type = 'EXTEND'; files = {}
    for ps, smp, ql in (('nrm', 2, q[2]), ('col', 3, q[0]), ('orm', 4, q[1])):
        size = S0 // 2 if ps == 'orm' else S0; im = D.images.new(ps, size, size, is_data=ps != 'col'); im.colorspace_settings.name = 'sRGB' if ps == 'col' else 'Non-Color'; im.generated_color = dict(nrm=(.5, .5, 1, 1), col=(.05, .05, .05, 1), orm=(1, .5, 0, 1))[ps]
        for k, s in sh.items():
            if 'T' in s: T = s['T']; T.links.new(s[ps], s['out']); n = T.nodes.get('BAKE') or T.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = im; T.nodes.active = n; n.select = True
        sc.cycles.samples = 1 if FAST else smp;  active(baker); bpy.ops.object.bake(type='NORMAL' if ps == 'nrm' else 'EMIT', use_clear=False, margin=5); px = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(px); a = (np.clip(px.reshape(size, size, 4)[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8); i = Image.fromarray(a)
        files[ps] = f'{ROOT}/assets/models/enemy_{kit.name}_{ps}.webp' if not FAST else f'{WORK}/{kit.name}_{ps}.webp'; i.save(files[ps], quality=ql, method=6); log('baked', ps, os.path.getsize(files[ps]) // 1024, 'KB')
    D.objects.remove(baker); body = join([p['o'] for p in kit.parts] + twins, 'skin'); body.hide_render = False; me = body.data; nm = [m.name for m in me.materials]; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); chan = np.array([1 if n == 'glow' else 2 if n == 'heat' else 0 for n in nm])[mi]; mats = [D.materials.new(n) for n in ('body', 'glow', 'heat')][:3 if (chan == 2).any() else 2]
    bs = mats[0]; bs.use_nodes = True; me.materials.clear(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', chan.astype(np.int32)); m = body.modifiers.new('t', 'TRIANGULATE'); m.keep_custom_normals = True; active(body); bpy.ops.object.modifier_apply(modifier='t'); n0 = tris(body); m = body.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, near / n0); bpy.ops.object.modifier_apply(modifier='d'); body.data.set_sharp_from_angle(angle=math.radians(38)); log('near', n0, '->', tris(body))
    l1 = body.copy(); l1.data = body.data.copy(); l1.name = 'skin_lod1'; sc.collection.objects.link(l1); bm = bmesh.new(); bm.from_mesh(l1.data); lay = bm.verts.layers.float['far']; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[lay] < .5], context='VERTS'); bm.to_mesh(l1.data); bm.free(); m = l1.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, far / tris(l1)); active(l1); bpy.ops.object.modifier_apply(modifier='d'); l1.data.shade_smooth(); l1.data.set_sharp_from_angle(angle=math.radians(40)); log('far', tris(l1))
    if len({p.material_index for p in l1.data.polygons}) != len(mats): raise SystemExit('a light channel is missing from the far model')
    ar = D.armatures.new('rig'); ao = D.objects.new('rig', ar); sc.collection.objects.link(ao); active(ao); bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, h) in kit.bones.items(): e = ar.edit_bones.new(n); e.head = h + kit.shift.get(n, V(0, 0, 0)); e.tail = e.head + V(0, 0, .1)
    bpy.ops.object.mode_set(mode='OBJECT'); y = lambda v: [round(v[0], 5), round(v[2], 5), round(-v[1], 5)]
    ao['mech'] = json.dumps(dict(bones=list(kit.bones), parent={n: p for n, (p, h) in kit.bones.items() if p}, at={n: y(h) for n, (p, h) in kit.bones.items()}, **extras))
    for o in (body, l1): o.data.attributes.remove(o.data.attributes['far']); o.parent = ao; m = o.modifiers.new('a', 'ARMATURE'); m.object = ao
    out = f'{ROOT}/assets/models/enemy_{kit.name}.glb' if not FAST else f'{WORK}/{kit.name}.glb'; active([ao, body, l1]); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_yup=True, export_tangents=False, export_skins=True, export_animations=False, export_materials='EXPORT', export_image_format='NONE', export_extras=True, export_influence_nb=4, export_attributes=False)
    bpy.ops.wm.save_as_mainfile(filepath=f'{WORK}/{kit.name}.blend'); log('glb', os.path.getsize(out) // 1024, 'KB'); return out
def preview(kit, name, views, c=(0, 0, .95), dist=5, ortho=2.05, res=(520, 900), samples=10):  # clay turntable of the raw parts, before any bake
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.max_bounces = 2; s.render.resolution_x, s.render.resolution_y = res; w = D.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .12, .15, 1); tmp = []; ms = {}
    for p in kit.parts:
        if p['mat'] not in ms:
            m = ms[p['mat']] = D.materials.new('c'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
            if p['mat'] in ('glow', 'heat'): b.inputs['Emission Color'].default_value = (.05, .45, 1, 1) if p['mat'] == 'glow' else (1, .3, .05, 1); b.inputs['Emission Strength'].default_value = 5
            else: q = kit.tint.get(p['mat'], PAINT[p['mat']]); b.inputs['Base Color'].default_value = (*q[0], 1); b.inputs['Roughness'].default_value = q[1]; b.inputs['Metallic'].default_value = q[2]
        p['o'].data.materials.clear(); p['o'].data.materials.append(ms[p['mat']]); 
        if p['mir']: o = p['o'].copy(); o.scale.x = -1; s.collection.objects.link(o); tmp.append(o)
    cam = D.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = ortho; co = D.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; ims = []; ls = []
    for loc, e, colr, sz in (((-2.5, 3, 3.2), 260, (1, .82, .62), 1.2), ((3.5, -1, 2.4), 220, (.6, .8, 1), 1.0), ((1.2, 3.5, .8), 50, (.8, .9, 1), 2)): l = D.lights.new('l', 'AREA'); l.energy = e * (ortho / 2) ** 2; l.color = colr; l.size = sz; o = D.objects.new('l', l); s.collection.objects.link(o); ls.append((o, V(loc) * (ortho / 2)))
    for a in views:  # degrees round the machine, 0 = from the front
        r = Matrix.Rotation(math.radians(-a), 3, 'Z'); d = r @ V(0, 1, .14); co.location = V(c) + d * dist; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        for o, p in ls: o.location = V(c) + r @ p - V(0, 0, 1); o.rotation_euler = (V(c) - o.location).to_track_quat('-Z', 'Y').to_euler()
        s.render.filepath = f'{WORK}/_p.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(f'{WORK}/_p.png').convert('RGB'))
    W = Image.new('RGB', (sum(i.width for i in ims), res[1])); x = 0
    for i in ims: W.paste(i, (x, 0)); x += i.width
    W.save(f'{WORK}/{name}.png'); log('preview', name)
