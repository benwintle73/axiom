"""Render everything, measure it, set per-variant gain from the loudness table, pack into sprite sheets, encode, write manifest.
usage: python build.py [sheet ...]     (no args = all)"""
import sys, os, json, subprocess, wave
from voices import *
OUT = os.environ.get('AUDIO_OUT') or os.path.abspath(os.path.join(os.path.dirname(__file__), '../../assets/audio')); TMP = os.environ.get('TMPDIR', '/tmp') + '/axiom_audio'; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
v = lambda f, n, *a: [f(*a, i) if a else f(i) for i in range(n)]
V = lambda ks, t: {'v_' + k: (t.get(k, t[WHO[k]]), (lambda k: lambda: [voice(k)])(k)) for k in ks.split()}
SAY = dict(echo=-20, kade=-18, axiom=-18.5, band=-18.5, juno=-20); one = lambda f: lambda: [f()]
# target: max K-weighted level (dB, 100 ms window; loops 400 ms; voices: gated speech level) heard at the sound's reference distance. This table IS the mix.
# sheet: (channels, kbit/s, kbit/s for phones at 24 kHz, sounds)
SHEETS = {
 'guns': (2, 192, 88, {'carbine': (-9.5, lambda: v(carbine, 6)), 'shotgun': (-7.5, lambda: v(shotgun, 5))}),
 'tails': (2, 112, 48, {f'tail_{g}_{k}': (t + d, (lambda g, k, c: lambda: [tail(g, k, i) for i in range(c)])(g, k, 2 if g == 'c' else 1)) for g, t in (('c', -19), ('s', -15.5)) for k, d in (('street', -1), ('int', 1), ('hall', 1))}),
 'feedback': (1, 112, 56, {'hit': (-18, lambda: v(hitmark, 3)), 'head': (-15, lambda: v(headtink, 3)), 'kill': (-13.5, lambda: v(killthud, 2)), 'armour': (-20, lambda: v(armour, 4))}),
 'handling': (1, 80, 40, {'magout': (-21, lambda: v(magout, 2)), 'magdrop': (-22, lambda: v(magdrop, 2)), 'magin': (-19, lambda: v(magin, 2)), 'slap': (-20, lambda: v(slap, 2)), 'bolt': (-20.5, lambda: v(bolt, 2)), 'boltfwd': (-18.5, lambda: v(boltfwd, 2)), 'shell': (-20, lambda: v(shellin, 4)), 'pump': (-16.5, lambda: v(pump, 3)), 'dry': (-24, lambda: v(dry, 2)), 'switch': (-25, lambda: v(switch, 2)), 'adson': (-33, lambda: v(adson, 3)), 'adsoff': (-35, lambda: v(adsoff, 3)), 'case_stone': (-32, lambda: v(lambda i: casing(i, 0), 5)), 'case_metal': (-31, lambda: v(lambda i: casing(i, 1), 3)), 'hull': (-30, lambda: v(hull, 3)), 'emp_throw': (-21, lambda: v(emp_throw, 2))}),
 'impacts': (1, 80, 40, {'imp_metal': (-19, lambda: v(imp_metal, 5)), 'imp_concrete': (-20, lambda: v(imp_concrete, 5)), 'imp_wood': (-20, lambda: v(imp_wood, 3)), 'imp_glass': (-18, lambda: v(imp_glass, 4)), 'imp_body': (-19, lambda: v(imp_body, 4)), 'ricochet': (-23, lambda: v(ricochet, 4)), 'whiz': (-17, lambda: v(whiz, 5))}),
 'moves': (1, 72, 32, {**{'step_' + k: (t, (lambda k, c: lambda: [step(k, i) for i in range(c)])(k, c)) for k, t, c in (('stone', -30, 7), ('tile', -30, 7), ('rubble', -29, 5), ('metal', -30, 4), ('wood', -30, 4))}, 'land': (-23, lambda: v(land, 3)), 'jump': (-30, lambda: v(jump, 2)), 'dodge': (-19, lambda: v(dodge, 3)), 'slide': (-19, lambda: v(slide, 3)), 'rustle': (-40, lambda: v(rustle, 4)), 'hurt': (-16, lambda: v(hurt, 4)), 'heart': (-22, lambda: v(heartbeat, 2)), 'bodyfall': (-20, lambda: v(bodyfall, 1))}),
 'ui': (1, 72, 40, {**{'ui_' + k: (t, (lambda k: lambda: [ui(k)])(k)) for k, t in (('hover', -37), ('click', -29), ('objective', -30), ('checkpoint', -29))}, 'sq_in': (-26, lambda: v(lambda i: squelch('in', i), 3)), 'sq_out': (-28, lambda: v(lambda i: squelch('out', i), 3)), 'emp_none': (-26, one(emp_none))}),
 # ---- voices. Every key of LINES in src/core/story.js, as v_<key>
 'opening': (2, 72, 40, V('echo1 echo2 echo3 echo4 zero1 zero2', SAY)),
 'voices': (1, 64, 32, V(' '.join(k for k in WHO if WHO[k] in ('kade', 'band', 'juno')), SAY)),
 'story': (2, 80, 40, {**V('called shutter plaza plaza2 lift reaperDown', SAY), 'ax_in': (-29, one(ax_in)), 'st_dream': (-22.5, one(st_dream)), 'blackout': (-10.5, one(blackout)), 'st_zero': (-23, one(st_zero)), 'rubble_hand': (-23, one(rubblehand)), 'st_title': (-17, one(st_title))}),
 # ---- machines
 'sentinel': (1, 72, 32, {'sn_near': (-12, lambda: v(sn_near, 5)), 'sn_far': (-15, lambda: v(sn_far, 3)), 'sn_step': (-26, lambda: v(sn_step, 6)), 'bk_step': (-23, lambda: v(lambda i: sn_step(i, True), 4)), **{'sn_' + k: (-20, (lambda k: lambda: v(lambda i: sentinel_voice(k, i), 3 if k in ('spot', 'flank', 'hurt') else 2))(k)) for k in ('spot', 'flank', 'reload', 'hurt', 'lost', 'down')}, 'bk_voice': (-20, lambda: v(lambda i: sentinel_voice('spot', i, True), 3)), 'm_fall': (-17, lambda: v(m_fall, 3)), 'stun': (-22, lambda: v(stun, 2))}),
 'scout': (1, 80, 40, {'sc_call': (-11, one(sc_call)), 'sc_done': (-15, one(sc_done)), 'sc_cut': (-18, lambda: v(sc_cut, 2)), 'sc_fall': (-18, lambda: v(sc_fall, 2))}),
 'hunter': (1, 80, 40, {'hn_claw': (-21, lambda: v(hn_claw, 8)), 'hn_breath': (-22, lambda: v(hn_breath, 4)), 'hn_spot': (-15, lambda: v(hn_spot, 3)), 'hn_leap': (-12.5, lambda: v(hn_leap, 3)), 'hn_bite': (-14, lambda: v(hn_bite, 2)), 'hn_fall': (-15, lambda: v(hn_fall, 3))}),
 'reaper': (1, 80, 40, {'rp_step': (-15, lambda: v(rp_step, 4)), 'rp_near': (-11, lambda: v(rp_near, 3)), 'rp_far': (-15, lambda: v(rp_far, 2)), 'rp_charge': (-8.5, one(rp_charge)), 'rp_plate': (-11.5, lambda: v(rp_plate, 3)), 'rp_stagger': (-13, lambda: v(rp_stagger, 2)), 'rp_death': (-10.5, one(rp_death))}),
 'pulse': (2, 96, 40, {'emp_burst': (-9.5, lambda: v(emp_burst, 2)), 'emp_bounce': (-22, lambda: v(emp_bounce, 3)), 'hes_tone': (-23, one(hes_tone)), 'hes_out': (-19, one(hes_out)), 'shield_hit': (-19, lambda: v(shield_hit, 3)), 'shield_break': (-13, one(shield_break)), 'flush_beep': (-19, one(flush_beep)), 'flush_burst': (-11, lambda: v(flush_burst, 2))}),
 'machines': (1, 48, 24, {'sc_fly~': (-23, one(sc_fly)), 'rp_idle~': (-20, one(rp_idle)), 'tube~': (-37, one(tube)), 'carrier~': (-38, one(carrier)), 'fire~': (-26, one(fire)), 'caralarm~': (-25, one(caralarm)), 'shutter_work~': (-19, one(shutterwork)), 'lift_work~': (-25, one(liftwork)), **{'sir_' + k + '~': (-38, (lambda k: lambda: [siren(k)])(k)) for k in ('wail', 'hilo', 'raid')}}),
 # ---- places
 'ir': (2, 96, 48, {'ir_' + k: (None, (lambda k: lambda: [space(k)])(k)) for k in ('lobby', 'avenue', 'arcade', 'plaza', 'metro', 'platform', 'cab')}),
 'beds': (2, 64, 32, {'city_low~': (-29, one(city_low)), 'embers~': (-35.5, one(embers)), 'march~': (-31.5, one(march)), 'b_lobby~': (-34.5, one(lobby)), 'b_arcade~': (-35.5, one(arcade)), 'b_metro~': (-34, one(metro)), 'b_platform~': (-37, one(platform))}),
 'city': (2, 48, 24, {'boom_far': (-21, lambda: v(boomfar, 4)), 'collapse': (-20, lambda: v(collapse, 2)), 'flyover': (-23, lambda: v(flyover, 2)), 'tunnel_moan': (-31, lambda: v(tunnelmoan, 2))}),
 'doors': (1, 64, 32, {'glass_fall': (-21, lambda: [glassfall(i).mean(1) for i in range(3)]), 'debris': (-27, lambda: v(debris, 3)), 'spark': (-25, lambda: v(spark, 3)), 'phone': (-25, one(phone)), 'door_chime': (-28, one(doorchime)), 'cab_shut': (-19, one(cabshut)), 'cab_open': (-20, one(cabopen)), 'cab_run': (-23, lambda: [cabrun(2.2)]), 'lift_run': (-21, lambda: [cabrun(7.9)]), 'lift_call': (-20, one(liftcall)), 'shutter_start': (-15, one(shutterstart)), 'shutter_up': (-14, one(shutterup)), 'pick_gun': (-18, one(pickgun)), 'locker': (-19, one(locker))}),
 # ---- score
 'stings': (2, 80, 40, {'st_stage': (-25, one(st_stage)), 'st_pack': (-19, one(st_pack)), 'st_reaper': (-15, one(st_reaper)), 'st_clear': (-23, one(st_clear)), 'st_death': (-18, one(st_death)), 'st_adapt': (-19, one(st_adapt)), 'st_forget': (-25, one(st_forget))}),
 **{'m_' + k: (2, 72, 32, {f'm_{k}~': (t, (lambda k: lambda: [globals()[k]()])(k))}) for k, t in (('grief', -29.5), ('pulse', -29.5), ('drive', -22.5), ('high', -27), ('hunt', -24), ('reap', -21.5))},
}
MARK, LEAD, GAP, PRE, POST = .1, .4, .08, .05, .1
def write_wav(p, x):
    r = np.random.default_rng(1); d = (r.random(x.shape) - r.random(x.shape)) * .5 * (np.abs(x) > 0)                # TPDF dither, silence stays silent
    with wave.open(p, 'wb') as w: w.setnchannels(1 if x.ndim == 1 else x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(np.round(x * 32767 + d), -32768, 32767).astype('<i2').tobytes())
def build(names):
    mp = OUT + '/manifest.json'; man = json.load(open(mp)) if os.path.exists(mp) else {'sr': SR, 'mark': MARK, 'xf': .02, 'sheets': {}}; rep = {}
    for name in names:
        ch, kbps, low, snds, *hz = SHEETS[name]; parts = [np.zeros((N(LEAD), ch) if ch == 2 else N(LEAD))]; at = LEAD; i = N(MARK); m = np.array([.25, .5, .75, 1, .75, .5, .25]) * .9; parts[0][i - 3:i + 4] = m if ch == 1 else st(m); ent = {}
        for key, (target, fn) in snds.items():
            loop = key.endswith('~'); k = key.rstrip('~'); ent[k] = []
            for j, x in enumerate(fn()):
                x = x if x.ndim == ch else (x.mean(1) if ch == 1 else st(x)); x = cfilt(x, lambda f: f ** 2 / (f ** 2 + 18 ** 2)) if loop else x; pk = np.abs(x).max()
                if target is None: x = x / pk * .9; g = pk / .9
                else: g = db(target - (speech_db(x) if k.startswith('v_') else loud(x, .4 if loop else .1)))
                rep[f'{k}{j}'] = x
                if loop: assert len(x) % 160 == 0, k; x = np.concatenate([x[-N(PRE):], x, x[:N(POST)]])
                ent[k].append([round(at + (PRE if loop else 0), 6), round((len(x) - (N(PRE + POST) if loop else 0)) / SR, 6), round(float(g), 4)]); parts += [x, np.zeros((N(GAP), ch) if ch == 2 else N(GAP))]; at = sum(len(p) for p in parts) / SR
        y = np.concatenate(parts); w = f'{TMP}/{name}.wav'; write_wav(w, y)
        for f, extra in ((f'{name}.mp3', [*(['-ar', str(hz[0])] if hz else []), '-b:a', f'{kbps}k']), (f'{name}_24.mp3', ['-ar', '24000', '-b:a', f'{low}k'])): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-c:a', 'libmp3lame', *extra, '-compression_level', '0', '-map_metadata', '-1', f'{OUT}/{f}'], check=True)
        man['sheets'][name] = {'file': f'{name}.mp3', 'lo': f'{name}_24.mp3', 'ch': ch, 'loop': any(k.endswith('~') for k in snds), 's': ent}; print(f'{name:10s} {len(y) / SR:6.1f}s', os.path.getsize(f'{OUT}/{name}.mp3') // 1024, 'KB, phone', os.path.getsize(f'{OUT}/{name}_24.mp3') // 1024, 'KB', flush=True)
        man['sheets'] = {k: man['sheets'][k] for k in SHEETS if k in man['sheets']}; json.dump(man, open(mp, 'w'), separators=(',', ':'))
    keep = {'manifest.json'} | {q for e in man['sheets'].values() for q in (e['file'], e.get('lo'))}
    if set(man['sheets']) == set(SHEETS): [os.remove(f'{OUT}/{q}') for q in os.listdir(OUT) if q not in keep and os.path.isfile(f'{OUT}/{q}')]
    size = lambda lo: sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT) if f.endswith('.mp3') and ('_24' in f) == lo) // 1024; print('total KB: PC', size(False), 'phone', size(True)); return rep
def encode():
    """new bit rates only: encodes the last renders again"""
    for name, (ch, kbps, low, *_) in SHEETS.items():
        for f, extra in ((f'{name}.mp3', [*(['-ar', str(_[1])] if len(_) > 1 else []), '-b:a', f'{kbps}k']), (f'{name}_24.mp3', ['-ar', '24000', '-b:a', f'{low}k'])): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{TMP}/{name}.wav', '-c:a', 'libmp3lame', *extra, '-compression_level', '0', '-map_metadata', '-1', f'{OUT}/{f}'], check=True)
    size = lambda lo: sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT) if ('_24' in f) == lo) // 1024; print('total KB: PC', size(False), 'phone', size(True))
if __name__ == '__main__': encode() if sys.argv[1:] == ['-e'] else build(sys.argv[1:] or list(SHEETS))
