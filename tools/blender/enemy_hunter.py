"""The Hunter: a park keeper's four-legged carrier, stripped to run. Dark ribs, pale shoulder leaves that ride above the back, a narrow split face.
python enemy_hunter.py [preview]"""
import sys, math; from enemy_mech import *
J = dict(body=(0, .16, .66), rump=(0, -.16, .65), head=(0, .44, .70), tail=(0, -.40, .70), aFR=(.135, .27, .64), bFR=(.185, .13, .405), cFR=(.170, .275, .150), aBR=(.125, -.33, .62), bBR=(.180, -.175, .395), cBR=(.170, -.44, .205), scapR=(.115, .22, .74), back=(0, -.10, .76))
for k in list(J):
    if k[-1] == 'R': J[k[:-1] + 'L'] = (-J[k][0], *J[k][1:])
PAR = dict(body=None, rump='body', head='body', tail='rump', aFL='body', bFL='aFL', cFL='bFL', aFR='body', bFR='aFR', cFR='bFR', aBL='rump', bBL='aBL', cBL='bBL', aBR='rump', bBR='aBR', cBR='bBR', scapL='body', scapR='body', back='rump')
K = Kit('hunter', {b: (PAR[b], J[b]) for b in PAR}, dict(scapR=(.7, 0, .3), scapL=(-.7, 0, .3), back=(0, 0, .8))); S, L, C, B, P = K.shell, K.loft, K.cyl, K.box, K.piston; R = dict(mir=True); K.tint['shell'] = ((.62, .61, .575), .36, 0, 1.2, (.05, .055, .06))
K.tint['shell'] = ((.84, .85, .86), .15, 0, .35, (.10, .105, .11)); K.tint['dark'] = ((.012, .013, .015), .18, .1, .35, (.10, .10, .11)); K.clean = .38  # the same white and black lacquer as the Sentinel
UP = dict(up=(0, 0, 1))
# ---------------- frame: chest cage, a slung belly, ribs, a flexing waist
L([(0, .42, .67, .045, .05, 3), (0, .37, .665, .085, .085, 3), (0, .25, .655, .105, .115, 3), (0, .12, .66, .090, .095, 3), (0, .03, .672, .055, .060, 3)], 'body', 'dark', nu=20, nv=10, **UP)
for i in range(4): K.ring((0, .30 - i * .072, .655), (0, 1, 0), .104 + (.006, .012, .006, -.006)[i], .0075, 'body', 'steel', n=26, m=6, small=i % 2 > 0)
L([(0, .06, .585, .040, .030, 3), (0, .20, .555, .066, .036, 3), (0, .32, .57, .050, .030, 3)], 'body', 'armour', nu=14, nv=6, **UP)
for i in range(4): K.lathe([(.036, -.014), (.052, -.009), (.052, .009), (.036, .014)], (0, .005 - i * .036, .672), (0, 1, 0), 'body' if i < 2 else 'rump', 'rubber', n=16)
P((.045, .06, .64), (.05, -.14, .635), .010, 'body', **R)
L([(0, -.13, .668, .055, .058, 3), (0, -.22, .655, .088, .080, 3), (0, -.33, .650, .092, .082, 3), (0, -.42, .668, .050, .050, 3)], 'rump', 'dark', nu=18, nv=8, **UP); K.lathe([(.040, 0), (.040, .012), (.028, .016), (.024, .010), (0, .010)], (0, -.415, .668), (0, -1, 0), 'rump', 'steel', n=18)
# the light line down the spine
for y0, y1, b in ((.34, .06, 'body'), (-.16, -.38, 'rump')):
    B((0, (y0 + y1) / 2, .775 if b == 'body' else .738), (.013, abs(y0 - y1) / 2, .010), b, 'armour', bevel=.004); B((0, (y0 + y1) / 2, .7865 if b == 'body' else .7495), (.0045, abs(y0 - y1) / 2 - .012, .0025), b, 'glow', bevel=0)
# shoulder leaves: they stand above the back and roll as it stalks
S([(.118, .335, .690, .030, .060, 2.4), (.128, .27, .735, .034, .105, 2.4), (.122, .17, .765, .030, .100, 2.4), (.105, .06, .762, .020, .060, 2.4), (.090, .0, .748, .008, .022, 2)], 'scapR', 'shell', arc=(-30, 165), th=.007, nu=20, nv=14, **UP, **R)
S([(0, .02, .738, .050, .030, 2.4), (0, -.08, .735, .100, .050, 2.4), (0, -.20, .722, .122, .062, 2.4), (0, -.33, .712, .108, .060, 2.4), (0, -.43, .706, .050, .034, 2.4)], 'back', 'shell', arc=(9, 92), th=.007, nu=12, nv=12, **UP, **R)
B((.095, -.20, .752), (.018, .050, .006), 'back', 'accent', bevel=.003, rot=Matrix.Rotation(math.radians(32), 3, 'Y'), **R)
# ---------------- head: two long cheeks and a gap of light between
C((0, .40, .685), (0, .47, .70), .034, 'head', 'steel', n=12); K.lathe([(.042, -.012), (.050, 0), (.042, .012)], (0, .43, .692), (0, 1, .2), 'head', 'rubber', n=16)
L([(0, .455, .70, .030, .045, 3), (0, .51, .700, .040, .058, 3), (0, .59, .685, .030, .046, 3), (0, .66, .662, .012, .024, 3)], 'head', 'dark', nu=16, nv=8, **UP)
S([(0, .45, .702, .050, .056, 2.8), (0, .51, .704, .064, .074, 2.8), (0, .59, .690, .052, .062, 2.8), (0, .68, .660, .026, .036, 2.8), (0, .735, .640, .010, .014, 2.4)], 'head', 'shell', arc=(14, 152), th=.007, nu=16, nv=13, **UP, **R)
for x in (-.010, .010): B((x, .612, .7225), (.0038, .066, .009), 'head', 'glow', bevel=.001, rot=Matrix.Rotation(math.radians(-21), 3, 'X'))
for y, z, r in ((.565, .702, .0125), (.605, .690, .0095)): K.ball((.0525 if r > .01 else .046, y, z), r, 'head', 'glow', n=10, **R)
C((.040, .50, .76), (.062, .40, .865), .0048, 'head', 'steel', n=6, **R); K.prism([(.500, .650), (.600, .630), (.655, .628), (.640, .612), (.560, .604), (.490, .622)], -.016, .016, 'head', 'armour', bevel=.005)
# ---------------- tail: a whip of links
C((0, -.40, .70), (0, -.47, .735), .020, 'tail', 'dark', n=10); K.tube([(0, -.46, .73), (0, -.56, .80), (0, -.64, .90), (0, -.66, 1.0)], .0085, 'tail', 'rubber', n=7, nv=10); [K.ball((0, y, z), .013, 'tail', 'steel', n=8, small=True) for y, z in ((-.51, .762), (-.60, .845))]; K.ball((0, -.661, 1.008), .013, 'tail', 'glow', n=8)
# ---------------- front leg: folded high, ending in a mowing blade
a, b, c = V(J['aFR']), V(J['bFR']), V(J['cFR']); K.joint(tuple(a), (1, 0, 0), .050, .034, 'aFR', n=18, **R); C(tuple(a), tuple(b), .024, 'aFR', 'steel', n=10, **R)
S([(*a.lerp(b, .10), .036, .050, 2.6), (*a.lerp(b, .38), .042, .058, 2.6), (*a.lerp(b, .72), .034, .046, 2.6), (*a.lerp(b, .90), .026, .034, 2.6)], 'aFR', 'armour', arc=(-20, 200), th=.007, nu=14, nv=8, up=(0, 1, .5), **R); P(tuple(a.lerp(b, .15) + V(0, -.045, -.0)), tuple(a.lerp(b, .85) + V(0, -.030, 0)), .010, 'aFR', **R)
K.joint(tuple(b), (1, 0, 0), .036, .030, 'bFR', n=16, **R); C(tuple(b), tuple(c), .017, 'bFR', 'steel', n=10, **R)
S([(*b.lerp(c, .10), .028, .036, 2.6), (*b.lerp(c, .40), .033, .042, 2.6), (*b.lerp(c, .78), .025, .030, 2.6), (*b.lerp(c, .92), .020, .024, 2.6)], 'bFR', 'shell', arc=(20, 330), th=.006, nu=16, nv=8, up=(0, -1, 0), **R)
K.joint(tuple(c), (1, 0, 0), .025, .024, 'cFR', n=14, **R); x = c.x
K.prism([(.255, .150), (.292, .155), (.330, .075), (.352, .012), (.345, .0), (.318, .004), (.285, .070)], x - .012, x + .012, 'cFR', 'dark', bevel=.004, **R); K.prism([(.270, .215), (.318, .170), (.366, .095), (.402, .004), (.352, .0), (.322, .080), (.292, .150)], x - .0050, x + .0050, 'cFR', 'steel', bevel=.002, **R); B((x, .305, .016), (.026, .036, .013), 'cFR', 'rubber', bevel=.006, **R)
# ---------------- back leg: the spring
a, b, c = V(J['aBR']), V(J['bBR']), V(J['cBR']); K.joint(tuple(a), (1, 0, 0), .058, .036, 'aBR', n=20, **R); C(tuple(a), tuple(b), .026, 'aBR', 'steel', n=10, **R)
S([(*a.lerp(b, .02), .044, .076, 2.5), (*a.lerp(b, .30), .050, .088, 2.5), (*a.lerp(b, .66), .042, .062, 2.5), (*a.lerp(b, .92), .028, .036, 2.5)], 'aBR', 'shell', arc=(-24, 204), th=.008, nu=18, nv=10, up=(0, -1, -.6), **R); P(tuple(a.lerp(b, .2) + V(0, -.05, -.045)), tuple(b + V(0, -.03, -.028)), .013, 'aBR', **R)
K.joint(tuple(b), (1, 0, 0), .040, .032, 'bBR', n=16, **R); C(tuple(b), tuple(c), .018, 'bBR', 'steel', n=10, **R); S([(*b.lerp(c, .08), .028, .040, 2.6), (*b.lerp(c, .36), .032, .046, 2.6), (*b.lerp(c, .74), .023, .030, 2.6), (*b.lerp(c, .92), .018, .022, 2.6)], 'bBR', 'armour', arc=(20, 340), th=.006, nu=16, nv=8, up=(0, -.6, -1), **R)
K.joint(tuple(c), (1, 0, 0), .027, .026, 'cBR', n=14, **R); K.prism([(-.462, .200), (-.425, .222), (-.392, .110), (-.360, .030), (-.350, .0), (-.415, .0), (-.424, .060)], x - .015, x + .015, 'cBR', 'dark', bevel=.005, **R); B((x, -.378, .015), (.030, .046, .014), 'cBR', 'rubber', bevel=.006, **R); K.prism([(-.420, .195), (-.385, .105), (-.352, .040), (-.366, .036), (-.402, .100), (-.436, .185)], x - .021, x + .021, 'cBR', 'shell', bevel=.004, **R)
K.decal(text([('PARK', 120, 20, 10), ('CARRIER 08', 62, 24, 150)], 560, 240), (.79, .19, 1.09), .13, .056, 'x', (.05, .16, .12)); K.groove((.8, .24, 1.05), (0, 1, .35), (.82, .24, 1.05), .16); K.groove((.8, .08, 1.05), (0, 1, .35), (.82, .1, 1.05), .1); K.groove((0, -.14, 1.55), (0, 1, 0), (0, -.14, 1.55), .2); K.groove((0, -.30, 1.55), (0, 1, 0), (0, -.30, 1.55), .2)
if __name__ == '__main__':
    if 'preview' in sys.argv: preview(K, 'hunter_clay', (0, 40, 90, 200), c=(0, 0, .5), ortho=1.5, res=(620, 560)); sys.exit()
    build(K, 2048, 14000, 3200, dust=.25)
