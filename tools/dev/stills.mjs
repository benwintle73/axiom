// The same camera spots every time, to compare two versions.  OUT=dir CH=1 [ONLY=name] node tools/shot.mjs tools/dev/stills.mjs --chapter 1 --q high --w 1600 --h 900
import fs from 'fs'; const E = process.env, OUT = E.OUT || 'shots/stills';
const V = { 1: { avenue: [-3, 0, 24, 5, -4], road: [1, 0, 6, 25, -28], wall: [-7.5, 0, -8, 60, -6], arcade: [0, 0, -57, 0, -6], plaza: [0, 0, -101, 0, -4], paving: [3, 0, -112, -30, -30] } };
export default async ({ ev, page }) => {
  fs.mkdirSync(OUT, { recursive: true }); await ev(() => { __G.test.start(0); __G.player.frozen = true; __G.enemies.list.forEach(e => { e.alive = false; if (e.group) e.group.visible = false; }); });
  for (const [n, p] of Object.entries(V[+(E.CH || 1)])) { if (E.ONLY && !E.ONLY.split(',').includes(n)) continue; const t = Date.now();
    const u = await ev(([x, y, z, yaw, pit]) => { const r = Math.PI / 180; __G.test.pose(x, y, z, yaw * r, pit * r); __G.test.step(.6); __G.test.pose(x, y, z, yaw * r, pit * r); __G.test.render(3); return document.querySelector('#view').toDataURL('image/jpeg', .93); }, p);
    fs.writeFileSync(`${OUT}/${n}.jpg`, Buffer.from(u.split(',')[1], 'base64')); console.log(n, Date.now() - t, 'ms'); }
};
