// Cherry and magnolia in full flower on their boxes, and more of them in the fog beyond the edges.
export function buildTrees(K) {
  const { L, F, put, rand, lo, lay } = K, spots = K.boxes('tree').map((b, i) => { const lane = Math.abs(b.x) < 7, n = lane ? 'cherry' + (i % 2) : ['magnolia', 'cherry2', 'cherry0', 'magnolia', 'cherry1'][i % 5]; put(F[n], b.x, b.z, i * 2.4 + rand(), { s: lane ? 1.15 : 1 + rand() * .1, sy: (lane ? 1.12 : 1) + rand() * .12 }); return { x: b.x, z: b.z, pink: n !== 'magnolia' }; });
  [[49, 17, 0], [50, 36, 2], [48.6, -14, 1], [50, 2.4, 0], [-49, 14.8, 0], [-50, 30, 1], [-48.6, -4, 2], [-50, -24, 0], [27, -49, 1], [-26, -49, 2], [37, -50, 0]].forEach(([x, z, k]) => put(F['cherry' + k], x, z, rand() * 6, { s: 1.35, chunk: x < 0 ? 'farW' : 'farE' })); 
  return spots;
}
