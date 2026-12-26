// The gait of rats and pigeons is written once, in src/level/small.js. This turns it into the shader language of Unreal: node tools/unreal/small_hlsl.mjs writes look/small.json, npm test sees that it is up to date
import fs from 'fs'; const here = new URL('.', import.meta.url).pathname, OUT = here + 'look/small.json';
export function make(src = fs.readFileSync(here + '../../src/level/small.js', 'utf8')) {
  const at = src.indexOf('const MOVE = {'), body = src.slice(at, src.indexOf('};\n', at)), out = {};
  for (const [, k, t] of body.matchAll(/(\w+): \/\* glsl \*\/`([^`]*)`/g)) {
    let s = t.replace(/\b([mb]|sR\([^()]*\)) \* (vec2\([^()]*\)|\([^()]*\)|n\.yz|v\b)/g, 'mul($2,$1)'); // three keeps matrices by column, here by row: the order turns round
    s = s.replace(/\bmat2\b/g, 'float2x2').replace(/\bvec([234])\b/g, 'float$1').replace(/\bfract\b/g, 'frac').replace(/\bmix\b/g, 'lerp').replace(/float2\(0\.\)/g, 'float2(0., 0.)').replace('inout float3 n)', 'inout float3 n, float4 aG)').replace(/\n\s*/g, ' ');
    out[k] = 'struct S_ { float2x2 sR(float a){ float c=cos(a), s=sin(a); return float2x2(c,-s,s,c); } ' + s + ' } S;';
  }
  if (Object.keys(out).join() !== 'rat,bird,fly') throw new Error('small.js: the gaits are not where they were'); return JSON.stringify(out, null, 1) + '\n';
}
if (process.argv[1]?.endsWith('small_hlsl.mjs')) { fs.writeFileSync(OUT, make()); console.log('wrote', OUT); }
