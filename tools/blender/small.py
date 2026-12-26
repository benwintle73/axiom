# Street rat and street pigeon (standing, and with its wings open), looking to -z. Rigid: src/level/small.js runs their legs, tail and wings in the vertex shader, by where a vertex lies.
# run: [LO=1] /opt/bl/v/bin/python tools/blender/small.py
import os; HERE_ = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE_, 'co_deer.py')).read().split('fur = lambda')[0])  # its Skin and tube, not its elk
L = []
def space(h, lo, hi):
    global H, GX; H = h if not LO else h * 1.6; GX = [np.arange(lo[i] - (3 * H if i == 0 else 0), hi[i], H) for i in range(3)]
def coat(m, V, F, col):  # one skin, coloured by place
    C = [col(V[f].mean(0)) for f in F]; by = {}
    for f, c in zip(F, C): by.setdefault(c, []).append(f)
    for c, fs in by.items(): m.add(V, fs, 'paint', srgb(c), ang=180)
def rat():
    m = Mesh('rat'); L.append(m); space(.0017, (0, -.004, -.135), (.05, .095, .10)); K = Skin()
    K.put([(0, .030, .082), (0, .036, .070), (0, .043, .040), (0, .044, .005), (0, .040, -.030), (0, .038, -.052)], [(.012, .014), (.022, .026), (.029, .035), (.028, .033), (.022, .026), (.018, .021)], .012)   # rump, back, shoulders
    K.put([(0, .037, -.045), (0, .040, -.066), (0, .037, -.086), (0, .031, -.104), (0, .027, -.116)], [(.017, .019), (.0165, .0170), (.0125, .0125), (.0075, .0078), (.0035, .0035)], .010)   # head, long nose
    K.ball((.011, .034, -.072), (.009, .010, .013), .008); K.ball((.021, .032, .045), (.012, .021, .022), .012); K.ball((.016, .030, -.030), (.008, .014, .013), .010)   # cheek, haunch, shoulder
    K.put([(.023, .026, .050), (.026, .014, .060), (.025, .0065, .054), (.024, .0035, .036), (.024, .0030, .026)], [(.007, .009), (.0045, .0055), (.0036, .0036), (.0040, .0030), (.0030, .0022)], .006)   # long hind foot
    K.put([(.017, .024, -.032), (.0195, .013, -.036), (.0195, .0055, -.042), (.0195, .0028, -.050)], [(.0052, .0062), (.0034, .0038), (.0028, .0028), (.0032, .0022)], .006)
    V, F = K.net(2600 if not LO else 420); coat(m, V, F, lambda p: '#b08a80' if p[1] < .008 or p[2] < -.1135 else '#8d8478' if p[1] < .024 else '#5b5148' if p[1] < .052 else '#463e37')
    tube(m, [(0, .031, .078), (0, .024, .100), (.004, .014, .135), (-.004, .008, .180), (.003, .006, .225), (0, .006, .262)], [(.0062, .0062), (.0050, .0050), (.0040, .0040), (.0032, .0032), (.0025, .0025), (.0012, .0012)], 7, 16, lambda p, n: srgb('#8a6a62'))
    for s in (1, -1):
        tube(m, [(s * .009, .050, -.064), (s * .0135, .058, -.061), (s * .0175, .064, -.059), (s * .019, .067, -.058)], [(.004, .003), (.0092, .003), (.0080, .003), (.003, .003)], 8, 5, lambda p, n: srgb('#a57c74') if n[2] < 0 else srgb('#5b4a44')); m.lathe([(0, -.0032), (.0032, 0), (0, .0032)], 8, 'chrome', '#050404', at=(s * .0125, .0425, -.0835), rot=(0, 0, np.pi / 2))
    m.bake(rays=16, dist=.08, ground=None, floor=.4)
GREY, DARK_, NECK, PALE_ = '#7d848c', '#4a5058', '#3d5a50', '#a8adb2'
def head(K, z=0., y=0.):
    K.put([(0, .165 + y, -.050 + z), (0, .205 + y, -.066 + z), (0, .236 + y, -.074 + z), (0, .252 + y, -.080 + z)], [(.030, .034), (.021, .024), (.0165, .0185), (.014, .016)], .018); K.ball((0, .256 + y, -.086 + z), (.0158, .0165, .0195), .010); K.put([(0, .254 + y, -.100 + z), (0, .251 + y, -.112 + z), (0, .247 + y, -.121 + z)], [(.0050, .0050), (.0034, .0034), (.0016, .0018)], .004)
def pcol(y0=0., z0=0.):
    def c(p):
        if p[2] < -.103 + z0 and p[1] > .235 + y0: return '#3a3434'
        if p[1] > .222 + y0: return '#5d656e'
        if p[1] > .165 + y0 and p[2] < -.02 + z0: return NECK if p[1] < .20 + y0 else '#54506a'
        return PALE_ if p[1] < .10 + y0 * .5 and p[2] > .02 else GREY
    return c
def feather(m, a, b, w, col, y=.0016):  # a flat quill with a rounded end, a to b
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.linalg.norm(d); d /= n; s = np.cross((0, 1, 0), d); s /= np.linalg.norm(s); u = np.cross(d, s); P = [(0, .55), (.3, 1), (.8, 1), (.95, .62), (1, .1)]
    V = [a + d * n * t + s * w * k * e + u * (y * (1 - abs(e))) for t, k in P for e in (-1, 0, 1)]; F = [[i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3] for i in range(4) for j in range(2)]; m.add(V, F, 'paint', srgb(col), ang=80); m.add(V, [f[::-1] for f in F], 'paint', srgb(col) * .8, ang=80)
def eyes(m, y=0., z=0.):
    for s in (1, -1): m.lathe([(0, -.0030), (.0034, 0), (0, .0030)], 8, 'chrome', '#3a1206', at=(s * .0145, .2585 + y, -.092 + z), rot=(0, 0, np.pi / 2)); tube(m, [(s * .002, .2560 + y, -.101 + z), (s * .0035, .2585 + y, -.1035 + z), (s * .002, .2560 + y, -.107 + z)], [(.0030, .0026), (.0036, .0030), (.0016, .0016)], 6, 4, lambda p, n: srgb('#cfc8c0'))
def stand():
    m = Mesh('pigeon'); L.append(m); space(.0026, (0, -.004, -.14), (.09, .29, .19)); K = Skin(); K.put([(0, .098, .115), (0, .107, .085), (0, .124, .040), (0, .140, -.005), (0, .152, -.040), (0, .160, -.055)], [(.016, .012), (.036, .030), (.052, .050), (.055, .058), (.046, .050), (.034, .036)], .020); head(K)
    V, F = K.net(1700 if not LO else 320); coat(m, V, F, pcol())
    for s in (1, -1):   # folded wing: a shield of coverts, two dark bars, the long quills crossed over the rump
        tube(m, [(s * .044, .152, -.048), (s * .054, .144, -.010), (s * .053, .131, .045), (s * .040, .116, .100), (s * .020, .106, .150)], [(.008, .024), (.012, .042), (.012, .042), (.009, .026), (.003, .008)], 10, 14, lambda p, n: srgb(DARK_ if .045 < p[2] < .058 or .078 < p[2] < .092 else '#8f969d' if p[2] < .10 else '#33373d'))
        for i in range(4): feather(m, (s * (.040 - i * .004), .118 + i * .003, .085), (s * (.012 - i * .002), .100 + i * .003, .165 + i * .004), .010, '#2e3238')
        m.tube([(s * .020, .085, .012), (s * .022, .048, .020), (s * .022, .006, .002)], .0036, 6, 'paint', srgb('#a8453c')); [m.tube([(s * .022, .006, .002), (s * .022 + dx, .0028, dz)], .0024, 5, 'paint', srgb('#a8453c')) for dx, dz in ((0, -.028), (.014, -.022), (-.014, -.022), (0, .017))]
    for i in range(5): feather(m, ((i - 2) * .006, .106, .095), ((i - 2) * .012, .092, .178), .0115, '#6b727a' if i % 2 else '#5b626a')
    eyes(m); m.bake(rays=16, dist=.2, ground=None, floor=.45)
def fly():
    m = Mesh('pigeon_fly'); L.append(m); space(.0026, (0, -.06, -.20), (.09, .10, .13)); K = Skin(); K.put([(0, 0, .11), (0, .002, .07), (0, 0, .02), (0, -.004, -.03), (0, .002, -.075), (0, .010, -.105)], [(.016, .012), (.034, .028), (.050, .044), (.052, .050), (.036, .036), (.021, .022)], .02); K.ball((0, .016, -.128), (.0158, .0165, .021), .012); K.put([(0, .014, -.144), (0, .010, -.158), (0, .006, -.166)], [(.005, .005), (.0034, .0034), (.0016, .0018)], .004)
    V, F = K.net(1100 if not LO else 240); coat(m, V, F, lambda p: '#3a3434' if p[2] < -.145 else '#5d656e' if p[2] < -.112 else NECK if p[2] < -.075 else PALE_ if p[1] < -.01 else GREY)
    for i in range(9): a = (i - 4) * .15; feather(m, (np.sin(a) * .012, .003, .085), (np.sin(a) * .115, .001, .085 + np.cos(a) * .115), .013, '#6b727a')
    for s in (1, -1):
        tube(m, [(s * .030, .012, -.040), (s * .10, .020, -.060), (s * .175, .018, -.055), (s * .235, .012, -.030)], [(.024, .009), (.026, .007), (.020, .005), (.006, .002)], 8, 10, lambda p, n: srgb('#9aa1a8' if n[1] > -.2 else '#c9cdd0'))
        for i in range(9): x = .045 + i * .0165; feather(m, (s * x, .015, -.045), (s * (x + .010), .009, .062 - i * .002), .0125, '#8f969d' if i % 3 else '#7d848c')      # arm
        for i in range(10): a = .12 + i * .145; x = .185 + i * .005; feather(m, (s * x, .015, -.045 + i * .002), (s * (x + np.sin(a) * .150), .010, -.045 + np.cos(a) * .125 - .012 * i * .3), .0115, '#3a3e45' if i > 1 else '#565c64')  # hand
    eyes(m, -.2425, -.0385); m.bake(rays=16, dist=.2, ground=None, floor=.5)
rat(); stand(); fly(); write_glb(os.path.join(MODELS, 'small.glb.bin' if not LO else 'small.glb.bin'), L)
