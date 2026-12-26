# the finished gun: two 4K sheets (shell / everything dark), one glb per moving part
import sys, os, time; sys.path[:0] = ['/home/user/axiom-ue/tools/unreal/gun', '/home/user/axiom-cold/tools/blender']
from weapons_lib import *
import weapons_lib as W, hero_vantage as H
SIZE = int(sys.argv[1]); OUT_ = os.environ['WOUT']; t0 = time.time(); log = lambda *a: print('%4.0fs' % (time.time() - t0), *a, flush=True)
reset(); sheets = H.build(); A = ('ceramic', 'ceramic2')
body = parts.pop('body'); parts['shell'] = [o for o in body if o['mat'] in A]; parts['frame'] = [o for o in body if o['mat'] not in A]
nodes = {n: bake_material(f'vk_{n}', d, sheets) for n, d in MATS.items()}; [setattr(n, 'only_local', True) for m, d in nodes.values() for n in m.node_tree.nodes if n.type == 'AMBIENT_OCCLUSION' and n.inside]; obs = build_objects('vk', {n: m for n, (m, d) in nodes.items()}); log({n: tri_count([o]) for n, o in obs.items()})
def hidden(c, n):
    k = 1.
    if c.y < -205: k *= .5
    if n.x > .6: k *= .7
    if n.z < -.6: k *= .6
    if n.y > .7: k *= .6
    return k
sets = {'vks': [obs['shell']], 'vkf': [obs[n] for n in ('frame', 'bolt', 'handle', 'trigger', 'mag')]}
for k, l in sets.items(): unwrap(l, margin=.0009, scale=hidden); log('uv', k)
for o in obs.values(): o.hide_render = o.name.split('_')[1] in ('lens', 'screen', 'glow')
for o in obs.values():
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT_}/hero.blend', compress=True); log('saved')
def one(k):  # the other half stays in the scene so shadows in the corners are true
    l = sets[k]; sc = cycles(4); sc.render.threads = 4; sc.render.bake.margin = max(4, SIZE // 512); sc.render.bake.margin_type = 'EXTEND'; sc.render.bake.use_selected_to_active = False
    for key, typ in (('col', 'EMIT'), ('orm', 'EMIT'), ('nrm', 'NORMAL')):
        im = bpy.data.images.new(f'{k}_{key}', SIZE, SIZE, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
        for m, d in nodes.values(): d['img'].image = im; m.node_tree.nodes.active = d['img']; m.node_tree.links.new(d[key].outputs[0], d['out'].inputs[0])
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active = l[0]; sc.render.bake.use_clear = True
        bpy.ops.object.bake(type=typ, normal_space='TANGENT'); a = np.empty(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(SIZE, SIZE, 4)[::-1, :, :3]
        if key == 'col': a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
        Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{OUT_}/{k}_{key}.png'); bpy.data.images.remove(im); log(k, key)
for k in sys.argv[2:]: one(k)
