"""Speaks every line of chapter 3 (src/core/lines_resistance.js) and keeps the best take, dry, in tools/audio/voices/c3/*.flac. The work is speech2.py's; the cast and directions are speech3_cast.py's. Only needed when a line changes.
usage: python speech3.py DIR_WITH_BOTH_UNPACKED [line or speaker ...]      crowd: the murmur, the panic and the child's song"""
import sys, re, os, numpy as np; import speech2 as S2, speech3_cast as C3; from speech import HERE, SR, trim
S2.CAST.update(C3.CAST); S2.SHAPE.update(C3.SHAPE); S2.L = C3.L; S2.OUT = HERE + '/voices/c3'; S2.TAIL.update(signal=1.0, reyes=.12)
S2.SEC = {k: float(s) for k, s in re.findall(r"(\w+): \['[^']*', '(?:[^'\\]|\\.)*', ([\d.]+)\]", open(HERE + '/../../src/core/lines_resistance.js').read())}
def child(M):
    """a small girl singing to herself while she draws: Echo's four notes, and then the answer. Nobody taught her that. The voice is spoken, then its melody is replaced"""
    import pyworld as pw; out = []
    for m, sec, w in ((67, .5, 'la'), (75, .5, 'la'), (74, .5, 'la'), (69, .85, 'laa'), (None, .5, 0), (69, .45, 'la'), (72, .45, 'la'), (74, .5, 'la'), (67, 1., 'laa')):
        if m is None: out.append(np.zeros(int(sec * SR))); continue
        x = np.ascontiguousarray(trim(M.say('Laa.', 101, 1.15, .4, .2)), float); f, t = pw.harvest(x, SR, f0_floor=90, f0_ceil=600); f = pw.stonemask(x, f, t, SR); sp = pw.cheaptrick(x, f, t, SR); ap = pw.d4c(x, f, t, SR); v = np.flatnonzero(f > 0); a, b = v[0], v[-1]; n = int(sec / .005); idx = np.clip(np.concatenate([np.arange(a, a + 14), np.linspace(a + 14, a + (b - a) * .6, max(4, n - 24)), np.linspace(a + (b - a) * .6, b, 10)]).astype(int), 0, len(f) - 1)
        s = np.arange(len(idx)) * .005; hz = 440 * 2 ** ((m - 69) / 12) * 2 ** ((.18 * np.sin(2 * np.pi * 5.1 * s) * np.clip(s / .4, 0, 1) - .9 * np.exp(-s / .035)) / 12); warp = 1.16; q = np.arange(sp.shape[1]); g = np.minimum(q / warp, sp.shape[1] - 1); S = np.exp(np.stack([np.interp(g, q, np.log(z)) for z in sp[idx]])).copy(order='C'); A = np.clip(np.stack([np.interp(g, q, z) for z in ap[idx]]) + .05 * (q / len(q) > .15), 1e-3, 1 - 1e-6).copy(order='C'); y = pw.synthesize(hz, S, A, SR); e = np.minimum(1, np.minimum(np.arange(len(y)) / (.02 * SR), (len(y) - np.arange(len(y))) / (.06 * SR))); out.append(y / np.abs(y).max() * e)
    return np.concatenate(out) * .8
if __name__ == '__main__':
    only = sys.argv[2:]
    if only == ['crowd']:
        import soundfile as sf; M = S2.Mouth(sys.argv[1]); os.makedirs(S2.OUT, exist_ok=True)
        for k, (sid, t) in {**C3.CROWD, **C3.PANIC}.items(): x = trim(M.say(t, sid, 1.08 if k[0] == 'm' else .88, .6, .65)); sf.write(f'{S2.OUT}/_{k}.flac', x / np.abs(x).max() * .9, SR, subtype='PCM_16'); print(k, round(len(x) / SR, 2))
        x = child(M); sf.write(f'{S2.OUT}/_child.flac', x, SR, subtype='PCM_16'); print('child', round(len(x) / SR, 2))
    else: S2.main(sys.argv[1], only)
