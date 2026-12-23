import * as THREE from 'three';
// Chapter 2: first light in fog over still water. Everything here replaces a piece of the night (chapter 1 never loads these strings into a shader). Which chapter: `dawnOf(layout)` in lightdefs.js.
const f = v => v.toFixed(3), v3 = a => `vec3(${a.map(f).join(', ')})`;
// Colour of the fog by direction: uHz = zenith, horizon, wide glow round the sun, tight glow at the sun. uHzK.zw = width of the two glows. Same signature as HAZE in shader.js
export const hazeDawn = sun => /* glsl */`
uniform vec4 uBlast, uHzK; uniform vec3 uHz[4];
#define SUN ${v3(sun)}
vec3 swHaze(vec3 d){ float up = max(d.y, 0.), s = .5 + .5 * dot(d, SUN), low = exp(-up * 1.6);
  return mix(uHz[0], uHz[1], exp(-up * 2.6)) + uHz[2] * pow(s, uHzK.z) * low + uHz[3] * pow(s, uHzK.w); }
`;
// Fog between two points: a thin even part and a layer that lies on the water, thicker and thinner in slow banks. Clear near the eye, a wall at 35 to 45 m. Needs uNoise, uTime. fog = (even, layer, falloff, -), y0 = height the layer lies on
export const FOGFN = /* glsl */`
float swBank(vec2 p){ return smoothstep(.22, .78, texture2D(uNoise, p * .0117 + uTime * vec2(.0021, .0009)).r * .72 + texture2D(uNoise, p * .031 - uTime * vec2(.0017, .0031)).r * .28); }
float swFogD(vec3 a, vec3 b, vec4 fog, float y0){ vec3 v = b - a; float d = length(v), k = fog.z, ea = exp(-k * abs(a.y - y0)), eb = exp(-k * max(b.y - y0, 0.)), g = abs(v.y) > .05 ? abs(ea - eb) / (k * abs(v.y)) : ea; vec2 u = v.xz / (d + .01);
  float m = .35 + 1.3 * (.55 * swBank(a.xz + u * min(d, 11.)) + .45 * swBank(a.xz + u * min(d, 27.))); float t = fog.x * d + fog.y * d * g * m; return 1. - exp(-t * sqrt(t) * .9); }
`;
export const dryGLSL = L => `float swDry(vec3 p){ float k = 0.; ${(L.dry || []).map(r => `k = max(k, min(smoothstep(-.12, .12, min(p.x - ${f(r.x0)}, ${f(r.x1)} - p.x)), smoothstep(-.12, .12, min(p.z - ${f(r.z0)}, ${f(r.z1)} - p.z))));`).join(' ')} return k; }`;
export function dawnUniforms(U) { U.uSea = { value: new THREE.Vector4(-99, 0, 0, 0) }; U.uFogY = { value: 0 }; U.uLamps = { value: new THREE.Vector3(1, 1, 1) }; } // uSea: height of the water here, camera under cover 0..1, puddles on the ground (tunnel, roof), -
export const HOMES = ['marrin', 'haddad', 'brandt'];
export const DAWN_PARS = L => `uniform vec4 uSea; uniform float uFogY; uniform vec3 uLamps; float swLamp(vec3 p){ ${HOMES.map((h, i) => { const q = L.homes[h]; return `if (abs(p.x - ${f(q.x)}) < ${f(q.hx + .1)} && abs(p.z - ${f(q.z)}) < ${f(q.hz + .1)}) return .5 + .5 * uLamps[${i}];`; }).join(' ')} return 1.; }\n${dryGLSL(L)}\n${FOGFN}\nfloat swFogAmt(vec3 a, vec3 b){ return swFogD(a, b, swFog, uFogY); }`;
// What stands in the water is dark and green below the line, wet just above it, and light plays over it. Ground in the tunnel and on the roof is damp with shallow puddles
export const DAWN_SURF = /* glsl */`
float swIn = swDry(swP), swLit = 1.;
if (uVM < .5) {
  if (uSea.x > -50.) { float out1 = (1. - swIn) * step(swP.z, ${(60.5).toFixed(1)}), hh = swP.y - uSea.x, un = smoothstep(.015, -.015, hh) * out1, n = texture2D(uNoise, swP.xz * .7 + swP.y * .5).r, wet = smoothstep(.30, .04, hh + n * .16) * out1;
    diffuseColor.rgb *= mix(vec3(1.), vec3(.60, .60, .56), wet); roughnessFactor *= 1. - .45 * wet; diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(dot(diffuseColor.rgb, vec3(.3, .55, .15))), diffuseColor.rgb, .45) * vec3(.52, .66, .60), un);
    if (un > .01 && swGN.y > .3) { vec2 q = swP.xz * .23; float a = texture2D(uNoise, q + uTime * vec2(.013, .009)).b, b = texture2D(uNoise, q * 1.27 - uTime * vec2(.011, .016)).b; swLit = 1. + un * (pow(min(a, b) * 1.35, 5.) * 1.5 - .12) * exp(-swDist * .07); diffuseColor.rgb *= swLit; } }
#ifdef SW_GROUND
  if (uSea.z > 0. && swGN.y > .8 && swIn < .5) { float a = texture2D(uNoise, swP.xz * .043 + .17).r, b = texture2D(uNoise, swP.xz * .21).g, w = a * .8 + b * .2, damp = smoothstep(.36, .56, w); swPud = smoothstep(.555, .585, w) * uSea.z; diffuseColor.rgb *= mix(1., .55, damp); roughnessFactor = mix(mix(roughnessFactor, roughnessFactor * .55, damp), .05, swPud); vec2 q = (texture2D(uNoise, swP.xz * .31 + uTime * .006).rg - .5) * .012; swWN = normalize(mix(swWN, vec3(q.x, 1., q.y), swPud)); normal = normalize(swWN * swR); }
#endif
}
`;
// puddles where no mirror is drawn: the sky they would show, as far as the sky is open here
export const DAWN_PUDDLE = `if (swPud > .02 && (uTier.w < .5 || uSea.x < -50.)) { float t = (swP.z - 60.) / max(-R.z, .001); vec3 sk = uSea.x > -50. ? swRoom.rgb * .7 + swHaze(R) * step(R.z, -.001) * smoothstep(5.4, 4.2, abs(swP.x + R.x * t)) * smoothstep(5.6, 4.4, R.y * t) : swHaze(R) * mix(.25, 1., smoothstep(.05, .7, swA.w)); radiance = mix(radiance, sk, swPud); }`;
export const DAWN_FOG = /* glsl */`
if (uVM < .5) { float d1 = swDist, f = swFogAmt(swEye, swP), both = swIn * uSea.y; f *= (1. - .82 * both) * (1. - .42 * uCheap); /* in the mirror: the water puts its own fog over it once more */ vec3 hz = swHaze(-swV) * (.86 + .14 * smoothstep(4., 34., d1)); vec3 air = mix(swRoom.rgb, hz, swMix.x * (1. - both));
#ifndef SW_STATIC
  { float far = smoothstep(8., 24., d1), e = 1. - abs(dot(normal, normalize(vViewPosition))); f *= 1. - .30 * far; gl_FragColor.rgb *= 1. - .5 * far * uKeyC.w * swMix.x; gl_FragColor.rgb += hz * .10 * e * e * far; } // a dark shape in the fog, a shade clearer than the houses
#endif
  gl_FragColor.rgb = mix(gl_FragColor.rgb, air, f);
#ifdef STANDARD
  gl_FragColor.rgb += max(totalEmissiveRadiance - .8, vec3(0.)) * f * .8 * exp(-d1 * .022); // lamps and machine lights carry further than what holds them
#endif
}
`;
// ---- the sky: fog, a paler place above, and the sun as a soft disc that comes and goes ----
export function createDawnSky(G, U, HAZE) {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const own = { uDark: { value: new THREE.Vector3() }, uLit: { value: new THREE.Vector3() }, uSun: { value: 1 } };
  const m = new THREE.ShaderMaterial({ depthWrite: false, uniforms: { uNoise: U.uNoise, uTime: U.uTime, uBlast: U.uBlast, uHz: U.uHz, uHzK: U.uHzK, ...own }, vertexShader: `varying vec3 vD; void main(){ vec3 v = vec3((position.x + projectionMatrix[2][0]) / projectionMatrix[0][0], (position.y + projectionMatrix[2][1]) / projectionMatrix[1][1], -1.); vD = transpose(mat3(viewMatrix)) * v; gl_Position = vec4(position.xy, 1., 1.); }`,
    fragmentShader: /* glsl */`uniform sampler2D uNoise; uniform float uTime, uSun; uniform vec3 uDark, uLit; varying vec3 vD; ${HAZE}
    void main(){ vec3 d = normalize(vD), c = swHaze(d); float up = max(d.y, 0.); vec2 p = d.xz / (up + .30), w = uTime * vec2(.0026, .0011); float a = texture2D(uNoise, p * .055 + w).r, b = texture2D(uNoise, p * .13 - w * 1.7 + a * .10).r, n = smoothstep(.2, .8, a * .65 + b * .35), hi = smoothstep(.03, .45, up);
      c *= 1. + (n - .5) * .20 * hi; c = mix(c, c * uLit, n * hi * .6); c = mix(c, c * uDark, (1. - n) * hi * .5);
      float s = dot(d, SUN), veil = mix(.45, 1., 1. - n) * uSun, r = acos(clamp(s, -1., 1.)); c += (vec3(1.55, 1.30, .92) * smoothstep(.034, .026, r) + vec3(.62, .46, .26) * exp(-r * 22.) + vec3(.22, .16, .09) * exp(-r * 5.)) * veil; // disc 1.7 degrees across its half, then two halos
      gl_FragColor = vec4(c, 1.); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 1000; o.name = 'sky'; G.scene.add(o);
  return { mesh: o, own, blast() {}, update() { const t = U.uTime.value; own.uSun.value = .82 + .18 * Math.sin(t * .13) * Math.sin(t * .071 + 1); } };
}
// ---- lights in the fog: the lamps in the three windows, machine eyes, Button. A small bright core and a wide soft one; they are seen before what carries them ----
export function createBeacons(G, U, windows) {
  const N = 40, quad = new THREE.PlaneGeometry(1, 1), g = new THREE.InstancedBufferGeometry(); g.index = quad.index; g.setAttribute('position', quad.attributes.position); g.instanceCount = N; const at = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4), co = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); for (const a of [at, co]) a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('ip', at); g.setAttribute('ic', co);
  const uMir = { value: 0 }, mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { uMir }, // ip.w = size in metres, ic.a = how far it is pulled towards the eye, so that its own housing never cuts it
    vertexShader: `uniform float uMir; attribute vec4 ip, ic; varying vec2 vUv; varying vec3 vC; varying float vW; void main(){ vW = step(3., ic.a); vUv = position.xy * 2.; vec4 v = viewMatrix * vec4(ip.xyz, 1.); float d = length(v.xyz); vC = ic.rgb * (1. + uMir * 1.5); v.xyz += normalize(-v.xyz) * min(ic.a, d * .4); v.xy += position.xy * ip.w; gl_Position = projectionMatrix * v; gl_Position.z = min(gl_Position.z, gl_Position.w * .9999); if (ip.w <= 0.) gl_Position = vec4(2., 2., 2., 1.); }`,
    fragmentShader: `varying vec2 vUv; varying vec3 vC; varying float vW; void main(){ float r = length(vUv), a = max(0., 1. - r); if (vW > .5) { float k = a * a * (1. + 2. * r) * vC.r; gl_FragColor = vec4(vC / max(vC.r, 1e-4) * k, k * .92); return; } gl_FragColor = vec4(vC * a * a * (.16 + exp(-r * r * 60.) * 4. + exp(-r * r * 9.) * .5), 0.); }` })); mesh.frustumCulled = false; mesh.renderOrder = 6; mesh.name = 'beacons'; G.scene.add(mesh);
  const near = Array.from({ length: 6 }, () => ({ p: new THREE.Vector4(), c: new THREE.Vector3() })); let n = 0, m = 0; const cam = new THREE.Vector3();
  const put = (x, y, z, size, r, gg, b, k, pull) => { if (n >= N) return; at.setXYZW(n, x, y, z, size); co.setXYZW(n++, r * k, gg * k, b * k, pull); };
  const RED = { r: 1, g: .035, b: .02 }, head = {};
  return { mesh, uMir, near, update(on) {
    n = m = 0; cam.copy(G.camera.position); const t = U.uTime.value; for (const q of near) q.p.w = 0; if (on !== false) {
      if (on !== 'roof') for (const w of windows) { const dx = cam.x - w.p[0], dz = cam.z - w.p[2], d = Math.hypot(dx, dz), face = Math.max(0, (dx * w.dir[0] + dz * w.dir[2]) / (d + .1)), k = Math.exp(-d * .030) * w.k * U.uLamps.value.getComponent(w.home) * (.94 + .06 * Math.sin(t * 7 + w.p[0]) * Math.sin(t * 3.1)); if (d > 78) continue;
        const s = .25 + .75 * Math.min(1, face * 3); put(w.p[0], w.p[1], w.p[2], 2.4 + d * .09, 1, .56, .20, k * 1.5 * s * Math.min(1, d / 5), .5); put(w.p[0], w.p[1] + .4, w.p[2], 7 + d * .16, 1, .60, .28, k * .55 * s * Math.min(1, d / 14), 1.6); put(w.c[0], 10.5, w.c[1], 22 + d * .12, 1, .66, .36, .95 * w.k * U.uLamps.value.getComponent(w.home) * Math.exp(-d * .010) * Math.min(1, Math.max(0, d - 10) / 22), 5); if (m < 6 && face > .1 && d < 26) { near[m].p.set(w.p[0], w.p[1], w.p[2], 1); near[m++].c.set(1.6 * k * s, .85 * k * s, .3 * k * s); } }
      for (const e of G.enemies?.list || []) { const B = e.body; if (!B || e.ghost || e.off || !B.glowMat) continue; const rig = B.rig, id = head[e.pool] ??= rig?.idx?.eye ?? rig?.idx?.head ?? 0, P = B.P?.[id]; if (!P) continue; const S = B.s || 1, x = P.x * S, y = P.y * S + (e.pool === 'sentinel' ? .1 : 0), z = P.z * S, d = Math.hypot(x - cam.x, y - cam.y, z - cam.z); if (d > 62 || d < 3) continue;
        const c = B.glowMat.emissive || RED, yaw = e.anim?.yaw ?? e.yaw ?? 0, face = (-(cam.x - x) * Math.sin(yaw) - (cam.z - z) * Math.cos(yaw)) / d, live = Math.min(1, B.glowMat.emissiveIntensity / 2.4), k = live * (.22 + .78 * Math.max(0, Math.min(1, .35 + face))) * Math.exp(-d * .026) * Math.min(1, (d - 3) / 9); if (k < .01) continue; const mx = Math.max(c.r, c.g, c.b, .01);
        put(x, y, z, .55 + d * .036, c.r / mx, c.g / mx, c.b / mx, k * 3.2, .35); put(x, y, z, 1.6 + d * .07, c.r / mx, c.g / mx, c.b / mx, k * .8, .6); if (m < 6 && d < 45) { near[m].p.set(x, y, z, 1); near[m++].c.set(c.r / mx * k * 2, c.g / mx * k * 2, c.b / mx * k * 2); } }
      for (const p of G.people?.list || []) if (p.kind === 'scout' && p.state !== 'gone') { const d = p.pos.distanceTo(cam), k = (.35 + .65 * (p.lamp || 0)) * Math.exp(-d * .018) * Math.min(1, d / 9); put(p.pos.x, p.alt, p.pos.z, .7 + d * .05, 1, .72, .18, k * 3, .4); put(p.pos.x, p.alt, p.pos.z, 2 + d * .1, 1, .70, .22, k * .7, .6); }
    } for (let i = n; i < N; i++) at.setXYZW(i, 0, 0, 0, 0); at.needsUpdate = co.needsUpdate = true; } };
}
// ---- picture: softer than the night. Pale, a little green in the shade, gold where the sun gets through, light that spreads in the damp air ----
export const GRADE = [
  ['col = mix(col, b, .085) + b * .035', 'col = mix(col, b, .15) + b * .03'],
  ['* .52; col *= v;', '* .07; col *= v;'],
  ['t = mix(t, t * t * (3. - 2. * t), .22)', 't = mix(t, t * t * (3. - 2. * t), .24)'],
  ['t = mix(vec3(l), t, 1.12); t *= mix(vec3(.90,1.01,1.07), vec3(1.05,1.,.93), smoothstep(.05, .62, l));', 't = mix(vec3(l), t, 1.14); t *= mix(vec3(.93,1.01,1.03), vec3(1.025,1.,.965), smoothstep(.10, .80, l));'],
];
// fog light: denser air than the night's, in slow banks that lie on the water, so the sun draws shafts between the houses
export const VOLUME = [
  ['float D = min(z * il, 62.);', 'float D = min(z * il, 44.);'],
  ['float dens = (.0065 + .012 * exp(-max(p.y, 0.) * .30)) * (.45 + 1.1 * textureLod(uNoise, p.xz * .021 + p.y * .03 + uTime * vec2(.006, .003), 0.).r);', 'float dens = (.008 + .012 * exp(-max(p.y, 0.) * .28)) * (.15 + 1.7 * smoothstep(.2, .8, textureLod(uNoise, p.xz * .019 + p.y * .035 + uTime * vec2(.0031, .0014), 0.).r * .7 + textureLod(uNoise, p.zx * .047 - p.y * .05 - uTime * vec2(.0026, .0043), 0.).r * .3));'],
];
// ---- the lamp of a home goes out when its people have left: `lamp:out {id}`, back with `lamp:on {id}` or a new game. Its lamps, its window, its glow in the fog and its bounced light follow one number ----
export function createLamps(G, U, L) {
  const v = U.uLamps.value, want = [1, 1, 1], t = [9, 9, 9], own = HOMES.map(h => L.filter(l => /^(lm|wn)/.test(l.id) && l.id.toLowerCase().includes(h))); for (const o of own) for (const l of o) l.dim = 1;
  const go = (id, k) => { const i = HOMES.indexOf(id); if (i >= 0 && want[i] !== k) { want[i] = k; t[i] = 0; } }; G.events.on('lamp:out', e => go(e.id, 0)); G.events.on('lamp:on', e => go(e.id, 1)); G.events.on('mission:stage', e => { if (e.stage <= 1) HOMES.forEach(h => go(h, 1)); });
  Object.defineProperty(U, 'lamps', { enumerable: false, value: dt => { for (let i = 0; i < 3; i++) { if (t[i] > 3) continue; t[i] += dt; const s = Math.min(1, t[i] / 1.4), k = want[i] ? s : t[i] < .9 ? (1 - s * .6) * (Math.sin(t[i] * 47) > -.3 ? 1 : .35) : Math.max(0, .36 * (1 - (t[i] - .9) / .5)); v.setComponent(i, k); for (const l of own[i]) l.dim = k; } } }); // it gutters, then it is out
}
