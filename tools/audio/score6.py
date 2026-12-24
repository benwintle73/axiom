"""Score of chapter 6, 'The Foundry'. Same key, same beat, same two tunes: ECHO asks (G E flat D A), ANSWER answers (A C D G). The works keeps the beat itself, so on the floor the music leaves the drums to the presses; when they stop, the drums are what is missing.
hill6    summer night, three plans         yard6   loud is the truck          creep6  under the floor, and among them        line6   awe, on top of the machines
fight6   the line, awake                   muzak6  what it thinks a street sounds like              walk6   three hundred people and one heartbeat
gol1/2/3 something new-born and enormous: a lullaby played by iron, one layer for each time you hurt it      run6    ninety seconds     ridge6a/b  the morning, with and without"""
from score5 import *; from foundry import *
WET6 = room6('works', 3)
def m6(x, wet=.4, pk=.85, **k): return master(x + cconv(x, WET6) * wet * .7 + cconv(x, HALL) * wet * .6, pk, **k)
def anvil(r, f=310, v=1.): return pan(iron(r, f, .3), r.uniform(-.4, .4)) * v
def organ(m, sec, r, g=1., a=.6, b=1.): n = N(sec); t = T(n); f = HZ(m); return st(sum(np.sin(2 * np.pi * f * k * t * (1 + r.uniform(-.0006, .0006)) + r.uniform(0, 6)) / k ** 1.2 for k in (.5, 1, 2, 3, 4, 6)) * swell(n, a, b) * g * .5)
def hill6():
    """16 bars, 41 s: a guitar, a low fifth, and a tick that is a watch"""
    r = rng('hill6'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((36, 43, 58, 62), (32, 44, 60, 63), (29, 41, 56, 60), (31, 43, 58, 62))
    for b in range(0, 16, 2): c = C[b // 2 % 4]; [cadd(o, strings(m, 2 * BAR + 1.8, r, (320, 480, 700, 900)[k], 5) * swell(N(2 * BAR + 1.8), 1.8, 1.8)[:, None], N(b * BAR) - N(.4), (.42, .28, .18, .14)[k]) for k, m in enumerate(c)]
    for b in range(16):
        c = C[b // 2 % 4]
        for s, q, v in ((0, 0, .9), (6, 2, .5), (10, 3, .6)) if b % 2 == 0 else ((4, 1, .5), (12, 3, .4)): cadd(w, pan(steel(c[q] + (12 if c[q] < 40 else 0), r, v, 3.), -.3), G4(b * 16 + s) + r.integers(0, 380), .34)
        [cadd(w, pan(tick(r, 5200 if s % 8 else 3300, .004), .5), G4(b * 16 + s), .10) for s in range(0, 16, 4)]
    for b, m, s in ((6, 57, 1.2), (6.5, 60, 1.2), (7, 62, 2.6), (14, 57, 1.2), (14.5, 60, 1.2), (15, 62, 2.4)): cadd(o, brass(m, s, r, .3, 1., 800), N(b * BAR), .11)
    return m5(o * .85 + w, .34, .85)
def drive6(name, bars, B, K, S, hook, top=2200, fifth=True):
    r = rng(name); o = np.zeros((N(bars * BAR), 2)); w = np.zeros_like(o)
    for b in range(bars):
        for s in range(16):
            at = G4(b * 16 + s); K[b % len(K)][s] == 'x' and (cadd(o, skin(r, 56, .2, 1.), at, .7), cadd(o, boom(r, 44, .18, 1.), at, .62)); S[b % len(S)][s] == 'x' and (cadd(w, pan(snare(r), .12), at, .32), cadd(w, anvil(r, 380, 1.), at, .20)); cadd(w, pan(tick(r, 7200 if s % 4 else 4300, .005), .45), at, .09 if s % 4 else .17)
            m = B[b] + 12 + (0, 0, 7, 0, 12, 0, 7, 10)[s % 8]; a = 1. if s % 4 == 0 else .6; cadd(o, (strings(m, .22, r, 900 + top * a, 4)) * env(N(.22), .004, .055)[:, None], at, .5 * a)
        b % 2 == 0 and (cadd(o, brass(B[b] + 12, 2 * BAR, r, .3, 1.4, 1200), N(b * BAR), .24), fifth and cadd(o, brass(B[b] + 19, 2 * BAR, r, .4, 1.4, 1100), N(b * BAR), .16))
        b % 4 == 3 and [cadd(w, pan(skin(r, 150 - 11 * k, .11, .9), .7 * (-1) ** k), G4(b * 16 + 10 + k), .44) for k in range(6)]
    for b, m, s, g in hook: cadd(o, brass(m, s, r, .05, .5, 2000), N(b * BAR), g)
    return o, w, r
def yard6():
    """8 bars: in the front door, with a truck"""
    o, w, r = drive6('yard6', 8, (36, 36, 34, 34, 32, 32, 31, 31), ('x..xx.x.x..xx...', 'x..xx.x.x.xx..xx'), ('....x.......x...', '....x.......x.x.'), ((0, 57, .5, .28), (.25, 60, .5, .28), (.5, 62, 1.1, .28), (1, 67, 1.6, .30), (4, 57, .5, .28), (4.25, 60, .5, .28), (4.5, 62, 1., .28), (5, 68, 1., .3), (5.5, 67, 1., .28), (7, 62, 1.8, .26))); return m5(o + w, .14, .92, thr=-14, ratio=2.9)
def creep6():
    """8 bars. The bass walks and looks round; one glass note tells you how near they are"""
    r = rng('creep6'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2))
    for b in range(8):
        for s, m, v in ((0, 36, 1.), (6, 37, .55), (8, 36, .7), (14, 34 if b % 2 else 39, .6)): cadd(o, sat(lp(saw(HZ(m), N(.34), r), 320, 1) * env(N(.34), .006, .13) * 1.6, 1.8), G4(b * 16 + s), .5 * v)
        [cadd(w, pan(brush(r, .5, .02), .5 * (-1) ** s), G4(b * 16 + s), .13) for s in (4, 7, 12)]; b % 2 and cadd(w, pan(skin(r, 96, .12, .5), -.5), G4(b * 16 + 10), .24)
    for b, m in ((0, 24), (4, 24)): cadd(o, bowed(m + 12, 4.4 * BAR, r, 2.6, 3., .34), N(b * BAR)); cadd(o, bowed(m + 25, 4.4 * BAR, r, 3., 3., .08), N(b * BAR))
    for b, m in ((1.5, 79), (3.25, 87), (5.5, 86), (7.25, 81)): cadd(w, pan(glassy(m, 3., r, 1.), .6 * (-1) ** int(b)), N(b * BAR), .08)
    return m6(o + w, .4, .84)
def line6():
    """16 bars, 41 s: he cannot help it. No drums: the presses are playing"""
    r = rng('line6'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((36, 48, 55, 60, 67), (39, 51, 55, 58, 67), (32, 44, 56, 60, 63), (34, 46, 58, 62, 65), (36, 48, 55, 63, 67), (29, 41, 56, 60, 65), (32, 44, 55, 60, 63), (31, 43, 55, 58, 62))
    for b in range(0, 16, 2):
        c = C[b // 2]; [cadd(o, strings(m, 2 * BAR + 1.4, r, (420, 640, 900, 1300, 1700)[k], 6) * swell(N(2 * BAR + 1.4), 1.2, 1.4)[:, None], N(b * BAR) - N(.3), (.42, .3, .22, .2, .16)[k]) for k, m in enumerate(c)]; cadd(o, organ(c[1], 2 * BAR + .6, r, .5), N(b * BAR), .2)
        for s in range(32): m = c[(2, 3, 4, 3)[s % 4]] + 12; cadd(w, pan(damp(m, r, .30 + .16 * (s % 8 == 0), 1.6), .7 * np.sin(s * .8)), G4(b * 16 + s), .17)
    for b, m, s in ((4, 67, 1.3), (4.5, 75, 1.3), (5, 74, 1.3), (5.5, 69, 2.6), (12, 67, 1.3), (12.5, 75, 1.3), (13, 74, 1.3), (13.5, 72, 2.6)): cadd(o, brass(m - 12, s, r, .1, .6, 1400), N(b * BAR), .22)
    return m6(o + w, .4, .86)
def fight6():
    """8 bars, over the presses: they have the one and the three, this has everything else"""
    o, w, r = drive6('fight6', 8, (36, 36, 39, 38, 32, 32, 34, 35), ('..x..x....x..x..', '..x..x....x.xx.x'), ('....x.......x...', '....x..x....x.xx'), ((0, 67, .5, .24), (.25, 75, .5, .26), (.5, 74, .5, .24), (.75, 69, 1.4, .26), (4, 67, .5, .24), (4.25, 75, .5, .26), (4.5, 77, .5, .26), (4.75, 74, 1.4, .26), (6, 72, 1.1, .22), (7, 71, 1.4, .24)), 2700)
    for b in range(8): cadd(o, bowed(72 + (0, 0, 3, 2, -4, -4, -2, -1)[b] + 7, BAR + .2, r, .2, .3, .08), N(b * BAR))
    return m6(o + w, .14, .92, thr=-14, ratio=3)
def muzak6():
    """16 bars, 41 s: a small organ, brushes and a vibraphone in C major, out of a ceiling speaker. In bar twelve it plays ECHO's four notes, because it likes them"""
    r = rng('muzak6'); o = np.zeros((L16, 2)); C = ((48, 64, 67, 71), (45, 60, 64, 67), (50, 60, 65, 69), (43, 59, 65, 69)); M = {0: 76, 6: 74, 8: 72, 16: 71, 20: 72, 24: 74, 32: 77, 38: 76, 40: 74, 48: 71, 56: 67}
    for b in range(16):
        c = C[b % 4]
        for s in (0, 6, 10): [cadd(o, organ(m, .42, r, .5, .01, .2), G4(b * 16 + s), .15) for m in c[1:]]
        for s, m in ((0, c[0]), (8, c[0] + 7)): cadd(o, pluck(m - 12, r, .9, 1.), G4(b * 16 + s), .4)
        [cadd(o, st(brush(r, .8 if s % 8 == 4 else .4, .03)), G4(b * 16 + s), .16) for s in (4, 6, 12, 14)]
    for q in range(4):
        for s, m in M.items():
            if q == 2 and s >= 32: continue
            cadd(o, st(chime(N(1.4), m, 0, .34)), G4(q * 64 + s), .30)
    for k, m in enumerate((67, 75, 74, 69)): cadd(o, st(chime(N(2.), m, 0, .5)), G4(2 * 64 + 32 + k * 8), .34)
    x = bp(o.mean(1), 260, 4200, 1); x = sat(x / np.abs(x).max() * 1.6, 1.6); return master(st(x) + cconv(st(x), room6('set')) * .5, .8)
def walk6():
    """8 bars. A heart, a drone, and three hundred people not breathing. Every fourth bar a string player nearly loses their nerve"""
    r = rng('walk6'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); [cadd(o, bowed(m, 4.5 * BAR, r, 3., 3.6, g), N(b * BAR)) for b, m, g in ((0, 36, .42), (0, 43, .24), (0, 60, .06), (4, 32, .42), (4, 44, .24), (4, 61, .06))]
    for b in range(8): [cadd(o, beat2(r, 44, .15), N(b * BAR + s * BEAT), g) for s, g in ((0, .40), (.42, .26), (2, .36), (2.42, .22))]
    for b, m in ((3, 74), (7, 75)): cadd(w, strings(m, BAR * .95, r, 1500, 3) * (swell(N(BAR * .95), 1.2, .5) * (.6 + .4 * np.sin(2 * np.pi * 7 * T(N(BAR * .95)))))[:, None], N(b * BAR), .16)
    for b, m in ((1, 67), (2, 75), (5, 74), (6, 69)): cadd(w, pan(damp(m, r, .3), .3), N(b * BAR), .22)
    return m6(o + w, .4, .84)
def gol(k):
    """8 bars each. 1: a lullaby in three on enormous things, out of step with your own four. 2: the same with the lid off. 3: everybody"""
    r = rng('gol', k); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); B = (36, 36, 37, 37, 32, 32, 31, 31) if k < 3 else (36, 39, 41, 43, 44, 43, 41, 38)
    for b in range(8):
        for q in range(6): at = N(b * BAR + q * BAR / 6); q % 3 == 0 and (cadd(o, boom(r, 36, .4, 1.1), at, .95 if q == 0 else .6), cadd(w, anvil(r, 170, 1.), at, .40)); q % 3 and cadd(w, anvil(r, 300 + 60 * (q % 3), .7), at, .16)
        cadd(o, sat(brass(B[b] + 12, BAR, r, .02, .4, 1100) + brass(B[b], BAR, r, .02, .4, 700), 1.6), N(b * BAR), .34); cadd(o, brass(B[b] + 13 + (b % 2) * 5, BAR * .5, r, .05, .5, 1000), N(b * BAR + BAR / 2), .20)
        if k > 1:
            for s in range(16): at = G4(b * 16 + s); m = B[b] + 24 + (0, 3, 7, 3, 12, 7, 3, 7)[s % 8]; cadd(o, strings(m, .2, r, 2400, 4) * env(N(.2), .004, .05)[:, None], at, .42 if s % 4 == 0 else .26); s in (4, 12) and cadd(w, pan(snare(r), .1), at, .34); s in (0, 3, 6, 10) and cadd(o, skin(r, 60, .16, 1.), at, .5); cadd(w, pan(tick(r, 7000, .005), .5), at, .11)
        if k > 2: cadd(o, bowed(B[b] + 43, BAR + .3, r, .2, .3, .13), N(b * BAR)); cadd(o, organ(B[b] + 24, BAR + .2, r, .6, .05, .3), N(b * BAR), .28)
    H = {1: ((0, 43, 1.7), (1, 51, 1.7), (2, 50, 1.7), (3, 45, 2.2), (4, 43, 1.7), (5, 51, 1.7), (6, 50, 3.2)), 2: ((0, 55, .8), (.5, 63, .8), (1, 62, .8), (1.5, 57, 1.8), (4, 55, .8), (4.5, 63, .8), (5, 65, .8), (5.5, 62, 1.8), (7, 59, 1.6)), 3: ((0, 57, .6), (.25, 60, .6), (.5, 62, 1.1), (1, 67, 2.2), (2, 69, .6), (2.25, 72, .6), (2.5, 74, 1.1), (3, 79, 2.2), (4, 75, 1.1), (4.5, 74, 1.1), (5, 72, 1.1), (5.5, 69, 1.1), (6, 74, 3.4))}[k]
    for b, m, s in H: cadd(o, brass(m, s, r, .06, .5, 1500 + 300 * k), N(b * BAR), .30)
    return m6(o + w, .16, .92, thr=-14, ratio=3)
def run6():
    """8 bars. Ninety seconds, and ANSWER in every voice there is"""
    o, w, r = drive6('run6', 8, (36, 36, 39, 39, 41, 41, 43, 43), ('x.x.x.x.x.x.x.x.', 'x.x.x.x.x.x.xxxx'), ('....x.......x...', '....x..x.x..x.xx'), ((0, 57, .5, .3), (.25, 60, .5, .3), (.5, 62, .5, .3), (.75, 67, 1.3, .32), (2, 60, .5, .3), (2.25, 63, .5, .3), (2.5, 65, .5, .3), (2.75, 70, 1.3, .32), (4, 62, .5, .3), (4.25, 65, .5, .3), (4.5, 67, .5, .3), (4.75, 72, 1.3, .32), (6, 64, .5, .3), (6.25, 67, .5, .3), (6.5, 69, .5, .3), (6.75, 74, 1.4, .34)), 3000)
    for b in range(8): cadd(o, bowed(79 + (0, 0, 3, 3, 5, 5, 7, 7)[b], BAR + .2, r, .1, .2, .10), N(b * BAR))
    return m6(o + w, .12, .92, thr=-14, ratio=3)
def ridge6(all_):
    """16 bars, 41 s: a sun comes up on what you did"""
    r = rng('ridge6', all_); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((32, 44, 56, 60, 67), (34, 46, 58, 65, 70), (36, 48, 60, 63, 67), (39, 51, 58, 62, 67)) if all_ else ((36, 48, 55, 60), (32, 44, 55, 60), (29, 41, 55, 60), (31, 43, 57, 60))
    for b in range(0, 16, 4): [cadd(o, strings(m, 4 * BAR + 2.2, r, (400, 600, 900, 1300, 1700)[k] * (1 if all_ else .7), 6) * swell(N(4 * BAR + 2.2), 2.6, 3.2)[:, None], N(b * BAR) - N(.5), (.42, .32, .26, .22, .18)[k] * (1 if all_ else .8)) for k, m in enumerate(C[b // 4])]
    if all_:
        for b in range(16): [cadd(w, pan(steel(C[b // 4][q] + (12 if C[b // 4][q] < 45 else 0), r, v, 3.), -.3), G4(b * 16 + s) + r.integers(0, 380), .26) for s, q, v in ((0, 1, .8), (6, 3, .5), (10, 4, .6))]
        for beat, m, v in ((2, 69, .6), (4, 72, .6), (6, 74, .7), (10, 79, .8), (18, 77, .6), (20, 74, .6), (22, 72, .6), (26, 74, .6), (34, 69, .6), (36, 72, .6), (38, 74, .7), (42, 82, .7), (44, 79, .7), (54, 74, .6), (58, 79, .6)): cadd(w, pan(felt(m, r, v), .2), N(beat * BEAT), .42)
    else:
        for beat, m, v in ((4, 67, .5), (8, 75, .45), (12, 74, .45), (28, 67, .4), (32, 75, .4), (36, 74, .35), (52, 67, .3), (56, 75, .3)): cadd(w, pan(damp(m, r, v), .1), N(beat * BEAT), .44)
    return m5(o * .75 + w * .9, .42, .82)
# ---------------------------------------------------------------- scenes and signs
def open6(i=0):
    """a hill at night, crickets, and the glow of something that never stops. A watch is wound; two hundred people try not to cough. 22.6 s"""
    r, n, o = new('open6', 22.6); w = np.zeros((len(o), 2)); b = b_hill(); m = N(22.6); w[:m] += b[:m] * np.clip(T(m) / 2.5, 0, 1)[:, None] * .5; q = lambda s, at, p, g: cadd(w, pan(s, p), N(at), g)
    [q(ratchet(k), 1.2 + .34 * k, -.3, .10) for k in range(5)]; q(cloth(N(1.), r, 0, .7, .7), 5.2, .5, .08); q(clack(N(.3), 1500, r, 0, .01, 7), 6.6, .3, .08); q(chains(2), 11.4, -.6, .08); [q(lp(press6(k), 260, 1), a, .1, .20) for k, a in enumerate((8.6, 11.16, 13.72, 16.28, 18.84))]
    ch(o, (36, 43), .2, 9., r, .28, 3., 3.4); ch(o, (32, 44, 51), 8.6, 8., r, .30, 1., 3.); ch(o, (31, 43, 53, 58), 15.6, 6.8, r, .28, 2., 2.4); cadd(o, brass(43, 5., r, 2., 2., 900), N(8.8), .16); [cadd(o, steel(m_, r, v, 3.), N(a), .34) for a, m_, v in ((2.2, 55, .5), (2.84, 58, .5), (3.48, 62, .5), (8.6, 48, .8), (14.6, 55, .5), (15.24, 58, .5), (15.88, 62, .5), (19.2, 57, .6), (19.84, 60, .6), (20.48, 62, .6))]
    o += w * .9; return play3(o, n, .5, 1.6, ((0, 0), (4.2, 0), (5., -5), (20., -5), (21., 0), (22.6, 0)))
def awe6(i=0):
    """the doors, and then the size of it"""
    r, n, o = new('awe6', 11.); cadd(o, boom(r, 32, 1.2, .5), 0, 1.); ch(o, (36, 48, 55, 60, 67), 0, 9.6, r, .28, .5, 4.4); [cadd(o, brass(m, 6., r, 1.4, 2.6, 1500), N(.4 + .5 * k), g) for k, (m, g) in enumerate(((48, .3), (55, .26), (63, .22), (67, .22)))]; ch(o, (79, 82), 2., 7.4, r, .10, 2., 3.4); return play3(o, n, .7, 3.4)
def door6(i=0): r, n, o = new('door6', 9.); ch(o, (32, 44, 56), 0, 8., r, .30, .8, 3.8); [cadd(o, brass(m, s, r, .15, 1., 1300), N(a), .24) for a, m, s in ((.4, 57, .8), (1.04, 60, .8), (1.68, 62, 1.6), (3., 67, 3.6))]; return play3(o, n, .7, 3.)
def left6(i=0): r, n, o = new('left6', 10.); ch(o, (36, 43), .1, 8.8, r, .30, 1.6, 4.); [cadd(o, damp(m, r, v), N(a), .5) for a, m, v in ((.6, 67, .6), (2.1, 75, .5), (3.7, 74, .4))]; ch(o, (61,), 4.6, 4.6, r, .10, 2., 2.4); return play3(o, n, .8, 4.)
def stop6(i=0): r, n, o = new('stop6', 9.); cadd(o, boom(r, 26, 1.8, .2), 0, 1.); ch(o, (24, 36, 37), .1, 8.4, r, .30, 1.4, 4.); [cadd(o, glassy(m, 5., r, 2.), N(a), .10) for a, m in ((2.4, 79), (3.04, 87), (3.68, 86), (4.32, 81))]; return play3(o, n, .8, 3.4)
def rise6(i=0): r, n, o = new('rise6', 11.6); [cadd(o, brass(m, 3.6, r, .5, 1.6, 1200 + 200 * k), N(1.6 * k), .34) for k, m in enumerate((31, 36, 43, 44, 50))]; [cadd(o, boom(r, 34, .6, 1.), N(1.6 * k), .8) for k in range(6)]; ch(o, (36, 48, 49, 55), 6.4, 5., r, .32, 2.2, 1.6); cadd(o, anvil(r, 160), N(9.), .8); return play3(o, n, .5, 1.6)
def crit6(i=0): r, n, o = new('crit6', 5.4); cadd(o, boom(r, 32, .9, 1.), 0, 1.1); [cadd(o, brass(m, 2.8, r, .02, 1.6, 1900), 0, g) for m, g in ((36, .4), (48, .3), (55, .26), (62, .24), (67, .22))]; cadd(o, anvil(r, 210), 0, .6); return play3(o, n, .5, 2.)
def end6(i=0): r, n, o = new('end6', 14.); ch(o, (36, 43, 60), .2, 12.6, r, .30, 2.4, 5.); [cadd(o, damp(m, r, v), N(a), .55) for a, m, v in ((1.4, 67, .7), (3.2, 75, .6), (5.2, 74, .5))]; ch(o, (63, 67), 6., 6.6, r, .12, 2.4, 3.6); return play3(o, n, .85, 5.)     # three notes of four: it was eleven minutes old
def off6(i=0): r, n, o = new('off6', 9.); cadd(o, boom(r, 32, 1., .4), 0, .8); ch(o, (32, 44, 56, 60, 67), 0, 8., r, .30, .4, 4.); [cadd(o, brass(m, s, r, .12, 1., 1500), N(a), .28) for a, m, s in ((.2, 57, .7), (.84, 60, .7), (1.48, 62, 1.2), (2.7, 67, 3.8))]; return play3(o, n, .7, 3.)
def sun6(i=0): r, n, o = new('sun6', 11.); [cadd(o, strings(m, 9.6, r, br, 7) * swell(N(9.6), 3., 4.)[:, None], N(at), g) for m, br, at, g in ((32, 400, 0, .5), (44, 700, .3, .4), (56, 1100, 1., .3), (63, 1600, 2., .24), (67, 2100, 3., .2))]; return play3(o, n, .6, 3.6)
def stage6(i=0): r, n, o = new('stage6', 4.6); [cadd(o, steel(m, r, v, 3.), N(a), .42) for a, m, v in ((0, 48, .8), (BEAT, 55, .7), (2 * BEAT, 63, .7))]; cadd(o, anvil(r, 260), 0, .2); ch(o, (36, 55), 0, 4.4, r, .26, .7, 2.6); return play3(o, n, .8, 1.6)
