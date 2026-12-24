"""Score of chapter 4, 'Machine Country'. Same key, same beat (.64 s), same two tunes: ECHO asks (G E flat D A), ANSWER answers (A C D G). The city's music was close and dry; this is the first music with a horizon in it, and most of it is air.
dew      the answer in the open, with nobody there to hear it: harmonics, a piano a long way off            wood    plucked, low, one foot after the other; a thrush has the question and does not know it is one
fight4   skins and wood instead of iron, strings running across the field                                   build   the mason's tune: four notes laid on four notes, patiently, until it holds
plain0,1 the size of it, and then the wonder of it (when you are underneath)                                mast    the question sixteen to the bar, because now it is a machine asking      road    everything has stopped. The question once, slowly, and no answer
One-shots: open4 (18.6 s) and the small signs. after4 is the title."""
from score3 import *; from country import *
SKY = room4('plain', 3); LEAF = room4('wood', 3)
def m4(x, wet=.4, pk=.85, ir=None, **k): return master(x + cconv(x, SKY if ir is None else ir) * wet + cconv(x, HALL) * wet * .8, pk, **k)
def pluck(m, r, v=1., sec=1.6): n = N(sec); t = T(n); f = HZ(m); return sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t + r.uniform(0, 6)) * np.exp(-t * (2.2 + 1.5 * k) * (f / 130) ** .5) / k ** 1.25 for k in range(1, 9)) * np.minimum(1, t / .002) * v + bp(noise(n, r), 700, 3800, 1) * env(n, .0005, .009) * .30 * v
def skin(r, f=68, tau=.24, v=1.): n = N(1.1); return (sweep(n, f * 1.7, f, .04) * env(n, .0015, tau) + sweep(n, f * 2.9, f * 1.6, .03) * env(n, .001, tau * .4) * .45 + bp(noise(n, r), 180, 2400, 1) * env(n, .0004, .02) * .9) * v
def flute(m, sec, r, g=1.): n = N(sec); t = T(n); f = HZ(m) * (1 + .0035 * np.sin(2 * np.pi * 4.9 * t) * np.clip((t - .5) / .8, 0, 1)); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .22 * np.sin(2 * p) + .07 * np.sin(3 * p) + bp(noise(n, r), HZ(m) * .8, HZ(m) * 3, 1) * .16) * swell(n, .16, .5) * g
D4 = ((39, 51, 58, 65, 70), (39, 51, 58, 62, 67), (32, 44, 56, 63, 70), (32, 44, 58, 60, 67), (36, 48, 58, 63, 67), (34, 46, 60, 65, 69), (32, 44, 56, 63, 67), (34, 46, 58, 65, 72))
def dew():
    """16 bars, 41 s. Two chords to breathe in, two to breathe out"""
    r = rng('dew'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2))
    for b in range(0, 16, 2): c = D4[b // 2]; [cadd(o, strings(m, 2 * BAR + 2.4, r, (420, 640, 900, 1200, 1500)[k], 6) * swell(N(2 * BAR + 2.4), 2., 2.4)[:, None], N(b * BAR) - N(.6), (.40, .34, .24, .20, .16)[k]) for k, m in enumerate(c)]; cadd(o, bowed(c[4] + 24, 2 * BAR + 1, r, 2.4, 2.4, .045), N(b * BAR)); cadd(o, bowed(c[3] + 24, 2 * BAR, r, 2.4, 2., .035), N((b + .7) * BAR))
    for beat, m, v in ((2, 69, .5), (3, 72, .5), (4, 74, .6), (6, 79, .65), (18, 74, .4), (20, 72, .45), (22, 67, .5), (34, 69, .5), (35, 72, .55), (36, 74, .6), (38, 82, .6), (40, 79, .55), (52, 70, .4), (54, 67, .45), (56, 63, .5)): cadd(w, pan(felt(m, r, v), .2), N(beat * BEAT) + r.integers(0, 1100), .46)
    for beat, m, s in ((26, 79, 2.6), (30, 77, 1.4), (32, 74, 3.), (46, 72, 1.5), (48, 74, 3.2), (60, 70, 2.8)): cadd(w, pan(flute(m, s, r), -.45), N(beat * BEAT), .085)
    return master(o * .6 + cconv(o, SKY) * .3 + w * .8 + cconv(w, SKY) * .6 + cconv(w, HALL) * .35, .82)
def wood():
    """8 bars. It walks on the outsides of its feet"""
    r = rng('wood4'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); B = (36, 36, 32, 32, 34, 34, 31, 31)
    for b in range(8):
        for s, d, a in ((0, 0, 1.), (3, 7, .6), (6, 12, .7), (10, 7, .55), (13, (3, 5)[b % 2], .5)): cadd(w, pan(pluck(B[b] + 12 + d, r, a), -.3 + .06 * s), G4(b * 16 + s) + r.integers(0, 300), .42)
        for s in (0, 8): cadd(o, skin(r, 58, .2, .5), G4(b * 16 + s), (.8, .4)[s // 8])
        for s in (4, 12, 15 if b % 2 else 4): cadd(w, pan(clack(N(.3), r.uniform(1000, 1500), r, 0, .012, 7), .5), G4(b * 16 + s), .10)
        b % 2 == 0 and [cadd(o, bowed(m, 2 * BAR + 1.2, r, 2., 2.4, g), N(b * BAR)) for m, g in ((B[b], .34), (B[b] + 19, .16), ((75, 74, 74, 71)[b // 2], .06))]
    for b, m in ((1, 79), (1.75, 87), (5, 86), (5.75, 81)): cadd(w, pan(whistle(N(1.6), .02, 1.2, lambda u: HZ(m), .8, (1, .2, .05), .5) * (.7 + .3 * np.sin(2 * np.pi * 40 * T(N(1.6)))), .7), N(b * BAR), .07)
    return m4(o * .8 + w, .36, .85, LEAF)
def fight4():
    """8 bars. Skins, wood, and a lot of bows"""
    r = rng('fight4'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); K = ('x..x..x...x.x...', 'x..x..x...x.x.xx'); F = (0, 7, 12, 7, 3, 7, 12, 14, 0, 7, 12, 7, 5, 3, 2, -2); B = (36, 36, 32, 32, 39, 39, 34, 31)
    for b in range(8):
        for s in range(16):
            at = G4(b * 16 + s); K[b % 2][s] == 'x' and (cadd(o, skin(r, 62, .22, 1.), at, .85), cadd(o, boom(r, 48, .13, .8), at, .4)); s in (4, 12) and (cadd(w, pan(skin(r, 118, .10, .9), .35), at, .62), cadd(w, pan(clack(N(.4), 780, r, 0, .03, 9), -.3), at, .5)); s % 2 and cadd(o, pan(tick(r, 5200, .008), .5 * (-1) ** (s // 2)), at + r.integers(0, 150), .09)
            m = B[b] + 12 + F[s]; m += 12 if m < 44 else 0; a = (1, .55, .7, .55)[s % 4]; cadd(o, (strings(m, .28, r, 1600 + 1400 * a, 4) + strings(m + 12, .28, r, 2600, 3) * .4) * env(N(.28), .006, .08)[:, None], at, a * .62)
        b % 2 == 0 and (cadd(o, brass(B[b] + (12 if B[b] < 35 else 0), 2 * BAR, r, .5, 1.8, 1000), N(b * BAR), .24), cadd(o, bowed(B[b] + 36, 2 * BAR + .5, r, .8, 1.4, .13), N(b * BAR)))
        b % 4 == 3 and [cadd(w, pan(skin(r, 150 - 14 * k, .12, .8), .7 * (-1) ** k), G4(b * 16 + 12 + k), .5) for k in range(4)]
    return m4(o + w, .15, .92, thr=-14, ratio=2.8)
def build_():
    """8 bars. One stone, then the next stone. It gets there"""
    r = rng('build4'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); P = (63, 67, 70, 75); C = ((39, 58, 67), (32, 60, 63), (36, 58, 63), (34, 58, 65), (39, 58, 67), (41, 60, 68), (32, 60, 67), (34, 62, 65)); S = (0, 0, 1, 0, 1, 1, 0, -1)
    for b in range(8):
        for s in range(0, 16, 2 if b < 4 else 1): m = P[(s // 2 + b) % 4 if b < 4 else (s + b) % 4] + (12 if s % 8 > 4 else 0) + (S[b] if (s // 2) % 4 == 1 else 0); cadd(w, pan(pluck(m, r, (1, .5, .7, .5)[s % 4], .9) * .7 + chime(N(.9), m + 12, 0, .08) * .3, .6 * np.sin(s)), G4(b * 16 + s), .30)
        [cadd(o, strings(m, BAR + 1.2, r, (460, 900, 1300)[k], 5) * swell(N(BAR + 1.2), .7, 1.2)[:, None], N(b * BAR), (.44, .30, .26)[k]) for k, m in enumerate(C[b])]; [cadd(o, skin(r, 64, .2, .8), G4(b * 16 + s), a) for s, a in ((0, .8), (6, .4), (8, .6), (14, .35))]; [cadd(w, pan(clack(N(.3), 1500, r, 0, .012, 7), .4), G4(b * 16 + s), .13) for s in (4, 12)]
    for b, m, s in ((4, 69, 1.2), (4.5, 72, 1.2), (5, 74, 1.6), (6, 79, 3.4)): cadd(o, brass(m - 12, s, r, .2, .8, 1500), N(b * BAR), .17)
    return m4(o * .8 + w, .28, .88)
def plain0():
    """8 bars. A low fifth as wide as the valley, and something under it that is not a drum"""
    r = rng('plain0'); o = np.zeros((L8, 2)); [cadd(o, bowed(m, 4.8 * BAR, r, 3.6, 4., g), N(b * BAR)) for b, m, g in ((0, 24, .5), (0, 36, .5), (0, 43, .3), (4, 27, .4), (4, 32, .5), (4, 44, .3))]
    for b in range(0, 8, 2): cadd(o, boom(r, 30, .9, .2), N(b * BAR), .55); cadd(o, skin(r, 44, .5, .6), N((b + 1.25) * BAR), .3)
    for b, m in ((1, 79), (3, 80), (5, 75), (7, 74)): cadd(o, pan(glassy(m, 4., r, 1.8), .5 * (-1) ** (b // 2)), N(b * BAR), .07)
    return m4(o, .4, .85)
def plain1():
    """8 bars, over the other: horns, slowly, the answer a tenth apart. Awe is only fear that has looked up"""
    r = rng('plain1'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2))
    for b, m, s, g in ((0, 57, 1.4, .5), (.5, 60, 1.4, .5), (1, 62, 2.2, .6), (1.75, 67, 5., .8), (4, 56, 1.4, .5), (4.5, 60, 1.4, .55), (5, 63, 2.4, .65), (5.75, 68, 2.6, .8), (6.75, 67, 3.4, .7)): cadd(o, brass(m, s * 1.25, r, .30, 1.2, 1050), N(b * BAR), .30 * g); cadd(o, strings(m + 12, s * 1.3, r, 1500, 6) * swell(N(s * 1.3), .5, 1.)[:, None], N(b * BAR), .34 * g); cadd(o, strings(m + 16 if m in (60, 67) else m + 15, s * 1.3, r, 1300, 5) * swell(N(s * 1.3), .7, 1.)[:, None], N(b * BAR), .16 * g)
    for b in range(8): [cadd(w, pan(glassy((75, 79, 82, 87)[(q + b) % 4], 2., r, .9), .8 * np.sin(q * 2 + b)), N((b * 4 + q) * BEAT), .06) for q in range(4)]
    return m4(o + w, .42, .86)
def mast():
    """8 bars. The question, sixteen to the bar, in the wires; everything else is people trying to stand still under it"""
    r = rng('mast4'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); Q = (67, 75, 74, 69); B = (36, 36, 32, 32, 29, 29, 31, 31); K = ('x.....x.x..x..x.', 'x..x..x.x..x.xx.')
    for b in range(8):
        for s in range(16):
            at = G4(b * 16 + s); m = Q[s % 4] + (12 if (s // 4) % 2 else 0) - (1 if B[b] in (32, 29) and Q[s % 4] == 69 else 0); cadd(w, pan(chime(N(.4), m, 0, .05, a=.001) + pluck(m - 12, r, .6, .4) * .5, .75 * np.sin(s * 1.3)), at, (.34, .2, .26, .2)[s % 4])
            K[b % 2][s] == 'x' and (cadd(o, boom(r, 46, .16, 1.), at, .75), cadd(o, skin(r, 60, .2, .9), at, .5)); s in (4, 12) and (cadd(o, snare(r), at, .42), cadd(w, pan(iron(r, 300, .16), .3), at, .22)); s % 2 == 0 and cadd(o, pan(tick(r, 5600, .009), -.5 * (-1) ** (s // 2)), at, .12)
            s % 2 == 0 and cadd(o, sat(lp(saw(HZ(B[b] + (12 if B[b] < 34 else 0)), N(.26), r) + saw(HZ(B[b]), N(.26), r, .006), 900 if s % 4 else 1500) * env(N(.26), .003, .10) * 1.6, 2.), at, .40)
        b % 2 == 0 and [cadd(o, strings(m, 2 * BAR + .6, r, 1700, 6) * swell(N(2 * BAR + .6), .6, 1.)[:, None], N(b * BAR), .26) for m in ((60, 67, 72), (60, 63, 72), (60, 65, 68), (59, 65, 74))[b // 2]]
    for b, m, s in ((4, 67, 2.4), (5, 75, 1.2), (5.5, 74, 1.2), (6, 74, 2.4), (7, 71, 2.4)): cadd(o, brass(m - 12, s, r, .10, .7, 1900), N(b * BAR), .26)
    return m4(o + w, .16, .92, thr=-14, ratio=3)
def road():
    """16 bars, 41 s. Nothing moves but the trucks"""
    r = rng('road4'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((36, 48, 55, 63), (32, 44, 55, 60), (29, 41, 56, 60), (31, 43, 55, 59))
    for b in range(0, 16, 4): [cadd(o, bowed(m, 4 * BAR + 2., r, 3., 3.4, g), N(b * BAR)) for m, g in zip(C[b // 4], (.46, .36, .20, .15))]
    for beat, m, v in ((4, 67, .6), (7, 75, .6), (10, 74, .55), (14, 69, .55), (24, 67, .45), (36, 67, .55), (39, 75, .6), (42, 74, .55), (46, 68, .5)): cadd(w, pan(damp(m, r, v), -.1), N(beat * BEAT), .5)
    for b, m, s in ((5, 72, 5.), (8.5, 68, 5.), (12.5, 71, 5.)): cadd(o, bowed(m, s, r, 1.8, 2.4, .12), N(b * BAR))
    return master(o * .7 + cconv(o, HALL) * .3 + w * .8 + cconv(w, SKY) * .5 + cconv(w, HALL) * .4, .82)
# ---------------------------------------------------------------- scenes and signs
def open4(i=0):
    """a tunnel under a hill, eight days later. Water, two people's breath, gravel, and one bird a long way off that has not been told about the war. 18.6 s"""
    r, n, o = new('open4', 18.6); w = np.zeros((len(o), 2)); q = lambda s, at, p, g: cadd(w, pan(s, p), N(at), g)
    [q(drip(k % 6), at, p, .22) for k, (at, p) in enumerate(((.5, .5), (2.1, -.6), (4.2, .2), (6.6, -.3), (8.9, .7), (11.6, -.5), (14.4, .3), (16.7, -.2)))]; [q(step4('gravel', k), .9 + .62 * k, -.2, .20) for k in range(5)]; q(cloth(N(1.2), r, .1, .7, .8), 4.1, -.2, .10); q(clack(N(.6), 1200, r, 0, .03, 8), 10.2, .1, .10)
    for at, k, g in ((3.2, 1, .05), (9.4, 0, .07), (15.2, 2, .11)): q(lp(bird4('robin', k), 2600, 1), at, .1, g)
    ch(o, (36, 43), .2, 9., r, .30, 3., 3.6); ch(o, (32, 44, 51), 8., 7.4, r, .28, 2.6, 3.); ch(o, (39, 51, 58, 70), 14.2, 4.4, r, .24, 1.8, 1.6); [cadd(o, damp(m, r, v), N(a), .42) for a, m, v in ((1.6, 67, .5), (6.2, 75, .45), (11.9, 69, .5), (12.9, 72, .5), (14.2, 74, .6), (15.8, 79, .6))]; o += w * .8 + pad(conv(w[:n], room4('bore')), len(w)) * .45; return play3(o, n, .5, 1.2, ((0, 0), (4.2, 0), (5., -5), (17.4, -5), (18.6, -4)))
def out4(i=0):
    """out of the tunnel: the first wide chord of the game. It has been saving it"""
    r, n, o = new('out4', 11.); [cadd(o, strings(m, 9.6, r, br, 7) * swell(N(9.6), 1.3, 4.5)[:, None], N(at), g) for m, br, at, g in ((27, 500, 0, .5), (39, 700, 0, .5), (51, 900, .2, .36), (58, 1300, .5, .32), (65, 1700, .9, .28), (70, 2200, 1.3, .24), (74, 2600, 1.8, .20), (82, 3000, 2.4, .13))]; cadd(o, boom(r, 38, .8, .15), N(.2), .4); [cadd(o, felt(m, r, v), N(a), .40) for a, m, v in ((1.9, 69, .6), (2.54, 72, .65), (3.18, 74, .75), (4.46, 79, .85))]; return shot(o + pad(conv(o[:n], SKY), len(o)) * .3, n, .5, 4.)
def see4(i=0): r, n, o = new('see4', 9.); [cadd(o, brass(m, 6.4, r, 1.6, 2.6, 800), N(at), g) for m, at, g in ((36, 0, .5), (43, .4, .34), (48, .8, .3), (56, 1.6, .24))]; cadd(o, boom(r, 28, 1.3, .3), 0, .9); cadd(o, boom(r, 28, 1.3, .3), N(3.84), .8); ch(o, (75, 79), 1.6, 6., r, .10, 2., 3.); return shot(o + pad(conv(o[:n], SKY), len(o)) * .4, n, .5, 3.)
def under4(i=0): r, n, o = new('under4', 8.); [cadd(o, strings(m, 7., r, 1600, 6) * swell(N(7.), 2.2, 3.)[:, None], N(.1 * k), .28) for k, m in enumerate((32, 44, 56, 63, 67, 74, 79))]; [cadd(o, glassy(m, 3., r, 1.4), N(a), .10) for a, m in ((1., 87), (1.64, 86), (2.28, 82), (3.2, 79))]; return shot(o + pad(conv(o[:n], SKY), len(o)) * .4, n, .6, 3.)
def alarm_st(i=0): r, n, o = new('alarm st', 3.6); cadd(o, boom(r, 42, .4, 1.), 0, 1.); ch(o, (48, 49, 55), 0, 3., r, .30, .01, 2.4); [cadd(o, skin(r, 130, .1, .9), N(a), g) for a, g in ((.32, .4), (.48, .5), (.64, .7))]; return play3(o, n, .5, 1.6)
def truce4(i=0): r, n, o = new('truce4', 7.); ch(o, (36, 43, 51), 0, 6.4, r, .30, .9, 4.); ch(o, (74, 75), .6, 5.6, r, .12, 1.6, 3.4); cadd(o, damp(67, r, .7), N(.05), .5); return play3(o, n, .7, 3.)
def win4(i=0): r, n, o = new('win4', 9.5); cadd(o, boom(r, 30, 1., .3), 0, .8); ch(o, (32, 44, 56, 60), 0, 8.6, r, .30, .7, 4.); [cadd(o, damp(m, r, v), N(a), .5) for a, m, v in ((.3, 67, .8), (1.58, 75, .8), (2.86, 74, .7), (4.78, 69, .6))]; ch(o, (79,), 2.8, 6., r, .12, 2., 3.); return play3(o, n, .7, 3.)
def safe4(i=0): r, n, o = new('safe4', 5.); [cadd(o, pluck(m, r, .8, 2.2), N(a), .4) for a, m in ((0, 57), (.32, 60), (.64, 62), (1.28, 67))]; ch(o, (39, 51, 58), .2, 4.4, r, .24, .8, 2.6); return play3(o, n, .6, 2.)
def lost4(i=0): r, n, o = new('lost4', 4.); ch(o, (44, 47, 75), 0, 3.6, r, .24, .3, 2.4); cadd(o, damp(67, r, .6), 0, .45); cadd(o, damp(66, r, .5), N(BEAT), .4); return play3(o, n, .6, 1.6)
def stage4(i=0): r, n, o = new('stage4', 4.6); cadd(o, pluck(57, r, .8, 2.4), 0, .4); cadd(o, pluck(60, r, .7, 2.4), N(BEAT), .36); cadd(o, flute(74, 2.2, r), N(2 * BEAT), .08); ch(o, (39, 58), 0, 4.4, r, .26, .7, 2.6); return play3(o, n, .8, 1.6)
def death4(i=0): r, n, o = new('death4', 4.4); cadd(o, boom(r, 32, .9, .5), 0, 1.); ch(o, (36, 37, 48), .02, 4.2, r, .34, .02, 3.6); cadd(o, st(pad(leaves(3), n)), N(.3), .35); cadd(o, damp(67, r, .4), N(1.4), .3); return lp(play3(o, n, .6, 1.8), 5200, 1)
def title4(i=0): return title3()
