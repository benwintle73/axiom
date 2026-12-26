import * as THREE from 'three';
import { drawFS, fsMat } from './fs.js';
import { TAB } from './shader.js';
import { FOGFN } from './dawn.js';
// The flood of chapter 2. One calm surface at layout.water over everything outside that is not under cover, and one far below around the school roof.
// Clear at your feet, a pale mirror further off. Reflection: the planar mirror (reflect.js) where the tier has one, otherwise the colour of the fog, darkened where the baked sky says a house stands, plus streaks under lamps and eyes.
// Rings and wakes: a small wave equation in a texture that travels with the camera. Anything that moves through the water writes into it.
export const LOW_WATER = -8;
const SIM = 1 / 60, ND = 16;
export function createWater(G, U, grids, HAZE) {
  const { layout: L } = G, R = G.renderer, W = L.water, { GI } = grids, N = G.mobile ? 192 : 320, SIZE = G.mobile ? 19.2 : 28, dx = SIZE / N;
  // ---- waves ----
  const o = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }, rt = [0, 1].map(() => new THREE.WebGLRenderTarget(N, N, o)); let cur = 0; for (const t of rt) { R.setRenderTarget(t); R.setClearColor(0, 0); R.clear(); } R.setRenderTarget(null);
  const drops = Array.from({ length: ND }, () => new THREE.Vector4()), uO = { value: new THREE.Vector2() }, sim = fsMat(/* glsl */`uniform sampler2D tD; uniform vec2 uShift, uO; uniform vec4 uDrop[${ND}]; uniform int uN; varying vec2 vUv;
    float h(vec2 u){ return texture2D(tD, u).r; }
    void main(){ vec2 u = vUv + uShift, e = vec2(${(1 / N).toFixed(8)}, 0.); vec4 s = texture2D(tD, u); if (any(greaterThan(abs(u - .5), vec2(.5)))) s = vec4(0.); float l = h(u - e.xy), r = h(u + e.xy), d = h(u - e.yx), t = h(u + e.yx), n = (2. * s.r - s.g + (l + r + d + t - 4. * s.r) * ${G.mobile ? '.10' : '.075'}); n = mix(n, (l + r + d + t) * .25, .012) * .9905;
      vec2 p = (vUv - .5) * ${SIZE.toFixed(2)} + uO; for (int i = 0; i < uN; i++) { vec4 q = uDrop[i]; vec2 v = p - q.xy; float k = dot(v, v) / (q.z * q.z); if (k < 6.) n += q.w * (1. - k) * exp(-k); }
      vec2 b = smoothstep(vec2(.5), vec2(.44), abs(vUv - .5)); n *= mix(.9, 1., b.x * b.y); gl_FragColor = vec4(clamp(n, -.2, .2), s.r, vec2(r - l, t - d) * ${(.5 / dx).toFixed(3)}); }`, { tD: { value: null }, uShift: { value: new THREE.Vector2() }, uO, uDrop: { value: drops }, uN: { value: 0 } });
  const Q = Array.from({ length: 64 }, () => ({ x: 0, z: 0, r: 0, a: 0, t: 0 })); let acc = SIM;
  // a ring: where, how wide the thing is (m), how hard it goes in (m, .003 a petal, .02 a foot, .08 something heavy), seconds from now
  function ripple(x, z, r = .2, a = .015, wait = 0) { if (Math.abs(x - uO.value.x) > SIZE / 2 || Math.abs(z - uO.value.y) > SIZE / 2) return; for (const q of Q) if (q.a === 0) { q.x = x; q.z = z; q.r = Math.max(r, dx * 1.7); q.a = a; q.t = wait; return; } }
  const dry = (x, z) => L.dry.some(d => x > d.x0 && x < d.x1 && z > d.z0 && z < d.z1), wet = (x, z, m = 0) => z < 60 - m && z > -60 && !dry(x, z);
  // ---- surface ----
  const NY = GI.n[1], pick = {}; for (const k of ['uTab', 'uShadow', 'uGI', 'uNoise', 'uTime', 'uRefl', 'uReflM', 'uTier', 'uHz', 'uHzK', 'uBlast', 'uFogC', 'uSkyC', 'uAmbC', 'uFogY', 'uCheap']) pick[k] = U[k]; const eyes = { uEP: { value: Array.from({ length: 6 }, () => new THREE.Vector4()) }, uEC: { value: Array.from({ length: 6 }, () => new THREE.Vector3()) } }, uSim = { value: rt[0].texture }, lod = { value: 1 };
  const mk = (deep, sun) => new THREE.ShaderMaterial({ name: 'water', transparent: true, depthWrite: true, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...pick, ...eyes, uSim, uO, uLod: lod, uDeep: { value: deep }, uSunI: { value: sun } }, vertexShader: 'varying vec3 vP; void main(){ vec4 p = modelMatrix * vec4(position, 1.); vP = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: /* glsl */`${TAB} uniform highp sampler2DShadow uShadow; uniform highp sampler3D uGI; uniform sampler2D uNoise, uRefl, uSim; uniform mat4 uReflM; uniform vec4 uTier, uFogC[2], uSkyC[2], uAmbC[2], uEP[6]; uniform vec3 uEC[6]; uniform vec2 uO; uniform float uTime, uFogY, uDeep, uLod, uCheap; uniform int uSunI; varying vec3 vP;
    ${HAZE} ${FOGFN}
    float sky(vec3 p){ vec3 g = (p - vec3(${GI.o[0]}., ${GI.o[1]}, ${GI.o[2]}.)) / vec3(${GI.s[0]}., ${GI.s[1]}, ${GI.s[2]}.) + .5; if (g.x < .5 || g.z < .5 || g.x > ${GI.n[0]}. - .5 || g.z > ${GI.n[2]}. - .5) return .85; float y = clamp(g.y, .5, ${NY}. - .5); return clamp(texture(uGI, vec3(g.xz / vec2(${GI.n[0]}., ${GI.n[2]}.), y / ${2 * NY}.)).a, 0., 1.); }
    float sunlit(vec3 p){ int t = int(LS(uSunI).x); if (t < 0) return .5; vec4 q = swTM(t) * vec4(p, 1.), r = TR(t); q.xyz /= q.w; if (any(greaterThan(abs(q.xy - .5), vec2(.49)))) return .7; float s = 0., a = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715)))); for (int i = 0; i < 4; i++) { s += textureLod(uShadow, vec3((q.xy + vec2(cos(a), sin(a)) * (.0016 + .0012 * float(i))) * r.z + r.xy, q.z - .0002), 0.); a += 1.95; } return s * .25; }
    void main(){ vec3 e = cameraPosition - vP; float dist = length(e); vec3 V = e / dist; vec2 p = vP.xz;
      // long slow swell and fine shiver, both dying out with distance: far water is glass
      float near = exp(-dist * .055), calm = smoothstep(.25, .7, texture2D(uNoise, p * .013 + uTime * .0015).r); vec2 g = (texture2D(uNoise, p * .052 + uTime * vec2(.004, .0027)).rg - .5) * .020 + ((texture2D(uNoise, p * .29 + uTime * vec2(.013, -.008)).rg + texture2D(uNoise, p * .41 - uTime * vec2(.009, .015)).gr) - 1.) * .030 * calm * (.15 + near);
      vec2 su = (p - uO) / ${SIZE.toFixed(2)} + .5; vec4 w = uDeep > .5 ? vec4(0.) : texture2D(uSim, su); if (any(greaterThan(abs(su - .5), vec2(.495)))) w = vec4(0.); g += clamp(w.ba * 1.9, -.5, .5); vec3 Nn = normalize(vec3(-g.x, 1., -g.y));
      float nv = clamp(dot(Nn, V), .0, 1.), F = .024 + .93 * pow(1. - nv, 4.6); vec3 rd = reflect(-V, Nn); rd.y = abs(rd.y) + .004; rd = normalize(rd); vec3 hz = swHaze(rd), refl; float open = sky(vP + vec3(0., .6, 0.));
      vec4 c = uReflM * vec4(vP, 1.); vec2 uv = c.xy / c.w; float on = uTier.w * step(uCheap, .5);
      if (on > .5) { uv += vec2(-g.x * V.z + g.y * V.x, 1.6 * abs(g.x * V.x + g.y * V.z)) * vec2(.55, -.55) * (.35 + 1.6 / (1. + dist * .25)); refl = min(textureLod(uRefl, clamp(uv, vec2(.002), vec2(.998)), uLod + smoothstep(3., 30., dist) * 1.2).rgb, vec3(9.)); }
      else { float s = min(sky(vP + rd * 4.), sky(vP + rd * 11.)); refl = hz * mix(vec3(.30, .33, .34), vec3(1.), smoothstep(.10, .62, s));
        for (int i = 0; i < 6; i++) if (uEP[i].w > 0.) { vec3 l = uEP[i].xyz - vP; float ld = length(l); l /= ld; vec2 a = normalize(rd.xz + 1e-5), b = normalize(l.xz + 1e-5); float side = a.x * b.y - a.y * b.x, up = rd.y - l.y; refl += uEC[i] * step(0., dot(a, b)) * exp(-side * side * 2600. - up * up * 42.) * 2.4; } }
      // the water itself: a little murk that the sky and the sun light up
      float lit = sunlit(vP); vec3 L0 = uSkyC[1].rgb * open + uAmbC[1].rgb, body = vec3(.052, .070, .060) * L0 + vec3(.050, .058, .046) * dot(LC(uSunI).rgb, vec3(.33)) * (1. / 40000.) * lit; if (uDeep > .5) body *= .6; float path = .27 / max(V.y, .10); vec3 T = uDeep > .5 ? vec3(0.) : exp(-path * vec3(1.15, .80, .98)); float Ta = dot(T, vec3(.3333));
      vec3 h = normalize(V + SUN); refl += vec3(1., .78, .46) * pow(max(dot(Nn, h), 0.), 260.) * 2.2 * lit * open; // the sun, broken up on every ring
      vec3 col = refl * F + body * (1. - T) * (1. - F) + vec3(.5) * max(w.r, 0.) * open * .6; float al = 1. - (1. - F) * Ta;
      // it runs out thin over the first metres of the tunnel road
      float edge = uDeep > .5 ? 1. : smoothstep(62.4, 60.6, vP.z + (texture2D(uNoise, p * .23).r - .5) * 1.4); al *= edge; col *= edge;
      vec3 air = hz * (.86 + .14 * smoothstep(4., 34., dist)); vec3 vd = -V; vd.y = 0.; air = swHaze(normalize(vd + vec3(1e-4))) * (.86 + .14 * smoothstep(4., 34., dist)); float f = swFogD(cameraPosition, vP, uFogC[1], uFogY); col = mix(col, air * al, f); if (any(isnan(col))) { col = vec3(.4); } gl_FragColor = vec4(col, al); }` });
  // rectangles that cover [x0,x1]x[z0,z1] without the holes
  function sheet(x0, x1, z0, z1, y, holes) {
    const xs = [...new Set([x0, x1, ...holes.flatMap(h => [h.x0, h.x1])])].filter(v => v >= x0 && v <= x1).sort((a, b) => a - b), zs = [...new Set([z0, z1, ...holes.flatMap(h => [h.z0, h.z1])])].filter(v => v >= z0 && v <= z1).sort((a, b) => a - b), P = [], I = [];
    for (let j = 0; j + 1 < zs.length; j++) { let a = null; for (let i = 0; i + 1 <= xs.length; i++) { const cx = (xs[i] + xs[i + 1]) / 2, cz = (zs[j] + zs[j + 1]) / 2, hole = i + 1 === xs.length || holes.some(h => cx > h.x0 && cx < h.x1 && cz > h.z0 && cz < h.z1); if (!hole && a === null) a = xs[i]; if (hole && a !== null) { const n = P.length / 3; P.push(a, y, zs[j], xs[i], y, zs[j], xs[i], y, zs[j + 1], a, y, zs[j + 1]); I.push(n, n + 2, n + 1, n, n + 3, n + 2); a = null; } } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setIndex(I); return g;
  }
  const holes = [...L.dry, ...L.boxes.filter(b => /^(house|schoolWing)$/.test(b.kind) && !b.yaw).map(b => ({ x0: b.x - b.hx + .05, x1: b.x + b.hx - .05, z0: b.z - b.hz + .05, z1: b.z + b.hz - .05 })), { x0: -99, x1: -4.8, z0: 60.4, z1: 99 }, { x0: 4.8, x1: 99, z0: 60.4, z1: 99 }];
  const sunOf = id => Math.max(0, L.lights.findIndex(l => l.id === id)), top = new THREE.Mesh(sheet(-84, 84, -66, 63, W, holes), mk(0, sunOf('sbSun'))), low = new THREE.Mesh(sheet(-90, 90, -170, -20, LOW_WATER, [{ x0: -19.8, x1: 19.8, z0: -103.8, z1: -45 }]), mk(1, sunOf('rfSun')));
  for (const m of [top, low]) { m.renderOrder = -5; m.name = 'water'; m.userData.noMirror = true; m.frustumCulled = false; G.scene.add(m); }
  // ---- who disturbs it ----
  const E = G.events, seen = new WeakMap(); let rnd = 0, foot = 0;
  // a shot is stopped by the road, not by the water: its ring belongs where it went through the surface
  E.on('impact', i => { const p = i.point; if (!p || p.y > W + .12) return; let x = p.x, z = p.z; const d = i.dir; if (d && d.y < -.01 && p.y < W) { const t = Math.min(40, (W - p.y) / -d.y); x -= d.x * t; z -= d.z * t; } if (wet(x, z)) { ripple(x, z, .16, .030 * Math.min(2, i.power || 1)); ripple(x, z, .22, .012, .14); } }); E.on('weapon:shell', s => { if (wet(s.pos.x, s.pos.z)) ripple(s.pos.x, s.pos.z, .15, .010); });
  E.on('emp:bounce', s => { if (wet(s.pos.x, s.pos.z)) ripple(s.pos.x, s.pos.z, .22, .035); }); E.on('emp:burst', s => { if (wet(s.pos.x, s.pos.z)) { ripple(s.pos.x, s.pos.z, 1.3, .09); ripple(s.pos.x, s.pos.z, .8, .06, .22); } }); E.on('player:land', () => { const p = G.player.pos; if (wet(p.x, p.z)) ripple(p.x, p.z, .4, .06); });
  E.on('enemy:death', d => { const p = d.pos || d.enemy?.pos; if (p && wet(p.x, p.z)) { ripple(p.x, p.z, .6, .05, .55); ripple(p.x, p.z, .4, .03, .85); } }); E.on('water:ripple', q => ripple(q.x, q.z, q.r, q.a, q.wait));
  function walk(key, x, z, big, dt) { let s = seen.get(key); if (!s) seen.set(key, s = { x, z, d: 0, f: 1 }); const ax = x - s.x, az = z - s.z, d = Math.hypot(ax, az); s.x = x; s.z = z; if (d > 2 || d < 1e-5 || !wet(x, z)) return; const v = d / Math.max(dt, 1e-3); s.d += d; if (v < .15) return;
    ripple(x + ax / d * .1, z + az / d * .1, .24 * big, -.0011 * Math.min(v, 6) * big); if (s.d > .74 * big) { s.d = 0; s.f = -s.f; ripple(x - az / d * .13 * s.f, z + ax / d * .13 * s.f, .2 * big, .010 * Math.min(2.2, .5 + v * .35) * big); } } // a hollow that follows the body makes the wake, each foot a ring
  const api = {
    top, low, ripple, wet, rt, sim: () => rt[cur], LOW: LOW_WATER, grid: { N, size: SIZE, c: G.mobile ? .10 : .075 }, tap: null, // tap: told of every step of the waves (src/unreal/ch2.js)
    update(dt, zone, beacons) {
      const roof = zone === 'roof'; top.visible = !roof; low.visible = roof; for (let i = 0; i < 6; i++) { eyes.uEP.value[i].copy(beacons.near[i].p); eyes.uEC.value[i].copy(beacons.near[i].c); }
      if (roof) return; const C = G.camera.position, P = G.player; walk(P, P.pos.x, P.pos.z, 1, dt); for (const e of G.enemies?.list || []) if (e.alive && !e.off && e.kind !== 'scout') walk(e, e.pos.x, e.pos.z, e.kind === 'hunter' ? 1.1 : 1.2, dt); for (const p of G.people?.list || []) if (p.kind !== 'scout' && p.state !== 'gone' && !p.held) walk(p, p.pos.x, p.pos.z, .95, dt);
      if ((rnd -= dt) < 0) { rnd = .22 + Math.random() * .5; const a = Math.random() * 6.28, r = 1.5 + Math.random() * 9, x = C.x + Math.cos(a) * r, z = C.z + Math.sin(a) * r; if (wet(x, z)) ripple(x, z, .12, .004 + Math.random() * .005); } // drops from the trees
      acc = Math.min(acc + dt, SIM * 2.01); let first = true; while (acc >= SIM || (first && dt < 0)) {
        acc -= SIM; const u = sim.uniforms, e = G.camera.matrixWorld.elements, h = Math.hypot(e[8], e[10]) || 1, nx = Math.round((C.x - e[8] / h * SIZE * .24) / dx) * dx, nz = Math.round((C.z - e[10] / h * SIZE * .24) / dx) * dx; u.uShift.value.set((nx - uO.value.x) / SIZE, (nz - uO.value.y) / SIZE); uO.value.set(nx, nz); let n = 0; for (const q of Q) if (q.a !== 0) { if ((q.t -= SIM) > 0) continue; if (n < ND) { drops[n++].set(q.x, q.z, q.r, q.a); q.a = 0; } }
        u.uN.value = n; api.tap?.(nx, nz, n, drops); u.tD.value = rt[cur].texture; cur ^= 1; drawFS(R, rt[cur], sim); uSim.value = rt[cur].texture; first = false; }
    },
  };
  return api;
}
