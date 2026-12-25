"""Bare machines: brushed sheet, castings, turned steel, heat tint, cable and paper, for bodies that were never painted. Sits on top of enemy_mech.py (same kit, same bake, same files).
import it instead of enemy_mech:  from enemy_bare import *"""
import math; import enemy_mech as EM; from enemy_mech import *
_paint = EM.paint
# name: colour, roughness, metal, kind. brush: grain along that axis. cast: sand grain. turn: fine lathe lines
BARE = dict(brushed=((.52, .505, .485), .29, 1, 'brush'), sheet=((.38, .385, .40), .34, 1, 'brush'), cast=((.47, .48, .495), .48, 1, 'cast'), iron=((.105, .105, .11), .50, 1, 'cast'), turned=((.58, .58, .585), .20, 1, 'turn'), weld=((.23, .22, .215), .42, 1, 'weld'), brass=((.60, .42, .17), .30, 1, 'turn'), cu=((.62, .29, .14), .30, 1, 'wind'),
            cable=((.075, .078, .082), .52, 0, 'cable'), black=((.026, .028, .031), .50, .1, 'plain'), braid=((.27, .275, .28), .42, 1, 'braid'), paper=((.72, .64, .47), .88, 0, 'paper'), string=((.55, .47, .34), .92, 0, 'paper'), rubber2=((.022, .022, .023), .80, 0, 'plain'), red=((.42, .035, .022), .42, 0, 'plain'))
PAINT.update({k: (v[0], v[1], v[2], 0, v[0]) for k, v in BARE.items()})
def paint(name, kit):
    if name not in BARE or name in kit.tint: return _paint(name, kit)
    col, rough, metal, kind = BARE[name]; m = D.materials.new('b_' + name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); L = T.links
    def N(t, **k): n = T.nodes.new('ShaderNode' + t); [setattr(n, a, b) for a, b in k.items()]; return n
    def put(sock, v): L.new(v, sock) if hasattr(v, 'links') else setattr(sock, 'default_value', v)
    def M(op, a, b=0., c=None, clamp=False): n = N('Math', operation=op, use_clamp=clamp); put(n.inputs[0], a); put(n.inputs[1], b); c is None or put(n.inputs[2], c); return n.outputs[0]
    def step(x, a, b): n = N('MapRange', interpolation_type='SMOOTHSTEP'); put(n.inputs[0], x); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return n.outputs[0]
    def mix(f, a, b): n = N('Mix', data_type='RGBA'); put(n.inputs[0], f); put(n.inputs[6], (*a, 1) if isinstance(a, tuple) else a); put(n.inputs[7], (*b, 1) if isinstance(b, tuple) else b); return n.outputs[2]
    def vec(op, a, b, o=0): n = N('VectorMath', operation=op); put(n.inputs[0], a); put(n.inputs[1], b); return n.outputs[o]
    def mul(a, f): n = N('VectorMath', operation='SCALE'); put(n.inputs[0], a); put(n.inputs[3], f); return n.outputs[0]
    P = N('TexCoord').outputs['Object']; geo = N('NewGeometry')
    def noise(sc, det=4, st=(1, 1, 1), o=0): n = N('TexNoise'); mp = N('Mapping'); L.new(P, mp.inputs[0]); mp.inputs['Scale'].default_value = st; mp.inputs['Location'].default_value = (o, o * .7, o * .3); L.new(mp.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; return n.outputs[0]
    bv = N('Bevel', samples=4); bv.inputs[0].default_value = .0024; edge = step(M('SUBTRACT', 1., vec('DOT_PRODUCT', bv.outputs[0], geo.outputs['Normal'], 1)), .01, .12); ao = N('AmbientOcclusion', samples=4 if FAST else 10); ao.inputs['Distance'].default_value = .05; occ = M('SUBTRACT', 1., ao.outputs['AO'])
    fine, mid, big = noise(170, 4), noise(24, 5), noise(6, 3); h = 0.; sm_ = 0.; isM = metal > .5; v = tuple(col)
    c = mix(step(big, .3, .7), v, tuple(a * .86 for a in v)); ro = M('ADD', rough, M('MULTIPLY', M('SUBTRACT', mid, .5), .20))
    if kind == 'brush':  # drawn sheet: long hairlines, a few deeper scores, and where hands have been
        hair = noise(420, 3, (1, 1, .016)); hair2 = noise(130, 2, (1, 1, .030), 3); g = M('ADD', M('MULTIPLY', hair, .6), M('MULTIPLY', hair2, .4)); c = mix(step(g, .36, .64), tuple(a * .80 for a in v), tuple(min(1, a * 1.16) for a in v)); c = mix(M('MULTIPLY', step(big, .35, .7), .22), c, tuple(a * .70 for a in v)); ro = M('ADD', ro, M('MULTIPLY', M('SUBTRACT', g, .5), .55)); h = M('MULTIPLY', g, .55)
        sc = step(noise(60, 2, (.9, .5, .05), 9), .665, .690); sc2 = step(noise(75, 2, (.08, .08, 1.1), 5), .685, .705); s = M('MULTIPLY', M('MAXIMUM', sc, sc2), .55); c = mix(s, c, tuple(min(1, a * 1.45) for a in v)); h = M('SUBTRACT', h, M('MULTIPLY', s, .8))
    elif kind == 'cast': g = noise(340, 3); c = mix(M('MULTIPLY', step(g, .35, .7), .30), c, tuple(a * .72 for a in v)); c = mix(M('MULTIPLY', step(mid, .52, .74), .30), c, tuple(a * .66 for a in v)); h = M('ADD', M('MULTIPLY', g, 1.5), M('MULTIPLY', noise(90, 3), 1.1)); ro = M('ADD', ro, M('MULTIPLY', M('SUBTRACT', g, .5), .25))
    elif kind == 'turn': g = noise(900, 1); c = mix(M('MULTIPLY', step(g, .3, .7), .16), c, tuple(a * .7 for a in v)); h = M('MULTIPLY', g, .10); s = step(noise(70, 2, (.7, .7, .06), 9), .67, .69); c = mix(M('MULTIPLY', s, .4), c, tuple(min(1, a * 1.4) for a in v))
    elif kind == 'weld': g = noise(210, 2); h = M('MULTIPLY', g, 5.); c = mix(step(g, .35, .65), tuple(a * .55 for a in v), tuple(a * 1.35 for a in v))
    elif kind == 'wind': z = N('SeparateXYZ'); L.new(P, z.inputs[0]); w = M('ABSOLUTE', M('SINE', M('MULTIPLY', z.outputs[2], 1150))); c = mix(M('MULTIPLY', M('SUBTRACT', 1., w), .75), c, tuple(a * .22 for a in v)); h = M('MULTIPLY', w, 2.5)
    elif kind == 'braid': z = N('SeparateXYZ'); L.new(P, z.inputs[0]); a_ = M('ADD', M('MULTIPLY', z.outputs[0], 900), M('MULTIPLY', z.outputs[1], 900)); w = M('MULTIPLY', M('SINE', M('ADD', a_, M('MULTIPLY', z.outputs[2], 900))), M('SINE', M('SUBTRACT', a_, M('MULTIPLY', z.outputs[2], 900)))); w = step(w, -.35, .35); c = mix(w, tuple(a * .28 for a in v), tuple(min(1, a * 1.25) for a in v)); h = M('MULTIPLY', w, 2.2)
    elif kind == 'cable': h = M('MULTIPLY', noise(300, 2), .5); c = mix(M('MULTIPLY', step(mid, .5, .75), .4), c, tuple(a * 1.5 for a in v))
    elif kind == 'paper': h = M('MULTIPLY', noise(260, 3), .6); c = mix(M('MULTIPLY', step(noise(420, 2), .4, .62), .25), c, tuple(a * .72 for a in v)); c = mix(M('MULTIPLY', step(noise(45, 4, o=2), .52, .72), .5), c, tuple(a * q for a, q in zip(v, (.72, .60, .44))))
    else: h = M('MULTIPLY', fine, .4); c = mix(M('MULTIPLY', edge, .5), c, tuple(min(1, a * 3 + .06) for a in v))
    if isM and kind in ('brush', 'cast', 'turn', 'braid'):  # colours that heat leaves round a weld, from straw to blue
        heat = None
        for q, r in kit.heats: d = M('SUBTRACT', 1., M('DIVIDE', vec('LENGTH', vec('SUBTRACT', P, tuple(q)), (0, 0, 0), 1), r), clamp=True); heat = d if heat is None else M('MAXIMUM', heat, d)
        if heat is not None:
            heat = M('ADD', heat, M('MULTIPLY', M('SUBTRACT', noise(38, 4), .5), M('MULTIPLY', step(heat, .0, .15), .30)), clamp=True); R_ = N('ValToRGB'); R_.color_ramp.interpolation = 'EASE'; E_ = R_.color_ramp.elements; st = [(0, v), (.16, (.62, .53, .33)), (.32, (.55, .34, .14)), (.46, (.36, .15, .17)), (.60, (.20, .13, .36)), (.74, (.13, .24, .46)), (.90, (.33, .42, .47)), (1, (.16, .16, .17))]
            while len(E_) < len(st): E_.new(.5)
            for e, (p_, k_) in zip(E_, st): e.position = p_; e.color = (*k_, 1)
            L.new(heat, R_.inputs[0]); c = mix(M('MULTIPLY', step(heat, .03, .16), .80 if kind != 'cast' else .45), c, R_.outputs[0]); ro = M('SUBTRACT', ro, M('MULTIPLY', heat, .05))
    for img, q, sw, sh, ax, ink, side in kit.decals:
        t = N('TexImage', extension='CLIP', interpolation='Cubic'); t.image = img; s = N('SeparateXYZ'); L.new(vec('SUBTRACT', P, tuple(q)), s.inputs[0]); hh, d = {'y': (0, 1), 'x': (1, 0), 'z': (0, 1)}[ax]; flip = {'y': -side, 'x': side, 'z': 1}[ax]; vv = s.outputs[1] if ax == 'z' else s.outputs[2]; cb = N('CombineXYZ'); put(cb.inputs[0], M('MULTIPLY_ADD', s.outputs[hh], flip / sw, .5)); put(cb.inputs[1], M('MULTIPLY_ADD', vv, 1 / sh, .5)); L.new(cb.outputs[0], t.inputs[0]); nn = N('SeparateXYZ'); L.new(geo.outputs['Normal'], nn.inputs[0]); dep = s.outputs[2] if ax == 'z' else s.outputs[d]
        k = M('MULTIPLY', t.outputs['Color'], M('MULTIPLY', M('GREATER_THAN', M('MULTIPLY', nn.outputs[2 if ax == 'z' else d], side), .25), M('LESS_THAN', M('ABSOLUTE', dep), .05))); c = mix(M('MULTIPLY', k, .92), c, ink); h = M('SUBTRACT', h, M('MULTIPLY', k, 1.2 if isM else .1)); ro = M('ADD', ro, M('MULTIPLY', k, .2))
    cut = 0.
    if kind in ('brush', 'cast', 'plain'):
        for p, n, q, r, gw in kit.grooves: d = M('ABSOLUTE', vec('DOT_PRODUCT', vec('SUBTRACT', P, tuple(p)), tuple(n), 1)); g = M('MULTIPLY', M('SUBTRACT', 1., step(d, gw * .6, gw * 1.5)), M('LESS_THAN', vec('LENGTH', vec('SUBTRACT', P, tuple(q)), (0, 0, 0), 1), r)); cut = M('MAXIMUM', cut, g)
        if kit.grooves: h = M('SUBTRACT', h, M('MULTIPLY', cut, 3.)); c = mix(M('MULTIPLY', cut, .85), c, tuple(a * .10 for a in v))
    if isM: c = mix(M('MULTIPLY', edge, .55), c, tuple(min(1, a * 1.40 + .03) for a in v)); ro = M('SUBTRACT', ro, M('MULTIPLY', edge, .08))
    smudge = M('MULTIPLY', step(M('ADD', M('MULTIPLY', noise(13, 5, o=6), .8), M('MULTIPLY', big, .3)), .58, .80), .55 * kit.used)  # oil and fingers
    if isM: c = mix(smudge, c, tuple(a * .55 for a in v)); ro = M('ADD', ro, M('MULTIPLY', smudge, .26))
    grime = M('MULTIPLY', step(M('ADD', occ, M('MULTIPLY', M('SUBTRACT', mid, .5), .5)), .22, .95), .80 * kit.used, clamp=True); c = mix(grime, c, (.022, .019, .016)); ro = M('ADD', ro, M('MULTIPLY', grime, .25)); ro = M('MAXIMUM', M('MINIMUM', ro, .95), .10); me = M('MULTIPLY', float(metal), M('SUBTRACT', 1., M('MULTIPLY', grime, .75)), clamp=True)
    orm = N('CombineColor'); L.new(M('POWER', ao.outputs['AO'], .8), orm.inputs[0]); L.new(ro, orm.inputs[1]); L.new(me, orm.inputs[2]); out = N('OutputMaterial'); E = {}
    for k, q in (('col', c), ('orm', orm.outputs[0])): e = N('Emission'); put(e.inputs[0], q); E[k] = e.outputs[0]
    b = N('Bump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = .0006; put(b.inputs['Height'], h); L.new(bv.outputs[0], b.inputs['Normal']); df = N('BsdfDiffuse'); L.new(b.outputs[0], df.inputs['Normal']); E['nrm'] = df.outputs[0]; return dict(m=m, T=T, out=out.inputs[0], **E)
EM.paint = paint
ROOT, log, active, join, tris = EM.ROOT, EM.log, EM.active, EM.join, EM.tris
def build(kit, size, near, far, scale=1, dust=.35, extras={}, q=(76, 74, 80)):
    """enemy_mech.build, but lamps and small parts keep every triangle they were made with: only the large plates are thinned"""
    kit.scale, kit.dust = scale, dust; size = S0 = size // 2 if FAST else size; sh = {}; sc = bpy.context.scene
    for p in kit.parts:
        o = p['o']; o.data.transform(Matrix.Translation(kit.shift.get(p['bone'], V(0, 0, 0)))); g = o.vertex_groups.new(name=p['bone']); g.add(range(len(o.data.vertices)), 1., 'REPLACE'); a = o.data.attributes.new('far', 'FLOAT', 'POINT'); a.data.foreach_set('value', [0. if p['small'] else 1.] * len(o.data.vertices))
        if p['mat'] not in sh: sh[p['mat']] = paint(p['mat'], kit) if p['mat'] not in ('glow', 'heat') else dict(m=D.materials.new(p['mat']))
        o.data.materials.append(sh[p['mat']]['m'])
    solid = [p for p in kit.parts if p['mat'] not in ('glow', 'heat')]; lit = [p for p in kit.parts if p['mat'] in ('glow', 'heat')]
    for p in kit.parts: p['o'].data.uv_layers.new(name='UVMap'); p['o']['keep'] = 2 if p['mat'] in ('glow', 'heat') else 3 if p['o'] in kit.hold else 1 if p['small'] or max(p['o'].dimensions) < .034 else 0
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
        o = p['o'].copy(); o.data = p['o'].data.copy(); sc.collection.objects.link(o); o.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); o.data.flip_normals(); g = o.vertex_groups[0]; o['keep'] = p['o']['keep']; g.name = p['bone'][:-1] + 'L' if p['bone'].endswith('R') else p['bone']; twins.append(o)
    for p in kit.parts: p['o'].hide_render = True
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; b = sc.render.bake; b.margin = 5; b.margin_type = 'EXTEND'; files = {}
    for ps, smp, ql in (('nrm', 2, q[2]), ('col', 3, q[0]), ('orm', 4, q[1])):
        size = S0 // 2 if ps == 'orm' else S0; im = D.images.new(ps, size, size, is_data=ps != 'col'); im.colorspace_settings.name = 'sRGB' if ps == 'col' else 'Non-Color'; im.generated_color = dict(nrm=(.5, .5, 1, 1), col=(.05, .05, .05, 1), orm=(1, .5, 0, 1))[ps]
        for k, s in sh.items():
            if 'T' in s: T = s['T']; T.links.new(s[ps], s['out']); n = T.nodes.get('BAKE') or T.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = im; T.nodes.active = n; n.select = True
        sc.cycles.samples = 1 if FAST else smp;  active(baker); bpy.ops.object.bake(type='NORMAL' if ps == 'nrm' else 'EMIT', use_clear=False, margin=5); px = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(px); a = (np.clip(px.reshape(size, size, 4)[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8); i = Image.fromarray(a)
        files[ps] = f'{ROOT}/assets/models/enemy_{kit.name}_{ps}.webp' if not FAST else f'{WORK}/{kit.name}_{ps}.webp'; i.save(files[ps], quality=ql, method=6); log('baked', ps, os.path.getsize(files[ps]) // 1024, 'KB')
    D.objects.remove(baker); every = [p['o'] for p in kit.parts] + twins; pile = {k: [o for o in every if o['keep'] == k] for k in (0, 1, 2, 3)}
    def whole(objs, name):
        o = join(objs, name); o.hide_render = False; m = o.modifiers.new('t', 'TRIANGULATE'); m.keep_custom_normals = True; active(o); bpy.ops.object.modifier_apply(modifier='t'); return o
    def thin(o, n): m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, max(n, 1) / max(tris(o), 1)); active(o); bpy.ops.object.modifier_apply(modifier='d')
    def copy(o, name): c = o.copy(); c.data = o.data.copy(); c.name = name; sc.collection.objects.link(c); return c
    def shed(o): bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.float['far']; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[lay] < .5], context='VERTS'); bm.to_mesh(o.data); bm.free()
    big, fine, lamp = (whole(pile[k], n) for k, n in ((0, 'big'), (1, 'fine'), (2, 'lamp'))); held = whole(pile[3], 'held') if pile[3] else None; nh = tris(held) if held else 0; f1, l0 = copy(fine, 'fine1'), copy(lamp, 'lamp1'); n0 = tris(big); log('raw', n0, tris(fine), tris(lamp)); thin(fine, min(tris(fine), near * kit.fine)); thin(big, near - tris(fine) - tris(lamp) - nh); b1 = copy(big, 'big1'); b1 = join([b1, copy(held, 'h1')], 'big1') if held else b1; body = join([big, fine, lamp] + ([held] if held else []), 'skin'); log('near', n0, '->', tris(body)); shed(b1); shed(f1); shed(l0); thin(l0, min(tris(l0), 260)); w = tris(b1) / max(1, tris(b1) + tris(f1)); left = far - tris(l0); thin(f1, left * (1 - w) * .8); thin(b1, left - tris(f1)); l1 = join([b1, f1, l0], 'skin_lod1'); log('far', tris(l1))
    has = any(m.name.startswith('heat') for m in body.data.materials); mats = [D.materials.new('body' if n == 0 else 'glow' if n == 1 else 'heat') for n in range(3 if has else 2)]
    for o in (body, l1):
        me = o.data; nm = [m.name for m in me.materials]; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); chan = np.array([1 if n.startswith('glow') else 2 if n.startswith('heat') else 0 for n in nm])[mi]; me.materials.clear(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', chan.astype(np.int32)); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38 if o is body else 40))
    bs = mats[0]; bs.use_nodes = True
    if len({p.material_index for p in l1.data.polygons}) != len(mats): raise SystemExit('a light channel is missing from the far model')
    ar = D.armatures.new('rig'); ao = D.objects.new('rig', ar); sc.collection.objects.link(ao); active(ao); bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, h) in kit.bones.items(): e = ar.edit_bones.new(n); e.head = h + kit.shift.get(n, V(0, 0, 0)); e.tail = e.head + V(0, 0, .1)
    bpy.ops.object.mode_set(mode='OBJECT'); y = lambda v: [round(v[0], 5), round(v[2], 5), round(-v[1], 5)]
    ao['mech'] = json.dumps(dict(bones=list(kit.bones), parent={n: p for n, (p, h) in kit.bones.items() if p}, at={n: y(h) for n, (p, h) in kit.bones.items()}, **extras))
    for o in (body, l1): o.data.attributes.remove(o.data.attributes['far']); o.parent = ao; m = o.modifiers.new('a', 'ARMATURE'); m.object = ao
    out = f'{ROOT}/assets/models/enemy_{kit.name}.glb' if not FAST else f'{WORK}/{kit.name}.glb'; active([ao, body, l1]); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_yup=True, export_tangents=False, export_skins=True, export_animations=False, export_materials='EXPORT', export_image_format='NONE', export_extras=True, export_influence_nb=4, export_attributes=False)
    bpy.ops.wm.save_as_mainfile(filepath=f'{WORK}/{kit.name}.blend'); log('glb', os.path.getsize(out) // 1024, 'KB'); return out
class Bare(Kit):
    def __init__(s, *a, **k): super().__init__(*a, **k); s.heats = []; s.used = 1.; s.fine = .31; s.hold = []  # hold: parts that are never thinned near
    def seam(s, pts, r, bone=None, step=2):  # the colour that runs along a weld
        for i, p in enumerate(pts[::step]): w = .55 + .45 * math.sin(i * 2.3 + pts[0][2] * 90); (w > .28) and s.heat(p, r * w, bone)
    lean = 1.  # how much of the asked-for roundness is built: better to turn a part with fewer sides than to thin it afterwards
    def _n(s, n, lo): return max(min(n, lo), round(n * s.lean))
    def loft(s, secs, bone, mat, nu=20, nv=8, up=(0, 1, 0), caps=True, **k): return super().loft(secs, bone, mat, nu=s._n(nu, 6), nv=s._n(nv, 5), up=up, caps=caps, **k)
    def lathe(s, prof, c, axis, bone, mat, n=20, a0=0, a1=360, **k): return super().lathe(prof, c, axis, bone, mat, n=n if mat in ('glow', 'heat') or k.pop('full', 0) else s._n(n, 8), a0=a0, a1=a1, **k)
    def ring(s, c, axis, R, r, bone, mat, n=24, m=8, a0=0, a1=360, flat=1, **k): return super().ring(c, axis, R, r, bone, mat, n=s._n(n, 12), m=min(m, 5), a0=a0, a1=a1, flat=flat, **k)
    def heat(s, c, r, bone=None): s.heats.append((V(c) + s.shift.get(bone, V(0, 0, 0)), r))
    # a pressed plate: cover() with fewer rows, and the same soft edge
    def plate(s, secs, arcs, bone, mat, th=.005, roll=.004, nu=12, nv=8, up=(0, 1, 0), **k):
        secs = [tuple(q) + ((2.2,) if len(q) < 6 else ()) for q in secs]; e_ = lambda n: np.unique(np.concatenate([np.linspace(0, 1, max(4, round(n * .62))), [.022, .978]])); vs, us = e_(nv), e_(nu); m0 = len(secs); A0 = np.asarray(arcs, float); K_ = 40 * (m0 - 1) + 1; pick = lambda P: np.array([np.interp(vs, np.linspace(0, 1, K_), c) for c in cat(P, K_).T]).T
        R = pick(secs); A = pick(A0) if A0.ndim > 1 else np.repeat(A0[None], len(vs), 0); C = R[:, :3]; dr = np.gradient(C, vs, axis=0); Ln = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); O, I = [], []
        for i, r in enumerate(R):
            F = frame(dr[i], up); lo, hi = A[i]; W = math.radians(max(hi - lo, 0)) * (r[3] + r[4]) / 2
            for u in us:
                a = math.radians(lo + (hi - lo) * u); c, q = math.sin(a), math.cos(a); p = 2 / r[5]; d = 0
                for t in (min(u, 1 - u) * W, min(vs[i], 1 - vs[i]) * Ln): t = min(max(t / roll, 0), 1); d = max(d, 1 - math.sqrt(max(0, 1 - (1 - t) ** 2)))
                for G, e in ((O, d * th * .9), (I, th)): X = math.copysign(abs(c) ** p, c) * (r[3] - e); Y = math.copysign(abs(q) ** p, q) * (r[4] - e); G.append(V(C[i]) + F.col[0] * X + F.col[1] * Y)
        n, m = len(vs), len(us); N = n * m; v = O + I; f = []
        for a in range(n - 1):
            for b in range(m - 1): p = a * m + b; f += [(p, p + 1, p + m + 1, p + m)]
            p = a * m; q = p + m - 1; f += [(p, p + m, N + p + m, N + p), (q, N + q, N + q + m, q + m)]
        for b in range(m - 1): p = b; q = (n - 1) * m + b; f += [(p, N + p, N + p + 1, p + 1), (q, q + 1, N + q + 1, N + q)]
        si, sj = sorted({*range(0, n, 3), n - 1}), sorted({*range(0, m, 3), m - 1}); f += [(N + a * m + b, N + a1 * m + b, N + a1 * m + b1, N + a * m + b1) for a, a1 in zip(si, si[1:]) for b, b1 in zip(sj, sj[1:])]; use = sorted({i for q in f for i in q}); at = {i: k_ for k_, i in enumerate(use)}
        return s.add([v[i] for i in use], [tuple(at[i] for i in q) for q in f], bone, mat, sharp=k.pop('sharp', 50), **k)
    def screw(s, c, axis, bone, r=.0048, mat='turned', **k): k.setdefault('small', True); s.lathe([(r * 1.12, -.002), (r * .98, .0012), (r * .62, .0026), (0, .0022)], c, axis, bone, mat, n=7, **k)
    def joint2(s, c, axis, r, w, bone, mat='cast', cap='turned', n=18, **k):  # a hinge one could take apart: cast drum, turned cheeks, a nut
        c = V(c); a = V(axis).normalized(); s.lathe([(r * .55, -w), (r * .84, -w), (r, -w * .78), (r, -w * .12), (r * .91, -w * .07), (r * .91, w * .07), (r, w * .12), (r, w * .78), (r * .84, w), (r * .55, w)], c, a, bone, mat, n=n, **k)
        for q in (-1, 1): s.lathe([(r * .64, 0), (r * .58, .0050), (r * .32, .0055), (r * .29, .0095), (0, .0095)], c + a * q * (w - .001), a * q, bone, cap, n=max(10, n // 2 + 2), **k)
    def ram(s, a, b, r, bone, t=.56, body='sheet', **k):  # a hydraulic ram: tube, collar, bright rod, eyes at both ends
        a, b = V(a), V(b); m = a.lerp(b, t); d = (b - a).normalized(); s.lathe([(r * .7, 0), (r, r * .5), (r, (m - a).length - r * .9), (r * 1.18, (m - a).length - r * .8), (r * 1.18, (m - a).length), (r * .6, (m - a).length + r * .25)], a, d, bone, body, n=10, **k); s.cyl(m, b, r * .50, bone, 'turned', n=8, **k)
        for q in (a, b): s.ball(q, r * 1.0, bone, 'iron', n=6, **k)
def strands(K, pts, off, r, bone, mats, n=7, nv=10, **k):  # several cables that keep together
    for (dx, dy, dz), m in zip(off, mats): K.tube([(x + dx * w, y + dy * w, z + dz * w) for x, y, z, w in pts], r, bone, m, n=n, nv=nv, **k)
