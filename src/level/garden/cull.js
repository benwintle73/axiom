// What need not be drawn: the places that are somewhere else.
export function createCull(G, zones) { const SETS = { rail: ['rail', 'coach'], coach: ['rail', 'coach'], lane: ['lane', 'home'], home: ['lane', 'home'], town: ['town'], pass: ['pass'] };
  return { view(cam) { const on = cam ? SETS[G.layout.zoneAt(cam.position.x, cam.position.z)] : Object.keys(zones); for (const k in zones) zones[k].visible = on.includes(k); } };
}
