import glob
ts = []
for f in glob.glob('/work/pack/mesh/bot_*'):
    t = U.AssetImportTask(); t.filename = f; t.destination_path = '/Game/Street/Bots'; t.automated = True; t.save = False; t.replace_existing = True; ts.append(t)
AT.import_asset_tasks(ts); BM = {}
for t in ts:
    n = os.path.basename(t.filename)[:-4]; ms = [EA.load_asset(p) for p in t.imported_object_paths]; ms = [m for m in ms if isinstance(m, U.StaticMesh)]; BM[n.split('__')[0].split('_')[-1]] = ms[0] if ms else None
OLD = {a.get_actor_label().split('__')[0].split('_')[-1]: a.static_mesh_component.get_material(0) for a in actors('bot_')}; print({k: (v and v.get_name(), OLD.get(k) and OLD[k].get_name()) for k, v in BM.items()})
BOT = dict(sentinel=(('0', '1', '2'), (-4.95, 18.6)), scout=(('3', '4'), (3.75, 17.75)), hunter=(('8', '9'), (5.45, 17.05)))
def bot(kind, x, z, yaw=0, y=0):
    ids, (x0, z0) = BOT[kind]; r = math.radians(yaw); c0 = P(x0, 0, z0)
    for i in ids:
        b = ACT.spawn_actor_from_object(BM[i], U.Vector(0, 0, 0)); b.set_actor_label('B_' + kind); k = b.static_mesh_component; k.set_mobility(U.ComponentMobility.MOVABLE); OLD.get(i) and k.set_material(0, OLD[i]); b.set_actor_rotation(U.Rotator(roll=0, pitch=0, yaw=yaw), False); b.set_actor_location(U.Vector(x * 100 - (c0.x * math.cos(r) - c0.y * math.sin(r)), z * 100 - (c0.x * math.sin(r) + c0.y * math.cos(r)), y * 100), False, False)
[ACT.destroy_actor(a) for a in actors('B_') + actors('bot_')]
bot('sentinel', -1.2, -30, 0); bot('sentinel', 3, -34, 20); bot('hunter', .9, -29, -10); bot('scout', -3.4, -31, 0, .6)
bot('sentinel', 1.3, -107, 0); bot('sentinel', 4.2, -112, -20); bot('hunter', -2.4, -106.5, 12); bot('sentinel', -5.5, -113, 16); bot('scout', 3.4, -108, 0, .8)
fg = EA.load_asset(next(p for p in EA.list_assets('/NiagaraFluids', True) if 'MI_3DGas_Base.' in p)); print(ME.get_material_instance_scalar_parameter_value(fg, 'FireGain')); ME.set_material_instance_scalar_parameter_value(fg, 'FireGain', .014)
for a in actors('FX_'): a.set_actor_scale3d(U.Vector(2, 2, 1.25))
for a in actors('SMK_'): a.destroy_actor()
for l in FIRES:
    if l['zone'] in ('avenue', 'plaza'): x, y, z = l['p']; smoke(l['id'], (x + 3.4, y + .8, z), 13, 24)
dd = next((e for e in [ME.get_material_property_input_node(m, MP.MP_OPACITY)] if e), None)
for e in ME.get_inputs_for_material_expression(m, dd): e and isinstance(e, U.MaterialExpressionScalarParameter) and (e.set_editor_property('default_value', .018), print('dens'))
ME.recompile_material(m); cc('fx.Niagara.DebugDraw.Enabled 0'); ACT.set_selected_level_actors([])
rain((1.6, 1.6, -23.6)); look('north', (1.6, 1.6, -23.6), 0, 5, 66); look('avenue', (6.2, 1.7, 11), 14, 6, 72); snap('north avenue plaza', 14)
