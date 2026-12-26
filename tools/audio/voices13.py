"""Chapter 13 and the street after it: the dry takes (tools/audio/voices/c13, made by speak.py) put where they are heard. Categories: speech13_cast.py. The places are the game's; what is baked in here is what a voice comes out of.
In the room the host has no loudspeaker. Late in the evening, when somebody has sat down on the floor, it is simply near"""
import voices as V1; from white13 import *; from voices import deess, level; from voices8 import tinny; from voices9 import held9; import speech13_cast as C13
fin_ = lambda y, fade=.3: finish(norm(clip(norm(y, .95))), fade); wet_ = lambda y, kind, n, seed=0: pad(conv(y, room13(kind, seed)).mean(1), n)
LATE = lambda k: k.split('_')[0] in ('m', 'v', 'g')
def like1(k, who):      # exactly as chapter 1 did it
    V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C13DIR
    try: return V1.voice(k)
    finally: V1.VDIR = keep
def voice13(k):
    how = C13.HOW[k]; r = rng('voice13', k)
    if how == 'near': return like1(k, 'kade')
    if how == 'dream' and C13.SAID[k] == 'ECHO': return like1(k, 'echo')
    x = raw13(k)
    if how == 'close': e = follow(x, .006, .07); x = shelf(x, 240, -2.5, False) + bp(noise(len(x), r), 1600, 6800, 1) * e * .10; x = level(deess(x), -27, 3.2); return fin_(pad(x, len(x) + N(.15)), .06)
    if how in ('open', 'room'): x = level(deess(x), -27, 2.6); n = len(x) + N(.25); return fin_(comp(pad(shelf(x, 215, -1.3, False), n), -20, 2., .004, .1), .1)
    if how == 'hand': x = level(x, -26, 3.); n = len(x) + N(.3); y = tinny(pad(x, n), 300, 5200, 1.1, 2.); return fin_(y + bp(y, 1700, 1950, 1) * .15, .12)
    if how == 'host':      # no grille, no hum, and nothing to point at. Two of it, a hundredth of a second apart, so that you cannot turn towards it
        x = level(deess(x), -27, 2.4); n = len(x) + N(.5 if LATE(k) else 1.3); y = pad(shelf(x, 170, 1.8, False), n); d = np.concatenate([np.zeros(N(.011)), y[:-N(.011)]]); return fin_(lp(y + d * (.10 if LATE(k) else .28), 9500, 1) + wet_(y, 'white', n) * (.018 if LATE(k) else .06), .4 if LATE(k) else 1.)
    if how == 'lamp': x = level(x, -26, 2.8); n = len(x) + N(.45); a = pad(x, n); y = tinny(a, 150, 7400, 1.05, 1.4); y = y * .6 + a * (np.abs(y).max() / np.abs(a).max()) * .5; return fin_(y + peak(y, 1450, 4, 2) * .2 + wet_(y, 'street', n) * .06, .2)
    if how == 'unit': x = level(x, -26, 2.8); n = len(x) + N(.5); y = tinny(pad(x, n), 230, 5600, 1.2, 1.8); return fin_(y + peak(y, 1650, 5, 2) * .25, .2)
    if how in ('deep', 'dream'):      # thirteen thousand feet of water, and no hurry
        x = level(x, -25, 3.); n = len(x) + N(3.); y = pad(x, n); w = lp(y, 900, 1) * 1.1 + bp(y, 900, 3400, 1) * .35; t = T(n); w = w * (.86 + .14 * np.sin(2 * np.pi * .7 * t)); b = conv(w, st(modal(N(2.), [58, 91, 147, 232], [.8, .6, .4, .3], [.5, .4, .3, .2], r))).mean(1)[:n]; return fin_(w + norm(b) * np.abs(w).max() * .16 + wet_(lp(w, 1400, 1), 'white', n) * .20, 1.6)
    x = level(x, -25, 3.); n = len(x) + N(.6); a = pad(x, n); t = T(n); return fin_(sat(peak(bp(a * (.74 + .26 * np.sin(2 * np.pi * 52 * t)), 230, 4600, 1), 1250, 5, 1.1) * 1.6, 1.8), .3)      # tin
