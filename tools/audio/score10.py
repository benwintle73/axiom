"""Chapter 10, music. Three notes, F C A, one for each fire. They are only in tune when all three are warm; the game bends them flat as a place cools. The rest is as little as possible: it is cold, and people are saving their breath."""
from score8 import *; from winter10 import *
SNOW = room10('snow', 3); STR = room10('street', 3); WNG = room10('wing', 3); WRD = room10('ward', 3)
def m10(x, wet=.4, pk=.8, ir=None, **k): return master(x + cconv(x, WNG if ir is None else ir) * wet * .6 + cconv(x, HALL) * wet * .6, pk, **k)
def held(name, m, br):
    """19.2 s. One note, bowed by four people who change bows when the others do not"""
    n = N(19.2); r = rng('held10', name); o = np.zeros((n, 2))
    for k in range(4): cadd(o, strings(m, 9.6, r, br, 6) * swell(N(9.6), 4.6, 4.6)[:, None], k * n // 4, .5)
    for k in range(2): cadd(o, strings(m + 12, 12., r, br * 1.5, 5) * swell(N(12.), 5.5, 5.5)[:, None], N(1.7) + k * n // 2, .10)
    t = T(n); return norm(o + st(np.sin(2 * np.pi * np.round(HZ(m) * 19.2) / 19.2 * t)) * .05 + cconv(o, WNG) * .3, .8)
def n_vault(): return held('vault', 41, 420)
def n_hotel(): return held('hotel', 48, 620)
def n_ward(): return held('ward', 57, 900)
# ---------------------------------------------------------------- layers
def fight10():
    """8 bars. It does not hurry: they are stiff, and so are you. Something struck, and the wait before it is struck again"""
    r = rng('m fight10'); n = L8; o = np.zeros((n, 2)); w = np.zeros((n, 2)); e = clfo(n, (3, 5, 8), r, .4, 1)[:, None]
    for b in range(8):
        for q, g in ((0, 1.), (1.5, .55), (2.5, .8)): cadd(w, boom(r, 41 if b % 4 < 3 else 38, .22, .7), N((b * 4 + q) * BEAT), g * .8)
        cadd(w, pan(iron(r, 260 + 40 * (b % 3), .16), (-1) ** b * .5), N((b * 4 + 3) * BEAT), .22); [cadd(w, pan(tick(r, 5200, .010), .4 * (-1) ** q), N((b * 4 + q * .5) * BEAT), .10 + .06 * (q % 4 == 2)) for q in range(8)]
        for q in range(16): cadd(o, bowed((29, 29, 32, 31)[b // 2 % 4] + 12, .30, r, .02, .2, .26 if q % 4 == 0 else .16), N((b * 4 + q * .25) * BEAT))
    for b, (a, c) in enumerate(((41, 48), (42, 48), (44, 51), (43, 49))): pad7(o, (a - 12, a, c), b * 2 * BAR, 2 * BAR + 2., r, .26, 700, 1.2, 1.8)
    return m10(o * e + w, .35, .86, STR, thr=-15, ratio=2.6)
def haul10():
    """16 bars. Carrying things uphill"""
    r = rng('m haul10'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((29, 41, 48), (34, 41, 50), (26, 38, 45), (36, 43, 48))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3., r, .20, 420, 3., 3.2)
    for b in range(16): cadd(w, beat2(r, 44, .20), N(b * BAR), .42); cadd(w, beat2(r, 40, .16), N(b * BAR + 2.5 * BEAT), .22); b % 2 and cadd(w, pan(packed(N(.4), r, .0, .2, 1., .9), .2), N(b * BAR + 2 * BEAT), .07)
    for beat, m, v in ((3, 60, .42), (4, 65, .46), (6.5, 69, .42), (19, 67, .42), (20, 65, .4), (22.5, 62, .42), (35, 60, .42), (36, 65, .44), (38, 69, .4), (39, 70, .4), (40, 72, .46), (52, 67, .4), (54, 65, .38)): cadd(w, pan(damp(m, r, v), -.1), N(beat * BEAT) + r.integers(0, 1200), .44)
    return m10(o + w, .4, .8, STR)
def pipe10():
    """16 bars. One hand, one job, and it has to be done until it is finished"""
    r = rng('m pipe10'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((29, 41), (29, 41, 43), (28, 40, 43), (29, 41, 46))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3., r, .24, 480 + 80 * b, 2.8, 3.)
    for b in range(32): cadd(w, beat2(r, 42, .18), N(b * 2 * BEAT), .5 if b % 2 == 0 else .28)
    for b in range(16): cadd(o, bowed((60, 60, 61, 60)[b // 4], BAR * 1.2, r, 1., 1.4, .045), N(b * BAR))
    for beat, m in ((7, 65), (23, 67), (39, 64), (55, 70)): cadd(w, far(m, r, .5), N(beat * BEAT), .5)
    return m10(o + w, .4, .82)
def night10():
    """32 bars. Hours"""
    r = rng('m night10'); n = 2 * L16; o = np.zeros((n, 2)); w = np.zeros((n, 2))
    for b, c in ((0, (29, 41, 48, 57)), (8, (26, 38, 45, 57)), (16, (34, 41, 50, 58)), (24, (36, 43, 48, 57))): pad7(o, c, b * BAR, 8 * BAR + 4., r, .14, 380, 5., 5.)
    for beat, m, v in ((5, 60, .34), (6, 65, .36), (14, 69, .32), (30, 67, .32), (32, 65, .3), (46, 62, .32), (48, 65, .32), (62, 60, .3), (70, 65, .34), (71, 67, .3), (72, 69, .34), (86, 70, .32), (88, 69, .32), (104, 67, .3), (108, 65, .32), (122, 60, .28)): cadd(w, pan(felt(m, r, v), .12), N(beat * BEAT) + r.integers(0, 1500), .42)
    return m10(o + w, .5, .76, WRD)
def roof10():
    """16 bars. The same three notes, and above them the question that somebody has always asked in the same four"""
    r = rng('m roof10'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((41, 48, 57, 65), (38, 45, 57, 65), (34, 46, 53, 62), (36, 48, 55, 64))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3.4, r, .17, 620, 3.2, 3.4)
    for beat, m, v in ((4, 67, .34), (6, 75, .32), (8, 74, .32), (11, 69, .32), (26, 65, .34), (28, 69, .34), (30, 72, .34), (43, 70, .32), (45, 69, .32), (47, 65, .32), (56, 67, .3)): cadd(w, pan(glassy(m, 4., r, 1.4), -.2), N(beat * BEAT) + r.integers(0, 1200), .20); cadd(w, pan(felt(m, r, v), .2), N(beat * BEAT) + r.integers(0, 1200), .3)
    return m10(o + w, .5, .78, SNOW)
# ---------------------------------------------------------------- scenes and signs
def open10(i=0):
    """17 s: wind, and boots going downhill. The first note of the three, and it is flat"""
    r, n, o = new('open10', 17.4); m = N(17.4); w = np.zeros((len(o), 2)); w[:m] += b_hill10()[:m] * np.clip(T(m) / 2.4, 0, 1)[:, None] * .75; [cadd(w, pan(step7(k % 6), -.12 + .24 * (k % 2)), N(4.4 + k * .74), .20) for k in range(16)]
    pad7(o, (29, 41), .4, 10., r, .26, 420, 3.4, 3.6); pad7(o, (28.7, 40.7, 48), 8.8, 8.6, r, .24, 520, 2.6, 3.2); [cadd(o, far(k, r, v), N(a), .5) for a, k, v in ((5., 60, .5), (5.8, 65, .5), (7.6, 69, .42), (12.2, 67, .45), (13.8, 65, .4))]; return play3(o + w, n, .4, 1.4)
def st10(name, sec, chords, notes=(), low=None, gl=(), fade=3., br=520): return st8(name, sec, chords, notes, low, gl, fade, br)
def stage10(i=0): return st10('stage10', 5., [(0, (41, 48), 4.4, .20)], [(0, 60, .45), (BEAT, 65, .45), (2 * BEAT, 69, .42)], fade=2.)
def safe10(i=0): return st10('safe10', 5., [(0, (41, 48, 57), 4.6, .20)], [(0, 60, .42), (.34, 65, .42), (.68, 72, .42)], fade=2.)
def nine10(i=0): return st10('nine10', 11., [(0, (26, 38, 45), 10.4, .28)], [(.6, 57, .4), (1.7, 60, .38), (2.8, 57, .36), (5., 53, .38)], (28, .5), fade=4.5)
def wall10(i=0): return st10('wall10', 11., [(0, (34, 41, 50), 6., .22), (4.8, (29, 41, 48), 6., .22)], [(.5, 62, .42), (1.6, 65, .4), (2.8, 69, .4), (5.6, 65, .36)], fade=4.5)
def least10(i=0): return st10('least10', 12., [(0, (24, 36, 43), 11.4, .32), (3.4, (66, 67), 8., .05)], [(1., 60, .38)], (25, .8), fade=5.)
def boat10(i=0): return st10('boat10', 9., [(0, (29, 41, 48), 8.6, .24)], [(.3, 60, .42), (.95, 65, .42), (1.6, 69, .42), (3.2, 67, .38)], (33, .4), fade=3.6)
def met10(i=0): return st10('met10', 9., [(0, (25, 37, 44), 8.6, .28), (2.6, (72, 73), 6., .04)], [(4.2, 65, .34)], (27, .6), fade=4.)
def many10(i=0): return st10('many10', 12., [(0, (24, 36, 42), 11.4, .34), (2., (66, 67), 9., .05)], [(5.6, 60, .32)], (24, .9), fade=5.)
def sings10(i=0):
    """22 s: windows, one after another. Each fire has a note, and now they have the same opinion about it"""
    r, n, o = new('sings10', 23.); 
    for k, (a, c, g) in enumerate(((0, (29, 41), .24), (3., (29, 41, 48), .24), (6.4, (34, 46, 50, 58), .24), (9.6, (36, 48, 55, 60, 64), .25), (12.8, (29, 41, 48, 57, 65, 69), .30))): pad7(o, c, a, 5.6 if k < 4 else 9.6, r, g, 520 + 300 * k, 1.8, 2.8 if k < 4 else 5.); cadd(o, boom(r, 33, .9, .14), N(a), .34 + .07 * k)
    [cadd(o, damp(m, r, v), N(a), .5) for a, m, v in ((3.2, 60, .45), (3.9, 65, .48), (4.6, 65, .4), (4.95, 67, .42), (5.3, 69, .5), (9.8, 72, .5), (10.5, 70, .46), (10.9, 69, .46), (11.3, 70, .5), (12.8, 72, .6), (14.1, 69, .5), (15.4, 65, .5))]; [cadd(o, glassy(m, 6., r, 2.4), N(a), .14) for a, m in ((12.8, 77), (13.5, 81), (14.2, 84))]; [cadd(o, brass(m, 5.4, r, 1.2, 2.6, 900), N(12.8), g) for m, g in ((41, .20), (48, .16), (57, .12))]; return play3(o, n, .7, 5.)
def girl10(i=0): return st10('girl10', 12., [(0, (41, 53, 57, 60), 6., .20), (4.6, (34, 46, 53, 62), 7., .20)], [(.4, 72, .42), (1.3, 77, .44), (2.6, 76, .36), (5., 74, .4), (6.4, 70, .36)], fade=4.5, br=900)
def warm_wall10(i=0): return st10('warmwall10', 13., [(0, (26, 38, 45, 53), 12.4, .22)], [(1.6, 65, .34), (4.2, 62, .32), (7., 57, .3)], fade=6.)
def name10(i=0): return st10('name10', 12., [(0, (26, 38, 45), 5.6, .26), (4.6, (34, 46, 53, 57), 7., .24)], [(.8, 57, .42), (1.7, 60, .42), (2.6, 62, .42), (5.2, 65, .44)], (28, .5), fade=5.)
def least11(i=0): return st10('dead10', 13., [(0, (25, 37, 44), 12.4, .30)], [(1.2, 56, .34), (4., 53, .32)], (25, .8), fade=6.)
def out11(i=0): return st10('coat10', 11., [(0, (24, 36, 43, 51), 10.4, .30)], [(2., 60, .32)], (26, .7), fade=5.)
def morn10(i=0): return st10('morn10', 10., [(0, (36, 43, 52), 9.6, .20), (2.4, (71, 72), 6., .035)], [(.8, 67, .34), (2.6, 64, .32)], fade=4.)
def gap10(i=0): return st10('gap10', 13., [(0, (41, 48, 57), 6., .20), (5., (34, 46, 53, 62), 7.4, .20)], [(.6, 67, .4), (1.7, 75, .38), (2.8, 74, .38), (3.9, 69, .4), (6., 65, .38), (7., 69, .38), (8., 72, .4)], fade=5., br=800)
def far10(i=0): return st10('far10', 11., [(0, (31, 43, 50, 57), 10.4, .20)], [(1., 74, .34), (2.2, 69, .32)], None, [(3.6, 81), (5.2, 79)], 5.)
def end10(i=0): return st10('end10', 13., [(0, (29, 41, 48, 57), 12., .24), (4., (67, 72), 8., .05)], [(.6, 67, .42), (1.8, 75, .4), (3., 74, .4), (4.4, 69, .44), (7., 65, .4)], fade=5.)
def whole10(i=0):
    """8 s. A breath, and the note that used to come after it, and this time nobody cuts it short"""
    r = rng('whole10'); n = N(8.); t = T(n); br = (bp(noise(n, r), 900, 2300, 1) + bp(noise(n, r), 2600, 5200, 1) * .5) * np.clip(t / .05, 0, 1) * np.exp(-np.maximum(0, t - .42) / .05) * (.3 + .7 * np.clip(t / .42, 0, 1)); f = HZ(79); p = 2 * np.pi * f * t; q = np.clip((t - .44) / .09, 0, 1) * np.exp(-np.maximum(0, t - 2.9) / 1.35)
    v = (np.sin(p) + .42 * np.sin(2 * p + .3) + .20 * np.sin(3 * p) + .12 * np.sin(4 * p)) * q; v = peak(peak(v, 850, 5, 1.4), 1900, 4, 1.6) + bp(noise(n, r), 2800, 5200) * q * .05; o = np.zeros((n + N(5), 2)); pad7(o, (41, 48, 57), 1.2, 6.6, r, .20, 620, 2., 3.6); x = np.stack([br * 1.1 + v * .5 + body(n, r, 52, .05, .4) * .5] * 2, 1); w = conv(x, space('metro', 5))[:n]; return finish(norm(x + w * .34 + o[:n] * .5), 2.2) * .9
