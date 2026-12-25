FIRE = EA.load_asset('/NiagaraFluids/Templates/Gas/3D/Systems/Grid3D_Gas_Fire'); print('FIRE', FIRE); print(FIRE.get_editor_property('fixed_bounds') if FIRE else '')
[ACT.destroy_actor(a) for a in actors('FX_')]
for l in [l for l in S['lights'] if l['type'] == 'fire'][:2]:
    a = ACT.spawn_actor_from_object(FIRE, P(l['p'][0], 0.3, l['p'][2])); a.set_actor_label('FX_' + l['id']); c = a.get_component_by_class(U.NiagaraComponent); c.activate(True); print(l['id'], l['p'], a.get_actor_bounds(False))
look('avenue', (0, 1.7, 26), 0, 3); look('fire', (-1.5, 1.7, 27.5), 40, 2, 70); snap('avenue fire', 14)
