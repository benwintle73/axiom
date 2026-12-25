# sky picture, sky light, exposure, window rooms
def tex(f, name, srgb, wrap=True):
    t = U.AssetImportTask(); t.filename = f; t.destination_path = '/Game/Street/Tex'; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False; AT.import_asset_tasks([t]); a = EA.load_asset('/Game/Street/Tex/' + name); print(name, type(a).__name__, t.imported_object_paths)
    if isinstance(a, U.Texture2D): a.set_editor_property('srgb', srgb); a.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_DEFAULT if srgb else U.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP)
    return a
for n, s in (('rooms', True), ('shatter', False), ('noise', False), ('roomsz', False)): tex(f'/work/send/x_{n}.png', 'x_' + n, s)
SKY = tex('/work/the_sky_is_on_fire.hdr', 'x_sky', False)
def node(m, c, x, y, **p):
    e = ME.create_material_expression(m, c, x, y); [e.set_editor_property(k, v) for k, v in p.items()]; return e
def link(a, ao, b, bi):
    if ME.connect_material_expressions(a, ao, b, bi): return
    ins = [str(q) for q in ME.get_material_expression_input_names(b)]; c = [q for q in ins if bi and bi.lower() in q.lower()] or ins[:1]
    if any(ME.connect_material_expressions(a, o, b, q) for q in c for o in (ao, '')): return
    print('NOPIN', a.get_name(), ao, b.get_name(), bi, ins)
CUR = {}
def fresh(n):
    k = 0  # never delete a material that is in use: the engine then rebuilds everything that hung on it
    while EA.does_asset_exist(f'/Game/Street/Mat/{n}_v{k}'): k += 1
    a = AT.create_asset(f'{n}_v{k}', '/Game/Street/Mat', U.Material, U.MaterialFactoryNew()); CUR[n] = a; return a
def custom(m, code, ins, out=U.CustomMaterialOutputType.CMOT_FLOAT3, more=(), x=-300, y=0):
    e = node(m, U.MaterialExpressionCustom, x, y, code=code, output_type=out, description='c'); L = []
    for n in ins: i = U.CustomInput(); i.set_editor_property('input_name', n); L.append(i)
    e.set_editor_property('inputs', L)
    if more: O = []; [(lambda o: (o.set_editor_property('output_name', n), o.set_editor_property('output_type', t), O.append(o)))(U.CustomOutput()) for n, t in more]; e.set_editor_property('additional_outputs', O)
    for n, (a, ao) in ins.items(): link(a, ao, e, n)
    return e
MP = U.MaterialProperty; F1, F2, F3, F4 = (getattr(U.CustomMaterialOutputType, 'CMOT_FLOAT%d' % i) for i in (1, 2, 3, 4))
def scalar(m, n, v, y=0): return node(m, U.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=v)
def tobj(m, n, y=0, st=None): t = EA.load_asset('/Game/Street/Tex/' + n); e = node(m, U.MaterialExpressionTextureObject, -900, y, texture=t); return e
# sky dome: the photographed sky, turned so its glow stands at the end of the avenue, cooled and darkened
m = fresh('M_Sky'); m.set_editor_property('shading_model', U.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True); m.set_editor_property('is_sky', True)
cv = node(m, U.MaterialExpressionCameraVectorWS, -900, 0); ts = node(m, U.MaterialExpressionTextureSampleParameterCube, -400, 0, parameter_name='Sky', texture=SKY) if isinstance(SKY, U.TextureCube) else None
r = custom(m, 'float a=Turn*6.2831853; float3 d=-V; d.z=abs(d.z)*0.92+0.03; float c=cos(a),s=sin(a); return float3(d.x*c-d.y*s,d.x*s+d.y*c,d.z);', dict(V=(cv, ''), Turn=(scalar(m, 'Turn', .25, 100), '')), x=-650); link(r, '', ts, 'UVs')
g = custom(m, 'float up=saturate(-V.z); float3 c=C; float l=dot(c,float3(.3,.59,.11)); c=lerp(l.xxx,c,1.25); c*=lerp(float3(1.25,.72,.5),float3(.42,.55,.95),smoothstep(0.05,.5,up)); return pow(max(c,0),1.35)*Power;', dict(C=(ts, 'RGB'), V=(cv, ''), Power=(scalar(m, 'Power', 1.0, 200), '')), x=-150); ME.connect_material_property(g, '', MP.MP_EMISSIVE_COLOR); ME.recompile_material(m)
[ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if isinstance(a, (U.SkyAtmosphere, U.SkyLight)) or a.get_actor_label() == 'SkyDome']
dome = ACT.spawn_actor_from_object(EA.load_asset('/Engine/BasicShapes/Sphere'), U.Vector(0, 0, 0)); dome.set_actor_label('SkyDome'); dome.set_actor_scale3d(U.Vector(1600, 1600, 1600)); dc = dome.static_mesh_component; dc.set_material(0, m); dc.set_cast_shadow(False); dc.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); dc.set_editor_property('affect_distance_field_lighting', False); dc.set_editor_property('visible_in_ray_tracing', False)
sky = ACT.spawn_actor_from_class(U.SkyLight, U.Vector(0, 0, 3000)); k = sky.light_component; k.set_mobility(U.ComponentMobility.MOVABLE); k.set_editor_property('real_time_capture', True); k.set_intensity(1.0); k.set_editor_property('lower_hemisphere_is_black', False)
# exposure: plain numbers, no camera maths
pp = [a for a in ACT.get_all_level_actors() if isinstance(a, U.PostProcessVolume)][0]; s = pp.get_editor_property('settings')
def post(**kw):
    for a, v in kw.items(): s.set_editor_property('override_' + a, True); s.set_editor_property(a, v)
    pp.set_editor_property('settings', s)
post(auto_exposure_method=U.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=1.0)
tex('/work/send/x_ground.png', 'x_ground', False); tex('/work/send/x_white.png', 'x_white', False)
for n in ('asphalt_02', 'concrete_wall_008'):
    a = tex(f'/work/ph/{n}_nor.jpg', 'd_%s_n' % n, False); a.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_NORMALMAP); b = tex(f'/work/ph/{n}_arm.jpg', 'd_%s_o' % n, False); b.set_editor_property('compression_settings', U.TextureCompressionSettings.TC_MASKS); tex(f'/work/ph/{n}_diff.jpg', 'd_%s_a' % n, True)
ST = U.MaterialSamplerType; BASE_W = '/Engine/EngineResources/WhiteSquareTexture'
def par(m, n, t, st, y):
    e = node(m, U.MaterialExpressionTextureSampleParameter2D, -1400, y, parameter_name=n, texture=EA.load_asset(t), sampler_type=st); uv = node(m, U.MaterialExpressionTextureCoordinate, -1900, y); f = custom(m, 'return float2(uv.x,1-uv.y);', dict(uv=(uv, '')), F2, x=-1650, y=y); link(f, '', e, 'UVs'); return e
for n, ch in S['tex'].items():
    if ch == 'normalMap': EA.load_asset('/Game/Street/Tex/' + n).set_editor_property('flip_green_channel', False)
def vec(m, n, v, y): return node(m, U.MaterialExpressionVectorParameter, -1400, y, parameter_name=n, default_value=U.LinearColor(*v))
SHADE = '''
float3 v2=VC*VC; float3 c=Base*Tint*lerp(v2,lerp(1.0.xxx,v2,.3),HasOrm*Orm.r)*(.72+.28*A); float r=saturate(lerp(1,Orm.g,HasOrm)*Rough); float mt=Metal*lerp(1,Orm.b,MetalTex*HasOrm);
float3 p=float3(P.x,P.z,P.y)*.01, n=float3(N.x,N.z,N.y); float up=smoothstep(.55,.9,n.y), wall=1-smoothstep(.35,.75,abs(n.y));
#define NO(u) Texture2DSampleLevel(Noi,NoiSampler,(u),0)
float2 g=p.xz; float big=NO(g*.031+.17).r*.55+NO(g*.083+.4).g*.3+NO(g*.31).r*.15;
if(Street>.5){ float3 G=Texture2DSample(Gnd,GndSampler,(g+float2(22,152))/float2(44,182)).rgb; float mid=dot(Base,.333)/max(MeanB,.001); float M=smoothstep(.42,.56,G.r-(mid-1)*Lane); float soot=smoothstep(.1,.75,G.g+(mid-1)*.12); c*=clamp(lerp(1,big*2.,.5),.7,1.35); c=lerp(c,lerp(c*.37,float3(.62,.60,.55)*(.7+.3*saturate(mid)),Paint),M*.8); c*=lerp(1,.13,soot*.92); r=lerp(r,.95,soot*.6); }
if(Worn>.5){ float2 w=float2(dot(p.xz,float2(-n.z,n.x)),p.y); float fl=p.y<5?p.y/5:frac((p.y-5)/3.4); float run=NO(float2(w.x*.83,-w.y*.035+.2)).r*.6+NO(float2(w.x*2.9,-w.y*.06)).g*.4, bg=NO(w*float2(.06,.045)+.4).r; float s=smoothstep(.40,.72,run)*(.3+.7*smoothstep(.15,.95,fl)), damp=smoothstep(1.5,0,p.y+(bg-.5)*1.6); float y=(p.y-5)/.85, fy=fwidth(y), row=floor(y), jy=1-smoothstep(.009,.009+fy*1.2,abs(frac(y)-.5)), x=w.x/1.7+fmod(abs(row+step(.5,frac(y))),2)*.5, fx=fwidth(x), jx=1-smoothstep(.0045,.0045+fx*1.2,abs(frac(x)-.5)); float jo=max(jy*smoothstep(.16,.03,fy),jx*smoothstep(.10,.02,fx)); c*=lerp(1.0.xxx,float3(.36,.345,.31),wall*clamp(s*.78+damp*.55,0,.88))*(.86+.24*bg)*(1-wall*jo*.62); r=clamp(r+wall*(jo*.2-s*.25),.2,1); }
float pud=smoothstep(PudA,PudA+.05,big+(Orm.g-.5)*.10*HasOrm)*up*Wet; float damp2=up*Wet;
c*=lerp(1,.62,damp2)*lerp(1,.62,pud); r=lerp(r,max(.16,r*.42),damp2); r=lerp(r,.015,pud); mt=lerp(mt,0,pud); Ro=r; Me=mt; Pu=pud; return c;
'''
# close up: the detail sheet laid flat on the world (road from above, walls from the side), fading out by 14 m
DETAIL = 'float3 n=abs(N); float2 u=n.z>.6?P.xy:(n.x>n.y?P.yz*float2(1,-1):P.xz*float2(1,-1)); u*=.01/DSize; float f=saturate(1.15-length(P-CP)/1400)*DetailOn; float3 a=Texture2DSample(DA,DASampler,u).rgb; Dn=(Texture2DSample(DN,DNSampler,u).xy*2-1)*f; float l=dot(a,.333); Dr=lerp(1,Texture2DSample(DR,DRSampler,u).g*1.3,f); return lerp(1,clamp(l/max(DMean,.001),.45,1.8),f*.75);'
def master2(name, kind, det='concrete_wall_008'):
    m = fresh(name); base = par(m, 'Base', BASE_W, ST.SAMPLERTYPE_COLOR, -600); vc = node(m, U.MaterialExpressionVertexColor, -1400, -100); tint = vec(m, 'Tint', (1, 1, 1, 1), -300); emi = par(m, 'Glow', BASE_W, ST.SAMPLERTYPE_COLOR, 850); gt = vec(m, 'GlowTint', (0, 0, 0, 1), 1100); gp = scalar(m, 'GlowPower', 1, 1200)
    em = custom(m, 'return E*T*K;', dict(E=(emi, 'RGB'), T=(gt, ''), K=(gp, '')), y=900); ME.connect_material_property(em, '', MP.MP_EMISSIVE_COLOR)
    if kind == 'decal':
        m.set_editor_property('blend_mode', U.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); c = custom(m, 'return B*T*V*V;', dict(B=(base, 'RGB'), T=(tint, ''), V=(vc, ''))); ME.connect_material_property(c, '', MP.MP_BASE_COLOR); ME.connect_material_property(base, 'A', MP.MP_OPACITY); ME.connect_material_property(scalar(m, 'Rough', .8), '', MP.MP_ROUGHNESS); ME.recompile_material(m); return m
    orm = par(m, 'Orm', '/Game/Street/Tex/city_stone_o', ST.SAMPLERTYPE_MASKS, 100); nrm = par(m, 'Normal', '/Engine/EngineMaterials/FlatNormal', ST.SAMPLERTYPE_NORMAL, 600); wp = node(m, U.MaterialExpressionWorldPosition, -1400, 300); vn = node(m, U.MaterialExpressionVertexNormalWS, -1400, 400)
    ps = {k: (scalar(m, k, v, 1400 + 70 * i), '') for i, (k, v) in enumerate(dict(Rough=1, Metal=0, HasOrm=0, MetalTex=0, Wet=0, PudA=.5, Street=0, Worn=0, MeanB=.1, Lane=.1, Paint=0).items())}
    s = custom(m, SHADE, dict(Base=(base, 'RGB'), Tint=(tint, ''), VC=(vc, ''), A=(vc, 'A'), Orm=(orm, 'RGB'), P=(wp, ''), N=(vn, ''), Noi=(tobj(m, 'x_noise'), ''), Gnd=(tobj(m, 'x_ground'), ''), **ps), more=(('Ro', F1), ('Me', F1), ('Pu', F1)))
    cp = node(m, U.MaterialExpressionCameraPositionWS, -1400, 2500); dt = custom(m, DETAIL, dict(P=(wp, ''), N=(vn, ''), CP=(cp, ''), DSize=(scalar(m, 'DSize', 2.0, 2600), ''), DetailOn=(scalar(m, 'DetailOn', 0, 2650), ''), DMean=(scalar(m, 'DMean', .2, 2700), ''), DA=(tobj(m, f'd_{det}_a'), ''), DN=(tobj(m, f'd_{det}_n'), ''), DR=(tobj(m, f'd_{det}_o'), '')), F1, more=(('Dn', F2), ('Dr', F1)), y=2500)
    cf = custom(m, 'return C*K;', dict(C=(s, 'return'), K=(dt, 'return')), x=100); rf = custom(m, 'return saturate(R*lerp(D,1,Pu));', dict(R=(s, 'Ro'), D=(dt, 'Dr'), Pu=(s, 'Pu')), F1, x=100, y=100); a = [ME.connect_material_property(cf, '', MP.MP_BASE_COLOR), ME.connect_material_property(rf, '', MP.MP_ROUGHNESS), ME.connect_material_property(s, 'Me', MP.MP_METALLIC)]
    nn = custom(m, 'return normalize(float3((N.xy*K+Dn*DK)*(1-Pu*.96),N.z));', dict(Dn=(dt, 'Dn'), DK=(scalar(m, 'DetailK', 1, 2350), ''), N=(nrm, 'RGB'), K=(scalar(m, 'NormalK', 1, 2300), ''), Pu=(s, 'Pu'))); a.append(ME.connect_material_property(nn, '', MP.MP_NORMAL)); print(name, a)
    if kind == 'cut': m.set_editor_property('blend_mode', U.BlendMode.BLEND_MASKED); m.set_editor_property('two_sided', True); ME.connect_material_property(base, 'A', MP.MP_OPACITY_MASK)
    m.set_editor_property('used_with_nanite', True); ME.recompile_material(m); return m
# the rooms behind the windows
ROOMS = open('/work/room.hlsl').read() if os.path.exists('/work/room.hlsl') else None
def winmat():
    m = fresh('M_Win'); vc = node(m, U.MaterialExpressionVertexColor, -1400, 0); uv = node(m, U.MaterialExpressionTextureCoordinate, -1400, 100); wp = node(m, U.MaterialExpressionWorldPosition, -1400, 200); vn = node(m, U.MaterialExpressionVertexNormalWS, -1400, 300); cam = node(m, U.MaterialExpressionCameraPositionWS, -1400, 400); t = node(m, U.MaterialExpressionTime, -1400, 500)
    s = custom(m, ROOMS, dict(uv=(uv, ''), VC=(vc, ''), VA=(vc, 'A'), WP=(wp, ''), WN=(vn, ''), CP=(cam, ''), cyT=(t, ''), Glow=(scalar(m, 'Glow', 1.0), ''), Rooms=(tobj(m, 'x_rooms'), ''), Dep=(tobj(m, 'x_roomsz'), ''), Shat=(tobj(m, 'x_shatter'), ''), Noi=(tobj(m, 'x_noise'), '')), more=(('Hole', F1), ('Crack', F1)))
    print('win', ME.connect_material_property(s, '', MP.MP_EMISSIVE_COLOR) or ME.connect_material_property(s, 'return', MP.MP_EMISSIVE_COLOR)); b = custom(m, 'return lerp(float3(.05,.06,.065),.012.xxx,H)+C*.4;', dict(H=(s, 'Hole'), C=(s, 'Crack'))); ME.connect_material_property(b, '', MP.MP_BASE_COLOR); r = custom(m, 'return lerp(.06,.95,H)+C*.4;', dict(H=(s, 'Hole'), C=(s, 'Crack')), F1); ME.connect_material_property(r, '', MP.MP_ROUGHNESS)
    k = custom(m, 'return lerp(1.0,.1,H);', dict(H=(s, 'Hole')), F1); ME.connect_material_property(k, '', MP.MP_SPECULAR); ME.recompile_material(m); return m
def glassmat():
    m = fresh('M_CGlass'); m.set_editor_property('blend_mode', U.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True); m.set_editor_property('translucency_lighting_mode', U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); vc = node(m, U.MaterialExpressionVertexColor, -1400, 0); uv = node(m, U.MaterialExpressionTextureCoordinate, -1400, 100)
    o = custom(m, 'float3 s=Texture2DSample(Shat,ShatSampler,float2(uv.x,1-uv.y)).rgb; float v=VC.r; if(v>.99) v=0; if(s.g<v-.02) return 0; float e=max(s.r*smoothstep(v+.5,v,s.g)*step(.01,v),smoothstep(.03,0,s.g-v)*step(.01,v)); return .10+e*.6+smoothstep(.6,1,s.b)*.1;', dict(uv=(uv, ''), VC=(vc, ''), Shat=(tobj(m, 'x_shatter'), '')), F1); ME.connect_material_property(o, '', MP.MP_OPACITY); c = node(m, U.MaterialExpressionConstant3Vector, -400, 300, constant=U.LinearColor(.35, .42, .43, 1)); ME.connect_material_property(c, '', MP.MP_BASE_COLOR); ME.connect_material_property(scalar(m, 'Rough', .05), '', MP.MP_ROUGHNESS); ME.recompile_material(m); return m
M2 = {k: master2('M2_' + k, k) for k in ('solid', 'cut', 'decal')}; M2['road'] = master2('M2_road', 'solid', 'asphalt_02'); WIN = winmat(); CG = glassmat()
HIDE = ('hull', 'hole_', 'casing', 'mat_41', 'mat_42', 'mat_54', 'weapon_', 'pulse_light', 'bot_scout_beam', 'bot_machine_heat_5'); MEAN = dict(asphalt=.012, paving=.118)
for q in S['mats']:
    n = q['name']; i = EA.load_asset('/Game/Street/Mat/MI_' + n); tx = q.get('tex') or {}; has = lambda k: tx.get(k) and tx[k][0]
    kind = 'glass' if q['transparent'] and ('glass' in n or not has('map')) else 'decal' if q['transparent'] else 'cut' if q['alphaTest'] else 'solid'
    if kind == 'glass': continue
    if n.startswith(('city_road', 'city_pave')): kind = 'road'
    ME.set_material_instance_parent(i, M2[kind]); V = lambda p, v: ME.set_material_instance_scalar_parameter_value(i, p, float(v)); C = lambda p, c: ME.set_material_instance_vector_parameter_value(i, p, U.LinearColor(*[float(v) for v in c], 1)); T = lambda p, k: has(k) and ME.set_material_instance_texture_parameter_value(i, p, EA.load_asset('/Game/Street/Tex/' + tx[k][0]))
    T('Base', 'map'); T('Normal', 'normalMap'); T('Orm', 'roughnessMap'); T('Glow', 'emissiveMap'); C('Tint', q['color']); V('Rough', q.get('rough', 1)); V('Metal', q.get('metal', 0)); V('HasOrm', 1 if has('roughnessMap') else 0); V('MetalTex', 1 if has('metalnessMap') else 0); V('NormalK', (q.get('normalScale') or [1])[0])
    if q.get('emissive') and max(q['emissive']) > 0: C('GlowTint', q['emissive']); V('GlowPower', (q['ei'] or 1) * 1.6)
    if n.startswith(('city_road', 'city_pave', 'city_stone', 'city_concrete', 'in_floor')): V('DetailOn', 1); V('DMean', .16 if kind == 'road' else .30); V('DSize', 2.2 if kind == 'road' else 3.0)
    if n.startswith('in_floor'): V('Wet', .8); V('PudA', .5)
    if n.startswith('bot_machine_glow'): V('GlowPower', 14)
    if n.startswith('city_road'): V('Street', 1); V('Wet', 1); V('MeanB', .012); V('Lane', .25); V('Paint', 1); V('PudA', .42)
    elif n.startswith('city_pave'): V('Street', 1); V('Wet', .9); V('MeanB', .118); V('Lane', .02); V('PudA', .49)
    elif n.startswith(('city_stone', 'city_concrete')): V('Worn', 1); V('Wet', .5); V('PudA', .6)
    elif n.startswith(('city_cpaint', 'city_metal', 'city_paint')): V('Wet', .35); V('PudA', .9)
    ME.update_material_instance(i)
for a in ACT.get_all_level_actors():
    if not isinstance(a, U.StaticMeshActor): continue
    n = a.get_actor_label(); c = a.static_mesh_component
    if n.startswith(HIDE): ACT.destroy_actor(a); continue
    if 'decal' in n or 'glass' in n or 'neon' in n or n.startswith(('mat_6', 'mat_11')): c.set_editor_property('disallow_nanite', True)
    if n.startswith('city_win'): c.set_material(0, WIN)
    if n.startswith('city_cglass'): c.set_material(0, CG)
    if 'glass' in n or n.startswith(('mat_6', 'city_decal')): c.set_cast_shadow(False)

# ---- light, sky, fog
def lc(a): return a.light_component if isinstance(a, U.DirectionalLight) else a.point_light_component if isinstance(a, U.PointLight) else a.spot_light_component
LT = {'L_' + l['id']: l for l in S['lights']}; moons = 0
for a in actors('L_'):
    l = LT[a.get_actor_label()]; k = lc(a); ty = l['type']; k.set_editor_property('volumetric_scattering_intensity', dict(search=.02, flood=.3, fire=.06, moon=.6, shaft=1.6).get(ty, .5))
    if ty == 'fire': k.set_source_radius(60); k.set_intensity(k.get_editor_property('intensity') * .5); k.set_light_color(U.LinearColor(1, .36, .10))
    if ty == 'moon':
        moons += 1
        if moons > 1: ACT.destroy_actor(a)
        else: k.set_intensity(2.4)
mi = AT.create_asset('MI_Sky', '/Game/Street/Mat', U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()) if not EA.does_asset_exist('/Game/Street/Mat/MI_Sky') else EA.load_asset('/Game/Street/Mat/MI_Sky'); ME.set_material_instance_parent(mi, CUR['M_Sky']); ME.set_material_instance_scalar_parameter_value(mi, 'Power', .55); ME.set_material_instance_scalar_parameter_value(mi, 'Turn', .13); actors('SkyDome')[0].static_mesh_component.set_material(0, mi)
[a.light_component.set_intensity(1.7) for a in ACT.get_all_level_actors() if isinstance(a, U.SkyLight)]
post(auto_exposure_bias=1.25, bloom_intensity=.45, vignette_intensity=.3, film_toe=.48, lumen_max_trace_distance=30000, color_contrast=U.Vector4(1.04, 1.04, 1.04, 1), color_saturation=U.Vector4(1.02, 1.02, 1.02, 1))
# ---- fire: simulated gas; one for every burning thing
FIRE = EA.load_asset('/NiagaraFluids/Templates/Gas/3D/Systems/Grid3D_Gas_Fire'); g = EA.load_asset('/NiagaraFluids/Materials/Grid3D/Instances/MI_3DGas_Base'); ME.set_material_instance_scalar_parameter_value(g, 'FireGain', .035); ME.update_material_instance(g); [ACT.destroy_actor(a) for a in actors('FX_')]
def fx(n, p, s): a = ACT.spawn_actor_from_object(FIRE, P(*p)); a.set_actor_label('FX_' + n); a.set_actor_scale3d(U.Vector(s, s, s)); a.get_component_by_class(U.NiagaraComponent).activate(True); return a
FIRES = [l for l in S['lights'] if l['type'] == 'fire']; [print('fire', l['id'], l['p']) for l in FIRES]
# ---- smoke: a real volume the lamps light up, leaning with the wind; rain: streaks on three shells round the camera
m = fresh('M_Smoke'); m.set_editor_property('material_domain', U.MaterialDomain.MD_VOLUME); m.set_editor_property('blend_mode', U.BlendMode.BLEND_ADDITIVE); wp = node(m, U.MaterialExpressionWorldPosition, -900, 0); op = node(m, U.MaterialExpressionObjectPositionWS, -900, 100); bd = node(m, U.MaterialExpressionObjectBounds, -900, 200); tm = node(m, U.MaterialExpressionTime, -900, 300)
d = custom(m, 'float3 q=(P-O)/max(B,1); float h=q.z*.5+.5; q.xy-=float2(.42,.18)*h*h; float R=lerp(.16,.62,pow(saturate(h),.8)); float3 s=P*.01; s.z-=T*1.6; float a=0, k=.5; float2 u=float2(s.x+s.y*.6,s.z); [loop] for(int i=0;i<4;i++){ a+=k*Texture2DSampleLevel(Noi,NoiSampler,float2(s.x*.9+s.y*.37,s.z*.8+s.y*.21)*.045*exp2(i)+i*.37,0).r; k*=.5; } float r=length(q.xy)/R; float v=smoothstep(1.05,.25,r+(.55-a)*1.6)*smoothstep(0,.08,h)*smoothstep(1,.55,h); return v*Dens;', dict(P=(wp, ''), O=(op, ''), B=(bd, ''), T=(tm, ''), Noi=(tobj(m, 'x_noise'), ''), Dens=(scalar(m, 'Dens', .035, 400), '')), F1)
print('smoke', ME.connect_material_property(d, '', MP.MP_OPACITY), ME.connect_material_property(node(m, U.MaterialExpressionConstant3Vector, -300, -200, constant=U.LinearColor(.16, .14, .13, 1)), '', MP.MP_BASE_COLOR)); ME.recompile_material(m)
CUBE = EA.load_asset('/Engine/BasicShapes/Cube')
def smoke(n, p, w, h): a = ACT.spawn_actor_from_object(CUBE, P(p[0], p[1] + h / 2, p[2])); a.set_actor_label('SMK_' + n); a.set_actor_scale3d(U.Vector(w, w, h)); c = a.static_mesh_component; c.set_material(0, m); c.set_cast_shadow(False); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); c.set_mobility(U.ComponentMobility.MOVABLE); return a
[ACT.destroy_actor(a) for a in actors('SMK_')]
for l in FIRES:
    if l['zone'] in ('avenue', 'plaza'): x, y, z = l['p']; smoke(l['id'], (x + 1.2, y + .6, z), 9, 17)
mr = fresh('M_Rain'); mr.set_editor_property('blend_mode', U.BlendMode.BLEND_TRANSLUCENT); mr.set_editor_property('shading_model', U.MaterialShadingModel.MSM_UNLIT); mr.set_editor_property('two_sided', True); uv = node(mr, U.MaterialExpressionTextureCoordinate, -900, 0); tm = node(mr, U.MaterialExpressionTime, -900, 100)
r = custom(mr, 'float2 u=uv*float2(Den,Den*.05); u.x+=u.y*.25; float c=floor(u.x), f=frac(u.x)-.5; float h=frac(sin(c*127.1)*43758.5), h2=frac(h*91.7); float y=frac(uv.y*(1.5+h2)*2+h*7-T*(2.2+h)); float s=smoothstep(.16,.0,abs(f))*smoothstep(0,.02,y)*smoothstep(.10,.02,y)*step(.45,h2); return s*smoothstep(0,.2,uv.y)*smoothstep(1,.8,uv.y);', dict(uv=(uv, ''), T=(tm, ''), Den=(scalar(mr, 'Den', 420, 200), '')), F1); ME.connect_material_property(custom(mr, 'return S*.30;', dict(S=(r, '')), F1, x=0, y=200), '', MP.MP_OPACITY); ME.connect_material_property(custom(mr, 'return S*float3(.55,.6,.75)*.9;', dict(S=(r, '')), x=0), '', MP.MP_EMISSIVE_COLOR); ME.recompile_material(mr)
CYL = EA.load_asset('/Engine/BasicShapes/Cylinder')
def rain(eye):
    [ACT.destroy_actor(a) for a in actors('RAIN_')]
    if eye is None: return
    for i, R in enumerate((3, 6, 12)): a = ACT.spawn_actor_from_object(CYL, P(*eye)); a.set_actor_label(f'RAIN_{i}'); a.set_actor_scale3d(U.Vector(R * 2, R * 2, R * 3)); c = a.static_mesh_component; c.set_material(0, mr); c.set_cast_shadow(False); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
cc('r.VolumetricFog.GridPixelSize 6', 'r.VolumetricFog.GridSizeZ 128', 'r.VolumetricFog.HistoryWeight 0.94')
for a in actors('bot_'): print(a.get_actor_label())
V_ = dict(avenue=((-1.6, 1.7, 28.4), -4, 5, 76), fire=((-1.5, 1.7, 27.5), 40, 4, 74), north=((3.5, 1.7, -20), -4, 6, 76), arcade=((0, 1.7, -56), 0, 6, 78), arcade2=((6, 1.7, -90), 170, 8, 78), plaza=((2, 1.7, -101), 4, 8, 78), plaza2=((-6, 1.7, -130), 165, 8, 78), metro=((0, 1.7, -156), 0, 2, 78), platform=((-4, 1.7, -196), -8, 2, 78), lobby=((4.6, 1.7, 39.6), 60, 4, 78), bots=((.4, 1.6, 23.2), 6, 3, 60))
for n, q in V_.items(): look(n, *q)
print(LV.save_current_level(), EA.save_directory('/Game/Street', only_if_is_dirty=True)); snap('avenue lobby arcade plaza metro platform bots', 12)
