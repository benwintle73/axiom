// What moves in the Terminus or comes and goes: clock, departures, bell, platform switches, what you build on the pads, scrap, the six tools, names on the wall. Everything is made at start and only shown, moved or counted up later.
import * as THREE from 'three';
import { U } from './materials.js'; import { UPGRADES } from '../../core/craft.js';
const T = Math.PI / 180, cl = x => Math.min(1, Math.max(0, x)), ss = x => x * x * (3 - 2 * x), back = x => 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2;
export function createLife(G, { Z, root, K, M, X, rec }) {
  let P = null; const L = G.layout, E = G.events, m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'), p = new THREE.Vector3(), s = new THREE.Vector3(), c = new THREE.Color(), zero = {};
  const nolum = g => { if (!g.attributes.lum) { const n = g.attributes.position.count, z = zero[n] ||= new THREE.BufferAttribute(new Uint8Array(n * 4), 4, true); g.setAttribute('lum', z); g.setAttribute('lum2', z); } return g; }, NOCAST = new Set(['decal', 'flame', 'lume', 'ghost', 'names', 'glass']);
  // one instanced set per model: put() between begin() and end()
  const sets = []; const many = (name, n, parent = Z) => { const o = []; for (const k in K[name]) { const i = new THREE.InstancedMesh(nolum(K[name][k]), M[k], n); i.name = `mt_${name}_${k}`; i.frustumCulled = false; i.castShadow = !NOCAST.has(k); i.receiveShadow = !NOCAST.has(k); i.userData.noMirror = k === 'decal' || k === 'ghost'; if (k === 'decal' || k === 'ghost') i.renderOrder = 1; i.setMatrixAt(0, m.makeTranslation(0, -20, 0)); if (k === 'ghost') i.setColorAt(0, c.set(0)); i.count = 1; parent.add(i); o.push(i); } const S = { o, n: 0, max: n, was: 1, put(x, y, z, yaw = 0, pitch = 0, roll = 0, k = 1, col = null) { if (S.n >= n) return; m.compose(p.set(x, y, z), q.setFromEuler(e.set(pitch, yaw, roll)), s.setScalar(k)); for (const i of o) { i.setMatrixAt(S.n, m); if (col && i.instanceColor) { i.setColorAt(S.n, col); i.instanceColor.needsUpdate = true; } } S.n++; }, end() { for (const i of o) { i.count = S.n; i.visible = S.n > 0; if (S.n) i.instanceMatrix.needsUpdate = true; } S.n = 0; } }; sets.push(S); return S; };
  const one = (name, x, y, z, yaw = 0, parent = Z) => { const g = new THREE.Group(); g.name = 'mt_' + name; for (const k in K[name]) { const o = new THREE.Mesh(nolum(K[name][k]), M[k]); o.name = `mt_${name}_${k}`; o.castShadow = !NOCAST.has(k); o.receiveShadow = !NOCAST.has(k); if (k === 'decal' || k === 'names') o.renderOrder = 1; g.add(o); } g.position.set(x, y, z); g.rotation.y = yaw; parent.add(g); return g; };
  const bar = [many('bar0', 3), many('bar1', 3), many('bar2', 3)], base = many('tbase', 6), head = many('thead', 6), wreck = many('wreck', 6), gbar = many('gbar', 3), gpost = many('gpost', 6), cache = many('cache', 14, root), drop = many('drop', 24, root);
  const bell = one('bell', 0, 2.28, -27.14), levers = { A: one('lever', -29.60, .97, -62, -90 * T), B: one('lever', -5, .97, -61.51, 180 * T), C: one('lever', 29.60, .97, -66, 90 * T) }, board = one('depA', 0, 5.18, -33.2), slab = one('slab', 2.4, 1.38, -25.004), lv = { A: 0, B: 0, C: 0 }, lj = { A: 0, B: 0, C: 0 };
  // tools: the thing itself once you have made it (its painted shadow is part of the wall). A tool in the making drops onto its nail and swings
  const tools = {}; UPGRADES.forEach((u, i) => { const x = L.tools[i][0]; if (!K[u.id]) return; tools[u.id] = { g: one(u.id, x, 2.5, -14.262), t: 9, had: null }; });
  for (const u in tools) tools[u].g.traverse(o => { if (o.isMesh && rec) rec(o); });
  const pads = {}; const link = () => { P = G.posts; for (const a of P?.list || []) pads[a.id] = { a, yaw: (a.face || 0) * T, h: 0, v: 0, up: 1, broke: null, hit: 0, phase: Math.random() * 6 }; }; // the posts are made after the level
  let home = 0, homeTo = 0, count = 9, names = 9, at = 3 + 17 / 60, goal = null, run = false, swing = 0, sw = 0, sv = 0, kade = -1, wasOpen = false;
  const setHome = v => { homeTo = v; if (v === 0) { home = 0; } };
  E.on('station:enter', () => { setHome(0); count = names = 9; }); E.on('station:home', () => { homeTo = 1; count = Math.max(count, 14); }); E.on('home:start', () => { homeTo = 1; if (G.mission?.jump) home = 1; count = Math.max(count, 14); }); E.on('home:wall', () => { count = 26; kade = 10; }); E.on('home:after', () => { count = Math.max(count, 27); }); E.on('home:names', () => { count = 42; names = Math.max(names, 28); });
  E.on('home:bell', () => { sv = 7; swing = 3.2; }); E.on('defence:start', () => { sv = Math.max(sv, 3); }); E.on('power:on', ({ id, quiet } = {}) => { if (lv[id] !== undefined && quiet) lj[id] = 1; if (id === 'hall') { goal = 6 + 42 / 60 + 12; run = true; if (quiet) at = goal; } });
  E.on('craft:made', ({ id }) => { if (tools[id]) tools[id].t = 0; }); E.on('post:build', ({ pad, quiet }) => { const d = pads[pad.id]; if (d) { d.broke = null; d.up = quiet ? 1 : 0; d.h = 0; } }); E.on('post:break', ({ pad }) => { const d = pads[pad.id]; if (d) d.broke = pad.kind === 'bar' ? 'bar' : 'post'; }); E.on('post:hit', ({ pad }) => { const d = pads[pad.id]; if (d) d.hit = 1; });
  E.on('mission:stage', ({ stage: i }) => { if (i < 3) { setHome(0); count = names = 9; at = 3 + 17 / 60; goal = null; run = false; } else { homeTo = 1; if (G.mission.jump) home = 1; count = Math.max(i > 3 ? 27 : 14, i > 3 ? count : 0); names = i > 3 ? count : Math.min(names, count); if (!run) { run = true; goal = 18.7; if (G.mission.jump) at = goal; } } for (const k in pads) pads[k].broke = null; });
  const near = (x, z, r) => { const k = G.camera.position; return (k.x - x) ** 2 + (k.z - z) ** 2 < r * r; };
  // nine people behind blankets, one candle: they put it out when somebody comes, and light it again when it has been quiet for a while
  const BOX = { x: -5, y: 2, z: -61.4 }, C = U.mtCand.value; let hush = 0, noise = 0; E.on('weapon:fire', () => { noise = 1; });
  function candle(dt, t, cam) { const d = Math.hypot(cam.x - BOX.x, cam.z - BOX.z); let fear = d < 8.5 && (G.power?.v.hall || 0) < .5 || noise > 0 && d < 45; noise = 0; if (!fear) for (const e of G.enemies?.list || []) if (e.alive && Math.hypot(e.pos.x - BOX.x, e.pos.z - BOX.z) < 11) fear = true; if (fear) { if (hush <= 0 && C.x > .5 && d < 30) E.emit('home:shut', { pos: BOX, who: 'old' }); hush = 6; } else hush -= dt; C.x += ((hush > 0 ? 0 : 1) - C.x) * Math.min(1, dt * (hush > 0 ? 16 : 1.6)); C.y = 1.5 + 1.6 * Math.sin(t * .19) + .5 * Math.sin(t * .47); }
  function update(dt) {
    if (!P && G.posts) link(); const v = G.power?.v || zero, t = G.time?.t ?? performance.now() / 1000, cam = G.camera.position; U.mtPw.value.set(v.hall || 0, v.A || 0, v.B || 0, v.C || 0);
    home += Math.sign(homeTo - home) * Math.min(Math.abs(homeTo - home), dt / 3.5); U.mtHome.value = ss(home);
    for (const y of [cache, drop]) y.n = 0; for (const k of G.craft?.caches || []) if (!k.got && near(k.x, k.z, 34)) cache.put(k.x, 0, k.z, k.i * 2.4); cache.end(); for (const d of G.craft?.drops || []) if (d.t > .5 && near(d.x, d.z, 30)) { const k = cl((d.t - .5) / .3); drop.put(d.x, .02 + .25 * Math.sin(k * Math.PI), d.z, d.x * 5, 0, 0, .4 + .6 * k); } drop.end();
    if (cam.z > -3) return; if (home < 1) candle(dt, t, cam);
    // clock: stopped at the minute the power went. With the hall it runs up to the hour and goes on
    if (run) { if (goal !== null) { const d = goal - at; at += Math.max(dt * .15, d * (1 - Math.exp(-dt * 1.3))); if (d < .004) { at = goal; goal = null; } } else at += dt / 3600; } U.mtClock.value = at;
    if (kade > 0 && (kade -= dt) <= 0) count = Math.max(count, 27); if (names < count) names = Math.min(count, names + dt * (count > 30 ? 5 : names < 14 ? 3 : 2.2)); U.mtNames.value = names;
    { const N = X.at.names, who = { lena: 'LENA', rana: 'RANA HADDAD', idris: 'IDRIS HADDAD', ilse: 'ILSE BRANDT', oyelaran: 'MR OYELARAN' }[G.mission?.taken]; U.mtSkip.value = N[who] ?? -1; }
    if (swing > 0) { swing -= dt; sv += Math.cos(t * 5.2) * dt * 9; } sv += -sw * 27 * dt; sv *= Math.exp(-dt * .7); sw += sv * dt * .35; bell.rotation.x = sw = cl((sw + 1.1) / 2.2) * 2.2 - 1.1;
    for (const k in levers) { const on = (G.power?.to?.[k] || 0) > .5 ? 1 : 0; lv[k] = lj[k] ? on : lv[k] + (on - lv[k]) * (1 - Math.exp(-dt * (on ? 9 : 14))); lj[k] = 0; levers[k].rotation.x = -(1 - lv[k]) * 1.95; levers[k].rotation.order = 'YXZ'; }
    for (const id in tools) { const o = tools[id], has = !!G.craft?.has(id), g = o.g; g.visible = has && near(g.position.x, g.position.z, 26); o.t += dt; if (g.visible) { const k = cl(o.t / .45); g.position.y = 2.5 + .35 * (1 - k * k); g.rotation.z = o.t < 5 ? .28 * Math.sin(o.t * 7) * Math.exp(-o.t * 1.1) : 0; } }
    // pads
    const open = !!P?.open; for (const id in pads) {
      const d = pads[id], a = d.a, bk = a.kind === 'bar'; d.up = Math.min(1, d.up + dt * 2.6); d.hit = Math.max(0, d.hit - dt * 5); const r = a.max ? a.hp / a.max : 1, sh = d.hit * .035, jx = sh * Math.sin(t * 61 + d.phase), jz = sh * Math.sin(t * 53), y = -.5 * (1 - ss(d.up)), k = .82 + .18 * back(d.up);
      if (a.what === 'bar') (r > .55 ? bar[0] : bar[1]).put(a.x + jx, y, a.z + jz, d.yaw, 0, r < .3 ? .035 : 0, k);
      else if (a.what === 'turret') {
        let w = d.yaw + (P.fight ? .5 : .35) * Math.sin(t * .5 + d.phase), pi = -.03, sp = 2.4; const g = a.target; if (g?.pos && r > 0) { const dx = g.pos.x - a.x, dz = g.pos.z - a.z, D = Math.hypot(dx, dz) || 1; w = Math.atan2(-dx, -dz); pi = Math.atan2((g.pos.y || 0) + (g.aimY || 1.2) - 1.35, D); sp = 11; }
        if (!P.fight && !P.open && !g) w = d.yaw; let dy = w - (d.yaw + d.h); dy = Math.atan2(Math.sin(dy), Math.cos(dy)); d.h += dy * (1 - Math.exp(-dt * sp)); d.v += (pi - d.v) * (1 - Math.exp(-dt * 9)); const sick = r < .35 ? .16 + .05 * Math.sin(t * 23 + d.phase) : 0; base.put(a.x + jx, y, a.z + jz, d.yaw, 0, 0, k); head.put(a.x + jx, y + 1.05, a.z + jz, d.yaw + d.h, d.v - sick, sick * .6, k);
      } else if (!a.what && d.broke) (bk ? bar[2] : wreck).put(a.x, 0, a.z, d.yaw);
      if (open && !a.what) { const n = near(a.x, a.z, 3.2) ? 1 : near(a.x, a.z, 12) ? .55 : .34; c.setRGB(.62, .27, .05).multiplyScalar(n * (.78 + .22 * Math.sin(t * 2.4 + d.phase * .3))); (bk ? gbar : gpost).put(a.x, .01, a.z, d.yaw, 0, 0, 1, c); }
    }
    for (const y of [...bar, base, head, wreck, gbar, gpost]) y.end();
    if (open && !wasOpen && !P.fight && P.list.every(a => !a.what)) for (const id in pads) pads[id].broke = null; wasOpen = open;
  }
  return { update, get home() { return U.mtHome.value; } };
}
