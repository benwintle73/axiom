"""Keeps an offscreen editor open: runs /work/cmd.py whenever it changes (output in /work/cmd.out) and offers snap(names, settle) for stills."""
import unreal as U, time, os, io, contextlib, traceback, math, json
W, H = 1920, 1080; ACT = U.get_editor_subsystem(U.EditorActorSubsystem); LV = U.get_editor_subsystem(U.LevelEditorSubsystem); UE_ = U.get_editor_subsystem(U.UnrealEditorSubsystem); EA = U.EditorAssetLibrary; ME = U.MaterialEditingLibrary; AT = U.AssetToolsHelpers.get_asset_tools()
S = json.load(open('/work/pack/scene.json')); MAP = '/Game/Street/Avenue' if S.get('chapter', 1) == 1 else '/Game/Street/Hospital'; LV.load_level(MAP); Q = []; st = dict(m=0, t=0, task=None)
def cc(*c): [U.SystemLibrary.execute_console_command(UE_.get_editor_world(), k) for k in c]
def P(x, y, z): return U.Vector(x * 100, z * 100, y * 100)
def actors(p=''): return [a for a in ACT.get_all_level_actors() if a.get_actor_label().startswith(p)]
def snap(names, settle=6, w=None, h=None): Q.extend((n, settle, w or W, h or H) for n in names.split())
def look(name, eye, yaw, pit, fov=78):
    d = math.radians(yaw); t = P(eye[0] - math.sin(d) * 10, eye[1] + math.tan(math.radians(pit)) * 10, eye[2] - math.cos(d) * 10); [ACT.destroy_actor(a) for a in actors('CAM_' + name) if a.get_actor_label() == 'CAM_' + name]; c = ACT.spawn_actor_from_class(U.CineCameraActor, P(*eye), U.MathLibrary.find_look_at_rotation(P(*eye), t)); c.set_actor_label('CAM_' + name); k = c.camera_component; k.set_editor_property('current_focal_length', k.filmback.sensor_width / (2 * math.tan(math.radians(fov) / 2))); k.set_editor_property('current_aperture', 11.0); return c
cc('r.ScreenPercentage 100', 'r.VSync 0', 'r.MotionBlurQuality 0', 'r.Streaming.PoolSize 8000', 't.IdleWhenNotForeground 0', 'viewmode lit'); G_ = globals()
def tick(dt):
    try:
        if st['task'] is not None:
            if st['task'].is_task_done() and time.time() > st['t']: open('/work/cmd.out', 'a').write(f"SNAP {st['n']}\n"); st['task'] = None
            return
        if st.get('shoot'):
            if time.time() < st['t']: return
            c, w, h = st.pop('shoot'); st['task'] = U.AutomationLibrary.take_high_res_screenshot(w, h, f"/work/out/{c.get_actor_label()}.png", c, False, False); st['t'] = time.time() + 1.5; return
        if Q:
            n, s, w, h = Q.pop(0); c = actors('CAM_' + n)[0]; UE_.set_level_viewport_camera_info(c.get_actor_location(), c.get_actor_rotation()); st.update(shoot=(c, w, h), t=time.time() + s, n=n); return
        m = os.path.getmtime('/work/cmd.py') if os.path.exists('/work/cmd.py') else 0
        if m > st['m']:
            st['m'] = m; b = io.StringIO()
            with contextlib.redirect_stdout(b):
                try: exec(open('/work/cmd.py').read(), G_)
                except Exception: traceback.print_exc(file=b)
            open('/work/cmd.out', 'w').write(b.getvalue() + 'RAN\n')
    except Exception as e: open('/work/cmd.out', 'a').write('TICK ' + repr(e) + '\n'); st['task'] = None
h_ = U.register_slate_post_tick_callback(tick)
