"""Runs ch3.py, dynmat.py and dyn.py without an engine: a stand-in for the unreal module that remembers what is made, then
 - every shader snippet is compiled as HLSL by glslangValidator, with inputs of the size the graph really gives it
 - every link must go to a pin that exists, every picture, mesh and material asked for must be there, every view must have its camera
It proves the scripts run and the shaders are sound HLSL, not that the engine accepts every setting.
   PACK3=.../pack/ python3 tools/unreal/look/ch3_check.py [folder for scratch files]"""
import sys, os, re, types, json, math, subprocess, tempfile, glob, collections, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(HERE + '/../../..') + '/'; PACK3 = os.environ['PACK3']; TMP = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(); os.makedirs(TMP, exist_ok=True); bad = []
class V:  # a vector, a colour, a rotation
    def __init__(s, *a, **k): s.a = list(a); s.x, s.y, s.z = (list(a) + [0, 0, 0])[:3]
    def length(s): return (s.x ** 2 + s.y ** 2 + s.z ** 2) ** .5
    def __truediv__(s, k): return V(s.x / k, s.y / k, s.z / k)
class Any:
    def __init__(s, *a, **k): s.__dict__['p'] = {}; s.__dict__['tag'] = ''
    def set_editor_property(s, k, v): s.p[k] = v
    def get_editor_property(s, k): return s.p.get(k, [Any()] if k == 'materials' else [] if k in ('tags', 'vector_parameters') else Any() if k in ('settings', 'second_fog_data', 'nanite_settings') else 0)
    def __getattr__(s, k):
        if k.startswith('__'): raise AttributeError(k)
        return s.p[k] if k in s.p else (lambda *a, **q: Any())
    def __setattr__(s, k, v): s.p[k] = v
    def __call__(s, *a, **k): return Any()
class Enum:
    def __init__(s, n): s.n = n
    def __getattr__(s, k):
        if k.startswith('__'): raise AttributeError(k)
        return s.n + '.' + k
class Node(Any): pass
class Mat(Any):
    def __init__(s, n=''): super().__init__(); s.__dict__['name'] = n; s.__dict__['nodes'] = []; s.__dict__['props'] = {}
    def get_name(s): return s.__dict__['name']
class Tex(Any): pass
class Mesh(Any):
    def __init__(s, q): super().__init__(); s.__dict__['q'] = q; s.__dict__['m'] = None
    def get_bounding_box(s): lo, hi = glb(s.q); b = Any(); b.p.update(min=V(lo[0] * 100, lo[2] * 100, lo[1] * 100), max=V(hi[0] * 100, hi[2] * 100, hi[1] * 100)); return b
    def set_material(s, i, m): s.__dict__['m'] = m; m or bad.append('no material on ' + s.q)
    def get_path_name(s): return s.path
def glb(f):
    b = open(f, 'rb').read(400000); n = int.from_bytes(b[12:16], 'little'); a = json.loads(b[20:20 + n])['accessors'][0]; return a['min'], a['max']
KIND = {}; made = lambda n: KIND.setdefault(n, type(n, (Any,), {}))
class Actor(Any):
    def __init__(s, c, at): super().__init__(); s.__dict__.update(cls=c, label='', at=at, comp=Any()); ACTORS.append(s)
    def set_actor_label(s, n): s.__dict__['label'] = n
    def get_actor_label(s): return s.__dict__['label']
    def __getattr__(s, k):
        if k.startswith('__'): raise AttributeError(k)
        if k.endswith('_component') or k == 'component': return s.comp
        return super().__getattr__(k)
ACTORS = []; ASSETS = {}; ENGINE = {'/Engine/EngineResources/WhiteSquareTexture', '/Engine/EngineResources/Black', '/Engine/EngineMaterials/FlatNormal', '/Engine/BasicShapes/Sphere', '/Engine/BasicShapes/Cylinder', '/Game/Street/Tex/city_stone_o'} # the last one chapter 1 has brought in
U = types.ModuleType('unreal'); sys.modules['unreal'] = U
for n in 'Material MaterialInstanceConstant StaticMesh SkeletalMesh DirectionalLight PointLight SpotLight RectLight WorldSettings Brush PostProcessVolume ExponentialHeightFog SkyLight CineCameraActor TextureRenderTarget2D MaterialParameterCollection AssetImportTask CustomInput CustomOutput CollectionVectorParameter StaticMeshEditorSubsystem EditorActorSubsystem'.split(): setattr(U, n, made(n))
U.Material = Mat; U.StaticMesh = Mesh; U.Vector = V; U.LinearColor = V; U.Color = V; U.Rotator = V
def getU(n):
    if n.startswith('__'): raise AttributeError(n)
    if n.startswith('MaterialExpression'): c = type(n, (Node,), {})
    elif n.endswith('Factory') or n.endswith('FactoryNew'): c = made(n)
    elif re.search(r'(Settings|Type|Mode|Model|Property|Compression|Units|Mobility|Enabled|Method|Transform|Space|Address|Format|Source|Quality|Domain)$', n): c = Enum(n)
    else: c = Any()
    setattr(U, n, c); return c
U.__getattr__ = getU
class MEL:
    def create_material_expression(s, m, c, x, y): e = c(); e.__dict__.update(mat=m, ins={}); m.nodes.append(e); return e
    def pins(s, e):
        k = type(e).__name__[18:]
        return [i.p['input_name'] for i in e.p.get('inputs', [])] if k == 'Custom' else dict(Multiply=['A', 'B'], AppendVector=['A', 'B'], ComponentMask=['Input'], OneMinus=['Input'], Transform=['Input'], TextureSampleParameter2D=['UVs'], TextureSample=['UVs'], SingleLayerWaterMaterialOutput=['Scattering Coefficients', 'Absorption Coefficients', 'Phase G', 'Color Scale Behind Water']).get(k, [])
    def get_material_expression_input_names(s, e): return s.pins(e)
    def outs(s, e):
        k = type(e).__name__[18:]
        if k == 'Custom': o = [q.p['output_name'] for q in e.p.get('additional_outputs', [])]; return ['return', *o] if o else ['']
        return dict(TextureSampleParameter2D=['RGB', 'R', 'G', 'B', 'A', 'RGBA'], TextureSample=['RGB', 'R', 'G', 'B', 'A', 'RGBA'], VertexColor=['', 'R', 'G', 'B', 'A'], VectorParameter=['', 'R', 'G', 'B', 'A', 'RGBA'], SceneDepth=['R'], CollectionParameter=['', 'R', 'G', 'B', 'A'], ScreenPosition=['ViewportUV', 'PixelPosition']).get(k, [''])
    def ok(s, e, o): return o == '' or o in s.outs(e)
    def connect_material_expressions(s, a, ao, b, bi):
        P = s.pins(b); bi = bi or (P[0] if P else '')
        if bi not in P or not s.ok(a, ao): return False
        b.ins[bi] = (a, ao); return True
    def connect_material_property(s, e, o, p):
        if not s.ok(e, o): return False
        e.mat.props[p] = (e, o); return True
    def delete_all_material_expressions(s, m): m.nodes.clear(); m.props.clear()
    def set_material_instance_parent(s, i, m): i.p['parent'] = m
    def _set(s, i, n, v): v is None and bad.append(f'nothing given to {n}'); q = i.p.get('parent'); isinstance(q, Mat) and not any(e.p.get('parameter_name') == n for e in q.nodes) and bad.append(f"{i.p['path']}: {q.get_name()} has no {n}")
    set_material_instance_scalar_parameter_value = set_material_instance_vector_parameter_value = set_material_instance_texture_parameter_value = _set
    def __getattr__(s, k): return lambda *a, **q: None
class EAL:
    def load_asset(s, p):
        if p in ENGINE: return Tex()
        if p not in ASSETS: print('  not there:', p); bad.append('asset ' + p); return None
        return ASSETS[p]
    def does_asset_exist(s, p): return p in ASSETS
    def does_directory_exist(s, p): return any(a.startswith(p) for a in ASSETS)
    def list_assets(s, p, r=False): return [a for a in ASSETS if a.startswith(p + '/')]
    def rename_asset(s, a, b): ASSETS[b] = ASSETS.pop(a); ASSETS[b].p['path'] = b; return True
    def delete_asset(s, p): return ASSETS.pop(p, None) is not None
    def __getattr__(s, k): return lambda *a, **q: True
class ATL:
    def create_asset(s, n, d, c, f): a = c(n) if c is Mat else c(); a.p['path'] = f'{d}/{n}'; a.p['get_name'] = lambda n=n: n; ASSETS[f'{d}/{n}'] = a; return a
    def import_asset_tasks(s, ts):
        for t in ts:
            f, d = t.p['filename'], t.p['destination_path']; n = t.p.get('destination_name') or os.path.splitext(os.path.basename(f))[0]
            if not os.path.exists(f): bad.append('file ' + f); print('  no file', f); continue
            a = made('SkeletalMesh')() if n == 'hand' else Mesh(f) if f.endswith('.glb') else Tex(); a.p['path'] = f'{d}/{n}'; a.p['get_name'] = lambda n=n: n; a.p['get_path_name'] = lambda a=a: a.p['path']; ASSETS[f'{d}/{n}'] = a
EA, ME, AT = EAL(), MEL(), ATL()
class Data(Any): pass
class REG:
    def get_assets_by_path(s, p, recursive=True):
        for k, a in list(ASSETS.items()):
            if k.startswith(p + '/'): d = Data(); c = Any(); c.p['asset_name'] = type(a).__name__.replace('Mesh', 'StaticMesh') if type(a) is Mesh else type(a).__name__; d.p.update(asset_name=k.rsplit('/', 1)[1], asset_class_path=c, get_asset=lambda a=a: a); yield d
U.AssetRegistryHelpers.p['get_asset_registry'] = lambda: REG()
class ACTS:
    def spawn_actor_from_class(s, c, at=None, rot=None): return Actor(c, at)
    def spawn_actor_from_object(s, o, at=None, rot=None): a = Actor('mesh', at); a.comp.p['static_mesh'] = o; o is None and bad.append('spawned nothing'); return a
    def get_all_level_actors(s): return list(ACTORS)
    def destroy_actor(s, a): ACTORS.remove(a)
    def __getattr__(s, k): return lambda *a, **q: Any()
class LVS:
    def __getattr__(s, k): return lambda *a, **q: True
ACT, LV = ACTS(), LVS()
# ---- the world the scripts expect: the /work folder of the machine, and what chapter 1 left there
W = TMP + '/work/'; os.makedirs(W + 'pack/dyn/tex', exist_ok=True); os.makedirs(W + 'scan3', exist_ok=True); [open(W + f'pack/dyn/tex/{f}.png', 'wb').write(b'x') for f in ('fx_flame', 'fx_smoke')]
if not os.path.exists(W + 'pack3'): os.symlink(PACK3.rstrip('/'), W + 'pack3')
names = subprocess.run([sys.executable, HERE + '/ch3.py', 'names'], capture_output=True, text=True, check=True).stdout.split(); [open(W + f'scan3/{n}_{k}.jpg', 'wb').write(b'x') for n in names for k in ('diff', 'nor', 'arm')]; json.dump({n: [.2, .2, .2] for n in names}, open(W + 'scan3/means.json', 'w')); os.path.exists(W + 'proj') and subprocess.run(['rm', '-r', W + 'proj'])
os.environ.update(PACK3=W + 'pack3/', SCAN3=W + 'scan3/', REPO=REPO); views = []
def P(x, y, z): return V(x * 100, z * 100, y * 100)
SRC = lambda f: open(HERE + '/' + f).read(); real = open
def opened(f, *a, **k): # the scripts name /work; here it is the scratch folder
    if not isinstance(f, str): return real(f, *a, **k)
    f = f.replace('/work/', W, 1) if f.startswith('/work/') else f; h = real(f, *a, **k)
    if f.startswith(REPO) and f.endswith('.py'): import io; t = h.read(); return io.StringIO(t.replace("'/work/pack/dyn/tex/'", repr(W + 'pack/dyn/tex/')).replace('/work/proj/', W + 'proj/').replace("f'/work/proj/", f"f'{W}proj/"))
    return h
sys.argv = ['ch3.py']; had = {f: os.path.exists(PACK3 + 'dyn/tex/' + f) for f in ('fx_flame.png', 'fx_smoke.png')}
G = dict(__name__='live', U=U, S={'lights': []}, ACT=ACT, LV=LV, EA=EA, ME=ME, AT=AT, P=P, cc=lambda *a: None, os=os, math=math, open=opened, actors=lambda p='': [a for a in ACTORS if a.get_actor_label().startswith(p)], look=lambda n, *a, **k: (views.append((n, a)), ACT.spawn_actor_from_class(U.CineCameraActor, P(0, 0, 0)).set_actor_label('CAM_' + n)), snap=lambda *a: None, W=1920, H=1080, Q=[], st={}, G_=0, UE_=0, h_=0, time=time, io=0, contextlib=0, traceback=0, tick=0); LIVE = dict(G)
import io, contextlib; log = io.StringIO()
class Tee:
    def write(s, t): log.write(t); sys.__stdout__.write(t)
    def flush(s): pass
try:
    with contextlib.redirect_stdout(Tee()): exec(compile(opened(HERE + '/ch3.py').read(), 'ch3.py', 'exec'), G)
    with contextlib.redirect_stdout(Tee()): [G['stage'](n) for n in [*G['VIEWS'], None]] # every still can be set up, and undone
finally: [os.remove(PACK3 + 'dyn/tex/' + f) for f, h in had.items() if not h and os.path.exists(PACK3 + 'dyn/tex/' + f)]
bad += [f'{k} of live.py was written over' for k, v in LIVE.items() if k not in ('__name__', 'S', '__builtins__') and G[k] is not v]
bad += [l for l in log.getvalue().splitlines() if re.search(r'NOPIN|NOPROP|NO RECIPE|NOCONNECT|MISSING|AXES|NOMESH|NORENAME', l)]
# ---- the shaders
size = {'': 3}
def width(e, o):
    k = type(e).__name__[18:]
    if k == 'Custom':
        if o in ('', 'return'): return int(str(e.p['output_type'])[-1])
        return int(str(next(q.p['output_type'] for q in e.p['additional_outputs'] if q.p['output_name'] == o))[-1])
    if o in ('R', 'G', 'B', 'A'): return 1
    if o == 'RGB': return 3
    if o == 'RGBA': return 4
    return dict(ScalarParameter=1, Time=1, PixelDepth=1, TextureCoordinate=2, ScreenPosition=2, VectorParameter=4 if o == '' and False else 3, CollectionParameter=4, WorldPosition=3, VertexNormalWS=3, CameraPositionWS=3, CameraVectorWS=3, VertexColor=3, Constant3Vector=3, Transform=3, LocalPosition=3, ObjectPositionWS=3, PerInstanceCustomData3Vector=3, TwoSidedSign=1, Constant=1, AppendVector=2, Multiply=2).get(k) or sys.exit('size of ' + k)
n = 0; seen = collections.Counter(); PRE = 'struct RV_{float3 ViewRight,ViewUp,ViewForward; float4 ViewSizeAndInvSize; float4x4 ViewToClip;}; static RV_ ResolvedView;\n#define MaterialFloat float\nfloat4 Texture2DSample(Texture2D t,SamplerState s,float2 u){return t.Sample(s,u);}\nfloat4 Texture2DSampleLevel(Texture2D t,SamplerState s,float2 u,float l){return t.SampleLevel(s,u,l);}\nfloat4 Texture2DSampleGrad(Texture2D t,SamplerState s,float2 u,float2 x,float2 y){return t.SampleGrad(s,u,x,y);}\n'
for path, m in sorted(ASSETS.items()):
    if not isinstance(m, Mat): continue
    m.props or bad.append('empty material ' + path)
    for e in m.nodes:
        if type(e).__name__ != 'MaterialExpressionCustom': continue
        ps, args, glob_ = [], [], ''
        for i in ME.pins(e):
            if i not in e.ins: bad.append(f'{path}: input {i} not linked'); continue
            s, o = e.ins[i]
            if type(s).__name__.endswith('TextureObject'): glob_ += f'Texture2D g_{i}; SamplerState g_{i}S;\n'; ps += [f'Texture2D {i}', f'SamplerState {i}Sampler']; args += [f'g_{i}', f'g_{i}S']; s.p.get('texture') or bad.append(f'{path}: {i} has no picture')
            else: w = width(s, o); t = 'float' + (str(w) if w > 1 else ''); ps.append(f'{t} {i}'); args.append(f'({t})uv0.' + 'xyzw'[:w] if w > 1 else 'uv0.x')
        outs = [(q.p['output_name'], int(str(q.p['output_type'])[-1])) for q in e.p.get('additional_outputs', [])]; ty = lambda w: 'float' + (str(w) if w > 1 else ''); r = int(str(e.p['output_type'])[-1]); ps += [f'inout {ty(w)} {k}' for k, w in outs]; args += ['o_' + k for k, _ in outs]
        code = e.p['code']; code = code if 'return' in code else 'return ' + code + ';'; defs = '\n'.join(l for l in code.split('\n') if l.startswith('#')); rest = '\n'.join(l for l in code.split('\n') if not l.startswith('#'))
        src = PRE + glob_ + f'{ty(r)} CustomExpression({", ".join(ps)})\n{{\n{code}\n}}\nfloat4 main(float4 uv0:TEXCOORD0):SV_Target{{ ' + ' '.join(f'{ty(w)} o_{k}=0;' for k, w in outs) + f' {ty(r)} v=CustomExpression({", ".join(args)}); return float4(0,0,0,0)+v{"" if r == 1 else ".xxxx" if r > 1 else ""}' + ''.join(f'+o_{k}{"" if w == 1 else ".xxxx"}' for k, w in outs) + '; }'
        f = f'{TMP}/{m.get_name()}_{n}.frag.hlsl'; real(f, 'w').write(src); q = subprocess.run(['glslangValidator', '-D', '-V', '-S', 'frag', '-e', 'main', '-o', TMP + '/o.spv', f], capture_output=True, text=True); n += 1; seen[m.get_name()] += 1
        if q.returncode: L = [l for l in q.stdout.splitlines() if 'ERROR' in l][:3]; bad.append(f'{os.path.basename(f)}: ' + ' | '.join(l.replace(f, '') for l in L))
print(len(ASSETS), 'assets', len(ACTORS), 'actors', len(seen), 'materials', n, 'snippets', len(views), 'views'); print(*(('FAIL ' + b) for b in bad), sep='\n'); print('CHECK', 'FAILED' if bad else 'PASSED'); sys.exit(bool(bad))
