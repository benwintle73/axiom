"""Chapter 14, music. Most of it comes out of things: a window on the third floor where somebody is learning a waltz, and the ceiling of a lift. The rest is a guitar in the next room.
Everything here is in F, and everything comes home."""
from score9 import *; from voices8 import tinny; from score8 import TUNE, A2, CA, CE; from evening14 import *
FLT = room14('flat', 3)
def m14(x, wet=.4, pk=.8, ir=None, **k): return master(x + cconv(x, FLT if ir is None else ir) * wet * .6 + cconv(x, HALL) * wet * .45, pk, **k)
def wrap14(o, n): y = o[:n].copy(); t = o[n:]; y[:len(t)] += t[:n]; return y
def L14(sec): return round(sec * SR / 160) * 160
def piano14():
    """76 s, mono. She has nearly got it. The fifth bar is the hard one, so she goes back and does it again, and then she plays all of it"""
    r = rng('piano14'); n = L14(76); y = np.zeros(n + N(8)); B = 1.62
    def note(at, m, v): s = damp(m, r, v, 5.); a = max(0, int((at + r.normal(0, .012)) * SR)); s = s[:max(0, len(y) - a)]; y[a:a + len(s)] += s * v
    def bars(at, mel, ch, b0, b1, k=1.):
        for b, q, l, m in mel:
            if b0 <= b < b1: note(at + ((b - b0) + q / 3) * B * k, m, .5)
        for b in range(b0, b1): c = ch[b]; note(at + (b - b0) * B * k, c[0], .34); [note(at + ((b - b0) + j / 3) * B * k, m, .19) for j in (1, 2) for m in c[1:]]
        return at + (b1 - b0) * B * k
    t = bars(.4, TUNE, CA, 0, 4); [note(t + a, m, v) for a, m, v in ((0, 74, .5), (0, 46, .34), (.54, 73, .42), (.95, 72, .3))]      # no
    t = bars(t + 2.7, TUNE, CA, 3, 5, 1.22); t = bars(t + 1.1, TUNE, CA, 0, 8); t = bars(t, A2, CE, 0, 8); t = bars(t + .6, TUNE, CA, 0, 8, .96); t = bars(t, A2, CE, 0, 8, 1.04); [note(t + .12 * j, m, .26) for j, m in enumerate((53, 57, 60, 65))]
    y[:N(8)] += y[n:]; y = y[:n]; w = cfilt(st(y), lambda f: (f > 70) / np.sqrt(1 + (f / 3100) ** 2))[:, 0]; return norm(w + cconv(st(w), room14('flat', 5))[:, 0] * .5, .8)
def lift14():
    """16 bars, 30 s, mono, out of a ceiling. It has been apologizing for this lift for eleven years"""
    r = rng('lift14m'); q = .47; n = L14(64 * q); o = np.zeros((n + N(6), 2)); C = ((53, 57, 60, 64), (50, 57, 60, 65), (55, 58, 62, 65), (48, 58, 64, 67)); C2 = ((58, 62, 65, 69), (57, 60, 64, 67), (55, 58, 62, 65), (48, 58, 62, 64))
    for b in range(16):
        c = ((C[b // 2] if b < 8 else C2[b % 4]) if b < 14 else (C[2], C[3])[b - 14]); t0 = b * 4 * q
        for a in (0, 1.5, 2, 3.5): cadd(o, pan(steel(c[0] - 12 if a in (0, 2) else c[0] - 5, r, .5, .7), 0), N(t0 + a * q), .30)
        for a in ((.5, 1.5, 3), (0, 1, 2.5))[b % 2]: [cadd(o, pan(steel(m, r, .45, .6), 0), N(t0 + (a + .02 * j) * q) + int(r.integers(0, 200)), .20) for j, m in enumerate(c[1:])]
        for a in range(8): s = N(.09); cadd(o, pan(bp(noise(s, r), 5200, 12000, 1) * np.exp(-T(s) / .018), 0), N(t0 + a * .5 * q), .10 if a % 2 else .06)
        for a in (0, 1.5, 3) if b % 2 == 0 else (1, 2): cadd(o, pan(clack(N(.1), 1250, r, 0, .010, 6), 0), N(t0 + a * q), .10)
    for b, m, l in ((0, 72, 1.5), (1.5, 69, .5), (2, 72, 3), (6, 76, 1), (7, 77, 1), (8, 74, 3.5), (12, 70, 1.5), (13.5, 72, .5), (14, 70, 2), (16, 69, 1.5), (17.5, 65, .5), (18, 69, 3.5), (24, 74, 1.5), (25.5, 72, .5), (26, 70, 2), (28, 67, 3.5), (32, 81, 2), (34, 77, 1.5), (35.5, 76, .5), (36, 79, 3.5), (40, 77, 1.5), (41.5, 74, .5), (42, 70, 2), (44, 74, 1.5), (45.5, 72, 2.4), (48, 77, 1.5), (49.5, 74, .5), (50, 69, 2), (52, 72, 3), (56, 70, 1.5), (57.5, 74, .5), (58, 72, 1), (59, 70, 1), (60, 67, 1), (61, 69, .5), (61.5, 67, 2)):
        s = l * q * .92; k = N(s); t = T(k); f = HZ(m) * (1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / .3, 0, 1)); p = 2 * np.pi * np.cumsum(f) / SR; cadd(o, pan((np.sin(p) + .22 * np.sin(2 * p) + .06 * np.sin(3 * p) + noise(k, r) * .012) * np.clip(t / .03, 0, 1) * np.clip((s - t) / .06, 0, 1), 0), N(b * q), .16)
    y = wrap14(o, n)[:, 0]; return norm(tinny(norm(y), 210, 5200, 1.05, 1.2), .8)
def gtr(w, r, c, at, sec, g=.17, up=(1, 2, 3, 2, 1, 3)):
    cadd(w, pan(steel(c[0], r, .5, 2.6), -.1), N(at) + int(r.integers(0, 500)), g * 1.2); [cadd(w, pan(steel(c[u], r, .45, 1.9), .15), N(at + sec * (j + 1) / 7) + int(r.integers(0, 700)), g * (.7 + .1 * (j % 2))) for j, u in enumerate(up)]
def home14():
    """16 bars of three, 45 s: keys in the bowl, a lamp, a cake. Nobody has to be anywhere"""
    r = rng('m home14'); B = 2.8; n = L14(16 * B); o = np.zeros((n + N(9), 2)); C = ((41, 53, 57, 60), (45, 55, 60, 64), (46, 53, 58, 62), (48, 55, 58, 64)) * 2 + ((46, 53, 58, 62), (45, 52, 57, 60), (43, 53, 58, 62), (48, 55, 58, 64), (41, 53, 57, 60), (50, 53, 57, 62), (43, 53, 58, 62), (48, 53, 58, 60))
    for b, c in enumerate(C): gtr(o, r, c, b * B, B)
    for b in (0, 4, 8, 12): pad7(o, C[b][:3], b * B, 4 * B + 2., r, .10, 600, 3., 3.)
    for b, m, v in ((4, 72, .34), (4.67, 69, .3), (5, 72, .32), (6, 74, .34), (7, 72, .28), (8, 77, .34), (8.67, 76, .3), (9, 72, .3), (10, 74, .32), (10.67, 70, .28), (11, 67, .28), (12, 69, .32)): cadd(o, pan(damp(m, r, v), -.15), N(b * B) + int(r.integers(0, 900)), .40)
    return m14(wrap14(o, n), .45, .8)
def late14():
    """16 bars, 48 s. The same, with the washing up"""
    r = rng('m late14'); B = 3.; n = L14(16 * B); o = np.zeros((n + N(9), 2)); C = ((41, 48, 57), (45, 52, 60), (46, 53, 62), (46, 53, 62))
    for b in range(0, 16, 2): c = C[(b // 2) % 4]; pad7(o, c, b * B, 2 * B + 2.4, r, .10, 480, 2.4, 3.); cadd(o, pan(damp(c[0], r, .3), 0), N(b * B), .34); cadd(o, pan(damp(c[2], r, .24), .1), N((b + .67) * B), .30)
    for b, m, v in ((2, 72, .3), (3, 69, .26), (6, 70, .28), (7, 69, .24), (10, 72, .3), (10.67, 74, .26), (11, 72, .26), (14, 65, .26)): cadd(o, pan(damp(m, r, v), -.12), N(b * B) + int(r.integers(0, 900)), .38)
    return m14(wrap14(o, n), .5, .78)
# ---------------------------------------------------------------- scenes and signs
def s14(name, *a, **k): return st8(name + '_14', *a, **k)
def open_s(i=0): return s14('open', 19., [(0, (41, 53, 57, 60), 6.4, .17), (5., (46, 53, 58, 62), 6., .17), (9.6, (41, 48, 57, 65), 9., .18)], [(1., 72, .38), (2.4, 69, .34), (3.2, 72, .36), (5., 77, .38), (7.4, 74, .34), (9.6, 72, .36), (11.6, 69, .32), (13., 65, .32)], None, [(9.6, 89)], 7., 1000)
def over_s(i=0): return s14('over', 7.5, [(0, (41, 53, 57), 3.4, .15), (2.4, (46, 53, 62, 65), 5., .15)], [(.2, 65, .34), (.7, 69, .34), (1.2, 72, .36), (2.4, 77, .38)], fade=3.4, br=900)
def tree_s(i=0): return s14('tree', 9., [(0, (46, 53, 58, 62), 4., .15), (3.2, (41, 48, 57, 60), 5.6, .16)], [(.4, 70, .32), (1.4, 74, .34), (3.2, 72, .34)], None, [(3.2, 84)], 4., 900)
def door_s(i=0): return s14('door', 6.5, [(0, (41, 48, 57, 60), 6., .16)], [(.1, 69, .34), (.8, 72, .34)], fade=3.4, br=800)
def many_s(i=0): return s14('many', 8., [(0, (41, 53, 57, 60), 3.4, .15), (2.6, (46, 53, 58, 65), 5., .16)], [(.1, 72, .36), (.5, 72, .34), (.9, 74, .36), (1.7, 72, .34), (2.6, 77, .38)], None, [(2.6, 89)], 3.6, 1000)
def north_s(i=0): return s14('north', 13., [(0, (46, 53, 60, 65), 6.4, .16), (5., (41, 53, 60, 67), 7.6, .16)], [(1.4, 77, .28), (3.4, 79, .28), (5.4, 84, .28)], None, [(.8, 89), (3., 91), (5.4, 96)], 6., 1200)
def wait_s(i=0): return s14('wait', 15., [(0, (46, 53, 58, 62), 6., .15), (4.8, (45, 53, 57, 60), 5.4, .15), (9.2, (43, 50, 58, 62), 5.6, .14)], [(.8, 74, .3), (3., 72, .28), (5.2, 69, .28), (8., 70, .26)], fade=6.)
def said_s(i=0): return s14('said', 11., [(0, (46, 53, 58), 5.4, .14), (4.2, (41, 48, 57, 60), 6.4, .15)], [(.8, 70, .3), (2.4, 69, .28), (4.4, 65, .28)], fade=5.)
def right_s(i=0): return s14('right', 9., [(0, (46, 53, 58, 62), 4., .15), (3., (41, 53, 57, 60), 5.8, .16)], [(.3, 74, .32), (1.4, 72, .32), (3., 69, .32)], fade=4.4, br=900)
def stage14(i=0): return s14('stage', 4.2, [(0, (41, 53, 60), 3.8, .16)], [(0, 69, .34), (.45, 72, .34)], fade=2.)
def safe14(i=0): return s14('safe', 4.2, [(0, (41, 53, 57), 3.8, .16)], [(0, 65, .34), (.45, 69, .34)], fade=2.)
