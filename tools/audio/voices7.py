"""Chapter 7: the dry takes (tools/audio/voices/c7, made by speak.py) put where they are heard.
speaker: an old loudspeaker with a paper cone and a long wire. phones: against your ears, with the hiss it comes out of. table: across a kitchen table, from something that has no mouth, very close. letter: as he reads it, hers"""
import voices5 as V5, voices as V1; from tarn import *; from voices import deess, level; import speech7_cast as C7
def voice7(k):
    how = C7.HOW[k]
    if how == 'near':
        V1.WHO[k] = 'kade'; keep = V1.VDIR; V1.VDIR = C7DIR
        try: return V1.voice(k)
        finally: V1.VDIR = keep
    keep = MT.C3DIR; MT.C3DIR = C7DIR
    try: x = raw(k)
    finally: MT.C3DIR = keep
    r = rng('voice7', k)
    if how in ('speaker', 'phones'):
        x = level(x, -25, 3.); sp = how == 'speaker'; tail_ = .55 if sp else .25; n = len(x) + N(tail_); y = peak(bp(pad(x, n), 260 if sp else 180, 3600 if sp else 5200, 1), 1300, 4.5 if sp else 2, 1.); y = sat(y / np.abs(y).max(), 1.9 if sp else 1.3)
        h = bp(noise(n, r), 500, 3400, 1) * (.018 if sp else .035) * np.clip((n / SR - T(n)) / .2, 0, 1) * np.clip(T(n) / .08, 0, 1); y = y + h
        if sp: w = conv(y, room7('house')); y = y + pad(w.mean(1), n) * .05
        return finish(norm(clip(norm(y, .94))), .05)
    if how == 'table':
        x = level(x, -27, 3.); n = len(x) + N(.7); y = pad(peak(shelf(deess(x), 3800, 2.5), 240, 1.5, 1.), n); d = np.zeros(n); m = N(.021); d[m:] = lp(y, 2300, 1)[:-m]; w = pad(conv(y, room7('house')).mean(1), n); return finish(norm(clip(norm(comp(y + d * .16 + w * .045, -20, 2., .004, .1), .95))), .25)      # one thin double of it: there is a second mouth, that keeps time
    x = level(deess(shelf(x, 200, 1.5, False)), -27, 3.); n = len(x) + N(.8); y = pad(x, n); w = pad(conv(y, room7('house')).mean(1), n); return finish(norm(clip(norm(comp(y + w * .07, -20, 2., .004, .1), .95))), .3)
