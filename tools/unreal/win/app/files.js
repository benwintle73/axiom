// The game comes in parts small enough to download. Files too big for one part travel in slices and are put together once, on the first start, by adding each slice to the first and deleting it.
import fs from 'fs'; import path from 'path';
export async function ready(root, list, say = () => { }) { // list: [{ p, n, s: [sizes of slices] }]   returns null, or what is wrong
  const size = f => { try { return fs.statSync(f).size; } catch { return -1; } }, missing = [], join = [];
  for (const f of list) { const to = path.join(root, f.p); if (size(to) === f.n) continue; if (!f.s) { missing.push(f.p); continue; } const have = size(to + '.part'), at = have < 0 ? -1 : have; let sum = 0, i = 0; // a join that was interrupted goes on from the last whole slice
    if (at < 0) i = 0; else while (i < f.s.length && sum + f.s[i] <= at) sum += f.s[i++]; const need = []; for (let k = i; k < f.s.length; k++) { const n = `${to}.${String(k + 1).padStart(3, '0')}`; if (size(n) !== f.s[k]) missing.push(path.relative(root, n)); else need.push(n); } join.push({ to, need, sum }); }
  if (missing.length) return { missing }; if (!join.length) return null; const all = join.reduce((a, j) => a + j.need.reduce((b, n) => b + size(n), 0), 0); let done = 0; say(0);
  try { for (const { to, need, sum } of join) { if (size(to + '.part') > sum) fs.truncateSync(to + '.part', sum);
    for (const n of need) { if (size(to + '.part') < 0) { const s = size(n); fs.renameSync(n, to + '.part'); done += s; say(done / all); continue; } await new Promise((r, x) => fs.createReadStream(n, { highWaterMark: 1 << 23 }).on('data', d => { done += d.length; say(done / all); }).on('error', x).pipe(fs.createWriteStream(to + '.part', { flags: 'a' })).on('error', x).on('finish', r)); fs.unlinkSync(n); }
    fs.renameSync(to + '.part', to); } for (const f of list) for (let k = 1; k <= (f.s?.length || 0); k++) fs.rmSync(`${path.join(root, f.p)}.${String(k).padStart(3, '0')}`, { force: true }); } catch (e) { return { error: e.code === 'ENOSPC' ? 'The disk is full. Free some space and start MERCER again.' : `Windows would not let the game write in its own folder (${e.code || e.message}). Move the MERCER folder to your Desktop or Documents and start it again.` }; }
  return null;
}
