// Lamps and the starting place of a chapter -> lights.json. CHAPTER as for export.mjs. Every other chapter than the first also says how each kind of lamp burns (its numbers from src/render/lightdefs.js) and how its places look
import fs from 'fs'; import { CH, D } from './where.mjs';
if (CH === 1) { const m = await import('/home/user/axiom-cold/src/level/layout.js'); const L = Object.values(m).find(v => v?.lights); fs.writeFileSync(D + 'lights.json', JSON.stringify({ lights: L.lights, start: L.start }, null, 1)); console.log(L.lights.length); }
else if (CH === 0) {
  const { layout: L } = await import('../../src/level/cold/layout.js'), { buildLights } = await import('../../src/render/lightdefs.js'), { LOOKS } = await import('../../src/render/looks.js');
  const lights = buildLights(L).map(l => Object.fromEntries(Object.entries(l).filter(([, v]) => ['number', 'string', 'boolean'].includes(typeof v) || Array.isArray(v) && v.length < 9))); fs.mkdirSync(D, { recursive: true });
  fs.writeFileSync(D + 'lights.json', JSON.stringify({ lights, start: L.start, zones: L.zones, looks: Object.fromEntries(L.zones.map(z => [z.id, LOOKS[z.id]])) }, null, 1)); console.log(lights.length, 'lamps', lights.map(l => l.type).sort().join(' '));
} else throw new Error('no lamps written for chapter ' + CH);
