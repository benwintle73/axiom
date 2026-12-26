// node web.mjs GAME OUT : the web game as the app carries it. Only what chapter 1 loads, with the few edits below; anything that no longer matches stops the build instead of going out wrong.
import fs from 'fs'; import path from 'path'; import crypto from 'crypto'; import { createRequire } from 'module';
const [, , GAME, OUT] = process.argv, need = createRequire(path.join(path.resolve(GAME), 'tools/unreal/stream/')); let esbuild; try { esbuild = need('esbuild'); } catch { esbuild = createRequire(import.meta.url)('esbuild'); } const G = path.resolve(GAME);
export const EDITS = {
  // the app opens its locked files with the code, so the app says whether it was right; the page holds no trace of it
  'src/gate.js': [[/const HASH = '[^']*'/, "const HASH = 'open'"], [/^const sum = .*$/m, "const sum = async s => (await fetch('/unlock', { method: 'POST', body: s })).ok ? HASH : '';"], [/^let had = .*$/m, "const had = (await fetch('/unlock')).ok ? HASH : null;"]],
  'index.html': [['<body>', '<body><script src="shell/shell.js"></script>'], ['<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="shell/fonts.css"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="shell/shell.css">'], [/<meta name="claude:search"[^>]*>\n?/, ''], [/<link rel="manifest"[^>]*>/, '']],
  'style.css': [[/^@import url\('https:\/\/fonts\.googleapis\.com[^']*'\);/, '']],
  'src/chapters.js': [[/^export const ORDER = \[[^\]]*\]/m, 'export const ORDER = [1]'], [/^  (?!1:)\d+: \{ name: .*\n/gm, '']],
  'src/unreal/client.js': [["new WebSocket(ws('/link'))", "(window.__UE.open ? window.__UE.open() : new WebSocket(ws('/link')))"], ["prog(.6, 'Connecting to the graphics computer')", "prog(.6, window.__UE.says || 'Connecting to the graphics computer')"]],
};
const edit = (f, t) => { for (const [a, b] of EDITS[f] || []) { const n = typeof a === 'string' ? t.split(a).length - 1 : (t.match(a) || []).length; if (n < 1 || (typeof a === 'string' && n !== 1)) throw new Error(`${f}: expected once, found ${n}: ${a}`); t = t.replace(a, typeof b === 'string' ? () => b : b); } return t; };
// the code: every file chapter 1 reaches. Read after the edits, so the other chapters are not reached at all
const plug = { name: 'edits', setup(b) { b.onLoad({ filter: /\.js$/ }, a => ({ contents: edit(path.relative(G, a.path), fs.readFileSync(a.path, 'utf8')), loader: 'js' })); } };
const r = await esbuild.build({ entryPoints: [path.join(G, 'src/gate.js')], outdir: '/x', bundle: true, splitting: true, format: 'esm', write: false, metafile: true, external: ['/ps.js'], alias: { 'three/addons': path.join(G, 'vendor/addons'), three: path.join(G, 'vendor/three.module.js') }, absWorkingDir: G, plugins: [plug], logLevel: 'error' }), code = Object.keys(r.metafile.inputs);
if (code.some(f => /mission_(?!blackout)/.test(f))) throw new Error('another chapter came along');
// the assets: all but the phones' copies and those whose name belongs to a later chapter
const later = /\/audio\/c\d+\/|\/(models|textures)\/(?!(enemy|weapons|city|in|folk|story|render|peaks|grain|hero|gun|sky)[_.])|\/folk\d+[_.]|textures\/render_gi\d|_lo\.|_24\.mp3$|_s\.mp4$|^assets\/mobile\//, walk = d => fs.readdirSync(path.join(G, d), { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(d + '/' + e.name) : [d + '/' + e.name]);
const list = ['index.html', 'style.css', ...code, ...walk('assets').filter(f => !later.test(f))]; fs.rmSync(OUT, { recursive: true, force: true }); const v = {}; let bytes = 0;
for (const f of list) { const to = path.join(OUT, f); fs.mkdirSync(path.dirname(to), { recursive: true }); const d = EDITS[f] ? Buffer.from(edit(f, fs.readFileSync(path.join(G, f), 'utf8'))) : fs.readFileSync(path.join(G, f)); fs.writeFileSync(to, d); v[f] = crypto.createHash('sha256').update(d).digest('hex').slice(0, 8); bytes += d.length; }
fs.writeFileSync(path.join(OUT, 'version.json'), JSON.stringify({ v: crypto.createHash('sha256').update(JSON.stringify(v)).digest('hex').slice(0, 12), f: v })); for (const f of ['LICENSE', 'vendor/THREE-LICENSE']) if (fs.existsSync(path.join(G, f))) { fs.mkdirSync(path.dirname(path.join(OUT, f)), { recursive: true }); fs.copyFileSync(path.join(G, f), path.join(OUT, f)); }
console.log(`web: ${list.length} files (${code.length} of code), ${Math.round(bytes / 1e6)} MB`);
