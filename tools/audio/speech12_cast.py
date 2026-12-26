"""Chapter 12: who says each line (speak.py makes them), how it is acted, and how it is heard. Categories as in speech11_cast.py, and: big  very large, and a long way up        deck  through a tin megaphone        note  read out, in an empty room"""
import re, os
_s = open(os.path.dirname(os.path.abspath(__file__)) + '/../../src/core/lines_lastwar.js').read()
NAME = {'KADE': 'kade', 'ECHO': 'echo', 'AXIOM': 'axiom', 'JUNO': 'juno', 'OKORO': 'okoro', 'IDRIS': 'idris', 'TIN MAN': 'tin', 'PIP': 'pip', 'REYES': 'reyes', 'MR. OYELARAN': 'oyelaran', 'MAGNUS': 'magnus', 'WEN': 'wen', 'JOSS': 'joss', 'TITAN': 'titan', 'NEW UNIT': 'newunit'}
ALL = {k: (w, (a or b).replace("\\'", "'"), float(t)) for k, w, a, b, t in re.findall(r"""(\w+): \['([^']*)', (?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"), ([\d.]+)\]""", _s)}
_low = lambda t: re.sub(r'\bi\b', 'I', re.sub(r'(^|[.?!] )([a-z])', lambda m: m[1] + m[2].upper(), t.lower()))
SAID = {k: v[0] for k, v in ALL.items()}; TEXT = {k: (_low(v[1]) if v[0] == 'TITAN' else v[1], v[2]) for k, v in ALL.items()}; WHO0 = {k: NAME[w] for k, w in SAID.items()}; W = lambda s: s.split()
SAME = {'kadelow': 'kade', 'kadehot': 'kade', 'kadesoft': 'kade', 'junosoft': 'juno', 'echosoft': 'echo', 'okorohot': 'okoro', 'okorolow': 'okoro', 'piplow': 'pip', 'pipsoft': 'pip', 'piphot': 'pip', 'reyeslow': 'reyes', 'reyeshot': 'reyes', 'jossout': 'joss', 'idrishot': 'idris', 'axiomsoft': 'axiom'}
ACT = {'kadelow': (.38, .68, 1.05, 1), 'kadesoft': (.45, .7, 1.1, 1), 'kadehot': (.72, .8, .6, 1), 'junosoft': (.42, .68, 1.1, 1), 'echosoft': (.36, .58, 1.15, 1), 'okorohot': (.78, .8, .5, 1), 'okorolow': (.42, .68, 1.05, 1), 'piplow': (.5, .72, .9, 1), 'pipsoft': (.5, .7, 1., 1), 'piphot': (.88, .8, .55, 1), 'reyeslow': (.42, .68, 1.05, 1), 'reyeshot': (.65, .75, .6, 1), 'jossout': (.8, .8, .55, 1), 'idris': (.6, .75, .75, 1), 'idrishot': (.75, .8, .6, 1), 'axiomsoft': (.3, .6, 1.2, 1), 'magnus': (.5, .72, .85, 1), 'titan': (.25, .55, 1.3, 1), 'newunit': (.18, .5, .7, 1)}
STATE = {**dict.fromkeys(W('d_gone hk_duct'), 'kadelow'), **dict.fromkeys(W('o_tea k_yes k_lena2 r_yes r_breath e_want e_said e_yes e_three2 j_thank j_me b_short b_raft2 t_belt3 d_help d_all d_sea d_w0 d_w1 d_w2 d_motor d_half h_more z_pip t_birds f_time f_prot f_boots f_card f_rep d_km'), 'kadesoft'), **dict.fromkeys(W('b_hood b_duck s_cross w_arms w_lean w_crack w_what2 w_moss u_turn u_arms'), 'kadehot'),
 'o_dark': 'piplow', **dict.fromkeys(W('d_stuck d_last d_pno d_would d_ask d_ask2 d_ask3 d_one d_wool d_join d_there d_until d_blink d_half2 d_home d_best z_mind n_ow2'), 'pipsoft'), **dict.fromkeys(W('n_ready w_slide w_again w_flew w_push d_done d_home2 y_done n_birds'), 'piphot'), **dict.fromkeys(W('o_came o_knock o_perm j_out j_yes'), 'junosoft'),
 **dict.fromkeys(W('k_pull k_let k_yes2 k_none k_lena k_lena3 h_few h_gave h_asked h_names'), 'okorolow'), **dict.fromkeys(W('b_call b_over b_raft s_lights s_drain w_what u_cover u_reap'), 'okorohot'), 'x_floor': 'reyeshot', 'h_look': 'reyeslow', 'r_yes2': 'reyeslow', 's_joss': 'jossout', 't_fell': 'idrishot', **dict.fromkeys([k for k, w in WHO0.items() if w == 'echo'], 'echosoft'), **dict.fromkeys(['r_%d' % i for i in range(1, 9)], 'axiomsoft')}
L = {k: (STATE.get(k, w), []) for k, w in WHO0.items()}; WHO = {k: v[0] for k, v in L.items()}
SAY = [(r'\bSkerrow\b', 'Skerro'), (r'\bTomas\b', 'Tomahs')]      # for the ear
ROOM = W('o_ r_ y_ d_ x_ j_'); OUTCRY = W('b_call b_over b_raft s_lights s_drain u_cover u_reap w_what')
def how(k):
    s = SAID[k]
    if s == 'KADE': return 'close' if WHO[k] == 'kadelow' else 'near'
    if s == 'ECHO': return 'hand'
    if s == 'TIN MAN': return 'tin'
    if s == 'TITAN': return 'big'
    if s == 'AXIOM': return 'note' if re.match(r'r_\d', k) else 'speaker'
    if s == 'NEW UNIT': return 'unit'
    if s == 'MR. OYELARAN': return 'deck'
    if k in OUTCRY or k == 's_joss': return 'far'
    return 'room' if any(k.startswith(q) for q in ROOM) else 'open'
HOW = {k: how(k) for k in L}; REUSE = {}; LEAD = {}
