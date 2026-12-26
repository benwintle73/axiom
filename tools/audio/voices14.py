"""Chapter 14: the dry takes (tools/audio/voices/c14, made by speak.py) put where they are heard. Categories: speech14_cast.py. The places are the game's; what is baked in here is what a voice comes out of.
Every machine here is new, and somebody looks after it: nothing buzzes"""
import voices as V1; from evening14 import *; from voices import deess, level; from voices8 import tinny; from voices9 import held9; import speech14_cast as C14
fin_ = lambda y, fade=.3: finish(norm(clip(norm(y, .95))), fade); wet_ = lambda y, kind, n, seed=0: pad(conv(y, room14(kind, seed)).mean(1), n)
def like1(k, who):      # exactly as chapter 1 did it
    V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C14DIR
    try: return V1.voice(k)
    finally: V1.VDIR = keep
def mix_(a, y, w, d): return y * w + a * (np.abs(y).max() / np.abs(a).max()) * d
def voice14(k):
    how = C14.HOW[k]
    if how == 'near': return like1(k, 'kade')
    x = raw14(k)
    if how == 'open': x = level(deess(x), -27, 2.6); n = len(x) + N(.3); y = pad(shelf(x, 215, -1.3, False), n); return fin_(comp(y + wet_(y, 'eve', n) * (.10 if C14.SAID[k] in ('BIBI', 'CHILD') else .04), -20, 2., .004, .1), .12)
    if how == 'live': x = level(deess(x), -27, 2.5); n = len(x) + N(.25); y = pad(shelf(x, 190, -.8, False), n); return fin_(lp(hp(y, 85), 11500, 1) + wet_(y, 'flat', n) * .05, .12)      # she might as well be in the room. That is what the wall is for
    if how == 'lamp': x = level(x, -26, 2.7); n = len(x) + N(.45); a = pad(x, n); y = mix_(a, tinny(a, 150, 7600, 1.04, 1.3), .45, .65); return fin_(y + wet_(y, 'eve', n) * .04, .2)
    if how == 'cab': x = level(x, -26, 2.8); n = len(x) + N(.35); a = pad(x, n); y = mix_(a, tinny(a, 190, 6400, 1.06, 1.6), .7, .4); return fin_(y + wet_(y, 'cab', n) * .10, .18)
    x = level(deess(x), -27, 2.5); n = len(x) + N(.4); y = pad(shelf(x, 170, 1., False), n); return fin_(lp(y, 9800, 1) + wet_(y, 'flat', n) * .09, .2)      # wall
