// Fixed views of the inside zones. ONLY=lobbyA,metro.. PRE=name_ ; run: node tools/shot.mjs tools/dev/inside/look.mjs --q high --w 960 --h 540
const V = { // name: [stage, x, y, z, yawDeg, pitch]
  lob1: [0, 4.6, 1.7, 39.6, 60, -.05], lob2: [0, -2, 1.7, 39.8, 20, -.1], lob3: [0, -8.6, 1.7, 33.4, -30, 0], lob4: [0, -3.4, 1.7, 33, 0, 0], lob5: [0, -3.4, 1.7, 29.5, 200, .1], lob6: [0, -3.4, 1.65, 35, 190, -.7],
  arc1: [2, 0, 1.7, -57, 0, 0], arc2: [2, -11.6, 1.7, -60.2, 125, -.12], arc3: [2, -6.5, 1.7, -66, 40, 0], arc4: [2, 6.6, 1.7, -76, -20, .05], arc5: [2, 0, 1.7, -95, 180, .1], arc6: [2, 6.8, 1.7, -88, -60, 0], arc7: [2, 0, 1.7, -79, 180, .1], arc8: [2, 2.6, 1.7, -88, 0, 0],
  met1: [4, 0, 1.7, -157, 0, 0], met2: [4, -12.6, 1.7, -160, -30, 0], met3: [4, 12, 1.7, -183, 140, 0], met4: [4, 2, 1.7, -181, 0, 0], met5: [4, -4, 1.7, -173, 90, 0], met6: [4, 5, 1.7, -168, -80, 0],
  pla1: [5, 0, 1.7, -198, 0, 0], pla2: [5, -5.8, 1.7, -217.5, 0, -.15], pla3: [5, 0, 1.7, -219, 190, 0], pla4: [5, 1.5, 1.7, -204, -70, 0], pla5: [5, -6, 1.7, -199, -20, 0], pla6: [5, 4.4, 1.7, -206, -20, 0],
  metR: [4, 1.5, 1.7, -163, 0, .1], esc: [2, 5.6, 1.7, -78.6, 40, .1], lock: [2, -14.4, 1.7, -60.9, 180, -.5],
  cabA: [1, 0, 1.6, -47.2, 0, 0], cabB: [2, 0, 1.6, -53.2, 0, 0], cabC: [3, 0, 1.6, -147.2, 0, 0], cabD: [4, 0, 1.6, -153.2, 0, 0], cabE: [4, 0, 1.6, -187.2, 0, 0], cabF: [5, 0, 1.6, -193.2, 0, 0], cabG: [5, 0, 1.6, -195.4, 180, 0], cabH: [4, 0, 1.6, -189.4, 180, 0] };
export default async ({ page, ev, shot }) => {
  const only = (process.env.ONLY || '').split(',').filter(Boolean); let last = -1;
  for (const k in V) { if (only.length && !only.some(o => k.startsWith(o))) continue; const [s, x, y, z, a, p] = V[k];
    if (s !== last) { await ev(n => { __G.test.start(n); __G.test.step(.6); __G.enemies.clear(); }, s); if (!process.env.HUD) await ev(() => { const s = document.createElement('style'); s.textContent = 'body *{visibility:hidden!important}canvas{visibility:visible!important}'; document.head.append(s); __G.viewScene.visible = false; }); last = s; }
    if (k === 'metR') await ev(() => { __G.events.emit('mission:reaper', {}); __G.test.step(4.5); __G.enemies.clear(); }); if (k === 'lock') await ev(() => { __G.emp.have = true; __G.test.step(1.5); });
    await ev(v => { __G.test.pose(...v); __G.test.render(6); }, [x, 0, z, a * Math.PI / 180, p]); await shot('inside_' + (process.env.PRE || '') + k); console.log(k, await ev(() => __G.lighting.stats())); }
};
