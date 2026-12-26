"""Chapter 8, music. The Garden plays in F, in three, and is never once out of tune. That is what is the matter with it.
The band is real (four people on a stand) and is heard from where they stand. The rest is his: the same chords with the third taken away.
For the pass, the figures of the first night come back, on worse instruments. 67 75 74 is still a question; here it is asked across a hearth."""
from score7 import *; from garden8 import *
PAR = room8('parlor', 3); GRG = room8('gorge', 3); GRN = room8('green', 3); B3 = 3 * BEAT
def m8(x, wet=.5, pk=.82, ir=None, **k): return master(x + cconv(x, GRN if ir is None else ir) * wet * .6 + cconv(x, HALL) * wet * .7, pk, **k)
def cornet(m, sec, r, v=1.):
    """a boy of sixteen who has had nothing to do for a year but practice"""
    n = N(sec + .12); t = T(n); f = HZ(m) * (1 + .0045 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .35) / .5, 0, 1)) * (1 - .012 * np.exp(-t / .025)); p = 2 * np.pi * np.cumsum(f) / SR; e = np.clip(t / .035, 0, 1) * np.clip((sec + .1 - t) / .11, 0, 1) * (.82 + .18 * np.exp(-t / .12)); b = .55 + .45 * e * v
    return (sum(np.sin(k * p + .2 * k) * b ** (k - 1) * a for k, a in enumerate((1., .85, .72, .50, .34, .22, .13, .08), 1) if HZ(m) * k < 11000) * .32 + bp(noise(n, r), 900, 4200, 1) * .03) * e * v
def fiddle(m, sec, r, v=1.):
    n = N(sec + .15); t = T(n); f = HZ(m) * (1 + .006 * np.sin(2 * np.pi * 5.7 * t) * np.clip((t - .15) / .3, 0, 1)); p = (np.cumsum(f) / SR) % 1; x = 2 * p - 1; e = np.clip(t / .06, 0, 1) * np.clip((sec + .13 - t) / .14, 0, 1); return peak(peak(lp(x, 4200, 1), 480, 4, 1.4), 2700, 4, 1.2) * e * v * .30 + bp(noise(n, r), 2000, 6500, 1) * e * .012
# thirty-two bars. (bar, beat, length in beats, note)
TUNE = [(0, 0, 3, 72), (1, 0, 2, 69), (1, 2, 1, 72), (2, 0, 3, 77), (3, 0, 1, 76), (3, 1, 1, 74), (3, 2, 1, 72), (4, 0, 2, 74), (4, 2, 1, 70), (5, 0, 2, 74), (5, 2, 1, 77), (6, 0, 5, 76), (7, 2, 1, 72)]
A2 = [(0, 0, 3, 72), (1, 0, 2, 69), (1, 2, 1, 72), (2, 0, 3, 77), (3, 0, 1, 79), (3, 1, 1, 77), (3, 2, 1, 74), (4, 0, 2, 72), (4, 2, 1, 69), (5, 0, 2, 70), (5, 2, 1, 67), (6, 0, 5, 65)]
MID = [(0, 0, 2, 74), (0, 2, 1, 77), (1, 0, 3, 81), (2, 0, 2, 79), (2, 2, 1, 77), (3, 0, 3, 74), (4, 0, 2, 72), (4, 2, 1, 76), (5, 0, 3, 79), (6, 0, 1, 81), (6, 1, 1, 79), (6, 2, 1, 76), (7, 0, 3, 72)]
CA = ((41, 57, 60, 65), (38, 57, 62, 65), (41, 57, 60, 65), (45, 57, 60, 64), (46, 58, 62, 65), (43, 58, 62, 67), (48, 58, 60, 64), (36, 58, 60, 64)); CB = ((46, 58, 62, 65), (46, 58, 62, 65), (43, 58, 62, 67), (38, 57, 62, 65), (43, 59, 62, 65), (48, 58, 64, 67), (48, 58, 60, 64), (36, 58, 60, 64)); CE = CA[:4] + ((36, 57, 60, 65), (48, 58, 60, 64), (41, 57, 60, 65), (41, 57, 60, 65))
def band8():
    """96 beats, 61 s, mono: the waltz they play every evening at six"""
    r = rng('band8'); n = N(96 * BEAT); y = np.zeros(n); at = lambda b, q, j=.010: int((b * 3 + q) * BEAT * SR + r.normal(0, j) * SR)
    for s, (mel, ch_) in enumerate(((TUNE, CA), (A2, CE), (MID, CB), (A2, CE))):
        for b, q, l, m in mel: cadd(y, (cornet if s != 1 else fiddle)(m, l * BEAT * .93, r, .8 if s != 1 else .9), at(s * 8 + b, q), .62); s == 3 and cadd(y, fiddle(m - (3 if m in (72, 77, 65) else 4), l * BEAT * .9, r, .5), at(s * 8 + b, q), .5); s in (0, 2) and q == 0 and cadd(y, fiddle(ch_[b][2] + 12, 2.6 * BEAT, r, .3), at(s * 8 + b, .06), .5)
        for b, c in enumerate(ch_):
            cadd(y, pluck(c[0], r, 1., 1.4), at(s * 8 + b, 0), .62); [cadd(y, pluck(k, r, .5, .5), at(s * 8 + b, q), .20) for q in (1, 2) for k in c[1:]]
            cadd(y, skin(r, 70, .12, .8), at(s * 8 + b, 0), .20); [cadd(y, brush(r, .8, .045), at(s * 8 + b, q), .16) for q in (1, 2)]
    w = cconv(st(y), room8('green', 5)).mean(1); return norm(comp(y + w * .10, -16, 2.2, .006, .15), .82)
def ride8():
    """8 bars. Rails, and a man who has decided to be carried"""
    r = rng('ride8'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); C = ((41, 53, 60), (38, 50, 57), (46, 53, 62), (48, 55, 60))
    for b in range(0, 8, 2): pad7(o, C[b // 2], b * BAR, 2 * BAR + 2.2, r, .20, 620, 1.6, 2.2)
    for b in range(8):
        for s, q in ((0, 0), (3, 2), (6, 1), (8, 2), (11, 1), (14, 2)): cadd(w, pan(steel(C[b // 2][q] + 12, r, .5 if s else .7, 2.2), .4 * np.sin(s)), G4(b * 16 + s), .26)
    for b, m, v in ((1, 67, .5), (3, 72, .5), (5, 69, .5), (6.5, 67, .45)): cadd(w, pan(damp(m, r, v), .1), N(b * BAR), .42)
    return m8(o + w, .4, .82)
def walk8():
    """16 bars. Everything that he has missed, in the right order. Flute, strings, somebody else's summer. The last chord is held a beat too long"""
    r = rng('walk8'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((41, 53, 57, 60, 65), (38, 53, 57, 62, 65), (46, 53, 58, 62, 69), (48, 55, 58, 64, 67), (41, 53, 57, 60, 69), (43, 53, 58, 62, 67), (48, 55, 60, 65, 67), (41, 53, 57, 60, 65))
    for b in range(8): pad7(o, C[b], b * 2 * BAR - (.4 if b else 0), 2 * BAR + 2., r, .20, 900, 1.4, 1.9)
    for beat, l, m in ((4, 3, 72), (7, 1, 69), (8, 5, 77), (14, 2, 76), (16, 4, 74), (20, 2, 70), (22, 2, 74), (24, 6, 72), (36, 3, 72), (39, 1, 77), (40, 4, 81), (44, 2, 79), (46, 2, 77), (48, 5, 79), (54, 2, 74), (56, 7, 77)): cadd(w, pan(flute(m, l * BEAT + .3, r, .8), -.2), N(beat * BEAT), .22)
    for b in range(16): [cadd(w, pan(pluck(C[b // 2][q] + 12, r, .5, 2.), .5 * (-1) ** q), N(b * BAR + s * BEAT) + r.integers(0, 500), .22) for s, q in ((0, 1), (1, 3), (2, 2), (3, 4))]
    return m8(o + w, .5, .84)
def odd8():
    """16 bars. The same chords with the middles taken out of them, and somebody's flute, twice, further away"""
    r = rng('odd8'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((41, 53, 60), (38, 50, 57), (46, 53, 65), (48, 55, 67))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3., r, .22, 520, 2.6, 3.)
    for beat, l, m in ((6, 3, 72), (9, 1, 69), (38, 3, 72), (41, 1, 69), (42, 4, 68)): cadd(w, pan(cfilt(st(flute(m, l * BEAT + .3, r, .7)), lambda f: 1 / np.sqrt(1 + (f / 1700) ** 2)).mean(1), .5), N(beat * BEAT), .14)
    cadd(o, bowed(81, 5 * BAR, r, 4., 5., .035), N(9 * BAR)); return m8(o + w, .6, .8)
def lane8():
    """16 bars. A hill in the dark. The waltz is still going on, down there, for other people"""
    r = rng('lane8'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); pad7(o, (29, 41, 48), 0, 8 * BAR + 3, r, .22, 460, 3., 3.4); pad7(o, (34, 41, 50), 8 * BAR, 8 * BAR + 3, r, .22, 460, 3., 3.4)
    for beat, m, v in ((4, 57, .5), (6, 60, .45), (8, 62, .5), (20, 57, .5), (22, 60, .45), (24, 65, .5), (36, 57, .45), (38, 60, .45), (40, 62, .5), (44, 67, .5), (54, 60, .4)): cadd(w, pan(damp(m, r, v), .1), N(beat * BEAT) + r.integers(0, 900), .46)
    return m8(o + w, .5, .8)
def fire8():
    """16 bars. Two chairs. One low note, a glass that is not touched, and long enough between things to say anything you like"""
    r = rng('fire8'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2))
    for b, c in ((0, (33, 45, 52)), (4, (29, 41, 52)), (8, (26, 38, 53)), (12, (28, 40, 52))): pad7(o, c, b * BAR, 4 * BAR + 3., r, .20, 340, 3., 3.2)
    for b, m, g in ((1, 76, .09), (3, 72, .07), (6, 77, .08), (9.5, 74, .08), (13, 76, .07)): cadd(w, pan(glassy(m, 5., r, 2.4), .35), N(b * BAR), g)
    for b, m, v in ((2, 57, .4), (7, 53, .4), (11, 57, .35), (11.5, 60, .35)): cadd(w, pan(damp(m, r, v), -.3), N(b * BAR) + r.integers(0, 900), .42)
    return m8(o + w, .4, .78, PAR)
def turn8():
    """16 bars. Its question. A pulse that every so often arrives four tenths of a second late, and has to be waited for"""
    r = rng('turn8'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); pad7(o, (33, 40, 45), 0, 8 * BAR + 3, r, .22, 360, 3., 3.); pad7(o, (32, 39, 44), 8 * BAR, 8 * BAR + 3, r, .22, 360, 3., 3.)
    for b in range(64):
        if b % 2 == 0: cadd(o, beat2(r, 44, .13), N(b * BEAT + (.42 if b in (14, 30, 38, 54, 62) else 0)), .42)
    for b, m in ((3, 67), (3.75, 75), (4.25, 74), (11, 67), (11.75, 75), (12.25, 74)): cadd(w, pan(glassy(m, 5., r, 2.2), .3), N(b * BAR), .12)
    cadd(o, bowed(76, 4 * BAR, r, 4., 4., .04), N(5 * BAR)); cadd(o, bowed(75, 4 * BAR, r, 4., 4., .045), N(12 * BAR)); return m8(o + w, .4, .82, PAR)
def yard8():
    """16 bars. Two old friends on a bench. It does not say that they were right"""
    r = rng('yard8'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((38, 50, 57, 62), (34, 46, 53, 62), (36, 48, 55, 64), (33, 45, 52, 60))
    for b in range(4): pad7(o, C[b], b * 4 * BAR - (.4 if b else 0), 4 * BAR + 2.6, r, .19, 560, 2.4, 3.)
    for beat, m, v in ((0, 62, .5), (3, 65, .45), (4, 69, .5), (10, 67, .45), (16, 65, .5), (19, 62, .45), (20, 58, .45), (32, 60, .5), (35, 64, .45), (36, 67, .5), (42, 65, .45), (48, 64, .5), (52, 60, .45), (56, 57, .45)): cadd(w, pan(felt(m, r, v), .1), N(beat * BEAT) + r.integers(0, 900), .42)
    cadd(o, bowed(74, 5 * BAR, r, 4., 5., .035), N(8 * BAR)); return m8(o * .8 + w, .5, .8)
def morn8():
    """16 bars. The bandstand with nobody on it"""
    r = rng('morn8'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); pad7(o, (41, 48), 0, 16 * BAR + 2, r, .16, 420, 5., 5.)
    for beat, m, v in ((4, 72, .4), (7, 69, .35), (9, 72, .35), (10, 77, .4), (36, 72, .4), (39, 69, .35), (41, 72, .35), (42, 76, .4), (56, 65, .3)): cadd(w, far(m, r, v), N(beat * BEAT) + r.integers(0, 1200), .5)
    return m8(o + w, .6, .78)
def pass8():
    """8 bars. The first night again: the same feet, the same iron, and rust in all of it"""
    r = rng('pass8'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); B = (36, 36, 34, 34, 32, 32, 31, 35); K = 'x..x..x...x.x...'
    for b in range(8):
        for s in range(16):
            at = G4(b * 16 + s); K[s] == 'x' and cadd(o, boom(r, 44, .15, .8), at, .55); s % 8 == 4 and cadd(w, pan(lp(snare(r), 3600, 1), .15), at, .42); s % 2 == 0 and cadd(w, pan(tick(r, 3300 if s % 4 else 2100, .006), .45 * (-1) ** (s // 2)), at, .22)
            cadd(o, strings(B[b] + (12, 12, 19, 12, 24, 12, 18, 19)[s % 8], .22, r, 1300 + 900 * (s % 4 == 0), 4) * env(N(.22), .004, .06)[:, None], at, .34)
        cadd(w, pan(iron(r, 260, .16), -.5 if b % 2 else .5), G4(b * 16 + 14), .16); b % 2 == 0 and cadd(o, brass(B[b], 2 * BAR, r, .3, 1., 900), N(b * BAR), .26)
    for b, ms in ((2, (60, 66, 65)), (6, (60, 66, 65))): [cadd(w, pan(brass(m, .5, r, .02, .2, 1900), .3), G4(b * 16 + 3 * j), .24) for j, m in enumerate(ms)]
    return m8(o + w, .22, .92, GRG, thr=-14, ratio=2.8)
def low8():
    """8 bars. In between: snow, a rail, and the sound of being looked for politely"""
    r = rng('low8'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); pad7(o, (24, 36, 43), 0, 4 * BAR + 2, r, .26, 380, 2., 2.4); pad7(o, (24, 36, 42), 4 * BAR, 4 * BAR + 2, r, .26, 380, 2., 2.4)
    for b in range(8): cadd(o, beat2(r, 46, .16), N(b * BAR), .5); cadd(o, beat2(r, 46, .16), N((b + .125) * BAR), .3); [cadd(w, pan(tick(r, 2400, .006), .4 * (-1) ** s), N((b + s / 8) * BAR), .12) for s in range(8)]
    cadd(o, bowed(78, 3 * BAR, r, 3., 3., .05), N(4 * BAR)); return m8(o + w, .35, .84, GRG)
def coat8():
    """16 bars. A platform, a red light going away, and her with his mother's name for him in her pocket"""
    r = rng('coat8'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((41, 53, 60, 69), (43, 55, 58, 67), (45, 57, 60, 64), (46, 58, 62, 65), (41, 53, 60, 65), (38, 53, 57, 62), (43, 55, 62, 65), (48, 55, 60, 64))
    for b in range(8): pad7(o, C[b], b * 2 * BAR - (.4 if b else 0), 2 * BAR + 2.2, r, .22, 720, 1.6, 2.1)
    for beat, m, v in ((0, 57, .55), (1.5, 60, .5), (3, 62, .55), (6, 67, .6), (10, 65, .5), (12, 62, .5), (16, 57, .55), (17.5, 60, .5), (19, 65, .55), (22, 69, .6), (28, 67, .5), (32, 72, .6), (35, 69, .5), (36, 65, .5), (40, 62, .5), (44, 65, .5), (48, 67, .55), (54, 65, .5), (56, 64, .5)): cadd(w, pan(damp(m, r, v), .1), N(beat * BEAT) + r.integers(0, 700), .5)
    cadd(o, bowed(72, 4 * BAR, r, 3.4, 4., .05), N(8 * BAR)); cadd(o, bowed(77, 4 * BAR, r, 3.4, 4., .04), N(12 * BAR)); return m8(o * .85 + w, .5, .84)
# ---------------------------------------------------------------- scenes and signs
def open8(i=0):
    """20 s: snow, a rail, and then a bell"""
    r, n, o = new('open8', 20.4); m = N(20.4); w = np.zeros((len(o), 2)); b = b_rail(); w[:m] += b[:m] * np.clip(T(m) / 2.5, 0, 1)[:, None] * .8; q = lambda s, at, p, g: cadd(w, pan(s, p), N(at), g); [q(step7(k % 6), .8 + k * .82, -.05 + .1 * (k % 2), .20) for k in range(5)]; q(cloth(N(1.2), r, 0, .9, .8), 9.7, 0, .10)
    s = N(8.); u = T(s) / 8; x = (np.sin(2 * np.pi * np.cumsum(820 + 60 * u) / SR) * .3 + bp(noise(s, r), 500, 2600, 1)) * u ** 3; q(x, 9.8, .4, .10); q(lp(bell8(0), 3000 + 0, 1), 16.6, .35, .16); q(tdoor(0), 18.4, .3, .20)
    pad7(o, (36, 43), .2, 10., r, .24, 420, 3.4, 4.); pad7(o, (41, 53, 60), 9.6, 9., r, .22, 620, 3., 3.); [cadd(o, far(k, r, v), N(a), .5) for a, k, v in ((3.2, 67, .55), (5., 75, .5), (10.4, 72, .5), (12.3, 69, .5), (14.4, 77, .5))]; return play3(o + w, n, .5, 1.2)
def st8(name, sec, chords, notes=(), low=None, gl=(), fade=3., br=520):
    r, n, o = new(name, sec); low and cadd(o, boom(r, low[0], 1.4, .12), 0, low[1])
    for at, c, l, g in chords: pad7(o, c, at, l, r, g, br, min(2., l * .3), l * .45)
    [cadd(o, damp(m, r, v), N(a), .5) for a, m, v in notes]; [cadd(o, glassy(m, 6., r, 2.2), N(a), .18) for a, m in gl]; return play3(o, n, .6, fade)
def in8(i=0): return st8('in8', 11., [(0, (41, 53, 57, 60, 65), 6., .22), (4.6, (46, 58, 62, 69, 72), 6., .22)], [(.4, 72, .6), (1.7, 69, .5), (2.4, 72, .5), (3., 77, .6), (5.2, 76, .5), (6., 74, .5), (6.8, 72, .5)], br=1100)
def none8(i=0): return st8('none8', 12., [(0, (29, 41), 11., .34), (1.4, (78, 79), 9., .06)], [(3.8, 72, .35), (5.8, 69, .3)], (27, .7), fade=5.)
def same8(i=0): return st8('same8', 10., [(0, (32, 44, 51, 60), 9., .24)], [(.3, 62, .5), (1.2, 65, .45), (2.1, 69, .5), (4.4, 68, .45)])
def shoe8(i=0): return st8('shoe8', 9., [(0, (26, 38, 45), 8., .30)], [(1.6, 65, .35)], (27, .5), [(3.4, 76)], 4.)
def none9(i=0): return st8('third8', 13., [(0, (24, 36, 37), 12., .34), (3., (67, 68), 9., .07)], (), (25, .9), [(5., 67), (5.8, 75), (6.6, 74)], 5.)
def told8(i=0): return st8('told8', 12., [(0, (38, 50, 53), 6.5, .26), (5., (34, 46, 53, 58), 6.5, .26)], [(.6, 62, .5), (2.6, 65, .45), (5.4, 58, .5)], (30, .5), fade=4.)
def left8(i=0): return st8('left8', 11., [(0, (41, 48, 53), 10., .22), (4., (68,), 6., .06)], [(.6, 72, .45), (1.9, 69, .4), (5., 68, .4)], fade=4.)
def off_st(i=0): return st8('offst8', 14., [(0, (24, 36, 43), 7., .34), (5.4, (32, 44, 51, 60), 8., .26)], [(6., 67, .5), (7.6, 72, .5), (8.4, 74, .5)], (28, .9), fade=5.)
def end8(i=0): return st8('end8', 10., [(0, (41, 53, 60, 65), 9., .24)], [(.4, 57, .5), (1.4, 60, .5), (2.4, 62, .5), (4.6, 67, .55)], fade=4.)
def safe8(i=0): return st8('safe8', 5.4, [(0, (36, 48, 55), 4.8, .22)], [(0, 60, .5), (.32, 64, .45), (.64, 67, .5)], fade=2.)
def stage8(i=0): return st8('stage8', 5., [(0, (41, 48), 4.4, .20)], [(0, 57, .45), (BEAT, 60, .45), (2 * BEAT, 65, .45)], fade=2.)
