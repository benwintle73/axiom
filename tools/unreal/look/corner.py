# the first street corner, dressed with scanned things (props.py, join.py). Run again: it clears what it put there and starts over
import random; PO = json.load(open('/work/ph3/out/out.json')); PG = '/Game/Street/Props'; RN = random.Random(7)
[ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if a.get_actor_label().startswith('PR_')]; SMS = U.get_editor_subsystem(U.StaticMeshEditorSubsystem); PM = {}; MIC = {}
def ptex(f, srgb, comp=None):
    n = 'T_' + os.path.splitext(os.path.basename(f))[0]; t = U.AssetImportTask(); t.filename = f; t.destination_path = PG + '/Tex'; t.destination_name = n; t.automated = True; t.save = False; t.replace_existing = True
    if not EA.does_asset_exist(f'{PG}/Tex/{n}'):
        AT.import_asset_tasks([t]); a = EA.load_asset(f'{PG}/Tex/{n}'); a.set_editor_property('srgb', srgb); a.set_editor_property('compression_settings', comp or U.TextureCompressionSettings.TC_DEFAULT)
        if comp == U.TextureCompressionSettings.TC_NORMALMAP: a.set_editor_property('flip_green_channel', False)
    return EA.load_asset(f'{PG}/Tex/{n}')
def pmat(m, wet=.55):
    n = 'MI_P_' + m['name'].replace('.', '_')
    if n in MIC: return MIC[n]
    i = EA.load_asset(f'{PG}/{n}') if EA.does_asset_exist(f'{PG}/{n}') else AT.create_asset(n, PG, U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(i, CUR['M2_cut' if m['mode'] == 'MASK' else 'M2_solid']); V = lambda a, v: ME.set_material_instance_scalar_parameter_value(i, a, float(v)); T = lambda a, t: ME.set_material_instance_texture_parameter_value(i, a, t); C = U.TextureCompressionSettings
    if m['a']: T('Base', ptex(m['a'], True, C.TC_BC7))
    if m['n']: T('Normal', ptex(m['n'], False, C.TC_NORMALMAP))
    if m['o']: T('Orm', ptex(m['o'], False, C.TC_MASKS)); V('HasOrm', 1); V('MetalTex', 1); V('Metal', 1)
    ME.set_material_instance_vector_parameter_value(i, 'Tint', U.LinearColor(*m['col'][:3], 1)); V('Wet', wet); V('PudA', .9); ME.update_material_instance(i); MIC[n] = i; return i
def pmesh(n):
    if n in PM: return PM[n]
    k = n.replace('.', '_'); p = f'{PG}/Mesh/{k}'; f = f'/work/ph3/out/{n}.glb'
    has = lambda: [a for a in U.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(p, recursive=True) if str(a.asset_class_path.asset_name) == 'StaticMesh']
    if not has(): t = U.AssetImportTask(); t.filename = f; t.destination_path = p; t.automated = True; t.save = False; t.replace_existing = True; AT.import_asset_tasks([t])
    sm = has()[0].get_asset(); ms = PO[n]['mats']
    if PO[n]['tris'] > 600 and all(m['mode'] != 'MASK' for m in ms): q = sm.get_editor_property('nanite_settings'); q.enabled = True; SMS.set_nanite_settings(sm, q, True)
    for j, s in enumerate(sm.get_editor_property('static_materials')): w = str(s.get_editor_property('material_slot_name')); w = int(w.rsplit('_s', 1)[1]) if '_s' in w and w.rsplit('_s', 1)[1].isdigit() else j; sm.set_material(j, pmat(ms[w]))
    PM[n] = sm; return sm
CNT = [0]
def put(n, x, y, z, yaw=0, s=1, roll=0, pit=0):  # yaw: 0 the front looks along +z, -90 along +x, 180 along -z
    a = ACT.spawn_actor_from_object(pmesh(n), P(x, y, z), U.Rotator(roll=roll, pitch=pit, yaw=yaw)); a.set_actor_label(f'PR_{CNT[0]}_{n}'); CNT[0] += 1; a.set_actor_scale3d(U.Vector(s, s, s)); c = a.static_mesh_component; c.set_mobility(U.ComponentMobility.STATIC); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); return a
W = -18; E = -90  # the back wall, and looking out from it
# back wall: the building's own clutter
put('utility_box_02', W + .26, 0, 20.0, E); put('power_box_01', W + .08, 1.35, 23.35, E); put('fire_alarm', W + .02, 1.5, 22.95, E); put('security_camera_01', W + .3, 3.35, 21.4, E)
for i, y in enumerate((0, 1.95, 3.9)): put('modular_industrial_pipes_01_pipe02', W + .13, y, 19.22, 0)
put('modular_industrial_pipes_01_pipe02', W + .13, 0, 19.5, 0); put('modular_industrial_pipes_01_pipe07', W + .16, 1.95, 19.5, 0)
# rubbish in the corner by the south wall
put('metal_trash_can_b', W + .75, 0, 27.0, -60); put('metal_trash_can_a', W + 2.0, 0, 27.2, 175)
for x, z, q, l in ((.5, 26.2, 20, 0), (.95, 25.75, 110, 0), (1.35, 26.45, 200, 0), (.55, 25.5, 300, 6), (1.55, 25.95, 75, -5), (2.75, 27.3, 15, 0), (3.2, 27.05, 140, 0)): put('trashbag', W + x, 0, z, q, 1.12 + RN.random() * .25, l)
put('trashbag', W + .85, .5, 26.0, 250, 1.15, 14); put('cardboard_box_01', W + 3.75, 0, 27.3, 12, 1.25); put('cardboard_box_01', W + 3.72, .42, 27.32, 34, 1.1); put('cardboard_box_01', W + 4.3, 0, 27.15, 70, 1.15, 0, 0)
put('hand_truck', W + .55, 0, 24.75, E - 8); put('plastic_crate_02', W + .5, 0, 23.9, 4); put('plastic_crate_02', W + .52, .25, 23.92, -6); put('plastic_crate_01', W + .5, .5, 23.9, 80); put('old_tyre', W + .3, 0, 22.9, E, 1.05, 0, 0)
# the greengrocer's front
SX = -15.2
put('standing_chalkboard_01', SX + 1.05, 0, 18.3, E + 24); put('wooden_crate_02', SX + .4, 0, 14.0, 0); put('plastic_crate_03', SX + .3, .46, 13.7, 86); put('plastic_crate_03', SX + .3, .46, 14.25, 94); put('plastic_crate_02', SX + .36, 0, 15.1, 90); put('plastic_crate_02', SX + .34, .25, 15.12, 97); put('compost_bags_leaning', SX + .45, 0, 16.1, E); put('compost_bags_floorstacked', SX + 1.0, 0, 16.75, 30)
put('potted_plant_02', SX + .5, 0, 12.95, 40); put('potted_plant_04', SX + .3, .46, 14.52, 10)
# the kerb and the road
put('fire_hydrant_b', -10.9, 0, 17.2, E); put('WetFloorSign_01', -9.75, 0, 27.0, 150); put('vintage_suitcase_a', -6.7, .11, 26.35, 30, 1, 0, 0).set_actor_rotation(U.Rotator(roll=-90, pitch=0, yaw=35), False); put('old_tyre', -8.1, .08, 19.3, 0).set_actor_rotation(U.Rotator(roll=88, pitch=0, yaw=20), False)
for i in range(16):
    k = RN.choice(('can_rusted', 'can_rusted', 'can_rusted')); a = put(k, RN.uniform(-17.2, -7), .055, RN.uniform(13, 27), 0, RN.uniform(.75, 1)); a.set_actor_rotation(U.Rotator(roll=90, pitch=0, yaw=RN.uniform(0, 360)), False)
for i in range(9): put('dry_branches_medium_01_' + 'abc'[i % 3], RN.uniform(-14.5, -9.2), .0, RN.uniform(22.4, 27), RN.uniform(0, 360), RN.uniform(.45, .9))
# inside the two bare shop windows
for z in (19.75, 20.9): put('wooden_display_shelves_01', W - 1.7, .12, z, 90, 1.15)
for x, y, z in ((-1.65, .3, 19.6), (-1.65, .3, 20.8), (-1.65, .78, 19.9), (-1.65, .78, 20.7), (-1.65, 1.26, 19.75), (-1.65, 1.26, 21.0)): put(RN.choice(('plastic_crate_03', 'cardboard_box_01', 'potted_plant_04')), W + x, y, z, RN.uniform(70, 110), .8)
put('cardboard_box_01', W - .8, .12, 20.3, 25, 1.2); put('cardboard_box_01', W - .75, .12, 21.2, 70, 1.1)
# overhead
put('exterior_aircon_unit_b', W + .24, 3.05, 25.9, E, 1.05); put('fire_escape', W + .85, 5.3, 23.4, E)
print('CORNER', CNT[0], len(PM), LV.save_current_level(), EA.save_directory(PG, only_if_is_dirty=True), 'CORNER DONE')
