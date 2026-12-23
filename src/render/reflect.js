import * as THREE from 'three';
import { drawFS, fsMat } from './fs.js';
// Planar mirror for polished floors indoors, plus a vertically smeared copy for the rougher parts. Outdoors and on the low tier it does not run at all.
export function createReflection(G, U) {
  const R = G.renderer, o = { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter };
  const rt = new THREE.WebGLRenderTarget(4, 4, { ...o, depthBuffer: true }), a = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false }), b = new THREE.WebGLRenderTarget(4, 4, { ...o, depthBuffer: false });
  U.uRefl.value = rt.texture; U.uReflB.value = b.texture; const cam = new THREE.PerspectiveCamera(), bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1), pl = new THREE.Plane(), v4 = new THREE.Vector4(), q = new THREE.Vector4(), mir = new THREE.Matrix4().makeScale(1, -1, 1), flipY = new THREE.Matrix4().makeScale(1, -1, 1);
  const blur = fsMat(/* glsl */`uniform sampler2D tD; uniform vec2 uS; uniform float uL, uBias; varying vec2 vUv; void main(){ vec3 c = vec3(0.); float w = 0.; for (int i = -6; i <= 6; i++) { float x = float(i) / 6., g = exp(-x * x * 2.2); vec2 uv = vUv + uS * (x - uBias); if (uv.y > 1.) continue; c += min(textureLod(tD, uv, uL).rgb, vec3(90.)) * g; w += g; } gl_FragColor = vec4(c / max(w, .001), 1.); }`, { tD: { value: null }, uS: { value: new THREE.Vector2() }, uL: { value: 0 }, uBias: { value: .1 } });
  const none = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); none.needsUpdate = true;
  const hide = [], was = [], lod = []; // lod: [mesh, full geometry, light geometry]
  // leave out what nobody can make out in a floor: small or thin things. A level can also set userData.noMirror
  const SKIP = /decal|wire|cable|_lo$|glassbits|debris_small/i; cam.matrixAutoUpdate = false; cam.matrixWorldAutoUpdate = false;
  return {
    rt, hide, lod, uMir: null, slim(root) { root.traverse(m => { if (m.isMesh && (m.userData.noMirror || SKIP.test(m.name)) && !hide.includes(m)) hide.push(m); }); },
    resize(w, h, k) { rt.setSize(Math.max(8, w * k | 0), Math.max(8, h * k | 0)); a.setSize(Math.max(8, w * .25 | 0), Math.max(8, h * .25 | 0)); b.setSize(Math.max(8, w * .25 | 0), Math.max(8, h * .25 | 0)); },
    render(on) {
      U.uTier.value.w = on ? 1 : 0; if (!on) return; const C = G.camera; // mirror across y=0: flip world, then flip the image so winding stays correct
      cam.matrixWorld.copy(mir).multiply(C.matrixWorld).multiply(flipY); cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); cam.projectionMatrix.copy(C.projectionMatrix); cam.far = C.far;
      // oblique near plane just under y = 0 so nothing below the ground leaks in
      pl.normal.set(0, 1, 0); pl.constant = -.005; pl.applyMatrix4(cam.matrixWorldInverse); v4.set(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant); const P = cam.projectionMatrix.elements; q.set((Math.sign(v4.x) + P[8]) / P[0], (Math.sign(v4.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]); v4.multiplyScalar(2 / v4.dot(q)); P[2] = v4.x; P[6] = v4.y; P[10] = v4.z + 1; P[14] = v4.w; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      U.uReflM.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).premultiply(bias); U.uToWorld.value.copy(cam.matrixWorld); U.uCheap.value = 1; if (this.uMir) this.uMir.value = 1; for (let i = 0; i < hide.length; i++) { was[i] = hide[i].visible; hide[i].visible = false; } for (let i = 0; i < lod.length; i++) lod[i][0].geometry = lod[i][2];
      U.uRefl.value = none; R.setRenderTarget(rt); R.render(G.scene, cam); U.uRefl.value = rt.texture; // never read the target while drawing into it
      for (let i = 0; i < hide.length; i++) hide[i].visible = was[i]; for (let i = 0; i < lod.length; i++) lod[i][0].geometry = lod[i][1]; U.uCheap.value = 0; if (this.uMir) this.uMir.value = 0;
      blur.uniforms.tD.value = rt.texture; blur.uniforms.uL.value = 2.2; blur.uniforms.uS.value.set(0, .16); drawFS(R, a, blur); blur.uniforms.tD.value = a.texture; blur.uniforms.uL.value = 0; blur.uniforms.uS.value.set(.006, .03); drawFS(R, b, blur);
    },
  };
}
