// The weapons in the real game: lobby with the pickup, first raise, avenue hip/aim/fire, flames.   node tools/shot.mjs tools/dev/weapons/look1.mjs --w 960 --h 540
export default async ({ ev, shot }) => {
  await ev(() => { __G.test.start(0); __G.test.step(.6); }); const n0 = await ev(() => __G.renderer.info.programs.length);
  await ev(() => { __G.test.pose(-3.2, 0, 34.9, 180, -22); __G.test.step(.3); }); await shot('weapons_a_desk');
  await ev(() => { __G.weapons.setArmed(true, true); __G.test.pose(-3.2, 0, 34, 0, 0); __G.test.step(.75); }); await shot('weapons_a_raise');
  await ev(() => { __G.test.start(1); __G.test.step(1.5); __G.enemies.clear(); __G.test.pose(3, 0, 23, 20, 2); __G.test.step(1); }); await shot('weapons_a_ave');
  await ev(() => { __G.input.down('Mouse2'); __G.test.step(.6); }); await shot('weapons_a_ads');
  await ev(() => { __G.input.up('Mouse2'); __G.test.step(.5); __G.input.down('Mouse0'); __G.test.step(.05); }); await shot('weapons_a_fire');
  await ev(() => { __G.input.up('Mouse0'); __G.test.pose(5.5, 0, -11, 330, 0); __G.test.step(1); }); await shot('weapons_a_busB');
  console.log('programs', n0, await ev(() => __G.renderer.info.programs.length), JSON.stringify(await ev(() => ({ spots: __G.weapons.fx.air.spots.map(s => [s.x, s.y, s.z, s.w].map(v => +v.toFixed(1))), stats: __G.test.stats?.() }))));
};
