"""Chapter 2: renders and packs everything only 'The Fallen' needs into assets/audio/c2 with a manifest of its own. Same tools and same loudness table as build.py; chapter 1's files are not touched.
usage: python build2.py [sheet ...]     (no args = all). `share`: the chapter 1 sheets that chapter 2 also loads"""
import sys, os, json; import build as B
from build import v, one; from score2 import *; from voices2 import *; import speech2_cast as C2
B.OUT = os.environ.get('AUDIO_OUT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/audio/c2')); B.TMP = B.TMP + '_c2'; os.makedirs(B.OUT, exist_ok=True); os.makedirs(B.TMP, exist_ok=True)
SHARE = ['feedback', 'guns', 'handling', 'sentinel', 'impacts', 'moves', 'ui', 'scout', 'hunter', 'pulse']
ORDER = ['feedback', 'guns', 'opening2', 'talk1', 'handling', 'water', 'machines2', 'sentinel', 'impacts', 'moves', 'ui', 'beds2', 'loops2', 'clicker', 'button', 'ir2', 'tails2', 'scout', 'hunter', 'ax', 'talk2', 'm_still', 'm_pulse', 'pulse', 'place2', 'stings2', 'm_fight', 'm_circle', 'm_roof1', 'm_roof2', 'm_roof3', 'climax']
# how loud people are at arm's length (gated speech level). A shout is louder, a set in your pocket is not
SAY = dict(kade=-18, axiom=-18.5, pip=-18.5, lena=-18.5, teo=-19, rana=-18.5, idris=-18.5, ilse=-18.5, oyelaran=-18.5, okoro=-18, house=-19); SAYK = dict(f_radio=-21, f_open1=-19.2, f_open3=-19.2, f_tunnel=-19, b_near=-19, b_oye=-19.2, p_shout=-20, d_one=-19.5, d_two=-19.5, r_button=-17, d_three=-17.5, r_climb=-17.5, r_boat1=-17.5, r_boat2=-17.5, p_meet2=-19)
W = lambda ks: {'v_' + k: (SAYK.get(k, -19 if k[:2] in ('x_', 'w_') else SAY[C2.WHO.get(k, 'kade')]), (lambda k: lambda: [voice2(k)])(k)) for k in ks}
T1 = [k for k in C2.L if k[:2] in ('f_', 'p_')]; AX = [k for k in C2.L if C2.WHO[k] == 'axiom']; T2 = [k for k in C2.L if k not in T1 and k not in AX]; e = lambda f, n, *a: (lambda: [f(*a, i) for i in range(n)])
B.SHEETS = {
 'opening2': (2, 40, 24, {'months': (-20, one(months)), 'getup': (-24, lambda: [st(getup())])}, 32000),
 'talk1': (1, 32, 24, W(['f_radio'] + T1), 24000),
 'talk2': (1, 32, 24, W(T2), 24000),
 'ax': (2, 56, 24, {'ax_in': (-29, one(ax_in)), 'v_called': (-18.5, lambda: [V1.voice('called')]), **W(AX)}, 32000),
 'water': (1, 48, 24, {'step_wet': (-28.5, e(step_wet, 7)), 'step_run': (-26, lambda: v(lambda i: step_wet(i, True), 6)), 'step_roof': (-30, e(step_roof, 6)), 'splash_land': (-21, e(splash_land, 2)), 'case_water': (-32, e(case_water, 4)), 'imp_water': (-19, e(imp_water, 4)), 'm_sink': (-17, e(m_sink, 2)), 'drip': (-35, e(drip, 6)), 'fish': (-29, e(fish, 2)), 'lap': (-33, e(lap, 3))}, 32000),
 'machines2': (1, 48, 24, {'sn_wade': (-20, e(sn_wade, 6)), 'hn_wade': (-20, e(hn_wade, 8)), 'hn_climb': (-16, e(hn_climb, 2)), 'sn_hail': (-20, e(sn_hail, 3)), 'winch': (-14, one(winch)), 'pin': (-18, e(pin, 2)), **{'tn_' + k: (-20, (lambda k: lambda: v(lambda i: tn_voice(k, i), 2))(k)) for k in ('sentinel', 'hunter', 'scout')}}, 32000),
 'clicker': (1, 48, 24, {'pick_click': (-20, one(pick_click)), 'hk_start': (-26, one(hk_start)), 'hk_climb': (-24, one(hk_climb)), 'hk_turn': (-18, e(hk_turn, 2)), 'hk_slip': (-19, one(hk_slip)), 'hk_ready': (-27, one(hk_ready)), 'hk_none': (-26, one(hk_none)), 'hk_cook': (-22, one(hk_cook)), 'hk_end': (-16, e(hk_end, 2)), 'tn_mark': (-27, one(tn_mark))}, 32000),
 'button': (1, 48, 24, {'bt_' + k: (t, (lambda k, c: lambda: v(lambda i: button(k, i), c))(k, c)) for k, t, c in (('curious', -25, 3), ('yes', -26, 3), ('scared', -24, 2), ('proud', -24, 2), ('brave', -18, 1), ('home', -20, 1))}, 32000),
 'loops2': (1, 40, 24, {'bt_fly~': (-36, one(bt_fly)), 'sc_fly~': (-23, one(sc_fly)), 'haul~': (-17, one(haul)), 'housework~': (-19, one(housework)), 'tube~': (-37, one(tube)), 'carrier~': (-38, one(carrier))}, 32000),
 'place2': (1, 32, 24, {'chimes': (-29, e(chimes, 4)), 'gate': (-28, e(gate, 2)), 'knock': (-28, e(knock, 3)), 'creak': (-35, e(creak, 2)), 'bell': (-18, e(bell, 2)), 'pole': (-22, e(pole, 2)), 'bump': (-19, one(bump)), 'rung': (-23, e(rung, 3)), 'lift': (-24, e(lift, 2)), 'lamp_out': (-19, one(lamp_out)), 'house_in': (-23, lambda: [house('in')]), 'house_tick': (-25, lambda: [house('tick')]), 'house_open': (-14, lambda: [house('open')]), 'schooldoor': (-23, one(schooldoor)), 'cab_open': (-20, lambda: [cabdoor(True)]), 'cab_shut': (-19, lambda: [cabdoor(False)]), 'stairs': (-21, one(stairs)), 'bird': (-23, one(bird))}, 24000),
 'ir2': (2, 80, 48, {'ir_' + k: (None, (lambda k: lambda: [room2(k)])(k)) for k in ('tunnel', 'fog', 'home', 'school', 'cab', 'roof')}),
 'tails2': (2, 56, 32, {f'tail_{g}_{k}': (t + d, (lambda g, k: lambda: [tail2(g, k)])(g, k)) for g, t in (('c', -19), ('s', -15.5)) for k, d in (('fog', -2), ('tunnel', 2), ('home', 0), ('school', 1))}, 32000),
 'beds2': (2, 32, 24, {'water~': (-35, one(water)), 'fogair~': (-37.5, one(fogair)), 'b_tunnel~': (-35, one(tunnelbed)), 'b_home~': (-38, one(homebed)), 'b_school~': (-35, one(schoolbed)), 'b_roof~': (-32, one(roofbed))}, 24000),
 'stings2': (2, 40, 24, {'st_stage': (-24, one(stage2)), 'st_safe': (-22, one(safe2)), 'st_lost': (-19, one(lost2)), 'st_death': (-18, one(death2)), 'st_boat0': (-17, lambda: [boat2(0)]), 'st_boat1': (-16, lambda: [boat2(1)]), 'st_adapt': (-19, one(st_adapt)), 'st_forget': (-25, one(st_forget)), 'st_title': (-17, one(title2))}, 24000),
 'climax': (2, 56, 24, {'flight': (-13, one(flight)), 'last': (-23, one(last))}, 32000),
 **{'m_' + k: (2, q, 24, {f'm_{k}~': (t, one(f))}, hz) for k, f, t, q, hz in (('still', still, -30, 32, 24000), ('pulse', pulse2, -28.5, 32, 24000), ('fight', fight, -22, 48, 32000), ('circle', circle, -24, 40, 32000), ('roof1', roof1, -23.5, 32, 24000), ('roof2', roof2, -24, 40, 32000), ('roof3', roof3, -20.5, 48, 32000))},
}
def done():
    p = B.OUT + '/manifest.json'; m = json.load(open(p)); m['share'] = SHARE; m['order'] = ORDER; m['fold'] = ['beds2', 'opening2', 'stings2', 'ax', 'climax']; json.dump(m, open(p, 'w'), separators=(',', ':'))
if __name__ == '__main__': B.encode() if sys.argv[1:] == ['-e'] else B.build(sys.argv[1:] or list(B.SHEETS)); done()
