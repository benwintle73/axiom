"""Chapter 12: the dry takes (tools/audio/voices/c12, made by speak.py) put where they are heard. Categories: speech12_cast.py. The places are the game's; what is baked in here is what a voice comes out of"""
import voices as V1; from skerrow import *; from voices import deess, level; from voices8 import tinny; from voices9 import held9; import speech12_cast as C12
fin_ = lambda y, fade=.3: finish(norm(clip(norm(y, .95))), fade); wet_ = lambda y, kind, n, seed=0: pad(conv(y, room12(kind, seed)).mean(1), n)
def like1(k, who):      # exactly as chapter 1 did it
    V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C12DIR
    try: return V1.voice(k)
    finally: V1.VDIR = keep
def octave(a, n):
    import pyworld as pw; f, tt = pw.harvest(np.ascontiguousarray(a), SR, f0_floor=50, f0_ceil=420); sp = pw.cheaptrick(a, f, tt, SR); ap = pw.d4c(a, f, tt, SR); return pad(pw.synthesize(f * .5, sp, ap, SR), n)
def voice12(k):
    how = C12.HOW[k]; r = rng('voice12', k)
    if how == 'near': return like1(k, 'kade')
    x = raw12(k)
    if how == 'close': e = follow(x, .006, .07); x = shelf(x, 240, -2.5, False) + bp(noise(len(x), r), 1600, 6800, 1) * e * .10; x = level(deess(x), -27, 3.2); n = len(x) + N(.15); y = pad(x, n); return fin_(y + wet_(y, 'hold', n) * .03, .06)
    if how in ('open', 'room'): x = level(deess(x), -27, 2.8); n = len(x) + N(.25); y = pad(shelf(x, 215, -1.3, False), n); return fin_(comp(y + (wet_(y, 'hold', n) * .05 if how == 'room' and k[0] != 'd' else 0), -20, 2., .004, .1), .1)
    if how == 'far':      # shouted, over a sea, by somebody twenty yards away
        x = level(x, -24, 3.2); n = len(x) + N(1.2); y = pad(shelf(x, 260, -5, False), n); return fin_(peak(lp(y, 5200, 1), 1700, 3.5, .8) + wet_(y, 'beach', n) * .10, .5)
    if how == 'hand':      # out of something that you could put in a pocket
        x = level(x, -26, 3.); n = len(x) + N(.3); y = tinny(pad(x, n), 300, 5200, 1.1, 2.); return fin_(y + bp(y, 1700, 1950, 1) * .15, .12)
    if how == 'deck':      # a tin megaphone, and a man who enjoys it
        x = level(x, -24, 3.2); n = len(x) + N(1.); y = tinny(pad(x, n), 320, 3600, 1.7, 3.5); return fin_(y + peak(y, 1150, 7, 3) * .35 + wet_(y, 'beach', n) * .08, .5)
    if how == 'speaker':
        x = level(x, -25, 3.); n = len(x) + N(1.4); y = tinny(pad(x, n), 260, 4200, 1.4, 2.5); d = np.zeros(n); [d.__setitem__(slice(N(s), None), d[N(s):] + lp(y, f, 1)[:-N(s)] * g) for s, g, f in ((.19, .22, 2200), (.43, .11, 1400))]; return fin_(y + d + wet_(y, 'beach', n) * .08, .6)
    if how == 'note':      # over a door, to two people, with nothing else in the world
        x = level(deess(x), -27, 2.6); n = len(x) + N(1.6); y = pad(shelf(x, 180, 1.5, False), n); return fin_(lp(y, 7600, 1) + wet_(y, 'lobby', n) * .055, .9)
    if how == 'unit': x = level(x, -26, 2.8); n = len(x) + N(.5); y = tinny(pad(x, n), 230, 5600, 1.2, 1.8); return fin_(y + peak(y, 1650, 5, 2) * .25 + wet_(y, 'ridge', n) * .05, .2)
    if how == 'big':      # it has no mouth. The deck says it: words on top, and under them the plates they came through
        x = level(x, -25, 3.); n = len(x) + N(2.6); a = pad(x, n); lo = octave(a, n); y = a * .55 + lo * 1.; y = lp(y, 3000, 1) + peak(peak(sat(lo, 2.), 97, 8, 3), 158, 6, 3) * .5; hull = conv(y, st(modal(N(1.6), [61, 97, 158, 243, 391], [.7, .55, .4, .25, .15], [.5, .5, .4, .25, .12], r))).mean(1)[:n]; return fin_(y + norm(hull) * np.abs(y).max() * .28 + wet_(y, 'high', n) * .1, 1.2)
    x = level(x, -25, 3.); n = len(x) + N(.8); a = pad(x, n); t = T(n); y = sat(peak(bp(a * (.74 + .26 * np.sin(2 * np.pi * 52 * t)), 230, 4600, 1), 1250, 5, 1.1) * 1.6, 1.8); return fin_(y + wet_(y, 'ridge', n) * .06, .35)      # tin
