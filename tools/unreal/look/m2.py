cc('fx.Niagara.DebugDraw.Enabled 0'); p = '/NiagaraFluids/Materials/Grid3D'; print(EA.list_assets(p)[:30])
for q in EA.list_assets(p):
    m = EA.load_asset(q)
    if isinstance(m, U.MaterialInstanceConstant) and '3DGas_Base' in q: print(q, [(str(n), round(ME.get_material_instance_scalar_parameter_value(m, n), 3)) for n in ME.get_scalar_parameter_names(m)], [(str(n), ME.get_material_instance_vector_parameter_value(m, n).to_tuple()) for n in ME.get_vector_parameter_names(m)])
[a.light_component.set_intensity(1.1) for a in ACT.get_all_level_actors() if isinstance(a, U.SkyLight)]
look('avenue', (0.3, 1.7, 29), 3, 5, 74); look('kerb', (7.6, 1.1, 3), 16, 6, 70); look('north', (0, 1.7, -8), 0, 6, 74); snap('avenue fire kerb north', 10, 3840, 2160)
