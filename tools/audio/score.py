"""Score, 'The Hesitation'. C minor leaning to dorian, one beat = BEAT (.64 s, the machines' walking pace). 8 bars = 20.48 s; the grief bed is 16.
ECHO: G  E flat  D  A, four equal notes. A question (up a sixth), a sigh (down a step), and a landing that is neither sad nor finished. Too even on purpose. It is heard in pieces and whole only at the title.
HUNTER: C  F sharp  F, fast, on claws. REAPER: C  D flat  B flat, slow, on iron. ADAPT: three polite tones that have just understood something.
Layers stack with danger: grief -> pulse -> drive -> high. hunt and reap come with their machines. The platform has no music at all."""
from city import *
BAR = 4 * BEAT; L8 = N(8 * BAR); L16 = 2 * L8; HZ = lambda m: 440 * 2 ** ((m - 69) / 12); ECHO = (67, 75, 74, 69); CHORDS = [(36, 48, 55, 63), (36, 48, 55, 63), (36, 48, 58, 63), (36, 48, 55, 65), (32, 44, 51, 60), (32, 44, 55, 60), (29, 41, 56, 60), (31, 43, 55, 60)]; ROOT = [c[0] for c in CHORDS]
def saw(f, n, r, det=0.): p = (np.arange(n) * f * (1 + det) / SR + r.uniform()) % 1; y = 2 * p - 1; d = f / SR; q = np.where(p < d, p / d, np.where(p > 1 - d, (p - 1) / d, 0)); return y - np.where(p < d, 2 * q - q * q - 1, np.where(p > 1 - d, q * q + 2 * q + 1, 0))  # polyBLEP
def swell(n, a, b): t = T(n); s = n / SR; return np.sin(np.pi / 2 * np.clip(t / a, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((s - t) / b, 0, 1)) ** 2
def strings(m, sec, r, bright=1200, v=6):
    """a small, tired string section: detuned saws, slow bow noise, vibrato that arrives late"""
    n = N(sec); t = T(n); o = np.zeros((n, 2)); mv = .5 + .5 * np.sin(2 * np.pi * r.uniform(.06, .11) * t + r.uniform(0, 6))
    for k in range(v): vib = 1 + .0028 * np.sin(2 * np.pi * r.uniform(4.6, 5.6) * t + r.uniform(0, 6)) * np.clip(t / 1.6, 0, 1); p = (np.cumsum(HZ(m) * (1 + r.uniform(-.004, .004)) * vib) / SR + r.uniform()) % 1; x = 2 * p - 1; o += pan(lp(x, bright * .45) * (1 - mv) + lp(x, bright) * mv, (k / (v - 1) - .5) * 1.5) / v
    return o + bp(noise(n, r), 1800, 5200)[:, None] * .012
def felt(m, r, vel=1., sec=4.5):
    """an upright piano with felt on the hammers, close enough to hear the key"""
    n = N(sec); f = HZ(m); t = T(n); k = np.arange(1, 11); q = f * k * np.sqrt(1 + .0004 * k * k); y = sum(np.exp(-t * (.55 + .42 * j) * (f / 260) ** .5) * np.sin(2 * np.pi * g * t + r.uniform(0, 6)) * (np.exp(-.62 * j / (.55 + .45 * vel))) for j, g in enumerate(q) if g < 9000)
    y *= 1 - np.exp(-t / .004); y += lp(noise(n, r), 420) * env(n, .001, .018) * 1.1 + clack(n, 900, r, .0, .006, 5) * .02; return y * vel
def glassy(m, sec, r, tau=1.6):
    """Echo's instrument: nearly a voice, nearly a glass. No vibrato, no hurry, no two notes different"""
    n = N(sec); t = T(n); f = HZ(m); p = 2 * np.pi * f * t; e = (1 - np.exp(-t / .035)) * np.exp(-t / tau); return (np.sin(p + .22 * np.sin(2 * p) * np.exp(-t / .5)) + .22 * np.sin(2 * p) * np.exp(-t / .7) + .10 * np.sin(3 * p) * np.exp(-t / .35)) * e + bp(noise(n, r), f * .97, f * 1.03) * e * .5
def boom(r, f=46, tau=.3, hit=1.): n = N(max(.8, tau * 7)); return sat(sweep(n, f * 3.6, f, .026) * env(n, .001, tau) * 1.4, 2.4) + bp(noise(n, r), 90, 800, 1) * env(n, .0006, .035) * 2.6 * hit + hp(noise(n, r), 1800) * env(n, .0002, .005) * .5 * hit
def iron(r, base=310, tau=.22): n = N(1.6); f = np.sort(np.exp(r.uniform(np.log(base), np.log(base * 15), 22))); return norm(modal(n, f, tau * (base / f) ** .4, r.uniform(.3, 1, 22) * (f / base) ** -.3, r, 0, .0004) + bp(noise(n, r), base, base * 8) * env(n, .0003, .012) * 2, .9)
def tick(r, f=6000, tau=.012): n = N(.12); return bp(noise(n, r), f * .6, min(f * 1.8, 18000)) * env(n, .0003, tau) * 2
def snare(r): n = N(.5); return bp(noise(n, r), 210, 5600, 1) * env(n, .0005, .05) * 2.4 + modal(n, [188, 287, 420], [.05, .04, .03], [1, .6, .4], r) * .8
def brass(m, sec, r, a=.08, b=1., bright=1500): n = N(sec); x = sum(saw(HZ(m + q), n, r, d) for q in (0, 12) for d in (-.006, 0, .005)) / 6; f = swell(n, a, b); return sat((lp(x, 360) + lp(x, bright) * f ** 2) * f * 2.4, 2.2)
HALL = space('hall', 50)
def fx(x, wet, ir=HALL): return cfilt(x if x.ndim == 2 else st(x), cbp(28, 17000, 2)) + cconv(x, ir) * wet
def tilt(f): return (.42 + .58 * f ** 2 / (f ** 2 + 125 ** 2)) * (1 + 1.3 * f ** 2 / (f ** 2 + 1600 ** 2)) * (1 + .8 * np.exp(-(np.log2(f / 440) / 1.3) ** 2)) * f ** 2 / (f ** 2 + 30 ** 2)  # leaves the sub to the guns, stays audible on a phone
def master(x, pk=.85, thr=-16, ratio=2.2): x = norm(cfilt(x, tilt), .9); y = comp(np.concatenate([x, x]), thr, ratio, .006, .16)[len(x):]; return norm(clip(norm(y, 1.12)), pk)  # doubled buffer: the detector is circular too
def shot(o, n, wet=.5, fade=2., drive=1.15): o = o[:n]; return finish(norm(clip(norm(comp(cfilt(o + pad(conv(o, HALL), n) * wet, tilt), -16, 2, .01, .3), drive))), fade) * .92
# ---------------------------------------------------------------- layers
def grief():
    """16 bars. Low strings and a few felt notes that keep starting Echo's question and do not get to the end of it"""
    r = rng('grief'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2))
    for b in range(16):
        c = CHORDS[b % 8]; top = c if b < 8 else c[:3] + ({0: 62, 1: 63, 2: 62, 3: 60, 4: 58, 5: 60, 6: 63, 7: 59}[b - 8],)
        for k, m in enumerate(top): cadd(o, strings(m, BAR + 2.2, r, (420, 620, 900, 1200)[k]) * swell(N(BAR + 2.2), 1.6, 2.)[:, None], N(b * BAR) - N(.9), (.5, .5, .34, .28)[k])
    for beat, m, v in ((4, 67, .8), (8, 75, .7), (12, 74, .75), (21, 72, .5), (28, 67, .6), (30, 63, .45), (36, 67, .8), (38, 75, .75), (47, 60, .5), (52, 62, .55), (56, 67, .7), (60, 75, .55), (61, 74, .6)): cadd(w, pan(felt(m, r, v), r.uniform(-.25, .25)), N(beat * BEAT) + r.integers(0, 900), .30)
    return master(o * .75 + cconv(o, HALL) * .3 + w * .8 + cconv(w, HALL) * .7, .8)
def pulse():
    """8 bars. Muted low strings in eighths, a clock in the ceiling: something is counting"""
    r = rng('pulse'); o = np.zeros((L8, 2))
    for s in range(64):
        b = s // 8; k = s % 8; m = ROOT[b] + (12 if ROOT[b] < 34 else 0); a = (1, .45, .7, .5, .85, .45, .7, .62)[k]; n = N(.3); x = (saw(HZ(m + 12), n, r) + saw(HZ(m + 12), n, r, .005) + saw(HZ(m), n, r) * .7) * env(n, .004, .07); cadd(o, pan(lp(x, 380 + 900 * a), .2 * (-1) ** s), N(s * BEAT / 2), a * .6)
        cadd(o, pan(tick(r, 5200 if k % 2 else 7400, .005), .55 * (-1) ** s), N(s * BEAT / 2), .11); (k == 5 or k == 7) and cadd(o, pan(tick(r, 8800, .004), -.4), N((s + .5) * BEAT / 2), .07)
    for b in range(8): cadd(o, boom(r, 48, .2, .3), N(b * BAR), .5); cadd(o, boom(r, 48, .16, .2), N(b * BAR + BEAT * 2.5), .28)
    return master(fx(o, .2), .85)
def drive():
    """8 bars. Kit made of city: doors, railings, a dropped girder. Bass line walks with it"""
    r = rng('drive'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); G = lambda s: N(s * BEAT / 4); kick = ('x..x..x...x.x...', 'x..x..x...x..x.x'); hit = ('....x.......x...', '....x.......x.x.'); tom = ('.........x......', '.....x...x....xx'); line = (0, None, None, 0, None, 0, None, 12, None, None, 0, None, 7, None, 10, None)
    for b in range(8):
        for s in range(16):
            at = b * 16 + s; fill = b == 7 and s >= 10
            if kick[b % 2][s] == 'x': cadd(o, boom(r, 52, .17), G(at), .9)
            if hit[b % 2][s] == 'x' and not fill: cadd(o, snare(r), G(at), .5); cadd(w, pan(iron(r, r.uniform(280, 360), .14), r.uniform(-.35, .35)), G(at), .34)
            if tom[b % 2][s] == 'x' or fill: cadd(w, pan(boom(r, 84 + 10 * (s % 4), .1, .8), .7 * (-1) ** s), G(at), .42)
            cadd(o, pan(tick(r, 7600 if s % 2 else 5400, .008 if s % 4 else .018), .4 * (-1) ** s), G(at) + r.integers(0, 110), .2 * (1, .3, .65, .4)[s % 4])
            if line[s] is not None:
                n = N(.24); m = ROOT[b] + 12 + (line[s] if b < 6 or line[s] in (0, 12, 7) else 7); f = HZ(m); t = T(n); x = sum(saw(f, n, r, d) for d in (-.006, 0, .007)) / 3 + .5 * saw(f / 2, n, r); cut = np.exp(-t / .045); x = sat((lp(x, 420) * (1 - cut) + lp(x, 2300) * cut) * (env(n, .002, .08) + .1 * env(n, .002, .25)) * 2.2, 2.4); cadd(o, x * np.clip((n / SR - t) / .02, 0, 1), G(at), .6 if s % 4 == 0 else .46)
        if b in (0, 4): cadd(w, boom(r, 36, .5, 1.4), G(b * 16), .8); cadd(w, iron(r, 180, .5), G(b * 16), .3)
    return master(fx(o + w * .7, .10) + cconv(w, HALL) * .42, .92, -14, 3)
def high():
    """8 bars. The section bowing as fast as it can, and brass that will not come to rest"""
    r = rng('high'); o = np.zeros((L8, 2))
    for b in range(0, 8, 2):
        for m in ((67, 72, 74), (67, 70, 75), (68, 72, 75), (68, 72, 79))[b // 2]: n = N(2 * BAR); cadd(o, strings(m, 2 * BAR, r, 4200, 4) * (swell(n, 1.4, .5) * (.4 + .6 * np.abs(np.sin(np.pi * T(n) / (BEAT / 4))) ** 1.4))[:, None], N(b * BAR), .2)
    for b in range(8): cadd(o, pan(brass(ROOT[b] + (12 if ROOT[b] < 34 else 0), BAR * 1.05, r, .1, 1.4), -.15), N(b * BAR), .42); b % 2 or cadd(o, iron(r, 220, .45), N(b * BAR), .2)
    for s in range(128): s % 16 in (3, 6, 9, 11, 14) and cadd(o, pan(iron(r, r.choice([900, 1180, 1520]), .03), r.uniform(-.8, .8)), N(s * BEAT / 4), .09)
    return master(fx(o, .3), .85)
def hunt():
    """8 bars, comes with the pack. The motif scraped on strings, C F# F, never on the beat you expect; claws keep the sixteenths; one breath per two bars"""
    r = rng('hunt'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); G = lambda s: N(s * BEAT / 4)
    def scr(m, sec, g, p, at): n = N(sec); x = sum(saw(HZ(m), n, r, d) for d in (-.012, 0, .011)) / 3; x = bp(sat(x * 2 + bp(noise(n, r), HZ(m), HZ(m) * 6) * 1.4, 2), 280, 4200) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 17 * T(n)))) * env(n, .006, sec * .4); cadd(w, pan(x, p), at, g)
    for b in range(8):
        for q in ((0, 6) if b % 2 == 0 else (3, 11)):
            for k, m in enumerate((48, 54, 53)): scr(m + (12 if b % 4 == 3 else 0), .16 if k < 2 else .55, .55, (-.5, .5)[b % 2], G(b * 16 + q + k))
        for s in range(16): k = (1, 0, .5, .7, 0, .6, .4, 0, .9, 0, .5, .7, .3, .6, 0, .45)[s]; k and cadd(o, pan(hn_claw(int(r.integers(6))), .7 * np.sin(s * .8 + b)), G(b * 16 + s) + r.integers(0, 200), .22 * k)
        cadd(o, boom(r, 44, .22, .5), G(b * 16), .6); b % 2 or cadd(w, hn_breath(b), G(b * 16 + 8), .16)
        n = N(BAR + .6); cadd(w, pan(strings(72 if b % 4 < 2 else 73, BAR + .6, r, 3000, 3) * swell(n, .8, .8)[:, None] @ np.array([.5, .5]), .2), N(b * BAR), .10)
    return master(fx(o + w, .22), .88, -15, 2.6)
def reap():
    """8 bars, comes with the Reaper. Iron on one and three, its feet. C D flat B flat in the lowest brass, as slow as something that has never had to hurry"""
    r = rng('reap'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2))
    for b in range(8):
        for k in (0, 2): cadd(o, boom(r, 38, .36, 1.6), N((b * 4 + k) * BEAT), 1. if k == 0 else .8); cadd(w, iron(r, 150 if k == 0 else 205, .4), N((b * 4 + k) * BEAT), .42)
        for s in range(8): cadd(o, pan(tick(r, 3000, .012), .5 * (-1) ** s), N((b * 4 + s / 2) * BEAT), .10)
    for at, m, ln in ((0, 36, 6), (6, 37, 2), (8, 34, 7.5), (16, 36, 6), (22, 37, 2), (24, 34, 4), (28, 37, 4)): cadd(o, pan(brass(m, ln * BEAT * 1.05, r, .12, .7, 1300), .1), N(at * BEAT), .7); cadd(o, pan(brass(m - 12 if m > 35 else m, ln * BEAT * 1.05, r, .2, .7, 700), -.1), N(at * BEAT), .4)
    for b, ns in ((0, (60, 61, 66)), (4, (60, 61, 67))):
        for m in ns: n = N(4 * BAR); cadd(o, strings(m, 4 * BAR, r, 2200, 4) * swell(n, 3., 1.6)[:, None], N(b * BAR), .11)
    return master(fx(o + w * .7, .12) + cconv(w, HALL) * .4, .92, -14, 3)
# ---------------------------------------------------------------- one-shots
def chord(o, notes, at, sec, r, g, br=1500, a=.5, b=2.): [cadd(o, strings(m, sec, r, br) * swell(N(sec), a, b)[:, None], N(at), g) for m in notes]
def st_dream(i=0):
    """under the opening: the city as it was. Warm air, and Echo's four notes, once, each exactly as long as the last. The power cut takes the end of it"""
    r = rng('dream'); n = N(15.4); o = np.zeros((n + N(8), 2)); chord(o, (36, 48, 55, 63), 0, 8., r, .16, 900, 3., 2.5); chord(o, (32, 44, 51, 60), 6., 6., r, .16, 1000, 2., 2.); chord(o, (29, 41, 48, 57), 10.5, 6., r, .18, 1100, 2., 1.5)
    for k, m in enumerate(ECHO): cadd(o, pan(glassy(m, 4.5, r), (-.2, .2)[k % 2]), N(6.4 + 2.24 * k), .30); cadd(o, glassy(m - 12, 4.5, r), N(6.4 + 2.24 * k), .08)
    cadd(o, wide(n, r, cbp(300, 2400, 1)) * clfo(n, (1, 2, 3), r, .3, 1)[:, None] * np.clip(T(n) / 3, 0, 1)[:, None], 0, .03); return shot(o, n, .8, .25)
def st_zero(i=0):
    """PROTOCOL ZERO on every screen: one held tone of perfect manners over a floor that is no longer there. 11 s"""
    r = rng('zero'); n = N(11.4); t = T(n); o = np.zeros((n + N(4), 2)); cadd(o, boom(r, 33, .9, 1.2), 0, .9); [cadd(o, pan(brass(m, 11., r, 1.5, 3., 600), p), 0, .3) for m, p in ((24, 0), (36, -.2), (37, .3))]; chord(o, (60, 61, 67), .4, 10.5, r, .10, 1500, 4., 3.)
    for k in range(5): cadd(o, chime(N(2.), 76, 0, .5) + chime(N(2.), 77, .0, .4) * .25, N(.2 + k * 2.24), .16); cadd(o, boom(r, 40, .3, .3), N(.2 + k * 2.24), .5)
    return shot(o, n, .6, 2.)
def st_title(i=0):
    """The theme, whole, at last. Echo alone; then the strings find the chords under it; then C major, which it did not ask for and gets anyway. 15 s"""
    r = rng('title'); n = N(16.); o = np.zeros((n + N(8), 2)); u = 2 * BEAT; cadd(o, boom(r, 33, 1.1, .9), 0, .8); cadd(o, iron(r, 120, 1.), 0, .10); chord(o, (36, 43, 48), 0, 6.5, r, .24, 700, .3, 2.)
    for k, m in enumerate(ECHO): cadd(o, pan(glassy(m, 5, r, 1.9), (-.15, .15)[k % 2]), N(.64 + u * k), .42)
    a = .64 + u * 4
    for k, (m, c) in enumerate(zip(ECHO, ((36, 48, 55, 63), (32, 44, 56, 60), (34, 46, 53, 58), (29, 41, 53, 60)))): chord(o, c, a + u * k - .25, u + 1.1, r, .22, 1500 + 300 * k, .35, .9); cadd(o, pan(glassy(m, 5, r, 1.9), .15), N(a + u * k), .36); cadd(o, felt(m, r, .9), N(a + u * k), .22); cadd(o, felt(m - 12, r, .7), N(a + u * k), .16); cadd(o, strings(m + 12, u + .5, r, 3200, 5) * swell(N(u + .5), .25, .5)[:, None], N(a + u * k), .10)
    e = a + u * 4; chord(o, (24, 36, 48, 55, 64, 72), e - .1, 5.6, r, .26, 2000, .35, 4.4); cadd(o, boom(r, 33, 1., .6), N(e), .7); cadd(o, felt(76, r, .7), N(e + BEAT * 2), .2); cadd(o, glassy(79, 4, r, 1.6), N(e + BEAT * 4), .13); return shot(o, n, .75, 2.5)
def st_stage(i=0): r = rng('stage'); n = N(4.2); o = np.zeros((n + N(4), 2)); cadd(o, boom(r, 40, .4, .5), 0, .6); cadd(o, felt(67, r, .9), 0, .3); cadd(o, felt(75, r, .8), N(BEAT), .3); chord(o, (36, 48, 55), 0, 4., r, .16, 800, .4, 2.6); return shot(o, n, .7, 1.4)
def st_pack(i=0):
    """they are in here with you"""
    r = rng('pack'); n = N(3.8); o = np.zeros((n + N(4), 2)); cadd(o, iron(r, 420, .5), 0, .22); cadd(o, boom(r, 38, .5, 1.2), 0, .4)
    for k, (m, a) in enumerate(((60, 0), (66, .16), (65, .32))): s = .3 if k < 2 else 3.; q = N(s); x = strings(m, s, r, 5200, 5) + strings(m + 1, s, r, 5200, 5) * .7; cadd(o, x * ((swell(q, .01, s * .7)) * (.55 + .45 * np.abs(np.sin(2 * np.pi * 9 * T(q)))))[:, None], N(a), .5)
    return shot(o, n, .5, 1.2)
def st_reaper(i=0): r = rng('reaper'); n = N(6.); o = np.zeros((n + N(4), 2)); rv = np.stack([bp(noise(n, r), 200, 4000, 1) * np.exp(-((T(n) - 1.2) / .45) ** 2) * (T(n) < 1.26) for _ in (0, 1)], 1); cadd(o, rv, 0, .7); [(cadd(o, brass(m, s, r, .04, s * .7, 1900), N(a), .8), cadd(o, brass(m - 12, s, r, .04, s * .7, 900), N(a), .5), cadd(o, boom(r, 36, .5, 1.6), N(a), .9), cadd(o, iron(r, 140, .6), N(a), .4)) for a, m, s in ((1.28, 36, 1.), (2.24, 37, .7), (2.88, 34, 3.))]; return shot(o, n, .45, 1.6, 1.3)
def st_clear(i=0): r = rng('clear'); n = N(7.5); o = np.zeros((n + N(6), 2)); cadd(o, boom(r, 36, .7, .8), 0, .7); chord(o, (32, 44, 51, 60), 0, 3.4, r, .22, 1000, .3, 1.4); chord(o, (36, 48, 55, 62), 2.56, 5., r, .22, 1200, .7, 3.4); [cadd(o, felt(m, r, v), N(a), .3) for a, m, v in ((.64, 67, .8), (1.92, 75, .8), (3.2, 74, .7))]; return shot(o, n, .7, 2.)
def st_death(i=0): r = rng('death'); n = N(4.8); t = T(n); o = np.zeros((n + N(4), 2)); cadd(o, boom(r, 32, .8, .6), 0, 1.); chord(o, (24, 36, 37, 48), .02, 4.6, r, .3, 700, .02, 3.8); cadd(o, st(np.sin(2 * np.pi * np.cumsum(165 * np.exp(-t / 1.3) + 28) / SR) * env(n, .05, .9)), 0, .3); cadd(o, glassy(67, 4, r, 1.4), N(1.3), .16); return shot(o, n, .5, 1.6)
def st_adapt(i=0):
    """AXIOM has understood something about you. Courteous, quick, final: B flat, C, G, and underneath it a lock turning"""
    r = rng('adapt'); n = N(2.8); o = np.zeros((n + N(4), 2)); [cadd(o, pan(chime(N(2.), m, 0, d) + chime(N(2.), m + 12, 0, d * .5) * .3, p), N(a), .4) for a, m, d, p in ((0, 70, .12, -.3), (.16, 72, .12, .3), (.32, 79, .8, 0))]; cadd(o, clack(N(.4), 380, r, 0, .06, 14, .7), N(.32), .7); cadd(o, brass(24, 2.2, r, .02, 1.8, 700), N(.32), .28); cadd(o, brass(37, 2.2, r, .4, 1.4, 900), N(.32), .16); return shot(o, n, .4, .8)
def st_forget(i=0): r = rng('forget'); n = N(1.8); o = np.zeros((n + N(4), 2)); [cadd(o, chime(N(1.6), m, 0, d), N(a), .4) for a, m, d in ((0, 79, .1), (.16, 72, .1), (.32, 70, .5))]; return shot(o, n, .5, .5)
def hes_tone(i=0):
    """The Hesitation. A breath goes in and is held; in the hole it leaves, one small clear note, held a little too steadily to be a child. It outlasts the pause and lets go by itself"""
    r = rng('hes'); n = N(2.6); t = T(n); br = (bp(noise(n, r), 900, 2300, 1) + bp(noise(n, r), 2600, 5200, 1) * .5) * np.clip(t / .03, 0, 1) * np.exp(-np.maximum(0, t - .11) / .028) * (.4 + .6 * np.clip(t / .11, 0, 1)); f = HZ(79); p = 2 * np.pi * f * t; q = np.clip((t - .10) / .05, 0, 1) * np.exp(-np.maximum(0, t - .75) / .42)
    v = (np.sin(p) + .42 * np.sin(2 * p + .3) + .20 * np.sin(3 * p) + .12 * np.sin(4 * p)) * q; v = peak(peak(v, 850, 5, 1.4), 1900, 4, 1.6) + bp(noise(n, r), 2800, 5200) * q * .05
    hb = body(n, r, 52, .05, .02) * .5; o = np.stack([br * 1.3 + v * .5 + hb] * 2, 1); w = conv(o, space('metro', 5))[:n]; return finish(norm(o + w * .30), .5) * .9
def hes_out(i=0): r = rng('hes out'); n = N(.7); t = T(n); y = bp(noise(n, r), 300, 5000, 1) * np.clip(t / .3, 0, 1) ** 3 * (t < .3) * 1.4 + sat(np.concatenate([np.zeros(N(.3)), sweep(n - N(.3), 140, 46, .04)]) * env(n, .001, .05, .3) * 2, 2.5) * .35; return finish(norm(st(y)), .1) * .9
