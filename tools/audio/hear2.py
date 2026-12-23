"""Can you tell who is out there with your eyes shut? Reads the offline renders of tools/dev/audio/scenes2.mjs: one machine walks once round the listener at 38 m (you see 35).
It is rendered alone and set against the bed rendered alone.
over bed   how far its loudest band stands above the empty suburb, and how much of the time it stands 6 dB clear of it          side   level right minus left when it is due east and due west          kind   its band profile against the others
usage: python hear2.py"""
import numpy as np; from check import load; from dsp import *
F = np.geomspace(90, 9000, 21)
def bands(x, hop=.05):
    f, t, Z = S.stft(x, SR, nperseg=4096, noverlap=4096 - int(hop * SR), axis=0); P = np.abs(Z) ** 2; return np.stack([P[(f >= a) & (f < b)].sum(0) for a, b in zip(F[:-1], F[1:])]) + 1e-14      # band, channel, time
# bed: the suburb's own two loops, with a floor where a quiet room and a pair of headphones would put one
E = bands(load('s2_bed')); bed = np.median(E, 2) + 10 ** (-72 / 10) / len(F); prof = {}
for k in ('sentinel', 'hunter', 'scout', 'carrier'):
    B = bands(load('s2_' + k))[:, :, 30:-10]; r = 10 * np.log10(B.max(1) / bed.max(1)[:, None]); best = r.max(0); t = np.linspace(1.5, 15.5, B.shape[2]); side = lambda a, b: (lambda q: 10 * np.log10((q[:, 1] * (r[:, m] > 3)).sum() / ((q[:, 0] * (r[:, m] > 3)).sum() + 1e-14)))(B[:, :, (m := (t > a) & (t < b))])
    p = np.clip(np.percentile(r, 90, 1), 0, None); prof[k] = p / np.linalg.norm(p); i = int(np.argmax(np.percentile(r, 90, 1))); print(f"{k:9s} over bed {np.percentile(best, 90):5.1f} dB at {F[i]:5.0f} Hz, clear of it {100 * (best > 6).mean():3.0f} % of the time; right minus left: east {side(2.5, 5.5):+5.1f} dB, west {side(10.5, 13.5):+5.1f} dB")
    q = [100 * (best[(t > a) & (t < a + 2)] > 6).mean() for a in range(2, 14, 2)]; print('          by two seconds:', ' '.join('%3.0f' % v for v in q))
K = list(prof); print('likeness of band profiles (1 = the same):', ', '.join(f'{a}/{b} {prof[a] @ prof[b]:.2f}' for i, a in enumerate(K) for b in K[i + 1:]))

# the same question put more fairly: the shape of the spectrum with its mean level taken out, and the rhythm (how the loudness moves, 0.5 to 9 times a second)
sh, rh = {}, {}
for k in K:
    B = bands(load('s2_' + k))[:, :, 30:-10].sum(1); m = 10 * np.log10(B.mean(1) + 1e-12); m = m - m.mean(); sh[k] = m / np.linalg.norm(m)
    e = 10 * np.log10(B.sum(0) + 1e-12); f, w = S.welch(e - e.mean(), 20, nperseg=128); q = (f >= .5) & (f < 9); w = np.sqrt(w[q]); print(f'{k:9s} moves most at {f[q][w.argmax()]:.1f} a second, swing {np.percentile(e, 95) - np.percentile(e, 20):.0f} dB, centre {(F[:-1] * B.mean(1)).sum() / B.mean(1).sum():.0f} Hz'); w = w - w.mean(); rh[k] = w / np.linalg.norm(w)
print('spectrum / rhythm likeness:', ', '.join(f'{a}/{b} {sh[a] @ sh[b]:.2f} / {rh[a] @ rh[b]:.2f}' for i, a in enumerate(K) for b in K[i + 1:]))
