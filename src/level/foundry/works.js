// The hall and the casting hall: what stands still in them. What moves is in moving.js.
import * as THREE from 'three'; import { BELTS, CROSS, PIT, PLATE, TRAIN, ALCOVES } from './layout.js';
const H = Math.PI / 2;
export const PORTALS = [[-23, 44], [-23, 30], [-23, 6], [-23, -6], [-23, -21], [-8.6, 46.6], [-8.6, 26], [-8.6, 17.4], [-8.6, 6], [-8.6, -20], [8.6, 44], [8.6, 31.6], [8.6, 17], [8.6, 6], [8.6, -4], [8.6, -20], [23, 47], [23, 26], [23, 17.4], [23, 7.4], [23, -8.4], [23, -20.6]];
export const RAIL = { y: 7, z0: -34, z1: 59 };
export function buildHall(K) {
  const { L } = K; K.zone = 'hall'; K.lamp = 'lampL'; const n = 15, len = 94.3 / n, s = len / 6.2, bay = i => 59.9 - (i + .5) * len;
  K.floor('hall', 'fhall', -33.4, 33.4, -34.4, 60.4);
  for (let i = 0; i < n; i++) { const z = bay(i); K.at('wall24', -33, 0, z, H, { s: [s, 1, 1] }); K.at(i === 13 ? 'wall24d' : 'wall24', 33, 0, z, -H, { s: [s, 1, 1] }); K.at('truss', 0, 20.1, z - len / 2); K.at('purlin', 0, 23.4, z, 0, { s: [1, 1, s] }); for (const x of [-22, -11, 11, 22]) K.at('purlin', x, 23.15 - Math.abs(x) * .03, z, 0, { s: [1, 1, s] });
    if (i !== 14) K.at('walk', -33, 6, z, H, { s: [s, 1, 1] }); if (i !== 13) { K.at('walk', 33, 6, z, -H, { s: [s, 1, 1] }); K.at('pipes6', 33, 3.05, z, -H, { s: [s, 1, 1] }); } K.at('pipes6', -33, 3.05, z, H, { s: [s, 1, 1] }); for (const x of [-26.6, 26.6]) K.at('duct', x, 17.9, z, 0, { s: [1, 1, len / 6] }); }
  K.box(0, 24.2, 13, 68, .4, 95.4, 'metal', { tint: '#5a5550', faces: 'y' });
  // the two ends
  for (const b of L.boxes) { if (b.kind === 'hallWall' && b.hx > b.hz) { K.skin(b, 'brick', { tint: '#7d7068', faces: b.part ? 'yZz' : 'xXZz' }); } if (b.kind === 'hallFront') K.skin(b, 'brick', { tint: '#7d7068', faces: b.part ? 'yz' : 'xXz' }); }
  for (const [x, w] of [[0, 26], [28, 10]]) for (const e of [1, -1]) { K.box(x, 9.35, -34.4 + e * .5, w + 1.2, .7, .22, 'paint', { tint: '#3d4a44' }); K.box(x, 9.0, -34.4 + e * .52, w + .6, .06, .3, 'metal', { tint: '#8f8f8c' }); } for (const x of [-13.3, 13.3, 22.7, 33.2]) K.box(x, 4.5, -34.4, .6, 9, 1.1, 'metal', { tint: '#4a4d4c' });
  K.box(0, 32, -34.6, 69, 16, .6, 'brick', { tint: '#6d625a', faces: 'z' }); K.box(0, 6.4, 59.75, 9.4, .8, .3, 'paint', { tint: '#3d4a44' }); for (const x of [-4.35, 4.35]) K.box(x, 3, 59.8, .7, 6, .3, 'metal', { tint: '#4a4d4c' });
  K.sign('days', 0, 12.6, -33.92, 0, 9); K.sign('safety', 0, 10.8, 59.88, Math.PI, 8); K.sign('bay2', 28, 11, -33.92, 0, 6);
  for (const x of [-15.8, 15.8]) for (const z of [48, 28, 4, -6, -24]) K.at('pier', x, 0, z); for (const x of [-14.8, 14.8]) for (let z = 57; z > -34; z -= 6) K.at('runway', x, 14.88, z);
  { const z = 33.4; K.at('crane', 0, 16.4, z, 0, { s: [14.8 / 15, 1, 1] }); K.at('trolley', 5.2, 16.3, z); K.at('ladle1', 5.2, 11.6, z, .3); for (const x of [-.5, .5]) K.pipe([[5.2 + x, 18.6, z], [5.2 + x * .3, 13.9, z]], .035, 'metal', '#9a9da0', 5, 1); }
  // the line
  for (const b of L.boxes) { if (b.kind !== 'belt' || b.x > 60) continue; const l = b.hz * 2, k = Math.max(1, Math.round((l - 2.4) / 3)), m = (l - 2.4) / k; for (let i = 0; i < k; i++) K.at('belt', b.x, 0, b.z + b.hz - 1.2 - (i + .5) * m, 0, { s: [1, 1, m / 3] }); K.at('beltend', b.x, 0, b.z + b.hz - .6); K.at('beltend', b.x, 0, b.z - b.hz + .6, Math.PI); }
  for (const [x, z] of PORTALS) K.at('portal', x, 0, z);
  K.at('press', -23, 0, 22.6); K.at('pressb', 8.6, 0, 24.6); K.at('pressb', -8.6, 0, -2); K.at('tundish', 23, 0, -1.6);
  for (const x of BELTS) for (const z of CROSS) { for (const e of [1, -1]) { K.box(x + e * .55, 4.62, z, .10, .16, 9.4, 'metal', { tint: '#5a5f5c' }); for (const d of [3.9, -3.9]) K.box(x + e * 1.72, 2.86, z + d, .14, 3.7, .14, 'paint', { tint: '#c9971f' }); } for (const d of [3.9, -3.9]) K.box(x, 4.78, z + d, 3.6, .18, .18, 'paint', { tint: '#c9971f' }); }
  let q = 0; for (const b of L.boxes) { if (b.x > 60 || b.z > 60 || b.z < -34) continue; if (b.kind === 'bins') K.at('bins', b.x, 0, b.z, b.yaw + (q++ % 2 ? Math.PI : 0)); if (b.kind === 'cabinet') { K.at('cabinet', b.x, 0, b.z); for (const d of [-.8, 0, .9]) K.pipe([[b.x, 4.9, b.z + d], [b.x, 5.6, b.z + d], [b.x + Math.sign(b.x) * 1.6, 5.75, b.z + d * 1.4]], .05, 'metal', '#8a8d8c', 6); } }
  K.at('hatch', -30.4, 0, 52.4, 0); K.at('ladderup', -32.75, 0, -28.4, H);
  // paint on the floor
  const Y = '#c9971f', WH = '#b8b4a6', cuts = [[53, 37.7], [34.3, 13.7], [10.3, -12.3], [-15.7, -27]]; for (const x of BELTS) for (const e of [1, -1]) for (const [a, b] of cuts) K.stripe(x + e * 2.05 - .06, x + e * 2.05 + .06, b - .2, a + .2, Y);
  for (const e of [1, -1]) { K.stripe(e * 3.1 - .06, e * 3.1 + .06, -33, 57, WH); K.stripe(e * 28.2 - .05, e * 28.2 + .05, -30, 52, WH); } for (const z of CROSS) for (let x = -26.2; x < 26.3; x += .9) if (Math.abs(Math.abs(x) - 15.8) > .9) K.stripe(x, x + .45, z - 1.35, z + 1.35, WH);
  for (const [x, z, w, d] of [[-23, 22.6, 7, 7.2], [8.6, 24.6, 6.6, 6.8], [-8.6, -2, 6.6, 6.8], [23, -1.6, 7.6, 8]]) for (const e of [1, -1]) { K.stripe(x - w / 2, x + w / 2, z + e * d / 2 - .1, z + e * d / 2 + .1, Y); K.stripe(x + e * w / 2 - .1, x + e * w / 2 + .1, z - d / 2, z + d / 2, Y); }
  for (const [k, x, z] of [['n1', 0, 50], ['n2', 0, 19], ['n3', 0, -6]]) K.sign(k, x, .009, z, 0, 1.9, { flat: true, tint: '#c9b890' }); K.sign('hot', 19, .009, -6.4, 0, 2.6, { flat: true }); K.sign('bay2', 26.5, .009, -29, 0, 3.2, { flat: true, tint: '#c9b890' });
  // the rail overhead: finished ones hang from it by the shoulders (husks.js)
  for (let z = 57; z > -35; z -= 6) K.at('ohrail', 0, RAIL.y, z); for (let z = 54; z > -34; z -= 12) { K.box(0, 14.0, z, 1.4, .1, .12, 'metal', { tint: '#4a4d4c' }); for (const x of [-.6, .6]) K.box(x, 17.1, z, .05, 6.1, .05, 'metal', { tint: '#4a4d4c' }); }
  for (const l of L.lights) if (l.zone === 'hall' && l.type === 'bay') K.box(l.p[0], (l.p[1] + 1 + 20.1) / 2, l.p[2], .035, 19.1 - l.p[1], .035, 'metal', { tint: '#3a3d3c' });
  for (const [x, z, y] of [[-31.6, 36, .1], [31.8, 27, .2], [-31.8, 14, 0], [31.7, 20, 1.2], [-31.6, -10, .4]]) { K.at('keg', x, 0, z, y); K.at('keg', x + .1, 0, z + .75, y + 1); }
}
export function buildCast(K) {
  const { L } = K; K.zone = 'cast'; K.lamp = 'lampL'; const n = 11, len = 65.9 / n, s = len / 6.2, bay = i => -34.6 - (i + .5) * len;
  K.floor('cast', 'fcast', -34, 34, -101, -34.4, [[PIT.x0, PIT.x1, PIT.z0, PIT.z1], [PLATE.x0, PLATE.x1, PLATE.z0, PLATE.z1]]);
  for (let i = 0; i < n; i++) { const z = bay(i); K.at('wall40', -34, 0, z, H, { s: [s, 1, 1] }); K.at('wall40', 34, 0, z, -H, { s: [s, 1, 1] }); K.at('truss', 0, 36, z - len / 2); for (const x of [-24, -8, 8, 24]) K.at('purlin', x, 39.2 - Math.abs(x) * .03, z, 0, { s: [1, 1, s] }); for (const [x, e] of [[-34, 1], [34, -1]]) { K.at('walk', x, 8.4, z, e * H, { s: [s, 1, 1] }); K.at('pipes6', x, 5.4, z, e * H, { s: [s, 1, 1] }); } }
  K.box(0, 40.2, -67.6, 69, .4, 68, 'metal', { tint: '#4a4642', faces: 'y' });
  for (const b of L.boxes) if (b.kind === 'castWall' && b.hx > b.hz) K.skin(b, 'brick', { tint: '#7d7068', faces: b.part ? 'yZ' : 'xXZ' }); for (let i = 0; i < 9; i++) K.at('wall40', -31 + i * 6.2, 0, -100.42, 0); // the north end
  for (const x of [23.7, 33.3]) K.box(x, 3.7, -100.5, .7, 7.4, .5, 'metal', { tint: '#4a4d4c' }); K.box(28.5, 7.7, -100.3, 10.4, .7, .5, 'paint', { tint: '#3d4a44' }); K.sign('bay2', 28.5, 9.6, -100.35, 0, 5);
  for (const z of [-42, -54, -66, -78, -90]) K.at('arch', 21.6, 0, z); for (const x of [-31.7, 20.7]) for (let z = -38; z > -101; z -= 6) K.at('runway', x, 21.08, z); for (let z = -38; z > -101; z -= 6) K.box(-32.8, 20.6, z, 2.2, .9, .5, 'paint', { tint: '#3d4a44' });
  // round the pit and the tank
  K.at('pit', 0, 0, (PIT.z0 + PIT.z1) / 2); { const cx = (PLATE.x0 + PLATE.x1) / 2, cz = (PLATE.z0 + PLATE.z1) / 2; for (const [x, z, sx, sz] of [[cx, PLATE.z0 - .15, 22.6, .3], [cx, PLATE.z1 + .15, 22.6, .3], [PLATE.x0 - .15, cz, .3, 16], [PLATE.x1 + .15, cz, .3, 16]]) K.box(x, -.05, z, sx, .12, sz, 'metal', { tint: '#4a4d4c' }); for (const e of [1, -1]) { K.box(cx, -3.5, cz + e * 8.1, 22.4, 7, .2, 'concrete', { tint: '#8f8a80' }); K.box(cx + e * 11.1, -3.5, cz, .2, 7, 16, 'concrete', { tint: '#8f8a80' }); } }
  K.sign('pit', 0, .02, -42.6, 0, 9, { flat: true, tint: '#c9b890' }); K.sign('pit', 0, .02, -67.4, Math.PI, 9, { flat: true, tint: '#c9b890' });
  let q = 0; for (const b of L.boxes) { if (b.x > 60 || b.z > -34.4) continue; if (b.kind === 'ingots') K.at(q++ % 3 === 1 ? 'ingoth' : 'ingots', b.x, 0, b.z, b.yaw); if (b.kind === 'coil') K.at('coil', b.x, 0, b.z); if (b.kind === 'alcove') K.at('alcove', b.x, 0, b.z); if (b.kind === 'mold') K.at('mold', b.x, 0, b.z); }
  // a delivery beside the line: the next one's legs
  for (const [n, x, y, z, yaw, roll] of [['gshin', 25.0, .52, -43.7, .03, .4], ['gthigh', 25.2, .55, -42.2, -.05, 2.2], ['gshin', 24.9, .52, -40.7, .06, 4.1], ['gthigh', 25.1, 1.42, -43.0, .10, 1.1], ['gshin', 25.0, 1.40, -41.4, -.08, 5.2]]) K.mat(n, new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(0, yaw, -H)).multiply(new THREE.Matrix4().makeRotationY(roll)).setPosition(x, y, z), x, z, { skip: ['lamp'] }); K.at('gfoot', 30.2, .74, -40.6, .6); K.at('gfoot', 30.1, .74, -43.6, 2.4);
  // over every alcove a box for its shutter, and the number of the hole
  ALCOVES.left.forEach(([x, z], i) => { K.box(-29.05, 4.95, z, .7, .8, 5.0, 'paint', { tint: '#4a5650' }); K.sign('n' + (i + 1), -28.68, 5.0, z, H, .55); K.box(-31.4, 4.7, z, 5.2, .2, 4.4, 'concrete', { tint: '#8f8a80' }); }); ALCOVES.right.forEach(([x, z]) => K.box(17.8, 3.25, z, .6, .5, 4.6, 'paint', { tint: '#4a5650' }));
  // bay two
  for (let z = -31; z > -102; z -= 6) K.at('track', TRAIN.x, .002, z); K.stripe(24.9, 25.05, -100, -36, '#c9971f'); K.stripe(32.1, 32.25, -100, -36, '#c9971f'); K.sign('ladle', -2, .02, -75.6, 0, 6, { flat: true, tint: '#c9b890' });
  for (const l of L.lights) if (l.zone === 'cast' && l.type === 'bay') K.box(l.p[0], (l.p[1] + 37) / 2, l.p[2], .04, 35 - l.p[1], .04, 'metal', { tint: '#3a3d3c' });
}
