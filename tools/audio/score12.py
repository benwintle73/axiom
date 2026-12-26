"""Chapter 12, music. Drums without a tune while there is a beach to cross. One held string for a promise. When the big one walks, its step is the drum, so nothing here may be one. G, mostly, and what it leans on."""
from score8 import *; from skerrow import *
BCH = room12('beach', 3); RDG = room12('ridge', 3); CUT = room12('cut', 3); HGH = room12('high', 3)
def m12(x, wet=.4, pk=.8, ir=None, **k): return master(x + cconv(x, BCH if ir is None else ir) * wet * .6 + cconv(x, HALL) * wet * .6, pk, **k)
def hide(r, f=54, tau=.22, hard=.8): n = N(1.4); return sat(sweep(n, f * 1.8, f, .03) * env(n, .001, tau) * 1.5 + modal(n, [f * 2.2, f * 3.7], [tau * .4, tau * .22], [.3, .16], r) + bp(noise(n, r), 260, 2600, 1) * env(n, .0005, .014) * hard, 1.7)
# ---------------------------------------------------------------- layers
def beach12():
    """8 bars. Four people with drums who cannot see each other. No tune"""
    r = rng('m beach12'); w = np.zeros((L8, 2)); o = np.zeros((L8, 2))
    for b in range(8):
        [cadd(w, st(hide(r, 48, .26)), N((b * 4 + q) * BEAT) + r.integers(0, 300), g) for q, g in ((0, 1.), (.75, .5), (2, .8), (3.25 if b % 2 else 3.5, .6))]
        [cadd(w, pan(hide(r, 92, .11, 1.5), -.5), N((b * 4 + q * .25) * BEAT) + r.integers(0, 400), g * .5) for q, g in enumerate((0, 0, .5, .3, .9, 0, .4, 0, 0, .5, .7, .3, .9, 0, .5, .4)) if g and (b + q) % 7]
        [cadd(w, pan(tick(r, 3800, .012), .55), N((b * 4 + q * .5) * BEAT) + r.integers(0, 300), .16) for q in range(8) if (q + b) % 3]; b % 2 and cadd(w, pan(iron(r, 240, .2), .4), N((b * 4 + 3) * BEAT), .16)
    pad7(o, (19, 31), 0, 8 * BAR + 2, r, .20, 300, 3., 3.); return m12(o + w, .3, .84, None, thr=-15, ratio=2.6)
def walk12():
    """16 bars. For something that takes one step in two seconds and thinks about each. Long bows, no drum: it brings its own"""
    r = rng('m walk12'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((31, 43, 50), (34, 41, 50), (27, 39, 46), (29, 41, 48))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3., r, .26, 520, 2.6, 3.); cadd(o, bowed(C[b][1], 4 * BAR + 1, r, 2.4, 3., .16), N(b * 4 * BAR))
    for beat, m, v in ((2, 62, .4), (6, 65, .36), (8, 67, .42), (13, 65, .34), (18, 62, .4), (24, 60, .38), (34, 58, .4), (38, 62, .36), (41, 63, .42), (50, 60, .38), (54, 62, .36), (57, 57, .4)): cadd(w, pan(damp(m, r, v), .1), N(beat * BEAT) + r.integers(0, 1200), .4)
    return m12(o + w, .45, .8, HGH)
def wall12m():
    """8 bars, and the brass comes in"""
    r = rng('m wall12'); o = np.zeros((L8, 2)); e = clfo(L8, (2, 3, 5), r, .72, 1)[:, None]
    for b, c in enumerate(((31, 43, 50), (32, 44, 51), (34, 46, 53), (36, 43, 55))):
        pad7(o, c, b * 2 * BAR, 2 * BAR + 2., r, .24, 760, 1.2, 1.8); [cadd(o, brass(m, 2 * BAR + .4, r, .9, 1.2, 900 + 160 * b), N(b * 2 * BAR), .20) for m in c[1:]]; cadd(o, brass(c[2] + 7, BAR + .4, r, .5, 1., 1300), N((b * 2 + 1) * BAR), .13)
        [cadd(o, bowed(c[0] + 12, .4, r, .03, .24, .22 if q % 4 == 0 else .11), N(b * 2 * BAR + q * .5 * BEAT)) for q in range(16)]
    return m12(o * e, .45, .86, BCH, thr=-15, ratio=2.4)
def ridge12():
    """8 bars. Uphill, all of them, with a door held out in front"""
    r = rng('m ridge12'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); e = clfo(L8, (3, 5, 8), r, .35, 1)[:, None]
    for b in range(8):
        [cadd(w, st(boom(r, 43 if b % 4 < 3 else 39, .2, .7)), N((b * 4 + q) * BEAT), g * .8) for q, g in ((0, 1.), (1.5, .6), (2.5, .85))]; [cadd(w, pan(hide(r, 104, .10, 1.6), .3 if q % 2 else -.4), N((b * 4 + q * .5) * BEAT), .5 if q in (2, 6) else .2) for q in range(8)]
        [cadd(o, bowed((31, 31, 34, 29)[b // 2] + 12 + (0, 0, 7, 0)[q % 4], .28, r, .02, .2, .27 if q % 4 == 0 else .15), N((b * 4 + q * .25) * BEAT)) for q in range(16)]; b % 2 and cadd(w, pan(iron(r, 300, .18), -.4), N((b * 4 + 3) * BEAT), .2)
    for b, c in enumerate(((31, 43, 50), (31, 43, 51), (34, 41, 50), (29, 41, 48))): pad7(o, c, b * 2 * BAR, 2 * BAR + 2., r, .24, 820, 1., 1.6); [cadd(o, brass(m, 1.7 * BAR, r, .3, 1., 1200), N(b * 2 * BAR), .16) for m in c[1:]]
    return m12(o * e + w, .35, .86, RDG, thr=-15, ratio=2.6)
def gate12():
    """8 bars. Six feet wide. It does not give any ground and it does not gain any"""
    r = rng('m gate12'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2))
    for b in range(8): [cadd(w, st(hide(r, 46, .3)), N((b * 4 + q) * BEAT), g) for q, g in ((0, 1.), (1, .7), (2, .9), (3, .7), (3.5, .4))]; [cadd(o, bowed((43, 44)[b % 4 == 3], .3, r, .02, .2, .24 if q % 3 == 0 else .13), N((b * 4 + q * .25) * BEAT)) for q in range(16)]; cadd(w, pan(iron(r, 190 + 20 * (b % 3), .3), (-1) ** b * .5), N((b * 4 + 2) * BEAT), .15)
    for b, c in enumerate(((31, 43, 50), (32, 44, 51), (31, 43, 50), (30, 42, 49))): pad7(o, c, b * 2 * BAR, 2 * BAR + 2., r, .26, 640, 1., 1.6)
    return m12(o + w, .4, .84, CUT, thr=-15, ratio=2.6)
def ninety12():
    """8 bars. Nothing but a pulse, for counting to. Under it, one string that does not change its mind"""
    r = rng('m ninety12'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); pad7(o, (43, 55), 0, 8 * BAR + 3, r, .12, 460, 4., 4.); [cadd(w, st(beat2(r, 46, .14)), N(q * 2 * BEAT), .34) for q in range(16)]; return m12(o + w, .4, .72, CUT)
# ---------------------------------------------------------------- scenes and signs
def beat2(r, m, tau): n = N(1.2); return sweep(n, HZ(m) * 1.3, HZ(m), .03) * env(n, .004, tau) + lp(noise(n, r), 260, 1) * env(n, .003, .03) * .5
HZ = lambda m: 440 * 2 ** ((m - 69) / 12)
def s12(name, *a, **k): return st8(name + '_12', *a, **k)
def open12(i=0):
    """14 s: a black sea, a halyard, one low string"""
    r, n, o = new('open12', 14.4); m = N(14.4); w = np.zeros((len(o), 2)); w[:m] += b_boat12()[:m] * np.clip(T(m) / 2., 0, 1)[:, None] * .8; pad7(o, (31, 43), 1., 13., r, .24, 340, 5., 5.); [cadd(o, damp(q, r, .4), N(a), .4) for a, q in ((6., 62), (7.4, 67), (9.2, 65))]; return play3(o + w, n, .4, 1.6)
def stage12(i=0): return s12('stage', 5., [(0, (31, 43), 4.4, .22)], [(0, 55, .5), (BEAT, 62, .5), (2 * BEAT, 58, .45)], fade=2.)
def safe12(i=0): return s12('safe', 5.4, [(0, (43, 50, 59), 4.8, .22)], [(0, 62, .5), (.34, 67, .45), (.68, 71, .5)], fade=2.)
def cello12(i=0):
    """28 s. One held string. It changes bow twice, and its mind not at all"""
    r, n, o = new('cello12', 28.); [cadd(o, bowed(43, 10.6, r, 1.6, 2.2, .7), N(a)) for a in (0, 8.6, 17.)]; cadd(o, bowed(50, 12., r, 4., 4., .16), N(9.)); cadd(o, bowed(46, 9., r, 3.4, 4., .18), N(17.4)); return play3(o, n, .8, 6.)
def lost_s(i=0): return s12('lost', 14., [(0, (30, 31), 5., .24), (3.2, (27, 39, 46), 10., .26)], [(4., 58, .4), (5.8, 55, .36)], (24, .9), fade=6.)
def out_s(i=0): return s12('out', 6., [(0, (31, 43, 50), 5.4, .24)], [(.1, 62, .45), (.5, 58, .4)], (31, .6), fade=2.6)
def birds_s(i=0): return s12('birds', 15., [(0, (43, 50, 59), 8., .18), (6.4, (36, 48, 55, 64), 8., .18)], [(.8, 74, .4), (1.3, 79, .38), (1.8, 78, .36), (3.8, 74, .38), (7., 76, .4), (7.5, 79, .36), (9.6, 74, .36)], None, [(5., 86)], 6., 900)
def foot_s(i=0): return s12('foot', 9., [(0, (31, 38, 44), 8., .28), (1., (67, 68), 6., .06)], [(4.4, 62, .3)], fade=4.)
def cracks_s(i=0): return s12('cracks', 8., [(0, (24, 36, 43), 7.4, .32)], [(1.6, 55, .4)], (24, .9), fade=3.6)
def flew_s(i=0):
    """14 s. It can fly"""
    return s12('flew', 14., [(0, (43, 55, 62), 5., .2), (3.4, (36, 48, 55, 64), 5.4, .22), (7.4, (38, 50, 57, 66), 6.4, .22)], [(.4, 74, .5), (1., 79, .5), (1.6, 83, .5), (3.6, 81, .46), (4.6, 79, .46), (7.6, 78, .46), (8.8, 81, .42)], None, [(3.4, 91)], 5., 1300)
def fall_s(i=0): return s12('fall', 17., [(0, (19, 31, 43), 8., .34), (6.4, (31, 43, 50, 59), 10., .28)], [(6.6, 62, .5), (7.6, 67, .5), (9.6, 71, .46)], (19, 1.), fade=6., br=900)
def stand_s(i=0): return s12('stand', 13., [(0, (36, 43, 52), 6., .2), (5., (31, 43, 50, 59), 8., .2)], [(1., 67, .4), (2.6, 64, .4), (5.4, 62, .4), (7.4, 59, .36)], fade=6.)
def sit_s(i=0): return s12('sit', 7., [(0, (43, 50, 60), 6., .16)], [(.2, 67, .36), (.8, 72, .34)], None, [(1.6, 84)], 3.)
def lull_s(i=0): return s12('lull', 18., [(0, (34, 46, 53), 9., .18), (7., (31, 43, 50), 10., .18)], [(1.4, 62, .36), (4., 65, .34), (8.4, 58, .36)], fade=8.)
def ask_s(i=0): return s12('ask', 18., [(0, (39, 46, 55), 8.6, .16), (7., (36, 43, 51), 10., .16)], [(1., 67, .34), (2.2, 75, .32), (3.4, 74, .32), (5., 69, .34), (9., 63, .3)], fade=8.)      # Echo's four: somebody is being asked
def gone_s(i=0): return s12('gone', 20., [(0, (24, 36), 12., .28), (5., (31, 43, 50), 14., .18)], [(6., 67, .32), (8.4, 62, .3), (12., 58, .28)], (24, .6), fade=9.)
def half_s(i=0): return s12('half', 14., [(0, (36, 43, 51), 13., .18)], [(1., 67, .34), (2.8, 63, .32), (5.6, 60, .32)], None, [(8., 79)], 6.)
def home_s(i=0): return s12('home', 15., [(0, (36, 48, 55, 64), 6., .2), (4.8, (43, 50, 59, 67), 10., .2)], [(.3, 72, .46), (.8, 76, .46), (1.3, 79, .46), (3.2, 76, .4), (5., 74, .44), (6.4, 71, .4), (8., 67, .4)], None, [(5., 91)], 7., 1200)
def names_s(i=0): return s12('names', 24., [(0, (31, 43), 12., .20), (9., (27, 39, 46), 14., .20)], [(3., 58, .34), (7., 57, .3), (11., 55, .32)], (31, .5), fade=11.)
def end12(i=0): return s12('end', 14., [(0, (31, 43, 50, 58), 13., .24)], [(.8, 62, .42), (2.2, 67, .4), (3.6, 65, .4), (5.4, 62, .4), (8.4, 58, .36)], fade=6.)
