// Chapter 3 layout as JSON for the ml_* model scripts: node tools/dev/line/dump3.mjs /tmp/l3.json
import fs from 'fs'; import { layout } from '../../../src/level/metro/layout.js';
fs.writeFileSync(process.argv[2], JSON.stringify({ boxes: layout.boxes, lights: layout.lights, doors: layout.doors, breakers: layout.breakers, windows: {} }));
