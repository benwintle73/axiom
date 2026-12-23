"""The two guns of chapter 1 (VK-7 VANTAGE, BREAKER 12), their tails, and all weapon handling."""
from dsp import *
def blast(n, r, T0, crack, crack_tau, f0, f1, sw, body_tau, mid, mid_tau, grit, grit_tau, gb=(900, 5200)):
    """layered gunshot, returns mono core + stereo grit"""
    t = T(n)
    fr = friedlander(n, T0, 1.5) * 1.1 + nwave(n, .00028) * .7                      # pressure front
    cr = hp(noise(n, r) * env(n, .00004, crack_tau), 1600) * 2.6 * crack               # crack
    bd = sat(sweep(n, f0, f1, sw, .9) * env(n, .0006, body_tau), 2.2)                  # chest thump
    sub = np.sin(2 * np.pi * f1 * 1.05 * t) * env(n, .008, body_tau * 1.3) * .35
    md = sat(bp(noise(n, r), 190, 950) * env(n, .0004, mid_tau) * 4, 2.4) * mid
    boom = sat(shelf(bp(noise(n, r), 130, 2600, 1), 700, -4) * (env(n, .0008, body_tau * .5) + .3 * env(n, .004, body_tau * 1.4)) * 5, 2.2) * mid  # broadband body: what makes it a gun and not a kick drum
    core = fr * .9 + cr + bd * .68 + sub * .45 + md * 1.15 + boom * 1.35
    g = [sat(bp(noise(n, r), *gb) * (env(n, .0003, grit_tau) + .22 * env(n, .002, grit_tau * 4)) * 5, 3.2, .15) * grit for _ in (0, 1)]
    return core, np.stack(g, 1)
def carbine(i):
    """VK-7 VANTAGE: city security issue. Tight and dry: a hard front edge, a short 'tchk' of light alloy, a capacitor snap instead of a buffer tube"""
    r = rng('vk7', i); n = N(.40); v = lambda a, s=.05: a * r.uniform(1 - s, 1 + s); t = T(n)
    core, g = blast(n, r, v(.0009), v(1.15), v(.0026), v(228), v(61, .02), v(.012), v(.027), v(.72), v(.0145), v(.55), v(.0125), (1200, 6400))
    b1 = clack(n, v(1880), r, v(.009, .1), .010, 8, .9); b2 = clack(n, v(1360), r, v(.041, .05), .016, 10, 1.)
    snap = np.sin(2 * np.pi * np.cumsum(5200 - 3300 * np.clip(t / .03, 0, 1)) / SR) * env(n, .0006, .009, .002) * .15 + hp(noise(n, r), 5000) * env(n, .0002, .0012, .0415) * .9
    frame = modal(n, [v(412), v(683), v(1190)], [.016, .013, .009], [.8, .6, .5], r, .042, .0008)
    x = st(core + b1 * .16 + b2 * .24 + frame * .14 + snap) + g; x += pan(hp(noise(n, r), 4200) * env(n, .004, .045) * .12, -.35) + pan(hp(noise(n, r), 4200) * env(n, .004, .05) * .12, .35)
    x = peak(peak(x, 390, -3, 1.2), 2700, 2.5, .8); x = x - lp(x, 100) * (1 - np.exp(-np.maximum(0, t - .026) / .02))[:, None] * .75         # the sub gets out of the way before the next round (83 ms cycle)
    return finish(norm(clip(norm(transient(mb(x, ((-13, 2.2, 3), (-15, 3, 3.5), (-17, 2.2, 4))), .9), 2.4)), .96), .08)
def shotgun(i):
    """BREAKER 12: a door-opener. Slower front, a wide low slam and a sheet of gas"""
    r = rng('breaker', i); n = N(.78); v = lambda a, s=.05: a * r.uniform(1 - s, 1 + s)
    core, g = blast(n, r, v(.0029), v(.9), v(.0065), v(132), v(34, .02), v(.04), v(.11), v(1.05), v(.05), v(.66), v(.034), (560, 4200))
    second = friedlander(n, .005, 1.2, .0055) * .25; roar = bp(sat(pink(n, r) * env(n, .003, .14) * 3, 1.7), 65, 1300) * .55
    stock = modal(n, [v(118), v(197), v(356), v(588)], [.06, .045, .03, .02], [1, .7, .5, .3], r, .003, .002) * .25
    x = st(core + second + roar + stock) + g + np.stack([hp(noise(n, r), 2600) * env(n, .005, .1) for _ in (0, 1)], 1) * .17
    x = peak(peak(x, 260, -2, 1), 2200, 2, .8); x = x * (1 + .9 * np.exp(-T(n) / .0014))[:, None]; x = transient(mb(x, ((-11, 2.4, 3.5), (-14, 3, 3), (-17, 2.2, 3))), .7)
    x = clip(norm(x, 2.6)); x = x * (.78 + .22 * np.exp(-np.maximum(0, T(n) - .0012) / .0015))[:, None]; return finish(norm(x, .97), .2)
def tail(gun, kind, i):
    """player shot tail, separate from the body so it can be choked on the next round"""
    r = rng('axtail', gun, kind, i); src = (carbine if gun == 'c' else shotgun)(i); long = gun == 's'; n = N(dict(street=2.1, int=1.7, hall=2.1)[kind] * (1.12 if long else 1))
    if kind == 'street':
        y = pad(conv(src, space('avenue', 3 + i)), n) * .8 + pad(conv(src, space('plaza', 5 + i)), n) * .5; far = np.stack([lp(noise(n, r) * env(n, .16, .5 if long else .4), 800 if long else 1000) for _ in (0, 1)], 1); y += far * np.sqrt((y ** 2).mean() / (far ** 2).mean()) * .45   # rolls away between the towers
    elif kind == 'int': y = pad(conv(src, space('arcade', 5 + i)), n) * .8 + pad(conv(src, space('lobby', 5 + i)), n) * .5
    else: y = pad(conv(src, space('metro', 5 + i)), n)
    y = hp(lp(shelf(y, 160, -5, False), 7000, 1), 90); fade = np.minimum(1, T(n) / .012)[:, None]; return finish(norm(comp(y * fade, -20, 2, .004, .2), .8), .5)
# ---- handling
def lay(n, *p): return mix(n, *p)
def body(n, r, f=120, tau=.02, at=0.):  # damped thud: falling pitch + low noise, not a tone
    t = np.maximum(0, T(n) - at); return (np.sin(2 * np.pi * f * (t + .006 * (1 - np.exp(-t / .006)))) * .32 + bp(noise(n, r), f * .8, f * 4.5, 1) * 1.5) * env(n, .0008, tau * .55, at)
def foley(x, room=.10, pk=.9, k=0):
    n = len(x); w = conv(x, space('small', k))[:n].mean(1); return finish(norm(clip(norm(transient(comp(x + w * room, -20, 2.5, .003, .06), .5), 1.15)), pk), .03)
def cloth(n, r, at, dur, g=1.): return bp(noise(n, r), 500, 5200, 1) * np.where((T(n) > at) & (T(n) < at + dur), np.sin(np.pi * np.clip((T(n) - at) / dur, 0, 1)) ** 1.5, 0) * (.4 + .6 * np.abs(lp(r.standard_normal(n), 38, 1)) * 8) * g
# The weapons module announces every contact on its own (magout, magdrop, magin, slap, bolt, boltfwd, shell, pump), so each sound is one contact and sits exactly on the picture.
def magout(i):
    r = rng('ax magout', i); n = N(.34); x = clack(n, 2650, r, .003, .009, 8) * .75 + modal(n, [3350, 5100], [.03, .02], [.16, .1], r, .003) + scrape(n, 1100, 7200, r, .022, .085, 130) * 1.4 + clack(n, 910, r, .098, .022, 9) * .6 + body(n, r, 170, .018, .098) * .5 + cloth(n, r, .1, .2, .35); return foley(x, k=i)
def magdrop(i):  # empty magazine falls free, then lands on stone
    r = rng('ax magdrop', i); n = N(.85); x = clack(n, 2650, r, .003, .009, 8) * .6 + scrape(n, 1000, 6500, r, .01, .06, 130)
    for at, g in ((.43, 1.), (.52, .5), (.58, .28), (.62, .15)): x += (clack(n, r.uniform(980, 1250), r, at, .022, 9, .8) * .7 + body(n, r, 210, .012, at) * .5) * g
    return foley(x, .12, k=i)
def magin(i):
    r = rng('ax magin', i); n = N(.36); x = scrape(n, 800, 5200, r, 0, .035, 120) * .5 + clack(n, 740, r, .003, .028, 11, .9) + body(n, r, 128, .03, .003) + clack(n, 3000, r, .017, .010, 8) * .65 + modal(n, [2350, 3900], [.045, .03], [.12, .09], r, .017); return foley(x, k=i)
def slap(i):
    r = rng('ax slap', i); n = N(.26); x = bp(noise(n, r), 420, 3400) * env(n, .001, .012) * 1.5 + body(n, r, 142, .028) * 1.1 + clack(n, 1020, r, .001, .018, 9, .7) * .6 + cloth(n, r, 0, .16, .3); return foley(x, k=i)
def bolt(i):  # handle fully back
    r = rng('ax bolt', i); n = N(.24); x = scrape(n, 1300, 7600, r, 0, .012, 170) * .7 + clack(n, 1720, r, .002, .016, 10, .9) + body(n, r, 190, .014, .002) * .5 + modal(n, [3100, 4700], [.05, .035], [.13, .1], r, .003); return foley(x, k=i)
def boltfwd(i):  # let go: spring, carrier home
    r = rng('ax boltfwd', i); n = N(.34); x = scrape(n, 1000, 6800, r, 0, .036, 210, 1.) * .9 + clack(n, 1130, r, .036, .030, 12, 1.) * 1.2 + body(n, r, 176, .022, .036) * .75 + modal(n, [2750, 4150, 6400], [.1, .07, .05], [.13, .1, .06], r, .036); return foley(x, k=i)
def shellin(i):
    r = rng('ax shellin', i); n = N(.3); x = clack(n, 690, r, .002, .020, 9) * .9 + body(n, r, 165, .018, .002) * .8 + scrape(n, 420, 2900, r, .004, .062, 80) * .9 + clack(n, 2050, r, .066, .013, 7) * .5 + modal(n, [2300, 3400], [.045, .03], [.15, .1], r, .066); return foley(x, k=i)
def pump(i):  # event = 20 ms before the back stop; forward stroke +0.06, locks at +0.195
    r = rng('ax pump', i); n = N(.48); x = scrape(n, 480, 4300, r, 0, .022, 130, .8) * .9 + clack(n, 590, r, .019, .036, 11) + body(n, r, 108, .03, .019) + scrape(n, 560, 4900, r, .075, .115, 150, .8) * .95 + clack(n, 470, r, .195, .05, 13, 1.) * 1.3 + body(n, r, 88, .042, .195) * 1.3 + clack(n, 1750, r, .205, .022, 7) * .45; return foley(x, .14, .94, i)
def dry(i): r = rng('ax dry', i); n = N(.16); x = clack(n, 2350, r, .001, .007, 8) + clack(n, 3900, r, .018, .005, 6) * .4 + body(n, r, 260, .008, .001) * .4; return foley(x, k=i)
def switch(i): r = rng('ax switch', i); n = N(.42); x = cloth(n, r, 0, .22, 1.1) + clack(n, 1300, r, .085, .018, 8) * .35 + clack(n, 820, r, .2, .026, 10) * .75 + body(n, r, 150, .02, .2) * .6 + clack(n, 2900, r, .232, .011, 7) * .3; return foley(x, k=i)
def adson(i): r = rng('ax adson', i); n = N(.2); x = cloth(n, r, 0, .11, 1.0) + clack(n, 2200, r, .05, .008, 7) * .32 + body(n, r, 180, .012, .05) * .3; return foley(x, .08, .7, i)
def adsoff(i): r = rng('ax adsoff', i); n = N(.2); x = cloth(n, r, 0, .14, 1.) + clack(n, 1500, r, .03, .007, 6) * .14; return foley(x, .08, .6, i)
