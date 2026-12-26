"""A house from ue_home_*.py -> .blend for looking at, .glb and .json for Unreal.
run: /opt/bl/v/bin/python tools/blender/ue_home_out.py A2      reads $HOMES_WORK/A2.pkl, writes $HOMES_WORK/A2.blend, $HOMES_OUT/house_A2.glb and .json"""
import sys, os, json, struct, pickle, importlib, numpy as np, bpy; from ue_home_mat import *
def meshes(G, smooth=38):  # Blender z up; a house looks to -y there
    for m, (V, T, U, U1, C) in G.items():
        me = bpy.data.meshes.new(m); B = np.c_[V[:, 0], -V[:, 2], V[:, 1]].astype('f4'); me.vertices.add(len(V)); me.vertices.foreach_set('co', B.ravel()); me.loops.add(len(T) * 3); me.loops.foreach_set('vertex_index', T.ravel().astype('i4')); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(len(T), dtype='i4') * 3); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool))
        for n, q in (('UV0', U), ('UV1', U1)): l = me.uv_layers.new(name=n); l.uv.foreach_set('vector', q[T.ravel()].astype('f4').ravel())
        c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', C.astype('f4').ravel()); me.set_sharp_from_angle(angle=np.radians(180 if m in ('moss', 'cloth', 'sheer') else smooth)); me.update(); o = bpy.data.objects.new(m, me); bpy.context.scene.collection.objects.link(o); yield m, o
def glb(path, objs):
    buf = []; size = 0; views, acc, ms, nodes, mats = [], [], [], [], []
    def push(a, ct, ty, tg, norm=False, mm=False):
        nonlocal size; b = a.tobytes(); pad = -len(b) % 4; views.append(dict(buffer=0, byteOffset=size, byteLength=len(b), target=tg)); buf.append(b + b'\0' * pad); size += len(b) + pad; d = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty); norm and d.update(normalized=True); mm and d.update(min=a.min(0).tolist(), max=a.max(0).tolist()); acc.append(d); return len(acc) - 1
    tot = 0; bad = 0
    for m, o in objs:
        me = o.data; n = len(me.loops); vi = np.empty(n, 'i4'); me.loops.foreach_get('vertex_index', vi); N = np.empty(n * 3, 'f4'); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); P = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)[vi]; U = []
        for l in me.uv_layers: q = np.empty(n * 2, 'f4'); l.uv.foreach_get('vector', q); U.append(q.reshape(-1, 2))
        C = np.empty(len(me.vertices) * 4, 'f4'); me.color_attributes['Col'].data.foreach_get('color', C); C = (C.reshape(-1, 4)[vi] * 255 + .5).astype('u1'); g = P[:, [0, 2, 1]] * (1, 1, -1); gn = N[:, [0, 2, 1]] * (1, 1, -1); a = P.reshape(-1, 3, 3); flat = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) < 1e-10; bad += int(flat.sum())
        key = np.c_[vi, np.round(gn * 200).astype('i4')]; keep = np.repeat(~flat, 3); K = key[keep]; _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); order = np.argsort(ix); rank = np.empty_like(order); rank[order] = np.arange(len(order)); ix = np.flatnonzero(keep)[ix[order]]; I = rank[inv].astype('<u4'); nn = gn[ix]; nn = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); f = lambda q: q.astype('<f4'); uv = [np.c_[q[ix, 0], 1 - q[ix, 1]] if i == 0 else q[ix] for i, q in enumerate(U)]
        at = dict(POSITION=push(f(g[ix]), 5126, 'VEC3', 34962, mm=True), NORMAL=push(f(nn), 5126, 'VEC3', 34962), TEXCOORD_0=push(f(uv[0]), 5126, 'VEC2', 34962), TEXCOORD_1=push(f(uv[1]), 5126, 'VEC2', 34962), COLOR_0=push(C[ix], 5121, 'VEC4', 34962, True)); mats.append(dict(name=m, pbrMetallicRoughness=dict(roughnessFactor=.8, metallicFactor=0.), **({'doubleSided': True} if m in TWO else {}), **({'alphaMode': 'BLEND'} if m in ('glass', 'screen', 'sheer') else {}))); ms.append(dict(name=m, primitives=[dict(attributes=at, indices=push(I, 5125, 'SCALAR', 34963), material=len(mats) - 1)])); nodes.append(dict(name=m, mesh=len(ms) - 1)); tot += len(I) // 3
    j = json.dumps(dict(asset=dict(version='2.0', generator='ue_home_out'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=ms, materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=size)])).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as h: h.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + size) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', size, 0x4E4942)); [h.write(b) for b in buf]
    print(path, tot, 'triangles', round(os.path.getsize(path) / 1e6, 1), 'MB,', bad, 'empty triangles left out'); return tot
TWO = ('cloth', 'sheer', 'screen', 'glass', 'plastic', 'flash', 'metal', 'paper', 'mud', 'leaf', 'glassedge', 'tarp')
if __name__ == '__main__':
    n = sys.argv[1]; WK = os.environ.get('HOMES_WORK', '/tmp/homes/work/'); OUT = os.environ.get('HOMES_OUT', '/tmp/homes/out/'); sys.argv = sys.argv[:1]; H = importlib.import_module('ue_home_' + n[0].lower()); bpy.ops.wm.read_factory_settings(use_empty=True); R = recipe(H.OPT[n]); objs = []
    for m, o in meshes(pickle.load(open(WK + n + '.pkl', 'rb'))): o.data.materials.append(make(m, R.get(m) or dict(kind='model'))); objs.append((m, o))
    tris = glb(OUT + f'house_{n}.glb', objs)
    for i, (k, G) in enumerate(H.numbers(n).items()):
        for m, o in list(meshes(G)): o.data.materials.append(bpy.data.materials[m]); glb(OUT + f'house_{n}_no{k}.glb', [(m, o)]); i and bpy.data.objects.remove(o)
    json.dump(dict(house=n, stands_for='sb_houses/' + n, triangles=tris, tide=TIDE, params=params(H.OPT[n]), extra_collision=H.OPT[n].get('boxes') or json.load(open(WK + n + '_boxes.json')), parts={m: dict(R.get(m) or dict(kind='model', maps='Poly Haven model ' + m[3:], uv='as in the model'), triangles=len(o.data.polygons), two_sided=m in TWO) for m, o in objs}, how=__import__('ue_home_mat').__doc__, vertices=__import__('ue_home_kit').__doc__), open(OUT + f'house_{n}.json', 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=WK + n + '.blend', compress=False)
