# the bright dotted rim round every lit sign: see flip() in kit.py. For masters made before it was there
def inputs(m, e): return [x for x in ME.get_inputs_for_material_expression(m, e) if x]
for n in ('M2_solid', 'M2_cut', 'M2_decal', 'M2_road'):
    m = CUR[n]; seen = {}; go = [ME.get_material_property_input_node(m, q) for q in (MP.MP_EMISSIVE_COLOR, MP.MP_BASE_COLOR, MP.MP_NORMAL, MP.MP_ROUGHNESS, MP.MP_METALLIC, MP.MP_SPECULAR, MP.MP_AMBIENT_OCCLUSION, MP.MP_OPACITY, MP.MP_OPACITY_MASK)]; T = []
    while go:
        e = go.pop()
        if e is None or e.get_name() in seen: continue
        seen[e.get_name()] = e; go += inputs(m, e)
        if isinstance(e, U.MaterialExpressionTextureSampleParameter2D): T.append(e)
    for k, e in enumerate(T):
        was = [x for x in inputs(m, e) if isinstance(x, U.MaterialExpressionCustom) and '1-uv.y' in str(x.get_editor_property('code'))]
        if not was: print('LEFT', n, e.get_editor_property('parameter_name'), [type(x).__name__ for x in inputs(m, e)]); continue
        e.set_editor_property('mip_value_mode', U.TextureMipValueMode.TMVM_NONE); link(flip(m, inputs(m, was[0])[0], y=1000 + 150 * k), '', e, 'UVs'); print('FLIP', n, e.get_editor_property('parameter_name'))
    ME.recompile_material(m)
print(EA.save_directory('/Game/Street/Mat', only_if_is_dirty=True), 'RIM DONE')
