// node tools/blender/mc_dump.mjs out.json : prologue layout for tools/blender/mc_*.py
import fs from 'fs'; import { layout as L } from '../../src/level/cold/layout.js'; fs.writeFileSync(process.argv[2], JSON.stringify({ boxes: L.boxes, doors: L.doors, lights: L.lights, plugs: L.plugs, fuel: L.fuel, windows: L.windows }));
