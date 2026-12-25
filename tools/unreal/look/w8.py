for a in actors('SMK_'): a.destroy_actor()
ME.set_material_instance_scalar_parameter_value(fg, 'FireGain', .006); ACT.set_selected_level_actors([])
for a in actors('B_scout'): a.set_actor_location(a.get_actor_location() + U.Vector(-60, 0, 0), False, False)
look('avenue', (4.4, 1.7, 13.5), 9, 7, 74); print(LV.save_current_level()); snap('north avenue', 14, 3840, 2160)
