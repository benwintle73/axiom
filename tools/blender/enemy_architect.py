"""The Architect: a mason on four legs. Broad feet, a drum of paste slung on its back, and one long arm that prints walls. It has a face only to read the ground with.
python enemy_architect.py [preview]"""
import sys, math; from enemy_mech import *
J = dict(body=(0, .16, .66), rump=(0, -.16, .65), head=(0, .44, .70), tail=(0, -.40, .70), aFR=(.135, .27, .64), bFR=(.185, .13, .405), cFR=(.170, .275, .150), aBR=(.125, -.33, .62), bBR=(.180, -.175, .395), cBR=(.170, -.44, .205), scapR=(.115, .22, .74), back=(0, -.10, .76), boom=(0, -.16, .86), stick=(0, -.72, 1.59), nozzle=(0, .16, 1.84))
for k in list(J):
    if k[-1] == 'R' and k != 'R': J[k[:-1] + 'L'] = (-J[k][0], *J[k][1:])
PAR = dict(body=None, rump='body', head='body', tail='rump', aFL='body', bFL='aFL', cFL='bFL', aFR='body', bFR='aFR', cFR='bFR', aBL='rump', bBL='aBL', cBL='bBL', aBR='rump', bBR='aBR', cBR='bBR', scapL='body', scapR='body', back='rump', boom='rump', stick='boom', nozzle='stick')
K = Kit('architect', {b: (PAR[b], J[b]) for b in PAR}, dict(scapR=(.8, 0, .3), scapL=(-.8, 0, .3), back=(0, -1.0, .5), boom=(1.7, 0, 0), stick=(1.7, 0, 0), nozzle=(1.7, 0, 0))); S, L, C, B, P = K.shell, K.loft, K.cyl, K.box, K.piston; R = dict(mir=True)
K.tint['shell'] = ((.80, .795, .77), .24, 0, .7, (.10, .10, .10)); K.tint['dark'] = ((.018, .019, .021), .30, .1, .5, (.10, .10, .11)); K.tint['accent'] = ((.72, .20, .035), .32, 0, .9, (.10, .08, .06)); K.clean = .45
UP = dict(up=(0, 0, 1))
# ---------------- a square chest, a deep belly for the pumps, a waist that flexes
L([(0, .44, .665, .070, .060, 4), (0, .38, .66, .110, .092, 4), (0, .24, .655, .128, .118, 4), (0, .10, .66, .108, .098, 4), (0, .03, .672, .060, .064, 3)], 'body', 'dark', nu=24, nv=10, **UP)
for i in range(4): K.lathe([(.040, -.016), (.060, -.010), (.060, .010), (.040, .016)], (0, .010 - i * .038, .672), (0, 1, 0), 'body' if i < 2 else 'rump', 'rubber', n=18)
L([(0, -.13, .668, .062, .062, 3), (0, -.20, .655, .108, .088, 4), (0, -.34, .650, .112, .090, 4), (0, -.43, .668, .066, .056, 4)], 'rump', 'dark', nu=22, nv=8, **UP)
for y in (.32, .20): K.cyl((-.075, y, .535), (.075, y, .535), .036, 'body', 'steel', n=18); K.ring((0, y, .535), (1, 0, 0), .037, .006, 'body', 'accent', n=20, m=6)
[K.tube([(x, .10, .57), (x * 1.3, -.04, .56), (x, -.20, .575)], .011, 'body', 'rubber', n=8, nv=10) for x in (-.045, 0, .045)]; P((.062, .07, .64), (.068, -.15, .635), .013, 'body', **R)
B((0, .452, .640), (.052, .010, .022), 'body', 'accent', bevel=.004); [B((x, .463, .640), (.007, .003, .012), 'body', 'glow', bevel=.001) for x in (-.03, -.01, .01, .03)]
# shoulder plates, square, screwed on
S([(.120, .365, .690, .040, .072, 4), (.134, .28, .720, .042, .105, 4), (.134, .16, .735, .042, .105, 4), (.116, .06, .735, .034, .075, 4)], 'scapR', 'shell', arc=(-24, 160), th=.010, nu=20, nv=14, **UP, **R)
for y, z in ((.32, .752), (.12, .782)): K.cyl((.176, y, z - .06), (.186, y, z - .06), .010, 'scapR', 'steel', n=8, small=True, **R)
B((.1815, .22, .700), (.003, .055, .012), 'scapR', 'accent', bevel=.001, **R)
# ---------------- the drum on its back, in a cradle, with the hopper mouth to the rear
K.lathe([(.0, -.150), (.072, -.150), (.098, -.128), (.106, -.105), (.106, .105), (.098, .128), (.072, .150), (0, .150)], (0, -.335, .800), (0, 1, 0), 'back', 'shell', n=36)
for y in (-.425, -.335, -.245): K.ring((0, y, .800), (0, 1, 0), .107, .0055, 'back', 'steel', n=36, m=6)
K.lathe([(.030, 0), (.050, .006), (.058, .030), (.050, .040), (.034, .030), (.030, .016)], (0, -.485, .800), (0, -1, 0), 'back', 'accent', n=24); [B((x, -.335, .715), (.012, .125, .030), 'back', 'dark', bevel=.004) for x in (-.078, .078)]; B((0, -.335, .909), (.020, .070, .006), 'back', 'dark', bevel=.003); B((0, -.335, .916), (.008, .055, .003), 'back', 'glow', bevel=.001)
K.tube([(.05, -.49, .80), (.13, -.52, .80), (.17, -.42, .83), (.12, -.24, .87), (.05, -.17, .88)], .013, 'back', 'rubber', n=8, nv=16)
# ---------------- head: a wide bar that reads the ground
C((0, .40, .690), (0, .485, .705), .032, 'head', 'steel', n=14); K.lathe([(.044, -.014), (.052, 0), (.044, .014)], (0, .435, .695), (0, 1, .2), 'head', 'rubber', n=16)
L([(-.150, .55, .700, .030, .034, 4), (-.120, .55, .703, .046, .046, 4), (0, .55, .706, .054, .052, 4), (.120, .55, .703, .046, .046, 4), (.150, .55, .700, .030, .034, 4)], 'head', 'dark', nu=20, nv=12, **UP)
S([(-.168, .540, .716, .030, .030, 4), (-.120, .545, .724, .056, .046, 4), (0, .548, .729, .064, .050, 4), (.120, .545, .724, .056, .046, 4), (.168, .540, .716, .030, .030, 4)], 'head', 'shell', arc=(6, 174), th=.008, nu=20, nv=16, **UP)
B((0, .6035, .700), (.118, .004, .0085), 'head', 'glow', bevel=.002); [K.ball((x, .598, .676), .010, 'head', 'steel', n=10) for x in (-.09, .09)]; [B((x, .592, .728), (.004, .012, .016), 'head', 'dark', bevel=.001) for x in (-.06, 0, .06)]
C((.140, .53, .745), (.150, .50, .845), .0050, 'head', 'steel', n=6, **R); K.ball((.150, .50, .850), .009, 'head', 'accent', n=8, **R)
# ---------------- tail: a short counterweight
C((0, -.40, .70), (0, -.50, .690), .024, 'tail', 'dark', n=12); B((0, -.535, .686), (.050, .030, .034), 'tail', 'accent', bevel=.008); [B((x, -.567, .686), (.010, .003, .018), 'tail', 'glow', bevel=.001) for x in (-.03, .03)]
# ---------------- legs: thick, plain, with broad round feet
a, b, c = V(J['aFR']), V(J['bFR']), V(J['cFR']); K.joint(tuple(a), (1, 0, 0), .056, .040, 'aFR', n=20, **R); C(tuple(a), tuple(b), .028, 'aFR', 'steel', n=12, **R)
S([(*a.lerp(b, .06), .046, .062, 4), (*a.lerp(b, .40), .050, .066, 4), (*a.lerp(b, .74), .042, .054, 4), (*a.lerp(b, .90), .034, .042, 4)], 'aFR', 'shell', arc=(-24, 204), th=.009, nu=18, nv=8, up=(0, 1, .5), **R); P(tuple(a.lerp(b, .15) + V(0, -.050, 0)), tuple(a.lerp(b, .9) + V(0, -.036, 0)), .013, 'aFR', **R)
K.joint(tuple(b), (1, 0, 0), .042, .036, 'bFR', n=18, **R); C(tuple(b), tuple(c), .021, 'bFR', 'steel', n=12, **R); S([(*b.lerp(c, .10), .036, .044, 4), (*b.lerp(c, .45), .040, .048, 4), (*b.lerp(c, .84), .032, .038, 4)], 'bFR', 'armour', arc=(20, 330), th=.008, nu=18, nv=8, up=(0, -1, 0), **R)
B(tuple(b.lerp(c, .45) + V(.040, .0, 0)), (.004, .010, .040), 'bFR', 'accent', bevel=.002, **R)
def foot(c, y, bone):
    x = c.x; K.joint(tuple(c), (1, 0, 0), .031, .030, bone, n=16, **R); C(tuple(c), (x, y, .060), .020, bone, 'steel', r2=.026, n=12, **R); K.lathe([(0, .0), (.062, .0), (.074, .010), (.074, .022), (.060, .036), (.034, .062), (.020, .070), (0, .070)], (x, y, 0), (0, 0, 1), bone, 'dark', n=28, **R); K.lathe([(.075, .008), (.079, .012), (.079, .021), (.075, .025)], (x, y, 0), (0, 0, 1), bone, 'accent', n=28, **R)
    for t in range(3): q = math.radians(90 + 120 * t); C((x + .030 * math.cos(q), y + .030 * math.sin(q), .085), (x + .052 * math.cos(q), y + .052 * math.sin(q), .036), .0065, bone, 'steel', n=7, small=True, **R)
foot(c, .345, 'cFR')
a, b, c = V(J['aBR']), V(J['bBR']), V(J['cBR']); K.joint(tuple(a), (1, 0, 0), .062, .040, 'aBR', n=22, **R); C(tuple(a), tuple(b), .030, 'aBR', 'steel', n=12, **R)
S([(*a.lerp(b, .02), .050, .078, 4), (*a.lerp(b, .34), .056, .084, 4), (*a.lerp(b, .70), .046, .062, 4), (*a.lerp(b, .92), .034, .042, 4)], 'aBR', 'shell', arc=(-24, 204), th=.009, nu=18, nv=10, up=(0, -1, -.6), **R); P(tuple(a.lerp(b, .2) + V(0, -.05, -.05)), tuple(b + V(0, -.035, -.03)), .015, 'aBR', **R)
K.joint(tuple(b), (1, 0, 0), .045, .038, 'bBR', n=18, **R); C(tuple(b), tuple(c), .022, 'bBR', 'steel', n=12, **R); S([(*b.lerp(c, .08), .036, .046, 4), (*b.lerp(c, .42), .040, .050, 4), (*b.lerp(c, .86), .030, .036, 4)], 'bBR', 'armour', arc=(20, 340), th=.008, nu=18, nv=8, up=(0, -.6, -1), **R); foot(c, -.385, 'cBR')
# ---------------- the arm: a turntable, a lattice boom, a slimmer stick, a print head
b0, s0, n0 = V(J['boom']), V(J['stick']), V(J['nozzle'])
K.lathe([(0, -.075), (.072, -.075), (.080, -.060), (.080, -.034), (.060, -.026), (.050, .0), (0, .0)], tuple(b0), (0, 0, 1), 'boom', 'dark', n=28); K.ring(tuple(b0 + V(0, 0, -.047)), (0, 0, 1), .081, .005, 'boom', 'accent', n=30, m=6); K.joint(tuple(b0), (1, 0, 0), .046, .052, 'boom', n=20)
def beam(p, q, w0, h0, w1, h1, bone, n):  # two plates with holes, held apart by bars
    d = (q - p); l = d.length; d.normalize(); u = V(1, 0, 0).cross(d); f = lambda t, h: tuple(p + d * (l * t) + u * h)
    for sd in (-1, 1):
        for sg in (-1, 1): K.tube([tuple(V(sd * w0 / 2, 0, 0) + V(*f(0, sg * h0 / 2 * .6))), tuple(V(sd * w0 / 2, 0, 0) + V(*f(.12, sg * h0 / 2))), tuple(V(sd * (w0 + w1) / 4, 0, 0) + V(*f(.55, sg * (h0 + h1) / 4))), tuple(V(sd * w1 / 2, 0, 0) + V(*f(1, sg * h1 / 2 * .6)))], .0088, bone, 'shell', n=8, nv=10)
        for i in range(n): t0, t1 = .06 + .88 * i / n, .06 + .88 * (i + 1) / n; e = 1 if i % 2 else -1; w = lambda t: (w0 + (w1 - w0) * t) / 2 * sd; h = lambda t: (h0 + (h1 - h0) * t) / 2 * .92; C(tuple(V(w(t0), 0, 0) + V(*f(t0, e * h(t0)))), tuple(V(w(t1), 0, 0) + V(*f(t1, -e * h(t1)))), .0052, bone, 'steel', n=6)
    for i in range(n + 1): t = .06 + .88 * i / n; w = (w0 + (w1 - w0) * t) / 2; [C(tuple(V(-w, 0, 0) + V(*f(t, sg * (h0 + (h1 - h0) * t) / 2 * .92))), tuple(V(w, 0, 0) + V(*f(t, sg * (h0 + (h1 - h0) * t) / 2 * .92))), .0048, bone, 'steel', n=6, small=True) for sg in (-1, 1)]
    K.tube([f(.02, h0 * .15), f(.3, h0 * .2), f(.7, 0), f(.99, 0)], .0115, bone, 'rubber', n=8, nv=12); return f
f = beam(b0, s0, .092, .100, .066, .070, 'boom', 7); P(tuple(b0 + V(0, .055, .02)), f(.46, .045), .017, 'boom'); B(f(.52, .0), (.040, .030, .030), 'boom', 'accent', bevel=.006)
K.joint(tuple(s0), (1, 0, 0), .040, .044, 'stick', n=20); g = beam(s0, n0, .062, .068, .044, .046, 'stick', 7); P(g(.05, .055), g(.42, .036), .011, 'stick'); B(tuple(s0 + V(0, -.045, .0)), (.026, .022, .030), 'stick', 'dark', bevel=.006); B(tuple(s0 + V(0, -.069, 0)), (.014, .003, .018), 'stick', 'glow', bevel=.001)
K.joint(tuple(n0), (1, 0, 0), .030, .032, 'nozzle', n=18); x, y, z = n0; K.lathe([(0, .012), (.030, .010), (.040, -.004), (.040, -.040), (.028, -.058), (.018, -.066), (.012, -.098), (.0085, -.100), (.0085, -.080), (0, -.078)], (x, y + .006, z - .008), (0, .2, 1), 'nozzle', 'shell', n=26); K.ring((x, y, z - .035), (0, .2, 1), .041, .004, 'nozzle', 'accent', n=26, m=6); K.ring((x, y - .010, z - .070), (0, .2, 1), .020, .0045, 'nozzle', 'glow', n=20, m=6)
for t in range(3): q = math.radians(30 + 120 * t); C((x + .036 * math.cos(q), y + .036 * math.sin(q), z - .03), (x + .046 * math.cos(q), y + .046 * math.sin(q) - .01, z - .098), .0040, 'nozzle', 'steel', n=6)
K.decal(text([('MASON', 120, 20, 10), ('UNIT 31', 62, 24, 150)], 560, 240), (.982, .21, .985), .13, .056, 'x', (.05, .10, .12))
if __name__ == '__main__':
    if 'preview' in sys.argv: preview(K, 'architect_clay', (0, 40, 90, 200), c=(.35, 0, .9), ortho=3.0, res=(760, 620)); sys.exit()
    build(K, 2048, 17000, 3800, dust=.35)
