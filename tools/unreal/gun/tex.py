import sys; sys.path.insert(0, '/home/user/axiom-cold/tools/blender')
from weapons_lib import *
D = '/tmp/claude-0/s/231039325608/scratchpad/hero/'; bpy.ops.wm.open_mainfile(filepath=D + 'hero.blend')
def mat(k):
    m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; T = {}
    for q in ('col', 'orm', 'nrm'): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(D + f'{k}_{q}.png'); t.image.colorspace_settings.name = 'sRGB' if q == 'col' else 'Non-Color'; T[q] = t
    s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(T['orm'].outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic']); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .7; nt.links.new(T['col'].outputs[0], mx.inputs[6]); nt.links.new(s.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color']); n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(T['nrm'].outputs[0], n.inputs[1]); nt.links.new(n.outputs[0], b.inputs['Normal']); return m
M = {'vks': mat('vks'), 'vkf': mat('vkf')}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    if o.name in ('vk_lens', 'vk_screen', 'vk_glow'): o.hide_render = o.name == 'vk_lens'; continue
    o.data.materials.clear(); o.data.materials.append(M['vks' if o.name == 'vk_shell' else 'vkf']); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.hide_render = False
C = dict(near=((-.28, -.12, .16), (0, .08, .03), 50), close=((-.17, -.10, .10), (-.02, .02, .03), 50), close2=((-.16, .28, .12), (0, .2, .03), 50), stock=((-.34, -.38, .16), (0, -.22, 0), 50), hip=((-.10, -.30, .19), (.0, .3, .0), 50))
for n in sys.argv[1:]: c, t, f = C[n]; preview(D + f't_{n}.png', c, t, f, (1600, 900), 48)
