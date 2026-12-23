"""Robots for Unreal: skinned FBX in centimetres plus PNG texture sets.  blender-python export_robots.py <out dir>
Reads each file back and checks height, bones and skin weights."""
import bpy, sys, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '../../assets/models'); OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)
def clean(): bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene.unit_settings; s.system = 'METRIC'; s.scale_length = .01
def stats():
    bpy.context.view_layer.update(); r = {}
    for o in bpy.data.objects:
        if o.type == 'MESH': z = [(o.matrix_world @ v.co).z for v in o.data.vertices]; r[o.name] = (round(max(z) - min(z), 3), sum(len(p.vertices) - 2 for p in o.data.polygons), sum(1 for v in o.data.vertices if not v.groups))
    return r, max((len(a.data.bones) for a in bpy.data.objects if a.type == 'ARMATURE'), default=0)
bad = 0
for n in ('reaper', 'sentinel', 'hunter', 'scout'):
    clean(); bpy.ops.import_scene.gltf(filepath=f'{SRC}/enemy_{n}.glb')
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('skin')]: bpy.data.objects.remove(o)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.name = 'Armature'
    a, bones = stats(); bpy.context.view_layer.update()  # the scene is in centimetres, so the importer has already scaled it
    bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active = arm; bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    p = f'{OUT}/SK_{n.capitalize()}.fbx'
    bpy.ops.export_scene.fbx(filepath=p, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE', use_tspace=True, primary_bone_axis='Y', secondary_bone_axis='X')
    for k, t in (('col', 'BC'), ('nrm', 'N'), ('orm', 'ORM')): Image.open(f'{SRC}/enemy_{n}_{k}.webp').convert('RGB').save(f'{OUT}/T_{n.capitalize()}_{t}.png')
    clean(); bpy.ops.import_scene.fbx(filepath=p); b, bones2 = stats()
    ok = bones == bones2 and len(a) == len(b) and all(abs(b[m][0] - a[m][0]) < 1 and 80 < b[m][0] < 300 and b[m][1] == a[m][1] and b[m][2] == 0 for m in a if m in b) and set(a) == set(b); bad += not ok
    print('CHECK', n, 'ok' if ok else 'BAD', 'bones', bones, bones2, 'source cm', a, 'fbx cm', b)
sys.exit(bad)
