// One set of surfaces for all of chapter 9: chapter 2's rooms and city sets, chapter 8's stone and iron, and what is listed in SETS (tools/blender/ev_tex_*.py -> textures/ev_<name>_a|n|o.webp).
import * as THREE from 'three'; import { insideMaterials } from '../suburb/inside/materials.js';
const SETS = { rock: ['sg_rock', 1.4, 1], iron: ['sg_iron', 1.2, 1, .25], grey: ['sg_grey', 1.25, 1] }; // name: [texture prefix, gain, normal scale, metalness]
export async function evolutionMaterials(G, C, clock) {
  const J = new THREE.TextureLoader(), get = async (n, srgb) => { const t = await J.loadAsync(`${G.assetBase}textures/${n}.webp`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = G.mobile ? 2 : 8; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; return t; };
  const M = await insideMaterials(G, { materials: C, clock, lanterns: [[0, -99, 0, 1]], extend: async own => { await Promise.all(Object.entries(SETS).map(async ([n, [p, g, k, m = 0]]) => { const [map, normalMap, roughnessMap] = await Promise.all([get(p + '_a', 1), get(p + '_n'), get(p + '_o')]); own(n, { map, normalMap, roughnessMap, metalness: m }, g, k); })); } }); M.glass.userData.swStatic = true;
  // what shines goes with the switches: 'lampE' any lamp that is always lit; lamp_<region> follows G.power (shop, c0..c7, niche, week, lib, home, kit)
  const glow = {}; for (const id of ['E', 'shop', 'niche', 'week', 'lib', 'home', 'kit', ...Array.from({ length: 8 }, (_, i) => 'c' + i)]) { const m = M['lamp_' + id] = M.lamp.clone(); m.onBeforeCompile = M.lamp.onBeforeCompile; m.customProgramCacheKey = M.lamp.customProgramCacheKey; m.name = 'ev_lamp_' + id; glow[id] = m; } M.lampE = M.lamp_E;
  const base = M.lamp.emissiveIntensity; return { M, update() { for (const id in glow) if (id !== 'E') glow[id].emissiveIntensity = base * Math.max(.003, G.power.v[id] ?? 1); } };
}
