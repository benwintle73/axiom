"""Chapter 8: renders and packs everything only 'The Garden' needs into assets/audio/c8 with a manifest of its own. Same tools and same loudness table as build.py.
usage: python build8.py [sheet ...]     (no args = all; -e = new bit rates only)"""
import sys, os, json; import build as B
from build import v, one; from machines import sc_fly; from score8 import *; from voices8 import *
B.OUT = os.environ.get('AUDIO_OUT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/audio/c8')); B.TMP = B.TMP + '_c8'; os.makedirs(B.OUT, exist_ok=True); os.makedirs(B.TMP, exist_ok=True)
SHARE = ['feedback', 'guns', 'handling', 'impacts', 'moves', 'ui', 'pulse', 'sentinel', 'hunter', 'scout']; ALSO = {'c7/': ['snow7', 'north7']}
TONE = dict(near=-18.5, room=-19.5, speaker=-19, tram=-20, old=-19, open=-19, stage=-18, letter=-19); SOFT = {'m_1': -22, 'm_2': -22, 'c_tick': -21}
W = lambda ks: {'v_' + k: (SOFT.get(k, TONE[C8.HOW[k]]), (lambda k: lambda: [voice8(k)])(k)) for k in ks}; pick = lambda s: [k for k in C8.L if k[0] in s]; e = lambda f, n, *a: (lambda: [f(*a, i) for i in range(n)]); k_ = lambda f, k: (lambda: [f(k)]); loops = lambda q: {k + '~': (t, one(f)) for k, f, t in q}
K = pick('ka'); QA = [k for k in C8.L if k[:2] in ('a_', 'q_', 'f_', 'u_') or k in ('k_many', 'k_not', 'k_tonight')]; EARLY = [k for k in C8.L if k[0] in 'otvkwpms' and k not in QA]; LATE = [k for k in C8.L if k[0] in 'gbcxz']
B.SHEETS = {
 'cine8': (2, 32, 24, {'open8': (-22, one(open8))}, 32000), 'talk8': (1, 32, 24, W(EARLY), 24000), 'talk8b': (1, 40, 24, W(QA), 24000), 'talk8c': (1, 32, 24, W(LATE), 24000),
 'beds8': (2, 40, 20, loops((('b_rail', b_rail, -33), ('b_tram', b_tram, -26), ('b_day', b_day, -31), ('b_eve', b_eve, -33), ('b_house8', b_house8, -37), ('b_dawn8', b_dawn8, -33), ('b_pass', b_pass, -26), ('b_box8', b_box8, -29))), 32000),
 'loops8': (1, 40, 24, loops((('fountain', fountain, -21), ('hearth', hearth, -23), ('myclock', myclock, -25), ('crowd8', crowd8, -23), ('swish', swish, -24), ('engine8', engine8, -21), ('run8', run8, -17), ('lampred', lampred, -27), ('openmic', openmic, -30), ('sc_fly', sc_fly, -23))), 32000),
 'band8': (1, 56, 32, {'band8~': (-17, one(band8))}, 32000),
 'feet8': (1, 40, 24, {'step_grass': (-22, e(grass8, 7)), 'step_gravel': (-21, e(gravel8, 6))}, 32000),
 'hand8': (1, 40, 24, {'tdoor': (-18, e(tdoor, 2)), 'leaf8': (-21, e(leaf8, 3)), 'squeak8': (-17, one(squeak8)), 'bell8': (-19, e(bell8, 2)), 'give8': (-17, one(give8)), 'sit8': (-21, e(sit8, 3)), 'rise8': (-22, one(rise8)), 'bread8': (-25, one(bread8)), 'knock8': (-16, e(knock8, 2)), 'mic8': (-17, e(mic8, 2)), 'tick8': (-18, one(tick8)), 'key8': (-18, one(key8)), 'lock8': (-13, one(lock8)), 'lever8': (-11, e(lever8, 2)), 'strain8': (-18, e(strain8, 3)), 'tstop': (-12, one(tstop)), 'pan8': (-26, e(pan8, 3)), 'owl8': (-28, one(owl8)),  'board8': (-28, e(board8, 3)), 'askup': (-25, one(askup)), 'askmove': (-27, e(askmove, 3)), 'askpick': (-23, one(askpick))}, 32000),
 'far8': (2, 48, 24, {'off8': (-13, one(off8)), 'tgo': (-14, one(tgo))}, 32000),
 'ir8': (2, 48, 24, {'ir_' + k: (None, k_(room8, k)) for k in ('green', 'cabin', 'parlor', 'gorge')}, 32000),
 'tails8': (2, 56, 32, {f'tail_{g}_{k}': (t + d, (lambda g, k: lambda: [tail8(g, k)])(g, k)) for g, t in (('c', -19), ('s', -15.5)) for k, d in (('green', 0), ('cabin', 0), ('parlor', 0), ('gorge', 1))}, 32000),
 'stings8': (2, 32, 24, {k: (t, one(f)) for k, f, t in (('st_stage', stage8, -25), ('st_in', in8, -21), ('st_none', none8, -19), ('st_same', same8, -21), ('st_shoe', shoe8, -20), ('st_third', none9, -18), ('st_told', told8, -20), ('st_left', left8, -21), ('st_off', off_st, -19), ('st_end', end8, -20), ('st_safe', safe8, -23), ('st_death', death5, -18), ('st_adapt', st_adapt, -19), ('st_forget', st_forget, -25), ('st_title', title5, -17))}, 24000),
 **{'m_' + k: (2, q, 24, {f'm_{k}~': (t, one(f))}, hz) for k, f, t, q, hz in (('ride8', ride8, -24, 32, 24000), ('walk8', walk8, -23.5, 48, 32000), ('odd8', odd8, -27, 32, 24000), ('lane8', lane8, -27, 32, 24000), ('fire8', fire8, -31, 32, 24000), ('turn8', turn8, -27, 32, 24000), ('yard8', yard8, -26.5, 32, 24000), ('morn8', morn8, -29, 32, 24000), ('low8', low8, -24, 32, 24000), ('pass8', pass8, -19.5, 40, 32000), ('coat8', coat8, -23, 40, 24000))},
}
ORDER = ['feedback', 'guns', 'cine8', 'talk8', 'snow7', 'beds8', 'loops8', 'hand8', 'm_ride8', 'feet8', 'handling', 'moves', 'ir8', 'm_walk8', 'stings8', 'band8', 'ui', 'm_odd8', 'm_lane8', 'talk8b', 'm_fire8', 'm_turn8', 'm_yard8', 'm_morn8', 'talk8c', 'tails8', 'impacts', 'pulse', 'sentinel', 'hunter', 'scout', 'm_low8', 'm_pass8', 'far8', 'm_coat8']
def done():
    p = B.OUT + '/manifest.json'; m = json.load(open(p)); m['share'] = SHARE; m['also'] = ALSO; m['order'] = ORDER; m['fold'] = ['cine8', 'stings8', 'beds8']; json.dump(m, open(p, 'w'), separators=(',', ':'))
if __name__ == '__main__': B.encode() if sys.argv[1:] == ['-e'] else B.build(sys.argv[1:] or list(B.SHEETS)); done()
