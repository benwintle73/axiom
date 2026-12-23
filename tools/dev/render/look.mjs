// node tools/shot.mjs tools/dev/render/look.mjs [--q low]   fixed viewpoints + brightness of the picture (0..1, display values; lin = linear light)
// env: ONLY=a,b  PRE=name_  NOGUN=1 hides the weapon and the HUD   T=seconds of extra time before the shot
export const VIEWS = {
  menu: [-1, -1, 25.5, 0], menu2: [-1, -1, 19.5, .08],
  lobby: [0, 4.6, 39.6, 60 * Math.PI / 180], lobby2: [0, -1, 40, .05], lobbyShaft: [0, -8, 33, -2.3], front: [0, -3.4, 30.5, 0],
  avenue: [1, 0, 26, 0], aveMid: [1, 6, 8, .2], aveW: [1, 8, 0, 1.2], tower: [1, 1, -6, 0], aveN: [1, 2, -24, 0], gate: [1, 0, -38, 0], aveStart: [1, -3.4, 26.6, 0, .05], aveFar: [1, 1, -2, 0], aveBack: [1, 0, -36, 3.14],
  arc: [2, 0, -57.5, 0], arcMid: [2, 2.6, -68, .1], shop: [2, 8, -64, -1.2], arcN: [2, 1, -86, 0], arcBack: [2, 0, -95, 3.14],
  plazaS: [3, 0, -99.6, 0], plaza: [3, 0, -100, 0], plazaW: [3, 8, -110, .8], fountain: [3, 3, -126, .1], plazaN: [3, 0, -136, 0], plazaBack: [3, 0, -143, 3.14],
  hall: [4, 0, -157.5, 0], hallW: [4, 9, -160, .9], hallMid: [4, 0, -170, 0], hallBack: [4, 0, -184, 3.14],
  platS: [5, 0, -197.5, 0], platMid: [5, -5.6, -205, 0], radio: [5, -4, -216, .35], platBack: [5, -4.5, -219, 3.0],
};
export default async ({ ev, shot }) => {
  const only = process.env.ONLY?.split(',') || Object.keys(VIEWS), pre = process.env.PRE || 'render_', all = [];
  for (const k of only) {
    const [st, x, z, y, pitch = 0] = VIEWS[k];
    await ev(([st, x, z, y, pitch, ng, extra]) => {
      const T = __G.test, G = __G; if (st < 0) { document.body.classList.remove('playing'); G.viewScene.visible = false; G.camera.position.set(x, 2.2, z); G.camera.rotation.set(.04, y, 0, 'YXZ'); G.camera.updateMatrixWorld(); T.render(extra > 0 ? Math.round(extra * 60) : 3); return; }
      T.start(st); G.player.god = true; T.pose(x, 0, z, y, pitch); T.step(.5 + extra); T.pose(x, 0, z, y, pitch); G.viewScene.visible = !ng; document.body.classList.add('playing'); for (const e of document.body.children) if (e.id !== 'view' && ng) e.style.visibility = 'hidden'; T.render(2); }, [st, x, z, y, pitch, !!process.env.NOGUN, +(process.env.T || 0)]);
    await shot(pre + k);
    const r = await ev(() => { __G.test.render(1); const c = document.createElement('canvas'); c.width = 320; c.height = 180; const g = c.getContext('2d'); g.drawImage(document.querySelector('#view'), 0, 0, 320, 180); const d = g.getImageData(0, 0, 320, 180).data, L = [], f = v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; let s = 0, l = 0; for (let i = 0; i < d.length; i += 4) { const a = d[i] / 255, b = d[i + 1] / 255, e = d[i + 2] / 255, y = .2126 * a + .7152 * b + .0722 * e; L.push(y); s += y; l += .2126 * f(a) + .7152 * f(b) + .0722 * f(e); } L.sort((a, b) => a - b); const n = L.length; return [s / n, l / n, L[n * .05 | 0], L[n >> 1], L[n * .95 | 0]].map(v => +v.toFixed(3)); });
    all.push(r); console.log(k.padEnd(10), 'mean', r[0], 'lin', r[1], ' 5/50/95 %', r[2], r[3], r[4], await ev(() => __G.lighting.stats()));
  }
  console.log('AVERAGE', (all.reduce((a, r) => a + r[0], 0) / all.length).toFixed(3), 'lin', (all.reduce((a, r) => a + r[1], 0) / all.length).toFixed(3));
};
