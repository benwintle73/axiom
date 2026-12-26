"""Chapter 5: renders and packs everything only 'The Long Road' needs into assets/audio/c5 with a manifest of its own. Same tools and same loudness table as build.py.
usage: python build5.py [sheet ...]     (no args = all; -e = new bit rates only)"""
import sys, os, json; import build as B
from build import v, one; from score5 import *; from voices5 import *
B.OUT = os.environ.get('AUDIO_OUT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/audio/c5')); B.TMP = B.TMP + '_c5'; os.makedirs(B.OUT, exist_ok=True); os.makedirs(B.TMP, exist_ok=True)
SHARE = ['feedback', 'guns', 'handling', 'sentinel', 'impacts', 'moves', 'ui', 'scout', 'hunter', 'pulse', 'reaper', 'machines']; ALSO = {'c2/': ['clicker', 'button', 'machines2'], 'c4/': ['titan4', 'herd4']}
ORDER = ['feedback', 'guns', 'cine5', 'talk5', 'handling', 'moves', 'beds5', 'loops5', 'train5', 'm_leave', 'sentinel', 'impacts', 'ui', 'ir5', 'tails5', 'storm5', 'hunter', 'pulse', 'clicker', 'button', 'machines2', 'm_run5', 'truck5', 'stings5', 'scout', 'm_toll5', 'ax5', 'titan4', 'm_dark5m', 'reaper', 'machines', 'm_haul5', 'sing5', 'm_red5a', 'm_red5b']
SAY = dict(kade=-18, axiom=-18.5, okoro=-18, echo=-21, ilse=-18, wen=-17.5, pip=-18, teo=-18); SAYK = dict(o_1=-19, o_2=-19, o_3=-19, o_4=-19, d_hush=-20, d_off=-20, d_lamp=-20, d_rule=-21, d_beside=-22, d_one=-21, d_over=-22, d_two=-21, d_go=-20, d_child2=-22, h_cut3=-20)
W = lambda ks: {'v_' + k: (SAYK.get(k, SAY.get(C5.WHO[k], -18)), (lambda k: lambda: [voice5(k)])(k)) for k in ks}; AX = [k for k in C5.L if C5.WHO[k] == 'axiom']; T1 = [k for k in C5.L if k not in AX]
e = lambda f, n, *a: (lambda: [f(*a, i) for i in range(n)])
B.SHEETS = {
 'cine5': (2, 32, 24, {'open5': (-21, one(open5))}, 32000), 'talk5': (1, 32, 24, W(T1), 24000), 'ax5': (2, 40, 24, {'ax_in': (-29, one(ax_in)), 'v_called': (-18.5, lambda: [V1.voice('called')]), **W(AX)}, 32000),
 'beds5': (2, 40, 20, {'b_yard~': (-34, one(b_yard)), 'b_roll~': (-27, one(b_roll)), 'b_gale~': (-29, one(b_gale)), 'b_rain~': (-28, one(b_rain)), 'b_lee~': (-27, one(b_lee)), 'b_red~': (-31, one(b_red))}, 32000),
 'loops5': (1, 40, 24, {'diesel~': (-17, one(diesel)), 'dragging~': (-15, one(dragging)), 'blaze~': (-17, one(blaze)), 'truck~': (-17, one(truck))}, 32000), 'sing5': (1, 40, 24, {'singing~': (-22, one(singing))}, 32000),
 'storm5': (1, 56, 28, {'th_near': (-10.5, e(thunder, 2, 'near')), 'th_mid': (-16, e(thunder, 3, 'mid')), 'th_far': (-22, e(thunder, 3, 'far'))}, 32000),
 'train5': (1, 48, 24, {'tarp': (-25, e(tarp, 5)), 'chain5': (-28, e(chains, 4)), 'timber': (-22, e(timber, 3)), 'wh_over': (-13, e(whoosh, 1, 'over')), 'wh_post': (-22, e(whoosh, 3, 'post')), 'ladder': (-23, e(ladder, 5)), 'ratchet': (-20, e(ratchet, 5)), 'brake5': (-15, one(brake5)), 'pin5': (-11, one(pin5)), 'tear5': (-10.5, one(tear5)), 'hitch5': (-9.5, one(hitch5)), 'lamp5': (-22, one(lamp5)), 'dark5': (-19, one(dark5)), 'tumble': (-17, e(tumble, 3)), 'grab': (-16, one(grab)), 'horn5': (-20, one(horn5))}, 32000),
 'truck5': (1, 48, 24, {'dock5': (-12, e(dock5, 2)), 'cell_hit': (-17, e(cell_hit, 4)), 'cell_burn': (-9.5, e(cell_burn, 2)), 'rollover': (-14, one(roll_over))}, 32000),
 'ir5': (2, 48, 24, {'ir_' + k: (None, (lambda k: lambda: [room5(k)])(k)) for k in ('deck', 'stock', 'bus')}, 32000),
 'tails5': (2, 56, 32, {f'tail_{g}_{k}': (t + d, (lambda g, k: lambda: [tail5(g, k)])(g, k)) for g, t in (('c', -20), ('s', -16.5)) for k, d in (('deck', 0), ('stock', 2), ('bus', 2))}, 32000),
 'stings5': (2, 28, 24, {'st_stage': (-24, one(stage5)), 'st_out': (-19, one(out5)), 'st_see': (-18, one(see5)), 'st_horns': (-15.5, one(horns5)), 'st_under': (-19, one(under5)), 'st_heave': (-15.5, one(heave5)), 'st_free': (-17, one(free5)), 'st_cut': (-20.5, one(cut5)), 'st_safe': (-23, one(safe5)), 'st_dawn': (-18.5, one(dawn5)), 'st_death': (-18, one(death5)), 'st_adapt': (-19, one(st_adapt)), 'st_forget': (-25, one(st_forget)), 'st_title': (-17, one(title5))}, 24000),
 **{'m_' + k: (2, q, 24, {f'm_{k}~': (t, one(f))}, hz) for k, f, t, q, hz in (('leave', leave, -25.5, 32, 24000), ('run5', run5, -20.5, 40, 32000), ('toll5', toll5, -20.5, 40, 32000), ('dark5m', dark5m, -28, 24, 24000), ('haul5', haul5, -20, 40, 32000), ('red5a', lambda: red5(1), -24, 32, 24000), ('red5b', lambda: red5(0), -26, 24, 24000))},
}
def done():
    p = B.OUT + '/manifest.json'; m = json.load(open(p)); m['share'] = SHARE; m['also'] = ALSO; m['order'] = ORDER; m['fold'] = ['cine5', 'stings5', 'ax5', 'beds5']; json.dump(m, open(p, 'w'), separators=(',', ':'))
if __name__ == '__main__': B.encode() if sys.argv[1:] == ['-e'] else B.build(sys.argv[1:] or list(B.SHEETS)); done()
