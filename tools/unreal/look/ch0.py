# The hospital: its materials by name (the game's own recipes from src/level/cold/materials.js, with scanned surfaces over them), glass, lamps, windows, sky, haze, exposure, and the cards of steam, snow and dust.
# After dynmat.py and dyn.py, in the same editor. Run again whenever something changes: it clears what it put there. FIRST LOOK, written without an engine at hand: everything that can fail says so and goes on.
#   scans first:  python3 tools/unreal/scans.py /work/scan $(python3 tools/unreal/look/ch0.py)
SCANS = 'painted_plaster_wall peeling_painted_wall ceiling_interior concrete_wall_003 linoleum_brown terracotta_floor_tiles interior_tiles red_brick concrete_floor_worn_001 green_metal_rust rusty_metal_04 metal_plate_02 oak_veneer_01 wood_table_worn cotton_jersey waffle_pique_cotton snow_02'.split()
try: import unreal as U
except ImportError: print(*SCANS); raise SystemExit
import json, os, math
DP = '/game/street/dyn'.replace('/game/street/dyn', '/Game/Street/Dyn'); DJ = json.load(open('/work/pack/dyn/dyn.json')); D3 = '/work/scan/'; MN = json.load(open(D3 + 'means.json')); CS = U.TextureCompressionSettings; GL = {'said': set()}
AT_ = json.load(open('/work/repo/assets/textures/mc_atlas.json'))['decals']; Mx = U.MaterialExpression
def put(o, **kw): # one wrong name must not cost the whole run
    for k, v in kw.items():
        try: o.set_editor_property(k, v)
        except Exception as e: print('NOPROP', type(o).__name__, k, str(e)[:90])
def out(m, e, o, p): return ME.connect_material_property(e, o, p) or print('NOCONNECT', m.get_name(), o, p)
def ours(n): # rebuilt in place: the C++ side and the meshes ask for these by name
    p = f'{DP}/{n}'; m = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(n, DP, U.Material, U.MaterialFactoryNew()); ME.delete_all_material_expressions(m); return m
def scan(n, k):
    f = next(f for f in (f'{D3}{n}_{k}.jpg', f'{D3}{n}_{k}.png') if os.path.exists(f)); t = U.AssetImportTask(); t.filename = f; t.destination_path = '/Game/Street/Scan'; t.destination_name = f's_{n}_{k}'; t.automated = True; t.save = True; t.replace_existing = True; bring(t); a = EA.load_asset(f'/Game/Street/Scan/s_{n}_{k}'); w = dict(diff=(True, CS.TC_DEFAULT), nor=(False, CS.TC_NORMALMAP), arm=(False, CS.TC_MASKS), disp=(False, CS.TC_MASKS))[k]
    if a.get_editor_property('srgb') != w[0] or a.get_editor_property('compression_settings') != w[1]: a.set_editor_property('srgb', w[0]); a.set_editor_property('compression_settings', w[1]); EA.save_loaded_asset(a)
    return a
SC = {(n, k): scan(n, k) for n in SCANS for k in ('diff', 'nor', 'arm')}; lum = lambda n: max(sum(MN[n]) / 3, .001)
for n, ch in S['tex'].items(): # pictures are read upside down here, so their green stays as it is (whole.py)
    if ch == 'normalMap': EA.load_asset('/Game/Street/Tex/' + n).set_editor_property('flip_green_channel', False)
NOISE = EA.load_asset('/Game/Street/Tex/city_noise'); CARDS = EA.load_asset('/Game/Street/Tex/mc_cards')
# ---- the numbers of the game: one collection, written by the link every frame (src/unreal/cold.js: state)
STATE = dict(power=(1, 1, 1, 1), hot0=(1, 1, 1, 1), hot1=(1, 1, 0, 0), news=tuple(AT_['news0']), order=tuple(AT_['order0']), clock=(2.52, 0, 0, 0), dawn=(0, 0, 0, 0), tv=(1, 0, 0, 0), time=(12.3, 0, 0, 0), torchOn=(0, 0, 0, 0), torch=(0, 1, 0, 0), beam=(0, 0, -1, 0), torchC=(1.06, .90, .66, 1), back=(0, 0, 0, 0), backC=(0, 0, 0, 0), steam=(1, 1, 1, 0), snow=(-9, 1.8, 12, 1), amb=(.13, .165, .22, 0), room=(.05, .062, .085, 0), fog=(.003, .003, .3, 1.2), exp=(1.6, 0, 0, 0))
p_ = DP + '/MPC_State'; MPC = EA.load_asset(p_) if EA.does_asset_exist(p_) else AT.create_asset('MPC_State', DP, U.MaterialParameterCollection, U.MaterialParameterCollectionFactoryNew())
def state(**kw): # stills: the moment they are taken in. The link overrides all of it in the running game
    L = list(MPC.get_editor_property('vector_parameters')); have = {str(q.get_editor_property('parameter_name')): q for q in L}
    for k, v in kw.items():
        q = have.get(k)
        if q is None: q = U.CollectionVectorParameter(); q.set_editor_property('parameter_name', k); L.append(q); have[k] = q
        q.set_editor_property('default_value', U.LinearColor(*[float(x) for x in (tuple(v) + (0, 0, 0, 0))[:4]]))
    MPC.set_editor_property('vector_parameters', L)
state(**STATE); EA.save_loaded_asset(MPC); print('STATE', len(MPC.get_editor_property('vector_parameters')), 'numbers')
# ---- one way to make every surface. Only what a recipe mentions is wired in
HEAD = '''float3 p=float3(P.x,P.z,P.y)*.01, n=float3(N.x,N.z,N.y), v2=VC*VC;
#define NO(u) Texture2DSampleLevel(Noi,NoiSampler,(u),0).rg
#define CARD(u) Texture2DSample(Crd,CrdSampler,float2((u).x,1-(u).y))
float2 v0=abs(n.y)>.75?p.xz:float2(p.x+p.z,p.y), k0=NO(v0*.23), k1=NO(v0.yx*.91+.37); float wx=p.x+p.z, y=p.y, side=1-smoothstep(.3,.6,abs(n.y)); float3 c=1; float r=1, me=0, w=0, em1=0; Dn=0; Dt=0; Em=0; Al=1;
'''
WORLD = '''float3 an=abs(N); float2 u; float3 U3,V3; if(an.z>.6){ u=P.xy; U3=float3(1,0,0); V3=float3(0,-1,0); } else if(an.x>an.y){ u=float2(P.y,-P.z); U3=float3(0,1,0); V3=float3(0,0,1); } else { u=float2(P.x,-P.z); U3=float3(1,0,0); V3=float3(0,0,1); }
u*=.01; float2 q=u/#SIZE#; float3 sa=Texture2DSample(SA,SASampler,q).rgb, so=Texture2DSample(SR,SRSampler,q).rgb; float2 sn=Texture2DSample(SN,SNSampler,q).xy*2-1; float sl=dot(sa,.333)/#MEAN#, s2=dot(Texture2DSample(SA,SASampler,float2(q.y,-q.x)*.41+.37).rgb,.333)/#MEAN#; sl=lerp(sl,s2,.35); Dn=(U3*sn.x+V3*sn.y)*#BUMP#;
'''
ALONG = '''float2 q=float2(uv.x,-uv.y)*#SIZE#; float3 sa=Texture2DSample(SA,SASampler,q).rgb, so=Texture2DSample(SR,SRSampler,q).rgb; float2 sn=Texture2DSample(SN,SNSampler,q).xy*2-1; float sl=dot(sa,.333)/#MEAN#; Dt=sn*#BUMP#;
'''
TAIL = ''' float du=#DUST#*smoothstep(.4,.95,n.y)*smoothstep(.2,.7,k0.x*.6+k1.y*.4); c=lerp(c,float3(.26,.24,.20),du*.6); r=lerp(r,.95,du*.8); Ro=clamp(r,.04,1); Me=saturate(me); return saturate(max(c,0));'''
TINT = 'c=Ba*#TINT#*v2*(.74+.26*A); r=Or.g*#ROUGH#; '; PLAIN = 'c=#TINT#*v2*(.74+.26*A); r=#ROUGH#; '
REG = '(p.z>2?Pw.x:p.z>-36?Pw.y:p.z>-58.5?Pw.z:p.z<-80?Pw.w:1.0)'; EG = 1.3 # what shines by itself, in the measure of the lamps (four times the game's candela, divided by pi)
TX = {}
for q in S['mats']: TX.setdefault(q['src'], (q, {k: v[0] for k, v in (q.get('tex') or {}).items()}))
for d in DJ['list']:
    if d['mat']['name'].startswith('mc_'): TX.setdefault(d['mat']['name'], (d['mat'], d['mat']['tex']))
MADE = {}
def surf(name, code, sc=None, size=1.0, bump=1.0, dust=.25, nk=None, moving=False, blend=None, two=False, unlit=False, world=False, flipv=True, extra=()):
    src, tx = TX.get('mc_' + name, ({}, {})); m = ours('M_mc_' + name + ('_d' if moving else '')); col = src.get('color') or (1, 1, 1); f3 = lambda c: 'float3(%s)' % ','.join('%.5f' % v for v in c)
    code = HEAD + ((WORLD if world else ALONG) if sc else '') + code + TAIL
    for a, b in {'#SIZE#': '%.4f' % size, '#MEAN#': '%.4f' % (lum(sc) if sc else 1), '#BUMP#': '%.3f' % bump, '#DUST#': '%.3f' % dust, '#TINT#': f3(col), '#ROUGH#': '%.3f' % src.get('rough', 1), '#METAL#': '%.3f' % src.get('metal', 0), '#REG#': REG, '#EG#': '%.3f' % EG}.items(): code = code.replace(a, b)
    BM = U.BlendMode; m.set_editor_property('tangent_space_normal', False); m.set_editor_property('blend_mode', blend or BM.BLEND_OPAQUE); m.set_editor_property('two_sided', two); m.set_editor_property('shading_model', U.MaterialShadingModel.MSM_UNLIT if unlit else U.MaterialShadingModel.MSM_DEFAULT_LIT); put(m, used_with_nanite=blend != BM.BLEND_TRANSLUCENT, used_with_skeletal_mesh=True, used_with_instanced_static_meshes=True)
    if blend == BM.BLEND_TRANSLUCENT: put(m, translucency_lighting_mode=U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    if blend == BM.BLEND_MASKED: put(m, opacity_mask_clip_value=.45)
    X = U; y = [0]
    def nd(cls, **p): y[0] += 90; return node(m, cls, -2300, y[0], **p)
    def pic(n, ty): # a sheet of the game, read as the browser reads it
        uv = nd(U.MaterialExpressionTextureCoordinate); e = node(m, U.MaterialExpressionTextureSample, -1400, y[0], texture=n, sampler_type=ty); link(flip(m, uv, y=y[0]) if flipv else uv, '', e, 'UVs'); return e
    T_ = lambda k: tx.get(k) and EA.load_asset('/Game/Street/Tex/' + tx[k]); ob = lambda t, ty: (nd(U.MaterialExpressionTextureObject, texture=t, sampler_type=ty), ''); base = pic(T_('map'), ST.SAMPLERTYPE_COLOR) if T_('map') else None; vc = nd(U.MaterialExpressionVertexColor); mp = lambda n: (nd(U.MaterialExpressionCollectionParameter, collection=MPC, parameter_name=n), '')
    LP = getattr(U, 'MaterialExpressionLocalPosition', None) if moving else None # what moves wears its own marks, not those of the place it passes through
    IN = dict(P=lambda: (nd(LP or U.MaterialExpressionWorldPosition), ''), N=lambda: (nd(U.MaterialExpressionVertexNormalWS), ''), VC=lambda: (vc, ''), A=lambda: (vc, 'A'), uv=lambda: (nd(U.MaterialExpressionTextureCoordinate), ''), Ba=lambda: (base, 'RGB'), BaA=lambda: (base, 'A'), Or=lambda: (pic(T_('roughnessMap'), ST.SAMPLERTYPE_MASKS), 'RGB'), Noi=lambda: ob(NOISE, ST.SAMPLERTYPE_LINEAR_COLOR), Crd=lambda: ob(CARDS, ST.SAMPLERTYPE_COLOR),
        SA=lambda: ob(SC[sc, 'diff'], ST.SAMPLERTYPE_COLOR), SN=lambda: ob(SC[sc, 'nor'], ST.SAMPLERTYPE_NORMAL), SR=lambda: ob(SC[sc, 'arm'], ST.SAMPLERTYPE_MASKS), RT=lambda: ob(SC['rusty_metal_04', 'diff'], ST.SAMPLERTYPE_COLOR), PT=lambda: ob(SC['peeling_painted_wall', 'diff'], ST.SAMPLERTYPE_COLOR), WT=lambda: ob(SC['concrete_wall_003', 'diff'], ST.SAMPLERTYPE_COLOR), CP=lambda: (nd(U.MaterialExpressionCameraPositionWS), ''), VV=lambda: (nd(U.MaterialExpressionCameraVectorWS), ''), Wp=lambda: (nd(U.MaterialExpressionWorldPosition), ''),
        Pw=lambda: mp('power'), Ha=lambda: mp('hot0'), Hb=lambda: mp('hot1'), Nw=lambda: mp('news'), Od=lambda: mp('order'), Ck=lambda: mp('clock'), Dw=lambda: mp('dawn'), Tv=lambda: mp('tv'), T=lambda: mp('time'), To=lambda: mp('torchOn'), Eye=lambda: (vec(m, 'Tint', (1, 1, 1, 1), 5000), ''))
    import re; words = set(re.findall(r'[A-Za-z_]\w*', code)); ins = {k: f() for k, f in IN.items() if k in words}
    c = custom(m, code, ins, more=(('Ro', F1), ('Me', F1), ('Dn', F3), ('Dt', F2), ('Em', F3), ('Al', F1)), x=-700)
    out(m, c, 'Em', MP.MP_EMISSIVE_COLOR)
    if not unlit:
        out(m, c, 'return', MP.MP_BASE_COLOR); out(m, c, 'Ro', MP.MP_ROUGHNESS); out(m, c, 'Me', MP.MP_METALLIC); nm = pic(T_('normalMap'), ST.SAMPLERTYPE_NORMAL) if T_('normalMap') else None; k = nk if nk is not None else (src.get('normalScale') or [1])[0]
        tn = custom(m, 'return normalize(float3(N.xy*%.3f+D,max(N.z,.2)));' % k, dict(N=(nm, 'RGB'), D=(c, 'Dt')), x=-350, y=500) if nm else custom(m, 'return normalize(float3(D,1));', dict(D=(c, 'Dt')), x=-350, y=500)
        tw = node(m, U.MaterialExpressionTransform, -200, 500, transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT, transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD); link(tn, '', tw, ''); out(m, custom(m, 'return normalize(normalize(W)+D);', dict(W=(tw, ''), D=(c, 'Dn')), x=-50, y=500), '', MP.MP_NORMAL)
    if blend: out(m, c, 'Al', MP.MP_OPACITY_MASK if blend == BM.BLEND_MASKED else MP.MP_OPACITY)
    ME.recompile_material(m); EA.save_loaded_asset(m); MADE[name + ('_d' if moving else '')] = m; return m
CUTOUT, CLEAR = U.BlendMode.BLEND_MASKED, U.BlendMode.BLEND_TRANSLUCENT
# rust and bare metal where the paint is gone: w is how far
RUSTY = ' { float3 ru=Texture2DSample(RT,RTSampler,float2(uv.x,-uv.y)*.9).rgb; float red=saturate((ru.r-ru.b)/(ru.r+.02)*1.7-.4), s=smoothstep(#A#,#B#,k0.x*.55+k1.y*.45+(1-A)*.18); w=red*s; c=lerp(c,ru,w); r=lerp(r,.88,w); me*=1-w; } '
rusty = lambda a, b: RUSTY.replace('#A#', str(a)).replace('#B#', str(b))
# ---- walls: gloss to the dado line, matt above; scrapes where beds and trolleys have hit it, down to an older cream and to the plaster
surf('wall', '''{ float zw=step(2,p.z), zk=step(p.z,-36); float3 low=lerp(float3(.235,.330,.250),float3(.270,.345,.245),zw), top=float3(.80,.77,.67); low=lerp(low,float3(.52,.50,.42),zk);
float2 e=NO(float2(wx*.43,y*.9)), g=NO(float2(wx*1.9,y*2.7)); float k=smoothstep(1.218,1.222,y); k=1-k; float ln=smoothstep(1.214,1.218,y)*(1-smoothstep(1.246,1.250,y))*(1-zk);
float3 pt=Texture2DSample(PT,PTSampler,u/1.8).rgb; float bare=1-saturate((pt.r-pt.g)/(pt.r+.02)*3.2-.35); // where this scan has lost its paint, ours has too
float band=(1-smoothstep(0,.16,abs(y-.74)-.10))*.5+(1-smoothstep(.06,.30,y))*.55+(1-smoothstep(0,.1,abs(y-.47)))*.3, h=e.r*.62+g.g*.14+bare*.30+band*.13; float chip=smoothstep(.80,.84,h)*k, deep=smoothstep(.90,.94,h)*k;
c=lerp(top,low,k); w=k*side; c=lerp(top,c,side); c=lerp(c,float3(.62,.55,.40),chip*.85); c=lerp(c,float3(.50,.47,.42),deep); w*=1-chip*.8; c=lerp(c,float3(.018,.030,.022),ln*side*.94);
c*=clamp(sl,.55,1.35); float gr=(1-smoothstep(0,.42,y))*(.35+.65*k1.x)*side; c*=1-.42*gr; float run=smoothstep(.62,.86,NO(float2(wx*.17,y*.04)).r+.14*k0.y)*smoothstep(1.2,3,y)*side; float st=saturate(dot(Texture2DSample(WT,WTSampler,u/6.1+.2).rgb,.333)/.495); c*=lerp(1.0.xxx,float3(.72,.62,.46),saturate(run*.6+(1-st)*.35*(1-k))); c*=.72+.28*A;
r=lerp(clamp(so.g*1.05,.6,1),.17+.16*k1.x+.10*k0.y+(so.g-.6)*.25,w); r=lerp(r,.9,saturate(chip+deep)); float ed=saturate(chip*(1-chip)*4+deep*(1-deep)*4); c*=1-.35*ed; Dn*=lerp(1,.55,w); }''', 'painted_plaster_wall', 2.0, .8, 0, .55, world=True)
surf('ceil', '''c=float3(.78,.755,.68)*clamp(sl,.6,1.3); { float st=saturate(dot(Texture2DSample(WT,WTSampler,u/5.3).rgb,.333)/.495); float s=smoothstep(.62,.84,k0.x)*.6+(1-st)*.45; c*=lerp(1.0.xxx,float3(.70,.57,.38),saturate(s)); c*=.70+.30*A; r=clamp(so.g*1.1,.7,1); }''', 'ceiling_interior', 2.0, 1.1, 0, .4, world=True)
surf('brick', '''c=sa*1.05; { float wh=(1-smoothstep(1.44,1.52,y+(k1.x-.5)*.05))*side, h=saturate(sl*.8), nn=k0.x*.5+k1.y*.5; c*=.74+.5*k0.y; r=so.g; w=wh*(1-smoothstep(.56,.74,nn+(1-h)*.22)); c=lerp(c,float3(.60,.58,.51)*(.70+.3*h)*(.85+.2*k1.y),w*.95); r=lerp(r,.55,w*.6); float s=smoothstep(.58,.9,NO(float2(wx*.1,y*.05)).r)*side; c*=1-.45*s; c=lerp(c,float3(.5,.48,.44),smoothstep(.72,.9,k0.x)*(1-smoothstep(.1,1.6,y))*.35); c*=(.6+.4*A)*lerp(1,so.r,.7); }''', 'red_brick', 1.4, 1.3, .5, .0, world=True)
# glazed white tiles, six inches: each a little askew in its bed, crazed, some broken, grease and lime in the joints
surf('wtile', '''{ float2 g=(abs(n.x)>.5?p.zy:p.xy)/.152, i=floor(g), f=frac(g)-.5, a=abs(f); float d=max(a.x,a.y), fw=max(fwidth(g.x),fwidth(g.y)), j=smoothstep(.474-fw,.488+fw,d)*saturate(1.6-fw*2), h=frac(sin(dot(i,float2(12.9,78.2)))*4375.5), h2=frac(h*91.7); c=v2*float3(.74,.73,.67)*(.88+.14*h)*(.84+.2*k0.y); float br=step(.985,h); c=lerp(c,float3(.42,.36,.28),br*.8);
float gz=smoothstep(.55,.9,k0.x)*step(p.z,-36); c=lerp(c,c*float3(.62,.46,.30),gz*.6); float cr=1-smoothstep(.0,.06,abs(NO(g*.9+h).r-.5)); c*=1-cr*step(.8,h2)*.10; c=lerp(c,float3(.16,.145,.12)*(.7+.6*k1.x),j); c*=.72+.28*A; r=lerp(.09+.10*k1.y+.5*br+gz*.18+saturate(so.g-.5)*.12,.85,j);
float3 U2,V2; if(an.x>an.y){ U2=float3(0,1,0); } else U2=float3(1,0,0); V2=float3(0,0,1); float2 e=smoothstep(.42,.485,a)*sign(f)*(1-j); Dn=(U2*((h-.5)*.030+e.x*.45)+V2*((h2-.5)*.030+e.y*.45))*saturate(1.4-fw*3)+Dn*.12; }''', 'interior_tiles', 1.9, 1, .2, world=True)
# ---- floors
surf('lino', '''{ float2 g=p.xz; float wd=step(2,g.y), hall=step(-22,g.y)*step(g.y,-13), wide=max(wd,hall), edge=min(abs(abs(g.x)-lerp(2.05,6.85,wide)),9); c=lerp(float3(.245,.235,.175),Ba*#TINT#,.35)*(.90+.18*k0.x)*lerp(1,clamp(sl,.5,1.6),.8);
float strip=(1-smoothstep(.160,.166,edge))*step(abs(g.x),lerp(2.06,6.86,wide)); c=lerp(c,float3(.020,.042,.028)*(.7+.9*k1.y),strip*.94); float2 s=abs(frac(float2(g.x*.5+.5,g.y/9.1+.37))-.5)*float2(2,9.1); float sm=1-smoothstep(.002,.006,min(s.x,s.y)); c*=1-.7*sm;
float lane=1-smoothstep(.55,1.7,abs(g.x)), wob=(NO(float2(g.y*.045,.3)).r-.5)*.5, t=min(abs(abs(g.x+wob)-.86),abs(abs(g.x+wob*1.7)-1.32)); w=lane*(.55+.45*k0.y); float mk=(1-smoothstep(.006,.030,t))*smoothstep(.42,.72,NO(float2(g.x*.7,g.y*.21)).g); c*=1-.42*mk*(1-wd*.5); c*=1-.38*(1-smoothstep(0,.5,edge))*k1.x; c=lerp(c,float3(.30,.28,.23),smoothstep(.70,.92,k0.y)*.12);
float wax=NO(g*.55).g*.6+NO(g*2.3).r*.4; r=clamp(so.g*.55*lerp(.95,.56,w)+.10*k1.x+(wax-.5)*.18+sm*.3,.09,.62); Dn*=lerp(1,.45,w); c*=.8+.2*A; }''', 'linoleum_brown', 2.0, .5, 0, .35, world=True)
surf('qtile', '''c=sa*1.0; r=so.g; { float g=smoothstep(.55,.85,k0.x*.7+k1.x*.3); c*=.72+.5*k0.y; c=lerp(c,float3(.030,.024,.018),g*.55); w=smoothstep(.54,.66,k0.y*.7+k1.y*.3); c*=1-.35*w; float jt=1-smoothstep(.25,.6,sl); r=lerp(r,.07,w*.9*(1-jt)); c*=lerp(1,so.r,.8)*(.6+.4*A); Dn*=1-w*.75*(1-jt); }''', 'terracotta_floor_tiles', 1.368, 1.2, 0, .0, world=True) # nine tiles across the scan: laid so that each is six inches
surf('pfloor', '''c=Ba*float3(.94,1,1.05)*(.74+.4*k0.x)*lerp(1,clamp(sl,.5,1.6),.9); w=smoothstep(.50,.78,NO(p.xz*.062).g*.86+k1.x*.14); c=lerp(c,c*float3(.46,.43,.41),w); r=lerp(clamp(Or.g*so.g*1.5,.4,1),.17,w); Dn*=1-w*.6; c*=.65+.35*A;''', 'concrete_floor_worn_001', 2.2, 1.1, .3, .8, world=True)
# ---- things. They exist twice: standing in the building, and moving (doors, porters, the torch)
for mv in (False, True):
    G_R = dict(moving=mv)
    surf('coat', TINT + 'c*=lerp(1,clamp(sl,.6,1.5),.5); r=clamp(r*.9+(so.g-.5)*.3,.18,1); me=0;' + rusty(.60, .70), 'green_metal_rust', 1.6, .45, .2, .35, **G_R)
    surf('steel', PLAIN + 'c*=(.80+.24*k0.y)*lerp(1,clamp(sl,.6,1.4),.35); { float s=smoothstep(.62,.86,k1.x*.6+k0.x*.4); w=s; c=lerp(c,c*float3(.52,.46,.40),s*.6); r=.24+.20*NO(float2(uv.x*.4,uv.y*9)).r+.10*k1.y+.22*s+(so.g-.5)*.2; me=.92-.35*s; }', 'metal_plate_02', .8, .25, .15, .18, **G_R)
    surf('brass', PLAIN + 'me=.95; r=.20+.28*k1.x+(so.g-.5)*.2; c=lerp(c,c*float3(.42,.40,.34),smoothstep(.5,.85,k1.y)*.6); r=lerp(r,.6,smoothstep(.5,.85,k1.y)*.5);', 'metal_plate_02', 1.3, .15, .2, .2, **G_R)
    surf('enamel', 'c=Ba*#TINT#*v2*(.74+.26*A); r=.18+.14*k0.y+(so.g-.5)*.15; { float s=smoothstep(.90,.925,k1.x*.5+NO(uv*1.7).g*.5+(1-A)*.08); w=s; float3 ru=Texture2DSample(RT,RTSampler,float2(uv.x,-uv.y)*1.3).rgb; c=lerp(c,lerp(float3(.045,.038,.034),ru*.6,.5),s*.92); r=lerp(r,.8,s); float gr=smoothstep(.5,.9,k0.x)*(1-A)*.9; c*=lerp(1.0.xxx,float3(.62,.55,.42),gr); } ', 'green_metal_rust', 1.6, .22, .15, .22, **G_R)
    surf('wood', 'c=Ba*#TINT#*v2*(.74+.26*A)*lerp(1,clamp(sl,.45,1.7),.65); { float e=smoothstep(.62,.80,k1.x*.6+k0.y*.3+(1-A)*.3); c=lerp(c,c*1.9+.02,e*.45); r=clamp(so.g*.7+(k0.y-.5)*.2,.2,1); r=lerp(r,.75,e*.6); }', 'wood_table_worn', 1.8, .5, .15, .5, **G_R)
    surf('dark', PLAIN + 'c=max(c,.012); r=.44+.22*(k1.x-.4)+(so.g-.5)*.2; me=#METAL#;', 'metal_plate_02', 1.2, .2, .35, **G_R)
    surf('gloss', PLAIN + 'r=.13+.16*k0.y+smoothstep(.6,.8,k1.x)*.2;', None, dust=.12, **G_R)
    surf('cloth', 'c=Ba*#TINT#*v2*(.74+.26*A)*lerp(1,clamp(sl,.5,1.5),.6); r=.92;', 'cotton_jersey', 3.2, .7, 0, 1, two=True, **G_R)
    surf('print', 'c=Ba*v2*(.74+.26*A)*(.90+.14*k0.x); r=.62+.2*k1.x; Al=BaA;', None, dust=0, blend=CUTOUT, two=True, **G_R)
    surf('lume', 'c=Ba*v2*.08; r=.3; Em=Ba*v2*1.7*#EG#;', None, dust=0, **G_R)
    surf('glass', 'c=float3(.30,.36,.36); r=.05+.10*smoothstep(.5,.8,k0.x); Al=.10+.10*smoothstep(.55,.9,k1.x)+.12*(1-A);', None, dust=0, blend=CLEAR, two=True, **G_R)
surf('green', TINT + 'c*=lerp(1,clamp(sl,.5,1.6),.6); r=clamp(r*.85+(so.g-.5)*.3,.22,1);' + rusty(.55, .68), 'green_metal_rust', 1.2, .6, .4, .9)
surf('blanket', 'c=Ba*#TINT#*v2*(.74+.26*A)*clamp(pow(sl,1.8),.35,1.25)*lerp(.8,1,so.r); r=.96;', 'waffle_pique_cotton', 1.64, 1.2, 0, .8, two=True) # a hospital blanket: a woven honeycomb
surf('hair', 'c=Ba*#TINT#*v2*(.74+.26*A); r=.48;', None, dust=0)
surf('knit', 'c=Ba*v2*.95*(.86+.26*NO(uv*float2(.021,.017)).r); r=.95; { float e=1-abs(dot(normalize(N),normalize(VV))); c+=v2*e*e*.30; }', None, dust=0, two=True, flipv=False, moving=True)
surf('gown', '{ float2 q1=uv*float2(.0062,.0046), a=abs(frac(q1/.052)-.5), b=abs(frac(q1/.052+.22)-.5); c=v2; float l=(1-smoothstep(.085,.10,a.x))*.5+(1-smoothstep(.085,.10,a.y))*.5, k=(1-smoothstep(.012,.022,b.x))+(1-smoothstep(.012,.022,b.y)), bl=step(VC.r,VC.b); c=lerp(c,lerp(c,float3(.020,.030,.055),l*.8)+float3(.42,.10,.06)*saturate(k)*.55,bl); c*=lerp(1,clamp(sl,.6,1.4),.6)*(.74+.26*A); r=.95; }', 'cotton_jersey', .02, .7, 0, two=True, moving=True)
surf('needle', 'c=Ba*v2*(.74+.26*A); r=.7; Al=BaA;', None, dust=.1, blend=CUTOUT, two=True)
surf('decal', 'c=Ba*v2; r=.85; Al=BaA*A;', None, dust=0, blend=CLEAR)
surf('frost', 'c=Ba*v2; r=.4; Al=BaA*.85; Em=float3(.050,.068,.100)*(.8+Dw.x*1.6)*#EG#*.7;', None, dust=0, blend=CLEAR, two=True)
# ---- what shines
STRIKE = 'float h=v2.r, wk=#REG#, kk=smoothstep(h*.5,h*.5+.3,wk), lv=kk*(wk>.985?1:.5+.5*step(.42,frac(sin(floor(T.x*23)*12.9+h*91)*4375.5))), fc=saturate(dot(normalize(N),normalize(VV))); '
surf('opal', '{ ' + STRIKE + 'c=float3(.74,.73,.68); r=.12+.2*k0.x; Em=float3(1,.80,.50)*lv*(.50+fc*fc)*#EG#*6; }', None, dust=.3)
surf('desk', 'c=.0025; r=.4; Em=float3(1,.74,.40)*3.2*#REG#*#EG#*2;', None, dust=0)
RECT = lambda r: f'float2({r}.x,{r}.y)+clamp(uv,.003,.997)*({r}.zw-{r}.xy)'
surf('tv', '{ float3 e=CARD(' + RECT('Nw') + ').rgb; float on=#REG#*Tv.x, b=frac(T.x*.13-uv.y*.35); e*=.92+.10*smoothstep(0,.1,b)*(1-smoothstep(.1,.3,b)); e*=.94+.06*sin(uv.y*820); c=.002; r=.12+.12*k0.x; Em=e*1.5*smoothstep(.5,.9,on)*#EG#; }', None, dust=.1)
surf('order', '{ float2 q1=uv; float k=floor(T.x*9), j=step(.965,frac(sin(floor(q1.y*24)*7.7+k)*4375.5)); q1.x+=j*.012; float3 e=CARD(float2(Od.x,Od.y)+clamp(q1,.003,.997)*(Od.zw-Od.xy)).rgb; c=.002; r=.2; Em=e*e*2.4*(.9+.1*sin(T.x*31))*(.9+.1*sin(q1.y*640))*#EG#; }', None, dust=.1)
surf('ember', '''{ int i=(int)(VC.r*VC.r*5+.5); float h=i<4?(i==0?Ha.x:i==1?Ha.y:i==2?Ha.z:Ha.w):(i==4?Hb.x:Hb.y), fi=i==3?1:0; float2 q1=uv; float a=NO(q1*float2(.5,.32)+float2(i*.37,-T.x*(.05+.4*fi))).r, b=NO(q1*float2(.9,.7)+float2(T.x*.02,-T.x*(.08+.6*fi))).g, g=smoothstep(0,1,1-q1.y*.85+(a-.5)*.22); float3 e=lerp(float3(.30,.016,.002),float3(1.05,.20,.018),g*g*(.86+.28*b)); e=lerp(e,float3(1.7,.62,.12),(1-smoothstep(.02,.16,q1.y))*.7); e=lerp(e,lerp(float3(.4,.02,0),float3(2.8,1.3,.30),smoothstep(.35,.9,a*.6+b*.7-q1.y*.45)),fi);
float rk=.35+.65*smoothstep(.02,.05,abs(frac(q1.y*5)-.5)); c=.004; r=.12+.25*smoothstep(.5,.8,k0.x); Em=e*rk*h*(.82+.18*sin(T.x*1.7+i))*1.15*#EG#*1.6; }''', None, dust=0)
DR = AT_['dial']
surf('dial', '''{ float3 t=CARD(float2(%.5f,%.5f)+uv*float2(%.5f,%.5f)).rgb; float2 g=uv-.5; float a=Ck.x*6.283185, k=0; for(int i=0;i<2;i++){ float an1=i?a:a/12, l=i?.38:.24, wd=i?.013:.020; float2 d=float2(sin(an1),cos(an1)); float yy=dot(g,d), xx=abs(dot(g,float2(d.y,-d.x))); k=max(k,(1-smoothstep(0,.008,xx-wd*(1-.45*saturate(yy/l))))*step(-.08,yy)*(1-smoothstep(0,.006,yy-l))); } k=max(k,1-smoothstep(.024,.030,length(g))); c=lerp(t,float3(.012,.014,.016),k)*step(length(g),.5)*.8; r=.22; }''' % (DR[0], DR[1], DR[2] - DR[0], DR[3] - DR[1]), None, dust=0)
surf('eye', '{ float f=saturate(dot(normalize(N),normalize(VV))); c=.01; r=.2; Em=float3(1,.52,.13)*Eye.x*(1.6+5*f*f)*#EG#*1.5; }', None, dust=0, moving=True)
surf('lens', 'c=.006; r=.1; Em=float3(1,.84,.55)*To.x*9*#EG#*3;', None, dust=0, moving=True)
# outside: snow light over a city without lamps, and at the end the morning. It keeps its own light, as in the game; the scan gives the snow its grain
surf('out', '''{ float3 cc=v2, sky=lerp(float3(.115,.150,.225),float3(.72,.66,.66),Dw.x), sun=lerp(float3(.075,.100,.150),float3(.95,.55,.34),Dw.x); float up=n.y*.5+.5, s=max(0,dot(normalize(n+float3(Dn.x,Dn.z,Dn.y)*.7),normalize(float3(-.55,.42,.62)))), d=length(P-CP)*.01; float3 l=cc*lerp(1,clamp(sl,.6,1.2),smoothstep(.3,.8,n.y))*(sky*(.35+.65*up)+sun*s)*1.5*(.86+.28*k1.x), hz=lerp(float3(.034,.046,.074),float3(.62,.56,.58),Dw.x); Em=lerp(l,hz,1-exp(-max(0,d-12)*.022))*#EG#; c=0; r=1; }''', 'snow_02', 2.0, 1, 0, unlit=True, world=True)
print('SURFACES', len(MADE))
# ---- onto the building, and onto what moves
NOSHADOW = ('glass', 'frost', 'decal', 'opal', 'lume', 'out', 'desk'); miss = set(); mats = {p['file']: p['mat'] for p in S['pieces']}; src = {q['name']: q['src'][3:] for q in S['mats']}
for a in ACT.get_all_level_actors():
    if not isinstance(a, U.StaticMeshActor): continue
    n = a.get_actor_label(); k = src.get(mats.get(n))
    if not k: continue
    c = a.static_mesh_component
    if k in MADE: c.set_material(0, MADE[k])
    else: miss.add(k)
    if k in NOSHADOW: c.set_cast_shadow(False)
    if k in ('glass', 'frost', 'decal'): put(c, disallow_nanite=True)
for d in DJ['list']:
    k = d['mat']['name']; a = EA.load_asset(f"{DP}/{d['key']}")
    if not a: print('NOT THERE', d['key']); continue
    if k == 'folk': i = EA.load_asset(DP + '/MI_folk'); i and ME.set_material_instance_scalar_parameter_value(i, 'FlipV', 0.0); i and ME.update_material_instance(i); continue # painted for a picture the right way up
    if not k.startswith('mc_'): continue
    M = MADE.get(k[3:] + '_d') or MADE.get(k[3:])
    if not M: miss.add(k); continue
    if isinstance(a, U.SkeletalMesh): mm = a.get_editor_property('materials'); x = mm[0]; x.set_editor_property('material_interface', M); mm[0] = x; a.set_editor_property('materials', mm)
    else: a.set_material(0, M)
print('DRESSED, without a recipe:', miss or 'none')
# ---- steam in the gaps, snow beyond the glass, dust round the eye: heaps of cards, each worked out from its seeds (src/level/cold/life.js, src/render/metro.js)
VIEW = 'float3 Rt=ResolvedView.ViewRight, Uw=ResolvedView.ViewUp; '
def cards(n, where, look_, blend, lit):
    m = ours('M_card_' + n); y = [0]; m.set_editor_property('blend_mode', blend); m.set_editor_property('two_sided', True); m.set_editor_property('shading_model', U.MaterialShadingModel.MSM_DEFAULT_LIT if lit else U.MaterialShadingModel.MSM_UNLIT)
    if lit: put(m, translucency_lighting_mode=U.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
    def nd(cls, **p): y[0] += 90; return node(m, cls, -1600, y[0], **p)
    vc = nd(U.MaterialExpressionVertexColor); uv = [nd(U.MaterialExpressionTextureCoordinate, coordinate_index=i) for i in range(4 if n == 'motes' else 3)]; mp = {k: nd(U.MaterialExpressionCollectionParameter, collection=MPC, parameter_name=v) for k, v in dict(T='time', St='steam', Sw='snow', Dw='dawn', To='torch', Be='beam', Tc='torchC', Pw='power').items()}
    base = {'C0': (uv[0], ''), 'S1': (uv[1], ''), 'S2': (uv[2], ''), 'VA': (vc, 'A'), 'P': (nd(U.MaterialExpressionWorldPosition), ''), 'CP': (nd(U.MaterialExpressionCameraPositionWS), ''), **({'S3': (uv[3], '')} if n == 'motes' else {}), **{k: (v, '') for k, v in mp.items()}}
    wpo = custom(m, VIEW + where, base, x=-500, y=0); out(m, wpo, '', MP.MP_WORLD_POSITION_OFFSET); ex = {**base, 'SD': (nd(U.MaterialExpressionSceneDepth), 'R'), 'PD': (nd(U.MaterialExpressionPixelDepth), ''), 'Noi': (nd(U.MaterialExpressionTextureObject, texture=NOISE, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR), '')}
    if n == 'motes': del ex['SD']
    e = custom(m, look_, ex, more=(('Al', F1), ('Ba', F3)), x=-500, y=600); out(m, e, 'return', MP.MP_EMISSIVE_COLOR); out(m, e, 'Al', MP.MP_OPACITY)
    if lit: out(m, e, 'Ba', MP.MP_BASE_COLOR); out(m, scalar(m, 'Rough', 1, 1500), '', MP.MP_ROUGHNESS)
    ME.recompile_material(m); EA.save_loaded_asset(m); mesh = EA.load_asset(f'{DP}/card_{n}'); [ACT.destroy_actor(a) for a in actors('AIR_' + n)]
    if not mesh: print('NO CARDS', n); return
    mesh.set_material(0, m); a = ACT.spawn_actor_from_object(mesh, U.Vector(0, 0, 0)); a.set_actor_label('AIR_' + n); c = a.static_mesh_component; c.set_mobility(U.ComponentMobility.MOVABLE); c.set_material(0, m); c.set_cast_shadow(False); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); put(c, bounds_scale=100000.0, affect_distance_field_lighting=False, visible_in_ray_tracing=False, affect_dynamic_indirect_lighting=False); a.set_editor_property('tags', ['air:' + n])
TOWARD = 'return float3(o.x,o.z,o.y)*100+(Rt*k.x+Uw*k.y)*100-P;'
gaps = DJ['cards']['steam']['gaps']; GAP = 'float3 g=S1.x<.5?float3(%s):S1.x<1.5?float3(%s):float3(%s); ' % tuple(','.join('%.4f' % v for v in q) for q in gaps); PUFF = 'float t=frac(T.x*(.42+.25*S2.x)+S1.y), am=S1.x<.5?St.x:S1.x<1.5?St.y:St.z; '
cards('steam', PUFF + GAP + 'float3 o=g+float3(-S2.y*.50,.32,0)+float3(S2.y*(.75+.5*S2.x),.55+.9*S1.y,(S2.x-.5)*.34)*(1-exp(-t*2.6))*.78+float3(0,t*t*1.25,0); float s=(.10+.62*sqrt(t))*step(.01,am), r=S1.y*6.28+t*S2.y*1.3; float2 k=float2(cos(r)*C0.x-sin(r)*C0.y,sin(r)*C0.x+cos(r)*C0.y)*s; ' + TOWARD,
    PUFF + '''#define NO(u) Texture2DSampleLevel(Noi,NoiSampler,(u),0).rg
float r=length(C0), nn=NO(C0*.17+float2(S1.y,S2.x)).r*.65+NO(C0*.41+float2(S2.x,S1.y)*3).g*.35, v=am*smoothstep(0,.08,t)*(1-smoothstep(.45,1,t)); Al=(1-smoothstep(.15,1,r+(nn-.5)*.9))*v*.24*saturate((SD-PD)/25); Ba=.82; float3 p=float3(P.x,P.z,P.y)*.01, d=p-To.xyz; float l=length(d), k=saturate(To.w)*smoothstep(.80,.97,dot(d/max(l,.01),Be.xyz))*5/(1+l*l*.55); return float3(1,.84,.60)*k*.35*Al;''', U.BlendMode.BLEND_TRANSLUCENT, True)
FALL = 'float3 b=float3(30,11,30), o=float3(S1.x,S1.y,S2.x)*b; float f=S2.y, tt=T.x; o.y-=tt*(.75+.5*f); o.x+=tt*(.5+.3*f)+sin(tt*(.6+f)+S1.y*40)*.25; o.z-=tt*.25; o=o-Sw.xyz; o=o-b*floor(o/b)+Sw.xyz-b*.5; bool in_=o.x>-7.35&&o.z<22.3; '
cards('snow', FALL + 'float2 k=C0*(.011+.012*f)*(in_||Sw.w<.5?0:1); ' + TOWARD, 'float l=length(P-CP)*.01; Al=(1-smoothstep(.2,1,length(C0)))*saturate((15-l)/9)*.8; Ba=0; return lerp(float3(.20,.25,.34),float3(.95,.86,.82),Dw.x)*1.3;', U.BlendMode.BLEND_TRANSLUCENT, False)
MOTE = '''float3 b=float3(9,5,9), c=float3(CP.x,CP.z,CP.y)*.01, sd=float3(S2.y,S3.x,S3.y); float tt=T.x, s=sd.x*6.28; float3 o=float3(S1.x,S1.y,S2.x)*b+float3(sin(tt*.13+s)*.5+tt*.021,-tt*(.018+.05*sd.y)+sin(tt*.31+s*2)*.06,cos(tt*.11+s*3)*.5); o=o-c+b*.5; o=o-b*floor(o/b)-b*.5+c;
float3 df=float3(o.x-c.x,o.z-c.z,o.y-c.y); float d=max(dot(df,ResolvedView.ViewForward),.1), wd=.0045+.010*VA*VA*VA, up=ResolvedView.ViewSizeAndInvSize.y*ResolvedView.ViewToClip[1][1]*.5, px=wd*up/d, bl=1+2.2*(1-smoothstep(.3,1.4,d)), sz=min(max(px*bl,1.5),22); '''
cards('motes', MOTE + 'float2 k=C0*sz*.5*d/up; if(dot(df,ResolvedView.ViewForward)<.28) k=0; ' + TOWARD,
    'float3 c=float3(CP.x,CP.z,CP.y)*.01, o=float3(P.x,P.z,P.y)*.01, r=o-To.xyz; float hd=max(length(r),.01), ca=dot(r/hd,Be.xyz), a2=max(2*(1-ca),0), a=sqrt(a2), q=(a-.235)/.035, sh=.84*exp(-a2*30)+.05*exp(-q*q)+.20*smoothstep(.62,.975,ca), e=sh*To.w/(hd*hd+5), s=S2.y*6.28, gl=.35+.65*pow(.5+.5*sin(T.x*(.7+S3.y*1.9)+s*5),3), pw=c.z>2?Pw.x:c.z>-36?Pw.y:c.z>-58.5?Pw.z:c.z<-80?Pw.w:0; float3 v=(Tc.rgb*e*.10+float3(1,.74,.42)*.035*pw)*gl*(1-smoothstep(3.2,4.5,max(abs(o.x-c.x),abs(o.z-c.z)))); Al=1-smoothstep(.25,1,length(C0)); Ba=0; return v*Al*1.3+Noi.SampleLevel(NoiSampler,0,0).r*0+PD*0;', U.BlendMode.BLEND_ADDITIVE, False)
# ---- the torch: tight middle, a faint ring from the reflector, a wide soft skirt. The cone of the lamp is 52 degrees to a side (Mirror.cpp)
m = ours('M_Torch'); m.set_editor_property('material_domain', U.MaterialDomain.MD_LIGHT_FUNCTION); uv = node(m, U.MaterialExpressionTextureCoordinate, -900, 0)
out(m, custom(m, 'float2 g=(uv-.5)*2*1.2799; float c=1/sqrt(1+dot(g,g)), a2=max(2*(1-c),0), a=sqrt(a2), r=(a-.235)/.035; float v=.84*exp(-a2*30)+.05*exp(-r*r)+.20*smoothstep(.62,.975,c); float2 k=g*3; v*=.93+.07*sin(k.x*5+sin(k.y*4))*sin(k.y*6+1.3); return v.xxx;', dict(uv=(uv, ''))), '', MP.MP_EMISSIVE_COLOR); ME.recompile_material(m); EA.save_loaded_asset(m)
# ---- lamps, by kind
for a in actors('L_'):
    l = LT.get(a.get_actor_label())
    if not l: continue
    k = lc(a); ty = l['type']; k.set_editor_property('volumetric_scattering_intensity', dict(opal=.35, up=0, exit=.5, glow=.4, oven=.8, red=.7, snow=1.2, sun=1.0).get(ty, .5)); k.set_cast_shadows(ty != 'up') # nothing shines through a wall: the browser saved these shadows, here they are cheap
    if ty == 'opal': k.set_source_radius(14); k.set_soft_source_radius(6); put(k, use_temperature=False)
    elif ty == 'exit': k.set_source_radius(9); put(k, source_length=22.0)
    elif ty == 'oven': k.set_source_radius(28); k.set_soft_source_radius(20)
    elif ty == 'glow': k.set_source_radius(26)
    elif ty == 'snow': k.set_source_radius(260) # the whole white sky: soft edges on the panes it throws across the floor
    elif ty == 'sun': k.set_source_radius(45)
    elif ty == 'red': k.set_source_radius(7)
# ---- sky, haze, exposure
[ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if isinstance(a, (U.SkyAtmosphere, U.SkyLight)) or a.get_actor_label().startswith(('SkyDome', 'PP_'))]
m = ours('M_SkyCold'); m.set_editor_property('shading_model', U.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True); put(m, is_sky=True)
out(m, custom(m, 'float3 d=-V; float u=saturate(d.z); float3 hz=lerp(float3(.034,.046,.074),float3(.62,.56,.58),D.x), sk=lerp(float3(.060,.080,.125),float3(.48,.52,.62),D.x); float n1=N.SampleLevel(NSampler,d.xy/(d.z+.35)*.35,0).r, n2=N.SampleLevel(NSampler,d.xy/(d.z+.35)*1.1+.3,0).g; float3 c=lerp(hz,sk,smoothstep(0,.6,u))*(.78+.44*(n1*.7+n2*.3)); float s=saturate(dot(d,normalize(float3(-1,.12,.09)))); c+=float3(1.6,.62,.22)*D.x*pow(s,14)*(1-u); return c*1.3;', dict(V=(node(m, U.MaterialExpressionCameraVectorWS, -900, 0), ''), D=(node(m, U.MaterialExpressionCollectionParameter, -900, 100, collection=MPC, parameter_name='dawn'), ''), N=(node(m, U.MaterialExpressionTextureObject, -900, 200, texture=NOISE, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR), ''))), '', MP.MP_EMISSIVE_COLOR); ME.recompile_material(m); EA.save_loaded_asset(m)
a = ACT.spawn_actor_from_object(EA.load_asset('/Engine/BasicShapes/Sphere'), U.Vector(0, 0, 0)); a.set_actor_label('SkyDome'); a.set_actor_scale3d(U.Vector(1200, 1200, 1200)); c = a.static_mesh_component; c.set_material(0, m); c.set_cast_shadow(False); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); put(c, affect_distance_field_lighting=False, visible_in_ray_tracing=False)
a = ACT.spawn_actor_from_class(U.SkyLight, U.Vector(-4000, 1200, 3000)); a.set_actor_label('SkyCold'); k = a.light_component; k.set_mobility(U.ComponentMobility.MOVABLE); put(k, real_time_capture=True, lower_hemisphere_is_black=False); k.set_intensity(1.0)
f = next(a for a in ACT.get_all_level_actors() if isinstance(a, U.ExponentialHeightFog)).component; f.set_fog_density(.03); f.set_fog_height_falloff(.001); f.set_volumetric_fog(True); put(f, fog_inscattering_luminance=U.LinearColor(.0, .0, .0, 1), directional_inscattering_luminance=U.LinearColor(0, 0, 0, 1), volumetric_fog_scattering_distribution=.45, volumetric_fog_distance=6000.0, volumetric_fog_extinction_scale=1.0, sky_atmosphere_ambient_contribution_color_scale=U.LinearColor(0, 0, 0, 1))
pp = next(a for a in ACT.get_all_level_actors() if isinstance(a, U.PostProcessVolume) and a.get_editor_property('unbound')); s = pp.get_editor_property('settings'); BIAS = lambda e: math.log2(e) + .45 # the same sum as in Mirror.cpp, where the game's own eye takes over
def post(**kw):
    for a, v in kw.items(): put(s, **{'override_' + a: True, a: v})
    pp.set_editor_property('settings', s)
post(auto_exposure_method=U.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=BIAS(1.6), bloom_intensity=.4, vignette_intensity=.3, film_toe=.52, film_grain_intensity=.12, lumen_max_trace_distance=12000.0, lumen_scene_detail=2.0, local_exposure_shadow_contrast_scale=.85, color_saturation=U.Vector4(.96, .96, .96, 1))
cc('r.VolumetricFog.GridPixelSize 6', 'r.VolumetricFog.GridSizeZ 128')
# ---- the eight views: the same moments as the pictures from the browser (views.mjs), with the things that move put where they stood. People are drawn by the running game only
VIEWS = json.load(open('/work/pack/views.json')) if os.path.exists('/work/pack/views.json') else {}
def stage(n): # one moment: its numbers, lamps, torch, eye, doors and porters. stage(None) puts everything back
    [ACT.destroy_actor(a) for a in actors('TMP_')]; q = VIEWS.get(n); FULL = {'L_' + l['id']: l['I'] * 4 for l in S['lights']}
    for a in actors('L_'): lc(a).set_intensity(FULL.get(a.get_actor_label(), 0) * (q['lamps'].get(a.get_actor_label()[2:], 1) if q else 1))
    if not q: state(**STATE); post(auto_exposure_bias=BIAS(1.6)); return
    z = dict(q['state']); h = z.pop('hot'); state(hot0=h[:4], hot1=h[4:], **z); post(auto_exposure_bias=BIAS(q['exp'])); e = P(*q['eye']); look(n, q['eye'], 0, 0, math.degrees(2 * math.atan(math.tan(math.radians(q['fov']) / 2) * 16 / 9))); cam = [a for a in actors('CAM_' + n) if a.get_actor_label() == 'CAM_' + n][0]; cam.set_actor_rotation(U.MathLibrary.find_look_at_rotation(e, e + P(*q['dir'])), False)
    if q['state']['torch'][3] > .5:
        t = q['state']['torch']; v = q['state']['beam']; a = ACT.spawn_actor_from_class(U.SpotLight, P(*t[:3]), U.MathLibrary.find_look_at_rotation(U.Vector(0, 0, 0), P(*v))); a.set_actor_label('TMP_torch'); k = a.spot_light_component; k.set_mobility(U.ComponentMobility.MOVABLE); k.set_editor_property('intensity_units', U.LightUnits.CANDELAS); k.set_intensity(t[3] * 4); k.set_inner_cone_angle(50); k.set_outer_cone_angle(52); k.set_attenuation_radius(4600); k.set_source_radius(2.2); k.set_light_color(U.LinearColor(*q['state']['torchC'][:3]), False); k.set_light_function_material(EA.load_asset(DP + '/M_Torch')); k.set_editor_property('volumetric_scattering_intensity', 1.0)
    for key, M in q['movers']:
        mesh = EA.load_asset(f'{DP}/{key}')
        if not isinstance(mesh, U.StaticMesh): continue
        ax = [U.Vector(M[i], M[i + 2], M[i + 1]) for i in (0, 8, 4)]; sc = [max(v.length(), 1e-6) for v in ax]; a = ACT.spawn_actor_from_object(mesh, P(*M[12:15])); a.set_actor_label('TMP_' + key); a.static_mesh_component.set_mobility(U.ComponentMobility.MOVABLE); a.set_actor_rotation(U.MathLibrary.make_rotation_from_axes(*[v / k for v, k in zip(ax, sc)]), False); a.set_actor_scale3d(U.Vector(*sc))
stage(None); print(LV.save_current_level(), EA.save_directory('/Game/Street', only_if_is_dirty=True), 'CH0 DONE. Then: play.sh look ch0 ch0_ward_dark ... (look/ch0_view.sh)')
