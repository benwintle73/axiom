"""Chapter 8: who says each line (speak.py makes them) and how it is heard: near (in his own head, as always), room (a voice for rooms), speaker (AXIOM out of doors), tram, old (the white machines), open (a person beside you), stage (over the bandstand's microphone)."""
import re, os
_s = open(os.path.dirname(os.path.abspath(__file__)) + '/../../src/core/lines_garden.js').read()
NAME = {'KADE': 'kade', '': 'echo', 'AXIOM': 'axiom', 'VANE': 'vane', 'GRACE': 'graceold', 'JOSS': 'joss', 'MAREN': 'maren', 'GORDON': 'gordon', 'WOMAN': 'woman', 'MAN': 'man', 'CHILD': 'kid', 'STREETCAR': 'streetcar', 'ASSISTANT': 'assistant', 'OLD UNIT': 'tv'}
L = {k: (NAME[w], []) for k, w in re.findall(r"(\w+): \['([^']*)', '", _s)}; WHO = {k: v[0] for k, v in L.items()}
HOW = {k: ('stage' if k in ('b_name', 'b_tell', 'b_go', 'b_not') else 'tram' if w == 'streetcar' else 'old' if w == 'tv' else ('room' if k[0] in 'fau' else 'speaker') if w == 'axiom' else 'letter' if w == 'echo' else 'near' if w == 'kade' else 'open') for k, w in WHO.items()}
