// node tools/shot.mjs tools/dev/level/city.mjs [--q low]   env: V=views, PFX=prefix, HUD=1 keeps the HUD and gun, T=seconds to run first
const V = { a0: [-3.4, 0, 27, 0, .05], a1: [2, 0, 22, .25, .12], a2: [-9, 0, 9, -.2, .1], a3: [6, 0, -4, .6, .15], a4: [-3, 0, -2, 0, .12], a5: [5, 0, -20, .15, .1], aS: [0, 0, -40, Math.PI, .12], aW: [6, 0, 6, 1.35, .08], aE: [-6, 0, -28, -1.5, .08], aU: [0, 0, 6, .3, .7], a7: [-13, 0, 26, -.35, .1], shopB: [-14, 0, 8, 1.6, .05],
  p0: [0, 0, -99.5, 0, .1], p1: [-14, 0, -106, -.5, .1], p2: [6, 0, -112, .3, .15], p3: [0, 0, -134, 0, .1], pS: [0, 0, -143, Math.PI, .12], p4: [14, 0, -142, 2.6, .1], pf: [3, 0, -114, .35, .15], lob: [-3.4, 0, 33, 0, .02] };
export default async ({ ev, shot }) => {
  await ev(h => { __G.test.start(1); __G.enemies.clear?.(); if (!h) { document.querySelectorAll('body > *:not(#view):not(script)').forEach(e => { e.style.visibility = 'hidden'; }); __G.viewScene.visible = false; } }, process.env.HUD || '');
  if (process.env.HIDE) await ev(h => { const r = new RegExp(h); __G.level.group.traverse(o => { if (r.test(o.name)) { o.layers.mask = 0; } }); }, process.env.HIDE);
  for (const k of (process.env.V || Object.keys(V).join()).split(',')) { const p = V[k] || k.split(':').map(Number); await ev(([v, t]) => { __G.test.pose(...v); __G.camera.updateMatrixWorld(); for (let i = 0; i < 30; i++) __G.level.update(t / 30); }, [p, +(process.env.T || 1)]); await shot((process.env.PFX || 'street_') + k.replace(/[:]/g, '_')); console.log(k, await ev(() => __G.lighting.stats())); }
};
