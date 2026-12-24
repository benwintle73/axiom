import * as THREE from 'three';
import { drawFS, fsMat } from './fs.js';
import { TAB, cellGLSL } from './shader.js';
// The top tier: small shadows where things touch, and a picture gathered over several frames. Every frame looks through a slightly different corner of each pixel; the frames
// before are carried to where the camera is now and kept as far as they agree with this one. Edges, wire mesh, glints and all the noise of shadows and corners come to rest.
const HALTON = Array.from({ length: 16 }, (_, i) => { const h = (n, b) => { let f = 1, r = 0; while (n) { f /= b; r += f * (n % b); n = n / b | 0; } return r - .5; }; return [h(i + 1, 2), h(i + 1, 3)]; });
export function createTemporal(G, U, grids, { world, ao, depth, uNF, uP, uRot, DEP, clear, sun }) {
  const R = G.renderer, HF = THREE.HalfFloatType, rt = o => new THREE.WebGLRenderTarget(4, 4, { type: HF, depthBuffer: false, ...o }), con = rt({ type: THREE.UnsignedByteType }), lit = rt({ minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), hist = [rt(), rt()], { GRID } = grids, T = v => ({ value: v });
  const POS = `uniform vec4 uP; vec3 vpos(vec2 uv){ float z = lin(textureLod(tDepth, uv, 0.).r); return vec3((uv * 2. - 1.) * uP.xy, -1.) * z; }`;
  // ---- contact shadows: from each point a short walk through the depth picture towards the lamp that lights it most ----
  const mCon = fsMat(/* glsl */`${DEP} ${POS} uniform mat4 uRot, uView; uniform vec2 uPx, uJit; uniform float uClear; ${TAB} uniform sampler2D uGrid; uniform highp sampler2DShadow uShadow; varying vec2 vUv; ${sun ? sun.pars : ''}
    float tile(int t, vec3 p){ vec4 q = swTM(t) * vec4(p, 1.), r = TR(t); q.xyz /= q.w; if (q.w <= 0. || any(greaterThan(abs(q.xy - .5), vec2(.498)))) return 1.; return textureLod(uShadow, vec3(q.xy * r.z + r.xy, q.z - .0003), 0.); }
    void main(){ gl_FragColor = vec4(1.); vec3 p = vpos(vUv); float z = -p.z; if (z > 24. || z < .12) return;
      vec3 a = vpos(vUv + vec2(uPx.x, 0.)) - p, b = p - vpos(vUv - vec2(uPx.x, 0.)), c = vpos(vUv + vec2(0., uPx.y)) - p, d = p - vpos(vUv - vec2(0., uPx.y)); vec3 n = normalize(cross(abs(a.z) < abs(b.z) ? a : b, abs(c.z) < abs(d.z) ? c : d));
      vec3 wn = mat3(uRot) * n, wp = (uRot * vec4(p, 1.)).xyz; wp += wn * (.012 + z * .002); ivec2 cell = ${cellGLSL(grids)}; float best = 0., sum = .012, near = 1.; vec3 L = vec3(0.);
      for (int k = 0; k < 6; k++) { int i = int(texelFetch(uGrid, ivec2(cell.x * ${GRID.k} + (k >> 2), cell.y), 0)[k & 3] * 255. + .5); if (i >= NL) break; vec4 lp = LP(i), ld = LD(i), lc = LC(i), ls = LS(i); vec3 tl = lp.xyz - wp; float d2 = dot(tl, tl), dd = sqrt(d2); if (dd > lp.w) continue; tl /= dd;
        float w = d2 / (lp.w * lp.w); w = 1. - w * w; float e = smoothstep(ld.w, lc.w, -dot(tl, ld.xyz)) * w * w / (d2 + .3) * dot(lc.rgb, vec3(.33)) * max(dot(wn, tl), 0.); if (e < .0008) continue; if (ls.x >= 0.) e *= tile(int(ls.x), wp + wn * dd * ls.w * 2.); sum += e; if (e > best) { best = e; L = tl; near = dd; } }
      ${sun ? sun.code : ''}
      if (best < .002) return; vec3 l = mat3(uView) * L; float len = min(min(.38, near * .4), z * .22), j = fract(52.9829189 * fract(dot(gl_FragCoord.xy + uJit, vec2(.06711056,.00583715)))), hit = 0.; p += n * (.004 + z * .0016);
      for (int i = 0; i < 12; i++) { float t = (float(i) + j) / 12.; t *= mix(.35, 1., t); vec3 q = p + l * (t * len); if (q.z > -.08) break; vec2 uv = q.xy / (-q.z * uP.xy) * .5 + .5; if (any(greaterThan(abs(uv - .5), vec2(.5)))) break; float s = -q.z - lin(textureLod(tDepth, uv, 0.).r); if (s > .003 + z * .0012 && s < .05 + len * .35) { hit = 1. - t * t; break; } }
      gl_FragColor = vec4(1. - hit * .9 * best / sum * smoothstep(24., 15., z) * exp(-z * uClear)); }`, { uClear: T(clear), /* what the fog has covered is not darkened over the fog */ tDepth: T(depth), uNF, uP, uRot, uView: T(new THREE.Matrix4()), uPx: T(new THREE.Vector2()), uJit: U.uJit, uTab: U.uTab, uGrid: U.uGrid, uShadow: U.uShadow, ...(sun ? { uSunS: U.uSunS, uSunM: U.uSunM, uSunT: U.uSunT, uSunC: U.uSunC, uSunD: U.uSunD } : {}) });
  const mLit = fsMat(/* glsl */`${DEP} uniform sampler2D tW, tAO, tC; varying vec2 vUv; void main(){ ivec2 i = ivec2(gl_FragCoord.xy); vec3 w = clamp(texelFetch(tW, i, 0).rgb, 0., 60.); float a = texture2D(tAO, vUv).r; w *= mix(a, 1., clamp(dot(w, vec3(.33,.66,.11)), 0., .8)) * texelFetch(tC, i, 0).r; gl_FragColor = vec4(w, lin(texelFetch(tDepth, i, 0).r)); }`, { tDepth: T(depth), uNF, tW: T(world.texture), tAO: T(null), tC: T(con.texture) });
  // ---- gather ----
  const mTaa = fsMat(/* glsl */`uniform sampler2D tL, tH; uniform mat4 uRe; uniform vec4 uP; uniform vec2 uPx, uOff; uniform float uKeep; varying vec2 vUv; ${sun?.scroll ? 'uniform mat4 uRot; uniform vec4 uGo;' : ''}
    vec3 enc(vec3 c){ c /= 1. + max(c.r, max(c.g, c.b)); return vec3(.25 * c.r + .5 * c.g + .25 * c.b, .5 * c.r - .5 * c.b, -.25 * c.r + .5 * c.g - .25 * c.b); }
    vec3 dec(vec3 c){ float t = c.x - c.z; vec3 r = clamp(vec3(t + c.y, c.x + c.z, t - c.y), 0., .996); return r / (1. - max(r.r, max(r.g, r.b))); }
    vec4 smp(vec2 uv){ // five looks at the old picture instead of one: it stays sharp however often it is carried on
      vec2 s = 1. / uPx, p = uv * s, c = floor(p - .5) + .5, f = p - c; vec2 w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w = w1 + w2, a = (c - 1.) * uPx, b = (c + w2 / w) * uPx, d = (c + 2.) * uPx;
      vec4 r = texture2D(tH, vec2(b.x, a.y)) * w.x * w0.y + texture2D(tH, vec2(a.x, b.y)) * w0.x * w.y + texture2D(tH, b) * w.x * w.y + texture2D(tH, vec2(d.x, b.y)) * w3.x * w.y + texture2D(tH, vec2(b.x, d.y)) * w.x * w3.y; float k = w.x * w0.y + w0.x * w.y + w.x * w.y + w3.x * w.y + w.x * w3.y; return max(r / k, 0.); }
    void main(){ ivec2 i = ivec2(gl_FragCoord.xy), hi = textureSize(tL, 0) - 1; vec3 m = vec3(0.), v = vec3(0.), c = vec3(0.); float wt = 0., z = 1e5, zc = texelFetch(tL, i, 0).a; vec2 at = vec2(0.);
      for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec4 q = texelFetch(tL, clamp(i + ivec2(x, y), ivec2(0), hi), 0); vec3 e = enc(q.rgb); m += e; v += e * e; vec2 o = vec2(x, y) - uOff; float w = exp(-dot(o, o) * 2.2); c += e * w; wt += w; if (q.a < z) { z = q.a; at = vec2(x, y); } }
      m /= 9.; v = sqrt(max(v / 9. - m * m, 0.)); c /= wt;
      vec2 u = vUv + at * uPx; vec4 pr = uRe * vec4(vec3((u * 2. - 1.) * uP.xy, -1.) * z, 1.); ${sun?.scroll ? 'vec3 wq = (uRot * vec4(vec3((u * 2. - 1.) * uP.xy, -1.) * z, 1.)).xyz; if (abs(wq.x) > 1.92 || wq.y < -1.05 || abs(wq.z) > 46.5) pr -= uGo;' : ''} vec2 mv = pr.xy / pr.w * .5 + .5 - u, h = vUv + mv; float k = uKeep; if (pr.w <= 0. || any(greaterThan(abs(h - .5), vec2(.5)))) k = 0.;
      if (k > 0.) { vec4 o = smp(h); float far = abs(texture2D(tH, h).a - pr.w) / pr.w; k *= 1. - .55 * smoothstep(.06, .2, far); k *= 1. - .06 * min(length(mv / uPx) * .15, 1.);
        vec3 e = enc(o.rgb), d = e - m, r = abs(d) / max(v * 1.3, vec3(.0015)); float g = max(r.x, max(r.y, r.z)); if (g > 1.) e = m + d / g; c = mix(c, e, k); }
      gl_FragColor = vec4(dec(c), zc); }`, { tL: T(lit.texture), tH: T(null), uRe: T(new THREE.Matrix4()), uP, uPx: T(new THREE.Vector2()), uOff: T(new THREE.Vector2()), uKeep: T(0), ...(sun?.scroll ? { uRot, uGo: T(new THREE.Vector4()) } : {}) });
  let ran, n = 0, i = 0, valid = false, W = 4, H = 4, off = HALTON[0], e8 = 0, e9 = 0; const VP = new THREE.Matrix4(), now = new THREE.Matrix4(), last = new THREE.Vector3(), white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); white.needsUpdate = true;
  return {
    on: false, reset() { valid = false; },
    resize(w, h) { W = this.on ? w : 4; H = this.on ? h : 4; for (const t of [con, lit, ...hist]) t.setSize(W, H); valid = false; for (const m of [mCon, mTaa]) m.uniforms.uPx.value.set(1 / W, 1 / H); },
    // before the world is drawn: lean the camera by a part of a pixel
    begin() { if (!this.on) { U.uJit.value.set(0, 0); return; } const e = G.camera.projectionMatrix.elements; n = (n + 1) % 64; off = HALTON[n % 16]; now.multiplyMatrices(G.camera.projectionMatrix, G.camera.matrixWorldInverse); e8 = e[8]; e9 = e[9]; e[8] -= off[0] * 2 / W; e[9] -= off[1] * 2 / H; U.uJit.value.set(5.588238 * n, 5.588238 * n); },
    end() { if (!this.on) return; const e = G.camera.projectionMatrix.elements; e[8] = e8; e[9] = e9; },
    // after corners and fog: returns the picture the rest of the chain works with
    gather() {
      const C = G.camera; mCon.uniforms.uView.value.copy(C.matrixWorldInverse); drawFS(R, con, mCon); mLit.uniforms.tAO.value = ao() || white; drawFS(R, lit, mLit); if (C.position.distanceToSquared(last) > 9) valid = false; last.copy(C.position);
      const u = mTaa.uniforms; u.tH.value = hist[i].texture; i ^= 1; u.uRe.value.multiplyMatrices(VP, C.matrixWorld); u.uOff.value.set(off[0], off[1]); u.uKeep.value = valid ? .93 : 0; if (u.uGo) { const s = G.road?.s || 0, e = VP.elements, k = Math.min(3, Math.max(0, s - (ran ?? s))); ran = s; u.uGo.value.set(e[8] * k, e[9] * k, e[10] * k, e[11] * k); } drawFS(R, hist[i], mTaa); VP.copy(now); valid = true; return hist[i].texture;
    },
  };
}
