m = EA.load_asset('/NiagaraFluids/Materials/Grid3D/Instances/MI_3DGas_Base'); ME.set_material_instance_scalar_parameter_value(m, 'FireGain', .035); ME.update_material_instance(m)
[a.light_component.set_intensity(1.9) for a in ACT.get_all_level_actors() if isinstance(a, U.SkyLight)]
pp = [a for a in ACT.get_all_level_actors() if isinstance(a, U.PostProcessVolume)][0]; s = pp.get_editor_property('settings')
for a, v in dict(auto_exposure_bias=1.25, bloom_intensity=.4, vignette_intensity=.3, film_toe=.48, lumen_max_trace_distance=30000, color_contrast=U.Vector4(1.04, 1.04, 1.04, 1), color_saturation=U.Vector4(1.02, 1.02, 1.02, 1)).items(): s.set_editor_property('override_' + a, True); s.set_editor_property(a, v)
pp.set_editor_property('settings', s)
look('north', (3.5, 1.7, -20), -4, 6, 76); LV.save_current_level(); snap('avenue fire kerb north', 9, 3840, 2160)
