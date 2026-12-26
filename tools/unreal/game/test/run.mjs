// node run.mjs WEB_SRC : the web mind and the native one are given the same fights and must make the same changes at the same moment
import { execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url'; import path from 'node:path';
const here = path.dirname(fileURLToPath(import.meta.url)), { Mind } = await import(path.resolve(process.argv[2] || path.join(here, '../../../../src'), 'core/learn.js')), bin = '/tmp/mind_test'; execFileSync('g++', ['-std=c++20', '-O2', '-Wall', '-o', bin, path.join(here, 'mind_test.cpp')], { stdio: 'inherit' }); process.stdout.write(execFileSync(bin));
let bad = 0, total = 0;
for (let seed = 1; seed <= 200; seed++) {
  let r = seed * 7919; const R = () => (r = (r * 48271) % 2147483647) / 2147483647, ev = [], out = []; let t = 0; const m = new Mind({ onAdapt: a => out.push([t.toFixed(2), a.id, a.level, 1].join(' ')), onForget: a => out.push([t.toFixed(2), a.id, a.level, 0].join(' ')) });
  let st = {}; for (let i = 0; i < 4000; i++) { if (i % 400 === 0) st = { d: R() * 50, h: R(), b: R(), in: R() < .5, still: R() < .4, f: R() < .8 }; if (R() < .06) { const d = +(st.d * (.6 + R() * .8)).toFixed(3), p = R() < st.h ? 1 : 0, b = R() < st.b ? 0 : 1 + (R() * 2 | 0); ev.push(`k ${d} ${p} ${b}`); m.kill({ dist: d, part: p ? 'head' : 'torso', by: ['gun', 'explosive', 'hack'][b] }); } const s = st.still ? .2 : 4; t += .1; ev.push(`u .1 ${+st.f} ${+st.in} ${s}`); m.update(.1, { fighting: st.f, indoors: st.in, speed: s }); }
  const got = execFileSync(bin, ['web'], { input: ev.join('\n') }).toString().trim().split('\n').filter(Boolean); total += out.length; if (got.join('|') !== out.join('|')) { bad++; if (bad < 3) console.log('DIFFERS', seed, out.slice(0, 6), got.slice(0, 6)); }
}
console.log(`${total} changes in 200 fights, ${bad} fights differ`); process.exit(bad ? 1 : 0);
