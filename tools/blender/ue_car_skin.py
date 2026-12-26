"""The bodies of the Unreal cars as smooth fields: < 0 inside, 0 on the skin. One class, one set of lines per car."""
from ue_car_lib import *
class Skin:
    """every line is a list of (z, value) control points unless said otherwise"""
    name = 'car_a'; R = .345; AX = (1.42, -1.40); ARCH = .385; CYC = .55; ZF, ZR = 1.90, -1.90; HALF = (.93, .40)
    WID = [(-2.45, .74), (-2.2, .845), (-1.95, .925), (-1.6, .955), (-1.3, .948), (-.8, .928), (-.2, .922), (.4, .924), (1.0, .935), (1.42, .952), (1.75, .940), (2.0, .895), (2.2, .815), (2.45, .70)]
    CREASE = [(-2.4, .835), (-1.6, .800), (-.8, .755), (0, .720), (.9, .705), (1.6, .700), (2.4, .68)]
    LOW = [(-.6, -.07), (0, 0), (.12, .016), (.28, .026), (.46, .046), (.60, .052), (.74, .038), (.86, .024), (.97, .035), (1.1, .10), (1.3, .2)]  # share of the way down to the sill -> tucked in by
    TOP = [(-2.6, 1.030), (-2.25, 1.026), (-1.95, 1.004), (-1.6, .985), (-1.2, .960), (-.6, .932), (.1, .918), (.7, .916), (1.1, .910), (1.45, .893), (1.8, .862), (2.05, .824), (2.22, .782), (2.5, .69)]; CROWN = .085
    CREST = (.016, .74, .13, 1.40, .55); CREST_R = (.010, .74, .14, -1.45, .5)
    NOSE = [(0, 2.02), (.12, 2.13), (.20, 2.195), (.30, 2.240), (.40, 2.252), (.50, 2.252), (.555, 2.248), (.575, 2.240), (.60, 2.234), (.68, 2.222), (.76, 2.196), (.84, 2.14), (1.05, 1.95)]; NS = (.045, .20)
    TAIL = [(0, -1.98), (.12, -2.08), (.22, -2.17), (.34, -2.228), (.46, -2.243), (.53, -2.245), (.565, -2.243), (.585, -2.236), (.60, -2.208), (.66, -2.196), (.72, -2.192), (.81, -2.194), (.92, -2.218), (1.01, -2.238), (1.2, -2.25)]; TS = (.035, .13)
    FLOOR = [(-2.5, .32), (-2.1, .20), (-1.7, .165), (0, .160), (1.7, .165), (2.1, .185), (2.5, .27)]
    ROOF = [(-2.7, .40), (-2.2, .735), (-1.8, .990), (-1.45, 1.178), (-1.08, 1.300), (-.7, 1.344), (-.3, 1.352), (.10, 1.340), (.44, 1.274), (.78, 1.115), (1.18, .900), (1.7, .63), (2.3, .33)]; SWEEP = (.17, -.12); RCROWN = .085
    CAB = [(-2.5, .44), (-2.0, .58), (-1.5, .72), (-1.0, .800), (-.5, .832), (.2, .838), (.8, .815), (1.3, .755), (2.0, .62)]; TUMBLE = (.40, .30, .87)
    KC = (.0022, .008); KN = .10; KS, KE, KR, KF = .075, .19, .035, .06  # bonnet to nose; fillets: shoulder, corners of the ends, tail edge, floor
    SILL = .185; END = (2.25, 2.25)  # height of the sill below the crease test; how far the ends reach
    TW, HUBX, LIN = .235, .8255, (.52, .902); WHEEL = {}  # tyre width, middle of the tyre, inner and outer side of the wheel house, style of the rim
    ROOFB = ((-1, 1, -1.4), (1, 1.5, .7)); PILB = ((0, .8, -2.0), (1.2, 1.5, 1.4)); POST, BELT = 1.262, 1.105; HEAD = .34  # where the lining looks for the roof and the pillars; top of the middle post, belt guide, front edge of the roof lining
    KG, KB = .10, (.022, .11)  # greenhouse edge; greenhouse to body, sides and rear pillar
    def __init__(s): s.w, s.c, s.lo, s.t, s.n, s.tl, s.fl, s.rf, s.cb = [Crv(q) for q in (s.WID, s.CREASE, s.LOW, s.TOP, s.NOSE, s.TAIL, s.FLOOR, s.ROOF, s.CAB)]
    def rho(s, P, a): return np.hypot(P[:, 2] - s.AX[a], P[:, 1] - s.R)
    def side(s, P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; yc = s.c(z); u = y - yc; up = np.where(u > 0, .21 * u + .50 * u * u, .21 * u); q = -u / np.maximum(yc - s.SILL, .1); lo = s.lo(q)
        # the crease is crisp over the rear haunch and softens towards the nose
        k = s.KC[0] + s.KC[1] * sstep(-.2, 1.5, z); inw = smax(up, lo, k); fl = 0
        for a in (0, 1): r = s.rho(P, a); fl = fl + .017 * (1 - sstep(s.ARCH + .012, s.ARCH + .20, r))
        return (x - (s.w(z) - inw + fl)) / np.sqrt(1 + s.w.slope(z) ** 2)
    def lid(s, P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; ax = np.abs(x); h = s.t(z) - s.CROWN * x * x
        for a, x0, sx, z0, sz in (s.CREST, s.CREST_R): h = h + a * np.exp(-((ax - x0) / sx) ** 2 - ((z - z0) / sz) ** 2)
        return (y - h) / np.sqrt(1 + s.t.slope(z) ** 2)
    def nose(s, P): x, y, z = P[:, 0] / .85, P[:, 1], P[:, 2]; return (z - s.n(y) + s.NS[0] * x * x + s.NS[1] * x ** 4) / np.sqrt(1 + s.n.slope(y) ** 2 + (2 * s.NS[0] * x + 4 * s.NS[1] * x ** 3) ** 2 / .72)
    def tail(s, P): x, y, z = P[:, 0] / .85, P[:, 1], P[:, 2]; return (s.tl(y) - z + s.TS[0] * x * x + s.TS[1] * x ** 4) / np.sqrt(1 + s.tl.slope(y) ** 2 + (2 * s.TS[0] * x + 4 * s.TS[1] * x ** 3) ** 2 / .72)
    def under(s, P): return s.fl(P[:, 2]) - P[:, 1]
    def low(s, P): a = smax(s.side(P), s.lid(P), s.KS); a = smax(a, s.nose(P), s.KN + (s.KE - s.KN) * sstep(.40, .80, np.abs(P[:, 0]))); a = np.where(P[:, 2] < 0, smax(smax(s.side(P), s.tail(P), s.KE * .8), s.lid(P), s.KR + (s.KS - s.KR) * sstep(-2.15, -1.7, P[:, 2])), a); return smax(a, s.under(P), s.KF)
    def zz(s, P): x, z = P[:, 0], P[:, 2]; q = (x / .65) ** 2; return z + q * (s.SWEEP[0] * sstep(-.3, .75, z) + s.SWEEP[1] * sstep(-.5, -1.4, z))
    def roof(s, P): z = s.zz(P); return (P[:, 1] - s.rf(z) + s.RCROWN * P[:, 0] ** 2) / np.sqrt(1 + s.rf.slope(z) ** 2)
    def pane(s, P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; d = y - s.TUMBLE[2]; e = np.exp(np.minimum(d, 0) / .05); in_ = np.where(d > 0, s.TUMBLE[0] * d + s.TUMBLE[1] * d * d, s.TUMBLE[0] * .05 * (e - 1)); return (x - s.cb(z) + in_) / np.sqrt(1 + s.cb.slope(z) ** 2 + np.where(d > 0, s.TUMBLE[0] + 2 * s.TUMBLE[1] * d, s.TUMBLE[0] * e) ** 2)
    def cab(s, P): return smax(smax(s.roof(P), s.pane(P), s.KG), s.t(P[:, 2]) - .14 + .4 * (sstep(-1.80, -2.15, P[:, 2]) + sstep(1.35, 1.8, P[:, 2])) - P[:, 1], .02)
    def kb(s, P): return s.KB[0] + (s.KB[1] - s.KB[0]) * sstep(-.95, -1.55, P[:, 2])
    def __call__(s, P): return smin(s.low(P), s.cab(P), s.kb(P))
    def folds(s):
        """the lines along which the body bends: a light mesh gets its points on them"""
        lid = s.lid; f = [(lambda P: s.nose(P) - lid(P), s.KN, 1), (lambda P: s.tail(P) - lid(P), s.KR, -1), (lambda P: s.side(P) - lid(P), s.KS, 0), (lambda P: P[:, 1] - s.c(P[:, 2]), .10, 0), (lambda P: s.roof(P) - s.pane(P), s.KG, 0)]
        return f
    def mesh(s, step=.0085): return base_grid(s, s.CYC, s.ZF, s.ZR, s.HALF, s.name, step)
