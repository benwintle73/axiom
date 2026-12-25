import collections; FR = []; T0 = time.time()
def f_(dt):
    FR.append(dt)
    if time.time() - T0 > 8: U.unregister_slate_post_tick_callback(H_[0]); q = sorted(FR[20:]); open('/work/cmd.out', 'a').write(f'FPS mean {len(q)/sum(q):.0f} worst5% {1/q[int(len(q)*.95)]:.0f} frames {len(q)}\n')
c = actors('CAM_fire')[0]; UE_.set_level_viewport_camera_info(c.get_actor_location(), c.get_actor_rotation()); cc('t.MaxFPS 0', 'r.VSync 0'); H_ = [U.register_slate_post_tick_callback(f_)]
