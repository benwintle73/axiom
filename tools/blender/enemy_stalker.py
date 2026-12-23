"""The Stalker: it changed the lamps in the stations at night, along the ceiling, so quietly that nobody woke. Two spare tubes still lie along its back.
Its face is a hole: a long open hoop with a line of light inside. Drawn standing on the floor on all fours; in the game it hangs, or stands up on two.
python enemy_stalker.py [preview]"""
import sys, math; from enemy_mech import *
J = dict(body=(0, .10, .50), rump=(0, -.24, .50), neck=(0, .37, .515), head=(0, .60, .60), aFR=(.080, .29, .515), bFR=(.400, .52, .885), cFR=(.560, .93, .115), aBR=(.070, -.36, .500), bBR=(.385, -.60, .885), cBR=(.545, -1.02, .115), back=(0, .16, .56), hip=(0, -.40, .55))
for k in list(J):
    if k[-1] == 'R': J[k[:-1] + 'L'] = (-J[k][0], *J[k][1:])
PAR = dict(body=None, rump='body', neck='body', head='neck', aFL='body', bFL='aFL', cFL='bFL', aFR='body', bFR='aFR', cFR='bFR', aBL='rump', bBL='aBL', cBL='bBL', aBR='rump', bBR='aBR', cBR='bBR', back='body', hip='rump')
K = Kit('stalker', {b: (PAR[b], J[b]) for b in PAR}, dict(back=(0, 0, .8), hip=(0, 0, .8))); S, L, C, B, P = K.shell, K.loft, K.cyl, K.box, K.piston; R = dict(mir=True); UP = dict(up=(0, 0, 1))
K.tint['shell'] = ((.70, .69, .65), .27, 0, .8, (.05, .055, .06)); K.tint['dark'] = ((.020, .023, .028), .34, .35, .6, (.24, .25, .26))
# ---------------- trunk: a keel no wider than a hand
L([(0, .40, .515, .022, .024, 2.4), (0, .34, .512, .046, .044, 2.6), (0, .24, .503, .058, .056, 2.6), (0, .10, .498, .048, .050, 2.6), (0, -.02, .500, .028, .030, 2.4)], 'body', 'dark', nu=18, nv=12, **UP)
L([(0, .33, .468, .016, .012, 2.2), (0, .20, .438, .026, .026, 2.2), (0, .04, .452, .018, .016, 2.2)], 'body', 'armour', nu=12, nv=8, **UP)  # breastbone, sharp as a bird's
for i in range(5): y = .30 - i * .055; K.ring((0, y, .500), (0, 1, .04 * i), (.056, .061, .061, .056, .050)[i], .0042, 'body', 'steel', n=22, m=6, small=i % 2 > 0)
for i in range(7): y = -.035 - i * .030; K.lathe([(.018, -.010), (.031, -.006), (.031, .006), (.018, .010)], (0, y, .500), (0, 1, 0), 'body' if i < 3 else 'rump', 'steel' if i % 2 else 'rubber', n=16)  # the waist is only spine
K.tube([(.020, .02, .478), (.030, -.10, .470), (.020, -.24, .478)], .0040, 'body', 'copper', n=6, nv=8, **R)
L([(0, -.22, .500, .026, .028, 2.4), (0, -.30, .500, .046, .046, 2.6), (0, -.40, .500, .044, .042, 2.6), (0, -.50, .505, .022, .022, 2.4), (0, -.60, .520, .008, .008, 2)], 'rump', 'dark', nu=18, nv=11, **UP)
# back plates: two long leaves that nearly meet, then one narrow pair
S([(0, .405, .522, .030, .030, 2.3), (0, .32, .520, .062, .058, 2.3), (0, .20, .512, .076, .072, 2.3), (0, .06, .508, .062, .062, 2.3), (0, -.06, .512, .030, .042, 2.3), (0, -.12, .516, .008, .030, 2.2)], 'back', 'shell', arc=(17, 104), th=.005, nu=14, nv=18, **UP, **R)
S([(0, -.20, .514, .026, .036, 2.3), (0, -.29, .510, .060, .058, 2.3), (0, -.40, .508, .058, .054, 2.3), (0, -.52, .512, .032, .034, 2.3), (0, -.66, .532, .008, .012, 2.2)], 'hip', 'shell', arc=(17, 112), th=.005, nu=12, nv=14, **UP, **R)
# the two spare tubes in their clips
for y0, y1, b, z in ((.33, -.02, 'body', .588), (-.24, -.50, 'rump', .568)):
    z2 = z - (.026 if b == 'body' else .020)
    C((.0085, y0, z), (.0085, y1, z2), .0052, b, 'glow', n=8, **R)
    for t in (0, .5, 1): q = V(0, y0, z).lerp(V(0, y1, z2), t); B(tuple(q - V(0, 0, .006)), (.018, .0065, .010), b, 'steel', bevel=.002)
    B((0, (y0 + y1) / 2, (z + z2) / 2 - .018), (.008, abs(y0 - y1) / 2, .010), b, 'armour', bevel=.003)
# ---------------- neck: long, of many small bones
n0, n1 = V(J['neck']), V(J['head']); pts = cat([tuple(p) for p in (n0, n0 + V(0, .075, .004), n0 + V(0, .150, .040), n1)], 10)
K.tube([tuple(p) for p in pts], .011, 'neck', 'rubber', n=8, nv=14)
for i in range(1, 9): d = V(pts[i + 1]) - V(pts[i - 1]); K.lathe([(.013, -.008), (.0225 - i * .0008, -.004), (.0225 - i * .0008, .004), (.013, .008)], tuple(pts[i]), tuple(d), 'neck', 'dark' if i % 2 else 'steel', n=14)
K.tube([(.017, .40, .528), (.017, .46, .535), (.0136, .53, .570), (.0119, .59, .612)], .0028, 'neck', 'copper', n=5, nv=9, **R)
# ---------------- head: the hoop. Long, pointed below, nothing inside
def hoop(rings, bone, mat, a0=0, a1=360, n=44, h=.150, w=.056, y=.650, s=-.10, **k):  # rings: (outward, forward) section. s: lean of the hoop
    full = a1 - a0 >= 360; A = np.radians(np.linspace(a0, a1, n, endpoint=not full)); m = len(rings); v = []
    for t in A:
        c, q = math.sin(t), math.cos(t); W = w * (1 - .30 * max(0, -q) ** 1.4); H = h * (1.0 if q > 0 else 1.22); N = V(c / W, 0, q / H).normalized(); p = V(c * W, 0, q * H)
        for o, f in rings: e = p + N * o; v.append((e.x, y + f + e.z * s, .635 + e.z))
    w_ = n if full else n - 1; f = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(w_) for j in range(m)]
    if not full: f += [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]
    return K.add(v, f, bone, mat, **k)
hoop([(0, -.018), (.010, -.024), (.019, -.012), (.019, .008), (.010, .020), (0, .012)], 'head', 'dark')
hoop([(.013, -.030), (.0235, -.016), (.0245, .010), (.013, .030), (.009, .026), (.018, .008), (.018, -.012), (.010, -.026)], 'head', 'shell', a0=8, a1=172, n=26, **R)
hoop([(-.0045, -.005), (.001, -.008), (.001, .006), (-.0045, .003)], 'head', 'glow')
C((0, .585, .597), (0, .632, .628), .017, 'head', 'steel', n=12)
L([(.008, .592, .604, .007, .007, 2), (.026, .615, .622, .008, .009, 2), (.050, .642, .640, .010, .012, 2)], 'head', 'armour', nu=8, nv=6, **R)  # the fork that holds it
C((0, .655, .800), (0, .600, .905), .0040, 'head', 'steel', n=6, r2=.0016); C((0, .668, .440), (0, .690, .385), .0055, 'head', 'steel', n=6, r2=.0014)
# ---------------- limbs: too long, too thin, strung with wire
def limb(k, front):
    a, b, c = V(J['a' + k]), V(J['b' + k]), V(J['c' + k]); u, w = (b - a).normalized(), (c - b).normalized(); ax = u.cross(w).normalized(); out = (u - w).normalized(); A, Bn, Cn = 'a' + k, 'b' + k, 'c' + k; T = tuple
    K.joint(T(a), T(ax), .034, .026, A, n=18, **R); K.ball(T(a), .029, A, 'steel', n=12, small=True, **R)
    L([(*a.lerp(b, .02), .017, .022, 2.2), (*a.lerp(b, .22), .0145, .021, 2.2), (*a.lerp(b, .7), .0095, .0125, 2.2), (*a.lerp(b, .98), .012, .014, 2.2)], A, 'dark', nu=12, nv=9, up=T(out), **R)
    S([(*a.lerp(b, .07), .020, .029, 2.3), (*a.lerp(b, .22), .023, .034, 2.3), (*a.lerp(b, .5), .016, .024, 2.3), (*a.lerp(b, .80), .009, .015, 2.3)], A, 'armour', arc=(-105, 105), th=.004, nu=12, nv=10, up=T(out), **R)
    K.tube([T(a.lerp(b, .06) - out * .030), T(a.lerp(b, .5) - out * .027), T(b - out * .022)], .0022, A, 'steel', n=5, nv=5, **R)
    K.joint(T(b), T(ax), .0235, .020, Bn, n=16, **R)
    L([(*b.lerp(c, .01), .012, .014, 2.2), (*b.lerp(c, .16), .010, .015, 2.2), (*b.lerp(c, .6), .0072, .0095, 2.2), (*b.lerp(c, .97), .0085, .0085, 2.2)], Bn, 'dark', nu=12, nv=9, up=T(out), **R)
    # the pale blade of the forearm, with a spur that runs on past the elbow
    S([(*(b - w * (.150 if front else .085) + out * .012), .0025, .005, 2.0), (*(b - w * .04 + out * .012), .010, .017, 2.1), (*b.lerp(c, .12), .0155, .030, 2.1), (*b.lerp(c, .36), .0135, .025, 2.1), (*b.lerp(c, .68), .009, .016, 2.1), (*b.lerp(c, .90), .004, .008, 2.0)], Bn, 'shell', arc=(-118, 118), th=.0038, nu=14, nv=18, up=T(out), **R)
    K.tube([T(b - out * .021), T(b.lerp(c, .45) - out * .017), T(b.lerp(c, .95) - out * .010)], .0020, Bn, 'steel', n=5, nv=5, **R)
    K.ring(T(b.lerp(c, .80)), T(w), .0125, .0032, Bn, 'copper', n=14, m=6, small=True, **R)
    # the hand: four long felt-tipped fingers that open flat against the ceiling
    K.ball(T(c), .0150, Cn, 'steel', n=12, **R); C(T(c), (c.x, c.y, c.z - .030), .0125, Cn, 'dark', n=10, **R); g = V(c.x, c.y, c.z - .026); base = math.atan2(c.y - a.y, c.x - a.x)
    for da, ln in ((0, .150), (74, .112), (-74, .112), (180, .078)):
        t = base + math.radians(da); d = V(math.cos(t), math.sin(t), 0); z = lambda r, h: (g.x + d.x * r, g.y + d.y * r, h)
        L([(*z(.006, g.z), .0068, .0068, 2.2), (*z(ln * .36, .108), .0056, .0066, 2.2), (*z(ln * .70, .070), .0046, .0054, 2.2), (*z(ln, .008), .0028, .0032, 2)], Cn, 'dark', nu=8, nv=9, up=T(d), **R)
        K.ball(z(ln * .37, .108), .0082, Cn, 'steel', n=8, small=True, **R); K.ball(z(ln * .985, .010), .0088, Cn, 'rubber', n=8, sq=(1, 1, .9), **R)
limb('FR', True); limb('BR', False)
K.decal(text([('NIGHT CREW 3', 74, 20, 10), ('QUIET PLEASE', 44, 24, 120)], 700, 190), (.088, .17, 1.312), .16, .043, 'x', (.05, .12, .10)); K.groove((0, .30, 1.35), (0, 1, .2), (0, .3, 1.35), .16); K.groove((0, .05, 1.35), (0, 1, -.2), (0, .05, 1.35), .16); K.groove((0, -.36, 1.33), (0, 1, .1), (0, -.36, 1.33), .14)
if __name__ == '__main__':
    if 'preview' in sys.argv:
        preview(K, 'stalker_clay', (0, 40, 90, 200), c=(0, 0, .5), ortho=2.3, res=(620, 460))
        if 'close' in sys.argv: preview(K, 'stalker_close', (25, 90), c=(0, .35, .55), ortho=.8, res=(900, 640))
        sys.exit()
    build(K, 2048, 11500, 3000, dust=.06)
