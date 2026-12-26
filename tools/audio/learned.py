"""What a machine says out loud when the network has worked out how you fight: one line for each habit in src/core/learn.js (HEARD, the screen shows the same words), and one when it gives the idea up.
It is AXIOM's own voice through the speaker in a machine's chest: close, hard-edged, calm. Heard in every chapter that can learn, so it has its own small folder, assets/audio/learn.
usage: python learned.py say DIR_WITH_THE_MODELS [line ...]    then    python learned.py build"""
import sys, os, re, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); DRY = HERE + '/voices/learn'; OUT = HERE + '/../../assets/audio/learn'
src = open(HERE + '/../../src/core/learn.js').read(); SAID = dict(re.findall(r"(\w+): '((?:[^'\\]|\\.)*)'", re.search(r'export const HEARD = \{(.*?)\n\};', src, re.S)[1]))
if __name__ == '__main__' and sys.argv[1] == 'say':
    only = sys.argv[3:]; d = sys.argv[2]; sys.argv = ['speak.py', d, '1']; sys.path.insert(0, HERE); import speak as P, soundfile as sf, soxr
    P.HOW['axiom'] = (.42, .6, .6, 1.); os.makedirs(DRY, exist_ok=True)
    for k, t in SAID.items():
        if only and k not in only: continue
        x, r, h = P.take('axiom', t); sf.write(f'{DRY}/{k}.flac', soxr.resample(x, 24000, P.SR), P.SR); print(k, round(len(x) / 24000, 2), round(r, 2), h, flush=True)
if __name__ == '__main__' and sys.argv[1] == 'build':
    sys.path.insert(0, HERE); import soundfile as sf, soxr, build as B, numpy as np; from voices import *; from voices8 import tinny
    def heard(k):
        x, sr = sf.read(f'{DRY}/{k}.flac'); x = soxr.resample(x, sr, SR); x = level(deess(x), -26, 3.2); n = len(x) + N(.35); a = pad(x, n); y = tinny(a, 240, 5600, 1.25, 3.); y = y * .8 + (a * np.abs(y).max() / np.abs(a).max()) * .28   # still every word
        i = N(.001); c = noise(N(.03), rng('learned', k)) * np.exp(-T(N(.03)) / .006); y = pad(np.concatenate([np.zeros(N(.05)), y]), n + N(.05)); y[:len(c)] += bp(c, 900, 5000) * .5 * np.abs(y).max() / np.abs(c).max()       # the speaker opens
        return finish(norm(clip(norm(y, .97)), .94), .06)
    B.OUT = os.path.abspath(OUT); os.makedirs(B.OUT, exist_ok=True); B.SHEETS.clear(); B.SHEETS['learn'] = (1, 80, 40, {'ln_' + k: (-16, (lambda k: lambda: [heard(k)])(k)) for k in SAID}); B.build(['learn'])
