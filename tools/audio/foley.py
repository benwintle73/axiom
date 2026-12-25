"""Impacts, casings, footsteps, body, feedback ticks, UI."""
from guns import *
def fin(x, pk=.92, room=.08, k=0, drive=1.15): n = len(x); w = conv(x, space('small', 40 + k))[:n].mean(1); return finish(norm(clip(norm(x + w * room, drive))), .05) * pk / .95
def grains(n, count, r, t0, spread, f, tau, amp=1.):
    """debris: tiny broadband ticks with random band"""
    y = np.zeros(n)
    for _ in range(count):
        i = N(t0 + r.exponential(spread)); m = min(N(tau * 8), n - i)
        if m < 40: continue
        c = np.exp(r.uniform(np.log(f[0]), np.log(f[1]))); t = T(m); y[i:i + m] += amp * r.uniform(.1, 1) ** 2 * np.exp(-t / (tau * r.uniform(.4, 1.4))) * (np.sin(2 * np.pi * c * t + r.uniform(0, 6)) * .6 + r.standard_normal(m) * .3)
    return y
def imp_metal(i):
    r = rng('ax impm', i); n = N(.6); f = np.sort(np.exp(r.uniform(np.log(420), np.log(9000), 26))); k = .05 * (500 / f) ** .4 * r.uniform(.5, 1.5, 26); a = r.uniform(.2, 1, 26) * (f / 500) ** -.2   # thin painted alloy: car doors, cabs
    y = hp(noise(n, r) * env(n, .00003, .0025), 2000) * 2.4 + norm(modal(n, f, k, a, r, 0, .00015), .7) + bp(noise(n, r), 280, 1000) * env(n, .0005, .02) * 1.7 + grains(n, 14, r, .01, .09, (4000, 11000), .0018, .13); return fin(y, k=i, drive=2.)
def imp_concrete(i):
    r = rng('ax impc', i); n = N(.65); y = hp(noise(n, r) * env(n, .00004, .004), 1100) * 2.6 + bp(noise(n, r), 210, 1300) * env(n, .0004, .02) * 3 + friedlander(n, .0013) * .5
    y += grains(n, 54, r, .008, .12, (1600, 8500), .0015, .26) + bp(noise(n, r), 1800, 8000) * env(n, .012, .08) * .28; return fin(y, k=i, drive=2.6)
def imp_wood(i):
    r = rng('ax impw', i); n = N(.45); b = r.uniform(210, 300); y = modal(n, [b, b * 1.62, b * 2.71, b * 4.3, b * 6.9], [.026, .02, .014, .009, .006], [1, .8, .7, .5, .4], r, 0, .0005) + hp(noise(n, r) * env(n, .00005, .003), 1200) * 1.7 + grains(n, 26, r, .004, .035, (900, 5200), .0024, .34); return fin(y, k=i)
def imp_glass(i):
    r = rng('ax impg', i); n = N(.9); y = hp(noise(n, r) * env(n, .00003, .003), 2500) * 2.4 + bp(noise(n, r), 900, 5200) * env(n, .001, .03) * 1.2; f = np.exp(r.uniform(np.log(2200), np.log(12000), 40)); at = np.sort(r.exponential(.13, 40))
    for q, a in zip(f, at): y += modal(n, [q, q * 1.51, q * 2.3], [.03, .02, .012], [1, .5, .3], r, min(a, .7), .0002) * r.uniform(.05, .4) * np.exp(-a / .3)
    return fin(y, k=i, drive=1.6)
def imp_body(i):
    r = rng('ax impb', i); n = N(.38); y = bp(noise(n, r), 140, 800) * env(n, .0004, .02) * 3.4 + body(n, r, 110, .05) * .9 + hp(noise(n, r) * env(n, .00004, .0022), 1500) * 1.3 + clack(n, r.uniform(800, 1100), r, .0006, .012, 9, .7) * .5 + bp(noise(n, r), 900, 3800) * env(n, .004, .028) * .5; return fin(y, k=i)
def ricochet(i):
    r = rng('ax ric', i); n = N(.9); t = T(n); f0 = r.uniform(3000, 4600); f = f0 * (.34 + .66 * np.exp(-t / r.uniform(.16, .32))) * (1 + .035 * np.sin(2 * np.pi * r.uniform(24, 46) * t) * np.exp(-t / .3))
    ph = 2 * np.pi * np.cumsum(f) / SR; tumble = .55 + .45 * np.sin(2 * np.pi * np.cumsum(r.uniform(50, 85) * np.exp(-t / .5)) / SR); y = (np.sin(ph) + .35 * np.sin(2.01 * ph) + .2 * np.sin(3.03 * ph)) * tumble * env(n, .004, .2)
    air = bp(noise(n, r), 1500, 8000) * env(n, .003, .12) * .5; return fin(y * .6 + air * tumble + hp(noise(n, r) * env(n, .00005, .002), 2500) * 1.5, .8, .3, i)
def whiz(i):
    r = rng('ax whiz', i); n = N(.32); t = T(n); c = r.uniform(.05, .07); w = np.exp(-((t - c) / .022) ** 2) + .32 * np.exp(-np.maximum(0, t - c) / .06) * (t > c)
    hi, lo = bp(noise(n, r), 2600, 9000), bp(noise(n, r), 700, 2600); x = np.clip((t - c + .02) / .05, 0, 1); y = (hi * (1 - x) + lo * x * 1.6) * w * 1.6
    y += nwave(n, .0004, c) * .9 + hp(noise(n, r) * env(n, .00005, .0016, c), 2500) * 2.0; return finish(norm(y), .05) * .9
def casing(i, metal):
    r = rng('ax case', i, metal); n = N(.7); y = np.zeros(n); at = .0015; g = 1.; gap = r.uniform(.08, .125); base = r.uniform(3700, 5100)          # light alloy on stone: it sings
    for b in range(6):
        y += (clack(n, base * r.uniform(.97, 1.03), r, at, (.022 if metal else .03) * r.uniform(.7, 1.3), 6, 1., .3) + body(n, r, 420, .004, at) * .3) * g
        if metal: f, kk, a = modes(480, 7, r, tau=.05); y += modal(n, f, kk, a, r, at, .0006) * g * .12
        at += gap; gap *= r.uniform(.55, .74); g *= .62
        if at > n / SR - .1: break
    return fin(y, .85, .05, i)
def hull(i):
    r = rng('ax hull', i); n = N(.6); y = np.zeros(n); at = .0015; g = 1.; gap = r.uniform(.1, .14)
    for b in range(5): y += (clack(n, r.uniform(1000, 1250), r, at, .011, 6, .6, .5) + clack(n, r.uniform(2500, 2900), r, at + .001, .022, 5) * .35) * g; at += gap; gap *= .66; g *= .52
    return fin(y, .85, .05, i)
# footsteps: heel strike, then toe roll, on dry ground. stone (street, plaza), tile (inside), metal (cabs), wood, rubble (lobby)
def step(kind, i):
    r = rng('ax step', kind, i); n = N(.40); y = np.zeros(n); toe = r.uniform(.058, .09)
    for at, g in ((.002, 1.), (toe, .5)):
        y += body(n, r, r.uniform(86, 112), .03, at) * g * 1.2
        if kind == 'stone': y += bp(noise(n, r), 320, 3000, 1) * env(n, .0014, .013, at) * 1.5 * g + scrape(n, 1500, 7000, r, at, .05, 90) * .35 * g + grains(n, 22, r, at + .003, .035, (1800, 7500), .0016, .2 * g)
        if kind == 'tile': y += clack(n, r.uniform(900, 1200), r, at, .010, 7, .7, .5) * .55 * g + bp(noise(n, r), 500, 4200, 1) * env(n, .001, .009, at) * 1.3 * g + grains(n, 7, r, at + .004, .03, (3500, 9500), .0014, .16 * g)
        if kind == 'metal': f, k, a = modes(r.uniform(210, 290), 14, r, .1, 1., .055, .25); y += norm(modal(n, f, k, a, r, at, .0009), .7) * g + bp(noise(n, r), 900, 6500) * env(n, .001, .012, at) * 1.7 * g
        if kind == 'wood': b = r.uniform(140, 185); y += modal(n, [b, b * 1.7, b * 2.9, b * 4.6], [.036, .026, .015, .01], [1, .7, .5, .3], r, at, .0014) * g * .7 + bp(noise(n, r), 600, 4500) * env(n, .001, .013, at) * 1.9 * g
        if kind == 'rubble': y += bp(noise(n, r), 400, 5200, 1) * env(n, .004, .03, at) * 1.1 * g + grains(n, 70, r, at + .002, .06, (900, 7500), .0026, .34 * g)
    y += cloth(n, r, .03, .16, .14) + clack(n, r.uniform(1900, 2800), r, .02 + r.uniform(0, .05), .007, 5) * .05; return fin(comp(y, -16, 2.5, .002, .05), .9, .05, i)
def land(i): r = rng('ax land', i); n = N(.55); y = body(n, r, 66, .08) * 2.4 + pad(step('stone', 30 + i), n) * 1. + bp(noise(n, r), 120, 900) * env(n, .002, .04) * 1.6 + clack(n, 1000, r, .012, .02, 9, .5) * .28 + grains(n, 40, r, .01, .08, (1500, 7000), .002, .25) + cloth(n, r, .02, .25, .3); return fin(y, .94, .06, i)
def jump(i): r = rng('ax jump', i); n = N(.3); y = cloth(n, r, 0, .2, 1.) + clack(n, 1500, r, .03, .01, 7) * .12 + pad(step('stone', 40 + i), n) * .5; return fin(y, .7, .04, i)
def dodge(i):
    """a shoulder thrown sideways: cloth, a scuff, air past the ear, the breath you did not mean to take"""
    r = rng('ax dodge', i); n = N(.5); t = T(n); y = cloth(n, r, 0, .24, 1.6) + scrape(n, 700, 6000, r, .02, .15, 60) * .9 + body(n, r, 92, .035, .01) * 1.1 + body(n, r, 84, .035, .25) * .9 + bp(noise(n, r), 350, 2600, 1) * np.exp(-((t - .11) / .05) ** 2) * 1.1 + bp(noise(n, r), 900, 2300, 1) * np.exp(-((t - .30) / .045) ** 2) * .5; return fin(y, .9, .05, i)
def slide(i):
    """down on one hip: the knee and the hand, then a long scrape of cloth and boot over grit that slows and lets go"""
    r = rng('ax slide', i); n = N(1.15); t = T(n); fall = np.clip(1 - t / 1.0, 0, 1) ** .8 * np.clip(t / .05, 0, 1); rough = .75 + .25 * bp(noise(n, r), 6, 26) / .4
    y = body(n, r, 74, .06, .02) * 1.5 + body(n, r, 96, .035, .10) * .8 + bp(noise(n, r), 260, 1900, 1) * fall * rough * .95 + bp(noise(n, r), 1800, 6500, 1) * fall ** 1.5 * .32 + scrape(n, 700, 5200, r, .04, .85, 70) * .55 + grains(n, 90, r, .05, .75, (1500, 7500), .002, .2) + cloth(n, r, 0, .5, .9); return fin(y, .9, .12, i)
def rustle(i): r = rng('ax rustle', i); n = N(.3); return fin(cloth(n, r, 0, .28, 1.) + clack(n, r.uniform(1700, 2800), r, r.uniform(.05, .15), .008, 5) * .08, .6, .03, i)
def bodyfall(i):
    r = rng('ax fall', i); n = N(1.); y = np.zeros(n)
    for at, g in ((.02, .6), (.21 + r.uniform(0, .06), 1.), (.40 + r.uniform(0, .08), .45)): y += body(n, r, r.uniform(58, 76), .08, at) * 2.2 * g + bp(noise(n, r), 150, 1100) * env(n, .002, .04, at) * 1.8 * g + cloth(n, r, at, .2, .5 * g) + grains(n, 24, r, at, .07, (1500, 7000), .002, .22 * g)
    return fin(y, .95, .1, i)
def hurt(i):
    """player hit: suit plate thud + breath knocked out (filtered, no voice)"""
    r = rng('hurt', i); n = N(.5); y = body(n, r, 70, .09) * 2.2 + bp(noise(n, r), 160, 900) * env(n, .0006, .03) * 3 + clack(n, 640, r, .001, .03, 10, .6) * .5 + hp(noise(n, r) * env(n, .00005, .003), 1200) * 1.4
    b = bp(noise(n, r), 380, 1500, 1) * env(n, .03, .07, .05) * .8 + bp(noise(n, r), 2200, 3400) * env(n, .03, .05, .06) * .3; return fin(y + b, .95, .05, i)
def heartbeat(i): n = N(.55); r = rng('hb', i); return finish(norm(sat((sweep(n, 74, 40, .03) * env(n, .008, .06) + pad(np.concatenate([np.zeros(N(.19)), sweep(N(.3), 62, 38, .03) * env(N(.3), .008, .05)]), n) * .7) * 1.4, 1.6) + lp(noise(n, r), 180) * env(n, .01, .05) * .7)) * .9
# feedback
def hitmark(i):
    """tight tick under 45 ms: a damped 'tck' that cuts through gunfire at 2-4 kHz"""
    r = rng('hit', i); n = N(.07); d = 1 + (i - 1) * .025; y = modal(n, [1850 * d, 2780 * d, 4350 * d, 6900 * d], [.0065, .006, .0045, .003], [.7, 1, .7, .35], r, 0, .00012) + hp(noise(n, r) * env(n, .00003, .0012), 3000) * 1.4 + body(n, r, 330, .012) * .5; return finish(norm(clip(norm(y, 1.4))), .015)
def headtink(i):
    r = rng('head', i); n = N(.32); d = 1 + (i - 1) * .02; y = modal(n, [3150 * d, 4720 * d, 6640 * d, 9380 * d], [.05, .065, .04, .025], [.8, 1, .6, .4], r, 0, .0001) + hitlayer(n, r) * .9 + clack(n, 1300, r, .0008, .014, 8, .8) * .5; return finish(norm(clip(norm(y, 1.3))), .05)
def hitlayer(n, r): return hp(noise(n, r) * env(n, .00003, .0018), 2200) * 1.8 + body(n, r, 280, .016) * .6
def killthud(i): r = rng('kill', i); n = N(.36); y = sat(sweep(n, 165, 48, .022) * env(n, .0008, .075), 2) + bp(noise(n, r), 220, 1300) * env(n, .0004, .016) * 2 + modal(n, [1400, 2100, 3170], [.02, .03, .022], [.3, .34, .22], r, .0003) + modal(n, [1050, 1575], [.06, .05], [.2, .16], r, .052, .0006); return finish(norm(clip(norm(y, 1.3))), .08)
def armour(i): r = rng('arm', i); n = N(.3); y = clack(n, r.uniform(1050, 1400), r, 0, .022, 12, 1.) + hp(noise(n, r) * env(n, .00003, .002), 2500) * 1.6 + bp(noise(n, r), 240, 900) * env(n, .0004, .014) * 2; return fin(y, .92, .06, i)
# ui: small, clean, slightly public: the sound of a city that used to be polite
def glass(n, fs, r, at=0., tau=.12, a=.002): return sum(np.sin(2 * np.pi * f * T(n) + .5 * np.sin(2 * np.pi * f * 2.004 * T(n)) * env(n, .001, tau * .4, at)) * env(n, a, tau * (fs[0] / f) ** .4, at) / (k + 1) ** .6 for k, f in enumerate(fs))
def ui(kind):
    r = rng('ax ui', kind)
    if kind == 'hover': n = N(.09); y = glass(n, [1397, 3492], r, 0, .016) * .6 + hp(noise(n, r) * env(n, .0005, .004), 3000) * .4
    if kind == 'click': n = N(.22); y = glass(n, [698.5, 1397, 2794], r, 0, .03) * .6 + body(n, r, 160, .03) + clack(n, 2700, r, 0, .006, 6) * .6
    if kind == 'objective': n = N(1.); y = glass(n, [523.3, 1046.5, 1570], r, 0, .14, .004) * .6 + glass(n, [587.3, 1174.7, 1762], r, .16, .24, .004) * .7
    if kind == 'checkpoint': n = N(1.4); y = sum(glass(n, [f, f * 2.003], r, k * .09, .32, .01) for k, f in enumerate((261.6, 392, 587.3))) * .5 + lp(noise(n, r), 500) * env(n, .05, .2) * .4
    if kind == 'use': n = N(.5); y = clack(n, 520, r, 0, .04, 12, .7) + body(n, r, 95, .06) * 1.4 + clack(n, 1700, r, .08, .02, 8) * .4
    w = conv(y, space('hall', 9))[:len(y)].mean(1); return finish(norm(y + w * .16), .05) * .8
def squelch(kind, i=0):
    """emergency band handset: key-up and tail"""
    r = rng('ax squelch', kind, i)
    if kind == 'in': n = N(.2); y = bp(noise(n, r), 800, 3800) * (env(n, .0008, .025) + .2 * env(n, .02, .06)) * 1.6 + clack(n, 1700, r, 0, .006, 6) * .6 + clack(n, 2600, r, .05, .005, 6) * .3
    else: n = N(.28); y = bp(noise(n, r), 700, 4200) * np.where(T(n) < .14, .55, 0) * (1 + .4 * np.sin(2 * np.pi * 44 * T(n))) + clack(n, 1300, r, .138, .008, 7) * .55
    return finish(norm(clip(norm(sat(bp(y, 380, 4000, 2), 1.6), 1.1)), .85), .03)
def carrier(sec=4.):
    """loop: an open radio channel under a voice"""
    n = N(sec); r = rng('ax carrier'); t = T(n); y = cfilt(noise(n, r), cbp(500, 3000, 3)) * clfo(n, range(3, 22), r, .4, 1.) + .06 * np.sin(2 * np.pi * 400 * t) * clfo(n, (1, 2, 3), r)
    for _ in range(34): m = N(r.uniform(.003, .014)); cadd(y, bp(noise(m, r), 1200, 3400) * np.hanning(m), r.integers(n), 1.9)
    return norm(y, .7)
