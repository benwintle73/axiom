"""Chapter 3 in Unreal: the line, the power station and the terminus from ch3_prep.py's pack, first look. Runs in the open editor (live.py) of the project that already holds chapter 1: the guns, the machines, the people, the hands and the effects are shared.
NOT RUN YET: written without an engine; ch3_check.py runs it against a stand-in and compiles every shader snippet with glslang.
Everything of its own goes to /Game/Under, the level is /Game/Under/Terminus. PACK3: the pack, SCAN3: the scans, REPO: this repository.
   python3 tools/unreal/scans.py /work/scan3 $(python3 tools/unreal/look/ch3.py names)      then /work/cmd.py: exec(open('/work/repo/tools/unreal/look/ch3.py').read())"""
import sys, os, re, json, math, shutil
# scan: metres across, average colour (linear)
SCAN = {'brick_wall_10': (1.9, (.0664, .0403, .0305)), 'concrete_layers_02': (2.0, (.2066, .196, .1765)), 'concrete_wall_006': (2.0, (.1076, .0828, .0611)), 'concrete_floor_worn_001': (3.0, (.0931, .0941, .0889)), 'gravel_stones': (2.0, (.0797, .0786, .0741)), 'green_metal_rust': (1.0, (.0498, .0739, .0342)), 'rusty_metal_04': (2.0, (.1045, .0718, .0543)),
        'metal_plate_02': (2.0, (.0897, .0667, .0483)), 'metal_plate': (.5, (.0491, .0337, .0123)), 'dirty_carpet': (.6, (.0371, .0295, .019)), 'marble_01': (1.5, (.4425, .3374, .194)), 'painted_plaster_wall': (2.0, (.4067, .3656, .3505)), 'wood_table_worn': (.55, (.0875, .0291, .0076)), 'cotton_jersey': (.264, (.54, .4049, .337))}
if len(sys.argv) > 1 and sys.argv[1] == 'names': print(*SCAN); raise SystemExit
import unreal as U
PACK3 = os.environ.get('PACK3', '/work/pack3/'); SCAN3 = os.environ.get('SCAN3', '/work/scan3/'); REPO = os.environ.get('REPO', '/work/repo/')
S = json.load(open(PACK3 + 'scene.json')); assert S['chapter'] == 3; exec(open(REPO + 'tools/unreal/look/kit.py').read(), globals()); CS = U.TextureCompressionSettings; BM = U.BlendMode; DP = '/Game/Street/Dyn'; UM = '/Game/Under/Mat/'; NORMALS = ST.SAMPLERTYPE_NORMAL; COLOR = ST.SAMPLERTYPE_COLOR; MASKS = ST.SAMPLERTYPE_MASKS; LINEAR = ST.SAMPLERTYPE_LINEAR_COLOR
MJ = json.load(open(SCAN3 + 'means.json')) if os.path.exists(SCAN3 + 'means.json') else {}; MN = {n: MJ.get(n) or m or (.2, .2, .2) for n, (_, m) in SCAN.items()}; lum = lambda c: max(sum(c) / 3, .001)
def put(o, **kw): # one wrong name must not cost the whole run
    for k, v in kw.items():
        try: o.set_editor_property(k, v)
        except Exception as e: print('NOPROP', type(o).__name__, k, str(e)[:90])
def imp(files, dest, mark='/work/proj/Saved/ch3_times.json'): # what is in and unchanged is left alone
    ts = []; has = {str(a).rsplit('.', 1)[-1] for a in EA.list_assets(dest, True)} if EA.does_directory_exist(dest) else set(); T = json.load(open(mark)) if os.path.exists(mark) else {}
    for f in files:
        n = os.path.splitext(os.path.basename(f))[0]; k = dest + '/' + n
        if n in has and T.get(k) == os.path.getmtime(f): continue
        t = U.AssetImportTask(); t.filename = f; t.destination_path = dest; t.automated = True; t.save = False; t.replace_existing = True; ts.append(t); T[k] = os.path.getmtime(f)
    AT.import_asset_tasks(ts); os.makedirs(os.path.dirname(mark), exist_ok=True); json.dump(T, open(mark, 'w')); print('IMPORTED', dest, len(ts), 'of', len(files))
def pic(p, kind, wrap=True):
    a = EA.load_asset(p)
    if not a: print('MISSING', p); return None
    srgb, c = dict(map=(True, CS.TC_DEFAULT), emissiveMap=(True, CS.TC_DEFAULT), normalMap=(False, CS.TC_NORMALMAP), data=(False, CS.TC_VECTOR_DISPLACEMENTMAP)).get(kind, (False, CS.TC_MASKS)); a.set_editor_property('srgb', srgb); a.set_editor_property('compression_settings', c)
    if kind == 'normalMap': a.set_editor_property('flip_green_channel', False) # OpenGL style and left so: the materials know which way up they read (GS below)
    if not wrap: a.set_editor_property('address_x', U.TextureAddress.TA_CLAMP); a.set_editor_property('address_y', U.TextureAddress.TA_CLAMP)
    return a
DATA = ('city_noise', 'ml_flow', 'ml_wet', 'mt_ground', 'mt_names'); CLAMP = ('ml_wet', 'mt_ground', 'mt_names', 'ml_atlas', 'mt_cards', 'mt_sky', 'mt_nave')
imp([f'{PACK3}tex/{n}.png' for n in S['tex']], '/Game/Under/Tex'); [pic('/Game/Under/Tex/' + n, 'data' if n in DATA else k, n not in CLAMP) for n, k in S['tex'].items()]
find = lambda n, k: next(f for f in (f'{SCAN3}{n}_{k}.jpg', f'{SCAN3}{n}_{k}.png') if os.path.exists(f)); imp([find(n, k) for n in SCAN for k in ('diff', 'nor', 'arm')], '/Game/Under/Scan'); [pic(f'/Game/Under/Scan/{n}_{k}', t) for n in SCAN for k, t in (('diff', 'map'), ('nor', 'normalMap'), ('arm', 'roughnessMap'))]
PT = lambda n: EA.load_asset('/Game/Under/Tex/' + n); SC = lambda n, k: EA.load_asset(f'/Game/Under/Scan/{n}_{k}'); NOISE, FLOW, WET, GROUND, CARDS = (PT(n) for n in ('city_noise', 'ml_flow', 'ml_wet', 'mt_ground', 'mt_cards'))
if not EA.does_directory_exist('/Game/Under/Mat'): EA.make_directory('/Game/Under/Mat')
def fnew(n, path=UM, **p): # rebuilt in place, so what wears it need not be told
    q = path + n; m = EA.load_asset(q) if EA.does_asset_exist(q) else AT.create_asset(n, path.rstrip('/'), U.Material, U.MaterialFactoryNew()); ME.delete_all_material_expressions(m); put(m, **p); return m
def out(m, e, o, p): ME.connect_material_property(e, o, p) or ME.connect_material_property(e, 'return' if o == '' else o, p) or print('NOCONNECT', m.get_name(), o, p)
# ---- the numbers of the game: one collection, written by the link every frame (src/unreal/ch3.js: state). Shared with chapter 0, so what is there stays
STATE = dict(torch=(0, 1, 0, 0), beam=(0, 0, -1, 0), torchC=(1.06, .90, .66, 1), back=(0, 0, 0, 0), backC=(0, 0, 0, 0), amb=(.105, .15, .185, 0), room=(.018, .029, .04, 0), fog=(.010, .012, .35, 1.3), exp=(1.85, 0, 0, 0), time=(12.3, 0, 0, 0), on=(1, 0, 0, 0), kick=(0, 0, 0, 0), power=(0, 0, 0, 0), home=(0, 0, 0, 0), clock=(3.283, 0, 0, 0), names=(9, 0, 0, 0), skip=(-1, 0, 0, 0),
    near0=(0, -90, 0, 0), near1=(0, -90, 0, 0), near2=(0, -90, 0, 0), dust=(.06, .06, .06, 0), torchOn=(0, 0, 0, 0), eyes=(0, 0, 0, 0), eyesC=(1, .1, .04, 0))
q_ = DP + '/MPC_State'; MPC = EA.load_asset(q_) if EA.does_asset_exist(q_) else AT.create_asset('MPC_State', DP, U.MaterialParameterCollection, U.MaterialParameterCollectionFactoryNew())
def state(**kw): # for stills: the link overrides all of it in the running game
    L = list(MPC.get_editor_property('vector_parameters')); have = {str(q.get_editor_property('parameter_name')): q for q in L}
    for k, v in kw.items():
        q = have.get(k)
        if q is None: q = U.CollectionVectorParameter(); q.set_editor_property('parameter_name', k); L.append(q); have[k] = q
        q.set_editor_property('default_value', U.LinearColor(*[float(x) for x in (tuple(v) + (0, 0, 0, 0))[:4]]))
    MPC.set_editor_property('vector_parameters', L)
state(**STATE); EA.save_loaded_asset(MPC); print('STATE', len(MPC.get_editor_property('vector_parameters')), 'numbers')
# ---- one way to make every surface. Only what a recipe mentions is wired in. Recipes: src/level/metro/materials.js and line/materials.js; over them the scans, read along the unwrapped surface, whose metres are known (TILE in tools/blender), through the engine's own nodes: Nanite then knows the exact slope
TOP3 = '''float3 p=float3(P.x,P.z,P.y)*.01, n=float3(N.x,N.z,N.y), v2=VC*VC;
#define NO(u) Texture2DSampleLevel(Noi,NoiSampler,(u),0)
#define FL(u) Texture2DSampleLevel(Flo,FloSampler,(u),0)
#define CARD(u) Texture2DSample(Crd,CrdSampler,float2((u).x,1-(u).y))
float2 v0=p.xz*.19+p.y*float2(.13,.31), k0=NO(v0).rg, k1=NO(p.zx*.83+p.yx*.57).rg; float up=saturate(n.y), side=1-smoothstep(.3,.7,abs(n.y)); float3 c=1; float r=1, me=0, w=0; Dn=0; Dt=0; Em=0; Al=1; Fl=0;
'''
ALONG = 'float sl=lerp(dot(SA,.3333),dot(SB,.3333),.3)/#MEAN#; Dt=(SN.xy)*#BUMP#;\n'
TAIL = ' float du=#DUST#*smoothstep(.35,.95,n.y)*smoothstep(.15,.62,k0.x*.65+k1.y*.35)*HOMEK; c=lerp(c,float3(.200,.178,.146)*(.72+.5*k1.x),du*.7); r=lerp(r,.96,du*.9); me*=1-du*.85; Ro=clamp(r,.03,1); Me=saturate(me); return saturate(max(c,0));'
WORN = '#TINT#*v2*(.72+.28*A)'; TINT = 'c=Ba*' + WORN + '; r=Or.g*#ROUGH#; '; PLAIN = 'c=' + WORN + '; r=#ROUGH#; '; FULL = 'c=SA*#GAIN#*lerp(1,dot(SB,.3333)/#MEAN#,.35)*v2*(.72+.28*A); r=SR.g; c*=lerp(1,SR.r,.7); '
REG = '(Wq.z>-36.3?Pw.x:Wq.x<-12.5?Pw.y:Wq.x<9.9?Pw.z:Pw.w)'; EG = 1.3 # what shines by itself, in the measure of the lamps (four times the game's candela, divided by pi)
STRIKE = 'float wk=#REG#; float kk=smoothstep(hh*.62,hh*.62+.3,wk), lv=kk*(wk>.985?1:.55+.45*step(.42,frac(sin(floor(T.x*23)*12.9+hh*91)*4375.5))); '
TX = {q['name']: (q, {k: v[0] for k, v in (q.get('tex') or {}).items()}) for q in S['mats']}; DJ = json.load(open(PACK3 + 'dyn/dyn.json'))
for d in DJ['list']:
    if (d['mat']['name'] or '').startswith(('ml_', 'mt_')): TX.setdefault(d['mat']['name'], (d['mat'], d['mat']['tex']))
TILE = dict(brick=2.4, bed=2.4, cfloor=2.4, wall=2.4, wfloor=2.4, stone=2.4, verd=2.4, concrete=2.4, floor=2.4, moq=.8, cheq=.8, cloth=.8, wash=.8, tile=1.2, sky=41, nave=23); RAW = ('ml_strap', 'mt_fan', 'mt_pane', 'mt_dial', 'mt_board') # these use the unwrapping as numbers, not to read a picture
MADE = {}; PLUS, CLEAR, OVER, CUTOUT = BM.BLEND_ADDITIVE, BM.BLEND_TRANSLUCENT, BM.BLEND_ALPHA_COMPOSITE, BM.BLEND_MASKED; f3 = lambda c: 'float3(%s)' % ','.join('%.5f' % v for v in c)
def surf(name, code, sc=None, bump=1.0, dust=.0, nk=None, moving=False, blend=None, two=False, unlit=False, wpo=None, size=None, rust='rusty_metal_04', nanite=True):
    src, tx = TX.get(name, ({}, {})); key = name + ('_d' if moving else ''); col = src.get('color') or (1, 1, 1); tile = TILE.get(name[3:], 1.6); turned = not moving and name not in RAW; m = fnew('M_' + key)
    game = [a * b for a, b in zip(src.get('mean') or (.3, .3, .3), col)]; code = TOP3 + (ALONG if sc else '') + code + TAIL.replace('*HOMEK', '*lerp(1,.22,Ho.x*smoothstep(-33,-28,p.z))' if name.startswith('mt_') and not moving else '')
    for a, b in {'#MEAN#': '%.4f' % (lum(MN[sc]) if sc else 1), '#GAIN#': '%.3f' % (min(3, lum(game) / lum(MN[sc])) if sc else 1), '#BUMP#': '%.3f' % bump, '#DUST#': '%.3f' % dust, '#TINT#': f3(col), '#ROUGH#': '%.3f' % (1 if src.get('rough') is None else src['rough']), '#METAL#': '%.3f' % (src.get('metal') or 0), '#REG#': REG, '#EG#': '%.3f' % EG}.items(): code = code.replace(a, b)
    put(m, tangent_space_normal=False, blend_mode=blend or BM.BLEND_OPAQUE, two_sided=two, shading_model=U.MaterialShadingModel.MSM_UNLIT if unlit else U.MaterialShadingModel.MSM_DEFAULT_LIT, used_with_nanite=nanite and blend in (None, CUTOUT), used_with_instanced_static_meshes=True)
    if blend == CLEAR: put(m, translucency_lighting_mode=U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    if blend == CUTOUT: put(m, opacity_mask_clip_value=.45)
    y = [0]
    def nd(cls, **p): y[0] += 90; return node(m, cls, -2300, y[0], **p)
    uv = nd(U.MaterialExpressionTextureCoordinate); right = uv if turned else flip(m, uv, y=y[0]) # a picture is read from its top left corner; what moves still has the browser's way of counting from below
    def scaled(k): e = nd(U.MaterialExpressionMultiply); link(right, '', e, 'A'); link(node(m, U.MaterialExpressionConstant, -2400, y[0] + 40, r=k), '', e, 'B'); return e
    def read(t, ty, at=None): e = node(m, U.MaterialExpressionTextureSample, -1400, y[0], texture=t, sampler_type=ty); link(at or right, '', e, 'UVs'); y[0] += 200; return e
    T_ = lambda k: tx.get(k) and PT(tx[k]); base = read(T_('map'), LINEAR if tx.get('map') in DATA else COLOR) if T_('map') else None; vc = nd(U.MaterialExpressionVertexColor); mp = lambda k: (nd(U.MaterialExpressionCollectionParameter, collection=MPC, parameter_name=k), ''); ob = lambda t, ty=LINEAR: (nd(U.MaterialExpressionTextureObject, texture=t, sampler_type=ty), ''); at = {}
    def scan(k, f=1.0): i = tile / (size or SCAN[sc][0]) * f; at[f] = at.get(f) or scaled(i); return (read(SC(sc, k), dict(diff=COLOR, arm=MASKS, nor=NORMALS)[k], at[f]), 'RGB')
    LP = getattr(U, 'MaterialExpressionLocalPosition', None) if moving else None # what moves wears its own marks, not those of the place it passes through
    IN = dict(P=lambda: (nd(LP or U.MaterialExpressionWorldPosition), ''), N=lambda: (nd(U.MaterialExpressionVertexNormalWS), ''), VC=lambda: (vc, ''), A=lambda: (vc, 'A'), uv=lambda: (uv, ''), uq=lambda: (right, ''), Ba=lambda: (base, 'RGB'), BaA=lambda: (base, 'A'), Or=lambda: (read(T_('roughnessMap'), MASKS), 'RGB'), Noi=lambda: ob(NOISE), Flo=lambda: ob(FLOW), Crd=lambda: ob(CARDS, COLOR), Wtr=lambda: ob(WET), Gnd=lambda: ob(GROUND),
        SA=lambda: scan('diff'), SB=lambda: scan('diff', .37), SR=lambda: scan('arm'), SN=lambda: scan('nor'), RU=lambda: (read(SC(rust, 'diff'), COLOR, scaled(tile / SCAN[rust][0])), 'RGB'), CP=lambda: (nd(U.MaterialExpressionCameraPositionWS), ''), VV=lambda: (nd(U.MaterialExpressionCameraVectorWS), ''), Wp=lambda: (nd(U.MaterialExpressionWorldPosition), ''), TS=lambda: (nd(U.MaterialExpressionTwoSidedSign), ''), DY=lambda: (nd(U.MaterialExpressionPerInstanceCustomData3Vector, data_index=0), ''),
        Pw=lambda: mp('power'), Ho=lambda: mp('home'), On=lambda: mp('on'), Kc=lambda: mp('kick'), Ck=lambda: mp('clock'), Nm=lambda: mp('names'), Sk=lambda: mp('skip'), T=lambda: mp('time'))
    code = code.replace('Wq.', '(float3(Wp.x,Wp.z,Wp.y)*.01).'); words = set(re.findall(r'[A-Za-z_]\w*', code)); ins = {k: f() for k, f in IN.items() if k in words}
    e = custom(m, code, ins, more=(('Ro', F1), ('Me', F1), ('Dn', F3), ('Dt', F2), ('Em', F3), ('Al', F1), ('Fl', F1)), x=-700); out(m, e, 'Em', MP.MP_EMISSIVE_COLOR)
    if not unlit:
        out(m, e, 'return', MP.MP_BASE_COLOR); out(m, e, 'Ro', MP.MP_ROUGHNESS); out(m, e, 'Me', MP.MP_METALLIC); nm = read(T_('normalMap'), NORMALS) if T_('normalMap') and nk != 0 else None; k = nk if nk is not None else (src.get('normalScale') or [1])[0]; GS = '-1' if turned else '1' # OpenGL green points up the picture: along the unwrapping where that counts upwards, against it where it was turned
        tn = custom(m, 'float2 d=D' + (f'+N.xy*{k:.3f}*(1-F)' if nm else '') + f'; return normalize(float3(d.x,d.y*{GS},1));', dict(D=(e, 'Dt'), **(dict(N=(nm, 'RGB'), F=(e, 'Fl')) if nm else {})), x=-350, y=500)
        tw = node(m, U.MaterialExpressionTransform, -200, 500, transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT, transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD); link(tn, '', tw, ''); out(m, custom(m, 'return normalize(normalize(W)+D);', dict(W=(tw, ''), D=(e, 'Dn')), x=-50, y=500), '', MP.MP_NORMAL)
    if blend: out(m, e, 'Al', MP.MP_OPACITY_MASK if blend == CUTOUT else MP.MP_OPACITY)
    if wpo: iw = set(re.findall(r'[A-Za-z_]\w*', wpo)); out(m, custom(m, wpo, {k: f() for k, f in IN.items() if k in iw}, x=-700, y=900), '', MP.MP_WORLD_POSITION_OFFSET)
    ME.recompile_material(m); EA.save_loaded_asset(m); MADE[key] = m; return m
# ---- water. Trickles down a wall: darker, glossy, and the shine crawls. Below the lime that a hundred years of it have left
WALLWET = '''{ float hh=p.x*n.z*1.1-p.z*n.x*1.1+p.z*step(.8,abs(n.y)), zn=lerp(.30,1,smoothstep(43.5,45,p.z)); float4 a=FL(float2(hh*.055,p.y*.016+.3)), b=FL(float2(hh*.31,p.y*.035-.1)); float wet=smoothstep(.06,.30,(a.r-.5)+(b.g-.5)*.7+.10*smoothstep(2.2,.2,p.y))*zn, ft=smoothstep(.9,0,p.y+(b.r-.5)*1.2)*step(p.y,1.5)*zn; wet=max(wet,ft*.8);
float lm=smoothstep(.62,.80,FL(float2(hh*.17+.3,p.y*.028)).r*.6+b.g*.4+.05*k1.x)*zn*side; c=lerp(c,float3(.36,.34,.30)*(.7+.6*k1.y),lm*.55*(1-wet*.6)); float so=smoothstep(.35,.8,k0.y)*.35+smoothstep(1.6,.1,p.y)*.25; c*=1-so; c*=lerp(1,.50,wet); r=lerp(r,max(.10,r*.30),wet); float2 rr=FL(float2(hh*1.3,p.y*.55+T.x*.07)).rg-.5; Dt=Dt*(1-wet*.35)+rr*.22*wet; } '''
# a floor from above: ml_wet says where water stands (r), damp (g), drips fall (b), 1-a oil
FLOORWET = '''{ float4 wm=Texture2DSampleLevel(Wtr,WtrSampler,(p.xz-float2(-19,8))/float2(38,113),0); if(p.z<8) wm=float4(0,.12,0,1); float uu=smoothstep(.6,.9,n.y), hi=dot(c,.33), oil=1-wm.a, fa=FL(p.xz*.21).r-.5, fb=FL(p.xz*.07+.4).g-.5, pu=smoothstep(.36,.50,max(wm.r,wm.g*.52+fb*.9)+fa*.30-hi*.5)*uu, da=saturate(max(wm.g*.95+fa*.3,pu));
c*=lerp(1,.40,da)*lerp(1,.55,pu)*lerp(1,.42,oil); r=lerp(lerp(r,r*.50+.02,max(da,oil*.8)),.035,pu); float ed=smoothstep(.02,.35,pu)*(1-smoothstep(.35,.9,pu)); c=lerp(c,float3(.16,.14,.11),ed*.25); float2 s=0; float kd=.16*smoothstep(.25,.6,wm.b);
for(int j=0;j<2;j++){ float2 q=p.xz*(j==0?1.7:2.6)+j*3.7, cl=floor(q), h=frac(sin(float2(dot(cl,float2(127.1,311.7)),dot(cl,float2(269.5,183.3))))*43758.5), d=frac(q)-.3-.4*h; float t=frac(T.x*(.45+.3*h.x)+h.y), rr=length(d), e=(rr-t*.5)*26; s+=d/(rr+.02)*sin(e)*exp(-e*e*.12)*(1-t)*smoothstep(.5,.3,rr); }
float2 rp=(FL(p.xz*.33+T.x*float2(.011,.007)).rg+FL(p.xz*.27-T.x*float2(.008,.012)).rg-1)*.035+s*kd; Fl=pu; Dt*=1-pu; Dn=float3(rp.x,rp.y,0)*pu; } '''
# painted machines: an even shine, chips down to red primer and iron, oil that has run from the seams
def machine(shine): return '''r=#S#+(r-#S#)*.22; { float2 q=abs(n.y)>.8?p.xz:float2(p.x+p.z*.83,p.y+p.z*.11); float z=max(smoothstep(.54,.72,FL(q*.23+.1).r),.75*smoothstep(.9,.05,p.y)), e=FL(uv*.9).g*.55+FL(uv*2.7+.3).r*.45+(1-A)*.10-lerp(.80,.585,z), rim=smoothstep(0,.012,e), core=smoothstep(.022,.040,e), run=smoothstep(.54,.74,FL(float2((abs(n.x)>abs(n.z)?p.z:p.x)*.62,p.y*.045)).g)*(.35+.65*(1-abs(n.y))), gr=smoothstep(1.1,0,p.y)*.5+smoothstep(.3,-.6,n.y)*.35;
c*=(.86+.28*FL(q*.08).g)*lerp(1.0.xxx,float3(.34,.30,.25),clamp(run*.62+gr,0,.85)); c*=lerp(1,clamp(sl,.6,1.4),.25); c=lerp(lerp(c,float3(.115,.040,.022),rim*.9),lerp(float3(.034,.030,.028),RU*.8,.5),core); r=lerp(lerp(r,r*.75,run),.74,rim); me=lerp(0,.55,core); float2 lp=FL(uv*.35).rg-.5; Dt=Dt*(.25+core)+lp*.05; } '''.replace('#S#', f'{shine:.2f}')
# rust where the paint is gone: w is how far
rusty = lambda a, b: ' { float red=saturate((RU.r-RU.b)/(RU.r+.02)*1.7-.4), s=smoothstep(#A#,#B#,k0.x*.55+k1.y*.45+(1-A)*.18); w=red*s; c=lerp(c,RU,w); r=lerp(r,.88,w); me*=1-w; } '.replace('#A#', str(a)).replace('#B#', str(b))
# the station's own damp: dark runs from above and a dirty hem at the floor
DAMP = '{ float s=smoothstep(.60,.86,NO(float2((p.x+p.z)*.13,p.y*.035)).r+.16*k0.y)*(1-abs(n.y))*smoothstep(.3,2.6,p.y); c*=lerp(1.0.xxx,float3(.62,.58,.50),s*.6); float b=smoothstep(.75,0,p.y)*(.3+.7*k1.x)*(1-abs(n.y)); c*=1-.45*b; r=lerp(r,.85,b*.4); } '
# ---- the line and the power station
surf('ml_brick', FULL + 'c*=.80+.4*k0.x; ' + WALLWET, 'brick_wall_10', 1.35, nk=0)
surf('ml_wall', FULL + 'c*=.82+.36*k0.x; ' + WALLWET, 'concrete_layers_02', 1.2, nk=.35)
surf('ml_cfloor', FULL + 'c*=.80+.4*k0.y; ' + FLOORWET, 'concrete_floor_worn_001', 1.1, nk=.4)
surf('ml_bed', FULL + 'c*=lerp(1.0.xxx,float3(1.35,.86,.60),smoothstep(.4,.8,k0.x)*.6); r=clamp(r,.5,1); ' + FLOORWET, 'gravel_stones', 1.6, nk=.3) # stone broken small, brown with the dust of brakes
surf('ml_wfloor', TINT + 'c*=lerp(1,clamp(sl,.5,1.6),.55); c=lerp(c,float3(.062,.040,.028)*(.5+dot(c,5.0.xxx)),.45); r=clamp(r*.8+(SR.g-.5)*.4,.2,1); ' + FLOORWET, 'concrete_floor_worn_001', .5)
GLAZE = '''{ float2 g=uv*1.2/float2(.1524,.0762); float rw=floor(g.y); g.x+=.5*fmod(abs(rw),2); float2 i=floor(g), f=frac(g)-.5, a=abs(f)*float2(2,1); float2 fw=fwidth(g)*float2(2,1); float jx=smoothstep(.965-fw.x,.985+fw.x,a.x), jy=smoothstep(.470-fw.y,.490+fw.y,a.y), j=max(jx,jy)*saturate(1.5-max(fw.x,fw.y)*2), h=frac(sin(dot(i,float2(12.9,78.2)))*4375.5), h2=frac(h*91.7);
c=v2*float3(.72,.71,.65)*(.86+.16*h)*(.82+.36*k0.y); float br=step(.988,h); c=lerp(c,float3(.40,.34,.27),br*.8); float cr=1-smoothstep(0,.05,abs(NO(g*.45+h).r-.5)); c*=1-cr*step(.75,h2)*.12; float so=smoothstep(.45,.85,k0.x*.6+k1.x*.4)*.35+smoothstep(1.4,0,p.y)*.25; c*=lerp(1.0.xxx,float3(.55,.48,.38),so); c=lerp(c,float3(.14,.125,.10)*(.7+.6*k1.x),j); c*=.72+.28*A; r=lerp(.08+.12*k1.y+.5*br+so*.45,.88,j);
float2 e=float2(smoothstep(.90,.975,a.x),smoothstep(.40,.48,a.y))*sign(f)*(1-j); Dt=(float2((h-.5)*.030,(h2-.5)*.030)+e*.40)*saturate(1.4-fw.x*3); } ''' # white glazed brick tiles, six inches by three, each a little askew in its bed
surf('ml_tile', GLAZE + WALLWET, nk=0)
surf('ml_cheq', FULL + 'me=saturate(SR.b*1.1); { float wr=smoothstep(.35,.75,k0.x*.5+k1.x*.5); c=lerp(c,c*1.5+.03,wr*.4*smoothstep(1,1.5,sl)); r=lerp(r,r*.6,wr*.5); } ', 'metal_plate', 1.2, .35, 0)
surf('ml_moq', TINT + 'c*=clamp(pow(sl,1.3),.35,1.6); { float e=1-saturate(abs(dot(normalize(N),normalize(VV)))); c*=.80+.55*e*e; float wo=smoothstep(.45,.8,k0.x); c=lerp(c,dot(c,.333)*float3(1.05,.98,.85)*.8,wo*.5); } r=.96;', 'dirty_carpet', 1.1, .25, .4, two=True)
surf('ml_glass', 'float d=saturate(smoothstep(.45,.85,k0.x)*.5+smoothstep(.5,.9,FL(uv*1.3).r)*.5+(1-A)*.5); c=lerp(float3(.03,.036,.036),float3(.17,.15,.12),d); r=lerp(.04,.75,d); Al=.08+d*.42;', blend=CLEAR, two=True)
surf('ml_print', 'c=Ba*' + WORN + '*(.88+.2*k0.x); c=TS>0?c:float3(.45,.42,.36); { float s=smoothstep(.55,.8,k1.x*.5+k0.y*.5); c*=lerp(1.0.xxx,float3(.7,.6,.45),s*.6); } r=.5+.25*k1.x;', two=True)
surf('ml_decal', 'c=Ba*' + WORN + '; r=.75; Al=BaA*lerp(1,smoothstep(.25,.5,k1.x*.6+k0.y*.6),.5);', blend=CLEAR)
LAMP = lambda on, k: f'{{ float q=dot(floor(Wq*1.5),float3(1.7,.3,2.9)), fc=saturate(dot(normalize(N),normalize(VV))); c=.02; r=.25; Em=v2*{k:.1f}*{on}*(.92+.06*sin(T.x*5.3+q)+.04*sin(T.x*11.7+q*2))*(.65+.6*fc)*#EG#; }}'.replace('Wq*', '(float3(Wp.x,Wp.z,Wp.y)*.01)*')
surf('ml_glowA', LAMP('On.x', 5)); surf('ml_glowA', LAMP('On.x', 5), moving=True); surf('ml_glowL', LAMP('On.y', 7)); surf('ml_glowW', LAMP('On.z', 4))
surf('ml_dial', 'c=Ba*v2*(.8+.25*k1.x); r=.06+.25*smoothstep(.55,.8,k0.x); Em=c*float3(1,.80,.48)*1.15*On.z*#EG#;', nk=0)
SWING = 'float d=P.y*.01-Kc.x, a=.018+Kc.y*exp(-d*d*.02), w=uv.y>1?1.1:2.6; return float3(uv.y*a*sin(T.x*w+uv.x),uv.y*a*.7*sin(T.x*w*.83+uv.x*2.3),0)*100;'
surf('ml_strap', PLAIN + 'c*=.8+.4*k1.x; r=.5+.2*k0.x;', wpo=SWING, nanite=False) # what hangs: how far below the hook is in the unwrapping. One of them runs over the roof, and all near it swing
surf('ml_water', '{ float2 q=p.xz, rp=(FL(q*.19+T.x*float2(.012,.021)).rg+FL(q*.37+T.x*float2(-.019,.014)).rg-1)*.11+(FL(q*.06+T.x*.006).rg-.5)*.10; c=float3(.006,.010,.009)+float3(.05,.055,.045)*smoothstep(.72,1,FL(q*.11+T.x*.004).b)*.5; r=.05+.25*smoothstep(.72,1,FL(q*.11+T.x*.004).b); Dn=float3(rp.x,rp.y,0); }', nk=0)
surf('ml_river', '''{ float3 V=normalize(p-float3(CP.x,CP.z,CP.y)*.01); float vn=max(abs(dot(V,n)),.15); float2 pr=V.zy/vn, q0=p.zy; float f=0, b=0, t=T.x*1.5; for(int i=0;i<4;i++){ float d=.15+i*.5; float2 q=q0+pr*d; q.y+=.10*sin(q.x*1.3+t*1.1+i); float3 a=FL(float2(q.x*.045+t*(.085-.012*i),q.y*.30+i*.37)).rgb, e=FL(float2(q.x*.11+t*.19,q.y*.62+i*.21)).rgb; float k=exp(-.75*i); f+=(smoothstep(.52,.82,a.r*.55+e.g*.5)*.8+a.b*e.b*.7)*k; b+=smoothstep(.8,1,e.b)*k*.10; }
float tp=smoothstep(7.6,6.2,q0.y)*.6+.4; float3 E=(float3(.012,.042,.040)+float3(.34,.52,.47)*f*.55+float3(.5,.6,.55)*b)*tp; c=E*.28; r=.07; Em=E*lerp(.035,.62,On.z)*#EG#; float2 rr=FL(uv*.23).rg-.5; Dn=float3(0,rr.x,rr.y)*.035; }''', nk=0) # the race behind thick glass, four sheets of it one behind the other
surf('ml_bolt', TINT.replace('Or.g*', '') + 'me=.3; c*=.7+.5*k1.x; ' + rusty(.45, .6), 'green_metal_rust', .4, .2)
for mv in (False, True): # things that exist twice: standing, and moving (hand cars, the train that flies past, hooks, doors, barricades, posts)
    kind_ = dict(moving=mv); dry = lambda s: '' if mv else s
    surf('ml_iron', TINT + 'me=Or.b*#METAL#; c*=lerp(1,clamp(sl,.55,1.5),.45); ' + rusty(.50, .64) + dry(WALLWET), 'green_metal_rust', .6, **kind_)
    surf('ml_coat', TINT + machine(.30), 'green_metal_rust', .35, .25, **kind_); surf('ml_enam', TINT + machine(.17), 'green_metal_rust', .2, .15, **kind_)
    for a, dmp in (('ml', ''), ('mt', dry(DAMP))):
        du = 0 if a == 'ml' else .7
        surf(a + '_steel', TINT + 'me=Or.b*#METAL#; c*=lerp(1,clamp(sl,.55,1.45),.45); { float s=smoothstep(.58,.84,k1.x*.6+k0.x*.4); c=lerp(c,c*float3(.55,.47,.40),s*.6); r=clamp(r*.8+(SR.g-.5)*.35+.2*s+.12*(FL(float2(uv.x*.4,uv.y*7)).r-.5),.14,1); } ' + dmp + rusty(.66, .80), 'metal_plate_02', .45, du, **kind_)
        surf(a + '_wood', TINT + 'c*=lerp(1,clamp(sl,.45,1.7),.6); { float e=smoothstep(.62,.80,k1.x*.6+k0.y*.3+(1-A)*.3); c=lerp(c,c*1.8+.015,e*.4); r=clamp(r*.78+(SR.g-.5)*.4,.22,1); r=lerp(r,.78,e*.5); } ' + dmp, 'wood_table_worn', .7, du, .5, **kind_)
        surf(a + '_cloth', 'c=Ba*' + WORN + '*lerp(1,clamp(sl,.5,1.5),.6)*(.82+.3*k0.x); r=.94; ', 'cotton_jersey', .8, du * .6, two=True, **kind_)
        surf(a + '_dark', PLAIN + 'c=max(c,.010); r=.46+.24*(k1.x-.4)+(SR.g-.5)*.2; me=#METAL#; c=lerp(c,RU*.5,smoothstep(.66,.8,k0.x*.5+k1.y*.5)*.5); ', 'metal_plate_02', .25, max(du, .35), **kind_)
        surf(a + '_gloss', PLAIN + 'r=#ROUGH#*.7+.16*k0.y+smoothstep(.6,.8,k1.x)*.2; { float2 lp=FL(uv*.6).rg-.5; Dt=lp*.03; } ', dust=du, **kind_)
    surf('mt_coat', TINT + 'r=clamp(r*.75+(SR.g-.5)*.3,.16,1); c*=lerp(1,clamp(sl,.6,1.5),.4); ' + dry(DAMP) + rusty(.60, .70), 'green_metal_rust', .4, .6, **kind_)
    surf('mt_bronze', TINT + 'me=Or.b*#METAL#; c*=lerp(1,clamp(sl,.6,1.4),.35); { float g=smoothstep(.60,.78,k0.x*.6+k1.y*.4)*.45*(1-.5*Ho.x); c=lerp(c,float3(.10,.17,.125),g); me*=1-g*1.2; float hd=smoothstep(1.6,1.0,abs(p.y-1.05)*2.4)*(1-g); r=clamp(r*.8+.06+(1-Ho.x)*.06+(SR.g-.5)*.25+g*.35,.16,1); r=lerp(r,r*.6,hd*.4); } ' + dry(DAMP), 'metal_plate_02', .3, .55, **kind_) # green in the folds, bright where hands go
    surf('mt_concrete', FULL + 'c*=.84+.32*k0.x; ' + dry(DAMP), 'concrete_layers_02', 1.1, .7, .4, **kind_)
    surf('mt_lume', '{ float fc=saturate(dot(normalize(N),normalize(VV))); c=.01; r=.3; Em=v2*3.4*(.6+.6*fc)*#EG#; }', **kind_)
    surf('mt_flame', '{ float fc=saturate(dot(normalize(N),normalize(VV))); c=.01; r=.4; Em=v2*5*(.55+.7*fc)*(.9+.07*sin(T.x*5.3+Wp.x*.07)+.05*sin(T.x*11.7+Wp.y*.09))*#EG#; }', **kind_)
    surf('mt_decal', 'c=Ba*' + WORN + '; r=.85; Al=BaA*lerp(1,smoothstep(.22,.5,k1.x*.6+k0.y*.6),.4);', blend=CLEAR, **kind_)
surf('ml_decal', 'c=Ba*' + WORN + '; r=.75; Al=BaA;', blend=CLEAR, moving=True)
# ---- the terminus
surf('mt_stone', FULL + 'c=lerp(c,c*lerp(1.0.xxx,float3(1.05,.97,.84),.6),k0.x); c*=.88+.24*k0.y; r=clamp(r*.85,.25,1); ' + DAMP, 'marble_01', .8, .7, 0)
surf('mt_verd', 'c=Ba*' + WORN + '; r=.12+Or.g*.22; { float2 k=p.xy*.16+p.zz*float2(.15,.09); float v=NO(k+.06*k0).r, ww=smoothstep(.055,0,abs(v-.5))*smoothstep(.3,.7,k1.y), v3=smoothstep(.03,0,abs(NO(k*3.1+.05*k1).g-.5))*smoothstep(.4,.7,k0.x); c=lerp(c*(.7+.6*k1.y),float3(.12,.22,.17),saturate(ww*.42+v3*.25)); r+=.12*smoothstep(.5,.8,k0.y); } ' + DAMP, dust=.7)
surf('mt_tile', GLAZE + DAMP, dust=.5, nk=0)
GOLD = '{ float g=1-BaA; float ck=smoothstep(.03,0,abs(NO(p.xz*.31+p.y*.27).r-.5))*smoothstep(.55,.75,k0.x); float st=smoothstep(.62,.86,k0.y*.6+k1.x*.4); c*=lerp(1,clamp(sl,.6,1.4),.5*(1-g)); c*=1-.55*ck; c*=lerp(1.0.xxx,float3(.62,.58,.50),st*.5); r=lerp(clamp(.70+SR.g*.2,.6,.95),.30+.15*k1.y,g); me=g*.9*(1-st*.5); } '
for n in ('mt_sky', 'mt_nave'): surf(n, 'c=Ba*' + WORN + '; ' + GOLD, 'painted_plaster_wall', .7, 0) # painted plaster with leaf laid on: where the picture's alpha is low there is gold
surf('mt_floor', '''c=Ba*#TINT#*(.84+.34*k0.x)*lerp(1,clamp(sl,.6,1.5),.45); { float4 mk=Texture2DSampleLevel(Gnd,GndSampler,(p.xz+float2(31,97))/float2(77,84),0); float2 cl=floor(p.xz/1.2); float h=frac(sin(dot(cl,float2(12.99,78.23)))*43758.5); c*=.90+.18*h; c=lerp(c,float3(.022,.115,.082)*(.6+.9*k0.y),smoothstep(.35,.65,mk.b)*.96); float rm=smoothstep(-33.5,-30,p.z), wt=smoothstep(.35,.9,mk.g);
float dd=min(1,.30*(1-mk.a*.8)+smoothstep(.08,.72,mk.r+(k1.x-.5)*.5))*lerp(1,.16,Ho.x*rm)*lerp(1,.75,Ho.x); c*=lerp(1,.5,smoothstep(.3,.9,mk.g)); r=clamp(Or.g*lerp(1.05,.62,max(mk.a,Ho.x*.5))+(SR.g-.5)*.3,.10,1); r=lerp(r,.07,wt); c=lerp(c,float3(.200,.178,.146)*(.72+.5*k1.x),dd*.78*(1-wt)); r=lerp(r,.96,dd*.9*(1-wt)); Fl=wt*.9; Dt*=1-wt; } ''', 'concrete_floor_worn_001', .5, 0, .9)
surf('mt_bed', FULL + 'c*=.6+.6*k0.x; { float wt=smoothstep(.56,.72,k0.y*.7+k0.x*.3); c*=1-.4*wt; r=lerp(r,.08,wt); Dt*=1-wt*.9; Fl=wt; } ', 'concrete_wall_006', 1.3, .45, .4)
surf('mt_globe', '{ float hh=VC.r; ' + STRIKE + 'float fc=saturate(dot(normalize(N),normalize(VV))); c=float3(.56,.53,.45); r=.12+.2*k0.x; Em=float3(1,.77,.45)*lv*(1.1+2.3*fc*fc)*#EG#; }', dust=.6)
surf('mt_fan', '''{ float hh=.4; ''' + STRIKE + '''float sg=floor(uv.x*2), h=frac(sin(sg*12.9+floor(uv.y*6)*7.7)*4375.5), q=uv.y; float3 e=q<.36?float3(1,.50,.10):q<.68?lerp(float3(.92,.62,.22),float3(.10,.42,.24),step(.5,frac(uv.x))):lerp(float3(.03,.24,.19),float3(.03,.12,.30),h); if(q>.86) e=lerp(e,float3(.90,.48,.12),.75);
float2 g=float2(abs(frac(uv.x*2)-.5),abs(frac(q*6)-.5)); float ld=smoothstep(.47,.44,g.x)*smoothstep(.47,.43,g.y); float wv=NO(uv*float2(.7,1.9)+h).r; e*=(.75+.5*h)*(.55+.6*k0.x)*(.7+.6*wv)*ld; Em=e*(.012+.72*lv)*#EG#; c=lerp(.03.xxx,e*.10,ld); r=lerp(.45,.08,ld); me=(1-ld)*.7; float2 lp=NO(uv*float2(.9,1.7)+h*3).rg-.5; Dt=lp*.12*ld+float2(smoothstep(.40,.47,g.x)*sign(frac(uv.x*2)-.5),smoothstep(.40,.47,g.y)*sign(frac(q*6)-.5))*.3; }''') # leaded glass: each pane its own pull, the leads standing proud
D_ = S['atlas']['dial']; HAND = ' { float2 d=float2(sin(#a),cos(#a)); float yy=dot(g,d), xx=abs(dot(g,float2(d.y,-d.x))); k=max(k,smoothstep(.008,0,xx-#w*(1-.45*saturate(yy/#l)))*step(-.10,yy)*smoothstep(.006,0,yy-#l)); }'; hand = lambda a, l, w: HAND.replace('#a', a).replace('#l', str(l)).replace('#w', str(w))
surf('mt_dial', '{ float hh=.3; ' + STRIKE + 'float3 t=CARD(float2(%.5f,%.5f)+uv*float2(%.5f,%.5f)).rgb; float2 g=uv-.5; float a=Ck.x*6.283185, k=0;' % (D_[0], D_[1], D_[2] - D_[0], D_[3] - D_[1]) + hand('(a/12)', .27, .026) + hand('a', .41, .017) + ' k=max(k,smoothstep(.036,.030,length(g))); c=lerp(t,float3(.012,.014,.016),k)*step(length(g),.5); r=.10+.2*k0.x; Em=c*float3(1,.84,.58)*1.5*lv*#EG#; }')
surf('mt_pane', '''{ float cc=floor(uv.x), f=frac(uv.x), h=frac(sin(cc*12.9+floor(p.x+p.z)*.37)*4375.5); float3 cl=h<.33?float3(.22,.07,.05):h<.66?float3(.08,.11,.16):float3(.18,.15,.10); cl*=.75+.15*sin(f*34+h*9); cl*=.7+.6*NO(float2(uv.x*1.7,uv.y*.6)).r; float tp=.93-.05*h-.05*sin(f*3.1), sl2=max(smoothstep(tp-.01,tp+.02,uv.y),smoothstep(.025,0,f)), cd=.11+.02*sin(T.x*7)+.015*sin(T.x*13);
float3 dk=cl*.012+float3(1,.52,.18)*(sl2*cd+cd*.05), rm=float3(1,.62,.28)*(.30+.5*smoothstep(.1,1,uv.y))*(.8+.4*k1.x); Em=lerp(dk,rm,Ho.x)*#EG#; c=float3(.010,.014,.015); r=.05+.35*smoothstep(.55,.85,k0.x); }''') # the signal box: blankets behind the glass and one candle. Later the blankets are down
surf('mt_pglass', 'c=float3(.012,.020,.022); r=.05+.3*smoothstep(.55,.85,k0.x); me=.1; c=lerp(c,float3(.10,.09,.07),smoothstep(.55,.9,k0.x)*.4);')
surf('mt_glass', 'float d=saturate(smoothstep(.55,.9,k0.x)*.4+(1-A)*.5+smoothstep(.55,.9,FL(uv*1.1).g)*.35); c=lerp(float3(.04,.047,.047),float3(.18,.16,.13),d); r=lerp(.05,.7,d); Al=.10+d*.35;', blend=CLEAR, two=True)
surf('mt_outline', 'c=float3(.74,.70,.56)*(.8+.3*k1.x); r=.9;')
surf('mt_print', 'c=Ba*' + WORN + '; c=TS>0?c:float3(.52,.49,.43)*(.72+.28*A); { float s=smoothstep(.55,.8,k1.x*.5+k0.y*.5); c*=lerp(1.0.xxx,float3(.78,.68,.52),s*.5); } r=.62+.2*k1.x; Al=BaA;', dust=.3, blend=CUTOUT, two=True)
surf('mt_leaf', 'c=Ba*' + WORN + '; r=.55+.2*k1.x; Al=BaA+.05;', blend=CUTOUT, two=True)
SWAY = 'float3 q=float3(P.x,P.z,P.y)*.01; float w=max(0,3.62-q.y), s=sin(T.x*.9+q.x*.9+q.z*1.3)+.4*sin(T.x*2.1+q.x*2.7); return float3(1,1,0)*s*w*5;'
surf('mt_wash', 'c=Ba*' + WORN + '*lerp(1,clamp(sl,.5,1.5),.6)*(.85+.25*k0.x); r=.94;', 'cotton_jersey', .8, two=True, wpo=SWAY, nanite=False); surf('mt_washp', 'c=Ba*' + WORN + '; r=.9;', two=True, wpo=SWAY, nanite=False)
# the wall of names: r = who came when, g = which pen, a = ink. The newest is written while you watch
surf('mt_names', 'float o=floor(Ba.r*255+.5), on=o==Sk.x?0:smoothstep(0,1,Nm.x-o+1); c=Ba.g<.2?float3(.030,.032,.040):Ba.g<.45?float3(.22,.035,.025):Ba.g<.7?float3(.03,.07,.20):Ba.g<.9?float3(.04,.13,.07):float3(.16,.09,.04); r=.8; Al=BaA*on;', blend=CLEAR, moving=True)
A_, B_ = (','.join('%.5f' % v for v in S['atlas'][k]) for k in ('dep0', 'dep1')) # departures: letters turn over one after another when somebody comes home
surf('mt_board', '''{ float4 ra=float4(#A#), rb=float4(#B#); float2 nn=float2(26,7), cl=floor(uv*nn), f=frac(uv*nn); float h=frac(sin(dot(cl,float2(12.99,78.23)))*43758.5), k=Ho.x*1.6-h*.5-(nn.y-cl.y)/nn.y*.4, go=step(.02,k)*step(k,.55); float2 u=uv; if(go>.5) u=(floor(float2(frac(h*7+floor(T.x*14)*.37),frac(h*3+floor(T.x*14)*.61))*nn)+f)/nn;
float3 a=CARD(lerp(ra.xy,ra.zw,u)).rgb, b=CARD(lerp(rb.xy,rb.zw,u)).rgb; c=lerp(a,b,step(.3,k))*(1-.5*go*step(.46,f.y)*step(f.y,.54)); float gap=max(smoothstep(.47,.5,abs(f.x-.5)),smoothstep(.02,0,abs(f.y-.5))*.6); c*=1-gap*.7; r=.35+gap*.3; Em=c*c*float3(1,.82,.5)*2.2*#REG#*#EG#; }'''.replace('#A#', A_).replace('#B#', B_), moving=True)
surf('mt_ghost', 'Em=VC*DY*#EG#; c=0;', blend=PLUS, two=True, unlit=True, moving=True) # where something could be built: only an outline of light
print('SURFACES', len(MADE))
# ---- the level
LEVEL = '/Game/Under/Terminus'
if not EA.does_asset_exist(LEVEL): LV.new_level(LEVEL)
else: LV.load_level(LEVEL); [ACT.destroy_actor(a) for a in ACT.get_all_level_actors() if not isinstance(a, (U.WorldSettings, U.Brush))]
imp([f"{PACK3}mesh/{p['file']}.glb" for p in S['pieces']], '/Game/Under/Mesh'); found = {}; [found.setdefault(str(a.asset_name), a) for a in U.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Under/Mesh', recursive=True) if str(a.asset_class_path.asset_name) == 'StaticMesh']; SMS = U.get_editor_subsystem(U.StaticMeshEditorSubsystem); bad = 0
SEE = ('ml_glass', 'mt_glass', 'ml_decal', 'mt_decal'); SOFT_ = ('ml_strap', 'mt_wash', 'mt_washp'); LIGHTS = ('ml_glowA', 'ml_glowL', 'ml_glowW', 'mt_globe', 'mt_lume', 'mt_flame'); without = set()
for p in S['pieces']:
    a = found.get(p['file'])
    if not a: print('MISSING MESH', p['file']); bad += 1; continue
    sm = a.get_asset(); b = sm.get_bounding_box(); w = [p['min'][0], p['min'][2], p['min'][1]]; g = [b.min.x / 100, b.min.y / 100, b.min.z / 100]
    if max(abs(x - y) for x, y in zip(w, g)) > .05: print('AXES?', p['file'], w, g); bad += 1
    if p['mat'] not in MADE: without.add(p['mat']); continue
    nn = sm.get_editor_property('nanite_settings'); nn.enabled = p['mat'] not in SEE + SOFT_ and p['tris'] > 300; SMS.set_nanite_settings(sm, nn, True); sm.set_material(0, MADE[p['mat']]); act = ACT.spawn_actor_from_object(sm, U.Vector(0, 0, 0)); act.set_actor_label(p['file']); act.set_folder_path(p['fam']); c = act.static_mesh_component; c.set_mobility(U.ComponentMobility.STATIC); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
    if p['mat'] in SEE + LIGHTS: c.set_cast_shadow(False) # a globe must not stand in the way of the lamp inside it
    if p['mat'] in SOFT_: put(c, bounds_scale=1.6)
    if p['fam'] == 'home': act.set_editor_property('tags', ['under:home']) # what people bring: UnderDraw.cpp shows it once they have come
print('LEVEL', len(S['pieces']), 'pieces, without a recipe:', without or 'none')
# ---- lamps: four times the game's candela, as in chapters 0 and 1. The lamp a person sees has glass with a size and a depth, and its shine follows the light (UnderDraw.cpp, tags lens:)
m = fnew('M_Lens', used_with_nanite=True); e = custom(m, 'float fc=saturate(dot(normalize(N),normalize(V))); return Glow*Gain*(.35+.75*fc*fc);', dict(N=(node(m, U.MaterialExpressionVertexNormalWS, -1400, 0), ''), V=(node(m, U.MaterialExpressionCameraVectorWS, -1400, 100), ''), Glow=(vec(m, 'Glow', (0, 0, 0, 1), 200), ''), Gain=(scalar(m, 'Gain', 12, 300), ''))); out(m, e, '', MP.MP_EMISSIVE_COLOR); out(m, node(m, U.MaterialExpressionConstant3Vector, -300, 300, constant=U.LinearColor(.32, .31, .28, 1)), '', MP.MP_BASE_COLOR); out(m, scalar(m, 'Rough', .22, 400), '', MP.MP_ROUGHNESS); ME.recompile_material(m); BULB = m
def fmi(n, parent): q = UM + n; i = EA.load_asset(q) if EA.does_asset_exist(q) else AT.create_asset(n, UM.rstrip('/'), U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(i, parent); return i
def lens(l, mesh, at, rot, scale, k): i = fmi('MI_lens_' + l['type'], BULB); ME.set_material_instance_scalar_parameter_value(i, 'Gain', k * 1.1 * EG); ME.update_material_instance(i); a = ACT.spawn_actor_from_object(EA.load_asset('/Engine/BasicShapes/' + mesh), at, rot); a.set_actor_label('LENS_' + l['id']); a.set_actor_scale3d(U.Vector(*scale)); c = a.static_mesh_component; c.set_mobility(U.ComponentMobility.MOVABLE); c.set_material(0, i); c.set_cast_shadow(False); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); a.set_editor_property('tags', ['lens:' + l['id']]); a.set_folder_path('lamps')
RADIUS = dict(moon2=42, globe=15, ring=60, room=11, cove=8, wall=9, work=12, bay=24, glow=12); ROOM = dict(hall=0, A=1, B=2, C=3)
def lamp(l, at, name, tag):
    a = P(*at); d = P(*l['dir']); rot = U.MathLibrary.find_look_at_rotation(U.Vector(0, 0, 0), d); wide = math.degrees(l['half']); ty = l['type']
    if ty == 'strip': ax = P(1, 0, 0) if l.get('axis') == 'x' else P(0, 0, 1); rot = U.MathLibrary.make_rot_from_xy(d, ax); A = ACT.spawn_actor_from_class(U.RectLight, a, rot); k = A.rect_light_component; k.set_source_width(max(.3, l.get('len') or 1) * 100); k.set_source_height(5); put(k, barn_door_angle=88.0)
    elif wide > 85: A = ACT.spawn_actor_from_class(U.PointLight, a, rot); k = A.point_light_component; k.set_source_radius(RADIUS.get(ty, 10)); k.set_soft_source_radius(RADIUS.get(ty, 10) * .5)
    else: A = ACT.spawn_actor_from_class(U.SpotLight, a, rot); k = A.spot_light_component; k.set_outer_cone_angle(min(80, wide)); k.set_inner_cone_angle(min(79, math.degrees(math.acos(max(-1, min(1, l['cosI'])))))); k.set_source_radius(RADIUS.get(ty, 10)); k.set_soft_source_radius(RADIUS.get(ty, 10) * .5)
    k.set_mobility(U.ComponentMobility.MOVABLE); k.set_editor_property('intensity_units', U.LightUnits.CANDELAS); k.set_intensity(l['I'] * 4); k.set_attenuation_radius(l['range'] * 100); k.set_light_color(U.LinearColor(*l['color']), False); k.set_cast_shadows(True); k.set_editor_property('volumetric_scattering_intensity', .5 * (l.get('vol') or 1)); A.set_actor_label(name); A.set_editor_property('tags', [tag]); A.set_folder_path('lamps'); return A
for l in S['lit']: l['I'] *= .5 if l.get('twin') else 1 # the browser lets one light do for the two globes of a column: here each globe gives its half
for l, raw in zip(S['lit'], S['lights']):
    lamp(l, l['p'], 'L_' + l['id'], 'lamp:' + l['id']); d = l['dir']; at = [l['p'][i] + d[i] * .02 for i in range(3)]; ty = l['type']
    if l.get('twin'): lamp(l, l['twin'], 'TW_' + l['id'], 'soft:%d' % ROOM.get(raw.get('pw'), 5)) # one switch, two globes on the column
    if ty in ('work', 'wall', 'bay') and not raw.get('bare'): r_ = l['rad'] * .8; lens(l, 'Sphere', P(*at), U.MathLibrary.find_look_at_rotation(U.Vector(0, 0, 0), P(*d)), (r_ * .55, r_ * 2, r_ * 2), 26 if ty == 'work' else 12) # a thick glass, half as deep as it is wide
    if ty == 'strip': ax = P(1, 0, 0) if l.get('axis') == 'x' else P(0, 0, 1); lens(l, 'Cylinder', P(*at), U.MathLibrary.make_rot_from_z(ax), (.044, .044, max(.3, l.get('len') or 1)), 11)
# the small lamps the browser only works out per corner of a mesh: here real ones. The first four kinds repeat what a globe above already gives downwards, so they get part of it; engine bounces do the rest
FILL3 = [(1, .74, .43, .4), (1, .74, .43, .4), (1, .74, .43, .4), (1, .74, .43, .4), (1, .56, .22, 1), (1, .07, .03, .55), (.32, .52, .95, .5)]
for i, (x, y, z, reach, s_, ch) in enumerate(S['soft']): cr, cg, cb, g = FILL3[ch]; a = ACT.spawn_actor_from_class(U.PointLight, P(x, y, z)); k = a.point_light_component; k.set_mobility(U.ComponentMobility.MOVABLE); k.set_editor_property('intensity_units', U.LightUnits.CANDELAS); k.set_intensity(4 * s_ * g); k.set_light_color(U.LinearColor(cr, cg, cb), False); k.set_attenuation_radius(reach * 100); k.set_source_radius(3 if ch == 4 else 8); k.set_cast_shadows(True); k.set_editor_property('volumetric_scattering_intensity', .3); a.set_actor_label(f'SOFT_{i}'); a.set_editor_property('tags', [f'soft:{ch}']); a.set_folder_path('soft')
# ---- air and eye. No sky, no sun: what is not lit is black. UnderDraw.cpp gives both layers of fog the numbers of the place you are in
F = ACT.spawn_actor_from_class(U.ExponentialHeightFog, P(0, 0, 0)); F.set_actor_label('FOG_under'); AIR3 = F.component; AIR3.set_fog_density(.010 * 12); AIR3.set_fog_height_falloff(.001); s2 = AIR3.get_editor_property('second_fog_data'); s2.set_editor_property('fog_density', .012 * 12); s2.set_editor_property('fog_height_falloff', 2.0); AIR3.set_editor_property('second_fog_data', s2); AIR3.set_volumetric_fog(True); put(AIR3, fog_inscattering_luminance=U.LinearColor(0, 0, 0, 1), directional_inscattering_luminance=U.LinearColor(0, 0, 0, 1), volumetric_fog_scattering_distribution=.45, volumetric_fog_distance=6000.0, volumetric_fog_extinction_scale=1.0, sky_atmosphere_ambient_contribution_color_scale=U.LinearColor(0, 0, 0, 1))
pp = ACT.spawn_actor_from_class(U.PostProcessVolume, U.Vector(0, 0, 0)); pp.set_actor_label('PP_all'); pp.set_editor_property('unbound', True); BIAS = lambda e: math.log2(e) + .45 # the same sum as in Mirror.cpp, where the game's own eye takes over
def post(**kw):
    s = pp.get_editor_property('settings'); [put(s, **{'override_' + k: True, k: v}) for k, v in kw.items()]; pp.set_editor_property('settings', s)
post(dynamic_global_illumination_method=U.DynamicGlobalIlluminationMethod.LUMEN, reflection_method=U.ReflectionMethod.LUMEN, auto_exposure_method=U.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=BIAS(1.85), bloom_intensity=.5, vignette_intensity=.3, film_toe=.52, film_grain_intensity=.15, lumen_scene_lighting_quality=2.0, lumen_final_gather_quality=2.0, lumen_reflection_quality=2.0, lumen_max_trace_distance=12000.0, lumen_scene_detail=2.0, local_exposure_shadow_contrast_scale=.85)
# ---- what moves, shared with the other chapters: same names, same place. The two simulated flame books are made on the machine (fire_sim.py)
for g in ('fx_flame.png', 'fx_smoke.png'):
    if not os.path.exists(PACK3 + 'dyn/tex/' + g): shutil.copy('/work/pack/dyn/tex/' + g, PACK3 + 'dyn/tex/' + g)
part = lambda g: open(REPO + 'tools/unreal/look/' + g).read().replace('/work/pack/', PACK3); exec(part('dynmat.py'), globals()); CARDS3 = DJ.pop('cards'); exec(part('dyn.py'), globals()) # chapter 0 has cards of the same name: ours go into our own folder
[a.set_editor_property('tags', ['lamp:' + l['id']]) for l in S['lit'] for a in actors('L_' + l['id']) if a.get_actor_label() == 'L_' + l['id']]
for d in DJ['list']:
    k = d['mat']['name'] or ''; q = f"{DP}/{d['key']}"; n = 'MI_' + (k or d['key']); i = EA.load_asset(f'{DP}/{n}') if EA.does_asset_exist(f'{DP}/{n}') else None
    if i and d['mat'].get('flipY') is not None: ME.set_material_instance_scalar_parameter_value(i, 'FlipV', 1.0 if d['mat']['flipY'] else 0.0); ME.update_material_instance(i) # which way up a picture is
    if k.startswith(('ml_', 'mt_')): M = MADE.get(k + '_d'); (EA.load_asset(q).set_material(0, M) if M else (print('NO RECIPE for', d['key'], k), without.add(k)))
def bare(n, code, base, **p): m = fnew(n, used_with_instanced_static_meshes=True, **p); e = custom(m, code, dict(DY=(node(m, U.MaterialExpressionPerInstanceCustomData3Vector, -900, 0, data_index=0), ''))); out(m, e, '', MP.MP_EMISSIVE_COLOR); out(m, node(m, U.MaterialExpressionConstant3Vector, -300, 300, constant=U.LinearColor(base, base, base, 1)), '', MP.MP_BASE_COLOR); out(m, scalar(m, 'Rough', .3, 500), '', MP.MP_ROUGHNESS); ME.recompile_material(m); return m
EA.load_asset(DP + '/d_ml_lens').set_material(0, bare('M_GearLens', f'return DY*{EG * 1.6:.2f};', .05)); EA.load_asset(DP + '/d_ml_needles').set_material(0, bare('M_Needle', 'return DY*0;', .006, two_sided=True))
# ---- the machine you can hardly see. Its plates let the room through in a fine pattern (Solid), and a second skin over them bends the light at its edges (Coat)
SHELL = body('M_Dyn_shell', 'solid'); put(SHELL, blend_mode=CUTOUT, opacity_mask_clip_value=.5); so_ = scalar(SHELL, 'Solid', 1, 2000); sp = node(SHELL, U.MaterialExpressionScreenPosition, -900, 2100)
e = custom(SHELL, 'float q=frac(52.9829189*frac(dot(floor(Px*.5),float2(.06711056,.00583715)))); Mk=q>Solid?0:1; return float3(.30,.55,.62)*step(Solid-.10,q)*step(Solid,.985)*%.2f;' % EG, dict(Px=(sp, 'PixelPosition'), Solid=(so_, '')), more=(('Mk', F1),), y=2000); out(SHELL, e, '', MP.MP_EMISSIVE_COLOR); out(SHELL, e, 'Mk', MP.MP_OPACITY_MASK); ME.recompile_material(SHELL)
KEEP = dict(DM); DM['solid'] = DM['coat'] = SHELL
for d in DJ['list']:
    if d['key'].startswith('bot_stalker_shell'): EA.load_asset(f"{DP}/{d['key']}").set_material(0, inst(dict(d['mat'], name='stalker_shell', emissive=None), 'stalker_shell'))
DM.update(KEEP)
mpc = lambda m, k, y: (node(m, U.MaterialExpressionCollectionParameter, -1600, y, collection=MPC, parameter_name=k), '')
m = fnew('M_Coat', blend_mode=OVER, two_sided=False, shading_model=U.MaterialShadingModel.MSM_UNLIT); ct = (node(m, U.MaterialExpressionVectorParameter, -1600, 0, parameter_name='Coat', default_value=U.LinearColor(1, 0, 0, 0)), 'RGBA'); vn = (node(m, U.MaterialExpressionVertexNormalWS, -1600, 200), ''); wp = (node(m, U.MaterialExpressionWorldPosition, -1600, 300), ''); cp = (node(m, U.MaterialExpressionCameraPositionWS, -1600, 400), '')
e = custom(m, '''float3 p=float3(P.x,P.z,P.y)*.01, n=float3(N.x,N.z,N.y), v=float3(CP.x,CP.z,CP.y)*.01-p; float d=length(v); v/=d; float e=1-abs(dot(normalize(n),v)), rim=pow(e,2.4); float3 l=p-To.xyz; float ld=max(length(l),.01), a=dot(l/ld,Be.xyz), ring=smoothstep(.76,.88,a)*(1-.75*smoothstep(.93,.985,a))*Coat.z/(1+ld*ld*.012);
float shim=.72+.28*sin(p.y*46+Coat.w*3.1+sin(p.x*31-Coat.w*2.3)*2), faint=(.012+.16*ring)*shim, k=(rim*faint+pow(e,1.5)*Coat.y*2.1+Coat.y*.05)*(1-Coat.x), dark=(pow(e,1.1)*(.10+.35*ring)+Coat.y*1.75)*(1-Coat.x); Al=clamp(dark,0,.94); return lerp(float3(.62,.80,.86),float3(.80,.93,1),rim)*k;''', dict(P=wp, N=vn, CP=cp, Coat=ct, To=mpc(m, 'torch', 500), Be=mpc(m, 'beam', 600)), more=(('Al', F1),))
out(m, e, '', MP.MP_EMISSIVE_COLOR); out(m, e, 'Al', MP.MP_OPACITY); out(m, custom(m, 'return N*length(P-CP)*(.0021+.0032*Coat.y);', dict(N=vn, P=wp, CP=cp, Coat=ct), y=600), '', MP.MP_WORLD_POSITION_OFFSET); ME.recompile_material(m)
# ---- what C++ draws each frame from messages 26 and 27 (Under.h lays the cards): grit, curtains of dust, glints of scrap, sparks, steam. U0 the corner, A strength, age, seed
LAMPAT = 'float3 lv=o-To.xyz; float ld=length(lv)+.001, lc=dot(lv/ld,Be.xyz); float3 beam=float3(1,.965,.90)*Tn.x*(smoothstep(.80,.965,lc)*.75+smoothstep(.93,.995,lc)*.8)/(1+.035*ld*ld)*smoothstep(.25,1.1,ld); ' # the headlamp, as dust sees it
TORCHAT = 'float3 lv=o-To.xyz; float ld=length(lv), beam=Tn.x*smoothstep(.80,.985,dot(lv/max(ld,.1),Be.xyz))*smoothstep(.3,1.6,ld)/(1+ld*ld*.05); ' # and as water sees it
ND = '#define NO(u) Texture2DSampleLevel(Noi,NoiSampler,(u),0)\n#define FL(u) Texture2DSampleLevel(Flo,FloSampler,(u),0)\n#define HH(n) frac(sin((n)*78.233+3.1)*43758.5453)\n'
AIR = ND + 'int id=(int)floor(VC.r*8); float3 o=float3(P.x,P.z,P.y)*.01; float2 q=U0; float st=A.x, age=A.y, sd=B.x, t=T.x; ' + LAMPAT + '''float3 c=0; float a=0; float rr=length(q), near=saturate((SD-PD)/14);
if(id==0){ a=smoothstep(1,.35,rr)*st; c=(Am.rgb*.7+beam*2.6)*float3(.86,.82,.75); Al=a*.85; return c*a*K; }
if(id==1){ float f=sd*7.3, y=q.y*.5+.5, e=1-abs(q.x+(NO(float2(o.y*.16+t*.10,f)).r-.5)*.7), th=NO(float2(q.x*.30+f,o.y*.055+t*.13)).r, fi=NO(float2(q.x*1.15+f*2,o.y*.16+t*.30)).g, gr=NO(float2(q.x*3.1+f*3,o.y*.42+t*.55)).r, n=th*.55+fi*.30+gr*.22; a=smoothstep(.30,.98,n+e*.22)*pow(saturate(e),1.35)*smoothstep(0,.42,y)*smoothstep(1,.90,y)*lerp(1,.55,y*age)*st*near; c=(Am.rgb*.55+beam*.62)*float3(.88,.85,.80)*(.6+.7*n); Al=a*.5; return c*a*K; }
if(id==2){ float n=NO(q*.20+sd*5+age*.10).r*.6+NO(q*.55-sd*3-age*.07).g*.4; a=smoothstep(1,.1,rr)*smoothstep(.28,.78,n+(1-rr)*.3)*st*near; c=(Am.rgb*.55+beam*.62)*float3(.88,.85,.80)*(.6+.7*n); Al=a*.5; return c*a*K; }
if(id==3){ float2 b=abs(q); float g=exp(-dot(b,b)*14), s=exp(-b.x*26)*exp(-b.y*3)+exp(-b.y*26)*exp(-b.x*3); Al=0; return float3(3,2.1,1.05)*(g+s*.8)*st*smoothstep(1,.6,max(b.x,b.y))*K; }
if(id==4){ float e=max(0,1-q.x*q.x)*max(0,1-q.y*q.y); Al=0; return float3(1,.62,.24)*e*9*st*K; }
float n=FL(q*.16+age*.3).r+FL(q*.31-age).g-1; a=smoothstep(1,.15,rr+n*.8)*st*near; float tb=Tn.x*smoothstep(.80,.985,lc)*smoothstep(.3,1.6,ld)/(1+ld*ld*.05); c=lerp(float3(.82,.9,.95),float3(1,.74,.42),On.z)*(.035+.8*tb+.55*On.z); Al=a; return c*a*K;'''
def cards(m, code, where=None, sets=3): # the inputs every heap of cards knows
    y = [0]
    def nd(cls, **p): y[0] += 90; return node(m, cls, -1600, y[0], **p)
    vc = nd(U.MaterialExpressionVertexColor); IN = dict(U0=lambda: (nd(U.MaterialExpressionTextureCoordinate, coordinate_index=0), ''), A=lambda: (nd(U.MaterialExpressionTextureCoordinate, coordinate_index=1), ''), B=lambda: (nd(U.MaterialExpressionTextureCoordinate, coordinate_index=2), ''), D=lambda: (nd(U.MaterialExpressionTextureCoordinate, coordinate_index=3), ''), VC=lambda: (vc, ''), VA=lambda: (vc, 'A'), P=lambda: (nd(U.MaterialExpressionWorldPosition), ''), CP=lambda: (nd(U.MaterialExpressionCameraPositionWS), ''),
        SD=lambda: (nd(U.MaterialExpressionSceneDepth), 'R'), PD=lambda: (nd(U.MaterialExpressionPixelDepth), ''), Noi=lambda: (nd(U.MaterialExpressionTextureObject, texture=NOISE, sampler_type=LINEAR), ''), Flo=lambda: (nd(U.MaterialExpressionTextureObject, texture=FLOW, sampler_type=LINEAR), ''), K=lambda: (scalar(m, 'Gain', EG, 3000), ''), **{k: (lambda v=v: mpc(m, v, 3100)) for k, v in dict(T='time', To='torch', Be='beam', Tc='torchC', Tn='torchOn', Am='dust', On='on', Ho='home', Pw='power', Ey='eyes', Ec='eyesC', N0='near0', N1='near1', N2='near2').items()})
    use = lambda s: {k: f() for k, f in IN.items() if re.search(r'\b%s(Sampler)?\b' % k, s)}; e = custom(m, code, use(code), more=(('Al', F1),)); out(m, e, '', MP.MP_EMISSIVE_COLOR); out(m, e, 'Al', MP.MP_OPACITY)
    if where: out(m, custom(m, where, use(where), y=600), '', MP.MP_WORLD_POSITION_OFFSET)
    ME.recompile_material(m); EA.save_loaded_asset(m); return m
FLAT = dict(two_sided=True, shading_model=U.MaterialShadingModel.MSM_UNLIT); cards(fnew('M_Air', blend_mode=OVER, **FLAT), AIR)
# the wire, the rings and the bead of the clicker, and the string of the little machine: the shaders of chapter 2, made again here so that this chapter stands without it
src = open(REPO + 'tools/unreal/look/ch2_water.py').read(); q = {}; exec('\n'.join([next(s for s in src.split('\n') if s.startswith('H1 = ')), src[src.index('HACK = H1'):src.index('quad_in = ')]]), q); cards(fnew('M_Hack', blend_mode=OVER, **FLAT), q['HACK'])
m = fnew('M_Cord', two_sided=True); out(m, custom(m, 'float t=frac(uv.y*140+uv.x*2); return float3(.48,.032,.023)*(.55+.6*smoothstep(0,.5,abs(t-.5)));', dict(uv=(node(m, U.MaterialExpressionTextureCoordinate, -900, 0), ''))), '', MP.MP_BASE_COLOR); out(m, scalar(m, 'Rough', .85, 200), '', MP.MP_ROUGHNESS); ME.recompile_material(m)
# ---- heaps of cards that a clock alone moves: drips, motes, steam over the pots, eyes in the dark. Each card is worked out from its seeds (A and B; corner in U0), by the vertex shaders of line.js, render/metro.js, weapons/metrofx.js, home.js and enemies/resistance.js
VIEW = ND + 'float3 Rt=ResolvedView.ViewRight, Uw=ResolvedView.ViewUp, Fw=ResolvedView.ViewForward, cam=float3(CP.x,CP.z,CP.y)*.01; '; TOWARD = ' return float3(o.x,o.z,o.y)*100+(Rt*k.x+Uw*k.y)*100-P;'; HERE = 'float3 cam=float3(CP.x,CP.z,CP.y)*.01, o=float3(P.x,P.z,P.y)*.01; '; AWAY = ' float dz=dot(float3(o.x-cam.x,o.z-cam.z,o.y-cam.y),Fw); '
DRIP = 'float per=1.1+frac(B.y*3.7)*2.6, t=fmod(T.x+B.y,per), y=A.y-4.9*t*t; '; POT = 'float kk=frac(T.x*.16+A.x*7.31+A.y*3.7); '
DROP = 'float kn=A.x, s=A.y, TT=1.9+4.6*HH(s), t=frac(T.x/TT+HH(s+3))*TT; float3 b=float3(-4.4+5.2*HH(s+1),4.93,45+58*frac(s*.618)); bool ln=kn<.5&&t<=1; '
MOTE = 'float3 bx=float3(9,5,9); float tt=T.x, s=B.y*6.28; '
AM = 'float s=A.x, z=HH(s+8); '
HEAPS = {
    'drips': (PLUS, DRIP + 'float len=clamp(t*9.8*.016,.012,.16); float3 c=float3(A.x,y,B.x); return float3(c.x,c.z,c.y)*100+Rt*(U0.x*.45)+float3(0,0,1)*(U0.y*len*100)*step(0,y)-P;', DRIP + HERE + TORCHAT + 'Al=1; float v=step(0,y)*(.05+1.5*beam+.5*(o.z<44?On.z:On.y)+(o.z>104?.3:0)); return float3(.75,.85,.9)*v*max(0,1-U0.x*U0.x)*saturate(1-U0.y*.8)*K;'),
    'pot': (OVER, POT + 'float3 o=float3(A.x+.10*sin(T.x*.7+A.x*9)*kk,A.y+kk*1.1*B.y,B.x); float2 k=U0*.5*B.y*(.25+.75*kk)*step(.01,Ho.x);' + TOWARD, POT + 'float2 u=U0*.5+.5; float n=NO(u*.32+float2(B.x*.7,-T.x*.05+A.x)).r*.6+NO(u*.8+float2(A.x,-T.x*.09)).g*.4, rr=length(U0); float a=smoothstep(1,.1,rr)*smoothstep(.25,.8,n+(1-rr)*.25)*smoothstep(0,.15,kk)*(1-kk)*.17*Ho.x*saturate((SD-PD)/10); Al=a; return float3(.92,.74,.52)*a*K*.6;'),
    'motes': (PLUS, MOTE + 'float3 o=float3(A.x,A.y,B.x)*bx+float3(sin(tt*.13+s)*.5+tt*.021,-tt*(.018+.05*D.x)+sin(tt*.31+s*2)*.06,cos(tt*.11+s*3)*.5); o=o-cam+bx*.5; o=o-bx*floor(o/bx)-bx*.5+cam;' + AWAY + 'float d=max(dz,.1), wd=.0045+.010*VA*VA*VA, pu=ResolvedView.ViewSizeAndInvSize.y*ResolvedView.ViewToClip[1][1]*.5, px=wd*pu/d, bl=1+2.2*(1-smoothstep(.3,1.4,d)), sz=min(max(px*bl,1.5),22); float2 k=dz<.28?0:U0*sz*.5*d/pu;' + TOWARD,
        MOTE + HERE + 'float3 rv=o-To.xyz; float hd=max(length(rv),.01), ca=dot(rv/hd,Be.xyz), a2=max(2*(1-ca),0), a=sqrt(a2), q=(a-.235)/.035, sh=.84*exp(-a2*30)+.05*exp(-q*q)+.20*smoothstep(.62,.975,ca), e=sh*To.w/(hd*hd+5), gl=.35+.65*pow(.5+.5*sin(tt*(.7+D.y*1.9)+s*5),3), pw=cam.z<-3?(cam.z>-36.3?Pw.x:cam.x<-12.5?Pw.y:cam.x<9.9?Pw.z:Pw.w):cam.z<44?On.z:On.y; Al=1; return (Tc.rgb*e*.10+float3(1,.74,.42)*.035*pw)*gl*(1-smoothstep(3.2,4.5,max(abs(o.x-cam.x),abs(o.z-cam.z))))*(1-smoothstep(.25,1,length(U0)))*K;'),
    'air_motes': (OVER, AM + 'float3 bx=float3(8,3.6,8), or_=cam-bx*.5, o=float3(A.y,B.x,B.y)*bx+float3(.05,-.022-.03*z,.035)*T.x+float3(sin(T.x*(.3+.4*z)+s),.6*sin(T.x*.4+s*2),cos(T.x*(.35+.3*z)+s*3))*.13; o=o-or_; o=or_+o-bx*floor(o/bx);' + AWAY + 'float2 k=U0*max(.0019+.0026*z*z,dz*.0012)*(dz<.2||o.y<.02?0:1);' + TOWARD,
        AM + HERE + LAMPAT + 'float3 l=Am.rgb*.30+beam*.85; float4 L3[3]={N0,N1,N2}; for(int i=0;i<3;i++){ float3 q=L3[i].xyz-o; l+=float3(1,.80,.54)*L3[i].w*.9/(1+dot(q,q)*.55); } float dd=PD*.01, rr=.0019+.0026*z*z, w=max(rr,dd*.0012), a=smoothstep(1,.1,length(U0))*smoothstep(.3,.9,dd)*smoothstep(4,2.8,length(o.xz-cam.xz))*min(1,rr/w)*(.65+.35*sin(T.x*(1+z)+s)); Al=a*.22; return l*float3(.95,.88,.78)*a*K;'),
    'air_drips': (OVER, DROP + '''float3 o=b; float2 k=0; float dz=max(.05,dot(float3(b.x-cam.x,b.z-cam.z,b.y-cam.y),Fw)); if(cam.z<42) return -P; if(kn<.5){ if(t>1.5){ float g=smoothstep(1.5,TT,t); o.y-=.012*g; k=U0*max(.004*g,dz*.0008); } else if(t>1) return -P; else { float q0=max(0,t-.03); o.y=lerp(4.93-4.9*t*t,4.93-4.9*q0*q0,U0.y*.5+.5); k=float2(U0.x*max(.0042,dz*.0013),0); } }
else { float q=t-1; if(q<0||q>.42) return -P; float an=kn*1.2566+s, v=.35+.5*HH(s+kn); o=float3(b.x+cos(an)*v*q,.012+(1.2+.8*HH(kn+s*3))*q-4.9*q*q,b.z+sin(an)*v*q); if(o.y<.008) return -P; k=U0*max(.0038,dz*.0010); }''' + TOWARD,
        DROP + 'float3 cam=float3(CP.x,CP.z,CP.y)*.01, o=float3(b.x,clamp(cam.y,.1,3),b.z); ' + LAMPAT + 'float3 l=Am.rgb*.8+beam*1.1; float rr=ln?abs(U0.x):length(U0), a=smoothstep(1,.3,rr)*.8*(ln?smoothstep(-1,-.3,U0.y)*smoothstep(1,-.2,U0.y):1); Al=a*.6; return l*lerp(.5,1.5,smoothstep(.6,0,length(U0*float2(1,.5)+float2(.2,-.2))))*a*K;'),
    'eyes': (PLUS, 'float s=frac(A.x*7.31+B.x*3.17); float3 o=float3(A.x,A.y+sin(Ey.z*(.5+s*.3)+s*40)*.015,B.x); float d=distance(o,cam); float2 k=U0*float2(.31,.17)*(1+d*.012)*step(.001,Ey.x);' + TOWARD, 'float3 cam=float3(CP.x,CP.z,CP.y)*.01; float s=frac(A.x*7.31+B.x*3.17), d=distance(float3(A.x,A.y,B.x),cam), v=Ey.x*smoothstep(11,17,d)*(1-smoothstep(0,1,Ey.y-B.y*.55))*(.75+.25*s)*step(.012,frac(Ey.z*.09+s)); float2 q=abs(U0); float co=smoothstep(.17,.10,abs(q.x-.17))*smoothstep(.12,.05,q.y), ha=pow(max(0,1-length(U0*float2(1,1.1))),3); Al=1; return Ec.rgb*v*(co*5+ha*.55)*K;')}
os.makedirs('/work/proj/Saved', exist_ok=True)
for n in CARDS3:
    blend, where, code = HEAPS[n]; t = U.AssetImportTask(); t.filename = f'{PACK3}dyn/card_{n}.glb'; t.destination_path = '/Game/Under/Cards/' + n; t.automated = True; t.save = False; t.replace_existing = True; AT.import_asset_tasks([t]); mesh = next((a for a in (EA.load_asset(str(p)) for p in EA.list_assets('/Game/Under/Cards/' + n, True)) if isinstance(a, U.StaticMesh)), None)
    if not mesh: print('NOMESH card', n); bad += 1; continue
    bs = SMS.get_lod_build_settings(mesh, 0); bs.set_editor_property('use_full_precision_u_vs', True); bs.set_editor_property('remove_degenerates', False); bs.set_editor_property('generate_lightmap_u_vs', False); SMS.set_lod_build_settings(mesh, 0, bs); m = cards(fnew('M_card_' + n, blend_mode=blend, **FLAT), ND + code, VIEW + where); mesh.set_material(0, m)
    a = ACT.spawn_actor_from_object(mesh, U.Vector(0, 0, 0)); a.set_actor_label('AIR_' + n); c = a.static_mesh_component; c.set_mobility(U.ComponentMobility.MOVABLE); c.set_cast_shadow(False); c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION); put(c, bounds_scale=100000.0, affect_distance_field_lighting=False, visible_in_ray_tracing=False, affect_dynamic_indirect_lighting=False); a.set_editor_property('tags', ['air:' + n]); print('card', n, 'uv sets', SMS.get_num_uv_channels(mesh, 0))
# ---- the torch: tight middle, a faint ring from the reflector, a wide soft skirt. The cone of the lamp is 52 degrees to a side (Mirror.cpp). The same lamp as in chapter 0
m = fnew('M_Torch', DP + '/', material_domain=U.MaterialDomain.MD_LIGHT_FUNCTION); out(m, custom(m, 'float2 g=(uv-.5)*2*1.2799; float c=1/sqrt(1+dot(g,g)), a2=max(2*(1-c),0), a=sqrt(a2), r=(a-.235)/.035; float v=.84*exp(-a2*30)+.05*exp(-r*r)+.20*smoothstep(.62,.975,c); float2 k=g*3; v*=.93+.07*sin(k.x*5+sin(k.y*4))*sin(k.y*6+1.3); return v.xxx;', dict(uv=(node(m, U.MaterialExpressionTextureCoordinate, -900, 0), ''))), '', MP.MP_EMISSIVE_COLOR); ME.recompile_material(m); EA.save_loaded_asset(m)
# ---- the views. look/views3.json names them; tools/unreal/views.mjs has written the moment of each (eye, numbers, lamps, things that move) into pack3/views.json
VIEWS = json.load(open(PACK3 + 'views.json')) if os.path.exists(PACK3 + 'views.json') else {}; print('VIEWS', *VIEWS)
def shine(q=None): # lamps, glass and rooms by the numbers of one moment, as UnderDraw.cpp does it in the game
    k = q['lamps'] if q else {}; z = q['state'] if q else STATE; r_ = [*z['power'][:4], z['home'][0], 1, 1]
    for l in S['lit']:
        v = k.get(l['id'], 1 if q is None else 0)
        for a in actors('L_' + l['id']):
            if a.get_actor_label() == 'L_' + l['id']: lc(a).set_intensity(l['I'] * 4 * v) if not isinstance(a, U.RectLight) else a.rect_light_component.set_intensity(l['I'] * 4 * v)
        for a in actors('LENS_' + l['id']):
            if a.get_actor_label() == 'LENS_' + l['id']: i = fmi('MI_glow_' + l['id'], BULB); ME.set_material_instance_scalar_parameter_value(i, 'Gain', (11 if l['type'] == 'strip' else 26 if l['type'] == 'work' else 12) * 1.1 * EG); ME.set_material_instance_vector_parameter_value(i, 'Glow', U.LinearColor(*[c * v for c in l['color']], 1)); ME.update_material_instance(i); a.static_mesh_component.set_material(0, i)
    for a in actors('SOFT_') + actors('TW_'):
        t = [str(x) for x in a.get_editor_property('tags')]; ch = int(t[0].split(':')[1]) if t else 5; n = a.get_actor_label(); full = 4 * S['soft'][int(n[5:])][4] * FILL3[ch][3] if n.startswith('SOFT_') else next(l['I'] for l in S['lit'] if l['id'] == n[3:]) * 4; lc(a).set_intensity(full * r_[ch])
    [a.set_is_temporarily_hidden_in_editor(z['home'][0] < .02) for a in ACT.get_all_level_actors() if 'under:home' in [str(x) for x in a.get_editor_property('tags')]]
def stage(n): # one moment for a still: stage('hall_dark') before snap(). stage(None) puts the full measure back, which the game needs (it counts from what stands in the level)
    [ACT.destroy_actor(a) for a in actors('TMP_')]; q = VIEWS.get(n)
    if not q:
        for l in S['lit']: [(a.rect_light_component if isinstance(a, U.RectLight) else lc(a)).set_intensity(l['I'] * 4) for a in actors('L_' + l['id']) if a.get_actor_label() == 'L_' + l['id']]
        for i, s_ in enumerate(S['soft']): [lc(a).set_intensity(4 * s_[4] * FILL3[s_[5]][3]) for a in actors(f'SOFT_{i}') if a.get_actor_label() == f'SOFT_{i}']
        for l in S['lit']: [lc(a).set_intensity(l['I'] * 4) for a in actors('TW_' + l['id'])]
        [a.static_mesh_component.set_material(0, EA.load_asset(UM + 'MI_lens_' + l['type'])) for l in S['lit'] for a in actors('LENS_' + l['id']) if a.get_actor_label() == 'LENS_' + l['id']]; [a.set_is_temporarily_hidden_in_editor(False) for a in ACT.get_all_level_actors()]; state(**STATE); post(auto_exposure_bias=BIAS(1.85)); return
    z = dict(q['state']); nr = z.pop('near', [0] * 12); state(near0=nr[:4], near1=nr[4:8], near2=nr[8:], **z); post(auto_exposure_bias=BIAS(q['exp'])); AIR3.set_fog_density(z['fog'][0] * 12); s2 = AIR3.get_editor_property('second_fog_data'); s2.set_editor_property('fog_density', z['fog'][1] * 12); AIR3.set_editor_property('second_fog_data', s2); shine(q)
    eye = P(*q['eye']); look(n, q['eye'], 0, 0, math.degrees(2 * math.atan(math.tan(math.radians(q['fov']) / 2) * 16 / 9))); cam = [a for a in actors('CAM_' + n) if a.get_actor_label() == 'CAM_' + n][0]; cam.set_actor_rotation(U.MathLibrary.find_look_at_rotation(eye, P(*[a + b for a, b in zip(q['eye'], q['dir'])])), False)
    if z['torch'][3] > .5: a = ACT.spawn_actor_from_class(U.SpotLight, P(*z['torch'][:3]), U.MathLibrary.find_look_at_rotation(U.Vector(0, 0, 0), P(*z['beam'][:3]))); a.set_actor_label('TMP_torch'); k = a.spot_light_component; k.set_mobility(U.ComponentMobility.MOVABLE); k.set_editor_property('intensity_units', U.LightUnits.CANDELAS); k.set_intensity(z['torch'][3] * 4); k.set_inner_cone_angle(50); k.set_outer_cone_angle(52); k.set_attenuation_radius(4600); k.set_source_radius(2.2); k.set_light_color(U.LinearColor(*z['torchC'][:3]), False); k.set_light_function_material(EA.load_asset(DP + '/M_Torch')); k.set_editor_property('volumetric_scattering_intensity', 1.0)
    for key, M in q['movers']:
        mesh = EA.load_asset(f'{DP}/{key}')
        if not isinstance(mesh, U.StaticMesh): continue
        ax = [U.Vector(M[i], M[i + 2], M[i + 1]) for i in (0, 8, 4)]; sc = [max(v.length(), 1e-6) for v in ax]; a = ACT.spawn_actor_from_object(mesh, P(*M[12:15])); a.set_actor_label('TMP_' + key); a.static_mesh_component.set_mobility(U.ComponentMobility.MOVABLE); a.set_actor_rotation(U.MathLibrary.make_rotation_from_axes(*[v / k for v, k in zip(ax, sc)]), False); a.set_actor_scale3d(U.Vector(*sc))
stage(None); cc('r.VolumetricFog.GridPixelSize 6', 'r.VolumetricFog.GridSizeZ 128'); print('CH3', 'bad', bad, 'without', without or 'none', LV.save_current_level(), EA.save_directory('/Game/Under', only_if_is_dirty=True), EA.save_directory('/Game/Street', only_if_is_dirty=True), 'CH3 DONE. Then for a still: stage(NAME); snap(NAME)')
