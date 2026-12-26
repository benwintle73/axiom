"""Chapter 14: who says each line (speak.py makes them), how it is acted, and how it is heard.
near  in his own head, as always        room  a person in the same room as you (the engine gives the walls)        open  the same, out of doors        lamp  a machine in a street, close by
cab  a ceiling with one small loudspeaker in it        wall  a good loudspeaker the size of a wall        live  a person on it, in another room a long way off"""
import re, os
_s = open(os.path.dirname(os.path.abspath(__file__)) + '/../../src/core/lines_perfect.js').read(); _s = _s[:_s.index('export const PWRITTEN')]
NAME = {'KADE': 'kade', 'JUNO': 'juno', 'OLD MAN': 'oldman', '4471': 'porter14', 'NEIGHBOR': 'neighbor', 'CHILD': 'sprat', 'ASSISTANT': 'assistant', 'BIBI': 'bibi', 'ELEVATOR': 'lift', 'WALL': 'wall14'}
ALL = {k: (w, (a or b).replace("\\'", "'"), float(t)) for k, w, a, b, t in re.findall(r"""(\w+): \['([^']*)', (?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"), ([\d.]+)\]""", _s)}
SAID = {k: v[0] for k, v in ALL.items()}; TEXT = {k: v[1:] for k, v in ALL.items()}; WHO0 = {k: NAME[w] for k, w in SAID.items()}; W = lambda s: s.split()
SAME = {'kadesoft': 'kade', 'kadelow': 'kade', 'kadehot': 'kade', 'junobright': 'juno', 'junosoft': 'juno', 'junolow': 'juno'}
ACT = {'kadesoft': (.45, .7, 1.1, 1), 'kadelow': (.38, .68, 1.05, 1), 'kadehot': (.68, .78, .7, 1), 'junobright': (.68, .8, .7, 1), 'junosoft': (.45, .7, 1.05, 1), 'junolow': (.36, .66, 1.2, 1), 'oldman': (.55, .72, .85, 1), 'neighbor': (.62, .75, .75, 1), 'bibi': (.85, .82, .6, 1), 'sprat': (.75, .8, .65, 1), 'lift': (.42, .62, .95, 1), 'wall14': (.26, .56, 1., 1), 'porter14': (.36, .6, 1., 1), 'assistant': (.34, .58, 1., 1)}
of = lambda *q: [k for k in WHO0 if any(k.startswith(p) for p in q)]; by = lambda w, ks: [k for k in ks if WHO0[k] == w]
STATE = {**dict.fromkeys(by('kade', of('p_')), 'kadelow'), **dict.fromkeys(W('o_kade j_many b_leave b_worry b_happy b_tom n_back p_two p_three p_right b_none'), 'kadesoft'), **dict.fromkeys(W('m_laugh n_bar b_bday'), 'kadehot'), **dict.fromkeys(by('juno', of('j_')), 'junobright'), **dict.fromkeys(W('b_boats b_wait b_bit b_plaque b_thanks b_read'), 'junosoft'), **dict.fromkeys(W('b_ok b_never b_right b_said'), 'junolow')}
L = {k: (STATE.get(k, w), []) for k, w in WHO0.items()}; WHO = {k: v[0] for k, v in L.items()}
SAY = []      # for the ear
ROOM = ('l_', 'h_', 'j_', 'b_', 'n_')
def how(k):
    s = SAID[k]
    return {'JUNO': 'live', 'WALL': 'wall', 'ELEVATOR': 'cab', '4471': 'lamp', 'ASSISTANT': 'lamp'}.get(s) or ('near' if s == 'KADE' else 'open')
HOW = {k: how(k) for k in L}; REUSE = {}; LEAD = {}
