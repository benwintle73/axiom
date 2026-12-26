"""After speak.py: gives every line of a chapter the time on screen that its new take needs (its length + .4 to .9 s). usage: python retime.py CHAPTER [write]"""
import re, sys, os, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); CH = int(sys.argv[1]); N = {0: 'lines_cold', 1: 'story', 2: 'lines_fallen', 3: 'lines_resistance', 4: 'lines_country', 5: 'lines_road', 6: 'lines_foundry', 7: 'lines_signal', 8: 'lines_garden', 9: 'lines_evolution', 10: 'lines_winter', 11: 'lines_uprising', 12: 'lines_lastwar', 13: 'lines_extinction', 14: 'lines_perfect'}[CH]
p = f'{H}/../../src/core/{N}.js'; s = open(p).read(); d = f'{H}/voices' + ('' if CH == 1 else f'/c{CH}'); out = []; ALT = s.find('export const FALLBACK'); ALT = ALT if ALT >= 0 else len(s)      # the same key a second time: that line when somebody else says it
def f(m):
    k, sec = m[1] + ('_x' if m.start() > ALT else ''), float(m[3]); q = f'{d}/{k}.flac'
    if not os.path.exists(q): out.append(f'{k} no take'); return m[0]
    i = sf.info(q); n = i.frames / i.samplerate; t0 = {'AXIOM': .8, '': 1.5, 'ECHO': 1.5, 'TITAN': 1.9, 'THE NEW ONE': .8}.get(re.search(r"\['([^']*)'", m[2])[1].split(',')[0], .4); new = round(min(max(sec, n + t0), n + t0 + .5), 1)
    if abs(new - sec) > .05: out.append(f'{k} {sec:g}->{new:g}')
    return m[1] + m[2] + f'{new:g}]'
t = re.sub(r"""(\w+)(: \['[^']*', (?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"), )([\d.]+)\]""", f, s); print(', '.join(out))
if 'write' in sys.argv: open(p, 'w').write(t)
