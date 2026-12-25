for q in EA.list_assets('/NiagaraFluids/Materials/Grid3D'):
    m = EA.load_asset(q)
    if isinstance(m, U.MaterialInstanceConstant):
        ns = [str(n) for n in ME.get_scalar_parameter_names(m)]
        if 'FireGain' in ns: ME.set_material_instance_scalar_parameter_value(m, 'FireGain', .10); ME.update_material_instance(m); print('gain', q)
        elif any('ire' in n or 'mis' in n for n in ns): print(q, ns)
for a in actors('FX_'): s = 1.15 if a.get_actor_label().endswith(('A', 'Shop')) else 1.35; a.set_actor_scale3d(U.Vector(s, s, s)); a.get_component_by_class(U.NiagaraComponent).reinitialize_system()
look('avenue', (-1.6, 1.7, 28.4), -4, 5, 76); look('fire', (-1.5, 1.7, 27.5), 40, 4, 74); snap('avenue fire kerb north', 9, 3840, 2160)
