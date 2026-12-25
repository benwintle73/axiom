# after whole.py: what the later looks settled on, without the stand-in machines, fires and rain of the stills
for a in actors('in_craze'): a.static_mesh_component.set_material(0, CUR['M_CGlass']); a.static_mesh_component.set_editor_property('disallow_nanite', True); a.static_mesh_component.set_cast_shadow(False)
def eye(n, z0, z1, bias):
    [ACT.destroy_actor(a) for a in actors('PP_' + n)]; a = ACT.spawn_actor_from_class(U.PostProcessVolume, P(0, 6, (z0 + z1) / 2)); a.set_actor_label('PP_' + n); a.set_actor_scale3d(U.Vector(22, abs(z1 - z0) / 2, 8)); a.set_editor_property('priority', 5); a.set_editor_property('blend_radius', 200); s2 = a.get_editor_property('settings'); s2.set_editor_property('override_auto_exposure_bias', True); s2.set_editor_property('auto_exposure_bias', bias); a.set_editor_property('settings', s2)
eye('arcade', -98, -51, 1.9); eye('metro', -191, -151, 2.0); eye('platform', -223, -191, 2.4); eye('lobby', 28.5, 42, 2.1)
for a in actors('L_'):
    l = LT[a.get_actor_label()]; k = lc(a)
    if l['type'] == 'fire': k.set_source_radius(4); k.set_soft_source_radius(60)
    if l['zone'] in ('metro', 'platform') and l['type'] != 'moon': k.set_intensity(l.get('I', 40) * (2.2 if l['zone'] == 'platform' else 1 if l['color'].lower().startswith('#ff2') else 4))
    if l['id'] == 'arGate': k.set_intensity(l['I'] * 1.3) # the alarm over the shutter: it cooked the gun
    if l['id'].startswith('cab'): k.set_editor_property('use_inverse_squared_falloff', False); k.set_editor_property('light_falloff_exponent', 2.0); k.set_attenuation_radius(560); k.set_intensity(2.4); k.set_outer_cone_angle(80); k.set_inner_cone_angle(77); k.set_source_radius(45); k.set_specular_scale(.35) # low ceilings: an even falloff, or the gun burns white under dark walls
    if l['id'] == 'pfRadio': k.set_intensity(60); k.set_source_radius(35)
print(LV.save_current_level(), EA.save_directory('/Game/Street', only_if_is_dirty=True), 'FINAL DONE')
