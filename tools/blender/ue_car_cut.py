"""Cutting a car's skin into panels, panes and printed glass edges: shared by all the Unreal cars and their light versions."""
from ue_car_parts import *
import hashlib, inspect, pickle
G_, R_ = .0021, .0028  # half a shut line; radius of the rolled edge
shell = ((.004, .024), (.016, .030), (.024, .085))  # a door is a box: its edge goes on (inset, depth) to the inner sheet
def mirror(e):
    def f(P): d, t, n = e(P * (-1, 1, 1)); return d, t * (-1, 1, 1), n * (-1, 1, 1)
    return f
class Cutter:
    """take: a region of the skin as a mesh; panel: pressed sheet with rolled edges; pane: glass; frit: the black print round it"""
    def __init__(s, F, C, base, dens=1., web=None): s.F, s.C, s.dens, s.web = F, C, dens, web; s.V, s.T = base; s.ctr = s.V[s.T].mean(1); s.lo = bool(web and web.get('lo'))
    def take(s, e, box, off=G_ + R_, k=1, amin=4e-4):
        lo, hi = np.array(box, float); m = ((s.ctr > lo) & (s.ctr < hi)).all(1)
        if not m.any(): return []
        v, t = compact(s.V, s.T[m]); return biggest(*cut(v, t, e, s.F, off), k=k, amin=amin)
    def panel(s, name, mat, e, box, n, fl=.018, r=R_, rows=2, tol=3.5e-4, gap=G_, k=1, two=False, long=.09, out=0., keep=False, fine=1.):
        """fl how deep the edge folds in; out how far the piece stands proud of the skin; keep: also on the phone; fine: smaller steps in the light versions"""
        web, F, lo = s.web, s.F, s.lo; big = mat == 'paint' or out > 0 or keep
        if lo and not big: return
        if web: r, rows, fl = max(r, .0035), 1, min(fl, .010) * big * (not lo)
        for v, t in s.take(e, box, (.001 if box[0][0] == -2 else -.004) if lo else gap + r, k):
            v, t = (even(v, t, F, web['tol'] * (1 if lo else fine), web['step'] * fine * ((.8 if lo else .62) if name == 'boot' else 1 if n > 1000 or lo else .7), web['bend'] * (1 if lo else min(fine, 1.5)), web['least'], name == 'boot' and not lo) if big else fewer(v, t, F, n * .1, 3e-3, .3)) if web else fewer(v, t, F, n * s.dens, tol, long); g = roll(v, t, F, e, r, rows, fl, shell if name[:4] == 'door' and n > 1000 and not web else ())
            if out: g.V = g.V + unit(grad(F, g.V)) * out
            (s.C.both if two else s.C.add)(name, mat, g)
    def pane(s, name, e, box, n, h=.0042, gap=G_, two=False, mat='glass'):
        web, F, lo = s.web, s.F, s.lo
        for v, t in s.take(e, box, -.008 if lo else gap): v, t = even(v, t, F, web['tol'], web['step'] * 1.6, web['bend'], web['least']) if web else fewer(v, t, F, n * s.dens, 2.5e-4, .08); m = unit(grad(F, v)); g = Geo(v - m * .004 * lo, t, m) if web else thick(v, t, F, h); (s.C.both if two else s.C.add)(name, mat, g)
        return v, t
    def frit(s, name, e, box, w, dep, n, two=False):  # the printed black edge on the inside of the glass
        if s.lo: return
        web, F, C = s.web, s.F, s.C
        for v, t in s.take(All(e, Not(Grow(e, -w)), rad=.001), box, .0002, 2): v, t = fewer(v, t, F, n * s.dens * (.12 if web else 1), 3e-3 if web else 4e-4, .3 if web else .08); m = unit(grad(F, v)); g = Geo(v - m * .003, t, m) if web else join([Geo(v - m * dep, t, m), Geo(v - m * (dep + .0004), t[:, ::-1], -m)]); (C.both if two else C.add)(name, 'frit', g)
        if web or w < .02: return
        for v, t in s.take(Grow(e, -w), box, 0.):  # the dots that thin out towards the clear glass
            v, t = fewer(v, t, F, n * s.dens, 3e-4, .05)
            for L in loops(t): p = v[L]; o = Grow(e, -w)(p)[1]; l = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]; l = l / l[-1] * round(l[-1] / .020); k = np.r_[np.arange(len(L)), 0]; R = [onto(F, p - o * a, 2) for a in (0, .008, .016)]; M_ = [unit(grad(F, q)) for q in R]; m = len(k); C.add(name, 'frit_dots', Geo(np.concatenate([(q - n_ * dep)[k] for q, n_ in zip(R, M_)]), quads(3, m, flip=True), np.concatenate([n_[k] for n_ in M_]), np.concatenate([np.c_[l, np.full(m, b)] for b in (1., .5, 0.)])))
def panels(s, C, Q, base, skins, src, dens=1., web=None):
    """the cut skin; kept on disk until its recipe changes"""
    here = os.path.dirname(os.path.abspath(__file__)); h = hashlib.md5(b''.join(open(f'{here}/{f}.py', 'rb').read() for f in ('ue_car_lib', 'ue_car_cut')) + ''.join(inspect.getsource(f) for f in (skins, *src, *type(s).__mro__[:-1])).encode() + repr((s.name, dens, web)).encode()).hexdigest()[:12]; f = f'{WORK}/{s.name}_{h}.pkl'
    if os.path.exists(f): C.parts, lens = pickle.load(open(f, 'rb'))
    else:
        import glob; [os.remove(q) for q in glob.glob(f'{WORK}/{s.name}_????????????.pkl')]; lens = skins(s, C, Q, base, dens, web); pickle.dump((C.parts, lens), open(f, 'wb'))
    return lens
