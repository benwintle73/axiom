# everything that moves: meshes, their materials, the effect materials, and names on the lamps so the game can find them. Runs in the open editor after the look scripts
import json, os, math
DJ = json.load(open('/work/pack/dyn/dyn.json')); DP = '/Game/Street/Dyn'; X = U.MaterialExpressionCustom
if not EA.does_directory_exist(DP): EA.make_directory(DP)
def dtex(n, ch):
    t = U.AssetImportTask(); t.filename = f'/work/pack/dyn/tex/{n}.png'; t.destination_path = '/Game/Street/Tex'; t.destination_name = n; t.automated = True; t.replace_existing = True; t.save = False; AT.import_asset_tasks([t]); a = EA.load_asset('/Game/Street/Tex/' + n); C = U.TextureCompressionSettings
    if not a: print('MISSING', n); return
    if ch == 'normalMap': a.set_editor_property('compression_settings', C.TC_NORMALMAP); a.set_editor_property('srgb', False); a.set_editor_property('flip_green_channel', False)
    elif ch in ('roughnessMap', 'metalnessMap', 'aoMap'): a.set_editor_property('compression_settings', C.TC_MASKS); a.set_editor_property('srgb', False)
    elif ch in ('noise', 'grain', 'book'): a.set_editor_property('srgb', False); a.set_editor_property('compression_settings', C.TC_BC7 if ch != 'noise' else C.TC_VECTOR_DISPLACEMENTMAP); ch == 'book' and a.set_editor_property('mip_gen_settings', U.TextureMipGenSettings.TMGS_NO_MIPMAPS)
[dtex(n, ch) for n, ch in DJ['tex'].items()]
def dfresh(n): # the C++ side asks for these by name, so they are rebuilt in place
    p = f'{DP}/{n}'; m = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(n, DP, U.Material, U.MaterialFactoryNew()); ME.delete_all_material_expressions(m); return m
CO = lambda m, e, o, p: ME.connect_material_property(e, o, p) or print('NOCONNECT', m.get_name(), o, p)
UV = lambda m, i, y=0: node(m, U.MaterialExpressionTextureCoordinate, -1400, y, coordinate_index=i)
def dtexp(m, n, t, st, uv, y): e = node(m, U.MaterialExpressionTextureSampleParameter2D, -1100, y, parameter_name=n, texture=EA.load_asset(t), sampler_type=st); link(uv, '', e, 'UVs'); return e
GRAIN = '''
float3 c=Base*Tint*lerp(1.0.xxx,VC*VC,HasVC); float2 g=0; float gr=0; float2 u=uv;
if(Kind>1.5){ float q=c.r/max(c.g,.002), sk=smoothstep(1.25,1.5,q)*smoothstep(.14,.24,c.r), gl=smoothstep(1.25,1.5,q)*(1-smoothstep(.14,.24,c.r)), cl=1-sk-gl, le=sk+gl; float3 a=Texture2DSample(GL,GLSampler,u*3.1).rgb-.5, b=Texture2DSample(GC,GCSampler,u*2.2).rgb-.5, big=Texture2DSample(GL,GLSampler,u.yx*.8).rgb-.5; g=a.xy*le*1.5+b.xy*cl*1.3; float h=a.b*le*1.1+b.b*cl*1.2; c=lerp(c,float3(.040,.030,.024)*(.7+c.g*2.2),sk); c*=1+h*.8+big.b*.5*le; gr=-h*.25*le+h*.1*cl+sk*.06; }
else if(Kind>.5){ float3 a=Texture2DSample(GM,GMSampler,u*3.3).rgb-.5, b=Texture2DSample(GM,GMSampler,u.yx*9.7+.3).rgb-.5; g=a.xy*.22+b.xy*.16; float h=a.b*.6+b.b*.4; gr=h*.30; c*=1+h*.16-.10*smoothstep(.10,.34,a.b); }
Ro=clamp(lerp(1,Orm.g,HasOrm)*Rough+gr,.05,1); Me=Metal*lerp(1,Orm.b,HasOrm); Ao=lerp(1,Orm.r,HasOrm); Nn=normalize(float3(N.xy*NK+float2(g.x,-g.y),N.z)); return max(c,0);'''
def body(name, kind):
    m = dfresh(name); m.set_editor_property('used_with_nanite', True); m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('used_with_skeletal_mesh', True); uv0 = UV(m, 0); uv = custom(m, 'return float2(uv.x,lerp(uv.y,1-uv.y,FlipV));', dict(uv=(uv0, ''), FlipV=(scalar(m, 'FlipV', 0, 50), '')), F2, x=-1250)
    base = dtexp(m, 'Base', BASE_W, ST.SAMPLERTYPE_COLOR, uv, -600); orm = dtexp(m, 'Orm', '/Game/Street/Tex/city_stone_o', ST.SAMPLERTYPE_MASKS, uv, 100); nrm = dtexp(m, 'Normal', '/Engine/EngineMaterials/FlatNormal', ST.SAMPLERTYPE_NORMAL, uv, 600); emi = dtexp(m, 'Glow', BASE_W, ST.SAMPLERTYPE_COLOR, uv, 900); vc = node(m, U.MaterialExpressionVertexColor, -1100, 1200)
    ps = {k: (scalar(m, k, v, 1400 + 70 * i), '') for i, (k, v) in enumerate(dict(Rough=1, Metal=0, HasOrm=0, HasVC=0, NK=1, Kind=0).items())}
    s = custom(m, GRAIN, dict(uv=(uv, ''), Base=(base, 'RGB'), Tint=(vec(m, 'Color', (1, 1, 1, 1), -900), ''), VC=(vc, ''), Orm=(orm, 'RGB'), N=(nrm, 'RGB'), GL=(tobj(m, 'grain_leather'), ''), GC=(tobj(m, 'grain_cloth'), ''), GM=(tobj(m, 'grain_metal'), ''), **ps), more=(('Ro', F1), ('Me', F1), ('Ao', F1), ('Nn', F3)))
    CO(m, s, 'return', MP.MP_BASE_COLOR); CO(m, s, 'Ro', MP.MP_ROUGHNESS); CO(m, s, 'Me', MP.MP_METALLIC); CO(m, s, 'Nn', MP.MP_NORMAL); CO(m, s, 'Ao', MP.MP_AMBIENT_OCCLUSION)
    CO(m, custom(m, 'return E*T*K;', dict(E=(emi, 'RGB'), T=(vec(m, 'GlowTint', (0, 0, 0, 1), 1300), ''), K=(scalar(m, 'GlowPower', 1, 1350), '')), y=900), '', MP.MP_EMISSIVE_COLOR)
    if kind == 'coat': m.set_editor_property('shading_model', U.MaterialShadingModel.MSM_CLEAR_COAT); CO(m, scalar(m, 'Coat', .33, 1500), '', MP.MP_CUSTOM_DATA0); CO(m, scalar(m, 'CoatRough', .28, 1550), '', MP.MP_CUSTOM_DATA1)
    if kind == 'decal': m.set_editor_property('blend_mode', U.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); CO(m, custom(m, 'return A*lerp(1,V,HasVC);', dict(A=(base, 'A'), V=(vc, 'A'), HasVC=ps['HasVC']), F1), '', MP.MP_OPACITY)
    ME.recompile_material(m); return m
def flat(name, code, ins, blend=U.BlendMode.BLEND_ADDITIVE, alpha=None): # light of its own, nothing falls on it
    m = dfresh(name); m.set_editor_property('shading_model', U.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', blend); m.set_editor_property('two_sided', blend != U.BlendMode.BLEND_OPAQUE); m.set_editor_property('used_with_nanite', blend == U.BlendMode.BLEND_OPAQUE); m.set_editor_property('used_with_instanced_static_meshes', True); i = ins(m); e = custom(m, code, i, more=(('Al', F1),) if alpha else ()); CO(m, e, 'return' if alpha else '', MP.MP_EMISSIVE_COLOR)
    if alpha: CO(m, e, 'Al', MP.MP_OPACITY)
    ME.recompile_material(m); return m
VCN = lambda m: node(m, U.MaterialExpressionVertexColor, -1100, 1200)
DM = {k: body('M_Dyn_' + k, k) for k in ('solid', 'coat', 'decal')}
OPQ = U.BlendMode.BLEND_OPAQUE; DM['glow'] = flat('M_Glow', 'return T.rgb*K;', lambda m: dict(T=(vec(m, 'Tint', (0, 0, 0, 1), 0), ''), K=(scalar(m, 'Gain', 3.6, 100), '')), OPQ)
DM['beam'] = flat('M_Beam', 'return V*V*T.rgb*K;', lambda m: dict(V=(VCN(m), ''), T=(vec(m, 'Tint', (0, 0, 0, 1), 0), ''), K=(scalar(m, 'Gain', 3.0, 100), '')))
DM['screen'] = flat('M_Screen', 'return B*T.rgb*K;', lambda m: dict(B=(dtexp(m, 'Base', '/Engine/EngineResources/Black', ST.SAMPLERTYPE_COLOR, UV(m, 0), 300), 'RGB'), T=(vec(m, 'Tint', (1.9, 1.9, 1.9, 1), 0), ''), K=(scalar(m, 'Gain', 1.6, 100), '')), OPQ)
LENS = '''float2 s=(VP*2-1)*float2(1,-1); float3 v=normalize(float3(s*Tan.xy,-1)); float3 d=float3(dot(v,AX.xyz),dot(v,AY.xyz),dot(v,AZ.xyz)); float2 a=d.xy/max(-d.z,.05); float r=length(a); float2 b=abs(a); float fw=fwidth(r)+1e-6;
#define LN(D,w) (1-smoothstep((w),(w)+fw*1.4,(D)))
float k; float3 c; if(Gun<.5){ k=LN(r,.0017); k=max(k,LN(abs(r-.031),.0005)*step(.018,a.y)); k=max(k,LN(b.y,.00045)*step(.027,b.x)*step(b.x,.044)); k=max(k,LN(b.x,.00045)*step(a.y,-.030)*step(-.040,a.y)); c=lerp(float3(2.2,3.7,4.6),float3(5.4,1.5,.5),LN(r,.0017)); } else { k=LN(r,.0024); float2 d2=b-float2(.050,.040); float bx=abs(max(d2.x,d2.y)); k=max(k,LN(bx,.0010)*step(.026,b.x)*step(.018,b.y)); c=float3(5.6,2.5,.30); }
float halo=exp(-r*130)*.02; float2 q=uv*2-1; float p=Gun<.5?3:4.4; float edge=pow(pow(abs(q.x),p)+pow(abs(q.y),p),1/p), rim=smoothstep(.86,1,edge); float sheen=smoothstep(.55,0,abs(q.x*.7+q.y-.75))*.5; Al=min(1,k)*.85+rim*.12; return (c*(k+halo)+float3(.0004,.0010,.0013)*sheen+float3(.0010,.0030,.0042)*rim)*K;'''
DM['lens'] = flat('M_Lens', LENS, lambda m: dict(VP=(node(m, U.MaterialExpressionScreenPosition, -1100, 0), 'ViewportUV'), uv=(UV(m, 0), ''), Tan=(vec(m, 'Tan', (.9, .5, 0, 0), 100), ''), AX=(vec(m, 'AxX', (1, 0, 0, 0), 200), ''), AY=(vec(m, 'AxY', (0, 1, 0, 0), 300), ''), AZ=(vec(m, 'AxZ', (0, 0, 1, 0), 400), ''), Gun=(scalar(m, 'Gun', 0, 500), ''), K=(scalar(m, 'Gain', 1.4, 600), '')), U.BlendMode.BLEND_ALPHA_COMPOSITE, True)
# ---- effects. A packed quad says in its colour which effect it is (C++: Effects)
def fxin(m): return dict(U0=(UV(m, 0), ''), A=(UV(m, 1, 100), ''), B=(UV(m, 2, 200), ''), D=(UV(m, 3, 300), ''), VC=(VCN(m), 'RGB'), VA=(VCN(m), 'A'), T=(node(m, U.MaterialExpressionTime, -1100, 400), ''), SD=(node(m, U.MaterialExpressionSceneDepth, -1100, 500), 'R'), PD=(node(m, U.MaterialExpressionPixelDepth, -1100, 600), ''), Noi=(tobj(m, 'fx_noise'), ''), Book=(tobj(m, 'fx_flame' if 'Add' in m.get_name() else 'fx_smoke'), ''), K=(scalar(m, 'Gain', 3.2, 700), ''), Fire=(scalar(m, 'Fire', 1.0, 800), ''))
HEAD = '''#define NZ(u) Texture2DSampleLevel(Noi,NoiSampler,(u),0)
int id=(int)floor(VC.r*16); float2 vU=U0; float soft=saturate((SD-PD)/30); '''
FLIP = '''float ft=frac(TIME/64)*64; int f0=(int)floor(ft), f1=(f0+1)%64; float2 fu=clamp(float2(vU.x*.5+.5,.5-vU.y*.5),.004,.996); float4 bk=lerp(Texture2DSampleLevel(Book,BookSampler,(float2(f0%8,f0/8)+fu)/8,0),Texture2DSampleLevel(Book,BookSampler,(float2(f1%8,f1/8)+fu)/8,0),frac(ft)); '''
FLASH = '''float2 p=vU; float r=length(p), a=atan2(p.y,p.x)+sd*6.28; float n=NZ(float2(a*.16+sd,r*.35-k*.25+sd*3)).r, n2=NZ(p*.55+sd*7).g; float s=0; for(int i=0;i<7;i++){ if(i>=spk) break; float fi=i; float h1=frac(sin((sd+fi)*91.17)*4375.5), h2=frac(sin((sd*3.1+fi*1.7)*91.17)*4375.5); float c0=fi/spk*6.283+(h1-.5)*.9, L=.45+.55*h2; float d=abs(atan2(sin(a-c0),cos(a-c0))); s+=pow(max(0,1-r/L),1.6)*exp(-d*d*(26+160*r*r))*(.6+n*.8); } float core=exp(-r*r*26)*1.7+exp(-r*r*6)*.38*n2*1.6, ball=smoothstep(.62,.08,r+(n-.5)*.42)*.55; float e=(s*1.5+core+ball)*(1-k)*smoothstep(1,.72,r); o=e*lerp(float3(1,.30,.06),float3(1,.80,.48),saturate(e*.75))*11;'''
ADD = HEAD + '''float3 o=0; float3 rgb=float3(A,B.x);
if(id==0){ float d=1-abs(vU.x); o=rgb*d*d*smoothstep(-1,-.2,vU.y)*smoothstep(1,.7,vU.y); }
else if(id==1){ float x=1-abs(vU.x), y=vU.y*.5+.5, core=pow(x,5), g=x*x*.22; o=(rgb*(core+g)+core*.5*y)*y*y*smoothstep(1,.93,y); }
else if(id==2){ float k=A.x, sd=A.y, spk=B.x; ''' + FLASH + ''' if(B.y>.5) o*=float3(1.15,.62,.5); }
else if(id==3){ float r=length(vU), k=B.y, kd=D.x, a=0; if(r<=1){ float n=NZ(vU*.4+D.y*7).r; if(kd<.5){ float w=1-exp(-k*5); float2 p=vU*4.5; p.x*=1.1547; float fx=floor(p.x); p.y+=(fx-2*floor(fx/2))*.5; p=abs(frac(p)-.5); float hx=abs(max(p.x*1.5+p.y,p.y*2)-1); a=(smoothstep(.16,0,hx)*1.3+.22)*smoothstep(.34,0,abs(r-w*.8))+exp(-r*r*30)*(1-k)*2; a*=(1-k)*smoothstep(1,.75,r); } else if(kd<1.5){ float w=1-pow(1-k,3); a=smoothstep(.10,0,abs(r-w*.93))*(.5+n)+smoothstep(.4,0,w*.93-r)*step(r,w*.93)*.16; a*=(1-k)*(1-k); } else a=smoothstep(1,.15,r+(n-.5)*.5)*(1-k)*(1-k); } o=rgb*a; }
else if(id==4){ float r=length(vU), k=D.x; if(r<1){ float a=exp(-r*r*38)*1.6+exp(-r*5)*.30*(1-r), s=exp(-abs(vU.y)*60)*exp(-abs(vU.x)*4)*B.y; o=rgb*(a+s)*(1-k*k)*smoothstep(1,.8,r); } }
else if(id==5){ float x=1-abs(vU.x), c=pow(x,9); o=rgb*(c+x*x*.10)+c*c*6*saturate(dot(rgb,1)); }
else if(id==6){ float k=A.x, sd=A.y, x=vU.y*.5+.5, n=NZ(float2(vU.x*.3+sd,x*.5-k*.4+sd*5)).r, w=lerp(.18,.75,x); float e=smoothstep(w,0,abs(vU.x)+(n-.5)*.5*x)*pow(1-x,1.5)*smoothstep(0,.06,x)*smoothstep(1,.6,x+(n-.5)*.5)*smoothstep(1,.6,abs(vU.x))*(1-k)*1.5; o=e*lerp(float3(1,.28,.05),float3(1,.82,.5),saturate(e))*9; }
else if(id==7){ o=float3(9,2.7,.45)*A.x*smoothstep(1,.1,length(vU)); }
else if(id==8){ #TIME# float3 q=bk.rgb*bk.rgb*4; o=q*A.y*Fire*soft*1.25; }
return max(o,0)*K;'''.replace('#TIME#', FLIP.replace('TIME', '(A.x*30)'))
FXA = flat('M_FxAdd', ADD, fxin); FXA.set_editor_property('enable_responsive_aa', True); ME.recompile_material(FXA)
SOFT = HEAD + '''float3 e=0; Al=0; Ba=0;
if(id<=1){ float k=B.y, sd=D.x, r=length(vU), a; float3 c=float3(A,B.x); if(id==1){ a=step(abs(vU.x)+abs(vU.y)*.7+.3*abs(vU.x*vU.y),.8)*smoothstep(1,.8,k); c*=.6+.8*step(0,vU.x*.6+vU.y); } else { float2 q=vU*.26+sd*7.3; float n=NZ(q+k*.05).r*.62+NZ(q*2.7-k*.09).g*.38; a=smoothstep(1,.1,r)*smoothstep(.30+k*.28,.72+k*.12,n+(1-r)*.32); a*=(1-k)*smoothstep(0,.04,k+.015)*saturate((SD-PD)/12); c*=.7+.6*smoothstep(-.8,.9,vU.y+n-.5); } Al=a*VA; e=c*Al*.45; Ba=saturate(c*1.1); }
else if(id==2){ float x=vU.x, n=NZ(float2(x*.22+VC.g*.5+vU.y*.1,VC.g*.9+vU.y*.3-T*.05)).r, n2=NZ(float2(x*.5,VC.g*2.3+vU.y*.5)).g; float a=smoothstep(1,.15,abs(x)+(n-.5)*.7)*lerp(vU.y,A.x,.5)*(.35+1.1*n*n2*1.6); Al=clamp(a,0,.8); float3 c=float3(A.y,B.x,B.y)*(.8+n*.5); e=c*Al*.6; Ba=c; }
else if(id==3){ float r=length(vU)+(1-B.y)*.5*sin(vU.x*5+vU.y*3)*vU.y; if(r<=1){ float a=smoothstep(1,lerp(.55,.1,B.y),r)*A.x; float3 c=float3(D,VC.b)*(.8+.5*step(0,vU.y))+float3(.9,1.1,1.35)*B.x*B.y*5; float em=A.y; e=lerp(c*a*.6,float3(8,2.2,.35)*a,step(.01,em)*em); Al=a*lerp(.85,.25,B.y)*(1-step(.01,em)); Ba=c; } }
else if(id==4){ #TIME# float a=saturate(bk.r*1.05)*A.y*saturate((SD-PD)/90)*.92; Al=a; float h=vU.y*.5+.5; e=a*(float3(1.0,.30,.055)*bk.b*bk.b*1.5*Fire+float3(.010,.012,.016)*(.4+1.2*bk.g)); Ba=float3(.050,.047,.045)*(.35+.9*bk.g+.4*bk.a); }
Em=max(e,0)*K; return Ba;'''.replace('#TIME#', FLIP.replace('TIME', '(A.x*30)'))
m = dfresh('M_FxSoft'); m.set_editor_property('blend_mode', U.BlendMode.BLEND_ALPHA_COMPOSITE); m.set_editor_property('two_sided', True); m.set_editor_property('translucency_lighting_mode', U.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL); s_ = custom(m, SOFT.replace('return Ba;', 'return Ba*Al;'), fxin(m), more=(('Al', F1), ('Em', F3), ('Ba', F3))); CO(m, s_, 'return', MP.MP_BASE_COLOR); CO(m, s_, 'Em', MP.MP_EMISSIVE_COLOR); CO(m, s_, 'Al', MP.MP_OPACITY); CO(m, scalar(m, 'Rough', 1, 900), '', MP.MP_ROUGHNESS); CO(m, scalar(m, 'Spec', 0, 950), '', MP.MP_SPECULAR); ME.recompile_material(m)
PULSE = '''float3 V=normalize(CP-P); float f=1-abs(dot(V,normalize(N))); float3 q=normalize(N).xzy, w=pow(abs(q),5); w/=w.x+w.y+w.z;
#define NZ(u) Texture2DSampleLevel(Noi,NoiSampler,(u),0)
float3 g=float3(NZ(q.yz*.55+Sd).r,NZ(q.zx*.55+Sd*2).r,NZ(q.xy*.55+Sd*3).r), g2=float3(NZ(q.yz*1.3-Sd-Kk*.2).g,NZ(q.zx*1.3-Sd-Kk*.2).g,NZ(q.xy*1.3-Sd-Kk*.2).g); float R=length(P-O); float inside=distance(CP,O)<R?.32:1; float vein=dot(w,smoothstep(.030,0,abs(g-.5))+.5*smoothstep(.022,0,abs(g2-.5))); float a=pow(f,4)*.9+vein*(.18+f)*.8+.02; a*=inside*(1-Kk)*(1-Kk)*smoothstep(0,50,distance(CP,P))*step(0,P.z); return lerp(float3(.30,1.25,3.6),float3(3.2,5.2,7),saturate(vein*.8+pow(f,8)))*a*K;'''
flat('M_Pulse', PULSE, lambda m: dict(P=(node(m, U.MaterialExpressionWorldPosition, -1100, 0), ''), N=(node(m, U.MaterialExpressionVertexNormalWS, -1100, 100), ''), CP=(node(m, U.MaterialExpressionCameraPositionWS, -1100, 200), ''), O=(node(m, U.MaterialExpressionObjectPositionWS, -1100, 300), ''), Noi=(tobj(m, 'fx_noise'), ''), Kk=(scalar(m, 'K', 2, 400), ''), Sd=(scalar(m, 'Seed', 0, 500), ''), K=(scalar(m, 'Gain', 3.2, 600), '')))
# ---- one instance per look, then the meshes
DI = {}
def inst(q, key):
    n = 'MI_' + (q['name'] or key); kind = 'glow' if any(k in key for k in ('_glow', '_heat')) and 'charge' not in key or key.endswith('_light') else 'beam' if 'beam' in key else 'screen' if key.endswith('_screen') else 'lens' if key.endswith('_lens') else 'decal' if q['transparent'] else 'coat' if (q.get('clearcoat') or 0) > .1 else 'solid'
    tx = q['tex']; n = 'MI_' + '_'.join(str(v) for v in (q['name'] or key, *(tx.get('map') or '').split('_')[-2:]) if v) if q['name'] == 'machine' else n; n = n if kind not in ('glow', 'beam', 'lens', 'screen') else 'MI_' + key.split('_b')[0] if kind == 'glow' else 'MI_' + key
    if n in DI: return DI[n]
    p = f'{DP}/{n}'; i = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(n, DP, U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(i, DM[kind]); DI[n] = i; V = lambda a, v: ME.set_material_instance_scalar_parameter_value(i, a, float(v)); C = lambda a, c: ME.set_material_instance_vector_parameter_value(i, a, U.LinearColor(*[float(v) for v in c[:3]], 1))
    if kind == 'lens': V('Gun', 1 if '_bk_' in key else 0)
    elif kind in ('glow', 'beam'): C('Tint', [a * (q.get('ei') or 1) for a in q['emissive']] if q.get('emissive') and max(q['emissive']) > 0 else q['color'] or (1, 1, 1))
    elif kind != 'screen':
        T = lambda a, k: tx.get(k) and ME.set_material_instance_texture_parameter_value(i, a, EA.load_asset('/Game/Street/Tex/' + tx[k])); T('Base', 'map'); T('Normal', 'normalMap'); T('Orm', 'roughnessMap'); C('Color', q['color']); V('Rough', q['rough']); V('Metal', q['metal']); V('HasOrm', 1 if tx.get('roughnessMap') else 0); V('HasVC', 1 if q['vc'] else 0); V('NK', abs((q.get('normalScale') or [1])[0])); V('FlipV', 0 if (tx.get('map') or '').startswith(('weapons', 'enemy')) else 1); V('Kind', 2 if 'hand' in (q['name'] or '') else 1 if 'weapon' in (q['name'] or '') else 0)
        if q.get('emissive') and max(q['emissive']) > 0 and q['name'] != 'machine': C('GlowTint', q['emissive']); V('GlowPower', (q['ei'] or 1) * 1.6); T('Glow', 'emissiveMap')
    ME.update_material_instance(i); return i
import time as _t; t0 = _t.time(); ts = []
for d in DJ['list']:
    if d['key'] == 'hand': continue
    t = U.AssetImportTask(); t.filename = f"/work/pack/dyn/{d['key']}.glb"; t.destination_path = '/Game/Street/DynIn/' + d['key']; t.automated = True; t.save = False; t.replace_existing = True; ts.append((d, t))
AT.import_asset_tasks([t for _, t in ts]); SMS = U.get_editor_subsystem(U.StaticMeshEditorSubsystem); bad = 0; print('imported', round(_t.time() - t0))
for d, t in ts:
    a = next((a for a in (EA.load_asset(str(p)) for p in EA.list_assets('/Game/Street/DynIn/' + d['key'], True)) if isinstance(a, U.StaticMesh)), None)
    if not a: print('NOMESH', d['key']); bad += 1; continue
    b = a.get_bounding_box(); w = [d['min'][0], d['min'][2], d['min'][1]]; g = [b.min.x / 100, b.min.y / 100, b.min.z / 100]
    if max(abs(p - q) for p, q in zip(w, g)) > .02: print('AXES?', d['key'], [round(v, 3) for v in w], [round(v, 3) for v in g]); bad += 1
    a.set_material(0, inst(d['mat'], d['key'])); solid = not d['mat']['transparent']; nn = a.get_editor_property('nanite_settings'); nn.enabled = solid and d['tris'] > 400; SMS.set_nanite_settings(a, nn, True); p = f"{DP}/{d['key']}"
    if EA.does_asset_exist(p): EA.delete_asset(p)
    if not EA.rename_asset(a.get_path_name(), p): print('NORENAME', d['key']); bad += 1
h = next(d for d in DJ['list'] if d['key'] == 'hand'); t = U.AssetImportTask(); t.filename = '/work/pack/dyn/hand.glb'; t.destination_path = '/Game/Street/DynIn/hand'; t.automated = True; t.save = False; t.replace_existing = True; AT.import_asset_tasks([t]); L = [EA.load_asset(str(p)) for p in EA.list_assets('/Game/Street/DynIn/hand', True)]; print('hand', [(type(a).__name__, a.get_name()) for a in L]); sk = next((a for a in L if isinstance(a, U.SkeletalMesh)), None)
if sk:
    mm = sk.get_editor_property('materials'); mm[0].set_editor_property('material_interface', inst(h['mat'], 'hand')); sk.set_editor_property('materials', mm)
    if EA.does_asset_exist(DP + '/hand'): EA.delete_asset(DP + '/hand')
    EA.rename_asset(sk.get_path_name(), DP + '/hand')
n = 0
for a in actors('L_'): a.set_editor_property('tags', ['lamp:' + a.get_actor_label()[2:]]); n += 1
[ACT.destroy_actor(a) for p in ('B_', 'bot_', 'FX_', 'SMK_', 'RAIN_', 'CAM_') for a in actors(p)]
print('lamps', n, 'bad', bad, LV.save_current_level(), EA.save_directory('/Game/Street', only_if_is_dirty=True), 'DYN DONE', round(_t.time() - t0))
