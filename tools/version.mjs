// Lists every published file with a fingerprint, so a phone that kept old copies knows which to fetch again (src/fresh.js).
// Run before every publish: node tools/version.mjs      Check only: node tools/version.mjs --check
import { createHash } from 'crypto'; import { readFileSync, writeFileSync, existsSync } from 'fs'; import { execSync } from 'child_process';
const files = execSync('git ls-files -co --exclude-standard index.html style.css manifest.webmanifest src vendor assets', { encoding: 'utf8' }).split('\n').filter(f => f && existsSync(f)).sort(), f = {};
for (const p of files) f[p] = createHash('sha256').update(readFileSync(p)).digest('hex').slice(0, 8);
const out = JSON.stringify({ v: createHash('sha256').update(JSON.stringify(f)).digest('hex').slice(0, 12), f });
if (process.argv.includes('--check')) { const ok = existsSync('version.json') && readFileSync('version.json', 'utf8') === out; console.log(ok ? 'version.json is up to date' : 'version.json is OLD: run node tools/version.mjs'); process.exit(ok ? 0 : 1); }
writeFileSync('version.json', out); console.log(files.length, 'files', (out.length / 1024).toFixed(0) + ' KB');
