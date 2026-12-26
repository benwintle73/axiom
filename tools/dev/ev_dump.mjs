// node tools/dev/ev_dump.mjs out.json : chapter 9 layout and heights, for tools/blender/ev_*.py
import fs from 'fs'; import * as Q from '../../src/level/evolution/layout.js'; import * as HH from '../../src/level/evolution/height.js'; const L = Q.layout, pick = {}; for (const k of ['DOOR', 'PIPES', 'GRATING', 'BENCH1', 'PLUGS', 'STEP', 'BENCH2', 'ARMS', 'BREAKER', 'SLIDERS', 'HOIST', 'RIVER9', 'BENCH9', 'HANDLE', 'ANCHOR', 'HERS', 'KITCHEN', 'ROOMS']) pick[k] = Q[k];
const { SHAFT, WAY, STAIR, UP, WATER } = HH, x0 = -46, z0 = 56, nx = 249, nz = 201, st = .5;
fs.writeFileSync(process.argv[2], JSON.stringify({ boxes: L.boxes, doors: L.doors, lights: L.lights, windows: [], ...pick, SHAFT, WAY, STAIR, UP, WATER, land: {}, grid: { x0, z0, nx, nz, st, h: Array.from({ length: nx * nz }, (_, i) => +HH.ridge(x0 + i % nx * st, z0 + (i / nx | 0) * st).toFixed(3)) } })); // grid: the ridge only, every half meter
console.log(L.boxes.length, 'boxes', L.lights.length, 'lights');
