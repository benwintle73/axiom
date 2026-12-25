# second pass: shop and lobby glass, softer lamps in reflections, eyes that open indoors, smoke, machines, rain, fire
for a in actors('in_craze'): a.static_mesh_component.set_material(0, CUR['M_CGlass']); a.static_mesh_component.set_editor_property('disallow_nanite', True); a.static_mesh_component.set_cast_shadow(False)
for a in actors('L_'):
    l = LT[a.get_actor_label()]; k = lc(a)
    if l['type'] == 'fire': k.set_source_radius(4); k.set_soft_source_radius(60)
    if l['zone'] in ('metro', 'platform') and l['type'] != 'moon': k.set_intensity(l.get('I', 40) * 7)
def eye(n, z0, z1, bias):
    [ACT.destroy_actor(a) for a in actors('PP_' + n)]; a = ACT.spawn_actor_from_class(U.PostProcessVolume, P(0, 6, (z0 + z1) / 2)); a.set_actor_label('PP_' + n); a.set_actor_scale3d(U.Vector(22, abs(z1 - z0) / 2, 8)); a.set_editor_property('priority', 5); a.set_editor_property('blend_radius', 200); s2 = a.get_editor_property('settings'); s2.set_editor_property('override_auto_exposure_bias', True); s2.set_editor_property('auto_exposure_bias', bias); a.set_editor_property('settings', s2)
eye('arcade', -98, -51, 1.9); eye('metro', -191, -151, 2.0); eye('platform', -223, -191, 2.0); eye('lobby', 28.5, 42, 1.5)
m = fresh('M_Smoke'); m.set_editor_property('material_domain', U.MaterialDomain.MD_VOLUME); m.set_editor_property('blend_mode', U.BlendMode.BLEND_ADDITIVE); wp = node(m, U.MaterialExpressionWorldPosition, -900, 0); op = node(m, U.MaterialExpressionObjectPositionWS, -900, 100); bd = node(m, U.MaterialExpressionObjectBounds, -900, 200); tm = node(m, U.MaterialExpressionTime, -900, 300)
d = custom(m, 'float3 q=(P-O)/max(B,1); float h=q.z*.5+.5; q.xy+=float2(.45,.12)-float2(.75,.30)*pow(saturate(h),1.5); float R=lerp(.05,.42,pow(saturate(h),.75)); float3 s=P*.01; s.z-=T*1.6; float a=0, k=.55; [loop] for(int i=0;i<4;i++){ a+=k*Texture2DSampleLevel(Noi,NoiSampler,float2(s.x*.9+s.y*.37,s.z*.6+s.y*.21)*.06*exp2(i)+i*.37,0).r; k*=.5; } float r=length(q.xy)/R; float v=smoothstep(1.0,.1,r+(.52-a)*2.4)*smoothstep(0,.12,h)*smoothstep(1,.45,h); return v*Dens*(1-.7*h);', dict(P=(wp, ''), O=(op, ''), B=(bd, ''), T=(tm, ''), Noi=(tobj(m, 'x_noise'), ''), Dens=(scalar(m, 'Dens', .06, 400), '')), F1)
ME.connect_material_property(d, '', MP.MP_OPACITY); ME.connect_material_property(node(m, U.MaterialExpressionConstant3Vector, -300, -200, constant=U.LinearColor(.07, .06, .055, 1)), '', MP.MP_BASE_COLOR); ME.recompile_material(m); [ACT.destroy_actor(a) for a in actors('SMK_')]
for l in FIRES:
    if l['zone'] in ('avenue', 'plaza'): x, y, z = l['p']; smoke(l['id'], (x + 3.4, y + .2, z), 15, 20)
# the machines were posed at (x, z); bring copies to where they can be met
BOT = dict(sentinel=(('0', '1', '2'), (-3.8, 19.2)), scout=(('3', '4'), (3.8, 17.8)), hunter=(('8', '9'), (5.5, 17.0))); [ACT.destroy_actor(a) for a in actors('B_')]; [a.set_actor_hidden_in_game(True) or a.set_is_temporarily_hidden_in_editor(True) for a in actors('bot_')]
def bot(kind, x, z, yaw=0, y=0):
    ids, (x0, z0) = BOT[kind]
    for a in actors('bot_'):
        if a.get_actor_label().split('__')[0].split('_')[-1] not in ids: continue
        b = ACT.spawn_actor_from_object(a.static_mesh_component.static_mesh, U.Vector(0, 0, 0)); b.set_actor_label('B_' + kind); b.static_mesh_component.set_material(0, a.static_mesh_component.get_material(0)); r = math.radians(yaw); c0 = P(x0, 0, z0); b.set_actor_rotation(U.Rotator(roll=0, pitch=0, yaw=yaw), False); b.set_actor_location(U.Vector(x * 100 - (c0.x * math.cos(r) - c0.y * math.sin(r)), z * 100 - (c0.x * math.sin(r) + c0.y * math.cos(r)), y * 100), False, False)
bot('sentinel', 1.2, -107.5); bot('hunter', -2.6, -109.5, 10); bot('sentinel', 6.5, -113, -15); bot('scout', -5.6, -110, 0, 1.6); bot('sentinel', .4, -29.5, 5); bot('hunter', 5.2, -31, -8); bot('scout', -3.4, -29, 0, 1.4)
look('avenue', (-1.6, 1.7, 26.9), -4, 5, 78); look('plaza', (0, 1.6, -101.5), 0, 5, 66); look('north', (1.6, 1.6, -23.6), 0, 5, 66); look('platform', (0, 1.7, -197), -14, 1, 80); look('lobby', (4.6, 1.7, 39.6), 60, 4, 78)
rain((0, 1.6, -101.5)); [fx(l['id'], (l['p'][0], max(.3, l['p'][1] - 2.3), l['p'][2]), 1.3) for l in FIRES if l['zone'] == 'plaza']
print(LV.save_current_level()); snap('plaza metro platform lobby arcade', 12)
