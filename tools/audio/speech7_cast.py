"""Chapter 7: who says each line (speak.py makes them) and how it is heard: near (in his own head, as always), speaker (the old loudspeakers on the wall), phones (the headphones from the hut), table (across a kitchen table), letter."""
import re, os
_s = open(os.path.dirname(os.path.abspath(__file__)) + '/../../src/core/lines_signal.js').read(); NAME = {'KADE': 'kade', '': 'echo', 'ECHO': 'echo', 'JUNO': 'juno'}
L = {k: (NAME[w], []) for k, w in re.findall(r"(\w+): \['([^']*)', '", _s)}; WHO = {k: v[0] for k, v in L.items()}
HOW = {k: ('phones' if k in ('v_new', 'v_cold', 'v_isit') else 'speaker' if k[0] == 'v' else 'table' if w == 'echo' else 'letter' if w == 'juno' else 'near') for k, w in WHO.items()}
