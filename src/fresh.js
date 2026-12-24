// Browsers may keep old copies of a published file for ten minutes, and a home-screen game can sit open for days. Before the game loads this asks the site
// what is newest (version.json, never from the cache), fetches again only the code that changed, and starts over if the page itself was one of them.
// Pictures, models and sound are never fetched ahead: each is asked for by its fingerprint when a chapter needs it, so an old copy cannot be used by mistake.
const KEY = 'axiom.files', PAGE = ['index.html', 'style.css', 'src/gate.js', 'src/fresh.js'];
const ask = async () => { const r = await fetch('version.json?t=' + Date.now(), { cache: 'no-store', signal: AbortSignal.timeout?.(5000) }); if (!r.ok) throw 0; return r.json(); };
const kept = () => { try { return JSON.parse(localStorage[KEY] || 'null'); } catch { return null; } };
const playing = () => document.body.classList.contains('playing') || document.body.classList.contains('paused') || !!window.__G?.started;

export const stamp = u => { const m = typeof u === 'string' && window.__files && /(?:^|\/)(assets\/[^?#]+)$/.exec(u), v = m && window.__files[m[1]]; return v ? u + '?v=' + v : u; };
const plain = window.fetch; window.fetch = (u, o) => plain.call(window, stamp(u), o);
const say = (k, t) => { const l = document.querySelector('#load'); if (l) { l.firstElementChild.firstElementChild.style.width = k * 100 + '%'; l.lastElementChild.textContent = t; } };

// true: the page is about to load again, so don't start the game
export async function fresh(back) {
  let now; try { now = await ask(); } catch { return false; } const old = kept(); window.__files = now.f; watch(now.v); if (old?.v === now.v) return false;
  const todo = Object.keys(now.f).filter(p => !p.startsWith('assets/')).filter(p => old ? old.f[p] !== now.f[p] : back && (PAGE.includes(p) || p.startsWith('src/')));
  try { for (let i = 0; i < todo.length; i += 12) { say(i / todo.length, 'Getting the new version'); await Promise.all(todo.slice(i, i + 12).map(p => fetch(p, { cache: 'reload' }).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }))); } say(0, 'Loading'); if (todo.includes('index.html')) await fetch('./', { cache: 'reload' }); } catch { return false; }
  try { localStorage[KEY] = JSON.stringify(now); if (kept()?.v !== now.v) return false; } catch { return false; }
  if (!todo.some(p => PAGE.includes(p))) return false; location.reload(); return true;
}
// coming back to a game left open on its menu: pick up anything newer, never in the middle of play
let on = false; function watch(v) { if (on) return; on = true; document.addEventListener('visibilitychange', async () => { if (document.hidden || playing()) return; try { if ((await ask()).v !== v && !playing()) location.reload(); } catch { } }); }
