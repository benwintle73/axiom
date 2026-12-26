"""What the realistic houses are made of. RECIPE is the one description, for Blender here and for the Unreal material (it is written beside every .glb as .json).
scan: a Poly Haven texture set (diff, nor, arm). size: metres it covers, uv / size reads it. tint: colour in place of the scan's own (the scan then only gives light and dark), or None.
kind 'paint': paint over wood. PEEL = smoothstep(.0, .06, (scan.r - scan.b, linear) - .36 + .66 * g * patch), patch = smoothstep(.34, .64, noise of 35 cm); where it is 1 bare wood shows: rough_wood (turned, 1 m, x 1.25), and by .55 the wood of the scan itself where the scan has wood.
All out of doors, in this order: moss (a), dirt (r) broken up by a noise drawn out downwards, flood silt by height, wet (b): darker and smoother.
silt by height: SILT = smoothstep(TIDE + .03 + .05 n1, TIDE - .05 + .05 n1, y) * (.34 + .56 n2 + .7 up), rings darker at TIDE, TIDE - .13 and TIDE - .31, each 1 to 2 cm"""
import os, json
DL = os.environ.get('HOMES_DL', '/tmp/homes/work/dl/'); TIDE = 1.05
P = 'wood_peeling_paint_weathered'
RECIPE = {
 'siding': dict(kind='paint', scan=P, size=.762, tint='#e6dcc6', rough=.62), 'trim': dict(kind='paint', scan=P, size=.762, tint='#e9e6dc', rough=.55), 'deck': dict(kind='paint', scan=P, size=.762, tint='#6f7472', rough=.6), 'door': dict(kind='paint', scan=P, size=.762, tint='#5b2a24', rough=.42), 'ceilpaint': dict(kind='paint', scan=P, size=.762, tint='#b9c8c8', rough=.6),
 'wood': dict(kind='scan', scan='rough_wood', size=1.0, turn=True, tint=None, rough=1), 'shingle': dict(kind='shingle', scan='asphalt_floor', size=.62, tint='#575249', rough=1), 'felt': dict(kind='scan', scan='concrete_wall_007', size=1.4, tint='#262422', rough=1), 'moss': dict(kind='scan', scan='concrete_moss', size=.35, tint=None, dark=.50, rough=1), 'mud': dict(kind='scan', scan='brown_mud_dry', size=1.3, tint=None, dark=.5, rough=1),
 'brick': dict(kind='scan', scan='red_brick_03', size=1.0, tint=None, dark=.72, rough=1), 'mortar': dict(kind='scan', scan='concrete_wall_007', size=1.5, tint='#8d8880', rough=1), 'concrete': dict(kind='scan', scan='concrete_wall_007', size=2.2, tint=None, dark=.85, rough=1), 'terracotta': dict(kind='scan', scan='concrete_wall_007', size=.8, tint='#7a4a36', rough=1),
 'metal': dict(kind='metal', scan='rusty_metal_04', size=1.2, tint='#dedbd2', rough=.42), 'enamel': dict(kind='metal', scan='rusty_metal_04', size=1.2, tint='#8f9694', rough=.45), 'enamelred': dict(kind='metal', scan='rusty_metal_04', size=1.2, tint='#7c1c16', rough=.45), 'enamelblack': dict(kind='metal', scan='rusty_metal_04', size=1.2, tint='#17181a', rough=.38), 'iron': dict(kind='metal', scan='rusty_metal_04', size=1.2, tint='#151515', rough=.5),
 'steel': dict(kind='metal', scan='rusty_metal_04', size=1.2, tint='#8b8f90', rough=.48, metal=1), 'flash': dict(kind='metal', scan='rusty_metal_04', size=1.2, tint='#6d7072', rough=.5, metal=1), 'nail': dict(kind='metal', scan='rusty_metal_04', size=.3, tint='#8b8a84', rough=.6, metal=.6), 'alu': dict(kind='metal', scan='rusty_metal_04', size=1.2, tint='#a9acad', rough=.38, metal=1, norust=True), 'brass': dict(kind='metal', scan='rusty_metal_04', size=1.2, tint='#4a3c2c', rough=.36, metal=1, norust=True),
 'plastic': dict(kind='flat', tint='#d6d2c6', rough=.45), 'dark': dict(kind='flat', tint='#0b0b0c', rough=.8), 'paper': dict(kind='flat', tint='#c9bfa8', rough=.9), 'leaf': dict(kind='flat', tint='#5e4630', rough=.8, vary=True), 'glassedge': dict(kind='flat', tint='#7fa396', rough=.12), 'lampglass': dict(kind='flat', tint='#dcdcd4', rough=.2),
 'glass': dict(kind='glass'), 'screen': dict(kind='screen', pitch=.00145, wire=.00028), 'solar': dict(kind='solar'),
 'cloth': dict(kind='cloth', scan='rough_linen', size=.27, tint='#9b8f7c', rough=1), 'sheer': dict(kind='cloth', scan='rough_linen', size=.27, tint='#d9d4c6', rough=1, sheer=.45), 'coir': dict(kind='scan', scan='curly_teddy_natural', size=.12, tint='#4a3826', rough=1),
 'wall': dict(kind='scan', scan='painted_plaster_wall', size=2., tint='#b9b09c', rough=1), 'floor': dict(kind='scan', scan='laminate_floor_02', size=1.7, tint=None, rough=1), 'carpet': dict(kind='scan', scan='curly_teddy_natural', size=.35, tint='#8b7f6c', rough=1)}
BARE = ('wood', 'brick', 'concrete')
def recipe(o): r = {k: dict(v) for k, v in RECIPE.items()}; r['siding']['tint'] = o['tint']; r['door']['tint'] = o['door']; return r
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def make(name, r):  # one Blender material
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; N.clear(); out = N.new('ShaderNodeOutputMaterial')
    def nd(t, **k): n = N.new('ShaderNode' + t); [setattr(n, a, b) for a, b in k.items()]; return n
    def put(s, v): L.new(v, s) if hasattr(v, 'links') else setattr(s, 'default_value', v)
    def M(op, a, b=None, c=None, clamp=False): n = nd('Math', operation=op, use_clamp=clamp); [put(n.inputs[i], v) for i, v in enumerate((a, b, c)) if v is not None]; return n.outputs[0]
    mul, add, sub = lambda a, b: M('MULTIPLY', a, b), lambda a, b: M('ADD', a, b), lambda a, b: M('SUBTRACT', a, b); sat = lambda a: M('ADD', a, 0., clamp=True)
    def step(a, b, x): n = nd('MapRange', interpolation_type='SMOOTHSTEP'); put(n.inputs[0], x); put(n.inputs[1], a); put(n.inputs[2], b); return n.outputs[0]
    def mix(f, a, b, blend='MIX'): n = nd('Mix', data_type='RGBA', blend_type=blend); put(n.inputs[0], f); put(n.inputs[6], (*a, 1) if isinstance(a, tuple) else a); put(n.inputs[7], (*b, 1) if isinstance(b, tuple) else b); return n.outputs[2]
    def mixf(f, a, b): n = nd('Mix', data_type='FLOAT'); put(n.inputs[0], f); put(n.inputs[2], a); put(n.inputs[3], b); return n.outputs[0]
    def shade(c, k): n = nd('Mix', data_type='RGBA', blend_type='MULTIPLY'); n.inputs[0].default_value = 1; put(n.inputs[6], (*c, 1) if isinstance(c, tuple) else c); g = nd('CombineColor'); [put(g.inputs[i], k) for i in range(3)]; L.new(g.outputs[0], n.inputs[7]); return n.outputs[2]
    uv = nd('UVMap', uv_map='UV0').outputs[0]; u1 = nd('SeparateXYZ'); L.new(nd('UVMap', uv_map='UV1').outputs[0], u1.inputs[0]); var, hh = u1.outputs[0], u1.outputs[1]; vc = nd('VertexColor', layer_name='Col'); sc = nd('SeparateColor'); L.new(vc.outputs[0], sc.inputs[0]); dirt, dmg, wet, moss = *sc.outputs[:3], vc.outputs[1]; pos = nd('TexCoord').outputs['Object']; sp = nd('SeparateXYZ'); L.new(pos, sp.inputs[0]); H = sp.outputs[2]
    def noi(scale, stretch=None, det=4, r=.6):
        p = pos
        if stretch: mp = nd('Mapping'); L.new(pos, mp.inputs[0]); mp.inputs[3].default_value = stretch; p = mp.outputs[0]
        n = nd('TexNoise'); L.new(p, n.inputs[0]); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = r; return n.outputs[0]
    def scan(n, size, turn=False, jig=True):
        mp = nd('Mapping'); L.new(uv, mp.inputs[0]); mp.inputs[3].default_value = (1 / size,) * 3; mp.inputs[2].default_value = (0, 0, 1.5708 if turn else 0); o = []
        for s in ('diff', 'arm', 'nor'): p = f'{DL}tex/{n}_{s}.jpg'; i = nd('TexImage'); i.image = bpy.data.images.load(p, check_existing=True); i.image.colorspace_settings.name = 'sRGB' if s == 'diff' else 'Non-Color'; L.new(mp.outputs[0], i.inputs[0]); o.append(i.outputs[0])
        return o
    def bw(c): n = nd('RGBToBW'); L.new(c, n.inputs[0]); return n.outputs[0]
    def split(c): n = nd('SeparateColor'); L.new(c, n.inputs[0]); return n.outputs[:3]
    def bump(c, k): n = nd('NormalMap', uv_map='UV0'); L.new(c, n.inputs[1]); put(n.inputs[0], k); return n.outputs[0]
    kind = r['kind']; tint = lin(r['tint']) if r.get('tint') else None; nor = None; metal = float(r.get('metal', 0)); alpha = None
    if name.startswith('ph_'):
        n = name[3:]; d = f'{DL}model/{n}/textures/'; f = {k: next((d + x for x in sorted(os.listdir(d)) if k in x), None) for k in ('diff', 'arm', 'nor_gl')}; o = []
        for k in ('diff', 'arm', 'nor_gl'): i = nd('TexImage'); f[k] and setattr(i, 'image', bpy.data.images.load(f[k])); f[k] and setattr(i.image.colorspace_settings, 'name', 'sRGB' if k == 'diff' else 'Non-Color'); L.new(uv, i.inputs[0]); o.append(i.outputs[0])
        col, rough, nor = o[0], split(o[1])[1] if f['arm'] else .6, bump(o[2], 1.) if f['nor_gl'] else None
    elif kind in ('paint', 'scan', 'shingle', 'metal', 'cloth'):
        d, a, n = scan(r['scan'], r['size'], r.get('turn')); ao, ro, me = split(a); lum = bw(d)
        if kind == 'paint':
            R, G, B = split(d); patch = noi(2.9, det=5, r=.65); k = add(sub(sub(R, B), .36), mul(mul(dmg, .66), step(.34, .64, patch))); peel = step(0., .06, k); w2 = scan('rough_wood', 1., True); own = step(.02, .14, sub(R, B)); wood = shade(mix(mul(own, .55), shade(w2[0], 1.25), d), add(.78, mul(var, .5))); fade = add(add(.80, mul(var, .16)), mul(noi(1.1, det=6), .16)); paint = shade(tint, mul(fade, add(.93, mul(lum, 1.1)))); edge = mul(step(-.10, 0., k), sub(1., peel)); paint = shade(paint, sub(1., mul(edge, .22))); col = mix(peel, paint, wood); rough = mixf(peel, add(r['rough'], mul(noi(3), .16)), .86); nor = bump(n, mixf(peel, .30, 1.1))
        elif kind == 'shingle':
            g = M('POWER', lum, 1.0); mean = .22; bare = step(.60, .85, add(mul(dmg, .7), mul(noi(6, det=6), .5))); base = mix(var, shade(tint, .62), shade(mix(.5, tint, (.16, .13, .10)), 1.55)); col = shade(base, add(.40, mul(g, 2.7))); col = mix(mul(bare, .75), col, shade((.035, .034, .033), add(.6, mul(g, 1.8)))); col = shade(col, mixf(hh, .92, 1.)); rough = .93; nor = bump(n, 1.3)
        elif kind == 'metal':
            Rm, Gm, Bm = split(d); rm = step(.02, .10, add(sub(Rm, Bm), mul(sub(dmg, .62), .9))) if not r.get('norust') else 0.; col = shade(tint, add(.86, mul(noi(5), .26))); col = mix(rm, col, d) if not r.get('norust') else col; rough = add(r['rough'], mul(noi(9, det=6), .22)); rough = mixf(rm, rough, .9) if not r.get('norust') else rough; metal = mul(metal, sub(1., rm)) if metal and not r.get('norust') else metal; nor = bump(n, mixf(rm, .06, .9) if not r.get('norust') else .05)
        else:
            col = shade(d, r.get('dark', 1.)) if tint is None else shade(tint, add(.45, mul(lum, 1.6 if r['scan'] not in ('asphalt_floor', 'curly_teddy_natural', 'rough_linen') else (2.4 if r['scan'] == 'asphalt_floor' else 1.)))); col = shade(col, add(.78, mul(var, .44))); rough = ro; nor = bump(n, 1.)
            if name == 'moss': col = shade(mix(mul(var, .5), col, (.070, .060, .026)), mul(add(.28, mul(hh, .95)), add(.55, mul(noi(170, det=3), .9))))
    elif kind == 'flat': col = shade(tint, add(.8, mul(noi(8), .4)) if not r.get('vary') else add(.45, var)); rough = r['rough']
    elif kind == 'solar':
        x = nd('SeparateXYZ'); L.new(uv, x.inputs[0]); fr = lambda v, k=1.: M('ABSOLUTE', sub(M('FRACT', mul(v, k)), .5)); gx, gy = fr(x.outputs[0]), fr(x.outputs[1]); line = step(.484, .494, M('MAXIMUM', gx, gy)); cut = step(.455, .47, mul(add(gx, gy), .5)); bus = mul(step(.487, .494, fr(add(x.outputs[1], 0.), 4.)), .35); col = mix(M('MAXIMUM', M('MAXIMUM', line, cut), bus), shade((.006, .009, .021), add(.7, mul(noi(3), .6))), (.17, .18, .19)); fm = sat(add(add(.10, mul(step(.35, .75, noi(1.4, det=7, r=.65)), .34)), mul(mul(step(.30, .0, hh), step(.3, .6, noi(9, det=5))), .6))); col = mix(fm, col, (.15, .135, .105)); rough = add(.10, mul(fm, .8))
    elif kind == 'glass': col, rough = (.02, .025, .024), .02
    elif kind == 'screen': col, rough = (.018, .018, .019), .5
    # ---- weather
    geo = nd('NewGeometry'); up = nd('SeparateXYZ'); L.new(geo.outputs['Normal'], up.inputs[0]); up = sat(up.outputs[2]); streak = noi(1., (17, 17, 1.5), 6, .62); fine = noi(34, det=5, r=.7); n1 = noi(1.7, det=5); n2 = noi(6.5, (1, 1, .55), 6, .66)
    if kind not in ('glass', 'screen', 'solar'):
        g = sat(mul(mul(dirt, 1.25), step(.34, .66, add(mul(streak, .8), mul(fine, .2))))); col = mix(mul(g, .74), col, mix(noi(2.4), (.052, .046, .036), (.115, .098, .074)), 'MIX'); mx = nd('TexImage'); mp = nd('Mapping'); L.new(pos, mp.inputs[0]); mp.inputs[3].default_value = (.7, .7, .7); mx.image = bpy.data.images.load(f'{DL}tex/concrete_moss_diff.jpg', check_existing=True); mx.projection = 'BOX'; mx.projection_blend = .3; L.new(mp.outputs[0], mx.inputs[0])
        ms = step(.50, .80, add(mul(moss, .85), mul(sub(noi(11, det=7, r=.7), .5), 1.1))); thin = r.get('kind') in ('paint', 'metal'); green = shade(mx.outputs[0], .55 if not thin else .8)
        if name != 'moss': col = mix(mul(ms, .80 if not thin else .52), col, mix(.25, green, (.045, .042, .02))); rough = mixf(ms, rough, .95)
        # silt left by the flood
        t = add(TIDE, mul(sub(n1, .5), .16)); below = step(add(t, .035), sub(t, .05), H); sm = nd('TexImage'); sm.image = bpy.data.images.load(f'{DL}tex/brown_mud_dry_diff.jpg', check_existing=True); sm.projection = 'BOX'; sm.projection_blend = .3; mp2 = nd('Mapping'); L.new(pos, mp2.inputs[0]); mp2.inputs[3].default_value = (1.1, 1.1, 1.1); L.new(mp2.outputs[0], sm.inputs[0]); mud = mix(.45, shade(sm.outputs[0], .78), (.155, .128, .094)); film = sat(mul(below, add(add(.34, mul(step(.30, .70, n2), .56)), mul(up, .7)))); low = step(.95, .30, H); film = sat(add(film, mul(low, .22)))
        ring = 0.
        for z, w, k, f in ((0., .012, .9, 1.7), (-.13, .008, .5, 1.1), (-.31, .012, .4, .7), (-.47, .007, .3, 1.3)): tz = add(TIDE + z, mul(sub(noi(f, det=5) if z else n1, .5), .16)); ring = add(ring, mul(sub(1., step(w * .3, w * 1.6, M('ABSOLUTE', sub(H, tz)))), mul(k, step(.30, .75, add(mul(streak, .6), mul(n2, .5))))))
        col = mix(mul(film, .92), col, mud); col = mix(sat(mul(ring, .8)), col, (.050, .040, .028)); rough = mixf(film, rough, .93)
        wm = sat(mul(wet, add(.35, mul(noi(3.3, det=5), 1.1)))); col = shade(col, sub(1., mul(wm, .42))); rough = mixf(mul(wm, .75), rough, .22) if name not in ('cloth', 'sheer', 'moss') else rough
    b = nd('BsdfPrincipled'); put(b.inputs['Base Color'], (*col, 1) if isinstance(col, tuple) else col); put(b.inputs['Roughness'], rough); put(b.inputs['Metallic'], metal); b.inputs['Specular IOR Level'].default_value = .5; nor is not None and L.new(nor, b.inputs['Normal']); surf = b.outputs[0]
    if kind == 'glass':
        fr = nd('Fresnel'); fr.inputs[0].default_value = 1.52; gl = nd('BsdfGlossy'); gl.inputs['Roughness'].default_value = .008; tr = nd('BsdfTransparent'); tr.inputs[0].default_value = (.80, .86, .84, 1); a = nd('MixShader'); L.new(M('MINIMUM', mul(fr.outputs[0], 1.8), 1.), a.inputs[0]); L.new(tr.outputs[0], a.inputs[1]); L.new(gl.outputs[0], a.inputs[2]); db = nd('BsdfDiffuse'); db.inputs[0].default_value = (.27, .25, .21, 1); f = sat(add(mul(mul(dirt, step(.25, .75, add(mul(streak, .6), mul(noi(23, det=6), .4)))), .55), mul(step(TIDE + .06, TIDE - .06, add(H, mul(sub(n1, .5), .1))), .6))); q = nd('MixShader'); L.new(f, q.inputs[0]); L.new(a.outputs[0], q.inputs[1]); L.new(db.outputs[0], q.inputs[2]); surf = q.outputs[0]
    if kind == 'screen':  # the wires are finer than a pixel from two metres: what is left is a veil. Close up Unreal can draw them from uv / pitch
        tr = nd('BsdfTransparent'); q = nd('MixShader'); put(q.inputs[0], sat(add(.34, mul(mul(dirt, noi(19, det=6)), .75)))); L.new(tr.outputs[0], q.inputs[1]); L.new(surf, q.inputs[2]); surf = q.outputs[0]
    if kind == 'cloth': tl = nd('BsdfTranslucent'); put(tl.inputs[0], col); q = nd('MixShader'); q.inputs[0].default_value = .35; L.new(surf, q.inputs[1]); L.new(tl.outputs[0], q.inputs[2]); surf = q.outputs[0]
    if r.get('sheer'): tr = nd('BsdfTransparent'); q = nd('MixShader'); q.inputs[0].default_value = 1 - r['sheer']; L.new(tr.outputs[0], q.inputs[1]); L.new(surf, q.inputs[2]); surf = q.outputs[0]
    L.new(surf, out.inputs[0]); return m
