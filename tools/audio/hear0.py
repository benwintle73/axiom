"""Nobody who made the prologue could listen to it, so it is measured. usage: python hear0.py [porter|seams|mix ...]     (no args = all three)     words DIR_OF_THE_SPEECH_MODELS     cast SPEAKER_MODEL.onnx
porter  one lap round the listener (scenes0 'porter', building from 'empty'): is it heard over the building, on the right side, all the way round?
seams   every loop as it ships: the step at the join, and the level each side of it
mix     every scene of scenes0: loudness, peaks, clipping; and how far the words stand above everything under them (scenes *_nv are the same without voices)
words   every line as it ships, at both sizes, written down again by the listener speech0.py uses: share of letters that come back wrong
cast    how alike the voices are to an ear trained on speakers (sherpa-onnx speaker embedding), 1 = the same person. The dry takes, against each other and against the cast of chapters 1 to 3"""
import sys, os, glob, json, subprocess; from check import load, L as LU; from dsp import *
D = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../assets/audio/c0')) + '/'; HERE = os.path.dirname(os.path.abspath(__file__)); F = np.geomspace(90, 9000, 21)
def bands(x, hop=.05): f, t, Z = S.stft(x, SR, nperseg=4096, noverlap=4096 - int(hop * SR), axis=0); P = np.abs(Z) ** 2; return np.stack([P[(f >= a) & (f < b)].sum(0) for a, b in zip(F[:-1], F[1:])]) + 1e-14
def porter():
    bed = np.median(bands(load('s0_empty')), 2) + 10 ** (-72 / 10) / len(F); x = load('s0_porter'); B = bands(x)[:, :, 30:-10]; r = 10 * np.log10(B.max(1) / bed.max(1)[:, None]); best = r.max(0); t = np.linspace(1.5, 15.5, B.shape[2])
    def side(a, b): m = (t > a) & (t < b); w = r[:, m] > 3; return 10 * np.log10((B[:, 1][:, m] * w).sum() / ((B[:, 0][:, m] * w).sum() + 1e-14))
    i = int(np.argmax(np.percentile(r, 90, 1))); print(f'porter: over the building {np.percentile(best, 90):.1f} dB at {F[i]:.0f} Hz, clear of it (6 dB) {100 * (best > 6).mean():.0f} % of the lap; right minus left: on the right {side(2.5, 5.5):+.1f} dB, on the left {side(10.5, 13.5):+.1f} dB; peak {abs(x).max():.2f}')
def seams():
    man = json.load(open(D + 'manifest.json')); X = N(man['xf']); worst = []
    for sh in man['sheets'].values():
        if not sh['loop'] or not os.path.exists(D + sh['file']): continue
        y = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', D + sh['file'], '-f', 'f32le', '-ar', '48000', '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, sh['ch']).astype(float); off = int(np.argmax(np.abs(y[:N(.32), 0]))) - N(man['mark']) if sh['file'].endswith('mp3') else 0
        for k, v in sh['s'].items():
            s, d, g = v[0]; a = N(s) + off; x = y[a:a + N(d)].copy(); w = np.linspace(0, 1, X, endpoint=False)[:, None]; x[-X:] = x[-X:] * (1 - w) + y[a - X:a] * w; z = np.concatenate([x[-N(.4):], x[:N(.4)]]); m = N(.4); dz = np.abs(np.diff(z, axis=0)).max(1); rms = lambda q: todb(np.sqrt((q ** 2).mean()) + 1e-9)
            worst.append((dz[m - 1] / np.percentile(dz, 99), rms(z[m:m + N(.1)]) - rms(z[m - N(.1):m]), k, len(x) / SR))
    for q, l, k, d in worst: print(f'loop {k:10s} {d:5.2f} s   step at the join / 99th percentile step {q:.2f}   level after minus before {l:+.1f} dB')
    print('loops that click:', [k for q, l, k, d in worst if q > 1.6] or 'none')
def mix():
    for p in sorted(glob.glob(os.path.dirname(D[:-1]) + '/../../shots/audio/s0_*.f32')):
        n = os.path.basename(p)[:-4]; x = load(n); w = N(3.); q = [LU(x[i:i + w]) for i in range(0, len(x) - w + 1, N(1.))]; j = np.abs(np.diff(x, axis=0)).max(); print(f'{n:14s} {len(x) / SR:4.0f} s  loudness {LU(x):6.1f}, loudest 3 s {max(q):6.1f}, quietest {min(q):6.1f}  peak {np.abs(x).max():.3f}, samples over .97: {(np.abs(x) > .97).sum()}, largest step {j:.2f}, nan {bool(np.isnan(x).any())}')
        if n.endswith('_nv') or not os.path.exists(p[:-4] + '_nv.f32'): continue
        a, b = bp(x.mean(1), 400, 4500), bp(load(n + '_nv').mean(1), 400, 4500); m = min(len(a), len(b)); h = N(.1); A, C = [np.array([(y[i:i + h] ** 2).mean() for i in range(0, m - h, h)]) + 1e-12 for y in (a, b)]; C = np.convolve(C, np.ones(7) / 7, 'same'); r = 10 * np.log10(A / C); on = r > 5; print(f'   words over everything else, 400-4500 Hz: median {np.median(r[on]):.1f} dB, weakest tenth {np.percentile(r[on], 10):.1f} dB, audible {on.sum() * .1:.1f} s')
def words(root):
    import speech0, difflib; from speech0 import S2; M = S2.Mouth(root, 2); man = json.load(open(D + 'manifest.json')); C = __import__('speech0_cast').L
    for key, sr in (('file', 24000), ('lo', 24000)):
        E = {}
        for n in ('talk0', 'talk1', 'talk2'):
            sh = man['sheets'][n]; y = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', D + sh[key], '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True, check=True).stdout, '<f4'); off = int(np.argmax(np.abs(y[:int(.32 * sr)]))) - int(man['mark'] * sr)
            for k, v in sh['s'].items():
                if k[:2] == 'v_': a = int(v[0][0] * sr) + off; x = y[a:a + int(v[0][1] * sr)]; h = M.hear(x / np.abs(x).max() * .8, sr); t = ' '.join(q[0] for q in C[k[2:]][1] if isinstance(q, tuple)); E[k[2:]] = (1 - difflib.SequenceMatcher(None, S2.LEVEL(t), S2.LEVEL(h), autojunk=False).ratio(), h)
        e = np.array([q[0] for q in E.values()]); print(f"{'desktop' if key == 'file' else 'phone'}: {len(e)} lines, {(e < .02).sum()} word for word, mean error {100 * e.mean():.1f} %"); [print(f'   {k:10s} {q[0]:.2f}  {q[1]}') for k, q in E.items() if q[0] > .06]
def cast(model):
    import sherpa_onnx as so, speech0_cast as C0, speech3_cast as C3, speech2_cast as C2; X = so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=model, num_threads=2)); E = {}
    def add(d, who):
        for k, w in who.items():
            p = f'{HERE}/voices/{d}{k}.flac'
            if os.path.exists(p): E.setdefault(w, []).append(np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-ar', '16000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4'))
    new = list(dict.fromkeys(C0.WHO.values())); add('c0/', C0.WHO); add('c3/', {k: v[0] for k, v in C3.L.items() if v[0] != 'kade'}); add('c2/', {k: v[0] for k, v in C2.L.items() if v[0] not in ('kade', *E)}); V = {}
    for w, xs in E.items(): s = X.create_stream(); s.accept_waveform(16000, np.concatenate(xs)[:16000 * 40]); s.input_finished(); v = np.array(X.compute(s)); V[w] = v / np.linalg.norm(v)
    for w in new: print(f'{w:8s} nearest:', ', '.join(f'{k} {V[w] @ v:.2f}' for k, v in sorted(V.items(), key=lambda q: -(V[w] @ q[1])) if k != w)[:110])
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['cast']: cast(a[1])
    elif a[:1] == ['words']: words(a[1])
    else: [dict(porter=porter, seams=seams, mix=mix)[k]() for k in a or ('porter', 'seams', 'mix')]
