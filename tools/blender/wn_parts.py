# Whatever moves in the hospital half: wheel, beam, flap, a board for a window, a piece of pipe, a line of lettering, doors. Origins as src/level/winter/moving.js wants them. Run as said in wn_nkit.py
from wn_nkit import *
IR2 = '#3a4a44'; RP = '#7a2c22'
W = Mesh('wheel'); n = 56 if not LO else 24; W.lathe([(1.30, -.10), (1.33, -.15), (1.47, -.16), (1.50, -.13), (1.50, .13), (1.47, .16), (1.33, .15), (1.30, .10), (1.30, -.10)], n, 'coat', RP, (0, 0, 0), (P2, 0, 0), ang=35, capb=False, capt=False); W.lathe([(1.501, -.125), (1.503, -.12), (1.503, .12), (1.501, .125)], n, 'steel', '#9a958a', (0, 0, 0), (P2, 0, 0), capb=False, capt=False)
W.lathe([(.07, -.24), (.17, -.24), (.20, -.21), (.21, -.12), (.26, -.10), (.26, .10), (.21, .12), (.20, .21), (.17, .24), (.07, .24)], 24, 'coat', RP, (0, 0, 0), (P2, 0, 0)); W.cyl((0, 0, -.26), (0, 0, .27), .072, 14, 'steel', '#a09c92', .004)
for k in range(6):
    a = k * math.pi / 3; g = lambda t: a + .34 * math.sin(t * math.pi); P = [(np.array([math.cos(g(t)) * r, math.sin(g(t)) * r, 0]), .105 - .035 * t, .055, 2.4) for t, r in ((0, .20), (.2, .42), (.4, .64), (.6, .88), (.8, 1.10), (1, 1.34))]
    for (p, a1, b1, _), (q, a2, b2, _) in zip(P[:-1], P[1:]): W.strut(p, q, .10 if 0 else .11, a1 * 1.9, 'coat', RP, .012 if not LO else 0, (-math.sin(a), math.cos(a), 0), False)
    LO or bolts(W, [(1.40 * math.cos(a + s), 1.40 * math.sin(a + s), .158) for s in (-.06, .06)], (0, 0, 1), .022, .022, 'steel', '#8a8274')
[W.lathe([(.04, 0), (.05, .02), (.05, .26), (.04, .28)], 12, 'steel', '#a09c92', (1.02 * math.cos(.5), 1.02 * math.sin(.5), .05), (P2, 0, 0))]
B = Mesh('beam')
for s in (-1, 1):
    top = [(0, .20), (.5, .19), (1.1, .15), (1.55, .10), (1.70, .07)]; pr_ = [(z * s, y) for z, y in top] + [(z * s, -y) for z, y in top[::-1]]; pr_ = pr_ if s < 0 else pr_[::-1]
    for d, h, x in ((.05, 1., 0),): B.extrude([(-z, y * .82) for z, y in pr_], .05, 'coat', '#53665a', (0, 0, 0), (0, P2, 0), .004)
    for e in (1, -1): [B.strut((0, y1 * e, z1 * s), (0, y2 * e, z2 * s), .20, .045, 'coat', '#5f7466', .008, (0, 1, 0)) for (z1, y1), (z2, y2) in zip(top[:-1], top[1:])]
    [B.strut((0, -.15 + i * .02, z * s), (0, .15 - i * .02, z * s), .15, .03, 'coat', '#5f7466', 0, (0, 0, 1)) for i, z in enumerate((.35, .85, 1.3))]
    B.lathe([(.10, -.13), (.115, -.11), (.115, .11), (.10, .13)], 16, 'steel', '#9a958a', (0, 0, 1.62 * s), (0, 0, P2)); [B.b2((x - .02, -.34, 1.62 * s - .07), (x + .02, .09, 1.62 * s + .07), 'steel', '#8a8274', .01) for x in (-.15, .15)]; B.b2((-.17, -.42, 1.62 * s - .08), (.17, -.32, 1.62 * s + .08), 'steel', '#8a8274', .015); B.cyl((0, -.36, 1.62 * s), (0, -1.05, 1.62 * s), .030, 10, 'steel', '#b4b0a6')
B.lathe([(.08, -.30), (.14, -.13), (.17, -.12), (.17, .12), (.14, .13), (.08, .30)], 20, 'steel', '#8a8274', (0, 0, 0), (0, 0, P2))
F = Mesh('flap'); F.b2((-.40, .0, .0), (.40, .028, .72), 'steel', '#5a4c40', .006); [F.b2((x - .025, .028, .02), (x + .025, .05, .69), 'steel', '#4a4038', .004) for x in (-.30, .30)]; F.tube([(-.09, .03, .58), (-.09, .10, .58), (.09, .10, .58), (.09, .03, .58)], .012, 7, 'steel', '#7a6a5a'); [F.cyl((x - .06, .0, 0), (x + .06, .0, 0), .026, 9, 'steel', '#4a4038') for x in (-.14, .14)]; F.b2((-.36, -.012, .04), (.36, .0, .68), 'coat', '#0d0b0a', 0); ledge(F, (-.38, .05, .08), (.38, .05, .08), (0, 0, 1), 0, .42, .05, 2, .15)
G = Mesh('gripped'); G.cyl((-.17, 0, 0), (.17, 0, 0), .050, 14, 'steel', '#7a5a42'); r = np.random.default_rng(2); [G.lathe([(.055, -.022), (.062, -.014), (.063, .012), (.056, .022)], 14, 'cloth', ('#8d8470', '#7d745f', '#968c78')[i % 3], (-.10 + i * .034, 0, 0), (0, r.uniform(-.12, .12), P2), capb=False, capt=False) for i in range(6)]; G.tube([(.11, .052, .0), (.135, .054, .012), (.15, .050, -.004), (.165, .053, .01)], .004, 5, 'coat', '#0a0a0a'); [G.tube([(.12 + i * .016, -.045, .01), (.12 + i * .016, -.10 - .03 * (i % 2), .012)], .007, 5, 'ice', '#dcebf2') for i in range(3)]
C = Mesh('cover'); x = -.68; r = np.random.default_rng(5)
while x < .66: w = min(.68 - x, r.uniform(.19, .27)); C.b2((x + .003, -.85 + r.uniform(0, .02), -.004), (x + w - .003, .85 - r.uniform(0, .03), .016), 'wood', ('#74756c', '#86877c', '#666860', '#929286')[int(r.integers(4))], .003); x += w
[C.b2((-.62, y - .05, -.026), (.62, y + .05, -.004), 'wood', '#74736a', .004) for y in (-.52, .50)]; C.strut((-.56, -.46, -.030), (.56, .44, -.030), .09, .018, 'wood', '#7f7e74', .003, (0, 0, 1))
N = Mesh('mercer'); cd(N, (0, 0, .004), 1.42, 'mercer'); N.ao = {m: np.ones((len(q), 3)) for m, q in N.parts.items()}
D = Mesh('door_hall'); w, h = 2.4, 1.2; O1, O2 = '#5e3d24', '#6d4a2e'  # centre height, hinge at x 0, both faces alike
D.b2((.01, -h + .01, -.028), (w - .01, h - .01, .028), 'wood', O1, .006)
for e in (-1, 1):
    f = lambda a, b, c, d, t=O2, z0=.028, z1=.05, m='wood': D.b2((a, c, min(e * z0, e * z1)), (b, d, max(e * z0, e * z1)), m, t, .006)
    [f(a, b, -h + .01, h - .01) for a, b in ((.01, .17), (1.13, 1.27), (2.23, 2.39))]; [f(.17, 2.23, c, d) for c, d in ((-h + .01, -h + .28), (-.22, -.06), (h - .16, h - .01))]
    for a, b in ((.17, 1.13), (1.27, 2.23)): f(a + .02, b - .02, .0, h - .18, '#10161a', .026, .031, 'coat'); [f((a + b) / 2 - .012, (a + b) / 2 + .012, -.06, h - .16, O2, .03, .046), f(a, b, .45, .474, O2, .03, .046), f(a + .10, b - .10, -h + .36, -.30, '#765234', .028, .044)]
    f(.02, 2.38, -h + .02, -h + .24, '#6a5a3a', .05, .053, 'steel'); D.tube([(1.38, -.42, e * .05), (1.38, -.42, e * .11), (1.38, .12, e * .11), (1.38, .12, e * .05)], .014, 8, 'steel', '#a5824a'); cd(D, (.65, .38, e * .0315), .92, 'frost0', (0, 0 if e > 0 else np.pi, 0), .98); cd(D, (1.75, .38, e * .0315), .92, 'frost1', (0, 0 if e > 0 else np.pi, 0), .98)
def steel_door(name, along):  # 1.8 x 2.2, wired glass, push bar. along x: hinge at 0; along z: middle at 0, plane x 0.07
    Q = Mesh('q'); w, h = 1.8, 1.1; Q.b2((.006, -h + .008, -.024), (w - .006, h - .005, .024), 'coat', '#5f6e64', .004)
    for e in (-1, 1):
        for a, b in ((.03, .885), (.915, 1.77)): Q.b2((a, -h + .03, min(e * .024, e * .030)), (b, h - .03, max(e * .024, e * .030)), 'coat', '#687a6e', .004); m = (a + b) / 2; Q.b2((m - .15, .22, min(e * .03, e * .036)), (m + .15, .82, max(e * .03, e * .036)), 'coat', '#3e4842', .004); Q.b2((m - .12, .25, min(e * .036, e * .038)), (m + .12, .79, max(e * .036, e * .038)), 'coat', '#10161a', 0); cd(Q, (m, .52, e * .0385), .24, 'frost1', (0, 0 if e > 0 else np.pi, 0), .54); Q.b2((a + .05, -h + .06, min(e * .03, e * .033)), (b - .05, -h + .30, max(e * .03, e * .033)), 'steel', '#7d766a', .002); Q.tube([(a + .10, -.12, e * .03), (a + .10, -.12, e * .085), (b - .10, -.12, e * .085), (b - .10, -.12, e * .03)], .015, 8, 'steel', '#8f897c'); cd(Q, (m + .2, -.6, e * .034), .5, 'rust', (0, 0 if e > 0 else np.pi, 0), .8)
    M = Mesh(name); M.merge(Q, (0, 0, 0), 0) if along == 'x' else M.merge(Q, (.07, 0, .9), P2); return M
D4 = [steel_door('door_up1', 'z'), steel_door('door_up1b', 'z'), steel_door('door_up2', 'x'), steel_door('door_up2b', 'x')]
# figures on the Exchange, 250 m off: what moving.js puts 35 m before the roof, eight times as far and as large from where one sits
FG = Mesh('figures'); E_, PF = np.array([239., 50.6, -365.6]), np.array([238., 56., -330.]); K5 = {'0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110', '2': '01110 10001 00001 00110 01000 10000 11111', '3': '01110 10001 00001 00110 00001 10001 01110', '4': '00010 00110 01010 10010 11111 00010 00010', '6': '00110 01000 10000 11110 10001 10001 01110', '8': '01110 10001 10001 01110 10001 10001 01110'}; cx = 0; DOT = []
for ch in '41 206 318':
    if ch == ' ': cx += 3; continue
    [DOT.append((cx + i, j)) for j, row in enumerate(K5[ch].split()) for i, v in enumerate(row) if v == '1']; cx += 6
ps = 5 * .92 / cx
for i, j in DOT: v = np.array([-(i - cx / 2 + .5) * ps, (3 - j) * ps, 0]); c = E_ + 8 * (PF + v - E_) - PF; FG.quad(c, ps * 8 * .74, ps * 8 * .74, 'figs', [0, 0, 1, 1], (0, np.pi, 0), '#ffffff', 0, 1.)
A = [W, B, F, G, C, D, *D4]
for M in A: M.bake(20 if not LO else 10, .5, None, .35)
out('parts', [*A, N, FG], cell={})
