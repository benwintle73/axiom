"""Chapter 8, everything that is not a voice or a tune. Two places: a garden, where nothing is ever wrong with the sound, and a pass, where everything is.
The garden is close, soft and even: no edges, no engines, nobody in a hurry. Its birds are real. What gives it away is how evenly they are spread."""
from tarn import *; import foundry as F6
R8 = {}
def room8(kind, seed=0):
    """green: lawns and hedges, a hillside that answers late and kindly. cabin: a streetcar full of varnish. parlor: carpet, curtains, a low ceiling. gorge: two walls of rock with snow on them"""
    if (kind, seed) in R8: return R8[kind, seed]
    o = []
    for c in range(2):
        r = rng('garden-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'green': y = .06 * diffuse(1.9, (1., .95, .8, .55, .3, .15, .08), r, .18) + taps(1.9, [(j(.0085), .34, 3000), (j(.071), .16, 1900), (j(.46), .07, 900)], r)
        if kind == 'cabin': y = .24 * diffuse(.5, (.3, .28, .24, .2, .16, .1, .06), r, .003) + taps(.5, [(j(.004), .6, 6000), (j(.0085), .5, 5200), (j(.017), .34, 3800), (j(.037), .2, 2600)], r)
        if kind == 'parlor': y = .22 * diffuse(.6, (.42, .4, .32, .24, .17, .1, .06), r, .005) + taps(.6, [(j(.007), .55, 3600), (j(.014), .4, 2900), (j(.026), .25, 2100)], r)
        if kind == 'gorge': y = .11 * diffuse(3.2, (2.1, 1.9, 1.5, .9, .5, .22, .1), r, .3) + taps(3.2, [(j(.010), .36, 2400), (j(.21), .30, 1500), (j(.47), .20, 1100), (j(.93), .12, 800), (j(1.5), .06, 600)], r)
        o.append(finish(hp(y, 45), .1))
    y = np.stack(o, 1); R8[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R8[kind, seed]
def fin8(x, g=.06, kind='green', pk=.92, fade=.05, drive=1.08): w = conv(x, room8(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def tk(x, m=.004): x = x.copy(); k = N(m); x[:k] *= np.linspace(0, 1, k); return x
# ---------------------------------------------------------------- beds
def b_rail():
    """24 s: snow, a wire, and nobody for forty miles"""
    n = N(24); r = rng('b rail8'); g = clfo(n, (1, 2, 3, 5), r, .3, 1)[:, None]; return norm(wide(n, r, cbp(46, 200, 1)) * g * .5 + wide(n, r, cbp(280, 950, 1)) * g ** 1.7 * .26 + gust(n, r, 380, 700, (1, 2, 3), .8, .07) * .07, .8)
def b_tram():
    """16 s: inside a streetcar that is running well: a motor under the floor, long rails, varnish, one loose window"""
    n = N(16); r = rng('b tram'); t = T(n); f = lambda h: np.round(h * 16) / 16; o = wide(n, r, cbp(46, 240, 1)) * clfo(n, (3, 5, 7), r, .7, 1)[:, None] * .7 + wide(n, r, cbp(500, 2400, 1)) * clfo(n, (4, 7, 9), r, .5, 1)[:, None] * .06
    o += st(sum(a * np.sin(2 * np.pi * f(q) * t + 1.6 * np.sin(2 * np.pi * 2 / 16 * t) + r.uniform(0, 6)) for q, a in ((172, .10), (344, .06), (516, .035), (1032, .010))))
    for k in range(16):      # a joint, twice, and once more behind you
        for d, p, g in ((0, 0, 1.), (.13, .1, .8), (.52, -.3, .4), (.65, -.3, .34)): m = N(.4); cadd(o, pan(body(m, r, 78, .035, .001) * 1.3 + clack(m, 300, r, .001, .022, 9) * .35, p), N(k + d), g * r.uniform(.16, .22))
    for _ in range(26): cadd(o, pan(clack(N(.2), r.uniform(1500, 2300), r, 0, .008, 6), .7), r.integers(n), r.uniform(.008, .03))
    return norm(o + cconv(o, room8('cabin')) * .12, .8)
def spread(o, r, sec, every, make, lo, hi, cut=6000):
    n = len(o)
    for k in range(int(sec / every)): x, p, d = make(k); cadd(o, pan(lp(x, cut, 1), p), N(k * every + d), r.uniform(lo, hi))
def b_day():
    """32 s: a warm afternoon with the edges taken off. A bird every two and two thirds seconds, exactly; you are not supposed to notice, and he does not"""
    o = windbed('day8', 32, 200, 1100, .30, .5, 3, .22); r = rng('b day8'); K = (('robin', 0, -.7), ('sparrow', 1, .6), ('chickadee', 0, -.2), ('robin', 1, .8), ('swainson', 0, -.8), ('sparrow', 2, .1), ('robin', 2, -.5), ('chickadee', 1, .5), ('sparrow', 0, .9), ('robin', 0, .3), ('swainson', 1, -.4), ('chickadee', 2, .7))
    spread(o, r, 32, 32 / 12, lambda k: (bird4(K[k][0], K[k][1]), K[k][2], .2), .050, .062); return norm(o, .8)
def b_eve():
    """24 s: six o'clock in a June that somebody has arranged for November. Crickets, all of them in tune"""
    o = windbed('eve8', 24, 170, 800, .16, .5, 0, .3); n = len(o); t = T(n); r = rng('b eve8')
    for f, p, q in ((4180, -.8, 2.5), (4180 * 1.5 / 1.25, .7, 2.5), (4180 * 1.004, .1, 1.25)): q = np.round(q * 24) / 24; e = np.maximum(0, np.sin(2 * np.pi * q * t + p * 3)) ** 2 * (.5 + .5 * np.sin(2 * np.pi * 32 * t)); o += pan(np.sin(2 * np.pi * np.round(f * 24) / 24 * t) * e, p) * .012
    for a, i, p in ((5., 0, -.6), (17., 1, .5)): cadd(o, pan(lp(bird4('swainson', i), 3200, 1), p), N(a), .03)
    return norm(o, .8)
def b_house8():
    """20 s: his own hall. It has the right sound. It has even got the draft"""
    n = N(20); r = rng('b house8'); g = clfo(n, (1, 2, 3), r, .5, 1)[:, None]; o = wide(n, r, cbp(50, 180, 1)) * g * .5 + wide(n, r, cbp(200, 520, 1)) * g ** 2 * .12
    for k in range(3): cadd(o, pan(creak(k, 170, 480, 1.3), r.uniform(-.8, .8)), N(3 + 6.4 * k), .022)
    return norm(o + cconv(o, room8('parlor')) * .1, .8)
def b_dawn8():
    """24 s: the morning after. The same birds, further off; a gate; washing"""
    o = windbed('dawn8', 24, 200, 900, .24, .6, 0, .3); r = rng('b dawn8'); K = (('thrush', 1, -.7), ('robin', 1, .6), ('chickadee', 0, .1), ('thrush', 3, .8), ('robin', 2, -.4), ('sparrow', 1, .4), ('chickadee', 2, -.8), ('robin', 0, .2))
    spread(o, r, 24, 3, lambda k: (bird4(K[k][0], K[k][1]), K[k][2], .3), .04, .055, 4600); return norm(o, .8)
def b_pass():
    """27 s: two thousand meters. The wind comes up the rails, and the wires over them know about it first"""
    n = N(27); r = rng('b pass8'); g = clfo(n, (1, 2, 3, 5, 8), r, .32, 1)[:, None]; o = wide(n, r, cbp(38, 190, 1)) * g * .95 + wide(n, r, cbp(220, 1000, 1)) * g ** 1.6 * .55 + wide(n, r, cbp(2200, 7500, 1)) * g ** 2 * .10 + gust(n, r, 230, 520, (2, 3, 5), .75, .10) * .34 + gust(n, r, 560, 1100, (1, 3, 7), .8, .06) * .10; return norm(comp(o, -15, 2, .05, .4), .8)
def b_box8():
    """15 s: a signalman's hut, a stove that went out in 2065, and the pass outside the glass"""
    n = N(15); r = rng('b box8'); x = b_pass()[:n]; e = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / N(1.))[:, None]; x = x * e + np.roll(x, n // 2, 0) * np.sqrt(np.clip(1 - e ** 2, 0, 1)); o = cfilt(x, lambda f: 1 / np.sqrt(1 + (f / 380) ** 4)) + cfilt(x, cbp(1000, 2600, 1)) * .1
    for _ in range(12): cadd(o, pan(clack(N(.25), r.uniform(1200, 2400), r, 0, .01, 6), .6), r.integers(n), r.uniform(.02, .06))
    return norm(o, .8)
# ---------------------------------------------------------------- things that stand somewhere (mono loops)
def fountain():
    """9 s: water with nowhere to go, going there nicely"""
    n = N(9); r = rng('fountain8'); y = cfilt(noise(n, r), cbp(900, 5200, 1)) * clfo(n, (9, 13, 17, 23), r, .7, 1) * .8 + cfilt(noise(n, r), cbp(260, 900, 1)) * clfo(n, (5, 7, 11), r, .7, 1) * .4
    for _ in range(620): m = N(.08); cadd(y, bubbles(m, 1, r, .001, .008, (700, 3400), 1., (.004, .014)), r.integers(n), r.uniform(.05, .34) ** 1.2)
    return norm(y, .8)
def hearth():
    """11 s: a small, well behaved fire"""
    n = N(11); r = rng('hearth8'); g = clfo(n, range(14, 60, 7), r, .5, 1); y = cfilt(noise(n, r), cbp(80, 460, 1)) * g * .55 + cfilt(noise(n, r), cbp(900, 3600, 1)) * g ** 2 * .06
    for _ in range(70): m = N(.05); cadd(y, bp(noise(m, r), 1100 + 2300 * r.uniform(), 9000) * env(m, .0002, r.uniform(.0006, .004)) * 3, r.integers(n), .06 + .5 * r.uniform() ** 3)
    for _ in range(7): cadd(y, clack(N(.25), r.uniform(420, 900), r, 0, .012, 8), r.integers(n), r.uniform(.15, .4))
    return norm(y, .8)
def myclock():
    """4 s: his clock. Tick, tock, and a very slight limp, because of the wheel that is upside down"""
    n = N(4); r = rng('myclock8'); y = np.zeros(n)
    for k in range(8): m = N(.3); cadd(y, clack(m, 1720 if k % 2 else 1380, r, 0, .011, 8) * .8 + body(m, r, 250 if k % 2 else 205, .016) * .5 + modal(m, [640, 1190], [.05, .03], [.16, .1], r, .001), N(k * .5 + (.022 if k % 4 == 3 else 0)), (1., .84, .96, .78)[k % 4])
    return norm(y, .8)
def crowd8():
    """14 s: forty thousand people being pleasant, a square's worth of them. There are no words in it, and nobody raises a voice"""
    n = N(14); r = rng('crowd8'); y = np.zeros(n)
    for k in range(26): x = murmur(crowd('m%d' % (k % 8 + 1)), r, 1500 + 500 * (k % 3)); f = r.uniform(.93, 1.07); x = np.interp(np.arange(0, len(x), f), np.arange(len(x)), x); m = N(.05); x[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m); cadd(y, x[:n], N(k * 14 / 26), r.uniform(.35, .8))
    return norm(comp(y + cconv(st(y), room8('green')).mean(1) * .22, -18, 2.2, .02, .2), .8)
def swish():
    """BEAT-long shuffles, 48 beats: a floor full of people waltzing with their eyes shut"""
    n = N(48 * BEAT); r = rng('swish8'); y = np.zeros(n)
    for b in range(48):
        for _ in range(7 if b % 3 == 0 else 4): m = N(.3); cadd(y, bp(noise(m, r), 700, 3600, 1) * env(m, .03, .05) * .5 + body(m, r, r.uniform(90, 130), .018, .01) * .35, int(b * BEAT * SR + r.normal(0, .028) * SR) % n, r.uniform(.3, .9) * (1. if b % 3 == 0 else .6))
    return norm(y, .8)
def engine8():
    """8 s: the slow train standing: a big old electric engine that hums a fourth and breathes out now and then"""
    n = N(8); r = rng('engine8'); t = T(n); y = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((50, .4), (100, .5), (150, .2), (133.5, .18), (300, .10), (600, .04))) + cfilt(noise(n, r), cbp(300, 1500, 1)) * .14
    m = N(1.6); cadd(y, bp(noise(m, r), 1100, 7000, 1) * env(m, .02, .30) * .5, N(3.1), 1.); return norm(y, .8)
def run8():
    """8 s: the train, going"""
    n = N(8); r = rng('run8'); y = cfilt(noise(n, r), cbp(50, 380, 1)) * clfo(n, (8, 16, 24), r, .6, 1) * 1.2 + cfilt(noise(n, r), cbp(900, 3200, 1)) * .10
    for k in range(8):
        for d, g in ((0, 1.), (.15, .85), (.5, .7), (.65, .6)): m = N(.4); cadd(y, body(m, r, 66, .05, .001) * 1.6 + clack(m, 240, r, .001, .04, 11) * .6, N(k + d), g)
    return norm(y, .8)
def lampred():
    n = N(3); r = rng('lampred'); t = T(n); return norm(np.sin(2 * np.pi * 120 * t) * .5 + np.sin(2 * np.pi * 240 * t) * .3 + np.sin(2 * np.pi * 480 * t) * .1 + cfilt(noise(n, r), cbp(900, 5000, 1)) * .06 * (1 + np.sin(2 * np.pi * 120 * t)), .8)
def openmic():
    """5 s: a microphone that somebody has left on: the square, heard through a cone"""
    n = N(5); r = rng('openmic'); t = T(n); return norm(cfilt(noise(n, r), cbp(400, 3200, 1)) * clfo(n, (2, 3, 5), r, .7, 1) * .5 + np.sin(2 * np.pi * 120 * t) * .10 + np.sin(2 * np.pi * 360 * t) * .06 + np.sin(2 * np.pi * 1870 * t) * clfo(n, (1, 2), r, 0, 1) ** 4 * .05, .8)
# ---------------------------------------------------------------- once
def grass8(i): return fin8(step4('grass', i), .03)
def gravel8(i): return fin8(step4('gravel', i), .04)
def tdoor(i):
    """streetcar doors: a sigh, two leaves, a soft stop"""
    r = rng('tdoor', i); n = N(1.9); return fin8(steam8(n, r, 0, .22, .7) + servo(n, r, 210 if i else 180, .1, .9, .25, .5) * .4 + rust(n, r, .12, .8, (300, 900), g=.25) + clack(n, 420, r, 1.0, .03, 10) * .9 + body(n, r, 110, .03, 1.0) * 1. + steam8(n, r, 1.06, .16, .5), .12, 'cabin', fade=.3)
def steam8(n, r, at, dur, g): t = T(n) - at; return bp(noise(n, r), 1300, 9000, 1) * np.clip(t / .015, 0, 1) * np.exp(-np.maximum(0, t) / dur * 1.4) * (t > 0) * g
def leaf8(i): r = rng('leaf8', i); n = N(1.6); return fin8(clack(n, 880, r, .0, .016, 9) * .8 + clack(n, 1300, r, .06, .010, 7) * .5 + pad(late(creak(i % 3, 240, 520, .9), .14), n) * .10 + bp(noise(n, r), 160, 900, 1) * np.clip((T(n) - .1) / .3, 0, 1) * np.exp(-np.maximum(0, T(n) - .4) / .25) * .25, .14, 'parlor', fade=.3)
def squeak8(i=0):
    """the gate. It is on tape in his head since he was eight: up a minor sixth, and a small one on the way back"""
    r = rng('squeak8'); n = N(3.); t = T(n); y = np.zeros(n)
    for a, d, f0, f1, g in ((.12, .62, 640, 1016, 1.), (1.02, .30, 905, 760, .5)): u = np.clip((t - a) / d, 0, 1); f = f0 * (f1 / f0) ** (u ** 1.4) * (1 + .012 * np.sin(2 * np.pi * 27 * t)); p = 2 * np.pi * np.cumsum(f) / SR; w = np.sin(np.pi * u) ** .6 * ((t > a) & (t < a + d)); y += (sat(np.sin(p) + .5 * np.sin(2 * p) + .32 * np.sin(3 * p) + .16 * np.sin(5 * p), 1.6) * .5 + bp(noise(n, r), 1500, 5200, 1) * .25) * w * g * (.72 + .28 * np.sin(2 * np.pi * 61 * t))
    return fin8(y * .8 + clack(n, 720, r, .0, .02, 9) * .8 + clack(n, 540, r, 1.42, .035, 11) * .7 + body(n, r, 140, .03, 1.42) * .5, .10, fade=.4)
def bell8(i): n = N(2.6); r = rng('bell8', i); y = sum(modal(n, np.array([1, 2.02, 2.76, 4.1, 5.4]) * 1244, [.75, .5, .3, .16, .08], [1, .5, .5, .3, .2], r, a, .0006) * g for a, g in (((.0, 1.), (.26, .9)) if i == 0 else ((.0, 1.),))); return fin8(y, .08, 'cabin', fade=.6)
def give8(i=0): r = rng('give8'); n = N(1.9); return fin8(cloth(n, r, .0, .4, .8) + clack(n, 480, r, .42, .05, 12) * 1.1 + body(n, r, 120, .035, .42) * 1.3 + scrape(n, 300, 2400, r, .52, .4, 30) * .5 + clack(n, 760, r, 1.2, .025, 10) * .8 + modal(n, [1568, 3140], [.2, .1], [.3, .1], r, 1.3), .12, 'cabin', fade=.3)
def sit8(i): r = rng('sit8', i); n = N(1.4); return fin8(cloth(n, r, .0, .4, 1.) + pad(creak(i % 3, 150, 420, 1.), n) * .3 + body(n, r, 84, .05, .22) * 1.1 + cloth(n, r, .4, .5, .5), .08, 'parlor', fade=.3)
def rise8(i=0): r = rng('rise8'); n = N(1.1); return fin8(cloth(n, r, .0, .55, 1.) + pad(creak(2, 180, 460, .7), n) * .3 + body(n, r, 96, .03, .46) * .6, .08, 'parlor', fade=.2)
def bread8(i=0): r = rng('bread8'); n = N(1.6); return fin8(sum(clfo(n, range(9, 40, 5), r, 0, 1) ** 3 * bp(noise(n, r), 2200, 9500, 1) * np.where((T(n) > a) & (T(n) < a + d), 1, 0) for a, d in ((.05, .5), (.8, .4))) * .8 + cloth(n, r, .1, .6, .4), .06, 'cabin', fade=.3)
def knock8(i): r = rng('knock8', i); n = N(1.7); return fin8(sum((body(n, r, 150, .028, a) * 1.3 + clack(n, 520, r, a, .035, 10) * .8) * g for a, g in ((.02, .9), (.30, 1.), (.62 + .03 * i, .8))), .22, 'parlor', fade=.4)
def mic8(i): r = rng('mic8', i); n = N(2.4); t = T(n); y = clack(n, 900, r, .0, .014, 8) * .8 + body(n, r, 90, .06, .0) * 1.2; y = y + (np.sin(2 * np.pi * 1870 * t) * np.clip(t / .5, 0, 1) ** 2 * np.exp(-np.maximum(0, t - .62) / .09) * .5 if i == 0 else 0); y = sat(peak(bp(y, 240, 4200, 1), 1300, 4, 1.), 1.6); d = np.zeros(n); m = N(.23); d[m:] = lp(y, 1800, 1)[:-m]; return fin8(y + d * .35, .10, fade=.5)
def tick8(i=0): r = rng('ticket8'); n = N(2.6); return fin8(clfo(n, range(20, 60, 7), r, 0, 1) * bp(noise(n, r), 1800, 8000, 1) * (T(n) < .16) * .7 + sum(modal(n, [2093, 4190, 6300], [.6, .3, .12], [1, .4, .2], r, a, .0005) for a in (.55,)) * .6 + scrape(n, 260, 1900, r, 1.1, .5, 26) * .6 + clack(n, 460, r, 1.66, .05, 12) * 1. + body(n, r, 110, .035, 1.66) * 1.2, .08, fade=.4)
def key8(i=0): r = rng('key8'); n = N(1.7); return fin8(sum(modal(n, np.array([2350, 3720, 5480]) * q, [.16, .1, .05], [1, .7, .4], r, a, .0004) * g for a, q, g in ((.03, 1., 1.), (.16, 1.03, .6), (.34, .98, .4))) + clack(n, 1500, r, .0, .012, 7) * .7, .16, 'parlor', fade=.4)
def lock8(i=0):
    """an actual lock: the key finds it, five levers lift, a bolt that has not moved for eleven years goes home. Then a relay the size of a loaf lets go"""
    r = rng('lock8'); n = N(4.4); y = clack(n, 1700, r, .0, .012, 8) * .7 + scrape(n, 900, 5200, r, .03, .16, 60) * .5 + sum(clack(n, 1250 - 90 * k, r, .62 + .075 * k, .014, 8) * (.5 + .08 * k) for k in range(5)) + clack(n, 360, r, 1.12, .07, 14) * 1.5 + body(n, r, 92, .06, 1.12) * 1.9 + rust(n, r, .62, .46, (240, 900), g=.5)
    return fin8(y + clack(n, 240, r, 1.92, .09, 14) * 1.2 + body(n, r, 62, .10, 1.92) * 2.1 + modal(n, [118, 236, 354], [.5, .3, .2], [.4, .2, .1], r, 1.93), .22, 'parlor', fade=.8)
def lever8(i):
    """points: ice breaks off the rod, the lever comes over, two tons of rail move a hand's width"""
    r = rng('lever8', i); n = N(2.9); return fin8(clack(n, 900, r, .0, .03, 11) * .8 + sum(clack(n, r.uniform(1700, 4200), r, a, .012, 7) * .35 for a in r.uniform(.0, .5, 12)) + rust(n, r, .04, .5, (180, 800), g=1.1) + clack(n, 210, r, .56, .10, 15) * 1.5 + body(n, r, 58, .10, .56) * 2.6 + modal(n, [388, 641, 1012, 1530], [.5, .36, .22, .12], [.4, .3, .2, .1], r, .57), .16, 'gorge', fade=.7)
def strain8(i): r = rng('strain8', i); n = N(1.3); return fin8(rust(n, r, .0, 1.1, (160, 620), g=1.) + sum(clack(n, r.uniform(1500, 3800), r, a, .010, 7) * .3 for a in r.uniform(.0, 1., 7)), .10, 'gorge', fade=.2)
def off8(i=0):
    """nineteen of them at once. The chord they start up with, backwards, and then a great deal of metal being put down gently"""
    r = rng('off8'); n = N(7.); y = np.zeros((n, 2))
    for k in range(9):
        p = r.uniform(-.9, .9); a = r.uniform(.0, 1.4); m = N(3.4); t = T(m); f = r.uniform(300, 520) * np.exp(-t / 1.1) + 36; e = np.exp(-t / .9); cadd(y, pan((np.sin(2 * np.pi * np.cumsum(f) / SR) * .4 + servo(m, r, r.uniform(200, 320), .0, 2.2, .3, .6) * .25) * e, p), N(a), .5); [cadd(y, pan(chime(N(1.8), q, 0, .3), p), N(a + .13 * j), .10) for j, q in enumerate((79, 74, 67))]
        m = N(1.4); cadd(y, pan(body(m, r, r.uniform(62, 88), .06) * 1.6 + clack(m, r.uniform(280, 520), r, .01, .06, 12) * .6, p), N(a + r.uniform(3., 3.9)), r.uniform(.3, .6))
    return fin8(y, .3, 'gorge', fade=1.6)
def tstop(i=0):
    """a long train finding out that it is not going any further"""
    r = rng('tstop8'); n = N(6.); t = T(n); e = np.clip(t / .3, 0, 1) * np.clip((3.6 - t) / .5, 0, 1); f = 2350 * (1 - .22 * np.clip(t / 3.6, 0, 1)); p = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 31 * t))) / SR; y = (np.sin(p) + .4 * np.sin(1.507 * p) + .3 * np.sin(2.01 * p)) * e ** 2 * .20 * (.7 + .3 * clfo(n, range(30, 90, 11), r, 0, 1)) + bp(noise(n, r), 90, 700, 1) * e * 1. + bp(noise(n, r), 2000, 7000, 1) * e * .10
    return fin8(y + sum(clack(n, 190, r, a, .10, 14) * g + body(n, r, 54, .1, a) * 1.6 * g for a, g in ((3.6, 1.), (3.82, .7), (4.06, .5), (4.34, .35))) + steam8(n, r, 4.4, .9, .5), .24, 'gorge', fade=1.)
def tgo(i=0):
    """couplings, one after another down the length of it, and a horn that is for you"""
    r = rng('tgo8'); n = N(9.); t = T(n); e = np.clip(t / .06, 0, 1) * np.clip((1.9 - t) / .25, 0, 1); hn = sum(a * sat(np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 5 * t)) + .4 * np.sin(4 * np.pi * f * t), 1.6) for f, a in ((277, .5), (349, .45), (415, .4), (466, .22))) * e
    y = np.zeros(n); [cadd(y, clack(N(1.4), 170 + 12 * k, r, 0, .11, 14) * 1.1 + body(N(1.4), r, 52, .1) * 1.8, N(2.5 + .26 * k), 1 - .12 * k) for k in range(5)]; g = np.clip((t - 3.4) / 4., 0, 1); return fin8(lp(hn, 2600, 1) * .75 + y + bp(noise(n, r), 50, 420, 1) * g * .9, .30, 'gorge', fade=2.2)
def askup(i=0): n = N(.7); return finish(norm(chime(n, 74, .0, .10) * .6 + chime(n, 79, .07, .14) * .5), .1) * .8
def askmove(i): r = rng('askmove', i); n = N(.12); return finish(norm(clack(n, 1500 + 90 * i, r, 0, .006, 6) * .6 + chime(n, 86, 0, .015) * .3), .03) * .8
def askpick(i=0): r = rng('askpick'); n = N(.6); return finish(norm(clack(n, 900, r, 0, .012, 8) * .6 + chime(n, 67, .0, .16) * .7), .1) * .8
def owl8(i=0): n = N(3.6); f = lambda b: (lambda u: b * (1 + .04 * np.sin(np.pi * u))); return fin8(sum(whistle(n, a, d, f(b), g, (1, .12, .02), .6) for a, d, b, g in ((.05, .26, 372, .6), (.42, .24, 378, .7), (.95, .50, 384, 1.), (1.75, .42, 366, .8))), .30, fade=.6)
def pan8(i): r = rng('pan8', i); n = N(1.2); return fin8(modal(n, np.array([1, 1.71, 2.6, 3.9]) * r.uniform(900, 1500), [.12, .08, .05, .03], [1, .6, .4, .2], r, .0, .0006) + clack(n, 1200, r, .14, .010, 7) * .4, .12, 'parlor', fade=.3)
def tail8(gun, kind, i=0): src = (carbine if gun == 'c' else shotgun)(i); L = dict(green=2.2, cabin=.6, parlor=.8, gorge=3.4)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room8(kind, 7 + i)), n); y = hp(shelf(y, 170, -2, False), 70) * np.minimum(1, T(n) / .010)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), L * .4)
def board8(i): r = rng('board8', i); n = N(1.8); return fin8(lp(pad(creak(i % 3, 130, 380, 1.3), n), 1600, 1) + body(n, r, 120, .02, .1) * .15, .16, 'parlor', fade=.4)
