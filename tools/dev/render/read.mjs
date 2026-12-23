// node tools/shot.mjs tools/dev/render/read.mjs [--q low]   can the player read enemies 10 to 30 m away on every path? Shots render_e_<name>; ONLY=a,b PRE=low_
// Prints distance, whether the line of sight is clear, and contrast: body brightness against its surroundings (display values, 0..1). Under .03 is hard to see.
const P = { aveS: [1, 0, 26, 0, [[4, 4], [-3, 8]]], aveW: [1, -9, 22, 0, [[-9, -4], [-7, 4]]], aveE: [1, 9, 10, 0, [[8, -14], [12, -8]]], aveN: [1, 2, -20, 0, [[0, -44], [-6, -40]]], arcS: [2, 4, -57, 0, [[4, -82], [2.6, -68]]], arcW: [2, -5, -60, 0, [[-5, -84], [-4, -74]]], arcN: [2, 1, -74, 0, [[2.6, -95], [-3, -90]]], plaS: [3, 0, -100, 0, [[-5, -115], [7, -124]]], plaW: [3, -14, -106, 0, [[-14, -134], [-12, -128]]], plaN: [3, 3, -118, 0, [[-4, -143], [6, -138]]], metS: [4, 0, -157, 0, [[-3, -181], [3, -176]]], metW: [4, -10, -158, 0, [[-10, -183], [-9, -174]]], pla: [5, -2, -197.5, 0, [[-1, -219], [1, -212]]] };
export default async ({ ev, shot }) => {
  const only = process.env.ONLY?.split(',') || Object.keys(P), pre = 'render_e_' + (process.env.PRE || '');
  for (const k of only) {
    const r = await ev(([st, x, z, yaw, en, kill]) => {
      const G = __G, T = G.test; T.start(st); T.step(.3); G.player.god = true; G.enemies.clear(); T.pose(x, 0, z, yaw, 0); for (const [ex, ez] of en) G.enemies.spawn({ pos: [ex, 0, ez], yaw: 0, mode: 'idle' }); T.step(.6); G.viewScene.visible = false;
      const c = document.createElement('canvas'), view = document.querySelector('#view'); const grab = () => { T.pose(x, 0, z, yaw, 0); T.render(3); c.width = view.width; c.height = view.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(view, 0, 0); return g.getImageData(0, 0, c.width, c.height).data; };
      const A = grab(), cam = G.camera, W = c.width, H = c.height, out = G.enemies.list.map(e => { const v = cam.position.clone().set(e.pos.x, 1.1, e.pos.z), d = v.distanceTo(cam.position), h = G.physics.raycast(cam.position, v.clone().sub(cam.position).normalize(), d - .5); v.project(cam); const top = cam.position.clone().set(e.pos.x, 1.75, e.pos.z).project(cam), bot = cam.position.clone().set(e.pos.x, .2, e.pos.z).project(cam); return { d, h: !!h, x: (v.x * .5 + .5) * W, y0: (.5 - top.y * .5) * H, y1: (.5 - bot.y * .5) * H }; });
      G.enemies.clear(); T.step(.02); const B = grab(), L = (D, i) => (D[i] * .21 + D[i + 1] * .72 + D[i + 2] * .07) / 255;
      const res = out.map(o => { const w = (o.y1 - o.y0) * .22; let a = 0, n = 0, s = 0; for (let y = o.y0 | 0; y < o.y1; y++) for (let px = o.x - w | 0; px < o.x + w; px++) { const i = (y * W + px) * 4; if (i < 0 || px < 0 || px >= W) continue; const q = Math.abs(L(A, i) - L(B, i)); if (q > .012) { a += q; s += L(A, i) - L(B, i); n++; } } return o.d.toFixed(1) + ' m ' + (o.h ? 'BLOCKED' : 'clear') + ' contrast ' + (a / (n || 1)).toFixed(3) + (s < 0 ? ' darker' : ' lighter') + ' px ' + n; });
      for (const [ex, ez] of en) G.enemies.spawn({ pos: [ex, 0, ez], yaw: 0, mode: 'idle' }); T.step(.6); T.pose(x, 0, z, yaw, 0); T.render(3); return res.join(' | '); }, P[k]);
    await shot(pre + k); console.log(k.padEnd(8), r);
  }
};
