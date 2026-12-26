// People behind the windows. A few bays of a street get a real room behind real glass: a lamp or a torch, curtains, and somebody who is afraid of you, and more afraid of the machines.
// Everything here is a plain mesh that is moved, shown or hidden, so the browser and Unreal draw the same thing. The bodies are flip books (tools/people/homes_bake.mjs).
import * as THREE from 'three';
import { isLight } from './build.js';
const { clamp, lerp } = THREE.MathUtils, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), ss = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); }, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), rr = (a, b) => a + (b - a) * Math.random();
const DEEP = 1.0, STAND = .52, CLOTH = .13, LOOK = 0, DUCK = [1, 8], WALK = [8, 16], v = V(), u = V();
const unzip = async b => { const h = new Uint8Array(b, 0, 2); return h[0] === 0x1f && h[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; };
// ---- the flip books. Light is painted on: a lamp behind and above, the cold street in front
const TONE = { woman: [.92, .80, .78], man: [.72, .78, .88], old: [.86, .84, .78], child: [.55, .78, 1.05] };
export async function people(G) {
  const raw = await unzip(await (await fetch(G.assetBase + 'models/homes.bin')).arrayBuffer()), u8 = new Uint8Array(raw), hl = new DataView(raw).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(u8.subarray(4, 4 + hl))), b0 = 4 + hl, out = {};
  const back = (o, n, k, sum) => { const L = n * k; for (let c = 0; c < k; c++) { let x = 0; for (let i = 0; i < n; i++) { const q = b0 + o + c * n + i, z = u8[q] | u8[q + L] << 8; x = (x + ((z >>> 1) ^ -(z & 1))) << 16 >> 16; sum[i * k + c] += x; } } return sum; };
  for (const p of head.people) {
    const ix = new Uint16Array(back(p.idx, p.ni, 1, new Int32Array(p.ni))), acc = new Int32Array(p.nv * 3), t = TONE[p.name], alb = Array.from({ length: p.nv * 3 }, (_, i) => ((u8[b0 + p.col + i] / 255) ** 2.2 * .75 + .05) * t[i % 3]);
    p.geo = p.frames.map(o => { back(o, p.nv, 3, acc); const g = new THREE.BufferGeometry(), pos = new Float32Array(p.nv * 3); for (let i = 0; i < pos.length; i++) pos[i] = acc[i] * head.q; g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(new THREE.BufferAttribute(ix, 1)); g.computeVertexNormals(); const n = g.attributes.normal, c = new Float32Array(p.nv * 3);
      for (let i = 0; i < p.nv; i++) { const x = n.getX(i), y = n.getY(i), z = n.getZ(i), lamp = Math.max(0, x * .34 + y * .52 + z * .78) ** 1.2, sky = Math.max(0, -z * .8 + y * .3); for (let k = 0; k < 3; k++) c[i * 3 + k] = alb[i * 3 + k] * (lamp * [.80, .68, .54][k] + sky * [.07, .085, .13][k] + [.07, .055, .045][k]); }
      g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.boundingSphere = new THREE.Sphere(V(0, .9, 0), 1.3); return g; });
    out[p.name] = p;
  }
  return out;
}
// a hanging: 1 wide, 1 high, from its rail at the top left. The lamp behind shows through where the cloth is single
function cloth() {
  const nx = 26, ny = 5, P = [], C = [], I = []; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const x = i / nx, y = j / ny, f = Math.sin(x * 44) * .5 + Math.sin(x * 23 + 1) * .3; P.push(x + Math.sin(y * 3 + x * 9) * .006 * y, -y, f * (.030 + .018 * y)); const k = (.55 + .45 * f) * (1.12 - .5 * y) + .12; C.push(.128 * k, .092 * k, .060 * k); }
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + nx + 1; I.push(a, b, a + 1, b, b + 1, a + 1); } return geo(P, C, I);
}
const geo = (P, C, I) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere(); return g; };
function pool() { const P = [0, 0, 0], C = [1, .95, .82], I = [], n = 28, R = [[.22, .62], [.42, .20], [.62, .10], [1, 0]]; R.forEach(([r, k], j) => { for (let i = 0; i < n; i++) { const a = i / n * 6.2832; P.push(Math.cos(a) * r, Math.sin(a) * r, 0); C.push(k, k * .93, k * .78); const m = (i + 1) % n, o = 1 + j * n; if (!j) I.push(0, o + i, o + m); else I.push(o - n + i, o + i, o + m, o - n + i, o + m, o - n + m); } }); return geo(P, C, I); }
// the space between the glass and the picture of the room behind it: floor, ceiling, two sides
function shell(w, h, lit) { const P = [], C = [], I = [], q = (a, b, c, d, k0, k1) => { const o = P.length / 3; P.push(...a, ...b, ...c, ...d); for (const k of [k0, k0, k1, k1]) C.push(k * 1.0, k * .74, k * .46); I.push(o, o + 1, o + 2, o, o + 2, o + 3); }, x = w / 2, f = lit ? .16 : .004, n = lit ? .045 : .002; q([-x, 0, -DEEP], [-x, h, -DEEP], [-x, h, 0], [-x, 0, 0], f, n); q([x, 0, -DEEP], [x, h, -DEEP], [x, h, 0], [x, 0, 0], f, n); q([-x, h, -DEEP], [x, h, -DEEP], [x, h, 0], [-x, h, 0], f * 1.3, n); q([-x, 0, -DEEP], [x, 0, -DEEP], [x, 0, 0], [-x, 0, 0], f * .6, n * .6); return geo(P, C, I); }
// list: [{ at: Matrix4 at the middle of the sill, no scale, looking to +z; w, h, floor (how far the floor is under the sill), kind, who, zone, room (which of the painted rooms) }]
// once: the id of a household that comes downstairs to meet you: that window closes one time and stays closed. rooms: a picture of rooms, 4 by 2, for the wall at the back when the building has none
export async function createHomes(G, list, rooms = null) {
  if (isLight(G) || !list.length) return null; // phones keep the painted windows
  const cast = await people(G), root = new THREE.Group(); root.name = 'homes'; G.scene.add(root); const lit = name => { const m = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }); m.name = name; return m; }, SKIN = lit('home_man_light'), FABRIC = ['#ffe6c4', '#d9b9a6', '#b9c6c4', '#cfa58c'].map(c => { const m = lit('home_cloth_light'); m.color.set(c); return m; }), WALL = lit('home_wall_light'), DARK = new THREE.MeshBasicMaterial({ color: 0x030406 }); DARK.name = 'home_dark_light'; const BEAM = new THREE.MeshBasicMaterial({ vertexColors: true, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, side: THREE.DoubleSide }); BEAM.name = 'home_torch_light';
  const CG = cloth(), PG = pool(), QG = new THREE.PlaneGeometry(1, 1), mesh = (g, m, p) => { const o = new THREE.Mesh(g, m); o.name = m.name; o.castShadow = o.receiveShadow = false; p.add(o); return o; }, actors = {};
  const actor = n => actors[n] ||= (() => { const p = cast[n], g = new THREE.Group(); root.add(g); const mat = SKIN.clone(); mat.name = SKIN.name; return { p, g, mat, f: p.geo.map(q => { const o = mesh(q, mat, g); o.visible = false; return o; }), at: -1, own: null }; })(), show = (a, i) => { if (a.at === i) return; if (a.at >= 0) a.f[a.at].visible = false; if (i >= 0) a.f[i].visible = true; a.at = i; };
  const DAY = rooms ? 2.6 : 1; if (rooms) { WALL.color.setScalar(DAY); for (const m of FABRIC) m.color.multiplyScalar(DAY); } // a lamp that is seen in the morning
  let BACK = null; const homes = list.map((h, i) => {
    const g = new THREE.Group(); g.name = 'home' + i; g.matrixAutoUpdate = false; g.matrix.copy(h.at); root.add(g); g.updateMatrixWorld(true); const lamp = h.kind !== 'torch', o = { ...h, g, i, lamp, on: true, shut: lamp ? .45 : 0, want: lamp ? .3 : 0, seen: 0, scare: 0, t: rr(0, 9), st: 'calm', duck: 0, x: rr(-.2, .2), dir: 1, wait: rr(1, 3), ph: 0, sweep: V(), out: V(0, 0, 1).transformDirection(h.at), mid: V(0, h.h * .5, 0).applyMatrix4(h.at), yaw: Math.atan2(h.at.elements[8], h.at.elements[10]) };
    mesh(shell(h.w, h.h, lamp), WALL, g); o.dark = mesh(QG, DARK, g); o.dark.position.set(0, h.h / 2, -.045); o.dark.scale.set(h.w, h.h, 1); o.dark.visible = false;
    if (lamp) { o.cl = mesh(CG, FABRIC[h.cloth || 0], g); o.cr = mesh(CG, FABRIC[h.cloth || 0], g); o.cl.position.set(-h.w / 2, h.h, -CLOTH); o.cr.position.set(h.w / 2, h.h, -CLOTH); o.cr.rotation.y = Math.PI; } else { o.spot = mesh(PG, BEAM, g); o.spot.position.z = -DEEP + .02; o.lens = mesh(PG, BEAM, g); o.lens.position.z = -STAND + .24; }
    if (rooms) { const t = h.room % 8, q = new THREE.PlaneGeometry(h.w, h.h); const U = q.attributes.uv; for (let k = 0; k < 4; k++) U.setXY(k, (t % 4 + .08 + U.getX(k) * .84) / 4, (1 - Math.floor(t / 4) + .22 + U.getY(k) * .7) / 2); BACK ||= Object.assign(new THREE.MeshBasicMaterial({ map: rooms, color: new THREE.Color(4.6, 2.6, 1.1) }), { name: 'home_room_light' }); const m = mesh(q, BACK, g); m.position.set(0, h.h / 2, -DEEP); }
    return o;
  });
  for (const h of homes) actor(h.who); // everybody is there from the start: Unreal is told once, at the beginning, what there is to move
  const E = G.events; let loud = 0; E.on('weapon:fire', () => { loud = 6; }); E.on('sky:blast', () => { loud = Math.max(loud, 1.5); });
  const close = o => { if (o.st === 'shut') return; o.st = 'shut'; o.t2 = 0; o.wait = rr(10, 17); E.emit('home:shut', { pos: o.mid, torch: !o.lamp, who: o.who }); };
  function step(o, dt, P, C, F) {
    const d = v.subVectors(o.mid, C).length(), near = d < 46; let bot = 1e9; if (near) for (const e of G.enemies.list) if (e.alive && e.pos) bot = Math.min(bot, Math.hypot(e.pos.x - o.mid.x, e.pos.z - o.mid.z)); o.near = near; o.d = d;
    if (o.radio && d < 24 && (o.rt = (o.rt ?? 3) - dt) < 0) { o.rt = rr(11, 15); o.rn = (o.rn || 0) % 2 + 1; if (!(loud > 0)) E.emit('home:say', { pos: o.mid, line: 'radio' + o.rn }); } // somebody has the emergency channel on, low
    if (o.once) { const H = G.mission?.home?.[o.once], up = !H || H.state < 2; if (up !== o.up) { o.up = up; if (up) { o.left = false; o.st = 'calm'; o.want = .3; } } if (!up || d < 11) o.left = true; }
    if (!near) { if (o.a?.own === o) { show(o.a, -1); o.a.own = null; } o.a = null; return; }
    const a = actor(o.who); if (a.own !== o) { if (a.own && a.own.d < d) { o.a = null; } else { if (a.own) a.own.a = null; a.own = o; o.a = a; } } // one body, one window: the nearest has it
    v.divideScalar(d || 1); const front = v.dot(o.out) < -.12, look = front && F.dot(v) > (d < 14 ? .978 : .990), fear = loud > 0 && d < 40 || !o.once && bot < (o.lamp ? 13 : 17); /* the ones waiting for you stay, whatever stands under the window */ o.seen = look ? o.seen + dt : Math.max(0, o.seen - dt * .6); o.t += dt; const kid = o.who === 'child';
    const W = o.w / 2 - .34, ez = -STAND; let x = o.x, z = ez, yaw = 0, frame = LOOK, there = true;
    if (o.kind === 'torch') { // going through a dark room with a torch. It goes out when something walks below
      if (fear && o.on) { o.on = false; o.wait = rr(7, 12); E.emit('home:shut', { pos: o.mid, torch: true, who: o.who }); } if (!o.on) { if (!fear) o.wait -= dt; if (o.wait < 0) { o.on = true; o.wait = rr(3, 6); } }
      const s = Math.sin(o.t * .31) * .7 + Math.sin(o.t * .83) * .3, up = Math.sin(o.t * .53 + 1) * .5 + Math.sin(o.t * 1.21) * .2, flick = o.on && !(o.on && o.wait > 0 && (o.wait -= dt) > 2.6 && Math.sin(o.t * 47) > 0); x = clamp(s * W * .9, -W, W); yaw = s > 0 ? -1.9 : 1.9; frame = WALK[0] + (Math.floor(o.t * 5) & 7); yaw = Math.cos(o.t * .31) > 0 ? -1.35 : 1.35;
      o.spot.visible = !!flick; o.lens.visible = !!flick; o.spot.position.x = clamp(x + Math.sin(o.t * .9) * .7, -o.w / 2 + .5, o.w / 2 - .5); o.spot.position.y = clamp(o.h * .5 + up * .8, .7, o.h - .7); o.spot.scale.setScalar(.62 + up * .10); o.lens.position.x = x - Math.sin(yaw) * .3; o.lens.position.y = 1.02 - o.floor; o.lens.scale.setScalar(.10); there = o.on;
    } else {
      if (o.kind === 'pace') { // cannot sit still
        if (o.wait > 0) { o.wait -= dt; yaw = o.face ?? 0; frame = LOOK; if (o.wait <= 0) { o.dir = -o.dir; o.ph = 0; } } else { const sp = cast[o.who].sp * .72; o.x += o.dir * sp * dt; o.ph += dt * sp / 1.15; frame = WALK[0] + (Math.floor(o.ph * 8) & 7); yaw = o.dir > 0 ? -Math.PI / 2 : Math.PI / 2; if (o.x * o.dir > W) { o.x = W * o.dir; o.wait = rr(1.4, 4.5); o.face = rr(-.3, .3) + (Math.random() < .5 ? Math.PI : 0); } } x = o.x;
      } else { u.set(C.x, 0, C.z).applyMatrix4(o.inv ||= o.at.clone().invert()); const ty = clamp(Math.atan2(-(u.x - o.x), Math.max(1, u.z)), -.7, .7); o.ty = lerp(o.ty ?? 0, ty, 1 - Math.exp(-dt * 1.6)); yaw = o.ty + Math.sin(o.t * .7 + o.i) * .05; x = o.x + Math.sin(o.t * .43 + o.i * 2) * .035; } // following you with their eyes
      if (o.kind === 'hide') { const down = fear || look && o.seen > .5 ? 1 : 0; if (down) o.wait = rr(4, 8); else o.wait -= dt; o.duck = clamp(o.duck + (down || o.wait > 0 && o.duck > 0 ? dt * 2.6 : -dt * .8), 0, 1); if (o.duck > 0) frame = Math.min(DUCK[1] - 1, DUCK[0] + Math.floor(o.duck * 6.99)); }
      else if (o.st !== 'shut') { if (fear || look && o.seen > (o.kind === 'pace' ? 1.5 : .55)) close(o); o.want = o.kind === 'pace' ? .34 : .30; }
      if (o.st === 'shut') { o.t2 += dt; o.want = 1.02; const back = ss((o.t2 - .12) / .5); z = ez - back * .26; if (o.shut > .97) { there = false; if (o.on && (bot < 13 || o.kind === 'pace') && o.t2 > 1.1) { o.on = false; } } if (!fear && !look) o.wait -= dt; if (o.wait < 0) { o.on = true; o.want = .72; if (o.wait < -5) { o.st = 'calm'; o.wait = rr(1, 3); o.seen = 0; } else there = o.kind !== 'pace'; } }
      o.shut += clamp(o.want - o.shut, -dt * .35, dt * 2.4); const half = o.w / 2 * o.shut, sw = 1 + Math.sin(o.t * 1.3 + o.i) * .006; o.cl.scale.set(Math.max(.12, half * sw), o.h + .06, .5 + (1 - o.shut) * 1.1); o.cr.scale.set(Math.max(.12, half / sw), o.h + .06, .5 + (1 - o.shut) * 1.1);
    }
    if (o.left && o.st !== 'shut') close(o); if (o.once && o.st === 'shut') { o.left = true; o.on = true; o.want = 1.02; o.wait = 9; if (o.shut > .9) there = false; }
    o.dark.visible = o.lamp && !o.on; if (o.a) { show(o.a, there && (o.on || !o.lamp) ? frame : -1); if (there) { o.a.mat.color.setScalar(o.lamp ? (rooms ? 1.5 : 1) : .10); v.set(x, -o.floor, z).applyMatrix4(o.at); o.a.g.position.copy(v); o.a.g.rotation.y = o.yaw + Math.PI + yaw; o.a.g.scale.setScalar(kid ? 1 : .96); } }
  }
  const F = V(); let zone = '';
  return { homes, actors, root, update(dt) { const C = G.camera.position; F.set(0, 0, -1).applyQuaternion(G.camera.quaternion); loud = Math.max(0, loud - dt); for (const o of homes) { const zs = G.level?.group.getObjectByName('zone_' + o.zone); o.g.visible = zs ? zs.visible : true; if (o.g.visible) step(o, dt, G.player.pos, C, F); else if (o.a?.own === o) { show(o.a, -1); o.a.own = null; o.a = null; } } } };
}
