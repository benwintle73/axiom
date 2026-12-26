"""Chapter 7: renders and packs everything only 'Ghost Signal' needs into assets/audio/c7 with a manifest of its own. Same tools and same loudness table as build.py.
usage: python build7.py [sheet ...]     (no args = all; -e = new bit rates only)"""
import sys, os, json; import build as B
from build import v, one; from score7 import *; from voices7 import *
B.OUT = os.environ.get('AUDIO_OUT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/audio/c7')); B.TMP = B.TMP + '_c7'; os.makedirs(B.OUT, exist_ok=True); os.makedirs(B.TMP, exist_ok=True)
SHARE = ['feedback', 'guns', 'handling', 'impacts', 'moves', 'ui', 'pulse', 'sentinel']; ALSO = {'c3/': ['stalk3'], 'c4/': ['titan4', 'herd4']}
SAYK = {k: -20 for k in C7.L if k[:2] in ('n_', 'd_', 'g_', 'r_', 'w_')}; TONE = dict(near=-18.5, speaker=-19, phones=-20, table=-19.5, letter=-19)
W = lambda ks: {'v_' + k: (SAYK.get(k, TONE[C7.HOW[k]]) if C7.HOW[k] == 'near' else TONE[C7.HOW[k]], (lambda k: lambda: [voice7(k)])(k)) for k in ks}; K1 = [k for k in C7.L if k[0] in 'omghi']; K2 = [k for k in C7.L if k[0] in 'vadrx']; K3 = [k for k in C7.L if k[0] in 'ncwjz']
e = lambda f, n, *a: (lambda: [f(*a, i) for i in range(n)]); k_ = lambda f, k: (lambda: [f(k)]); loops = lambda q: {k + '~': (t, one(f)) for k, f, t in q}
B.SHEETS = {
 'cine7': (2, 32, 24, {'open7': (-22, one(open7))}, 32000), 'talk7': (1, 32, 24, W(K1), 24000), 'talk7b': (1, 32, 24, W(K2), 24000), 'talk7c': (1, 40, 24, W(K3), 32000),
 'beds7': (2, 40, 20, loops((('b_moor', b_moor, -33), ('b_gale', b_gale, -23), ('b_house', b_house, -34), ('b_power', b_power, -40), ('b_vault', b_vault, -34), ('b_hut', b_hut, -25), ('b_thaw', b_thaw, -36))), 32000),
 'loops7': (1, 40, 24, loops((('wheel', wheel_run, -18), ('wires', wires, -20), ('lamp7', lamp7, -26), ('hiss7', hiss7, -25), ('guest', guest7, -22), ('brew', brew, -24))), 32000),
 'snow7': (1, 40, 24, {'step_snow': (-21, e(step7, 8)), 'land_snow': (-17, e(land7, 2)), 'foot_snow': (-21, e(foot7, 6)), 'shed7': (-20, e(shed7, 3)), 'wall7': (-22, e(wall7, 4))}, 32000),
 'hand7': (1, 40, 24, {'brush7': (-20, e(brush7, 3)), 'ice7': (-14, e(ice7, 3)), 'wheel7': (-14, one(wheel7)), 'lit7': (-19, one(lit7)), 'sag7': (-16, one(sag7)), 'say7': (-22, e(say7, 3)), 'roll7': (-13, one(roll7)), 'row_on': (-20, e(row7, 3, True)), 'row_off': (-17, e(row7, 3, False)), 'dig7': (-18, e(dig7, 3)), 'shards7': (-20, one(shards7)), 'cans7': (-20, one(cans7)), 'plug7': (-14, one(plug7)), 'batt7': (-15, one(batt7)), 'keys7': (-21, e(keys7, 2)), 'chair7': (-16, one(chair7)), 'mug7': (-20, e(mug7, 2)), 'pour7': (-21, one(pour7)), 'paper7': (-23, e(paper7, 3)), 'wool7': (-26, one(wool7)), 'leaf7': (-20, e(leaf7, 3)), 'shut7': (-13, one(shut7))}, 32000),
 'round7': (1, 48, 24, {'slam7': (-8.5, e(slam7, 2)), 'scratch7': (-19, e(scratch7, 2)), 'roof7': (-15, e(roof7, 3)), 'knock7': (-17, one(knock7)), 'clock7': (-26, one(clock7)), 'timer7': (-13, one(timer7)), 'unfold7': (-22, one(unfold7)), 'fell7': (-11, one(fell7)), 'sniff7': (-25, one(sniff7)), 'note7': (-23, e(note7, 4))}, 32000),
 'north7': (1, 40, 24, {'raven_up': (-21, e(raven_up, 3)), 'raven_say': (-24, e(raven_say, 3)), 'mouse7': (-31, one(mouse7)), 'rag7': (-31, e(rag7, 3))}, 32000),
 'ir7': (2, 48, 24, {'ir_' + k: (None, k_(room7, k)) for k in ('moor', 'house', 'vault', 'hut')}, 32000),
 'tails7': (2, 56, 32, {f'tail_{g}_{k}': (t + d, (lambda g, k: lambda: [tail7(g, k)])(g, k)) for g, t in (('c', -19), ('s', -15.5)) for k, d in (('moor', -1), ('house', 0), ('vault', 1), ('hut', 0))}, 32000),
 'stings7': (2, 32, 24, {k: (t, one(f)) for k, f, t in (('st_stage', stage7, -25), ('st_seen', seen7, -18), ('st_six', six7, -21), ('st_dad', dad7, -22), ('st_jan', jan7, -18), ('st_dead', dead7, -15), ('st_unf', unf7, -20), ('st_hello', hello7, -20), ('st_yes', yes7, -18), ('st_sun', sun7, -21), ('st_end', end7, -20), ('st_safe', safe7, -23), ('st_death', death5, -18), ('st_adapt', st_adapt, -19), ('st_forget', st_forget, -25), ('st_title', title5, -17))}, 24000),
 **{'m_' + k: (2, q, 24, {f'm_{k}~': (t, one(f))}, hz) for k, f, t, q, hz in (('moor7', moor7, -26, 32, 24000), ('white7', white7, -24, 32, 24000), ('house7', house7, -30, 32, 24000), ('vault7', vault7, -24, 32, 24000), ('climb7', climb7, -23, 32, 24000), ('down7', down7, -19.5, 40, 32000), ('night7', night7, -28, 32, 24000), ('table7', table7, -26, 40, 24000), ('letter7', letter7, -23, 40, 32000), ('north7', north7, -23, 40, 24000))},
}
ORDER = ['feedback', 'guns', 'cine7', 'talk7', 'snow7', 'north7', 'beds7', 'loops7', 'm_moor7', 'handling', 'moves', 'ir7', 'tails7', 'hand7', 'stalk3', 'titan4', 'herd4', 'm_white7', 'stings7', 'impacts', 'ui', 'pulse', 'm_house7', 'talk7b', 'm_vault7', 'm_climb7', 'round7', 'm_down7', 'talk7c', 'm_night7', 'sentinel', 'm_table7', 'm_letter7', 'm_north7']
def done():
    p = B.OUT + '/manifest.json'; m = json.load(open(p)); m['share'] = SHARE; m['also'] = ALSO; m['order'] = ORDER; m['fold'] = ['cine7', 'stings7', 'beds7']; json.dump(m, open(p, 'w'), separators=(',', ':'))
if __name__ == '__main__': B.encode() if sys.argv[1:] == ['-e'] else B.build(sys.argv[1:] or list(B.SHEETS)); done()
