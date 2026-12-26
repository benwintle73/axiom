"""folk_bake.py for the set called folk10: knitting that follows sleeves and body (stitches, ribs, cables), a broken screen, nobody has been out in the wet.
python folk10_bake.py out_dir juno   needs FOLK_WORK/juno.blend from folk10_cast.py; python folk10_bake.py ship out_dir; then folk10_pack.mjs"""
import bpy, os, sys, json, math, time
import numpy as np
from PIL import Image
from folk_cloth import ALL, NB, log
D = bpy.data; WORK = os.environ.get('FOLK_WORK', '/tmp/folk_work'); OUT = sys.argv[1]; IDS = sys.argv[2:]; FAST = bool(os.environ.get('FAST')); S = int(os.environ.get('SIZE', 1024 if FAST else 2048)); os.makedirs(OUT, exist_ok=True); NAME = os.environ.get('FOLK_NAME', 'folk10'); GAIN = dict(pip=1.12, teo=1.12, **(dict(crew1=.78, crew2=.78) if NAME == 'folk' else dict(noor=1.05, rifle=.95)))
def only(o): o = o if isinstance(o, list) else [o]; [q.select_set(False) for q in bpy.context.selected_objects]; [q.select_set(True) for q in o]; bpy.context.view_layer.objects.active = o[0]
ROUGH = dict(coat=.34, rubber=.42, wool=.92, knit=.72, cloth=.86, canvas=.80, denim=.86, tweed=.93, fleece=.93, plaid=.93, print=.84, paper=.85, leather=.52, skin=.50, hand=.55, hair=.70, eye=.10, glass=.07, metal=.34, plastic=.45, wood=.55, reflect=.38, cracked=.10)
def paint(name, mat):
    kind, col, X = mat[0], tuple(mat[1]), (mat[2] if len(mat) > 2 else {}); kind = kind; skinny = kind == 'skin'
    if kind == 'hand' and X['glove']: ROUGH['hand'] = ROUGH[X['kind']]
    m = D.materials.new(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); L = T.links
    def N(t, **k): n = T.nodes.new('ShaderNode' + t); [setattr(n, a, b) for a, b in k.items()]; return n
    def put(sock, v): L.new(v, sock) if hasattr(v, 'links') else setattr(sock, 'default_value', v)
    def M(op, a, b=0., c=None, clamp=False): n = N('Math', operation=op, use_clamp=clamp); put(n.inputs[0], a); put(n.inputs[1], b); c is None or put(n.inputs[2], c); return n.outputs[0]
    def step(x, a, b): n = N('MapRange', interpolation_type='SMOOTHSTEP'); put(n.inputs[0], x); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return n.outputs[0]
    def mix(f, a, b): n = N('Mix', data_type='RGBA'); put(n.inputs[0], f); put(n.inputs[6], (*a, 1) if isinstance(a, tuple) else a); put(n.inputs[7], (*b, 1) if isinstance(b, tuple) else b); return n.outputs[2]
    def mul(a, f): n = N('VectorMath', operation='SCALE'); put(n.inputs[0], a if not isinstance(a, tuple) else a); put(n.inputs[3], f); return n.outputs[0]
    P = N('NewGeometry').outputs['Position']; geo = N('NewGeometry'); sx = N('SeparateXYZ'); L.new(P, sx.inputs[0]); x, y, z = sx.outputs[0], sx.outputs[1], sx.outputs[2]
    def noise(sc, det=3, st=(1, 1, 1), o=0): n = N('TexNoise'); mp = N('Mapping'); L.new(P, mp.inputs[0]); mp.inputs['Scale'].default_value = st; mp.inputs['Location'].default_value = (o, o, o); L.new(mp.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; return n.outputs[0]
    def ell(c, r, fold=True):  # 0 in the middle, 1 on the edge of an ellipsoid; left and right alike
        X_ = M('ABSOLUTE', x) if fold else x; q = [M('DIVIDE', M('SUBTRACT', a, c[i]), r[i]) for i, a in enumerate((X_, y, z))]; return M('SQRT', M('ADD', M('ADD', M('MULTIPLY', q[0], q[0]), M('MULTIPLY', q[1], q[1])), M('MULTIPLY', q[2], q[2])))
    ao = N('Attribute', attribute_name='ao').outputs['Fac']; pt = geo.outputs['Pointiness']; fold = step(pt, .485, .525); crease = step(pt, .50, .455); big, mid, fine = noise(5), noise(22, 4), noise(140, 3); ro = ROUGH[kind]; me = 0.; h = M('MULTIPLY', fine, .3); hs = 1.
    c = mix(step(big, .3, .7), col, tuple(v * .80 for v in col))
    if kind in ('coat', 'rubber'):  # rubberised cloth: runs of dirt, dull creases, bright worn crests
        run = step(noise(16, 5, (3.2, 3.2, .35)), .52, .72); c = mix(M('MULTIPLY', run, .42), c, tuple(v * .42 + .012 for v in col)); c = mix(M('MULTIPLY', crease, .5), c, tuple(v * .45 for v in col)); c = mix(M('MULTIPLY', fold, .22), c, tuple(min(1, v * 1.35 + .02) for v in col)); ro = M('ADD', M('ADD', ro, M('MULTIPLY', run, .22)), M('MULTIPLY', M('SUBTRACT', mid, .5), .25)); h = M('ADD', h, M('MULTIPLY', noise(45, 3), 1.0))
    elif kind in ('wool', 'fleece', 'tweed', 'cloth', 'canvas', 'denim', 'knit', 'paper', 'plaid', 'print'):
        amp = dict(wool=.35, tweed=.9, fleece=.25, denim=.5, knit=.35, paper=.08).get(kind, .25); c = mix(M('MULTIPLY', step(noise(260, 2), .35, .65), amp), c, tuple(v * .55 for v in col))
        if kind == 'tweed': c = mix(M('MULTIPLY', step(noise(190, 2, o=7), .58, .66), .7), c, tuple(min(1, v * 2.2 + .03) for v in col))
        if kind == 'plaid':
            u = M('MULTIPLY', M('ARCTAN2', x, y), .23); B, C, s = tuple(X['b']), tuple(X['c']), X['s']
            def tri(v, o): return M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('ADD', M('DIVIDE', v, s), o)), .5))
            for v in (u, M('ADD', z, M('MULTIPLY', noise(6), .03))):
                c = mix(M('MULTIPLY', step(tri(v, 0), .20, .17), .62), c, B); c = mix(M('MULTIPLY', step(M('ABSOLUTE', M('SUBTRACT', tri(v, 0), .33)), .035, .022), .75), c, C); c = mix(M('MULTIPLY', step(tri(v, 0), .025, .012), .6), c, C)
        if kind == 'print': vo = N('TexVoronoi'); L.new(P, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 1 / X['s']; vo.inputs['Randomness'].default_value = .35; d = vo.outputs['Distance']; c = mix(M('MULTIPLY', step(M('ABSOLUTE', M('SUBTRACT', d, .27)), .07, .04), .8), c, tuple(X['b'])); c = mix(step(d, .10, .07), c, tuple(X['b']))
        if kind == 'knit':  # u: stitches round, v: rows up; both come with the mesh
            at = N('Attribute', attribute_name='kn'); s3 = N('SeparateXYZ'); L.new(at.outputs['Vector'], s3.inputs[0]); th = M('ARCTAN2', s3.outputs[0], s3.outputs[1]); nn = N('Attribute', attribute_name='kr').outputs['Fac']; v_ = M('DIVIDE', s3.outputs[2], X['h']); u = M('MULTIPLY', M('DIVIDE', th, 2 * math.pi), nn); v_ = M('ADD', v_, M('MULTIPLY', M('SUBTRACT', noise(30, 2), .5), .5))
            def stitch(u, v): a = M('ABSOLUTE', M('SUBTRACT', M('FRACT', u), .5)); q = M('FRACT', M('ADD', v, M('MULTIPLY', a, 1.5))); b_ = M('POWER', M('SINE', M('MULTIPLY', q, math.pi)), .6); return M('MULTIPLY', M('MULTIPLY', M('ADD', .35, M('MULTIPLY', b_, .65)), step(a, .50, .36)), M('ADD', .72, M('MULTIPLY', step(a, .0, .10), .28)))
            st = stitch(u, v_)
            if X.get('rib'): a = M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('DIVIDE', u, 4.)), .5)); k = step(a, .30, .19); st = M('ADD', M('MULTIPLY', st, M('ADD', .35, M('MULTIPLY', k, .65))), M('MULTIPLY', k, 1.1)); hh = 2.1
            elif X.get('cable'):
                hh = 1.; body_ = M('GREATER_THAN', nn, 60.)
                for s0, wd, per, sgn in ((0., 6.5, 15., 1.), (15., 4., 11., -1.), (-15., 4., 11., 1.), (56., 6.5, 15., 1.)):
                    du = M('SUBTRACT', u, s0) if s0 < 50 else M('SUBTRACT', M('ABSOLUTE', u), s0); inn = M('MULTIPLY', step(M('ABSOLUTE', du), wd + .25, wd - .25), body_); ch = M('MULTIPLY', step(M('ABSOLUTE', M('SUBTRACT', M('ABSOLUTE', du), wd + .7)), 1.0, .5), body_); ph = M('MULTIPLY', v_, 2 * math.pi / per); sn, cs = M('SINE', ph), M('MULTIPLY', M('COSINE', ph), sgn); H_ = None; ST = None
                    for g in (1., -1.):
                        x_ = M('DIVIDE', M('SUBTRACT', du, M('MULTIPLY', sn, wd * .42 * g)), wd * .62); dome = M('SQRT', M('MAXIMUM', M('SUBTRACT', 1., M('MULTIPLY', x_, x_)), 0.)); s_ = stitch(M('MULTIPLY', x_, 1.5), M('ADD', v_, M('MULTIPLY', M('MULTIPLY', x_, cs), g * .8))); t_ = M('ADD', M('MULTIPLY', dome, 2.3), M('MULTIPLY', cs, .75 * g)); t_ = M('MULTIPLY', t_, M('GREATER_THAN', dome, .02)); s_ = M('MULTIPLY', s_, M('ADD', .35, M('MULTIPLY', dome, .65)))
                        if H_ is None: H_, ST = t_, s_
                        else: w = M('GREATER_THAN', t_, H_); ST = M('ADD', M('MULTIPLY', ST, M('SUBTRACT', 1., w)), M('MULTIPLY', s_, w)); H_ = M('MAXIMUM', H_, t_)
                    st = M('MULTIPLY', st, M('SUBTRACT', 1., M('MULTIPLY', ch, .75))); st = M('ADD', M('MULTIPLY', st, M('SUBTRACT', 1., inn)), M('MULTIPLY', M('ADD', ST, M('MULTIPLY', H_, .9)), inn))
            else: hh = 1.
            lum = M('DIVIDE', st, 1.9 if X.get('rib') else 1.35, clamp=True); c = mix(M('MULTIPLY', step(lum, .62, .02), .72), c, tuple(v * .34 for v in col)); c = mix(M('MULTIPLY', step(lum, .55, 1.), .22), c, tuple(min(1, v * 1.35 + .012) for v in col)); h = M('ADD', M('MULTIPLY', st, 1.5), M('MULTIPLY', noise(420, 2), .5))
        c = mix(M('MULTIPLY', crease, .45), c, tuple(v * .42 for v in col)); c = mix(M('MULTIPLY', fold, .16 if kind != 'denim' else .4), c, tuple(min(1, v * 1.5 + .03) for v in col)); c = mix(M('MULTIPLY', step(noise(9, 5), .60, .78), .08), c, (.10, .085, .065))
        for k in X.get('worn', ()): c = mix(M('MULTIPLY', step(M('ADD', ell(k[:3], (k[3] * .8, k[3] * 1.4, k[3] * 1.7)), M('MULTIPLY', M('SUBTRACT', noise(60, 4), .5), .5)), 1.1, .3), .55), c, (.36, .42, .47))
        if kind == 'denim': c = mix(M('MULTIPLY', step(M('SINE', M('MULTIPLY', M('ADD', M('ADD', z, x), y), 2600.)), .0, .9), .22), c, tuple(min(1, v * 1.9 + .02) for v in col))
    elif kind == 'leather': vo = N('TexVoronoi'); L.new(P, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 260; h = M('MULTIPLY', vo.outputs['Distance'], .8); c = mix(M('MULTIPLY', step(mid, .45, .75), .5), c, tuple(v * .45 for v in col)); c = mix(M('MULTIPLY', fold, .45), c, tuple(min(1, v * 1.8 + .03) for v in col)); c = mix(M('MULTIPLY', step(noise(11, 4, o=3), .60, .70), .55), c, tuple(v * .25 for v in col)); ro = M('ADD', ro, M('MULTIPLY', M('SUBTRACT', mid, .5), .4))
    elif kind == 'wood': g = noise(60, 4, (3, .16, 3)); c = mix(step(g, .4, .62), c, tuple(v * .55 for v in col)); c = mix(M('MULTIPLY', step(noise(14, 4), .56, .7), .5), c, tuple(v * .5 for v in col)); h = g
    elif kind == 'hair':
        if 'strip' in X: av = N('Attribute', attribute_name='kn').outputs['Vector']; nt = N('TexNoise'); mp = N('Mapping'); L.new(av, mp.inputs[0]); mp.inputs['Scale'].default_value = (1, .035, 0); L.new(mp.outputs[0], nt.inputs['Vector']); nt.inputs['Scale'].default_value = 330; nt.inputs['Detail'].default_value = 3; g = nt.outputs[0]; q3 = N('SeparateXYZ'); L.new(av, q3.inputs[0]); tip = q3.outputs[2]; g = M('ADD', g, M('MULTIPLY', M('SUBTRACT', step(tip, .3, .0), .5), .10))
        else: g = noise(150, 3, (1, 1, .10))
        c = mix(step(g, .35, .65), tuple(min(1, v * 1.7 + .006) for v in col), tuple(v * .35 for v in col)); h = M('MULTIPLY', g, 3.5)
    elif kind == 'metal': me = 1.; c = mix(M('MULTIPLY', step(mid, .5, .7), .45), c, tuple(v * .4 for v in col)); c = mix(M('MULTIPLY', fold, .5), c, tuple(min(1, v * 1.7 + .05) for v in col)); ro = M('ADD', ro, M('MULTIPLY', M('SUBTRACT', mid, .5), .45)); h = M('MULTIPLY', fine, .1)
    elif kind == 'plastic': c = mix(M('MULTIPLY', fold, .30), c, tuple(min(1, v * 1.7 + .05) for v in col)); ro = M('ADD', ro, M('MULTIPLY', M('SUBTRACT', mid, .5), .3)); h = M('MULTIPLY', fine, .1)
    elif kind == 'glass': me = .0; h = 0.; ro = M('ADD', ro, M('MULTIPLY', step(mid, .55, .75), .16)); c = mix(M('MULTIPLY', step(z, 0, 1), 0.), c, col)
    elif kind == 'cracked':
        def dot(a): q = M('ADD', M('MULTIPLY', M('SUBTRACT', x, X['at'][0]), a[0]), M('MULTIPLY', M('SUBTRACT', y, X['at'][1]), a[1])); return M('ADD', q, M('MULTIPLY', M('SUBTRACT', z, X['at'][2]), a[2]))
        a_, b_ = dot(X['x']), dot(X['up']); rr = M('SQRT', M('ADD', M('MULTIPLY', a_, a_), M('MULTIPLY', b_, b_))); cv = N('CombineXYZ'); L.new(M('MULTIPLY', M('ARCTAN2', a_, b_), 1.9), cv.inputs[0]); L.new(M('MULTIPLY', M('LOGARITHM', M('ADD', rr, .002), 2.718), .62), cv.inputs[1]); vo = N('TexVoronoi', feature='DISTANCE_TO_EDGE'); L.new(cv.outputs[0], vo.inputs['Vector']); vo.inputs['Scale'].default_value = 1.35; ln = step(vo.outputs['Distance'], .030, .006); c = mix(M('MULTIPLY', ln, .85), col, (.34, .36, .38)); c = mix(step(rr, .0045, .002), c, (.45, .47, .48)); ro = M('ADD', ro, M('MULTIPLY', ln, .5)); h = M('MULTIPLY', ln, -1.2)
    elif kind == 'reflect': me = .35; h = M('MULTIPLY', noise(400, 1), .3)
    elif kind == 'eye':
        J = X['j']; r = X['r']; e = J['eyeR']; e = [abs(e[0]), e[1], e[2]]; dx, dz = M('SUBTRACT', M('ABSOLUTE', x), e[0]), M('SUBTRACT', z, e[2]); d = M('DIVIDE', M('SQRT', M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dz, dz))), r); c = mix(step(d, .42, .95), (.62, .58, .53), (.40, .24, .20)); ir = mix(step(d, .10, .42), tuple(v * 1.9 for v in col), tuple(v * .45 for v in col)); c = mix(step(d, .475, .435), c, ir); c = mix(step(d, .205, .175), c, (.004, .004, .004)); h = 0.
    for A_, B_, t0, t1, col_, rad in X.get('rings', ()):  # a stripe round an arm
        col_ = tuple(col_);
        d_ = [B_[i] - A_[i] for i in range(3)]; L2 = sum(v * v for v in d_); al = None
        for i, a in enumerate((x, y, z)): q = M('MULTIPLY', M('SUBTRACT', a, A_[i]), d_[i] / L2); al = q if al is None else M('ADD', al, q)
        ds = None
        for i, a in enumerate((x, y, z)): e = M('SUBTRACT', M('SUBTRACT', a, A_[i]), M('MULTIPLY', al, d_[i])); e = M('MULTIPLY', e, e); ds = e if ds is None else M('ADD', ds, e)
        mm = (t0 + t1) / 2; hw = (t1 - t0) / 2; k = M('MULTIPLY', step(M('ABSOLUTE', M('SUBTRACT', al, mm)), hw + .004, hw - .004), M('LESS_THAN', ds, rad * rad)); c = mix(k, c, mix(M('MULTIPLY', step(mid, .4, .7), .3), col_, tuple(v * .5 for v in col_)))
    if 'pipe' in X: h0, zz, sl, zh, pw = X['pipe']; e = M('ABSOLUTE', M('SUBTRACT', M('ABSOLUTE', x), M('ADD', h0, M('MULTIPLY', M('MAXIMUM', 0., M('SUBTRACT', zz, z)), sl)))); k = M('MAXIMUM', step(e, pw * .5 + .0015, pw * .5 - .0015), step(M('ABSOLUTE', M('SUBTRACT', z, zh)), pw * .5 + .0015, pw * .5 - .0015)); c = mix(k, c, (.74, .76, .74))
    if 'tape' in X: k = step(M('ABSOLUTE', M('SUBTRACT', z, X['tape'][0])), X['tape'][1] + .001, X['tape'][1] - .001); tc = tuple(X['tape'][2]) if len(X['tape']) > 2 else (.62, .65, .62); k = k if len(X['tape']) < 4 else M('MULTIPLY', k, M('LESS_THAN', M('ABSOLUTE', x), X['tape'][3])); c = mix(k, c, mix(M('MULTIPLY', step(noise(16, 5, (3.2, 3.2, .35)), .52, .72), .6), tc, tuple(v * .4 for v in tc))); ro = M('ADD', ro, M('MULTIPLY', k, .1))
    if skinny or kind == 'hand':
        bare = skinny or not X['glove']; sc = col if bare else tuple(X['tip'] or col); red = (min(1, sc[0] * 1.02), sc[1] * .60, sc[2] * .58); s_ = mix(step(noise(60, 4), .35, .7), sc, tuple(v * .84 for v in sc)); s_ = mix(M('MULTIPLY', step(noise(300, 2), .62, .72), .25), s_, tuple(v * .55 for v in sc))
        if skinny:
            J = X['j']; e, mo, jw = [abs(J['eyeR'][0]), J['eyeR'][1], J['eyeR'][2]], J['mouth'], J['jaw']; fl = X['flush']
            for c0, r0, k in (((.0, mo[1] + .035, mo[2] + .042), (.017, .05, .017), .75), ((e[0] + .010, mo[1], e[2] - .036), (.027, .06, .020), .55), ((.075, e[1] - .10, e[2] - .015), (.018, .05, .035), .6)): s_ = mix(M('MULTIPLY', step(ell(c0, r0), 1.25, .2), min(1, k * fl)), s_, red)
            if X.get('closed'):  # asleep: soft lids, and one line of lashes where they meet
                s_ = mix(M('MULTIPLY', step(ell((e[0], e[1] + .005, e[2] - .003), (.023, .05, .0165)), 1.15, .55), .5), s_, tuple(v * q for v, q in zip(sc, (.86, .66, .60)))); s_ = mix(M('MULTIPLY', step(ell((e[0], e[1] + .012, e[2] - .0062), (.0165, .05, .0016)), 1.4, .7), .75), s_, tuple(v * .22 for v in sc))
            else: s_ = mix(M('MULTIPLY', step(ell((e[0], e[1] + .005, e[2] - .003), (.023, .05, .0165)), 1.15, .55), .42), s_, tuple(v * q for v, q in zip(sc, (.52, .40, .40)))); s_ = mix(M('MULTIPLY', step(ell((e[0], e[1] + .012, e[2]), (.0170, .04, .0080)), 1.12, .86), .85), s_, tuple(v * .10 for v in sc))  # lids and lashes
            s_ = mix(M('MULTIPLY', step(ell((0, mo[1] - .01, mo[2] - .0012), (.0190, .08, .0098)), 1.08, .80), .92), s_, tuple(X['lips'])); s_ = mix(M('MULTIPLY', step(ell((0, mo[1] + .01, mo[2]), (.0185, .06, .0011)), 1.5, .5), .75), s_, tuple(v * .25 for v in X['lips']))
            bz = M('SUBTRACT', z, M('MULTIPLY', M('SUBTRACT', M('ABSOLUTE', x), e[0]), .05)); br = M('SQRT', M('ADD', M('POWER', M('DIVIDE', M('SUBTRACT', M('ABSOLUTE', x), e[0] + .002), .0215), 2.), M('POWER', M('DIVIDE', M('SUBTRACT', bz, e[2] + .0215), .0047), 2.))); s_ = mix(M('MULTIPLY', M('MULTIPLY', step(br, 1.15, .75), step(noise(620, 2, (1, 1, .30)), .02, .40)), M('GREATER_THAN', y, e[1] - .05)), s_, tuple(X['brow']))
            if X.get('stubble'): s_ = mix(M('MULTIPLY', M('MULTIPLY', step(ell((0, mo[1] - .03, mo[2] - .035), (.075, .11, .062)), 1.1, .8), step(noise(900, 1), .45, .6)), .5 * X['stubble']), s_, (.55, .53, .50))
            if X.get('hair'): s_ = mix(M('MULTIPLY', step(ell((0, J['head'][1] - .03, e[2] + .085), (.095, .125, .075)), 1.05, .97), .9), s_, tuple(v * .7 for v in X['hair']))
            if X.get('freckle'): s_ = mix(M('MULTIPLY', M('MULTIPLY', step(ell((0, mo[1] + .02, e[2] - .022), (.062, .10, .036)), 1.15, .5), step(noise(330, 1, o=9), .57, .66)), .55 * X['freckle']), s_, tuple(v * q for v, q in zip(sc, (.62, .44, .34))))
            o_ = X['old']; s_ = mix(M('MULTIPLY', crease, .30 + .35 * o_), s_, tuple(v * q for v, q in zip(sc, (.45, .33, .30)))); s_ = mix(M('MULTIPLY', step(noise(75, 2, o=4), .64, .70), .4 * o_), s_, tuple(v * .6 for v in sc)); wr = noise(95, 4, (.5, .5, 2.6)); h = M('ADD', M('MULTIPLY', fine, .5), M('MULTIPLY', wr, 1.6 * o_)); c = s_; ro = M('ADD', .50, M('MULTIPLY', M('SUBTRACT', mid, .5), .2))
        else:
            d = 9.
            for t in X['tips']: v = N('VectorMath', operation='DISTANCE'); L.new(P, v.inputs[0]); v.inputs[1].default_value = t; d = M('MINIMUM', d, v.outputs[1])
            s_ = mix(M('MULTIPLY', step(d, .030, .004), .45), s_, red); s_ = mix(M('MULTIPLY', crease, .4), s_, tuple(v * .45 for v in sc))
            if bare: c = s_
            elif X['tip']: k = step(d, .031, .029); c = mix(M('MULTIPLY', crease, .5), c, tuple(v * .4 for v in col)); c = mix(k, c, s_); h = M('SUBTRACT', M('MULTIPLY', noise(500, 1), .6), M('MULTIPLY', k, 1.5))
            else: c = mix(M('MULTIPLY', crease, .5), c, tuple(v * .4 for v in col)); c = mix(M('MULTIPLY', fold, .25), c, tuple(min(1, v * 1.5 + .02) for v in col))
    if 'socks' in name: c = mix(M('MULTIPLY', step(M('ADD', z, M('MULTIPLY', M('SUBTRACT', noise(40, 3), .5), .012)), .012, .003), .55), c, (.05, .045, .04))
    c = mul(c, M('ADD', .52, M('MULTIPLY', ao, .48))) if kind not in ('eye', 'glass') else mul(c, M('ADD', .30, M('MULTIPLY', ao, .70)) if NAME == 'folk' or kind == 'glass' else M('ADD', .74, M('MULTIPLY', ao, .30)))
    orm = N('CombineColor'); L.new(M('ADD', M('MULTIPLY', ao, .92), .08) if NAME == 'folk' or kind not in ('eye', 'skin') else M('ADD', M('MULTIPLY', ao, .50), .50), orm.inputs[0]); orm.inputs[0].links and kind == 'hair' and L.new(M('MULTIPLY', ao, .55), orm.inputs[0]); put(orm.inputs[1], ro if not hasattr(ro, 'links') else M('MAXIMUM', M('MINIMUM', ro, 1.), .05)); put(orm.inputs[2], me); out = N('OutputMaterial'); E = {}
    for k, q in (('col', c), ('orm', orm.outputs[0])): e = N('Emission'); put(e.inputs[0], q); E[k] = e.outputs[0]
    b = N('Bump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = .0016; put(b.inputs['Height'], h); df = N('BsdfDiffuse'); L.new(b.outputs[0], df.inputs['Normal']); E['nrm'] = df.outputs[0]; return dict(m=m, T=T, out=out.inputs[0], **E)
def wool(o, X):  # where every stitch is: the angle round what it covers and the way along it
    me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); gn = {g.index: g.name for g in o.vertex_groups}; arm = np.array([sum(g.weight for g in q.groups if gn[g.group][1:4] == 'arm' or gn[g.group][:4] == 'hand') for q in me.vertices]) > .5
    def limb(p, A, ref):  # p folded onto the right side
        A = np.array(A); best = np.full(len(p), 9.); C, S_, V = np.zeros(len(p)), np.ones(len(p)), np.zeros(len(p)); l0 = 0
        for a, b in zip(A, A[1:]):
            d = b - a; L_ = np.linalg.norm(d); d /= L_; t = (p - a) @ d; tc = np.clip(t, -.3 if l0 == 0 else 0, L_ + (.4 if (b == A[-1]).all() else 0)); q = p - a - np.outer(tc, d); r = np.linalg.norm(q, axis=1); m = r < best; u = np.asarray(ref) - d * (np.asarray(ref) @ d); u /= np.linalg.norm(u); w = np.cross(d, u); best[m] = r[m]; C[m] = (q @ w)[m]; S_[m] = (q @ u)[m]; V[m] = (l0 + t)[m]; l0 += L_
        return C, S_, V
    f = v * [1, 1, 1]; f[:, 0] = np.abs(f[:, 0]); K = np.stack([v[:, 0], v[:, 1] - X.get('cy', 0), v[:, 2]], 1); R = np.full(len(v), float(X['n']))
    if 'arms' in X and arm.any(): c, s, t = limb(f, X['arms'], (0, -1, 0)); K[arm] = np.stack([c, s, t], 1)[arm]; R[arm] = X['na']
    if 'leg' in X: c, s, t = limb(f, X['leg'], (0, 1, 0)); K = np.stack([c, s, t], 1); ft = v[:, 1] > X['leg'][0][1] + .05; b_ = v[:, 2] < .02; K[ft] = np.stack([f[:, 0] - X['leg'][0][0], np.full(len(v), .035), -v[:, 1]], 1)[ft]
    n_ = np.maximum(np.hypot(K[:, 0], K[:, 1]), 1e-6); K[:, 0] /= n_; K[:, 1] /= n_; at = me.attributes.new('kn', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', K.astype(np.float32).ravel()); at = me.attributes.new('kr', 'FLOAT', 'POINT'); at.data.foreach_set('value', R.astype(np.float32))
def strands(o, n, nu):  # across and along each lock, metres, and how far down it is
    me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, n, nu, 3); m = len(v); al = np.zeros((m, n)); al[:, 1:] = np.cumsum(np.linalg.norm(np.diff(v[:, :, nu // 2], axis=1), axis=2), 1); ac = np.zeros((m, n, nu)); ac[:, :, 1:] = np.cumsum(np.linalg.norm(np.diff(v, axis=2), axis=3), 2); K = np.stack([ac + np.arange(m)[:, None, None] * .37, np.repeat(al[:, :, None], nu, 2) + np.arange(m)[:, None, None] * .11, np.repeat((al / al[:, -1:])[:, :, None], nu, 2)], -1); at = me.attributes.new('kn', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', K.astype(np.float32).ravel())
def lay(o, n=4, nu=3):  # a lock is a strip: it opens flat as one
    me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, n, nu, 3); m = len(v); al = np.zeros((m, n)); al[:, 1:] = np.cumsum(np.linalg.norm(np.diff(v[:, :, 1], axis=1), axis=2), 1); ac = np.zeros((m, n, nu)); ac[:, :, 1:] = np.cumsum(np.linalg.norm(np.diff(v, axis=2), axis=3), 2); ac -= ac[:, :, 1:2]; U = np.stack([ac + (np.arange(m) % 20)[:, None, None] * .06, np.repeat(al[:, :, None], nu, 2) + (np.arange(m) // 20)[:, None, None] * .3], -1).reshape(-1, 2); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); me.uv_layers[0].data.foreach_set('uv', U[vi].astype(np.float32).ravel())
def lows():
    P = {}
    for n in IDS:
        J = json.load(open(f'{WORK}/{n}.json')); names = [p['lo'] for p in J['parts']]
        with D.libraries.load(f'{WORK}/{n}.blend') as (a, b): b.objects = list(names)
        for p, o in zip(J['parts'], b.objects): p['lo'] = o; bpy.context.scene.collection.objects.link(o); o.hide_render = True; o.name = f'{n}_{p["name"]}'; p['who'] = n
        for p in J['parts']: len(p['lo'].data.polygons) or log('EMPTY', n, p['name'])
        J['parts'] = [p for p in J['parts'] if len(p['lo'].data.polygons)]; P[n] = J
    return P
def unwrap(parts):
    for p in parts:
        o = p['lo']; [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o.data.uv_layers.new(name='UVMap'); only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(80), island_margin=0, area_weight=.7, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); p['name'] == 'locks' and lay(o)
    O = [p['lo'] for p in parts]; only(O); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for p in parts: k = p['tex'] * GAIN.get(p['who'], 1); u = np.empty(len(p['lo'].data.loops) * 2, np.float32); L = p['lo'].data.uv_layers[0].data; L.foreach_get('uv', u); L.foreach_set('uv', u * k)
    only(O); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.0018, shape_method='AABB' if FAST else 'CONVEX'); bpy.ops.object.mode_set(mode='OBJECT'); log('uv', len(O))
SWEATER = ('jersey', 'hem', 'cuffs', 'phone', 'screen', 'string'); pre = lambda p: p['name'].split('_')[0]
def wear(J, who):  # what each of the three has on
    base_ = [p for p in J['parts'] if pre(p) not in ('c', 'cr', 'co')]; return base_ if who == 'juno' else [p for p in base_ if p['name'] not in SWEATER[1:]] + [p for p in J['parts'] if pre(p) in ('c', 'cr' if who == 'juno_coat' else 'co')]
def unseen(name, v, j):  # under the coat: what is left of the jersey is what shows at the neck
    if name == 'jersey': return (v[:, 2] < j['neck'][2] - .090) | (np.abs(v[:, 0]) > .085)
    if name == 'trousers': return v[:, 2] > j['hips'][2] - .10
    return np.zeros(len(v), bool)
def crooked(name, v, W, j):  # one hole out: her left front hangs lower, the cloth is pulled aslant between the loops and the collar sits askew
    ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); nk, y0, Z = j['neck'][2], j['hips'][1], j['hips'][2]; v = v.copy(); x, y, z = v.T; a = np.degrees(np.arctan2(x, y - y0)); arm = W[:, [i for i, b in enumerate(ALL) if b[1:4] == 'arm' or b[:4] == 'hand']].sum(1)
    if name == 'c_hood': t = math.radians(-7); c = np.array(j['neck']); q = v - c; return np.stack([q[:, 0] * math.cos(t) - q[:, 2] * math.sin(t) - .010, q[:, 1], q[:, 0] * math.sin(t) + q[:, 2] * math.cos(t) - .004], 1) + c
    w = np.ones(len(v)) if name == 'c_edge' else (1 - ss(x, -.012, .034)) * (1 - ss(-a, 60, 150)); w = w * (1 - np.clip(arm * 1.4, 0, 1)) * (1 - .45 * ss(z, nk - .12, nk)); fr = np.exp(-((x + .01) / .085) ** 2) * (y > y0) * ss(z, Z - .16, Z - .06) * (1 - ss(z, nk - .12, nk - .05)) * (1 - np.clip(arm * 1.4, 0, 1)); k = .0050 * np.sin((z + x * 1.15) * 2 * math.pi / .088) * fr; n = np.stack([np.sin(np.radians(a)), np.cos(np.radians(a)), 0 * a], 1); v += n * k[:, None]; v[:, 2] -= .040 * w; v[:, 0] -= .006 * w * ss(z, Z, nk - .1); return v
def arrays(n, J):
    V, N_, U, W, F, k0 = [], [], [], [], [], 0; coat_ = n != 'juno'
    for p in wear(J, n):
        o = p['lo']; me = o.data.copy(); me.calc_loop_triangles(); nl = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr); uv = np.empty(nl * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); w = np.zeros((len(co), NB)); gm = [ALL.index(g.name) for g in o.vertex_groups]
        for v in me.vertices:
            for g in v.groups: w[v.index, gm[g.group]] = g.weight
        if p['name'] == 'trousers':  # the leg ends inside its turnup
            tu = next(q for q in J['parts'] if q['name'] == 'turnups')['lo'].data; tv = np.empty(len(tu.vertices) * 3, np.float32); tu.vertices.foreach_get('co', tv); tv = tv.reshape(-1, 3)
            for s_ in (-1, 1): r_ = tv[tv[:, 0] * s_ > 0]; c_ = (r_.min(0) + r_.max(0)) / 2; m = (co[:, 0] * s_ > 0) & (co[:, 2] < c_[2]); q = co[m] - c_; rr = np.linalg.norm(q[:, :2], axis=1, keepdims=True); lim = (r_[:, :2].max(0) - r_[:, :2].min(0)).min() / 2 - .013; q[:, :2] *= np.minimum(1, lim / np.maximum(rr, 1e-4)); q[:, 2] = 0; co[m] = c_ + q; w[m] = 0; w[m, ALL.index('shinR' if s_ > 0 else 'shinL')] = 1
        if p['name'] in ('trousers', 'turnups'):  # denim goes with the shin, whatever the foot does
            for s_ in 'LR': w[:, ALL.index('shin' + s_)] += w[:, ALL.index('foot' + s_)]; w[:, ALL.index('foot' + s_)] = 0
        t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', t)
        if n == 'juno_open' and pre(p) in ('c', 'co'): co = crooked(p['name'], co.astype(float), w, J['j']).astype(np.float32); me.vertices.foreach_set('co', co.ravel()); me.update(); me.corner_normals.foreach_get('vector', nr)
        if coat_: t = t.reshape(-1, 3); u_ = unseen(p['name'], co, J['j'])[vi[t]]; t = t[~(u_.any(1) if p['name'] == 'jersey' else u_.all(1))].ravel()
        V.append(co[vi]); N_.append(nr.reshape(-1, 3)); U.append(uv.reshape(-1, 2)); W.append(w[vi]); F.append(t.reshape(-1, 3) + k0); k0 += nl
    V, N_, U, W, F = map(np.concatenate, (V, N_, U, W, F)); y = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); V, N_ = y(V), y(N_); key = np.round(np.concatenate([V * 5000, N_ * 60, U * 8192], 1)).astype(np.int64); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); F = inv.ravel()[F]; V, N_, U, W = V[ix], N_[ix], U[ix], W[ix]; o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-6)
    np.concatenate([V, N_, np.stack([U[:, 0], 1 - U[:, 1]], 1), w, o], 1).astype(np.float32).tofile(f'{OUT}/{n}.v'); F.astype(np.uint32).tofile(f'{OUT}/{n}.f'); jj = {k: [round(a, 5) for a in ([v[0], v[2], -v[1]] if len(v) == 3 else v)] for k, v in J['j'].items()}; log(n, len(V), 'verts', len(F), 'tris'); return dict(j=jj, nv=len(V), nf=len(F))
def mend(im, d):  # the light map has half the texels of the colour map, so a sliver of face can pick up its neighbour's shade: where the colour says skin, hold light and roughness to what skin can have
    a = np.asarray(im).astype(np.float32); c = np.asarray(Image.open(f'{d}/{NAME}_col.png').convert('RGB').resize(im.size, Image.LANCZOS)).astype(np.float32) + 1; r, g, b = c[..., 0], c[..., 1], c[..., 2]
    s = (r / g > 1.18) & (r / g < 1.62) & (r / b > 1.28) & (r / b < 2.3) & (r > 50); s |= np.roll(s, 1, 0) | np.roll(s, -1, 0) | np.roll(s, 1, 1) | np.roll(s, -1, 1)
    a[..., 0] = np.where(s, np.maximum(a[..., 0], 190), np.maximum(a[..., 0], 70)); a[..., 1] = np.where(s, np.clip(a[..., 1], 105, 175), a[..., 1]); a[..., 2] = np.where(s, 0, a[..., 2]); warm = (r / g > 1.6) & (r > 50); a[..., 1] = np.where(warm, np.maximum(a[..., 1], 170), a[..., 1]); return Image.fromarray(a.astype(np.uint8))
def calm(im, col):  # inside a lip or a hem the ray finds the back of something: such a texel lies flat
    a = np.asarray(im).copy(); c = np.asarray(col).astype(np.float32) + 1; skin = (c[..., 0] / c[..., 1] > 1.18) & (c[..., 0] / c[..., 2] < 2.3) & (c[..., 0] > 105) & (c[..., 0] / c[..., 1] < 1.75); s = (a[..., 2] < 150) | (skin & (a[..., 2] < 212)); s |= np.roll(s, 1, 0) | np.roll(s, -1, 0) | np.roll(s, 1, 1) | np.roll(s, -1, 1); a[s] = (128, 128, 255); return Image.fromarray(a)
def lips(im):  # a ray that slipped between them brings back a dark speck
    from scipy.ndimage import median_filter
    a = np.asarray(im).astype(np.float32); m = np.stack([median_filter(a[..., i], 11) for i in range(3)], -1); L_ = lambda q: q.sum(-1); s = (L_(a) < .80 * L_(m)) & (m[..., 0] > 125) & (m[..., 0] / (m[..., 1] + 1) > 1.27) & (m[..., 0] / (m[..., 1] + 1) < 1.75); a[s] = m[s]; return Image.fromarray(a.astype(np.uint8)), int(s.sum())
def flood(im, d):  # empty texels take the nearest painted one: a triangle that cuts a corner of its island stays the right colour
    from scipy.ndimage import distance_transform_edt, binary_opening
    c = np.asarray(Image.open(f'{d}/{NAME}_col.png').convert('RGB').resize(im.size, Image.NEAREST)).astype(int); e = binary_opening((np.abs(c - c[-1, -1] if (np.ptp(c[-1, -1]) == 0) else c - 20).max(-1) <= 1), iterations=1); i = distance_transform_edt(e, return_distances=False, return_indices=True); return Image.fromarray(np.asarray(im)[i[0], i[1]])
def ship(d):  # webp for the game, half size for phones
    R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets')); n = 0
    for k, q in (('col', 70), ('nrm', 50), ('orm', 60)):
        im = Image.open(f'{d}/{NAME}_{k}.png').convert('RGB'); im = lips(im)[0] if k == 'col' else im; im = mend(im, d) if k == 'orm' and NAME != 'folk' else im; im = calm(im, Image.open(f'{d}/{NAME}_col.png').convert('RGB')) if k == 'nrm' else im; im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS) if k == 'orm' and NAME == 'folk' else im  # light and roughness are soft: half size (the later sets are baked that way)
        im = flood(im, d) if k != 'nrm' else im
        for sub, z in (('', 1), ('mobile/', 2)): o = f'{R}/{sub}textures/{NAME}_{k}.webp'; os.makedirs(os.path.dirname(o), exist_ok=True); (im if z == 1 else im.resize((im.width // 2, im.height // 2), Image.LANCZOS)).save(o, quality=q, method=6); print(o, os.path.getsize(o) // 1024, 'KB')
if __name__ == '__main__' and sys.argv[1] == 'ship': ship(sys.argv[2])
elif __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = lows(); unwrap([p for J in P.values() for p in J['parts']]); META = dict(bones=ALL, people={n: arrays(n, P['juno']) for n in ('juno', 'juno_open', 'juno_coat')}); json.dump(META, open(f'{OUT}/folk.json', 'w'))
    if 'NOBAKE' in os.environ: sys.exit()
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1; b = sc.render.bake; b.margin_type = 'EXTEND'; w = D.worlds.new('w'); sc.world = w; w.light_settings.distance = .28; IM = {}
    for ps, s in (('col', S), ('nrm', S), ('orm', S // 2)): im = IM[ps] = D.images.new(ps, s, s, is_data=ps != 'col'); im.colorspace_settings.name = 'sRGB' if ps == 'col' else 'Non-Color'; im.generated_color = dict(nrm=(.5, .5, 1, 1), col=(.08, .08, .08, 1), orm=(1, .8, 0, 1))[ps]
    for n, J in P.items():
        with D.libraries.load(f'{WORK}/{n}.blend') as (a, bb): bb.objects = [p['hi'] for p in J['parts']]
        for p, o in zip(J['parts'], bb.objects): p['hi'] = o; sc.collection.objects.link(o); o.hide_render = False; [o.modifiers.remove(m) for m in list(o.modifiers)]
        H = [p['hi'] for p in J['parts']]
        for o in H: at = o.data.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; o.data.materials.clear(); m = D.materials.new('t'); m.use_nodes = True; o.data.materials.append(m)
        sc.cycles.samples = 6 if FAST else 20; b.target = 'VERTEX_COLORS'; b.use_selected_to_active = False
        for who, own in (('juno', lambda q: q in ('',)), ('juno_open', lambda q: q == 'co'), ('juno_coat', lambda q: q in ('c', 'cr'))):  # shade falls only from what is worn together
            on = wear(J, who); on = [p for p in on if who == 'juno' or p['name'] != 'jersey']
            for p in J['parts']: p['hi'].hide_render = not any(p is q for q in on)
            only([p['hi'] for p in on if who == 'juno' or own(pre(p))]); bpy.ops.object.bake(type='AO')
        for o in H:
            a = o.data.color_attributes['ao']; q = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', q); q = q.reshape(-1, 4); e = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); k = np.zeros(len(q)); np.add.at(k, e.ravel(), 1); v = q[:, 0].copy()
            for _ in range(4): t = np.zeros(len(v)); np.add.at(t, e[:, 0], v[e[:, 1]]); np.add.at(t, e[:, 1], v[e[:, 0]]); v = v * .4 + t / np.maximum(k, 1) * .6
            q[:, :3] = v[:, None]; a.data.foreach_set('color', q.ravel())
        for p, o in zip(J['parts'], H):
            if p['mat'][0] == 'knit': wool(o, p['mat'][2])
            if p['name'] == 'locks': strands(o, *p['mat'][2]['strip'])
        log(n, 'ao'); sh = [paint(f'{n}_{p["name"]}', p['mat']) for p in J['parts']]; tm = D.materials.new('target'); tm.use_nodes = True; tn = tm.node_tree.nodes.new('ShaderNodeTexImage'); tm.node_tree.nodes.active = tn; b.target = 'IMAGE_TEXTURES'; b.use_selected_to_active = True; b.cage_extrusion = .012; b.max_ray_distance = .04; b.margin = 6
        for p, s in zip(J['parts'], sh): p['hi'].data.materials.clear(); p['hi'].data.materials.append(s['m']); p['lo'].data.materials.clear(); p['lo'].data.materials.append(tm); p['hi'].hide_render = True
        for ps, smp in (('nrm', 1 if FAST else 2), ('col', 2 if FAST else 4), ('orm', 2 if FAST else 4)):
            tn.image = IM[ps]; sc.cycles.samples = smp
            for p, s in zip(J['parts'], sh):
                s['T'].links.new(s[ps], s['out']); p['hi'].hide_render = p['lo'].hide_render = False; only([p['lo'], p['hi']]); bpy.context.view_layer.objects.active = p['lo']; tight = len(p['hi'].data.polygons) < 700; b.cage_extrusion = .004 if tight else .012; bpy.ops.object.bake(type='NORMAL' if ps == 'nrm' else 'EMIT', use_clear=False, margin=6); p['hi'].hide_render = p['lo'].hide_render = True
        [D.objects.remove(o) for o in H]; log(n, 'baked')
        for ps, im in IM.items(): s = im.size[0]; px = np.empty(s * s * 4, np.float32); im.pixels.foreach_get(px); a = (np.clip(px.reshape(s, s, 4)[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(a).save(f'{OUT}/{NAME}_{ps}.png')
