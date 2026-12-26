# Helpers for chapter 12's boat, hold, beach and what floats (lw_sboat, lw_sbeach, lw_sparts, lw_sdeck). Same use as lw_rkit.
from lw_rkit import *
import lw_rkit as RK
SC = json.load(open(os.path.join(TEX, 'lw_scards.json'))); REG[:] = ['one', 'lamps', 'hold', 'candle', 's0', 's1', 's2', 'wall', 'boats']
RK.NAMES = {'swood', 'spaint', 'smetal', 'splain', 'scloth', 'scards', 'slamp', 'sglass', 'srock', 'srust', 'sconc', 'sdeck', 'sfleet', 'sflame', 'swater'}
for T_ in (K.TILE, SI.TILE, TILE): T_.update(swood=1.6, wood=1.6, spaint=1.15, smetal=1.4, splain=1., scloth=.6, srock=1., srust=2.2, sconc=2.4, sdeck=1., sglass=1.)
RK.TO.clear(); RK.TO.update(steel='smetal', metal='smetal', dark='splain', coat='splain', paint='splain', gloss='splain', rubber='splain', wood='swood', fabric='scloth', cloth='scloth', lamp='slamp', rrock='srock', stone='sconc')
GAL, OAK, TAR, WHT, GRN, ROPE = '#8b9296', '#8a7860', '#2a2723', '#ffffff', '#5f8f78', '#a08e68'
def cd_(M, c, w, k, rot=(0, 0, 0), h=None, tint='#ffffff', off=0.): r = SC[k]; h = h or w * (r[3] - r[1]) / (r[2] - r[0]); return M.quad(c, w, h, 'scards', list(r), rot, tint, off, 1.)
def coil(M, x, y, z, R=.26, n=4, r=.022, seed=0, tint=ROPE):
    q = np.random.default_rng(seed); s = 14 if not LO else 7; n = n if not LO else 2; P = [(x + (R - .012 * k + q.normal(0, .008)) * math.cos(a), y + r + k * r * 1.7, z + (R - .012 * k + q.normal(0, .008)) * math.sin(a)) for k in range(n) for a in np.arange(s) * 6.283 / s]; M.tube(P, r * (1 if not LO else 2), 5 if not LO else 4, 'coat', tint)
def hurricane(M, p, reg='lamps', hook=None):  # a paraffin lamp, its flame at p
    x, y, z = p; T = '#5c5f58'; k = 14 if not LO else 6
    M.lathe([(.075, -.13), (.08, -.115), (.08, -.075), (.05, -.06), (.036, -.05)], k, 'steel', T, (x, y, z)); M.lathe([(.05, .075), (.052, .095), (.03, .125), (.034, .14), (.0, .15)], k, 'steel', T, (x, y, z)); lampof(M, reg, lambda q: q.lathe([(.034, -.05), (.056, -.02), (.058, .02), (.042, .075)], k, 'coat', '#ffffff', (x, y, z), capb=False, capt=False), '#ffb25a')
    if not LO:
        for s in (-1, 1): M.tube(fillet([np.array(v, float) for v in ((x, y - .10, z + s * .075), (x, y - .06, z + s * .10), (x, y + .09, z + s * .095), (x, y + .13, z + s * .03))], .02, 3), .006, 5, 'steel', T)
        M.tube([(x, y + .10 + .13 * math.sin(a), z + .09 * math.cos(a)) for a in np.linspace(0, math.pi, 9)], .003, 4, 'steel', GAL)
    if hook is not None: M.tube([(x, y + .22, z), hook], .006, 4, 'steel', GAL)
def tin(M, x, y, z, i=0, r=.037, h=.11, yaw=0.):
    k = 14 if not LO else 6
    if not LO:
        for yy in (0, h - .004): M.cyl((x, y + yy, z), (x, y + yy + .004, z), r + .0015, k, 'steel', '#c4c8c8')
    M.cyl((x, y + .002, z), (x, y + h - .001, z), r - .002, k, 'steel', '#b9bebe'); rc = SC[f'label{i % 3}']; a = yaw + np.arange(k + 1) * 6.283 / k; G = [[(x + r * math.cos(t), yy, z + r * math.sin(t)) for t in a] for yy in (y + .006, y + h - .006)]; grid(M, G, 'scards', '#ffffff', lambda p: (p[0] - x, 0, p[2] - z), [[(rc[0] + (rc[2] - rc[0]) * u, rc[1] + (rc[3] - rc[1]) * v) for u in np.linspace(0, 1, k + 1)[::-1]] for v in (0, 1)], 80)
def box_(M, x, y, z, w, h, d, yaw=0, tint='#9a8566', seed=0, lid=False, slats=2, mat='wood'):  # nailed crate, open or shut
    Q = Mesh('q'); q = np.random.default_rng(seed); t = .018
    if LO: Q.box((0, h / 2, 0), (w, h, d), mat, tint, 0); turn(M, Q, (x, y, z), (0, yaw, 0)); return
    hs = h / slats
    for k in range(slats):
        for s in (-1, 1): Q.box((0, hs * (k + .5), s * (d / 2 - t / 2)), (w, hs - .012, t), mat, tint, .003, (0, 0, q.normal(0, .004))); Q.box((s * (w / 2 - t / 2), hs * (k + .5), 0), (t, hs - .012, d - 2 * t), mat, tint, .003)
    for a in (-1, 1): [Q.box((a * (w / 2 - .05), h / 2, s * (d / 2 + .006)), (.06, h, .014), mat, tint, .003) for s in (-1, 1)]
    Q.box((0, .012, 0), (w - .03, .02, d - .03), mat, tint, 0); lid and [Q.box((0, h + .009, (i - (3 - 1) / 2) * d / 3), (w, .018, d / 3 - .008), mat, tint, .003, (0, q.normal(0, .006), 0)) for i in range(3)]; turn(M, Q, (x, y, z), (0, yaw, 0))
def panel(M, o, u, L_, y0, y1, holes, mat, tint, to, st=1.2, du=0.):  # upright board wall from o along u; holes (a0, a1, y0, y1)
    o, u = np.array(o, float), np.array(u, float); X = sorted({round(float(v), 4) for v in np.linspace(0, L_, max(2, int(L_ / st) + 1))} | {h[k] for h in holes for k in (0, 1)}); Y = sorted({y0, y1} | {h[k] for h in holes for k in (2, 3)} | ({(y0 + y1) / 2} if not LO else set()))
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]):
            if any(h[0] - 1e-3 < (a + b) / 2 < h[1] + 1e-3 and h[2] - 1e-3 < (c + d) / 2 < h[3] + 1e-3 for h in holes): continue
            grd(M, [[o + u * v + (0, y, 0) for v in (a, b)] for y in (c, d)], mat, to, tint, lambda p: (float((p - o) @ u) + du, p[1]))
def shade(M, near=None, rays=None, dist=1.6, floor=.3, skip=('scards', 'lamp', 'slamp', 'sflame', 'sfleet')):  # AO; cards, lamps and the far hulls neither take nor throw it
    hide = {m: M.parts.pop(m) for m in skip if m in M.parts}
    if near is not None: M.parts['zz'] = [(t, np.tile([0., 1, 0], (3, 1)), np.zeros((3, 2)), np.ones(3), t.mean(0), 1.) for t in np.asarray(near, float)]
    M.bake(rays or (26 if not LO else 10), dist, None, floor); M.parts.pop('zz', None); M.ao.pop('zz', None)
    for m, q in hide.items(): M.parts[m] = q; M.ao[m] = np.ones((len(q), 3))
