# Machines that have been out in the rain: beads and runs of water, scratches down to the primer, road dirt from the feet up. After dynmat.py and dyn.py (hero.py has the same beads on the gun)
import re
DP = '/Game/Street/Dyn'; NRM = EA.load_asset('/Game/Street/Scan/s_green_metal_rust_nor'); SCR = EA.load_asset('/Game/Street/Scan/s_concrete_floor_worn_001_disp')
BOT = '''
#define H2(p) frac(sin(float2(dot(p,float2(127.1,311.7)),dot(p,float2(269.5,183.3))))*43758.5453)
#define NO(u) Texture2DSampleLevel(Noi,NoiSampler,(u),0)
float3 nt=float3(Nm.xy*NK,Nm.z), Vn=normalize(Parameters.TangentToWorld[2]), N0=normalize(mul(normalize(nt),Parameters.TangentToWorld)), Nl=normalize(Nv), a=abs(Nl); float3 A,B; if(a.z>a.x&&a.z>a.y){A=float3(1,0,0);B=float3(0,1,0);} else if(a.x>a.y){A=float3(0,1,0);B=float3(0,0,1);} else {A=float3(1,0,0);B=float3(0,0,1);}
float2 u=float2(dot(P,A),dot(P,B)); float D=Parameters.ScreenPosition.w, near=smoothstep(700,250,D), id=dot(Parameters.TangentToWorld[2],0)+Seed;
float2 g=0; float cov=0; float lie=saturate(.45+.55*Vn.z); float2 q=u*10;
if(near>.01){ for(int k=0;k<3;k++){ float s=k==0?14:k==1?7.5:4; float2 c=q/s+k*17.3+id, i=floor(c), f=frac(c)-.5; float2 h=H2(i), j=H2(i+41.7); float r=lerp(.10,.32,h.x*h.x); float2 d=f-(j-.5)*(1-2*r)*.9; d*=float2(1+.3*(j.x-.5),1-.35*(1-lie)); float l=length(d)/r; float on=step(1-Wet*lie*(k==0?.42:.55),h.y)*step(l,1); float m=on*(1-cov); g+=m*d/r*1.2*smoothstep(1.02,.8,l); cov=max(cov,on*smoothstep(1.0,.88,l)); } }
float2 ru=float2(u.x*.16,u.y*.022+id); float run=smoothstep(.60,.70,NO(ru).r*.65+NO(ru*float2(3.1,1.7)).g*.35)*(1-abs(Vn.z))*Wet; // water that ran down
float sc=Texture2DSample(Scr,ScrSampler,u/46+.13).r, wide=NO(u*.021+id).r*.6+NO(u*.07+.4).g*.4; float white=smoothstep(.18,.42,dot(Base,.333)); float cut=smoothstep(.60,.78,abs(sc-.5)*2.2+.35*wide+.12)*white; float2 dn=(Texture2DSample(Dnt,DntSampler,u/60).xy*2-1)*.55;
float ao=lerp(1,Orm.r,HasOrm), dirt=saturate(smoothstep(.95,.45,ao)*.55+smoothstep(62,8,P.z)*HasOrm*smoothstep(.30,.62,wide+(1-P.z/62)*.25)*.85+smoothstep(.55,.75,wide)*.28);
float3 c=Base*Tint*lerp(1.0.xxx,VC*VC,HasVC)*lerp(1,ao,.45); c=lerp(c,float3(.12,.125,.13),cut*.75); c=lerp(c,float3(.052,.044,.036),dirt*.72); c*=lerp(1,.84,max(cov,run)*(1-white*.3));
float r=saturate(lerp(1,Orm.g,HasOrm)*Rough); r=lerp(r,.55,cut); r=lerp(r,.72,dirt*.8); r=lerp(r,.14,Wet*saturate(Vn.z*1.4-.2)*.45*(1-dirt*.5)); r=lerp(r,.07,max(cov,run*.8));
float3 up=TransformLocalVectorToWorld(Parameters,A*g.x+B*g.y), dw=TransformLocalVectorToWorld(Parameters,A*dn.x+B*dn.y);
Ro=clamp(r,.05,1); Me=Metal*lerp(1,Orm.b,HasOrm)*(1-dirt*.8)*(1-cov*.6); Ao=ao; Nn=normalize(lerp(N0,Vn,cov*.8)+dw*(1-cov)+up); return max(c,0);'''
m = fresh('M_Bot'); m.set_editor_property('tangent_space_normal', False); [m.set_editor_property('used_with_' + k, True) for k in ('nanite', 'instanced_static_meshes', 'skeletal_mesh')]
uv0 = node(m, U.MaterialExpressionTextureCoordinate, -1600, 0); fv = custom(m, 'return float2(uv.x,lerp(uv.y,1-uv.y,F));', dict(uv=(uv0, ''), F=(scalar(m, 'FlipV', 0, 50), '')), F2, x=-1450)
def ts(n, t, st, y): e = node(m, U.MaterialExpressionTextureSampleParameter2D, -1200, y, parameter_name=n, texture=EA.load_asset(t), sampler_type=st); link(fv, '', e, 'UVs'); return e
vn = node(m, U.MaterialExpressionVertexNormalWS, -1600, 1100); nl = node(m, U.MaterialExpressionTransform, -1300, 1100, transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=U.MaterialVectorCoordTransform.TRANSFORM_LOCAL); link(vn, '', nl, ''); vc = node(m, U.MaterialExpressionVertexColor, -1200, 1200)
ps = {k: (scalar(m, k, v, 1400 + 70 * i), '') for i, (k, v) in enumerate(dict(Rough=1, Metal=0, HasOrm=0, HasVC=0, NK=1, Wet=.6, Seed=0).items())}
tx = lambda t, st, y: (node(m, U.MaterialExpressionTextureObject, -1200, y, texture=t, sampler_type=st), '')
s = custom(m, BOT, dict(Base=(ts('Base', BASE_W, ST.SAMPLERTYPE_COLOR, 0), 'RGB'), Orm=(ts('Orm', '/Game/Street/Tex/city_stone_o', ST.SAMPLERTYPE_MASKS, 300), 'RGB'), Nm=(ts('Normal', '/Engine/EngineMaterials/FlatNormal', ST.SAMPLERTYPE_NORMAL, 600), 'RGB'), Tint=(vec(m, 'Color', (1, 1, 1, 1), -300), ''), VC=(vc, ''), P=(node(m, U.MaterialExpressionLocalPosition, -1300, 900), ''), Nv=(nl, ''), Noi=(tobj(m, 'x_noise'), ''), Dnt=tx(NRM, ST.SAMPLERTYPE_NORMAL, 2200), Scr=tx(SCR, ST.SAMPLERTYPE_MASKS, 2300), **ps), more=(('Ro', F1), ('Me', F1), ('Ao', F1), ('Nn', F3)))
print('BOT', [ME.connect_material_property(s, o, p) for o, p in (('return', MP.MP_BASE_COLOR), ('Ro', MP.MP_ROUGHNESS), ('Me', MP.MP_METALLIC), ('Ao', MP.MP_AMBIENT_OCCLUSION), ('Nn', MP.MP_NORMAL))]); ME.recompile_material(m); EA.save_loaded_asset(m); L = []
for p in EA.list_assets(DP, False):
    n = str(p).split('/')[-1].split('.')[0]
    if not re.match(r'MI_(machine_(?!glow|heat)|greave$|tuned$)', n): continue
    i = EA.load_asset(str(p)); ME.set_material_instance_parent(i, m); ME.set_material_instance_scalar_parameter_value(i, 'Seed', len(L) * 3.7); ME.update_material_instance(i); EA.save_loaded_asset(i); L.append(n)
print('WEARING', L, EA.save_directory('/Game/Street', only_if_is_dirty=True), 'ROBOT DONE')
