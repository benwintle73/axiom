# The opening film: a city at peace across a river, then 03:17.   v/bin/python film.py FRAMES(e.g. 0,100 or 0-880) [spp] [scale%]     30 frames a second, exr to out/
import faulthandler; faulthandler.dump_traceback_later(25, repeat=True)
import bpy, bmesh, math, random, sys, os, json, time; import numpy as np; from mathutils import Vector as V, Matrix, Euler, Quaternion
os.chdir('/work/film'); a = sys.argv[1:]; FR = []
for q in a[0].split(','): x = [int(v) for v in q.split('-')]; FR += range(x[0], x[-1] + 1)
SPP = int(a[1]) if len(a) > 1 else 96; SCALE = int(a[2]) if len(a) > 2 else 100; random.seed(11); R = random.random; U = random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = bpy.context.collection; ss = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1, max(0, x)))
S.render.fps = 30; 
def drv(sock, expr): f = sock.driver_add('default_value'); f.driver.expression = expr
class G:  # small helper round one node tree
    def __init__(g, tree): g.t = tree; g.N = tree.nodes; g.L = tree.links
    def n(g, t, ins=None, **k):
        q = g.N.new('ShaderNode' + t); [setattr(q, a, v) for a, v in k.items()]
        for a, v in (ins or {}).items(): g.put(q.inputs[a], v)
        return q
    def put(g, s, v):
        if isinstance(v, bpy.types.NodeSocket): g.L.new(v, s)
        else: s.default_value = v
    def m(g, op, *v): q = g.n('Math', operation=op); [g.put(q.inputs[i], x) for i, x in enumerate(v)]; return q.outputs[0]
    def time(g, off=0): v = g.n('Value'); drv(v.outputs[0], f'frame/30+{off}'); return v.outputs[0]
def mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; g = G(m.node_tree); return m, g, g.N['Principled BSDF']
LAMP = "(1-min(1,max(0,(frame/30-{t0})/.12)))*(1 if frame/30<14.4 else 0)"  # lamps die, then come back red
def haze(m, g, k=.0024):  # the air between: warm from below while the city is awake, nothing in the dark, red after
    out = g.N['Material Output']; src = out.inputs[0].links[0].from_socket; lp = g.n('LightPath'); geo = g.n('NewGeometry'); z = g.n('SeparateXYZ', {0: geo.outputs['Position']}).outputs[2]
    d = g.m('MAXIMUM', g.m('SUBTRACT', lp.outputs['Ray Length'], 40.), 0.); f = g.m('SUBTRACT', 1., g.m('EXPONENT', g.m('MULTIPLY', d, -k))); lo = g.m('EXPONENT', g.m('MULTIPLY', z, -.0085)); f = g.m('MULTIPLY', f, g.m('ADD', .35, g.m('MULTIPLY', lo, .65)))
    col = g.n('CombineXYZ', {0: 0., 1: 0., 2: 0.}); em = g.n('Emission'); mixc = g.n('Mix', data_type='RGBA', blend_type='MIX'); hz = g.n('RGB'); hz.name = 'HAZE'; g.L.new(hz.outputs[0], em.inputs[0]); ev = g.n('Value'); ev.name = 'HAZEK'; g.L.new(g.m('MULTIPLY', ev.outputs[0], g.m('ADD', .22, g.m('MULTIPLY', lo, .9))), em.inputs[1])
    mx = g.n('MixShader', {0: g.m('MULTIPLY', f, g.m('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']))}); g.L.new(src, mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], out.inputs[0]); return m
def flat(name, c, r=.8, metal=0, hz=False): m, g, b = mat(name); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal; return haze(m, g) if hz else m
def glow(name, warm, s, t0=9.3, hz=False, red=1.1):
    m, g, b = mat(name); b.inputs['Base Color'].default_value = (0, 0, 0, 1); e = b.inputs['Emission Strength']; drv(e, f'{s}*{LAMP.format(t0=t0)}+(0 if frame/30<14.4 else {s * red})')
    for i in range(3): pass
    c = g.n('CombineColor'); L = (1, .035, .015)
    for i in range(3): drv(c.inputs[i], f'{warm[i]} if frame/30<14 else {L[i]}')
    g.L.new(c.outputs[0], b.inputs['Emission Color']); return haze(m, g) if hz else m
def tex(id, kind, data=False):
    im = bpy.data.images.load(f'/work/film/ph/{id}_{kind}.jpg'); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return im
exec(open('facade.py').read())
FAC = facade(0); STONE = flat('stone', (.30, .29, .28), hz=True); DARK = flat('dark', (.02, .022, .025), .5, .6, hz=True); LED = glow('led', (1, .70, .40), 2.6, 9.9, True); WHITE = glow('white', (.75, .88, 1), 2.0, 10.6, True); AVI = glow('avi', (1, .06, .03), 60, 99, True, 1); PATH = glow('path', (1, .66, .34), 34, 9.5, True)
def rr(cx, cy, a, b, rot, r=.25, n=5):
    p = []; q = min(a, b) * r
    for sx, sy, s0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n): t = math.radians(s0 + 90 * i / max(1, n - 1)) if n > 1 else math.radians(s0 + 45); p.append((sx * (a - q) + q * math.cos(t), sy * (b - q) + q * math.sin(t)))
    c, s = math.cos(rot), math.sin(rot); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in p]
class Mesh:  # one big mesh with metres along the wall for the facade
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.at = []; s.mi = []
    def ring(s, zr, st, seed, top, mi=0, cap=True, mid=0):
        n = len(zr[0][1]); o = len(s.v); [s.v.extend((x, y, z) for x, y in r) for z, r in zr]; r0 = zr[0][1]; per = [0]
        for i in range(n): p, q = r0[i], r0[(i + 1) % n]; per.append(per[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        for k in range(len(zr) - 1):
            for i in range(n):
                j = (i + 1) % n; s.f.append((o + k * n + i, o + k * n + j, o + (k + 1) * n + j, o + (k + 1) * n + i)); z0, z1 = zr[k][0], zr[k + 1][0]; s.uv += [(per[i], z0), (per[i + 1], z0), (per[i + 1], z1), (per[i], z1)]; s.at.append((seed, st, mid, top)); s.mi.append(mi)
        if cap: e = o + (len(zr) - 1) * n; s.f.append(tuple(range(e, e + n))); s.uv += [(0, 0)] * n; s.at.append((seed, st, mid, top)); s.mi.append(1)
    def make(s, name, mats):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', s.mi); u = me.attributes.new('uvm', 'FLOAT_VECTOR', 'CORNER'); u.data.foreach_set('vector', np.array([(x, y, 0) for x, y in s.uv], np.float32).ravel())
        for k, n in enumerate(('seed', 'style', 'mid', 'top')): u = me.attributes.new(n, 'FLOAT', 'FACE'); u.data.foreach_set('value', np.array(s.at, np.float32)[:, k].copy())
        o = bpy.data.objects.new(name, me); C.objects.link(o); return o
def box(M, x, y, z, a, b, c, rot=0, mi=1): M.ring([(z, rr(x, y, a, b, rot, .02, 1)), (z + c, rr(x, y, a, b, rot, .02, 1))], 9, 0, 0, mi)
CITY = Mesh(); BUSH = []; RED = []
def tower(x, y, a, b, h, rot, kind, near):
    sd = R() * 90; st = random.choice([0, 0, 1, 2]) if h > 70 else random.choice([0, 1, 1, 2]); fh = 3.9 if st == 0 else 3.15; h = round(h / fh) * fh; mid = min(1, abs(x + 20) / 330) * .9 + R() * .1; n = max(2, int(h / fh)) if near else 1
    def body(z0, z1, fn, r=.12, nn=2):
        k = max(1, int(round((z1 - z0) / fh))) if near or kind in (1, 2) else 1; Z = [z0 + (z1 - z0) * i / k for i in range(k + 1)]; CITY.ring([(z, rr(*fn(z), r, nn)) for z in Z], st, sd, z1, 0, True, mid)
        if near and st: # a slab lip at every floor, or a balcony
            for i in range(1, k): q = fn(Z[i]); CITY.ring([(Z[i] - .16, rr(q[0], q[1], q[2] + .5, q[3] + .5, q[4], r, nn)), (Z[i] + .12, rr(q[0], q[1], q[2] + .5, q[3] + .5, q[4], r, nn))], 9, 0, 0, 1)
        elif near: # fins down a curtain wall
            q = fn(z0); P = rr(*q, r, nn)
            if kind not in (1, 2):
                for i in range(len(P)):
                    p0, p1 = V(P[i]), V(P[(i + 1) % len(P)]); L = (p1 - p0).length; m_ = int(L / 6.2)
                    for t in range(1, m_): c = p0.lerp(p1, t / m_); box(CITY, c.x, c.y, z0 + 9, .16, .38, z1 - z0 - 9, math.atan2(p1.y - p0.y, p1.x - p0.x), 2)
        q = fn(z1); CITY.ring([(z1, rr(q[0], q[1], q[2] + .25, q[3] + .25, q[4], r, nn)), (z1 + 1.3, rr(q[0], q[1], q[2] + .25, q[3] + .25, q[4], r, nn))], 9, 0, 0, 1)
        if R() < .45: CITY.ring([(z1 + .2, rr(q[0], q[1], q[2] + .4, q[3] + .4, q[4], r, nn)), (z1 + .55, rr(q[0], q[1], q[2] + .4, q[3] + .4, q[4], r, nn))], 9, 0, 0, random.choice([3, 3, 4]), False)
    if kind == 0:
        z = 0; k = random.randint(2, 4)
        for i in range(k):
            f = 1 - i * .17; z1 = round(h * ((i + 1) / k) ** .85 / fh) * fh; body(z, z1, lambda q, f=f: (x + i * a * .05, y, a * f, b * f, rot)); 
            if i < k - 1:
                for _ in range(26 if near else 8): t = R() * 6.28; BUSH.append((x + math.cos(t) * a * f * .93, y + math.sin(t) * b * f * .93, z1 + 1.2, U(1.1, 2.6)))
            z = z1
    elif kind == 1: body(0, h, lambda q: (x, y, a * (1 - .34 * (q / h) ** 1.6), b * (1 - .34 * (q / h) ** 1.6), rot + q / h * .8), .4, 5)
    elif kind == 2: body(0, h, lambda q: (x + a * .4 * (q / h) ** 2, y, a * math.sqrt(max(.10, 1 - (q / h) ** 2.6 * .9)), b, rot), .3, 4)
    else: body(0, h, lambda q: (x, y, a, b, rot)); body(h + 1, h + 1 + fh * 2, lambda q: (x, y, a * .62, b * .62, rot))
    for _ in range(random.randint(2, 5)): box(CITY, x + U(-.4, .4) * a, y + U(-.4, .4) * b, h + 1, U(1, 3), U(1, 3), U(1.5, 4), rot, 2)
    if h > 120 and R() < .6: H = U(14, 40); CITY.ring([(h, rr(x, y, .6, .6, 0, .3, 1)), (h + H, rr(x, y, .14, .14, 0, .3, 1))], 9, 0, 0, 2); RED.append((x, y, h + H))
    elif h > 90: RED.append((x + a * .7, y - b * .7, h + 2.4))
for row, (y, n, w) in enumerate([(98, 19, 330), (142, 21, 400), (205, 25, 520), (300, 30, 700), (430, 34, 950), (620, 40, 1300)]):
    for i in range(n):
        x = -w + 2 * w * (i + .5) / n + U(-5, 5); mid = math.exp(-((x + 30) / (w * .36)) ** 2); h = [21, 34, 52, 78, 104, 130][row] * U(.6, 1.35) + mid * [8, 40, 84, 118, 130, 110][row] * U(.3, 1.3); s = w / n; tower(x, y + U(-9, 9), s * U(.62, .88), s * U(.5, .75), h, U(-.12, .12) if row < 3 else U(-.4, .4), random.choice([0, 0, 3, 3, 3, 1, 2]) if row else random.choice([0, 3, 3]), row < 3)
CITY.make('city', [FAC, STONE, DARK, LED, WHITE]); M = Mesh()
M.ring([(-3, rr(0, 380, 1500, 313, 0, .005, 1)), (2, rr(0, 380, 1500, 313, 0, .005, 1))], 9, 0, 0, 1); M.ring([(1.0, rr(0, 66.9, 1400, .15, 0, .02, 1)), (1.25, rr(0, 66.9, 1400, .15, 0, .02, 1))], 9, 0, 0, 6, False)  # far quay, a line of light along it
M.ring([(3.05, rr(0, 67.6, 1400, .05, 0, .02, 1)), (3.15, rr(0, 67.6, 1400, .05, 0, .02, 1))], 9, 0, 0, 2)
for i in range(150): x = -450 + i * 6; box(M, x, 69.8, 2, .07, .07, 5.2, 0, 2) if i % 2 == 0 else None; i % 2 == 0 and box(M, x, 69.8, 7.2, .42, .42, .16, 0, 5)
for i in range(90): # bridge: a slim deck, cables, a pylon
    t = i / 89; px, py = 62 + t * 46, -70 + t * 150; z = 10 + 7 * math.sin(t * math.pi); box(M, px, py, z, 5, 1.0, .8, -.29, 1); box(M, px, py, z + .82, .05, 1.0, .07, -.29, 3) if i % 2 else None; box(M, px - 4.6, py, z + .8, .05, .05, 1.1, -.29, 2); box(M, px - 4.6, py, z + 1.9, .05, 1.0, .06, -.29, 2)
M.make('works', [FAC, STONE, DARK, LED, WHITE, PATH, glow('quay', (1, .70, .42), .55, 9.6, True)])
# green: real trees, shared
def gltf(f):
    was = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); return [o for o in bpy.data.objects if o not in was]
def asset(id): fs = [f for f in os.listdir(f'ph/{id}') if f.endswith('.gltf')]; return gltf(f'ph/{id}/{fs[0]}')
def lone(objs, name):  # joined, applied, out of sight: to be used many times
    ms = [o for o in objs if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); me = o.data; [bpy.data.objects.remove(q) for q in list(objs) if q.name in bpy.data.objects and q != o] if False else None; o.hide_render = True; me.name = name; return me, o
def spot(me, x, y, z, s, r=None): o = bpy.data.objects.new('i', me); o.location = (x, y, z); o.scale = (s, s, s); o.rotation_euler = (0, 0, U(0, 6.28) if r is None else r); C.objects.link(o); return o
TREES = {}
for id in ('tree_small_02', 'jacaranda_tree', 'shrub_02'):
    if os.path.isdir('ph/' + id):
        o = asset(id); ms = [q for q in o if q.type == 'MESH']
        if len(ms) > 1 and id.startswith('shrub'): ms = ms[:1]
        TREES[id], keep = lone(ms, id); zs = [v.co.z for v in TREES[id].vertices]; print(id, 'high', max(zs) - min(zs), len(TREES[id].polygons))
def hazed(me):
    for i, m in enumerate(me.materials): m and m.use_nodes and haze(m, G(m.node_tree))
if 'tree_small_02' in TREES:
    far = TREES['tree_small_02'].copy(); far.materials.clear(); [far.materials.append(m.copy()) for m in TREES['tree_small_02'].materials]; hazed(far); H = max(v.co.z for v in far.vertices)
    for i in range(150): spot(far, -450 + i * 6 + U(-1.5, 1.5), 74 + U(-2, 5), 2, U(8, 13.5) / H)
    for x, y, z, r in BUSH: spot(far, x, y, z - .3, r * 1.6 / H)
rm = bpy.data.meshes.new('r'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.55); bm.to_mesh(rm); rm.materials.append(AVI)
for i, p in enumerate(RED): o = spot(rm, *p, 1); [(setattr(o, 'scale', (s, s, s)), o.keyframe_insert('scale', frame=f)) for f, s in [(k * 45 + (i * 7) % 20 + d, v) for k in range(-1, 21) for d, v in ((0, .25), (8, 1), (20, 1), (30, .25))]]
# river
m, g, b = mat('river'); b.inputs['Base Color'].default_value = (.004, .009, .014, 1); b.inputs['Roughness'].default_value = .035; b.inputs['IOR'].default_value = 1.33; p = g.n('NewGeometry').outputs['Position']; t = g.time()
def wave(sx, sy, sc, sp, rot): q = g.n('Mapping', {0: p, 'Rotation': (0, 0, rot), 'Scale': (sx, sy, 1)}); return g.n('TexNoise', {'Vector': q.outputs[0], 'W': g.m('MULTIPLY', t, sp), 'Scale': sc, 'Detail': 3., 'Roughness': .55}, noise_dimensions='4D').outputs[0]
h = g.m('ADD', g.m('MULTIPLY', wave(.22, 1, .30, .35, .1), 1.), g.m('ADD', g.m('MULTIPLY', wave(.30, 1.2, .9, .6, -.12), .55), g.m('MULTIPLY', wave(.5, 1.3, 3.2, .9, .15), .16))); bp = g.n('Bump', {'Strength': .75, 'Distance': 1.0, 'Height': h}); g.L.new(bp.outputs[0], b.inputs['Normal'])
me = bpy.data.meshes.new('w'); me.from_pydata([(-1500, -300, 0), (1500, -300, 0), (1500, 68, 0), (-1500, 68, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); C.objects.link(bpy.data.objects.new('w', me))
# the near bank: wet paving, a proper railing, lamps, a bench
def paved(id, s, wet=.5, hz=False):
    m, g, b = mat(id); p = g.n('NewGeometry').outputs['Position']; mp = g.n('Mapping', {0: p, 'Scale': (1 / s, 1 / s, 1 / s)}).outputs[0]; I = lambda k, d: g.n('TexImage', {0: mp}, image=tex(id, k, d)).outputs[0]
    pud = g.n('ValToRGB', {0: g.n('TexNoise', {'Vector': p, 'Scale': .42, 'Detail': 4.}).outputs[0]}); pud.color_ramp.elements[0].position = .46; pud.color_ramp.elements[1].position = .60; w = g.m('MULTIPLY', pud.outputs[0], wet); r = g.n('Mix', data_type='FLOAT'); g.put(r.inputs[0], w); g.put(r.inputs[2], g.m('MULTIPLY', I('rough', True), .62)); g.put(r.inputs[3], .03); g.L.new(r.outputs[0], b.inputs['Roughness'])
    c = g.n('Mix', data_type='RGBA', blend_type='MULTIPLY'); c.inputs[0].default_value = 1.; g.L.new(I('diff', False), c.inputs[6]); k = g.m('SUBTRACT', .62, g.m('MULTIPLY', w, .35)); g.L.new(g.n('CombineColor', {0: k, 1: k, 2: k}).outputs[0], c.inputs[7]); g.L.new(c.outputs[2], b.inputs['Base Color'])
    nm = g.n('NormalMap', {0: g.m('SUBTRACT', 1., g.m('MULTIPLY', w, .95)), 1: I('nor_gl', True)}); g.L.new(nm.outputs[0], b.inputs['Normal']); return m
def slab(name, x0, y0, z0, x1, y1, z1, m, bev=.015):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', V(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))) for v in bm.verts]; bev and bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, affect='EDGES'); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); uv = me.uv_layers.new(); 
    for l in me.loops: c = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (c.x, c.y)
    me.materials.append(m); o = bpy.data.objects.new(name, me); C.objects.link(o); return o
def rod(p0, p1, r, m, n=12, r1=None):
    a, b = V(p0), V(p1); bm = bmesh.new(); bmesh.ops.create_cone(bm, segments=n, radius1=r, radius2=r if r1 is None else r1, depth=(b - a).length, cap_ends=True); me = bpy.data.meshes.new('rod'); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(q, 'use_smooth', len(q.vertices) == 4) for q in me.polygons]; o = bpy.data.objects.new('rod', me); o.location = (a + b) / 2; o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); C.objects.link(o); return o
PAVE = paved('large_grey_tiles', 2.4); GRAN = flat('granite', (.19, .185, .18), .38); STEEL = flat('steel', (.06, .065, .07), .32, .9); WOOD = flat('wood', (.20, .105, .05), .42); NEARL = glow('nearlamp', (1, .70, .40), 46, 9.4); STRIP = glow('strip', (1, .72, .42), 1.6, 9.45)
slab('near', -200, -130, -3, 200, -87.2, 1.2, PAVE, 0); slab('kerb', -200, -87.2, -3, 200, -86.3, 1.32, GRAN, .03)
for i in range(-26, 27): x = i * 1.6 + 1.35; slab('post', x - .022, -86.78, 1.32, x + .022, -86.70, 2.28, STEEL, .006)
slab('rail', -45, -86.83, 2.28, 45, -86.65, 2.325, WOOD, .012); slab('under', -45, -86.755, 2.262, 45, -86.725, 2.279, STRIP, 0)
for k in range(5): rod((-45, -86.74, 1.46 + k * .165), (45, -86.74, 1.46 + k * .165), .006, STEEL, 8)
for x in (-5.0, 11.5, -26, 34):
    rod((x, -87.7, 1.2), (x, -87.7, 5.7), .062, STEEL, 20, .042); rod((x, -87.7, 1.2), (x, -87.7, 1.42), .11, STEEL, 24); rod((x, -87.7, 5.66), (x + .0, -89.2, 5.86), .032, STEEL, 14); slab('head', x - .11, -89.85, 5.82, x + .11, -88.95, 5.90, STEEL, .02); slab('led', x - .08, -89.80, 5.806, x + .08, -89.0, 5.821, NEARL, 0)
bx, by = -2.9, -88.9
for k in range(6): slab('seat', bx - 1.05, by - .26 + k * .088, 1.635, bx + 1.05, by - .185 + k * .088, 1.672, WOOD, .008)
for k in range(4): o = slab('back', bx - 1.05, -.037, -.016, bx + 1.05, .037, .016, WOOD, .008); o.location = (0, by - .33 - k * .022, 1.80 + k * .095); o.rotation_euler = (math.radians(77), 0, 0)
for q in (-.85, .85): slab('leg', bx + q - .03, by - .30, 1.2, bx + q + .03, by - .24, 1.66, STEEL, .008); slab('leg', bx + q - .03, by + .20, 1.2, bx + q + .03, by + .26, 1.64, STEEL, .008); slab('arm', bx + q - .03, by - .30, 1.60, bx + q + .03, by + .26, 1.636, STEEL, .008); o = slab('bk', -.025, -.02, 0, .025, .02, .52, STEEL, .008); o.location = (bx + q, by - .29, 1.62); o.rotation_euler = (math.radians(13), 0, 0)
if 'jacaranda_tree' in TREES:
    H = max(v.co.z for v in TREES['jacaranda_tree'].vertices)
    for x, y, h, r in ((-8.8, -91.2, 9.2, .4), (9.6, -90.2, 8.6, 2.2), (-27, -91, 9, 1), (29, -92, 9, 3)): spot(TREES['jacaranda_tree'], x, y, 1.15, h / H, r)
# ---- the two
def rig(name, J, par, order):
    ar = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, ar); C.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for b in order: e = ar.edit_bones.new(b); e.head = J[b]; e.tail = V(J[b]) + V((0, 0, .08)); e.roll = 0
    for b in order:
        if par.get(b): ar.edit_bones[b].parent = ar.edit_bones[par[b]]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def aim(o, bone, child, to, extra=None):  # turn a bone (its rest frame is the world's) so that its child joint points along `to`
    return None
kj = json.load(open('boy.json')); BN = 'hips spine chest neck head clavL uarmL farmL handL clavR uarmR farmR handR thighL shinL footL thighR shinR footR skFL skL skBL skBR skR skFR tail tail2 prop'.split(); J = {k: V((v[0], -v[2], v[1])) for k, v in kj['j'].items()}
PAR = dict(spine='hips', chest='spine', neck='chest', head='neck', clavL='chest', uarmL='clavL', farmL='uarmL', handL='farmL', clavR='chest', uarmR='clavR', farmR='uarmR', handR='farmR', thighL='hips', shinL='thighL', footL='shinL', thighR='hips', shinR='thighR', footR='shinR', skFL='hips', skL='hips', skBL='hips', skBR='hips', skR='hips', skFR='hips', tail='head', tail2='tail')
boy = rig('boy', J, PAR, [b for b in BN if b in J]); D = np.fromfile('boy.v', np.float32).reshape(-1, 16); F = np.fromfile('boy.f', np.uint32).reshape(-1, 3); kw = (D[:, 8:12], D[:, 12:16]); kw = kw if kw[1].max() > 1.01 else kw[::-1]; pv_ = (np.where(kw[1].astype(int) == BN.index('prop'), kw[0], 0).sum(1) > .5); F = F[~pv_[F].any(1)]; print('PROP', int(pv_.sum())); me = bpy.data.meshes.new('boy'); me.from_pydata([(x, -z, y) for x, y, z in D[:, :3]], [], F.tolist()); u = me.uv_layers.new(); u.data.foreach_set('uv', np.stack([D[F.ravel(), 6], 1 - D[F.ravel(), 7]], 1).astype(np.float32).ravel()); me.shade_smooth(); me.normals_split_custom_set_from_vertices([(x, -z, y) for x, y, z in D[:, 3:6]])
bo = bpy.data.objects.new('boymesh', me); C.objects.link(bo); W, O = (D[:, 8:12], D[:, 12:16]); 
if O.max() <= 1.01: W, O = O, W
for k, b in enumerate(BN):
    vg = bo.vertex_groups.new(name=b); w = np.where(O.astype(int) == k, W, 0).sum(1)
    for i in np.nonzero(w > 0)[0]: vg.add([int(i)], float(w[i]), 'REPLACE')
bo.modifiers.new('a', 'ARMATURE').object = boy
def skinmat(name, f, sss=0):
    m, g, b = mat(name)
    def I(k, d): im = bpy.data.images.load(f'{f}_{k}.webp'); im.colorspace_settings.name = 'Non-Color' if d else 'sRGB'; return g.n('TexImage', image=im).outputs[0]
    g.L.new(I('col', False), b.inputs['Base Color']); o = g.n('SeparateColor', {0: I('orm', True)}); g.L.new(o.outputs[1], b.inputs['Roughness']); g.L.new(o.outputs[2], b.inputs['Metallic']); g.L.new(g.n('NormalMap', {0: 1., 1: I('nrm', True)}).outputs[0], b.inputs['Normal']); return m, g, b
me.materials.append(skinmat('boyskin', '/work/film/folk8')[0])
RO = gltf('/work/repo/assets/models/enemy_sentinel.glb'); print('ROBOT', [(o.name, o.type, tuple(round(v, 2) for v in o.dimensions), [m.name for m in getattr(o.data, 'materials', [])] if o.type == 'MESH' else '') for o in RO]); rob = [o for o in RO if o.type == 'ARMATURE'][0]; rm_, rg, rb = skinmat('robskin', '/work/repo/assets/models/enemy_sentinel')
print('BONES', {b.name: tuple(round(v, 3) for v in (rob.matrix_world @ b.matrix_local).translation) for b in rob.data.bones})
_a = open('act.py').read(); exec(_a)
# ---- sky, moon, camera
W = bpy.data.worlds.new('sky'); S.world = W; W.use_nodes = True; g = G(W.node_tree); bg = g.N['Background']; dv = g.n('TexCoord').outputs['Generated']; z = g.n('SeparateXYZ', {0: dv}).outputs[2]
cr = g.n('ValToRGB', {0: z}); E = cr.color_ramp.elements; E[0].position = 0; E[0].color = (.050, .062, .105, 1); E[1].position = .62; E[1].color = (.0035, .006, .016, 1); q = E.new(.16); q.color = (.019, .028, .060, 1)
cl = g.n('Mapping', {0: dv, 'Scale': (1, 1, 3.4)}); cn = g.n('TexNoise', {'Vector': cl.outputs[0], 'Scale': 2.3, 'Detail': 9., 'Roughness': .56, 'Distortion': .35, 'W': g.m('MULTIPLY', g.time(), .006)}, noise_dimensions='4D').outputs[0]; ck = g.n('ValToRGB', {0: cn}); ck.color_ramp.elements[0].position = .46; ck.color_ramp.elements[1].position = .74
st = g.n('TexVoronoi', {'Vector': dv, 'Scale': 210.}); star = g.m('MULTIPLY', g.m('LESS_THAN', st.outputs['Distance'], .035), g.m('MULTIPLY', g.m('POWER', g.n('SeparateColor', {0: st.outputs['Color']}).outputs[0], 4.), .9)); star = g.m('MULTIPLY', star, g.m('SUBTRACT', 1., ck.outputs[0]))
lift = g.n('RGB'); lift.name = 'CLOUD'; c1 = g.n('Mix', data_type='RGBA', blend_type='MIX'); g.put(c1.inputs[0], g.m('MULTIPLY', ck.outputs[0], .85)); g.L.new(cr.outputs[0], c1.inputs[6]); g.L.new(lift.outputs[0], c1.inputs[7]); c2 = g.n('Mix', data_type='RGBA', blend_type='ADD'); c2.inputs[0].default_value = 1; g.L.new(c1.outputs[2], c2.inputs[6]); g.L.new(g.n('CombineColor', {0: star, 1: star, 2: star}).outputs[0], c2.inputs[7]); g.L.new(c2.outputs[2], bg.inputs[0])
sun = bpy.data.lights.new('moon', 'SUN'); sun.color = (.60, .74, 1); sun.angle = .02; sun.energy = .24; so = bpy.data.objects.new('moon', sun); so.rotation_euler = (math.radians(62), 0, math.radians(142)); C.objects.link(so)
cam = bpy.data.cameras.new('c'); cam.lens = 24.5; cam.sensor_width = 36; cam.clip_end = 5000; co = bpy.data.objects.new('c', cam); C.objects.link(co); S.camera = co
kl = bpy.data.lights.new('key', 'AREA'); kl.shape = 'RECTANGLE'; kl.size, kl.size_y = 1.3, .3; kl.color = (1, .74, .46); ko = bpy.data.objects.new('key', kl); ko.location = (6.2, -98.5, 7.2); ko.rotation_euler = (V((2.3, -91.3, 2)) - ko.location).to_track_quat('-Z', 'Y').to_euler(); C.objects.link(ko)
S.render.engine = 'CYCLES'; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'OPTIX'; P.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in P.devices]; c = S.cycles; c.device = 'GPU'; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .012; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 6; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 0; c.use_light_tree = True; c.seed = 0
S.render.use_persistent_data = True; c.debug_use_spatial_splits = False; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1920, 1080, SCALE; S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '16'; S.render.image_settings.exr_codec = 'DWAA'; S.render.use_motion_blur = False
HZ = [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.name.startswith('HAZE')]
LAST = [None]
def air(t):
    kl.energy = 330 * (1 if t < 9.45 else .25 if 9.5 < t < 9.56 else 0)  # what the city itself lights: the haze and the clouds' undersides
    dark = ss((t - 9.3) / 2.2); red = 1 if t >= 14.4 else 0; k = 1 - dark if not red else 1; c = (.104, .076, .060) if not red else (.15, .009, .005); base = (.0085, .0115, .019)
    for n in (HZ if (dark, red) != LAST[0] else ()):
        if n.name.startswith('HAZEK'): n.outputs[0].default_value = 1
        else: n.outputs[0].default_value = (*[base[i] + c[i] * k for i in range(3)], 1)
    if (dark, red) != LAST[0]: lift.outputs[0].default_value = (*[(.022, .027, .040)[i] + (c[i] * .55 * k) for i in range(3)], 1)
    LAST[0] = (dark, red)
os.makedirs('out', exist_ok=True)
for f in FR:
    if os.path.exists(f'out/f{f:04d}.exr') and os.environ.get('KEEP'): continue
    t = f / 30; t0 = time.time(); S.frame_set(f); air(t); play(t); e = ss(t / 34) * .5 + t / 34 * .5
    co.location = (.75 + .95 * e, -96.75 + 1.25 * e, 2.64 - .10 * e); co.rotation_euler = (math.radians(95.5 - .9 * e), 0, math.radians(-1.0 - 2.2 * e)); S.render.filepath = f'/work/film/out/f{f:04d}.exr'; bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time() - t0:.1f}s', flush=True)
