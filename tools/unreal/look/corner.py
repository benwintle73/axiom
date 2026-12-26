# the first street corner, dressed with scanned things (props.py, join.py). Run again: it clears what it put there and starts over
import random; PO = json.load(open('/work/ph3/out/out.json')); PG = '/Game/Street/Props'; RN = random.Random(7)
[ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if a.get_actor_label().startswith('PR_')]; SMS = U.get_editor_subsystem(U.StaticMeshEditorSubsystem); PM = {}; MIC = {}; GLOW = [m['name'] for m in PO['industrial_wall_lamp']['mats'] if m['mode'] == 'BLEND']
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
    LAMP = m['name'] in GLOW; T('Glow', EA.load_asset('/Engine/EngineResources/WhiteSquareTexture')) if LAMP else 0; (ME.set_material_instance_vector_parameter_value(i, 'GlowTint', U.LinearColor(1, .62, .3, 1)), V('GlowPower', 9)) if LAMP else 0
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
put('utility_box_02', W + .26, 0, 20.0, E); put('power_box_01', W + .08, 1.35, 23.35, E); put('fire_alarm', W + .02, 1.5, 23.75, E); put('security_camera_01', W + .3, 3.35, 21.4, E)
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
# overhead
put('exterior_aircon_unit_b', W + .24, 3.05, 25.9, E, 1.05); put('fire_escape', W + .85, 5.3, 23.4, E)
# --- the rest of the avenue: small groups against the walls, thin enough to walk past
def wall(side, z): return (-15.2 if z > 8.6 or -35.6 < z < -25.6 else -18) if side < 0 else (15.2 if -2.6 < z < 9 or -40.6 < z < -32.6 else 18)
def at(side, z): # things placed by their distance off the wall, facing the street
    w = wall(side, z); d = -side; return lambda n, off, y=0, dz=0, turn=0, s=1, roll=0: put(n, w + d * off, y, z + dz, (-90 if side < 0 else 90) + turn, s, roll)
def rubbish(side, z):
    g = at(side, z); g(RN.choice(('metal_trash_can_a', 'metal_trash_can_b')), .36, 0, -.95, RN.uniform(-20, 20))
    for o, dz, y in ((.42, -.2, 0), (.38, .4, 0), (.95, .1, 0), (.45, 1.05, 0), (.5, .15, .46)): g('trashbag', o, y, dz, RN.uniform(0, 360), RN.uniform(1.1, 1.35), RN.uniform(-6, 6))
    g('cardboard_box_01', .4, 0, 1.7, RN.uniform(60, 110), 1.2)
def crates(side, z):
    g = at(side, z); g('wooden_crate_02', .36, 0, 0, 90); g('plastic_crate_03', .3, .46, -.25, 4); g('plastic_crate_02', .36, 0, 1.0, 5); g('plastic_crate_02', .35, .25, 1.02, -5); g('plastic_crate_01', .36, .5, 1.0, 84); g('potted_plant_04', .3, .46, .3, 30)
def boxes(side, z):
    g = at(side, z); g('cardboard_box_01', .36, 0, 0, 82, 1.3); g('cardboard_box_01', .36, .445, .03, 100, 1.1); g('cardboard_box_01', .4, 0, .75, 20, 1.2); g('hand_truck', .5, 0, -.8, -6)
def barrels(side, z):
    g = at(side, z); g('barrel_03', .4, 0, 0, 30); g('Barrel_01', .42, 0, .72, 200); g('old_tyre', .2, 0, 1.4, 0, 1.05); g('cement_bag', .5, 0, -.9, 80); g('cement_bag', .48, .17, -.88, 96)
def plants(side, z):
    g = at(side, z); g('potted_plant_02', .5, 0, -.6, 40); g('potted_plant_02', .48, 0, .75, 190, .85); g('potted_plant_04', .3, 0, .1, 0, 1.3)
def chairs(side, z):
    g = at(side, z); g('plastic_monobloc_chair_01', .45, 0, 0, 8); g('plastic_monobloc_chair_01', .47, .11, .01, 11); g('plastic_monobloc_chair_01', .6, 0, .95, -35)
def box(side, z):
    g = at(side, z); g('utility_box_01', .24)
for f, side, z in ((rubbish, -1, 7.2), (plants, -1, 1.2), (boxes, -1, -11.6), (barrels, -1, -21.6), (rubbish, -1, -24.2), (plants, -1, -31.6), (crates, -1, -37.2), (rubbish, -1, -43.2),
                   (box, 1, 7.6), (plants, 1, 4.6), (crates, 1, .6), (rubbish, 1, -4.6), (chairs, 1, -9.0), (barrels, 1, -13.5), (boxes, 1, -18.4), (crates, 1, -23.0), (rubbish, 1, -26.6), (boxes, 1, -36.4), (chairs, 1, -42.6)): f(side, z)
at(-1, -28.6)('standing_chalkboard_01', 1.05, 0, 0, 22); at(1, 2.4)('standing_chalkboard_01', 1.05, 0, 0, -20); at(-1, -33.6)('painted_wooden_bench', .3); at(1, -39.4)('painted_wooden_bench', .3); at(1, -20.6)('painted_wooden_bench', .3)
put('fire_hydrant_b', 10.9, 0, -6.2, 90); put('fire_hydrant_b', -10.9, 0, -28.4, E); put('wheelchair_01', 10.9, 0, -24.4, 150)
def lie(n, x, z, y=.055, s=1): put(n, x, y, z, 0, s).set_actor_rotation(U.Rotator(roll=90, pitch=0, yaw=RN.uniform(0, 360)), False)
for i in range(54):
    x = RN.choice((-1, 1)) * RN.uniform(6.5, 16.5 if i % 2 else 11); lie(RN.choice(('can_rusted', 'can_rusted', 'plastic_bottle_gallon', 'wine_bottles_01_burgundy')) if i % 6 else 'can_rusted', x, RN.uniform(-44, 11), .05, RN.uniform(.7, 1))
for i in range(30): put('dry_branches_medium_01_' + 'abc'[i % 3], RN.choice((-1, 1)) * RN.uniform(9.3, 14.5), 0, RN.uniform(-44, 11), RN.uniform(0, 360), RN.uniform(.4, .9))
# wall lamps that work: on the bare piers and on the bands over the windows; the last number 0 = the lamp is already there, it only lacked light
for side, z, y, own in ((-1, -37.1, 2.75, 1), (-1, -44, 3.72, 1), (-1, -16.2, 2.75, 0), (-1, -25.0, 2.75, 0), (1, -6.05, 2.75, 1), (1, -10.5, 2.75, 0), (1, -19.5, 2.75, 0), (1, -23.8, 2.75, 1), (1, -43.6, 3.72, 1)):
    g = at(side, z); g('industrial_wall_lamp', .5 if y < 3 else .3, y) if own else 0; w = wall(side, z) - side * (.95 if y < 3 else .75); a = ACT.spawn_actor_from_class(U.SpotLight, P(w, y - .03, z), U.Rotator(roll=0, pitch=-72, yaw=0 if side < 0 else 180)); a.set_actor_label(f'PR_lamp_{side}_{z}')
    c = a.spot_light_component; c.set_mobility(U.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity_units', U.LightUnits.CANDELAS); c.set_intensity(46); c.set_light_color(U.LinearColor(1, .66, .36, 1)); c.set_outer_cone_angle(74); c.set_inner_cone_angle(30); c.set_attenuation_radius(1100); c.set_source_radius(6); c.set_editor_property('volumetric_scattering_intensity', .6)
for a in actors('L_avShop'): a.set_actor_location(P(-13, 2.4, -30.5), False, False); lc(a).set_intensity(110) # the shop fire stood a hand from the wall and burnt it white
print('CORNER', CNT[0], len(PM), LV.save_current_level(), EA.save_directory(PG, only_if_is_dirty=True), 'CORNER DONE')
