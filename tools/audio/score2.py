"""Score of chapter 2, 'The Fallen'. Same key, same beat (.64 s) and the same four notes as chapter 1, turned over.
ECHO asked: G E flat D A (score.py), a question that does not land. ANSWER: A C D G. It starts where the question stopped, climbs, and falls back to the note the question began on. In chapter 1 nobody answered.
In the suburb it is heard in halves, on a wet piano and on bowed glass, with whole bars of nothing. Button sings the question (flood.py). On the roof the strings carry both. When Button flies out they are played together, once, and fit.
still     the drowned suburb                        pulse     something is counting, felt more than heard        fight  when it finds you
circle    Hunters: C F sharp F again, on glass, going round your head
roof1..3  one build in three steps: a heart, then hands, then everybody
Everything else is a one-shot: months, flight, last, title and the small signs."""
from score import *; from flood import *
ANSWER = (69, 72, 74, 67); SEA = room2('school', 9)
CH2 = ((39, 46, 55, 62), (36, 48, 55, 63), (32, 44, 51, 60), (34, 46, 53, 60), (29, 41, 57, 60), (31, 43, 58, 62), (32, 44, 51, 63), (31, 43, 50, 60))      # E flat, C minor, A flat, B flat sus, F with the dorian A, G minor, A flat, G sus: always leaning, never arriving
def damp(m, r, vel=1., sec=6.):
    """the felt piano from chapter 1 after a winter in a flooded house: a slow warp in the pitch, less hammer, longer strings"""
    y = felt(m, r, vel * .9, sec); n = len(y); t = T(n); d = .0016 * np.sin(2 * np.pi * .7 * t + r.uniform(0, 6)) + .0004 * np.sin(2 * np.pi * 3.1 * t); y = np.interp(t - .003 - d, t, y) * .8 + y * .35; return lp(y, 3400, 1) + glassy(m + 12, sec, r, 1.1) * .035 * vel
def bowed(m, sec, r, a=1.4, b=2., g=1.):
    """a wine glass played with a wet finger, and one tired viola behind it"""
    n = N(sec); t = T(n); f = HZ(m); p = 2 * np.pi * np.cumsum(f * (1 + .0016 * np.sin(2 * np.pi * .9 * t + r.uniform(0, 6)))) / SR; e = swell(n, a, b); gl_ = (np.sin(p) + .16 * np.sin(2 * p) + .30 * np.sin(2.76 * p) * e ** 3 * .25) * (.8 + .2 * np.sin(2 * np.pi * r.uniform(3.2, 4.4) * t) * np.clip(t / 2, 0, 1)) + bp(noise(n, r), f * .98, f * 1.02) * .5; x = st(gl_ * .55) + strings(m, sec, r, 1500, 4) * .55; return x * e[:, None] * g
def m2(x, wet=.4, pk=.85, **k): return master(x + cconv(x, SEA) * wet * .6 + cconv(x, HALL) * wet * .7, pk, **k)
# ---------------------------------------------------------------- layers
def still():
    """16 bars, 41 s. A chord breathes in and out, two or three notes of the answer over it, and then nothing at all for as long as it dares. The last note comes once"""
    r = rng('still'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2))
    for bar, c, ln in ((0, CH2[0], 2.6), (4, CH2[4], 2.2), (8, CH2[2], 2.8), (12, CH2[7], 2.2)):
        for q, m in enumerate(c): cadd(o, bowed(m if m > 38 else m + 12, ln * BAR, r, 2.2, 3.4, (.26, .36, .34, .32)[q]), N(bar * BAR) + N(q * .4))
    for bar, beat, m, v in ((0, 2, 69, .62), (1, 0, 72, .55), (1, 2, 74, .7), (4, 2, 67, .5), (5, 0, 75, .62), (8, 2, 69, .6), (9, 0, 72, .55), (9, 2, 74, .72), (12, 1, 74, .5), (12, 3, 67, .66), (13, 2.5, 55, .3)): cadd(w, pan(damp(m, r, v), r.uniform(-.2, .3)), N((bar * 4 + beat) * BEAT) + r.integers(0, 1400), .62)
    x = o * .55 + w; x = cfilt(x + cconv(x, SEA) * .3 + cconv(x, HALL) * .4, tilt); return norm(clip(norm(x, 1.05)), .85)
def beat2(r, f=44, tau=.2): n = N(.9); return sat(sweep(n, f * 2.4, f, .03) * env(n, .003, tau) * 1.3, 1.8) + lp(noise(n, r), 300) * env(n, .002, .03) * 1.2      # a hand on the side of an empty boat
def hull_(r, f=None): f = f or r.uniform(170, 260); n = N(.4); return modal(n, [f, f * 1.6, f * 2.5, f * 4.1], [.06, .045, .03, .016], [1, .7, .45, .25], r, 0, .0016) + bp(noise(n, r), 300, 1800) * env(n, .001, .012) * .7
def pulse2():
    """8 bars. A low string plucked under water, a drop between; the gap before the second beat is what makes you hold still"""
    r = rng('pulse2'); o = np.zeros((L8, 2)); R = (36, 36, 39, 39, 32, 32, 31, 31)
    for b in range(8):
        for k, (s, a) in enumerate(((0, 1.), (1.5, .62), (2.5, .8), (3.5, .45))): n = N(1.2); m = R[b] + (12 if R[b] < 35 else 0); x = lp(saw(HZ(m), n, r) + saw(HZ(m + 12), n, r, .003) * .8, 420 + 500 * a) * env(n, .006, .2); cadd(o, pan(x, (-.2, .2)[k % 2]), N((b * 4 + s) * BEAT), a * .7)
        cadd(o, beat2(r), N(b * BAR), .55); cadd(o, beat2(r, 40, .14), N(b * BAR + .5 * BEAT), .34)
        for s in (1, 2.75, 3.25) if b % 2 else (1, 3): n = N(.3); f = r.uniform(900, 1500); t = T(n); cadd(o, pan(np.sin(2 * np.pi * f * (t + 2.5 * t * t)) * env(n, .001, .024), r.uniform(-.8, .8)), N((b * 4 + s) * BEAT), .16)
        b % 4 == 2 and cadd(o, bowed(60 if b < 4 else 62, 2 * BAR, r, 2., 2.4, .22), N(b * BAR))
    return m2(o, .3)
def fight():
    """8 bars. Hulls, railings and wet rope for a kit; the violas saw at one figure until it is over"""
    r = rng('fight'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); G = lambda s: N(s * BEAT / 4); R = (36, 36, 39, 39, 32, 32, 29, 31); K = ('x.....x...x.....', 'x.....x..x..x...'); H = ('....x.......x..x', '....x..x....x...'); F = (0, 3, 7, 3, 2, 3, 7, 3)
    for b in range(8):
        for s in range(16):
            at = G(b * 16 + s); K[b % 2][s] == 'x' and cadd(o, boom(r, 50, .19, .8), at, .85)
            if H[b % 2][s] == 'x': cadd(w, pan(hull_(r) * 1.3 + pad(snare(r), N(.4)) * .5, r.uniform(-.4, .4)), at, .62)
            if s % 2 == 0: n = N(.34); m = 60 + F[(s // 2) % 8] - (0, 0, 0, 0, 0, 0, 2, 1)[b]; x = strings(m, .34, r, 3000 + 1200 * (s % 8 == 0), 4) * env(n, .008, .1)[:, None]; cadd(o, x, at, .34 if s % 8 else .5); cadd(o, strings(m - 12, .34, r, 1800, 3) * env(n, .008, .1)[:, None], at, .34)
            cadd(o, pan(tick(r, 6400 if s % 2 else 4300, .007), .5 * (-1) ** s), at + r.integers(0, 130), .13 * (1, .4, .7, .4)[s % 4])
        for s in (0, 6, 10): n = N(.5); m = R[b] + (12 if R[b] < 35 else 0); x = sat(lp(saw(HZ(m), n, r) + saw(HZ(m), n, r, .006) + saw(HZ(m - 12), n, r) * .6, 900) * env(n, .003, .16) * 1.6, 2.); cadd(o, x, G(b * 16 + s), .5)
        b % 2 or cadd(o, brass(R[b] + (12 if R[b] < 35 else 0), 2 * BAR, r, .5, 2., 1000), N(b * BAR), .16)
    return m2(o + w, .22, .92, thr=-14, ratio=3)
def circle():
    """8 bars, comes with the pack. The Hunters' three notes on wet glass, walking once round your head every two bars. It never plays on the first beat, because they never come from where you look"""
    r = rng('circle'); o = np.zeros((L8, 2)); G = lambda s: N(s * BEAT / 4)
    def rub(m, sec): n = N(sec); t = T(n); p = 2 * np.pi * HZ(m) * t; return (np.sin(p) + .5 * np.sin(2.76 * p) + .25 * np.sin(5.4 * p) + bp(noise(n, r), HZ(m), HZ(m) * 5) * .8) * (.55 + .45 * np.abs(np.sin(2 * np.pi * 13 * t))) * env(n, .012, sec * .36)
    for b in range(8):
        for q in (3, 9) if b % 2 == 0 else (5, 12):
            for k, m in enumerate((60, 66, 65)): a = 2 * np.pi * (b * 16 + q + k) / 32; cadd(o, pan(rub(m + (12 if b % 4 == 3 else 0), .22 if k < 2 else 1.1), .9 * np.sin(a)), G(b * 16 + q + k), (.30, .34, .42)[k] * (.75 + .25 * np.cos(a)))
        for s in range(16): a = 2 * np.pi * (b * 16 + s) / 32; g = (1, .5, .7, 0, .8, .5, 0, .6, .9, 0, .6, .5, 0, .8, .5, .4)[s]; g and cadd(o, pan(hp(hn_wade(int(r.integers(6))), 500), .9 * np.sin(a)), G(b * 16 + s) + r.integers(0, 240), .085 * g)
        cadd(o, beat2(r, 41, .24), G(b * 16), .7); cadd(o, beat2(r, 41, .16), G(b * 16 + 3), .42); b % 2 == 0 and cadd(o, bowed(72 if b % 4 == 0 else 73, 2 * BAR + .8, r, 1.6, 1.6, .20), N(b * BAR))
    return m2(o, .32, .88, thr=-15, ratio=2.6)
RR = (36, 36, 32, 32, 39, 39, 34, 31)
def roof1():
    """8 bars. First boat. A heart, one held fifth, and strings that have not decided"""
    r = rng('roof1'); o = np.zeros((L8, 2))
    for b in range(8):
        for s, a in ((0, 1.), (.5, .55), (2, .9), (2.5, .45), (3.5, .4)): cadd(o, beat2(r, 46, .22), N((b * 4 + s) * BEAT), a * .8)
        for s in range(8): n = N(.4); m = RR[b] + (12 if RR[b] < 35 else 0) + (0, 7, 12, 7)[s % 4]; x = lp(saw(HZ(m), n, r) + saw(HZ(m), n, r, .006), 700 + 40 * s) * env(n, .005, .11); cadd(o, pan(x, .3 * (-1) ** s), N((b * 4 + s / 2) * BEAT), .34 * (1, .6, .75, .6)[s % 4])
        b % 2 == 0 and [cadd(o, bowed(m, 2 * BAR + 1., r, 1.2, 1.4, .24), N(b * BAR)) for m in ((55, 63), (56, 63), (58, 67), (58, 65))[b // 2]]
    return m2(o, .3, .88)
def roof2():
    """8 bars, on top of roof1. Second boat. Hands: hulls beaten in earnest, and the violas start Echo's question and keep starting it"""
    r = rng('roof2'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); G = lambda s: N(s * BEAT / 4); H = 'x..x..x.x.x...x.', '..x...x.x..xx.xx'
    for b in range(8):
        for s in range(16):
            H[b % 2][s] == 'x' and cadd(w, pan(hull_(r, (190, 235, 280)[s % 3]), .6 * (-1) ** s), G(b * 16 + s), .52 * (1 if s % 4 == 0 else .7)); s in (4, 12) and cadd(o, snare(r), G(b * 16 + s), .42)
            x = strings((67, 75, 74, 69)[(s // 2) % 4] - (0, 0, 0, 0, 0, 0, 2, 0)[b], .3, r, 2600 + 220 * b, 4) * env(N(.3), .006, .075)[:, None]; s % 2 == 0 and cadd(o, x, G(b * 16 + s), .42 if s % 8 == 0 else .30)
        cadd(o, brass(RR[b] + (12 if RR[b] < 35 else 0), BAR * 1.02, r, .25, .9, 900), N(b * BAR), .20)
    return m2(o + w, .24, .9, thr=-14, ratio=2.8)
def roof3():
    """8 bars, on top of both. The last stand: brass on the roots, the section high above, and the answer in long notes, all of it, over everything"""
    r = rng('roof3'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); G = lambda s: N(s * BEAT / 4)
    for k, m in enumerate(ANSWER): [cadd(o, strings(m + q, 2 * BAR + .5, r, 4200, 6) * swell(N(2 * BAR + .5), .25, .7)[:, None], N(2 * k * BAR), g) for q, g in ((0, .50), (12, .42), (-12, .3))]; [cadd(o, pan(brass(m - 12, 2 * BAR, r, .12, 1.4, 1900), p), N(2 * k * BAR), .24) for p in (-.3, .3)]
    for b in range(8):
        for s in (0, 3, 6, 8, 10, 14): cadd(w, boom(r, 48, .2, 1.), G(b * 16 + s), .8 if s in (0, 8) else .5)
        for s in range(16): cadd(w, pan(boom(r, 92 + 14 * (s % 3), .07, .7), .7 * (-1) ** s), G(b * 16 + s), (.30, .1, .16, .1)[s % 4] + (.05 * (s - 8) if b % 4 == 3 and s > 8 else 0))
        cadd(o, brass(RR[b] + (12 if RR[b] < 35 else 0), BAR * 1.02, r, .06, 1., 1700), N(b * BAR), .5); b % 2 or cadd(w, iron(r, 210, .5), N(b * BAR), .16)
    return m2(o + w, .26, .93, thr=-14, ratio=3)
# ---------------------------------------------------------------- one-shots
def play(o, n, wet=.6, fade=2., ride=None):
    """like shot(), but nothing levels it out: quiet stays quiet. ride: [(second, dB)] the hand on the fader"""
    o = o[:n]; x = cfilt(o + pad(conv(o, HALL), n) * wet, tilt); x = x * (1 if ride is None else db(np.interp(T(n), *zip(*ride)))[:, None]); return finish(norm(clip(norm(x, 1.12))), fade) * .92
def ch(o, notes, at, sec, r, g, a=.6, b=2.): [cadd(o, bowed(m, sec, r, a, b, g), N(at)) for m in notes]
def flight(i=0):
    """Button goes out alone. The whole roof stops. One note, held. Then its own four notes on the piano, and the answer, and at five seconds, when the machines turn and follow the light, the strings take both at once and open in E flat. It is over before anybody has time to say so. 25 s"""
    r = rng('flight'); n = N(25.); o = np.zeros((n + N(8), 2)); u = 2 * BEAT; cadd(o, boom(r, 34, 1.1, .5), 0, .35); ch(o, (79,), 0, 6., r, .26, .5, 2.); ch(o, (55,), .6, 5.6, r, .22, 1.6, 1.6)
    for k, m in enumerate(ECHO): cadd(o, pan(damp(m, r, .8), -.15), N(.5 + u * .8 * k), .62)
    a = 5.0
    for k, (c, q, m) in enumerate(zip(((39, 51, 58, 67), (36, 48, 55, 67), (32, 44, 56, 63), (34, 46, 58, 65)), ECHO, ANSWER)):      # question above, answer below, same time, same chords
        d = 2.24; at = a + d * k; [cadd(o, strings(z, d + 1.1, r, 1500 + 500 * k, 6) * swell(N(d + 1.1), .4, .9)[:, None], N(at - .1), .26) for z in c]; [cadd(o, strings(q + z, d + .7, r, 3600, 6) * swell(N(d + .7), .22, .6)[:, None], N(at), g) for z, g in ((0, .30), (12, .30))]; cadd(o, strings(m, d + .7, r, 2600, 5) * swell(N(d + .7), .3, .6)[:, None], N(at + d / 2), .30); cadd(o, damp(q, r, 1.), N(at), .4); cadd(o, damp(q + 12, r, .8), N(at), .26); cadd(o, damp(m, r, .8), N(at + d / 2), .34); cadd(o, beat2(r, 42, .3), N(at), .8); cadd(o, beat2(r, 42, .2), N(at + d / 2), .5)
        for s in range(8): cadd(o, pan(glassy((c[3] + 12, c[2] + 24, c[3] + 19, c[2] + 24)[s % 4], 1.4, r, .5), .7 * np.sin(s + k)), N(at + s * d / 8), .055)
    e = a + 2.24 * 4; [cadd(o, strings(z, 5.5, r, 2600 if z > 60 else 1300, 6) * swell(N(5.5), .3, 4.2)[:, None], N(e - .1), .26) for z in (27, 39, 51, 58, 67, 79)]; cadd(o, boom(r, 34, 1., .5), N(e), .6); ch(o, (79,), e + 1.2, 9., r, .24, 1.6, 5.); cadd(o, damp(79, r, .6), N(e + 4.4), .4); cadd(o, damp(75, r, .5), N(e + 5.7), .36); cadd(o, damp(67, r, .35), N(e + 8.2), .3); return play(o, n, .65, 4., ((0, -7), (4.6, -6), (5., -1), (9., 0), (14.4, 1), (17, 0), (25, 0)))
def last(i=0):
    """Under Okoro's questions, 21.6 s. Almost nothing: a fifth on glass, three piano notes placed where nobody is speaking. After 'Whose?' it stops altogether. At 16.4 one small light: Echo's question, very high, and for once the answer comes straight back"""
    r = rng('last'); n = N(21.6); o = np.zeros((n + N(8), 2)); ch(o, (48, 55), .2, 9., r, .24, 2.4, 3.); ch(o, (50, 57), 7.8, 6., r, .20, 2., 2.4); [cadd(o, damp(m, r, v), N(at), .5) for at, m, v in ((3.2, 67, .5), (8.4, 75, .45), (9.0, 74, .5), (11.8, 69, .45))]
    a = 16.5; ch(o, (51, 58, 63), a, 5., r, .22, 1.2, 1.6); [(cadd(o, pan(glassy(m + 12, 3.4, r, 1.2), -.3), N(a + .5 * k), .20), cadd(o, damp(m, r, .55), N(a + .5 * k), .36)) for k, m in enumerate(ECHO)]; [cadd(o, damp(m, r, .6 + .08 * k), N(a + 2.1 + .62 * k), .42) for k, m in enumerate(ANSWER)]; [cadd(o, strings(m, 3.6, r, 1700, 6) * swell(N(3.6), 1.4, 1.2)[:, None], N(a + 1.8), .16) for m in (44, 51, 60, 63)]; return play(o, n, .7, .9, ((0, 0), (15, 0), (16.2, -5), (21.6, -3)))
def title2(i=0):
    """AXIOM, chapter 2. The answer, once, in full, home in C with a major third in it; then it gets out of the way early, because something else has a line. 4.5 s"""
    r = rng('title2'); n = N(4.5); o = np.zeros((n + N(6), 2)); cadd(o, boom(r, 33, .9, .7), 0, .7); [cadd(o, strings(m, 3.8, r, 1700, 6) * swell(N(3.8), .06, 3.)[:, None], 0, .26) for m in (36, 48, 55, 64)]; [(cadd(o, damp(m, r, .8), N(.0 + .64 * k), .5), cadd(o, pan(glassy(m + 12, 3., r, 1.1), .2), N(.64 * k), .10)) for k, m in enumerate(ANSWER)]; cadd(o, damp(76, r, .5), N(2.7), .26); return play(o, n, .7, 1.7)
def months(i=0):
    """six months in four pictures of sound. The city still burning, and a radio. Snow, one man walking. Rain on a tin roof, and somewhere the column going past. Then the rain stops, and there is water, and nothing. 23.4 s"""
    r = rng('months'); n = N(23.4); t = T(n); o = np.zeros((n, 2)); win = lambda a, b, f=.7: np.clip((t - a) / f, 0, 1) * np.clip((b - t) / f, 0, 1)
    f = np.tile(fire(), 3)[:n]; o += pan(f, -.4) * (win(0, 7.6, 1.1) * np.interp(t, [0, 7.6], [1, .35]))[:, None] * .62; o += np.tile(city_low(), (2, 1))[:n] * win(0, 7.6, 1.2)[:, None] * .75
    w = np.stack([cfilt(noise(n, r), cbp(480, 900, 2)) * (.3 + .7 * clfo(n, (2, 3, 5), r, 0, 1)) + cfilt(noise(n, r), cbp(1500, 4200, 1)) * .16 for _ in (0, 1)], 1); o += w * win(7.2, 13.6, .9)[:, None] * .55      # winter
    for k in range(9): m = N(.5); q = bp(noise(m, r), 700, 5200, 1) * np.clip(T(m) / .05, 0, 1) * np.exp(-np.maximum(0, T(m) - .09) / .05) * (.4 + .6 * np.abs(lp(r.standard_normal(m), 90, 1)) * 5) + grains(m, 60, r, .01, .06, (1800, 7000), .002, .4) + body(m, r, 84, .03, .08); cadd(o[:n - 2], pan(q, .15 * (-1) ** k), N(7.7 + k * .64), .19 * (1 if k < 7 else .6))      # snow, at the machines' pace: he has been alone too long
    rain = np.stack([hp(noise(n, r), 2200) * .35 + cfilt(noise(n, r), cbp(500, 2600, 1)) * .3 for _ in (0, 1)], 1)
    for _ in range(430): m = N(.05); at = r.uniform(13.2, 18.3); q = r.uniform(700, 2800); cadd(o, pan(modal(m, [q, q * 1.7], [.008, .005], [1, .5], r, 0, .0003), r.uniform(-1, 1)), N(at), .10 * r.uniform(.2, 1) * np.clip((at - 13.2) / .8, 0, 1) * np.clip((18.4 - at) / 1.2, 0, 1))
    o += rain * win(13.1, 18.4, .9)[:, None] * .13; o += pad(np.concatenate([np.zeros((N(13.4), 2)), march()]), n) * win(13.6, 18.2, 1.6)[:, None] * .34
    dr = np.zeros((n, 2)); [cadd(dr, pan(drip(k), p), N(at), g) for k, (at, p, g) in enumerate(((18.5, -.5, .3), (19.5, .6, .22), (20.3, -.2, .26), (21.7, .3, .24), (22.5, -.7, .16)))]; o += dr + conv(dr, room2('tunnel'))[:n] * .5; x = np.zeros((n, 2)); x[N(17.6):] = water()[:n - N(17.6)]; o += x * win(17.6, 23.4, 1.4)[:, None] * .28; ch2 = np.zeros((n + N(8), 2)); ch(ch2, (48, 55), 8., 8., r, .035, 3., 4.); [cadd(ch2, damp(m, r, .5), N(a), .15) for a, m in ((14.2, 67), (15.5, 75), (19.2, 74), (21.1, 69))]; o += ch2[:n] + conv(ch2[:n], HALL)[:n] * .4; return finish(norm(clip(norm(o, 1.05)), .92), .8)
def stage2(i=0): r = rng('stage2'); n = N(4.6); o = np.zeros((n + N(4), 2)); cadd(o, damp(69, r, .7), 0, .5); cadd(o, damp(72, r, .6), N(BEAT), .45); ch(o, (41, 57), 0, 4.4, r, .26, .8, 2.6); return shot(o, n, .7, 1.4, 1.)
def safe2(i=0): r = rng('safe2'); n = N(6.5); o = np.zeros((n + N(5), 2)); [cadd(o, damp(m, r, .7), N(a), .5) for a, m in ((0, 69), (.64, 72), (1.28, 74), (2.24, 79))]; ch(o, (39, 51, 58), 0, 3., r, .24, .5, 1.4); ch(o, (32, 44, 51, 63), 2.1, 4.2, r, .22, .6, 2.8); return shot(o, n, .7, 2., 1.)      # somebody is home
def lost2(i=0): r = rng('lost2'); n = N(6.2); o = np.zeros((n + N(5), 2)); ch(o, (75, 76), .0, 5.6, r, .16, .8, 3.6); ch(o, (32, 44, 47), .1, 5.8, r, .28, .3, 3.6); cadd(o, damp(67, r, .7), N(.3), .5); cadd(o, damp(63, r, .6), N(1.6), .46); cadd(o, damp(62, r, .5), N(2.9), .42); cadd(o, beat2(r, 38, .5), 0, .6); return shot(o, n, .7, 2.2, 1.)
def death2(i=0): r = rng('death2'); n = N(4.8); o = np.zeros((n + N(4), 2)); cadd(o, boom(r, 32, .8, .4), 0, 1.); ch(o, (36, 37, 48), .02, 4.6, r, .34, .02, 3.8); x = np.zeros(n); x += bubbles(n, 60, r, .15, 3., (160, 700), .7, (.012, .035)) * np.exp(-T(n) / 1.2); cadd(o, st(x), 0, .55); cadd(o, damp(67, r, .4), N(1.3), .3); return lp(shot(o, n, .5, 1.6), 5000, 1)
def boat2(i):
    """a boat has come: the build opens for one bar. Each time a step higher"""
    r = rng('boat2', i); n = N(4.4); o = np.zeros((n + N(4), 2)); k = (0, 3, 7)[i]; [cadd(o, strings(m + k if m > 50 else m + (0, 3, -5)[i], 4., r, 3000, 6) * swell(N(4.), .06, 3.)[:, None], 0, .26) for m in (36, 48, 55, 64, 67, 72)]; cadd(o, boom(r, 36, .6, .9), 0, .8); [cadd(o, damp(m + k, r, .8), N(q * .32), .36) for q, m in enumerate((60, 67, 72, 76))]; return shot(o, n, .6, 1.8, 1.1)
