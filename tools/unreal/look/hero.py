# the detailed first gun: meshes from /work/hero/glb, 4K sheets, and rain that stands on it in beads
HD = '/work/hero/'; HP = '/Game/Street/Hero'
for k in ('vks', 'vkf'):
    for q in ('col', 'orm', 'nrm'):
        t = U.AssetImportTask(); t.filename = f'{HD}{k}_{q}.jpg'; t.destination_path = HP; t.destination_name = f'T_{k}_{q}'; t.automated = True; t.replace_existing = True; t.save = False; bring(t); a = EA.load_asset(f'{HP}/T_{k}_{q}'); a.set_editor_property('srgb', q == 'col'); a.set_editor_property('compression_settings', {'col': U.TextureCompressionSettings.TC_BC7, 'orm': U.TextureCompressionSettings.TC_MASKS, 'nrm': U.TextureCompressionSettings.TC_NORMALMAP}[q]); a.set_editor_property('flip_green_channel', q == 'nrm'); a.set_editor_property('lod_group', U.TextureGroup.TEXTUREGROUP_WEAPON)
BEADS = '''
#define H2(p) frac(sin(float2(dot(p,float2(127.1,311.7)),dot(p,float2(269.5,183.3))))*43758.5453)
float3 nt=float3(Nm.xy*2-1,0); nt.z=sqrt(saturate(1-dot(nt.xy,nt.xy))); float3 N0=normalize(mul(nt,Parameters.TangentToWorld)), Nl=normalize(Nv), a=abs(Nl); float3 A,B; if(a.z>a.x&&a.z>a.y){A=float3(1,0,0);B=float3(0,1,0);} else if(a.x>a.y){A=float3(0,1,0);B=float3(0,0,1);} else {A=float3(1,0,0);B=float3(0,0,1);}
float2 q=float2(dot(P,A),dot(P,B))*10; float2 g=0; float cov=0; float lie=saturate(.35+.65*Parameters.TangentToWorld[2].z);
for(int k=0;k<3;k++){ float s=k==0?6.5:k==1?3.1:1.5; float2 c=q/s+k*17.3, i=floor(c), f=frac(c)-.5; float2 h=H2(i), j=H2(i+41.7); float r=lerp(.10,.34,h.x*h.x); float2 d=f-(j-.5)*(1-2*r)*.9; d*=float2(1+.35*(j.x-.5),1+.35*(j.y-.5)); float l=length(d)/r; float on=step(1-Wet*lie*(k==0?.5:.62),h.y)*step(l,1); float m=on*(1-cov); g+=m*d/r*1.35*smoothstep(1.02,.8,l); cov=max(cov,on*smoothstep(1.0,.88,l)); }
float3 up=TransformLocalVectorToWorld(Parameters,A*g.x+B*g.y); float film=Wet*saturate(Parameters.TangentToWorld[2].z*1.4-.2)*.5; float3 c=pow(Base,1)*lerp(1,Orm.r,.55)*lerp(1,.80,film)*lerp(1,.86,cov);
Ro=lerp(lerp(max(Orm.g,.12),.16,film*.7),.05,cov); Me=Orm.b*(1-cov*.6); Ao=Orm.r; Nn=normalize(lerp(N0,normalize(Parameters.TangentToWorld[2]),cov*.8)+up); return c;'''
m = fresh('M_Hero'); m.set_editor_property('tangent_space_normal', False); uv = node(m, U.MaterialExpressionTextureCoordinate, -1600, 0)
def ts(n, st, y): e = node(m, U.MaterialExpressionTextureSampleParameter2D, -1300, y, parameter_name=n, texture=EA.load_asset(f"{HP}/T_vkf_{dict(Base='col', Orm='orm', Normal='nrm')[n]}"), sampler_type=st); link(uv, '', e, 'UVs'); return e
nr = ts('Normal', ST.SAMPLERTYPE_NORMAL, 600); n01 = custom(m, 'return N*.5+.5;', dict(N=(nr, 'RGB')), y=600)
vn = node(m, U.MaterialExpressionVertexNormalWS, -1600, 1100); nl = node(m, U.MaterialExpressionTransform, -1300, 1100, transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=U.MaterialVectorCoordTransform.TRANSFORM_LOCAL); link(vn, '', nl, '')
s = custom(m, BEADS, dict(Base=(ts('Base', ST.SAMPLERTYPE_COLOR, 0), 'RGB'), Orm=(ts('Orm', ST.SAMPLERTYPE_MASKS, 300), 'RGB'), Nm=(n01, ''), P=(node(m, U.MaterialExpressionLocalPosition, -1300, 900), ''), Nv=(nl, ''), Wet=(scalar(m, 'Wet', .75, 1000), '')), more=(('Ro', F1), ('Me', F1), ('Ao', F1), ('Nn', F3)))
print('hero', [ME.connect_material_property(s, o, p) for o, p in (('return', MP.MP_BASE_COLOR), ('Ro', MP.MP_ROUGHNESS), ('Me', MP.MP_METALLIC), ('Ao', MP.MP_AMBIENT_OCCLUSION), ('Nn', MP.MP_NORMAL))]); ME.recompile_material(m); I = {}
for k in ('vks', 'vkf'):
    n = f'MI_{k}'; I[k] = EA.load_asset(f'{HP}/{n}') if EA.does_asset_exist(f'{HP}/{n}') else AT.create_asset(n, HP, U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(I[k], m); [ME.set_material_instance_texture_parameter_value(I[k], p, EA.load_asset(f'{HP}/T_{k}_{q}')) for p, q in (('Base', 'col'), ('Orm', 'orm'), ('Normal', 'nrm'))]
SMS = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
for n in ('body', 'bolt', 'handle', 'trigger', 'mag'):
    t = U.AssetImportTask(); t.filename = f'{HD}glb/v_vk_{n}.glb'; t.destination_path = f'{HP}/In_{n}'; t.automated = True; t.replace_existing = True; t.save = False; AT.import_asset_tasks([t]); a = next(a for a in (EA.load_asset(str(p)) for p in EA.list_assets(f'{HP}/In_{n}', True)) if isinstance(a, U.StaticMesh)); old = EA.load_asset(f'/Game/Street/Dyn/v_vk_{n}'); bb = lambda q: [round(v, 1) for c in (q.get_bounding_box().min, q.get_bounding_box().max) for v in (c.x, c.y, c.z)]; print(n, bb(a), 'was', bb(old) if old else None)
    for i, sm in enumerate(a.static_materials): a.set_material(i, I['vks' if 'vks' in str(sm.material_slot_name) else 'vkf'])
    ns = a.get_editor_property('nanite_settings'); ns.enabled = False; SMS.set_nanite_settings(a, ns, True); p = f'/Game/Street/Dyn/v_vk_{n}'
    if EA.does_asset_exist(p): EA.delete_asset(p)
    print(EA.rename_asset(a.get_path_name(), p), [str(x.material_slot_name) for x in a.static_materials])
print(EA.save_directory('/Game/Street', only_if_is_dirty=True), 'HERO DONE')
