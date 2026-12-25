# What the people of the valley hold and play. Every piece round its own origin: fiddle: the chin end at 0, the neck towards -z, top up. bow: the hand at 0, the hair towards -x. bass, drums: on the floor.
from gd_lib import *
S = []; VAR, EB, BR = '#8a3f18', '#17120f', '#c79a45'; n_ = 10 if not LO else 6
def begin(n): M = Mesh(n); S.append(M); return M
def viol(M, L, w, d, neck, s0=1.):  # a body of two curved plates and ribs in the xy plane, y up, front to +z
    P = []; T = np.linspace(0, 1, 26 if not LO else 14)
    for t in T: P.append((w * (.5 * (np.sin(np.pi * np.clip(t * 1.02, 0, 1)) ** .42) * (1.0 - .16 * t) - .17 * np.exp(-((t - .52) / .11) ** 2)), t * L))
    R = [(x, y) for x, y in P]; Lf = [(-x, y) for x, y in P[::-1]]; prof = R + Lf[1:-1]; m = len(prof); c = np.array([0, L * .5])
    for s, z in ((1, d / 2), (-1, -d / 2)):
        V, F = [], []; k_ = [1., .72, .36, .02]
        for i, k in enumerate(k_): V += [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k, z + s * d * .30 * (1 - k ** 2.2)) for x, y in prof]
        for i in range(3):
            for j in range(m): q = [i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j]; F.append(q if s > 0 else q[::-1])
        M.add(V, F, 'gloss', VAR if s > 0 else '#7a3514', ang=60)
    V = [(x, y, z) for z in (-d / 2, d / 2) for x, y in prof]; M.add(V, [[j, (j + 1) % m, m + (j + 1) % m, m + j] for j in range(m)], 'gloss', '#6f3012', ang=60)
    M.strut((0, L * .96, d * .42), (0, L + neck, d * .30), w * .10, d * .35, 'gloss', '#7a3a18', .001); M.strut((0, L * .62, d * .92), (0, L + neck, d * .62), w * .115, d * .10, 'gloss', EB, .0005); M.b2((-w * .11, L * .34, d * .7), (w * .11, L * .355, d * 1.32), 'wood', '#d2b27a', 0); M.strut((0, L * .06, d * .82), (0, L * .27, d * 1.12), w * .14, d * .08, 'gloss', EB, .0005)
    [M.strut((w * .022 * q, L * .20, d * 1.14), (w * .016 * q, L + neck * .98, d * .74), w * .005, w * .005, 'steel', '#c8c8c0', 0) for q in (-1.5, -.5, .5, 1.5)]
    M.lathe([(.001, -w * .05), (w * .085, -w * .05), (w * .085, w * .05), (.001, w * .05)], n_, 'gloss', '#7a3a18', (0, L + neck + w * .12, d * .22), (0, 0, P2)); [M.strut((s * w * .05, L + neck + w * .02 * q, d * .25), (s * w * .24, L + neck + w * .02 * q, d * .25), w * .03, w * .05, 'gloss', EB, 0) for s, q in ((1, 1), (-1, 2), (1, 5), (-1, 6))]
    [M.strut((s * w * .15, L * .33, d * .79), (s * w * .13, L * .50, d * .80), w * .018, .001, 'dark', '#0c0806', 0) for s in (-1, 1)]
M = begin('fiddle8'); q = Mesh('q'); viol(q, .355, .205, .034, .20); M.merge(q) if 0 else None
def turned(dst, src, R, at=(0, 0, 0)):
    for m, L in src.parts.items():
        for p, n, u, c, t, o in L: dst.parts.setdefault(m, []).append((np.asarray(p) @ np.asarray(R).T + at, np.asarray(n) @ np.asarray(R).T, u, c, t, o))
turned(M, q, [[1, 0, 0], [0, 0, 1], [0, -1, 0]])  # up the neck becomes away, the front becomes up
M = begin('bow8'); M.strut((.06, 0, 0), (-.68, .012, 0), .008, .008, 'gloss', '#5a2410', .001); M.strut((.02, -.022, 0), (-.67, -.010, 0), .010, .0015, 'cloth', '#efe8d6', 0); M.b2((-.02, -.022, -.006), (.03, 0, .006), 'gloss', EB, .001); M.b2((-.685, -.012, -.004), (-.665, .012, .004), 'gloss', EB, .001)
M = begin('bass8'); q = Mesh('q'); viol(q, 1.12, .66, .19, .62); a = -.20; turned(M, q, [[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]], (0, .16, 0)); M.strut((0, .0, 0), (0, .18, 0), .012, .012, 'steel', '#9a9a94', 0)
M = begin('drums8')
def drum(at, r, h, rot, tint): N_ = 26 if not LO else 14; M.lathe([(r, 0), (r, h)], N_, 'gloss', tint, at, rot, capb=False, capt=False); M.lathe([(.001, h + .002), (r * .985, h + .002)], N_, 'gloss', '#e9e2d0', at, rot); M.lathe([(r * .985, -.002), (.001, -.002)], N_, 'gloss', '#e9e2d0', at, rot); [M.lathe([(r + .004, y), (r + .012, y), (r + .012, y + .022), (r + .004, y + .022)], N_, 'steel', '#b9b9b0', at, rot) for y in (-.004, h - .018)]
drum((0, .29, -.50), .28, .34, (P2, 0, 0), '#1f4a44'); drum((-.30, .56, -.18), .175, .13, (0, 0, 0), '#b8b8b0'); drum((.36, .30, -.12), .20, .30, (0, 0, 0), '#1f4a44'); [M.strut((x, 0, z), (x * .8, .30, z * .8 - .05), .012, .012, 'steel', '#8f8f88', 0) for x, z in ((.30, -.62), (-.30, -.62))]; [M.strut((-.30 + np.sin(a) * .20, 0, -.18 + np.cos(a) * .20), (-.30, .54, -.18), .012, .012, 'steel', '#8f8f88', 0) for a in (0, 2.1, 4.2)]
[(M.strut((x, 0, z), (x, y, z), .014, .014, 'steel', '#8f8f88', 0), M.lathe([(.001, .016), (.03, .012), (r, -.006), (r, -.009), (.03, .008), (.001, .010)], 24 if not LO else 12, 'steel', BR, (x, y, z), (.12, 0, .10)), [M.strut((x + np.sin(a) * .20, 0, z + np.cos(a) * .20), (x, .18, z), .010, .010, 'steel', '#8f8f88', 0) for a in (0, 2.1, 4.2)]) for x, y, z, r in ((-.62, .86, -.22, .18), (.62, 1.02, -.40, .23))]
M.lathe([(.001, .40), (.17, .40), (.175, .44), (.16, .47), (.001, .475)], 16 if not LO else 10, 'leather' if 0 else 'cloth', '#3a2a22', (0, 0, .30)); [M.strut((np.sin(a) * .20, 0, .30 + np.cos(a) * .20), (0, .40, .30), .016, .016, 'steel', '#8f8f88', 0) for a in (0, 2.1, 4.2)]; M.bake(8, .5, None, 0)
M = begin('stick8'); M.strut((0, 0, .06), (0, 0, -.30), .011, .011, 'wood', '#d8b878', .003)
M = begin('stool8'); M.lathe([(.001, .60), (.17, .60), (.17, .635), (.001, .635)], 14, 'wood', '#8a5a34'); [M.strut((np.sin(a) * .17, 0, np.cos(a) * .17), (np.sin(a) * .11, .60, np.cos(a) * .11), .026, .026, 'wood', '#7a4e2c', .003) for a in (.8, 2.37, 3.94, 5.5)]
# a lantern for the way up the hill: origin at the ring, it hangs below
M = begin('lantern8'); lantern(M, 0, -.40, 0, '#3a4a44', 1.08)
# a small brown case with two straps, and a flour sack; origin at the grip
M = begin('case8'); M.box((0, -.20, 0), (.13, .30, .44), 'cloth', '#6b4326', .018); [M.b2((-.069, -.356, z - .014), (.069, -.044, z + .014), 'gloss', '#3a2414', .003) for z in (-.13, .13)]; M.tube([(0, -.05, -.06), (0, -.012, -.05), (0, 0, 0), (0, -.012, .05), (0, -.05, .06)], .010, 6, 'gloss', '#3a2414'); [M.b2((.064, -.10, z - .012), (.072, -.07, z + .012), 'steel', BR, .002) for z in (-.13, .13)]
M = begin('sack8'); M.lathe([(.001, -.60), (.10, -.60), (.175, -.55), (.20, -.42), (.185, -.26), (.12, -.12), (.045, -.03), (.035, 0), (.060, .05), (.055, .07), (.001, .06)], 18 if not LO else 10, 'cloth', '#b9a98a', (0, 0, 0)); M.lathe([(.042, -.03), (.050, -.02), (.050, .0), (.042, .01)], 12, 'cloth', '#7a5a34')
out('band', S); print({m.name: sum(m.tris().values()) for m in S})
