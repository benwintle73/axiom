"""The prologue: renders and packs everything only 'The Cold Week' needs into assets/audio/c0 with a manifest of its own. Same tools and same loudness table as build.py; the files of chapters 1 to 3 are not touched.
usage: python build0.py [sheet ...]     (no args = all; -e = new bit rates only)
share: the one sheet it borrows from chapter 1 (the menu's own sounds). There is no weapon and no machine that shoots in this chapter, so nothing else is loaded"""
import sys, os, json; import build as B
from build import v, one; from score0 import *; from voices0 import *
B.OUT = os.environ.get('AUDIO_OUT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/audio/c0')); B.TMP = B.TMP + '_c0'; os.makedirs(B.OUT, exist_ok=True); os.makedirs(B.TMP, exist_ok=True)
SHARE = ['ui']
ORDER = ['cine0', 'talk0', 'feet0', 'ward0', 'loops0', 'beds0', 'ir0', 'm_ward', 'dark0', 'ui', 'porter0', 'doors0', 'm_halls', 'm_seen', 'stings0', 'talk1', 'kitchen0', 'm_oven', 'plant0', 'm_crank', 'talk2', 'm_a1', 'm_a2', 'm_a3', 'ask0']
SAY = dict(kade=-18, boy=-18.5, mum=-18.5, grace=-18, steward=-19, tv=-22, man=-19.5); HOWK = dict(up=-17.3, close=-19.5); SAYK = dict(e_3=-18.8, e_6=-19.6, w_grace1=-17.6, g_crank=-18, s_say=-17.6)
W = lambda ks: {'v_' + k: (SAYK.get(k) or (HOWK.get(C0.HOW.get(k)) if C0.HOW.get(k) in HOWK else SAY[C0.WHO[k]]), (lambda k: lambda: [voice0(k)])(k)) for k in ks}; K = list(C0.L); T0 = [k for k in K if k[:2] in ('c_', 't_', 'w_')]; T1 = [k for k in K if k[:2] in ('p_', 'k_', 'g_')]; T2 = [k for k in K if k not in T0 and k not in T1]
e = lambda f, n, *a: (lambda: [f(*a, i) for i in range(n)])
B.SHEETS = {
 'talk0': (1, 32, 24, W(T0), 24000), 'talk1': (1, 32, 24, {'st_bell': (-27, one(st_bell)), **W(T1)}, 24000), 'talk2': (1, 32, 24, W(T2), 24000),
 'cine0': (2, 24, 24, {'open0': (-17.5, one(open0)), 'after0': (-15, one(after0))}, 24000),
 'feet0': (1, 40, 24, {**{'step_' + k: (-31, e(slip, 7 if k in ('lino', 'tile') else 5, k)) for k in ('lino', 'tile', 'metal', 'stone', 'wood')}, 'nurse': (-31, e(nurse, 6)), 'jump': (-31, one(hop)), 'land': (-25, e(hopland, 2))}, 32000),
 'ward0': (1, 32, 24, {'ck_a': (-31, lambda: [wclock(0), wclock(2)]), 'ck_b': (-32, lambda: [wclock(1), wclock(3)]), 'ck_stop': (-26, one(wclock_stop)), 'pump_beep': (-31, one(pump_beep)), 'batt_on': (-26, one(batt_on)), 'mutter': (-34, e(mutter, 4)), 'turnover': (-33, e(turnover, 3)), 'cough': (-31, e(cough, 2)), 'radiator': (-32, e(radiator, 4)), 'gust': (-28, e(gust, 2)), 'birds': (-31, e(birds0, 4)), 'torch_on': (-26, e(torch_click, 2, 1)), 'torch_off': (-27, e(torch_click, 2, 0)), 'torch_get': (-24, one(torch_get)), 'scarf': (-27, one(scarf))}, 32000),
 'dark0': (2, 48, 24, {'dark': (-12.5, one(dark0))}, 32000),
 'loops0': (1, 32, 24, {'pump~': (-31, one(pump_mains)), 'pumpb~': (-31, one(pump_batt)), 'tv~': (-32, one(tv_murmur)), 'pt_hum~': (-27, one(pt_hum)), 'pt_roll~': (-28, one(pt_roll)), 'oven~': (-20, one(oven)), 'steam~': (-21.5, one(steam)), 'gen~': (-13.5, one(gen_run)), 'carrier~': (-38, one(carrier))}, 32000),
 'doors0': (1, 40, 24, {'leaf_open': (-21, e(leaf_open, 2)), 'slide_open': (-20, one(slide_open)), 'slide_shut': (-19, one(slide_shut)), 'lift_run': (-20, one(lift0)), 'relay': (-20, e(relay, 4)), 'lamp_on': (-25, e(lamp_on, 4)), 'pw_dip': (-14, one(cut))}, 32000),
 'porter0': (1, 40, 24, {'pt_ping': (-28, e(pt_note, 1, 'ping')), 'pt_see': (-17, e(pt_note, 1, 'see')), 'pt_lose': (-22, e(pt_note, 1, 'lose')), 'pt_wait': (-25, e(pt_note, 1, 'wait')), 'pt_turn': (-26, e(pt_turn, 3)), 'pt_come': (-19, e(pt_come, 2)), 'pt_hug': (-15, one(pt_hug))}, 32000),
 'kitchen0': (1, 40, 24, {'plug': (-13.8, e(plug, 3)), 'spit': (-25, e(spit, 3)), 'order': (-28, e(order, 2)), 'drip': (-34, e(drip, 5))}, 32000),
 'plant0': (1, 40, 24, {'fuel': (-24, one(fuel)), 'prime': (-22.5, one(prime)), **{f'crank{i}': (-17 + i * 2, (lambda i: lambda: [crank(i)])(i)) for i in range(3)}, 'gen_start': (-14.5, one(gen_start)), 'clunk': (-15.5, one(clunk))}, 32000),
 'ir0': (2, 48, 24, {'ir_' + k: (None, (lambda k: lambda: [room0(k)])(k)) for k in ('ward', 'corridor', 'hall', 'kitchen', 'plant', 'cab')}, 32000),
 'beds0': (2, 24, 16, {'b_ward~': (-37, one(b_ward)), 'b_snow~': (-34, one(b_snow)), 'b_kitchen~': (-33, one(b_kitchen)), 'b_plant~': (-33, one(b_plant)), 'b_dawn~': (-33, one(b_dawn)), 'hum~': (-37, one(humlamps))}, 24000),
 'stings0': (2, 24, 24, {'st_stage': (-25, one(stage0)), 'st_dark': (-23, one(dark_st)), 'st_taken': (-18.5, one(taken0)), 'st_alive': (-16, one(alive0))}, 24000),
 'ask0': (2, 28, 24, {**{f'ask{i}': (-23 + i * .8, (lambda i: lambda: [ask0(i)])(i)) for i in range(5)}, 'window': (-22, one(window0)), **{f'held{i}': (-19, (lambda i: lambda: [held0(i)])(i)) for i in range(5)}, 'st_miss': (-13.5, one(miss0)), 'arrive': (-19, one(arrive))}, 24000),
 **{'m_' + k: (2, 24, 24, {f'm_{k}~': (t, one(f))}, 24000) for k, f, t in (('ward', ward0, -30.5), ('halls', halls, -27.5), ('seen', seen, -21.5), ('oven', oven0, -27.5), ('crank', crank0, -23), ('a1', a1, -26), ('a2', a2, -24.5), ('a3', a3, -22.5))},
}
def done():
    p = B.OUT + '/manifest.json'; m = json.load(open(p)); m['share'] = SHARE; m['order'] = ORDER; m['fold'] = ['cine0', 'stings0', 'beds0', 'ask0', 'dark0']; json.dump(m, open(p, 'w'), separators=(',', ':'))
if __name__ == '__main__': B.encode() if sys.argv[1:] == ['-e'] else B.build(sys.argv[1:] or list(B.SHEETS)); done()
