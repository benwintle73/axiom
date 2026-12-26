"""Runs inside the Unreal editor (UnrealEditor-Cmd project.uproject -run=pythonscript -script=build_ue.py). Reads pack/, makes textures, materials, meshes and the level /Game/Street/Avenue.
glTF metres (x, y up, z) -> Unreal centimetres (x, z, y): the same rule the importer uses, so lamps and pieces agree. Checked first on one piece (see check_axes)."""
import unreal as U, json, os, math
PACK = os.environ.get('PACK', '/work/pack'); S = json.load(open(PACK + '/scene.json')); AT = U.AssetToolsHelpers.get_asset_tools(); EA = U.EditorAssetLibrary; ME = U.MaterialEditingLibrary; ACT = U.get_editor_subsystem(U.EditorActorSubsystem); LV = U.get_editor_subsystem(U.LevelEditorSubsystem)
P = lambda x, y, z: U.Vector(x * 100, z * 100, y * 100); CH = S.get('chapter', 1); MAP = '/Game/Street/Avenue' if CH == 1 else '/Game/Street/Hospital'
def imp(files, dest, **o):
    ts = []
    for f in files:
        t = U.AssetImportTask(); t.filename = f; t.destination_path = dest; t.automated = True; t.save = False; t.replace_existing = True; ts.append(t)
    AT.import_asset_tasks(ts); return ts
# ---- textures
imp([f'{PACK}/tex/{n}.png' for n in S['tex']], '/Game/Street/Tex')
for n, ch in S['tex'].items():
    t = EA.load_asset(f'/Game/Street/Tex/{n}')
    if not t: print('MISSING TEX', n); continue
    if ch == 'normalMap': t.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property('srgb', False); t.set_editor_property('flip_green_channel', True)  # three.js is OpenGL style, Unreal DirectX
    elif ch in ('roughnessMap', 'metalnessMap', 'aoMap'): t.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_MASKS); t.set_editor_property('srgb', False)
# ---- master materials. kind: solid | cut (alpha test) | glass | decal
def node(m, c, x, y, **p):
    e = ME.create_material_expression(m, c, x, y)
    for k, v in p.items(): e.set_editor_property(k, v)
    return e
def link(a, ao, b, bi):  # pins go by the names the engine shows, so match loosely and say what there is when nothing fits
    if ME.connect_material_expressions(a, ao, b, bi) or (ao == 'RGB' and ME.connect_material_expressions(a, '', b, bi)): return
    ins = [str(q) for q in ME.get_material_expression_input_names(b)]; c = [q for q in ins if bi and bi.lower() in q.lower()] or ins[:1]
    if any(ME.connect_material_expressions(a, o, b, q) for q in c for o in (ao, '')): print('PIN', b.get_name(), bi, '->', c); return
    raise AssertionError((a.get_name(), ao, b.get_name(), bi, ins))
def mul(m, a, ao, b, bo, x, y): e = node(m, U.MaterialExpressionMultiply, x, y); link(a, ao, e, 'A'); link(b, bo, e, 'B'); return e
WHITE, FLAT = '/Engine/EngineResources/WhiteSquareTexture', '/Engine/EngineMaterials/FlatNormal'
def master(name, kind):
    m = AT.create_asset(name, '/Game/Street/Mat', U.Material, U.MaterialFactoryNew()); MP = U.MaterialProperty; ST = U.MaterialSamplerType
    tex = lambda n, d, st, y: node(m, U.MaterialExpressionTextureSampleParameter2D, -1500, y, parameter_name=n, texture=U.load_asset(d), sampler_type=st)
    sc = lambda n, v, y: node(m, U.MaterialExpressionScalarParameter, -1500, y, parameter_name=n, default_value=v); vec = lambda n, v, y: node(m, U.MaterialExpressionVectorParameter, -1500, y, parameter_name=n, default_value=U.LinearColor(*v))
    base = tex('Base', WHITE, ST.SAMPLERTYPE_COLOR, -600); tint = vec('Tint', (1, 1, 1, 1), -300); vc = node(m, U.MaterialExpressionVertexColor, -1500, -150)
    col = mul(m, mul(m, base, 'RGB', tint, 'RGB', -1200, -500), '', vc, 'RGB', -1000, -450)
    if kind == 'glass':
        m.set_editor_property('blend_mode', U.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        ME.connect_material_property(col, '', MP.MP_BASE_COLOR); ME.connect_material_property(sc('Rough', .05, 300), '', MP.MP_ROUGHNESS); ME.connect_material_property(sc('Opacity', .25, 400), '', MP.MP_OPACITY); ME.recompile_material(m); return m
    orm = tex('Orm', WHITE, ST.SAMPLERTYPE_LINEAR_COLOR, 100); rough = mul(m, orm, 'G', sc('Rough', 1, 350), '', -1200, 200); metal = mul(m, orm, 'B', sc('Metal', 0, 450), '', -1200, 350)
    nrm = tex('Normal', FLAT, ST.SAMPLERTYPE_NORMAL, 600); emi = tex('Glow', WHITE, ST.SAMPLERTYPE_COLOR, 850); em = mul(m, mul(m, emi, 'RGB', vec('GlowTint', (0, 0, 0, 1), 1100), 'RGB', -1200, 900), '', sc('GlowPower', 1, 1250), '', -1000, 950)
    # rain: `Wet` darkens and polishes whatever faces up; a slow world noise gathers it into puddles that are flat as glass
    wp = node(m, U.MaterialExpressionWorldPosition, -1500, 1500); noi = node(m, U.MaterialExpressionNoise, -1200, 1500, scale=.0035, levels=4, output_min=0, output_max=1); link(wp, '', noi, 'Position'); up = node(m, U.MaterialExpressionVertexNormalWS, -1200, 1700); z = node(m, U.MaterialExpressionComponentMask, -1000, 1700, r=False, g=False, b=True, a=False); link(up, '', z, ''); sat = node(m, U.MaterialExpressionSaturate, -850, 1700); link(z, '', sat, '')
    pud = node(m, U.MaterialExpressionSmoothStep, -900, 1500); a, b = sc('PuddleFrom', .5, 1600), sc('PuddleTo', .58, 1650); link(a, '', pud, 'Min'); link(b, '', pud, 'Max'); link(noi, '', pud, 'Value'); wet = mul(m, mul(m, pud, '', sat, '', -700, 1550), '', sc('Wet', 0, 1750), '', -550, 1550)
    def lerp(x, xo, v, y): e = node(m, U.MaterialExpressionLinearInterpolate, -350, y); link(x, xo, e, 'A'); link(v, '', e, 'B'); link(wet, '', e, 'Alpha'); return e
    dark = node(m, U.MaterialExpressionMultiply, -600, -350, const_b=.42); link(col, '', dark, 'A'); flat = node(m, U.MaterialExpressionConstant3Vector, -600, 700, constant=U.LinearColor(0, 0, 1, 1)); sm = node(m, U.MaterialExpressionConstant, -600, 300, r=.03)
    ME.connect_material_property(lerp(col, '', dark, -400), '', MP.MP_BASE_COLOR); ME.connect_material_property(lerp(rough, '', sm, 200), '', MP.MP_ROUGHNESS); ME.connect_material_property(metal, '', MP.MP_METALLIC); ME.connect_material_property(lerp(nrm, 'RGB', flat, 600), '', MP.MP_NORMAL); ME.connect_material_property(em, '', MP.MP_EMISSIVE_COLOR)
    if kind == 'cut': m.set_editor_property('blend_mode', U.BlendMode.BLEND_MASKED); m.set_editor_property('two_sided', True); ME.connect_material_property(base, 'A', MP.MP_OPACITY_MASK)
    if kind == 'decal': m.set_editor_property('blend_mode', U.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); ME.connect_material_property(mul(m, base, 'A', vc, 'A', -600, -650), '', MP.MP_OPACITY)
    m.set_editor_property('used_with_nanite', True); ME.recompile_material(m); return m
MM = {k: master('M_' + k, k) for k in ('solid', 'cut', 'glass', 'decal')}; MI = {}
WETNESS = {'city_road': 1, 'city_pave': .8, 'city_march': .0}
for q in S['mats']:
    kind = 'glass' if 'glass' in q['name'] and q['transparent'] else 'decal' if q['transparent'] else 'cut' if q['alphaTest'] else 'solid'; i = AT.create_asset('MI_' + q['name'], '/Game/Street/Mat', U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(i, MM[kind]); MI[q['name']] = i
    T = lambda p, k: q.get('tex', {}).get(k) and q['tex'][k][0] and ME.set_material_instance_texture_parameter_value(i, p, EA.load_asset('/Game/Street/Tex/' + q['tex'][k][0])); T('Base', 'map'); T('Normal', 'normalMap'); T('Orm', 'roughnessMap'); T('Glow', 'emissiveMap')
    V = lambda p, v: ME.set_material_instance_scalar_parameter_value(i, p, float(v)); C = lambda p, c: ME.set_material_instance_vector_parameter_value(i, p, U.LinearColor(*[float(v) for v in c], 1)); C('Tint', q['color']); V('Rough', q.get('rough', 1)); V('Metal', q.get('metal', 0))
    if q.get('emissive') and max(q['emissive']) > 0: C('GlowTint', q['emissive']); V('GlowPower', (q['ei'] or 1) * 6)
    if kind == 'glass': V('Opacity', .22)
    for k, w in WETNESS.items():
        if q['name'].startswith(k): V('Wet', w)
    ME.update_material_instance(i)
# ---- pieces
LV.new_level(MAP); imp([f"{PACK}/mesh/{p['file']}.glb" for p in S['pieces']], '/Game/Street/Mesh')
found = {}; [found.setdefault(a.asset_name.__str__(), a) for a in U.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Street/Mesh', recursive=True) if str(a.asset_class_path.asset_name) == 'StaticMesh']
def check_axes(sm, p):
    b = sm.get_bounding_box(); want = [p['min'][0] * 100, p['min'][2] * 100, p['min'][1] * 100]; got = [b.min.x, b.min.y, b.min.z]; bad = max(abs(a - c) for a, c in zip(want, got)); print('AXES', p['file'], 'want', want, 'got', got, 'OK' if bad < 5 else 'WRONG'); return bad < 5
SM = U.get_editor_subsystem(U.StaticMeshEditorSubsystem); ok = None
for p in S['pieces']:
    a = found.get(p['file'])
    if not a: print('MISSING MESH', p['file']); continue
    sm = a.get_asset(); ok = check_axes(sm, p) if ok is None else ok; q = next(m for m in S['mats'] if m['name'] == p['mat'])
    if not q['transparent'] and p['tris'] > 300: n = sm.get_editor_property('nanite_settings'); n.enabled = True; SM.set_nanite_settings(sm, n, True)
    sm.set_material(0, MI[p['mat']]); act = ACT.spawn_actor_from_object(sm, U.Vector(0, 0, 0)); act.set_actor_label(p['file']); act.static_mesh_component.set_mobility(U.ComponentMobility.STATIC)
# ---- lamps: candela in the game, candela here
def col(h): return U.Color(int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16), 255)
TY = {'moon': (0, 21), 'fire': (60, 88), 'screen': (120, 78), 'search': (9000, 5.2), 'strip': (26, 74), 'work': (95, 50), 'shaft': (260, 17), 'glow': (6, 89), 'wall': (34, 80), 'flood': (420, 58)}
for l in S['lights'] if CH == 1 else ():
    a, t = P(*l['p']), P(*l['t']); rot = U.MathLibrary.find_look_at_rotation(a, t); I, o = TY[l['type']]; I = l.get('I', I); o = l.get('o', o)
    if l['type'] == 'moon': A = ACT.spawn_actor_from_class(U.DirectionalLight, a, rot); c = A.light_component; c.set_intensity(3.2); c.set_editor_property('light_source_angle', .6)
    elif l['type'] == 'fire': A = ACT.spawn_actor_from_class(U.PointLight, a, rot); c = A.point_light_component; c.set_editor_property('intensity_units', U.LightUnits.CANDELAS); c.set_intensity(I * 4); c.set_attenuation_radius(l.get('r', 24) * 100); c.set_source_radius(40)
    else: A = ACT.spawn_actor_from_class(U.SpotLight, a, rot); c = A.spot_light_component; c.set_editor_property('intensity_units', U.LightUnits.CANDELAS); c.set_intensity(I * 4); c.set_outer_cone_angle(min(o, 80)); c.set_inner_cone_angle(l.get('i', o * .6)); c.set_attenuation_radius(l.get('r', 30) * 100); c.set_source_radius(20)
    c.set_mobility(U.ComponentMobility.MOVABLE); c.set_light_color(U.LinearColor(*[(int(l['color'][i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])); c.set_editor_property('volumetric_scattering_intensity', 2.0); A.set_actor_label('L_' + l['id'])
for l in S['lights'] if CH != 1 else (): # the other chapters send every number of a lamp (lights.mjs), so nothing is looked up here
    a = P(*l['p']); A = ACT.spawn_actor_from_class(U.SpotLight, a, U.MathLibrary.find_look_at_rotation(a, a + P(*l['dir']))); c = A.spot_light_component; deg = lambda k: math.degrees(math.acos(max(-1, min(1, l[k])))); c.set_editor_property('intensity_units', U.LightUnits.CANDELAS); c.set_intensity(l['I'] * 4); c.set_outer_cone_angle(min(deg('cosO'), 80)); c.set_inner_cone_angle(min(deg('cosI'), 79)); c.set_attenuation_radius(l['range'] * 100); c.set_source_radius(max(l['rad'] * 100, 3))
    c.set_mobility(U.ComponentMobility.MOVABLE); c.set_light_color(U.LinearColor(*l['color'])); c.set_editor_property('volumetric_scattering_intensity', l['vol']); A.set_actor_label('L_' + l['id'])
sky = ACT.spawn_actor_from_class(U.SkyLight, U.Vector(0, 0, 3000)); sky.light_component.set_mobility(U.ComponentMobility.MOVABLE); sky.light_component.set_editor_property('real_time_capture', True); sky.light_component.set_intensity(.6); ACT.spawn_actor_from_class(U.SkyAtmosphere, U.Vector(0, 0, 0))
fog = ACT.spawn_actor_from_class(U.ExponentialHeightFog, U.Vector(0, 0, 0)); f = fog.component; f.set_fog_density(.035); f.set_fog_height_falloff(.06); f.set_volumetric_fog(True); f.set_editor_property('volumetric_fog_scattering_distribution', .55); f.set_editor_property('volumetric_fog_distance', 12000)
pp = ACT.spawn_actor_from_class(U.PostProcessVolume, U.Vector(0, 0, 0)); pp.set_editor_property('unbound', True); s = pp.get_editor_property('settings')
for k, v in dict(dynamic_global_illumination_method=U.DynamicGlobalIlluminationMethod.LUMEN, reflection_method=U.ReflectionMethod.LUMEN, auto_exposure_method=U.AutoExposureMethod.AEM_MANUAL, auto_exposure_bias=9.0, bloom_intensity=.55, vignette_intensity=.35, lumen_scene_lighting_quality=2.0, lumen_final_gather_quality=2.0, lumen_reflection_quality=2.0).items(): s.set_editor_property('override_' + k, True); s.set_editor_property(k, v)
pp.set_editor_property('settings', s)
for n, e, y, pit, fov in (('avenue', (0, 1.7, 16), 0, 2, 78), ('lobby', (4.6, 1.7, 39.6), 60, 0, 78), ('gate', (3, 1.7, -20), 5, 6, 70), ('kerb', (-8, .8, 14), -28, 4, 60)) if CH == 1 else (): # yaw as in the game: 0 looks down -z, positive turns left
    d = math.radians(y); tgt = P(e[0] - math.sin(d) * 10, e[1] + math.tan(math.radians(pit)) * 10, e[2] - math.cos(d) * 10); C_ = ACT.spawn_actor_from_class(U.CineCameraActor, P(*e), U.MathLibrary.find_look_at_rotation(P(*e), tgt)); C_.set_actor_label('CAM_' + n); C_.camera_component.set_editor_property('current_focal_length', 36 / (2 * math.tan(math.radians(fov * 1.35) / 2))); C_.camera_component.set_editor_property('current_aperture', 8.0)
LV.save_current_level(); EA.save_directory('/Game/Street', only_if_is_dirty=False); print('BUILD DONE', len(S['pieces']))
