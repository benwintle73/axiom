// node tools/shot.mjs tools/dev/render/look.mjs [--q low]   fixed viewpoints + brightness of the picture (0..1, display values; lin = linear light)
// chapter 2: node tools/shot.mjs tools/dev/render/look.mjs --chapter 2   (VIEWS2), chapter 3 the same with 3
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
export const VIEWS2 = {
  menu2: [-1, -1.2, 57.5, 0], tunnel: [0, 1.4, 80, 0], mouth: [0, .5, 66, 0], lane: [0, 0, 56, 0], laneN: [0, 1.5, 30, 0], cross: [0, 2, 12, 0], east: [0, 4, 8, -1.57], west: [0, -6, 8, 1.57], south: [0, 1, -6, 3.14], water: [0, 1.2, 4, 0, -.6],
  marrin: [1, -20, 13, 2], haddad: [1, 20, 42, -1.5], brandt: [1, 24, -12, -1], school: [1, 2, -26, 0], hall: [1, 2, -46.5, .2], inMarrin: [1, -36, 27.6, -.3], roofN: [4, 2, -76, 0], roofE: [4, 12, -86, -1.57], roofEdge: [4, 18.6, -85.5, -1.57, -.35], roofDown: [4, 18.9, -85.4, -1.3, -.75], roofW: [4, -17, -90, 1.57, -.3],
};
// chapter 3: --chapter 3. stage, x, z, yaw, pitch, regions that are lit
export const VIEWS0 = { // chapter 0: stage, x, z, yaw, pitch, rooms lit
  bedside: [0, 3.4, 6.6, -1.05, 0, 'ward'], wardLong: [0, 0, 1, 3.14, 0, 'ward'], wardBack: [0, 0, 18, 0, 0, 'ward'], wardDark: [0, 0, 18, 0], wardDawn: [4, 0, 18, 0, 0, 'ward,dawn'],
  corridor: [1, 0, .4, 0], corridorEnd: [1, 0, -33, 3.14], corridorLit: [4, 0, -1, 0, 0, 'corridor'], kitchen: [2, 0, -37, 0], kitchenBack: [2, 0, -57, 3.14], lift: [2, 0, -58, 0], plant: [3, 0, -80, 0], plantBack: [3, 0, -100, 3.14], generator: [3, 0, -87.6, 0, -.15, 'plant'] };
export const VIEWS4 = {
  tunnel: [0, 0, 46, 0, .05], mouth: [0, 3, 14, 3.0, .12], meadow: [0, -4, 22, .1], fence: [0, -3, -28, 0, .02], fenceE: [0, 14, -26, .6],
  wood: [1, 0, -48, .1], bus: [1, -3, -58, -.7], woodN: [1, 5, -84, 0], yard: [2, 14, -92, .5], river: [2, 10, -98.5, 0, -.15], riverE: [2, 2, -99, -1.2, -.1], back: [3, 10, -116, 3.14, .02],
  plain: [3, 6, -126, -.5], plainN: [3, 0, -150, 0, .05], mast: [4, 9, -172, .55, .28], mastS: [4, 0, -184, 3.14, .02], road: [4, 2, -189, .5, .02],
};
export const VIEWS5 = {
  front: [0, -.6, -23, 0, -.02], back: [0, .3, -26, 3.14], stock: [0, 0, -20, 3.14, -.03], stockN: [1, 0, -9, 0], clamp: [0, -.8, -4.6, 2.9, -.05], cars: [1, 1.35, 8.4, .1], side: [1, -1.3, 2, 1.45, -.1], tank: [1, 0, 9.4, 3.14, .02], walk: [2, 1.3, 12, 3.14, -.05],
  tail: [1, 1.3, 27, 3.14, -.03], end: [2, .5, 38, 3.14, -.08], road: [2, -1.5, -30, .9, -.1], cab: [2, 1.4, -34, -.2, .1], dark: [3, .8, -24, 2.6], haul: [4, 1.2, 30, 3.14], dawn: [5, 0, -24, 2.9],
};
export const VIEWS3 = {
  landing: [0, 1.6, 111.6, 0], lineS: [0, -.6, 102, 0], train: [0, 0, 84, -.1], inTrain: [0, 3, 74, 0], lineN: [0, 0, 57, 0], room: [0, -5, 87.3, 1.5],
  works: [1, 0, 42, 0], turbine: [1, -2.6, 30, .9], worksUp: [1, 0, 12, 3.14, .25], worksLit: [2, 0, 42, 0, 0, 'works,line'], worksLit2: [2, 13, 12, 2.6, .1, 'works,line'], lineLit: [2, -.6, 102, 0, 0, 'works,line'],
  dark: [2, 0, -24, .1], darkHall: [2, -10, -32, .4], darkB: [2, 0, -40, 0], darkSig: [2, 1, -50, .4], darkW: [2, -21, -58, .9], darkC: [2, 19, -36, 0], darkWall: [2, -28, -40, 1.57],
  litA: [2, -21, -34, -.1, 0, 'A'], border: [2, -9, -40, .9, 0, 'A'], borderIn: [2, -20, -50, -1.3, 0, 'A'], litAB: [2, 0, -36, .4, .05, 'A,B'], litAll: [3, 0, -30, 0, .08], litC: [3, 19, -34, 0], hall: [3, 0, -31, 3.14, .05], hallW: [3, 8, -29, 1.2], clinic: [3, -24, -26, 0 + 3.14], vault: [3, -9, -38, .3, .7], bore: [3, 6.5, -62, 0], stairs: [3, 18, -48.5, -1.57],
};
export const VIEWS6 = { // [stage, x, z, yaw, pitch]
  hill: [0, -1, 138, 0, .03], woods: [0, 7.5, 130, -2.7], yard: [1, -6, 103, 0, .04], yard_wall: [1, 20, 98, .9], drain: [1, 115, 142, 0], drain2: [1, 113, 118, .5], returns: [1, 105, 44, 3.3], hall: [2, 0, 57, 0, .05], hall_mid: [2, -14, 22, .4], hall_back: [2, 4, -20, 3.3], cast: [2, 0, -36, 0, .06], bay: [2, 24, -48, 0], bus: [3, 103, -42, -1.57], street: [4, 102, -4, -1.57], street2: [5, 130, 0, 0], gallery: [4, 134, -26, 2.6], dead: [5, 10, 4, .4], train: [7, 23, -58, -.8], tank: [7, 10, -72, .8, -.05], dawn: [8, 112, -61, 1] };
export const VIEWS7 = { // [stage, x, z, yaw, pitch]
  door: [0, 0, 141, 0], posts: [0, 2, 100, .2], elk: [0, 0, 148, 3.14], south: [0, 6, 60, 0], stones: [1, -24, 48, .4], yard: [1, 6, 14, .2], porch: [2, 0, 1, 0], hall: [2, 0, -5, 0], office: [2, -6.5, -9, 1.9], lounge: [2, 3, -7, -.7], kitchen: [2, 0, -35, 0], back: [3, 8, 24, 3.0], engine: [3, 20.2, 46.4, -.35], stair: [4, 0, -28, -1.5],
  foot: [4, 120, 17.6, 0], row: [4, 120, 6, 0], side: [4, 106, 0, -1.2], long: [4, 134, 10, .9], desk: [4, 120, -31, 0], away: [4, 120, -30, 3.14], creek: [5, 26, 20, -1.3], hill: [5, 46, 24, 1], hut: [5, 51, 16.4, .7], over: [6, 50, 20, 2.4], table: [8, 0, -40.4, 3.14], hole: [9, 0, -16, 0], dawn: [9, 0, -1, 3.14], north: [9, 14, 2.8, -1.4],
};
export const VIEWS9 = { ridge: [0, 0, 140, 0], slope1: [0, 3, 90, .9, .1], slope2: [0, 20, 100, -1.2, .12], front: [0, 3, 70, .15, .06], outfall: [0, 52, 76, -.8, .05], way: [1, 0, 45, 0, -.1], tun: [1, 36, 25.4, -.9], shop: [1, 6, 20, .4, -.05], shopb: [1, -6, 6, -2.2], bench: [1, 1.2, 9.2, .4, -.25], cor: [2, 0, -17, 0], cor2: [2, .3, -44, 0], late: [2, 0, -66, .3, -.05], week: [3, 104, 133, -.6, .02], week2: [3, 126, 112, .9], shaft: [4, 101.5, 78.5, -.85, -.22], shaft2: [4, 138, 42, 2.4, .1], names: [5, 110, 36, -.3], names2: [5, 128, 14, .5, .02], lib: [6, 120, -17.6, 0, .02], lib2: [6, 104, -57, -2.4, .05], her: [8, 111, -71.8, .7, -.1], kit: [9, 122.4, -71.6, .8, -.12] };
export const VIEWS8 = { // [stage, x, z, yaw, pitch]
  halt: [0, 113.6, 2.6, 1.05, 0], coach: [0, 110, 4.4, 0, 0], coachS: [0, 110, -4, 3.14, 0], main: [1, 0, 28, 0, 0], shops: [1, -3, 8, .6, 0], square: [1, 0, -4, 0, .03], cherry: [1, -14, -14, -.5, 0], pond: [1, 14, -44, .7, 0], stage: [1, 2, -30, 2.6, 0], eve: [2, 0, -6, 0, 0],
  lane: [2, 61, 4, 0, 0], laneN: [2, 61, -10, -.8, 0], sitting: [3, 69.2, -29.3, -.7, -.1], desk: [3, 70.2, -30.6, -1.3, -.14], hearth: [4, 73.2, -29.9, .5, -.1], kitchen: [5, 78.6, -30.6, 1.05, -.07], yard: [5, 86, -26, -1.57, 0], band: [6, 0, -10, 0, .02], leave: [7, 0, 27.2, 3.14, -.05], gorge: [8, 0, 102, 3.14, .02], gallery: [8, 0, 118, 3.14, 0], box: [8, -6, 110, -.6, .05], train: [9, 3.1, 73, 1.0, -.03], north: [9, 3.4, 84, 3.14, .02],
};
export default async ({ ev, shot }) => {
  const ch = await ev(() => __G.chapter), VW = [VIEWS0, VIEWS, VIEWS2, VIEWS3, VIEWS4, VIEWS5, VIEWS6, VIEWS7, VIEWS8, VIEWS9][ch] || (await import(`./views/${ch}.mjs`)).VIEWS, only = process.env.ONLY?.split(',') || Object.keys(VW), pre = process.env.PRE || 'render_', all = [];
  for (const k of only) {
    const [st, x, z, y, pitch = 0, lit] = VW[k];
    await ev(([st, x, z, y, pitch, ng, extra, lit]) => {
      const T = __G.test, G = __G; if (st < 0) { document.body.classList.remove('playing'); G.viewScene.visible = false; G.camera.position.set(x, 2.2, z); G.camera.rotation.set(.04, y, 0, 'YXZ'); G.camera.updateMatrixWorld(); T.render(extra > 0 ? Math.round(extra * 60) : 3); return; }
      T.start(st); G.player.god = true; if (lit) for (const r of lit.split(',')) G.power.set(r, true, true); if (st === 2 && !lit) for (const r of ['A', 'B', 'C']) G.power.set(r, false, true); if (G.layout.regions) { G.enemies.clear(); G.mission.queue && (G.mission.queue.length = 0); } T.pose(x, G.chapter > 9 ? G.layout.floorAt(x, z) : G.chapter >= 8 || G.chapter === 7 && x < 90 && z > -4 ? G.mission.L.land.at(x, z) : 0, z, y, pitch); T.step(.5 + extra); T.pose(x, G.chapter > 9 ? G.layout.floorAt(x, z) : G.chapter >= 8 || G.chapter === 7 && x < 90 && z > -4 ? G.mission.L.land.at(x, z) : 0, z, y, pitch); G.viewScene.visible = !ng; document.body.classList.add('playing'); for (const e of document.body.children) if (e.id !== 'view' && ng) e.style.visibility = 'hidden'; T.render(2); }, [st, x, z, y, pitch, !!process.env.NOGUN, +(process.env.T || 0), lit]);
    await shot(pre + k);
    const r = await ev(() => { __G.test.render(1); const c = document.createElement('canvas'); c.width = 320; c.height = 180; const g = c.getContext('2d'); g.drawImage(document.querySelector('#view'), 0, 0, 320, 180); const d = g.getImageData(0, 0, 320, 180).data, L = [], f = v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; let s = 0, l = 0; for (let i = 0; i < d.length; i += 4) { const a = d[i] / 255, b = d[i + 1] / 255, e = d[i + 2] / 255, y = .2126 * a + .7152 * b + .0722 * e; L.push(y); s += y; l += .2126 * f(a) + .7152 * f(b) + .0722 * f(e); } L.sort((a, b) => a - b); const n = L.length; return [s / n, l / n, L[n * .05 | 0], L[n >> 1], L[n * .95 | 0]].map(v => +v.toFixed(3)); });
    all.push(r); console.log(k.padEnd(10), 'mean', r[0], 'lin', r[1], ' 5/50/95 %', r[2], r[3], r[4], await ev(() => __G.lighting.stats()));
  }
  console.log('AVERAGE', (all.reduce((a, r) => a + r[0], 0) / all.length).toFixed(3), 'lin', (all.reduce((a, r) => a + r[1], 0) / all.length).toFixed(3));
};
