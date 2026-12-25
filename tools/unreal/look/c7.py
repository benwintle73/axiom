LV.editor_set_game_view(True); FIRE = EA.load_asset('/NiagaraFluids/Templates/Gas/3D/Systems/Grid3D_Gas_Fire'); SMOKE = EA.load_asset('/NiagaraFluids/Templates/Gas/3D/Systems/Grid3D_Gas_Smoke')
[ACT.destroy_actor(a) for a in actors('FX_')]; [ACT.destroy_actor(a) for a in actors('FX_')]; 
def fx(sys, n, p, s, sz=None):
    a = ACT.spawn_actor_from_object(sys, P(*p)); a.set_actor_label('FX_' + n); a.set_actor_scale3d(U.Vector(s, s, sz or s)); a.get_component_by_class(U.NiagaraComponent).activate(True); return a
for l in [l for l in S['lights'] if l['type'] == 'fire']:
    x, y, z = l['p']; print(l['id'], l['p']); fx(FIRE, l['id'], (x, max(.3, y - 2.3), z), 1.7)
for a in actors('L_'):
    k = a.light_component if isinstance(a, U.DirectionalLight) else a.point_light_component if isinstance(a, U.PointLight) else a.spot_light_component
    if 'Search' in a.get_actor_label(): k.set_editor_property('volumetric_scattering_intensity', .02); print('search', a.get_actor_location(), k.get_editor_property('intensity'))
    if 'Fire' in a.get_actor_label(): k.set_editor_property('volumetric_scattering_intensity', .06); k.set_source_radius(60)
    if 'moon' in a.get_actor_label().lower(): k.set_intensity(2.4)
[a.light_component.set_intensity(1.7) for a in ACT.get_all_level_actors() if isinstance(a, U.SkyLight)]
look('avenue', (3.2, 1.7, 29), 8, 5, 74); look('fire', (-1.5, 1.7, 27.5), 40, 4, 74); look('kerb', (7.6, 1.1, 6), 16, 6, 70); look('north', (0, 1.7, -8), 0, 6, 74); snap('avenue', 14)
