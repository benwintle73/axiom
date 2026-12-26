// The works at night, and what lives round it: ash on the wind, birds that go up before the truck does, rats that know what hangs in the drain; and in the street that is not a street, people at the windows. They are painted boards on rails, and they all wave at the same time.
// It reads G.goliath: every lamp near it sinks, because it drinks from the same copper.
import * as THREE from 'three'; import { FRONTS } from './layout.js';
const R = Math.random, rr = (a, b) => a + (b - a) * R(), ss = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
// upper windows of the five houses, as tools/blender/fo_street.py makes them: middle, width; then the big one downstairs
const UP = { A: [[-2.0, 1.02], [.85, 1.0], [2.55, 1.0]], B: [[-1.4, .9], [1.4, .9]] }, KIND = ['A', 'B', 'A', 'B', 'A'], T = 7.2; // T: one wave and the way back
function curtain() {
  const c = document.createElement('canvas'); c.width = 128; c.height = 160; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 160); g.addColorStop(0, '#d9a860'); g.addColorStop(.5, '#ffdc9c'); g.addColorStop(1, '#c08a48'); x.fillStyle = g; x.fillRect(0, 0, 128, 160);
  for (let i = 0; i < 128; i++) { x.fillStyle = `rgba(70,36,10,${.10 + .10 * Math.sin(i * .62) + .06 * Math.sin(i * .23 + 1)})`; x.fillRect(i, 0, 1, 160); } for (const s of [0, 1]) for (let i = 0; i < 26; i++) { const u = s ? 127 - i : i, k = .5 + .5 * Math.sin(i * .8); x.fillStyle = `rgba(${120 + 70 * k},${62 + 40 * k},${40 + 22 * k},.95)`; x.fillRect(u, 0, 1, 160); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function board(arm) { // cut out with a saw: a head, shoulders, a stick
  const c = document.createElement('canvas'); c.width = 128; c.height = arm ? 128 : 192; const x = c.getContext('2d'); x.filter = 'blur(1.1px)'; x.fillStyle = x.strokeStyle = '#1c0f06'; x.lineCap = 'round';
  if (arm) { x.lineWidth = 15; x.beginPath(); x.moveTo(64, 64); x.lineTo(64, 14); x.stroke(); x.beginPath(); x.ellipse(64, 12, 10, 11, 0, 0, 7); x.fill(); }
  else { x.beginPath(); x.ellipse(64, 40, 17, 22, 0, 0, 7); x.fill(); x.fillRect(56, 54, 16, 18); x.beginPath(); x.moveTo(50, 70); x.lineTo(78, 70); x.quadraticCurveTo(98, 72, 100, 90); x.lineTo(94, 150); x.lineTo(34, 150); x.lineTo(28, 90); x.quadraticCurveTo(30, 72, 50, 70); x.fill(); x.fillRect(60, 148, 8, 44); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
export function createFoundryLife(K) {
  const { G, zones } = K, few = G.mobile, E = G.events, m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'), p = new THREE.Vector3(), s = new THREE.Vector3(); let t = 0, warm = 3;
  // ---- the windows
  const W = []; { const houses = FRONTS.filter(f => f[4] === 'house'); houses.forEach(([a, b, z, side], i) => { for (const [u, w] of UP[KIND[i]]) W.push({ x: (a + b) / 2 - side * u, z: z - side * .222, w, f: side > 0 ? Math.PI : 0 }); }); }
  const quad = new THREE.PlaneGeometry(1, 1), mat = (n, o) => { const m = new THREE.MeshBasicMaterial(o); m.name = n; return m; }, inst = (geo, m, n) => { const o = new THREE.InstancedMesh(geo, m, n); o.name = m.name; o.frustumCulled = false; zones.street.add(o); return o; };
  const lit = inst(quad, mat('street_pane_light', { map: curtain(), color: new THREE.Color(1.5, 1.4, 1.2) }), W.length), who = inst(quad, mat('street_board', { map: board(false), transparent: true, depthWrite: false }), W.length), arm = inst(quad, mat('street_arm', { map: board(true), transparent: true, depthWrite: false }), W.length); who.renderOrder = 1; arm.renderOrder = 2;
  const put = (o, i, w, dx, y, out, sx, sy, roll) => { const c = Math.cos(w.f), k = Math.sin(w.f); o.setMatrixAt(i, m4.compose(p.set(w.x + c * dx + k * out, y, w.z - k * dx + c * out), q.setFromEuler(e.set(0, w.f, roll)), s.set(sx, sy, 1))); };
  W.forEach((w, i) => put(lit, i, w, 0, 4.12, 0, w.w, 1.22, 0)); let click = 0;
  function windows() { // along the rail, stop with a jerk, three waves, and back. All of them, to the tick
    const k = t % T, go = k < 1.1 ? ss(k / 1.1) : k < 5.6 ? 1 : 1 - ss((k - 5.6) / 1.1), jerk = k > 1.1 && k < 1.6 ? Math.sin((k - 1.1) * 34) * .05 * (1 - (k - 1.1) * 2) : 0, up = ss((k - 1.7) / .35) * (1 - ss((k - 4.9) / .4)), wave = up * Math.sin((k - 2.05) * 6.8) * .42, dx = -.17 + .34 * go;
    W.forEach((w, i) => { const d = dx * w.w, r = jerk, h = 1.16; put(who, i, w, d, 4.02, .006, h * .667, h, r); put(arm, i, w, d + .255 * .92 - r * .2, 4.12, .010, .74, .74, -2.5 + up * 2.2 + wave); }); who.instanceMatrix.needsUpdate = arm.instanceMatrix.needsUpdate = true; if (k < click) E.emit('street:rail', { pos: { x: 112.5, y: 4, z: -9.4 } }); click = k;
  }
  // ---- ash from eleven chimneys
  const N = few ? 60 : 260, fg = new THREE.PlaneGeometry(.022, .030, 2, 1), a = fg.attributes.position; for (let i = 0; i < a.count; i++) a.setZ(i, Math.abs(a.getX(i)) * .5); fg.computeVertexNormals(); const fm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, side: THREE.DoubleSide }); fm.name = 'fo_ash'; fm.envMapIntensity = .5; const ash = new THREE.InstancedMesh(fg, fm, N); ash.name = 'fo_ash'; ash.frustumCulled = false; ash.castShadow = false; K.ash = ash; G.scene.add(ash);
  const F = Array.from({ length: N }, (_, i) => { const c = rr(.16, .5); ash.setColorAt(i, new THREE.Color(c, c * .97, c * .94)); return { x: rr(-9, 9), y: rr(-2, 6), z: rr(-9, 9), a: R() * 6, b: R() * 6, w: rr(.6, 2.6), v: rr(.22, .55), k: rr(.45, 1.5) }; }), wrap = (x, r) => x - Math.floor((x + r) / (2 * r)) * 2 * r;
  function snow(dt) { const c = G.camera.position, g = G.wind || { k: .2, x: .8, z: .3 }, w = .25 + g.k * 2.6; for (let i = 0; i < N; i++) { const f = F[i]; f.x += (g.x * w + Math.sin(t * 1.3 + i) * .22) * dt; f.z += (g.z * w + Math.cos(t * 1.1 + i * 1.7) * .22) * dt; f.y -= (f.v - Math.sin(t * .8 + i * .9) * .12 - g.k * .25) * dt; f.a += f.w * dt; f.b += f.w * .7 * dt; const x = c.x + wrap(f.x - c.x, 9), y = c.y + wrap(f.y - c.y, 4), z = c.z + wrap(f.z - c.z, 9); ash.setMatrixAt(i, m4.compose(p.set(x, y, z), q.setFromEuler(e.set(f.a, f.b, 0)), s.setScalar(y < .02 || z < 61 ? 0 : f.k))); } ash.instanceMatrix.needsUpdate = true; }
  E.on('foundry:ram', () => G.alive?.small?.shake?.({ x: -8, z: 102 }, 26));
  return { windows: W, update(dt) { t += dt; if (warm > 0) warm--; const street = zones.street.visible, out = zones.wood.visible || zones.yard.visible; if (street || warm) windows(); ash.visible = out || warm > 0; if (ash.visible) snow(dt);
    const g = G.goliath, Ls = G.lighting?.set?.L; if (g && Ls && g.mode !== 'off' && g.mode !== 'dead') for (const l of Ls) { const d = Math.hypot(l.pos.x - g.pos.x, l.pos.z - g.pos.z), k = ss((27 - d) / 17) * (g.mode === 'rise' ? .9 : .5); if (l.zone !== 'yard' && k > (l.sick || 0)) l.sick = k; } } };
}
