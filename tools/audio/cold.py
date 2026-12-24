"""The prologue, a hospital in a power cut, heard from one metre fifteen. A child hears the floor, the undersides of things, and everything that grown-ups have stopped noticing: which of the eleven is awake, that the pump has changed its note, that the clock has not.
ward      breath, a peristaltic pump, a clock on the wall, a cheap television, snow against tall windows. Then the current goes, and it turns out that half of what you called quiet was fans
porters   built to be liked: a soft hub motor, wide grey tyres on lino, two notes when it notices you. Nothing about the sound is a threat. That is what is wrong with it
kitchens  six fridges that have been told to be ovens: a compressor's hum with an element's roar on top, and steam where a person has to pass
plant     cold iron, and one machine that nobody can talk to. It is the only honest noise in the building
Everything here is dry and close; the rooms are in the convolvers."""
from metro import *
C0DIR = V1.VDIR + '/c0'; RC = {}
def raw0(k, tail=.05): x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{C0DIR}/{k}.flac', '-af', 'aresample=48000:filter_size=64', '-f', 'f32le', '-ac', '1', '-'], capture_output=True, check=True).stdout, '<f4').astype(float); return hp(np.concatenate([np.zeros(N(.02)), x, np.zeros(N(tail))]), 60)
def room0(kind, seed=0):
    """rooms of the prologue"""
    if (kind, seed) in RC: return RC[kind, seed]
    o = []
    for c in range(2):
        r = rng('cold-ir', kind, seed, c); j = lambda a: a * r.uniform(.94, 1.06)
        if kind == 'ward': y = .5 * diffuse(1.3, (1.25, 1.1, .95, .85, .72, .5, .28), r, .009) + taps(1.3, [(j(.0195), .5, 7000), (j(.031), .42, 6000), (j(.043), .36, 5200), (j(.072), .24, 3800), (j(.108), .14, 2600)], r)      # fourteen by twenty, plaster and lino, eleven mattresses to eat it
        if kind == 'corridor': y = .5 * diffuse(2.4, (1.9, 1.95, 1.9, 1.7, 1.3, .8, .4), r, .012) + taps(2.4, [(j(.0128) * k, .62 * .76 ** k, 8500 * .86 ** k + 400) for k in range(1, 9)] + [(j(.088), .34, 3800), (j(.176), .22, 2600), (j(.264), .12, 1700)], r) * 1.05      # hard on both sides: a small slap that hurries, and the far doors a moment later
        if kind == 'hall': y = .6 * diffuse(1.9, (1.6, 1.55, 1.45, 1.3, 1.05, .7, .36), r, .016) + taps(1.9, [(j(.026), .5, 7000), (j(.042), .42, 6000), (j(.066), .3, 4600), (j(.11), .2, 3000)], r)
        if kind == 'kitchen': y = .5 * diffuse(1.5, (1.05, 1.1, 1.2, 1.25, 1.1, .8, .45), r, .006) + taps(1.5, [(j(.0095), .5, 11000), (j(.021), .5, 10000), (j(.034), .4, 8500), (j(.058), .28, 6800), (j(.09), .16, 5000)], r) + modal(N(1.5), [418, 733, 1190, 1840], [.35, .28, .2, .12], [.010, .010, .008, .006], r)      # tile and steel: it rings where a ward would soak
        if kind == 'plant': y = .6 * diffuse(2.7, (2.9, 2.7, 2.4, 1.9, 1.35, .75, .36), r, .02) + taps(2.7, [(j(.028), .55, 6500), (j(.051), .45, 5200), (j(.082), .34, 4000), (j(.14), .24, 2800), (j(.23), .14, 1900)], r) * 1.1 + modal(N(2.7), [96, 154, 233, 371, 540], [.8, .7, .5, .4, .3], [.013, .013, .011, .008, .006], r)      # low concrete with two boilers standing in it
        if kind == 'cab': y = space('cab', 9)[:, c]
        o.append(finish(hp(y, 45), .06))
    y = np.stack(o, 1); RC[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return RC[kind, seed]
def fin0(x, g=.08, kind='ward', pk=.92, fade=.05, drive=1.08): w = conv(x, room0(kind))[:len(x)].mean(1); return finish(norm(clip(norm(x + w * g, drive))), fade) * pk
def light(x, g=-7, f=130): return peak(shelf(norm(x), f, g, False), 900, 4, .6)      # less floor, more iron: a phone has to hear it too
def at_(x, a, n): return pad(np.concatenate([np.zeros(N(a)), x]), n)
def buzz(n, f, r, h=((1, 1.), (2, .5), (3, .35), (4, .2), (6, .12), (8, .06))): t = T(n); return sum(a * np.sin(2 * np.pi * np.round(f * k * n / SR) * SR / n * t + r.uniform(0, 6)) for k, a in h)      # every partial fits the loop
# ---------------------------------------------------------------- feet
def slip(kind, i):
    """a child of eight in slippers one size too big: the heel lands, the sole slaps after it, and the toe is dragged"""
    r = rng('slip', kind, i); n = N(.42); lag = r.uniform(.045, .07); y = body(n, r, r.uniform(135, 170), .018, .002) * .7
    if kind == 'lino': y += bp(noise(n, r), 380, 2600, 1) * env(n, .002, .010, .003) * 1.0 + bp(noise(n, r), 700, 3600, 1) * env(n, .001, .009, lag) * 1.2 + body(n, r, 230, .010, lag) * .45 + scrape(n, 900, 4200, r, lag + .03, r.uniform(.07, .11), 60) * .5
    if kind == 'tile': y += clack(n, r.uniform(1000, 1300), r, .003, .007, 6, .7, .4) * .22 + bp(noise(n, r), 600, 4400, 1) * env(n, .001, .009, lag) * 1.4 + body(n, r, 260, .009, lag) * .4 + scrape(n, 1300, 5800, r, lag + .03, .08, 90) * .5 + grains(n, 5, r, lag, .03, (3500, 9000), .0012, .10)
    if kind == 'metal': f, k, a = modes(r.uniform(150, 200), 12, r, .1, 1., .10, .4); y += norm(modal(n, f, k, a, r, .004, .0022), .6) * .8 + bp(noise(n, r), 600, 3600, 1) * env(n, .001, .010, lag) * .9 + modal(n, f[2:7] * 1.01, k[2:7], a[2:7], r, lag, .0012) * .25
    if kind == 'stone': y += bp(noise(n, r), 320, 2600, 1) * env(n, .002, .011, .003) * 1.1 + bp(noise(n, r), 600, 3400, 1) * env(n, .001, .009, lag) * .9 + scrape(n, 1200, 6500, r, lag + .02, .09, 80) * .55 + grains(n, 16, r, lag, .04, (1800, 7500), .0015, .18)
    if kind == 'wood': y += modal(n, np.array([172, 268, 415]) * r.uniform(.95, 1.05), [.04, .03, .02], [.5, .3, .15], r, .004, .002) + bp(noise(n, r), 500, 3000, 1) * env(n, .001, .009, lag) * .9
    return fin0(y, .03)
def nurse(i):
    """Grace's shoes: crepe rubber, twelve hours in. Weight first, hardly any edge, and every few steps the lino lets go with a small kiss"""
    r = rng('nurse', i); n = N(.44); q = r.uniform(.09, .13); y = body(n, r, r.uniform(92, 112), .030, .003) * 1.1 + bp(noise(n, r), 240, 1700, 1) * env(n, .004, .016, .004) * .9 + bp(noise(n, r), 400, 2400, 1) * env(n, .003, .012, q) * .5
    if i % 3 == 0: t = np.clip((T(n) - q - .02) / .06, 0, 1); f = r.uniform(880, 1150) * (1 + .5 * t); y += np.sin(2 * np.pi * np.cumsum(f) / SR + 1.4 * np.sin(2 * np.pi * np.cumsum(f * .5) / SR)) * np.sin(np.pi * t) ** 2 * .14
    return fin0(y + cloth(n, r, .02, .22, .20), .04)
def hop(i=0): r = rng('hop'); n = N(.3); return fin0(cloth(n, r, 0, .2, .8) + pad(slip('lino', 20), n) * .5, .03, pk=.8)
def hopland(i): r = rng('hopland', i); n = N(.5); return fin0(body(n, r, 105, .05, .003) * 1.6 + pad(slip('lino', 30 + i), n) * 1.2 + at_(slip('lino', 40 + i), .03, n) + cloth(n, r, .03, .25, .5), .05)
# ---------------------------------------------------------------- the ward
def breath(r, dur, tone_=0., rough=.0):
    """one breath of a sleeper: in through the nose, a turn, and out longer. tone_ is the bit of voice an old man has in it"""
    n = N(dur); t = T(n) / dur; i = np.sin(np.pi * np.clip(t / .38, 0, 1)) ** 1.4; o = np.sin(np.pi * np.clip((t - .44) / .50, 0, 1) ** .72) ** 1.3; a = bp(noise(n, r), 900, 3200, 1) * i * .8 + bp(noise(n, r), 420, 1700, 1) * o; a = peak(a, r.uniform(700, 1100), 5, 1.6)
    if rough: f = 27 + 6 * np.sin(2 * np.pi * .8 * T(n)); p = (np.cumsum(f) / SR) % 1; a += bp(np.exp(-p * 9) * (.7 + .3 * noise(n, r)), 160, 1300, 1) * i * rough * 2.2
    if tone_: f = r.uniform(105, 130) * (1 - .12 * t); a += lp(sat(np.sin(2 * np.pi * np.cumsum(f) / SR), 2), 600, 1) * o ** 2 * tone_
    return a
def b_ward():
    """24 s: ten people asleep and one who is not. Each has a length of breath of their own, so the room is never in step. Under them water going round in old iron"""
    n = N(24); r = rng('b ward'); o = wide(n, r, cbp(70, 420, 1)) * clfo(n, (1, 2, 3), r, .6, 1)[:, None] * .10
    for k, (c, p, g, tn, ro) in enumerate(((6, -.8, .30, 0, 0), (5, .75, .34, .05, .5), (7, -.35, .20, 0, 0), (6, .3, .18, 0, 0), (8, .95, .16, 0, 0), (5, -.95, .22, .04, .0), (7, .55, .14, 0, 0), (9, -.6, .10, 0, 0))):
        for q in range(c): d = 24 / c; cadd(o, pan(breath(r, d * r.uniform(.76, .86), tn, ro if q % 3 else ro * .4), p), N(d * q + k * .53 + r.uniform(0, .2)), g * r.uniform(.8, 1.05))
    w = bubbles(n, 260, r, 0, 23.8, (240, 900), .4, (.004, .012)); o += pan(lp(w, 1200), -.7) * .05 + pan(cfilt(noise(n, r), cbp(300, 900, 1)), -.8) * .025
    return norm(o * .6 + cconv(o, room0('ward')) * .45, .8)
def b_snow():
    """20 s: wind on nine tall windows. The sashes have two notes in them and find each in turn; the snow itself is a dry tick, a thousand at once, only when a gust leans on the glass"""
    n = N(20); r = rng('b snow'); t = np.arange(n) / n; g = clfo(n, (1, 2, 3, 5), r, .12, 1.) ** 1.5; o = wide(n, r, cbp(60, 340, 1)) * (.25 + g)[:, None] * .7
    for f, p, ph in ((292, -.6, 0), (347, .5, 2.1), (438, -.1, 4.)):
        e = np.clip(g - .35, 0, 1) ** 1.3 * (.5 + .5 * np.sin(2 * np.pi * 2 * t + ph)); q = np.fft.irfft(np.fft.rfft(noise(n, r)) * np.exp(-((np.fft.rfftfreq(n, 1 / SR) - f) / 9) ** 2), n); o += pan(norm(q, 1.) * e, p) * .11
    s = np.zeros(n)
    for _ in range(2600):
        i = r.integers(n)
        if r.random() < g[i] ** 1.6: m = 90; cadd(s, r.standard_normal(m) * np.exp(-np.arange(m) / r.uniform(6, 26)), i, r.uniform(.1, 1) ** 2)
    o += np.stack([cfilt(s, cbp(3200, 9500, 1)), cfilt(np.roll(s, 9111), cbp(3200, 9500, 1))], 1) * .16
    for k in range(3): cadd(o, pan(clack(N(.3), 240, r, 0, .03, 9, .5) * .5 + body(N(.3), r, 95, .03), (-1) ** k * .6), N((3.1, 9.7, 15.9)[k]), .10)
    return norm(o, .8)
def pump_mains():
    """6 s: bed six. A small motor, three rollers going round on a silicone tube (squeeze, squeeze, squeeze), and a click when the ratchet passes. Mains hum in the case. You could sleep to it, and he has, for nine nights"""
    n = N(6); r = rng('pump'); t = T(n); y = buzz(n, 100, r) * .10 + (np.sin(2 * np.pi * 196 * t) + .4 * np.sin(2 * np.pi * 392 * t)) * .05 * (.7 + .3 * np.sin(2 * np.pi * 1.5 * t))
    for k in range(9): m = N(.55); e = np.sin(np.pi * np.clip(T(m) / .5, 0, 1)) ** 2; cadd(y, bp(noise(m, r), 240, 1250, 1) * e * .55 + np.sin(2 * np.pi * np.cumsum(118 + 26 * e) / SR) * e * .16, N(k * 6 / 9)); cadd(y, clack(N(.2), 1650 if k % 3 else 1420, r, 0, .010, 7) * .30 + body(N(.2), r, 260, .010) * .3, N(k * 6 / 9 + .53), 1. if k % 3 == 0 else .55)
    return norm(y, .8)
def pump_batt():
    """6 s: the same pump on its battery. The hum has gone, the motor is a third slower and works for it, and one click in three hangs before it falls"""
    n = N(6); r = rng('pump b'); t = T(n); y = np.sin(2 * np.pi * 131 * t + 1.2 * np.sin(2 * np.pi * 1. * t)) * .035
    for k in range(6): m = N(.8); e = np.sin(np.pi * np.clip(T(m) / .74, 0, 1)) ** 2; f = 88 + 17 * e; cadd(y, bp(noise(m, r), 220, 900, 1) * e * .5 + (np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 7) / SR) * .4) * e * .22, N(k)); cadd(y, clack(N(.2), 1500 if k % 3 else 1290, r, 0, .012, 7) * .32 + body(N(.2), r, 240, .012) * .3, N(k + (.80 if k % 3 else .88)), 1. if k % 3 == 0 else .6)
    return norm(y, .8)
def pump_beep(i=0): n = N(.5); return fin0(chime(n, 86, 0, .05, a=.002) + chime(n, 86, .16, .05, a=.002) * .8, .1)      # forty minutes
def wclock(i):
    """a school clock over the door: tin case, thin hand. The tick is a pawl, the tock is the same pawl coming home"""
    r = rng('wclock', i); n = N(.25); f = 2350 if i % 2 == 0 else 1980; return fin0(clack(n, f, r, .002, .006, 6) * .7 + body(n, r, 420 if i % 2 == 0 else 360, .009, .002) * .55 + modal(n, [780, 1240], [.03, .02], [.14, .08], r, .003), .10)
def wclock_stop(i=0): r = rng('wclock stop'); n = N(1.5); return fin0(at_(wclock(0), .0, n) + clack(n, 1500, r, .5, .014, 7) * .6 + scrape(n, 1800, 5200, r, .52, .10, 60) * .2 + modal(n, [1180, 1770, 2950], [.5, .3, .2], [.16, .1, .05], r, .505, .0004) + body(n, r, 300, .014, .5) * .5, .25, fade=.4)      # it lifts for the next one and does not put it down
SPK = lambda x: bp(sat(peak(peak(x, 950, 5, 1.2), 2600, 3, 1.4) * 1.3, 1.5), 260, 5200, 2)      # a two-inch speaker in a plastic case
def tv_murmur():
    """12 s: the set turned down to where a grown-up can say that it is off. Two people who are never quite a sentence, and the tune the news has"""
    n = N(12); r = rng('tv murmur'); y = np.zeros(n)
    for k, (key, a, g) in enumerate((('t_1', .2, 1.), ('t_2', 6.3, .85), ('q_over', 9.3, .55))): q = murmur(raw0(key), rng('tv m', k), 2600)[:N(5.)]; m = len(q); q = q * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / N(.25)); cadd(y, norm(q, 1.), N(a), g * .8)
    for k, m in enumerate((60, 63, 62, 57)): cadd(y, chime(N(1.4), m, 0, .3) + chime(N(1.4), m + 12, 0, .15) * .4, N(5.0 + k * .16), .22)
    return norm(cfilt(sat(y * 1.2, 1.4), cbp(300, 4200, 2)) + buzz(n, 100, r, ((1, .3), (2, .4), (4, .2), (7, .1))) * .02 + cfilt(noise(n, r), cbp(900, 6000)) * .012, .8)
def mutter(i):
    """somebody in the dark, once, not to you"""
    r = rng('mutter', i); x = murmur(raw0(('w_dark', 'q_over', 'e_1', 't_2')[i]), r, 900)[:N((.9, 1.2, .7, 1.0)[i])]; m = len(x); n = m + N(.6); return fin0(pad(x * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / N(.12)), n) + at_(breath(r, .5) * .25, .02 + m / SR * .9, n), .25, fade=.2)
def turnover(i):
    """eleven iron beds from 1950, and a rubber sheet under every one"""
    r = rng('turnover', i); n = N(2.2); y = cloth(n, r, .05, .7, 1.) + cloth(n, r, .6, .8, .7) + bp(noise(n, r), 900, 3800, 1) * np.exp(-((T(n) - .5) / .18) ** 2) * .35
    for a in np.sort(r.uniform(.1, 1.4, 5 + i)): f = r.uniform(620, 1300); m = N(.28); t = T(m); y += at_((np.sin(2 * np.pi * np.cumsum(f * (1 + .10 * np.sin(np.pi * t / .28))) / SR + 2 * np.sin(2 * np.pi * 43 * t)) * np.sin(np.pi * t / .28) ** 1.5) * r.uniform(.04, .16), a, n)
    return fin0(y, .15, fade=.3)
def cough(i): r = rng('cough', i); n = N(1.2); y = np.zeros(n); [y.__iadd__((bp(noise(n, r), 380, 2600, 1) * env(n, .004, .045, a) * 1.6 + peak(bp(noise(n, r), 200, 1100, 1), 520, 8, 2.) * env(n, .003, .06, a) + body(n, r, 150, .03, a) * .6) * g) for a, g in ((.03, .7), (.29 + .03 * i, 1.), *(((.58, .5),) if i else ()))]; return fin0(lp(y, 3200, 1), .22, fade=.2)
def radiator(i):
    """a column of iron getting a degree warmer, or in this building, colder"""
    r = rng('radiator', i); n = N(1.6); y = np.zeros(n); a = .02
    for k in range(2 + i % 4): f = r.uniform(420, 610); y += modal(n, np.array([1, 2.31, 3.9, 5.6]) * f, [.16, .10, .06, .03], [1, .6, .35, .2], r, a, .0006) * r.uniform(.3, 1.) + body(n, r, 180, .012, a) * .4; a += r.uniform(.10, .42)
    return fin0(y, .18, fade=.3)
def gust(i):
    """the big one, that makes everybody's window knock"""
    r = rng('gust', i); n = N(4.2); t = T(n); e = np.sin(np.pi * np.clip(t / 4, 0, 1)) ** 2; y = bp(noise(n, r), 90, 620, 1) * e * 1.5 + bp(noise(n, r), 285, 310, 1) * e ** 2 * 2.2 + bp(noise(n, r), 3500, 9000, 1) * e ** 3 * .14
    for a in np.sort(r.uniform(1.1, 2.9, 5)): y += (clack(n, r.uniform(210, 290), r, a, .03, 9, .5) * .4 + body(n, r, 92, .03, a)) * r.uniform(.15, .45)
    return fin0(y, .15, fade=.6)
# ---------------------------------------------------------------- the current goes
def dark0(i=0):
    """02:31. A relay in the wall, then the ones behind it, each further away. The television lets go of its note, the fans in the ceiling run down over three seconds, the last lamp ticks as it cools. And then the thing that was always underneath: snow"""
    r = rng('dark0'); n = N(6.4); t = T(n); o = np.zeros((n, 2)); hum = sat(sum(a * np.sin(2 * np.pi * np.cumsum(f * np.exp(-np.maximum(0, t - .12) / .34) + 9) / SR) for f, a in ((100, .7), (200, .5), (300, .22), (600, .10))), 1.6) * np.exp(-np.maximum(0, t - .12) / .28) * np.clip(t / .06, 0, 1); o += st(hum) * .5
    for a, p, g, f in ((.12, .1, 1., 300), (.34, -.5, .55, 420), (.50, .6, .42, 380), (.78, -.8, .28, 460), (1.12, .3, .18, 400)): m = N(1.); cadd(o[:-N(1.)], pan(clack(m, f, r, 0, .05, 13) + body(m, r, 84, .05) * 1.9 + clack(m, 1500, r, .012, .008, 7) * .3, p), N(a), g)
    for f0, p, tau in ((233, -.6, 1.1), (311, .5, 1.5), (174, .1, 1.9)): f = f0 * np.exp(-np.maximum(0, t - .14) / tau); q = np.exp(-np.maximum(0, t - .14) / (tau * .8)) * np.clip(t / .05, 0, 1); o += pan((np.sin(2 * np.pi * np.cumsum(f) / SR) + .35 * np.sin(2 * np.pi * np.cumsum(f * 5) / SR) * q) * q * .13 + lp(noise(n, r), 900, 1) * q * .35, p)
    tv = np.sin(2 * np.pi * np.cumsum(3100 * np.exp(-np.maximum(0, t - .13) / .22) + 60) / SR) * env(n, .002, .16, .13); o += pan(tv, .55) * .10
    for a in (1.5, 1.9, 2.5, 3.4, 4.6): o += pan(modal(n, [r.uniform(2700, 4600)], [.05], [1.], r, a, .0003), r.uniform(-.7, .7)) * .035
    w = conv(o, room0('ward'))[:n]; return finish(norm(clip(norm(o + w * .4, 1.2))), 1.8) * .94
def batt_on(i=0): r = rng('batt on'); n = N(1.1); t = T(n); return fin0(clack(n, 1150, r, .002, .014, 8) * .7 + body(n, r, 200, .016, .002) * .6 + np.sin(2 * np.pi * 740 * t) * env(n, .01, .22, .05) * .10 + chime(n, 81, .12, .10) * .25, .12, fade=.3)      # the pump notices, and says so
def torch_click(on, i):
    """a rubber torch with a sliding switch: thumb, spring, contact"""
    r = rng('torch', on, i); n = N(.2); return fin0(scrape(n, 1500, 5200, r, .0, .018, 120) * .3 + clack(n, 1900 if on else 1600, r, .016, .007, 7) * .85 + body(n, r, 330 if on else 280, .010, .016) * .6 + clack(n, 3300, r, .024, .004, 5) * .25, .03)
def torch_get(i=0): r = rng('torch get'); n = N(1.); return fin0(body(n, r, 190, .02, .02) * .6 + clack(n, 820, r, .02, .025, 8) * .4 + scrape(n, 500, 3200, r, .05, .14, 40) * .4 + cloth(n, r, .12, .4, .8) + clack(n, 1400, r, .30, .010, 6) * .22 + at_(torch_click(1, 0), .62, n) * 1.1, .06, fade=.2)
def scarf(i=0): r = rng('scarf'); n = N(2.4); return fin0(lp(cloth(n, r, .02, .5, 1.) + cloth(n, r, .42, .55, 1.3) + cloth(n, r, 1.0, .7, .9) + cloth(n, r, 1.6, .5, .5), 3600, 1) + body(n, r, 160, .02, 1.05) * .15, .06, fade=.3)      # wool, twice round
# ---------------------------------------------------------------- doors
def leaf_open(i):
    """a pair of ward doors, solid beech on brass, with a rubber lip: the plate under two small hands, the lip lets go, the closer breathes"""
    r = rng('leaf open', i); n = N(1.9); t = T(n); y = body(n, r, 120, .035, .01) * .9 + clack(n, 700, r, .012, .02, 9) * .3 + bp(noise(n, r), 300, 2200, 1) * env(n, .02, .10, .05) * .8; f = (178 + 34 * i) * (1 + .28 * np.clip((t - .2) / .9, 0, 1)); e = np.sin(np.pi * np.clip((t - .18) / 1.0, 0, 1)) ** 1.5; p = np.cumsum(f) / SR
    return fin0(y + lp(sat(np.sin(2 * np.pi * p) * (1 + .6 * np.sin(2 * np.pi * p / 7)), 3), 2400, 1) * e * .10 + bp(noise(n, r), 700, 3600, 1) * np.sin(np.pi * np.clip((t - .1) / 1.5, 0, 1)) * .10, .16, 'corridor', fade=.4)
def slide_open(i=0): r = rng('slide open'); n = N(2.1); return fin0(chime(n, 76, .0, .22) * .35 + chime(n, 72, .18, .3) * .3 + clack(n, 380, r, .34, .04, 11) * .8 + body(n, r, 95, .04, .34) + servo(n, r, 260, .42, 1.15, .3, .35) * .5 + bp(noise(n, r), 260, 2400, 1) * np.where((T(n) > .42) & (T(n) < 1.55), .22, 0) + scrape(n, 500, 3200, r, .5, .9, 26) * .25 + clack(n, 300, r, 1.6, .05, 12) * .7 + body(n, r, 80, .05, 1.6), .18, 'kitchen', fade=.3)
def slide_shut(i=0): r = rng('slide shut'); n = N(1.8); return fin0(servo(n, r, 240, .02, 1.05, .3, .35) * .5 + bp(noise(n, r), 260, 2400, 1) * np.where((T(n) > .02) & (T(n) < 1.05), .22, 0) + clack(n, 280, r, 1.08, .06, 13) + body(n, r, 72, .07, 1.08) * 1.8 + clack(n, 760, r, 1.2, .03, 9) * .3, .2, 'cab', fade=.3)
# ---------------------------------------------------------------- the porters
def pt_hum():
    """4 s: two hub motors and the box that thinks. A fifth, C and G, because somebody was paid to make it sound friendly; it drifts a little, which the brochure does not mention"""
    n = N(4); r = rng('pt hum'); t = T(n); w = 1.4 * np.sin(2 * np.pi * .5 * t); y = sum(a * np.sin(2 * np.pi * f * t + w * k + r.uniform(0, 6)) for f, a, k in ((65.5, .30, .4), (98.25, .30, .5), (131, .30, .8), (196.5, .34, 1.), (262, .16, 1.2), (393, .24, 1.6), (786, .10, 2.4), (1179, .05, 3)))
    return norm(cfilt(sat(y, 1.3), lambda f: 1 / np.sqrt(1 + (f / 2600) ** 2)) * clfo(n, (1, 2, 3), r, .82, 1) + cfilt(noise(n, r), cbp(500, 2600, 1)) * .06 + np.sign(np.sin(2 * np.pi * 24.5 * t)) * cfilt(noise(n, r), cbp(900, 3200)) * .025, .8)
def pt_roll():
    """5 s at walking pace: four wide grey tyres on polished lino, one of them wants oil, and what is on the tray answers every seam"""
    n = N(5); r = rng('pt roll'); t = T(n); y = cfilt(noise(n, r), cbp(120, 760, 1)) * clfo(n, (4, 5, 9, 14), r, .7, 1) * .8 + cfilt(noise(n, r), cbp(1500, 4200, 1)) * .07
    for k in range(5): m = N(.34); u = T(m) / .34; f = 1480 + 190 * np.sin(np.pi * u); cadd(y, np.sin(2 * np.pi * np.cumsum(f) / SR + 1.1 * np.sin(2 * np.pi * 31 * T(m))) * np.sin(np.pi * u) ** 2, N(k + .2), .07 + .03 * (k % 2))
    for k in range(4):
        for d, g in ((0, 1.), (.52, .7)): cadd(y, body(N(.3), r, 88, .03) * .8 + clack(N(.3), 1900, r, .008, .02, 7) * .12 + modal(N(.3), [2960, 4410], [.06, .04], [.08, .05], r, .01), N(k * 1.25 + d), g * .55)
    return norm(y, .8)
def pt_note(kind, i=0):
    """what a porter says. ping: I am here (every few seconds, to nobody). see: a question, up a sixth, the first two notes of a tune he will know better than anyone. lose: the same two put back. wait: one, held"""
    n = N(1.8); s = {'ping': ((67, 0, .12, .6),), 'see': ((67, 0, .16, .9), (75, .20, .5, 1.)), 'lose': ((74, 0, .16, .7), (69, .24, .6, .7)), 'turn': ((74, 0, .06, .5),), 'wait': ((72, 0, .5, .6),)}[kind]; r = rng('pt note', kind, i); y = sum((chime(n, m, a, d, a=.010) + chime(n, m + 12, a, d * .5, a=.006) * .28 + chime(n, m - 12, a, d * .8, a=.014) * .35) * g for m, a, d, g in s)
    return fin0(bp(y + bp(noise(n, r), 1800, 4200) * env(n, .01, .05) * .04, 220, 5200, 1), .14, 'corridor', fade=.4)
def pt_turn(i): r = rng('pt turn', i); n = N(1.3); return fin0(servo(n, r, 330 + 24 * i, .02, .8, .35, .5) * .6 + scrape(n, 700, 2600, r, .1, .55, 34) * .4 + clack(n, 1000, r, .86, .012, 7) * .3 + pad(pt_note('turn', i), n) * .22, .12, 'corridor', fade=.2)
def pt_come(i): r = rng('pt come', i); n = N(1.6); t = T(n); f = 98 * (1 + .9 * np.clip(t / .8, 0, 1) ** .7); e = np.sin(np.pi * np.clip(t / 1.5, 0, 1)) ** .8; return fin0((np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 3) / SR) + .25 * np.sin(2 * np.pi * np.cumsum(f * 7) / SR)) * e * .5 + bp(noise(n, r), 200, 1400, 1) * e * np.clip(t / .6, 0, 1) * .9 + clack(n, 900, r, .02, .015, 8) * .4, .12, 'corridor', fade=.3)      # brakes off
def pt_hug(i=0):
    """it has you by the coat. Two padded arms on slow motors, a breath of air into the pads, and the most reassuring sound anybody could think of. You are lifted two centimetres"""
    r = rng('pt hug'); n = N(3.1); t = T(n); y = servo(n, r, 240, .0, .55, .25, .5) * .9 + body(n, r, 86, .07, .46) * 1.6 + cloth(n, r, .36, .5, 1.5) + bp(noise(n, r), 500, 3400, 1) * env(n, .10, .30, .50) * .55 + clack(n, 560, r, .56, .035, 10) * .7 + clack(n, 610, r, .66, .03, 10) * .5 + servo(n, r, 150, .8, .6, .3, .6) * .7
    y += sum(chime(n, m, a, .5) * g for m, a, g in ((67, 1.15, .34), (72, 1.37, .32), (76, 1.59, .36))); return fin0(y, .16, 'corridor', fade=.6)
# ---------------------------------------------------------------- the kitchens
def oven():
    """8 s: a fridge that has been told to be an oven. The compressor still tries, sixty times a minute it shudders and thinks better of it; behind it the element roars and the shelves tick as they grow"""
    n = N(8); r = rng('oven'); t = T(n); y = sat(buzz(n, 50, r, ((1, .5), (2, 1.), (4, .5), (6, .28), (8, .16), (12, .07))), 1.4) * .34 * clfo(n, (2, 3, 5), r, .75, 1) + cfilt(noise(n, r), cbp(70, 420, 1)) * clfo(n, (5, 8, 13, 21), r, .55, 1) * 1.5 + cfilt(noise(n, r), cbp(900, 3400, 1)) * clfo(n, (3, 7, 11), r, .3, 1) * .10
    for a in (1.3, 5.2): m = N(.7); cadd(y, sat(np.sin(2 * np.pi * 50 * T(m)) + np.sin(2 * np.pi * 150 * T(m)), 2) * np.sin(np.pi * T(m) / .7) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 13 * T(m))) * .35 + clack(m, 260, r, .02, .06, 12) * .3, N(a))
    for _ in range(11): m = N(.3); cadd(y, modal(m, [r.uniform(700, 2400)], [.05], [1.], r, .0, .0006), r.integers(n), r.uniform(.04, .15))
    return norm(y, .8)
def steam():
    """5 s: across the gap at the height of his chest. A split pipe: it hisses, spits, and never quite closes"""
    n = N(5); r = rng('steam'); g = clfo(n, (3, 5, 8, 13), r, .62, 1); y = cfilt(noise(n, r), cbp(1400, 7500, 1)) * g + cfilt(noise(n, r), cbp(320, 1100, 1)) * clfo(n, (2, 7, 11), r, .5, 1) * .6
    for _ in range(26): m = N(.05); cadd(y, bp(noise(m, r), 600, 3600, 1) * env(m, .001, .008) * 2.2, r.integers(n), r.uniform(.1, .5))
    return norm(y, .8)
def spit(i): r = rng('spit', i); n = N(1.3); y = bp(noise(n, r), 1500, 8500, 1) * env(n, .02, .22, .01) * 1.2 + bp(noise(n, r), 300, 1200, 1) * env(n, .01, .12, .01) * .7 + bubbles(n, 24, r, .02, .8, (500, 1700), .4, (.003, .010)); return fin0(y, .14, 'kitchen', fade=.3)
def plug(i):
    """find the plug. Two hands, a wall socket older than he is: it will not, it will not, it does. A blue snap, and the big thing behind you stops in the middle of a word"""
    r = rng('plug', i); n = N(3.4); t = T(n); a = .14 + .04 * i; y = scrape(n, 420, 2400, r, .0, a, 30) * .7 + clack(n, 760, r, a, .02, 9) * .9 + body(n, r, 150, .02, a) * .8 + zap(n, r, a - .004, .05, 2600, (2200, 10000)) * 1.1; f = 50 * np.exp(-np.maximum(0, t - a) / .5) + 7
    y += sat(sum(g * np.sin(2 * np.pi * np.cumsum(f * k) / SR) for k, g in ((1, .5), (2, 1.), (4, .45), (6, .25))), 1.5) * np.exp(-np.maximum(0, t - a) / .42) * (t > .02) * .55 + bp(noise(n, r), 90, 700, 1) * np.exp(-np.maximum(0, t - a) / .55) * .9 + body(n, r, 66, .10, a + .42) * 1.5 + clack(n, 230, r, a + .42, .08, 12) * .4
    for b in r.uniform(a + .6, 3.0, 7): y += modal(n, [r.uniform(800, 2600)], [.05], [1.], r, b, .0006) * r.uniform(.05, .16)
    return fin0(y + clack(n, 1450, r, a + .55, .016, 7) * .28, .16, 'kitchen', fade=.7, drive=1.15)      # the plug hits the tiles
def order(i): r = rng('order', i); n = N(1.7); y = chime(n, 88, .0, .05) * .3 + sum(clack(n, 2600 + 90 * (k % 3), r, .12 + k * .021, .003, 5) * .20 * (0 if k % 9 == 8 else 1) for k in range(52)) + servo(n, r, 620, .10, 1.2, .3, .2) * .16 + scrape(n, 2200, 7000, r, 1.36, .07, 160) * .5; return fin0(y, .12, 'kitchen', fade=.2)      # a till printer, writing to somebody
def b_kitchen():
    """14 s: tile, and heat in it. Water ticking on steel, an extractor that went off an hour ago still turning, and the whole ceiling expanding"""
    n = N(14); r = rng('b kitchen'); o = wide(n, r, cbp(60, 300, 1)) * clfo(n, (1, 2, 3), r, .6, 1)[:, None] * .7 + wide(n, r, cbp(500, 2200, 1)) * .05
    for k in range(6): cadd(o, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.04, .12))
    for k in range(22): m = N(.4); f = r.uniform(500, 1900); cadd(o, pan(modal(m, [f, f * 2.2], [.08, .04], [1, .4], r, 0, .0008), r.uniform(-1, 1)), r.integers(n), r.uniform(.02, .09))
    for k in range(7): m = N(1.2); cadd(o, pan(bp(noise(m, r), 140, 520, 1) * np.sin(np.pi * T(m) / 1.2) ** 2, .3), N(k * 2), .22)
    return norm(o * .5 + cconv(o, room0('kitchen')) * .5, .8)
def lift0(i=0):
    """the goods lift, 8.9 s: an iron box on a rope with a man's weight of dust on it. It drops a hand's width before it remembers to be careful"""
    r = rng('lift0'); n = N(8.9); t = T(n); e = np.clip((t - .5) / .7, 0, 1) * np.clip((8.1 - t) / .6, 0, 1); f = 46 * (.4 + .6 * e); y = clack(n, 300, r, .02, .06, 12) * .7 + body(n, r, 58, .12, .42) * 1.8 + sat(sum(a * np.sin(2 * np.pi * np.cumsum(f * k) / SR) for k, a in ((1, .5), (2, .8), (3, .4), (6, .22), (13, .10))), 1.4) * e * .5 + bp(noise(n, r), 120, 900, 1) * e * .8 + rust(n, r, 1.0, 1.3, g=.35) + rust(n, r, 4.6, 1.5, g=.4)
    for k in range(11): y += (clack(n, r.uniform(420, 560), r, 1. + k * .64, .03, 9) * .32 + body(n, r, 96, .03, 1. + k * .64) * .5) * r.uniform(.6, 1)
    y += servo(n, r, 900, 7.4, .8, .4, .6) * .12 + clack(n, 240, r, 8.14, .09, 14) * .9 + body(n, r, 60, .10, 8.14) * 1.9 + clack(n, 700, r, 8.4, .03, 9) * .35; return fin0(light(y, -9), .25, 'cab', fade=.3)
# ---------------------------------------------------------------- the plant room
def b_plant():
    """17 s: two boilers with nothing in them. Water a long way up a pipe. The building's weight, and under the red lamp a relay that keeps asking for something"""
    n = N(17); r = rng('b plant'); o = wide(n, r, cbp(40, 170, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] * 1. + wide(n, r, cbp(240, 900, 1)) * clfo(n, (2, 3, 5), r, .3, 1)[:, None] * .08
    for k in range(3): cadd(o, pan(groan_(N(2.4), r), (-.6, .7, .1)[k]), N(2 + k * 5.2), .10)
    for k in range(9): cadd(o, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .16))
    w = lp(bubbles(n, 130, r, 6., 10., (260, 800), .5, (.004, .012)), 1500); o += pan(w, .8) * .12
    for k in range(4): cadd(o, pan(clack(N(.3), 900, r, 0, .012, 8) + body(N(.3), r, 180, .015) * .5, -.85), N(.7 + k * 4.25), .07)
    return norm(o * .45 + cconv(o, room0('plant')) * .6, .8)
def fuel(i=0):
    """a brass tap that has been shut for thirty years. It squeals a quarter turn, and then you can hear the pipe get heavier"""
    r = rng('fuel'); n = N(4.4); t = T(n); y = rust(n, r, .02, .75, g=1.1) + body(n, r, 130, .03, .02) * .6; f = 940 + 260 * np.clip((t - .1) / .6, 0, 1) + 26 * np.sin(2 * np.pi * 19 * t); y += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.clip((t - .08) / .62, 0, 1)) ** 2 * .22 + clack(n, 620, r, .80, .05, 11) * .7
    e = np.clip((t - .9) / .5, 0, 1) * np.clip((4.2 - t) / 1.6, 0, 1); return fin0(y + (lp(bubbles(n, 330, r, .95, 3.9, (190, 760), .8, (.006, .02)), 1500) * .9 + bp(noise(n, r), 180, 900, 1) * .5) * e, .2, 'plant', fade=.6)
def prime(i=0):
    """a hand pump: four strokes. The first two move air, the third coughs, the fourth has weight in it. .7 s apart, as the lever goes on the screen"""
    r = rng('prime'); n = N(3.7); y = np.zeros(n)
    for k in range(4):
        a = .06 + k * .70; w = (0, .1, .5, 1.)[k]; y += rust(n, r, a, .26, g=.30) + clack(n, 520, r, a + .28, .03, 10) * .7 + body(n, r, 108, .035, a + .28) * (.8 + .6 * w) + clack(n, 640, r, a + .58, .02, 8) * .35 + bp(noise(n, r), 700, 4200, 1) * env(n, .05, .07, a + .04) * (1.1 - .8 * w)
        if w: y += lp(bubbles(n, int(70 * w) + 6, r, a + .1, a + .45, (240, 900), .9, (.006, .018)), 1800) * w + push(n, r, a + .06, .34, 130, 800, .3) * w * 1.1
    return fin0(y, .18, 'plant', fade=.5)
def fire_(n, r, at, g=1., f=54): return (sat(sweep(n - N(at), f * 2.6, f, .02) * env(n - N(at), .001, .075) * 2, 2.4) if at == 0 else np.concatenate([np.zeros(N(at)), sat(sweep(n - N(at), f * 2.6, f, .02) * env(n - N(at), .001, .075) * 2, 2.4)])) * g + (bp(noise(n, r), 120, 1500, 1) * env(n, .001, .040, at) * 1.9 + clack(n, 480, r, at, .014, 9) * .4) * g
def crank(k):
    """an iron handle and one very large cylinder. Each turn climbs against the squeeze and falls off the far side of it. First: it does not notice you. Second: it coughs. Third: he has got it over"""
    r = rng('crank', k); n = N((2.6, 3.0, 3.2)[k]); y = clack(n, 420, r, .01, .04, 11) * .7 + body(n, r, 110, .03, .01) * .6; at = .10; m = (3, 4, 5)[k]
    for q in range(m):
        d = (.50 - .045 * q) * (1.05, .92, .80)[k]; c = N(d); t = T(c) / d; s = t ** 2.2 * np.clip((1 - t) / .06, 0, 1); lift_ = (.55 + .12 * q) * (.7, .85, 1.)[k]; f = 70 + 95 * t ** 1.6 * (1 + .12 * q)
        z = (bp(noise(c, r), 240, 1500, 1) * s * 1.6 + np.sin(2 * np.pi * np.cumsum(f) / SR) * s * .5 + groan_(c, r) * s * .5) * lift_; i = N(at); e = min(c, n - i); y[i:i + e] += z[:e]; at += d; y += (body(n, r, 74, .06, at) * 1.7 + clack(n, 300, r, at, .05, 12) * .5 + bp(noise(n, r), 900, 4200, 1) * env(n, .003, .05, at + .01) * .7) * lift_      # over the top: the valve sneezes
    if k == 1: y += fire_(n, r, at + .02, .8) + fire_(n, r, at + .34, .4, 48)
    if k == 2: y += sum(fire_(n, r, at + a, g) for a, g in ((.0, .7), (.30, .9), (.54, 1.)))
    y += scrape(n, 300, 1800, r, at + .1, .5, 22) * .25; return fin0(light(y, -8), .2, 'plant', fade=.5, drive=1.2)
def gen_start(i=0):
    """1962, four cylinders, never connected to anything. One catches, then two, it hunts, it nearly dies, and then it finds all four and shouts. 5 s, and it leaves into the loop"""
    r = rng('gen start'); n = N(5.); t = T(n); y = np.zeros(n); a = 0.; k = 0
    while a < 4.7:
        u = a / 4.7; hz = np.interp(a, [0, .5, 1.1, 1.6, 2.3, 4.7], [4.5, 8, 7, 11, 19, 25]); g = np.interp(a, [0, .4, 1.1, 1.5, 2.4, 4.7], [.9, .8, .45, .8, 1., .85]) * (1 if u > .45 or r.random() > .25 else .25) * (1.12, .9, 1., .86)[k % 4]; m = N(.22); z = fire_(m, r, 0, g, 52 + 9 * u); i = N(a); e = min(m, n - i); y[i:i + e] += z[:e]; a += 1 / hz; k += 1
    y += bp(noise(n, r), 300, 2600, 1) * np.clip((t - 1.2) / 1.6, 0, 1) * .35 + sat(sum(g * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 1.6, 4.7], [6, 22, 50]) * q) / SR) for q, g in ((1, .5), (2, .5), (4, .25))), 1.4) * np.clip((t - 1.4) / 2, 0, 1) * .3 + sum(clack(n, r.uniform(700, 1700), r, b, .02, 8) * .16 for b in r.uniform(.3, 3., 16)); y *= np.clip((4.95 - t) / .9, 0, 1); return fin0(light(y, -9), .22, 'plant', .95, fade=.3, drive=1.3)
def gen_run():
    """6 s at speed: 25 beats a second, four that are not alike, tappets, and a fan. Loud, warm, and too stupid to be talked round"""
    n = N(6); r = rng('gen run'); t = T(n); y = np.zeros(n); g = np.array([1., .84, .95, .80])
    for k in range(150): m = N(.16); cadd(y, sat(sweep(m, 128, 56, .012) * env(m, .001, .030) * 1.8, 2.2) + bp(noise(m, r), 130, 1500, 1) * env(m, .001, .018) * 1.4, N(k * .04) + r.integers(0, 60), g[k % 4] * r.uniform(.93, 1.05)); cadd(y, clack(N(.06), 1750 + 160 * (k % 4), r, 0, .004, 6) * .20, N(k * .04 + .017), r.uniform(.6, 1))
    y += buzz(n, 50, r, ((1, .5), (2, .5), (3, .2), (4, .22), (6, .1))) * .3 + cfilt(noise(n, r), cbp(260, 2200, 1)) * (.75 + .25 * np.sin(2 * np.pi * 12.5 * t)) * .5; y = cfilt(sat(y / np.abs(y).max() * 1.4, 1.5), lambda f: (.36 + .64 * f ** 2 / (f ** 2 + 150 ** 2)) * (1 + .8 * np.exp(-(np.log2(f / 900) / 1.2) ** 2))); return norm(y, .85)
def clunk(i=0): r = rng('clunk'); n = N(2.6); t = T(n); y = clack(n, 210, r, .01, .12, 15) * 1.2 + body(n, r, 50, .13, .01) * 3. + zap(n, r, .01, .10, 1500) * .9 + sat(sum(g * np.sin(2 * np.pi * f * t) for f, g in ((50, .7), (100, 1.), (200, .5), (300, .3))), 1.5) * np.clip((t - .02) / .02, 0, 1) * np.exp(-t / .6) * .6 + clack(n, 480, r, .5, .04, 11) * .5; return fin0(light(y, -6), .24, 'plant', .95, .8, 1.2)      # the changeover: the hospital leans on it
def humlamps():
    """6 s: a ward with its lights on, at a quarter past three. Twelve glass bowls, a little tired"""
    n = N(6); r = rng('hum lamps'); o = np.zeros((n, 2))
    for k in range(9): o += pan(buzz(n, 100 + r.integers(-3, 4) / 6, r, ((1, .4), (2, .6), (3, .3), (4, .34), (6, .18), (8, .08))), r.uniform(-1, 1)) * r.uniform(.5, 1) / 9
    fan = cfilt(noise(n, r), cbp(110, 620, 1)) * (.85 + .15 * np.sin(2 * np.pi * 4 * T(n))); return norm(o * .7 + st(fan) * .35 + cconv(o, room0('ward')) * .4, .8)
# ---------------------------------------------------------------- they come, and morning
def arrive(i=0):
    """the power company, two floors down and coming up: a diesel van in the snow, a bar across a door, and boots that belong to people. 7 s. Tired men in a hurry have never sounded so good"""
    r = rng('arrive'); n = N(7.2); t = T(n); y = np.zeros(n); van = np.zeros(n)
    for k in range(36): van += at_(fire_(N(.4), r, 0, .30 * np.clip(1.3 - k / 34, 0, 1), 50), k * .062, n)
    y += lp(van, 420, 1) * .8 + lp(sum(body(n, r, 72, .08, a) * g + clack(n, 300, r, a, .06, 12) * .5 * g for a, g in ((2.2, .8), (2.32, .5), (2.9, 1.))), 1100, 1) * 1.2
    for w, off in enumerate((0., .13, .31)):
        a = 3.3 + off
        while a < 6.8: u = (a - 3.3) / 3.5; y += at_(lp(step('stone', int(r.integers(7))), 700 + 4200 * u ** 1.5, 1), a, n) * (.12 + .5 * u ** 1.4); a += r.uniform(.30, .36)
    y += sum(at_(clack(N(.2), 2100, r, 0, .015, 7), a, n) * .12 for a in (4.6, 5.1, 5.7, 6.2)); return fin0(light(y, -8), .4, 'corridor', fade=.5)
def birds0(i):
    """the first ones, a long way off over snow. No echo comes back: snow keeps everything"""
    r = rng('birds0', i); n = N((2.2, 1.8, 2.6, 1.5)[i]); y = np.zeros(n); at = .04
    for k in range((5, 3, 7, 2)[i]):
        d = r.uniform(.05, .16); m = N(d); u = T(m) / d; f = r.uniform(3000, 4300) * (1 + r.uniform(-.22, .22) * u + .05 * np.sin(2 * np.pi * r.uniform(18, 34) * T(m))); i0 = N(at); e = min(m, n - i0)
        if e > 40: y[i0:i0 + e] += (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 1.3)[:e] * r.uniform(.4, 1)
        at += d + r.uniform(.03, .22)
    return finish(norm(lp(y, 4600, 1)), .1) * .85
def b_dawn():
    """22 s: ten to seven. The wind has put itself down. Drips off the sill where the sun is, a pigeon on the ledge, a plough two streets away, and eleven people who are still breathing"""
    n = N(22); r = rng('b dawn'); o = wide(n, r, cbp(50, 260, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] * .5 + wide(n, r, cbp(1800, 5200, 1)) * .010
    for k, (c, p, g) in enumerate(((5, -.8, .16), (6, .75, .15), (7, -.3, .10), (6, .4, .08))):
        for q in range(c): d = 22 / c; cadd(o, pan(breath(r, d * .8), p), N(d * q + k * .7), g)
    for k in range(13): cadd(o, pan(drip(k % 6), r.uniform(-1, 0)), N(k * 1.69 + r.uniform(0, .3)), r.uniform(.03, .08))
    for a, k, g, p in ((1.8, 0, .05, -.7), (5.3, 2, .04, .5), (9.4, 1, .06, -.4), (13.2, 3, .05, .8), (15.6, 0, .035, .2), (19.2, 2, .05, -.8)): cadd(o, pan(birds0(k), p), N(a), g)
    for a in (7.1, 7.9, 16.9): m = N(.6); t = T(m); f = 430 * (1 + .12 * np.sin(np.pi * t / .6)); cadd(o, pan(np.sin(2 * np.pi * np.cumsum(f) / SR + .8 * np.sin(2 * np.pi * 26 * t)) * np.sin(np.pi * t / .6) ** 1.5, -.9), N(a), .035)
    return norm(o * .7 + cconv(o, room0('ward')) * .3, .8)
