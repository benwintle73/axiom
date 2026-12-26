"""Chapter 13, music, and the street after it. The room plays the player's own fight music back, one bar early, through plaster. It loses its place each time somebody does a thing that is not in it. After that nobody plays anything until there is something to play it for.
67 75 74 is still a question. It gets its fourth note here."""
from score9 import *; from white13 import *
WHT = room13('white', 3); STT = room13('street', 3)
def m13(x, wet=.4, pk=.8, ir=None, **k): return master(x + cconv(x, WHT if ir is None else ir) * wet * .6 + cconv(x, HALL) * wet * .5, pk, **k)
def plaster(x): return cfilt(x, lambda f: (1 / np.sqrt(1 + (f / 2600) ** 4)) * (1 + 1.1 * np.exp(-((f - 620) / 260) ** 2)) * (f > 45))
def early(): return np.roll(high(), -N(BAR), 0)[:L8]
def fightA13():
    """8 bars. You know this one. The strings know what is coming, a bar before you do it"""
    return m13(plaster(drive()[:L8] * .8 + early() * .55), .35, .84, None, thr=-15, ratio=2.4)
def fightB13():
    """8 bars. Both ways at once"""
    d = drive()[:L8]; e = np.roll(d, -N(1.5 * BAR), 0); L = np.array([1.2, .35]); return m13(plaster(d * L * .62 + e * L[::-1] * .62 + early() * .4), .35, .84, None, thr=-15, ratio=2.4)
def fightC13():
    """8 bars. It has the notes, and it has lost its place among them"""
    r = rng('fightC13'); d = drive()[:L8] * .8 + early() * .4; o = np.zeros((L8 + N(1.), 2)); q = N(BEAT); at = 0; k = 0
    while at < L8 - q // 2:
        ln = int(q * r.choice([1, 1.5, 2, 3])); s = int(r.integers(0, 28)) * q; x = d[s:s + ln].copy(); f = min(N(.012), len(x) // 2); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        if k % 5 != 4: cadd(o, x, at + int(r.integers(0, N(.03))), 1.)
        at += ln; k += 1
    o[:N(1.)] += o[L8:]; return m13(plaster(o[:L8]), .45, .84, None, thr=-15, ratio=2.4)
def shown13():
    """16 bars, 41 s. For walking round in the dark, from one lamp to the next. Nobody in it is accusing anybody"""
    r = rng('m shown13'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((36, 43, 51), (32, 44, 51), (34, 46, 53), (31, 43, 50))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3., r, .20, 420, 3., 3.4)
    for beat, m, v in ((2, 67, .4), (5, 75, .36), (6.5, 74, .34), (18, 67, .38), (21, 72, .34), (34, 65, .36), (37, 74, .34), (38.5, 70, .32), (50, 62, .36), (54, 67, .3)): cadd(w, pan(damp(m, r, v), .15), N(beat * BEAT) + r.integers(0, 1400), .42)
    return m13(o + w, .5, .76)
def tale13():
    """16 bars. A story, told to somebody who is getting larger. It begins as one string and by the end there are rivers in it"""
    r = rng('m tale13'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((41, 48, 57, 60), (38, 50, 57, 65), (34, 46, 53, 62), (36, 48, 55, 64))
    for b in range(4): pad7(o, C[b], b * 4 * BAR, 4 * BAR + 3., r, .20, 900, 2., 3.); [cadd(w, pan(glassy(C[(b)][1 + q % 3] + 24, 3., r, 1.2), .7 * np.sin(q * 1.3)), N((b * 16 + q) * BEAT) + r.integers(0, 900), .07) for q in range(16)]
    for beat, m in ((0, 72), (3, 69), (5, 72), (6, 77), (9, 76), (10, 74), (11, 72), (12, 74), (14, 70), (16, 74), (19, 77), (20, 76), (32, 72), (35, 69), (37, 72), (38, 77), (41, 79), (42, 77), (43, 74), (44, 72), (46, 69), (48, 70), (50, 67), (52, 65)): cadd(w, pan(damp(m, r, .42), -.1), N(beat * BEAT) + r.integers(0, 900), .4)
    return m13(o + w, .5, .8)
# ---- a year on. The same sixteen bars of waltz, four ways
B13 = 3 * BEAT * 1.18; W13 = round(16 * B13 * SR / 160) * 160
def waltz13(play, k):
    r = rng('waltz13', k); o = np.zeros((W13, 2)); w = np.zeros((W13, 2))
    for s, (mel, ch_) in enumerate(((TUNE, CA), (A2, CE))):
        for b, q, l, m in mel: play(o, w, r, 'tune', (s * 8 + b + q / 3) * B13, l * B13 / 3, m, s)
        for b, c in enumerate(ch_): play(o, w, r, 'chord', (s * 8 + b) * B13, B13, c, s)
    return m13(o + w, .4, .8, STT)
def dust13_(o, w, r, what, at, sec, m, s):      # one fiddle with three good strings
    if what == 'tune': cadd(w, pan(fiddle(m - 12, sec * .94, r, .8), .1), N(at) + r.integers(0, 900), .34)
    elif s: cadd(o, bowed(m[0], sec * 1.1, r, .4, .8, .16), N(at))
def gold13_(o, w, r, what, at, sec, m, s):      # nothing whatever is wrong with it, and it does not breathe
    if what == 'tune': cadd(w, st(pip(m, sec, r)), N(at), .16)
    else: [cadd(o, st(pip(q, sec, r)), N(at), .07) for q in m]
def asks13_(o, w, r, what, at, sec, m, s):      # it waits half a second before every one
    if what == 'tune': cadd(w, pan(glassy(m, 3.2, r, 1.5), .2), N(at + .16), .20)
    else: pad7(o, m[:3], at, sec + 1.2, r, .10, 620, .8, 1.2)
def sun13_(o, w, r, what, at, sec, m, s):      # everybody who turned up
    if what == 'tune': cadd(w, pan((cornet if s == 0 else fiddle)(m, sec * .93, r, .8), -.2), N(at) + r.integers(0, 700), .40); s and cadd(w, pan(cornet(m - (3 if m in (72, 77, 65) else 4), sec * .9, r, .5), .3), N(at) + r.integers(0, 900), .3)
    else: cadd(o, st(bowed(m[0], .5, r, .02, .3, 1.).mean(1)), N(at), .34); [cadd(o, pan(steel(q, r, .5, .9), .35), N(at + j * sec / 3) + r.integers(0, 500), .17) for j in (1, 2) for q in m[1:]]
def dust13(): return waltz13(dust13_, 0)
def gold13(): return waltz13(gold13_, 1)
def asks13(): return waltz13(asks13_, 2)
def sun13(): return waltz13(sun13_, 3)
# ---------------------------------------------------------------- scenes and signs
def s13(name, *a, **k): return st8(name + '_13', *a, **k)
def white_s(i=0): return s13('white', 12., [(0, (43, 55), 11., .16)], [(1., 79, .3), (4., 74, .26)], None, [(1., 91)], 6.)
def exam_s(i=0): return s13('exam', 9., [(0, (31, 43, 50, 51), 8.4, .24)], [(.4, 62, .4), (2.2, 63, .36)], (31, .5), fade=4.)
def prints_s(i=0): return s13('prints', 5., [(0, (31, 43, 49), 4.4, .24)], [(.0, 67, .4), (.33, 67, .4), (.66, 67, .4), (.99, 66, .45)], (31, .7), fade=2.2)
def act_s(i=0):
    """6 s. It stops, and looks for the page"""
    return s13('act%d' % i, 6.5, [(0, (43 - 2 * i, 50, 58 + i), 6., .20)], [(.2, 67, .45), (.75, 75, .42), (1.3, 74, .42)] + [(1.9, 79, .4)] * i, None, [(2.4, 86)], 3.)
def asked_s(i=0): return s13('asked', 18., [(0, (36, 48, 51), 9., .18), (7.6, (32, 44, 51, 55), 10., .18)], [(1.2, 67, .4), (3.2, 72, .34), (6., 70, .34), (9.6, 63, .32)], fade=8.)
def err0_s(i=0): return s13('err0', 6., [(0, (31, 43, 46), 5.4, .16)], [(.2, 58, .36)], fade=3.)
def err1_s(i=0): return s13('err1', 7.5, [(0, (43, 50, 59), 7., .18)], [(.2, 62, .36), (.9, 67, .36), (1.8, 71, .34)], None, [(1.8, 83)], 3.4)
def first_s(i=0): return s13('first', 14., [(0, (39, 46, 55), 7., .16), (5.6, (36, 43, 51), 8., .16)], [(1., 67, .34), (2.6, 75, .32), (4., 74, .32)], fade=6.)
def reply_s(i=0): return s13('reply', 15., [(0, (32, 44, 51), 14., .20)], [(1.4, 63, .36), (4.2, 60, .34), (7., 55, .32)], (32, .5), fade=7.)
def due_s(i=0): return s13('due', 9., [(0, (30, 42, 49), 8.4, .24)], [(.6, 61, .36), (3., 60, .32)], (30, .6), fade=4.)
def river_s(i=0): return s13('river', 24., [(0, (29, 41, 48, 57), 9., .20), (7.4, (26, 41, 50, 57), 9., .20), (14.8, (31, 43, 50), 9., .18)], [(1., 72, .36), (3.4, 69, .34), (5.2, 72, .32), (8., 65, .34), (11., 62, .3), (15.4, 58, .28)], fade=9.)
def dawn_s(i=0): return s13('dawnlight', 20., [(0, (41, 48), 9., .16), (7., (38, 50, 57), 8., .18), (13., (34, 46, 53, 62), 7., .20)], [(3., 72, .3), (8., 69, .3), (14., 74, .32)], None, [(14., 86)], 8., 800)
def chair_s(i=0): return s13('chair', 14., [(0, (41, 48, 57, 60), 13., .20)], [(1., 72, .34), (1., 77, .3), (4., 72, .3), (4., 77, .28), (7., 72, .28), (7., 77, .26)], None, [(1., 89), (4., 89), (7., 89)], 6.)      # it is quite correct, and it does not go anywhere
def eyes_s(i=0): return s13('eyes', 13., [(0, (41, 48, 57, 59), 12., .20)], [(1., 72, .3), (4., 77, .28), (7., 71, .3)], (29, .5), fade=6.)
def newone_s(i=0):
    """13 s. Four notes. The question has got its last one"""
    return s13('newone', 13., [(0, (36, 48, 55), 5.6, .16), (4.4, (41, 48, 57, 65), 8., .20)], [(.6, 67, .4), (1.6, 75, .38), (2.6, 74, .38), (4.4, 77, .42)], None, [(4.4, 89)], 6., 900)
def let_s(i=0): return s13('let', 26., [(0, (41, 53, 57), 10., .15), (8., (38, 50, 57, 65), 9., .16), (15.4, (34, 46, 53, 62), 10., .17)], [(1.6, 72, .34), (4.2, 69, .32), (8.6, 72, .32), (10.4, 77, .34), (16., 74, .32), (19., 70, .28)], fade=11.)
def stay_s(i=0): return s13('stay', 15., [(0, (41, 48, 57, 60), 14., .15)], [(1., 67, .32), (2.4, 75, .3), (3.8, 74, .3), (6., 72, .34)], fade=7.)
def story_s(i=0): return s13('story', 24., [(0, (41, 53, 60), 8.6, .15), (7., (38, 53, 57), 8.4, .15), (13.6, (34, 46, 53, 58), 10., .15)], [(1., 72, .32), (3.4, 69, .3), (4.6, 72, .3), (6.8, 77, .32), (11., 76, .3), (12.2, 74, .28), (14., 72, .3)], fade=10.)
def year_s(i=0): return s13('year', 11., [(0, (41, 48, 57), 5., .18), (4., (46, 53, 62, 65), 6.6, .18)], [(.6, 72, .4), (1.8, 69, .38), (2.6, 72, .38), (4.2, 77, .42)], fade=5., br=900)
def lemon_s(i=0): return s13('lemon', 16., [(0, (41, 53, 57, 60), 6., .18), (4.8, (46, 53, 58, 62), 5.6, .18), (9., (41, 48, 57, 65), 7., .20)], [(.6, 72, .4), (2., 69, .36), (3., 72, .36), (4.8, 74, .4), (6.6, 70, .34), (9., 69, .38), (10.6, 65, .36)], None, [(9., 89)], 6., 900)
def empty_s(i=0): return s13('empty', 14., [(0, (41, 48, 57, 60), 13., .18)], [(1., 72, .32), (4., 69, .3), (7., 72, .28)], fade=7.)
def safe13(i=0): return s13('safe', 5.2, [(0, (43, 50, 55), 4.6, .18)], [(0, 62, .42), (.4, 67, .4)], fade=2.4)
def stage13(i=0): return s13('stage', 4.6, [(0, (31, 43), 4., .2)], [(0, 67, .4), (BEAT, 66, .4)], fade=2.)
