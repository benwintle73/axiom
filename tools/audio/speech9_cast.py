"""Chapter 9: who says each line (speak.py makes them), how it is acted, and how it is heard.
near  in his own head, as always        close  the same, under the breath: something in the room may be listening        call  Kade, shouting across the library
door speaker room   AXIOM on the ridge, in the halls, and up in the little rooms        a38 a53 a54 a99  the same voice through four ages of machine: warm and slow, to clipped and clean        chest  out of a metal ribcage
old   the machines on cords and the white ones        open  a person beside you        wire  the one in the wires, before the lamp goes        dream  the same one afterward, as in the first minute of the game"""
import re, os
_s = open(os.path.dirname(os.path.abspath(__file__)) + '/../../src/core/lines_evolution.js').read(); _s = _s[:_s.index('export const ANSWERS')]
NAME = {'KADE': 'kade', 'ECHO': 'echo', 'AXIOM': 'axiom', 'AXIOM, 2038': 'ax38', 'AXIOM, 2053': 'ax53', 'AXIOM, 2054': 'ax54', 'AXIOM, LATER': 'ax99', 'JUNO': 'juno', 'MERCER': 'kade', 'BENCH UNIT': 'tv', 'OLD UNIT': 'tv'}
SAID = dict(re.findall(r"(\w+): \['([^']*)', '", _s)); WHO0 = {k: NAME[w] for k, w in SAID.items()}
W = lambda s: s.split()
# the same person, in another state. who: (acting, temperature, pauses x, speed); SAME says whose voice it is
SAME = {'ax38': 'axiom', 'ax53': 'axiom', 'ax54': 'axiom', 'ax99': 'axiom', 'kadelow': 'kade', 'kadehot': 'kade', 'kadesoft': 'kade', 'junohot': 'juno', 'junosoft': 'juno', 'echosoft': 'echo'}
ACT = {'ax38': (.42, .65, 1.35, 1), 'ax53': (.32, .6, 1.1, 1), 'ax54': (.22, .55, .4, 1), 'ax99': (.15, .5, .1, 1), 'kadelow': (.38, .68, 1.05, 1), 'kadesoft': (.45, .7, 1.1, 1), 'kadehot': (.72, .8, .6, 1), 'junohot': (.72, .8, .7, 1), 'junosoft': (.42, .68, 1.1, 1), 'echosoft': (.36, .58, 1.15, 1)}
STATE = {**dict.fromkeys(W('c_alone h_1 h_2 h_5 h_7 h_10 h_12 z_sock'), 'kadelow'), **dict.fromkeys(W('w_card l_card s_hole f_handle t_coat t_read p_noth p_hurt x_noth d_dunno d_lamp2 q_all q_ques v_one v_sleep k_shot x_none l_stop c_cut2'), 'kadesoft'), **dict.fromkeys(W('h_wall s_gun s_sleeve x_call z_wait z_guns z_what v_1 g_can'), 'kadehot'),
 **dict.fromkeys(W('t_told t_ding t_rang t_in z_let z_no z_end d_stop2'), 'junohot'), **dict.fromkeys(W('j_know t_hole3 p_neck p_good h_4 h_6 h_8 h_9 h_11 q_call q_never d_weeks d_lie d_miss c_told c_left c_floor z_noth'), 'junosoft'), **dict.fromkeys(W('v_first v_made v_moved v_same v_happy v_which v_both v_her v_one2 v_sleep2'), 'echosoft')}
L = {k: (STATE.get(k, w), []) for k, w in WHO0.items()}; WHO = {k: v[0] for k, v in L.items()}
SAY = [(r'\bLyne\b', 'Line'), (r'\bP\.S\.', 'P. S.')]      # for the ear
OPEN = W('b_in b_lift b_yes'); BOX = {'ax38': 'a38', 'ax53': 'a53', 'ax54': 'a54', 'ax99': 'a99'}
def how(k):
    s = SAID[k]
    if s == 'MERCER' or s == 'AXIOM' and k[0] == 'z': return 'chest'
    if k == 'x_call': return 'call'
    if WHO0[k] in BOX: return BOX[WHO0[k]]
    if s == 'KADE': return 'close' if WHO[k] == 'kadelow' else 'near'
    if s == 'ECHO': return 'wire' if k[0] == 'q' else 'dream'
    if s == 'AXIOM': return 'door' if k in OPEN else 'speaker'
    return 'old' if WHO0[k] == 'tv' else 'open'
HOW = {k: how(k) for k in L}
REUSE = {'v_dream': '../echo1', 'x_noth': 'p_noth'}      # not spoken again: the first line of the game is that recording, and the machine has only what he said
LEAD = {'d_lamp2': .7}                                    # seconds of nothing before the first word
