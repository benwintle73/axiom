"""Chapter 11: who says each line (speak.py makes them), how it is acted, and how it is heard. What is said in Japanese is in SPOKEN and is made by speak_ja.py.
near  in his own head, as always        close  the same, under the breath        open  a person beside you, out of doors        room  the same, with walls (the engine gives the walls)
hand  a voice out of a small radio        far  shouted down the same radio        tin  a machine that was once a soldier        speaker  AXIOM, out of doors        dream  as in the first minute of the game        unit  one of theirs"""
import re, os
_f = open(os.path.dirname(os.path.abspath(__file__)) + '/../../src/core/lines_uprising.js').read(); _s, _b = _f.split('export const FALLBACK'); _b = _b[:_b.index('export const SPOKEN')]
NAME = {'KADE': 'kade', 'ECHO': 'echo', 'AXIOM': 'axiom', 'JUNO': 'juno', 'OKORO': 'okoro', 'IDRIS': 'idris', 'TIN MAN': 'tin', 'GRACE': 'graceold', 'VANE': 'vane', 'GORDON': 'gordon', 'WOMAN': 'woman', 'ASSISTANT': 'assistant', 'SENTINEL': 'sentinel', 'FUMIKO': 'fumiko', 'KUZE': 'kuze', 'HARUKA': 'haruka', 'DAICHI': 'daichi', 'STATION': 'station', 'OVERLORD': 'overlord'}
_p = lambda s: {k: (w, (a or b).replace("\\'", "'"), float(t)) for k, w, a, b, t in re.findall(r"""(\w+): \['([^']*)', (?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"), ([\d.]+)\]""", s)}
JA = set(re.findall(r"(\w+): '", _f[_f.index('export const SPOKEN'):_f.index('export const SIGNS')])); ALL = {**_p(_s), **{k + '_x': v for k, v in _p(_b).items()}}      # _x: the same line when somebody is not there to say it
SAID = {k: v[0] for k, v in ALL.items()}; TEXT = {k: v[1:] for k, v in ALL.items()}; WHO0 = {k: NAME[w] for k, w in SAID.items()}; W = lambda s: s.split()
SAME = {'kadelow': 'kade', 'kadehot': 'kade', 'kadesoft': 'kade', 'junosoft': 'juno', 'echosoft': 'echo', 'okorohot': 'okoro', 'okorolow': 'okoro', 'idrislow': 'idris', 'fumikosoft': 'fumiko', 'harukasoft': 'haruka', 'harukahot': 'haruka', 'daichihot': 'daichi', 'vanehot': 'vane', 'vanesoft': 'vane', 'gracesoft': 'graceold', 'gracehot': 'graceold'}
ACT = {'kadelow': (.38, .68, 1.05, 1), 'kadesoft': (.45, .7, 1.1, 1), 'kadehot': (.75, .8, .6, 1), 'junosoft': (.42, .68, 1.1, 1), 'echosoft': (.36, .58, 1.15, 1), 'okorohot': (.75, .8, .55, 1), 'okorolow': (.42, .68, 1.05, 1), 'idris': (.6, .75, .75, 1), 'idrislow': (.45, .72, .9, 1), 'fumiko': (.5, .7, .95, 1), 'fumikosoft': (.42, .66, 1.1, 1), 'kuze': (.45, .68, 1.05, 1), 'haruka': (.58, .75, .75, 1), 'harukasoft': (.45, .7, 1.05, 1), 'harukahot': (.78, .8, .55, 1), 'daichi': (.55, .75, .85, 1), 'daichihot': (.7, .78, .6, 1), 'vanehot': (.8, .8, .6, 1), 'vanesoft': (.5, .72, .8, 1), 'gracesoft': (.42, .68, 1., 1), 'gracehot': (.6, .75, .6, 1), 'sentinel': (.22, .52, 1.1, 1)}
STATE = {**dict.fromkeys(W('o_hood o_print o_print2'), 'kadelow'), **dict.fromkeys(W('s_hum f_mother f_coffee f_lights f_all f_word2 d_told d_not d_people2 c_ask2 c_rain2 t_fell t_third t_ready z_long z_shot z_put2 z_gone2 b_brake3 c_ada2'), 'kadesoft'), **dict.fromkeys(W('t_sorry t_hour'), 'kadehot'), 'o_sick': 'idrislow', 'o_full': 'idrislow', 'g_half': 'junosoft',
 **dict.fromkeys([k for k, w in WHO0.items() if w == 'echo'], 'echosoft'), **dict.fromkeys(W('t_out0 t_out1 t_out2 b_foot b_foot_x'), 'okorohot'), 't_mercer': 'okorolow', 'c_ada3': 'okorolow', **dict.fromkeys(W('f_photo f_angry f_drop n_only n_drop z_hot d_listen'), 'fumikosoft'), **dict.fromkeys(W('n_sota n_third n_script n_know n_handles t_doko2 x_gone'), 'harukasoft'), **dict.fromkeys(W('t_out t_hands x_fall1 d_lantern'), 'harukahot'), **dict.fromkeys(W('d_flash d_pach c_seen'), 'daichihot'),
 'g_safe': 'vanehot', 'g_vane': 'vanehot', 'g_wet': 'vanesoft', 'g_grace': 'gracesoft', 'g_stand': 'gracesoft', 'g_armed2': 'gracehot'}
L = {k: (STATE.get(k, w), []) for k, w in WHO0.items() if k not in JA}; WHO = {k: v[0] for k, v in L.items()}
SAY = [(r'\bIkebukuro\b', 'Eekeh-bookooro'), (r'\bUeno\b', 'Oo-eno'), (r'\bAkabane\b', 'Ahkah-bahneh'), (r'\bKawasaki\b', 'Kahwah-sahkee'), (r'\bOshiage\b', 'Oh-shee-ah-geh'), (r'\bDaichi\b', 'Dye-chee'), (r'\bSōta\b', 'Soh-tah'), (r'\bHaruka-chan\b', 'Harooka chahn')]      # for the ear
ROOM = W('f_ n_ m_ c_shogi c_choc c_gun c_cloth c_door s_law s_five s_flat s_suffer o_welcome o_stand t_flat t_third d_push d_save d_pach')
def how(k):
    s = SAID[k]
    if s == 'KADE': return 'close' if WHO.get(k) == 'kadelow' else 'near'
    if s == 'ECHO': return 'dream'
    if s == 'TIN MAN': return 'tin'
    if s == 'AXIOM': return 'speaker'
    if s == 'OKORO' or k == 'c_juno' or s == 'FUMIKO' and k[0] in 'dmz' or s == 'KUZE' and k[0] == 'm': return 'far' if WHO.get(k) == 'okorohot' else 'hand'
    if s in ('ASSISTANT', 'SENTINEL', 'OVERLORD', 'STATION'): return {'STATION': 'hall', 'OVERLORD': 'lord'}.get(s, 'unit')
    return 'room' if any(k.startswith(q) for q in ROOM) else 'open'
HOW = {k: how(k) for k in ALL}; REUSE = {}; LEAD = {'t_ready': .3}
