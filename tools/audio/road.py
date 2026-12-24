"""Chapter 5: a train of five trailers at night. The road is a drone you stop hearing until it changes; everything that matters is heard through wind and rain.
road     tyres, a diesel two trailers ahead, steel that works. It drops when the lamps go out, and then you can hear yourself
storm    rain is three sounds: on steel, on canvas, on water. Thunder is never the same twice, and far thunder is slower
train    chains, tarps, brakes that lock, a pin that comes out
truck    its own trucks are quiet: an electric fifth that comes up beside you, and then a power cell that burns white"""
from country import *; import metro as MT
C5DIR = V1.VDIR + '/c5'; R5 = {}
def room5(kind, seed=0):
    """deck: a wet road and no walls, the trailer in front of you and behind. stock: slats, straw and people. bus: a tin box with seats"""
    if (kind, seed) in R5: return R5[kind, seed]
    o = []
    for c in range(2):
        r = rng('road-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'deck': y = .12 * diffuse(1.9, (.9, .9, .8, .5, .3, .2, .1), r, .2) + taps(1.9, [(j(.009), .6, 4200), (j(.024), .34, 3400), (j(.041), .24, 2600), (j(.17), .12, 1500), (j(.42), .12, 1100), (j(.9), .07, 700)], r)
        if kind == 'stock': y = .62 * diffuse(.55, (.16, .20, .22, .20, .14, .09, .05), r, .004) + taps(.55, [(j(.005), .7, 3600), (j(.008), .6, 3000), (j(.015), .44, 2600), (j(.023), .32, 2200), (j(.036), .2, 1800)], r)
        if kind == 'bus': y = .5 * diffuse(.6, (.2, .24, .2, .13, .10, .07, .05), r, .003) + taps(.6, [(j(.0055), .7, 5200), (j(.0075), .66, 5200), (j(.0125), .5, 4400), (j(.021), .36, 3600), (j(.034), .26, 3000)], r) + modal(N(.6), [96, 143, 212], [.09, .07, .05], [.3, .2, .12], r)
        o.append(finish(hp(y, 45), .12))
    y = np.stack(o, 1); R5[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R5[kind, seed]
def fin5(x, g=.08, kind='deck', pk=.92, fade=.05, drive=1.1): w = conv(x, room5(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def loopy(o, f): return cfilt(o, f)
def seams(o, r, sec, every, g, f=74, stereo=True):
    """the joints in an interstate: two axles, da-dum, always at the same distance"""
    for k in range(int(sec / every)):
        for q, a in ((0, 1.), (.115, .7)): m = N(.22); x = body(m, r, f * r.uniform(.96, 1.04), .028, .002) + bp(noise(m, r), 120, 900, 1) * env(m, .001, .018) * .5; cadd(o, pan(x, r.uniform(-.3, .3)) if stereo else x, N(k * every + q + r.uniform(0, .006)), g * a)
# ---------------------------------------------------------------- beds
def b_roll():
    """20 s: forty-two wheels on wet asphalt, from above"""
    n = N(20); r = rng('b roll'); o = wide(n, r, cbp(55, 240, 1)) * clfo(n, (1, 2, 3, 5), r, .75, 1)[:, None] * .9 + wide(n, r, cbp(320, 1500, 1)) * clfo(n, (2, 3, 7), r, .6, 1)[:, None] * .34 + wide(n, r, cbp(2400, 8500, 1)) * clfo(n, (1, 3, 5), r, .5, 1)[:, None] * .14
    seams(o, r, 20, 1.25, .55); t = T(n)
    for k in range(12): cadd(o, pan(creak(k % 3, 90, 300, 1.5) * .8 + pad(clack(N(.5), r.uniform(500, 1400), r, .1, .02, 7), N(1.5)) * .2, r.uniform(-.8, .8)), r.integers(n), r.uniform(.02, .07))
    return norm(o, .8)
def b_gale():
    """23 s: the wind of your own going. It does not come in gusts from a field: it leans, and it whistles in the stake pockets"""
    n = N(23); r = rng('b gale'); g = clfo(n, (1, 2, 3, 5, 9, 14), r, .35, 1); g2 = np.roll(g, N(.21)); o = np.stack([cfilt(noise(n, r), cbp(110, 700, 1)) * a ** 1.4 * .9 + cfilt(noise(n, r), cbp(700, 2600, 1)) * a ** 2 * .4 for a in (g, g2)], 1); t = T(n)
    for f, p in ((412, -.5), (618, .4), (927, .1)): w = clfo(n, (2, 3, 5, 8), r, 0, 1) ** 4; o += pan(cfilt(noise(n, r), cbp(f * .985, f * 1.015, 3)) * w * 1.5, p)
    return norm(o, .8)
def b_rain():
    """19 s: rain on five trailers. Steel rings, canvas thuds, and the road takes the rest"""
    n = N(19); r = rng('b rain'); o = wide(n, r, cbp(900, 7000, 1)) * .22 * clfo(n, (1, 2, 5), r, .75, 1)[:, None] + wide(n, r, cbp(260, 1100, 1)) * .10
    for _ in range(1500):
        k = r.uniform(); m = N(.09); f = r.uniform(900, 4200) if k < .6 else r.uniform(150, 360); x = modal(m, [f, f * 1.53, f * 2.2], [.012, .008, .005], [1, .5, .3], r, 0, .0004) if k < .6 else body(m, r, f, .014, .001) * .8 + bp(noise(m, r), 200, 1500, 1) * env(m, .0008, .010) * .6
        cadd(o, pan(x, r.uniform(-1, 1)), r.integers(n), r.uniform(.03, .26) ** 1.3)
    return norm(o, .8)
def b_lee():
    """17 s: inside, among people. The road comes up through the boards; rain on the roof; wood that has carried cattle"""
    n = N(17); r = rng('b lee'); o = wide(n, r, cbp(45, 190, 1)) * clfo(n, (1, 2, 3), r, .8, 1)[:, None] + wide(n, r, cbp(300, 1300, 1)) * .10; seams(o, r, 17, 17 / 14, .6, 62)
    for _ in range(420): m = N(.07); cadd(o, pan(body(m, r, r.uniform(240, 520), .009, .001) + bp(noise(m, r), 500, 2600, 1) * env(m, .0006, .006) * .5, r.uniform(-.9, .9)), r.integers(n), r.uniform(.02, .10))
    for k in range(22): cadd(o, pan(clack(N(.2), r.uniform(700, 1700), r, 0, .012, 6), r.uniform(-.8, .8)), r.integers(n), r.uniform(.03, .11))
    for k in range(5): cadd(o, pan(creak(k % 3, 110, 340, 1.7), r.uniform(-.7, .7)), N(3.2 * k + r.uniform(0, 1.6)), r.uniform(.05, .11))
    return norm(o + cconv(o, room5('stock')) * .2, .8)
def b_yard():
    """21 s: a freight yard, midnight. A diesel turning over somewhere forward, water running off roofs, nobody talking"""
    n = N(21); r = rng('b yard'); o = wide(n, r, cbp(60, 320, 1)) * clfo(n, (1, 2, 3), r, .6, 1)[:, None] * .5 + wide(n, r, cbp(700, 2600, 1)) * .05
    for k in range(26): cadd(o, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.04, .14))
    for k in range(4): cadd(o, pan(lp(knock(k % 2) if k % 2 else creak(k % 3, 70, 200), 1500, 1), r.uniform(-.9, .9)), r.integers(n), r.uniform(.05, .12))
    return norm(o + cconv(o, room5('deck')) * .3, .8)
def b_red():
    """22 s: after rain, before sun. Tyres that sing on a drying road, water still falling off the trees, two birds that have decided"""
    n = N(22); r = rng('b red'); o = wide(n, r, cbp(60, 260, 1)) * .55 + wide(n, r, cbp(380, 1300, 1)) * clfo(n, (1, 2, 5), r, .6, 1)[:, None] * .22; seams(o, r, 22, 22 / 16, .4)
    for a, k, i, p, g in ((3., 'robin', 0, -.8, .05), (9.4, 'thrush', 1, .8, .05), (14., 'robin', 2, .5, .035), (18.6, 'thrush', 3, -.6, .04)): cadd(o, pan(lp(bird4(k, i), 3600, 1), p), N(a), g)
    return norm(o, .8)
# ---------------------------------------------------------------- loops that stand somewhere
def diesel():
    """loop, 4 s: fourteen litres, six cylinders, thirteen hundred turns: sixty-five blows a second, and a turbo that never quite shuts up"""
    n = N(4); r = rng('diesel'); f = 65; y = np.zeros(n); q = N(1 / 65.)
    for k in range(4 * 65): m = N(.05); a = (1., .82, .95, .78, .98, .86)[k % 6] * r.uniform(.92, 1.08); cadd(y, body(m, r, (88, 96, 90, 99, 86, 94)[k % 6], .010, .0008) + bp(noise(m, r), 500, 3600, 1) * env(m, .0004, .004) * .34, int(k * SR / 65), a * .7)
    t = T(n); y = y + sum(a * np.sin(2 * np.pi * g * t + r.uniform(0, 6)) for g, a in ((32.5, .5), (65, .4), (97.5, .22), (130, .16))) + cfilt(noise(n, r), cbp(180, 1100, 1)) * .22 + sum(np.sin(2 * np.pi * g * t) * .018 for g in (2480, 3115)) * (.7 + .3 * np.sin(2 * np.pi * 1.5 * t)); return norm(sat(y, 1.4), .8)
def dragging():
    """loop, 5 s: eight locked wheels. Rubber screams, the drums grind, and it stutters every time the frame catches up with itself"""
    n = N(5); r = rng('dragging'); t = T(n); g = np.maximum(0, np.sin(2 * np.pi * 7.4 * t + 1.6 * np.sin(2 * np.pi * 1.2 * t))) ** .6; w = clfo(n, (2, 3, 5, 9), r, .4, 1)
    y = sum(a * sat(np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * clfo(n, (3, 5, 8), r, -1, 1))) / SR), 2.) for f, a in ((612, .5), (905, .32), (1388, .22))) * g * w + cfilt(noise(n, r), cbp(140, 900, 1)) * (.7 + .3 * g) * 1.1 + cfilt(noise(n, r), cbp(1800, 6500, 1)) * w * .34
    for _ in range(30): m = N(.2); cadd(y, clack(m, r.uniform(180, 600), r, 0, .02, 8), r.integers(n), r.uniform(.1, .35))
    return norm(y, .8)
def blaze():
    """loop, 5 s: a battery burning on a moving roof: it roars, it does not crackle, and the wind tears bits off it"""
    n = N(5); r = rng('blaze'); g = clfo(n, (3, 5, 9, 14, 22), r, .35, 1); y = cfilt(noise(n, r), cbp(90, 700, 1)) * g * 1.2 + cfilt(noise(n, r), cbp(1100, 6000, 1)) * g ** 2 * .5
    for _ in range(40): m = N(.12); cadd(y, zap(m, r, 0, .05, 900) * .5 + clack(m, r.uniform(700, 2400), r, 0, .008, 6) * .5, r.integers(n), r.uniform(.05, .3))
    return norm(y, .8)
SONG5 = ((69, 1), (72, 1), (74, 2), (79, 3), (77, 1), (74, 2), (72, 2), (69, 1), (72, 1), (74, 2), (72, 3), (70, 1), (67, 4), (69, 1), (72, 1), (74, 2), (79, 3), (81, 1), (79, 2), (74, 2), (77, 2), (74, 2), (72, 2), (69, 2), (67, 4), (0, 4))
def singing():
    """loop, 30.72 s: twenty-two people on benches who all know one song: a few hold it, a child is ahead of it, somebody low has only two notes. No words come through the slats"""
    B = .64; tot = 48; n = N(tot * B); r = rng('singing'); o = np.zeros(n)
    for who, (oc, vow, det, late, g) in enumerate(((0, 1., .000, .02, .8), (0, 1.06, .004, .05, .6), (-12, .9, -.003, .06, .8), (-12, .86, .005, .09, .6), (12, 1.28, .006, -.04, .5), (0, 1.1, -.006, .10, .5), (-12, .8, .000, .04, .7))):
        at = 0; f = np.zeros(n); e = np.zeros(n)
        for m, d in SONG5:
            a, b = int(at * B * SR), int((at + d) * B * SR); mm = m if who != 6 else (60 if m in (72, 79, 67, 69) else 62)
            if m: f[a:b] = HZ4(mm + (oc if who != 6 else -12)) * (1 + det); q = b - a; e[a:b] = np.minimum(1, np.arange(q) / (SR * .07)) * np.minimum(1, (q - np.arange(q)) / (SR * .10)) ** .7
            else: f[a:b] = f[a - 1]
            at += d
        f = lp(np.concatenate([np.full(4000, f[0]), f]), 9, 1)[4000:]; t = T(n); f = f * (1 + .006 * np.sin(2 * np.pi * r.uniform(4.8, 5.8) * t + r.uniform(0, 6)) + .003 * clfo(n, range(20, 60, 5), r, -1, 1)); ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1; x = lp(x, 3000, 1); v = clfo(n, range(9, 40, 4), r, 0, 1); y = np.zeros(n)
        for (fa, fb), g_, bw in (((620, 440), 1., 90), ((1080, 900), .6, 110), ((2500, 2400), .22, 190)): fa *= vow; fb *= vow; y += bp(x, fa - bw, fa + bw, 1) * v * g_ + bp(x, fb - bw, fb + bw, 1) * (1 - v) * g_
        y = (y + bp(noise(n, r), 900, 3800, 1) * .01) * e; o += np.roll(y / (np.abs(y).max() + 1e-9), N(late)) * g
    w = cconv(st(o), room5('stock')).mean(1); return norm(lp(o * .7 + w * .5, 3600, 1), .8)
# ---------------------------------------------------------------- storm
def thunder(kind, i):
    r = rng('thunder', kind, i); L = dict(near=7., mid=8., far=9.)[kind]; n = N(L); t = T(n); y = np.zeros(n)
    if kind == 'near':      # it tears first
        for a in np.sort(r.uniform(0, .30, 16)): cadd(y, bp(noise(N(.10), r), 900, 9000, 1) * env(N(.10), .0004, .012), N(a), r.uniform(.3, 1) * 1.2)
        y += friedlander(n, .012, 1.1, .20 + .05 * i) * 3. + bp(noise(n, r), 300, 5200, 1) * env(n, .001, .16, .20) * 2.6 + sat(sweep(n, 120, 30, .10) * env(n, .002, .8), 2.2) * .9
    e = np.zeros(n)
    for _ in range(dict(near=16, mid=13, far=9)[kind]): a = r.uniform(.1, L * .55) ** (1. if kind != 'near' else 1.1); d = r.uniform(.25, .9); e += np.clip((t - a) / .06, 0, 1) * np.exp(-np.maximum(0, t - a) / d) * (t > a) * r.uniform(.3, 1) * np.exp(-a / (L * .34))
    cut = dict(near=900, mid=420, far=190)[kind]; y += (lp(noise(n, r), cut, 1) * 2.2 + bp(noise(n, r), 28, 95, 1) * 4.5) * e * (.9 if kind == 'near' else 1.); y = hp(y, 26)
    if kind == 'far': y *= np.clip(t / .5, 0, 1)
    return fin5(y, .3, 'deck', fade=2.5, drive=1.35 if kind == 'near' else 1.15)
# ---------------------------------------------------------------- the train
def tarp(i):
    """canvas, wet, forty kilos of it, let go by the wind for a moment"""
    r = rng('tarp', i); n = N(1.3); y = np.zeros(n)
    for a in np.cumsum(r.uniform(.05, .17, 6)): m = N(.16); cadd(y, body(m, r, r.uniform(110, 170), .02, .002) * .9 + bp(noise(m, r), 240, 3000, 1) * env(m, .002, .022) * 1.3, N(a), r.uniform(.3, 1))
    return fin5(y, .12, fade=.3)
def chains(i):
    r = rng('chains5', i); n = N(1.1); y = np.zeros(n)
    for a in np.sort(r.uniform(0, .6, 13)): cadd(y, modal(N(.3), r.uniform(1300, 5200, 5), r.uniform(.01, .06, 5), r.uniform(.3, 1, 5), r, 0, .0003), N(a), r.uniform(.15, 1) * np.exp(-a * 2))
    return fin5(y + pad(clack(N(.4), 320, r, .02, .03, 8), n) * .4, .08, fade=.3)
def timber(i):
    """the train takes a bend: five couplings, one after the other, and then the load"""
    r = rng('timber', i); n = N(2.8); y = pad(creak(i % 3, 48, 170, 2.2), n) * .8 + rust(n, r, .1, 1.6, g=.22)
    for k in range(4): cadd(y, clack(N(.6), 170 + 30 * k, r, 0, .05, 11) * .7 + body(N(.6), r, 62, .06, .002), N(.12 + .17 * k), .8 - .16 * k)
    return fin5(y, .2, fade=.8)
def whoosh(kind, i=0):
    """something that stands beside the road, at forty miles an hour. over: a bridge, and for half a second it is a room"""
    r = rng('whoosh', kind, i); big = kind == 'over'; n = N(2.6 if big else 1.1); t = T(n); c = .95 if big else .42; w = .20 if big else .085; g = np.exp(-((t - c) / w) ** 2); s = 1 / (1 + np.exp(-(t - c) / .03)); up, dn = bp(noise(n, r), 300, 4200, 1), bp(noise(n, r), 160, 2000, 1); y = (up * (1 - s) + dn * s) * (g + .18 * np.exp(-((t - c) / (w * 3)) ** 2))
    if big: y = y * 1.5 + lp(noise(n, r), 150, 2) * g * 5 + sat(np.sin(2 * np.pi * 41 * t) * g, 2) * .7; y = y + pad(conv(y, room4('bore')).mean(1), n) * np.clip((t - c + .2) / .1, 0, 1) * np.exp(-np.maximum(0, t - c) / .28) * .35
    return fin5(y, .06, fade=.3)
def ladder(i): r = rng('ladder', i); n = N(.5); f = r.uniform(380, 470); return fin5(modal(n, [f, f * 2.41, f * 4.1, f * 5.9], [.10, .06, .03, .02], [1, .6, .35, .2], r, 0, .0006) * .7 + body(n, r, 120, .016) + cloth(n, r, .08, .2, .6) * .4, .08, fade=.2)
def ratchet(i): r = rng('ratchet', i); n = N(.34); y = np.zeros(n); [cadd(y, clack(N(.12), r.uniform(900, 1250), r, 0, .010, 8) + body(N(.12), r, 170, .010) * .6, N(a), g) for a, g in ((.0, 1.), (.078, .8), (.156, .9))]; return fin5(y + rust(n, r, 0, .28, g=.12), .06, fade=.1)
def brake5(i=0):
    """the last tooth, and the shoes let go: air, a spring as long as your arm, and the wheel turns"""
    r = rng('brake5', i); n = N(2.2); y = clack(n, 240, r, .0, .08, 12) * 1.2 + body(n, r, 72, .07, .01) * 1.6 + bp(noise(n, r), 1400, 8000, 1) * env(n, .006, .32, .08) * .8 + modal(n, [118, 246, 391, 688], [.5, .36, .22, .12], [1, .7, .5, .3], r, .06, .002) * .5; return fin5(y, .16, fade=.6)
def pin5(i=0):
    """a steel pin with thirty tons on it. It does not want to, and then it is out, and there is nothing behind you"""
    r = rng('pin5', i); n = N(4.2); t = T(n); y = rust(n, r, .0, .55, g=.6) + clack(n, 190, r, .55, .13, 14) * 1.5 + body(n, r, 50, .14, .56) * 2.4 + modal(n, [92, 183, 327, 540, 811], [1.2, .9, .6, .35, .2], [1, .8, .6, .4, .2], r, .56, .002) * .8 + pad(np.concatenate([np.zeros(N(.62)), chains(1)]), n) * .8 + bp(noise(n, r), 1500, 9000, 1) * env(n, .003, .5, .60) * .7; y += bp(noise(n, r), 130, 900, 1) * np.clip((t - .7) / .5, 0, 1) * np.exp(-np.maximum(0, t - 1.2) / .9) * .8; return fin5(y, .25, fade=1.4)
def tear5(i=0):
    """the hitch opens on its own"""
    r = rng('tear5', i); n = N(4.6); t = T(n); f = 70 + 260 * np.clip(t / 1.1, 0, 1) ** 2; y = sat(np.sin(2 * np.pi * np.cumsum(f * (1 + .04 * lp(r.standard_normal(n), 30, 1) * 9)) / SR), 3.) * np.clip(t / .9, 0, 1) ** 1.5 * (t < 1.12) * .9 + rust(n, r, .0, 1.1, g=.7); return fin5(y + pad(np.concatenate([np.zeros(N(.55)), pin5(1)]), n) * 1.5, .25, fade=1.4)
def hitch5(i=0):
    """something very large has put its hand on the road just behind you, and the trailer you are standing on stops being a vehicle"""
    r = rng('hitch5', i); n = N(5.5); t = T(n); y = pad(tt_strike(1), n) * 1.6 + clack(n, 150, r, .06, .22, 16) * 1.3 + body(n, r, 38, .25, .05) * 2.4 + pad(np.concatenate([np.zeros(N(.30)), dragging()[:N(4.8)] * np.linspace(0, 1, N(4.8)) ** .3]), n) * .7 * np.clip((5.3 - t) / 2.5, 0, 1); return fin5(y, .2, fade=1.6, drive=1.4)
def lamp5(i=0): r = rng('lamp5', i); n = N(1.2); return fin5(clack(n, 1300, r, .0, .010, 8) + body(n, r, 210, .012) * .5 + sum(np.sin(2 * np.pi * f * T(n)) * env(n, .001, .05) * .1 for f in (120, 240)) + modal(n, [3100, 4720, 6900], [.10, .07, .05], [.12, .09, .06], r, .12, .004) + modal(n, [2900, 4400], [.08, .06], [.07, .05], r, .47, .004), .05, fade=.4)
def dark5(i=0):
    """a string of forty lamps on one switch: the breaker, and the hum that you had not noticed goes down"""
    r = rng('dark5', i); n = N(2.2); t = T(n); f = 120 * np.exp(-t / .7) + 30; return fin5(clack(n, 420, r, .0, .05, 11) * 1.2 + body(n, r, 84, .05) * 1.3 + (np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(n, .002, .45) * .5, .14, fade=.7)
def tumble(i):
    """what falls off at forty miles an hour does not stop where it lands"""
    r = rng('tumble', i); n = N(2.2); y = np.zeros(n); a = 0.; g = 1.
    while a < 1.5: m = N(.5); cadd(y, clack(m, r.uniform(240, 700), r, 0, .04, 11) * .8 + body(m, r, r.uniform(66, 105), .05, .002) * 1.4 + bp(noise(m, r), 500, 5200, 1) * env(m, .001, .05) * .6, N(a), g); a += r.uniform(.12, .30); g *= .74
    return fin5(y + rust(n, r, .1, 1.1, g=.25) * np.exp(-T(n) / .6), .2, fade=.6)
def grab(i=0):
    """a fist in the back of your coat"""
    r = rng('grab', i); n = N(1.6); return fin5(cloth(n, r, .0, .3, 1.2) + body(n, r, 92, .04, .02) * 1.4 + cloth(n, r, .35, .4, .9) * .8 + body(n, r, 74, .06, .80) * 1.6 + clack(n, 260, r, .80, .03, 9) * .5 + bp(noise(n, r), 200, 2400, 1) * env(n, .03, .12, .05), .1, fade=.4)
# ---------------------------------------------------------------- its trucks
def dock5(i):
    r = rng('dock5', i); n = N(2.4); y = clack(n, 170, r, .0, .10, 14) * 1.3 + body(n, r, 54, .12, .004) * 2.2 + pad(np.concatenate([np.zeros(N(.12)), dragging()[N(.4 * i):][:N(1.0)] * np.linspace(1, 0, N(1.0)) ** 1.5]), n) * .8 + clack(n, 330, r, .42, .05, 10) * .6; return fin5(y, .16, fade=.6)
def cell_hit(i): r = rng('cell hit', i); n = N(.6); return fin5(modal(n, [780 * r.uniform(.95, 1.05), 1290, 2070, 3300], [.07, .05, .03, .02], [1, .7, .5, .3], r, 0, .0003) + zap(n, r, .0, .18, 1500) * .9 + body(n, r, 190, .012), .08, fade=.2)
def cell_burn(i):
    """the cell goes: a crack, a white roar, and nineteen tonnes that nobody is steering"""
    r = rng('cell burn', i); n = N(5.); t = T(n); y = friedlander(n, .014, 1.1, .003) * 3. + bp(noise(n, r), 500, 9000, 1) * env(n, .0006, .10) * 3. + zap(n, r, .0, .9, 2600, (1400, 11000)) * 1.2 + sat(sweep(n, 160, 30, .08) * env(n, .001, .5) * 1.6, 3.) * 1.3 + lp(noise(n, r), 600, 2) * env(n, .004, .7) * 2.6 + bp(noise(n, r), 900, 6000, 1) * env(n, .15, 1.2) * .6 + grains(n, 260, r, .2, .8, (600, 7500), .004, .6)
    return fin5(y, .25, fade=1.6, drive=1.4)
def roll_over(i=0): r = rng('rollover', i); n = N(4.5); y = np.zeros(n); [cadd(y, clack(N(1.4), r.uniform(120, 260), r, 0, .16, 15) + body(N(1.4), r, r.uniform(42, 60), .14, .003) * 2 + glass(N(1.4), [r.uniform(2200, 6400) for _ in range(9)], r) * .25, N(a), g) for a, g in ((.0, .7), (.5, 1.), (1.15, .8), (1.9, .5), (2.5, .3))]; return fin5(y + rust(n, r, .1, 2.8, g=.4) * np.exp(-T(n) / 1.5), .35, fade=1.8)
def horn5(i=0):
    """the convoy's own horn, three trailers forward: one long, in fifths. Somebody is glad"""
    r = rng('horn5', i); n = N(3.2); t = T(n); e = np.clip(t / .06, 0, 1) * np.clip((2.3 - t) / .12, 0, 1); y = sum(sat(np.sin(2 * np.pi * np.cumsum(f * (1 - .03 * np.exp(-t / .05))) / SR), 3.) for f in (233., 311.1, 370.)) * e; return fin5(peak(lp(y, 3200, 1), 1100, 4, 1.) + bp(noise(n, r), 1500, 6000, 1) * e * .1, .4, fade=.8)
def tail5(gun, kind, i=0): src = (carbine if gun == 'c' else shotgun)(i); L = dict(deck=2.2, stock=.8, bus=.8)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room5(kind, 7 + i)), n); y = hp(shelf(y, 170, -2, False), 70) * np.minimum(1, T(n) / .010)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), L * .4)
