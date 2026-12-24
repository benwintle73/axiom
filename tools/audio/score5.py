"""Score of chapter 5, 'The Long Road'. Same key, same beat (.64 s), same two tunes: ECHO asks (G E flat D A), ANSWER answers (A C D G). A train has its own drummer, so the music counts in wheels: long-short, long-short.
leave    sixteen bars of getting away with it: plucked, brushed, a horn that dares one phrase           run5    they run beside you: strings in six against the wheels
toll5    iron and low brass; something without a driver                                                    dark5m  almost nothing. A held breath in two notes, and a heart
haul5    the last trailer. The question, over and over, one step higher every time, and no landing          red5a   morning with everybody in it      red5b   the same morning, thirty-one short
One-shots: open5 (22.6 s) and the signs."""
from score4 import *; from road import *
WET = room5('deck', 3)
def m5(x, wet=.4, pk=.85, **k): return master(x + cconv(x, WET) * wet * .6 + cconv(x, HALL) * wet * .9, pk, **k)
def brush(r, v=1., tau=.05): n = N(.3); return bp(noise(n, r), 900, 7000, 1) * env(n, .008, tau) * v
def steel(m, r, v=1., sec=2.2):
    """a guitar with old strings, played with the flat of the thumb"""
    n = N(sec); t = T(n); f = HZ(m); y = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .00016 * k * k) * t + r.uniform(0, 6)) * np.exp(-t * (1.1 + .75 * k) * (f / 150) ** .4) * abs(np.sin(np.pi * k * .19)) / k ** .95 for k in range(1, 15) if f * k < 9000); return (y * np.minimum(1, t / .0015) + bp(noise(n, r), 1200, 5200, 1) * env(n, .0004, .006) * .4) * v
def wheels(o, r, b, g=.4): [cadd(o, skin(r, f, .10, a), G4(b * 16 + s) + N(d), g) for s, d, f, a in ((0, 0, 58, 1.), (0, .115, 62, .7), (8, 0, 58, .8), (8, .115, 62, .55))]
def leave():
    """16 bars, 41 s"""
    r = rng('leave5'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((36, 55, 60, 63, 70), (36, 55, 60, 63, 67), (32, 51, 60, 63, 67), (34, 53, 58, 62, 69), (36, 55, 60, 63, 70), (39, 55, 58, 63, 67), (32, 51, 60, 65, 67), (31, 50, 59, 62, 65)); P = (0, 2, 3, 1, 4, 3, 2, 3)
    for b in range(16):
        c = C[b // 2]; wheels(o, r, b, .34)
        for s in range(8): cadd(w, pan(steel(c[P[s]] + (12 if c[P[s]] < 36 else 0), r, (1, .5, .7, .5, .8, .5, .7, .45)[s]), -.35 + .1 * (s % 3)), G4(b * 16 + s * 2) + r.integers(0, 380), .30)
        for s in (4, 12): cadd(w, pan(brush(r, 1.), .35), G4(b * 16 + s), .22)
        for s in range(2, 16, 4): cadd(w, pan(brush(r, .5, .02), .4), G4(b * 16 + s), .14)
        b % 2 == 0 and [cadd(o, strings(m, 2 * BAR + 1.6, r, (420, 700, 1000)[k], 5) * swell(N(2 * BAR + 1.6), 1.4, 1.6)[:, None], N(b * BAR) - N(.3), (.40, .22, .16)[k]) for k, m in enumerate((c[0], c[1], c[3]))]
    for b, m, s in ((8, 57, 1.2), (8.5, 60, 1.2), (9, 62, 2.4), (10, 67, 4.6), (12, 57, 1.2), (12.5, 60, 1.2), (13, 63, 2.2), (14, 62, 4.2)): cadd(o, brass(m, s, r, .25, 1., 1000), N(b * BAR), .15)
    for beat, m, v in ((6, 74, .5), (14, 72, .5), (22, 79, .5), (30, 74, .5), (46, 82, .5), (54, 79, .45), (62, 74, .5)): cadd(w, pan(felt(m, r, v), .3), N(beat * BEAT), .30)
    return m5(o * .85 + w, .3, .85)
def run5():
    """8 bars. Six against four: their legs and your wheels"""
    r = rng('run5'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); B = (36, 36, 39, 39, 32, 32, 34, 31); F = (0, 7, 12, 15, 12, 7, 0, 7, 14, 15, 14, 7); K = ('x...x.x...x.x...', 'x...x.x...x.x.xx')
    for b in range(8):
        for q in range(12): at = N(b * BAR) + N(q * BAR / 12); m = B[b] + 12 + F[q]; a = 1 if q % 6 == 0 else .72 if q % 3 == 0 else .5; cadd(o, (strings(m, .26, r, 1500 + 1500 * a, 4) + strings(m + 12, .26, r, 2600, 3) * .4) * env(N(.26), .005, .07)[:, None], at, a * .66); q % 2 and cadd(w, pan(tick(r, 6400, .006), .5 * (-1) ** (q // 2)), at, .11)
        for s in range(16): at = G4(b * 16 + s); K[b % 2][s] == 'x' and (cadd(o, skin(r, 60, .20, 1.), at, .75), cadd(o, boom(r, 47, .14, .9), at, .5)); s in (4, 12) and (cadd(w, pan(snare(r), .15), at, .34), cadd(w, pan(iron(r, 420, .10), -.4), at, .14)); s % 4 == 2 and cadd(w, pan(brush(r, .8, .03), .4), at, .22)
        b % 2 == 0 and (cadd(o, brass(B[b] + 12, 2 * BAR, r, .4, 1.6, 1100), N(b * BAR), .22), cadd(o, bowed(B[b] + 36 + (3 if b == 4 else 0), 2 * BAR + .5, r, .7, 1.3, .12), N(b * BAR)))
        b % 4 == 3 and [cadd(w, pan(skin(r, 160 - 12 * k, .11, .9), .7 * (-1) ** k), G4(b * 16 + 10 + k), .46) for k in range(6)]
    for b, m, s in ((0, 72, .6), (.25, 78, .6), (.5, 77, 1.6), (4, 72, .6), (4.25, 78, .6), (4.5, 77, 1.), (5, 75, 1.8), (7, 74, 1.8)): cadd(o, brass(m - 12, s, r, .04, .5, 2100), N(b * BAR), .20)
    return m5(o + w, .14, .92, thr=-14, ratio=2.9)
def toll5():
    """8 bars. It has a horn, and the horn is the tune"""
    r = rng('toll5'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); B = (36, 36, 37, 37, 34, 34, 32, 31); K = ('x.....x.x.....x.', 'x.....x.x..x..xx')
    for b in range(8):
        for s in range(16):
            at = G4(b * 16 + s); K[b % 2][s] == 'x' and (cadd(o, boom(r, 43, .22, 1.1), at, .8), cadd(o, skin(r, 54, .24, 1.), at, .5)); s in (4, 12) and (cadd(w, pan(iron(r, 260, .24), .25), at, .34), cadd(w, st(snare(r)), at, .30))
            s % 2 == 0 and cadd(o, sat(lp(saw(HZ(B[b] + 12), N(.24), r) + saw(HZ(B[b]), N(.24), r, .006), (1500, 700, 1100, 700)[(s // 2) % 4]) * env(N(.24), .003, .09) * 1.7, 2.2), at, .42); s % 2 and cadd(w, pan(tick(r, 5000, .009), .5 * (-1) ** (s // 2)), at, .10)
        if b % 2 == 0: [cadd(o, brass(m, 1.5, r, .03, .6, 1700), N(b * BAR), g) for m, g in ((B[b] + 12, .34), (B[b] + 19, .22), (B[b] + 27, .16))]; [cadd(o, brass(m, 1.9, r, .05, 1., 1200), N((b + 1) * BAR + BEAT * 2), g) for m, g in ((B[b] + 13, .24), (B[b] + 19, .16))]
        cadd(o, bowed((67, 67, 68, 68, 65, 65, 63, 62)[b] + 12, BAR + .3, r, .2, .4, .10), N(b * BAR))
    return m5(o + w, .16, .92, thr=-14, ratio=3)
def dark5m():
    """8 bars. There is a heart in it. It is yours"""
    r = rng('dark5m'); o = np.zeros((L8, 2)); [cadd(o, bowed(m, 4.6 * BAR, r, 3.6, 4., g), N(b * BAR)) for b, m, g in ((0, 24, .5), (0, 36, .34), (0, 37, .10), (4, 24, .5), (4, 36, .34), (4, 42, .09))]
    for b in range(8): [cadd(o, beat2(r, 42, .15), N(b * BAR + s * BEAT), g) for s, g in ((0, .34), (.42, .22), (2, .30), (2.42, .19))]
    for b, m in ((1.5, 91), (3.5, 90), (5.5, 86), (7.2, 81)): cadd(o, pan(glassy(m, 4., r, 1.4), .7 * (-1) ** int(b)), N(b * BAR), .035)
    return m5(o, .5, .82)
def haul5():
    """8 bars. ECHO's question on everything that can hold a note; each pair of bars a step up. It must not land: the player does that"""
    r = rng('haul5'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); Q = (67, 75, 74, 69); U = (0, 0, 1, 1, 3, 3, 5, 5); B = (36, 36, 37, 37, 39, 39, 41, 43)
    for b in range(8):
        for s in range(16):
            at = G4(b * 16 + s); m = Q[(s // 2) % 4] + U[b]; s % 2 == 0 and cadd(o, (strings(m, .34, r, 2200, 4) + strings(m - 12, .34, r, 1500, 4) * .8) * env(N(.34), .008, .12)[:, None], at, (.5, .36, .42, .34)[(s // 2) % 4]); s % 2 and cadd(o, strings(m - 12, .2, r, 1300, 3) * env(N(.2), .005, .05)[:, None], at, .24)
            s in (0, 3, 6, 8, 11, 14) and (cadd(o, skin(r, 58, .2, 1.), at, .62), cadd(o, boom(r, 45, .16, .8), at, .42)); s in (4, 12) and cadd(w, pan(iron(r, 340, .14), .3), at, .24); cadd(w, pan(tick(r, 7000 if s % 4 else 4200, .005), .4), at, .11 if s % 4 else .2)
        cadd(o, brass(B[b] if B[b] > 36 else B[b] + 12, BAR + .2, r, .25, .5, 900 + 110 * b), N(b * BAR), .26); cadd(o, bowed(79 + U[b], BAR + .2, r, .4, .3, .09), N(b * BAR))
    for k in range(8): cadd(w, pan(skin(r, 90 + 9 * k, .1, .9), .6 * (-1) ** k), G4(7 * 16 + 8 + k), .3 + .03 * k)
    return m5(o + w, .16, .92, thr=-14, ratio=3)
def red5(all_):
    """16 bars, 41 s: a long chord with a sun under it"""
    r = rng('red5', all_); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); C = ((32, 44, 56, 60, 67), (34, 46, 58, 62, 69), (36, 48, 55, 63, 70), (31, 43, 55, 58, 62)) if all_ else ((32, 44, 55, 60), (29, 41, 56, 60), (36, 48, 55, 62), (31, 43, 55, 59))
    for b in range(0, 16, 4): [cadd(o, (strings if all_ else lambda m, s, r, br, v: bowed(m, s, r, .1, .1, 1.))(m, 4 * BAR + 2., r, (420, 640, 900, 1200, 1500)[k], 6) * swell(N(4 * BAR + 2.), 2.6, 3.2)[:, None], N(b * BAR) - N(.5), (.42, .34, .26, .22, .18)[k] * (1 if all_ else .8)) for k, m in enumerate(C[b // 4])]
    if all_:
        for b in range(16): wheels(o, r, b, .16); [cadd(w, pan(steel(C[b // 4][q] + (12 if C[b // 4][q] < 45 else 0), r, v), -.3), G4(b * 16 + s) + r.integers(0, 380), .24) for s, q, v in ((0, 1, .9), (4, 3, .5), (6, 4, .6), (10, 3, .5), (12, 2, .5))]
        for beat, m, v in ((4, 69, .6), (6, 72, .6), (8, 74, .7), (12, 79, .7), (36, 69, .55), (38, 72, .6), (40, 74, .65), (44, 81, .6), (46, 79, .6), (60, 74, .5)): cadd(w, pan(felt(m, r, v), .2), N(beat * BEAT), .42)
    else:
        for beat, m, v in ((4, 67, .5), (12, 75, .45), (20, 74, .45), (36, 67, .4), (44, 75, .4), (52, 74, .35)): cadd(w, pan(damp(m, r, v), .1), N(beat * BEAT), .44)      # it never gets to its last note
    return m5(o * .75 + w * .85, .42, .82)
# ---------------------------------------------------------------- scenes and signs
def open5(i=0):
    """a freight yard, midnight: people climbing on, chains, a door dropped home, and then a big diesel that has been waiting a year. 22.6 s"""
    r, n, o = new('open5', 22.6); w = np.zeros((len(o), 2)); q = lambda s, at, p, g: cadd(w, pan(s, p), N(at), g)
    for k in range(9): q(ladder(k), 1.0 + .74 * k + r.uniform(0, .2), r.uniform(-.7, .7), .08)
    q(chains(0), .5, -.6, .20); q(chains(1), 5.4, .5, .22); q(timber(0), 8.6, -.3, .22); q(cloth(N(1.2), r, .1, .8, .8), 3.1, .3, .10); q(clack(N(1.), 210, r, .0, .10, 13), 12.4, .4, .30); [q(drip(k % 6), a, p, .16) for k, (a, p) in enumerate(((.8, .6), (3.9, -.7), (7.2, .2), (10.8, -.4), (14.3, .7)))]
    e = diesel(); m = N(7.); u = np.concatenate([e, e])[:m]; c = np.zeros(m); [cadd(c, body(N(.2), r, 70, .03, .002) + clack(N(.2), 700, r, 0, .02, 6) * .3, N(.17 * k), .5) for k in range(9)]; q(c + u * np.clip((T(m) - 1.4) / .7, 0, 1) * np.clip((7. - T(m)) / 2.5, 0, 1) * .55, 14.9, .05, .42)
    ch(o, (36, 43), .2, 10., r, .30, 3., 3.6); ch(o, (32, 44, 51), 8.6, 8.4, r, .28, 2.6, 3.); ch(o, (34, 46, 53, 62), 16.2, 6.4, r, .26, 2.2, 2.2); [cadd(o, steel(m, r, v, 3.), N(a), .36) for a, m, v in ((1.6, 55, .6), (2.24, 60, .5), (2.88, 63, .5), (6.2, 55, .6), (6.84, 60, .5), (7.48, 62, .5), (11.4, 51, .6), (12.04, 60, .5), (12.68, 63, .5), (17.6, 58, .7), (18.24, 62, .6), (18.88, 65, .6), (19.52, 69, .7))]
    o += w * .85 + pad(conv(w[:n], room5('deck')), len(w)) * .4; return play3(o, n, .5, 1.6, ((0, 0), (4.2, 0), (5., -5), (19.4, -5), (20.6, 0), (22.6, 0)))
def out5(i=0): r, n, o = new('out5', 8.); ch(o, (36, 48, 55, 63), 0, 7., r, .30, .8, 3.); ch(o, (70, 74), 1.2, 6., r, .14, 1.4, 3.); [cadd(o, steel(m, r, .9, 3.), N(a), .36) for a, m in ((.0, 48), (.32, 55), (.64, 60), (.96, 63), (1.28, 70))]; return play3(o, n, .6, 2.6)
def see5(i=0): r, n, o = new('see5', 6.4); ch(o, (36, 37, 43), 0, 5.6, r, .30, .5, 3.); [cadd(o, skin(r, 120 - 4 * k, .1, .5 + .05 * k), N(1.2 + .16 * k), .4) for k in range(12)]; cadd(o, brass(54, 2.4, r, .6, 1.4, 1200), N(1.6), .16); return play3(o, n, .5, 2.)
def horns5(i=0): r, n, o = new('horns5', 5.); [cadd(o, brass(m, 2.6, r, .02, 1.2, 1900), 0, g) for m, g in ((36, .5), (43, .34), (49, .24), (55, .2))]; cadd(o, boom(r, 38, .6, 1.), 0, 1.); cadd(o, iron(r, 220, .4), 0, .4); return play3(o, n, .5, 2.)
def under5(i=0): r, n, o = new('under5', 9.); cadd(o, boom(r, 27, 1.4, .1), 0, .8); ch(o, (24, 36, 42), .1, 8.4, r, .30, 2.4, 3.6); [cadd(o, glassy(m, 4., r, 1.8), N(a), .09) for a, m in ((1.2, 91), (3.1, 90), (5., 85))]; return play3(o, n, .7, 3.)
def heave5(i=0): r, n, o = new('heave5', 6.); cadd(o, boom(r, 30, 1.1, 1.), 0, 1.1); ch(o, (31, 43, 44, 50), 0, 5.4, r, .34, .02, 3.6); cadd(o, brass(55, 3., r, .5, 1.6, 1500), N(.5), .24); cadd(o, brass(56, 2.6, r, .5, 1.6, 1500), N(.9), .2); return play3(o, n, .5, 2.4)
def free5(i=0): r, n, o = new('free5', 10.5); cadd(o, boom(r, 32, 1., .4), 0, .8); ch(o, (32, 44, 56, 60, 67), 0, 9.4, r, .30, .5, 4.4); [cadd(o, brass(m, s, r, .12, 1., 1400), N(a), .26) for a, m, s in ((.3, 57, .8), (.94, 60, .8), (1.58, 62, 1.4), (2.86, 67, 4.4))]; ch(o, (74, 79), 2.9, 6.4, r, .14, 1.6, 3.4); return play3(o, n, .7, 3.4)
def cut5(i=0): r, n, o = new('cut5', 13.); ch(o, (36, 43), .2, 11., r, .30, 2.4, 5.); ch(o, (32, 44), 5.4, 7., r, .24, 2.6, 4.); [cadd(o, damp(m, r, v), N(a), .52) for a, m, v in ((1.4, 67, .6), (3.3, 75, .5), (5.2, 74, .45))]; return play3(o, n, .8, 4.6)      # three notes. The fourth is on the other side
def safe5(i=0): r, n, o = new('safe5', 5.); [cadd(o, steel(m, r, .8, 3.), N(a), .42) for a, m in ((0, 57), (.32, 60), (.64, 62), (1.28, 67))]; ch(o, (39, 51, 58), .2, 4.4, r, .24, .8, 2.6); return play3(o, n, .6, 2.)
def stage5(i=0): r, n, o = new('stage5', 4.6); [cadd(o, steel(m, r, v, 3.), N(a), .42) for a, m, v in ((0, 48, .8), (BEAT, 55, .7), (2 * BEAT, 62, .7))]; ch(o, (36, 55), 0, 4.4, r, .26, .7, 2.6); return play3(o, n, .8, 1.6)
def dawn5(i=0): r, n, o = new('dawn5', 10.); [cadd(o, strings(m, 8.8, r, br, 7) * swell(N(8.8), 2.6, 4.)[:, None], N(at), g) for m, br, at, g in ((24, 300, 0, .5), (36, 500, 0, .5), (43, 700, .3, .34), (54, 1100, 1.6, .22), (61, 1500, 2.6, .20), (66, 2000, 3.6, .14))]; cadd(o, boom(r, 30, 1.6, .1), N(.1), .7); return play3(o, n, .6, 3.4)      # it is beautiful, and it is wrong
def death5(i=0): return death4()
def title5(i=0): return title3()
