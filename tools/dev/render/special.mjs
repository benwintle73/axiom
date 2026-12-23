// node tools/shot.mjs tools/dev/render/special.mjs [--q low]   the Hesitation, a pulse flash (near, and behind the player), an ordinary shot (must not wash the picture), the hall when its lights fail, the pool. Shots render_x_<name>
export default async ({ ev, shot }) => {
  const go = async (n, f) => { await ev(f); await shot('render_x_' + n); };
  await ev(() => { const G = __G, T = G.test; T.start(1); G.player.god = true; T.step(.3); G.enemies.clear(); T.pose(2.03, 0, -24.04, 0); G.enemies.spawn({ pos: [0, 0, -34], yaw: 0, mode: 'idle' }); T.step(.4); T.pose(2.03, 0, -24.04, 0); T.render(12); }); await shot('render_x_plain');
  await go('hesitate', () => { const T = __G.test; __G.events.emit('hesitate', { dur: .6 }); T.render(15); });
  await go('pulse', () => { const T = __G.test; T.render(80); __G.lighting.flash({ pos: { x: 1, y: 1, z: -30 }, color: '#bfe8ff', intensity: 60, dur: .3, view: .8 }); T.render(2); });
  await go('muzzle', () => { const T = __G.test; T.render(60); __G.lighting.flash({ pos: { x: 2, y: 1.5, z: -25 }, color: '#ffb469', intensity: 8, dur: .05, view: true }); T.render(1); });
  await go('dead', () => { const T = __G.test; T.start(4); T.step(.3); __G.enemies.clear(); T.pose(.03, 0, -160.04, 0); T.render(12); __G.events.emit('mission:reaper', {}); T.render(30); });
  await go('pool', () => { const T = __G.test; T.render(150); T.pose(-4.03, 0, -178.04, .3, -.35); T.render(3); });
};
