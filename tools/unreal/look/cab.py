# the lamps in the elevator cars alone (final.py has the same numbers): they still burned the gun white
for a in ACT.get_all_level_actors():
    n = a.get_actor_label()
    if n.startswith('L_cab'): k = a.point_light_component if isinstance(a, U.PointLight) else a.spot_light_component; print(n, k.get_editor_property('intensity')); k.set_editor_property('use_inverse_squared_falloff', False); k.set_editor_property('light_falloff_exponent', 2.0); k.set_attenuation_radius(560); k.set_intensity(.62); k.set_source_radius(45); k.set_specular_scale(.35)
print(LV.save_current_level(), 'CAB DONE')
