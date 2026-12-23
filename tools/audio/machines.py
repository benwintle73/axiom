"""Machines. Each one is a different sound world so it is known with eyes shut:
sentinel  polite: soft assistant chimes and clean servos on two rubber-soled feet        broken  the same machine, off pitch, one leg dragging
scout     a thin four-rotor hum, and THE CALL: three seconds of rising tone               hunter  claws on tile, air pumped through a servo, a coil that tightens and lets go
reaper    everything below 100 Hz: weight, a reactor that breathes, a charge that climbs  grid    pulse grenade, shields, flushing charges
Nobody speaks. All of it is synthesised."""
from foley import *
def servo(n, r, f, at, dur, rough=.3, shape=.7):
    """geared motor: whine that speeds up and settles, plus tooth noise"""
    t = T(n) - at; x = np.clip(t / dur, 0, 1); w = np.sin(np.pi * x) ** shape * ((t > 0) & (t < dur)); fr = f * (.55 + .45 * np.sin(np.pi * x) ** .5); p = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sin(p) + .5 * np.sin(2 * p + 1) + .22 * np.sin(3.02 * p) + .16 * np.sin(5.1 * p)) * w * (1 - rough + rough * np.sin(p / 7) ** 2) * .5 + bp(noise(n, r), f * 1.5, min(f * 6, 15000)) * w * .35
def chime(n, m, at, tau, bend=0., a=.004):
    """the city's public voice without words: a soft struck tone"""
    t = np.maximum(0, T(n) - at); f = 440 * 2 ** ((m - 69) / 12) * (1 + bend * (1 - np.exp(-t / .08))); p = 2 * np.pi * np.cumsum(f * np.ones(n)) / SR
    return (np.sin(p) + .32 * np.sin(2 * p) * np.exp(-t / tau * 2) + .14 * np.sin(4.02 * p) * np.exp(-t / tau * 5)) * env(n, a, tau, at)
def crush(x, hold, bits=5): q = np.repeat(x[::hold], hold)[:len(x)]; q = np.pad(q, (0, len(x) - len(q))); return np.round(q * 2 ** bits) / 2 ** bits
def zap(n, r, at, dur, dens=900, f=(1500, 9000)):
    """arcing: dense random clicks through a bright band, with 100 Hz in it"""
    y = np.zeros(n); k = r.poisson(dens * dur)
    for q in r.uniform(at, at + dur, k): i = N(q); m = min(n - i, N(.004)); (m > 8) and y.__setitem__(slice(i, i + m), y[i:i + m] + r.standard_normal(m) * np.exp(-T(m) / r.uniform(.0002, .0016)) * r.uniform(.1, 1) ** 2)
    e = np.clip((T(n) - at) / .004, 0, 1) * np.clip((at + dur - T(n)) / (dur * .7), 0, 1); return (bp(y, *f) * 2 + sat(np.sin(2 * np.pi * 100 * T(n)) + .6 * np.sin(2 * np.pi * 300 * T(n) + 1), 4) * .10) * e
def room(x, k, g=.12, kind='small', i=0): w = conv(x, space(kind, 60 + i))[:len(x)].mean(1); return x + w * g
def out(x, k=0, pk=.94, g=.1, kind='small', fade=.05, drive=1.2): return finish(norm(clip(norm(room(x, k, g, kind, k), drive))), fade) * pk
# ---------------------------------------------------------------- sentinel
def sn_step(i, lame=False):
    r = rng('sn step', i, lame); n = N(.62 if lame else .42); y = servo(n, r, r.uniform(520, 600), .0, .13, .2) * .22 + body(n, r, 74, .05, .06) * 1.3 + clack(n, r.uniform(620, 760), r, .06, .016, 8, .6) * .45 + bp(noise(n, r), 400, 3200, 1) * env(n, .001, .014, .06) * 1. + servo(n, r, r.uniform(700, 800), .1, .16, .2) * .14
    if lame: y += scrape(n, 500, 5200, r, .2, .3, 45) * 1.1 + servo(n, r, 330 * r.uniform(.9, 1.1), .16, .36, .9) * .5 + clack(n, 420, r, .47, .03, 9, .5) * .4
    return out(y, i, .9)
def sentinel_voice(kind, i, sick=False):
    """what is left of 'How may I help you?'. spot: two falling tones. flank: a question passed along. reload: a held click. hurt: the chime breaks. lost: the same question, slower"""
    r = rng('sn', kind, i, sick); n = N(dict(spot=.75, flank=.5, reload=.5, hurt=.45, lost=1.1, down=.6)[kind]); d = r.integers(-1, 2) * .15
    if kind == 'spot': y = chime(n, 81 + d, .0, .16) + chime(n, 76 + d, .15, .26) + chime(n, 64 + d, .15, .2) * .5
    if kind == 'flank': y = sum(chime(n, m + d, k * .062, .05) for k, m in enumerate(((76, 81, 79), (81, 76, 83), (79, 83, 76))[i % 3])) * .8
    if kind == 'reload': y = chime(n, 69 + d, .0, .06) * .7 + clack(n, 1900, r, .08, .012, 8) * .8 + servo(n, r, 900, .12, .22) * .5 + clack(n, 1200, r, .36, .02, 9) * .9
    if kind == 'hurt': y = chime(n, 78 + d, 0, .12, -.3) + crush(chime(n, 74, .03, .2, -.5), 9, 3) * .8 + zap(n, r, .01, .2, 700) * 1.6
    if kind == 'lost': y = chime(n, 76 + d, .0, .2) * .8 + chime(n, 81 + d, .34, .4, .02) * .7
    if kind == 'down': y = chime(n, 69 + d, 0, .14) * .6 + chime(n, 69 + d, .18, .2) * .4
    if sick: t = T(n); w = np.interp(t + .012 * np.sin(2 * np.pi * 7 * t) + .05 * t, t, y); y = crush(w, 14, 3) * (np.sin(2 * np.pi * 11 * t + r.uniform(0, 6)) > -.55) + zap(n, r, .05, n / SR - .1, 260) * .8
    y = peak(y, 1100, 4, 1.); return out(y, i, .9, .3, 'hall', .08)
def sn_core(r, n):
    v = lambda a, s=.06: a * r.uniform(1 - s, 1 + s); core, g = blast(n, r, v(.0007), v(.8), v(.0032), v(340), v(92), v(.008), v(.022), v(.7), v(.015), v(.7), v(.014), (1500, 4600)); t = T(n)
    coil = np.sin(2 * np.pi * np.cumsum(v(3300) * np.exp(-t / .035) + 420) / SR) * env(n, .0004, .030) * .5; ring = modal(n, [v(870), v(1390), v(2240)], [.02, .015, .011], [1, .8, .5], r, .0003, .0005)                       # a coil gun, not a powder gun: 'tsew' under a flat crack
    return core * .75 + g.mean(1) * 1.1 + coil + ring * .35 + clack(n, v(2100), r, v(.05), .012, 8) * .16
def sn_near(i): r = rng('sn near', i); n = N(.5); x = sn_core(r, n); w = conv(x, space('avenue', i))[:n].mean(1); return finish(norm(clip(norm(transient(mb(peak(hp(x, 80), 1500, 3, .8) + w * .14, ((-14, 2.5, 1), (-16, 3, 3), (-18, 2.5, 3))), .7), 2.2)), .95), .15)
def sn_far(i):
    r = rng('sn far', i); n = N(1.5); x = pad(sn_core(r, N(.5)), n); w = conv(x, space('avenue', 10 + i))[:n].mean(1); y = lp(x, 2400) * .8 + lp(w, 1700) * 1.1 + sweep(n, 140, 66, .03) * env(n, .003, .06) * .4; return finish(norm(clip(norm(comp(hp(y, 60), -20, 2.5, .003, .15, 3), 1.3)), .92), .4)
def m_fall(i):
    """a sentinel switched off: motors run down, the frame folds onto stone, one last polite tone sinks"""
    r = rng('m fall', i); n = N(1.7); t = T(n); f = 620 * np.exp(-t / .33) + 38; p = 2 * np.pi * np.cumsum(f) / SR; y = (np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sign(np.sin(p))) * env(n, .01, .3) * .5 + zap(n, r, 0, .3, 900) * 1.4
    for at, g in ((.16, .5), (.34 + r.uniform(0, .06), 1.), (.55 + r.uniform(0, .08), .5), (.72, .25)): y += (clack(n, r.uniform(380, 700), r, at, .045, 14, .8) * .9 + body(n, r, r.uniform(62, 80), .08, at) * 2. + bp(noise(n, r), 200, 1800) * env(n, .001, .03, at) * 1.4 + grains(n, 16, r, at, .06, (2000, 8000), .002, .25)) * g
    y += chime(n, 72, .62, .5, -.35) * .22; return out(y, i, .95, .12, 'hall', .2)
# ---------------------------------------------------------------- scout
def sc_fly(sec=4.):
    n = N(sec); r = rng('sc fly'); t = T(n); y = np.zeros(n)
    for f, a, m in ((186, .5, 3), (189.5, .5, 5), (194, .45, 2), (197.5, .4, 7)): p = 2 * np.pi * f * t + 1.1 * np.sin(2 * np.pi * m / sec * t); y += a * (np.sin(p) + .55 * np.sin(2 * p + 1) + .35 * np.sin(3 * p) + .2 * np.sin(5 * p))
    y = y * .5 + cfilt(noise(n, r), cbp(1800, 7000)) * (.6 + .4 * np.sin(2 * np.pi * 186 * t)) * .5 + (np.sin(2 * np.pi * 3125 * t) + .6 * np.sin(2 * np.pi * 3141 * t)) * .06; return norm(y, .7)
CALL = 3.
def sc_call(i=0):
    """the call. A clean tone climbs two octaves in exactly three seconds while its pulse runs faster and faster: you can hear how much time is left"""
    n = N(CALL + .12); t = T(n); x = np.clip(t / CALL, 0, 1); f = 392 * 4 ** (x ** 1.25); p = 2 * np.pi * np.cumsum(f) / SR; rate = 4 * 5.5 ** x; q = np.cumsum(rate) / SR; g = .28 + .72 * np.clip(np.sin(2 * np.pi * q) * 3 + .8, 0, 1)
    y = np.sin(p) + .5 * np.sin(2 * p + .4) * (.3 + .7 * x) + .32 * np.sin(3 * p) * x + .5 * np.sin(p * 1.5) * x ** 2 + .45 * np.sin(p * 2 ** (1 / 12)) * x ** 3; e = (.35 + .65 * x ** .8) * np.clip(t / .02, 0, 1) * np.clip((CALL + .03 - t) / .03, 0, 1)
    y = sat(y * g * .6, 1.4) * e; w = conv(y, space('avenue', 71))[:n].mean(1); return finish(norm(clip(norm(y + w * .10), 1.05)), .04) * .92
def sc_done(i=0): n = N(1.1); y = sum(chime(n, m, k * .11, .12) for k, m in enumerate((91, 91, 91))) + sum(chime(n, m, .36, .3) for m in (79, 86)) * .8; return out(y, 0, .9, .35, 'avenue', .1)
def sc_cut(i):
    r = rng('sc cut', i); n = N(.5); t = T(n); f = 1400 * np.exp(-t / .12) + 120; y = crush(np.sin(2 * np.pi * np.cumsum(f) / SR), 7, 3) * env(n, .001, .12) * .9 + zap(n, r, 0, .22, 1000) * 1.5 + clack(n, 1600, r, .001, .02, 9) * .7; return out(y, i, .94, .12)
def sc_fall(i):
    r = rng('sc fall', i); n = N(1.3); t = T(n); f = (190 * np.exp(-t / .5) + 40) * (1 + .05 * np.sin(2 * np.pi * 13 * t)); p = 2 * np.pi * np.cumsum(f) / SR; y = sat(np.sin(p) + .6 * np.sin(3 * p) + .4 * np.sin(7 * p), 2) * env(n, .005, .28) * .5
    for at, g in ((.5, 1.), (.64, .5), (.75, .28), (.83, .15)): y += (clack(n, r.uniform(1100, 1600), r, at, .03, 12, 1.) + body(n, r, 170, .02, at) + grains(n, 14, r, at, .05, (3000, 10000), .002, .3)) * g
    return out(y, i, .93, .12, 'hall', .15)
# ---------------------------------------------------------------- hunter
def hn_claw(i):
    """one paw: three claws a few milliseconds apart, a hard pad, then the tips drag off. Four paws at a run make the rattle you learn"""
    r = rng('hn claw', i); n = N(.2); y = body(n, r, 128, .018, .004) * .8; at = .001
    for k in range(3): y += clack(n, r.uniform(2300, 4200), r, at, .010, 7, 1., .4) * r.uniform(.5, 1) + modal(n, [r.uniform(5200, 7800)], [.02], [.25], r, at); at += r.uniform(.004, .013)
    return out(y + scrape(n, 3000, 12000, r, .035, .05, 260) * .5, i, .9, .1, 'small', .03)
def hn_breath(i):
    """air dragged through a throttle and pushed out: an intake, a valve, an exhaust, over a motor idling too fast"""
    r = rng('hn breath', i); n = N(1.15); t = T(n); v = lambda a: a * r.uniform(.92, 1.08); a = np.sin(np.pi * np.clip(t / .42, 0, 1)) ** 1.3 * (t < .42); b = np.clip((t - .5) / .03, 0, 1) * np.exp(-np.maximum(0, t - .53) / .16); mot = np.abs(np.sin(2 * np.pi * v(27) * t)) ** 2
    y = bp(noise(n, r), v(900), v(2600), 2) * a * (.5 + .5 * mot) * 1.6 + bp(noise(n, r), v(1700), v(3100), 2) * a * .5 + clack(n, 1500, r, .47, .012, 8) * .35 + bp(noise(n, r), v(300), v(1250), 2) * b * (.45 + .55 * mot) * 2.6 + bp(noise(n, r), 2600, 5200) * b * .3
    g = np.cumsum(v(54) * (1 + .25 * a - .15 * b)) / SR; y += lp(sat(np.sin(2 * np.pi * g) + .8 * np.sin(4 * np.pi * g), 3), 420) * (a + b) * .35; return out(y, i, .9, .12, 'hall', .1)
def hn_spot(i):
    """found you: a ratchet winds down through the chest. Not an animal, but the body does not know that"""
    r = rng('hn spot', i); n = N(1.); t = T(n); rate = 74 * np.exp(-t / .75) * (1 + .12 * np.sin(2 * np.pi * 5.3 * t + i)); q = np.cumsum(rate) / SR; k = np.diff(np.floor(q), prepend=0) > 0; e = np.zeros(n); e[k] = r.uniform(.5, 1, k.sum()); h = modal(N(.08), [142, 318, 640, 1180, 2100], [.012, .01, .008, .006, .004], [1, 1, .9, .7, .4], r, 0, .0004)
    y = S.fftconvolve(e, h)[:n] * np.clip(t / .05, 0, 1) * np.exp(-np.maximum(0, t - .35) / .3); f = np.interp(t, [0, .25, 1.], [420, 760, 330]); y = norm(y) + bp(noise(n, r), 500, 2400) * np.clip(t / .08, 0, 1) * np.exp(-t / .3) * .7 + sat(np.sin(2 * np.pi * np.cumsum(f * .5) / SR), 3) * env(n, .06, .3) * .16; return out(y, i, .94, .2, 'hall', .15)
def hn_leap(i):
    """the coil lets go: .16 s of tightening, a crack from four legs at once, then air. The first part is the player's chance to dodge"""
    r = rng('hn leap', i); n = N(.95); t = T(n); x = np.clip(t / .16, 0, 1); f = 260 * 5 ** x; y = sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR), 2.) * x ** 1.5 * (t < .165) * .6
    for k in range(4): y += clack(n, r.uniform(700, 1300), r, .163 + .004 * k, .02, 9, 1.) * .6
    y += body(n, r, 96, .05, .163) * 1.6 + bp(noise(n, r), 600, 5200) * np.exp(-((t - .30) / .085) ** 2) * 1.5 + scrape(n, 2500, 11000, r, .165, .05, 240) * .8 + servo(n, r, 1500, .17, .5, .3) * .4; return out(y, i, .95, .15, 'hall', .15)
def hn_bite(i): r = rng('hn bite', i); n = N(.5); y = clack(n, 860, r, .001, .03, 12, 1.) + clack(n, 1900, r, .014, .02, 9) * .7 + body(n, r, 84, .06, .002) * 1.8 + scrape(n, 1800, 9000, r, .01, .16, 150) * 1.1 + servo(n, r, 1150, .02, .25, .5) * .4; return out(y, i, .95, .1)
def hn_fall(i):
    r = rng('hn fall', i); n = N(1.4); t = T(n); f = 980 * np.exp(-t / .22) + 60; y = sat(np.sin(2 * np.pi * np.cumsum(f * (1 + .06 * np.sin(2 * np.pi * 31 * t))) / SR), 2.5) * env(n, .003, .22) * .6 + zap(n, r, 0, .35, 900) * 1.3 + bp(noise(n, r), 500, 2600) * env(n, .02, .25, .1) * .7 * np.exp(-t / .4)
    for k in range(9): at = .22 + r.exponential(.16); y += clack(n, r.uniform(600, 2600), r, min(at, 1.1), .025, 9, 1.) * r.uniform(.25, .9)
    y += body(n, r, 88, .07, .24) * 1.8; return out(y, i, .95, .14, 'hall', .2)
# ---------------------------------------------------------------- reaper
def rp_step(i):
    r = rng('rp step', i); n = N(1.05); y = servo(n, r, 210, 0, .2, .5) * .35 + sat(np.concatenate([np.zeros(N(.12)), sweep(n - N(.12), 150, 42, .05)]) * env(n, .002, .11, .12) * 2.5, 3.5) * .55 + bp(noise(n, r), 90, 900, 1) * env(n, .001, .055, .12) * 6 + clack(n, 240, r, .121, .07, 14, .8) * 1.3 + grains(n, 60, r, .125, .16, (900, 7000), .003, .34) + clack(n, r.uniform(500, 600), r, .19, .05, 10) * .22 + bp(noise(n, r), 1400, 6000) * env(n, .03, .12, .36) * .3; return out(y, i, .96, .12, 'hall', .2, 1.5)
def rp_idle(sec=6.):
    """a reactor that breathes once every three seconds, four plates ticking over it"""
    n = N(sec); r = rng('rp idle'); t = T(n); b = .5 + .5 * np.sin(2 * np.pi * 2 / sec * t - 1.5); y = sat(sum(a * np.sin(2 * np.pi * round(f * sec) / sec * t + r.uniform(0, 6)) for f, a in ((36, .35), (54, .35), (72, .5), (108.5, .55), (163, .45), (217, .35), (326, .2))), 2.6) * (.35 + .65 * b) + cfilt(noise(n, r), cbp(160, 1100)) * b ** 2 * 1.9 + cfilt(noise(n, r), cbp(1500, 5000)) * b ** 4 * .5
    for k in range(10): m = N(.2); cadd(y, clack(m, r.uniform(500, 1200), r, 0, .03, 9) * r.uniform(.05, .16), r.integers(n))
    return norm(y, .8)
CHARGE = 1.6
def rp_charge(i=0):
    """the only time its core is open. Fifths stacked on a climb from the floor, relays closing one after another, then a breath of nothing before it fires"""
    r = rng('rp charge'); n = N(CHARGE); t = T(n); x = t / CHARGE; f = 48 * 9 ** (x ** 1.15); p = 2 * np.pi * np.cumsum(f) / SR; y = sat(np.sin(p) + .7 * np.sin(1.5 * p) + .6 * np.sin(2 * p + 1) + .45 * np.sin(3 * p) * x + .4 * np.sin(4.02 * p) * x ** 2, 1.8) * (.25 + .75 * x) * (1 - .35 * x * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(9 + 26 * x) / SR)))
    y += zap(n, r, .3, CHARGE - .3, 700) * 2.4 * x ** 2 + hp(noise(n, r), 3000) * x ** 4 * .5
    for k in range(6): y += clack(n, 420 + 110 * k, r, .12 + CHARGE * (1 - .72 ** (k + 1)) * .82, .03, 10) * .55
    y *= np.clip((CHARGE - .07 - t) / .012, .0, 1); return out(y, 0, .95, .1, 'hall', .01, 1.4)
def rp_near(i):
    r = rng('rp near', i); n = N(.9); v = lambda a, s=.05: a * r.uniform(1 - s, 1 + s); core, g = blast(n, r, v(.0026), v(.9), v(.006), v(150), v(36), v(.035), v(.11), v(1.), v(.05), v(.8), v(.03), (800, 4200)); t = T(n); y = core + g.mean(1) * 1.2 + sat(np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-t / .07) + 90) / SR), 3) * env(n, .001, .1) * .5 + clack(n, 300, r, .09, .07, 14) * .4 + zap(n, r, .02, .4, 500) * .9
    y += hp(noise(n, r), 1200) * env(n, .00005, .004) * 3; y = shelf(y, 110, -5, False); return finish(norm(clip(norm(transient(mb(y, ((-12, 2.4, 3), (-15, 3, 3), (-18, 2.2, 3))), .7), 2.2)), .96), .25)
def rp_far(i): r = rng('rp far', i); n = N(2.); x = pad(rp_near(i), n); w = conv(x, space('avenue', 40 + i))[:n].mean(1); return finish(norm(clip(norm(comp(lp(x, 1300) * .8 + lp(w, 1100) * 1.1 + sweep(n, 90, 34, .06) * env(n, .004, .16) * .8, -20, 2.5, .003, .2, 3), 1.3)), .94), .5)
def rp_plate(i):
    """armour torn off: the bolt shears, the plate rings, and it lands"""
    r = rng('rp plate', i); n = N(1.5); f = np.sort(np.exp(r.uniform(np.log(230), np.log(6500), 24))); y = clack(n, 1500, r, 0, .012, 9, 1.) * 1.2 + bp(noise(n, r), 300, 4000) * env(n, .0005, .035) * 2 + scrape(n, 500, 5200, r, .01, .22, 55) * 1.5 + norm(modal(n, f, .22 * (300 / f) ** .5, r.uniform(.3, 1, 24), r, .004, .0005), .9)
    for at, g in ((.62 + r.uniform(0, .08), 1.), (.84, .5), (.97, .3), (1.06, .18)): y += (norm(modal(n, f * 1.07, .10 * (300 / f) ** .5, r.uniform(.3, 1, 24), r, at, .0006), .8) + body(n, r, 110, .04, at) + bp(noise(n, r), 500, 5000) * env(n, .0005, .015, at)) * g
    return out(y, i, .96, .14, 'hall', .25, 1.5)
def rp_stagger(i):
    r = rng('rp stagger', i); n = N(1.6); t = T(n); f = np.interp(t, [0, .2, .9, 1.6], [330, 92, 128, 40]); y = sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .7 * np.sin(3 * np.pi * np.cumsum(f) / SR), 3) * env(n, .004, .5) * .8 + zap(n, r, 0, .8, 800) * 1.6 + pad(rp_step(3), n) * .9 + scrape(n, 180, 1900, r, .1, .7, 24) * 1.3; return out(y, i, .95, .15, 'hall', .3, 1.4)
def rp_death(i=0):
    """four seconds: the reactor loses its breath, plates let go, eight tonnes sit down, and then one small polite chime"""
    r = rng('rp death'); n = N(4.8); t = T(n); f = 210 * np.exp(-t / .8) + 24; p = 2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 6 * t) * np.exp(-t))) / SR; y = sat(np.sin(p) + .8 * np.sin(1.5 * p) + .6 * np.sin(3 * p), 3) * env(n, .003, 1.) * .9 + zap(n, r, 0, 1.7, 700) * 1.7
    for at, g in ((.03, .8), (.55, .5), (.95, .7)): y += pad(np.concatenate([np.zeros(N(at)), rp_plate(int(at * 10))]), n) * g * .7
    m = n - N(1.75); y[N(1.75):] += sat(sweep(m, 110, 27, .08) * env(m, .002, .5) * 1.6, 2) * 2.2 + bp(noise(m, r), 50, 900, 1) * env(m, .001, .22) * 4 + grains(m, 160, r, .01, .4, (700, 7000), .004, .4); y += chime(n, 69, 3.15, .7, -.1) * .3; return out(y, 0, .97, .16, 'hall', .5, 1.6)
# ---------------------------------------------------------------- pulse grenade, shields, charges
def emp_throw(i): r = rng('emp throw', i); n = N(.6); t = T(n); x = np.clip(t / .6, 0, 1); y = cloth(n, r, 0, .2, 1.3) + clack(n, 2100, r, .02, .012, 8) * .7 + bp(noise(n, r), 500, 3000) * np.exp(-((t - .12) / .05) ** 2) * 1.2 + np.sin(2 * np.pi * np.cumsum(700 * 3 ** x) / SR) * env(n, .05, .4, .05) * .16 * (.5 + .5 * np.sin(2 * np.pi * 24 * t)); return out(y, i, .9, .06)
def emp_bounce(i): r = rng('emp bounce', i); n = N(.3); y = clack(n, r.uniform(1300, 1700), r, .001, .03, 10, 1.) + body(n, r, 230, .012) * .8 + modal(n, [2620, 4380], [.09, .06], [.2, .13], r); return out(y, i, .9, .1)
def emp_burst(i):
    """air sucked in for 60 ms, one clean blue thump, then every circuit near it screaming and going quiet"""
    r = rng('emp burst', i); n = N(2.1); t = T(n); at = .06; o = []
    for c in (0, 1):
        y = bp(noise(n, r), 400, 7000) * np.where(t < at, (t / at) ** 3, 0) * 1.6 + sat(sweep(n, 260, 36, .06) * env(n, .001, .24, at) * 1.6, 2.) * 1.5 + hp(noise(n, r), 1500) * env(n, .0002, .012, at) * 2.4 + bp(noise(n, r), 180, 2600) * env(n, .001, .07, at) * 2.4 + zap(n, r, at + .02, 1.1, 900, (2000, 11000)) * 2.2
        f = np.array([1244.5, 1864.7, 2489, 3322]) * (1 + .002 * c); y += modal(n, f, [.5, .4, .3, .2], [.35, .3, .2, .12], r, at, .001) * np.exp(-t / .6); o.append(y)
    y = np.stack(o, 1); w = conv(y, space('hall', 77))[:n]; return finish(norm(clip(norm(y + w * .2), 1.5)), .4) * .97
def emp_none(i=0): n = N(.3); y = chime(n, 64, 0, .05) + chime(n, 60, .09, .07); return out(y, 0, .7, .08)
def stun(i): r = rng('stun', i); n = N(1.2); t = T(n); y = zap(n, r, 0, 1.1, 420) * 2 + crush(np.sin(2 * np.pi * np.cumsum(520 * np.exp(-t / .5) + 70) / SR), 11, 3) * env(n, .004, .4) * .5; return out(y, i, .92, .1)
def shield_hit(i): r = rng('shield hit', i); n = N(.45); f = r.uniform(.96, 1.04) * np.array([617, 926, 1391, 2093, 3140]); y = modal(n, f, [.09, .07, .05, .035, .02], [1, .8, .6, .4, .25], r, 0, .0003) + zap(n, r, 0, .1, 1200) * 1.3 + body(n, r, 180, .015); return out(y, i, .92, .1)
def shield_break(i=0): r = rng('shield break'); n = N(1.3); y = np.zeros(n); [y.__iadd__(modal(n, [q, q * 1.49, q * 2.22], [.07, .05, .03], [1, .6, .3], r, min(.9, r.exponential(.12)), .0003) * r.uniform(.1, .5)) for q in np.exp(r.uniform(np.log(900), np.log(7000), 46))]; y = norm(y) + hp(noise(n, r), 1200) * env(n, .0003, .04) * 1.6 + sat(sweep(n, 420, 60, .1) * env(n, .001, .15), 2) + zap(n, r, 0, .5, 900) * 1.4; return out(y, 0, .95, .15, 'hall', .2)
def flush_beep(i=0): n = N(.12); return out(chime(n, 88, 0, .03, a=.001) + chime(n, 100, 0, .02, a=.001) * .5, 0, .85, .06)
def flush_burst(i): r = rng('flush burst', i); n = N(1.3); y = sat(sweep(n, 210, 52, .04) * env(n, .001, .09) * 2, 3) * .7 + bp(noise(n, r), 160, 3400) * env(n, .0005, .07) * 5 + hp(noise(n, r) * env(n, .00005, .006), 1500) * 2.4 + grains(n, 90, r, .02, .22, (900, 8000), .003, .4); return out(y, i, .96, .16, 'hall', .25, 1.8)
