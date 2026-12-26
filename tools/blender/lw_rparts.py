# What moves on the ridge and in the white room, each round its own pivot in moving.js: innerdoor, ducthole, ductplate, rounddoor. Models lw_rparts.
from lw_rkit import *
b = .012 if not LO else 0; I = Mesh('innerdoor'); z0, z1 = -.553, -.147  # sixteen inches
I.b2((-.93, -1.5, z0), (.93, 1.5, z1), 'steel', '#6f787c', .02 if not LO else 0); I.b2((-.86, -1.42, z1 - .01), (.86, 1.42, z1 + .012), 'steel', '#7f888c', .02 if not LO else 0)
if not LO:
    for x, s in ((-.93, -1), (.93, 1)):
        for y in np.linspace(-1.2, 1.2, 6): I.cyl((x - s * .02, y, -.35), (x + s * .012, y, -.35), .085, 20, 'coat', '#1d2123'); I.cyl((x - s * .02, y, -.35), (x + s * .05, y, -.35), .062, 20, 'steel', '#c3c9ca', .008)
    for y in (-.95, 0, .95): I.b2((-.84, y - .012, z1 + .010), (.84, y + .012, z1 + .0135), 'coat', '#2b3033', 0)
    for i in range(4): I.b2((-.935 + 0, -1.46, z0 + .06 + i * .085), (-.925, 1.46, z0 + .075 + i * .085), 'coat', '#3a4043', 0)
I.b2((-.90, -1.47, z0 - .012), (.90, 1.47, z0 + .01), 'rwhite', '#ffffff', .01 if not LO else 0)
card_(I, (.42, -.9, z1 + .016), .5, 'scrape', h=.7) if not LO else 0; shade(I, dist=.5)
H = Mesh('ducthole'); w = .205  # the rim round the hole; the hole itself is in lw_rpass
for p, q in (((-.012, -w - .045, -w - .045), (.02, -w, w + .045)), ((-.012, w, -w - .045), (.02, w + .045, w + .045)), ((-.012, -w, -w - .045), (.02, w, -w)), ((-.012, -w, w), (.02, w, w + .045))): H.b2(p, q, 'steel', '#8b9497', .004 if not LO else 0)
LO or bolts(H, [(.02, y, z) for y in (-w - .022, w + .022) for z in (-w - .022, 0, w + .022)], (1, 0, 0), .008, .005, 'steel', '#a5abad'); H.ao = {m: np.full((len(q), 3), .9) for m, q in H.parts.items()}
P = Mesh('ductplate'); P.b2((-.012, -.25, -.25), (.012, .25, .25), 'steel', '#b9c0c1', .005 if not LO else 0)
if not LO:
    for i in range(6): P.box((.012, -.125 + i * .05, 0), (.012, .012, .34), 'steel', '#a2aaac', .002, (0, 0, .5)); P.box((.0126, -.137 + i * .05, 0), (.003, .014, .33), 'coat', '#25292b', 0)
    bolts(P, [(.012, y, z) for y in (-.225, .225) for z in (-.225, .225)], (1, 0, 0), .009, .006, 'steel', '#8d9598')
P.ao = {m: np.ones((len(q), 3)) for m, q in P.parts.items()}
# ---- the round door: turned from one piece, a dish of rings, twelve bolts; the only thing here that somebody might have liked making
R = Mesh('rounddoor'); m = 96 if not LO else 28; rot = (P2, 0, 0); S = lambda prof, tint, k=m, ang=24: R.lathe(prof, k, 'steel', tint, (0, 0, 0), rot, ang, capb=False, capt=False)
E = [(1.285, -.32), (1.285, .055), (1.255, .085), (1.20, .085), (1.185, .07)]; D_ = [(1.185, .07), (1.185, .01), (.99, .01), (.99, .06)]; F = [(.99, .06), (.975, .075), (.93, .075), (.915, .06), (.905, .02)]
prof = [(.905, .02)] + [(.905 - .5 * t, .02 - .105 * math.sin(t * P2)) for t in np.linspace(0, 1, 14 if not LO else 4)][1:]; C = [(.405, -.085), (.40, -.05), (.385, -.04), (.33, -.04), (.32, -.055), (.30, -.055), (.29, -.03), (.20, .03), (.10, .055), (.001, .06)]
if LO: S([(1.285, -.32), (1.285, .06), (1.19, .08), (1.0, .01), (.92, .07), (.7, -.05), (.40, -.08), (.38, -.03), (.2, .03), (.001, .06)], '#b9c0c2')
else:
    S(E, '#c6cccd'); S(D_, '#8d9598'); S(F, '#cdd2d2'); S(prof, '#b2babc', ang=70); S(C, '#c3c9ca', ang=30)
    for q in (.82, .74, .66, .58, .50): t = (.905 - q) / .5; z = .02 - .105 * math.sin(t * P2); R.lathe([(q + .010, z + .001), (q + .004, z + .007), (q - .004, z + .007), (q - .010, z + .001)], m, 'steel', '#d3d7d6', (0, 0, 0), rot, 60, capb=False, capt=False)
for i in range(12):
    a = i * math.pi / 6 + math.pi / 12; c, s = math.cos(a), math.sin(a); p = lambda q, z: np.array((q * c, q * s, z)); k = 18 if not LO else 5
    if LO: R.cyl(p(1.0, .03), p(1.22, .03), .05, 5, 'steel', '#d8dcda'); continue
    R.cyl(p(.985, .035), p(1.20, .035), .050, k, 'steel', '#d8dcda', .004); R.cyl(p(1.03, .035), p(1.055, .035), .058, k, 'steel', '#a08a58', .003); R.cyl(p(1.13, .035), p(1.155, .035), .058, k, 'steel', '#a08a58', .003); b_ = a + math.pi / 12; q = lambda z: np.array((.355 * math.cos(b_), .355 * math.sin(b_), z)); R.cyl(q(-.042), q(-.026), .017, 14, 'steel', '#8d9598', .003)
shade(R, None, 22 if not LO else 8, .35, .45); out('rparts', [I, H, P, R])
