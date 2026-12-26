"""Materials and files for the Unreal cars: Car (ue_car_lib) -> Blender scene -> .glb"""
from ue_car_lib import *
import bpy
def lin(h): c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + (1.,)
# colour, metal, rough, then extras
MATS = dict(paint=('#2f4550', .55, .32, dict(coat=1.)), gloss=('#050506', 0, .06, dict(coat=.5)), trim=('#17181a', 0, .55, {}), rubber=('#0d0d0e', 0, .7, {}), glass=('#e4f1ea', 0, .0, dict(glass=1, tint='#e4f1ea')), glass_dark=('#4a5254', 0, .0, dict(glass=1, tint='#59625f')), frit=('#020202', 0, .6, {}), frit_dots=('#020202', 0, .6, {}), lamp_back=('#8a1a14', .3, .35, {}), lamp_clear=('#ffffff', 0, .0, dict(glass=1)), lamp_red=('#c01010', 0, .02, dict(glass=1, tint='#ff4a38')), chrome=('#d8dadc', 1, .14, {}), lamp_in=('#060607', .2, .35, {}), lamp_white=('#eef4ff', 0, .3, {}), lamp_led=('#dfe6ee', .2, .25, {}), lamp_amber=('#d98a2b', 0, .25, {}), lamp_glow=('#f0584a', 0, .3, {}), lamp_block=('#d8352a', 0, .2, {}), under=('#101112', 0, .8, {}), liner=('#1b1c1e', 0, .95, {}),
    tyre=('#141414', 0, .82, {}), wheel=('#8e9296', .9, .30, dict(coat=.6)), wheel_cap=('#1a1b1d', .6, .3, {}), disc=('#8b8a88', 1, .34, {}), hub=('#4a4947', .8, .55, {}), caliper=('#3a3d40', .5, .45, {}), plate=('#e8e6dc', 0, .4, {}), interior_leather=('#3b3733', 0, .52, {}), interior_stitch=('#a39a8c', 0, .8, {}), interior_plastic=('#2d2e30', 0, .6, {}), interior_soft=('#333437', 0, .7, {}), interior_trim=('#6f7276', .85, .35, {}), interior_carpet=('#1c1c1e', 0, .98, {}), interior_head=('#b5b1a8', 0, .95, {}), belt=('#18191b', 0, .75, {}), screen=('#08090b', 0, .08, {}))
TEXD = WORK + '/tex/'  # material -> (colour, normal, rough), metres of cloth in one picture
PICS = dict(tyre=('tyre_c.jpg', 'tyre_n.png', 'tyre_r.jpg', 1), plate=('plate_c.jpg', 'plate_n.png', None, 1), screen=('screen_c.jpg', None, None, 1), interior_leather=('leather_c.jpg', 'leather_n.jpg', None, .32), interior_soft=(None, 'leather_n.jpg', None, .16), interior_plastic=(None, 'leather_n.jpg', None, .10), trim=(None, 'leather_n.jpg', None, .12), interior_carpet=('carpet_c.jpg', 'carpet_n.jpg', None, .45), liner=(None, 'carpet_n.jpg', None, .4), interior_head=('cloth_c.jpg', 'cloth_n.jpg', None, .10))
DIRTY = dict(paint=1., gloss=.7, trim=.9, glass=.5, lamp_clear=.5, lamp_red=.6, tyre=.45, wheel=1., disc=.35, caliper=.8, chrome=.5, plate=.3, liner=1., under=1., rubber=.6)
LOOK = os.environ.get('LOOK', '1') == '1'  # the look-check scene shows the dirt that Unreal reads from the vertex colours; the .glb carries plain materials
def _math(nt, op, a, b=None, cl=False):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op; m.use_clamp = cl
    for i, q in enumerate((a, b)):
        if q is None: continue
        if isinstance(q, (int, float)): m.inputs[i].default_value = q
        else: nt.links.new(q, m.inputs[i])
    return m.outputs[0]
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
    if n == 'frit_dots': t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEXD + 'frit_a.png', check_existing=True); l.new(t.outputs[1], I['Alpha']); m.surface_render_method = 'DITHERED'
    out = b.outputs[0]
    if look and n == 'glass':  # window glass as the game draws it: tint, and one reflecting face
        tr = nd.new('ShaderNodeBsdfTransparent'); t = np.array(lin(x['tint'])); tr.inputs[0].default_value = tuple(np.sqrt(t)); gl = nd.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.; fr = nd.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.45; ge = nd.new('ShaderNodeNewGeometry'); f = _math(nt, 'MULTIPLY', fr.outputs[0], _math(nt, 'SUBTRACT', 1., ge.outputs['Backfacing'])); mx = nd.new('ShaderNodeMixShader'); l.new(f, mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(gl.outputs[0], mx.inputs[2]); out = mx.outputs[0]; l.new(out, nd['Material Output'].inputs[0])
    elif look and 'glass' in x:  # light and shadow pass straight through, as they do in the game
        lp = nd.new('ShaderNodeLightPath'); tr = nd.new('ShaderNodeBsdfTransparent'); t = np.array(lin(x.get('tint', '#ffffff'))); tr.inputs[0].default_value = tuple(t); mx = nd.new('ShaderNodeMixShader'); ma = nd.new('ShaderNodeMath'); ma.operation = 'MAXIMUM'; l.new(lp.outputs['Is Shadow Ray'], ma.inputs[0]); l.new(lp.outputs['Is Diffuse Ray'], ma.inputs[1]); l.new(ma.outputs[0], mx.inputs[0]); l.new(out, mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); out = mx.outputs[0]; l.new(out, nd['Material Output'].inputs[0])
    if look and n in DIRTY:  # how the game should mix it, with grime_m.png once a metre (see finish)
        N_ = lambda op, a, b=None, cl=False: _math(nt, op, a, b, cl)
        vc = nd.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; se = nd.new('ShaderNodeSeparateColor'); l.new(vc.outputs[0], se.inputs[0]); film, wear, dust = se.outputs; tiled = n not in ('tyre', 'plate')
        if tiled:
            uv = nd.new('ShaderNodeUVMap'); mp = nd.new('ShaderNodeMapping'); k = PICS[n][3] if n in PICS else 1.; mp.inputs['Scale'].default_value = (k, k, k); l.new(uv.outputs[0], mp.inputs[0]); t = nd.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEXD + 'grime_m.png', check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; l.new(mp.outputs[0], t.inputs[0]); g = nd.new('ShaderNodeSeparateColor'); l.new(t.outputs[0], g.inputs[0]); sp, run, chip = g.outputs
            film = N_('MULTIPLY', film, N_('SUBTRACT', 1., N_('MULTIPLY', run, .62))); dots = N_('MULTIPLY', N_('MULTIPLY', N_('SUBTRACT', N_('MULTIPLY', film, 1.1), sp), 9., True), .62); al = N_('MAXIMUM', N_('MULTIPLY', film, .80), N_('MINIMUM', dots, N_('MULTIPLY', film, 3.)))
        else: al = N_('MULTIPLY', film, .8)
        al = N_('MULTIPLY', al, DIRTY[n], True); O_ = nd['Material Output'].inputs[0]
        def over(top, fac, base): mx = nd.new('ShaderNodeMixShader'); l.new(fac, mx.inputs[0]); l.new(base, mx.inputs[1]); l.new(top, mx.inputs[2]); return mx.outputs[0]
        def flat(c, r): q = nd.new('ShaderNodeBsdfPrincipled'); q.inputs['Base Color'].default_value = (*c, 1); q.inputs['Roughness'].default_value = r; return q.outputs[0]
        if n in ('paint', 'trim'): out = over(flat((.30, .31, .32) if n == 'paint' else (.09, .09, .09), .55), N_('MULTIPLY', N_('MULTIPLY', N_('SUBTRACT', wear, chip), 14., True), .8), out)
        out = over(flat((.022, .018, .015) if n in ('wheel', 'disc', 'chrome', 'caliper') else (.098, .088, .073), .82), al, out); l.new(out, O_)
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
        d = p.get('parent', d)
        if (n[:6] == 'glass_' or 'parent' in p) and d in C.parts: o = bpy.data.objects[n]; o.parent = bpy.data.objects[d]; o.location = B @ (np.array(p['pivot']) - C.parts[d]['pivot'])
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)

def fbm(P, f, seed=0):
    """cheap smooth noise about 0..1"""
    r = np.random.default_rng(seed); v = 0; a = 1.; t = 0
    for o in range(4):
        for _ in range(4): k = r.normal(size=3); k = k / np.linalg.norm(k) * f; v = v + a * np.sin(P @ k * 2 * PI + r.random() * 9 + 1.3 * np.sin(P[:, ::-1] @ k * 4)); t += a
        a *= .55; f *= 2.1
    return np.clip(.5 + v / t * 1.1, 0, 1)
def finish(s, C, film=1.):
    """texture coordinates in metres, and what the game's dirt reads from the vertex colours: red = road film 0..1 (brake dust on wheels), green = wear, blue = 1 (free).
    The mix, with G = grime_m.png once a metre: f = red * (1 - .62 G.g); dirt = max(.8 f, min(3 f, .62 sat(9 (1.1 f - G.r)))); chip = .8 sat(14 (green - G.b))"""
    for n, p in C.parts.items():
        out = []
        for m, g, k in p['geo']:
            if g.U is None: g = uv_box(g, PICS[m][3] if m in PICS else 1.)
            P = g.V; y = P[:, 1]; ax = np.abs(P[:, 0]); soft = .80 + .40 * fbm(P, .55, 1); w = np.zeros(len(P))
            if m.startswith('interior') or m in ('belt', 'screen'): d = .10 * fbm(P, 1.2, 2)
            elif n[:5] == 'wheel' and m != 'tyre':  # brake dust: in the corners where spokes meet rim and hub, on their flanks, thin on the faces
                q = P - p['pivot']; r = np.hypot(q[:, 1], q[:, 2]); face = np.abs(g.N[:, 0]); d = .16 + .85 * np.exp(-((r - .216) / .016) ** 2) + .45 * np.exp(-((r - .090) / .018) ** 2) + .50 * (1 - face) + .30 * sstep(.075, .045, np.abs(q[:, 0])); d = d * (.8 + .4 * fbm(P, 3., 4))
            elif m in ('glass', 'glass_dark', 'lamp_clear', 'lamp_red'): d = .20 * np.exp(-np.maximum(y - .60, 0) / .10) + .02
            else:
                d = .78 * np.exp(-np.maximum(y - .19, 0) / .105) + .05 + .04 * np.maximum(g.N[:, 1], 0)
                for a in s.AX:  # thrown up and back behind each wheel, widening and thinning as it goes
                    b = (a - s.ARCH + .015) - P[:, 2]; h = .20 + .42 * np.maximum(b, 0); d = d + .62 * sstep(-.06, .05, b) * np.exp(-np.maximum(b, 0) / .34) * np.exp(-(np.maximum(y - .20 - .22 * np.maximum(b, 0), 0) / h) ** 2) * sstep(.55, .80, ax)
                    rr = np.hypot(P[:, 2] - a, y - s.R); d = d + .28 * np.exp(-np.maximum(rr - s.ARCH, 0) / .030) * sstep(.55, .80, ax)
                d = d + .34 * sstep(-1.95, -2.20, P[:, 2]) * np.exp(-(np.maximum(y - .30, 0) / .30) ** 2); d = d * soft
                front = sstep(1.55, 2.15, P[:, 2]); corner = front * sstep(.52, .78, ax) + sstep(-1.75, -2.10, P[:, 2]) * sstep(.55, .80, ax)
                w = .10 + .20 * front * np.exp(-((y - .55) / .35) ** 2) + .14 * sstep(1.2, 2.0, P[:, 2]) + .52 * corner * np.exp(-((y - .40) / .16) ** 2) * fbm(P, 1.4, 3) * 1.5 + .16 * np.exp(-np.maximum(y - .2, 0) / .05)
                if m == 'tyre': d = d * .8 + .1
            g.C = np.c_[np.clip(d * film, 0, 1), np.clip(w * film, 0, 1), np.ones(len(P))]; out.append((m, g, k))
        p['geo'] = out
def to_glb(C, path):
    """the game file: every part an object standing on its hinge, plain materials with their pictures, dirt and wear in the vertex colours"""
    global LOOK
    keep = LOOK; m0 = material.__defaults__; material.__defaults__ = (False,); to_blend(C, path[:-4] + '.blend'); material.__defaults__ = m0
    for o in bpy.data.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_tangents=True, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True, export_image_format='AUTO', export_materials='EXPORT', export_animations=False, export_morph=False, export_skins=False); os.remove(path[:-4] + '.blend'); print(path, round(os.path.getsize(path) / 1e6, 1), 'MB')
