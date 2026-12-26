"""Chapter 14: renders and packs everything only this chapter needs into assets/audio/c14 with a manifest of its own. Same tools and same loudness table as build.py.
usage: python build14.py [sheet ...]     (no args = all; -e = new bit rates only)"""
import sys, os, json; import build as B
from build import one; from score5 import title5; from score14 import *; from voices14 import *
B.OUT = os.environ.get('AUDIO_OUT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/audio/c14')); B.TMP = B.TMP + '_c14'; os.makedirs(B.OUT, exist_ok=True); os.makedirs(B.TMP, exist_ok=True)
SHARE = ['moves', 'ui']; ALSO = {}
TONE = dict(near=-18.5, open=-19, lamp=-19.5, cab=-20, wall=-19.5, live=-18.5); SOFT = {'v_bibi': -18, 'v_ball': -18.5, 'b_ok': -20, 'b_said': -20, 'b_right': -20, 'b_never': -19.5}
def loud14(k): return SOFT.get(k, TONE[C14.HOW[k]] - (1. if C14.WHO[k] == 'kadelow' else 0))
W = lambda ks: {'v_' + k: (loud14(k), (lambda k: lambda: [held9(voice14(k), loud14(k))])(k)) for k in ks}; e = lambda f, n, *a: (lambda: [f(*a, i) for i in range(n)]); k_ = lambda f, *k: (lambda: [f(*k)]); loops = lambda q: {k + '~': (t, one(f)) for k, f, t in q}
S1 = lambda *q: {k: (t, one(f)) for k, f, t in q}; A = list(C14.ALL); at = lambda *p: [k for k in A if k.split('_')[0] in p]
B.SHEETS = {
 **{'talk14' + q: (1, 48, 32, W(P), 24000) for q, P in zip(('', 'b', 'c'), (at('o', 'm', 'v'), at('l', 'h', 'j'), at('b', 'n', 'p')))},
 'beds14': (2, 72, 40, loops((('b_eve14', b_eve14, -26), ('b_walk14', b_walk14, -27), ('b_wet14', b_wet14, -33), ('b_foyer14', b_foyer14, -31), ('b_cab14', b_cab14, -33), ('b_flat14', b_flat14, -32), ('b_late14', b_late14, -33), ('b_vent14', b_vent14, -30), ('b_three14', b_three14, -33))), 32000),
 'loops14': (1, 40, 24, loops((('nine14', nine14, -21), ('idle14', idle14, -25), ('cafe14', cafe14, -23), ('tap14', tap14, -25), ('rope14', rope14, -24), ('desk14', desk14, -30))), 32000),
 'piano14': (1, 56, 32, loops((('piano14', piano14, -21),)), 32000), 'lift14': (1, 40, 28, loops((('lift14', lift14, -23),)), 24000),
 'steps14': (1, 48, 32, {'step_wet14': (-22, e(step14, 7, 'wet')), 'step_grass14': (-24, e(step14, 5, 'grass')), 'step_foyer14': (-22, e(step14, 6, 'foyer')), 'step_late14': (-25, e(step14, 6, 'late')), 'step_flat14': (-25, e(step14, 6, 'flat')), 'tread14': (-26, e(tread14, 5))}, 32000),
 'street14': (1, 48, 32, {'tbell14': (-20, e(tbell14, 4)), 'tstop14': (-22, one(tstop14)), 'tgo14': (-22, one(tgo14)), 'hush14': (-24, one(hush14)), 'kick14': (-19, e(kick14, 2)), 'bounce14': (-22, e(bounce14, 4)), 'car14': (-22, one(car14)), 'tree14': (-20, one(tree14)), 'cake_give': (-22, k_(cake14, 'give')), 'cake_take': (-22, k_(cake14, 'take')), 'bike14': (-24, e(bike14, 3)), 'laugh14': (-25, e(laugh14, 5)), 'sash14': (-25, e(sash14, 2))}, 32000),
 'house14': (1, 48, 32, {'cake_down': (-21, k_(cake14, 'down')), 'photo14': (-24, e(photo14, 2)), 'sit14': (-22, e(sit14, 2)), 'ring14': (-23, one(ring14)), 'call_on': (-24, k_(con14, 1)), 'call_off': (-25, k_(con14, 0)), 'bar_on': (-24, lambda: bar14('on')), 'bar_off': (-26, lambda: bar14('off')), 'bar_clear': (-25, lambda: bar14('clear')), 'plate14': (-21, one(plate14)), 'wheel14': (-23, one(wheel14)), 'light14': (-22, one(light14)), 'press14': (-27, one(press14)), 'red14': (-17, one(red14))}, 32000),
 'doors14': (1, 48, 32, {'glass_up': (-22, k_(door14, 'glass', 1)), 'glass_down': (-22, k_(door14, 'glass', 0)), 'lift_up': (-21, k_(door14, 'lift', 1)), 'lift_down': (-21, k_(door14, 'lift', 0)), 'door_up': (-21, k_(door14, 'door', 1)), 'door_down': (-20, k_(door14, 'door', 0)), 'lgo14': (-20, one(lgo14)), 'lstop14': (-17, k_(lstop14, 0)), 'lsoft14': (-21, k_(lstop14, 1)), 'lbell14': (-22, one(lbell14))}, 32000),
 'ir14': (2, 48, 32, {'ir_' + k: (None, k_(room14, k)) for k in ('eve', 'foyer', 'cab', 'flat')}, 32000),
 'stings14': (2, 56, 32, S1(('st_stage', stage14, -28), ('st_safe', safe14, -28), ('st_open', open_s, -24), ('st_over', over_s, -25), ('st_tree', tree_s, -26), ('st_door', door_s, -26), ('st_many', many_s, -25), ('st_north', north_s, -26), ('st_wait', wait_s, -27), ('st_said', said_s, -26), ('st_right', right_s, -26), ('st_title', title5, -17)), 24000),
 **{'m_' + k: (2, 64, 36, {f'm_{k}~': (t, one(f))}, 24000) for k, f, t in (('home14', home14, -27), ('late14', late14, -28))},
}
ORDER = ['talk14', 'beds14', 'steps14', 'street14', 'moves', 'ir14', 'ui', 'piano14', 'loops14', 'stings14', 'doors14', 'talk14b', 'lift14', 'house14', 'm_home14', 'talk14c', 'm_late14']
def done():
    p = B.OUT + '/manifest.json'; m = json.load(open(p)); m['share'] = SHARE; m['also'] = ALSO; m['order'] = ORDER; m['fold'] = ['stings14', 'beds14']; json.dump(m, open(p, 'w'), separators=(',', ':'))
if __name__ == '__main__': B.encode() if sys.argv[1:] == ['-e'] else B.build(sys.argv[1:] or list(B.SHEETS)); done()
