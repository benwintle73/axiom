"""The living street without an engine: dynmat.py, dyn.py and the material half of whole.py against the stand-in of ch2_check.py, every shader snippet through glslang.
   PACK1=.../pack/ python3 tools/unreal/look/ch1_check.py [folder for scratch files]"""
import os, sys
os.environ['PACK2'] = PACK1 = os.environ['PACK1'].rstrip('/') + '/'; src = open(os.path.dirname(os.path.abspath(__file__)) + '/ch2_check.py').read(); exec(src.split('# ---- the world the scripts expect')[0])
import io; W = TMP + '/work/'; subprocess.run(['rm', '-rf', W]); os.makedirs(W); os.symlink(PACK1.rstrip('/'), W + 'pack'); views = []; real = open
for f in ('small.json', 'room.hlsl'): real(W + f, 'w').write(real(HERE + '/' + f).read())
SCENE = json.load(real(PACK1 + 'scene.json')); [ENGINE.add('/Game/Street/Tex/' + n) for n in [*SCENE['tex'], 'x_noise', 'x_ground', 'x_rooms', 'x_roomsz', 'x_shatter', *(f'd_{d}_{k}' for d in ('concrete_wall_008', 'asphalt_02') for k in 'ano')]]
opened = lambda f, *a, **k: real(f.replace('/work/', W, 1) if isinstance(f, str) and f.startswith('/work/') else f, *a, **k)
G = dict(__name__='live', U=U, S=SCENE, ACT=ACT, LV=LV, EA=EA, ME=ME, AT=AT, os=os, open=opened, actors=lambda p='': []); log = io.StringIO(); import contextlib
def run(name, text):
    with contextlib.redirect_stdout(log): exec(compile(text.replace('/work/pack/', W + 'pack/').replace('/work/proj/', W + 'proj/'), name, 'exec'), G)
T = lambda f: real(HERE + '/' + f).read(); run('kit.py', T('kit.py')); w = T('whole.py').replace("os.path.exists('/work/room.hlsl')", 'True'); run('whole.py', w[w.index("SHADE = '''"):w.index('HIDE = (')]); run('dynmat.py', T('dynmat.py')); run('dyn.py', T('dyn.py'))
bad += [l for l in log.getvalue().splitlines() if re.search(r'NOPIN|NOCONNECT|MISSING|AXES|NOMESH|NORENAME', l)]
wears = {k.rsplit('/', 1)[1]: a.__dict__['m'].p['parent'].get_name() for k, a in ASSETS.items() if isinstance(a, Mesh) and a.__dict__['m'] is not None}
by = collections.defaultdict(list); [by[v].append(k) for k, v in wears.items()]
if __name__ == '__main__' and '-v' in sys.argv: [print(k, len(v), ' '.join(v[:14])) for k, v in sorted(by.items())]
exec('# ' + src.split('# ---- the shaders')[1])
