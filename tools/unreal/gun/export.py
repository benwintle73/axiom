# hero.blend -> one glb per moving part, named as the game asks for them (v_vk_*); slots vks (shell) and vkf (frame)
import sys, os; sys.path.insert(0, os.environ.get('BLTOOLS', '/home/user/axiom-cold/tools/blender'))
from weapons_lib import *
D = os.environ['WOUT']; bpy.ops.wm.open_mainfile(filepath=D + '/hero.blend'); os.makedirs(D + '/glb', exist_ok=True); M = {k: bpy.data.materials.new('S_' + k) for k in ('vks', 'vkf')}; O = bpy.data.objects
for o in O:
    if o.type == 'MESH': o.hide_set(False); o.data.materials.clear(); o.data.materials.append(M['vks' if o.name == 'vk_shell' else 'vkf']); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
def join(l): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active = l[0]; len(l) > 1 and bpy.ops.object.join(); return l[0]
b = join([O['vk_shell'], O['vk_frame']]); b.name = 'vk_body'
for n in ('body', 'bolt', 'handle', 'trigger', 'mag'):
    join([O['vk_' + n]]); f = f'{D}/glb/v_vk_{n}.glb'; bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_tangents=True, export_materials='EXPORT', export_image_format='NONE', export_animations=False); print('GLB', n, os.path.getsize(f) // 1000, 'KB', tri_count([O['vk_' + n]]), [m.name for m in O['vk_' + n].data.materials])
