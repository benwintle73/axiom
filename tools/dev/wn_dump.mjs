// node tools/dev/wn_dump.mjs out.json : chapter 10 layout and heights, for tools/blender/wn_*.py
import fs from 'fs'; import * as Q from '../../src/level/winter/layout.js'; import * as HH from '../../src/level/winter/height.js'; const L = Q.layout, pick = {}; for (const k of ['GATE', 'PIPE', 'FLUE', 'GRID', 'ENGINE', 'LAND1', 'LAND2', 'LAND3', 'WARD6', 'DAY', 'WINDOWS', 'BEDS', 'ROOF', 'POSTS2']) pick[k] = Q[k];
const { TOP, WING, PLANT, WARD, MOTOR } = HH, x0 = 18, z0 = -362, nx = 121, nz = 81, st = .5;
fs.writeFileSync(process.argv[2], JSON.stringify({ boxes: L.boxes, doors: L.doors, lights: L.lights, windows: [], ...pick, TOP, WING, PLANT, WARD, MOTOR, land: {}, grid: { x0, z0, nx, nz, st, h: Array.from({ length: nx * nz }, (_, i) => +L.land.at(x0 + i % nx * st, Math.max(-361.3, z0 + (i / nx | 0) * st)).toFixed(3)) } }));
console.log(L.boxes.length, 'boxes', L.lights.length, 'lights');
