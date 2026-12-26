"""Chapter 13 and what comes after it: who says each line (speak.py makes them), how it is acted, and how it is heard.
near  in his own head, as always        close  the same, under the breath        room  a person beside you, with walls (the engine gives the walls)        open  the same, out of doors
hand  a voice out of a small radio        dream  as in the first minute of the game        host  the voice of the room: from nowhere in particular        far  the same, a long way off, over a speaker
tin  a machine that was once a soldier        unit  one of theirs        lamp  a machine in a street, close by        deep  something under a great deal of water"""
import re, os
_f = open(os.path.dirname(os.path.abspath(__file__)) + '/../../src/core/lines_extinction.js').read(); _s, _b = _f.split('export const FIRSTLIGHT'); _b = _b[:_b.index('export const WRITTEN')]
NAME = {'KADE': 'kade', 'ECHO': 'echo', 'AXIOM': 'axiom', 'JUNO': 'juno', 'OKORO': 'okoro', 'PIP': 'pip', 'WEN': 'wen', 'TIN MAN': 'tin', 'FUMIKO': 'fumiko', 'GORDON': 'gordon', 'WOMAN': 'woman', 'CHILD': 'kid', 'ASSISTANT': 'assistant', 'UNIT': 'sentinel', 'THE NEW ONE': 'newone', 'THE WEATHER': 'weather', 'THE DEEP WATER': 'deepwater'}
_p = lambda s: {k: (w, (a or b).replace("\\'", "'"), float(t)) for k, w, a, b, t in re.findall(r"""(\w+): \['([^']*)', (?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"), ([\d.]+)\]""", s)}
LATER = _p(_b); ALL = {**_p(_s), **LATER}; SAID = {k: v[0] for k, v in ALL.items()}; TEXT = {k: v[1:] for k, v in ALL.items()}; WHO0 = {k: NAME[w] for k, w in SAID.items()}; W = lambda s: s.split()
# two voices finish one sentence: each said all of it, and the take was cut where they change over (2.88 s into the first, 2.24 s into the second)
WHOLE = 'I can hear you. You are a long way off.'; TEXT['r_mix'] = (WHOLE, 4.3); TEXT['r_mix2'] = (WHOLE, 1.8)
SAME = {'kadelow': 'kade', 'kadehot': 'kade', 'kadesoft': 'kade', 'kadetired': 'kade', 'junohot': 'juno', 'junosoft': 'juno', 'junotired': 'juno', 'echosoft': 'echo', 'okorolow': 'okoro', 'pipsoft': 'pip', 'axiomsoft': 'axiom', 'fumikosoft': 'fumiko'}
ACT = {'kadelow': (.38, .68, 1.05, 1), 'kadesoft': (.45, .7, 1.1, 1), 'kadehot': (.72, .8, .6, 1), 'kadetired': (.36, .66, 1.3, 1), 'junohot': (.75, .8, .6, 1), 'junosoft': (.42, .68, 1.1, 1), 'junotired': (.36, .65, 1.3, 1), 'echosoft': (.36, .58, 1.15, 1), 'okorolow': (.42, .68, 1.05, 1), 'pipsoft': (.5, .7, 1., 1), 'axiomsoft': (.32, .6, 1.2, 1), 'fumiko': (.5, .7, .95, 1), 'fumikosoft': (.42, .66, 1.1, 1), 'sentinel': (.22, .52, 1.1, 1), 'newone': (.32, .58, 1.1, 1), 'weather': (.42, .62, .9, 1), 'deepwater': (.26, .56, 1.3, 1), 'gordon': (.6, .75, .75, 1), 'woman': (.6, .75, .75, 1)}
of = lambda *q: [k for k in WHO0 if any(k.startswith(p) for p in q)]; by = lambda w, ks: [k for k in ks if WHO0[k] == w]
STATE = {**dict.fromkeys(by('axiom', of('q_', 't_', 'e_', 'm_', 'x_', 'g_', 'v_') + W('c_low c_over c_c1 c_h2 n_led n_stop n_mine')), 'axiomsoft'), **dict.fromkeys(by('echo', WHO0), 'echosoft'), **dict.fromkeys(by('kade', of('m_', 'g_one', 'g_date')), 'kadetired'), **dict.fromkeys(by('juno', of('m_')), 'junotired'),
 **dict.fromkeys(W('d_quiet w_face c_off x_river c_no s_1 s_2'), 'kadelow'), **dict.fromkeys(W('n_took n_stuck q_k e_sink e_app e_wall c_h3 c_c3 s_3 r_ready r_once r_a r_b r_c r_call v_ask v_read a_early a_ice c_warm c_dont w_row w_few'), 'kadesoft'), **dict.fromkeys(W('h_pulse p_two n_lift'), 'kadehot'),
 **dict.fromkeys(W('h_rule h_hint p_cross p_think n_own n_go n_on n_if n_caught c_late'), 'junohot'), **dict.fromkeys(W('d_clever n_come n_wait e_let e_bar e_say e_asked c_h4 c_c4 c_e3 c_still'), 'junosoft'),
 **dict.fromkeys(W('x_match m_hell v_then d_ok d_spring'), 'okorolow'), **dict.fromkeys(W('v_all w_reyes w_gap b_ask b_long b_wool b_offer b_thanks'), 'pipsoft'), 'v_tired': 'fumikosoft'}
STATE = {k: v for k, v in STATE.items() if SAME[v] == WHO0[k]}
L = {k: (STATE.get(k, w), []) for k, w in WHO0.items()}; WHO = {k: v[0] for k, v in L.items()}
SAY = [(r'\bthirty-one\b', 'thirty one')]      # for the ear
def how(k):
    s = SAID[k]
    if s == 'KADE': return 'close' if WHO[k] == 'kadelow' else 'near'
    if s == 'ECHO': return 'dream' if k in ('x_echo', 's_echo', 'r_echo', 'r_big', 'r_mix') else 'hand'
    if s == 'TIN MAN': return 'tin'
    if s == 'UNIT': return 'unit'
    if s == 'FUMIKO' or k == 'x_match': return 'hand'
    if s == 'THE DEEP WATER' or k in ('z_new', 'z_ax'): return 'deep'
    if s == 'AXIOM': return 'lamp' if k in LATER else 'host'
    if s == 'THE NEW ONE': return 'lamp' if k in LATER else 'host'
    if s in ('ASSISTANT', 'THE WEATHER'): return 'lamp'
    return 'open' if k in LATER else 'room'
HOW = {k: how(k) for k in L}; REUSE = {}; LEAD = {}
