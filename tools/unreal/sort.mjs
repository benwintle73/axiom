// Runs in the page. Every mesh the game can draw, and what becomes of it in Unreal: 'still' (written out once as scenery), 'mover', 'skin', 'inst', 'joints', 'hand' (named by the link), 'card' (drawn there by a material of its own, from numbers in the link), or 'left' with the reason why.
// The exporter, the look scripts and the test (tools/unreal_ch0.mjs) all go by this list, so nothing can be missing without being seen.
export const path = o => { const a = []; for (let p = o; p && p.parent; p = p.parent) a.unshift(p.name || p.type); return a.join('/') || o.name; };
const under = (o, f) => { for (let p = o; p; p = p.parent) if (f(p)) return true; return false; };
export function sort(G, cat) {
  const by = new Map(), put = (o, kind, note = '') => by.set(o, { kind, note }), fx = G.weapons.fx, L = G.lighting, pools = new Map(fx.pools.map((p, i) => [p.mesh, i])), shells = new Set(fx.pulse.shells.map(s => s.m));
  for (const e of cat.movers) put(e.o, 'mover', e.key); for (const e of cat.skins) put(e.o, 'skin', e.key); for (const e of cat.insts) put(e.o, 'inst', e.key); for (const e of cat.hands) put(e.o, 'hand', e.key); for (const e of cat.joints) put(e.o, 'joints', e.key);
  const lodOf = new Map(); for (const e of cat.joints) G.scene.traverse(o => { if (o.isSkinnedMesh && o !== e.o && o.skeleton === e.o.skeleton && e.o.skeleton) lodOf.set(o, e.key); });
  const why = o => {
    const m = [].concat(o.material)[0], u = m.uniforms || {}, n = o.name;
    if (lodOf.has(o)) return ['joints', lodOf.get(o) + ', another level of detail'];
    if (pools.has(o)) return ['left', `effect pool ${pools.get(o)}: every spark and puff is sent (pool) and drawn by the C++`]; if (shells.has(o)) return ['left', 'pulse shell: sent (pulse)'];
    if (n === 'steam' || n === 'snow' || n === 'motes') return ['card', n]; if (o === L.sky.mesh) return ['left', 'the browser\'s sky: Unreal has its own (look/ch0.py)'];
    if (under(o, p => p.name === 'fixtures')) return ['left', 'halo drawn round a lamp or a fire in the browser: Unreal\'s bloom does it'];
    if (n === 'enemy' || o.isSkinnedMesh && G.enemies.pool?.some(e => e.body?.lods?.some(l => l.includes(o)))) return ['left', 'distant copy of a machine: the near one is sent and Nanite thins it out'];
    if (/enemy_(beam|ghost)/.test(n)) return ['left', 'part of a machine\'s light: the chapter has no machines'];
    if (u.uSpk || u.uC && G.viewScene.children.includes(o)) return ['left', 'flash and smoke at the muzzle: sent (quads)']; if (m.isShaderMaterial && u.uN && u.uT) return ['left', `air of the effects${n ? ' (' + n + ')' : ''}: sent (air)`];
    if (m.isMeshBasicMaterial && m.colorWrite === false) return ['left', 'only hides things from the browser']; if (under(o, p => p === G.level.group) && !m.isShaderMaterial) return ['still', '']; return ['?', m.type + ' ' + Object.keys(u).slice(0, 6).join()];
  };
  const out = []; for (const [where, s] of [['scene', G.scene], ['view', G.viewScene]]) s.traverse(o => { if (!o.isMesh && !o.isPoints && !o.isLine && !o.isSprite) return; if (!by.has(o)) put(o, ...why(o)); let vis = true; for (let p = o; p; p = p.parent) if (!p.visible) vis = false; const g = o.geometry; out.push({ o, where, path: path(o), mat: [].concat(o.material)[0].name, vis, tris: Math.round((g.index ? g.index.count : g.attributes.position?.count || 0) / 3), ...by.get(o) }); });
  return out;
}
