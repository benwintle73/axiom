// What need not be drawn: the places on the other side of a closed door. (Inside a group render/zones.js looks through the doorways.)
export function createCull(G, zones) { const SETS = G.layout.groups.map(g => g.zones);
  return { view(cam) { const id = cam && G.layout.zoneAt(cam.position.x, cam.position.z), on = cam ? SETS.find(s => s.includes(id)) : Object.keys(zones); for (const k in zones) if (!on.includes(k)) zones[k].visible = false; else if (!cam) zones[k].visible = true; } };
}
