"""Chapter 7, music. It is mostly not there. One piano a long way off, that plays two notes and waits to see if the third comes.
67 75 74 has been the voice on the radio since chapter 1; here it is at last given an answer (67 72 74), and it is not the one he came for. 57 60 62 67 belongs to somebody else, and is only played once, over her letter."""
from score6 import *; from tarn import *
VLT = room7('vault', 3); HSE = room7('house', 3)
def m7(x, wet=.5, pk=.82, ir=None, **k): return master(x + cconv(x, VLT if ir is None else ir) * wet * .7 + cconv(x, HALL) * wet * .8, pk, **k)
def far(m, r, v=1., sec=4.5): return cfilt(st(damp(m, r, v)) if damp(m, r, v).ndim == 1 else damp(m, r, v), lambda f: 1 / np.sqrt(1 + (f / 1500) ** 2))
def pad7(o, notes, at, sec, r, g, br=700, a=3., b=3.4): [cadd(o, strings(m, sec, r, br * (1 + .35 * k), 6) * swell(N(sec), a, b)[:, None], N(at), g * (.9 ** k)) for k, m in enumerate(notes)]
def moor7():
    """16 bars, 41 s. White, and one line of posts"""
    r = rng('moor7'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); pad7(o, (36, 43), 0, 8 * BAR + 3, r, .22, 420); pad7(o, (32, 44, 51), 8 * BAR, 8 * BAR + 3, r, .20, 420); cadd(o, bowed(79, 6 * BAR, r, 5., 6., .045), N(3 * BAR)); cadd(o, bowed(80, 5 * BAR, r, 5., 5., .035), N(10.5 * BAR))
    for b, m, v in ((1, 67, .6), (2, 75, .5), (5, 67, .5), (6, 74, .5), (9, 67, .55), (10, 75, .5), (10.75, 74, .4), (13, 60, .45)): cadd(w, pan(far(m, r, v).mean(1), .3 * np.sin(b * 2)), N(b * BAR) + r.integers(0, 900), .5)
    return m7(o + w, .6, .8)
def white7():
    """8 bars. You cannot see; something enormous is walking, and it is not about you"""
    r = rng('white7'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); pad7(o, (24, 31, 36, 37), 0, 8 * BAR + 2, r, .28, 340, 3., 3.); cadd(o, bowed(72, 4 * BAR, r, 3., 3., .06), N(0)); cadd(o, bowed(73, 4 * BAR, r, 3., 3., .06), N(4 * BAR))
    for b in (0, 2.5, 5): cadd(o, boom(r, 27, 1.1, .1), N(b * BAR), .5)
    return m7(o + w, .5, .82)
def house7():
    """16 bars. The same two notes on a piano that nobody has tuned since January, in the next room"""
    r = rng('house7'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); pad7(o, (33, 45), 0, 16 * BAR + 2, r, .12, 380, 5., 5.); cadd(o, bowed(76, 5 * BAR, r, 4., 5., .03), N(9 * BAR))
    for b, m, v in ((0, 69, .55), (.5, 72, .45), (1, 74, .5), (4, 69, .5), (4.5, 72, .4), (8, 69, .5), (8.5, 72, .4), (9, 73, .4), (13, 57, .4)): n_ = far(m + (.12 if m > 71 else -.06), r, v); cadd(w, n_, N(b * BAR) + r.integers(0, 1600), .5)
    return m7(o + w * 1.0, .5, .78, HSE)
def vault7():
    """8 bars. Three taps on the wood of a cello, and a fourth, where you had already stopped. Then only the fourth"""
    r = rng('vault7'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); tap = lambda f, v: (body(N(.5), r, f, .035) + clack(N(.5), f * 8.2, r, 0, .013, 7) * .35) * v
    for b in range(8):
        for s in ((0, 5, 10), (0, 5), (0, 5, 10), (0,), (0, 5, 10), (0, 5), (0,), ())[b]: cadd(w, pan(tap(112, .8), -.3), G4(b * 16 + s), .5)
        s = (13, 11, 14, 9, 13, 11, 6, 8)[b]; cadd(w, pan(tap(98, 1.), .6), G4(b * 16 + s) + N(.05), .62); b % 2 and cadd(w, pan(glassy((79, 80, 78, 79)[b // 2], 3., r, 1.1), .5), G4(b * 16 + s), .06)
    pad7(o, (31, 38), 0, 4 * BAR + 2, r, .22, 360, 2.4, 2.6); pad7(o, (32, 37), 4 * BAR, 4 * BAR + 2, r, .22, 360, 2.4, 2.6); cadd(o, bowed(67, 3 * BAR, r, 3., 3., .07), N(1.5 * BAR)); cadd(o, bowed(68, 3 * BAR, r, 3., 3., .07), N(5 * BAR)); return m7(o + w, .4, .84)
def climb7():
    """8 bars. Five to eleven: a man hurrying who has decided not to run. The watch is his"""
    r = rng('climb7'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); B = (33, 33, 32, 32, 29, 29, 31, 31)
    for b in range(8):
        for s in range(0, 16, 2): cadd(w, pan(tick(r, 4200 if s % 4 else 2700, .005), .35 * (-1) ** (s // 2)), G4(b * 16 + s), .15 if s % 4 else .22)
        for s, q, v in ((0, 0, .9), (3, 1, .5), (6, 2, .55), (8, 0, .6), (11, 1, .5), (14, 3, .5)): cadd(o, strings(B[b] + (12, 19, 24, 27)[q], .5, r, 1000, 4) * env(N(.5), .006, .13)[:, None], G4(b * 16 + s), .30 * v)
        b % 2 == 0 and pad7(o, (B[b], B[b] + 12), b * BAR, 2 * BAR + 1, r, .22, 460, 1., 1.6)
    for b, m, s in ((2, 69, 1.6), (3, 72, 2.4), (6, 74, 1.6), (7, 76, 2.2)): cadd(o, bowed(m, s, r, .5, 1., .10), N(b * BAR))
    return m7(o + w, .34, .85)
def down7():
    """8 bars. It runs; you run. It has the same rhythm that you have, one beat late"""
    r = rng('down7'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); B = (36, 36, 37, 37, 34, 34, 35, 35)
    for b in range(8):
        for s in range(16):
            at = G4(b * 16 + s); s % 4 == 0 and (cadd(o, skin(r, 58, .16, 1.), at, .62), cadd(o, boom(r, 45, .14, .8), at, .5)); s % 4 == 2 and cadd(w, pan(skin(r, 74, .12, .9), .6), at + N(.03), .5)
            cadd(o, strings(B[b] + (12, 12, 13, 12, 19, 12, 13, 18)[s % 8], .2, r, 1500 + 900 * (s % 4 == 0), 4) * env(N(.2), .004, .05)[:, None], at, .34)
        cadd(w, pan(grains(N(.5), 50, r, .0, .1, (2200, 9000), .0014, .7), .4), G4(b * 16 + 8), .3); b % 2 == 0 and cadd(o, brass(B[b], 2 * BAR, r, .4, 1., 900), N(b * BAR), .26)
    for b, m in ((1, 79), (3, 80), (5, 77), (7, 78)): cadd(o, bowed(m, BAR * 1.1, r, .06, .5, .15), N(b * BAR)); cadd(o, bowed(m + 1, BAR * 1.1, r, .06, .5, .11), N(b * BAR))
    return m7(o + w, .18, .92, thr=-14, ratio=2.9)
def night7():
    """16 bars. A kitchen, a chair and a clock. It plays the low A as long as he can stand it"""
    r = rng('night7'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2))
    for b, c in ((0, (21, 33)), (8, (20, 32))): pad7(o, c, b * BAR, 8 * BAR + 3, r, .30, 300, 4., 4.)
    for b in range(16): cadd(w, pan(tick(r, 2100, .006), -.4), N(b * BAR), .18); cadd(w, pan(tick(r, 1700, .006), -.4), N((b + .5) * BAR), .13)
    for b, m, g in ((2, 81, .05), (6, 82, .05), (10, 80, .05), (13, 81, .045)): cadd(o, bowed(m, 3 * BAR, r, 3., 3., g), N(b * BAR))
    for b, m, v in ((4, 45, .5), (12, 44, .5)): cadd(w, far(m, r, v), N(b * BAR), .5)
    return m7(o + w, .4, .8, HSE)
def table7():
    """16 bars, 41 s. Two mugs. 67 75 74, and then, for the first time, somebody lets it come home: 67 72 74 72"""
    r = rng('table7'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((32, 44, 51, 55), (34, 46, 53, 58), (36, 43, 51, 58), (36, 43, 50, 55))
    for b in range(0, 16, 4): pad7(o, C[b // 4], b * BAR - (.4 if b else 0), 4 * BAR + 2.6, r, .20, 560, 2.4, 3.2)
    for beat, m, v in ((0, 67, .6), (4, 75, .55), (6, 74, .55), (16, 67, .6), (20, 75, .5), (22, 74, .5), (24, 70, .5), (32, 67, .6), (36, 72, .6), (38, 74, .55), (42, 72, .6), (48, 63, .45), (52, 67, .5), (56, 60, .5)): cadd(w, pan(damp(m, r, v), .15), N(beat * BEAT) + r.integers(0, 700), .5)
    for beat, m, v in ((2, 51, .35), (18, 53, .35), (34, 51, .35), (50, 50, .35)): cadd(w, pan(damp(m, r, v), -.25), N(beat * BEAT), .42)
    cadd(o, bowed(79, 5 * BAR, r, 4., 5., .035), N(8 * BAR)); return m7(o * .8 + w, .5, .82, HSE)
def letter7():
    """16 bars: her tune, all of it. Hers is the only voice in the chapter with a third in it"""
    r = rng('letter7'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((29, 41, 53, 57, 60), (31, 43, 55, 58, 62), (32, 44, 56, 60, 63), (24, 36, 55, 60, 64))
    for b in range(0, 16, 4): pad7(o, C[b // 4], max(0, b * BAR - .5), 4 * BAR + 3, r, .21, 640, 2.2, 3.4)
    for beat, m, v in ((0, 57, .55), (1.5, 60, .5), (3, 62, .55), (6, 67, .65), (10, 65, .5), (12, 62, .5), (16, 58, .55), (17.5, 62, .5), (19, 65, .55), (22, 70, .65), (26, 67, .5), (28, 65, .5), (32, 57, .55), (33.5, 60, .5), (35, 63, .55), (38, 68, .65), (42, 67, .55), (44, 63, .5), (48, 60, .5), (50, 64, .5), (52, 67, .55), (56, 72, .5)): cadd(w, pan(felt(m, r, v), .1), N(beat * BEAT) + r.integers(0, 900), .48)
    for beat, m in ((8, 41), (24, 43), (40, 44), (54, 48)): cadd(w, pan(damp(m, r, .4), -.3), N(beat * BEAT), .4)
    cadd(o, bowed(72, 4 * BAR, r, 3.5, 4., .05), N(8 * BAR)); cadd(o, bowed(76, 4 * BAR, r, 3.5, 3.6, .045), N(12 * BAR)); return m7(o * .8 + w, .5, .84)
def north7():
    """16 bars. The posts go on. So does he"""
    r = rng('north7'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((36, 43, 55, 60), (39, 46, 55, 58), (32, 44, 51, 60), (34, 46, 53, 62))
    for b in range(0, 16, 4): pad7(o, C[b // 4], max(0, b * BAR - .4), 4 * BAR + 2.6, r, .22, 620, 2., 2.8)
    for b in range(16): cadd(w, pan(steel(C[b // 4][1] + 12, r, .5, 3.), -.3), N(b * BAR), .22); cadd(w, pan(steel(C[b // 4][2], r, .4, 3.), .3), N((b + .5) * BAR), .20); cadd(w, pan(brush(r, .5, .05), .2), N((b + .25) * BAR), .06)
    for beat, m, v in ((8, 67, .5), (12, 72, .5), (14, 74, .5), (24, 70, .5), (28, 67, .5), (40, 67, .5), (44, 72, .55), (46, 74, .5), (52, 77, .5), (54, 74, .5)): cadd(w, pan(damp(m, r, v), .1), N(beat * BEAT), .44)
    return m7(o + w, .45, .84)
# ---------------------------------------------------------------- scenes and signs
def open7(i=0):
    """23 s: a man, a field, and one more pair of feet than there should be"""
    r, n, o = new('open7', 23.); m = N(23.); w = np.zeros((len(o), 2)); b = b_moor(); w[:m] += b[:m] * np.clip(T(m) / 2.5, 0, 1)[:, None] * .7; q = lambda s, at, p, g: cadd(w, pan(s, p), N(at), g)
    for k in range(9): a = 10.6 + k * .74; q(step7(k % 6), a, -.05, .22)
    q(foot7(1), 10.6 + 9 * .74 - .02, .55, .13); q(cloth(N(1.), r, 0, .7, .7), 17.4, -.1, .06)
    pad7(o, (36, 43), .2, 11., r, .24, 420, 4., 4.); pad7(o, (32, 44, 51), 10., 9., r, .22, 460, 3., 2.); [cadd(o, far(k, r, v), N(a), .5) for a, k, v in ((3.4, 67, .6), (5.2, 75, .5), (9.6, 67, .55), (11.4, 74, .5), (20.4, 60, .5))]; cadd(o, bowed(79, 8., r, 5., 3., .05), N(12.)); return play3(o + w, n, .5, 1.6, ((0, 0), (17.2, 0), (17.8, -14), (20., -12), (21., 0), (23., 0)))
def seen7(i=0): r, n, o = new('seen7', 10.); [cadd(o, bowed(m, 9., r, 2.8, 4., g), N(a)) for a, m, g in ((0, 36, .4), (.2, 48, .2), (.9, 78, .10), (1.6, 79, .10))]; cadd(o, boom(r, 28, 1.4, .1), 0, .8); cadd(o, far(66, r, .5), N(4.4), .5); return play3(o, n, .7, 4.)
def six7(i=0): r, n, o = new('six7', 13.); pad7(o, (29, 41, 48), 0, 12., r, .24, 520, 2., 5.); [cadd(o, damp(m, r, v), N(a), .5) for a, m, v in ((.6, 57, .5), (1.5, 60, .5), (2.4, 62, .5), (4.6, 65, .55))]; return play3(o, n, .6, 4.)
def dad7(i=0): r, n, o = new('dad7', 8.); [cadd(o, glassy(m, 6., r, 2.2), N(a), .20) for a, m in ((0, 67), (.7, 75), (1.6, 74))]; pad7(o, (32, 44, 55), .2, 7., r, .20, 700, 1.4, 4.); return play3(o, n, .7, 3.)
def jan7(i=0):
    """it was done in January"""
    r, n, o = new('jan7', 12.); cadd(o, boom(r, 25, 1.8, .15), 0, .9); [cadd(o, bowed(m, 11., r, 3.4, 5., g), N(a)) for a, m, g in ((0, 24, .5), (.4, 36, .34), (.8, 37, .26), (3., 67, .08), (3.4, 68, .08))]; return play3(o, n, .6, 5.)
def dead7(i=0): r, n, o = new('dead7', 7.); [cadd(o, bowed(m, 6.4, r, .02, 5., g), 0) for m, g in ((25, .5), (37, .34), (79, .09), (80, .09))]; cadd(o, boom(r, 30, 1.2, .8), 0, 1.); return play3(o, n, .7, 3.)
def unf7(i=0): r, n, o = new('unf7', 15.); [cadd(o, bowed(m, 12., r, 5., 5., g), N(a)) for a, m, g in ((0, 31, .4), (.6, 43, .22), (2., 55, .13), (4., 67, .09))]; [cadd(o, damp(m, r, v), N(a), .42) for a, m, v in ((9.6, 67, .5), (11.2, 75, .4), (12.2, 74, .4))]; return play3(o, n, .6, 4.)
def hello7(i=0): r, n, o = new('hello7', 9.); pad7(o, (32, 44, 51, 60), 0, 8.4, r, .24, 900, .8, 4.6); [cadd(o, damp(m, r, v), N(a), .5) for a, m, v in ((.1, 67, .6), (.9, 72, .6), (1.7, 74, .6))]; return play3(o, n, .6, 4.)
def yes7(i=0): r, n, o = new('yes7', 13.); pad7(o, (29, 41, 53, 57, 60, 67), 0, 12., r, .26, 1100, 1.2, 6.); [cadd(o, felt(m, r, v), N(a), .5) for a, m, v in ((.2, 57, .7), (.9, 60, .7), (1.6, 62, .7), (2.7, 67, .9))]; return play3(o, n, .6, 5.)
def sun7(i=0): r, n, o = new('sun7', 13.); pad7(o, (32, 44, 56, 60, 67), 0, 12., r, .22, 900, 3., 5.); [cadd(o, bowed(m, 9., r, 3., 5., .06), N(a)) for a, m in ((1.5, 79), (3.2, 84))]; return play3(o, n, .7, 4.)
def end7(i=0): r, n, o = new('end7', 16.); pad7(o, (36, 43, 60), .2, 14., r, .24, 700, 2.4, 6.); [cadd(o, damp(m, r, v), N(a), .55) for a, m, v in ((1., 67, .6), (2.6, 72, .6), (3.5, 74, .6), (5.4, 72, .6), (8.4, 67, .45), (10.4, 60, .5))]; return play3(o, n, .6, 5.)
def stage7(i=0): r, n, o = new('stage7', 5.2); [cadd(o, far(m, r, v), N(a), .6) for a, m, v in ((0, 60, .7), (BEAT * 1.5, 67, .6))]; pad7(o, (36, 43), 0, 5., r, .16, 420, .8, 3.); return play3(o, n, .6, 2.)
def safe7(i=0): r, n, o = new('safe7', 7.); pad7(o, (32, 44, 60), 0, 6.4, r, .20, 700, .8, 4.); [cadd(o, damp(m, r, .5), N(a), .45) for a, m in ((0, 63), (.64, 67))]; return play3(o, n, .6, 3.)
