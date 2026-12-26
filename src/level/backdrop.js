// Beyond the fronts: burning towers, the raised road and the side streets with their marching columns, aircraft. The avenue and the plaza are never drawn together, so each has its own set.
import * as THREE from 'three';
import { mat4, finish } from './build.js';
import { createColumns, createAir } from './life.js';
const HP = Math.PI / 2, PI = Math.PI;
export function createBackdrop({ S, K, M, T, zones, fires, rand, lo }) {
  const put = (n, x, z, yaw, c, win, y = 0, s = 1, sy = s) => S.put(K[n], mat4(x, y, z, yaw, s, sy, s), c, { win }), air = { ave: { fires: [], smoke: [], beams: [], embers: [] }, plz: { fires: [], smoke: [], beams: [], embers: [] } };
  const burn = (a, x, y, z, w, h, sm = 1) => { for (const [i, j, k, q] of w > 7 ? [[-.32, -.1, .62, .7], [.05, 0, .8, .9], [.36, -.16, .5, .6], [-.08, -.42, .55, .5]] : [[0, 0, 1, 1]]) a.fires.push({ p: [x + i * w, y + j * h, z + i], w: w * k, h: h * q * .62, k: .6 }); if (sm) a.smoke.push({ p: [x, y + h * .25, z - 1], w: w * 1.1, h: h * 7 * sm, lean: h * 2.2 * sm, k: .8 }); };
  // ---- seen from the avenue (looking north, z 28 to -46)
  const A = air.ave, c = 'back_ave';
  put('tw_stump', -40, -64, .5, c, [1, .1, .7], 0, 1.15); burn(A, -40, 78, -58, 17, 22, 1.6); burn(A, -34, 50, -53, 9, 13, 0);
  put('tw_b', 34, -118, -.3, c, [1, .46, .25]); burn(A, 32, 92, -108, 13, 20, 1.3); put('tw_a', -14, -178, .2, c, [1, .12, .5], 0, 1.25); burn(A, -8, 82, -166, 20, 30, 1.7); burn(A, -14, 133, -170, 22, 26, .9);
  put('tw_c', 68, -84, -.7, c, [.9, .14, .4]); burn(A, 66, 60, -74, 15, 18, 1.4); put('tw_b', -84, -112, .7, c, [.5, .2, .2], 0, .9); put('tw_c', 16, -214, 0, c, [1, .1, .5], 0, 1.5); burn(A, 20, 96, -202, 30, 34, 1.6);
  if (!lo) { put('tw_c', 40, 96, PI, c, [.7, .14, .4]); burn(A, 38, 74, 88, 14, 18, 1.3); put('tw_b', -32, 104, PI, c, [.4, .16, .3]); }
  for (let i = -3; i <= 3; i++) S.put(K.via, mat4(i * 30, 27, -78, 0), c);
  A.fires.push({ p: [.7, 2.9, -12.9], w: 2.6, h: 3.2, k: .8 }, { p: [.6, 5.6, -10.6], w: 2.2, h: 2.8, k: .8 }, { p: [.6, 4.2, -9.4], w: 1.5, h: 1.8, k: .7 }); A.smoke.push({ p: [.8, 6.5, -11.4], w: 5, h: 20, lean: 5, k: .5 }); // the open end of the fallen tower
  // side streets: houses at the far end, the road they cross
  for (const [s, z] of [[-1, -1], [1, -28]]) { put('tw_d', s * 74, z, -s * HP, c, [.7, .3, .3]); put('tw_d', s * 74, z + 27, -s * HP, c, [.3, .3, .3]); put('tw_d', s * 74, z - 27, -s * HP, c, [.5, .3, .3]); burn(A, s * 66, 17, z + 5, 8, 11, 1.6);
    const g = new THREE.PlaneGeometry(50, 60).rotateX(-HP).translate(s * 43.2, -.02, z), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / 2.4, -p.getZ(i) / 2.4); const o = finish(new THREE.Mesh(g, M.road), 'back_side_road', c, 'road'); o.castShadow = false; zones.avenue.add(o); A.embers.push({ p: [s * 40, 1, z], r: 9, h: 16, n: 26 }); }
  const cols = [{ p: [-36, 0, -1], yaw: 0, len: 58, rows: lo ? 15 : 24, files: lo ? 3 : 5, gap: 1.6, scale: 1.12 }, { p: [36, 0, -28], yaw: PI, len: 58, rows: lo ? 15 : 24, files: lo ? 3 : 5, gap: 1.6, scale: 1.12 }, { p: [-6, 27, -75.6], yaw: HP, len: 170, rows: lo ? 24 : 60, files: 2, gap: 2.6, scale: 1.75, speed: 1.5 }];
  A.beams.push({ p: [-60, 4, -120], len: 190, w: 34, yaw: .5, tilt: 1.05, sweep: .35 }, { p: [48, 4, -150], len: 210, w: 36, yaw: -.6, tilt: 1.0, sweep: .4 }, { p: [0, 28, -80], len: 120, w: 20, yaw: .2, tilt: .9, sweep: .6, red: 1 });
  A.embers.push({ p: [0, 2, -40], r: 16, h: 34, n: lo ? 40 : 90, size: .12 }, { p: [0, 2, 0], r: 16, h: 26, n: lo ? 30 : 70, size: .07 });
  // ---- seen from the plaza (round view, z -98 to -146)
  const B = air.plz, d = 'back_plaza';
  put('tw_a', 10, -196, -.1, d, [1, .40, .4]); burn(B, 14, 66, -186, 17, 24, 1.8); burn(B, 8, 106, -190, 18, 22, 1); put('tw_b', -28, -214, .2, d, [1, .16, .3]); burn(B, -28, 96, -203, 13, 20, 1.2); put('tw_c', 50, -206, -.4, d, [.9, .14, .4], 0, 1.3); burn(B, 46, 82, -194, 18, 22, 1.5); put('tw_c', -72, -180, .8, d, [.5, .16, .4]); 
  put('tw_stump', -38, -52, PI - .5, d, [1, .1, .7], 0, 1.15); burn(B, -36, 78, -60, 17, 22, 1.6); put('tw_b', 22, -42, PI, d, [.8, .14, .3]); burn(B, 22, 92, -52, 13, 20, 1.3); put('tw_a', 58, -70, PI + .8, d, [1, .1, .5]); burn(B, 52, 70, -78, 16, 22, 1.4); if (!lo) { put('tw_c', 60, -122, -HP, d, [.6, .14, .4], 0, 1.2); put('tw_a', -62, -128, HP, d, [.7, .12, .5]); burn(B, -52, 76, -126, 17, 24, 1.5); }
  for (let i = -3; i <= 3; i++) S.put(K.via, mat4(i * 30, 19, -172, 0), d); const colsP = [{ p: [0, 19, -169.8], yaw: -HP, len: 170, rows: lo ? 28 : 70, files: 2, gap: 2.3, scale: 1.5, speed: 1.4 }];
  B.beams.push({ p: [40, 4, -190], len: 190, w: 32, yaw: .4, tilt: 1.1, sweep: .4 }, { p: [-50, 4, -180], len: 190, w: 34, yaw: -.4, tilt: 1.0, sweep: .4 }, { p: [0, 20, -176], len: 110, w: 18, yaw: .1, tilt: .9, sweep: .6, red: 1 }); B.embers.push({ p: [0, 2, -122], r: 20, h: 32, n: lo ? 50 : 120, size: .09 });
  // ---- fires in the torn bays of the fronts
  for (const f of fires) { const a = f.p[2] > -60 ? A : B, w = f.s * 2.1; a.fires.push({ p: [f.p[0], f.p[1] - .2, f.p[2]], w, h: f.s * 2.0, k: .8 }); if (rand() < .6) a.smoke.push({ p: [f.p[0] + f.n[0] * .7, f.p[1] + 2.2, f.p[2] + f.n[1] * .7], w: 3.8, h: 17 + rand() * 8, lean: 4, k: .5 }); }
  zones.avenue.add(createColumns(cols, 'back_march'), ...createAir(T, A, 'back_air', rand)); zones.plaza.add(createColumns(colsP, 'back_plaza_march'), ...createAir(T, B, 'back_plaza_air', rand));
  // ---- aircraft: slow, on long ovals
  const fly = [[zones.avenue, -10, 62, -70, 66, 40, 0], [zones.avenue, 24, 84, -60, 90, 60, 2.6], [zones.plaza, 0, 50, -140, 60, 46, 1], [zones.plaza, 10, 72, -150, 90, 60, 4]].map(([z, x, y, zz, a, b, ph]) => { const g = new THREE.Group(); g.name = 'back_flyer'; for (const k in K.flyer) g.add(finish(new THREE.Mesh(K.flyer[k], M[k]), 'back_flyer_' + k, 'back', k)); g.matrixAutoUpdate = true; z.add(g); return { g, x, y, z: zz, a, b, ph }; });
  let t = 0; return { update(dt) { t += dt; for (const f of fly) { const w = t * .045 + f.ph, s = Math.sin(w), e = Math.cos(w); f.g.position.set(f.x + e * f.a, f.y + Math.sin(w * 3.1) * 3, f.z + s * f.b); f.g.rotation.set(.06, Math.atan2(-s * f.a, e * f.b), .12); } } };
}
