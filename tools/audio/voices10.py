"""Chapter 10: the dry takes (tools/audio/voices/c10, made by speak.py) put where they are heard. Out of doors there is nothing round a voice at all: it stops when the mouth stops.
post: a paper cone with a year of ice in it. hall: the same sentence from six places at slightly different distances. grate: up a shaft, through iron. hand: a voice that has the size of what it is in"""
import voices5 as V5, voices as V1; from winter10 import *; from voices import deess, level; from voices8 import tinny; from voices9 import held9; import speech10_cast as C10
fin_ = lambda y, fade=.3: finish(norm(clip(norm(y, .95))), fade); wet_ = lambda y, kind, n, seed=0: pad(conv(y, room10(kind, seed)).mean(1), n)
def like1(k, who):      # exactly as chapter 1 did it
    V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C10DIR
    try: return V1.voice(k)
    finally: V1.VDIR = keep
def voice10(k):
    how = C10.HOW[k]; r = rng('voice10', k)
    if how == 'near': return like1(k, 'kade')
    if how == 'dream': return like1(k, 'echo')
    x = raw10(k)
    if how == 'close': e = follow(x, .006, .07); x = shelf(x, 240, -2.5, False) + bp(noise(len(x), r), 1600, 6800, 1) * e * .12; x = level(deess(x), -27, 3.2); n = len(x) + N(.15); return fin_(pad(x, n), .06)
    if how == 'snow': x = level(deess(x), -27, 2.8); n = len(x) + N(.25); y = pad(shelf(x, 230, -1.8, False), n); return fin_(comp(y + wet_(y, 'snow', n) * .02, -20, 2., .004, .1), .1)
    if how == 'room': x = level(deess(x), -27, 2.8); n = len(x) + N(.35); y = pad(shelf(x, 210, -1., False), n); return fin_(comp(y + wet_(y, 'ward', n) * .04, -20, 2., .004, .1), .15)
    if how == 'grate':
        x = level(x, -26, 3.); n = len(x) + N(1.1); y = peak(bp(pad(x, n), 170, 4200, 1), 1150, 4, 1.1); w = wet_(y, 'plant', n); return fin_(comp(y * .8 + w * .26 + bp(w, 540, 620, 1) * .35 + bp(w, 1330, 1450, 1) * .22, -20, 2., .004, .1), .5)
    if how == 'post':
        x = level(x, -25, 3.); n = len(x) + N(1.2); t = T(n); a = np.interp(t + .00035 * np.sin(2 * np.pi * 1.1 * t), t, pad(x, n)); y = tinny(a, 290, 3500, 1.8, 3.5); y = y + bp(y, 1480, 1600, 1) * .4 + bp(noise(n, r), 900, 3400, 1) * .008 * np.clip((n / SR - .3 - t) / .1, 0, 1); return fin_(y + wet_(y, 'street', n) * .10, .5)
    if how == 'hall':
        x = level(x, -25, 3.); n = len(x) + N(2.4); y = tinny(pad(x, n), 230, 4200, 1.5, 2.5); d = np.zeros(n)
        for s, g in ((.061, .42), (.118, .34), (.187, .22)): m = N(s); d[m:] += lp(y, 2400, 1)[:-m] * g
        return fin_(y + d * .6 + wet_(y, 'vault', n) * .12, .9)
    if how == 'wall': x = level(x, -26, 2.8); n = len(x) + N(.7); y = tinny(pad(x, n), 260, 4400, 1.4, 2.5); return fin_(y + wet_(y, 'snow', n) * .03, .3)
    if how == 'hand': x = level(x, -26, 2.8); n = len(x) + N(.4); y = tinny(pad(x, n), 380, 5200, 1.2, 2.); return fin_(y + bp(y, 1900, 2150, 1) * .2, .15)
    x = level(x, -25, 3.); n = len(x) + N(.8); a = pad(x, n); t = T(n); y = sat(peak(bp(a * (.74 + .26 * np.sin(2 * np.pi * 52 * t)), 230, 4600, 1), 1250, 5, 1.1) * 1.6, 1.8); return fin_(y + wet_(y, 'snow' if k[0] == 's' else 'wing', n) * .05, .35)      # tin
