"""What the taller cars share with the sedan: its cabin, doors' inner sides and small parts, seen through a shifted view of their own skin."""
from ue_car_cut import *
from ue_car_lib import _rbox
class Lifted:
    """the skin of a taller, wider car in the sedan's coordinates: P there = P here * (k, 1, 1) + (0, dy, 0)"""
    def __init__(s, F, dy, k=1.): s.F, s.k, s.d = F, np.array([k, 1., 1.]), np.array([0, dy, 0.]); s.R = F.R - dy; s.AX, s.ARCH, s.END = F.AX, F.ARCH, F.END; s.ROOFB, s.PILB, s.POST, s.BELT, s.HEAD = F.ROOFB, F.PILB, F.POST, F.BELT, F.HEAD
    def to(s, P): return P * s.k + s.d
    def __call__(s, P): return s.F(s.to(P))
    def __getattr__(s, n):
        if n in ('low', 'cab', 'pane', 'roof', 'zz', 'side', 'lid', 'rho'): f = getattr(s.F, n); return lambda P, *a: f(s.to(P), *a)
        raise AttributeError(n)
class LE:
    """a region of the skin in those coordinates"""
    def __init__(s, e, L): s.e, s.L = e, L
    def __call__(s, P): return s.e(s.L.to(P))
class Up:
    """collects parts made in the sedan's coordinates and puts them where they belong"""
    def __init__(s, C, L): s.C, s.L = C, L
    def add(s, n, mat, g, **k):
        if g is not None and len(g.T): g = g.copy(); g.V = s.L.to(g.V); s.C.add(n, mat, g, **k)
        return g
    def both(s, n, mat, g, **k): s.add(n % 'l' if '%' in n else n, mat, g, **k); s.add(n % 'r' if '%' in n else n, mat, g.copy().mirror(), **k)
def lifted(s, C, Q, K):
    """(skin, collector, regions, take) for the sedan's part makers"""
    L = Lifted(s, *s.LIFT); V = K.V.copy(); V = (V - L.d) / L.k; K2 = Cutter(L, None, (V, K.T)); return L, Up(C, L), {k: LE(e, L) for k, e in Q.items() if k != '_'}, K2.take
def aperture(C, K, e, box, S=((0, .020), (0, .032), (-.012, .058), (-.034, .062), (-.034, .092)), name='body', mat='paint'):
    """the pressed frame round an opening that has a lid of its own, with its rubber seal"""
    for v, t in K.take(e, box, -.004):
        v, t = thin_edges(v, t, 8e-4, .07)
        for L in loops(t):
            p = v[L]; _, o, m = e(p); C.add(name, mat, grid(np.array([p + o * a - m * b for a, b in S]), cv=True, ang=35)); a, b = S[-2]; a += .012; C.add(name, 'rubber', grid(np.array([p + o * (a + x) - m * (b + y) for x, y in ((.006, .001), (.002, -.010), (-.008, -.010), (-.012, .002))]), cv=True, ang=80))
def pivots(C, P):
    """hinges: name -> place, or (place, parent)"""
    for n, p in P.items():
        p, par = p if isinstance(p[0], (tuple, list)) else (p, None)
        for sd, sg in ((('l', 1), ('r', -1)) if '%' in n else (('', 1),)):
            k = n % sd if '%' in n else n
            if k not in C.parts: continue
            C.parts[k]['pivot'] = np.array(p, float) * (sg, 1, 1)
            if par: C.parts[k]['parent'] = par % sd if '%' in par else par
def at_skin(s, y, e, u, d=0.):
    """(point, frame) on a line round the end of the car"""
    P = along(s, (lambda q: np.full(np.shape(q), y)) if not callable(y) else y, e, [u, u + .003], d); return P[0], frame(nrm(s, P[:1])[0])
def loop_line(s, tt, tb, e, a, b, d, r, inset=.017, n=24):
    """a closed tube inside a lamp: along the top, down, back along the bottom"""
    T = lambda k: lambda u: tt(u) - inset - (tt(u) - tb(u) - 2 * inset) * k; u = np.linspace(a, b, n); q = np.linspace(0, 1, 7); up = lambda x: np.array([along(s, T(k), e, [x], d)[0] for k in q]); return join([tube(along(s, T(0), e, u, d), r, 8), tube(along(s, T(1), e, u, d), r, 8), tube(up(a), r, 8), tube(up(b), r, 8)])
def fit_plate(s, C, name, y, e, off, sink=0.):
    """number plate standing upright on the skin at height y; sink > 0: in a recess"""
    P = end_pt(s, np.zeros(2), np.array([y, y + .02]), e); n = nrm(s, P[:1])[0]; tl = np.arctan2(n[1], e * n[2]); base = P[0] - n * sink; R = (Ry(PI) if e < 0 else np.eye(3)) @ Rx(-tl)
    if sink: C.add(name, 'trim', plate(rrect(.44, .20, .03, 6), .002, 0).move(base, R)); C.add(name, 'trim', rbox(base + n * .010 + (0, .083, 0), (.20, .012, .020), .003)); [C.add(name, 'lamp_led', rbox(base + n * .012 + (x, .0765, 0), (.03, .003, .010), .001)) for x in (-.06, .06)]
    number_plate(C, name, base + n * off, tl if e < 0 else tl, e < 0, e < 0)
def sensors(s, C, e, xs, y, mat='paint'):
    for x in xs: p = end_pt(s, np.array([x, x]), np.array([y, y]), e); R = frame(nrm(s, p[:1])[0]); C.both('body', mat, lathe([(.0090, -.003), (.0090, .0004), (.0084, .0010), (.0001, .0012)], 20).move(R=Rx(PI / 2)).move(p[0], R)); C.both('body', 'gloss', lathe([(.0106, -.002), (.0106, .0002), (.0090, .0004)], 20).move(R=Rx(PI / 2)).move(p[0], R))
def sheets(s, C, mat, e, x0, x1, ys, depth, w=.010, h=.0032, n=25, tilt=0., taper=0.):
    """slats across an opening of the nose, `depth` behind the skin"""
    for y in ys: a = taper * (y - ys[0]); x = np.linspace(x0 - a, x1 + a, n); P = end_pt(s, x, np.full(n, y), e); C.add('body', mat, tube(P - (0, 0, e * depth), 1, 8, sq=(w, h)))
def main(make, src):
    """[out.blend | out.glb]"""
    import time; from ue_car_out import to_blend, to_glb, finish, PICS
    k = 'plate_' + src[-1]; PICS['plate'] = (k + '_c.jpg', k + '_n.png', None, 1)
    t0 = time.time(); C, s = make(); print('built', round(time.time() - t0, 1), sum(C.tris().values()), C.tris(), flush=True); finish(s, C); out = sys.argv[1] if len(sys.argv) > 1 else f'{WORK}/{src}.blend'; (to_glb if out.endswith('.glb') else to_blend)(C, out); print('saved', round(time.time() - t0, 1))
