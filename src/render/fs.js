import * as THREE from 'three';
// Full-screen passes: one shared triangle.
const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); tri.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2));
const fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fsMesh = new THREE.Mesh(tri); fsMesh.frustumCulled = false; const fsScene = new THREE.Scene(); fsScene.add(fsMesh);
export const fsMat = (frag, uniforms, o = {}) => new THREE.ShaderMaterial({ vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, fog: false, toneMapped: false, ...o });
export function drawFS(R, rt, mat) { fsMesh.material = mat; R.setRenderTarget(rt); R.render(fsScene, fsCam); }
export function fullscreen(R, rt, frag, uniforms) { const m = fsMat(frag, uniforms); drawFS(R, rt, m); m.dispose(); }
