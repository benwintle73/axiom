"""Chapter 9, music. There is one tune in it: the waltz from the Garden, played by a radio on a shelf, and then by the same radio when nobody is listening any more. 62 beats, 96, 180, one note, nothing.
There is none at all while the machine is on its feet. Upstairs somebody touches a piano now and then, as you would the arm of a chair."""
from score8 import *; from evolution9 import *
HOME = room9('home', 3); LIB = room9('lib', 3)
def m9(x, wet=.4, pk=.8, ir=None, **k): return master(x + cconv(x, HOME if ir is None else ir) * wet * .6 + cconv(x, HALL) * wet * .6, pk, **k)
def beats(bpm, n=48): return 160 * int(round(n * 60 / bpm * SR / 160))
def set9(y, r, lo=230, hi=3900, d=1.7, hiss=.012, hum=.010):
    """through a small set: a paper cone in a wooden box"""
    n = len(y); t = T(n); y = cfilt(y / np.abs(y).max(), cbp(lo, hi, 2)); y = sat(peak2(y, 1250, 4.), d); return norm(y + cfilt(noise(n, r), cbp(500, 4800, 1)) * hiss + sum(a * np.sin(2 * np.pi * loop_(n, f) * t) for f, a in ((120, 1.), (240, .5), (360, .3))) * hum, .82)
def peak2(x, f, g): return cfilt(x, lambda q: 1 + (10 ** (g / 20) - 1) / (1 + ((q - f) / (f * .5)) ** 2))
def tune9(bpm):
    """sixteen bars of it. 62: four people in a room, and the radio is warm. 54: the same, for somebody who has sat down. 96: the same notes, and nobody breathes in. 180: the notes"""
    r = rng('tune9', bpm); n = beats(bpm); y = np.zeros(n); B = n / 48 / SR; slow = bpm < 70; j = .012 if slow else 0; at = lambda b, q: int((b * 3 + q) * B * SR + r.normal(0, 1) * j * SR) % n; ln = lambda l, k=.93: l * B * k
    for s, (mel, ch_) in enumerate(((TUNE, CA), (A2, CE))):
        for b, q, l, m in mel:
            if slow: cadd(y, (cornet if s == 0 else fiddle)(m, ln(l), r, .8), at(s * 8 + b, q), .62)
            elif bpm < 120: cadd(y, reed(m, ln(l, .82), r), at(s * 8 + b, q), .55)
            else: [cadd(y, pip(m, B * .52, r), at(s * 8 + b, q + e), .55) for e in range(l)]
        for b, c in enumerate(ch_):
            if slow: cadd(y, pluck(c[0], r, 1., 1.6), at(s * 8 + b, 0), .62); [cadd(y, pluck(k, r, .5, .7), at(s * 8 + b, q), .20) for q in (1, 2) for k in c[1:]]; cadd(y, skin(r, 70, .12, .7), at(s * 8 + b, 0), .16); [cadd(y, brush(r, .7, .05), at(s * 8 + b, q), .14) for q in (1, 2)]
            elif bpm < 120: cadd(y, pluck(c[0], r, 1., .6), at(s * 8 + b, 0), .55); [cadd(y, pluck(k, r, .5, .25), at(s * 8 + b, q), .20) for q in (1, 2) for k in c[1:]]; [cadd(y, clack(N(.05), 2600, r, 0, .003, 5), at(s * 8 + b, q), .10) for q in range(3)]
            else: [cadd(y, clack(N(.04), 3000 if q else 1900, r, 0, .003, 5), at(s * 8 + b, q), .16) for q in range(3)]
    w = cconv(st(y), room9('shop', 5)).mean(1) if slow else 0; y = norm(comp(y + w * .12, -16, 2.2, .006, .15), .85); return set9(y, r, 220, 3700, 1.8, .014, .012) if slow else set9(y, r, 180, 6500, 1.35, .004, .003) if bpm < 120 else set9(y, r, 260, 9000, 1.1, .002, .001)
def reed(m, sec, r):
    """a cornet with nobody behind it: every note as long and as loud as the last"""
    n = N(sec + .03); t = T(n); f = HZ(m); return sum(np.sin(2 * np.pi * f * k * t) * a for k, a in ((1, 1.), (2, .7), (3, .55), (4, .3), (5, .2), (6, .1)) if f * k < 11000) * np.clip(t / .012, 0, 1) * np.clip((sec + .02 - t) / .02, 0, 1) * .3
def pip(m, sec, r): n = N(sec); t = T(n); f = HZ(m); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .16 * np.sin(6 * np.pi * f * t)) * np.clip(t / .003, 0, 1) * np.clip((sec - t) / .012, 0, 1) * .4
def onenote9():
    """8 s. The tune, still being played, by something that finishes it several hundred times a second. What is left is how high it is"""
    n = N(8); r = rng('onenote9'); t = T(n); y = np.sin(2 * np.pi * loop_(n, HZ(96)) * t) * (.80 + .20 * np.sin(2 * np.pi * 3 / 8 * t)) + .30 * np.sin(2 * np.pi * loop_(n, HZ(96) * 1.0009) * t + 1) + .10 * np.sin(2 * np.pi * loop_(n, HZ(108)) * t) + .16 * np.sin(2 * np.pi * loop_(n, HZ(84)) * t) + cfilt(noise(n, r), cbp(1800, 2500, 2)) * .03; return norm(y, .8)
# ---------------------------------------------------------------- layers
def ridge9():
    """16 bars. The last of the walking. Two notes of the waltz, a long way apart, and he does not notice that he is whistling them"""
    r = rng('m ridge9'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((29, 41, 48), (26, 38, 45), (34, 41, 50), (36, 43, 52))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3., r, .22, 480, 3., 3.2)
    for beat, m, v in ((5, 72, .5), (8, 69, .45), (22, 65, .4), (37, 72, .5), (40, 69, .45), (41, 72, .4), (44, 77, .5), (57, 76, .4)): cadd(w, far(m, r, v), N(beat * BEAT) + r.integers(0, 1200), .5)
    cadd(o, bowed(72, 4 * BAR, r, 4., 4., .035), N(11 * BAR)); return m9(o + w, .5, .8, room9('ridge', 3))
def hold9():
    """8 bars. Something civil, with a gun. One chord with the wrong note in it, that leans on you and lets go, and never on a beat: there is a radio on"""
    r = rng('m hold9'); n = L8; o = np.zeros((n, 2)); e = clfo(n, (2, 3, 5, 7), r, .18, 1)[:, None]
    for m, g in ((29, .3), (41, .26), (48, .2), (54, .14)): cadd(o, strings(m, 8 * BAR + 3., r, 620 if m < 50 else 1000, 6) * swell(N(8 * BAR + 3.), 3., 3.)[:, None], 0, g)
    y = o * e; t = T(n); y = y + st(sum(a * np.sin(2 * np.pi * loop_(n, f) * t) for f, a in ((HZ(29), .10), (HZ(17), .10))) * clfo(n, (3, 4, 6), r, .1, 1)); w = np.zeros_like(o)
    for a in (2.1, 5.3, 7.9, 11.2, 14.6, 17.1): cadd(w, pan(iron(r, 190, .3), r.uniform(-.6, .6)), N(a), .16); cadd(w, beat2(r, 41, .22), N(a + .05), .5)
    return m9(y + w, .4, .86, room9('week', 3), thr=-15, ratio=2.6)
def coat9m():
    """16 bars. A cream coat with wooden buttons. It would like to be the tune, and it is not going to make a fuss"""
    r = rng('m coat9'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((41, 53, 57, 60), (38, 53, 57, 62), (46, 53, 58, 62), (48, 55, 58, 64))
    for b in range(4): pad7(o, C[b], b * 4 * BAR - (.4 if b else 0), 4 * BAR + 2.8, r, .17, 560, 2.4, 3.)
    for beat, m, v in ((2, 72, .42), (8, 69, .38), (10, 72, .38), (12, 77, .45), (24, 76, .36), (25, 74, .34), (26, 72, .38), (34, 74, .40), (38, 70, .34), (40, 74, .36), (42, 77, .40), (50, 76, .42), (60, 72, .3)): cadd(w, pan(felt(m, r, v), .1), N(beat * BEAT) + r.integers(0, 1100), .42)
    return m9(o + w, .5, .78, LIB)
def tap9m():
    """16 bars. Sixty-one million people and one tap. It keeps to two chords, because there are only two things that it could be"""
    r = rng('m tap9'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((26, 38, 45, 53), (34, 41, 50, 53), (26, 38, 45, 53), (31, 43, 50, 58))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3., r, .18, 380, 3., 3.2)
    for beat, m, v in ((6, 57, .4), (9, 62, .36), (24, 65, .36), (38, 57, .4), (41, 62, .36), (43, 60, .34), (56, 58, .34)): cadd(w, pan(damp(m, r, v), -.1), N(beat * BEAT) + r.integers(0, 1100), .42)
    cadd(o, bowed(69, 5 * BAR, r, 4., 5., .03), N(9 * BAR)); return m9(o + w, .4, .76)
def candle9m():
    """32 bars. As much music as there is light. Mostly it is waiting for the two of them to finish"""
    r = rng('m candle9'); o = np.zeros((2 * L16, 2)); w = np.zeros((2 * L16, 2))
    for b, c in ((0, (41, 48, 57)), (8, (38, 45, 53)), (16, (34, 46, 53)), (24, (36, 43, 55))): pad7(o, c, b * BAR, 8 * BAR + 4., r, .13, 340, 5., 5.)
    for beat, m, v in ((6, 72, .30), (14, 69, .28), (16, 72, .26), (30, 65, .28), (44, 69, .28), (52, 65, .26), (70, 74, .30), (78, 70, .26), (80, 74, .26), (82, 77, .30), (102, 76, .28), (110, 72, .26), (124, 67, .24)): cadd(w, pan(felt(m, r, v), .15), N(beat * BEAT) + r.integers(0, 1400), .42)
    return m9(o + w, .4, .74)
def done9m():
    """16 bars. The same candle, and somebody else in the room. The chord has not changed. It has been tidied"""
    r = rng('m done9'); n = L16; o = np.zeros((n, 2)); w = np.zeros((n, 2)); pad7(o, (29, 41, 48), 0, 8 * BAR + 3, r, .20, 360, 3., 3.); pad7(o, (29, 41, 47), 8 * BAR, 8 * BAR + 3, r, .20, 360, 3., 3.); t = T(n); o += st(np.sin(2 * np.pi * loop_(n, HZ(72)) * t) * .022 + np.sin(2 * np.pi * loop_(n, HZ(79)) * t) * .012)
    for b in range(16): cadd(w, pan(glassy(84, 3., r, .9), .3 * (-1) ** b), N(b * BAR), .035)
    cadd(o, bowed(77, 4 * BAR, r, 4., 4., .035), N(3 * BAR)); cadd(o, bowed(76, 5 * BAR, r, 4., 4., .04), N(10 * BAR)); return m9(o + w, .5, .8)
# ---------------------------------------------------------------- scenes and signs
def open9(i=0):
    """17 s: wind, a man, snow. When he says that he has something to ask her, there are two notes, and they are not the same note"""
    r, n, o = new('open9', 17.2); m = N(17.2); w = np.zeros((len(o), 2)); w[:m] += b_ridge9()[:m] * np.clip(T(m) / 2., 0, 1)[:, None] * .7; [cadd(w, pan(step7(k % 6), -.1 + .12 * (k % 2)), N(1. + k * .80), .22) for k in range(9)]; cadd(w, pan(cloth(N(1.2), r, 0, .9, .8), 0), N(8.4), .10)
    pad7(o, (29, 41, 48), .2, 9.6, r, .26, 460, 3., 3.6); pad7(o, (26, 38, 45, 53), 8.6, 8.6, r, .24, 560, 2.6, 3.4); [cadd(o, far(k, r, v), N(a), .5) for a, k, v in ((3., 72, .5), (4.6, 69, .45), (10.4, 67, .5), (13.4, 68, .5), (13.44, 67, .4))]; return play3(o + w, n, .5, 1.4)
def dream9(i=0): x = st_dream()[:N(9.4)]; return finish(x, 2.4)      # the first eight seconds of the game
def st9(name, sec, chords, notes=(), low=None, gl=(), fade=3., br=520): return st8(name, sec, chords, notes, low, gl, fade, br)
def stage9(i=0): return st9('stage9', 5., [(0, (36, 43), 4.4, .20)], [(0, 60, .45), (BEAT, 65, .45), (2 * BEAT, 67, .42)], fade=2.)
def safe9(i=0): return st9('safe9', 5., [(0, (41, 48, 57), 4.6, .20)], [(0, 65, .42), (.34, 69, .4), (.68, 72, .42)], fade=2.)
def room38(i=0): return st9('room38', 9.5, [(0, (41, 53, 57, 60), 9., .20)], [(.4, 72, .45), (2.2, 69, .4), (3.1, 72, .38), (3.9, 77, .42)], fade=3.6, br=900)
def early9(i=0): return st9('early9', 10., [(0, (34, 46, 53, 58), 9.6, .24)], [(.6, 62, .45), (1.9, 65, .4), (4.8, 64, .4)], fade=4.)
def who9(i=0): return st9('who9', 11., [(0, (29, 41), 10.6, .32), (2.6, (72, 73), 8., .05)], [(.5, 69, .4), (1.6, 65, .36)], (27, .6), [(4.4, 77)], 4.5)
def him9(i=0): return st9('him9', 12., [(0, (26, 38, 45), 11., .32), (3.2, (57, 58), 8., .08)], [(5.2, 57, .4)], (25, .8), fade=5.)
def noth9(i=0): return st9('noth9', 12., [(0, (34, 41, 50), 6.4, .20), (5., (29, 41, 53, 57), 7., .22)], [(.5, 65, .36), (2.2, 62, .34), (5.6, 69, .42), (7.2, 72, .38)], fade=4.5)
def glad9(i=0): return st9('glad9', 9., [(0, (41, 48, 57, 60), 8.6, .20)], [(.4, 72, .42), (1.5, 69, .4), (3.2, 65, .4)], fade=3.6)
def lie9(i=0): return st9('lie9', 11., [(0, (26, 38, 45), 10.4, .30)], [(.6, 65, .4), (2.4, 64, .38), (4.6, 62, .4)], (28, .6), fade=4.5)
def wires9(i=0): return st9('wires9', 14., [(0, (24, 36, 43), 13., .30), (3.6, (67, 68), 9., .055)], [(.4, 67, .42), (1.5, 75, .4), (2.6, 74, .4)], (25, .8), [(6.2, 67), (7.3, 75), (8.4, 74)], 6.)
def same9(i=0): return st9('same9', 12., [(0, (29, 41, 48), 5., .26), (3.8, (34, 46, 53, 57), 7.6, .26)], [(.5, 60, .42), (1.4, 65, .42), (4.2, 69, .5), (5.4, 72, .46)], fade=4.5)
def begun9(i=0): return st9('begun9', 13., [(0, (24, 36, 42), 12.4, .36), (1.4, (77, 78), 10., .07)], [(3.6, 65, .4)], (24, 1.), fade=5.)
def lights9(i=0):
    """11 s: a hall comes on, a bench at a time. It is the waltz, very slowly, the way that something would play it which had only ever read it"""
    r, n, o = new('lights9', 11.6)
    for k, (a, c) in enumerate(((0, (29, 41, 48)), (2.6, (26, 41, 50)), (5., (34, 46, 53, 60)), (7.2, (36, 43, 55, 58, 65)))): pad7(o, c, a, 4.6, r, .22 + .05 * k, 700 + 260 * k, 1.2, 2.2); cadd(o, boom(r, 34, .9, .12), N(a), .34 + .08 * k)
    [cadd(o, glassy(m, 5., r, 2.2), N(a), .16) for a, m in ((.6, 72), (2.6, 69), (3.8, 72), (5., 77), (7.2, 76), (7.9, 74), (8.6, 72))]; return play3(o, n, .8, .10)
def end9(i=0): return st9('end9', 13., [(0, (29, 41, 48), 12., .26), (4.6, (65, 66), 7.6, .05)], [(.6, 72, .42), (2., 69, .4), (3., 72, .36), (4.4, 77, .42)], fade=5.)
