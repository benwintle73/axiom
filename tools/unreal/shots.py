"""Second pass, in a live editor (offscreen): opens the level, lets shaders, Lumen and temporal samples settle, then one high-resolution still per camera. -ExecCmds="py /work/shots.py" """
import unreal as U, time, os
W, H = int(os.environ.get('RW', 2560)), int(os.environ.get('RH', 1440)); SETTLE = float(os.environ.get('SETTLE', 240)); EACH = float(os.environ.get('EACH', 25)); only = os.environ.get('CAMS')
U.get_editor_subsystem(U.LevelEditorSubsystem).load_level('/Game/Street/Avenue'); A = U.get_editor_subsystem(U.EditorActorSubsystem)
cams = [a for a in A.get_all_level_actors() if a.get_actor_label().startswith('CAM_') and (not only or a.get_actor_label()[4:] in only.split(','))]; print('SHOTS cams', [c.get_actor_label() for c in cams], flush=True)
st = dict(i=-1, t=time.time() + SETTLE, task=None, h=None); world = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world()
for c in ('r.ScreenPercentage 100', 'r.VSync 0', 'r.MotionBlurQuality 0', 'r.Lumen.Reflections.Allow 1', 'r.Streaming.PoolSize 6000', 'viewmode lit', 't.IdleWhenNotForeground 0'): U.SystemLibrary.execute_console_command(world, c)
def go(i):
    c = cams[i]; U.get_editor_subsystem(U.UnrealEditorSubsystem).set_level_viewport_camera_info(c.get_actor_location(), c.get_actor_rotation())
go(0) if cams else None
def tick(dt):
    try:
        if time.time() < st['t']: return
        if st['task'] is not None and not st['task'].is_task_done(): return
        if st['task'] is not None: print('SHOT DONE', cams[st['i']].get_actor_label(), flush=True); st['task'] = None; st['i'] += 0
        if st.get('ready'): # the camera has settled: take it
            st['ready'] = False; n = cams[st['i']].get_actor_label(); st['task'] = U.AutomationLibrary.take_high_res_screenshot(W, H, f'/work/out/{n}.png', cams[st['i']], False, False); st['t'] = time.time() + 4; return
        st['i'] += 1
        if st['i'] >= len(cams): U.unregister_slate_post_tick_callback(st['h']); print('ALL SHOTS', flush=True); U.SystemLibrary.quit_editor(); return
        go(st['i']); st['ready'] = True; st['t'] = time.time() + EACH
    except Exception as e: print('SHOTS ERROR', e, flush=True); U.unregister_slate_post_tick_callback(st['h']); U.SystemLibrary.quit_editor()
st['h'] = U.register_slate_post_tick_callback(tick)
