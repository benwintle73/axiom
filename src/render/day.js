import * as THREE from 'three';
// Chapter 4: a clear early morning. One sun with its own cascaded shadow maps that follow the camera, a photographed sky (tools/country_sky.py), thin haze, light through leaves and grass,
// slow cloud shade. The same hooks as metro.js: `edits` replaces pieces of the shared shader, nothing here is ever loaded by another chapter.
export const NC = 3, SKYK = .45; // cascades; the photograph's brightness in the units of the game
const cut = (s, a, b) => { if (!s.includes(a)) console.warn('render: day hook missing', a.slice(0, 60)); return s.replace(a, () => b); };
const HAZE_DAY = /* glsl */`
uniform vec4 uBlast, uHzK; uniform vec3 uHz[4], uSunD;
vec3 swHaze(vec3 d){ float up = max(d.y, 0.), s = clamp(.5 + .5 * dot(normalize(d.xz + 1e-5), uHzK.xy), 1e-4, 1.), t = clamp(.5 + .5 * dot(d, uSunD), 1e-4, 1.);
  return mix(uHz[0], uHz[1], exp(-up * 3.2)) + uHz[2] * pow(s, uHzK.z) * exp(-up * 3.) + uHz[3] * pow(t, uHzK.w); }
`;
// where a point lies in the cascades, and how much sun gets there. Used by surfaces, by the fog light and by the contact shadows
export const SUN = /* glsl */`
uniform highp sampler2DShadow uSunS; uniform mat4 uSunM[${NC}]; uniform vec4 uSunT[${NC}]; uniform vec3 uSunC;
int swCas(vec3 p, out vec3 c){ for (int i = 0; i < ${NC}; i++) { if (uSunT[i].z <= 0.) continue; c = (uSunM[i] * vec4(p, 1.)).xyz; if (all(lessThan(abs(c - .5), vec3(.485)))) return i; } return -1; }
float swSun1(vec3 p){ vec3 c; int i = swCas(p, c); if (i < 0) return 1.; return textureLod(uSunS, vec3(uSunT[i].xy + c.xy * uSunT[i].z, c.z - .0002), 0.); }
`;
export const CLOUD = `float swCloud(vec2 p){ return mix(.42, 1., smoothstep(.30, .52, textureLod(uNoise, p * .0031 + uTime * vec2(.0011, .0006), 0.).r)); }`;
const MIST = `float swMist(vec3 p){ float r = p.z + 107.5, w = smoothstep(-96., -84., p.z) * smoothstep(-36., -50., p.z); return (.55 * exp(-r * r * .006) + .30 * w + .10) * exp(-max(p.y, 0.) * .55); }`;
export const SUNSH = `// taps on a disc whose size is in metres, so a shadow is equally soft in every cascade that can show it; the seam between two cascades is dithered
float swSunSh(vec3 p, vec3 gn, float nl, float far, int taps){ vec3 c; float ig = swIGN(gl_FragCoord.xy); int i = -1; for (int k = 0; k < ${NC}; k++) { if (uSunT[k].z <= 0.) continue; vec3 q = p + gn * uSunT[k].w * (1.1 + 2.2 * (1. - nl)); c = (uSunM[k] * vec4(q, 1.)).xyz; vec3 e = abs(c - .5); if (max(e.x, e.y) < .49 - .05 * ig && e.z < .5) { i = k; break; } }
  if (i < 0) return far; vec4 T = uSunT[i]; vec2 lo = T.xy + .0006, hi = T.xy + T.z - .0006, uv = T.xy + c.xy * T.z; float z = c.z - .00022, wp = i == 0 ? .030 : i == 1 ? .075 : .24, rad = max(wp / (T.w * float(textureSize(uSunS, 0).x)), 1.1 / float(textureSize(uSunS, 0).x));
  if (taps <= 1) return texture(uSunS, vec3(clamp(uv, lo, hi), z)); taps = min(taps + 2, 14); float ph = ig * 6.2832, s = 0.; for (int k = 0; k < taps; k++) { float r = sqrt((float(k) + .5) / float(taps)) * rad, a = float(k) * 2.399963 + ph; s += texture(uSunS, vec3(clamp(uv + vec2(cos(a), sin(a)) * r, lo, hi), z)); } return s / float(taps); }
`;
const PARS = `${SUN}
uniform sampler2D uCan; uniform vec4 uCanR; ${CLOUD}
float swCanopy(vec3 p){ return texture(uCan, (p.xz - uCanR.xy) * uCanR.zw).r * smoothstep(10., 3., p.y); }
${SUNSH}`;
export const edits = {
  pick: ['uSunS', 'uSunM', 'uSunT', 'uSunC', 'uSunD'],
  haze: HAZE_DAY,
  pars: s => cut(s, 'ivec2 swCell(vec3 wp)', PARS + 'ivec2 swCell(vec3 wp)'),
  lights: s => cut(s, 'for (int i = 0; i < NF; i++) { if (uFC', /* glsl */`float swSunl = 0.; if (uVM < .5 && swMix.x > .02) {
  float nl = dot(swWN, uSunD), gl = dot(swGN, uSunD);
#ifdef SW_LEAF
  float sh = swSunSh(swP, swGN, 1., swL1.w, uCheap > .5 ? 1 : min(int(uTier.y), 6)) * swCloud(swP.xz) * swMix.x, th = pow(max(dot(-swV, uSunD), 0.), 5.); swSunl = sh;
  float fr = max(nl * .75 + .25, 0.); SW_ADD(uSunD, uSunC * sh * fr / max(nl, .12) * step(.0, nl)) reflectedLight.directDiffuse += uSunC * sh * diffuseColor.rgb * vec3(1.05, 1.15, .42) * SW_THIN * (.30 * max(.35 - nl, 0.) + .62 * th);
#else
  if (nl > 0. && gl > -.12) { float sh = swSunSh(swP, swGN, clamp(gl, 0., 1.), swL1.w, uCheap > .5 ? 1 : int(uTier.y)) * swCloud(swP.xz) * swMix.x * smoothstep(-.12, .06, gl); swSunl = sh; if (sh > .003) { SW_ADD(uSunD, uSunC * sh) } }
#endif
}
for (int i = 0; i < NF; i++) { if (uFC`),
  // sky light from above, light off the grass from below, less of both under the trees
  indirect: s => cut(cut(s, 'vec3 S = swSky.rgb * swA.w * (.62 + .38 * nn.y);', 'float cn = swCanopy(swP), op = swA.w * (1. - .70 * cn); vec3 S = swSky.rgb * op * (.56 + .44 * nn.y) + uSunC * vec3(.050, .056, .026) * op * (.5 - .5 * nn.y);'), 'uKeyC.rgb * swL1.w * .25', 'uSunC * swSunl * .10'),
  fog: s => cut(s, s.slice(s.indexOf('  { float far = smoothstep(8., 24.'), s.indexOf('#endif\n  gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(swRoom')), '  f *= 1. - .25 * smoothstep(8., 24., length(vViewPosition));\n'),
  // the air: thin haze everywhere, mist in the wood and over the river, and the sun drawn through it
  vol: [['uniform float uTime, uSteps; varying vec2 vUv;', `uniform float uTime, uSteps; varying vec2 vUv; ${SUN}\nuniform vec3 uSunD; ${CLOUD} ${MIST}`], ['float D = min(z * il, 62.);', 'float D = min(z * il, 84.);'],
    ['float dens = (.0065 + .012 * exp(-max(p.y, 0.) * .30)) * (.45 + 1.1 * textureLod(uNoise, p.xz * .021 + p.y * .03 + uTime * vec2(.006, .003), 0.).r);', 'float dens = .0011 + .030 * swMist(p) * smoothstep(.25, .75, textureLod(uNoise, p.xz * .017 + p.y * .03 + uTime * vec2(.0024, .0012), 0.).r * .7 + textureLod(uNoise, p.zx * .051 - uTime * vec2(.0021, .0034), 0.).r * .3);'],
    ['for (int k = 0; k < 4; k++) if (uFC[k].w > 0.)', '{ float c = dot(rd, uSunD); L += (uSunC * swSun1(p) * swCloud(p.xz) * (.050 + .10 * pow(max(c, 0.), 4.) + .28 * pow(max(c, 0.), 18.)) + vec3(.030, .040, .055)) * step(p.z, uSplit); }\n        for (int k = 0; k < 4; k++) if (uFC[k].w > 0.)']],
  grade: [
    ['vec2 ca = c * r2 * .0052;', 'vec2 ca = c * r2 * .0011;'], // against a bright sky every twig would get a purple edge
    ['col = mix(col, b, .085) + b * .035', 'col = mix(col, b, .075) + b * .02'], ['* .52; col *= v;', '* .16; col *= v;'], ['t = mix(t, t * t * (3. - 2. * t), .22)', 't = mix(t, t * t * (3. - 2. * t), .30)'],
    ['t = mix(vec3(l), t, 1.12); t *= mix(vec3(.90,1.01,1.07), vec3(1.05,1.,.93), smoothstep(.05, .62, l));', 't = mix(vec3(l), t, 1.10); t *= mix(vec3(.94,1.,1.05), vec3(1.035,1.,.95), smoothstep(.06, .70, l));'],
  ],
  // contact shadows towards the sun (temporal.js)
  contact: { pars: `${SUN}\nuniform vec3 uSunD;`, code: '{ float e = max(dot(wn, uSunD), 0.) * dot(uSunC, vec3(.33)); if (e > .01) { e *= swSun1(wp + wn * .03); sum += e + .25; if (e > best) { best = e; L = uSunD; near = 9.; } } }' },
};
export function dayUniforms(U, L) {
  const s = L.lights.find(l => l.id === 'sun'), d = new THREE.Vector3(s.p[0] - s.t[0], s.p[1] - s.t[1], s.p[2] - s.t[2]).normalize(), f = a => a.map(() => new THREE.Vector4());
  Object.assign(U, { uSunD: { value: d }, uSunC: { value: new THREE.Vector3(4.6, 3.86, 2.72) }, uSunS: { value: null }, uSunM: { value: Array.from({ length: NC }, () => new THREE.Matrix4()) }, uSunT: { value: f([...Array(NC)]) }, uCan: { value: canopy(L) }, uCanR: { value: new THREE.Vector4(-48, -206, 1 / 96, 1 / 242) } });
}
// how thick the leaves are overhead: a soft map of the wood
function canopy(L) {
  const W = 192, H = 484, a = new Float32Array(W * H); for (const [x, z, r = 2.9] of L.wood) { const R = r + 1.6, i0 = Math.floor((x - R + 48) * 2), i1 = Math.ceil((x + R + 48) * 2), k0 = Math.floor((z - R + 206) * 2), k1 = Math.ceil((z + R + 206) * 2); for (let k = Math.max(0, k0); k < Math.min(H, k1); k++) for (let i = Math.max(0, i0); i < Math.min(W, i1); i++) { const d = Math.hypot(i / 2 - 48 - x, k / 2 - 206 - z) / R; if (d < 1) a[k * W + i] += (1 - d * d) * .85; } }
  const u = new Uint8Array(W * H); for (let i = 0; i < u.length; i++) u[i] = 255 * (1 - Math.exp(-a[i] * 1.1)); const t = new THREE.DataTexture(u, W, H, THREE.RedFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
// ---- the sun's shadow maps ----
export function createSun(G, U, o = {}) { // o: another chapter's reach (rad), rhythm (every), and a light that can stand anywhere (free)
  const R = G.renderer, S = G.mobile ? 1024 : 2048, RAD = o.rad || (G.mobile ? [17, 62, 0] : [13, 44, 150]), EVERY = o.every || (G.mobile ? [1, 3, 9] : [1, 2, 7]), D = U.uSunD.value, depth = new THREE.DepthTexture(S * 2, S * 2, THREE.UnsignedIntType); depth.compareFunction = THREE.LessEqualCompare; depth.minFilter = depth.magFilter = THREE.LinearFilter;
  const rt = new THREE.WebGLRenderTarget(S * 2, S * 2, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depthTexture: depth, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); rt.scissorTest = true; U.uSunS.value = depth;
  const plain = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide, fog: false }), cuts = new Map(), bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
  const matOf = m => { const one = q => q.userData.sunMat || (!q.alphaTest ? plain : cuts.get(q) || (cuts.set(q, new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide, map: q.map, alphaTest: q.alphaTest * .8, fog: false })), cuts.get(q))); return Array.isArray(m) ? m.map(one) : one(m); };
  const cams = RAD.map(r => { const c = new THREE.OrthographicCamera(-r, r, r, -r, 1, 420); c.layers.set(11); return c; }), c0 = new THREE.Vector3(), rx = new THREE.Vector3(), uy = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), clear = new THREE.Color(), axes = () => { rx.crossVectors(up, D).normalize(); uy.crossVectors(D, rx).normalize(); }; axes();
  let list = [], scanT = 0, n = 0; const far = new Set();
  function scan() { for (const o of list) o.layers.disable(11); /* what no longer casts must not be drawn with its own material into the map it reads */ list = []; const walk = o => { if (o === G.camera) return; if (o.isMesh && o.castShadow && !(!o.material.length && o.material.transparent)) { o.layers.enable(11); list.push(o); } for (const c of o.children) walk(c); }; walk(G.scene); }
  function cascade(i) {
    const r = RAD[i], T = U.uSunT.value[i]; if (!r) { T.z = 0; return; } const C = G.camera, cam = cams[i], tx = r * 2 / S, f = G.player.forward; c0.set(C.position.x + f.x * r * .62, 0, C.position.z + f.z * r * .62); if (i === 2 && !o.free) c0.z = Math.max(-150, Math.min(-20, c0.z));
    const a = Math.round(c0.dot(rx) / tx) * tx, b = Math.round(c0.dot(uy) / tx) * tx, d = c0.dot(D); cam.position.set(0, 0, 0).addScaledVector(rx, a).addScaledVector(uy, b).addScaledVector(D, d + 210); cam.up.copy(uy); cam.lookAt(cam.position.x - D.x, cam.position.y - D.y, cam.position.z - D.z); cam.updateMatrixWorld();
    G.level.shade?.(cam); const x = (i & 1) * S, y = (i >> 1) * S; rt.viewport.set(x, y, S, S); rt.scissor.copy(rt.viewport); R.setRenderTarget(rt); R.render(G.scene, cam); U.uSunM.value[i].multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).premultiply(bias); T.set(x / S / 2, y / S / 2, .5, tx);
  }
  const can = U.uCan?.value.image, shade = (x, z) => { const i = Math.round((x + 48) * 2), k = Math.round((z + 206) * 2); return i < 0 || k < 0 || i >= can.width || k >= can.height ? 0 : can.data[k * can.width + i] / 255; };
  return {
    // an eye under trees opens: how much, by how thick the leaves are here and where one looks
    eye() { const p = G.camera.position, f = G.player.forward; let s = 0; for (const [d, w] of [[0, .3], [4, .3], [9, .25], [16, .15]]) for (const q of [-2, 2]) s += w * .5 * shade(p.x + f.x * d - f.z * q, p.z + f.z * d + f.x * q); return 1 + .95 * Math.min(1, s * 1.25); },
    rt, scan, cams, now: true,
    render(dt, all) {
      if ((scanT -= dt) <= 0 || all || this.now) { scanT = .6; scan(); } const todo = RAD.map((_, i) => all || this.now || n % EVERY[i] === (i ? 1 : 0)); n++; this.now = false; if (o.free) axes(); const was = list.map(o => { const m = o.material; o.material = matOf(m); return m; });
      const au = G.scene.matrixWorldAutoUpdate; try { todo.forEach((v, i) => { if (v) { cascade(i); G.scene.matrixWorldAutoUpdate = false; } }); } finally { list.forEach((o, i) => { o.material = was[i]; }); G.scene.matrixWorldAutoUpdate = au; }
    },
  };
}
// ---- the sky ----
export async function createDaySky(G, U) {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const t = await new THREE.TextureLoader().loadAsync(`${G.assetBase}${G.mobile ? '' : 'hd/'}textures/mc4_sky.webp`); t.wrapS = THREE.RepeatWrapping; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter;
  const own = { uDark: { value: new THREE.Vector3() }, uLit: { value: new THREE.Vector3() }, tSky: { value: t } };
  const m = new THREE.ShaderMaterial({ depthWrite: false, uniforms: { uBlast: U.uBlast, uHz: U.uHz, uHzK: U.uHzK, uSunD: U.uSunD, uSunC: U.uSunC, ...own }, vertexShader: `varying vec3 vD; void main(){ vec3 v = vec3((position.x + projectionMatrix[2][0]) / projectionMatrix[0][0], (position.y + projectionMatrix[2][1]) / projectionMatrix[1][1], -1.); vD = transpose(mat3(viewMatrix)) * v; gl_Position = vec4(position.xy, 1., 1.); }`,
    fragmentShader: /* glsl */`uniform sampler2D tSky; uniform vec3 uSunC; varying vec3 vD; ${HAZE_DAY}
    void main(){ vec3 d = normalize(vD); float el = asin(clamp(d.y, -1., 1.)) / 1.5708, az = atan(d.x, -d.z) / 6.2832; vec3 c = pow(textureLod(tSky, vec2(az, max(el, .004)), 0.).rgb, vec3(2.4)) * ${(6 * SKYK).toFixed(3)};
      float s = dot(d, uSunD), r = acos(clamp(s, -1., 1.)); c = mix(c, swHaze(d), .92 * exp(-max(d.y, 0.) * 16.)); c += uSunC * (9. * smoothstep(.0125, .0095, r) + .42 * exp(-r * 26.) + .10 * exp(-r * 7.));
      gl_FragColor = vec4(c, 1.); }` });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 1000; o.name = 'sky'; G.scene.add(o); return { mesh: o, own, blast() {}, update() {} };
}
