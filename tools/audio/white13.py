"""Chapter 13 and the street after it, everything that is not a voice or a tune. A room with nothing in it, whose floor is eight thousand pegs.
way     the last yards of a concrete passage
white   sixty meters across, hard, clean, and shaped like the inside of an egg
crag    a rock with the sea all round it, at night
street  two rows of houses with lime trees between them
hall    a town hall that has been swept
deep    a great deal of water
works   a brick arch with a bench in it"""
from skerrow import *
R13 = {}; C13DIR = V1.VDIR + '/c13'
def room13(kind, seed=0):
    if (kind, seed) in R13: return R13[kind, seed]
    o = []
    for c in range(2):
        r = rng('white-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'way': y = .32 * diffuse(1.5, (1.2, 1.3, 1.2, 1., .8, .5, .25), r, .006) + taps(1.5, [(j(.012), .5, 6000), (j(.025), .4, 5000), (j(.05), .3, 4000)], r)
        if kind == 'white': y = .30 * diffuse(3.6, (1.8, 2.3, 2.9, 3.1, 2.8, 2., 1.1), r, .05) + taps(3.6, [(j(.088), .34, 7000), (j(.172), .28, 5600), (j(.26), .16, 4600), (j(.35), .10, 3600)], r)
        if kind == 'crag': y = .02 * diffuse(1.2, (1., .9, .7, .5, .3, .15, .07), r, .1) + taps(1.2, [(j(.014), .16, 2600)], r)
        if kind == 'street': y = .07 * diffuse(1.3, (.9, .9, .8, .7, .5, .3, .15), r, .03) + taps(1.3, [(j(.034), .26, 4200), (j(.061), .20, 3600), (j(.11), .12, 2800)], r)
        if kind == 'hall': y = .30 * diffuse(1.4, (1., 1.1, 1.1, .9, .7, .45, .25), r, .008) + taps(1.4, [(j(.021), .4, 5200), (j(.038), .3, 4600)], r)
        if kind == 'works': y = .26 * diffuse(.9, (.7, .7, .6, .5, .35, .22, .12), r, .005) + taps(.9, [(j(.013), .44, 3800), (j(.027), .32, 3000)], r)
        if kind == 'deep': y = lp(.3 * diffuse(3.4, (3., 2.6, 1.8, 1., .4, .15, .05), r, .2), 700, 1)
        o.append(finish(hp(y, 45), .12))
    y = np.stack(o, 1); R13[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R13[kind, seed]
def fin13(x, g=.10, kind='white', pk=.92, fade=.05, drive=1.08): w = conv(x, room13(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def raw13(k): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{C13DIR}/{k}.flac', '-af', 'aresample=48000:filter_size=64', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
def at_(y, n, at): return pad(np.concatenate([np.zeros(N(at)), y]), n)
def plas(n, r, at, f=900, g=1.): return (clack(n, f * r.uniform(.9, 1.1), r, at, .010, 7) * .8 + body(n, r, r.uniform(120, 190), .018, at) * .8) * g      # one white peg against another
# ================================================================ places (stereo loops)
def b_way13():
    """20 s: concrete, and somewhere behind it a very large machine that is keeping still"""
    r = rng('b_way13'); n = N(20); return bed_(low11(n, r, 130, .9) + wide(n, r, cbp(160, 620, 1)) * .4 + st(hum_(n, 49, ((1, .10), (2, .07)), r)))
def b_white13():
    """24 s: air, made for one, and moved so that nobody would notice"""
    r = rng('b_white13'); n = N(24); return bed_(wide(n, r, cbp(110, 700, 1)) * clfo(n, (1, 2, 3), r, .8, 1)[:, None] * .5 + wide(n, r, cbp(2400, 7000, 1)) * .035)
def hum13():
    """20 s: the note that has been under everything. You only find out about it when it stops"""
    r = rng('hum13'); n = N(20); o = np.zeros((n, 2))
    for c in (0, 1): o[:, c] = hum_(n, 49, ((1, .30), (2, .42), (3, .22), (4, .16), (6, .06)), r, .001) * clfo(n, (1, 2, 3), r, .84, 1) + hum_(n, 73.5, ((1, .12), (2, .10)), r, .001) * clfo(n, (1, 3, 4), r, .6, 1)
    return bed_(o + wide(n, r, cbp(90, 240, 1)) * .06)
def gull(n, r, g=1.): t = T(n); f = 1500 * r.uniform(.85, 1.1) * (1 + .22 * np.sin(np.pi * np.clip(t / .35, 0, 1)) - .25 * np.clip(t / .4, 0, 1)); return bp(sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR), 1.6), 900, 5200, 1) * np.clip(t / .03, 0, 1) * np.exp(-np.clip(t - .2, 0, None) / .08) * g
def b_crag13():
    """26 s: the sea going round a rock in the dark, and no engine anywhere at all"""
    r = rng('b_crag13'); n = N(26); return bed_(surf12(n, r, 4, 110, 900, 1.) + wind12(n, r, 180, 1100, .28) + low11(n, r, 90, .5) + lots(n, r, lambda: slap(r, .8) * .3, 9, (.1, .4)))
def b_dawn13():
    """25 s: the same rock, and there are birds on it"""
    r = rng('b_dawn13'); n = N(25); return bed_(surf12(n, r, 4, 130, 1100, .7) + wind12(n, r, 200, 1300, .16) + lots(n, r, lambda: gull(N(.7), r) * .3, 15, (.05, .35)))
def peep(r, lo=2600, hi=5200):
    n = N(r.uniform(.5, 1.1)); y = np.zeros(n); k = int(r.integers(2, 6)); f0 = r.uniform(lo, hi)
    for i in range(k): m = N(r.uniform(.05, .10)); t = T(m); f = f0 * (1 + r.uniform(-.2, .2) + r.uniform(-.3, .3) * t / .1); a = int(i * n / k); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.arange(m) / m) ** 2; q = min(m, n - a); y[a:a + q] += s[:q]
    return y
def murmur(r, f=130):      # somebody across a street. There are no words in it
    n = N(r.uniform(.7, 1.8)); t = T(n); p = 2 * np.pi * np.cumsum(f * r.uniform(.8, 1.7) * (1 + .12 * np.sin(2 * np.pi * r.uniform(1, 2.4) * t + r.uniform(0, 6)))) / SR; y = sat(np.sin(p) + .6 * np.sin(2 * p) + .4 * np.sin(3 * p) + .3 * np.sin(4 * p), 1.2) * np.abs(np.sin(np.pi * r.uniform(2.6, 4.2) * t)) ** .7 * np.sin(np.pi * np.arange(n) / n) ** .4
    return lp(peak(peak(y, r.uniform(420, 700), 8, 2), r.uniform(1100, 1700), 6, 2), 2400, 1) * .3
def nail(r): n = N(1.6); return sum(clack(n, 1700, r, .05 + .28 * k + r.uniform(-.02, .02), .012, 8) * (.6 + .15 * k) + body(n, r, 210, .02, .05 + .28 * k) * .5 for k in range(int(r.integers(2, 5))))
def b_street(k):
    """24 to 28 s. The same street four ways. 0: gray, buckets, a pump, somebody coughing. 1: nothing whatever is wrong with it, and there are no birds. 2: clear, and careful. 3: Sunday"""
    r = rng('b_street', k); n = N((27, 24, 25, 28)[k]); o = low11(n, r, 110, (.8, .5, .6, .6)[k]); W = lambda f, c, g=(.1, .5): lots(n, r, f, c, g)
    if k == 0: o = o + wind12(n, r, 180, 1000, .4) + W(lambda: murmur(r) * .8, 16) + W(lambda: clack(N(.5), 420, r, 0, .05, 9) * .5 + bp(noise(N(.5), r), 300, 1800, 1) * env(N(.5), .02, .1) * .4, 12) + W(lambda: nail(r) * .3, 3) + W(lambda: peep(r) * .16, 5) + W(lambda: cloth(N(.8), r, .0, .6, .5), 6)
    if k == 1: o = o + wide(n, r, cbp(140, 800, 1)) * .22 + np.stack([hum_(n, f, ((1, .16), (2, .06), (3, .02)), r, .0005) for f in (196, 196.25)], 1) * .55 + W(lambda: chime(N(1.6), 79, .0, .5) * .22, 5)
    if k == 2: o = o + wind12(n, r, 220, 1500, .22) + W(lambda: peep(r) * .30, 22) + W(lambda: chime(N(1.4), r.choice([67, 74, 75]), .0, .35) * .16, 6) + W(lambda: murmur(r, 150) * .7, 9) + wide(n, r, cbp(900, 3600, 1)) * clfo(n, (3, 5, 8), r, .3, 1)[:, None] * .06
    if k == 3: o = o + wind12(n, r, 260, 1800, .2) + W(lambda: peep(r) * .34, 34) + W(lambda: murmur(r, 140), 34) + W(lambda: murmur(r, 230) * .8, 14) + W(lambda: nail(r) * .5, 7) + W(lambda: chime(N(.9), r.choice([69, 72, 76]), .0, .2) * .14, 6) + wide(n, r, cbp(900, 3600, 1)) * clfo(n, (3, 5, 8), r, .3, 1)[:, None] * .08
    return bed_(o)
def b_hall13():
    """20 s: a big swept room, and the street a long way off through its doors"""
    r = rng('b_hall13'); n = N(20); return bed_(low11(n, r, 140, .8) + wide(n, r, cbp(160, 700, 1)) * .35 + lots(n, r, lambda: lp(murmur(r), 700, 1) * .3, 6) + lots(n, r, lambda: lp(peep(r), 2600, 1) * .08, 8))
def b_works13():
    """20 s: a brick arch, a stove, a clock that somebody has mended"""
    r = rng('b_works13'); n = N(20); o = low11(n, r, 130, .7) + wide(n, r, cbp(200, 900, 1)) * .22 + lots(n, r, lambda: clack(N(.06), r.uniform(1300, 4200), r, 0, .003, 6) * .4, 60, (.05, .4))
    for k in range(40): cadd(o, pan(clack(N(.12), 2700 if k % 2 else 2300, r, 0, .004, 7), .5), int(k * n / 40), .10)
    return bed_(o)
def b_deep13():
    """26 s: thirteen thousand feet of water, and things coming slowly down through it"""
    r = rng('b_deep13'); n = N(26); return bed_(low11(n, r, 90, 1.6) + wide(n, r, cbp(60, 240, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] * .7 + lots(n, r, lambda: groan6(N(5.), r, 40, 52, .2, 4., 1.2, .05) * .25, 3, (.2, .6)))
# ================================================================ mono loops
def pegs13():
    """9 s: the floor making up its mind. Hundreds of them a second, each let go very gently"""
    n = N(9); r = rng('pegs13'); g = clfo(n, range(4, 30, 4), r, .5, 1); return norm(fallmono(n, r, lambda: plas(N(.09), r, 0, r.uniform(420, 1500)), 95) * 1.0 + bp_(noise(n, r), 45, 260) * g * 1.7 + bp_(noise(n, r), 300, 1500) * g * .35 + hum_(n, 49, ((1, .3), (2, .2)), r), .8)
def paper13():
    """12 s: one long sheet, coming out of a wall and lying down in folds"""
    n = N(12); r = rng('paper13'); g = clfo(n, (5, 7, 11, 13), r, .15, 1) ** 1.6; return norm(bp_(noise(n, r), 1300, 7600) * g * .55 + bp_(noise(n, r), 400, 1500) * g * .3 + fallmono(n, r, lambda: clack(N(.05), r.uniform(2200, 5600), r, 0, .003, 6), 16) * .5 * (.4 + .6 * g) + hum_(n, 94, ((1, .04), (2, .03)), r), .8)
def tap13():
    """8 s, five drips, one to each blink. And a refrigerator"""
    n = N(8); r = rng('tap13'); y = hum_(n, 50, ((1, .10), (2, .16), (3, .06), (5, .03)), r) + bp_(noise(n, r), 180, 900) * .05
    for k in range(5): m = N(.5); t = T(m); f = 900 * r.uniform(.95, 1.05) * (1 + 1.1 * np.exp(-t / .02)); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .035) * .9 + clack(m, 3200, r, 0, .004, 6) * .3; a = N(.8 + 1.6 * k); y[a:a + min(m, n - a)] += s[:n - a]
    return norm(y, .8)
def handpump13():
    """7.2 s: an iron handle, a leather washer, a bucket. Three strokes"""
    n = N(7.2); r = rng('handpump13'); y = np.zeros(n + N(3))
    for k in range(3): m = N(2.6); s = rust(m, r, .0, .8, (380, 1300), (12, 26), .7) + body(m, r, 92, .05, .86) + clack(m, 520, r, .86, .05, 10) * .6 + plash(m, r, 1.0, .7, .12, 260, 3200) + push(m, r, 1., .8, 120, 900, .3) * .8; a = N(2.4 * k); y[a:a + m] += s
    y[:N(3)] += y[n:]; return norm(y[:n], .8)
def build13_():
    """11 s: bricks, a trowel, and a plank somebody is standing on"""
    n = N(11); r = rng('build13'); y = np.zeros(n + N(2)); P = lambda s, a: y.__setitem__(slice(N(a), N(a) + len(s)), y[N(a):N(a) + len(s)] + s)
    for a in (.4, 3.1, 6.2, 8.8): P(scrape(N(1.), 1200, 5200, r, .0, .4, 40) * .5, a); P(sum(clack(N(1.), 1500, r, .02 + .17 * j, .02, 9) * .7 for j in range(3)), a + .8); P(body(N(1.), r, 120, .04) + clack(N(1.), 620, r, 0, .03, 9) * .7, a + 1.7)
    y[:N(2)] += y[n:]; return norm(y[:n], .8)
# ================================================================ the floor
def go13(i): r = rng('go13', i); n = N(4.); return fin13(body(n, r, 41, .3) * 1.8 + sum(plas(n, r, x, 700, r.uniform(.2, .7)) for x in .1 + 2.4 * r.random(90) ** 1.5) + push(n, r, .0, 1.6, 50, 420, .3) * 1.2, .16, fade=1.)
def still13(i): r = rng('still13', i); n = N(2.6); return fin13(sum(plas(n, r, x, 560, r.uniform(.3, .9)) for x in .6 * r.random(26) ** .6) + body(n, r, 47, .22, .62) * 2. + plas(n, r, .64, 380, 1.), .16, fade=.6)
def lift13(i): r = rng('lift13', i); n = N(2.6); return fin13(servo(n, r, 105, .0, 1.55, .35, .5) * .5 + scrape(n, 200, 1500, r, .0, 1.5, 34) * .5 + sum(plas(n, r, x, 620, r.uniform(.2, .5)) for x in r.uniform(0, 1.5, 14)) + body(n, r, 66, .07, 1.56) * 1.3 + plas(n, r, 1.56, 500, .9), .14, fade=.5)
def drop13(i=0): r = rng('drop13'); n = N(3.); return fin13(sum(plas(n, r, x, 640, r.uniform(.4, 1.)) for x in .5 * r.random(60)) + body(n, r, 44, .24, .1) * 2. + push(n, r, .0, .6, 60, 700, .1) * 1.2, .16, fade=.8)
def step13(kind, i):
    r = rng('step13', kind, i); n = N(.5)
    if kind == 'white': return fin13(plas(n, r, .004, 760, .9) + body(n, r, 98, .022, .004) * .9 + scrape(n, 1200, 4200, r, .02, .05, 60) * .22 + clack(n, 1500, r, .06, .006, 6) * .2, .10, fade=.12)
    return fin13(body(n, r, 104, .022, .003) * .9 + clack(n, 1050, r, .003, .010, 7) * .6 + grains(n, 12, r, .01, .10, (1600, 4800), .003, 1.) * .4 + scrape(n, 900, 3400, r, .03, .06, 50) * .2, .06, 'street', fade=.1)
def land13(i): r = rng('land13', i); n = N(.9); return fin13(body(n, r, 74, .05) * 1.4 + plas(n, r, .003, 620, .9) + plas(n, r, .05, 820, .6) + cloth(n, r, .0, .3, .6), .12, fade=.3)
def chip13(i): r = rng('chip13', i); n = N(.9); return fin13(plas(n, r, .0, 1100, 1.) + bp(noise(n, r), 1200, 7000, 1) * env(n, .0004, .018) * .9 + sum(clack(n, r.uniform(1800, 4600), r, r.uniform(.08, .6), .005, 6) * r.uniform(.1, .4) for _ in range(9)), .12, fade=.3)
# ================================================================ the ones who are not looking at you
def aim13(i): r = rng('aim13', i); n = N(1.1); return fin13(chime(n, 79, .0, .06) * .5 + chime(n, 79, .24, .06) * .6 + chime(n, 86, .48, .10) * .7 + servo(n, r, 420, .0, .5, .05, .5) * .3, .10, fade=.3)
def shut13(i): r = rng('shut13', i); n = N(.8); return fin13(modal(n, [820 + 40 * i, 1910, 3270], [.05, .03, .02], [1, .6, .35], r) + plas(n, r, .0, 1300, .8), .10, fade=.2)      # it is closed, and that did nothing
def open13(i): r = rng('open13', i); n = N(1.4); return fin13(sum(clack(n, 900 + 160 * k, r, .02 + .07 * k, .02, 9) * .6 for k in range(4)) + servo(n, r, 520, .0, .4, .2, .5) * .45 + bp(noise(n, r), 900, 3800, 1) * env(n, .03, .16, .3) * .35 + chime(n, 67, .3, .5) * .35, .10, fade=.4)      # and that is what it looks like when it is not
def cross13(i): r = rng('cross13', i); n = N(1.4); return fin13(modal(n, [410, 980, 1730], [.10, .07, .04], [1, .7, .4], r) + plas(n, r, .0, 700, 1.) + zap(n, r, .02, .2, 1800) * .5 + sum(clack(n, r.uniform(1200, 3200), r, r.uniform(.1, .8), .01, 7) * r.uniform(.1, .5) for _ in range(12)), .14, fade=.4)
def caught13(i=0): r = rng('caught13'); n = N(3.2); return fin13(sum(plas(n, r, x, 640, .7) for x in (.0, .06, .14)) + groan6(n, r, 90, 130, .2, .9, 1.3, .06) * .8 + sum(servo(n, r, 260 - 30 * k, .8 + .7 * k, .5, .4, .5) * .5 + clack(n, 700, r, 1.3 + .7 * k, .03, 10) * .5 for k in range(3)), .14, fade=.5)
def free13(i=0): r = rng('free13'); n = N(3.4); return fin13(scrape(n, 180, 1500, r, .0, 1.2, 26) * 1.1 + cloth(n, r, .0, 1.2, .7) + body(n, r, 58, .10, 1.3) * 1.6 + sum(plas(n, r, 1.3 + .05 * k, 520, .8) for k in range(3)) + servo(n, r, 170, 1.7, 1.1, .3, .5) * .55 + chime(n, 67, 2.7, .3) * .25, .14, fade=.5)
def fork13(i=0): n = N(3.); r = rng('fork13'); return fin13(sum(chime(n, m, a, .4) * .45 for a, m in ((.0, 67), (.18, 75), (.18, 74), (.42, 82), (.42, 62))) + servo(n, r, 700, .0, .5, .1, .4) * .2, .2, fade=1.)
def pout13(i=0): n = N(2.4); r = rng('pout13'); return fin13(sum(chime(n, 86 - 5 * k, .09 * k, .14) * .4 for k in range(6)) + zap(n, r, .0, .5, 1500) * .4, .16, fade=.6)
# ================================================================ hands
def gunset(up, i=0): r = rng('gun13', up); n = N(1.6); return fin13(cloth(n, r, .0, .5, 1.) + clack(n, 900, r, .30 if up else .5, .02, 9) * (.9 if up else .4) + (clack(n, 1700, r, .42, .012, 8) * .7 if up else body(n, r, 130, .03, .5) * .4), .05, fade=.3)
def take13(i=0): r = rng('take13'); n = N(1.4); return fin13(cloth(n, r, .0, .4, 1.) + body(n, r, 170, .02, .3) * .5 + bp(noise(n, r), 500, 2400, 1) * env(n, .03, .05, .3) * .35 + cloth(n, r, .5, .4, .5), .03, fade=.3)
def tug13(i): r = rng('tug13', i); n = N(1.); return fin13(cloth(n, r, .0, .4, 1.2) + sum(plas(n, r, .05 + .13 * k, 700, .5) for k in range(3)), .05, fade=.2)
def lose13(i=0): r = rng('lose13'); n = N(1.2); return fin13(cloth(n, r, .0, .3, 1.) + scrape(n, 800, 3400, r, .15, .3, 40) * .4, .05, fade=.3)
def clear13(i=0): r = rng('clear13'); n = N(2.4); return fin13(clack(n, 2400, r, .0, .005, 7) * .8 + chime(n, 72, .06, .35) * .4 + chime(n, 67, .3, .6) * .4, .06, 'works', fade=.8)
def lay13(i=0): r = rng('lay13'); n = N(2.4); return fin13(cloth(n, r, .0, .8, .9) + clack(n, 620, r, .9, .03, 11) + clack(n, 1400, r, .95, .015, 8) * .6 + body(n, r, 110, .04, .9) + plas(n, r, .9, 700, .6) + clack(n, 700, r, 1.12, .02, 9) * .4, .14, fade=.7)
def hold13(k, i=0):
    r = rng('hold13', k); n = N(2.4)
    if k == 'destroy': return fin13(rust(n, r, .0, 1.6, (140, 620), (8, 18), .8) + clack(n, 380, r, .05, .05, 11) * .7, .12, fade=.7)
    if k == 'control': return fin13(rust(n, r, .1, .6, (300, 900), (14, 30), .4) + cloth(n, r, .0, .9, .9) + servo(n, r, 150, .3, 1.2, .1, .4) * .35, .1, fade=.6)
    return fin13(scrape(n, 900, 4200, r, .0, .7, 40) * .4 + clack(n, 2200, r, .5, .008, 7) * .6 + clack(n, 1700, r, .8, .01, 8) * .5 + hum_(n, 120, ((1, .1), (2, .12)), r)[:n] * env(n, .6, 1.), .08, fade=.6)
def letgo13(i=0): r = rng('letgo13'); n = N(1.3); return fin13(clack(n, 460, r, .0, .04, 10) * .8 + body(n, r, 88, .05) + cloth(n, r, .0, .4, .6), .12, fade=.5)
def handle13(i=0):
    """it goes over, and eleven hundred relays hear about it"""
    r = rng('handle13'); n = N(7.); return fin13(rust(n, r, .0, .7, (120, 560), (9, 20), .9) + clack(n, 210, r, .72, .14, 14) * 1.4 + body(n, r, 38, .3, .72) * 2.4 + sum(clack(n, r.uniform(260, 1200), r, x, .03, 9) * r.uniform(.1, .5) for x in 1. + 4.4 * r.random(60) ** 1.4) + servo(n, r, 74, .8, 5., .1, .3) * np.linspace(1, .1, n) * .7, .2, fade=1.6)
def out13(i): r = rng('out13', i); n = N(2.6); return fin13(clack(n, 240 - 20 * i, r, .0, .12, 13) * 1.2 + body(n, r, 45, .2) * 1.6 + zap(n, r, .02, .2, 700) * .4 + servo(n, r, 240, .0, 1.4, .02, .3) * np.linspace(1, 0, n) * .3, .22, fade=.8)
def sit13(i=0): r = rng('sit13'); n = N(4.); return fin13(cloth(n, r, .0, .8, 1.) + rust(n, r, .4, .5, (260, 700), (12, 24), .4) + body(n, r, 90, .05, .6) + clack(n, 1200, r, 1.4, .02, 9) * .6 + servo(n, r, 200, 1.4, 1.5, .2, .5) * .4 + chime(n, 55, 2.4, .8) * .4, .14, fade=1.2)
def order13(i):
    """somewhere a long way off, something is done at once"""
    r = rng('order13', i); n = N(4.6); y = sum(clack(n, 300 + 40 * k, r, .2 + .13 * k, .05, 10) * .6 ** (k * .3) for k in range(12)) if i == 0 else sum(body(n, r, 80, .04, .2 + .28 * k) + clack(n, 420, r, .2 + .28 * k, .04, 9) * .5 for k in range(9)) if i == 1 else sum(chime(n, 79, .3 + .9 * k, .4) * .5 * .7 ** k for k in range(4)); return fin13(lp(y, 2600, 1) + chime(n, 55 + (0, 5, 7)[i], .0, 1.2) * .3, .4, fade=1.6)
def cable13(i=0): r = rng('cable13'); n = N(3.4); return fin13(scrape(n, 900, 4000, r, .0, .5, 40) * .4 + clack(n, 1500, r, .8, .012, 9) * .9 + body(n, r, 140, .03, .8) * .7 + clack(n, 2300, r, 1.0, .006, 7) * .6 + chime(n, 67, 1.3, .5) * .3 + chime(n, 75, 1.6, .5) * .28 + chime(n, 74, 1.9, .7) * .28, .12, fade=1.)
def flap13(i=0): r = rng('flap13'); n = N(2.6); return fin13(rust(n, r, .0, .4, (600, 1900), (20, 44), .5) + clack(n, 900, r, .42, .03, 10) + body(n, r, 150, .03, .42) * .7 + (bp(noise(n, r), 1500, 7000, 1) * env(n, .2, .5, .7)) * .5, .14, fade=.7)
def page13(i): r = rng('page13', i); n = N(1.7); t = T(n); e = clfo(n, range(8, 40, 5), r, 0, 1) ** 3 * np.sin(np.pi * np.clip(t / (n / SR), 0, 1)) ** .6; return fin13(bp(noise(n, r), 1400, 8000, 1) * e * 1.4 + sum(clack(n, r.uniform(2000, 5200), r, r.uniform(.1, 1.4), .003, 6) * r.uniform(.1, .5) for _ in range(9)), .05, fade=.3)
def bird13(i): r = rng('bird13', i); n = N(1.9); y = np.zeros(n); return fin13(y + at_(peep(r, 2900, 4300), n, .02) + at_(peep(r, 2900, 4300), n, .9) * .7, .22, fade=.5)
def match13(i=0): r = rng('match13'); n = N(3.); t = T(n); return fin13(scrape(n, 1800, 7000, r, .02, .12, 90) * .8 + bp(noise(n, r), 1200, 9000, 1) * env(n, .02, .18, .14) * 1.6 + bp(noise(n, r), 200, 1600, 1) * env(n, .08, .9, .2) * .5 * (.7 + .3 * np.sin(2 * np.pi * 9 * t)), .03, 'crag', fade=.8)
def btnwake13(i=0): r = rng('btnwake13'); n = N(3.6); return fin13(chime(n, 79, .1, .12) * .25 + servo(n, r, 380, .5, .3, .3, .5) * .3 + servo(n, r, 460, 1.4, .3, .3, .5) * .35 + clack(n, 2600, r, 1.9, .004, 7) * .4 + chime(n, 79, 2.4, .25) * .4 + chime(n, 86, 2.62, .4) * .4, .10, 'works', fade=.8)
def deskchip(i): r = rng('dust13', i); n = N(1.4); return fin13(sum(clack(n, r.uniform(1500, 4200), r, r.uniform(0, 1.), .005, 6) * r.uniform(.1, .6) for _ in range(10)), .2, fade=.4)
# ================================================================ bells, or none
def bell_(f, sec, r, tau=2.6, g=1.): n = N(sec); return modal(n, [f * .5, f, f * 1.19, f * 1.5, f * 2., f * 2.74, f * 3.76], [tau * 1.3, tau, tau * .7, tau * .5, tau * .45, tau * .22, tau * .12], [.35, .8, .5, .35, .6, .25, .12], r) * g
def bells13(k):
    """0: hand bells, a street at a time, to say that the water is on. 2: one, very quietly, as if it had asked. 3: a tower with four, on a Sunday, and somebody new on the third rope"""
    r = rng('bells13', k); n = N((14, 0, 9, 24)[k]); o = np.zeros((n + N(5), 2))
    if k == 0: [cadd(o, pan(lp(bell_(f * r.uniform(.99, 1.01), 1.6, r, .5), 3600, 1), p), N(a + .24 * j + r.uniform(-.03, .03)), g * (.85 + .15 * (j % 2))) for a, f, p, g, c in ((.2, 1180, -.5, .6, 8), (3.8, 1390, .7, .34, 10), (8., 1050, -.1, .22, 9)) for j in range(c)]
    if k == 2: [cadd(o, pan(bell_(f, 4.4, r, 1.6), .3), N(a), .4) for a, f in ((.6, HZ(67)), (2., HZ(74)))]
    if k == 3: [cadd(o, pan(lp(bell_(HZ(m), 4.6, r, 2.), 3400, 1), .2), N(a + (r.uniform(.05, .22) if m == 72 else r.uniform(-.02, .02))), .4) for a, m in zip(np.arange(.3, 21, .52), (77, 74, 72, 69) * 11)]
    return finish(norm(clip(norm(o + conv(o, room13('street'))[:len(o)] * .5, 1.02))), 3.) * .85
def red13(i=0): n = N(1.4); r = rng('red13'); return fin13(lp(chime(n, 43, .0, .5, 0, .03), 500, 1) * .8 + lp(clack(n, 500, r, .0, .02, 8), 700, 1) * .3, .3, fade=.5)      # through a great deal of water
def fall13(i=0):
    """8 s: down"""
    r = rng('fall13'); n = N(8.5); return finish(norm(wide(n, r, lambda f: ((f > 40) & (f < 900)).astype(float))[:n] * (np.clip(T(n) / 1.6, 0, 1) * np.exp(-np.clip(T(n) - 2., 0, None) / 2.4))[:, None]), 3.) * .85
def tail13(gun, kind, i=0): src = (carbine if gun == 'c' else shotgun)(i); L = dict(way=1.8, white=3.6, open=1.4)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room13(kind if kind != 'open' else 'crag', 7 + i)).mean(1), n); return finish(norm(clip(norm(y, 1.05))), min(1.4, L * .5)) * .95
