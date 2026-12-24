"""The rooms behind the city's windows: sixteen small interiors, modelled, lit and rendered through the window opening, with their depth beside them (city_roomsz) so that the shader can shift them as you walk by.
run: python city_rooms.py [work dir] [numbers...]   then: python city_rooms.py [work dir] pack
Room: 4.2 m wide (x), 3.2 high (z), 4.6 deep (y, away from the glass). Seen from 4.6 m in front of the glass; the picture is the opening itself, squeezed to a square."""
import sys, os, math
import numpy as np
W, H, D = 4.2, 3.2, 4.6; ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); WORK = sys.argv[1]; N = 512; os.makedirs(WORK, exist_ok=True)
from PIL import Image
if 'pack' in sys.argv:
    A = Image.new('RGB', (N * 4, N * 4)); Z = Image.new('L', (N * 4, N * 4))
    for i in range(16): at = (i % 4 * N, i // 4 * N); A.paste(Image.open(f'{WORK}/r{i:02d}.png').convert('RGB').resize((N, N), Image.LANCZOS), at); Z.paste(Image.open(f'{WORK}/z{i:02d}.png').convert('L').resize((N, N), Image.NEAREST), at)
    A.save(f'{ROOT}/assets/textures/city_rooms.webp', quality=84, method=6); Z.save(f'{ROOT}/assets/hd/textures/city_roomsz.webp', quality=88, method=6); A.resize((1024, 1024), Image.LANCZOS).save(f'{ROOT}/assets/mobile/textures/city_rooms.webp', quality=74, method=6); A.resize((1400, 1067)).save(f'{WORK}/sheet.jpg', quality=88); print([os.path.getsize(f'{ROOT}/assets/{p}textures/city_rooms.webp') // 1024 for p in ('', 'mobile/')], 'KB'); sys.exit()
import bpy, bmesh
from mathutils import Vector as V, Matrix
rng = np.random.default_rng(5); r = lambda a, b: a + (b - a) * rng.random(); pick = lambda *a: a[int(rng.integers(0, len(a)))]; HD = ROOT + '/assets/hd/textures/'
MATS = {}
def hexc(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(((x + .055) / 1.055) ** 2.4 if x > .04 else x / 12.92 for x in c)
def mat(col='#ffffff', ro=.6, tex=None, sc=1., metal=0., emit=0., noise=.06):
    k = (col, ro, tex, sc, metal, emit)
    if k in MATS: return MATS[k]
    m = D_.materials.new('m'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; c = (*hexc(col), 1); L = t.links; b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit; b.inputs['Base Color'].default_value = c
    elif tex:
        tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / sc,) * 3; L.new(tc.outputs['Object'], mp.inputs[0]); im = {}
        for q in 'an': i = t.nodes.new('ShaderNodeTexImage'); i.projection = 'BOX'; i.projection_blend = .1; i.image = D_.images.load(f'{HD}{tex}_{q}.webp', check_existing=True); i.image.colorspace_settings.name = 'sRGB' if q == 'a' else 'Non-Color'; L.new(mp.outputs[0], i.inputs[0]); im[q] = i
        x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(im['a'].outputs[0], x.inputs[6]); x.inputs[7].default_value = c; L.new(x.outputs[2], b.inputs['Base Color']); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .01; L.new(im['a'].outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    else:
        n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.; n.inputs['Detail'].default_value = 6; tc = t.nodes.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], n.inputs[0]); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = tuple(v * (1 - noise * 3) for v in c[:3]) + (1,); x.inputs[7].default_value = tuple(min(1, v * (1 + noise * 3)) for v in c[:3]) + (1,); L.new(n.outputs[0], x.inputs[0]); L.new(x.outputs[2], b.inputs['Base Color'])
    MATS[k] = m; return m
WOOD = lambda c='#ffffff', s=1.2: mat(c, .45, 'city_wood', s); CLOTH = lambda c, s=.6: mat(c, .9, 'city_fabric', s); PL = lambda c, ro=.5: mat(c, ro); ST = lambda c='#b8babc', ro=.3: mat(c, ro, metal=1.)
def put(me, m, at=(0, 0, 0), rot=(0, 0, 0), bev=0, seg=2, smooth=True):
    o = D_.objects.new('o', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); o.location = at; o.rotation_euler = rot
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35))
    return o
def box(a, b, m, bev=.008, rot=(0, 0, 0), seg=2):  # two corners
    a, b = np.minimum(a, b), np.maximum(a, b); c = (np.array(a) + b) / 2; h = (np.array(b, float) - a) / 2; me = D_.meshes.new('b'); v = [(x * h[0], y * h[1], z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); return put(me, m, c, rot, min(bev, min(h) * .9), seg)
def cyl(a, b, ra, m, rb=None, n=24, bev=0):
    a, b = V(a), V(b); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=ra, radius2=ra if rb is None else rb, depth=(b - a).length); me = D_.meshes.new('c'); bm.to_mesh(me); bm.free(); return put(me, m, (a + b) / 2, (b - a).to_track_quat('Z', 'Y').to_euler(), bev)
def ball(c, ra, m, sc=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=ra); me = D_.meshes.new('s'); bm.to_mesh(me); bm.free(); o = put(me, m, c); o.scale = sc; return o
def area(c, sx, sy, e, col=(1, .86, .68), rot=(0, 0, 0)):
    l = D_.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, e, col; o = D_.objects.new('l', l); o.location = c; o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o)
def bulb(c, e, col=(1, .78, .52), ra=.06): l = D_.lights.new('l', 'POINT'); l.energy, l.color, l.shadow_soft_size = e, col, ra; o = D_.objects.new('l', l); o.location = c; bpy.context.scene.collection.objects.link(o)
def room(wall, floor, ceil='#e8e4dc', back=None, skirt='#efece4'):
    t = .1; box((0, 0, -t), (W, D, 0), floor, 0); box((0, 0, H), (W, D, H + t), mat(ceil, .9), 0); box((-t, 0, 0), (0, D, H), wall, 0); box((W, 0, 0), (W + t, D, H), wall, 0); box((0, D, 0), (W, D + t, H), back or wall, 0)
    if skirt: s = PL(skirt); box((0, D - .02, 0), (W, D, .10), s, .004); box((0, 0, 0), (.02, D, .10), s, .004); box((W - .02, 0, 0), (W, D, .10), s, .004)
def door(x, y=D, c='#e8e2d6', w=.86): m = PL(c, .4); box((x - .06, y - .03, 0), (x + w + .06, y, 2.16), PL('#f2eee6'), .006); box((x, y - .045, 0), (x + w, y - .01, 2.10), m, .006); [box((x + .12, y - .052, z0), (x + w - .12, y - .04, z1), m, .008) for z0, z1 in ((.18, .92), (1.08, 1.94))]; cyl((x + .08, y - .05, 1.0), (x + .08, y - .11, 1.0), .014, ST()); cyl((x + .06, y - .10, 1.0), (x + .20, y - .10, 1.0), .011, ST())
def frame(c, w, h, col, wall='y', art=None):
    x, y, z = c; a = PL(pick('#2a2622', '#c9a46a', '#efeae0')); k = lambda e, d0, d1: ((x - w / 2 - e, y - d1, z - h / 2 - e), (x + w / 2 + e, y - d0, z + h / 2 + e)) if wall == 'y' else ((x + d0, y - w / 2 - e, z - h / 2 - e), (x + d1, y + w / 2 + e, z + h / 2 + e)) if wall == 'l' else ((x - d1, y - w / 2 - e, z - h / 2 - e), (x - d0, y + w / 2 + e, z + h / 2 + e))
    box(*k(.03, 0, .025), a, .004); box(*k(-.03, .02, .028), PL('#f4f0e6'), .001); box(*k(-.09, .026, .031), PL(col), .001)
    if wall == 'y': [box((x + r(-w / 3, w / 5), y - .034, z + r(-h / 3, h / 5)), (x + r(-w / 5, w / 3), y - .03, z + r(-h / 5, h / 3)), PL(pick('#3c5a68', '#b5543a', '#d9a441', '#e9dfc8', '#2c3338')), .001) for _ in range(4)]
def goods(x0, x1, y0, y1, z, h, kind='book', gap=.02, along='x'):  # one shelf of things
    x = x0
    while x < x1 - .02:
        if kind == 'book': w, hh, d = r(.018, .05), r(.62, .92) * h, r(.6, .9); c = pick('#8c2f2a', '#2f4d66', '#d8c9a0', '#3f5f45', '#b9762f', '#1f2226', '#e6e0d2', '#6b3a58', '#476f7c'); m = PL(c, .7)
        elif kind == 'tin': w, hh, d = r(.06, .10), r(.45, .8) * h, .9; m = PL(pick('#c8372b', '#e8a62e', '#5d9640', '#efe9dc', '#2f7ba6', '#dd6d33', '#7a2f63', '#f3d34c'), .3)
        elif kind == 'bottle': w, hh, d = r(.06, .085), r(.6, .95) * h, .6; m = PL(pick('#1f3b22', '#5a2f14', '#b98a3a', '#d9dcd6', '#26303a', '#7c1f1f'), .08)
        else: w, hh, d = r(.22, .36), r(.25, .7) * h, .9; m = CLOTH(pick('#e2d6c4', '#3c4866', '#a8553f', '#5c6a54', '#26262c', '#c9a56a'))
        if x + w > x1: break
        def P(a, b, zz): return (a, b, zz) if along == 'x' else (b, a, zz)
        if kind in ('tin', 'bottle') and rng.random() < .8: c0 = x + w / 2, (y0 + y1) / 2; cyl(P(*c0, z), P(*c0, z + hh * (.68 if kind == 'bottle' else 1)), w * .47, m, n=14); kind == 'bottle' and cyl(P(*c0, z + hh * .68), P(*c0, z + hh), w * .30, m, w * .14, n=12)
        elif rng.random() > .06: box(P(x, y1 - (y1 - y0) * d, z), P(x + w * .96, y1, z + hh), m, .002, seg=1)
        x += w + (r(0, .004) if kind == 'book' else gap)
def shelves(x0, x1, y0, y1, z0, z1, n, kind, m, along='x', back=True):
    P = lambda a, b, z: (a, b, z) if along == 'x' else (b, a, z); s = (z1 - z0) / n
    for x in (x0, x1 - .03): box(P(x, y0, z0 - .06), P(x + .03, y1, z1 + .03), m, .003, seg=1)
    if back: box(P(x0, y1 - .012 if y1 > y0 else y1, z0), P(x1, y1, z1), m, .002, seg=1)
    for i in range(n + 1): box(P(x0, y0, z0 + i * s - .025), P(x1, y1, z0 + i * s), m, .003, seg=1); i < n and goods(x0 + .04, x1 - .04, y0 + (.03 if y1 > y0 else -.03), y1 - (.02 if y1 > y0 else -.02), z0 + i * s, s - .04, kind, along=along)
def chair(c, a, m, legs=None):  # plain chair
    legs = legs or WOOD('#6a4a30'); R = Matrix.Rotation(a, 3, 'Z'); p = lambda x, y, z: tuple(V(c) + R @ V((x, y, z)))
    for x in (-.19, .19): cyl(p(x, -.18, 0), p(x, -.17, .44), .014, legs, n=10); cyl(p(x, .19, 0), p(x, .22, .86), .014, legs, n=10)
    box((c[0] - .22, c[1] - .21, .43), (c[0] + .22, c[1] + .21, .47), m, .015, (0, 0, a)); o = box((-.21, -.012, -.12), (.21, .012, .12), m, .01); o.location = p(0, .21, .74); o.rotation_euler = (0, 0, a)
def table(c, w, d, m, h=.74, legs=None): x, y = c; box((x - w / 2, y - d / 2, h - .035), (x + w / 2, y + d / 2, h), m, .008); [cyl((x + a * (w / 2 - .06), y + b * (d / 2 - .06), 0), (x + a * (w / 2 - .06), y + b * (d / 2 - .06), h - .03), .020, legs or m, n=12) for a in (-1, 1) for b in (-1, 1)]
def sofa(c, w, col, a=0):
    m = CLOTH(col); G = lambda p, q, b: (lambda o: (setattr(o, 'location', V(c) + Matrix.Rotation(a, 3, 'Z') @ o.location), setattr(o, 'rotation_euler', (0, 0, a))))(box(p, q, m, b, seg=4)); G((-w / 2, -.42, .10), (w / 2, .42, .34), .04); G((-w / 2, .22, .30), (w / 2, .46, .84), .08); [G((s * w / 2 - .10, -.42, .12), (s * w / 2 + .10, .44, .62), .07) for s in (-1, 1)]; n = 2 if w < 1.8 else 3; u = (w - .24) / n
    for i in range(n): x = -w / 2 + .12 + u * i; G((x + .01, -.42, .33), (x + u - .01, .22, .50), .055); G((x + .02, .08, .48), (x + u - .02, .28, .86), .07)
def lamp(c, h=1.5, e=60): x, y = c; cyl((x, y, 0), (x, y, .02), .14, ST('#2a2826')); cyl((x, y, 0), (x, y, h), .011, ST('#2a2826')); cyl((x, y, h - .02), (x, y, h + .24), .19, mat('#ffdba6', .8, emit=2.2), .13); bulb((x, y, h + .34), e); bulb((x, y, h - .12), e * .6)
def pend(x, y, z, e, col='#23272a', ra=.17): cyl((x, y, z + .2), (x, y, H), .005, PL('#1c1c1c'), n=6); cyl((x, y, z), (x, y, z + .20), ra, PL(col, .3), .05); ball((x, y, z + .02), .05, mat('#ffe2b4', .5, emit=14)); bulb((x, y, z - .08), e)
def strip(x, y, l=1.2, e=70, along='y', col=(.92, .97, 1)): d = (.06, l / 2) if along == 'y' else (l / 2, .06); box((x - d[0], y - d[1], H - .06), (x + d[0], y + d[1], H - .02), mat('#eef4ff', .5, emit=5), .01); area((x, y, H - .08), 2 * d[0], 2 * d[1], e, col)
def plant(c, h=1.2, pot='#8d8a84'):
    x, y = c; cyl((x, y, 0), (x, y, .34), .13, PL(pot), .17); g = [PL(q, .6) for q in ('#2f4f2a', '#45692f', '#587c3a')]
    for i in range(34): a, t, k = r(0, 6.28), r(.25, 1.1), r(.35, 1); p = V((x + math.cos(a) * .34 * t * k, y + math.sin(a) * .34 * t * k, .34 + (h - .34) * k)); cyl((x, y, .3), tuple(V((x, y, .3)).lerp(p, .55) + V((0, 0, .06))), .006, g[0], n=6); cyl(tuple(V((x, y, .3)).lerp(p, .55) + V((0, 0, .06))), tuple(p), .005, g[0], n=6); o = ball(p, .12, pick(*g), (.95, .32, .06)); o.rotation_euler = (r(-.6, .6), r(-.9, .5), a)
def rug(x0, y0, x1, y1, c, c2): box((x0, y0, 0), (x1, y1, .012), CLOTH(c, .8), .004); box((x0 + .12, y0 + .12, .010), (x1 - .12, y1 - .12, .015), CLOTH(c2, .8), .002)
def monitor(x, y, z, w=.55, on=True, a=0): o = box((x - w / 2, y - .012, z + .10), (x + w / 2, y + .012, z + .44), PL('#101214', .2), .006, (0, 0, a)); cyl((x, y + .03, z), (x, y + .03, z + .2), .02, PL('#15171a')); box((x - .11, y - .05, z), (x + .11, y + .10, z + .012), PL('#15171a'), .004); on and box((x - w / 2 + .012, y - .016, z + .114), (x + w / 2 - .012, y - .011, z + .428), mat(pick('#7fb4d8', '#a8c8d8', '#5c86a8'), .3, emit=.9), .001, (0, 0, a))
def desk(x, y, w=1.4, a=0): table((x, y), w, .7, PL('#e6e2da'), .73, ST('#3a3d40')); monitor(x, y + .12, .73); box((x - .2, y - .2, .73), (x + .2, y - .07, .748), PL('#1d2023'), .004); box((x + .3, y - .2, .73), (x + .52, y + .1, .75), PL('#f2f0ea'), .002); cyl((x - .5, y - .05, .73), (x - .5, y - .05, .83), .04, PL(pick('#c8553a', '#2f5d7a', '#e8e4da')))
def office_chair(x, y, a): cyl((x, y, .05), (x, y, .46), .028, ST('#2c2e30')); [cyl((x, y, .07), (x + .28 * math.cos(q), y + .28 * math.sin(q), .05), .016, PL('#1c1d1f'), n=8) for q in np.arange(5) * 1.2566 + a]; box((x - .24, y - .24, .45), (x + .24, y + .24, .53), CLOTH('#2b3036'), .03, (0, 0, a), 3); o = box((-.22, -.03, -.28), (.22, .03, .28), CLOTH('#2b3036'), .03, seg=3); o.location = (x - math.sin(a) * -.24, y - math.cos(a) * .24, .88); o.rotation_euler = (.12, 0, a)
def rail(x0, x1, y, z, n, along='x'):
    P = lambda a, b, c: (a, b, c) if along == 'x' else (b, a, c); m = ST('#7a7672'); cyl(P(x0, y, z), P(x1, y, z), .014, m); [cyl(P(x, y, 0), P(x, y, z), .014, m) for x in (x0, x1)]
    for i in range(n): x = x0 + .06 + (x1 - x0 - .12) * (i + r(-.2, .2)) / (n - 1); l = r(.62, 1.02); c = pick('#ddd0bc', '#35415e', '#a5503a', '#59684f', '#232329', '#c69f60', '#7a8a96', '#e9e6e0'); m2 = CLOTH(c, .4); cyl(P(x, y, z), P(x, y, z - .07), .003, m, n=6); box(P(x - .022, y - .20, z - .10 - l), P(x + .022, y + .20, z - .10), m2, .02, seg=3); box(P(x - .018, y - .26, z - .55), P(x + .018, y + .26, z - .13), m2, .016, seg=3)
# ---------------------------------------------------------------- the rooms
def r0():  # open office
    room(mat('#dcdcd6', .9), mat('#5d6266', .95, 'city_fabric', .5), back=mat('#8fa3a8', .9)); strip(1.1, 1.6); strip(3.1, 1.6); strip(1.1, 3.4, e=60); strip(3.1, 3.4, e=60)
    for x, y in ((1.05, 2.1), (3.1, 2.3), (1.1, 3.7), (3.0, 3.8)): desk(x, y); office_chair(x + r(-.1, .1), y - .62, r(-.5, .5)); box((x - .72, y + .37, .6), (x + .72, y + .40, 1.22), CLOTH('#6f7f86'), .01)
    door(3.1, c='#b9a68a'); frame((1.3, D, 1.75), 1.5, .8, '#e8eef0'); plant((3.85, 1.0), 1.5); box((.05, 2.6, 0), (.45, 3.5, 1.2), ST('#9aa0a2', .5), .01)
def r1():  # living room
    room(mat('#c9b89c', .9), WOOD('#c8a888', 1.6), back=mat('#7e8d86', .9)); rug(.9, 1.5, 3.3, 3.5, '#8a3f32', '#c9b48c'); sofa((1.9, 3.85, 0), 2.2, '#5f7468'); box((1.35, 2.25, .30), (2.55, 2.85, .35), WOOD('#7a5538'), .01); [cyl((x, y, 0), (x, y, .3), .02, WOOD('#7a5538')) for x in (1.45, 2.45) for y in (2.35, 2.75)]; box((1.7, 2.45, .35), (1.95, 2.65, .38), PL('#c65b3c')); cyl((2.2, 2.5, .35), (2.2, 2.5, .45), .04, PL('#e9e4da'))
    lamp((3.45, 3.9)); frame((1.4, D, 1.9), .8, .6, '#d8c49a'); frame((2.35, D, 1.95), .5, .7, '#9cb0b4'); shelves(2.0, 3.3, 3.88 + .3, 3.88 + .32, 0, 0, 1, 'book', WOOD('#6d4a30')) if 0 else None; shelves(2.0, 3.6, .30, .02, .08, 2.0, 5, 'book', WOOD('#8a6040'), along='y'); plant((.5, 4.1), 1.4); sofa((3.55, 2.0, 0), 1.0, '#a8693f', -1.9); [ball((x, 3.72, .60), .17, CLOTH(c), (1, .5, 1)) for x, c in ((1.2, '#d3a24a'), (2.6, '#a8452f'))]; bulb((2.1, 1.6, 2.7), 45)
def r2():  # bedroom
    room(mat('#b9c0c6', .9), WOOD('#b8987a', 1.6), back=mat('#54677a', .9)); rug(.8, 1.4, 3.4, 3.0, '#d8d0c0', '#b8a890'); box((1.1, 2.4, .12), (3.1, 4.5, .36), WOOD('#7a5a40')); box((1.13, 2.42, .34), (3.07, 4.4, .60), CLOTH('#ece6da'), .06, seg=4); box((1.08, 2.36, .40), (3.12, 3.65, .67), CLOTH('#8c4a3c'), .07, seg=4); box((1.05, 4.42, .1), (3.15, 4.55, 1.2), CLOTH('#6d6258'), .04, seg=4); [box((x, 3.85, .58), (x + .75, 4.35, .80), CLOTH('#f4f0e8'), .09, (.25, 0, 0), 4) for x in (1.25, 2.2)]
    for x in (.62, 3.55): box((x - .24, 4.1, .08), (x + .24, 4.5, .52), WOOD('#7a5a40')); cyl((x, 4.3, .52), (x, 4.3, .72), .05, PL('#d8cdb8'), .02); cyl((x, 4.3, .72), (x, 4.3, .95), .15, mat('#ffdca8', .8, emit=2.5), .10); bulb((x, 4.3, 1.05), 28); bulb((x, 4.2, .66), 14)
    frame((2.1, D, 1.95), 1.3, .6, '#c9a46a'); box((.02, 1.2, 0), (.6, 2.9, 2.35), PL('#e6e2d8'), .01); box((.6, 2.03, .1), (.605, 2.05, 2.3), PL('#5a564e')); bulb((2.2, 1.4, 2.8), 30)
def r3():  # kitchen
    room(mat('#e4ddcc', .9), mat('#c8c4ba', .4, 'city_tile', 1.2), back=mat('#dfe4e0', .3, 'mc_qtile', .8)); u = PL('#3f5a52', .35); top = mat('#d8d4cc', .25, 'city_stone', 1.5)
    for i in range(6): x = .3 + i * .62; box((x + .005, 3.98, .10), (x + .605, 4.56, .86), u, .006); cyl((x + .2, 3.96, .74), (x + .42, 3.96, .74), .007, ST('#c9a86a')); i not in (2, 3) and box((x + .005, 4.24, 1.48), (x + .605, 4.58, 2.24), u, .006)
    box((.28, 3.94, .86), (4.05, 4.58, .90), top, .006); box((1.54, 4.1, 1.7), (2.78, 4.58, 1.86), ST(), .01); box((1.9, 4.28, 1.86), (2.42, 4.58, H), ST(), .01); box((1.56, 4.0, .895), (2.2, 4.5, .91), PL('#0c0d0e', .1)); cyl((1.75, 4.3, .91), (1.75, 4.3, 1.08), .11, ST('#b05a35')); cyl((2.05, 4.15, .91), (2.05, 4.15, .99), .10, ST()); goods(2.9, 3.95, 4.4, 4.55, .90, .3, 'bottle'); box((.02, 2.5, 0), (.70, 3.35, 2.0), ST('#c6c9ca', .35), .02); table((2.3, 2.3), 1.7, .85, WOOD('#a87850')); [chair((x, y, 0), a, WOOD('#b88860')) for x, y, a in ((1.8, 1.65, math.pi), (2.8, 1.7, math.pi + .3), (1.8, 2.95, 0), (2.85, 2.95, .2))]; ball((2.3, 2.3, .80), .16, PL('#e8e2d2'), (1, 1, .4)); [ball((2.3 + r(-.09, .09), 2.3 + r(-.09, .09), .86), .045, PL(c)) for c in ('#c8372b', '#e08a2e', '#d8c23a', '#7a9a3a')]; pend(1.9, 2.3, 1.75, 34, '#b4512f'); pend(2.7, 2.3, 1.75, 34, '#b4512f'); area((2.1, 4.2, 1.45), 2.6, .05, 20); plant((3.8, 1.4), 1.3)
def r4():  # meeting room
    room(mat('#e2e0da', .9), mat('#48505a', .95, 'city_fabric', .5), back=WOOD('#b08a68', 1.4)); table((2.1, 2.7), 1.3, 2.5, WOOD('#c09a78')); [office_chair(x, y, a) for y in (1.8, 2.7, 3.6) for x, a in ((1.05, math.pi / 2), (3.15, -math.pi / 2))]; box((1.1, 4.52, 1.1), (3.1, 4.58, 2.2), PL('#0c0e10', .1)); box((1.14, 4.515, 1.14), (3.06, 4.522, 2.16), mat('#4c86ac', .2, emit=.8), .001); [box((1.3, 4.51, z), (1.3 + r(.6, 1.5), 4.516, z + .05), mat('#e8f4ff', .2, emit=1.6), .001) for z in (1.35, 1.5, 1.65, 1.95)]; strip(1.4, 2.6, 2.2, 90); strip(2.8, 2.6, 2.2, 90); plant((3.8, 4.1), 1.7); [box((2.1 + a, y, .735), (2.1 + a + .2, y + .28, .742), PL('#f4f2ec'), .001) for a, y in ((-.5, 1.8), (.25, 2.5), (-.45, 3.3))]; frame((0, 2.2, 1.7), .9, .7, '#c65b3c', 'l')
def r5():  # study, books to the ceiling
    room(mat('#5c4a3a', .9), WOOD('#8a6446', 1.6), back=mat('#4a3a2e', .9), skirt='#3a2a20'); m = WOOD('#5e3f28'); [shelves(.15 + i * 1.3, 1.45 + i * 1.3, 4.24, 4.58, .1, 2.9, 7, 'book', m) for i in range(3)]; shelves(2.4, 4.2, .34, .02, .1, 2.9, 7, 'book', m, along='y'); rug(1.0, 1.4, 3.6, 3.4, '#5a2622', '#7a3a2c'); table((2.3, 3.0), 1.5, .75, WOOD('#6a452c')); chair((2.3, 3.6, 0), .1, CLOTH('#4a2a22')); box((2.0, 2.8, .74), (2.35, 3.05, .79), PL('#8c2f2a')); box((2.03, 2.8, .79), (2.33, 3.03, .83), PL('#2f4d66')); cyl((2.85, 3.0, .74), (2.85, 3.0, 1.05), .012, ST('#b08a4a')); cyl((2.85, 3.0, 1.03), (2.85, 3.0, 1.18), .14, mat('#4f8a5a', .3, emit=.9), .07); bulb((2.85, 2.95, 1.0), 30); lamp((3.7, 1.9), 1.5, 70); sofa((3.4, 2.5, 0), .95, '#6b4a34', -1.4); bulb((2.0, 1.5, 2.8), 26)
def r6():  # bookshop
    room(mat('#6e5a44', .9), WOOD('#a8835f', 1.6)); m = WOOD('#8a5f3c'); [shelves(.12 + i * 1.32, 1.44 + i * 1.32, 4.22, 4.58, .1, 2.6, 6, 'book', m) for i in range(3)]; [shelves(1.2, 4.2, a, b, .1, 2.6, 6, 'book', m, along='y') for a, b in ((.36, .02), (W - .36, W - .02))]; box((1.2, 1.7, 0), (3.0, 2.7, .72), m, .01)
    for i in range(22): x, y = 1.3 + (i % 6) * .28, 1.8 + i // 6 * .23; [box((x, y, .72 + k * .03), (x + .2, y + .15, .748 + k * .03), PL(pick('#8c2f2a', '#2f4d66', '#d8c9a0', '#3f5f45', '#b9762f', '#e6e0d2')), .002, seg=1) for k in range(int(rng.integers(1, 5)))]
    [pend(x, y, 2.35, 42, '#2f4a3e') for x, y in ((1.3, 2.2), (2.9, 2.2), (2.1, 3.5))]; box((1.5, 4.18, 2.72), (2.7, 4.22, 2.98), PL('#1c2a24')); 
def r7():  # cafe
    room(mat('#d8cbb4', .9), mat('#b8b0a4', .5, 'city_tile', 1.), back=mat('#3d5a52', .35, 'mc_qtile', .7)); box((.5, 3.2, 0), (3.7, 3.85, 1.02), WOOD('#a5764e'), .01); box((.45, 3.14, 1.02), (3.75, 3.9, 1.07), mat('#e2ddd2', .25, 'city_stone', 1.5), .008); box((2.7, 3.25, 1.07), (3.45, 3.75, 1.50), ST('#c2c5c7', .22), .03); [cyl((x, 3.22, 1.26), (x, 3.10, 1.22), .025, PL('#151515')) for x in (2.9, 3.2)]; box((.7, 3.2, 1.07), (1.75, 3.7, 1.42), mat('#c8d8da', .05), .01); [ball((.8 + i * .16, 3.3, 1.45), .055, PL(pick('#c08a4a', '#8a5228', '#d8b078')), (1, 1, .6)) for i in range(6)]
    for z in (1.6, 2.0): box((.5, 4.35, z - .03), (3.7, 4.58, z), WOOD('#7a5538')); goods(.6, 3.6, 4.38, 4.56, z, .3, pick('bottle', 'tin'), .05)
    box((1.2, 4.55, 2.36), (3.0, 4.58, 3.0), PL('#16191a')); [box((1.35, 4.54, z), (1.35 + r(.5, 1.3), 4.552, z + .025), PL('#f0ece0'), .001) for z in (2.5, 2.6, 2.7, 2.82)]; [pend(x, 3.0, 2.0, 32, '#c08a3a') for x in (1.0, 2.1, 3.2)]
    for x, y in ((1.0, 1.6), (3.1, 1.8)): cyl((x, y, 0), (x, y, .72), .03, PL('#1e1e1e')); cyl((x, y, 0), (x, y, .02), .22, PL('#1e1e1e')); cyl((x, y, .72), (x, y, .75), .34, mat('#e8e4da', .3, 'city_stone', 1.)); chair((x - .5, y + .1, 0), 1.4, WOOD('#b88860')); chair((x + .45, y - .2, 0), -1.9, WOOD('#b88860')); cyl((x + .1, y, .75), (x + .1, y, .83), .04, PL('#f4f0e6'))
def r8():  # clothes
    room(mat('#e4dcd0', .9), mat('#cfc8bc', .4, 'city_stone', 1.8), back=mat('#b89c86', .9)); rail(.5, 2.0, 4.0, 1.65, 15); rail(2.3, 3.8, 4.0, 1.65, 14); rail(1.3, 3.0, .45, 1.6, 15, 'y'); table((2.4, 2.2), 1.3, .8, WOOD('#c8a27a'), .6); [goods(1.85, 2.95, y, y + .32, .6, .22, 'cloth') for y in (1.88, 2.24)]; box((.5, 4.3, 2.05), (3.8, 4.58, 2.08), WOOD('#c8a27a')); goods(.6, 3.7, 4.32, 4.56, 2.08, .4, 'cloth', .12); box((3.6, 2.2, .1), (4.15, 2.26, 2.1), ST('#d8d8d8', .04), .01) if 0 else None
    for x, c in ((3.5, '#35415e'),): cyl((x, 2.4, 0), (x, 2.4, .02), .2, ST()); cyl((x, 2.4, 0), (x, 2.4, .9), .015, ST()); ball((x, 2.4, 1.25), .2, CLOTH(c), (1, .62, 1.9)); cyl((x, 2.4, .5), (x, 2.4, 1.0), .24, CLOTH(c), .16); ball((x, 2.4, 1.72), .09, PL('#e8e0d4', .3), (.9, 1, 1.25))
    [area((x, y, H - .05), .1, .1, 45, (1, .9, .78)) for x in (.8, 2.1, 3.4) for y in (1.5, 3.3)]; [cyl((x, y, H - .02), (x, y, H), .06, mat('#fff0dc', .5, emit=6)) for x in (.8, 2.1, 3.4) for y in (1.5, 3.3)]
def r9():  # grocer
    room(mat('#e8e6dc', .9), mat('#c9c6bc', .4, 'mc_lino', 1.5)); m = PL('#e8e6e0'); [shelves(.1 + i * 1.33, 1.43 + i * 1.33, 4.16, 4.58, .12, 2.3, 5, 'tin', m) for i in range(3)]; [shelves(1.0, 4.1, a, b, .12, 2.0, 5, 'tin', m, along='y') for a, b in ((.40, .02), (W - .40, W - .02))]
    for i, c in enumerate(('#c8372b', '#e08a2e', '#7a9a3a', '#d8c23a')): x = 1.0 + i * .56; o = box((x, 1.9, .55), (x + .52, 2.5, .72), WOOD('#b08050'), .006, (.25, 0, 0)); [ball((x + .06 + (k % 5) * .1, 2.0 + k // 5 * .11, .72 + (k // 5) * .028 + r(0, .02)), .052, PL(c, .35)) for k in range(20)]
    box((.98, 2.0, 0), (3.28, 2.5, .55), WOOD('#8a6040')); strip(1.3, 2.4, 1.6, 95); strip(2.9, 2.4, 1.6, 95); box((1.2, 4.1, 2.45), (3.0, 4.14, 2.85), PL('#3f6b45')); box((1.4, 4.09, 2.58), (2.8, 4.11, 2.70), PL('#f0ece0'))
def r10():  # beauty studio
    room(mat('#f0e6e0', .9), WOOD('#d8bfa4', 1.6), back=mat('#d9b3a6', .9)); 
    for x in (.95, 2.1, 3.25): cyl((x, 4.57, 1.62), (x, 4.52, 1.62), .43, mat('#ffe0c0', .5, emit=3.), n=48); cyl((x, 4.54, 1.62), (x, 4.505, 1.62), .39, mat('#b9a8a0', .12), n=48); box((x - .48, 4.22, .78), (x + .48, 4.56, .83), mat('#efe9e2', .2, 'city_stone', 1.5)); goods(x - .4, x + .4, 4.35, 4.5, .83, .2, 'bottle', .05); bulb((x, 4.1, 1.75), 16, (1, .84, .7), .2); cyl((x, 3.5, 0), (x, 3.5, .03), .26, ST()); cyl((x, 3.5, 0), (x, 3.5, .45), .04, ST()); box((x - .28, 3.24, .44), (x + .28, 3.78, .58), mat('#caa08e', .4), .05, seg=4); box((x - .27, 3.20, .5), (x + .27, 3.32, 1.05), mat('#caa08e', .4), .05, (-.1, 0, 0), 4); [box((x + s * .30 - .03, 3.28, .66), (x + s * .30 + .03, 3.72, .72), mat('#caa08e', .4), .02) for s in (-1, 1)]
    plant((.4, 2.4), 1.6, '#f0ebe4'); plant((3.85, 2.0), 1.3, '#f0ebe4'); box((1.4, 1.7, .0), (2.8, 2.2, .95), PL('#f6f0ea', .25), .03); box((1.36, 1.66, .95), (2.84, 2.24, .99), WOOD('#c8a27a')); goods(1.5, 2.2, 1.8, 1.95, .99, .22, 'bottle', .06); [pend(x, 2.0, 2.2, 26, '#c9a46a', .11) for x in (1.6, 2.6)]
def r11():  # gym
    room(mat('#33373b', .9), mat('#1f2123', .9, 'grain' if 0 else None), '#26292c', back=mat('#202326', .6), skirt=None); box((0, 4.56, .9), (W, 4.59, 1.0), PL('#c5202a', .4)); box((.3, 4.54, 1.1), (W - .3, 4.575, 2.5), ST('#d0d4d8', .04), .002); g = PL('#141517', .5); red = PL('#c5202a', .4)
    for z in (.32, .72): box((.5, 3.95, z - .03), (3.7, 4.40, z), ST('#3a3d40')); 
    for z in (.32, .72): [(cyl((x, 4.0, z + .09), (x, 4.36, z + .09), .018, ST()), cyl((x, 4.0, z + .09), (x, 4.13, z + .09), .085, g, n=8), cyl((x, 4.23, z + .09), (x, 4.36, z + .09), .085, g, n=8)) for x in np.arange(.65, 3.65, .215)]
    for x in (.48, 3.68): box((x - .03, 3.95, 0), (x + .03, 4.42, .8), ST('#3a3d40'))
    b = 1.15; [box((b + s * .55 - .035, 2.55, 0), (b + s * .55 + .035, 2.62, 2.2), ST('#24272a'), .006) for s in (-1, 1)]; box((b - .55, 2.55, 2.13), (b + .55, 2.62, 2.2), ST('#24272a')); cyl((b - .95, 2.5, 1.2), (b + .95, 2.5, 1.2), .014, ST()); [cyl((b + s * q, 2.5, 1.2), (b + s * (q + .045), 2.5, 1.2), rr, m, n=36) for s in (-1, 1) for q, rr, m in ((.68, .225, red), (.735, .225, g), (.79, .16, g))]; box((b - .15, 1.75, .40), (b + .15, 2.95, .48), mat('#1a1b1d', .5), .03, seg=3); [box((b - .13, y, 0), (b + .13, y + .06, .4), ST('#24272a')) for y in (1.85, 2.8)]
    t = 3.1; box((t - .38, 1.9, .05), (t + .38, 3.5, .20), PL('#26292c'), .02); box((t - .26, 1.92, .195), (t + .26, 3.4, .21), mat('#0c0d0e', .8), .004); [cyl((t + s * .36, 3.3, .2), (t + s * .36, 3.45, 1.25), .028, ST()) for s in (-1, 1)]; box((t - .40, 3.36, 1.2), (t + .40, 3.46, 1.52), PL('#17191b'), .02, (-.2, 0, 0)); box((t - .22, 3.345, 1.27), (t + .22, 3.36, 1.46), mat('#e04a3a', .3, emit=1.6), .002, (-.2, 0, 0)); [cyl((t + s * .36, 2.75, .95), (t + s * .36, 3.4, 1.05), .02, g) for s in (-1, 1)]
    ball((2.1, 1.6, .33), .33, mat('#7c8a94', .5)); strip(1.0, 2.5, 2.4, 85); strip(3.2, 2.5, 2.4, 85); box((1.9, 1.0, H - .05), (2.3, 4.4, H - .02), mat('#ff3a30', .5, emit=1.2), .004)
def r12():  # restaurant
    room(mat('#7a2f2a', .9), WOOD('#6e4c34', 1.6), '#2a2220', back=mat('#8a5a44', .8, 'mc_brick', 1.6)); shelves(1.0, 3.2, 4.30, 4.58, 1.2, 2.5, 3, 'bottle', WOOD('#4e3322')); area((2.1, 4.2, 2.62), 2.0, .1, 22, (1, .7, .4)); box((.8, 3.6, 0), (3.4, 4.0, 1.05), WOOD('#5a3a26')); box((.75, 3.55, 1.05), (3.45, 4.05, 1.09), mat('#2a2624', .15, 'city_stone', 1.4))
    for x, y in ((.95, 1.5), (3.15, 1.6), (2.05, 2.5)): cyl((x, y, 0), (x, y, .72), .03, PL('#1b1817')); box((x - .38, y - .36, .72), (x + .38, y + .36, .745), CLOTH('#f2ece0'), .004); box((x - .39, y - .37, .52), (x + .39, y + .37, .735), CLOTH('#f2ece0'), .01) ; chair((x - .58, y, 0), 1.57, CLOTH('#4a1f1c'), WOOD('#3a261a')); chair((x + .58, y, 0), -1.57, CLOTH('#4a1f1c'), WOOD('#3a261a')); cyl((x, y, .745), (x, y, .85), .03, mat('#ffc27a', .4, emit=6)); bulb((x, y, .95), 7); cyl((x + .15, y - .1, .745), (x + .15, y - .1, .90), .03, mat('#d8e2e4', .05)); cyl((x - .16, y - .12, .745), (x - .16, y - .12, .755), .11, PL('#faf6ee', .2))
    [pend(x, y, 1.95, 26, '#2a2522') for x, y in ((.95, 1.5), (3.15, 1.6), (2.05, 2.5))]
def r13():  # stripped, nothing left but the wiring
    room(mat('#a8a49a', .95, 'mc_wall', 2.), mat('#8f8c86', .9, 'city_concrete', 2.), '#8a8780', skirt=None); door(2.6, c='#8f7a60'); 
    for _ in range(9): x, y = r(.4, 3.8), r(1, 4.2); z = r(1.2, 2.7); cyl((x, y, H), (x + r(-.2, .2), y, z), .006, PL('#151515'), n=6)
    for _ in range(26): x, y, s = r(.3, 3.9), r(1.6, 4.3), r(.05, .28); box((x, y, 0), (x + s * 1.6, y + s, s * .5), mat(pick('#9a958a', '#857f74', '#6f6a62'), .95), .01, (r(-.3, .3), r(-.3, .3), r(0, 3)))
    box((.5, 3.2, 0), (1.6, 3.9, .04), WOOD('#8a7050')); [box((.6 + i * .25, 4.2, 0), (.66 + i * .25, 4.5, 2.2), WOOD('#a89070'), .003, (r(-.16, -.08), r(-.05, .05), 0)) for i in range(4)]; bulb((2.1, 2.4, 2.5), 130, (1, .86, .66)); ball((2.1, 2.4, 2.62), .045, mat('#ffe2b4', .5, emit=14)); cyl((2.1, 2.4, 2.66), (2.1, 2.4, H), .006, PL('#151515'), n=6)
def r14():  # ransacked
    room(mat('#b4aca0', .95, 'mc_wall', 2.), WOOD('#8a6a50', 1.6)); m = WOOD('#7a5538'); o = shelves(.3, 1.6, 4.24, 4.58, .1, 2.3, 5, 'none', m) if 0 else None
    for i in range(5): box((.3, 4.24, .1 + i * .5), (1.9, 4.58, .13 + i * .5), m); i < 4 and rng.random() < .8 and goods(.35, .35 + r(.3, 1.2), 4.27, 4.56, .13 + i * .5, .42, 'book')
    for x in (.3, 1.87): box((x, 4.24, 0), (x + .03, 4.58, 2.2), m)
    o = box((-.8, -.17, -1.05), (.8, .17, 1.05), m, .01); o.location = (2.9, 3.0, .62); o.rotation_euler = (1.15, .15, .5)
    for _ in range(70): x, y = r(.5, 3.8), r(1.3, 4.1); box((x, y, .0), (x + r(.1, .22), y + r(.12, .28), r(.01, .05)), PL(pick('#8c2f2a', '#2f4d66', '#d8c9a0', '#f0ece2', '#f0ece2', '#b9762f')), .002, (r(-.25, .25), r(-.25, .25), r(0, 3)), 1)
    chair((1.2, 2.2, 0), .6, WOOD('#a87850')); o = sofa((1.5, 3.3, 0), 1.6, '#6e6a5c', .35); frame((2.9, D, 1.9), .8, .6, '#9cb0b4'); bulb((2.2, 1.6, 2.7), 95, (1, .84, .62)); bulb((3.4, 3.9, .5), 14, (1, .6, .3))
def r15():  # burnt out: only shapes; the shader sets the fire
    c = mat('#1a1716', .95, 'city_concrete', 2.); room(c, mat('#141210', .95, 'city_concrete', 1.5), '#100e0d', skirt=None); k = mat('#0c0a09', .9, 'city_wood', 1.); 
    for i in range(7): x = r(.2, 3.8); cyl((x, r(2, 4.4), 0), (x + r(-1.4, 1.4), r(2.4, 4.4), r(1.6, 3.2)), r(.03, .07), k, n=8)
    for i in range(5): box((.3, 4.24, .1 + i * .5), (2.0 - i * .22, 4.58, .13 + i * .5), k, .01, (0, r(-.12, .12), 0))
    for _ in range(40): x, y, s = r(.2, 3.9), r(1.2, 4.3), r(.06, .3); box((x, y, 0), (x + s * 1.6, y + s, s * .6), k, .01, (r(-.4, .4), r(-.4, .4), r(0, 3)))
    sofa((2.8, 3.2, 0), 1.5, '#0e0c0b', -.3); area((2.1, 1.2, 3.0), 2, 1, 260, (1, .95, .9)); bulb((1.2, 3.4, .5), 60, (1, .5, .2))
for i in [int(a) for a in sys.argv[2:]] or range(16):
    bpy.ops.wm.read_factory_settings(use_empty=True); D_ = bpy.data; MATS.clear(); rng = np.random.default_rng(50 + i); globals()[f'r{i}'](); s = bpy.context.scene; w = D_.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    cam = D_.cameras.new('c'); cam.sensor_fit = 'HORIZONTAL'; cam.angle = 2 * math.atan(W / 2 / D); cam.clip_start = D + .005; cam.clip_end = 30; o = D_.objects.new('c', cam); o.location = (W / 2, -D, H / 2); o.rotation_euler = (math.pi / 2, 0, 0); s.collection.objects.link(o); s.camera = o
    s.render.engine = 'CYCLES'; s.cycles.samples = 36; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.resolution_x, s.render.resolution_y = 672, 512; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = -.35; s.render.filepath = f'{WORK}/r{i:02d}.png'; bpy.ops.render.render(write_still=True)
    m = D_.materials.new('z'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); x = t.nodes.new('ShaderNodeSeparateXYZ'); q = t.nodes.new('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[1].default_value = D; e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Position'], x.inputs[0]); t.links.new(x.outputs[1], q.inputs[0]); t.links.new(q.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], u.inputs[0])
    s.view_layers[0].material_override = m; s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01; s.view_settings.view_transform = 'Raw'; s.view_settings.exposure = 0; s.render.image_settings.color_mode = 'BW'; s.render.filepath = f'{WORK}/z{i:02d}.png'; bpy.ops.render.render(write_still=True); print('room', i, flush=True)
