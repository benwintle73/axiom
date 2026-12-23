"""Score of chapter 3, 'Resistance'. Same key, same beat (.64 s), same two tunes: ECHO asks (G E flat D A), ANSWER answers (A C D G). Until now they were played by one person at a time. Here, for the first time, there are enough people to play them together.
dark      a station with no light in it: one low bowed fifth, and the first two notes of the question from the far end           stalk  it plays one step after you
iron      fights below ground: rails, grilles, a boiler; the bass walks with the machines' feet                                    home   the answer in E flat, on a felt piano that has been carried down the stairs
d1..d5    one piece in five layers, a layer for a wave: the clock, the strings, the hammers, the brass, everybody. It is never finished. At 'defence:count' it stops in the middle of a bar, and that is the best thing in it
One-shots: open3, after3 (the closing scene, 22 s), and the small signs."""
from score2 import *; from metro import *
VAULT = room3('station', 5); WARM = room3('home', 5)
def m3(x, wet=.4, pk=.85, ir=None, **k): return master(x + cconv(x, VAULT if ir is None else ir) * wet * .8 + cconv(x, HALL) * wet * .5, pk, **k)
CH3 = ((39, 51, 58, 67), (32, 44, 60, 63), (36, 48, 58, 63), (34, 46, 62, 65), (39, 51, 58, 67), (29, 41, 60, 68), (32, 44, 60, 67), (34, 46, 60, 65))      # E flat and its family: for once the chords go home
G4 = lambda s: N(s * BEAT / 4)
def dark():
    """8 bars. It leaves most of the room to the room"""
    r = rng('dark'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); [cadd(o, bowed(m, 4.6 * BAR, r, 3.4, 4., g), N(b * BAR)) for b, m, g in ((0, 36, .5), (0, 43, .3), (4, 36, .5), (4, 44, .3))]; cadd(o, bowed(75, 3 * BAR, r, 3., 3., .07), N(2 * BAR)); cadd(o, bowed(74, 3 * BAR, r, 3., 3., .07), N(5.5 * BAR))
    for b, m, g in ((1, 67, .30), (1.75, 75, .24), (5, 67, .28), (5.75, 74, .22)): cadd(w, pan(glassy(m, 3.5, r, 1.4), .6), N(b * BAR), g)
    return m3(o * .7 + w * .3 + cconv(w, VAULT) * .5, .3, .8)
def stalk():
    """8 bars. A dry tap on the wood of a cello, and the same tap again where you had already stopped"""
    r = rng('stalk'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2))
    for b in range(8):
        for s in ((0, 4, 8) if b % 2 == 0 else (0, 4, 8, 12)): cadd(w, pan(body(N(.4), r, 118, .03) + clack(N(.4), 900, r, 0, .014, 7) * .3, -.25), G4(b * 16 + s), .5)
        s = 12 if b % 2 == 0 else 15; cadd(w, pan(body(N(.4), r, 104, .035) * 1.1 + clack(N(.4), 1250, r, 0, .012, 7) * .5, .55), G4(b * 16 + s) + N(.07), .62); cadd(w, pan(grains(N(.7), 60, r, .02, .2, (2200, 9500), .0014, .5), .6), G4(b * 16 + s) + N(.12), .16)
        b % 2 == 0 and [cadd(o, bowed(m, 2 * BAR + 1, r, 1.8, 2.2, g), N(b * BAR)) for m, g in ((36, .34), ((48, 49, 48, 47)[b // 2], .22), ((79, 80, 79, 78)[b // 2], .07))]
    return m3(o * .8 + w, .34, .85)
def iron3():
    """8 bars. Whatever is down here and can be hit"""
    r = rng('iron3'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); K = ('x...x..x..x.x...', 'x...x..x..x..xx.'); H = ('....x.......x...', '....x..x....x.x.'); B = (0, None, 0, 12, None, 0, None, 7, 0, None, 3, None, 0, None, 10, 12); R = (36, 36, 36, 34, 32, 32, 29, 31)
    for b in range(8):
        for s in range(16):
            at = G4(b * 16 + s); K[b % 2][s] == 'x' and cadd(o, boom(r, 49, .18, 1.), at, .9)
            if H[b % 2][s] == 'x': cadd(w, pan(iron(r, r.uniform(210, 260), .24), r.uniform(-.4, .4)), at, .42); cadd(o, snare(r), at, .34)
            s % 2 == 0 and cadd(o, pan(tick(r, 4600 if s % 4 else 3300, .010), .5 * (-1) ** (s // 2)), at + r.integers(0, 120), .16 * (1, .5, .8, .5)[(s // 2) % 4])
            if B[s] is not None: n = N(.26); m = R[b] + (12 if R[b] < 35 else 0) + B[s]; x = sat(lp(saw(HZ(m), n, r) + saw(HZ(m), n, r, .007) + .6 * saw(HZ(m - 12), n, r), 1300 if s % 4 == 0 else 760) * env(n, .003, .09) * 1.7, 2.2); cadd(o, x, at, .44)
        b % 2 or cadd(o, brass(R[b] + (12 if R[b] < 35 else 0), 2 * BAR, r, .7, 1.6, 900), N(b * BAR), .20); b % 4 == 3 and [cadd(w, pan(boom(r, 90 - 6 * k, .09, .8), .6 * (-1) ** k), G4(b * 16 + 12 + k), .5) for k in range(4)]
    return m3(o + w, .16, .92, thr=-14, ratio=3)
def home3():
    """16 bars, 41 s. Somebody plays with one hand while they eat with the other. The answer comes whole for the first time, and then the question under it, and they turn out to be the two halves of a lullaby"""
    r = rng('home3'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2))
    for b in range(16):
        c = CH3[b % 8]; [cadd(o, strings(m, BAR + 1.6, r, (460, 700, 900, 1100)[k], 5) * swell(N(BAR + 1.6), 1.1, 1.5)[:, None], N(b * BAR) - N(.4), (.40, .36, .26, .22)[k]) for k, m in enumerate(c)]
        for q, k in ((0, 1), (1, 2), (2, 3), (3, 2)): (b % 4 != 3 or q < 2) and cadd(w, pan(felt(c[k] + (12 if c[k] < 50 else 0), r, .42, 3.), -.2), N((b * 4 + q) * BEAT) + r.integers(0, 1100), .28)
    for beat, m, v in ((4, 69, .55), (5.5, 72, .55), (7, 74, .65), (8, 67, .7), (20, 69, .55), (21.5, 72, .6), (23, 74, .7), (24, 79, .8), (28, 77, .5), (30, 75, .55), (36, 67, .7), (37.5, 75, .7), (39, 74, .65), (40, 69, .6), (44, 69, .5), (45.5, 72, .55), (47, 74, .6), (48, 67, .75), (56, 67, .5), (58, 70, .5), (60, 75, .6)): cadd(w, pan(felt(m, r, v), .15), N(beat * BEAT) + r.integers(0, 900), .46)
    return master(o * .55 + cconv(o, WARM) * .25 + w * .9 + cconv(w, WARM) * .45 + cconv(w, HALL) * .3, .82)
DR = (36, 36, 32, 32, 34, 34, 31, 31)
def d1():
    """wave 1: the station clock, and hearts"""
    r = rng('d1'); o = np.zeros((L8, 2))
    for b in range(8):
        for s in range(8): cadd(o, pan(clack(N(.3), 1480 if s % 2 == 0 else 1120, r, 0, .016, 8, .8) * .5 + body(N(.3), r, 200, .02) * .6, .35 * (-1) ** s), G4(b * 16 + 2 * s), (.52, .28)[s % 2])
        for s, a in ((0, 1.), (2, .5), (8, .9), (10, .45)): cadd(o, beat2(r, 45, .22), G4(b * 16 + s), a * .8)
        for s in (0, 6, 12): n = N(.7); m = DR[b] + 12; cadd(o, lp(saw(HZ(m), n, r) + saw(HZ(m - 12), n, r) * .7, 620) * env(n, .005, .2), G4(b * 16 + s), .42)
    return m3(o, .2, .85)
def d2():
    """wave 2: strings at one figure, low, all together, bows short because there is no room"""
    r = rng('d2'); o = np.zeros((L8, 2)); F = (0, 0, 7, 0, 3, 0, 7, 8, 0, 0, 7, 0, 3, 2, 0, -1)
    for b in range(8):
        for s in range(16): n = N(.26); m = DR[b] + 12 + F[s] - (1 if F[s] == 3 and DR[b] in (32, 34) else 0) * -1; a = (1, .5, .72, .55)[s % 4]; x = (strings(m, .26, r, 1500 + 1500 * a, 4) + strings(m + 12, .26, r, 2400 + 1200 * a, 3) * .55) * env(n, .006, .075)[:, None]; cadd(o, x, G4(b * 16 + s), a * .8)
        b % 2 == 0 and cadd(o, bowed(DR[b] + 24, 2 * BAR + .6, r, .8, 1.4, .30), N(b * BAR))
    return m3(o, .2, .86, thr=-15, ratio=2.6)
def d3():
    """wave 3: hammers. Everything the workshop has, and eight hands. 4 bars"""
    r = rng('d3'); o = np.zeros((L8 // 2, 2)); w = np.zeros((L8 // 2, 2)); K = 'x..x..x...x.x...'; T_ = '..x..x..x..x..xx'
    for b in range(4):
        for s in range(16):
            at = G4(b * 16 + s); K[s] == 'x' and cadd(o, boom(r, 48, .2, 1.1), at, .85); T_[s] == 'x' and cadd(w, pan(boom(r, 86 + 11 * (s % 3), .09, .9), .7 * (-1) ** s), at, .38); s in (4, 12) and (cadd(o, snare(r), at, .5), cadd(w, pan(iron(r, 300, .16), .3 * (-1) ** b), at, .36))
            cadd(o, pan(tick(r, 6200 if s % 2 else 4400, .008), .45 * (-1) ** s), at + r.integers(0, 110), .15 * (1, .4, .7, .5)[s % 4])
        if b % 4 == 3: [cadd(w, pan(clack(N(.4), 640, r, 0, .05, 12) + body(N(.4), r, 140, .03), .5 * (-1) ** k), G4(b * 16 + 8 + k), .22 + .05 * k) for k in range(8)]
    return m3(o + w, .15, .92, thr=-14, ratio=3)
def d4():
    """wave 4 and 5: brass, and the question in the violas, asked faster than anybody can answer"""
    r = rng('d4'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2))
    for b in range(8):
        m = DR[b] + (12 if DR[b] < 35 else 0); [cadd(o, pan(brass(m + q, d * BEAT, r, .04, .3, 1700), p), N((b * 4 + at) * BEAT), .34) for at, d, q, p in ((0, 1.4, 0, -.2), (1.5, 1.2, 0, .2), (3, .9, 7 if b % 2 else 3, 0))]
        for s in range(16): n = N(.24); x = strings((67, 75, 74, 69)[s % 4] - (0, 0, 0, 0, 2, 2, 0, 1)[b] * (s % 4 == 3), .24, r, 3200, 4) * env(n, .005, .065)[:, None]; cadd(w, x, G4(b * 16 + s), .40 if s % 4 == 0 else .27)
    return m3(o + w, .24, .9, thr=-14, ratio=2.8)
def d5():
    """the last wave: everybody. Answer on top, question underneath, in canon, over a pedal that will not move. Written so that there is no good place to stop it"""
    r = rng('d5'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2))
    for rep in range(2):
        for k in range(4):
            at = N((rep * 4 + k) * BAR); a = ANSWER[k]; e = ECHO[k]; [cadd(o, strings(a + q, BAR + .5, r, 4400, 6) * swell(N(BAR + .5), .1, .5)[:, None], at, g) for q, g in ((12, .46), (0, .44))]; cadd(o, strings(e - 12, BAR + .5, r, 3000, 5) * swell(N(BAR + .5), .1, .5)[:, None], at + N(2 * BEAT), .5); cadd(o, pan(brass(e - 12, 2 * BEAT, r, .06, .5, 2200), -.35), at + N(2 * BEAT), .30); cadd(o, pan(brass(a - 12, BAR, r, .06, .7, 2000), .35), at, .28)
    for b in range(8):
        cadd(o, brass(36, BAR * 1.02, r, .05, .5, 1300), N(b * BAR), .42)
        for s in range(16): cadd(w, pan(boom(r, 74 + 9 * (s % 4), .1, 1.), .75 * (-1) ** s), G4(b * 16 + s), (.42, .14, .26, .18)[s % 4] * (1 + .03 * s)); s in (0, 3, 6, 8, 11, 14) and cadd(w, boom(r, 44, .24, 1.2), G4(b * 16 + s), .72)
        cadd(w, pan(modal(N(2.4), np.array([392, 466, 588, 784, 1046]), [1.2, 1., .6, .6, .3], [.7, .7, .3, .6, .3], r, 0, .0012), .0), N(b * BAR), .16)
    return m3(o + w, .24, .94, thr=-13, ratio=3)
# ---------------------------------------------------------------- one-shots
def play3(o, n, wet=.6, fade=2., ride=None): o = o[:n]; x = cfilt(o + pad(conv(o, HALL), n) * wet * .6 + pad(conv(o, VAULT), n) * wet * .4, tilt); x = x * (1 if ride is None else db(np.interp(T(n), *zip(*ride)))[:, None]); return finish(norm(clip(norm(x, 1.12))), fade) * .92
def new(k, sec, more=6): return rng(k), N(sec), np.zeros((N(sec) + N(more), 2))
def open3(i=0):
    """eleven nights later. Oars, a chain, a lamp being lit under a roof; Echo's first note, and nobody to give it the second. 19.6 s"""
    r, n, o = new('open3', 19.6); t = T(len(o)); w = np.zeros((len(o), 2)); q = lambda s, at, p, g: cadd(w, pan(s, p), N(at), g)
    for k, at in enumerate((.3, 2.7, 5.2, 7.9)): q(pole(k % 2), at, (-.5, .4)[k % 2], .30 - .04 * k)
    [q(lap(k % 3), at, p, .24) for k, (at, p) in enumerate(((1.4, .3), (3.7, -.4), (6.4, .5), (9.3, -.2), (12.6, .4), (16.1, -.5)))]; q(knock(0), 8.8, -.3, .34); q(knock(1), 9.7, .2, .2); q(clack(N(1), 1300, r, 0, .05, 9) + clack(N(1), 1700, r, .11, .04, 9) * .7 + clack(N(1), 1500, r, .2, .04, 9) * .5, 10.4, .5, .12); q(lamp_on(3), 11.8, -.2, .12)
    ch(o, (36, 43), .2, 9.5, r, .34, 3., 3.6); ch(o, (32, 44), 8.6, 9., r, .32, 2.4, 3.8); ch(o, (75,), 9.6, 8., r, .08, 3., 3.); [cadd(o, damp(m, r, v), N(a), .42) for a, m, v in ((1.2, 67, .6), (6.0, 67, .5), (12.4, 69, .5), (13.7, 72, .5), (16.3, 74, .55))]; o += w * .8 + pad(conv(w[:n], room3('drain')), len(w)) * .5; return play3(o, n, .5, 1.6, ((0, 0), (4.2, 0), (5., -5), (17, -5), (19.6, -3)))
def after3(i=0):
    """Under the last scene, 22 s. Nobody wins, so nobody plays: a held fifth, one note after 'did we win?', the clock's pulse. At 14.4 they stand in front of the wall, and the home tune starts, very low, and every bar one more person knows it"""
    r, n, o = new('after3', 22.); ch(o, (36, 43), .2, 8.5, r, .28, 2.6, 3.4); ch(o, (32, 48), 7.8, 7.5, r, .26, 2.4, 3.); [cadd(o, damp(m, r, v), N(a), .44) for a, m, v in ((3.2, 67, .45), (6.2, 63, .4), (8.9, 62, .45), (12.2, 69, .45))]; a = 14.4
    for k, (c, m) in enumerate(zip(((39, 51, 58, 67), (32, 44, 60, 63), (34, 46, 58, 65)), (69, 72, 74))): [cadd(o, strings(z, 3.4, r, 700 + 500 * k, 6) * swell(N(3.4), .8, 1.1)[:, None], N(a + 2.2 * k), .14 + .05 * k) for z in c]; cadd(o, felt(m, r, .6 + .1 * k), N(a + .2 + 2.2 * k), .5); [cadd(o, felt(c[j], r, .4), N(a + .2 + 2.2 * k + .55 * j), .24) for j in (1, 2, 3)]
    [cadd(o, strings(z, 4., r, 2200, 6) * swell(N(4.), .5, 1.6)[:, None], N(a + 6.6), .22) for z in (39, 51, 58, 67, 70)]; cadd(o, felt(67, r, .8), N(a + 6.6), .5); return play3(o, n, .6, .9, ((0, -4), (14, -4), (17, -1), (22, 1)))
def title3(i=0):
    """AXIOM, chapter 3. The answer in the whole orchestra, twice as slow as it wants to be; under it the clock; and at the very end one small servo"""
    r, n, o = new('title3', 5.2); cadd(o, boom(r, 34, .9, .8), 0, .8); [cadd(o, strings(m, 4.4, r, 1900, 6) * swell(N(4.4), .05, 3.)[:, None], 0, .24) for m in (39, 51, 58, 63, 67)]; [(cadd(o, strings(m + 12, 1.6, r, 3600, 6) * swell(N(1.6), .06, .8)[:, None], N(.64 * k), .28), cadd(o, felt(m, r, .9), N(.64 * k), .5)) for k, m in enumerate(ANSWER)]; [cadd(o, st(ck(k)), N(.64 * k), .16) for k in range(6)]; x = play3(o, n, .7, 1.6); x[N(4.25):N(4.25) + N(.24)] += pan(turn(3), .25) * .20; return x
def stage3(i=0): r, n, o = new('stage3', 4.4); cadd(o, felt(67, r, .7), 0, .5); cadd(o, felt(72, r, .6), N(BEAT), .45); ch(o, (36, 55), 0, 4.2, r, .28, .7, 2.6); return play3(o, n, .8, 1.4)
def enter3(i=0):
    """the doors open and there is no other side"""
    r, n, o = new('enter3', 6.2); cadd(o, boom(r, 31, 1.6, .3), 0, .9); ch(o, (24, 36, 43), .1, 6.4, r, .34, 1.6, 4.); ch(o, (79, 80), 1.2, 5., r, .07, 2., 2.6); cadd(o, pan(glassy(67, 4., r, 1.6), .5), N(2.2), .13); return play3(o, n, 1.1, 2.4)
def lit3(i):
    """a platform comes back. Three of them make one sentence: up, further up, and home"""
    r, n, o = new(('lit3', i), 4.9 if i < 2 else 7.2); c = ((32, 44, 51, 60, 63), (34, 46, 53, 62, 65), (39, 51, 58, 63, 67))[i]; at = .75; [cadd(o, strings(m, 4.6 + i, r, 1800 + 900 * i, 6) * swell(N(4.6 + i), .5, 3.)[:, None], N(at), .24) for m in c]; [cadd(o, pan(glassy(m + 12, 2.6, r, 1.1), p), N(at + .16 * k), .15) for k, (m, p) in enumerate(zip(c[1:], (-.6, -.2, .2, .6)))]; cadd(o, boom(r, 40, .7, .5), N(at), .5); T3 = ((69, 72), (72, 74), (69, 72, 74, 79))[i]; [cadd(o, felt(m, r, .9), N(at + .64 * (k + 1)), .5) for k, m in enumerate(T3)]
    if i == 2: [cadd(o, strings(m, 5., r, 3600, 6) * swell(N(5.), .5, 3.)[:, None], N(at + 2.56), .22) for m in (39, 46, 55, 63, 70, 75, 79)]; cadd(o, boom(r, 36, .9, .7), N(at + 2.56), .7)
    return play3(o, n, .8, 2.2)
def wave3(i): r, n, o = new(('wave3', i), 3.4); m = (36, 39)[i]; [cadd(o, pan(brass(m + q, 2.4, r, .03, 1.8, 1500), p), 0, .32) for q, p in ((0, -.3), (7, .3), (12, 0))]; cadd(o, boom(r, 40, .5, 1.2), 0, 1.); cadd(o, iron(r, 190, .5), 0, .35); return play3(o, n, .6, 1.4)
def big3(i=0): r, n, o = new('big3', 4.8); [cadd(o, pan(brass(m, d, r, .02, .5, 1500), p), N(a), .4) for a, d, m, p in ((0, 1.1, 36, -.2), (1.28, 1.1, 37, .2), (2.56, 2.2, 34, 0), (2.56, 2.2, 22, 0))]; [cadd(o, boom(r, 38, .5, 1.3), N(a), 1.) for a in (0, 1.28, 2.56)]; cadd(o, iron(r, 150, .7), N(2.56), .4); return play3(o, n, .6, 1.8)
def lost3(i=0): r, n, o = new('lost3', 5.4); ch(o, (32, 44, 47), 0, 5., r, .30, .1, 3.6); ch(o, (75, 76), .1, 4.6, r, .14, .6, 3.2); cadd(o, boom(r, 34, .9, .8), 0, .9); cadd(o, damp(67, r, .6), N(.9), .42); cadd(o, damp(62, r, .5), N(2.2), .4); return play3(o, n, .8, 2.2)
def death3(i=0): r, n, o = new('death3', 4.2); cadd(o, boom(r, 32, .9, .5), 0, 1.); ch(o, (36, 37, 48), .02, 4.6, r, .34, .02, 3.8); x = pad(conv(dust(3), VAULT).mean(1), n); cadd(o, st(x), N(.4), .4); cadd(o, damp(67, r, .4), N(1.4), .3); return lp(play3(o, n, .6, 1.6), 5200, 1)
