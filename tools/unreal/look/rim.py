# the bright dotted rim round every lit sign: see calm() in kit.py. For masters made before it was there
for n in ('M2_solid', 'M2_cut', 'M2_road'):
    m = CUR[n]; em = ME.get_material_property_input_node(m, MP.MP_EMISSIVE_COLOR); g = [x for x in ME.get_inputs_for_material_expression(m, em) if isinstance(x, U.MaterialExpressionTextureSampleParameter2D)][0]
    uv = [x for x in ME.get_inputs_for_material_expression(m, g) if x][0]; print(n, m.get_name(), g.get_editor_property('parameter_name'), type(uv).__name__, [str(q) for q in ME.get_material_expression_input_names(g)])
    calm(m, g, uv, 850); print([str(q) for q in ME.get_material_expression_input_names(g)]); ME.recompile_material(m)
print(EA.save_directory('/Game/Street/Mat', only_if_is_dirty=True), 'RIM DONE')
