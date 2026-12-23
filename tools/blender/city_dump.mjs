// node tools/blender/city_dump.mjs > tools/blender/city_layout.json : boxes and lights for the scripts that paint the ground
import { layout as L } from '../../src/level/layout.js';
console.log(JSON.stringify({ bounds: L.bounds, zones: L.zones, boxes: L.boxes, lights: L.lights }));
