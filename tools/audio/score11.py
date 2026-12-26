"""Chapter 11, music. One tune, ours, that a whole city hears at five; one of its notes is wrong on purpose, and people live by which way it is wrong. Around it: plucked strings, skins, and one block of wood. The drums are three players, each in a loop of its own, so that the game can take one away."""
from score8 import *; from tokyo import *
LNE = room11('lane', 3); SQR = room11('square', 3); STW = room11('street', 3); MST = room11('mast', 3); PAP = room11('paper', 3); HZ = lambda m: 440 * 2 ** ((m - 69) / 12)
def m11(x, wet=.4, pk=.8, ir=None, **k): return master(x + cconv(x, SQR if ir is None else ir) * wet * .6 + cconv(x, HALL) * wet * .6, pk, **k)
def pluck(m, r, v=.6, sec=3.2, dark=1.):
    """a silk string, plucked near the bridge, on a long wooden box"""
    n = N(sec); t = T(n); f = HZ(m) * (1 + .006 * v * np.exp(-t / .05)); p = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(k * p * (1 + .00012 * k * k)) * np.exp(-t * (1.1 + .55 * k * dark) * (.7 + HZ(m) / 500)) * np.abs(np.sin(np.pi * k * .17)) / k ** .85 for k in range(1, 15)); return norm(y * np.clip(t / .0012, 0, 1) + clack(n, 1500, r, 0, .006, 7) * .25 * v + body(n, r, 190, .03) * .3) * v * np.clip((sec - t) / .3, 0, 1)
def skin(r, f=62, tau=.24, hard=1.): n = N(1.6); return sat(sweep(n, f * 1.9, f, .035) * env(n, .001, tau) * 1.5 + modal(n, [f * 2.3, f * 3.6], [tau * .4, tau * .25], [.3, .16], r) + bp(noise(n, r), 300, 3200, 1) * env(n, .0005, .012) * hard, 1.7)
def rim(r): n = N(.35); return clack(n, 1050, r, 0, .014, 9) + modal(n, [780, 1330], [.03, .02], [.6, .3], r)
def wood(r, f=700): n = N(.5); return modal(n, [f, f * 2.6, f * 4.2], [.045, .02, .01], [1, .5, .25], r) + clack(n, f * 2.4, r, 0, .004, 7) * .6
def breathpipe(m, sec, r, v=.5): n = N(sec); t = T(n); vib = 1 + .008 * np.sin(2 * np.pi * 4.6 * t) * np.clip((t - .5) / .8, 0, 1) - .03 * np.exp(-t / .07); p = 2 * np.pi * np.cumsum(HZ(m) * vib) / SR; e = swell(n, .18, .5); return ((np.sin(p) + .3 * np.sin(2 * p) + .12 * np.sin(3 * p)) * e + bp(noise(n, r), HZ(m) * .9, HZ(m) * 2.4, 1) * e * .7) * v
# ---------------------------------------------------------------- the five o'clock song
TUNE = ((0, 69, 1), (1, 71, 1), (2, 74, 2), (4, 71, 1), (5, 69, 1), (6, 66, 2), (8, 64, 1), (9, 66, 1), (10, 69, 1.5), (11.5, 71, .5), (12, 69, 4), (16, 74, 1), (17, 74, 1), (18, 75, 1), (19, 78, 1), (20, 78, 1), (21, 76, 1), (22, 76, 2), (24, 74, 1), (25, 71, 1), (26, 69, 1), (27, 66, 1), (28, 64, 1.5), (29.5, 66, .5), (30, 62, 4))
BEAT5 = .505     # so that the flat one sounds just before he says so
def tuned(r, beat=BEAT5):
    """one loudspeaker's worth: a music-box organ from a tape that has been played nine thousand times"""
    n = N(34 * beat + 4.5); y = np.zeros(n + N(4)); t = T(len(y))
    for k, (b, m, d) in enumerate(TUNE):
        a = N(.05 + b * beat); L = N(d * beat + 1.8); u = T(L); f = HZ(m); v = (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * 2 * f * u) + .22 * np.sin(2 * np.pi * 3.01 * f * u) * np.exp(-u / .3) + .3 * np.sin(2 * np.pi * 4 * f * u) * np.exp(-u / .5)) * np.exp(-u / (.55 + .25 * d)) * np.clip(u / .006, 0, 1); y[a:a + L] += v
        if b % 4 == 0: q = N(2.6); u = T(q); y[a:a + q] += sum(np.sin(2 * np.pi * HZ(c) * u) for c in ((50, 57), (47, 54), (43, 50), (45, 52))[int(b // 4) % 4]) * np.exp(-u / 1.) * .3
    y = np.interp(t + .0010 * np.sin(2 * np.pi * .6 * t) + .00016 * np.sin(2 * np.pi * 6.3 * t), t, y)[:n]; return bp(sat(peak(y, 1500, 4, 1) * .8, 1.6), 320, 3400, 1)
def chime5(i=0):
    """from all over the city, half a beat apart. The nearest is on the bathhouse chimney"""
    r = rng('chime5'); y = norm(tuned(r)); n = len(y); o = st(y) * .62
    for a, g, p, f in ((.16, .40, -.7, 2600), (.29, .34, .8, 2100), (.52, .26, -.3, 1600), (.83, .20, .5, 1200), (1.24, .15, -.9, 950), (1.7, .11, .2, 800)): cadd(o, pan(lp(y, f, 1), p)[:n - N(a)], N(a), g)
    return finish(norm(clip(norm(o + conv(o, SQR)[:n] * .45, 1.05))), 1.5) * .9
# ---------------------------------------------------------------- layers
def lane11():
    """16 bars. Low plucked strings, in no hurry, looking round corners"""
    r = rng('m lane11'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); pad7(o, (38, 45), 0, 8 * BAR + 3, r, .16, 380, 4., 4.); pad7(o, (34, 46), 8 * BAR, 4 * BAR + 3, r, .16, 380, 3., 3.); pad7(o, (33, 45), 12 * BAR, 4 * BAR + 3, r, .16, 380, 3., 3.)
    R = ((38, 38, 45, 38), (38, 38, 46, 45), (34, 34, 41, 46), (33, 33, 40, 45))
    for b in range(16): [cadd(w, pan(pluck(R[b // 4][q], r, .55 if q else .7, 2.6), -.25 + .1 * q), N((b * 4 + (0, 1.5, 2.5, 3.25)[q]) * BEAT) + r.integers(0, 700), .5) for q in range(4) if not (b % 4 == 3 and q == 3)]; b % 2 and cadd(w, pan(rim(r), .4), N((b * 4 + 2) * BEAT), .06)
    for beat, m, v in ((7, 62, .4), (7.5, 63, .36), (8, 57, .42), (22, 67, .4), (23, 63, .36), (24, 62, .42), (39, 70, .4), (39.5, 69, .36), (40.5, 67, .4), (42, 62, .4), (54, 69, .4), (55, 67, .36), (55.5, 63, .36), (56, 62, .42)): cadd(w, pan(pluck(m, r, v, 2.8, .8), .35), N(beat * BEAT) + r.integers(0, 900), .42)
    return m11(o + w, .35, .82, LNE)
DR = 8
def drumA():
    """8 bars. The first player: low, and the only one who never stops until the last lamp does"""
    r = rng('m drumA'); w = np.zeros((L8, 2)); o = np.zeros((L8, 2))
    for b in range(8): [cadd(w, st(skin(r, 52 if b % 4 < 3 else 48, .3)), N((b * 4 + q) * BEAT), g) for q, g in ((0, 1.), (1.5, .6), (2.5, .8), (3.5, .35 if b % 2 else 0.))]
    for b, (a, c) in enumerate(((38, 45), (39, 46), (34, 41), (33, 45))): pad7(o, (a - 12, a, c), b * 2 * BAR, 2 * BAR + 2., r, .20, 640, 1., 1.8)
    return m11(o + w, .3, .84, STW, thr=-15, ratio=2.6)
def drumB():
    """the second: higher, on the off beats, answering"""
    r = rng('m drumB'); w = np.zeros((L8, 2))
    for b in range(8): [cadd(w, pan(skin(r, 98 if q % 1 else 88, .13, 1.4), -.45), N((b * 4 + q) * BEAT), g) for q, g in ((.5, .5), (1, .8), (1.25, .4), (2, .5), (3, .9), (3.25, .5), (3.5, .6))]; [cadd(w, pan(pluck(50 + (0, 1, 0, -4)[b // 2], r, .7, 1.2, 1.4), .3), N((b * 4 + q * .5) * BEAT), .26 if q % 3 == 0 else .13) for q in range(8)]
    return m11(w, .3, .8, STW)
def drumC():
    """the third: rims and sticks, sixteen to the bar, all nerves"""
    r = rng('m drumC'); w = np.zeros((L8, 2)); P = (1, 0, .4, .3, .8, 0, .5, 0, .9, .3, .4, 0, .8, .4, .6, .5)
    for b in range(8): [cadd(w, pan(rim(r) if q % 4 else wood(r, 820), .5 - .2 * (q % 4 == 0)), N((b * 4 + q * .25) * BEAT) + r.integers(0, 300), g * .5) for q, g in enumerate(P) if g and not (b == 7 and q > 11)]; b % 2 == 0 and cadd(w, pan(iron(r, 420, .3), -.3), N(b * BAR), .12)
    return m11(w, .3, .78, STW)
def board11():
    """16 bars. Somebody thinking, on the other side of a board"""
    r = rng('m board11'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((26, 38, 45), (27, 39, 46), (22, 34, 41), (21, 33, 40))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3., r, .24, 420, 2.8, 3.); cadd(o, bowed((74, 75, 74, 73)[b], 4 * BAR + 1, r, 3., 3., .04), N(b * 4 * BAR))
    for b in range(16): cadd(w, st(skin(r, 44, .34, .3)), N(b * BAR), .34); b % 4 == 2 and cadd(w, pan(pluck(C[b // 4][1], r, .6, 3.), -.2), N(b * BAR + 1.5 * BEAT), .4)
    return m11(o + w, .45, .8, SQR)
def climb11():
    """8 bars. One rope, two people, eleven tons"""
    r = rng('m climb11'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); e = clfo(L8, (2, 3, 5), r, .55, 1)[:, None]
    for b in range(8):
        for q in range(16): cadd(o, bowed((38, 38, 39, 41)[b // 2] + 12, .34, r, .03, .22, .24 if q % 4 == 0 else .12), N((b * 4 + q * .25) * BEAT))
        [cadd(w, st(skin(r, 50, .3)), N((b * 4 + q) * BEAT), g) for q, g in ((0, .8), (2.5, .5))]; b % 2 and cadd(w, pan(iron(r, 230, .5), .3), N((b * 4 + 3) * BEAT), .16)
    for b, c in enumerate(((26, 38, 45), (27, 39, 46), (29, 41, 48), (31, 43, 50))): pad7(o, c, b * 2 * BAR, 2 * BAR + 2., r, .24, 620, 1.4, 1.8)
    return np.roll(m11(o * e + w, .4, .84, MST, thr=-15, ratio=2.4), 480, 0)
def lord_m11():
    """8 bars, for something with eight hands. Five beats, then three: it does not walk as we do"""
    r = rng('m lord11'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); e = clfo(L8, (3, 5, 8), r, .4, 1)[:, None]
    for b in range(4): [cadd(w, st(skin(r, 44 if q in (0, 5) else 60, .34)), N((b * 8 + q) * BEAT), g) for q, g in ((0, 1.), (1.5, .5), (3, .7), (4, .4), (5, .9), (6.5, .6), (7.25, .35), (7.5, .45))]; [cadd(w, pan(iron(r, 190 + 30 * k, .4), (-1) ** k * .6), N((b * 8 + q) * BEAT), .20) for k, q in enumerate((2.5, 6))]
    for b, c in enumerate(((25, 37, 43), (25, 37, 44), (24, 36, 42), (27, 39, 45))): pad7(o, c, b * 2 * BAR, 2 * BAR + 2., r, .30, 760, 1., 1.6); cadd(o, brass(c[1], 2 * BAR, r, .5, 1.4, 700), N(b * 2 * BAR), .16)
    return m11(o * e + w, .4, .86, MST, thr=-15, ratio=2.6)
def walk11():
    """16 bars. A road with people on it. Hardly there"""
    r = rng('m walk11'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((38, 50, 57, 62), (35, 47, 54, 62), (31, 43, 50, 59), (33, 45, 52, 57))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3.4, r, .17, 520, 3.4, 3.6)
    for beat, m, v in ((4, 69, .3), (6, 71, .3), (8, 74, .32), (20, 71, .3), (22, 69, .3), (24, 66, .32), (37, 64, .3), (38, 66, .3), (40, 69, .32), (54, 71, .28), (56, 69, .3)): cadd(w, pan(damp(m, r, v), .1), N(beat * BEAT) + r.integers(0, 1200), .4)
    return m11(o + w, .5, .76, STW)
# ---------------------------------------------------------------- scenes and signs
def st11(name, sec, chords, notes=(), low=None, gl=(), fade=3., br=520, pl=()):
    y = st8(name, sec, chords, notes, low, gl, fade, br); r = rng('pl', name); o = np.zeros((len(y) + N(4), 2)); [cadd(o, pan(pluck(m, r, v, 3.4), .2), N(a), .6) for a, m, v in pl]; return norm(y / .92 * .9 + (o + conv(o, SQR)[:len(o)] * .4)[:len(y)] * .8 * np.clip((sec - T(len(y))) / 1.2, 0, 1)[:, None]) * .9
def open11(i=0):
    """14 s: burlap, rain on it, and somewhere a very long way off a tune with one note wrong"""
    r, n, o = new('open11', 14.4); m = N(14.4); w = np.zeros((len(o), 2)); w[:m] += b_sack11()[:m] * np.clip(T(m) / 2., 0, 1)[:, None] * .6; q = lp(tuned(r), 900, 1); q = q[N(16 * BEAT5):N(16 * BEAT5) + N(6.)] * np.clip(T(N(6.)) / 1.5, 0, 1); cadd(w, st(q), N(6.6), .16); pad7(o, (26, 38), .4, 13., r, .26, 380, 4., 5.); return play3(o + w, n, .4, 1.6)
def stage11(i=0): return st11('stage11', 5., [(0, (38, 45), 4.4, .20)], pl=[(0, 57, .6), (BEAT, 62, .6), (2 * BEAT, 63, .5)], fade=2.)
def safe11(i=0): return st11('safe11', 5.4, [(0, (38, 45, 54), 5., .20)], pl=[(0, 62, .55), (.34, 66, .5), (.68, 69, .55)], fade=2.)
def photo_s(i=0): return st11('photo11', 15., [(0, (38, 50, 57), 7., .18), (5.6, (35, 47, 54, 62), 8.4, .18)], [(1., 69, .4), (2.1, 71, .38), (3.2, 74, .42), (6., 71, .38), (7.2, 69, .38), (8.6, 66, .4)], fade=6.)
def lights11(i=0): return st11('lights11', 13., [(0, (26, 38, 45), 12., .26)], [(6., 62, .3)], (26, .6), fade=5., pl=[(1., 45, .6), (3.2, 46, .6)])
def turn_s(i=0): return st11('turn11', 4.6, [(0, (38, 45, 50), 4., .16)], pl=[(0, 50, .6), (.2, 57, .6), (.4, 62, .6)], fade=2.)
def last_s(i=0): return st11('last11', 16., [(0, (31, 43, 50), 8., .18), (6.6, (38, 50, 54, 57), 9., .16)], [(8., 66, .3), (9.6, 64, .3), (11.4, 62, .32)], fade=7.)
def dark_s(i=0): return st11('darks11', 11., [(0, (26, 38), 10., .30), (3., (74, 75), 7., .04)], None or (), (24, .9), fade=5., pl=[(2., 38, .6)])
def west_s(i=0): return st11('wests11', 9., [(0, (27, 39, 46), 8.4, .28)], (), (26, .8), fade=4., pl=[(1.2, 51, .5), (1.8, 50, .5)])
def oshi_s(i=0): return st11('oshis11', 12., [(0, (22, 34, 41), 5., .30), (4.2, (26, 38, 45, 50), 7.4, .28)], (), (22, 1.), fade=5., pl=[(4.2, 50, .7), (4.6, 57, .6), (5., 62, .6)])
def notten(i=0): return st11('tower11', 10., [(0, (26, 38, 45), 9.4, .26), (2., (69, 70), 7., .04)], (), (25, .7), fade=4.)
def putdown(i=0):
    """16 s. After a long time without any: put them down"""
    return st11('putdown11', 17., [(0, (31, 43, 50, 59), 8., .20), (6.6, (38, 50, 57, 62, 66), 10., .20)], [(1., 74, .38), (2.4, 71, .36), (3.8, 69, .38), (7., 66, .4), (9., 69, .36), (11., 74, .34)], None, [(8., 81)], 7., 900)
def empty_s(i=0): return st11('empty11', 14., [(0, (36, 43, 51), 13., .18)], [(3., 67, .26), (6., 63, .26)], None, [(9., 79)], 6.)
def fell_s(i=0): return st11('fells11', 13., [(0, (24, 36, 43), 12., .28)], [(4., 60, .3), (6.4, 58, .28)], (24, .8), fade=6.)
def calm_s(i=0): return st11('calms11', 15., [(0, (38, 45, 52), 14., .18), (5., (54, 57, 62), 9., .10)], [(5.4, 66, .32), (7.6, 64, .3)], None, [(10., 78)], 7., 700)
def three_s(i=0): return st11('threes11', 11., [(0, (26, 38, 45), 10., .28)], [(2., 53, .34), (4.4, 52, .32)], (26, .7), fade=5.)
def dad_s(i=0): return st11('dads11', 12., [(0, (41, 48, 57), 11., .16)], [(.8, 67, .34), (2., 75, .34), (3.2, 74, .34), (4.6, 69, .36)], fade=6.)      # Echo's four
def dawn_s(i=0): return st11('dawns11', 14., [(0, (38, 50, 57), 13., .16), (6., (54, 62, 66), 8., .10)], [(2., 69, .3), (3.6, 71, .3), (5.2, 74, .32)], fade=7., br=800)
def green_s(i=0): return st11('greens11', 14., [(0, (25, 37, 44), 13., .26), (5., (73, 74), 8., .04)], [(4.6, 61, .3)], (25, .6), fade=6.)
def end11(i=0):
    """13 s. The third line of the tune, as it ought to go"""
    r, n, o = new('end11', 15.); pad7(o, (38, 50, 57, 62), 0, 8., r, .20, 620, 1.4, 3.6); pad7(o, (31, 43, 50, 59), 6.4, 8., r, .18, 620, 2., 5.); [cadd(o, damp(m, r, .42), N(.5 + b * .62), .5) for b, m in ((0, 74), (1, 74), (2, 76), (3, 78), (4, 78), (5, 76), (6, 76), (8, 74), (9, 71), (10, 69), (12, 66))]; return play3(o, n, .6, 5.)
