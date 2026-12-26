"""Chapter 14, everything that is not a voice or a tune. It has just stopped raining and it is warm, and everybody is on the way home.
eve    a wide avenue between tall fronts, wet
foyer  a lobby with a stone floor, washed every night
cab    a small wooden box on a rope
flat   three rooms with rugs in them"""
from white13 import *; from score import swell
R14 = {}; C14DIR = V1.VDIR + '/c14'
def room14(kind, seed=0):
    if (kind, seed) in R14: return R14[kind, seed]
    o = []
    for c in range(2):
        r = rng('eve-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'eve': y = .08 * diffuse(1.9, (1.2, 1.3, 1.2, 1., .75, .45, .22), r, .04) + taps(1.9, [(j(.053), .24, 4600), (j(.108), .18, 3800), (j(.17), .10, 3000)], r)
        if kind == 'foyer': y = .30 * diffuse(1.7, (1.2, 1.3, 1.35, 1.25, 1., .7, .4), r, .010) + taps(1.7, [(j(.018), .36, 6000), (j(.034), .3, 5200), (j(.062), .18, 4400)], r)
        if kind == 'cab': y = .30 * diffuse(.35, (.25, .26, .24, .2, .16, .12, .08), r, .003) + taps(.35, [(j(.009), .44, 4600), (j(.012), .36, 4200)], r)
        if kind == 'flat': y = .24 * diffuse(.6, (.5, .5, .42, .34, .26, .2, .12), r, .005) + taps(.6, [(j(.011), .36, 4200), (j(.022), .26, 3600)], r)
        o.append(finish(hp(y, 45), .06))
    y = np.stack(o, 1); R14[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R14[kind, seed]
def fin14(x, g=.10, kind='flat', pk=.92, fade=.05, drive=1.04): w = conv(x, room14(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def raw14(k): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{C14DIR}/{k}.flac', '-af', 'aresample=48000:filter_size=64', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
def far_(y, d=2600): return lp(y, d, 1)      # the same thing, a street away
# ================================================================ small things that a street is made of
def heel(r, hard=.6, wet=.5, n=None): n = n or N(.34); return body(n, r, r.uniform(92, 128), .018, .003) * .55 + clack(n, r.uniform(900, 1700), r, .003, .008, 7) * .45 * hard + scrape(n, 1200, 4600, r, .02, .06, 60) * .12 + bp(noise(n, r), 2200, 7600, 1) * env(n, .003, .022, .006) * .5 * wet + bubbles(n, int(6 * wet) + 1, r, .01, .09, (1400, 5200), .16 * wet, (.0012, .004), .05)
def walker(n, r, near=1.):      # somebody goes by, from one side to the other, at their own pace
    o = np.zeros((n, 2)); per = r.uniform(.48, .62); k = int(r.integers(9, 17)); a = r.uniform(0, n / SR); p0 = r.choice([-1, 1]) * r.uniform(.5, .95); h, w = r.uniform(.2, 1.), r.uniform(.2, .8); m = r.uniform(.35, 1.) * near; fc = 2200 + 4800 * m
    for i in range(k): u = i / (k - 1); cadd(o, pan(far_(heel(r, h, w), fc), p0 * (1 - 2 * u)), int((a + i * per + r.uniform(-.012, .012)) * SR) % n, m * (.35 + .65 * np.sin(np.pi * u) ** 2) * r.uniform(.8, 1.1))
    return o
def leaves(n, r, g=1.): return (wide(n, r, cbp(1800, 7800, 1)) * (clfo(n, (2, 3, 5, 7), r, .05, 1) ** 1.8)[:, None] * .20 + wide(n, r, cbp(700, 2400, 1)) * (clfo(n, (2, 3, 5), r, .1, 1) ** 1.5)[:, None] * .12) * g
def laugh(r, f=210):      # nobody you know, a long way off, and it is a good one
    n = N(1.9); y = np.zeros(n); k = int(r.integers(4, 7)); f0 = f * r.uniform(.8, 1.35)
    for i in range(k):
        m = N(.15); t = T(m); p = 2 * np.pi * np.cumsum(f0 * (1.35 - .09 * i) * (1 + .12 * np.sin(np.pi * t / .15))) / SR; s = (np.sin(p) + .6 * np.sin(2 * p) + .45 * np.sin(3 * p) + .3 * np.sin(4 * p) + .2 * np.sin(5 * p)) * np.sin(np.pi * np.arange(m) / m) ** .8 + bp(noise(m, r), 900, 3800, 1) * env(m, .004, .03) * .5
        a = N(.08 + .19 * i * r.uniform(.94, 1.06)); y[a:a + m] += peak(peak(s, 760, 7, 2), 1250, 6, 2) * (1 - .11 * i)
    return lp(y, 3000, 1) * .4
def cup(r): n = N(.7); f = r.uniform(2300, 4200); return modal(n, [f, f * 1.62, f * 2.31], [.10, .05, .03], [1, .5, .3], r, .002) * .5 + clack(n, 1700, r, .003, .006, 6) * .4
def bike(r): n = N(1.5); return sum(modal(n, [2310, 3480, 5120], [.34, .18, .08], [1, .5, .3], r, .01 + a) * g for a, g in ((0, .7), (.07, .5), (.14, .8), (.21, .5), (.28, .6)))
def swift(r):      # very high up, two or three of them, chasing
    n = N(r.uniform(.5, .9)); t = T(n); f = 5200 * r.uniform(.9, 1.1) * (1 + .10 * np.sin(np.pi * t / t[-1])); y = np.sin(2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 47 * t))) / SR); return y * np.sin(np.pi * np.arange(n) / n) ** .7 * (.55 + .45 * np.sin(2 * np.pi * 23 * t))
# ================================================================ places (stereo loops)
def b_eve14():
    """30 s: ten to six. People talking on the other side of the grass, limes, swifts, and a city that is pleased with itself"""
    r = rng('b_eve14'); n = N(30); W = lambda f, c, g=(.1, .5): lots(n, r, f, c, g)
    return bed_(low11(n, r, 120, .7) + wide(n, r, cbp(130, 620, 1)) * .16 + leaves(n, r, 1.1) + W(lambda: murmur(r, 120), 34) + W(lambda: murmur(r, 205) * .9, 34) + W(lambda: far_(laugh(r)) * .9, 6, (.15, .4)) + W(lambda: far_(laugh(r, 330)) * .8, 4, (.12, .3)) + W(lambda: far_(swift(r), 7000) * .10, 12, (.1, .5)) + W(lambda: peep(r, 2300, 4200) * .16, 14) + W(lambda: far_(cup(r), 3600) * .35, 10) + W(lambda: far_(bike(r), 4200) * .3, 1, (.3, .4)))
def b_walk14():
    """28 s: everybody's feet, and the paving is still wet"""
    r = rng('b_walk14'); n = N(28); return bed_(sum(walker(n, r) for _ in range(20)) + wide(n, r, cbp(2600, 7000, 1)) * .012)
def b_wet14():
    """24 s: the last of the rain, going down a drain and off the leaves"""
    r = rng('b_wet14'); n = N(24); return bed_(lots(n, r, lambda: drops(N(.5), 3, r, .02, .3, .5), 70, (.05, .4)) + leaves(n, r, .6))
def b_foyer14():
    """24 s: a stone room with the doors open, a clock on the wall, and somebody's radio two floors up"""
    r = rng('b_foyer14'); n = N(24); o = low11(n, r, 130, .6) + wide(n, r, cbp(150, 700, 1)) * .20 + lots(n, r, lambda: far_(murmur(r, 160), 700) * .5, 10) + lots(n, r, lambda: far_(heel(r, .8, 0), 1500) * .3, 14)
    for k in range(24): cadd(o, pan(clack(N(.2), 1250 if k % 2 else 1450, r, 0, .007, 7), -.4), int(k * n / 24), .07)
    return bed_(o + cconv(o, room14('foyer')) * .3)
def b_cab14():
    """16 s: a small fan, and a lamp"""
    r = rng('b_cab14'); n = N(16); return bed_(wide(n, r, cbp(180, 900, 1)) * .3 + low11(n, r, 150, .4) + st(hum_(n, 100, ((1, .05), (2, .025)), r)))
def b_flat14():
    """28 s: his own rooms with the window open a hand's breadth. A refrigerator, the street, seven floors of other people's suppers"""
    r = rng('b_flat14'); n = N(28); return bed_(low11(n, r, 120, .7) + st(hum_(n, 60, ((1, .08), (2, .06), (3, .015)), r)) + wide(n, r, cbp(200, 900, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] * .16 + leaves(n, r, .25) + lots(n, r, lambda: far_(murmur(r, 170), 900) * .5, 14) + lots(n, r, lambda: far_(laugh(r), 1100) * .5, 3, (.2, .4)) + lots(n, r, lambda: far_(cup(r), 1800) * .3, 7) + lots(n, r, lambda: far_(peep(r, 2300, 3800), 3000) * .10, 7))
def b_late14():
    """28 s: the same, later. Most of them have gone in"""
    r = rng('b_late14'); n = N(28); return bed_(low11(n, r, 110, .8) + st(hum_(n, 60, ((1, .08), (2, .06), (3, .015)), r)) + wide(n, r, cbp(200, 800, 1)) * clfo(n, (1, 2, 3), r, .4, 1)[:, None] * .14 + leaves(n, r, .35) + lots(n, r, lambda: far_(murmur(r, 140), 700) * .4, 3) + lots(n, r, lambda: far_(heel(r, .8, .3), 1600) * .3, 9))
def b_vent14():
    """20 s: the building, breathing. You would only notice if it stopped"""
    r = rng('b_vent14'); n = N(20); return bed_(st(hum_(n, 58, ((1, .16), (2, .13), (3, .05), (4, .03)), r)) + wide(n, r, cbp(140, 760, 1)) * clfo(n, (1, 2, 3), r, .85, 1)[:, None] * .42 + wide(n, r, cbp(900, 2600, 1)) * .05)
def b_three14():
    """30 s: twelve minutes past three. One set of feet, streets away, and leaves"""
    r = rng('b_three14'); n = N(30); o = low11(n, r, 100, .9) + wide(n, r, cbp(160, 700, 1)) * clfo(n, (1, 2, 3), r, .4, 1)[:, None] * .14 + leaves(n, r, .5); a = 6.
    for k in range(20): cadd(o, pan(far_(heel(r, .9, .2), 1300), .7 - .05 * k), N(a + .58 * k + r.uniform(-.015, .015)), .22 * np.sin(np.pi * (k + 1) / 21))
    return bed_(o)
# ================================================================ mono loops
def nine14():
    """8 s: the number nine, rolling: rails, a motor that sings a little, and wet under it"""
    n = N(8); r = rng('nine14'); g = clfo(n, (2, 3, 5), r, .8, 1); y = bp_(noise(n, r), 60, 420) * 1.1 * g + bp_(noise(n, r), 1600, 5200) * .10 * g + hum_(n, 146, ((1, .22), (2, .14), (3, .07), (5, .03)), r, .001) + hum_(n, 219, ((1, .06),), r)
    for k in range(5): a = N(.4 + 1.6 * k); [y.__setitem__(slice(a + N(d), a + N(d) + N(.3)), y[a + N(d):a + N(d) + N(.3)] + (body(N(.3), r, 88, .03) * .7 + clack(N(.3), 620, r, 0, .012, 8) * .35) * q) for d, q in ((0, 1.), (.13, .8))]
    return norm(y, .8)
def idle14():
    """8 s: the same, standing at the crossing and in no hurry"""
    n = N(8); r = rng('idle14'); return norm(hum_(n, 100, ((1, .3), (2, .22), (3, .06), (4, .04)), r) + bp_(noise(n, r), 180, 900) * .22, .8)
def cafe14():
    """16 s: a counter with the window up: cups, a till drawer, a coffee machine clearing its throat"""
    n = N(16); r = rng('cafe14'); y = np.zeros(n + N(3)); P = lambda s, a, g=1.: y.__setitem__(slice(N(a), N(a) + len(s)), y[N(a):N(a) + len(s)] + s * g)
    for _ in range(20): P(cup(r), r.uniform(0, 15.6), r.uniform(.15, .6))
    for _ in range(16): P(murmur(r, r.choice([130, 190, 230])), r.uniform(0, 15), r.uniform(.5, 1.))
    P(bp(noise(N(1.9), r), 1800, 6800, 1) * swell(N(1.9), .3, .9), 4.2, .5); P(clack(N(.5), 700, r, .0, .02, 9) + chime(N(.5), 98, .05, .1) * .2, 9.6, .5); P(laugh(r, 250), 11.8, .9); y[:N(3)] += y[n:]; return norm(y[:n] + bp_(noise(n, r), 200, 1200) * .05, .8)
def tap14():
    """6 s: warm water in a sink, and a plate being turned round in it"""
    n = N(6); r = rng('tap14'); g = clfo(n, (3, 5, 8), r, .7, 1); return norm(bp_(noise(n, r), 900, 5200) * .45 * g + bp_(noise(n, r), 220, 900) * .5 * g + fallmono(n, r, lambda: bubbles(N(.05), 2, r, .0, .03, (700, 2600), .7, (.002, .006), .1), 40) * .6, .8)
def rope14():
    """8 s: a lift going up, from inside: a rope, a good motor a long way above"""
    n = N(8); r = rng('rope14'); return norm(hum_(n, 74, ((1, .3), (2, .28), (3, .12), (4, .10), (6, .04)), r, .001) + bp_(noise(n, r), 90, 520) * .6 * clfo(n, (2, 3), r, .85, 1) + fallmono(n, r, lambda: body(N(.12), r, 130, .015) * .6 + clack(N(.12), 900, r, 0, .006, 6) * .2, 3) * .4, .8)
def desk14():
    """12 s: where she is: a warm machine under a desk, rain that has not got to us yet"""
    n = N(12); r = rng('desk14'); return norm(bp_(noise(n, r), 240, 1500) * .3 + hum_(n, 120, ((1, .08), (2, .05)), r) + bp_(noise(n, r), 2200, 6000) * .12 * clfo(n, (2, 3, 5), r, .4, 1) + fallmono(n, r, lambda: clack(N(.03), r.uniform(2600, 5200), r, 0, .002, 5) * .3, 22) * .5, .8)
# ================================================================ feet
def step14(kind, i):
    r = rng('step14', kind, i); n = N(.5)
    if kind == 'wet': return fin14(body(n, r, 102, .022, .003) * .8 + clack(n, 1100, r, .003, .010, 7) * .45 + bp(noise(n, r), 1800, 7000, 1) * env(n, .004, .03, .006) * .55 + scrape(n, 1100, 4200, r, .03, .07, 50) * .16 + bubbles(n, 7, r, .01, .12, (1200, 4800), .22, (.0014, .005), .05), .10, 'eve', fade=.1)
    if kind == 'grass': return fin14(body(n, r, 84, .03, .003) * .7 + bp(noise(n, r), 900, 5200, 1) * env(n, .014, .05, .004) * .55 + grains(n, 14, r, .01, .14, (1800, 5600), .003, 1.) * .3, .05, 'eve', fade=.1)
    if kind == 'foyer': return fin14(body(n, r, 112, .018, .003) * .7 + clack(n, 1350, r, .003, .010, 8) * .7 + scrape(n, 1600, 5200, r, .03, .04, 70) * .10, .16, 'foyer', fade=.14)
    if kind == 'late': return fin14(body(n, r, 96, .022, .004) * .8 + bp(noise(n, r), 500, 2600, 1) * env(n, .006, .03, .004) * .35 + clack(n, 900, r, .02, .006, 6) * .16, .20, 'foyer', fade=.14)      # shoes, no socks, not wishing to wake anybody
    return fin14(body(n, r, 86, .03, .003) * 1. + clack(n, 420, r, .003, .02, 8) * .18 + cloth(n, r, .0, .12, .25) + (rust(n, r, .04, .10, (300, 760), (14, 26), .15) if i % 3 == 2 else 0), .10, 'flat', fade=.1)
# ================================================================ the crossing and the avenue
def tbell14(i): r = rng('tbell14', i); n = N(2.2); return fin14(sum(modal(n, [1046, 1568, 2489, 3730], [.42, .30, .14, .07], [1, .55, .3, .15], r, a) * g for a, g in ((.0, .9), (.26, .7))[:2 - i % 2]) + clack(n, 2400, r, 0, .004, 6) * .2, .30, 'eve', fade=.7)
def tstop14(i=0): r = rng('tstop14'); n = N(3.); t = T(n); f = 1240 * (1 - .10 * t / 1.6); return fin14(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.clip(t / 1.6, 0, 1)) ** 2 * .10 + bp(noise(n, r), 400, 2200, 1) * np.sin(np.pi * np.clip(t / 1.7, 0, 1)) * .30 + bp(noise(n, r), 1600, 6000, 1) * env(n, .03, .22, 1.75) * .55 + body(n, r, 70, .06, 1.7) * .7, .22, 'eve', fade=.6)
def tgo14(i=0): r = rng('tgo14'); n = N(3.2); return fin14(bp(noise(n, r), 1400, 5200, 1) * env(n, .01, .12, .05) * .5 + clack(n, 480, r, .3, .03, 10) * .5 + servo(n, r, 146, .4, 2.6, .1, .5) * np.linspace(.2, 1, n) * .6 + body(n, r, 76, .05, .32) * .6, .22, 'eve', fade=1.2)
def hush14(i=0): r = rng('hush14'); n = N(1.7); return fin14(servo(n, r, 520, .0, .42, .08, .6) * .34 + clack(n, 2100, r, .46, .006, 7) * .55 + modal(n, [1420, 2610], [.03, .02], [.5, .3], r, .46) + servo(n, r, 480, 1.1, .36, .08, .6) * .22, .16, 'eve', fade=.3)      # one finger, to where a mouth would be
def kick14(i): r = rng('kick14', i); n = N(.8); t = T(n); return fin14(body(n, r, 150, .04, .004) * 1.2 + np.sin(2 * np.pi * np.cumsum(330 * (1 + .3 * np.exp(-t / .01))) / SR) * np.exp(-t / .05) * .5 + bp(noise(n, r), 900, 4200, 1) * env(n, .001, .014, .003) * .7 + cloth(n, r, .0, .12, .4), .12, 'eve', fade=.2)
def bounce14(i): r = rng('bounce14', i); n = N(.6); t = T(n); f = 280 * r.uniform(.94, 1.06); return fin14(np.sin(2 * np.pi * np.cumsum(f * (1 + .4 * np.exp(-t / .008))) / SR) * np.exp(-t / .045) * .8 + body(n, r, 130, .025) * .6 + bp(noise(n, r), 1800, 6000, 1) * env(n, .002, .02) * .4, .12, 'eve', fade=.2)
def car14(i=0): r = rng('car14'); n = N(1.9); return fin14(cloth(n, r, .0, .3, .5) + body(n, r, 190, .03, .30) * .5 + modal(n, [212, 388, 571, 804], [.09, .06, .05, .03], [.6, .4, .25, .12], r, .30) * .6 + scrape(n, 900, 3600, r, .42, .7, 26) * .16, .10, 'eve', fade=.4)      # a warm bonnet, and fourteen coats of wax
def tree14(i=0): r = rng('tree14'); n = N(3.4); lf = bp(noise(n, r), 1700, 7600, 1); return fin14(lf * (env(n, .06, .3) + .8 * env(n, .08, .5, 1.5)) * .5 + sum(rust(n, r, a, .22, (500, 1500), (30, 60), .3) + cloth(n, r, a, .3, .8) for a in (.3, .85)) + servo(n, r, 460, .2, .5, .1, .5) * .22 + servo(n, r, 520, .95, .4, .1, .5) * .22 + clack(n, 900, r, 1.5, .02, 9) * .4 + body(n, r, 150, .03, 1.5) * .4, .12, 'eve', fade=.8)
def cake14(k, i=0):
    r = rng('cake14', k); n = N(1.8); card = lambda a, g=1.: (bp(noise(n, r), 320, 1900, 1) * env(n, .012, .05, a) * .7 + body(n, r, 176, .03, a) * .5 + clack(n, 700, r, a, .008, 6) * .16) * g
    if k == 'give': return fin14(card(.08) + cloth(n, r, .0, .5, .7) + card(.42, .7) + servo(n, r, 430, .35, .45, .1, .5) * .22, .08, 'eve', fade=.4)
    if k == 'take': return fin14(servo(n, r, 460, .0, .4, .1, .5) * .22 + card(.36) + card(.52, .5) + cloth(n, r, .4, .5, .7), .14, 'foyer', fade=.4)
    return fin14(card(.05, .6) + body(n, r, 128, .05, .22) * .9 + card(.22, .9) + clack(n, 480, r, .22, .02, 9) * .3 + scrape(n, 1800, 6200, r, .62, .5, 34) * .22 + cloth(n, r, .6, .6, .5), .10, fade=.4)      # down, and a ribbon
# ================================================================ doors, and between four and five
def door14(k, up, i=0):
    r = rng('door14', k, up); n = N(2.4)
    if k == 'glass': return fin14(servo(n, r, 210, .0, 1.2, .08, .4) * .28 + bp(noise(n, r), 300, 2200, 1) * np.sin(np.pi * np.clip(T(n) / 1.25, 0, 1)) * .24 + body(n, r, 92, .05, 1.22) * .5 + clack(n, 700, r, 1.22, .02, 8) * .25, .16, 'foyer', fade=.6)
    if k == 'lift': return fin14(servo(n, r, 170, .0, 1., .06, .4) * .30 + bp(noise(n, r), 260, 1900, 1) * np.sin(np.pi * np.clip(T(n) / 1.05, 0, 1)) * .30 + body(n, r, 74 if not up else 90, .06, 1.02) * .9 + clack(n, 420, r, 1.02, .03, 10) * (.3 if up else .5), .16, 'foyer', fade=.6)
    if up: return fin14(clack(n, 2600, r, .02, .006, 8) * .4 + clack(n, 1500, r, .22, .02, 9) * .8 + body(n, r, 170, .02, .22) * .5 + rust(n, r, .42, .5, (260, 620), (10, 18), .22) + bp(noise(n, r), 200, 1100, 1) * env(n, .12, .22, .45) * .2, .12, fade=.5)
    return fin14(bp(noise(n, r), 200, 1100, 1) * env(n, .2, .14, .1) * .25 + body(n, r, 92, .06, .52) * 1.2 + clack(n, 640, r, .53, .03, 10) * .6 + clack(n, 1800, r, .56, .01, 7) * .4, .14, fade=.5)
def lgo14(i=0): r = rng('lgo14'); n = N(2.4); return fin14(clack(n, 340, r, .05, .05, 11) * .4 + body(n, r, 62, .10, .06) * 1. + servo(n, r, 74, .1, 2.2, .06, .4) * np.linspace(.2, 1, n) * .6, .18, 'cab', fade=1.)
def lstop14(soft, i=0):
    r = rng('lstop14', soft); n = N(2.6)
    if soft: return fin14(servo(n, r, 74, .0, .9, .06, .4) * np.linspace(1, 0, n) * .5 + body(n, r, 66, .08, .8) * .7 + clack(n, 380, r, .82, .03, 9) * .3, .18, 'cab', fade=.8)
    return fin14(clack(n, 300, r, .0, .06, 12) * .8 + body(n, r, 54, .14) * 1.6 + rust(n, r, .10, .5, (140, 480), (8, 16), .4) + body(n, r, 60, .10, .46) * .6 + sum(clack(n, 520, r, a, .02, 8) * g for a, g in ((.5, .3), (.82, .18), (1.1, .1))), .2, 'cab', fade=.9)      # between four and five. It is nothing. It is the gate switch
def lbell14(i=0): n = N(2.2); r = rng('lbell14'); return fin14(modal(n, [1318.5, 2637, 3955], [.55, .28, .1], [1, .35, .15], r, .01) + modal(n, [1046.5, 2093, 3140], [.7, .34, .12], [.8, .3, .12], r, .34), .20, 'foyer', fade=.8)
# ================================================================ at home
def ring14(i=0): n = N(3.2); return fin14(sum(chime(n, m, a, .26) * .42 for b in (0, 1.4) for a, m in ((b, 77), (b + .17, 81), (b + .34, 84))), .16, fade=.6)
def con14(up, i=0): n = N(1.4 if up else 1.6); r = rng('con14', up); q = ((.0, 81), (.12, 84)) if up else ((.0, 81), (.16, 77)); return fin14(sum(chime(n, m, a, .22) * .4 for a, m in q) + bp(noise(n, r), 500, 2600, 1) * env(n, .02, .10) * .10, .12, fade=.5)
def bar14(k, i=0):
    if k == 'on': n = N(1.8); return [fin14(sum(chime(n, m, a, .34) * .4 for a, m in q), .14, fade=.6) * (.8 + .1 * j) for j, q in enumerate((((0, 72), (.22, 79)), ((0, 72), (.22, 79), (.44, 76)), ((0, 72), (.22, 79), (.44, 76), (.66, 84))))]      # it is only being helpful, and it asks a little more fully each time
    if k == 'off': n = N(1.1); return [fin14(chime(n, 79, .0, .12) * .3 + chime(n, 72, .10, .2) * .35, .1, fade=.4)]
    n = N(2.8); return [fin14(sum(chime(n, m, .13 * j, .5) * .34 for j, m in enumerate((72, 76, 79, 84))), .16, fade=1.2)]
def plate14(i=0): r = rng('plate14'); n = N(2.); return fin14(drops(n, 9, r, .0, .5, .3) + modal(n, [1180, 2260, 3510, 4700], [.12, .08, .05, .03], [.7, .5, .3, .2], r, .46) * .8 + clack(n, 1500, r, .46, .01, 7) * .3 + modal(n, [1190, 2280], [.05, .03], [.3, .2], r, .60) + cloth(n, r, .9, .6, .6), .10, fade=.5)
def wheel14(i=0): r = rng('wheel14'); n = N(2.6); return fin14(sum(clack(n, f, r, a, .004, 6) * g for a, f, g in ((.05, 3600, .3), (.35, 4100, .3), (.62, 3300, .5))) + modal(n, [3150, 4870], [.09, .05], [.5, .3], r, .62) + sum(clack(n, 2900 + 160 * (k % 2), r, .95 + .11 * k, .004, 6) * .32 for k in range(7)) + clack(n, 1700, r, 1.8, .012, 8) * .5, .06, fade=.4)      # in it goes. It turns, and then it does not
def light14(i=0): r = rng('light14'); n = N(1.6); return fin14(clack(n, 1500, r, .0, .010, 8) * .8 + body(n, r, 210, .015) * .3 + cloth(n, r, .35, .9, .8) + rust(n, r, .5, .3, (180, 420), (8, 14), .16), .10, fade=.4)
def photo14(i): r = rng('photo14', i); n = N(1.1); return fin14(clack(n, 760, r, .05, .012, 8) * .5 + scrape(n, 700, 2800, r, .08, .22, 36) * .3 + body(n, r, 180, .02, .05) * .3 + cloth(n, r, .0, .3, .4), .08, fade=.3)
def sit14(i): r = rng('sit14', i); n = N(1.5); return fin14(cloth(n, r, .0, .8, 1.) + body(n, r, 92, .05, .5) * .8 + rust(n, r, .5, .35, (240, 620), (9, 18), .25), .10, fade=.4)
# ================================================================ twelve minutes past three
def press14(i=0): r = rng('press14'); n = N(.5); return fin14(clack(n, 2400, r, .0, .004, 6) * .5 + body(n, r, 240, .010) * .4 + cloth(n, r, .0, .15, .25), .04, 'foyer', fade=.15)
def red14(i=0):
    """under a second, and very low"""
    n = N(.95); t = T(n); y = (np.sin(2 * np.pi * 41 * t) + .6 * np.sin(2 * np.pi * 61.5 * t) + .28 * np.sin(2 * np.pi * 82 * t + .4)) * np.sin(np.pi * np.clip(t / .95, 0, 1)) ** 1.6; return finish(norm(sat(y, 1.2)), .06) * .9
# ================================================================ now and then
def bike14(i): r = rng('bike14', i); n = N(2.6); t = T(n); tick = sum(clack(n, 2600, r, .5 + .055 * k * (1 + .012 * k), .003, 6) * .18 * np.exp(-k / 14) for k in range(26)); return fin14(at_(bike(r), n, .0) * .8 + tick, .24, 'eve', fade=.5)
def laugh14(i): r = rng('laugh14', i); n = N(2.1); return fin14(at_(laugh(r, (150, 260, 340)[i % 3]), n, .01), .34, 'eve', fade=.5)
def sash14(i=0): r = rng('sash14', i); n = N(1.6); return fin14(rust(n, r, .0, .5, (240, 700), (12, 24), .4) + body(n, r, 130, .04, .55) * .8 + clack(n, 720, r, .55, .02, 9) * .4 + modal(n, [980, 1720], [.03, .02], [.3, .2], r, .56), .26, 'eve', fade=.5)
def tread14(i): r = rng('tread14', i); n = N(.55); return fin14(body(n, r, 118, .02, .10) * .6 + clack(n, 1250, r, .10, .008, 7) * .3 + servo(n, r, 380, .0, .16, .06, .5) * .16 + bp(noise(n, r), 2000, 6500, 1) * env(n, .003, .02, .105) * .25, .10, 'eve', fade=.12)      # rubber soles, clean joints
