// How a controller aims, in numbers. node tools/shot.mjs tools/dev/aim.mjs --chapter 1 --q low --w 320 --h 180
export default async ({ ev }) => {
  const r = await ev(() => {
    const B = () => ({ value: 0, pressed: false }), P = { id: 'DualSense 054c', connected: true, mapping: 'standard', timestamp: 1, buttons: Array.from({ length: 17 }, B), axes: [0, 0, 0, 0], buzz: [], vibrationActuator: { playEffect: async (_, o) => { P.buzz.push(o); } } };
    navigator.getGamepads = () => [P]; const btn = (i, v) => { P.buttons[i].value = v; P.buttons[i].pressed = v > .1; }, G = __G, p = G.player, dt = 1 / 60, out = {};
    G.test.start(3); G.mission.tick = () => { }; G.weapons.setArmed?.(true, true); G.enemies.clear(); G.input.locked = true; G.pad.enter(P); G.pad.prev = [];
    const step = () => { G.pad.update(dt); G.test.step(dt); }, wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
    const setup = (off, x = 0) => { G.enemies.clear(); btn(6, 0); btn(7, 0); P.axes.fill(0); G.test.pose(0, 0, -101, off, 0); const e = G.enemies.spawn({ pos: [x, 0, -113], yaw: Math.PI, squad: 'aim', mode: 'guard' }); e.think = e.update = () => { }; p.health = 100; p.frozen = false; G.input.enabled = true; G.assist.was = null; for (let i = 0; i < 20; i++) { p.yaw = off; p.pitch = 0; step(); } return e; };
    const err = e => wrap(Math.atan2(-(e.pos.x - p.eyePos.x), -(e.pos.z - p.eyePos.z)) - p.yaw - p.recoil.y);
    out.dbg = (() => { const e = setup(.05); return { see: !!G.assist.see, slow: G.assist.slow, frozen: p.frozen, locked: G.input.locked, on: G.pad.on, clear: G.physics.clear(p.eyePos, new G.THREE.Vector3(e.pos.x, 1.2, e.pos.z)), at: e.pos.toArray() }; })(); const run = help => { G.settings.help = help; const o = {};
      let e = setup(.09); btn(6, 1); for (let i = 0; i < 24; i++) step(); o.aimOnto = +Math.abs(err(e)).toFixed(3);                          // 5 degrees off, then press aim
      e = setup(.5); btn(6, 1); for (let i = 0; i < 24; i++) step(); o.farOff = +Math.abs(err(e)).toFixed(3);                                  // well off: must not jump
      e = setup(0, 0); P.axes[1] = -.2; let m = 0; for (let i = 0; i < 90; i++) { e.pos.x += 1.6 * dt; e.group && (e.group.position.x = e.pos.x); step(); m = Math.max(m, Math.abs(err(e))); } o.walkedAway = +m.toFixed(3); // it walks sideways, no aim help from us
      e = setup(-.3); P.axes[2] = .0; P.axes[2] = -.45; let last = p.yaw, big = 0, prev = null; for (let i = 0; i < 70; i++) { step(); const v = (p.yaw - last) / dt; if (prev !== null && i > 3) big = Math.max(big, Math.abs(v - prev)); prev = v; last = p.yaw; } o.jerk = +big.toFixed(3); // sweeping across it: biggest change of turn speed in one frame, rad/s
      return o; };
    out.off = run(0); out.on = run(1);
    P.buzz.length = 0; G.events.emit('enemy:step', { pos: { x: p.pos.x, y: 0, z: p.pos.z - 25 }, heavy: true }); G.events.emit('enemy:step', { pos: { x: p.pos.x, y: 0, z: p.pos.z - 6 }, heavy: true }); G.events.emit('enemy:step', { pos: p.pos, heavy: false }); out.tread = P.buzz.map(b => +b.strongMagnitude.toFixed(2)); return out;
  });
  const ok = (n, v) => console.log(v ? 'ok  ' : 'FAIL', n); console.log(JSON.stringify(r));
  ok('aiming near a machine swings onto it', r.on.aimOnto < .02 && r.off.aimOnto > .06); ok('aiming far from it does not', r.on.farOff > .45); ok('a machine walking off is partly followed', r.on.walkedAway < r.off.walkedAway * .8 && r.on.walkedAway > .01); ok('no jolt when the aim crosses it', r.on.jerk < .5); ok('a Reaper is felt, more when close', r.tread.length === 2 && r.tread[1] > r.tread[0] + .3);
};
