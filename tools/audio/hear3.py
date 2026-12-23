"""The Stalker is a sound before it is a thing: can you tell that it is there, on which side, and that it is above you and not beside you?
Reads the offline renders of tools/dev/audio/scenes3.mjs: 'over' (on the ceiling), 'floor' (the same machine down), 'sentinel' and 'bed'. One lap round the listener, 12 m out.
usage: python hear3.py"""
import numpy as np; from check import load; from dsp import *
F = np.geomspace(90, 9000, 21)
def bands(x, hop=.05): f, t, Z = S.stft(x, SR, nperseg=4096, noverlap=4096 - int(hop * SR), axis=0); P = np.abs(Z) ** 2; return np.stack([P[(f >= a) & (f < b)].sum(0) for a, b in zip(F[:-1], F[1:])]) + 1e-14
bed3 = np.median(bands(load('s3_bed')), 2) + 10 ** (-72 / 10) / len(F); sp = {}
for k in ('over', 'floor', 'sentinel'):
    B = bands(load('s3_' + k))[:, :, 30:-10]; r = 10 * np.log10(B.max(1) / bed3.max(1)[:, None]); best = r.max(0); t = np.linspace(1.5, 15.5, B.shape[2]); i = int(np.argmax(np.percentile(r, 90, 1)))
    def side(a, b): m = (t > a) & (t < b); w = r[:, m] > 3; return 10 * np.log10((B[:, 1][:, m] * w).sum() / ((B[:, 0][:, m] * w).sum() + 1e-14))
    x = load('s3_' + k); m = B.sum(1).mean(1); m = 10 * np.log10(m + 1e-12); sp[k] = m - m.mean(); print(f'{k:9s} over bed {np.percentile(best, 90):5.1f} dB at {F[i]:5.0f} Hz, clear of it {100 * (best > 6).mean():3.0f} % of the time; right minus left: east {side(2.5, 5.5):+5.1f} dB, west {side(10.5, 13.5):+5.1f} dB; peak {abs(x).max():.2f}; centre {(F[:-1] * B.sum(1).mean(1)).sum() / B.sum(1).mean(1).sum():.0f} Hz')
print('likeness of spectra:', ', '.join(f'{a}/{b} {sp[a] @ sp[b] / np.linalg.norm(sp[a]) / np.linalg.norm(sp[b]):.2f}' for a, b in (('over', 'floor'), ('over', 'sentinel'), ('floor', 'sentinel'))))
