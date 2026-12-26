# Raven, standing and with its wings open. Built to the pigeon's measure, so that src/level/small.js can move it with the same shader; it is set down 1.9 times larger. Looks to -z.
# run: [LO=1] /opt/bl/v/bin/python tools/blender/raven.py
import os; HERE2 = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE2, 'small.py')).read().split('rat(); stand();')[0]); L = []
B0, B1, B2, HORN = '#17181c', '#1f2229', '#0f1013', '#26262a'
def rhead(K, y, z):  # a flat brow that runs straight on into a beak as long as the head
    K.ball((0, .2545 + y, -.084 + z), (.0175, .0165, .0225), .010); K.put([(0, .2560 + y, -.098 + z), (0, .2555 + y, -.114 + z), (0, .2525 + y, -.128 + z), (0, .2470 + y, -.137 + z)], [(.0082, .0082), (.0066, .0072), (.0044, .0052), (.0016, .0020)], .006)
def reyes(m, y, z):
    for s in (1, -1): m.lathe([(0, -.0028), (.0031, 0), (0, .0028)], 8, 'chrome', '#050505', at=(s * .0152, .2585 + y, -.0935 + z), rot=(0, 0, np.pi / 2)); tube(m, [(s * .003, .2625 + y, -.102 + z), (s * .0045, .2622 + y, -.111 + z), (s * .002, .2600 + y, -.118 + z)], [(.0040, .0022), (.0044, .0022), (.0014, .0012)], 6, 5, lambda p, n: srgb(B2))
def rstand():
    m = Mesh('raven'); L.append(m); space(.0026, (0, -.004, -.16), (.09, .30, .20)); K = Skin(); K.put([(0, .098, .120), (0, .108, .085), (0, .126, .040), (0, .143, -.005), (0, .156, -.040), (0, .166, -.055)], [(.016, .012), (.034, .029), (.048, .046), (.050, .053), (.043, .047), (.034, .036)], .020)
    K.put([(0, .168, -.050), (0, .205, -.065), (0, .236, -.074), (0, .250, -.080)], [(.032, .037), (.026, .032), (.0205, .0235), (.017, .018)], .018); rhead(K, 0, 0); V, F = K.net(1900 if not LO else 340); coat(m, V, F, lambda p: HORN if p[2] < -.106 and p[1] > .235 else B1 if p[1] > .14 else B0)
    for i in range(16):  # the beard at the throat, and a rough neck
        a = (i % 8 - 3.5) * .34; y = .222 - (i // 8) * .022; feather(m, (np.sin(a) * .020, y, -.070 - np.cos(a) * .018), (np.sin(a) * .030, y - .030, -.074 - np.cos(a) * .030), .0052, B0 if i % 2 else B1)
    for s in (1, -1):
        tube(m, [(s * .040, .156, -.046), (s * .050, .148, -.010), (s * .049, .134, .045), (s * .037, .118, .105), (s * .017, .104, .165)], [(.008, .026), (.012, .042), (.012, .042), (.009, .028), (.003, .009)], 10, 14, lambda p, n: srgb(B1 if p[2] < .05 else B0)); [feather(m, (s * .052, .152 - j * .017, -.012 + i * .024 + j * .008), (s * .053, .144 - j * .017, .022 + i * .024 + j * .008), .0105, B1 if (i + j) % 2 else B0) for i in range(4) for j in range(3)]
        for i in range(5): feather(m, (s * (.038 - i * .004), .120 + i * .003, .085), (s * (.012 - i * .002), .096 + i * .003, .185 + i * .006), .0105, B2)
        m.tube([(s * .020, .085, .012), (s * .022, .048, .022), (s * .022, .006, .002)], .0044, 6, 'paint', srgb(HORN)); [m.tube([(s * .022, .006, .002), (s * .022 + dx, .0034, dz)], .0030, 5, 'paint', srgb(HORN)) for dx, dz in ((0, -.032), (.015, -.026), (-.015, -.026), (0, .021))]
    for i in range(7): feather(m, ((i - 3) * .006, .106, .095), ((i - 3) * .0135, .086, .232 - abs(i - 3) * .012), .0115, B2 if i % 2 else B0)
    reyes(m, 0, 0); m.bake(rays=16, dist=.2, ground=None, floor=.45)
def rfly():
    m = Mesh('raven_fly'); L.append(m); space(.0026, (0, -.06, -.21), (.09, .10, .14)); K = Skin(); K.put([(0, 0, .11), (0, .002, .07), (0, 0, .02), (0, -.004, -.03), (0, .002, -.075), (0, .010, -.105)], [(.016, .012), (.032, .027), (.046, .042), (.048, .047), (.037, .037), (.025, .026)], .02); y, z = -.2425, -.0385; rhead(K, y, z)
    V, F = K.net(1200 if not LO else 250); coat(m, V, F, lambda p: HORN if p[2] < -.146 else B1 if p[1] > 0 else B0)
    for i in range(11): a = (i - 5) * .115; feather(m, (np.sin(a) * .012, .003, .085), (np.sin(a) * .150, .001, .085 + np.cos(a) * (.165 - abs(i - 5) * .010)), .013, B2 if i % 2 else B0)  # a wedge
    for s in (1, -1):
        tube(m, [(s * .030, .012, -.040), (s * .10, .020, -.064), (s * .175, .018, -.058), (s * .240, .012, -.032)], [(.026, .009), (.029, .007), (.022, .005), (.006, .002)], 8, 10, lambda p, n: srgb(B1 if n[1] > -.2 else B0))
        for i in range(9): x = .045 + i * .0165; feather(m, (s * x, .015, -.045), (s * (x + .010), .009, .076 - i * .002), .0135, B1 if i % 3 else B0)
        for i in range(9): a = .10 + i * .165; x = .180 + i * .006; k = 1 + .10 * np.sin(i * .5); feather(m, (s * x, .015, -.045 + i * .002), (s * (x + np.sin(a) * .185 * k), .010 + .004 * i * .3, -.045 + np.cos(a) * .150 * k - .010 * i * .3), .0105, B2)  # fingers, with air between them
    reyes(m, y, z); m.bake(rays=16, dist=.2, ground=None, floor=.5)
rstand(); rfly(); write_glb(os.path.join(MODELS, 'raven.glb.bin'), L)
