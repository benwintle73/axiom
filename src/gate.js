import { fresh } from './fresh.js';
// Early access: the published game asks for a code before anything loads. It keeps casual visitors out; it is not real security, the files are public.
// To change the code: put sha256('axiom:' + code) in HASH. To open the game to everyone: set HASH to ''.
const HASH = 'a8bb2a119e37698dde0ce53d64c902a17dfcbaef6953ea838c77d4551c5c21bf', KEY = 'axiom.gate', local = /^(localhost|127\.|192\.168\.|\[::1\])/.test(location.hostname);
const sum = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('axiom:' + s)))].map(b => b.toString(16).padStart(2, '0')).join('');
let had = null; try { had = localStorage[KEY]; } catch { }
const go = () => import('./core/main.js');
if (local && !/[?&]fresh/.test(location.search)) go(); else if (await fresh(!!had)) { /* loading again */ } else if (!HASH || had === HASH) go(); else {
  const f = document.createElement('form'); f.id = 'gate'; f.innerHTML = '<h1>MERCER</h1><p>Still being built. Enter your code to play.</p><label for="code">Code</label><input id="code" inputmode="numeric" autocomplete="off" maxlength="12"><button>Enter</button><p class="no" role="alert"></p>'; document.body.append(f); const i = f.querySelector('input'); i.focus();
  f.onsubmit = async e => { e.preventDefault(); if (await sum(i.value.replace(/\s/g, '')) !== HASH) { f.querySelector('.no').textContent = 'That code is not right. Try again.'; i.select(); return; } try { localStorage[KEY] = HASH; } catch { } i.blur(); f.remove(); scrollTo(0, 0); go(); };
}
