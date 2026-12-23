// node tools/blender/mt_dump.mjs out.json : chapter 3 layout for tools/blender/mt_*.py
import fs from 'fs'; import { layout as L } from '../../src/level/metro/layout.js'; fs.writeFileSync(process.argv[2], JSON.stringify({ boxes: L.boxes, doors: L.doors, lights: L.lights, pads: L.pads, tools: L.tools, caches: L.caches, switches: L.switches, windows: {} }));
