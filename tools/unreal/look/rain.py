# rain that falls round the eye wherever the sky is open (roofs.py says how high the first thing is that it meets), lit by whatever burns or shines near it, with a splash where it lands. After scan.py; ripples in the puddles are in scan.py
RP = '/Game/Street/Rain'; [ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if a.get_actor_label().startswith('RN_')]
t = U.AssetImportTask(); t.filename = '/work/rain/roofs.png'; t.destination_path = RP; t.destination_name = 'T_roofs'; t.automated = True; t.replace_existing = True; t.save = True; bring(t); RT = EA.load_asset(RP + '/T_roofs')
for k, v in dict(srgb=False, compression_settings=U.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP, filter=U.TextureFilter.TF_NEAREST, mip_gen_settings=U.TextureMipGenSettings.TMGS_NO_MIPMAPS, never_stream=True, address_x=U.TextureAddress.TA_CLAMP, address_y=U.TextureAddress.TA_CLAMP).items():
    if RT.get_editor_property(k) != v: RT.set_editor_property(k, v)
EA.save_loaded_asset(RT)
ROOF = '''#define ROOF(p) (dot(Texture2DSampleLevel(Rf,RfSampler,float2(((p).x*.01+24)/48,((p).y*.01+154)/200),0).rg,float2(65280,255))/65535*2400-100)
#define OPEN(p) (((p).y>-15050&&(p).y<-9830)||((p).y>-4580&&(p).y<2790))
'''
FALL = ROOF + '''float3 b=float3(B1,B2.x), vel=float3(-70,45,-860)*(.88+.24*B2.y), S=float3(Size,Size,Size*.6); float3 p=b*S+vel*T; p=C+(frac((p-C)/S+.5)-.5)*S; float d=distance(p,C);
float on=(OPEN(p)&&p.z>ROOF(p)&&d>Near)?1:0; float3 ax=normalize(vel), sd=normalize(cross(ax,p-C)); float w=max(.17,d*.00075); Fa=on*min(1,.17/w*1.9)*smoothstep(Size*.5,Size*.34,d)*smoothstep(Near,Near*1.8,d);
return p+(ax*U0.y*Len*(.7+.6*B2.y)+sd*U0.x*w)*step(.001,Fa)-W;'''
LAND = ROOF + '''float t=T*(1.5+B2.y)+B2.x*17, k=frac(t), id=floor(t); float2 h=frac(sin(float2(dot(float3(B1,id),float3(127.1,311.7,7.3)),dot(float3(B1,id),float3(269.5,183.3,11.9))))*43758.5453); float3 p=float3(C.xy+(frac((h*Size-C.xy)/Size+.5)-.5)*Size,0); p.z=ROOF(p);
float d=distance(p,C); float on=(OPEN(p)&&p.z<330&&p.z<C.z+120)?1:0; Fa=on*smoothstep(Size*.5,Size*.3,d); K=k; float3 sd=normalize(cross(float3(0,0,1),p-C)); float s=4.2*(.6+.8*B2.x);
return p+(sd*U0.x*s+float3(0,0,1)*(U0.y+.86)*s)*step(.001,Fa)-W;'''
def vtx(m, code, extra, more):
    ins = dict(U0=(node(m, U.MaterialExpressionTextureCoordinate, -1500, 0, coordinate_index=0), ''), B1=(node(m, U.MaterialExpressionTextureCoordinate, -1500, 100, coordinate_index=1), ''), B2=(node(m, U.MaterialExpressionTextureCoordinate, -1500, 200, coordinate_index=2), ''), T=(node(m, U.MaterialExpressionTime, -1500, 300), ''), C=(node(m, U.MaterialExpressionCameraPositionWS, -1500, 400), ''), W=(node(m, U.MaterialExpressionWorldPosition, -1500, 500, world_position_shader_offset=U.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), ''), Rf=(node(m, U.MaterialExpressionTextureObject, -1500, 600, texture=RT, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR), ''))
    ins.update({k: (scalar(m, k, v, 700 + 60 * i), '') for i, (k, v) in enumerate(extra.items())}); return custom(m, code, ins, more=more, x=-1100), ins['U0']
def across(m, e, o, y): v = node(m, U.MaterialExpressionVertexInterpolator, -800, y); link(e, o, v, ''); return (v, '')
def wetmat(n, code, extra, more, px):
    m = fresh(n); m.set_editor_property('blend_mode', U.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True); m.set_editor_property('translucency_lighting_mode', U.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL); m.set_editor_property('enable_responsive_aa', True); m.set_editor_property('disable_depth_test', False)
    v, uv = vtx(m, code, extra, more); fa = across(m, v, 'Fa', 0); ins = dict(U0=uv, Fa=fa, PD=(node(m, U.MaterialExpressionPixelDepth, -800, 300), ''), SD=(node(m, U.MaterialExpressionSceneDepth, -800, 380), 'R'), Gain=(scalar(m, 'Gain', 1, 460), ''))
    if len(more) > 1: ins['K'] = across(m, v, 'K', 150)
    a = custom(m, px, ins, F1, x=-400); em = custom(m, 'return A*Sky*float3(.62,.66,1.0);', dict(A=(a, ''), Sky=(scalar(m, 'Sky', .32, 600), '')), x=-150)
    ok = [ME.connect_material_property(*q) for q in ((v, 'return', MP.MP_WORLD_POSITION_OFFSET), (node(m, U.MaterialExpressionConstant3Vector, -150, 100, constant=U.LinearColor(.95, .97, 1, 1)), '', MP.MP_BASE_COLOR), (em, '', MP.MP_EMISSIVE_COLOR), (a, '', MP.MP_OPACITY), (node(m, U.MaterialExpressionConstant, -150, 200, r=1), '', MP.MP_ROUGHNESS), (node(m, U.MaterialExpressionConstant, -150, 260, r=0), '', MP.MP_SPECULAR))]; ME.recompile_material(m); EA.save_loaded_asset(m); print(n, ok); return m
M_FALL = wetmat('M_RainFall', FALL, dict(Size=1200, Near=55, Len=9), (('Fa', F1),), 'float x=1-abs(U0.x), y=1-U0.y*U0.y; return saturate(x*(.35+.65*x)*y*Fa*Gain);')
M_LAND = wetmat('M_RainSplash', LAND, dict(Size=1500), (('Fa', F1), ('K', F1)), '''float a=0; float2 q=float2(U0.x,U0.y+.86); float r=.16+.75*K; float e=length(float2(q.x,(q.y-.12)*3.4)); a=smoothstep(.13,0,abs(e-r))*(1-K)*.55; // the ring on the ground, seen flat
for(int i=0;i<5;i++){ float g=frac(sin(i*57.3+3.1)*917.3), g2=frac(sin(i*31.7+1.3)*517.7); float2 c=float2((i-2)*.36*K*(.6+.8*g), .1+(2.6+2.4*g2)*K-(3.6+1.6*g)*K*K); a=max(a,smoothstep(.10,.03,length((q-c)*float2(1,.7)))*(1-K*K)*step(.05,c.y)); }
a=max(a,smoothstep(.12,0,abs(q.x))*smoothstep(.75*(1-K*2.4),0,q.y)*step(K,.4)*.7); return saturate(a*Fa*Gain*saturate((SD-PD)/2+.5));''')
def child(n, m, **kv):
    p = f'{RP}/{n}'; i = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(n, RP, U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(i, m); [ME.set_material_instance_scalar_parameter_value(i, k, float(v)) for k, v in kv.items()]; ME.update_material_instance(i); EA.save_loaded_asset(i); return i
SMS = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
for n, mi in (('rain_near', child('MI_RainNear', M_FALL, Size=1200, Near=55, Len=12, Gain=.9)), ('rain_far', child('MI_RainFar', M_FALL, Size=4200, Near=450, Len=22, Gain=1.0)), ('rain_splash', child('MI_RainSplash', M_LAND, Size=1500, Gain=1.2))):
    p = f'{RP}/{n}'
    if not EA.does_asset_exist(p):
        t = U.AssetImportTask(); t.filename = f'/work/rain/{n}.glb'; t.destination_path = f'{RP}/In_{n}'; t.automated = True; t.replace_existing = True; t.save = False; AT.import_asset_tasks([t]); a = next(a for a in (EA.load_asset(str(q)) for q in EA.list_assets(f'{RP}/In_{n}', True)) if isinstance(a, U.StaticMesh))
        bs = SMS.get_lod_build_settings(a, 0); bs.use_full_precision_u_vs = True; bs.remove_degenerates = False; bs.generate_lightmap_u_vs = False; SMS.set_lod_build_settings(a, 0, bs); ns = a.get_editor_property('nanite_settings'); ns.enabled = False; SMS.set_nanite_settings(a, ns, True); print(n, a.get_num_triangles(0), 'uv sets', SMS.get_num_uv_channels(a, 0), EA.rename_asset(a.get_path_name(), p))
    a = ACT.spawn_actor_from_object(EA.load_asset(p), P(0, 4, -60)); a.set_actor_label('RN_' + n); c = a.static_mesh_component; c.set_mobility(U.ComponentMobility.MOVABLE); c.set_material(0, mi); c.set_cast_shadow(False); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); c.set_bounds_scale(300) if hasattr(c, 'set_bounds_scale') else c.set_editor_property('bounds_scale', 300.0); [c.set_editor_property(k, False) for k in ('affect_distance_field_lighting', 'visible_in_ray_tracing', 'affect_dynamic_indirect_lighting')]
print('RAIN', LV.save_current_level(), EA.save_directory('/Game/Street', only_if_is_dirty=True), 'RAIN DONE')
