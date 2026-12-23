# The opening picture: the city at peace, seen across the river at night. Three renders that are added together at run time (src/core/cine.js):
# base = moon and sky only, warm = windows and lamps, red = the same windows after 03:17.   python tools/blender/story_city.py [scale%] [samples]
import bpy, math, random, sys, os
A = [float(v) for v in sys.argv[1:] if v.replace('.', '').isdigit()]; SCALE = int(A[0]) if A else 100; SPP = int(A[1]) if len(A) > 1 else 96
OUT = os.path.join(os.path.dirname(__file__), '../../assets/textures/story_'); random.seed(11); R = random.random
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = bpy.context.collection
def mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links
def tower_mat(i, cw, ch, lit, cool):
    m, N, L = mat(f'tower{i}'); b = N['Principled BSDF']; tone = random.uniform(.10, .24); b.inputs['Base Color'].default_value = (tone, tone * 1.02, tone * 1.05, 1); b.inputs['Roughness'].default_value = .45
    def n(t, **k):
        q = N.new(t)
        for a, v in k.items(): setattr(q, a, v)
        return q
    def mt(op, a, c=None):
        q = n('ShaderNodeMath', operation=op)
        for s, v in ((0, a), (1, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[s].default_value = v
            else: L.new(v, q.inputs[s])
        return q.outputs[0]
    g = n('ShaderNodeNewGeometry'); xyz = n('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], xyz.inputs[0]); nn = n('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], nn.inputs[0])
    u = mt('ADD', xyz.outputs[0], xyz.outputs[1]); U, V = mt('DIVIDE', u, cw), mt('DIVIDE', xyz.outputs[2], ch); fu, fv = mt('FRACT', U), mt('FRACT', V)
    win = mt('MULTIPLY', mt('MULTIPLY', mt('GREATER_THAN', fu, .14), mt('LESS_THAN', fu, .86)), mt('MULTIPLY', mt('GREATER_THAN', fv, .22), mt('LESS_THAN', fv, .80))); wall = mt('LESS_THAN', mt('ABSOLUTE', nn.outputs[2]), .5)
    cell = n('ShaderNodeCombineXYZ'); L.new(mt('FLOOR', U), cell.inputs[0]); L.new(mt('FLOOR', V), cell.inputs[1]); cell.inputs[2].default_value = i * 3.7; w = n('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); L.new(cell.outputs[0], w.inputs[0])
    on = mt('LESS_THAN', w.outputs[0], lit); sep = n('ShaderNodeSeparateColor'); L.new(w.outputs[1], sep.inputs[0]); lev = mt('ADD', mt('MULTIPLY', sep.outputs[1], 1.3), .25)
    k = mt('MULTIPLY', mt('MULTIPLY', mt('MULTIPLY', win, wall), on), lev); lamp = n('ShaderNodeValue'); lamp.name = 'LAMP'; col = n('ShaderNodeRGB'); col.name = 'COL'; col['warm'] = (.72, .86, 1.) if cool else (1., .66, .32)
    L.new(mt('MULTIPLY', k, lamp.outputs[0]), b.inputs['Emission Strength']); L.new(col.outputs[0], b.inputs['Emission Color']); rough = mt('SUBTRACT', .5, mt('MULTIPLY', mt('MULTIPLY', win, wall), .12)); L.new(rough, b.inputs['Roughness']); return m
def flat(name, c, r=.8): m, N, L = mat(name); N['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); N['Principled BSDF'].inputs['Roughness'].default_value = r; return m
def glow(name, warm, s, red=(1, .06, .03)): m, N, L = mat(name); b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b['s'] = s; v = N.new('ShaderNodeValue'); v.name = 'LAMP'; v['s'] = s; c = N.new('ShaderNodeRGB'); c.name = 'COL'; c['warm'] = warm; L.new(v.outputs[0], b.inputs['Emission Strength']); L.new(c.outputs[0], b.inputs['Emission Color']); return m
MT = [tower_mat(i, random.choice([2.0, 2.5, 3.1]), random.choice([2.9, 3.3]), random.uniform(.10, .36), R() < .28) for i in range(12)]; green = flat('green', (.05, .13, .05)); stone = flat('stone', (.35, .35, .36)); dark = flat('dark', (.03, .035, .04)); lampM = glow('lampM', (1, .68, .36), 16); strip = glow('strip', (.75, .9, 1), 5)
def poly(name, rings, m, smooth=False): # rings: list of (z, [(x,y)...]) with equal counts
    n = len(rings[0][1]); vs = [(x, y, z) for z, r in rings for x, y in r]; fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(rings) - 1) for i in range(n)] + [tuple(range((len(rings) - 1) * n, len(rings) * n))]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new(name, me); C.objects.link(o)
    if smooth: me.shade_smooth()
    return o
def rr(cx, cy, a, b, rot, r=.25, n=5): # rounded rectangle
    p = []; q = min(a, b) * r
    for sx, sy, s0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n): t = math.radians(s0 + 90 * i / (n - 1)); p.append((sx * (a - q) + q * math.cos(t), sy * (b - q) + q * math.sin(t)))
    c, s = math.cos(rot), math.sin(rot); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in p]
ball = None
def bush(x, y, z, r):
    global ball
    if ball is None:
        import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); [setattr(v, 'co', v.co * (1 + .28 * math.sin(v.co.x * 9 + v.co.y * 7) * math.sin(v.co.z * 8 + v.co.y * 5))) for v in bm.verts]; ball = bpy.data.meshes.new('ball'); bm.to_mesh(ball); ball.materials.append(green)
    o = bpy.data.objects.new('bush', ball); o.location = (x, y, z); o.scale = (r, r, r * .8); o.rotation_euler = (R() * 3, R() * 3, R() * 6); C.objects.link(o)
def tower(x, y, a, b, h, rot, kind):
    m = random.choice(MT)
    if kind == 0: # terraces with gardens
        z = 0; k = random.randint(3, 5)
        for i in range(k):
            f = 1 - i * .16; z1 = h * (i + 1) / k * (1 if i else 1); poly('t', [(z, rr(x, y, a * f, b * f, rot)), (z1, rr(x, y, a * f, b * f, rot))], m); poly('t', [(z1, rr(x, y, a * f * 1.04, b * f * 1.04, rot)), (z1 + 1, rr(x, y, a * f * 1.04, b * f * 1.04, rot))], stone)
            for _ in range(9): t = R() * 6.28; bush(x + math.cos(t) * a * f * .9, y + math.sin(t) * b * f * .9, z1 + 2, 1.6 + R() * 2.2)
            z = z1
    elif kind == 1: # twisting, tapering
        n = 26; poly('t', [(h * i / n, rr(x, y, a * (1 - .4 * (i / n) ** 1.6), b * (1 - .4 * (i / n) ** 1.6), rot + i / n * .9, .45, 7)) for i in range(n + 1)], m)
    elif kind == 2: # sail
        n = 22; poly('t', [(h * i / n, rr(x + a * .5 * (i / n) ** 2, y, a * math.sqrt(max(.02, 1 - (i / n) ** 2.2)), b, rot, .3)) for i in range(n + 1)], m)
    else: poly('t', [(0, rr(x, y, a, b, rot, .12)), (h, rr(x, y, a, b, rot, .12)), (h + 6, rr(x, y, a * .7, b * .7, rot, .12))], m)
    if h > 150: poly('mast', [(h, rr(x, y, .7, .7, 0)), (h + 34, rr(x, y, .2, .2, 0))], dark); poly('tip', [(h + 34, rr(x, y, .9, .9, 0)), (h + 36, rr(x, y, .9, .9, 0))], lampM)
for row, (y, n, w) in enumerate([(95, 17, 330), (150, 19, 430), (225, 21, 560), (330, 24, 760), (480, 26, 1050)]):
    for i in range(n):
        x = -w + 2 * w * (i + .5) / n + random.uniform(-6, 6); mid = math.exp(-((x + 30) / (w * .42)) ** 2); h = [26, 48, 74, 100, 118][row] * (.7 + R() * .7) + mid * [16, 66, 120, 130, 90][row] * (.4 + R()); s = w / n; tower(x, y + random.uniform(-14, 14), s * random.uniform(.5, .8), s * random.uniform(.45, .7), h, random.uniform(-.3, .3), random.choice([0, 0, 1, 2, 3, 3]))
# far bank promenade: trees and lamps in a row, a slim arched bridge
poly('bank', [(-3, rr(0, 380, 1300, 312, 0, .01)), (2, rr(0, 380, 1300, 312, 0, .01))], stone)
for i in range(110): x = -330 + i * 6; bush(x + R() * 3, 72 + R() * 3, 6 + R() * 2, 3 + R() * 1.6)
for i in range(56): x = -330 + i * 12; poly('p', [(2, rr(x, 69.4, .12, .12, 0)), (7, rr(x, 69.4, .12, .12, 0))], dark); poly('l', [(7, rr(x, 69.4, .5, .5, 0)), (7.8, rr(x, 69.4, .5, .5, 0))], lampM)
for i in range(60): # bridge, right
    t = i / 59; px, py = 58 + t * 40, -60 + t * 135; z = 9 + 7 * math.sin(t * math.pi); poly('d', [(z, rr(px, py, 4, 1.25, -.29, .1)), (z + .9, rr(px, py, 4, 1.25, -.29, .1))], stone)
    if i % 3 == 0: poly('s', [(z + 2, rr(px - 4, py, .1, 1.2, -.29, .1)), (z + 2.25, rr(px - 4, py, .1, 1.2, -.29, .1))], strip)
# near bank: a park path, a railing, two trees framing the view
poly('near', [(-3, rr(0, -100, 200, 14, 0, .01)), (1.2, rr(0, -100, 200, 14, 0, .01))], stone)
for i in range(60): x = -45 + i * 1.5; poly('r', [(1.2, rr(x, -86.6, .04, .04, 0)), (2.3, rr(x, -86.6, .04, .04, 0))], dark)
poly('rail', [(2.3, rr(0, -86.6, 60, .07, 0, .1)), (2.42, rr(0, -86.6, 60, .07, 0, .1))], dark)
for tx, s in ((-18.5, 1), (17.5, .85)):
    poly('trunk', [(1.2, rr(tx, -90, .34 * s, .34 * s, 0)), (6 * s, rr(tx + .5, -90, .2 * s, .2 * s, 0))], dark, True)
    for _ in range(46): t = R() * 6.28; q = R() ** .5 * 4.2 * s; bush(tx + .4 + math.cos(t) * q, -90 + math.sin(t) * q * .7, (7.6 + R() * 4.2) * s, (.8 + R() * .9) * s)
poly('p', [(1.2, rr(-5.6, -88, .07, .07, 0)), (5.4, rr(-5.6, -88, .07, .07, 0))], dark); poly('l', [(5.4, rr(-5.6, -88, .17, .17, 0)), (5.62, rr(-5.6, -88, .17, .17, 0))], lampM); poly('bench', [(1.65, rr(-2.9, -88.6, 1.1, .3, 0, .1)), (1.75, rr(-2.9, -88.6, 1.1, .3, 0, .1))], dark); poly('bb', [(1.8, rr(-2.9, -88.9, 1.1, .05, 0, .1)), (2.4, rr(-2.9, -88.95, 1.1, .05, 0, .1))], dark)
# a child and a robot at the railing, hand in hand; its small light is blue, and red after 03:17
halo = glow('halo', (.35, .8, 1), 9); skin = flat('skin', (.02, .02, .025)); shell = flat('shell', (.30, .31, .33), .35)
def cap(a, b, ra, rb, m, n=14):
    from mathutils import Vector as V; a, b = V(a), V(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); R_ = []
    for t, k in ((-1, .02), (-.7, .7), (0, 1)): R_.append((a + d * ra * t, ra * k))
    for t, k in ((0, 1), (.7, .7), (1, .02)): R_.append((b + d * rb * t, rb * k))
    vs = [c + (u * math.cos(6.2832 * i / n) + w * math.sin(6.2832 * i / n)) * q for c, q in R_ for i in range(n)]; fs = [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(5) for i in range(n)]
    me = bpy.data.meshes.new('cap'); me.from_pydata(vs, [], fs); me.materials.append(m); me.shade_smooth(); C.objects.link(bpy.data.objects.new('cap', me))
gy, g0 = -91.5, 1.2; X = 3.1 # robot
for s in (-1, 1): cap((X + s * .11, gy, g0 + .08), (X + s * .12, gy, g0 + .92), .055, .085, shell); cap((X + s * .11, gy - .02, g0 + .04), (X + s * .11, gy + .12, g0 + .04), .05, .045, shell)
cap((X, gy, g0 + .98), (X, gy, g0 + 1.38), .14, .19, shell); cap((X, gy, g0 + 1.5), (X, gy, g0 + 1.58), .05, .05, skin); cap((X, gy, g0 + 1.70), (X, gy, g0 + 1.80), .115, .125, shell)
cap((X + .25, gy, g0 + 1.42), (X + .29, gy + .02, g0 + 1.05), .06, .05, shell); cap((X + .29, gy + .02, g0 + 1.05), (X + .28, gy + .1, g0 + .74), .05, .042, shell); cap((X - .25, gy, g0 + 1.42), (X - .33, gy, g0 + 1.08), .06, .05, shell); cap((X - .33, gy, g0 + 1.08), (X - .43, gy, g0 + .80), .05, .04, shell)
for i in range(24): # a ring of light on the back of its head and one between the shoulders
    t = i / 24 * 6.2832; cap((X + math.cos(t) * .075, gy - .128, g0 + 1.75 + math.sin(t) * .075), (X + math.cos(t + .27) * .075, gy - .128, g0 + 1.75 + math.sin(t + .27) * .075), .009, .009, halo, 6)
cap((X - .05, gy - .19, g0 + 1.32), (X + .05, gy - .19, g0 + 1.32), .013, .013, halo, 6)
K = X - .72; coat = flat('coat', (.42, .10, .05)) # child in a little coat, looking up at the lights
for s in (-1, 1): cap((K + s * .07, gy, g0 + .06), (K + s * .07, gy, g0 + .5), .045, .06, skin)
cap((K, gy, g0 + .52), (K, gy, g0 + .84), .17, .11, coat); cap((K, gy, g0 + 1.05), (K, gy - .02, g0 + 1.09), .115, .12, skin); cap((K + .13, gy, g0 + .86), (K + .28, gy, g0 + .80), .042, .034, coat); cap((K - .13, gy, g0 + .86), (K - .2, gy, g0 + .56), .042, .036, coat)
cap((K, gy - .05, g0 + 1.08), (K, gy - .07, g0 + .98), .118, .10, skin)
for q in (-3.7, -2.1): poly('leg', [(1.2, rr(q, -88.6, .04, .26, 0)), (1.7, rr(q, -88.6, .04, .26, 0))], dark)
# river
wm, N, L = mat('river'); b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.004, .010, .018, 1); b.inputs['Roughness'].default_value = .07; ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = .5; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, 1.6, 1); tc = N.new('ShaderNodeNewGeometry'); L.new(tc.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], ns.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .22; bp.inputs['Distance'].default_value = .5; L.new(ns.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
me = bpy.data.meshes.new('w'); me.from_pydata([(-900, -200, 0), (900, -200, 0), (900, 70, 0), (-900, 70, 0)], [], [(0, 1, 2, 3)]); me.materials.append(wm); C.objects.link(bpy.data.objects.new('w', me))
# sky: deep blue, a paler band low down, stars; the moon is a real light
W = bpy.data.worlds.new('sky'); S.world = W; W.use_nodes = True; N, L = W.node_tree.nodes, W.node_tree.links; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); cr = N.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = 0; E[0].color = (.085, .12, .24, 1); E[1].position = .5; E[1].color = (.003, .007, .024, 1); q = E.new(.12); q.color = (.030, .052, .135, 1); L.new(sp.outputs[2], cr.inputs[0])
st = N.new('ShaderNodeTexVoronoi'); st.inputs['Scale'].default_value = 190; L.new(tc.outputs['Generated'], st.inputs['Vector']); lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .045; L.new(st.outputs['Distance'], lt.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.inputs[0].default_value = .8; L.new(cr.outputs[0], mx.inputs[6]); L.new(lt.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], N['Background'].inputs[0]); bg = N['Background']
sun = bpy.data.lights.new('moon', 'SUN'); sun.color = (.62, .76, 1); sun.angle = .01; so = bpy.data.objects.new('moon', sun); so.rotation_euler = (math.radians(58), 0, math.radians(38)); C.objects.link(so)
cam = bpy.data.cameras.new('c'); cam.lens = 21; co = bpy.data.objects.new('c', cam); co.location = (.9, -97.2, 2.75); co.rotation_euler = (math.radians(100.5), 0, 0); C.objects.link(co); S.camera = co
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.sample_clamp_indirect = 4; S.render.threads_mode = 'FIXED'; S.render.threads = 3; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1600, 900, SCALE; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 88
# haze by distance through the mist pass would need compositing; a thin fog box does the same
fm, N, L = mat('fog'); N.remove(N['Principled BSDF']); v = N.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = .0008; v.inputs['Color'].default_value = (.7, .8, 1, 1); L.new(v.outputs[0], N['Material Output'].inputs['Volume']); bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 300, 100)); f = bpy.context.object; f.scale = (2400, 760, 200); f.data.materials.append(fm)
def set_lamps(k, red):
    for m in bpy.data.materials:
        n = m.node_tree.nodes if m.use_nodes else {}
        if 'LAMP' in n: n['LAMP'].outputs[0].default_value = k * (n['LAMP'].get('s', 0) or 1.5) * (1.25 if red else 1); n['COL'].outputs[0].default_value = (1, .055, .03, 1) if red else (*n['COL']['warm'], 1)
for name, k, red, sky in (('base', 0, False, 1), ('warm', 1, False, 0), ('red', 1, True, 0)):
    set_lamps(k, red); bg.inputs[1].default_value = sky; sun.energy = .32 * sky; S.render.filepath = OUT + name + '.jpg'; bpy.ops.render.render(write_still=True); print(name, 'done', flush=True)
