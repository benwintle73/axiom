// Fixed views of chapter 2's inner places. ONLY=tn,ma.. PRE=name_ ; run: node tools/shot.mjs tools/dev/inside/look2.mjs --chapter 2 --q high --w 960 --h 540
const V = { // name: [stage, x, y, z, yawDeg, pitch]; yaw 0 looks north (-z), 90 west
  tn1: [0, 1.4, 0, 83.4, 0, -.05], tn2: [0, 0, 0, 79.5, 205, -.15], tn3: [0, 1.2, 0, 81.4, 220, -.2], tn4: [0, 0, 0, 74, 0, 0], tn5: [0, 1.4, 0, 79.6, -75, -.25], tn6: [0, -1, 0, 66, 180, .05], tn7: [0, 0, 0, 52, 180, 0],
  ma1: [1, -34.6, 0, 20.2, 160, -.1], ma2: [1, -33.2, 0, 27.6, 45, -.05], ma3: [1, -31.8, 0, 27.6, -30, -.1], ma4: [1, -34, 0, 24.4, 95, -.1], ma5: [1, -30.6, 0, 23.4, 10, -.5], ma6: [1, -33.4, 0, 25.6, 225, -.3],
  ha1: [1, 29.2, 0, 44, -90, -.1], ha2: [1, 36.4, 0, 46.8, 60, -.05], ha3: [1, 34, 0, 42.6, 210, -.1], ha4: [1, 34.4, 0, 40.9, -75, -.25], ha5: [1, 35.2, 0, 40.4, 80, -.1], ha6: [1, 36.4, 0, 43.4, 185, -.7],
  br1: [1, 34, 0, -21, 20, -.1], br2: [1, 35.8, 0, -29, 130, -.05], br3: [1, 34.6, 0, -24.6, 95, -.15], br4: [1, 37.2, 0, -21.6, -15, -.15], br5: [1, 31.4, 0, -25.4, 20, -.4],
  sc1: [1, 0, 0, -44.8, 0, 0], sc2: [1, -12.8, 0, -58.8, 230, -.05], sc3: [1, 12.4, 0, -58.4, 130, -.05], sc4: [1, 1.2, 0, -56.6, 10, .0], sc5: [1, 3, 0, -57.2, -15, 0], sc6: [1, -6.6, 0, -50.4, 60, -.25], sc7: [1, 6, 0, -49.6, 215, -.15], sc8: [1, -3, 0, -57, 25, 0],
  cl1: [1, 0, 0, -61.2, 0, 0], ct1: [2, 0, 0, -67.2, 0, 0], cl2: [1, .8, 0, -63, 130, -.05], ct2: [2, .8, 0, -69, 130, -.05],
  rf1: [2, 0, 0, -71.4, 0, -.02], rf2: [2, 12, 0, -101, 145, 0], rf3: [2, 17.4, 0, -84.6, -95, -.3], rf4: [2, -16.6, 0, -101.4, 230, 0], rf5: [2, -11.4, 0, -88.2, 30, -.15], rf6: [2, 19.4, 0, -85, -90, -.75], rf7: [2, 11.8, 0, -85.4, -82, 0], rf8: [2, 11.8, 0, -85.4, 52, 0], rf9: [2, 11, 0, -78, -60, -.1], rfA: [2, 19.2, 0, -80, -60, -.35], rfB: [2, -19, 0, -86, 90, -.4], rfC: [2, 1, 0, -103, 0, -.35], rfD: [2, 1.4, 0, -94.4, 0, -.15], rfE: [2, -4, 0, -83.6, 0, -.3], rfF: [2, 10, 0, -82.4, 200, -.4],
  bo1: [2, 19.2, 0, -84.6, -72, -.3], bo2: [2, 20.05, 0, -84.9, -100, -1.2], bo3: [2, 11.8, 0, -85.4, -82, 0], bo4: [2, 19.2, 0, -86, -100, -.35] };
export default async ({ page, ev, shot }) => {
  const only = (process.env.ONLY || '').split(',').filter(Boolean); let last = -1;
  for (const k in V) { if (only.length && !only.some(o => k.startsWith(o))) continue; const [s, x, y, z, a, p] = V[k];
    if (s !== last) { await ev(n => { __G.test.start(n); __G.test.step(.6); __G.enemies.clear(); }, s); if (!process.env.HUD) await ev(() => { const s = document.createElement('style'); s.textContent = 'body *{visibility:hidden!important}canvas{visibility:visible!important}'; document.head.append(s); __G.viewScene.visible = false; }); last = s; }
    if (k === 'bo1') await ev(() => { __G.events.emit('boat:come', { trip: 0, t: 14 }); for (let i = 0; i < 9; i++) __G.level.update(1); }); if (k === 'bo2') await ev(() => { __G.events.emit('boat:here', { trip: 0 }); __G.level.update(.5); }); if (k === 'bo3') await ev(() => { __G.events.emit('roof:okoro', {}); for (let i = 0; i < 12; i++) __G.level.update(1); });
    await ev(v => { __G.test.pose(...v); __G.test.render(1); __G.level.update(.016); __G.test.render(6); }, [x, y, z, a * Math.PI / 180, p]); await shot('inside2_' + (process.env.PRE || '') + k); console.log(k, JSON.stringify(await ev(() => __G.lighting.stats()))); }
};
