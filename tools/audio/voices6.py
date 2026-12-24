"""Chapter 6: the dry takes (tools/audio/voices/c6, made by speech6.py) put where they are heard. speaker: a grille in a wall that has one tone of voice."""
import voices5 as V5, voices as V1; from foundry import *; from voices import deess, level, speech_db, ax_in; import speech6_cast as C6
def voice6(k):
    who, how = C6.WHO[k], C6.HOW.get(k, 'near')
    if how == 'speaker' or who == 'tin':
        keep = MT.C3DIR; MT.C3DIR = C6DIR
        try: x = raw(k)
        finally: MT.C3DIR = keep
        x = level(x, -24, 3.); n = len(x) + N(.5 if how == 'speaker' else .12); t = T(len(x)); y = x * (.72 + .28 * np.sin(2 * np.pi * (58 if who == 'tin' else 90) * t)); y = peak(bp(y, 240 if who == 'tin' else 420, 5200 if who == 'tin' else 3400, 1), 1250, 5, 1.)
        y = pad(sat(y / np.abs(y).max(), 2.4), n); w = conv(y, room6('bay')); w = pad(w.mean(1), n); return finish(norm(clip(norm(y + w * (.16 if how == 'speaker' else .05)), .94)), .1)
    a, b = V5.C5, V5.C5DIR; V5.C5, V5.C5DIR = C6, C6DIR
    try: return V5.voice5(k)
    finally: V5.C5, V5.C5DIR = a, b
