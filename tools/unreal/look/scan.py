# Scanned surfaces laid on the world (tools/unreal/scans.py brings them): slabs on the pavement, board marks in the concrete, a stone skin on the facades, worn floors, rust through the paint.
# The relief is added in world space, so light from any side falls on it the right way; water stands in what lies low. After whole.py and white.py
import re
D3 = '/work/scan/'; MN = json.load(open(D3 + 'means.json')); CS = U.TextureCompressionSettings
def pic(n, k):
    f = next(f for f in (f'{D3}{n}_{k}.jpg', f'{D3}{n}_{k}.png') if os.path.exists(f)); t = U.AssetImportTask(); t.filename = f; t.destination_path = '/Game/Street/Scan'; t.destination_name = f's_{n}_{k}'; t.automated = True; t.save = True; t.replace_existing = True; bring(t); a = EA.load_asset(f'/Game/Street/Scan/s_{n}_{k}')
    want = dict(diff=(True, CS.TC_DEFAULT), nor=(False, CS.TC_NORMALMAP), arm=(False, CS.TC_MASKS), disp=(False, CS.TC_MASKS))[k]
    if a.get_editor_property('srgb') != want[0] or a.get_editor_property('compression_settings') != want[1]: a.set_editor_property('srgb', want[0]); a.set_editor_property('compression_settings', want[1]); EA.save_loaded_asset(a)
    return a
NAMES = ('large_grey_tiles', 'rock_surface', 'concrete_layers_02', 'concrete_floor_worn_001', 'green_metal_rust', 'asphalt_02'); SC = {(n, k): pic(n, k) for n in NAMES for k in ('diff', 'nor', 'arm', 'disp')}; RUST = pic('rusty_metal_04', 'diff'); STAIN = pic('concrete_wall_003', 'diff')
SHADE = re.search(r"SHADE = '''(.*?)'''", open('/work/repo/tools/unreal/look/whole.py').read(), re.S).group(1); a = 'big+(Orm.g-.5)*.10*HasOrm'; assert a in SHADE; SHADE = SHADE.replace(a, 'big+(Orm.g-.5)*.10*HasOrm+(.5-Hg)*WetH')
SCAN = '''
float3 an=abs(N); float2 u; float3 U3, V3; if(an.z>.6){ u=P.xy; U3=float3(1,0,0); V3=float3(0,-1,0); } else if(an.x>an.y){ u=float2(P.y,-P.z); U3=float3(0,1,0); V3=float3(0,0,1); } else { u=float2(P.x,-P.z); U3=float3(1,0,0); V3=float3(0,0,1); }
u*=.01; float2 q=u/DSize; float3 a=Texture2DSample(SA,SASampler,q).rgb, o=Texture2DSample(SR,SRSampler,q).rgb; float2 dn=Texture2DSample(SN,SNSampler,q).xy*2-1; Hg=Texture2DSample(SH,SHSampler,q).r;
float l=dot(a,.333)/max(SMean,.001), l2=dot(Texture2DSample(SA,SASampler,float2(q.y,-q.x)*.41+.37).rgb,.333)/max(SMean,.001); l=lerp(l,l2,.35);
float w=1-smoothstep(.35,.75,an.z); float st=dot(Texture2DSample(TT,TTSampler,u/7.3+.21).rgb,.333)/.495; float ss=lerp(1,clamp(st,.3,1.2),StainK*w);
float3 c=lerp(Base*lerp(1,clamp(l,.4,1.9),DetailOn),a*Gain*lerp(1,o.r,.8),Full)*ss;
float zz=P.y*.01, dry=saturate(step(28,zz)+step(zz,-51)*step(-98,zz)+step(zz,-151)); // under a roof rust starts at the floor and stays small
float3 ru=Texture2DSample(RT,RTSampler,u/1.7).rgb; float red=saturate((ru.r-ru.b)/(ru.r+.02)*1.7-.4), nm=Texture2DSampleLevel(Noi,NoiSampler,u*.19+.3,0).r*.6+Texture2DSampleLevel(Noi,NoiSampler,u*.83,0).g*.4; Rs=red*smoothstep(.53,.64,nm+smoothstep(180,0,P.z)*w*.08-dry*.17)*RustK*lerp(1,.8,dry);
Dn=(U3*dn.x+V3*dn.y)*lerp(DetailOn,1,Full); Dr=lerp(lerp(1,o.g*1.3,DetailOn),o.g,Full)*lerp(1,1.12,saturate(1-ss)); return lerp(c,ru*1.1,Rs);
'''
# rings in the standing water, only where rain can reach (look/rain.py brings the map of roofs)
ROOFS = EA.load_asset('/Game/Street/Rain/T_roofs')
RIPPLE = '''float3 n=lerp(normalize(W)+Dn*DK,V,Pu*.96); float d0=distance(P,C); if(Pu>.05&&V.z>.7&&d0<1600&&((P.y>-15050&&P.y<-9830)||(P.y>-4580&&P.y<2790))){ float hr=dot(Texture2DSampleLevel(Rf,RfSampler,float2((P.x*.01+24)/48,(P.y*.01+154)/200),0).rg,float2(65280,255))/65535*2400-100;
if(P.z>hr-25){ float2 g=0; for(int k=0;k<2;k++){ float2 c=P.xy/(k?37:23)+k*7.7, i=floor(c), f=frac(c)-.5; float2 h=frac(sin(float2(dot(i,float2(127.1,311.7)),dot(i,float2(269.5,183.3))))*43758.5453); float t=T*(1.0+.6*h.x)+h.y*9, id=floor(t), q=frac(t); float2 o=(frac(sin(float2(dot(i+id*3.1,float2(127.1,311.7)),dot(i+id*3.1,float2(269.5,183.3))))*43758.5453)-.5)*.4; float2 e=f-o; float l=length(e)+1e-4, R=q*.30; g+=e/l*sin((l-R)*95)*smoothstep(.075,0,abs(l-R))*(1-q)*(1-q); } n+=float3(g,0)*.42*Pu*smoothstep(1600,700,d0); } } return normalize(n);'''
def tpar(m, n, t, st, y): return node(m, U.MaterialExpressionTextureObjectParameter, -2300, y, parameter_name=n, texture=t, sampler_type=st)
def master3():
    m = fresh('M3_scan'); m.set_editor_property('tangent_space_normal', False); base = par(m, 'Base', BASE_W, ST.SAMPLERTYPE_COLOR, -600); vc = node(m, U.MaterialExpressionVertexColor, -1400, -100); tint = vec(m, 'Tint', (1, 1, 1, 1), -300); wp = node(m, U.MaterialExpressionWorldPosition, -1400, 300); vn = node(m, U.MaterialExpressionVertexNormalWS, -1400, 400)
    orm = par(m, 'Orm', '/Game/Street/Tex/city_stone_o', ST.SAMPLERTYPE_MASKS, 100); nrm = par(m, 'Normal', '/Engine/EngineMaterials/FlatNormal', ST.SAMPLERTYPE_NORMAL, 600); k = SC['rock_surface', 'diff']; sc = lambda n, v, y: (scalar(m, n, v, y), '')
    T = dict(SA=(tpar(m, 'ScanA', k, ST.SAMPLERTYPE_COLOR, 3000), ''), SN=(tpar(m, 'ScanN', SC['rock_surface', 'nor'], ST.SAMPLERTYPE_NORMAL, 3100), ''), SR=(tpar(m, 'ScanR', SC['rock_surface', 'arm'], ST.SAMPLERTYPE_MASKS, 3200), ''), SH=(tpar(m, 'ScanH', SC['rock_surface', 'disp'], ST.SAMPLERTYPE_MASKS, 3300), ''), RT=(tpar(m, 'RustT', RUST, ST.SAMPLERTYPE_COLOR, 3400), ''), TT=(tpar(m, 'StainT', STAIN, ST.SAMPLERTYPE_COLOR, 3500), ''))
    d = custom(m, SCAN, dict(Base=(base, 'RGB'), P=(wp, ''), N=(vn, ''), Noi=(tobj(m, 'x_noise'), ''), DSize=sc('DSize', 2.4, 3600), DetailOn=sc('DetailOn', 0, 3650), SMean=sc('SMean', .2, 3700), Gain=sc('Gain', 1, 3750), Full=sc('Full', 0, 3800), StainK=sc('StainK', 0, 3850), RustK=sc('RustK', 0, 3900), **T), more=(('Dn', F3), ('Dr', F1), ('Hg', F1), ('Rs', F1)), x=-1100, y=3000)
    ps = {n: (scalar(m, n, v, 1400 + 70 * i), '') for i, (n, v) in enumerate(dict(Rough=1, Metal=0, HasOrm=0, MetalTex=0, Wet=0, PudA=.5, Street=0, Worn=0, MeanB=.1, Lane=.1, Paint=0, WetH=0).items())}
    s = custom(m, SHADE, dict(Base=(d, 'return'), Hg=(d, 'Hg'), Tint=(tint, ''), VC=(vc, ''), A=(vc, 'A'), Orm=(orm, 'RGB'), P=(wp, ''), N=(vn, ''), Noi=(tobj(m, 'x_noise'), ''), Gnd=(tobj(m, 'x_ground'), ''), **ps), more=(('Ro', F1), ('Me', F1), ('Pu', F1)))
    rf = custom(m, 'return lerp(saturate(R*lerp(D,1,Pu)),.9,Rs*(1-Pu));', dict(R=(s, 'Ro'), D=(d, 'Dr'), Pu=(s, 'Pu'), Rs=(d, 'Rs')), F1, x=100, y=100); me = custom(m, 'return M*(1-Rs);', dict(M=(s, 'Me'), Rs=(d, 'Rs')), F1, x=100, y=200)
    tn = custom(m, 'return float3(N.xy*K*(1-Full),N.z);', dict(N=(nrm, 'RGB'), K=(scalar(m, 'NormalK', 1, 2300), ''), Full=(scalar(m, 'Full', 0, 2360), '')), x=-700, y=650); tw = node(m, U.MaterialExpressionTransform, -400, 650, transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT, transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD); link(tn, '', tw, '')
    nn = custom(m, RIPPLE, dict(P=(wp, ''), C=(node(m, U.MaterialExpressionCameraPositionWS, -200, 900), ''), T=(node(m, U.MaterialExpressionTime, -200, 960), ''), Rf=(node(m, U.MaterialExpressionTextureObject, -200, 1020, texture=ROOFS, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR), ''), W=(tw, ''), Dn=(d, 'Dn'), DK=(scalar(m, 'DetailK', 1, 2350), ''), V=(vn, ''), Pu=(s, 'Pu')), x=100, y=600)
    ok = [ME.connect_material_property(*q) for q in ((s, 'return', MP.MP_BASE_COLOR), (rf, '', MP.MP_ROUGHNESS), (me, '', MP.MP_METALLIC), (nn, '', MP.MP_NORMAL))]; m.set_editor_property('used_with_nanite', True); ME.recompile_material(m); EA.save_loaded_asset(m); print('M3', ok); return m
M3 = master3(); lum = lambda n: sum(MN[n]) / 3; done = []
WEAR = {  # name starts with: scan, metres across, then the numbers
    'city_pave': ('large_grey_tiles', 3.0, dict(Full=1, Gain=.118 / lum('large_grey_tiles'), DetailK=1.3, WetH=.22, HasOrm=0, Rough=1)),
    'city_road': ('asphalt_02', 2.6, dict(DetailOn=.9, DetailK=1.1, WetH=.10)),
    'city_stone': ('rock_surface', 2.2, dict(DetailOn=.7, DetailK=.7, StainK=.6)),
    'city_concrete': ('concrete_layers_02', 2.6, dict(DetailOn=1, DetailK=1, StainK=.7)),
    'in_floor': ('concrete_floor_worn_001', 2.2, dict(DetailOn=.9, DetailK=.9, WetH=.10)),
    'city_paint': ('green_metal_rust', 1.6, dict(DetailOn=.8, DetailK=.8, RustK=.95)),
    'city_metal': ('green_metal_rust', 1.6, dict(DetailOn=.6, DetailK=.6, RustK=.75)),
}
for q in S['mats']:
    for pre, (n, size, kv) in WEAR.items():
        if not q['name'].startswith(pre): continue
        i = EA.load_asset('/Game/Street/Mat/MI_' + q['name']); ME.set_material_instance_parent(i, M3); V = lambda p, v: ME.set_material_instance_scalar_parameter_value(i, p, float(v)); X = lambda p, k: ME.set_material_instance_texture_parameter_value(i, p, SC[n, k])
        X('ScanA', 'diff'); X('ScanN', 'nor'); X('ScanR', 'arm'); X('ScanH', 'disp'); V('DSize', size); V('SMean', lum(n)); [V(a, b) for a, b in {**dict(Full=0, StainK=0, RustK=0, WetH=0), **kv}.items()]; ME.update_material_instance(i); EA.save_loaded_asset(i); done.append(q['name'])
print('SCAN', done, LV.save_current_level(), EA.save_directory('/Game/Street', only_if_is_dirty=True), 'SCAN DONE')
