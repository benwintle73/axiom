"""Chapter 8: the dry takes (tools/audio/voices/c8, made by speak.py) put where they are heard.
room: AXIOM in his own front room, a voice made for rooms: near, round, never raised. speaker: the same out of doors, on a post. tram: a grille over a door. old: the white machines, the first night's voice, eleven years colder. open: a person beside you. stage: over a bandstand, and back off the hotel"""
import voices5 as V5, voices as V1; from garden8 import *; from voices import deess, level; import speech8_cast as C8
C8DIR = V1.VDIR + '/c8'
def rd(k):
    keep = MT.C3DIR; MT.C3DIR = C8DIR
    try: return raw(k)
    finally: MT.C3DIR = keep
def tinny(x, lo, hi, d, k): return sat((lambda y: y / np.abs(y).max())(peak(bp(x, lo, hi, 1), 1400, k, 1.)), d)
def voice8(k):
    how = C8.HOW[k]; r = rng('voice8', k)
    if how == 'near':
        V1.WHO[k] = 'kade'; keep = V1.VDIR; V1.VDIR = C8DIR
        try: return V1.voice(k)
        finally: V1.VDIR = keep
    x = rd(k)
    if how == 'open':
        x = level(deess(x), -27, 3.); n = len(x) + N(.6); y = pad(shelf(x, 220, -1.5, False), n); return finish(norm(clip(norm(comp(y + pad(conv(y, room8('green')).mean(1), n) * .05, -20, 2.2, .004, .1), .95))), .25)
    if how == 'room':
        x = level(x, -27, 3.); n = len(x) + N(.7); y = pad(peak(shelf(deess(x), 3800, 2.), 230, 1.5, 1.), n); w = pad(conv(y, room8('parlor')).mean(1), n); d = np.zeros(n); m = N(.019); d[m:] = lp(y, 2400, 1)[:-m]; return finish(norm(clip(norm(comp(y + d * .12 + w * .06, -20, 2., .004, .1), .95))), .3)
    if how == 'speaker':
        x = level(x, -25, 3.); n = len(x) + N(1.); y = tinny(pad(x, n), 190, 5600, 1.25, 1.5); return finish(norm(clip(norm(y + pad(conv(y, room8('green')).mean(1), n) * .09, .95))), .4)
    if how == 'tram':
        x = level(x, -25, 3.); n = len(x) + N(.5); y = tinny(pad(x, n), 260, 4600, 1.5, 3.); return finish(norm(clip(norm(chime(n, 79, .0, .10) * 0 + y + pad(conv(y, room8('cabin')).mean(1), n) * .10, .95))), .2)
    if how == 'old':
        x = level(x, -25, 3.); n = len(x) + N(1.2); y = tinny(pad(x, n), 300, 3900, 1.9, 4.); t = T(n); y = y * (1 + .10 * np.sin(2 * np.pi * 47 * t)) + crush(y, 3, 7) * .22; return finish(norm(clip(norm(y + pad(conv(y, room8('gorge')).mean(1), n) * .14, .95))), .5)
    if how == 'stage':
        x = level(deess(x), -25, 3.); n = len(x) + N(1.5); y = tinny(pad(x, n), 210, 5000, 1.5, 3.); d = np.zeros(n)
        for s, g in ((.145, .34), (.29, .16), (.47, .07)): m = N(s); d[m:] += lp(y, 2300, 1)[:-m] * g
        return finish(norm(clip(norm(y + d + pad(conv(y, room8('green')).mean(1), n) * .10, .95))), .5)
    x = level(deess(shelf(x, 200, 1.5, False)), -27, 3.); n = len(x) + N(1.4); y = pad(x, n); w = pad(conv(y, HALL_).mean(1), n); return finish(norm(clip(norm(comp(y + w * .10, -20, 2., .004, .1), .95))), .5)      # the other one: she is not anywhere
HALL_ = space('hall', 50)
