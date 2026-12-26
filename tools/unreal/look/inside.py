# under a roof: the real sky over the arcade in place of a small painted picture, and light where there are lamps to give it. After corner.py; run again: it clears what it put there
[ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if a.get_actor_label().startswith('IN_')]; SKY = EA.load_asset('/Game/Street/Tex/x_sky')
m = fresh('M_Skylight'); m.set_editor_property('shading_model', U.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True); cv = node(m, U.MaterialExpressionCameraVectorWS, -900, 0); wp = node(m, U.MaterialExpressionWorldPosition, -900, 200)
ts = node(m, U.MaterialExpressionTextureSampleParameterCube, -400, 0, parameter_name='Sky', texture=SKY)
r = custom(m, 'float a=.25*6.2831853; float3 d=-V; d.z=abs(d.z)*.92+.03; float c=cos(a),s=sin(a); return float3(d.x*c-d.y*s,d.x*s+d.y*c,d.z);', dict(V=(cv, '')), x=-650); link(r, '', ts, 'UVs')
stain = EA.load_asset('/Game/Street/Scan/s_concrete_wall_003_diff'); dt = node(m, U.MaterialExpressionTextureObject, -900, 400, texture=stain, sampler_type=ST.SAMPLERTYPE_COLOR)
g = custom(m, '''float up=saturate(-V.z); float l=dot(C,float3(.3,.59,.11)); float3 c=lerp(l.xxx,C,1.25)*lerp(float3(.75,.62,.80),float3(.42,.60,1.0),smoothstep(.05,.5,up)); c=pow(max(c,0),1.35)*Power;
float2 u=P.xy*.01, e=frac(float2(u.x/2.3,(u.y+72.2)/1.75))-.5; float edge=smoothstep(.30,.5,max(abs(e.x),abs(e.y))); // dirt gathers along the bars
float s=Texture2DSample(D,DSampler,u/3.1).r, n=Texture2DSample(Noi,NoiSampler,u*.31).r; float dirt=saturate(edge*.55+smoothstep(.55,.35,s)*.5+(n-.5)*.5); return lerp(c,c*.25+float3(.012,.015,.022),dirt*.75);''', dict(C=(ts, 'RGB'), V=(cv, ''), P=(wp, ''), D=(dt, ''), Noi=(tobj(m, 'x_noise'), ''), Power=(scalar(m, 'Power', .42, 300), '')), x=-100)
print('SKYLIGHT', ME.connect_material_property(g, '', MP.MP_EMISSIVE_COLOR)); ME.recompile_material(m); EA.save_loaded_asset(m)
a = ACT.spawn_actor_from_object(EA.load_asset('/Engine/BasicShapes/Plane'), P(0, 6.292, -77.6)); a.set_actor_label('IN_skylight'); a.set_actor_scale3d(U.Vector(9.2, 14.2, 1)); c = a.static_mesh_component; c.set_material(0, m); c.set_cast_shadow(False); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); c.set_editor_property('affect_distance_field_lighting', False); c.set_editor_property('visible_in_ray_tracing', False)
def lamp(n, x, y, z, I, col, r, ln=0, axis='z', down=0, soft=8):
    a = ACT.spawn_actor_from_class(U.SpotLight if down else U.PointLight, P(x, y, z), U.Rotator(roll=0, pitch=-90 if down else 0, yaw=0 if axis == 'x' else 90)); a.set_actor_label('IN_' + n); c = lc(a); c.set_mobility(U.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units', U.LightUnits.CANDELAS)
    c.set_intensity(I); c.set_light_color(U.LinearColor(*col, 1)); c.set_attenuation_radius(r * 100); c.set_source_radius(soft); c.set_source_length(ln * 100); c.set_editor_property('volumetric_scattering_intensity', .5); c.set_specular_scale(.6)
    if down: c.set_outer_cone_angle(down); c.set_inner_cone_angle(down * .35)
COLD, WARM, TEAL = (.62, .84, 1), (1, .60, .28), (.25, .85, .72)
# a bare tube shines sideways and up as well: the ceiling and the walls round it
for n, x, y, z, I in (('tubeB', 6.2, 4.6, -168.6, 26), ('tubeP', -2.6, 4.0, -214.5, 26)): lamp(n, x, y, z, I, COLD, 13, 1.6)
# the lamps over the doors of the dead train, and the posters behind glass on the wall opposite
for i, z in enumerate((-201.2, -206.4, -211.6, -216.8)): lamp(f'door{i}', 4.7, 2.42, z, 30, WARM, 7, .3, down=74, soft=3)
for i, z in enumerate((-217.3, -206.9, -200.4)): lamp(f'train{i}', 6.42, 2.45, z, 7, (1, .07, .04), 6, 1.4, soft=5)
for i, (x, y, z, c, I) in enumerate(((-7.3, 2.1, -201.6, TEAL, 9), (13.4, 2.6, -74.5, COLD, 22), (-13.4, 2.6, -74.5, WARM, 20), (-13.2, 2.6, -88.5, COLD, 16), (13.2, 2.6, -91.5, WARM, 18))): lamp(f'shop{i}', x, y, z, I, c, 9, soft=30)
# clean glass indoors: see through it from the front, a mirror from the side, dust and wiped streaks on it (it used to be a pale board)
g = fresh('M_ClearGlass'); g.set_editor_property('blend_mode', U.BlendMode.BLEND_TRANSLUCENT); g.set_editor_property('two_sided', True); g.set_editor_property('translucency_lighting_mode', U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); wp = node(g, U.MaterialExpressionWorldPosition, -900, 200); cv = node(g, U.MaterialExpressionCameraVectorWS, -900, 0); vn = node(g, U.MaterialExpressionVertexNormalWS, -900, 100)
e = custom(g, '''float2 u=float2(P.x+P.y,P.z)*.01; float a=Texture2DSample(Noi,NoiSampler,u*float2(.23,.11)).r, b=Texture2DSample(Noi,NoiSampler,u*float2(.9,.35)+.4).g; float dust=saturate((a*.6+b*.4-.42)*2.2);
float f=pow(1-saturate(abs(dot(normalize(N),V))),5); Op=saturate(.05+.75*f+dust*.10); Ro=lerp(.04,.42,dust); return lerp(float3(.010,.014,.015),float3(.20,.20,.19),dust*.7);''', dict(P=(wp, ''), V=(cv, ''), N=(vn, ''), Noi=(tobj(g, 'x_noise'), '')), more=(('Op', F1), ('Ro', F1)))
sp = node(g, U.MaterialExpressionConstant, -300, 500, r=.5); print('GLASS', [ME.connect_material_property(*q) for q in ((e, 'return', MP.MP_BASE_COLOR), (e, 'Op', MP.MP_OPACITY), (e, 'Ro', MP.MP_ROUGHNESS), (sp, '', MP.MP_SPECULAR))]); ME.recompile_material(g); EA.save_loaded_asset(g)
L = [a for a in ACT.get_all_level_actors() if isinstance(a, U.StaticMeshActor) and a.get_actor_label().startswith('mat_11')]; [(a.static_mesh_component.set_material(0, g), a.static_mesh_component.set_cast_shadow(False)) for a in L]; print('PANES', len(L))
print('INSIDE', LV.save_current_level(), EA.save_directory('/Game/Street', only_if_is_dirty=True), 'INSIDE DONE')
