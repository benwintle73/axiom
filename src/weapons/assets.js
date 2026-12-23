import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
// Loads the baked weapon atlases and builds the PBR materials. Everything goes through stock Physical materials (the lighting hook sits on them).
const tex = async (G, f, srgb) => { const t = await new THREE.TextureLoader().loadAsync(G.assetBase + 'models/' + f); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t; };

// The GLB is stored gzipped ; some hosts already unpack it on the way, so look at the first bytes.
async function model(G, name = 'weapons') {
  const file = G.mobile ? `mobile/models/${name}_pack.bin` : `models/${name}_glb.bin`, r = await fetch(G.assetBase + file); if (!r.ok) throw new Error(file + ' ' + r.status); let b = await r.arrayBuffer(); const h = new Uint8Array(b, 0, 2);
  if (h[0] === 0x1f && h[1] === 0x8b) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  return new GLTFLoader().parseAsync(G.mobile ? unpack(b) : b, '');
}
// Phone meshes (tools/blender/weapons_mobile.py): byte planes of zigzag differences, one stream per accessor, back into a plain GLB.
function unpack(b) {
  const u = new Uint8Array(b), hl = new DataView(b).getUint32(0, true), { gltf, bytes, streams } = JSON.parse(new TextDecoder().decode(u.subarray(4, 4 + hl))); let p = 4 + hl;
  let j = new TextEncoder().encode(JSON.stringify(gltf)); const jl = (j.length + 3) & ~3, bl = (bytes + 3) & ~3, out = new ArrayBuffer(28 + jl + bl), d = new DataView(out), o8 = new Uint8Array(out), base = 28 + jl;
  [0x46546C67, 2, out.byteLength, jl, 0x4E4F534A].forEach((v, i) => d.setUint32(i * 4, v, true)); o8.fill(32, 20, 20 + jl); o8.set(j, 20); d.setUint32(20 + jl, bl, true); d.setUint32(24 + jl, 0x004E4942, true);
  for (const [o, n, c, w, st] of streams) {
    if (w < 0) { o8.set(u.subarray(p, p + n * c * 4), base + o); p += n * c * 4; continue; }
    const t = n * c, size = st === -5121 ? 1 : st === -5123 ? 2 : 4;
    for (let k = 0, q = p; k < c; k++) for (let i = 0, x = 0; i < n; i++, q++) { let z = u[q]; if (w > 1) z |= u[q + t] << 8; if (w > 2) z |= u[q + 2 * t] << 16; x += z & 1 ? -(z + 1) / 2 : z / 2; const a = base + o + (i * c + k) * size; st > 0 ? d.setFloat32(a, x * st, true) : size === 1 ? o8[a] = x : size === 2 ? d.setUint16(a, x, true) : d.setUint32(a, x, true); }
    p += t * w;
  }
  return out;
}

const maps = (G, n) => Promise.all([tex(G, `weapons_${n}_col.webp`, true), tex(G, `weapons_${n}_orm.webp`), tex(G, `weapons_${n}_nrm.webp`)]);
// look per atlas: tint, normal strength, and a thin glaze over the white ceramic
const LOOK = { vk: { k: .60, n: 1, coat: .55 }, bk: { k: 1.25, n: 1 }, pg: { k: .95, n: 1 }, hand: { k: .95, n: 1.1 } };
// Desktop: fine grain laid over the atlases, so what is held a hand's breadth from the eye reads as leather, canvas, skin and handled metal.
// The hand atlas says what is what by its colour: skin is warm and light, the glove warm and dark, the sleeve green, the tape grey.
const HAND = /* glsl */`{ float q = diffuseColor.r / max( diffuseColor.g, .002 ), sk = smoothstep( 1.25, 1.5, q ) * smoothstep( .14, .24, diffuseColor.r ), gl = smoothstep( 1.25, 1.5, q ) * ( 1. - smoothstep( .14, .24, diffuseColor.r ) ), cl = 1. - sk - gl;
  vec3 a = texture2D( gLeather, vMapUv * 3.1 ).rgb - .5, b = texture2D( gCloth, vMapUv * 2.2 ).rgb - .5, c = texture2D( gLeather, vMapUv.yx * 9. ).rgb - .5; gN = a.xy * gl * 1.5 + b.xy * cl * 1.3 + c.xy * sk * .55; float h = a.b * gl * 1.1 + b.b * cl * 1.2 + c.b * sk * .35;
  diffuseColor.rgb *= 1. + h * .75; gR = - h * .22 * gl + h * .1 * cl - .10 * sk; float bl = texture2D( gLeather, vMapUv * .9 ).b - .5; diffuseColor.rgb *= mix( vec3( 1. ), vec3( 1. + bl * .25, 1. - bl * .22, 1. - bl * .25 ), sk ); diffuseColor.rgb *= mix( vec3( 1. ), vec3( .80, .72, .68 ), sk ); }`; // working hands: darker, blotched
const GUN = /* glsl */`{ vec3 a = texture2D( gMetal, vMapUv * 3.3 ).rgb - .5, b = texture2D( gMetal, vMapUv.yx * 9.7 + .3 ).rgb - .5; gN = a.xy * .22 + b.xy * .16; float h = a.b * .6 + b.b * .4; gR = h * .30; diffuseColor.rgb *= 1. + h * .16 - .10 * smoothstep( .10, .34, a.b ); }`;
async function grain(G, mats) {
  const T = await Promise.all(['leather', 'cloth', 'metal'].map(async n => { const t = await new THREE.TextureLoader().loadAsync(`${G.assetBase}hd/textures/grain_${n}.webp`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; })), at = (f, a, b) => { if (!f.includes(a)) console.warn('weapon grain: missing', a); return f.replace(a, () => b); };
  for (const n in mats) { if (!mats[n].isMeshStandardMaterial) continue; const code = n === 'hand' ? HAND : GUN, m = mats[n]; m.onBeforeCompile = sh => { Object.assign(sh.uniforms, { gLeather: { value: T[0] }, gCloth: { value: T[1] }, gMetal: { value: T[2] } }); let f = sh.fragmentShader;
    f = at(f, '#include <common>', '#include <common>\nuniform sampler2D gLeather, gCloth, gMetal; vec2 gN; float gR;'); f = at(f, '#include <map_fragment>', '#include <map_fragment>\n' + code); f = at(f, '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = clamp( roughnessFactor + gR, .06, 1. );');
    f = at(f, '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize( normal + tbn[0] * gN.x - tbn[1] * gN.y );'); sh.fragmentShader = f; }; m.customProgramCacheKey = () => 'grain' + (n === 'hand'); if (m.isMeshPhysicalMaterial) { m.clearcoat *= .6; m.clearcoatRoughness = .28; } }
}
export async function loadAssets(G) {
  const names = Object.keys(LOOK), [glb, info, ...T] = await Promise.all([model(G), fetch(G.assetBase + 'models/weapons.json').then(r => r.json()), ...names.map(n => maps(G, n))]), mats = {}, world = {};
  names.forEach((n, i) => {
    const [map, orm, normalMap] = T[i], L = LOOK[n], o = { map, aoMap: orm, roughnessMap: orm, metalnessMap: orm, normalMap, roughness: 1, metalness: 1 }, make = (C, name, x) => { const m = new C({ name, ...o, ...x }); m.color.setScalar(L.k); m.normalScale.set(L.n, -L.n); m.userData.noWet = true; return m; }; // glTF uv: v runs down
    mats[n] = L.coat ? make(THREE.MeshPhysicalMaterial, 'weapon_' + n, { clearcoat: L.coat, clearcoatRoughness: .16 }) : make(THREE.MeshStandardMaterial, 'weapon_' + n); if (n !== 'hand') world[n] = make(THREE.MeshStandardMaterial, 'weapon_world_' + n);
  });
  if (!G.mobile && G.settings.quality !== 'low') await grain(G, mats);
  const nodes = {}; glb.scene.traverse(o => { if (o.name) nodes[o.name] = o; });
  mats.pulse = new THREE.MeshBasicMaterial({ name: 'pulse_light', color: new THREE.Color(.5, 2.4, 4.2), fog: false }); mats.pulse.userData.noWet = true;
  return { nodes, info, mats, world };
}

// Ammo readouts, redrawn only when something changes. Carbine: a calm public-service display, white on ink, every round a dot. Shotgun: amber blocks you can read with your ears ringing.
export class Readout {
  constructor(w, h, mode) { // mode: carbine | shotgun
    this.c = document.createElement('canvas'); this.c.width = w; this.c.height = h; this.g = this.c.getContext('2d'); this.mode = mode; const t = this.t = new THREE.CanvasTexture(this.c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 8;
    this.mat = new THREE.MeshBasicMaterial({ name: 'readout_' + mode, map: t, color: new THREE.Color(1.9, 1.9, 1.9), fog: false }); this.mat.userData.noWet = true; this.key = '';
  }
  // numerals from round-ended strokes, so they look the same on every machine
  digit(x, y, w, h, n, t) {
    const g = this.g, r = w * .5, m = h * .5; g.lineWidth = t; g.lineCap = g.lineJoin = 'round'; g.beginPath(); const M = (a, b) => g.moveTo(x + a, y + b), L = (a, b) => g.lineTo(x + a, y + b), A = (cx, cy, rr, a, b, c) => g.arc(x + cx, y + cy, rr, a * Math.PI, b * Math.PI, c), q = r * .98, lo = h - q;
    if (n === 0) { A(r, q, r, 1, 2); L(w, lo); A(r, lo, r, 0, 1); g.closePath(); } else if (n === 1) { M(w * .22, h * .17); L(w * .62, 0); L(w * .62, h); } else if (n === 2) { A(r, q, r, 1.08, 2.12); g.quadraticCurveTo(x + w * .94, y + h * .58, x, y + h); L(w, h); }
    else if (n === 3) { M(w * .04, 0); L(w * .96, 0); L(w * .44, h * .41); A(r * .96, lo, r, 1.5, 2.86); } else if (n === 4) { M(w * .72, h); L(w * .72, 0); L(0, h * .70); L(w * 1.02, h * .70); } else if (n === 5) { M(w * .94, 0); L(w * .14, 0); L(w * .06, h * .44); A(r * .94, lo, r, 1.27, 2.84); }
    else if (n === 6) { M(w * .80, 0); g.quadraticCurveTo(x + w * .02, y + h * .34, x, y + lo); A(r, lo, r, 1, 3); } else if (n === 7) { M(0, 0); L(w, 0); L(w * .34, h); } else if (n === 8) { const k = h * .235; A(r, k, k * .98, .5, 2.5); M(r, k * 2); A(r, h - r * .98, r, 1.5, 3.5); } else { M(w * .20, h); g.quadraticCurveTo(x + w * .98, y + h * .66, x + w, y + q); A(r, q, r, 0, 2); }
    g.stroke();
  }
  draw(mag, size, reserve, state) {
    const key = `${mag}|${reserve}|${state}`; if (key === this.key) return; this.key = key; const { g, c } = this, W = c.width, H = c.height, low = mag <= size * .25, F = '"Helvetica Neue",Helvetica,Arial,sans-serif'; g.globalAlpha = 1; g.textBaseline = 'middle';
    if (this.mode === 'carbine') {
      const ink = low ? '#ffa04a' : '#e9f6ff', dim = low ? '#c9702a' : '#7fb8d8', bg = g.createLinearGradient(0, 0, W, H); bg.addColorStop(0, '#071420'); bg.addColorStop(1, '#030a12'); g.fillStyle = bg; g.fillRect(0, 0, W, H); g.strokeStyle = g.fillStyle = ink;
      const dh = H * .50, dw = dh * .56, x0 = W * .155, y0 = H * .20; g.save(); g.shadowColor = low ? '#ff7a20' : '#5fb6ff'; g.shadowBlur = 12; if (state === 'wait') { g.lineWidth = 13; g.lineCap = 'round'; for (let i = 0; i < 2; i++) { g.beginPath(); g.moveTo(x0 + dw * (.45 + i * .7), y0 + 4); g.lineTo(x0 + dw * (.45 + i * .7), y0 + dh - 4); g.stroke(); } } else { this.digit(x0, y0, dw, dh, Math.floor(mag / 10) % 10, 13); this.digit(x0 + dw * 1.42, y0, dw, dh, mag % 10, 13); } g.restore();
      const rx = W * .61; g.fillStyle = dim; g.font = `600 20px ${F}`; g.fillText(state === 'wait' ? 'HOLDING' : state === 'reload' ? 'RELOADING' : low ? 'LOW' : 'VANTAGE', rx, H * .24); g.fillStyle = ink; g.font = `500 40px ${F}`; g.fillText(String(reserve), rx, H * .46); g.fillStyle = dim; g.font = `600 15px ${F}`; g.fillText('SPARE', rx + 82, H * .50);
      for (let i = 0; i < size; i++) { g.globalAlpha = i < mag ? 1 : .20; g.fillStyle = i < mag ? ink : dim; g.beginPath(); g.arc(W * .15 + i * W * .0262, H * .835, i < mag ? 4.5 : 3, 0, 7); g.fill(); } g.globalAlpha = 1;
    } else {
      const ink = low ? '#ff5a30' : '#ffb52e'; g.fillStyle = '#0c0702'; g.fillRect(0, 0, W, H); g.strokeStyle = g.fillStyle = ink; g.save(); g.shadowColor = '#ff8a10'; g.shadowBlur = 12; if (state === 'wait') { for (const x of [.13, .24]) g.fillRect(W * x, H * .22, W * .06, H * .56); } else this.digit(W * .12, H * .20, H * .35, H * .60, mag, 15); g.restore();
      for (let i = 0; i < size; i++) { const x = W * .48 + i * W * .078; g.globalAlpha = i < mag ? 1 : .15; g.beginPath(); g.moveTo(x, H * .70); g.lineTo(x, H * .30); g.quadraticCurveTo(x + W * .025, H * .20, x + W * .05, H * .30); g.lineTo(x + W * .05, H * .70); g.fill(); g.fillRect(x - 1, H * .74, W * .058, H * .08); } g.globalAlpha = 1;
    }
    this.t.needsUpdate = true;
  }
}

// Collimated reticle: drawn where the gun's bore direction meets the eye ray, so it behaves like a real red dot (no parallax) and sits dead centre when the gun is square.
export function reticleMaterial(kind) {
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
    uniforms: { uAxis: { value: new THREE.Matrix3() }, uGlow: { value: 1 }, uScale: { value: 1 } },
    vertexShader: 'varying vec3 vP; varying vec2 vUv; void main(){ vUv = uv; vec4 p = modelViewMatrix * vec4(position,1.); vP = p.xyz; gl_Position = projectionMatrix * p; }',
    fragmentShader: `uniform mat3 uAxis; uniform float uGlow, uScale; varying vec3 vP; varying vec2 vUv;
      float ln(float d, float w){ float a = fwidth(d) + 1e-6; return 1. - smoothstep(w, w + a * 1.4, d); }
      void main(){
        vec3 d = uAxis * normalize(vP); vec2 a = vec2(d.x, d.y) / max(-d.z, .05) / uScale; float r = length(a), ang = atan(a.y, a.x);
        ${kind === 'carbine' ? `float k = ln(r, .0017); vec2 b = abs(a); // a dot under an open arc, with two short wings: calm, nothing in the way
        k = max(k, ln(abs(r - .031), .00050) * step(.018, a.y)); k = max(k, ln(abs(a.y), .00045) * step(.027, b.x) * step(b.x, .044)); k = max(k, ln(b.x, .00045) * step(a.y, -.030) * step(-.040, a.y));
        vec3 c = mix(vec3(2.2, 3.7, 4.6), vec3(5.4, 1.5, .5), ln(r, .0017));`
        : `vec2 b = abs(a); float k = ln(r, .0024); vec2 d2 = b - vec2(.050, .040); float box = abs(max(d2.x, d2.y)); k = max(k, ln(box, .0010) * step(.026, b.x) * step(.018, b.y)); vec3 c = vec3(5.6, 2.5, .30);`} // four corners: everything inside gets hit
        float halo = exp(-r * 130.) * .02; vec2 q = vUv * 2. - 1.; float edge = pow(pow(abs(q.x), ${kind === 'carbine' ? '3.' : '4.4'}) + pow(abs(q.y), ${kind === 'carbine' ? '3.' : '4.4'}), ${kind === 'carbine' ? '.3333' : '.2273'}), rim = smoothstep(.86, 1., edge);
        float sheen = smoothstep(.55, .0, abs(q.x * .7 + q.y - .75)) * .5; vec3 coat = vec3(.0004, .0010, .0013) * sheen + vec3(.0010, .0030, .0042) * rim; // clear in the middle
        gl_FragColor = vec4(c * (k + halo) * uGlow + coat, min(1., k) * .85 + rim * .12);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  }); m.userData.noWet = true; return m;
}
