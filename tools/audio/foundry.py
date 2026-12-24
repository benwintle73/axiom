"""Chapter 6: a works that has never stopped, and then stops. The line is in time with the score (one beat = BEAT), so for two floors you walk inside the drum; when it ends the loudest thing in the building is you.
works    presses, belts, steel that pours. All of it on the beat, a long way up
street   a street with an air conditioner in it. The bird is a loudspeaker
goliath  forty-five tonnes that have been alive for eleven minutes: feet that land wrong, a voice that has not been taught what to say
end      steel into water"""
from road import *; from machines import chime
C6DIR = V1.VDIR + '/c6'; R6 = {}; BAR6 = 4 * BEAT
def room6(kind, seed=0):
    """wood: trees and one wall. yard: concrete on three sides. pipe: a drain. works: a hundred and sixty metres of iron. bay: a low concrete floor. gal: copper either side. set: a street with no outside. top: a room with its windows out"""
    if (kind, seed) in R6: return R6[kind, seed]
    o = []
    for c in range(2):
        r = rng('foundry-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'wood': y = .16 * diffuse(1.6, (.5, .6, .7, .6, .4, .2, .1), r, .03) + taps(1.6, [(j(.021), .3, 2600), (j(.12), .22, 1400), (j(.31), .14, 900)], r)
        if kind == 'yard': y = .24 * diffuse(2.4, (1.4, 1.4, 1.2, .9, .6, .35, .2), r, .02) + taps(2.4, [(j(.012), .4, 4600), (j(.098), .42, 3000), (j(.121), .36, 2700), (j(.2), .24, 1900), (j(.33), .16, 1300)], r)
        if kind == 'pipe': y = .62 * diffuse(2.2, (1.2, 1.4, 1.5, 1.3, .9, .5, .25), r, .004) + taps(2.2, [(j(.007), .7, 4000), (j(.0125), .6, 3400), (j(.019), .5, 3000), (j(.071), .3, 1900)], r) + modal(N(2.2), [71, 142, 214], [.5, .4, .3], [.22, .16, .1], r)
        if kind == 'works': y = .5 * diffuse(5.2, (4.6, 4.4, 3.8, 3., 2.1, 1.2, .6), r, .05) + taps(5.2, [(j(.011), .3, 5000), (j(.082), .26, 3400), (j(.15), .24, 2600), (j(.29), .2, 1900), (j(.47), .16, 1400)], r)
        if kind == 'bay': y = .5 * diffuse(1.5, (1., 1.1, 1.1, 1., .8, .5, .25), r, .008) + taps(1.5, [(j(.009), .6, 4600), (j(.021), .44, 3600), (j(.044), .3, 2700)], r)
        if kind == 'gal': y = .5 * diffuse(1.1, (.6, .7, .8, .9, .9, .6, .3), r, .005) + taps(1.1, [(j(.006), .7, 6000), (j(.012), .6, 5200), (j(.03), .4, 4200)], r) + modal(N(1.1), [412, 618, 1030], [.2, .16, .1], [.10, .08, .05], r)
        if kind == 'set': y = .34 * diffuse(.7, (.5, .5, .4, .28, .18, .1, .06), r, .01) + taps(.7, [(j(.014), .44, 2600), (j(.03), .28, 1800), (j(.055), .2, 1300)], r)
        if kind == 'top': y = .40 * diffuse(1.1, (.6, .7, .8, .7, .5, .3, .15), r, .006) + taps(1.1, [(j(.01), .5, 4400), (j(.022), .4, 3400), (j(.041), .2, 2400)], r)
        o.append(finish(hp(y, 45), .15))
    y = np.stack(o, 1); R6[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R6[kind, seed]
def fin6(x, g=.10, kind='works', pk=.92, fade=.05, drive=1.1): w = conv(x, room6(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def late(x, s): return np.concatenate([np.zeros(N(s)), x])
def steam(n, r, at, dur, g=1., lo=900): return bp(noise(n, r), lo, 11000, 1) * np.clip((T(n) - at) / .02, 0, 1) * np.clip((at + dur - T(n)) / (dur * .7), 0, 1) ** 1.6 * g
# ---------------------------------------------------------------- beds
def b_hill():
    """24 s: the last warm night of the year. Crickets, needles, and behind the trees something breathing out that never breathes in"""
    n = N(24); r = rng('b hill'); t = T(n); o = wide(n, r, cbp(38, 150, 1)) * clfo(n, (1, 2, 3), r, .7, 1)[:, None] * 1.1 + wide(n, r, cbp(200, 700, 1)) * clfo(n, (2, 3, 7), r, .5, 1)[:, None] * .16 + wide(n, r, cbp(2200, 6000, 1)) * clfo(n, (1, 2, 5), r, .2, 1)[:, None] * .035
    for f, p, rate, g in ((4180, -.8, 14.0, .030), (4420, .7, 15.5, .026), (3960, .2, 13.0, .018), (4630, -.3, 16.5, .012)):
        q = np.round(rate * 24) / 24; e = np.maximum(0, np.sin(2 * np.pi * q * t)) ** 3 * (clfo(n, (2, 5, 9, 11), r, -.3, 1) > .25); e = lp(np.tile(e, 3), 60, 1)[n:2 * n]; o += pan(np.sin(2 * np.pi * f * t + .2 * np.sin(2 * np.pi * q * t)) * e, p) * g * 3
    for k in range(37): cadd(o, pan(lp(body(N(.6), r, 47, .09, .002), 160, 1), r.uniform(-.3, .3)), N(k * 24 / 37), .22)      # the press, through a mile of ground
    return norm(o, .8)
def b_yard6():
    """20 s: gas burning off at the top of a pipe, sodium lamps, and everything that is behind the doors"""
    n = N(20); r = rng('b yard6'); t = T(n); o = wide(n, r, cbp(60, 380, 1)) * clfo(n, (3, 5, 8, 13), r, .5, 1)[:, None] + wide(n, r, cbp(420, 1900, 1)) * clfo(n, (5, 9, 14, 23), r, .2, 1)[:, None] * .3 + st(sum(np.sin(2 * np.pi * f * t) * a for f, a in ((120, .05), (240, .03), (360, .012))))
    for k in range(31): cadd(o, pan(lp(body(N(.7), r, 50, .10, .002) + clack(N(.7), 210, r, 0, .06, 9) * .3, 420, 1), r.uniform(-.3, .3)), N(k * 20 / 31), .34)
    return norm(o, .8)
def b_drain6():
    """18 s: warm water over your boots, a brick roof with a factory on it"""
    n = N(18); r = rng('b drain6'); o = wide(n, r, cbp(50, 210, 1)) * .8 + wide(n, r, cbp(500, 2600, 1)) * clfo(n, (2, 3, 5), r, .5, 1)[:, None] * .12
    for k in range(60): cadd(o, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .22))
    for k in range(90): cadd(o, pan(bubbles(N(.3), 3, r, 0, .2, (300, 1200)), r.uniform(-1, 1)), r.integers(n), r.uniform(.02, .10))
    for k in range(28): cadd(o, st(lp(body(N(.7), r, 44, .11, .002), 130, 1)), N(k * 18 / 28), .5)
    return norm(o + cconv(o, room6('pipe')) * .3, .8)
def b_ret():
    """15.36 s: rollers, a belt that needs grease, a machine reading tickets. Orderly"""
    n = N(24 * BEAT); r = rng('b ret'); t = T(n); o = wide(n, r, cbp(70, 420, 1)) * .55 + wide(n, r, cbp(900, 3600, 1)) * .06 + st(np.sin(2 * np.pi * 100 * t) * .05 + np.sin(2 * np.pi * 200 * t) * .03)
    for k in range(int(24 * 8)): cadd(o, pan(clack(N(.08), 900 + 60 * (k % 5), r, 0, .007, 5), .5 * np.sin(k)), N(k * BEAT / 8), .05 + .04 * (k % 8 == 0))
    for k in range(6): cadd(o, pan(creak(k % 3, 300, 760, .9), r.uniform(-.8, .8)), N((k * 4 + 2.5) * BEAT), .05); cadd(o, pan(chime(N(.5), 79 + (k % 2) * 3, 0, .08), -.5), N((k * 4 + 1) * BEAT), .04)
    return norm(o + cconv(o, room6('bay')) * .22, .8)
def b_line():
    """8 bars, 20.48 s: twelve thousand a day. A press on one, a lighter one on three, the row of arms between them. You could dance to it, and that is what is wrong with it"""
    n = N(8 * BAR6); r = rng('b line'); t = T(n); o = wide(n, r, cbp(38, 170, 1)) * .55 + wide(n, r, cbp(260, 1100, 1)) * .12 + wide(n, r, cbp(2000, 7000, 1)) * .028; w = np.zeros_like(o); Q = BEAT / 4
    for b in range(8):
        at = b * BAR6; cadd(w, st(body(N(1.4), r, 39, .20, .002) * 2.2 + clack(N(1.4), 128, r, .002, .16, 14) * .7 + clack(N(1.4), 640, r, .01, .05, 9) * .15), N(at), .85); cadd(w, pan(steam(N(1.1), r, .10, .8, .5), .5), N(at), .10)
        cadd(w, pan(body(N(.9), r, 57, .11, .002) * 1.6 + clack(N(.9), 260, r, .0, .08, 11) * .5, -.5), N(at + 2 * BEAT), .44)
        for s in range(16):
            if s % 4: cadd(w, pan(clack(N(.2), (720, 980, 1240)[s % 3], r, 0, .014, 6), .8 * np.sin(s * 1.9)), N(at + s * Q), .06 + .05 * (s % 4 == 2))
        for k, s in enumerate((1.5, 3.25)): cadd(w, pan(servo(N(.6), r, 300 + 80 * k + 30 * (b % 3), 0, .42, .3, .4), (-1) ** (b + k) * .7), N(at + s * BEAT), .08)
        for s in (.75, 2.75, 3.5): cadd(w, pan(zap(N(.4), r, 0, r.uniform(.14, .3), 1200), r.uniform(-1, 1)), N(at + s * BEAT), .07)
    return norm(o + w + cconv(w, room6('works')) * .42, .85)
def b_cast():
    """17 s: a lake of steel in a pot over your head. It does not hiss. It lows"""
    n = N(17); r = rng('b cast'); t = T(n); g = clfo(n, (2, 3, 5, 8), r, .55, 1); o = wide(n, r, cbp(32, 120, 1)) * g[:, None] * 1.4 + wide(n, r, cbp(180, 620, 1)) * clfo(n, (3, 7, 11), r, .4, 1)[:, None] * .28; o += st(sum(np.sin(2 * np.pi * np.round(f * 17) / 17 * t + r.uniform(0, 6)) * a for f, a in ((58, .13), (87, .09), (116.5, .05))) * g)
    for k in range(70): cadd(o, pan(bp(noise(N(.2), r), 1500, 7000, 1) * env(N(.2), .001, .02), r.uniform(-1, 1)), r.integers(n), r.uniform(.02, .10))
    return norm(o + cconv(o, room6('works')) * .2, .8)
def b_gal():
    """12 s: everything it makes goes out through this wall. Copper as thick as your arm, singing sixty and a hundred and twenty"""
    n = N(12); r = rng('b gal'); t = T(n); o = np.zeros((n, 2))
    for c in (0, 1): o[:, c] = sum(np.sin(2 * np.pi * np.round((f + (.5 if c else 0) * (f > 100)) * 12) / 12 * t + r.uniform(0, 6)) * a for f, a in ((60, .5), (120, .8), (180, .16), (240, .4), (360, .22), (480, .10), (720, .05), (1200, .02))) * (.85 + .15 * np.sin(2 * np.pi * (2 + c) / 12 * t))
    o += wide(n, r, cbp(2000, 9000, 1)) * clfo(n, (3, 5, 7), r, .2, 1)[:, None] * .05; [cadd(o, pan(zap(N(.3), r, 0, .06, 700), r.uniform(-1, 1)), r.integers(n), .06) for _ in range(9)]; return norm(o, .8)
def b_set():
    """20 s: a summer's afternoon, 72 degrees. The wind is a fan, the same bird sings the same song every ten seconds, and somewhere above the sky a relay clicks"""
    n = N(20); r = rng('b set'); t = T(n); o = wide(n, r, cbp(90, 520, 1)) * .5 + wide(n, r, cbp(700, 2400, 1)) * .10 + st(np.sin(2 * np.pi * 120 * t) * .06 + np.sin(2 * np.pi * 240 * t) * .03); B = hp(lp(bird4('robin', 3), 4200, 1), 700); [cadd(o, pan(B, -.5), N(a), .07) for a in (1.4, 11.4)]; [cadd(o, pan(clack(N(.2), 1900, r, 0, .008, 6), .4), N(a), .05) for a in (6.1, 16.1)]
    return norm(o + cconv(o, room6('set')) * .25, .8)
def b_dead():
    """23 s: the works, with nothing running. It is so large that you can hear it cool"""
    n = N(23); r = rng('b dead'); o = wide(n, r, cbp(30, 90, 1)) * .5 + wide(n, r, cbp(200, 900, 1)) * clfo(n, (1, 2, 3), r, .3, 1)[:, None] * .05; w = np.zeros_like(o)
    for k in range(34): f = r.uniform(900, 3400); cadd(w, pan(modal(N(.6), [f, f * 1.51, f * 2.37], [.10, .06, .03], [1, .5, .3], r, 0, .0004), r.uniform(-1, 1)), r.integers(n), r.uniform(.03, .16))
    for k in range(4): cadd(w, pan(creak(k % 3, 40, 130, 2.4), r.uniform(-.7, .7)), N(5.4 * k + 1.6), .13)
    return norm(o + w + cconv(w, room6('works')) * .8, .8)
def b_ridge():
    """25 s: sunrise from the ninth floor with no glass in it: wind that has come over forty miles of trees, a wire that taps, what is left of a factory settling into itself. And birds. Real ones"""
    n = N(25); r = rng('b ridge'); g = clfo(n, (1, 2, 3, 5), r, .35, 1); o = wide(n, r, cbp(120, 700, 1)) * g[:, None] * .7 + wide(n, r, cbp(900, 3600, 1)) * g[:, None] ** 2 * .10 + wide(n, r, cbp(30, 90, 1)) * .25
    for a, k, i, p, v in ((2.2, 'robin', 0, -.8, .06), (6.1, 'thrush', 1, .7, .07), (10.4, 'robin', 2, .3, .05), (13.8, 'thrush', 3, -.5, .06), (18.2, 'robin', 1, .8, .05), (21., 'thrush', 0, -.2, .045)): cadd(o, pan(lp(bird4(k, i), 5200, 1), p), N(a), v)
    for k in range(9): cadd(o, pan(clack(N(.3), 1500, r, 0, .02, 6), .6), r.integers(n), r.uniform(.03, .07))
    for k in range(5): cadd(o, pan(lp(clack(N(1.2), 160, r, 0, .12, 12) + body(N(1.2), r, 52, .1), 500, 1), r.uniform(-.6, .6)), r.integers(n), .13)
    return norm(o, .8)
# ---------------------------------------------------------------- loops that stand somewhere
def jet():
    """loop, 4 s: a split pipe at eleven bar"""
    n = N(4); r = rng('jet'); g = clfo(n, (7, 11, 17, 29), r, .75, 1); return norm(cfilt(noise(n, r), cbp(1500, 9500, 1)) * g + cfilt(noise(n, r), cbp(240, 900, 1)) * .4 + cfilt(noise(n, r), cbp(2850, 3150, 2)) * g * .5, .8)
def crane6():
    """loop, 4 s: sixty tonnes on two rails overhead"""
    n = N(4); r = rng('crane6'); t = T(n); y = cfilt(noise(n, r), cbp(60, 300, 1)) * .9 + sum(np.sin(2 * np.pi * f * t) * a for f, a in ((75, .3), (150, .22), (300, .1), (450, .06))) + cfilt(noise(n, r), cbp(700, 2600, 1)) * (.5 + .5 * np.sin(2 * np.pi * 3 * t)) * .14
    for k in range(8): cadd(y, clack(N(.3), 210, r, 0, .05, 10) + body(N(.3), r, 66, .04), N(k * .5), .22)
    return norm(y, .8)
def loco():
    """loop, 4 s: a yard engine from 1974 that nobody has asked for anything since"""
    n = N(4); r = rng('loco'); y = np.zeros(n)
    for k in range(4 * 26): m = N(.12); cadd(y, body(m, r, (74, 80, 71, 84)[k % 4], .020, .001) + bp(noise(m, r), 260, 1800, 1) * env(m, .001, .012) * .4, int(k * SR / 26), (1., .7, .86, .6)[k % 4] * r.uniform(.9, 1.1))
    t = T(n); return norm(sat(y + sum(np.sin(2 * np.pi * f * t) * a for f, a in ((26, .3), (52, .3), (104, .14))) + cfilt(noise(n, r), cbp(200, 900, 1)) * .2, 1.4), .8)
def gol_hum():
    """loop, 8 s: standing under it. It has more engine than it knows what to do with, and it keeps clearing its throat"""
    n = N(8); r = rng('gol hum'); t = T(n); w = clfo(n, (1, 2, 3, 5, 9), r, -1, 1); f = np.round(46 * 8) / 8 * (1 + .018 * w); p = np.cumsum(f - (f.mean() - 46)) / SR; y = sat(np.sin(2 * np.pi * p) + .5 * np.sin(4 * np.pi * p + 1) + .3 * np.sin(6 * np.pi * p), 1.8) * (.7 + .3 * clfo(n, (4, 7, 11), r, 0, 1)) + cfilt(noise(n, r), cbp(260, 1500, 1)) * clfo(n, (3, 5, 8), r, .1, 1) * .30 + np.sin(2 * np.pi * 368 * t) * .05 * (1 + w)
    return norm(y, .8)
def field6():
    """loop, 4 s: air that has been told to stay where it is"""
    n = N(4); r = rng('field6'); t = T(n); return norm(sum(np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * q * t)) * a for f, q, a in ((92, .5, 1.), (138, .75, .6), (276, 1.25, .34), (552.5, 2, .16), (1105, 3, .06))) * (.8 + .2 * np.sin(2 * np.pi * 8 * t)) + cfilt(noise(n, r), cbp(3000, 9000, 1)) * clfo(n, (5, 9, 13), r, .1, .6) * .3, .8)
def coil6():
    """loop, 4 s: a coil as big as a house, with the lid of a kettle on it"""
    n = N(4); r = rng('coil6'); t = T(n); y = sat(sum(np.sin(2 * np.pi * f * t) * a for f, a in ((60, .5), (120, 1.), (240, .5), (360, .3), (600, .1))), 1.6); [cadd(y, zap(N(.3), r, 0, .05, 900), r.integers(n), r.uniform(.05, .16)) for _ in range(7)]; return norm(y, .8)
def shuffle():
    """loop, 7.68 s: hundreds of people in paper shoes, holding hands, trying to make no noise. It is the loudest thing they have ever done"""
    n = N(12 * BEAT); r = rng('shuffle'); o = cfilt(noise(n, r), cbp(300, 1600, 1)) * .06
    for _ in range(330): m = N(.26); o_ = bp(noise(m, r), 500, 4200, 1) * env(m, .012, .035) + body(m, r, r.uniform(90, 160), .016, .01) * .5; cadd(o, o_, r.integers(n), r.uniform(.04, .32))
    for _ in range(26): cadd(o, cloth(N(.5), r, 0, .4, .5), r.integers(n), r.uniform(.05, .2))
    for _ in range(7): m = N(.7); cadd(o, bp(noise(m, r), 700, 2600, 1) * np.sin(np.pi * T(m) / .7) ** 2, r.integers(n), .10)      # breath
    return norm(o, .8)
def truckd():
    """loop, 4 s: an army six-by-six with a gate in mind"""
    n = N(4); r = rng('truckd'); y = np.zeros(n)
    for k in range(4 * 58): m = N(.06); cadd(y, body(m, r, (92, 104, 96, 108, 90, 100)[k % 6], .012, .0008) + bp(noise(m, r), 500, 3200, 1) * env(m, .0005, .005) * .5, int(k * SR / 58), (1., .8, .9, .74, .96, .84)[k % 6] * r.uniform(.9, 1.1))
    t = T(n); y += cfilt(noise(n, r), cbp(120, 900, 1)) * .4 + sum(np.sin(2 * np.pi * f * t) * a for f, a in ((29, .4), (58, .4), (116, .2))); [cadd(y, clack(N(.2), r.uniform(300, 900), r, 0, .03, 9), r.integers(n), r.uniform(.1, .3)) for _ in range(16)]; return norm(sat(y, 1.6), .8)
# ---------------------------------------------------------------- the ways in
def ram6(i=0):
    """a truck, then a gate, then both, going on"""
    r = rng('ram6', i); n = N(4.4); y = body(n, r, 46, .16) * 3. + clack(n, 120, r, 0, .3, 18) * 1.7 + clack(n, 410, r, .01, .2, 16) * 1.1 + bp(noise(n, r), 300, 6000, 1) * env(n, .0008, .12) * 2.2 + rust(n, r, .1, 1.6, g=1.1) + late(pad(roll_over(1), n - N(.7)), .7) * .5 + glass(n, [r.uniform(2400, 7000) for _ in range(12)], r, .05, .10) * .3; return fin6(y, .3, 'yard', fade=1.4, drive=1.5)
def blast6(kind, i=0):
    """door: ten kilos of powder and a pair of doors four storeys high. far: the same trick, three times, from a train that is leaving"""
    r = rng('blast6', kind, i); far = kind == 'far'; n = N(7. if far else 6.); t = T(n); y = friedlander(n, .026 if far else .018, 1.1, .004) * 3.6 + sat(sweep(n, 130, 24, .16) * env(n, .002, 1.1 if far else .7) * 1.8, 3.) * 1.6 + lp(noise(n, r), 420 if far else 900, 2) * env(n, .003, .9) * 4. + bp(noise(n, r), 600, 7000, 1) * env(n, .0008, .10 if far else .2) * (1.2 if far else 3.) + grains(n, 420, r, .3, 1.3, (500, 6500), .006, .5 if far else .8)
    if not far: y += late(pad(clack(N(3.), 88, r, 0, .5, 18) + body(N(3.), r, 40, .3) * 2 + clack(N(3.), 270, r, .9, .3, 16) * .8 + body(N(3.), r, 46, .3, .9) * 2, n - N(.35)), .35)
    if far: y += lp(noise(n, r), 160, 2) * np.clip(t / .8, 0, 1) * np.exp(-t / 2.2) * 6
    return fin6(y, .3, 'yard', fade=2.6, drive=1.6)
def charge6(i): r = rng('charge6', i); n = N(1.7); return fin6(body(n, r, 105, .03, .0) * 1.4 + cloth(n, r, .0, .3, .9) + clack(n, 620, r, .04, .03, 9) * .6 + rust(n, r, .5, .35, (400, 1800), g=.16) + clack(n, 1500, r, .98, .010, 7) * .8 + chime(n, 86, 1.12, .05) * .5 + chime(n, 86, 1.3, .05) * .5, .08, 'bay', fade=.4)
def valve6(i): r = rng('valve6', i); n = N(3.); y = rust(n, r, .0, .5, (300, 1300), g=.9) + rust(n, r, .55, .5, (330, 1400), g=.8) + rust(n, r, 1.1, .34, (360, 1500), g=.6) + clack(n, 300, r, 1.5, .09, 12) + body(n, r, 70, .06, 1.5) * 1.4 + bp(noise(n, r), 1300, 9000, 1) * np.clip((1.75 - T(n)) / 1.75, 0, 1) ** 1.4 * .7 + modal(n, [58, 116, 171], [.5, .3, .2], [.4, .3, .2], r, 1.52); return fin6(y, .3, 'pipe', fade=.8)
def scald6(i): r = rng('scald6', i); n = N(1.1); return fin6(steam(n, r, 0, .9, 1.6, 700) + body(n, r, 130, .03) * .6 + cloth(n, r, .04, .3, .6), .16, 'pipe', fade=.3)
def scan6(i=0):
    """a red line goes over your face. It has a note, and the note is thinking"""
    r = rng('scan6'); n = N(2.6); t = T(n); f = 610 + 190 * np.sin(np.pi * np.clip(t / 2.1, 0, 1)); e = np.clip(t / .1, 0, 1) * np.clip((2.2 - t) / .15, 0, 1); return fin6((np.sin(2 * np.pi * np.cumsum(f) / SR) * .6 + np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * .2) * e * (.7 + .3 * np.sin(2 * np.pi * 21 * t)) + servo(n, r, 240, .0, 2.1, .3, .5) * .3 + chime(n, 84, 2.24, .07) * .8, .12, 'bay', fade=.3)
def alarm6(i=0):
    """three polite notes, and then it stops being polite"""
    r = rng('alarm6'); n = N(6.2); t = T(n); y = sum(chime(n, m, a, .22) for m, a in ((74, 0), (77, .24), (80, .48))) * .8; q = (t > 1.) & (t < 5.4); f = np.where(((t - 1.) % 1.1) < .62, 392., 311.); y += sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR), 3.) * lp(q.astype(float), 30, 1) * .8; return fin6(y, .6, 'works', fade=1.)
def getup6(i): r = rng('getup6', i); n = N(2.6); y = sum(servo(n, r, 170 + 55 * k, .1 + .34 * k, .5, .5, .6) * .5 + clack(n, r.uniform(320, 800), r, .16 + .34 * k, .04, 10) * .7 for k in range(5)) + rust(n, r, .0, 1.6, g=.4) + body(n, r, 72, .06, 1.7) * 1.6 + clack(n, 260, r, 1.7, .08, 12); return fin6(y, .3, 'works', fade=.6)
def press6(i): r = rng('press6', i); n = N(2.6); return fin6(body(n, r, 41, .22) * 3. + clack(n, 118, r, .002, .22, 16) * 1.2 + clack(n, 560, r, .008, .07, 11) * .4 + modal(n, [63, 97, 151, 233], [.7, .5, .4, .3], [1, .6, .4, .2], r, .004, .002) * .8 + steam(n, r, .22, 1.1, .7), .3, 'works', fade=.8, drive=1.4)
def unlock6(i=0): r = rng('unlock6'); n = N(2.4); y = clack(n, 380, r, 0, .06, 12) * 1.2 + rust(n, r, .1, .5, g=.8) + clack(n, 230, r, .62, .12, 14) * 1.5 + body(n, r, 62, .1, .62) * 2 + modal(n, [87, 141, 263], [.6, .4, .2], [.6, .5, .3], r, .64); return fin6(y + late(pad(creak(1, 80, 240, 1.4), n - N(.8)), .8) * .5, .2, 'set', fade=.6)
def slide6(i=0): r = rng('slide6'); n = N(2.8); t = T(n); y = clack(n, 640, r, 0, .03, 10) + steam(n, r, .05, .6, .5) + bp(noise(n, r), 180, 1400, 1) * np.clip((t - .3) / .2, 0, 1) * np.clip((1.9 - t) / .3, 0, 1) * .8 + servo(n, r, 210, .3, 1.5, .3, .3) * .4 + body(n, r, 66, .08, 1.95) * 1.8 + clack(n, 300, r, 1.95, .08, 12); return fin6(y, .16, 'set', fade=.5)
def knock6(i=0): r = rng('knock6'); n = N(1.6); y = sum((body(n, r, 120, .03, a) * 1.4 + clack(n, 420, r, a, .05, 11) * .7) * g for a, g in ((0, 1.), (.26, .85), (.52, .95))); return fin6(y, .3, 'bay', fade=.4)
# ---------------------------------------------------------------- the stop
def halt6(i=0):
    """twelve thousand a day, and then none. It does not break: it is switched off, from the far end towards you, and every machine puts its foot down"""
    r = rng('halt6'); n = N(9.); t = T(n); y = np.zeros(n)
    for k in range(11): a = .22 * k + r.uniform(0, .04); cadd(y, clack(N(1.), 330 - 14 * k, r, 0, .10, 14) + body(N(1.), r, 58, .09) * 1.6, N(a), .35 + .075 * k)
    f = 118 * np.exp(-np.maximum(0, t - .4) / 1.5) + 14; y += sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR), 2.) * np.exp(-np.maximum(0, t - .5) / 1.3) * .8 + steam(n, r, 2.0, 2.6, .5) + sum(body(n, r, 50, .14, a) * 2.2 + clack(n, 170, r, a, .12, 14) for a in (2.9,)) + bp(noise(n, r), 300, 1600, 1) * np.exp(-t / 1.) * .4
    return fin6(y, .5, 'works', fade=3., drive=1.3)
def heads6(i=0):
    """every head in a building that size turns to look at one person"""
    r = rng('heads6'); n = N(3.); y = np.zeros(n); [cadd(y, servo(N(.5), r, r.uniform(300, 620), 0, .22, .3, .5) * .7 + clack(N(.5), r.uniform(1100, 2400), r, .22, .010, 7), N(.10 + abs(r.normal(0, .22))), r.uniform(.15, .8)) for _ in range(46)]; return fin6(y, .6, 'works', fade=1.)
def lid6(kind):
    """thirty metres of floor. open: it has never been opened. shut: it is not going to be again"""
    r = rng('lid6', kind); n = N(8.5 if kind == 'open' else 7.); t = T(n); d = 5.2; y = clack(n, 150, r, 0, .24, 16) * 1.4 + body(n, r, 44, .2) * 2.4 + bp(noise(n, r), 50, 420, 1) * np.clip((t - .3) / .6, 0, 1) * np.clip((d + .6 - t) / .5, 0, 1) * 2.2 + rust(n, r, .3, d, (70, 420), (8, 22), 1.1) + servo(n, r, 96, .3, d, .5, .2) * .7 + clack(n, 110, r, d + .7, .3, 16) * 1.5 + body(n, r, 38, .3, d + .7) * 3. + steam(n, r, .4, 3.4, .5); return fin6(y, .4, 'works', fade=2., drive=1.4)
def lockdown6(i=0): r = rng('lockdown6'); n = N(4.2); y = np.zeros(n); [cadd(y, clack(N(1.6), 190 - 18 * k, r, 0, .2, 15) * 1.2 + body(N(1.6), r, 48, .16) * 2.2, N(.1 + .5 * k), g) for k, g in enumerate((.6, .8, 1.))]; return fin6(y + rust(n, r, .0, 1.3, g=.6) + modal(n, [57, 91, 134], [1., .8, .5], [.8, .5, .3], r, 1.12), .5, 'works', fade=1.4, drive=1.4)
def fall6(i): r = rng('fall6', i); n = N(2.4); y = clack(n, 260, r, 0, .06, 12) * .8 + rust(n, r, .0, .5, g=.7) + grains(n, 90, r, .2, .8, (900, 5200), .004, .5) + bp(noise(n, r), 200, 1200, 1) * np.clip((T(n) - .4) / .8, 0, 1) * np.exp(-np.maximum(0, T(n) - 1.4) / .1) * .7; return fin6(y, .5, 'works', fade=.5)
def land6(i): r = rng('land6', i); n = N(2.8); y = body(n, r, r.uniform(44, 56), .15) * 2.8 + clack(n, r.uniform(110, 190), r, .0, .22, 17) * 1.5 + clack(n, r.uniform(420, 800), r, .02, .12, 13) * .8 + bp(noise(n, r), 300, 5000, 1) * env(n, .0008, .09) * 1.8 + clack(n, r.uniform(200, 400), r, .42, .10, 12) * .5 + grains(n, 160, r, .05, .7, (900, 6000), .004, .6); return fin6(y, .4, 'works', fade=1., drive=1.5)
# ---------------------------------------------------------------- it
def groan6(n, r, f0, f1, at, dur, g=1., rough=.03):
    """a throat with no lungs: a driven low reed through three wide mouths"""
    t = T(n); u = np.clip((t - at) / dur, 0, 1); f = f0 * (f1 / f0) ** (np.sin(np.pi * u ** .8)) * (1 + rough * lp(r.standard_normal(n), 22, 1) * 6); p = np.cumsum(f) / SR; x = 2 * (p % 1) - 1; e = np.sin(np.pi * u) ** .6 * ((t > at) & (t < at + dur)); y = sum(bp(x, a * .86, a * 1.16, 1) * b for a, b in ((230, 1.), (520, .8), (1150, .34), (2300, .10))) + lp(x, 140, 1) * .8; return sat(y * 2., 2.) * e * g
def gl_step(i):
    """a foot comes down. It is heavy and it is not sure: the blow, and a small scrape while it decides"""
    r = rng('gl step', i); n = N(1.9); y = body(n, r, r.uniform(38, 45), .16, .0) * 3. + clack(n, r.uniform(120, 170), r, .003, .14, 15) * 1.1 + bp(noise(n, r), 200, 3000, 1) * env(n, .001, .06) * 1.2 + scrape(n, 260, 2600, r, .10, r.uniform(.1, .28), 26) * .5 + grains(n, 60, r, .05, .5, (900, 5200), .004, .4); return fin6(y, .24, 'works', fade=.6, drive=1.4)
def gl_lift(i): r = rng('gl lift', i); n = N(1.1); return fin6(servo(n, r, r.uniform(110, 150), .0, .7, .5, .4) + rust(n, r, .0, .5, (90, 500), g=.4) + steam(n, r, .1, .4, .3), .2, 'works', fade=.3)
def gl_slip(i): r = rng('gl slip', i); n = N(2.4); y = scrape(n, 180, 4200, r, .0, .55, 34) * 1.6 + rust(n, r, .0, .7, (200, 1500), (22, 60), 1.1) + body(n, r, 46, .15, .62) * 2.6 + clack(n, 180, r, .62, .16, 15) + groan6(n, r, 95, 150, .1, .9, .6); return fin6(y, .3, 'works', fade=.8, drive=1.3)
def gl_stomp(i=0): r = rng('gl stomp', i); n = N(4.); y = body(n, r, 34, .30) * 4. + friedlander(n, .02, 1.1, .003) * 2. + clack(n, 92, r, .0, .3, 18) * 1.7 + bp(noise(n, r), 160, 4000, 1) * env(n, .001, .15) * 2.6 + grains(n, 320, r, .1, 1., (500, 6000), .005, .8); return fin6(y, .36, 'works', fade=1.6, drive=1.6)
def gl_warn(kind, i=0):
    """cannon: a note that climbs until it holds its breath; when it holds, move. rake: a drum of barrels finding its speed. stomp: a leg goes up"""
    r = rng('gl warn', kind, i)
    if kind == 'cannon': n = N(1.8); t = T(n); f = 180 * (4.4) ** np.clip(t / 1.15, 0, 1); y = (sat(np.sin(2 * np.pi * np.cumsum(f) / SR), 2.) + .5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)) * np.clip(t / .3, 0, 1) * np.where(t > 1.15, .6 + .4 * np.sign(np.sin(2 * np.pi * 24 * t)), 1) * np.clip((1.6 - t) / .04, 0, 1) * .8 + zap(n, r, .3, 1.2, 1200) * np.clip(t / 1.2, 0, 1) * .6
    if kind == 'rake': n = N(1.1); t = T(n); y = servo(n, r, 330, .0, .74, .5, .9) * 1.2 + sum(clack(n, 1300, r, a, .010, 7) for a in np.cumsum(.16 * .84 ** np.arange(12)) if a < .78) * .8
    if kind == 'stomp': n = N(1.4); y = servo(n, r, 120, .0, .9, .6, .7) * 1.2 + groan6(n, r, 80, 130, .05, 1., .8) + steam(n, r, .1, .7, .7)
    return fin6(y, .2, 'works', fade=.15)
def gl_fire(i): r = rng('gl fire', i); n = N(4.2); y = friedlander(n, .013, 1.1, .002) * 3.6 + bp(noise(n, r), 400, 9000, 1) * env(n, .0004, .07) * 3. + sat(sweep(n, 190, 28, .09) * env(n, .001, .5) * 1.8, 3.) * 1.6 + zap(n, r, .0, .5, 2200, (1200, 10000)) + lp(noise(n, r), 700, 2) * env(n, .002, .3) * 3. + clack(n, 210, r, .34, .10, 13) * .5; return fin6(y, .4, 'works', fade=1.6, drive=1.6)
def gl_rake(i): r = rng('gl rake', i); n = N(.55); y = friedlander(n, .005, 1.1, .001) * 2.6 + bp(noise(n, r), 700, 9000, 1) * env(n, .0003, .022) * 2.6 + body(n, r, 92, .035) * 1.6 + clack(n, 480, r, .004, .03, 10) * .8; return fin6(y, .18, 'works', fade=.2, drive=1.8)
def gl_ping(i): r = rng('gl ping', i); n = N(1.1); f = r.uniform(330, 470); return fin6(modal(n, [f, f * 1.63, f * 2.71, f * 4.1, f * 6.2], [.24, .18, .11, .06, .03], [1, .8, .5, .35, .2], r, 0, .0004) + clack(n, 1500, r, 0, .02, 9) * .6, .3, 'works', fade=.4)
def gl_field(i): r = rng('gl field', i); n = N(1.); t = T(n); f = 1500 * np.exp(-t / .07) + 210 + 20 * i; return fin6(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .0008, .16) + sum(np.sin(2 * np.pi * g * t) * env(n, .002, .3) * .2 for g in (276, 414, 552)) + zap(n, r, .0, .12, 1500) * .5, .3, 'works', fade=.3)
def gl_hurt(i): r = rng('gl hurt', i); n = N(.7); return fin6(clack(n, r.uniform(820, 1180), r, 0, .04, 12) + glass(n, [r.uniform(2600, 7400) for _ in range(7)], r, .002, .07) * .4 + zap(n, r, .0, .2, 1900) + body(n, r, 140, .02), .16, 'works', fade=.2)
def gl_stab(i=0):
    """a knee goes. It did not know that it could hurt"""
    r = rng('gl stab', i); n = N(4.6); y = friedlander(n, .010, 1.1, .002) * 2.6 + bp(noise(n, r), 500, 9000, 1) * env(n, .0006, .12) * 2.4 + zap(n, r, .0, 1.2, 2400) * 1.2 + clack(n, 160, r, .02, .2, 16) * 1.4 + groan6(n, r, 130, 330 + 60 * i, .25, 2.4, 1.6, .06) + body(n, r, 42, .2, .9) * 2.4 + rust(n, r, .4, 1.6, g=.8); return fin6(y, .4, 'works', fade=1.6, drive=1.4)
def gl_kneel(on):
    r = rng('gl kneel', on); n = N(3.6 if on else 2.8); t = T(n)
    y = servo(n, r, 150, .0, 1., .5, .4) * .8 + rust(n, r, .0, 1.2, g=.9) + body(n, r, 36, .26, 1.1) * 3.4 + clack(n, 105, r, 1.1, .26, 17) * 1.5 + groan6(n, r, 150, 70, .2, 1.8, 1.) if on else servo(n, r, 90, .0, 1.7, .5, .8) + rust(n, r, .1, 1.4, g=.8) + groan6(n, r, 70, 120, .2, 1.6, .9) + clack(n, 190, r, 1.8, .12, 13)
    return fin6(y, .4, 'works', fade=1.2, drive=1.3)
def gl_arc(i): r = rng('gl arc', i); n = N(5.); t = T(n); y = friedlander(n, .012, 1.1, .002) * 3.2 + zap(n, r, .0, 1.5, 5200, (900, 12000)) * 2.4 + sat(np.sin(2 * np.pi * 120 * t) + .6 * np.sin(2 * np.pi * 240 * t), 4.) * env(n, .002, .5) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 60 * t))) * 1.3 + groan6(n, r, 180, 420, .5, 2.2, 1.7, .08) + body(n, r, 40, .3, .0) * 2.6; return fin6(y, .4, 'works', fade=1.8, drive=1.5)
def gl_heave(i=0): r = rng('gl heave', i); n = N(4.); return fin6(groan6(n, r, 70, 190, .1, 2.6, 1.5, .05) + servo(n, r, 84, .0, 2.6, .6, .5) + rust(n, r, .2, 2.4, (80, 480), (8, 24), 1.) + clack(n, 130, r, 2.7, .2, 15) + body(n, r, 44, .2, 2.7) * 2, .4, 'works', fade=1.2)
def gl_call(i):
    """what it says. Four notes, the ones ECHO has, on something that was built to be a horn: the first time it gets two of them; the last time it gets all four, and nobody answers"""
    r = rng('gl call', i); S = ((43, 51), (43, 51, 50), (43, 51, 50, 45))[i % 3]; n = N(1.1 * len(S) + 2.2); t = T(n); y = np.zeros(n)
    for k, m in enumerate(S): f = HZ4(m) * (1 + .03 * np.exp(-np.maximum(0, t - 1.05 * k) / .12) * (-1) ** k + .008 * lp(r.standard_normal(n), 9, 1) * 10); p = np.cumsum(f) / SR; x = 2 * (p % 1) - 1; e = np.clip((t - 1.05 * k) / .12, 0, 1) * np.clip((1.05 * k + 1.12 - t) / .24, 0, 1); y += (lp(x, 900, 1) + bp(x, 420, 700, 1) * 1.2) * e
    return fin6(sat(y * 1.4, 1.8) + bp(noise(n, r), 300, 1600, 1) * follow(y, .02, .1) * .5, .7, 'works', fade=1.8)
def gl_rise(i=0):
    """something is lifted into the light on a platform the size of a church. It holds on"""
    r = rng('gl rise'); n = N(11.); t = T(n); y = bp(noise(n, r), 34, 260, 1) * np.clip(t / 1., 0, 1) * np.clip((9. - t) / .6, 0, 1) * 2.4 + servo(n, r, 62, .2, 8.6, .5, .5) * 1.1 + rust(n, r, .6, 7.6, (60, 360), (6, 18), 1.) + sum(clack(n, 240 + 20 * k, r, .8 + 1.05 * k, .1, 12) * .5 + body(n, r, 60, .08, .8 + 1.05 * k) * .7 for k in range(8)) + groan6(n, r, 60, 110, 3.2, 2.4, 1.) + groan6(n, r, 66, 150, 6.2, 2.2, 1.2) + body(n, r, 34, .4, 9.05) * 4. + clack(n, 96, r, 9.05, .4, 18) * 1.6 + steam(n, r, 9.1, 1.4, .8); return fin6(y, .45, 'works', fade=1.4, drive=1.4)
def gl_die(i=0):
    """not a roar. It runs out: the call, slower, and it does not reach the third note"""
    r = rng('gl die'); n = N(8.); t = T(n); f = 98 * np.where(t < 1.5, 1., np.where(t < 3.4, 1.587, 1.498)) * np.exp(-np.maximum(0, t - 1.2) / 7) * (1 + .02 * lp(r.standard_normal(n), 7, 1) * 10); p = np.cumsum(f) / SR; x = 2 * (p % 1) - 1; e = np.clip(t / .3, 0, 1) * np.exp(-np.maximum(0, t - 2.4) / 1.3) * (1 - .8 * np.exp(-((t - 1.5) / .12) ** 2)) * (1 - .8 * np.exp(-((t - 3.4) / .16) ** 2)); y = (lp(x, 700, 1) + bp(x, 380, 640, 1)) * e; y += sum(clack(n, 330, r, a, .05, 10) * g for a, g in ((3., .4), (4.1, .3), (5.6, .2))) + rust(n, r, 1., 3.6, (70, 400), (6, 16), .4) * np.exp(-t / 3) + body(n, r, 40, .3, 5.) * 1.4; return fin6(y, .6, 'works', fade=2.4)
# ---------------------------------------------------------------- steel and water
def pour6(i=0):
    """a pot tips. It is thick, it is white, and it falls eleven metres in one piece"""
    r = rng('pour6'); n = N(8.); t = T(n); e = np.clip((t - .7) / .7, 0, 1) * np.clip((7.4 - t) / 1.6, 0, 1); y = clack(n, 140, r, 0, .2, 15) + body(n, r, 48, .14) * 1.6 + rust(n, r, .1, 1.2, g=.8) + (bp(noise(n, r), 40, 220, 1) * 3. + bp(noise(n, r), 260, 1300, 1) * .9 * (.6 + .4 * clfo(n, (31, 47, 61), r, 0, 1)) + bp(noise(n, r), 2400, 9000, 1) * .22) * e + grains(n, 700, r, 1.6, 3., (1500, 9000), .004, .5); return fin6(y, .35, 'works', fade=1.4, drive=1.3)
def quench6(i=0):
    """'you cannot let the metal get at the water'"""
    r = rng('quench6'); n = N(9.); t = T(n); y = friedlander(n, .034, 1.1, .004) * 4.4 + sat(sweep(n, 110, 20, .22) * env(n, .002, 1.5) * 2., 3.) * 2. + lp(noise(n, r), 1100, 2) * env(n, .002, .5) * 5. + bp(noise(n, r), 700, 9000, 1) * env(n, .0008, .3) * 3.4
    for a, g in ((.34, .7), (.62, .9), (1.1, .5), (1.7, .4)): y += friedlander(n, .02, 1.1, a) * 2.6 * g + lp(noise(n, r), 800, 2) * env(n, .002, .4, a) * 3 * g
    y += bp(noise(n, r), 1300, 10000, 1) * np.clip((t - .2) / .5, 0, 1) * np.exp(-np.maximum(0, t - .8) / 2.4) * 1.5 + grains(n, 700, r, .3, 2.2, (400, 7000), .007, .9) + sum(clack(n, r.uniform(90, 240), r, a, .3, 16) + body(n, r, 44, .2, a) * 1.6 for a in (.9, 1.5, 2.3, 3.4)) * .8; return fin6(y, .4, 'works', fade=3., drive=1.8)
def coil_go(i): r = rng('coil go', i); n = N(2.6); t = T(n); f = 60 * 2 ** (np.clip(t / 1.8, 0, 1) * 3.2); y = clack(n, 420, r, 0, .06, 12) + (sat(np.sin(2 * np.pi * np.cumsum(f) / SR), 2.6) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.clip(t / .3, 0, 1) * np.clip((2.2 - t) / .1, 0, 1) + zap(n, r, .5, 1.7, 2600) * np.clip(t / 2, 0, 1); return fin6(y, .3, 'works', fade=.3)
# ---------------------------------------------------------------- the train
def rail6(i=0): r = rng('rail6'); n = N(3.2); y = servo(n, r, 92, .0, 1.2, .5, .6) * 1.2 + rust(n, r, .0, 1.3, g=1.) + clack(n, 120, r, 1.5, .3, 17) * 1.8 + body(n, r, 42, .24, 1.5) * 3. + modal(n, [220, 437, 791, 1310], [.9, .7, .4, .2], [.6, .5, .3, .2], r, 1.5, .001) * .8; return fin6(y, .4, 'works', fade=1.1, drive=1.4)
def pull6(i=0):
    """slack going out of six couplings"""
    r = rng('pull6'); n = N(5.); y = sum((clack(n, 170 - 8 * k, r, .3 + .24 * k, .16, 14) * 1.1 + body(n, r, 54, .1, .3 + .24 * k) * 1.8) * (1 - .1 * k) for k in range(6)) + late(pad(creak(0, 50, 150, 2.4), n - N(1.6)), 1.6) * .7 + sum(clack(n, 300, r, 2.4 + a, .05, 10) * .5 + body(n, r, 70, .04, 2.4 + a) * .6 for a in (0, .12, .9, 1.02, 1.6, 1.72)); return fin6(y, .35, 'works', fade=1.4)
def horn6(i=0): r = rng('horn6', i); n = N(3.6); t = T(n); e = np.clip(t / .08, 0, 1) * np.clip((2.4 - t) / .2, 0, 1); return fin6(peak(lp(sum(sat(np.sin(2 * np.pi * np.cumsum(f * (1 - .04 * np.exp(-t / .07))) / SR), 3.) for f in (277.2, 329.6, 415.3)) * e, 3000, 1), 1000, 4, 1.) + bp(noise(n, r), 1500, 6000, 1) * e * .12, .6, 'works', fade=1.)
def tail6(gun, kind, i=0): src = (carbine if gun == 'c' else shotgun)(i); L = dict(wood=1.7, yard=2.6, pipe=2.4, works=4.2, bay=1.6, set=.8)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room6(kind, 7 + i)), n); y = hp(shelf(y, 170, -2, False), 70) * np.minimum(1, T(n) / .010)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), L * .4)
