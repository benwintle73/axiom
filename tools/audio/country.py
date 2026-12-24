"""Chapter 4, outside: the first place in the game that has no walls to answer. Everything here is small, near and dry, or enormous and a long way off, and there is nothing in between.
wind      it is never even: it crosses the grass in gusts, and the grass says so before you feel it
birds     they are the alarm. They sing while nothing is wrong and they are quiet before you know why
mason     the Architect: a tool that hums. Tidy, warm, patient; never a threat
titan     you hear the ground first, then the air it pushes, and the machine last. When it listens there is only one clear note, and then your own breath
convoy    heavy trucks, almost silent: tyres and a held electric fifth"""
import os; from metro import *; import metro as MT
C4DIR = V1.VDIR + '/c4'; R4 = {}
def room4(kind, seed=0):
    """rooms of chapter 4. Three of the four have no walls: a floor, some leaves, and a hill a second away"""
    if (kind, seed) in R4: return R4[kind, seed]
    if kind == 'bore': y = room3('drain', 4) * .7 + room3('brick', 4)[:len(room3('drain', 4))] * .4 if len(room3('brick', 4)) >= len(room3('drain', 4)) else room3('drain', 4); R4[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R4[kind, seed]
    o = []
    for c in range(2):
        r = rng('country-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'open': y = .10 * diffuse(2.2, (1.2, 1.1, .9, .6, .35, .2, .1), r, .25) + taps(2.2, [(j(.0085), .55, 3200), (j(.52), .16, 1500), (j(.78), .12, 1100), (j(1.15), .10, 800), (j(1.6), .06, 600)], r)
        if kind == 'wood': y = .34 * diffuse(1.5, (.5, .6, .9, 1.1, .8, .4, .2), r, .03) + taps(1.5, [(j(.0085), .5, 3000)] + [(r.uniform(.02, .32), r.uniform(.10, .30), r.uniform(1200, 4200)) for _ in range(26)], r)
        if kind == 'plain': y = .07 * diffuse(3., (1.8, 1.5, 1.1, .7, .4, .2, .1), r, .4) + taps(3., [(j(.0085), .55, 3000), (j(.9), .15, 1000), (j(1.35), .12, 800), (j(2.1), .08, 500)], r)
        o.append(finish(hp(y, 45), .3))
    y = np.stack(o, 1); R4[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R4[kind, seed]
def fin4(x, g=.05, kind='open', pk=.92, fade=.05, drive=1.1): w = conv(x, room4(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def whistle(n, at, d, f, a=1., h=(1, .10, .03), shape=.7, r=None):
    """one breath of a bird. f(u) in Hz, u 0..1"""
    t = T(n) - at; u = np.clip(t / d, 0, 1); e = np.sin(np.pi * u) ** shape * ((t > 0) & (t < d)); p = 2 * np.pi * np.cumsum(f(u) * np.ones(n)) / SR; return sum(g * np.sin((k + 1) * p) for k, g in enumerate(h)) * e * a
# ---------------------------------------------------------------- birds
def bird4(kind, i=0):
    r = rng('bird4', kind, i)
    if kind == 'thrush':      # varied thrush: one long note with a bell and a buzz in it, then nothing, then one at another height. The sound of a wet wood in the morning
        n = N(2.6); f = (2950, 3520, 2480, 3950)[i % 4]; t = T(n); y = whistle(n, .05, 1.9, lambda u: f * (1 + .004 * np.sin(u * 7)), 1., (1, .22, .06), .45) * (.55 + .45 * np.sin(2 * np.pi * 92 * t)) + whistle(n, .05, 1.9, lambda u: f * 1.012, .5, shape=.45)
    if kind == 'robin':       # cheer up, cheerily
        n = N(3.2); y = np.zeros(n); at = .04
        for k in range((7, 6, 8)[i % 3]): d = r.uniform(.13, .24); f0 = r.uniform(2100, 3000); f1 = f0 * r.uniform(.78, 1.35); b = r.uniform(-.2, .2); y += whistle(n, at, d, lambda u: f0 + (f1 - f0) * u + f0 * b * np.sin(np.pi * u) + 60 * np.sin(u * d * 2 * np.pi * 22), r.uniform(.6, 1)); at += d + r.uniform(.05, .20)
    if kind == 'swainson':    # a flute going up a stair that goes on after it has stopped
        n = N(2.6); y = np.zeros(n); at = .04; f = r.uniform(1750, 1950)
        for k in range(8): d = .20 - .008 * k; y += whistle(n, at, d, lambda u: f * (1 + .10 * np.sin(np.pi * u * 2) + .10 * u), .5 + .06 * k, (1, .25, .08)); y += whistle(n, at + d * .5, d * .6, lambda u: f * 1.5 * (1 + .06 * u), .25); f *= 1.115; at += d * .92
        y *= np.clip(1.15 - T(n) / 2.2, 0, 1)
    if kind == 'chickadee':
        n = N(1.7); f = r.uniform(3650, 3950); y = whistle(n, .04, .34, lambda u: f * (1 - .015 * u), .8, shape=.4) + whistle(n, .48, .22, lambda u: f * .84, 1., shape=.4) + whistle(n, .76, .32, lambda u: f * .84 * (1 - .01 * u), .9, shape=.4)
    if kind == 'sparrow':     # one note held, then a trill
        n = N(2.2); f = r.uniform(3700, 4400); y = whistle(n, .04, .42, lambda u: f, .8, shape=.4) + whistle(n, .55, .30, lambda u: f * 1.18, .8, shape=.4) + sum(whistle(n, .92 + k * .062, .05, lambda u: f * 1.3 * (1.12 - .26 * u), .9 - .05 * k) for k in range(12))
    if kind == 'raven':
        n = N(1.8); y = np.zeros(n)
        for at in ((.03,), (.03, .48), (.03, .42, .81))[i % 3]: d = .27; t = T(n) - at; u = np.clip(t / d, 0, 1); e = np.sin(np.pi * u) ** .5 * ((t > 0) & (t < d)); f = 270 * (1 + .18 * np.sin(np.pi * u)) * (1 + .05 * lp(r.standard_normal(n), 60, 1) * 8); q = (np.cumsum(f) / SR) % 1; y += peak(peak(sat(np.exp(-q * 5) - .2, 3), 1150, 9, 2.), 2300, 6, 2.) * e * (.7 + .3 * np.sign(np.sin(2 * np.pi * 38 * t)))
        y = bp(y, 300, 5200)
    if kind == 'pecker':      # a woodpecker on a dead top: nineteen blows in a second, falling asleep at the end
        n = N(1.6); y = np.zeros(n); at = .03
        for k in range(19): y += (modal(n, [610, 980, 1720, 2600], [.022, .014, .008, .005], [1, .7, .4, .2], r, at, .0005)) * (.4 + .6 * np.sin(np.pi * (k + 2) / 22)); at += .046 + .0011 * k
    if kind == 'hawk':
        n = N(2.6); y = whistle(n, .04, 1.9, lambda u: 3300 * (1 - .32 * u ** 1.2) * (1 + .02 * np.sin(u * 300)), 1., (1, .45, .25), .35) + bp(noise(n, r), 2200, 5200) * np.sin(np.pi * np.clip((T(n) - .04) / 1.9, 0, 1)) * .22
    return fin4(y, .16, 'wood' if kind in ('thrush', 'swainson', 'pecker', 'chickadee') else 'open', fade=.4, drive=1.)
def wings(i):
    """a flock goes up out of the grass: thirty pairs of wings, all of them wrong about where to go"""
    r = rng('wings', i); n = N(2.6); y = np.zeros(n)
    for _ in range(26):
        at = r.exponential(.10); f = r.uniform(11, 17); d = r.uniform(.8, 1.8); g = r.uniform(.3, 1)
        for k in range(int(d * f)): a = at + k / f; m = N(.045); j = N(a); q = min(m, n - j); q > 40 and y.__setitem__(slice(j, j + q), y[j:j + q] + (bp(noise(m, r), 500, 3800, 1) * np.hanning(m))[:q] * g * np.exp(-(a - at) * 1.3))
    return fin4(y, .1, fade=.6)
def bee(i=0): r = rng('bee', i); n = N(3.); t = T(n); x = (t - 1.5) / .5; f = (212 + 16 * i) * (1 - .045 * np.tanh(x * 1.2)) * (1 + .03 * np.sin(2 * np.pi * 2.3 * t) + .01 * np.sin(2 * np.pi * 7 * t)); p = (np.cumsum(f) / SR) % 1; y = bp(2 * p - 1, 180, 3600, 1) / (1 + x * x); return fin4(y, .02, fade=.4)
# ---------------------------------------------------------------- ground and grass
def step4(kind, i):
    """grass: a brush, then the bed of it under the heel. dirt: crumbs. gravel: many small stones, one of them late"""
    r = rng('step4', kind, i); n = N(.5); y = np.zeros(n)
    for at, g in ((.004, 1.), (r.uniform(.07, .11), .55)):
        if kind == 'grass': y += body(n, r, r.uniform(74, 92), .03, at) * .9 * g + bp(noise(n, r), 1400, 7800, 1) * np.clip((T(n) - at) / .02, 0, 1) * np.exp(-np.maximum(0, T(n) - at - .02) / .045) * (.4 + .6 * np.abs(lp(r.standard_normal(n), 90, 1)) * 5) * .75 * g + grains(n, 16, r, at, .06, (2500, 9000), .002, .16 * g)
        if kind == 'dirt': y += body(n, r, r.uniform(80, 104), .034, at) * 1.3 * g + bp(noise(n, r), 240, 1900, 1) * env(n, .002, .018, at) * 1.2 * g + grains(n, 24, r, at + .004, .05, (1300, 6000), .002, .22 * g)
        if kind == 'gravel': y += body(n, r, r.uniform(90, 118), .024, at) * .9 * g + grains(n, 70, r, at, .05, (1500, 8200), .0026, .5 * g) + bp(noise(n, r), 900, 5200, 1) * env(n, .003, .024, at) * .7 * g
    return fin4(comp(y, -16, 2.4, .002, .05), .03, fade=.08)
def land4(i): r = rng('land4', i); n = N(.8); y = body(n, r, 62, .07, .002) * 2.2 + pad(step4('grass', 20 + i), n) * 1.3 + cloth(n, r, .02, .25, .9) + grains(n, 40, r, .03, .12, (1500, 7000), .002, .2); return fin4(y, .04, fade=.2)
def rustle4(i):
    """going through it on your knees: stems against cloth, a whole armful at a time"""
    r = rng('rustle4', i); n = N(.75); t = T(n); e = np.sin(np.pi * np.clip(t / .7, 0, 1)) ** 1.3; y = bp(noise(n, r), 1700, 8800, 1) * e * (.3 + np.abs(lp(r.standard_normal(n), 38, 1)) * 7) + bp(noise(n, r), 380, 1500, 1) * e ** 2 * .4 + grains(n, 44, r, .05, .3, (2600, 9500), .002, .28); return fin4(y, .02, fade=.12)
def duck(i=0): r = rng('duck in'); n = N(1.); y = rustle4(8)[:n] if len(rustle4(8)) >= n else pad(rustle4(8), n); t = T(n); return fin4(lp(y, 3000, 1) * 1.1 + cloth(n, r, 0, .3, .7), .02, fade=.3)
def imp4(kind, i):
    """a bullet into turf: a thump with no edge, and what it throws up coming down again. Into a leafy tree: the crack, then leaves"""
    r = rng('imp4', kind, i); n = N(.9)
    if kind == 'turf': y = body(n, r, r.uniform(92, 120), .03, 0) * 1.8 + bp(noise(n, r), 180, 1700, 1) * env(n, .0004, .02) * 2.2 + bp(noise(n, r), 1800, 7000, 1) * env(n, .0004, .008) * .8 + grains(n, 60, r, .12, .16, (900, 6000), .003, .34)
    else: y = pad(imp_wood(i % 3), n) + bp(noise(n, r), 1800, 8200, 1) * np.sin(np.pi * np.clip((T(n) - .05) / .8, 0, 1)) ** 2 * (.2 + np.abs(lp(r.standard_normal(n), 26, 1)) * 6) * .5
    return fin4(y, .06, 'open' if kind == 'turf' else 'wood', fade=.25)
def twig(i): r = rng('twig', i); n = N(.6); y = clack(n, r.uniform(1100, 2100), r, .01, .008, 7, .7) + clack(n, r.uniform(700, 1200), r, .01 + r.uniform(.02, .05), .012, 7, .6) * .6 + pad(rustle4(i + 11), n) * .3; return fin4(y, .16, 'wood', fade=.2)
def leaves(i):
    """one gust goes through one tree"""
    r = rng('leaves', i); n = N(4.); t = T(n); e = np.sin(np.pi * np.clip(t / 3.8, 0, 1)) ** 2.2; y = bp(noise(n, r), 1500, 7600, 1) * e * (.55 + np.abs(lp(r.standard_normal(n), 14, 1)) * 5) + bp(noise(n, r), 300, 1100, 1) * e ** 1.5 * .5; return fin4(y, .08, 'wood', fade=.8)
# ---------------------------------------------------------------- elk
def elk(kind, i=0):
    r = rng('elk', kind, i)
    if kind == 'bugle':      # from the bottom of the throat to a whistle a kilometre long, and three grunts to say that was him
        n = N(4.4); t = T(n); u = np.clip((t - .05) / 2.7, 0, 1); f = 420 + 1500 * np.clip(u / .34, 0, 1) ** 1.5 - 780 * np.clip((u - .82) / .18, 0, 1); f = f * (1 + .012 * np.sin(2 * np.pi * 6 * t) + .008 * lp(r.standard_normal(n), 30, 1) * 8); e = np.sin(np.pi * u) ** .35 * ((t > .05) & (t < 2.75)); p = 2 * np.pi * np.cumsum(f) / SR; y = (np.sin(p) + .5 * np.sin(2 * p) + .28 * np.sin(3 * p) + .1 * np.sin(4 * p)) * e + bp(noise(n, r), 900, 3800) * e * .16
        for a in (3.05, 3.38, 3.68): q = T(n) - a; w = np.sin(np.pi * np.clip(q / .16, 0, 1)) ** .6; y += lp(sat(np.sin(2 * np.pi * np.cumsum(150 - 260 * np.clip(q, 0, .16)) / SR), 4), 900, 1) * w * .8
        return fin4(y, .5, 'plain', fade=.8, drive=1.)
    if kind == 'bark':       # the alarm: one, and everybody goes
        n = N(.9); t = T(n) - .02; u = np.clip(t / .22, 0, 1); e = np.sin(np.pi * u) ** .5 * ((t > 0) & (t < .22)); f = 1050 - 520 * u; p = 2 * np.pi * np.cumsum(f) / SR; y = sat((np.sin(p) + .6 * np.sin(2 * p) + .4 * np.sin(3.02 * p)) * e + bp(noise(n, r), 700, 3600) * e * .7, 1.8); return fin4(y, .3, 'open', fade=.3)
    if kind == 'hoof': n = N(.42); y = body(n, r, r.uniform(70, 95), .035, .002) * 1.9 + bp(noise(n, r), 200, 1500, 1) * env(n, .001, .016) * 1.3 + body(n, r, r.uniform(84, 110), .026, r.uniform(.05, .08)) * 1.1 + grains(n, 14, r, .02, .06, (1500, 6500), .002, .2); return fin4(y, .04, fade=.1)
    n = N(1.2); t = T(n); y = bp(noise(n, r), 1400, 5200, 1) * sum(np.sin(np.pi * np.clip((t - a) / .13, 0, 1)) for a in (.05, .34, .62, .90)) * .8 + bp(noise(n, r), 300, 900, 1) * env(n, .02, .06, 1.02) * .6; return fin4(y, .02, fade=.2)      # graze: tearing, tearing, a breath through the nose
# ---------------------------------------------------------------- beds
def windbed(k, sec, lo, hi, leaf, depth=.75, crick=0, low=.5):
    n = N(sec); r = rng('wind', k); g = clfo(n, (1, 2, 3, 5, 8), r, 1 - depth, 1) ** 1.6; g2 = np.roll(g, N(.7)); o = np.stack([cfilt(noise(n, r), lambda f: cbp(60, 260, 1)(f)) * (.4 + .6 * a) * low + cfilt(noise(n, r), cbp(lo, hi, 1)) * a * .5 + cfilt(noise(n, r), cbp(2600, 9000, 1)) * a ** 1.5 * leaf * (.6 + .4 * clfo(n, range(40, 160, 7), r, 0, 1)) for a in (g, g2)], 1)
    for c in range(crick):      # grasshoppers: a dry wheel somewhere in it, never two at the same speed
        f, q, p = r.uniform(5200, 7400), int(sec * r.uniform(9, 13)), r.uniform(-.9, .9); t = T(n); a = np.maximum(0, np.sin(2 * np.pi * q * t / sec)) ** 3 * (clfo(n, (1, 2, 3), r, 0, 1) > .55 - .1 * (c % 3)); a = cfilt(a.astype(float), lambda z: 1 / np.sqrt(1 + (z / 300) ** 2)); o += pan(cfilt(noise(n, r), cbp(f * .93, f * 1.07, 3)) * a, p) * r.uniform(.05, .10)
    return o
def b_mead():
    """22 s: a field with a wind in it"""
    o = windbed('mead', 22, 260, 1300, .42, .8, 5, .45); r = rng('b mead')
    for a, k, i, g, p in ((1.2, 'robin', 0, .06, -.8), (6.8, 'sparrow', 1, .05, .7), (11.5, 'robin', 1, .05, .4), (15.9, 'chickadee', 0, .04, -.5), (19., 'sparrow', 2, .035, -.9)): cadd(o, pan(lp(bird4(k, i), 5200, 1), p), N(a), g)
    return norm(o, .8)
def b_wood():
    """24 s: the same wind, a roof of leaves lower down. It hears itself"""
    o = windbed('wood', 24, 180, 900, .55, .7, 0, .4); r = rng('b wood')
    for a, k, i, g, p in ((2., 'thrush', 0, .05, -.7), (8.5, 'thrush', 2, .04, .8), (14., 'swainson', 0, .035, .3), (19.5, 'chickadee', 1, .03, -.4)): cadd(o, pan(lp(bird4(k, i), 4200, 1), p), N(a), g)
    for k in range(4): cadd(o, pan(creak(k % 3, 120, 420, 1.6), r.uniform(-.9, .9)), N(2.5 + 5.6 * k + r.uniform(0, 2)), r.uniform(.03, .07))
    return norm(o + cconv(o, room4('wood')) * .12, .8)
def b_plain():
    """22 s: nothing stands in its way for two kilometres, so the wind has nothing to say but its own name. Dry stems"""
    o = windbed('plain', 22, 150, 620, .24, .85, 2, .8); n = len(o); r = rng('b plain')
    for c in (0, 1): w = clfo(n, (1, 2, 3, 5), r, 0, 1) ** 3; o[:, c] += cfilt(noise(n, r), cbp(410, 560, 3)) * w * .55
    return norm(o, .8)
def b_bore():
    """15 s: a rail tunnel with morning at one end"""
    n = N(15); r = rng('b bore'); o = wide(n, r, cbp(55, 300, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] * .3 + wide(n, r, cbp(500, 1400, 1)) * clfo(n, (1, 2), r, .2, 1)[:, None] * .03
    for k in range(9): cadd(o, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .18))
    for a, k, i in ((2., 'robin', 2), (9.2, 'chickadee', 2)): cadd(o, st(lp(bird4(k, i), 1900, 1)), N(a), .10)
    return norm(o * .5 + cconv(o, room4('bore')) * .5, .8)
def river():
    """loop, 13 s: quick water over stones, deep in the middle. Mono: it stands along the bank"""
    n = N(13); r = rng('river'); y = cfilt(noise(n, r), cbp(120, 700, 1)) * clfo(n, (3, 5, 8, 13), r, .7, 1) + cfilt(noise(n, r), cbp(900, 4200, 1)) * clfo(n, (5, 9, 14, 23), r, .5, 1) * .42
    for _ in range(420): m = N(.09); cadd(y, bubbles(m, 1, r, .001, .008, (380, 2300), 1., (.006, .022)), r.integers(n), r.uniform(.05, .32) ** 1.2)
    return norm(y, .8)
def fence4():
    """loop, 4 s: a wall made of light hums a fifth, and spits when an insect finds it"""
    n = N(4); r = rng('fence4'); t = T(n); y = sum(a * np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 2 * t) + r.uniform(0, 6)) for f, a in ((100, .5), (150, .34), (200, .3), (300, .22), (600, .12), (900, .10), (1500, .05))) + cfilt(noise(n, r), cbp(3500, 9000, 1)) * (.5 + .5 * np.sin(2 * np.pi * 100 * t)) * .10
    for _ in range(7): m = N(.06); cadd(y, zap(m, r, 0, .05, 900), r.integers(n), r.uniform(.15, .5))
    return norm(y, .8)
# ---------------------------------------------------------------- the mason, and what it makes
def ar_hum():
    """loop, 6.4 s: it hums while it works. Two bars of nothing much; nobody taught it that either"""
    n = N(6.4); r = rng('ar hum'); t = T(n); y = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((130., .5), (195., .3), (260., .14))) * clfo(n, (1, 2), r, .8, 1)
    for k, m in enumerate((63, 67, 70, 67, 65, 67, 63, 58)): q = N(1.2); cadd(y, (np.sin(2 * np.pi * HZ4(m) * T(q)) + .2 * np.sin(4 * np.pi * HZ4(m) * T(q))) * np.sin(np.pi * np.clip(T(q) / 1.1, 0, 1)) ** 1.2, N(.8 * k), .34)
    return norm(y + cfilt(noise(n, r), cbp(300, 1500, 1)) * .10, .8)
HZ4 = lambda m: 440 * 2 ** ((m - 69) / 12)
def ar_print():
    """loop, 3.2 s: the nozzle. A soft even hiss, a tick at every turn of the arm, and the layer below it singing as it sets"""
    n = N(3.2); r = rng('ar print'); t = T(n); y = cfilt(noise(n, r), cbp(1600, 7000, 1)) * (.6 + .4 * np.sin(2 * np.pi * 10 * t)) * .7 + cfilt(noise(n, r), cbp(260, 800, 1)) * .5
    for k in range(16): cadd(y, clack(N(.12), 2300 if k % 4 else 1500, r, 0, .006, 6), N(.2 * k), .30 if k % 4 else .5)
    for k in range(4): cadd(y, chime(N(.8), (87, 91, 94, 91)[k], 0, .16), N(.8 * k + .1), .10)
    return norm(y, .8)
def ar_step(i): r = rng('ar step', i); n = N(.4); y = body(n, r, r.uniform(100, 128), .03, .004) * 1.1 + servo(n, r, r.uniform(250, 300), .0, .17, .2) * .32 + clack(n, 900, r, .012, .010, 6, .5) * .3 + pad(step4('grass', 30 + i), n) * .4; return fin4(y, .05, fade=.1)
def ar_note(kind, i=0):
    r = rng('ar note', kind, i); n = N(dict(fold=1.7, ask=1.5, mine=1.9, fall=2.3)[kind])
    if kind == 'fold': y = servo(n, r, 210, .02, .7, .2, .5) + chime(n, 63, .06, .2) * .5 + chime(n, 58, .22, .4) * .5 + clack(n, 420, r, .72, .04, 10) * .5 + body(n, r, 80, .05, .72)
    if kind == 'ask': y = sum(chime(n, m, .02 + .2 * k, .18) for k, m in enumerate(((63, 67, 70), (58, 63, 65), (67, 65, 70))[i])) * .8 + servo(n, r, 300, .0, .3, .2) * .2
    if kind == 'mine': y = sum(chime(n, m, .02 + .13 * k, .2 + .05 * k) for k, m in enumerate((58, 63, 67, 70, 75))) * .7 + servo(n, r, 240, .1, .6, .15) * .35
    if kind == 'fall': t = T(n); y = np.sin(2 * np.pi * np.cumsum(260 * np.exp(-t / .5) + 40) / SR) * env(n, .01, .5) * .6 + sum(clack(n, r.uniform(300, 900), r, a, .05, 10) * g for a, g in ((.35, .7), (.52, 1.), (.71, .6), (1.02, .4))) + body(n, r, 62, .1, .52) * 2 + servo(n, r, 160, 0, .5, .5) * .5
    return fin4(y, .08, fade=.3)
def build4(kind, i=0):
    r = rng('build4', kind, i)
    if kind == 'start': n = N(1.4); return fin4(chime(n, 58, .02, .25) * .6 + chime(n, 63, .15, .4) * .7 + bp(noise(n, r), 1500, 7000, 1) * np.clip(T(n) / .5, 0, 1) * np.clip((1.3 - T(n)) / .6, 0, 1) * .35 + clack(n, 700, r, .0, .03, 9) * .4, .06, fade=.3)
    if kind == 'done': n = N(2.4); return fin4(body(n, r, 78, .08, .02) * 1.4 + clack(n, 240, r, .02, .09, 13) * .7 + sum(chime(n, m, .10 + .09 * k, .5) for k, m in enumerate((63, 67, 70, 75))) * .45, .1, fade=.6)
    if kind == 'hit': n = N(.6); f = r.uniform(420, 520); return fin4(modal(n, [f, f * 1.52, f * 2.31, f * 3.4], [.08, .05, .03, .02], [1, .6, .4, .3], r, 0, .0003) + body(n, r, 170, .016) + grains(n, 40, r, .01, .08, (1500, 8000), .002, .4), .06, fade=.15)
    n = N(3.); y = clack(n, 210, r, .0, .10, 15, 1.) * 1.2 + body(n, r, 56, .12, .0) * 2.2 + bp(noise(n, r), 300, 5200, 1) * env(n, .001, .11) * 1.4 + grains(n, 220, r, .05, .5, (700, 7500), .004, .7)      # break: three hundred thin layers let go of one another
    for a in np.sort(r.uniform(.12, 1.5, 9)): y += clack(n, r.uniform(260, 900), r, a, .03, 8) * r.uniform(.15, .5) * np.exp(-a)
    return fin4(y, .12, fade=.6)
def fence_off(i=0): r = rng('fence off'); n = N(2.6); t = T(n); f = 200 * np.exp(-t / .55) + 22; y = sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .6 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR), 2.) * env(n, .002, .5) + zap(n, r, .0, .5, 1200) * 1.6 + clack(n, 360, r, .0, .05, 11) * .8 + body(n, r, 60, .12, .01) * 1.6; return fin4(y, .12, fade=.5)
def fence_on(i=0): r = rng('fence on'); n = N(1.8); t = T(n); u = np.clip(t / .7, 0, 1); f = 40 + 160 * u ** 2; y = sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .6 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR), 1.6) * np.clip(t / .5, 0, 1) * np.clip((1.75 - t) / .7, 0, 1) + clack(n, 520, r, .70, .04, 10) * .8 + zap(n, r, .6, .2, 700); return fin4(y, .1, fade=.4)
# ---------------------------------------------------------------- the Titan
def tt_step(i, far=False):
    """forty tonnes set down with care. The blow is mostly under what you can hear; what you hear is the field arriving at your feet, then the air, then turf"""
    r = rng('tt step', i, far); n = N(3.4); t = T(n); y = sat(sweep(n, 74, 27, .07) * env(n, .004, .42) * 1.5, 2.2) * 1.4 + sat(sweep(n, 130, 41, .05) * env(n, .002, .20), 2.4) + lp(noise(n, r), 170, 2) * env(n, .003, .30) * 3.
    if far: return fin4(lp(y, 260, 1) + lp(noise(n, r), 220) * env(n, .10, .6) * .7, .35, 'plain', fade=1.)
    y += bp(noise(n, r), 160, 1900, 1) * env(n, .003, .13) * 1.7 + modal(n, [46, 71, 118, 187, 262], [.7, .5, .35, .22, .14], [1, .7, .5, .35, .2], r, .01, .006) * .7 + bp(noise(n, r), 700, 5200, 1) * np.sin(np.pi * np.clip((t - .05) / 1.2, 0, 1)) ** 2 * np.exp(-t / .5) * .9
    y += grains(n, 260, r, .10, .55, (400, 5200), .004, .55) + rust(n, r, .35, .9, g=.18) + pad(creak(i % 3, 60, 190, 1.4), n) * .25; return fin4(y, .16, 'plain', fade=.9)
def tt_lift(i):
    """the foot comes out of the ground with half a metre of it, and the leg takes the weight: a long groan that climbs, hydraulics breathing out, earth raining"""
    r = rng('tt lift', i); n = N(2.3); t = T(n); u = np.clip(t / 1.8, 0, 1); f = 46 + 38 * u; g = np.sin(np.pi * u) ** .7; y = lp(sat(np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * np.sin(2 * np.pi * 5.5 * t))) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 2.02) / SR), 3.), 900, 1) * g * .8 + pad(np.concatenate([np.zeros(N(.1)), groan_(N(1.6), r)]), n) * .35 * g + bp(noise(n, r), 300, 1700, 1) * env(n, .12, .5, .05) * .55 + servo(n, r, 118 + 9 * i, .1, 1.7, .2) * .4
    return fin4(y + grains(n, 170, r, .15, .6, (500, 5500), .004, .4) + push(n, r, .0, .5, 60, 500, .4) * .7, .14, 'plain', fade=.5)
def tt_hum():
    """loop, 8 s: what it sounds like to stand under it. Two notes a hair apart, and somewhere up there a pump"""
    n = N(8); r = rng('tt hum'); t = T(n); y = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((32.75, 1.), (33.25, .8), (49.125, .5), (65.5, .4), (98.25, .22), (131, .12), (196.5, .06))) + cfilt(noise(n, r), cbp(70, 420, 1)) * clfo(n, (1, 2, 3), r, .5, 1) * .5
    for k in range(8): m = N(.7); cadd(y, bp(noise(m, r), 160, 900, 1) * np.sin(np.pi * T(m) / .7) ** 2 + body(m, r, 58, .06, .3) * .5, N(k), .24)
    return norm(y, .8)
def tt_note(kind, i=0):
    r = rng('tt note', kind, i)
    if kind == 'halt':      # it stops. Everything on it stops a little later, and then it opens its ears: one clear low fifth
        n = N(4.2); t = T(n); y = pad(groan_(N(1.8), r), n) * .5 + servo(n, r, 90, .0, 1.2, .2) * .5 + bp(noise(n, r), 200, 1400, 1) * env(n, .2, .5) * .5 + sum(np.sin(2 * np.pi * HZ4(m) * t) * env(n, .5, 1.2, .9) * g for m, g in ((43, .8), (50, .7), (62, .3), (74, .10)))
    if kind == 'ping':      # and again, softer. It is asking the ground
        n = N(2.6); t = T(n); y = sum(np.sin(2 * np.pi * HZ4(m) * t) * env(n, .02, d) * g for m, d, g in ((62, .5, .8), (74, .35, .5), (81, .2, .2), (50, .8, .5)))
    if kind == 'heard':      # it has you. The same fifth, wrong, twice, fast
        n = N(1.5); t = T(n); y = np.zeros(n)
        for a in (.0, .24, .48, .72): q = T(n) - a; e = np.where(q > 0, np.minimum(1, q / .008) * np.exp(-np.maximum(0, q) / .16), 0); y += sat(sum(np.sin(2 * np.pi * HZ4(m) * t) * g for m, g in ((50, 1.), (56, .9), (62, .7), (68, .6), (80, .3))), 2.5) * e * (.7 + .3 * a)
        y += lp(sat(np.sin(2 * np.pi * np.cumsum(40 + 90 * np.clip(t / 1., 0, 1) ** 2) / SR), 3), 700, 1) * np.clip(t / .9, 0, 1) ** 2 * np.clip((1.02 - t) / .05, 0, 1) * 1.1
    if kind == 'go':      # nothing. It breathes out and goes on
        n = N(2.6); t = T(n); y = bp(noise(n, r), 140, 1000, 1) * np.sin(np.pi * np.clip(t / 2., 0, 1)) ** 1.4 + servo(n, r, 74, .2, 1.8, .2) * .6 + np.sin(2 * np.pi * HZ4(38) * t) * env(n, .2, .9) * .5
    return fin4(y, .3, 'plain', fade=.6)
def tt_strike(i=0):
    """a lamp that is a hammer. White, no attack you could point to, and then the hole it made"""
    r = rng('tt strike', i); n = N(3.6); t = T(n); y = friedlander(n, .010, 1.1, .002) * 2.6 + bp(noise(n, r), 600, 9000, 1) * env(n, .0006, .05) * 3.4 + sat(sweep(n, 190, 34, .06) * env(n, .001, .34) * 1.6, 3.) * 1.4 + zap(n, r, .0, .5, 2600, (1400, 11000)) * 1.3 + lp(noise(n, r), 420, 2) * env(n, .002, .3) * 3 + grains(n, 340, r, .14, .5, (500, 7000), .004, .7) + bp(noise(n, r), 2500, 9000, 1) * env(n, .1, .9, .1) * .22
    return fin4(y, .25, 'plain', fade=1., drive=1.4)
# ---------------------------------------------------------------- the mast, the map, the road
def mast_hum():
    """loop, 5 s: everything it knows about the coast, going past"""
    n = N(5); r = rng('mast'); t = T(n); y = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((60, .4), (120, .4), (240, .2), (480, .08))) + cfilt(noise(n, r), cbp(200, 900, 1)) * .2
    for k in range(50): cadd(y, chime(N(.10), r.choice((84, 86, 91, 96, 98)), 0, .02, a=.001), N(.1 * k), r.uniform(.02, .10))
    return norm(y, .8)
def map4(kind, i=0):
    r = rng('map4', kind, i)
    if kind == 'start': n = N(2.4); y = clack(n, 900, r, .0, .03, 9) * .7 + clack(n, 640, r, .12, .04, 10) * .7 + sum(chime(n, m, .3 + .08 * k, .12) for k, m in enumerate((67, 75, 74, 69, 67, 75, 74, 69, 79, 87, 86, 81))) * .4 + servo(n, r, 380, .2, .8, .1) * .2
    elif kind == 'tick': n = N(.5); y = chime(n, 79 + (0, 5, 7, 12)[i], .01, .07) * .7 + chime(n, 91 + (0, 5, 7, 12)[i], .05, .05) * .3
    else: n = N(2.6); y = sum(chime(n, m, .02 + .16 * k, .4) for k, m in enumerate((63, 70, 75, 79))) * .6 + clack(n, 700, r, .8, .03, 9) * .6 + body(n, r, 110, .03, .8)
    return fin4(y, .05, fade=.3)
def truck():
    """loop, 6 s: nineteen tonnes on an electric fifth. The road is louder than the engine"""
    n = N(6); r = rng('truck'); t = T(n); y = cfilt(noise(n, r), cbp(90, 700, 1)) * clfo(n, (2, 3, 5), r, .8, 1) * 1.2 + cfilt(noise(n, r), cbp(900, 3200, 1)) * .28 + sum(a * np.sin(2 * np.pi * f * t + .4 * np.sin(2 * np.pi * 3 * t) + r.uniform(0, 6)) for f, a in ((49, .5), (73.5, .45), (147, .18), (441, .07), (661.5, .05)))
    for k in range(12): m = N(.12); cadd(y, body(m, r, 82, .02, .004) * .7 + body(m, r, 90, .02, .045) * .5, N(.5 * k + r.uniform(0, .03)), .4)
    return norm(y, .8)
def halt4(i=0):
    """every machine in the valley stops in the middle of what it was doing"""
    r = rng('halt4'); n = N(3.2); y = np.zeros(n)
    for a in np.sort(r.uniform(0, .55, 13)): y += pad(np.concatenate([np.zeros(N(a)), servo(N(.5), r, r.uniform(180, 420), 0, .3, .2) * .4 + clack(N(.5), r.uniform(500, 1200), r, .28, .03, 8) * .5]), n) * r.uniform(.3, 1)
    y += sum(chime(n, m, .9 + .02 * k, 1.) for k, m in enumerate((51, 58, 67))) * .5; return fin4(y, .25, 'plain', fade=1.)
def alarm4(kind): r = rng('alarm4', kind); n = N(1.8 if kind == 'raise' else 2.4); y = sum(chime(n, m, a, .16) for a, m in (((0, 74), (.09, 80), (.18, 74), (.27, 80)) if kind == 'raise' else ((0, 74), (.3, 67), (.6, 62)))) * .8 + body(n, r, 60, .1, .0) * (1.3 if kind == 'raise' else .3); return fin4(y, .2, 'open', fade=.5)
def tail4(gun, kind, i=0):
    """one round let go in each place. Outside, the shot goes away and the hills give it back late, twice, duller"""
    src = (carbine if gun == 'c' else shotgun)(i); L = dict(bore=2.3, open=2.6, wood=1.5)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room4(kind, 7 + i)), n); y = hp(shelf(y, 170, -2, False), 70) * np.minimum(1, T(n) / .010)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), L * .4)
