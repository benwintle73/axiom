"""Materials and files for the Unreal cars: Car (ue_car_lib) -> Blender scene -> .glb"""
from ue_car_lib import *
import bpy
def lin(h): c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + (1.,)
# colour, metal, rough, then extras
MATS = dict(paint=('#2f4550', .55, .32, dict(coat=1.)), gloss=('#050506', 0, .06, dict(coat=.5)), trim=('#17181a', 0, .55, {}), rubber=('#0d0d0e', 0, .7, {}), glass=('#e6efeb', 0, .0, dict(glass=1, tint='#e6efeb')), glass_dark=('#4a5254', 0, .0, dict(glass=1, tint='#59625f')), frit=('#050505', 0, .45, {}), lamp_back=('#8a1a14', .3, .35, {}), lamp_clear=('#ffffff', 0, .0, dict(glass=1)), lamp_red=('#c01010', 0, .02, dict(glass=1, tint='#ff4a38')), chrome=('#d8dadc', 1, .14, {}), lamp_in=('#060607', .2, .35, {}), lamp_white=('#eef4ff', 0, .3, {}), lamp_led=('#dfe6ee', .2, .25, {}), lamp_amber=('#d98a2b', 0, .25, {}), lamp_glow=('#f0584a', 0, .3, {}), lamp_block=('#d8352a', 0, .2, {}), under=('#101112', 0, .8, {}), liner=('#0c0d0e', 0, .95, {}),
    tyre=('#141414', 0, .82, {}), wheel=('#8e9296', .9, .30, dict(coat=.6)), wheel_cap=('#1a1b1d', .6, .3, {}), disc=('#8b8a88', 1, .34, {}), hub=('#4a4947', .8, .55, {}), caliper=('#3a3d40', .5, .45, {}), plate=('#e8e6dc', 0, .4, {}), interior_leather=('#3b3733', 0, .52, {}), interior_stitch=('#a39a8c', 0, .8, {}), interior_plastic=('#1b1c1e', 0, .6, {}), interior_soft=('#232427', 0, .7, {}), interior_trim=('#6f7276', .85, .35, {}), interior_carpet=('#1c1c1e', 0, .98, {}), interior_head=('#8d8a84', 0, .95, {}), belt=('#18191b', 0, .75, {}), screen=('#08090b', 0, .08, {}))
TEXD = WORK + '/tex/'  # material -> (colour, normal, rough), metres of cloth in one picture
PICS = dict(tyre=('tyre_c.jpg', 'tyre_n.png', 'tyre_r.jpg', 1), plate=('plate_c.jpg', 'plate_n.png', None, 1), screen=('screen_c.jpg', None, None, 1), interior_leather=('leather_c.jpg', 'leather_n.jpg', None, .32), interior_soft=(None, 'leather_n.jpg', None, .16), interior_plastic=(None, 'leather_n.jpg', None, .10), trim=(None, 'leather_n.jpg', None, .12), interior_carpet=('carpet_c.jpg', 'carpet_n.jpg', None, .45), liner=(None, 'carpet_n.jpg', None, .4), interior_head=('cloth_c.jpg', 'cloth_n.jpg', None, .10))
DIRTY = dict(paint=1., gloss=.8, trim=.9, glass=.10, glass_dark=.14, lamp_clear=.12, lamp_red=.2, tyre=.22, wheel=.8, chrome=.4, plate=.3, liner=1., under=1., rubber=.6)
LOOK = os.environ.get('LOOK', '1') == '1'  # the look-check scene shows the dirt that Unreal reads from the vertex colours; the .glb carries plain materials
def material(n, look=LOOK):
    m = bpy.data.materials.get(n)
    if m: return m
    c, me, ro, x = MATS.get(n, ('#808080', 0, .5, {})); m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nd, l = nt.nodes, nt.links; b = nd['Principled BSDF']; I = b.inputs; I['Base Color'].default_value = lin(c); I['Metallic'].default_value = me; I['Roughness'].default_value = ro
    if 'coat' in x: I['Coat Weight'].default_value = x['coat']; I['Coat Roughness'].default_value = .02
    if 'glass' in x: I['Transmission Weight'].default_value = 1; I['IOR'].default_value = 1.5; I['Base Color'].default_value = lin(x.get('tint', '#ffffff'))
    def pic(f, data): t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEXD + f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t.outputs[0]
    if n in PICS:
        q = PICS[n]
        if q[0]: l.new(pic(q[0], 0), I['Base Color'])
        if q[1]: k = nd.new('ShaderNodeNormalMap'); k.inputs[0].default_value = .8; l.new(pic(q[1], 1), k.inputs[1]); l.new(k.outputs[0], I['Normal'])
        if q[2]: l.new(pic(q[2], 1), I['Roughness'])
        if n == 'screen': l.new(pic(q[0], 0), I['Emission Color']); I['Emission Strength'].default_value = .8
    out = b.outputs[0]
    if look and 'glass' in x:  # light and shadow pass straight through, as they do in the game
        lp = nd.new('ShaderNodeLightPath'); tr = nd.new('ShaderNodeBsdfTransparent'); t = np.array(lin(x.get('tint', '#ffffff'))); tr.inputs[0].default_value = tuple(t); mx = nd.new('ShaderNodeMixShader'); ma = nd.new('ShaderNodeMath'); ma.operation = 'MAXIMUM'; l.new(lp.outputs['Is Shadow Ray'], ma.inputs[0]); l.new(lp.outputs['Is Diffuse Ray'], ma.inputs[1]); l.new(ma.outputs[0], mx.inputs[0]); l.new(out, mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); out = mx.outputs[0]; l.new(out, nd['Material Output'].inputs[0])
    if look and n in DIRTY:
        vc = nd.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; se = nd.new('ShaderNodeSeparateColor'); l.new(vc.outputs[0], se.inputs[0]); ob = nd.new('ShaderNodeTexCoord'); no = nd.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 26; no.inputs['Detail'].default_value = 9; no.inputs['Roughness'].default_value = .72; l.new(ob.outputs['Object'], no.inputs[0])
        r = nd.new('ShaderNodeMapRange'); r.inputs[1].default_value = .30; r.inputs[2].default_value = .72; l.new(no.outputs[0], r.inputs[0]); mu = nd.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l.new(r.outputs[0], mu.inputs[0]); l.new(se.outputs[0], mu.inputs[1]); d = nd.new('ShaderNodeMath'); d.operation = 'MULTIPLY'; d.use_clamp = True; d.inputs[1].default_value = 1.5 * DIRTY[n]; l.new(mu.outputs[0], d.inputs[0])
        db = nd.new('ShaderNodeBsdfPrincipled'); db.inputs['Base Color'].default_value = (.075, .066, .054, 1); db.inputs['Roughness'].default_value = .85; mx = nd.new('ShaderNodeMixShader'); l.new(d.outputs[0], mx.inputs[0]); l.new(out, mx.inputs[1]); l.new(db.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], nd['Material Output'].inputs[0])
    return m
B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])  # ours (y up, front +z) -> Blender (z up, front -y); the .glb has our axes again
def to_blend(C, path):
    bpy.ops.wm.read_factory_settings(use_empty=True); root = bpy.data.objects.new('car', None); bpy.context.scene.collection.objects.link(root)
    for n, p in C.parts.items():
        by = {}
        for m, g, k in p['geo']: by.setdefault(m, []).append(g)
        G = {m: join(v) for m, v in by.items()}; V = np.concatenate([g.V for g in G.values()]) - p['pivot']; N = np.concatenate([g.N for g in G.values()]); k = np.cumsum([0] + [len(g.V) for g in G.values()]); T = np.concatenate([g.T + o for g, o in zip(G.values(), k)]); mi = np.concatenate([np.full(len(g.T), i) for i, g in enumerate(G.values())]); me = bpy.data.meshes.new(n)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', (V @ B.T).astype('f4').ravel()); me.loops.add(len(T) * 3); me.loops.foreach_set('vertex_index', T.ravel().astype('i4')); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(len(T), dtype='i4') * 3); me.polygons.foreach_set('material_index', mi.astype('i4'))
        if any(g.U is not None for g in G.values()): u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.concatenate([g.U if g.U is not None else g.V[:, :2] for g in G.values()])[T.ravel()].astype('f4').ravel())
        if all(g.C is not None for g in G.values()): c = np.concatenate([g.C for g in G.values()]); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype('f4').ravel())
        for m in G: me.materials.append(material(m))
        me.update(calc_edges=True); me.normals_split_custom_set_from_vertices((unit(N) @ B.T).astype('f4')); o = bpy.data.objects.new(n, me); o.location = B @ p['pivot']; o.parent = root; bpy.context.scene.collection.objects.link(o)
    for n, p in C.parts.items():  # a side pane hangs in its door: open the door and the glass comes too
        d = 'door' + n[5:]
        if n[:6] in ('glass_',) and d in C.parts: o = bpy.data.objects[n]; o.parent = bpy.data.objects[d]; o.location = B @ (np.array(p['pivot']) - C.parts[d]['pivot'])
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)

def fbm(P, f, seed=0):
    """cheap smooth noise about 0..1"""
    r = np.random.default_rng(seed); v = 0; a = 1.; t = 0
    for o in range(4):
        for _ in range(4): k = r.normal(size=3); k = k / np.linalg.norm(k) * f; v = v + a * np.sin(P @ k * 2 * PI + r.random() * 9 + 1.3 * np.sin(P[:, ::-1] @ k * 4)); t += a
        a *= .55; f *= 2.1
    return np.clip(.5 + v / t * 1.1, 0, 1)
def finish(s, C, film=1.):
    """texture coordinates in metres and the wear that the game reads: red = road film, green = scuffs, blue = 1 (free)"""
    for n, p in C.parts.items():
        out = []
        for m, g, k in p['geo']:
            if g.U is None: g = uv_box(g, PICS[m][3] if m in PICS else 1.)
            P = g.V; y = P[:, 1]; inn = m.startswith('interior') or m in ('belt', 'screen')
            low = np.exp(-np.maximum(y - .16, 0) / .16); d = .10 + .80 * low + .10 * np.maximum(g.N[:, 1], 0); spray = 0
            for a in s.AX: spray = spray + .75 * np.exp(-((P[:, 2] - (a - .52)) / .22) ** 2) * np.exp(-np.maximum(y - .2, 0) / .24)  # thrown up behind each wheel
            tail_ = .40 * sstep(-1.95, -2.2, P[:, 2]) * np.exp(-np.maximum(y - .3, 0) / .45); d = (d + spray + tail_) * (.45 + .9 * fbm(P, 1.6, 1)) * film
            if inn: d = .12 * fbm(P, 3, 2)
            w = np.clip(fbm(P, 5, 3) - .45, 0, 1) * (.35 + .8 * low); g.C = np.c_[np.clip(d, 0, 1), np.clip(w, 0, 1), np.ones(len(P))]; out.append((m, g, k))
        p['geo'] = out
def to_glb(C, path):
    """the game file: every part an object standing on its hinge, plain materials with their pictures, dirt and wear in the vertex colours"""
    global LOOK
    keep = LOOK; m0 = material.__defaults__; material.__defaults__ = (False,); to_blend(C, path[:-4] + '.blend'); material.__defaults__ = m0
    for o in bpy.data.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_tangents=True, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True, export_image_format='AUTO', export_materials='EXPORT', export_animations=False, export_morph=False, export_skins=False); os.remove(path[:-4] + '.blend'); print(path, round(os.path.getsize(path) / 1e6, 1), 'MB')
