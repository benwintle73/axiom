"""After speak.py: gives every line of a chapter the time on screen that its new take needs (its length + .4 to .9 s). usage: python retime.py CHAPTER [write]"""
import re, sys, os, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); CH = int(sys.argv[1]); N = {0: 'lines_cold', 1: 'story', 2: 'lines_fallen', 3: 'lines_resistance', 4: 'lines_country', 5: 'lines_road', 6: 'lines_foundry', 7: 'lines_signal', 8: 'lines_garden'}[CH]
p = f'{H}/../../src/core/{N}.js'; s = open(p).read(); d = f'{H}/voices' + ('' if CH == 1 else f'/c{CH}'); out = []
def f(m):
    k, sec = m[1], float(m[3]); q = f'{d}/{k}.flac'
    if not os.path.exists(q): out.append(f'{k} no take'); return m[0]
    i = sf.info(q); n = i.frames / i.samplerate; t0 = {'AXIOM': .8, '': 1.5, 'ECHO': 1.5}.get(re.search(r"\['([^']*)'", m[2])[1], .4); new = round(min(max(sec, n + t0), n + t0 + .5), 1)
    if abs(new - sec) > .05: out.append(f'{k} {sec:g}->{new:g}')
    return m[1] + m[2] + f'{new:g}]'
t = re.sub(r"""(\w+)(: \['[^']*', (?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"), )([\d.]+)\]""", f, s); print(', '.join(out))
if 'write' in sys.argv: open(p, 'w').write(t)
