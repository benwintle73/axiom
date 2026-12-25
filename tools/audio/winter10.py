"""Chapter 10, everything that is not a voice or a tune. Minus nineteen. One rule: outside, nothing comes back; inside, everything is either warm or getting colder, and you can hear which.
snow     no echo at all, and a wind that finds every edge
street   two rows of dark fronts, a hand's width of snow on each of them
vault    brick, black water, a great many people being quiet
hotel    a big dining room with boards for windows
wing     stone, a stair, a door that does not shut properly
plant    a cellar with one large thing in it
ward     a long room, most of it asleep"""
from garden8 import *; import flood as F2, cold as K0
R10 = {}; C10DIR = V1.VDIR + '/c10'
def room10(kind, seed=0):
    if (kind, seed) in R10: return R10[kind, seed]
    o = []
    for c in range(2):
        r = rng('winter-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'snow': y = .02 * diffuse(.9, (.5, .42, .28, .16, .09, .05, .03), r, .12) + taps(.9, [(j(.007), .34, 1300), (j(.21), .05, 700)], r)
        if kind == 'street': y = .06 * diffuse(1.5, (1.2, 1.1, .8, .5, .28, .14, .08), r, .07) + taps(1.5, [(j(.009), .3, 1600), (j(.078), .30, 2100), (j(.121), .22, 1700), (j(.203), .12, 1200), (j(.34), .06, 900)], r)
        if kind == 'vault': y = .60 * diffuse(2.8, (2.4, 2.4, 2.2, 1.9, 1.4, .8, .35), r, .02) + taps(2.8, [(j(.021), .5, 6200), (j(.046), .44, 5000), (j(.071), .36, 3900), (j(.12), .28, 2900)], r)
        if kind == 'hotel': y = .38 * diffuse(1.1, (.95, .9, .74, .6, .45, .28, .15), r, .010) + taps(1.1, [(j(.013), .5, 5000), (j(.029), .4, 4100), (j(.044), .28, 3000), (j(.075), .16, 2000)], r)
        if kind == 'wing': y = .55 * diffuse(2., (1.7, 1.7, 1.6, 1.4, 1.1, .7, .35), r, .012) + taps(2., [(j(.011), .5, 7000), (j(.026), .44, 6000), (j(.049), .32, 4600), (j(.091), .2, 3000)], r)
        if kind == 'plant': y = .55 * diffuse(1.6, (1.8, 1.6, 1.3, 1., .7, .42, .22), r, .008) + taps(1.6, [(j(.009), .6, 5200), (j(.019), .5, 4300), (j(.034), .36, 3300)], r) + modal(N(1.6), [58, 87, 141], [.5, .4, .3], [.02, .016, .01], r)
        if kind == 'ward': y = .30 * diffuse(1., (.8, .72, .6, .48, .38, .26, .15), r, .010) + taps(1., [(j(.012), .5, 5200), (j(.031), .36, 4200), (j(.068), .22, 2900)], r)
        o.append(finish(hp(y, 45), .12))
    y = np.stack(o, 1); R10[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R10[kind, seed]
def fin10(x, g=.08, kind='hotel', pk=.92, fade=.05, drive=1.08): w = conv(x, room10(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def run(n, r, f0, f1, tau, at=0., h=((1, 1.), (2, .5), (3, .28), (5, .12))): t = np.maximum(0, T(n) - at); f = f1 + (f0 - f1) * np.exp(-t / tau); p = 2 * np.pi * np.cumsum(f) / SR; return sum(a * np.sin(k * p + k) for k, a in h) * (T(n) >= at)
def gate_(n, a, b, ramp=.01): t = T(n); return np.clip((t - a) / ramp, 0, 1) * np.clip((b - t) / ramp, 0, 1)
def loop_(n, f): L = n / SR; return np.round(f * L) / L
def frost(n, r, at, dur, count=40, g=1., f=(1800, 8200)):
    """thin ice letting go of something: not one crack but a great many, close together and then further apart"""
    y = np.zeros(n)
    for a in at + dur * r.uniform(0, 1, count) ** 1.8: q = r.uniform(*f); y += modal(n, [q, q * 1.57, q * 2.3], [.012, .007, .004], [1, .5, .3], r, a, .0002) * r.uniform(.1, 1) ** 2
    return y * g
def snap(n, r, at, f=1300, g=1.): return (clack(n, f, r, at, .012, 9) * 1.2 + bp(noise(n, r), 2400, 11000, 1) * env(n, .0002, .006, at) * 1.6 + body(n, r, f * .16, .018, at) * .8) * g
def flame(n, r, lo=70, hi=420, rate=(9, 17, 31, 47)): return cfilt(noise(n, r), cbp(lo, hi, 1)) * clfo(n, rate, r, .35, 1)
def crackle(y, r, count, lo=1200, hi=9000, g=.5): [cadd(y, bp(noise(N(.04), r), lo, hi) * env(N(.04), .0002, r.uniform(.0006, .004)) * 3, r.integers(len(y)), g * r.uniform() ** 3 + .02) for _ in range(count)]
def howl(n, r, notes, cyc, q=7, g=1.):
    """wind in a gap that has a width, and so a note"""
    o = np.zeros((n, 2)); f = np.fft.rfftfreq(n, 1 / SR)
    for k, (m, p) in enumerate(notes): e = clfo(n, cyc, r, 0, 1) ** 2.2; y = np.fft.irfft(np.fft.rfft(noise(n, r)) * np.exp(-((f - m) / q) ** 2), n); o += pan(norm(y, 1.) * e, p)
    return o * g
# ---------------------------------------------------------------- beds
def b_hill10():
    """27 s: nineteen below, and open on three sides. The wind is thin, and it has a wire in it"""
    n = N(27); r = rng('b hill10'); g = clfo(n, (1, 2, 3, 5, 8), r, .32, 1)[:, None]; g2 = clfo(n, (2, 3, 7, 11), r, .1, 1)[:, None]; o = wide(n, r, cbp(45, 210, 1)) * g * .8 + wide(n, r, cbp(260, 1000, 1)) * g ** 1.6 * .42 + gust(n, r, 340, 760, (2, 3, 5), .8, .08) * .22 + howl(n, r, ((587, -.5), (880, .6)), (1, 2, 3), 6, .035) + wide(n, r, cbp(3800, 10500, 1)) * g2 ** 2 * .10
    for _ in range(80): m = N(r.uniform(.10, .45)); cadd(o, pan(bp(noise(m, r), 4200, 12000, 1) * np.sin(np.pi * np.arange(m) / m) ** 2, r.uniform(-1, 1)), r.integers(n), r.uniform(.015, .07))
    return norm(comp(o, -15, 2, .05, .4), .8)
def b_street10():
    """24 s: snow falling between houses. Everything that would have answered has a coat on. An iron sign, somewhere, now and then"""
    n = N(24); r = rng('b street10'); g = clfo(n, (1, 2, 3, 5), r, .45, 1)[:, None]; o = wide(n, r, cbp(40, 170, 1)) * g * .8 + wide(n, r, cbp(200, 620, 1)) * g ** 2 * .22 + howl(n, r, ((392, .7),), (1, 2, 5), 8, .03) + wide(n, r, cbp(5200, 12000, 1)) * .022
    for _ in range(420): cadd(o, pan(bp(noise(N(.012), r), 5000, 12000, 1) * env(N(.012), .001, .003), r.uniform(-1, 1)), r.integers(n), r.uniform(.01, .06))
    w = np.zeros_like(o); [cadd(w, pan(pad(creak(k % 3, 420, 980, 1.1), N(1.6)), p), N(a), .028) for k, (a, p) in enumerate(((4.2, -.8), (5.5, -.8), (17.3, -.8)))]; return norm(o + w + cconv(w, room10('street')) * .5, .8)
def b_storm10():
    """29 s: the same hill at night, with all of it in the air"""
    n = N(29); r = rng('b storm10'); g = clfo(n, (1, 2, 3, 5, 8), r, .42, 1)[:, None]; o = wide(n, r, cbp(36, 170, 1)) * g * 1. + wide(n, r, cbp(220, 1300, 1)) * g ** 1.7 * .62 + gust(n, r, 300, 900, (2, 3, 5, 7), .8, .07) * .34 + howl(n, r, ((494, -.7), (659, .4), (740, .8)), (1, 2, 3, 5), 7, .07) + wide(n, r, cbp(3200, 11000, 1)) * g ** 2.4 * .22
    return norm(comp(o, -14, 2.4, .05, .4), .8)
def b_vault10():
    """26 s: a hall under the street. Black water against brick, a great many people under blankets, and nobody talking to anybody"""
    n = N(26); r = rng('b vault10'); o = wide(n, r, cbp(50, 210, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] * .5 + wide(n, r, cbp(300, 1100, 1)) * .03; w = np.zeros_like(o)
    for k in range(17): cadd(w, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .16))
    for k in range(9): m = N(1.6); cadd(w, pan(F2.push(m, r, .1, .8, 110, 620, .4) + bubbles(m, 14, r, .2, 1.2, (240, 1100), .4, (.005, .016)), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .11))
    for k in range(10): x = murmur(crowd('m%d' % (k % 8 + 1)), rng('mm10', k), 1300); x = x[:N(2.1)]; m = len(x); cadd(w, pan(x * np.sin(np.pi * np.arange(m) / m) ** .7, r.uniform(-1, 1)), r.integers(n), r.uniform(.018, .042))
    for k in range(12): cadd(w, pan(lp(cloth(N(1.), r, .05, r.uniform(.3, .7), 1.), 2600, 1), r.uniform(-1, 1)), r.integers(n), r.uniform(.02, .05))
    for k in range(4): cadd(w, pan(cough10(k), r.uniform(-1, 1)), N(3.1 + 6.4 * k), .035)
    return norm(o + w + cconv(w, room10('vault')) * .8, .8)
def b_hotel10():
    """23 s: a room for eighty dinners. The wind leans on the boards and the boards think about it"""
    n = N(23); r = rng('b hotel10'); g = clfo(n, (1, 2, 3, 5), r, .3, 1)[:, None]; o = wide(n, r, cbp(45, 180, 1)) * g * .7 + wide(n, r, cbp(200, 560, 1)) * g ** 2 * .16 + howl(n, r, ((294, -.6), (349, .5)), (1, 2, 3), 8, .05); w = np.zeros_like(o)
    for k in range(6): cadd(w, pan(creak(k % 3, 120 + 40 * (k % 2), 420, 1.5), r.uniform(-.9, .9)), N(1.3 + 3.7 * k + r.uniform(0, 1)), r.uniform(.04, .08))
    for k in range(5): cadd(w, pan(body(N(.6), r, 92, .04, .02) + lp(clack(N(.6), 300, r, .02, .04, 11), 1400, 1), r.uniform(-1, 1)), r.integers(n), r.uniform(.04, .09))
    for k in range(7): f = r.uniform(1900, 3900); cadd(w, pan(modal(N(.8), [f, f * 1.7], [.16, .08], [1, .3], r, 0, .0005), .3), r.integers(n), r.uniform(.006, .014))      # a chandelier
    return norm(o + w + cconv(w, room10('hotel')) * .5, .8)
def b_wing10():
    """21 s: a stone hall with the wind under its door"""
    n = N(21); r = rng('b wing10'); g = clfo(n, (1, 2, 3, 5), r, .3, 1)[:, None]; o = wide(n, r, cbp(40, 160, 1)) * g * .8 + wide(n, r, cbp(260, 700, 1)) * g ** 2 * .14 + howl(n, r, ((233, 0), (277, .4)), (1, 2, 3), 6, .06); w = np.zeros_like(o)
    for k in range(3): cadd(w, pan(K0.radiator(k), r.uniform(-.8, .8)), N(3 + 6.6 * k), .05)
    for k in range(3): cadd(w, pan(creak(k, 90, 280, 1.8), r.uniform(-.8, .8)), N(5.5 + 6 * k), .05)
    return norm(o + w + cconv(o * .3 + w, room10('wing')) * .5, .8)
def b_plant10():
    """19 s: two cold boilers and the river of air over the grating"""
    n = N(19); r = rng('b plant10'); o = wide(n, r, cbp(38, 150, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] + howl(n, r, ((147, -.5), (196, .5)), (1, 2, 3), 5, .06) + wide(n, r, cbp(240, 900, 1)) * .05; w = np.zeros_like(o)
    for k in range(4): cadd(w, pan(groan_(N(2.4), r), r.uniform(-.8, .8)), N(1.4 + 4.6 * k), .09)
    for k in range(8): cadd(w, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.04, .12))
    return norm(o * .5 + w + cconv(w, room10('plant')) * .7, .8)
def b_ward10():
    """25 s: eight windows with no glass in, four floors up"""
    n = N(25); r = rng('b ward10'); g = clfo(n, (1, 2, 3, 5, 7), r, .3, 1)[:, None]; o = wide(n, r, cbp(50, 260, 1)) * g * .9 + wide(n, r, cbp(300, 1200, 1)) * g ** 1.8 * .30 + howl(n, r, ((330, -.8), (392, -.2), (440, .4), (523, .9)), (1, 2, 3, 5), 8, .11)
    w = np.zeros_like(o)
    for k in range(18): m = N(r.uniform(.5, 1.1)); cadd(w, pan(bp(noise(m, r), 240, 2400, 1) * np.abs(np.sin(2 * np.pi * r.uniform(5, 9) * T(m))) ** 3 * np.sin(np.pi * np.arange(m) / m), r.uniform(-1, 1)), r.integers(n), r.uniform(.08, .2))      # a blind
    for k in range(5): cadd(w, pan(modal(N(1.), np.array([1, 2.3, 3.8]) * r.uniform(420, 610), [.14, .09, .05], [1, .5, .3], r, 0, .001), r.uniform(-1, 1)), r.integers(n), .02)
    return norm(o + w + cconv(w, room10('ward')) * .5, .8)
def b_sleep10():
    """32 s: a hundred people breathing out. Each has a length of breath of their own; close by you can tell them apart, and after that it is weather"""
    n = N(32); r = rng('b sleep10'); o = wide(n, r, cbp(60, 300, 1)) * clfo(n, (1, 2, 3), r, .6, 1)[:, None] * .05; w = np.zeros_like(o)
    for k in range(13):      # the near ones
        c = int(r.integers(6, 11)); d = 32 / c; p = r.uniform(-1, 1); g = r.uniform(.10, .30); tn = .05 if k in (2, 7) else 0; ro = .5 if k in (4,) else .25 if k == 9 else 0
        for q in range(c): cadd(o, pan(K0.breath(r, d * r.uniform(.74, .86), tn, ro if q % 3 else ro * .4), p), N(d * q + k * .47 + r.uniform(0, .25)), g * r.uniform(.8, 1.05))
    for k in range(60): d = r.uniform(3.4, 5.6); y = K0.breath(r, d * .8); a = r.integers(n); p = r.uniform(-1, 1); cadd(w, pan(lp(y, 1700, 1), p), a, r.uniform(.05, .11))
    for a, k, p in ((5.2, 1, -.7), (14.8, 2, .8), (24.1, 0, .2)): cadd(w, pan(lp(K0.turnover(k), 3200, 1), p), N(a), .05)
    for a, k, p in ((9.3, 1, .6), (27.4, 3, -.8)): cadd(w, pan(cough10(k), p), N(a), .045)
    return norm(o * .7 + w + cconv(o * .4 + w, room10('ward')) * .5, .8)
def b_roof10():
    """24 s: evening, no wind to speak of. A city that is standing still, from above. A long way down an engine is keeping count"""
    n = N(24); r = rng('b roof10'); g = clfo(n, (1, 2, 3), r, .5, 1)[:, None]; o = wide(n, r, cbp(45, 190, 1)) * g * .7 + wide(n, r, cbp(260, 800, 1)) * g ** 2 * .10 + wide(n, r, cbp(2200, 6000, 1)) * .008; e = np.zeros(n)
    [cadd(e, sat(sweep(N(.2), 96, 52, .014) * env(N(.2), .002, .040) * 1.5, 1.6), k * n // 480, (1., .84, .95, .8)[k % 4]) for k in range(480)]; return norm(o + st(cfilt(e, cbp(40, 420, 2))) * .06, .8)
# ---------------------------------------------------------------- loops that stand somewhere
def stove10():
    """12 s: an iron stove with something in it. It draws, it ticks, it drops a coal"""
    n = N(12); r = rng('stove10'); y = flame(n, r, 60, 360) * 1. + flame(n, r, 420, 1500, (13, 22, 37)) * .20 + cfilt(noise(n, r), cbp(150, 210, 1)) * clfo(n, (2, 3, 5), r, .4, 1) * .5; crackle(y, r, 210, g=.75)
    for a in np.sort(r.uniform(0, 12, 15)): f = r.uniform(900, 2100); cadd(y, modal(N(.3), [f, f * 1.8, f * 2.9], [.03, .02, .01], [1, .5, .3], r, 0, .0004), N(a), r.uniform(.05, .2))
    for a in (3.7, 9.2): cadd(y, body(N(.5), r, 150, .03) * .7 + bp(noise(N(.5), r), 600, 5000, 1) * env(N(.5), .002, .05) * .8, N(a), .5)
    return norm(y, .8)
def ember10():
    """14 s: the same stove with next to nothing in it. The iron gets shorter as it gets cold, and says so"""
    n = N(14); r = rng('ember10'); y = flame(n, r, 60, 240) * .22; crackle(y, r, 26, 1600, 7000, .4)
    for a in np.sort(r.uniform(0, 14, 22)): f = r.uniform(620, 1700); cadd(y, modal(N(.6), np.array([1, 1.83, 2.9, 4.2]) * f, [.10, .06, .03, .02], [1, .5, .3, .2], r, 0, .0004) + body(N(.6), r, 210, .010) * .3, N(a), r.uniform(.12, .5))
    return norm(y, .8)
def brazier10():
    """9 s: an open fire in a basket: chair legs"""
    n = N(9); r = rng('brazier10'); y = flame(n, r, 90, 640, (11, 19, 29, 41)) + flame(n, r, 700, 3600, (17, 31, 53)) * .30; crackle(y, r, 260, 1500, 10000, 1.); return norm(y, .8)
def pump10():
    """8 s: an old electric pump on a battery. A long push, and a long rest"""
    n = N(8); r = rng('pump10'); t = T(n); y = sum(a * np.sin(2 * np.pi * loop_(n, f) * t) for f, a in ((49, .16), (98, .18), (147, .08), (294, .03)))
    for k in range(8): m = N(.95); e = np.sin(np.pi * np.clip(T(m) / .8, 0, 1)) ** 1.6; cadd(y, bp(noise(m, r), 130, 760, 1) * e * 1.1 + bp(noise(m, r), 900, 2600, 1) * e ** 2 * .12 + body(m, r, 66, .06, .03) * .9 + clack(m, 310, r, .02, .03, 11) * .35, k * n // 8); cadd(y, bubbles(N(.8), 24, r, .1, .7, (180, 900), .5, (.006, .02)), k * n // 8 + N(.2))
    return norm(y, .8)
def flood10():
    """10 s: water that is coming in"""
    n = N(10); r = rng('flood10'); y = cfilt(noise(n, r), cbp(260, 1900, 1)) * clfo(n, (7, 11, 16, 23), r, .6, 1) * .7 + cfilt(noise(n, r), cbp(80, 260, 1)) * .4 + cfilt(noise(n, r), cbp(2400, 7000, 1)) * clfo(n, (5, 9, 14), r, .4, 1) * .12; [cadd(y, bubbles(N(.09), 1, r, .001, .008, (260, 2200), 1., (.004, .018)), r.integers(n), r.uniform(.05, .4) ** 1.2) for _ in range(500)]; return norm(y, .8)
def engine10(): return K0.gen_run()
def engwall10():
    """12 s: the same engine from the other end of the building: no edges left on it, only that it goes on"""
    y = np.tile(K0.gen_run(), 2); n = len(y); r = rng('engwall10'); return norm(cfilt(y, lambda f: (1 / np.sqrt(1 + (f / 165) ** 4)) / np.sqrt(1 + (36 / np.maximum(f, 1)) ** 4)) * clfo(n, (1, 2, 3), r, .8, 1) + cfilt(y, cbp(240, 520, 2)) * .05, .8)
def runners10():
    """5 s: two wooden runners, a rope, and whoever is on the other end of it"""
    n = N(5); r = rng('runners10'); y = cfilt(noise(n, r), cbp(500, 3200, 1)) * clfo(n, (6, 10, 15, 25), r, .5, 1) * .7 + cfilt(noise(n, r), cbp(3600, 9500, 1)) * clfo(n, (9, 14, 22), r, .4, 1) * .22; [cadd(y, packed(N(.3), r, .0, .16, .8, .9), r.integers(n), r.uniform(.1, .3)) for _ in range(16)]; [cadd(y, creak(k % 3, 180, 420, .8), N(.4 + 1.3 * k), .14) for k in range(3)]; return norm(y, .8)
def fast10():
    """6 s: the same sled, and nobody pulling"""
    n = N(6); r = rng('fast10'); y = cfilt(noise(n, r), cbp(380, 2600, 1)) * clfo(n, (9, 14, 23, 31), r, .6, 1) + cfilt(noise(n, r), cbp(120, 420, 1)) * clfo(n, (5, 8, 13), r, .5, 1) * .9 + cfilt(noise(n, r), cbp(3000, 11000, 1)) * clfo(n, (4, 7, 11), r, .5, 1) * .5; [cadd(y, body(N(.3), r, r.uniform(80, 130), .03) + clack(N(.3), 420, r, 0, .03, 10) * .4, r.integers(n), r.uniform(.2, .55)) for _ in range(17)]; return norm(sat(y / np.abs(y).max(), 1.4), .85)
def boots10():
    """10.24 s: a great many boots going up a hill in the same snow, and none of them in step"""
    n = 16 * N(.64); r = rng('boots10'); o = np.zeros((n, 2))
    for k in range(26):
        d = r.choice([12, 13, 14, 15, 16, 17]); p = r.uniform(-1, 1); g = r.uniform(.12, .7) ** 1.3; a = r.integers(n); f = r.uniform(.86, 1.2)
        for q in range(d): m = N(.42); cadd(o, pan(lp(packed(m, r, .0, r.uniform(.14, .24), 1.2, .8 * f) + body(m, r, 58 * f, .03, .01) * .5, 1200 + 5200 * g, 1), p), a + q * n / d + r.normal(0, 500), g * r.uniform(.6, 1))
    for k in range(20): cadd(o, pan(lp(cloth(N(.7), r, 0, .5, 1.), 3600, 1), r.uniform(-1, 1)), r.integers(n), r.uniform(.03, .08))
    return norm(o, .8)
def hum10():
    """8 s: old lamps in a stairwell and along a ward, on an old engine: they lean with it"""
    n = N(8); r = rng('hum10'); t = T(n); y = sum(a * np.sin(2 * np.pi * loop_(n, f) * t + r.uniform(0, 6)) for f, a in ((100, .30), (200, .46), (300, .14), (400, .20), (600, .10), (800, .05))) * (.82 + .18 * np.sin(2 * np.pi * 6.25 * t)) + cfilt(noise(n, r), cbp(900, 5200, 1)) * .03; return norm(y, .8)
# ---------------------------------------------------------------- song: written for this, sung by nobody. voices/c10/_la*.flac are single syllables
SONG = ((60, 1), (65, 1), (65, .5), (67, .5), (69, 1), (67, 1), (65, .5), (62, .5), (65, 2), (60, 1), (65, 1), (69, .5), (70, .5), (72, 1), (70, 1), (69, .5), (65, .5), (67, 2), (72, 1), (70, .5), (69, .5), (70, 1), (67, 1), (69, 1), (67, .5), (65, .5), (67, 1), (62, 1), (60, 1), (65, .5), (67, .5), (69, 1), (67, 1), (65, 3), (0, 1))
def syll(k):
    import pyworld as W; y = raw10('_la%d' % k); x = y[::2].astype(np.float64).copy(order='C'); f, t = W.harvest(x, 24000, f0_floor=120, f0_ceil=700); s = W.cheaptrick(x, f, t, 24000, fft_size=1024); a = W.d4c(x, f, t, 24000, fft_size=1024); v = np.flatnonzero(f > 0); return s[v[0]:v[-1] + 1], a[v[0]:v[-1] + 1]
def raw10(k):
    keep = MT.C3DIR; MT.C3DIR = C10DIR
    try: return raw(k)
    finally: MT.C3DIR = keep
def sung(k, m, sec, r, form=1., scoop=.6):
    """one child, one note"""
    import pyworld as W; s, a = SY.setdefault(k, None) or SY.__setitem__(k, syll(k)) or SY[k]; n = int(sec / .005); e = min(len(s) // 3, 14); mid = len(s) // 2; i = np.concatenate([np.arange(e), np.interp(np.arange(max(1, n - e)), [0, max(1, n - e)], [e, len(s) - 8])]); i = np.clip(i, 0, len(s) - 1); lo = i.astype(int); S2, A2_ = s[lo].copy(order='C'), a[lo].copy(order='C')
    if form != 1.: g = np.arange(S2.shape[1]) / form; S2 = np.stack([np.interp(g, np.arange(S2.shape[1]), q) for q in S2]).copy(order='C')
    t = np.arange(len(lo)) * .005; w = np.cumsum(r.normal(0, 1, len(t))); w = (w - w.mean()) * .004; f = 440 * 2 ** ((m + r.normal(0, .14) + w - scoop * np.exp(-t / .045) + .10 * np.sin(2 * np.pi * r.uniform(4.6, 6.) * t + r.uniform(0, 6)) * np.clip((t - .3) / .3, 0, 1) - 69) / 12); y = W.synthesize(f.astype(np.float64), S2, A2_, 24000, 5.); y = np.interp(np.arange(len(y) * 2) / 2, np.arange(len(y)), y); m_ = len(y); y *= np.clip(np.arange(m_) / N(.018), 0, 1) * np.clip((m_ - np.arange(m_)) / N(.09), 0, 1); return y / (np.abs(y).max() + 1e-9)
SY = {}
def song10():
    """24.96 s: fourteen of them who know it, some who nearly do, going uphill"""
    B = .78; n = N(32 * B); r = rng('song10'); o = np.zeros((n, 2)); w = np.zeros((n, 2))
    for c in range(14):
        q = rng('singer', c); k = c % 5 + 1; form = q.uniform(.98, 1.2); p = q.uniform(-1, 1); far_ = q.uniform(0, 1); g = 1 - .72 * far_; late_ = q.normal(0, .035); at = 0.; rest = q.integers(0, 7)
        for j, (m, b) in enumerate(SONG):
            if m and (j // 4 + c) % 7 != rest: y = sung(k, m if c != 11 else m - 12 if m > 66 else m, b * B * q.uniform(.86, .98), q, form, q.uniform(.2, .9)); cadd(o, pan(lp(y, 5200 - 3600 * far_, 1), p), N((at * B + late_ + q.normal(0, .02)) % (32 * B)), g * q.uniform(.7, 1.))
            at += b
    return norm(o + cconv(o, room10('snow')) * .10, .8)
# ---------------------------------------------------------------- doors, stairs, hands
def door10(i):
    """a pair of hotel doors, frozen into their frame. 0 open 1 shut"""
    r = rng('door10', i); n = N(3. if i == 0 else 2.2); t = T(n)
    if i == 0: y = snap(n, r, .02, 900) + frost(n, r, .02, .5, 70, .5) + body(n, r, 82, .05, .03) * 1.5 + clack(n, 620, r, .22, .03, 10) * .8 + pad(late(creak(0, 90, 260, 1.7), .3), n) * .45 + packed(n, r, .35, .6, .7) * .5 + bp(noise(n, r), 140, 900, 1) * np.clip((t - .3) / .5, 0, 1) * np.exp(-np.maximum(0, t - .8) / .6) * .7
    else: y = bp(noise(n, r), 140, 900, 1) * np.clip(t / .3, 0, 1) * np.clip((.45 - t) / .08, 0, 1) * .8 + body(n, r, 62, .10, .45) * 3. + clack(n, 280, r, .45, .06, 12) * 1.1 + clack(n, 700, r, .58, .03, 10) * .7 + frost(n, r, .46, .4, 24, .3)
    return fin10(y, .14, 'hotel', fade=.4)
def slam10(i=0): r = rng('slam10'); n = N(3.); t = T(n); return fin10(body(n, r, 58, .10) * 2.8 + clack(n, 240, r, .0, .08, 13) * 1.2 + pad(late(body(N(1), r, 70, .06) * 1.6 + clack(N(1), 330, r, .0, .05, 11), .34), n) * .7 + bp(noise(n, r), 180, 1600, 1) * np.clip(t / .12, 0, 1) * np.exp(-t / 1.) * 1.1 + bp(noise(n, r), 3000, 9000, 1) * np.clip(t / .3, 0, 1) * np.exp(-t / .8) * .22, .2, 'hotel', fade=.8)
def chute10(i=0): r = rng('chute10'); n = N(2.6); return fin10(clack(n, 760, r, .0, .025, 10) + scrape(n, 180, 1900, r, .12, .8, 26) * 1.1 + pad(late(creak(1, 130, 380, 1.4), .15), n) * .5 + body(n, r, 74, .08, .98) * 1.8 + clack(n, 290, r, .98, .05, 12) * .8, .2, 'hotel', fade=.6)
def leaf10(i): r = rng('leaf10', i); n = N(2.1); return fin10((clack(n, 980, r, .0, .016, 9) * .8 + body(n, r, 130, .02) * .6 + pad(late(creak(i % 3, 150, 460, 1.4), .12), n) * .5 + frost(n, r, .02, .3, 14, .25) + bp(noise(n, r), 160, 900, 1) * env(n, .12, .25, .15) * .4) if i < 2 else body(n, r, 76, .07) * 2.2 + clack(n, 360, r, .0, .05, 12) + clack(n, 1000, r, .06, .015, 8) * .6, .24, 'wing', fade=.4)
def stair10(i=0):
    """three flights, somebody who does not take them two at a time any more"""
    r = rng('stair10'); n = N(2.6); y = body(n, r, 76, .07) * 1.6 + clack(n, 360, r, .0, .05, 12) * .8
    for k, a in enumerate(np.arange(.24, 2.1, .235)): y = y + pad(late(step('stone', 50 + k), a + r.uniform(0, .02)), n) * (.9 - .05 * k)
    return fin10(y, .5, 'wing', fade=.5)
def knock10(i=0): r = rng('knock10'); n = N(1.8); return fin10(sum((body(n, r, 118, .04, a) * 1.5 + clack(n, 380, r, a, .04, 11) * .8 + frost(n, r, a, .1, 8, .3)) * g for a, g in ((.02, .8), (.34, .9), (.64, 1.))), .16, 'hotel', fade=.5)
def grab10(k, i=0):
    """what it weighs, as you pick it up"""
    r = rng('grab10', k); n = N(1.5)
    if k == 'battery': y = cloth(n, r, .0, .3, .8) + scrape(n, 400, 2600, r, .05, .28, 40) * .9 + clack(n, 520, r, .34, .03, 10) * .8 + body(n, r, 120, .04, .34) * .9 + bubbles(n, 14, r, .4, .8, (300, 900), .5, (.005, .014)) + cloth(n, r, .4, .4, .7)
    if k == 'can': y = clack(n, 340, r, .0, .10, 12) * .9 + modal(n, [172, 318, 540, 811], [.22, .16, .10, .06], [.9, .6, .4, .2], r, .01, .001) + lp(bubbles(n, 90, r, .12, 1.2, (160, 620), .8, (.008, .024)), 1400) * 1.4 + cloth(n, r, .1, .4, .7)
    if k == 'wood': y = cloth(n, r, .0, .4, .7) + sum(clack(n, r.uniform(520, 980), r, a, .018, 9) * g for a, g in ((.06, .7), (.15, .8), (.21, .5), (.36, .6))) + body(n, r, 170, .02, .15) * .8
    if k == 'sheet': t = T(n); y = clack(n, 260, r, .0, .06, 12) * .5 + modal(n, [71, 113, 168, 244], [.35, .28, .2, .12], [1, .7, .5, .3], r, .03, .004) * (1 + .6 * np.sin(2 * np.pi * 6.5 * t)) + scrape(n, 300, 2400, r, .02, .3, 40) * .6 + cloth(n, r, .2, .4, .6)
    if k == 'person': y = cloth(n, r, .0, .6, 1.4) + packed(n, r, .1, .5, .8) * .6 + body(n, r, 92, .06, .52) * 1.2 + cloth(n, r, .55, .6, 1.2) + bp(noise(n, r), 500, 2200, 1) * env(n, .05, .16, .6) * .5
    return fin10(y, .08, 'hotel', fade=.25)
def drop10(k, i=0):
    r = rng('drop10', k); n = N(1.4)
    if k == 'battery': y = body(n, r, 82, .06) * 2.2 + clack(n, 380, r, .0, .05, 12) + clack(n, 900, r, .09, .02, 9) * .4
    if k == 'can': y = body(n, r, 96, .05) * 1.4 + clack(n, 300, r, .0, .10, 12) + modal(n, [172, 318, 540], [.26, .18, .10], [1, .6, .3], r, .0, .001) + lp(bubbles(n, 60, r, .05, .8, (160, 620), .8, (.008, .024)), 1400) * 1.2
    if k == 'wood': y = sum((clack(n, r.uniform(480, 940), r, a, .02, 9) + body(n, r, 180, .018, a) * .7) * g for a, g in ((.0, 1.), (.05, .8), (.13, .7), (.24, .4), (.31, .3)))
    if k == 'sheet': y = body(n, r, 70, .07) * 1.2 + bp(noise(n, r), 140, 1400, 1) * env(n, .001, .05) * 1.6 + modal(n, [71, 113, 168, 244], [.3, .22, .16, .1], [1, .7, .5, .3], r, .0, .002)
    return fin10(y, .10, 'hotel', fade=.25)
def break10(i): r = rng('break10', i); n = N(1.7); return fin10(body(n, r, 108, .04) * 1.4 + snap(n, r, .02, r.uniform(620, 860), 1.2) + pad(late(creak(i % 3, 240, 700, .5), .1), n) * .6 + snap(n, r, .38 + .05 * i, r.uniform(760, 1100), .9) + sum(clack(n, r.uniform(500, 1200), r, a, .016, 9) * .5 for a in (.47, .56, .71)), .22, 'hotel', fade=.4)
def piano10(i=0):
    """eighty-eight notes, most of them at once, and then firewood. The strings go on for longer than you would like"""
    r = rng('piano10'); n = N(7.); y = body(n, r, 62, .10) * 2.6 + snap(n, r, .0, 520, 1.4) + snap(n, r, .62, 640, 1.1) + body(n, r, 70, .09, .62) * 2. + snap(n, r, 1.3, 760, .9) + sum(clack(n, r.uniform(400, 1300), r, a, .02, 9) * r.uniform(.3, .8) for a in r.uniform(1.3, 2.5, 12))
    for at, ms, g in ((.0, (24, 25, 31, 36, 37, 43, 48, 54, 55, 60, 61, 67), .5), (.62, (26, 33, 38, 45, 50, 57, 62, 69, 74), .4), (1.3, (29, 41, 65, 77, 84), .3)):
        for m in ms: f = 440 * 2 ** ((m - 69 + r.normal(0, .12)) / 12); y = y + modal(n, f * np.array([1, 2.002, 3.01, 4.03]), np.array([2.6, 1.7, 1.1, .6]) * (110 / f) ** .3, [1, .55, .3, .15], r, at + r.uniform(0, .03), .003) * g * r.uniform(.4, 1)
    return fin10(comp(norm(y), -26, 4, .003, .25), .3, 'hotel', fade=2.2, drive=1.6)
def feed10(i):
    """an iron door, wood on a fire, and the fire's opinion of it"""
    r = rng('feed10', i); n = N(2.8); t = T(n); y = clack(n, 640, r, .0, .03, 11) * .8 + rust(n, r, .02, .3, (260, 1200), g=.5) + sum(clack(n, r.uniform(460, 900), r, a, .018, 9) * .7 + body(n, r, 170, .02, a) * .6 for a in (.42, .55, .68)) + bp(noise(n, r), 120, 1400, 1) * np.clip((t - .6) / .3, 0, 1) * np.exp(-np.maximum(0, t - .9) / .8) * .9 + clack(n, 480, r, 1.5, .05, 12) * 1. + body(n, r, 130, .03, 1.5) * 1.; c = np.zeros(n); crackle(c, r, 46, g=1.); return fin10(y + c * np.clip((t - .5) / .2, 0, 1) * .7, .14, 'hotel', fade=.6)
def oil10(i=0): r = rng('oil10'); n = N(3.2); t = T(n); return fin10(lp(bubbles(n, 80, r, .0, .5, (200, 800), 1., (.006, .02)), 1700) * 1.2 + bp(noise(n, r), 70, 900, 1) * np.clip((t - .55) / .05, 0, 1) * np.exp(-np.maximum(0, t - .6) / .5) * 2.6 + body(n, r, 56, .14, .56) * 2.2 + bp(noise(n, r), 900, 5000, 1) * np.clip((t - .55) / .1, 0, 1) * np.exp(-np.maximum(0, t - .7) / .7) * .5, .2, 'hotel', fade=.9)
def clamp10(i=0): r = rng('clamp10'); n = N(3.); t = T(n); return fin10(body(n, r, 88, .05) * 1.4 + clack(n, 420, r, .0, .04, 11) * .8 + clack(n, 1300, r, .34, .014, 9) * .7 + zap(n, r, .35, .06, 1400) * .8 + clack(n, 1250, r, .66, .014, 9) * .8 + zap(n, r, .67, .10, 1600) * 1. + run(n, r, 16, 98, .5, .75) * np.clip((t - .75) / .5, 0, 1) * np.clip((3. - t) / 1., 0, 1) * .4 + F2.push(n, r, 1.5, .9, 120, 700, .3) * .9, .3, 'vault', fade=.8)
def cover10(i):
    """something flat goes over a hole in the wall. Four nails, and it is a different room"""
    r = rng('cover10', i); n = N(3.1); t = T(n); y = bp(noise(n, r), 220, 1800, 1) * np.clip((.34 - t) / .3, 0, 1) * .8 + body(n, r, 66, .09, .34) * 2.2 + bp(noise(n, r), 140, 1200, 1) * env(n, .001, .05, .34) * 1.4 + modal(n, [71, 113, 168], [.3, .22, .16], [1, .7, .5], r, .34, .002)
    for a in (.80, 1.06, 1.30, 1.95, 2.18): y = y + clack(n, r.uniform(1100, 1500), r, a, .03, 11) * .8 + body(n, r, 128, .03, a) * 1.
    return fin10(y, .2, 'ward', fade=.5)
def mend10(k, i=0):
    r = rng('mend10', k); n = N(2.4)
    if k == 'ice': y = sum(snap(n, r, a, r.uniform(700, 1500), g) + frost(n, r, a, .3, 26, .6) for a, g in ((.0, 1.), (.34, .9), (.62, 1.1))) + F2.push(n, r, .9, .9, 140, 800, .3) * 1.3 + bubbles(n, 60, r, .8, 1.9, (220, 1300), .7, (.005, .02))
    if k == 'flue': t = T(n); y = scrape(n, 260, 2200, r, .0, .4, 26) * 1. + shed_(n, r, .4) * 1.3 + bp(noise(n, r), 80, 620, 1) * np.clip((t - 1.1) / .3, 0, 1) * np.exp(-np.maximum(0, t - 1.4) / .6) * 1.4
    if k == 'door': y = bp(noise(n, r), 140, 900, 1) * np.clip((.4 - T(n)) / .4, 0, 1) * .8 + body(n, r, 62, .10, .4) * 2.8 + clack(n, 280, r, .4, .06, 12) + clack(n, 760, r, .62, .03, 10) * .8
    if k == 'sheet': y = cover10(3)[:n] * 1.
    return fin10(y, .2, 'hotel', fade=.5)
def shed_(n, r, at): return bp(noise(n, r), 240, 2400, 1) * env(n, .12, .16, at) * 1.4 + packed(n, r, at + .25, .35, 1.1, .8) + body(n, r, 60, .08, at + .3) * 1.4
def fault10(k, i=0):
    """something has gone wrong, and it is telling you what"""
    r = rng('fault10', k); n = N(3.4); t = T(n)
    if k == 'ice': y = run(n, r, 98, 34, .7, .1) * np.clip((2.4 - t) / 1.2, 0, 1) * .6 + sum(clack(n, 300, r, a, .05, 11) * .9 + body(n, r, 70, .05, a) for a in (.2, .62, 1.16, 1.84)) + frost(n, r, .1, 1.6, 50, .5) + lp(bubbles(n, 80, r, .2, 2.6, (150, 700), 1., (.008, .024)), 1300)
    if k == 'flue': y = shed_(n, r, .1) * 1.6 + bp(noise(n, r), 60, 460, 1) * env(n, .08, .4, .75) * 2.4
    if k == 'door': y = pad(slam10(), n)
    if k == 'sheet': y = snap(n, r, .0, 900) + body(n, r, 74, .07, .02) * 1.6 + bp(noise(n, r), 160, 1800, 1) * np.abs(np.sin(2 * np.pi * 5.6 * t)) ** 2 * np.exp(-t / 1.) * 1.5 + clack(n, 700, r, .5, .04, 11) * .6 + modal(n, [71, 113, 168], [.3, .22, .16], [1, .7, .5], r, .5, .002)
    return fin10(y, .3, 'vault' if k == 'ice' else 'hotel', fade=.7)
def out10(i=0):
    """a place goes out. The lamps go first, because they have further to go"""
    r = rng('out10'); n = N(5.); t = T(n); f = 120 * (1 - .5 * np.clip((t - .3) / 2.4, 0, 1) ** 1.4); return fin10(sum(a * np.sin(2 * np.pi * np.cumsum(f * k) / SR) for k, a in ((1, .5), (2, .4), (3, .16))) * np.clip(t / .1, 0, 1) * np.exp(-np.maximum(0, t - .5) / .9) * .5 + sum(clack(n, r.uniform(1800, 3400), r, a, .008, 7) * .4 for a in (.3, .55, .72, 1.1, 1.6)) + bp(noise(n, r), 80, 600, 1) * np.exp(-t / .9) * .6 + body(n, r, 54, .16, 2.2) * 1.2, .3, 'hotel', fade=1.6)
def back10(i=0): r = rng('back10'); n = N(2.8); t = T(n); return fin10(sum(clack(n, r.uniform(1900, 3600), r, a, .008, 7) * .5 for a in (.0, .12, .3, .62)) + sum(a * np.sin(2 * np.pi * f * t) for f, a in ((120, .4), (240, .4), (360, .14))) * np.clip(t / .8, 0, 1) * np.clip((2.8 - t) / 1.6, 0, 1) * .4 + bp(noise(n, r), 80, 700, 1) * env(n, .3, .6, .1) * .9, .2, 'hotel', fade=1.)
# ---------------------------------------------------------------- the machines out there
def crack10(i): r = rng('crack10', i); n = N(1.5); return fin10(snap(n, r, .0, r.uniform(900, 1500), 1.2) + frost(n, r, .0, .5, 60, .8) + sum(glass(n, [r.uniform(1700, 5200) for _ in range(3)], r, a, .03) * .3 for a in (.12, .22, .31, .5)) + packed(n, r, .45, .2, .6) * .5, .05, 'street', fade=.3)
def lamp10(i):
    """what you get instead: the ice on its hand cracks, and a lamp winds up. Seven tenths of a second"""
    r = rng('lamp10', i); n = N(1.1); t = T(n); u = np.clip(t / .66, 0, 1); f = 620 * 2 ** (u ** 1.3 * 17 / 12); return fin10(snap(n, r, .0, 1250 + 160 * i, 1.4) + frost(n, r, .0, .3, 34, .8) + (np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(2 * np.pi * np.cumsum(f * 2.004) / SR)) * u ** 1.6 * np.clip((.74 - t) / .05, 0, 1) * .55, .06, 'street', fade=.2)
def wake10(i): r = rng('wake10', i); n = N(3.6); return fin10(frost(n, r, .0, 2.2, 150, .8) + sum(snap(n, r, a, r.uniform(500, 1100), g) for a, g in ((.0, .9), (.5, .6), (1.1, 1.), (1.9, .6))) + sum(rust(n, r, .2 + .7 * k, .6, (150, 700), (10, 26), .8) + servo(n, r, 150 + 30 * k, .3 + .7 * k, .6, .8, .4) * .5 for k in range(4)) + packed(n, r, 1.2, .6, .9), .08, 'street', fade=.7)
def warm10(i): r = rng('warm10', i); n = N(3.6); t = T(n); y = servo(n, r, 210, .0, .9, .5, .5) * .5 + run(n, r, 140, 38, .9, .7) * np.exp(-np.maximum(0, t - .7) / .9) * .3 + body(n, r, 72, .06, 1.1) * 1.2 + clack(n, 420, r, 1.1, .04, 11) * .5; [y.__iadd__(pad(late(drip(k), a), n) * g) for k, a, g in ((0, 1.5, .5), (2, 1.9, .4), (4, 2.5, .5), (1, 2.9, .3))]; return fin10(y + bp(noise(n, r), 3000, 9000, 1) * (env(n, .01, .12, 1.52) + env(n, .01, .16, 2.52)) * .5, .10, 'hotel', fade=.8)      # what falls off it lands on the iron
def half10(i=0):
    """a breath in. That is all there is, now"""
    r = rng('half10'); n = N(.9); t = T(n); e = np.clip(t / .03, 0, 1) * np.exp(-np.maximum(0, t - .11) / .028) * (.4 + .6 * np.clip(t / .11, 0, 1)); return finish(norm((bp(noise(n, r), 900, 2300, 1) + bp(noise(n, r), 2600, 5200, 1) * .5) * e * 1.4 + body(n, r, 48, .07, .15) * .5), .1)
def post10(i=0): r = rng('post10'); n = N(2.6); t = T(n); return fin10(friedlander(n, .0009, 1.1, .0) * 1.2 + clack(n, 520, r, .001, .16, 15) * 1.8 + modal(n, [187, 412, 733, 1180, 1790, 2610], [.9, .7, .5, .34, .22, .14], [1, .9, .7, .6, .4, .3], r, .001, .0005) * 1.1 + bp(noise(n, r), 2500, 12000, 1) * env(n, .0003, .012) * 2 + np.sin(2 * np.pi * np.cumsum(3900 * np.exp(-t / .5)) / SR) * env(n, .001, .12, .004) * .3 + shed_(n, r, .9) * .5, .05, 'snow', fade=.8)      # a post, a hand's width from your ear, and then its hat
def guest10(k, i=0):
    r = rng('guest10', k); n = N(dict(in_=4.2, dive=4., up=3.8, out=2.6)[k]); t = T(n)
    if k == 'in_': y = sum(clack(n, r.uniform(1700, 2600), r, a, .012, 8) * .5 + body(n, r, 96, .04, a) * .9 for a in (.3, .95, 1.5, 2.15)) + servo(n, r, 118, .2, 2.4, .5, .4) * .4 + bp(noise(n, r), 300, 1500, 1) * np.sin(np.pi * np.clip(t / 2.6, 0, 1)) ** 2 * .3 + scrape(n, 900, 3600, r, 2.5, .5, 34) * .3 + chime(n, 67, 3., .3, a=.03) * .10
    if k == 'dive': y = F2.push(n, r, .3, 1.6, 90, 700, .3) * 2.4 + F2.plash(n, r, .5, .8, .06, 500, 4000) + bubbles(n, 260, r, .8, 3.6, (140, 900), .9, (.008, .028)) + clack(n, 300, r, .2, .05, 11) * .5
    if k == 'up': y = F2.push(n, r, .0, 1.1, 110, 900, .2) * 2. + F2.plash(n, r, .15, 1., .08, 600, 5200) + F2.drops(n, 90, r, .4, 1.4, .9) + bp(noise(n, r), 900, 5200, 1) * np.exp(-np.maximum(0, t - .3) / .9) * np.clip(t / .3, 0, 1) * .4 + clack(n, 420, r, 1.6, .04, 11) * .5
    if k == 'out': y = sum(clack(n, r.uniform(1500, 2300), r, a, .012, 8) * g + body(n, r, 92, .04, a) * g for a, g in ((.0, .8), (.5, .6), (1., .4), (1.5, .25)))
    return fin10(y, .5, 'vault', fade=.9)
def pump3(i=0): r = rng('pump3'); n = N(5.); t = T(n); return fin10(clack(n, 260, r, .1, .08, 13) * .9 + body(n, r, 60, .10, .1) * 2. + rust(n, r, .2, .9, (110, 520), (8, 20), .8) + run(n, r, 8, 98, 1., .5) * np.clip((t - .5) / 1., 0, 1) * np.clip((5. - t) / 1.6, 0, 1) * .5 + sum(F2.push(n, r, a, .7, 110, 700, .3) * 1.3 for a in (1.5, 2.4, 3.2, 3.9)) + lp(bubbles(n, 260, r, .8, 4.2, (150, 800), .9, (.008, .026)), 1600), .5, 'vault', fade=1.4)
def rifles10(i=0): r = rng('rifles10'); n = N(2.); return fin10(sum(cloth(n, r, a, .3, .7) + clack(n, r.uniform(1100, 1700), r, a + .14, .016, 9) * .5 + clack(n, 700, r, a + .22, .02, 9) * .3 for a in (.0, .24, .41, .8)), .4, 'vault', fade=.6)
def dust10(i=0): return dust(i)
def eyes10(i=0):
    """a row of red lamps up a hill, one after the other"""
    r = rng('eyes10'); n = N(4.4); t = T(n); y = np.zeros(n)
    for k, a in enumerate(np.cumsum([.1, .34, .3, .27, .25, .22, .2, .2, .19, .18])): y = y + (clack(n, 900, r, a, .010, 8) * .5 + np.sin(2 * np.pi * (440 - 6 * k) * t) * env(n, .02, .35, a) * .22) * (1 - .075 * k)
    return fin10(y, .3, 'street', fade=1.)
# ---------------------------------------------------------------- the cold, and what you do about it
def teeth10(i): r = rng('teeth10', i); n = N(1.6); t = T(n); y = sum(clack(n, r.uniform(2300, 2900), r, a, .003, 5) * r.uniform(.2, .6) for a in np.cumsum(r.uniform(.055, .085, 12)) + .1); return fin10(y * .6 + bp(noise(n, r), 800, 3000, 1) * np.clip(t / .5, 0, 1) * np.clip((1.3 - t) / .4, 0, 1) * (.6 + .4 * np.sin(2 * np.pi * 9.5 * t)) * .5 + cloth(n, r, .1, .9, .3), .03, 'snow', fade=.3)
def puff10(i):
    """your own breath, which you can see"""
    r = rng('puff10', i); n = N(1.5); t = T(n); return fin10(bp(noise(n, r), 1100, 3400, 1) * np.sin(np.pi * np.clip(t / .5, 0, 1)) ** 1.5 * .45 + peak(bp(noise(n, r), 380, 1900, 1), r.uniform(700, 950), 5, 1.6) * np.sin(np.pi * np.clip((t - .6) / .8, 0, 1) ** .7) ** 1.3, .02, 'snow', fade=.2)
def fall10(i=0): r = rng('fall10'); n = N(3.); return fin10(packed(n, r, .0, .4, 1.4, .8) + body(n, r, 58, .08, .05) * 2. + cloth(n, r, .0, .5, 1.) + packed(n, r, .75, .6, 1.2, .7) + body(n, r, 50, .10, .8) * 1.6 + puff_(n, r, 1.4) * .8, .02, 'snow', fade=1.)
def puff_(n, r, at): t = T(n) - at; return bp(noise(n, r), 420, 2000, 1) * np.sin(np.pi * np.clip(t / 1.1, 0, 1) ** .6) ** 1.4
def cough10(i): return K0.cough(i)
def sled10(k, i=0):
    r = rng('sled10', k); n = N(1.6)
    if k == 'on': y = cloth(n, r, .0, .3, .7) + scrape(n, 300, 1800, r, .1, .2, 30) * .6 + pad(late(creak(1, 160, 420, .8), .25), n) * .6 + packed(n, r, .3, .5, 1.1, .9) + clack(n, 700, r, .28, .02, 9) * .4
    if k == 'off': y = clack(n, 640, r, .0, .02, 9) * .7 + body(n, r, 88, .05, .02) * 1.1 + packed(n, r, .02, .3, .9, .8) + cloth(n, r, .1, .4, .6)
    if k == 'go': y = body(n, r, 92, .05) * 1.2 + pad(late(creak(2, 140, 380, .9), .05), n) * .6 + cloth(n, r, .0, .5, 1.) + bp(noise(n, r), 400, 3000, 1) * np.clip((T(n) - .4) / 1., 0, 1) * np.clip((1.6 - T(n)) / .1, 0, 1) * .8
    if k == 'stop': n = N(2.4); y = scrape(n, 240, 3000, r, .0, 1.1, 40) * 1.4 + packed(n, r, .3, 1.1, 1.8, .8) * 1.3 + body(n, r, 64, .09, 1.2) * 1.8 + clack(n, 420, r, 1.2, .04, 11) * .7 + cloth(n, r, 1.2, .6, 1.)
    return fin10(y, .03, 'snow', fade=.3)
def car10(i=0):
    """a key, a relay as big as a loaf, forty years of varnish, and a motor that remembers"""
    r = rng('car10'); n = N(7.); t = T(n); return fin10(pad(key8(), n) * .5 + clack(n, 300, r, 1.5, .08, 13) * 1.2 + zap(n, r, 1.51, .1, 1400) * .8 + sum(clack(n, r.uniform(2100, 3600), r, a, .008, 7) * .3 for a in (1.7, 1.82, 2.1)) + run(n, r, 20, 122, .8, 1.7) * np.clip((t - 1.7) / 1., 0, 1) * np.clip((7. - t) / 2.6, 0, 1) * .45 + sum(clack(n, 420, r, 2.6 + .11 * k, .012, 8) * .3 * (1 - k / 22) for k in range(20)) + sum(modal(n, [1568, 3140, 4290], [.7, .4, .2], [.6, .3, .2], r, a, .0008) for a in (4.2, 4.62)) * .8 + shed_(n, r, 2.9) * .4, .16, 'street', fade=1.8)
# ---------------------------------------------------------------- the engine
def pour10(i=0): r = rng('pour10'); n = N(4.6); t = T(n); e = np.clip((t - .3) / .2, 0, 1) * np.clip((3.9 - t) / .5, 0, 1); return fin10(clack(n, 340, r, .0, .10, 12) * .7 + (lp(bubbles(n, 420, r, .3, 3.9, (150, 760), 1., (.008, .026)), 1500) * 1.3 + bp(noise(n, r), 160, 900, 1) * .5 + np.sin(2 * np.pi * np.cumsum(190 + 130 * np.clip((t - .3) / 3.6, 0, 1) + 14 * np.sin(2 * np.pi * 3.1 * t)) / SR) * .10) * e + clack(n, 320, r, 4.1, .10, 12) * .5, .3, 'plant', fade=.4)
def grip10(i=0): r = rng('grip10'); n = N(2.); t = T(n); return fin10(body(n, r, 160, .025) * .8 + modal(n, [196, 367, 612], [.30, .2, .12], [.5, .35, .2], r, .0, .002) + cloth(n, r, .0, .3, .6) + frost(n, r, .1, .7, 26, .4) + bp(noise(n, r), 1600, 6000, 1) * np.clip((.8 - t) / .7, 0, 1) * np.clip(t / .05, 0, 1) * .5 + bp(noise(n, r), 700, 3000, 1) * env(n, .02, .14, .25) * .5, .04, 'snow', fade=.4)      # skin, on that
def draw10(i): r = rng('draw10', i); n = N(2.2); t = T(n); e = np.sin(np.pi * np.clip(t / 2.1, 0, 1)) ** 1.4; return fin10(bp(noise(n, r), 180, 900, 1) * e * 1.1 + bp(noise(n, r), 2400, 7000, 1) * e ** 2 * .28 * (.7 + .3 * np.sin(2 * np.pi * 21 * t)) + lp(bubbles(n, 90, r, .2, 1.9, (170, 700), .8, (.007, .02)), 1500) + modal(n, [98, 196, 367], [.4, .3, .2], [.4, .3, .2], r, .15, .004), .05, 'snow', fade=.5)
def choke10(i): r = rng('choke10', i); n = N(2.4); y = np.zeros(n); [y.__iadd__(K0.fire_(n, r, a, g, 50) if a else K0.fire_(n, r, 0, g, 50)) for a, g in ((.0, .9), (.22, .4), (.36, .8), (.70, .35))]; return fin10(y + bp(noise(n, r), 300, 2400, 1) * env(n, .02, .2, .8) * .9 + clack(n, 260, r, .02, .08, 13) * .6, .3, 'plant', fade=.7, drive=1.2)
def lift2_10(i=0): r = rng('handles10'); n = N(2.2); return fin10(sum(rust(n, r, a, .3, (220, 1100), g=.7) + clack(n, 560, r, a + .34, .05, 12) * 1.1 + body(n, r, 128, .04, a + .34) * 1. + steam8(n, r, a + .35, .25, .5) for a in (.0, .85)), .3, 'plant', fade=.6)
def swing10(i=0): return pad(K0.crank(0), N(5.4)) * .9 + pad(late(K0.crank(1), 2.4), N(5.4)) * .95
def start10(i=0): x = K0.crank(2); y = K0.gen_start(); n = len(x) + len(y) - N(.6); o = pad(x, n); o[len(x) - N(.6):] += y; return o
def flap10(i=0): r = rng('flap10'); n = N(3.6); t = T(n); return fin10(rust(n, r, .0, .5, (240, 1300), g=1.1) + clack(n, 380, r, .55, .08, 13) * 1.2 + body(n, r, 92, .06, .55) * 1.5 + bp(noise(n, r), 80, 700, 1) * np.clip((t - .5) / .4, 0, 1) * np.exp(-np.maximum(0, t - .9) / 1.1) * 1.8 + frost(n, r, .8, 1.6, 40, .3), .06, 'snow', fade=1.)
def lit10(i):
    """one more window. A relay, a filament, and a note that they were tuned to by accident"""
    r = rng('lit10', i); n = N(2.6); m = (65, 69, 72, 77)[i]; return fin10(clack(n, 720, r, .0, .016, 9) * .5 + body(n, r, 150, .02) * .4 + modal(n, np.array([1, 2.0, 3.01]) * 440 * 2 ** ((m - 69) / 12), [.8, .4, .2], [.4, .14, .06], r, .02, .004), .2, 'street', fade=1.2)
def cup10(i=0): r = rng('cup10'); n = N(1.4); f = 1320; return fin10(modal(n, np.array([1, 2.31, 3.9]) * f, [.08, .05, .03], [.6, .3, .2], r, .0, .001) + packed(n, r, .02, .14, .5) * .5 + cloth(n, r, .1, .5, .6) + bubbles(n, 12, r, .1, .5, (500, 1500), .3, (.004, .01)), .02, 'snow', fade=.4)
# ---------------------------------------------------------------- the night and the morning
def newborn10(i=0):
    """7 s. No words"""
    r = rng('newborn10'); n = N(7.); t = T(n); y = np.zeros(n)
    for a, d, top, g in ((.30, .34, 395, .45), (.95, .62, 455, .8), (1.95, .95, 500, 1.), (3.25, .88, 482, .95), (4.45, .80, 470, .85), (5.55, .62, 430, .6)):
        m = N(d); u = np.arange(m) / m; q = T(m); f = top * (.80 + .20 * np.sin(np.pi * u ** .55)) * (1 + .012 * np.sin(2 * np.pi * 8.5 * q) + .010 * lp(r.standard_normal(m), 30, 1) * 8); p = 2 * np.pi * np.cumsum(f) / SR; e = np.clip(u / .07, 0, 1) * np.clip((1 - u) / .22, 0, 1) ** .8; ro = 1 + .35 * np.sin(p / 2) * np.clip((u - .35) * 3, 0, 1) * (top > 460)
        x = sum(np.sin(k * p + r.uniform(0, 6)) / k ** .55 for k in range(1, 15)) * ro + noise(m, r) * .7; x = peak(peak(peak(lp(x, 6200, 1), 1150, 11, 2.4), 3100, 9, 2.6), 520, 3, 1.5); i0 = N(a); y[i0:i0 + m] += x / np.abs(x).max() * e * g
        b = N(.24); z = bp(noise(b, r), 1500, 5200, 1) * np.sin(np.pi * np.arange(b) / b) ** 2 * .5; j = max(0, i0 - b - N(.02)); y[j:j + b] += z * g * .7
    return fin10(comp(y, -18, 2, .004, .1), .16, 'ward', fade=.6)
def paint10(i): r = rng('paint10', i); n = N(1.2); return fin10(pad(late(drip(i), .05), n) * .9 + body(n, r, 260, .008, .06) * .25, .3, 'ward', fade=.4)
def pocket10(i=0): r = rng('pocket10'); n = N(2.); return fin10(modal(n, [1180, 1910, 2870], [.10, .06, .04], [.5, .3, .2], r, .0, .0006) + scrape(n, 900, 4200, r, .02, .2, 80) * .3 + cloth(n, r, .2, .5, 1.) + body(n, r, 140, .03, .55) * .6 + modal(n, [1180, 1910], [.03, .02], [.3, .2], r, .55, .001), .10, 'ward', fade=.5)
def rdoor10(i=0): r = rng('rdoor10'); n = N(2.4); return fin10(rust(n, r, .0, .3, (300, 1300), g=.7) + clack(n, 430, r, .32, .07, 13) + body(n, r, 86, .06, .32) * 1.4 + pad(late(creak(2, 120, 360, 1.3), .4), n) * .5 + bp(noise(n, r), 140, 900, 1) * env(n, .4, .7, .4) * .6, .05, 'snow', fade=.9)
def six10(i=0):
    """every lamp in a city, off and on again, once. You would not think that it had a sound"""
    r = rng('six10'); n = N(4.2); t = T(n); y = np.zeros(n)
    for a in np.concatenate([r.gamma(2., .10, 90), 1.35 + r.gamma(2., .10, 90)]): y = y + pad(late(clack(N(.06), r.uniform(700, 2600), r, 0, .008, 6), min(4., a)), n) * r.uniform(.02, .12)
    h = np.where(t < .5, np.clip((.45 - t) / .3, 0, 1), np.clip((t - 1.5) / .5, 0, 1) * np.clip((4.2 - t) / 1.8, 0, 1)); return fin10(y + sum(a * np.sin(2 * np.pi * f * t) for f, a in ((60, .4), (120, .5), (240, .2))) * h * .35 + body(n, r, 44, .2, .1) * .7 + body(n, r, 46, .2, 1.5) * .9, .5, 'street', fade=1.2)
def chime10(i=0):
    """two notes on every loudspeaker that still has a wire to it, and all of them have been left out in the cold"""
    n = N(4.); r = rng('chime10'); y = chime(n, 72, .1, .5, a=.01) + chime(n, 67, .85, .9, a=.01); d = np.zeros(n)
    for s, g in ((.0, 1.), (.09, .5), (.17, .35), (.31, .2)): m = N(s); d[m:] += y[:n - m] * g
    t = T(n); return fin10(sat(peak(bp(np.interp(t + .0012 * np.sin(2 * np.pi * 1.3 * t), t, d), 300, 3400, 1), 1300, 5, 1.2), 1.7) + bp(noise(n, r), 600, 3200, 1) * .03 * np.clip((3.6 - t) / .4, 0, 1), .5, 'vault', fade=1.4)
def ax10(i=0): n = N(1.); r = rng('ax10'); t = T(n); return fin10(sat(peak(bp(chime(n, 72, .0, .16, a=.008) * .8 + chime(n, 79, .14, .3, a=.008), 330, 3000, 1), 1300, 5, 1.2), 1.5) + bp(noise(n, r), 700, 3000, 1) * .05 * np.clip((1. - t) / .3, 0, 1), .08, 'street', fade=.3)
def button10(i=0): r = rng('button10'); n = N(.6); return fin10(clack(n, 900, r, .0, .014, 9) * .8 + body(n, r, 180, .02) * .5 + clack(n, 760, r, .16, .012, 9) * .4, .3, 'vault', fade=.2)      # it goes in. It comes out
def ice_step10(i): r = rng('istep10', i); n = N(.7); return fin10(packed(n, r, .03, .24, 1.3, .7) + body(n, r, 54, .06, .03) * 1.5 + servo(n, r, 130, .0, .2, .8, .4) * .3 + frost(n, r, .0, .25, 14, .4) + rust(n, r, .0, .2, (180, 800), g=.25), .03, 'snow', fade=.2)
def tail10(gun, kind, i=0): src = (carbine if gun == 'c' else shotgun)(i); L = dict(snow=1.4, street=1.9, vault=3.2, hotel=1.5, ward=1.4)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room10(kind, 7 + i)), n); y = hp(shelf(y, 170, -2, False), 70) * np.minimum(1, T(n) / .010)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), L * .4)
