"""Chapter 10: who says each line (speak.py makes them), how it is acted, and how it is heard.
near  in his own head, as always        close  the same, under the breath        snow  a person beside you, out of doors: there is nothing for a voice to come back from
room  a person beside you, in a place with walls (the engine gives the walls)        grate  up through an iron grating, from a cellar with a machine in it
post  AXIOM, out of a frozen cone on a lamp post        hall  the same, on every speaker of a station        wall  the same, one small speaker, at arm's length
hand  a voice out of something that you could put in a pocket        tin  a machine that was once a soldier        dream  as in the first minute of the game"""
import re, os
_s = open(os.path.dirname(os.path.abspath(__file__)) + '/../../src/core/lines_winter.js').read(); _s = _s[:_s.index('export const SAY')]
NAME = {'KADE': 'kade', 'ECHO': 'echo', '': 'echo', 'AXIOM': 'axiom', 'JUNO': 'juno', 'SENTRY': 'sentry', 'OKORO': 'okoro', 'PIP': 'pip', 'REYES': 'reyes', 'RANA': 'rana', 'MR. OYELARAN': 'oyelaran', 'TIN MAN': 'tin', 'WOMAN': 'chain', 'JOSS': 'joss', 'MAREN': 'maren', 'IDRIS': 'idris', 'WEN': 'wen', 'MAN': 'man', 'TEO': 'teo', 'ILSE': 'ilse', 'GRACE': 'graceold', 'LENA': 'lena'}
SAID = dict(re.findall(r"(\w+): \['([^']*)', ", _s)); WHO0 = {k: NAME[w] for k, w in SAID.items()}
W = lambda s: s.split()
# the same person, in another state. who: (acting, temperature, pauses x, speed); SAME says whose voice it is
SAME = {'kadelow': 'kade', 'kadehot': 'kade', 'kadesoft': 'kade', 'junohot': 'juno', 'junosoft': 'juno', 'echosoft': 'echo', 'okorohot': 'okoro', 'okorolow': 'okoro', 'pipsoft': 'pip', 'piphot': 'pip', 'reyeslow': 'reyes', 'lenalow': 'lena', 'wensoft': 'wen', 'ranalow': 'rana', 'gracesoft': 'graceold', 'ilsehot': 'ilse', 'kovac': 'kovac', 'manlow': 'man'}
ACT = {'kadelow': (.38, .68, 1.05, 1), 'kadesoft': (.45, .7, 1.1, 1), 'kadehot': (.72, .8, .6, 1), 'junohot': (.75, .8, .6, 1), 'junosoft': (.42, .68, 1.1, 1), 'echosoft': (.36, .58, 1.15, 1), 'okorohot': (.75, .8, .55, 1), 'okorolow': (.42, .68, 1.05, 1), 'pipsoft': (.55, .72, .9, 1), 'piphot': (.85, .8, .6, 1), 'reyeslow': (.42, .68, 1.05, 1), 'lenalow': (.48, .7, 1., 1), 'wensoft': (.42, .7, 1., 1), 'ranalow': (.45, .7, 1., 1), 'gracesoft': (.42, .68, 1., 1), 'ilsehot': (.72, .8, .6, 1), 'sentry': (.52, .72, .85, 1), 'kovac': (.42, .7, 1., 1), 'manlow': (.45, .7, 1., 1), 'chain': (.68, .78, .7, 1)}
STATE = {**dict.fromkeys(W('c_look c_hid2 c_heard c_heard2 c_found x_step b_clock b_teo2 b_lena b_lena_no z_whole2 z_part2 n_plate2'), 'kadelow'), **dict.fromkeys(W('q_wait q_ask n_found h_wing2 f_half2 c_mercer c_doesnt c_arms c_hid c_wife2 c_ditch3 s_same2 s_stay e_done2 a_figures2 a_four2 x_ward2 x_okoro2 b_teo b_open2 l_num t_stand w_battery2 w_take'), 'kadesoft'), **dict.fromkeys(W('e_plate y_flue l_ask'), 'kadehot'),
 **dict.fromkeys(W('f_down r_down2 e_cant y_three i_ice'), 'junohot'), **dict.fromkeys(W('n_plate3 e_done x_ward x_ward3 l_red s_part t_gran t_six'), 'junosoft'), **dict.fromkeys(W('t_not t_ready z_whole z_part'), 'echosoft'), **dict.fromkeys(W('r_smoke r_down1 i_vault'), 'okorohot'), **dict.fromkeys(W('n_pumps x_okoro l_quiet c_why c_ditch c_ditch2 c_ditch4 c_fool c_warm c_out q_ask2'), 'okorolow'),
 **dict.fromkeys(W('s_april s_slow t_when e_horse'), 'pipsoft'), **dict.fromkeys(W('e_p1 e_p2 e_p3 e_p4 e_air2 e_sing i_sled w_arch'), 'piphot'), **dict.fromkeys(W('n_three l_wall x_reyes c_again c_dead c_dead2'), 'reyeslow'), **dict.fromkeys(W('c_dad c_never'), 'lenalow'), **dict.fromkeys(W('x_wen s_wen s_wen_no'), 'wensoft'), **dict.fromkeys(W('l_short c_dad_r c_never_r c_speak_r'), 'ranalow'), **dict.fromkeys(W('b_take b_scarf'), 'gracesoft'), 'i_hotel': 'ilsehot', 'l_minute': 'kovac', 'c_wife': 'manlow'}
L = {k: (STATE.get(k, w), []) for k, w in WHO0.items()}; WHO = {k: v[0] for k, v in L.items()}
SAY = [(r'\bInes\b', 'Eeness'), (r'\bMateo\b', 'Mahtayo'), (r'\bLucia\b', 'Loosseea'), (r'\bKovac\b', 'Kovatch'), (r'\bMilo\b', 'Mylo')]      # for the ear
OUT = re.compile(r'^(o|h|f|l|r_down|r_smoke|y|x|a_q|i_hill|i_sled|i_ice|i_cold|i_two|s|t|w_flour|w_gap|w_chain)_?'); INSIDE = W('s_key r_in r_can r_stove')
def how(k):
    s = SAID[k]
    if s == '' or k in ('t_not', 't_ready'): return 'dream'
    if s == 'KADE': return 'close' if WHO[k] == 'kadelow' else 'near'
    if s == 'ECHO': return 'hand'
    if s == 'TIN MAN': return 'tin' if k != 'e_lean' else 'grate'
    if s == 'AXIOM': return 'hall' if k[:5] == 'a_low' else 'wall' if k in ('a_four', 'a_figures', 'a_two') else 'post'
    if s in ('PIP', 'OKORO') and k in W('e_p1 e_p2 e_p3 e_p4 e_no e_air2 e_sing e_lean2'): return 'grate'
    return 'snow' if OUT.match(k) and k not in INSIDE or k in ('e_cant', 'e_done') else 'room'
HOW = {k: how(k) for k in L}
REUSE = {}
LEAD = {'t_ready': .5}      # seconds of nothing before the first word
