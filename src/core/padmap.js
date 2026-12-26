// Which pad button does what. Numbers are the standard gamepad order. Menu buttons, Options and the sticks stay fixed.
export const DEFAULT = { fire: 7, aim: 6, jump: 0, reload: 2, crouch: 1, sprint: 10, dodge: 5, grenade: 4, swap: 3, clicker: 12, strike: 11 };
export const LABELS = { fire: 'Fire', aim: 'Aim', jump: 'Jump', reload: 'Reload / use', crouch: 'Crouch', sprint: 'Sprint', dodge: 'Dodge', grenade: 'Pulse grenade', swap: 'Switch weapon', clicker: 'Clicker / torch', strike: 'Strike / finish' };
export const PAUSE = 9;
const PS = ['Cross', 'Circle', 'Square', 'Triangle', 'L1', 'R1', 'L2', 'R2', 'Create', 'Options', 'L3', 'R3', 'D-pad up', 'D-pad down', 'D-pad left', 'D-pad right'], XB = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'View', 'Menu', 'left stick click', 'right stick click', ...PS.slice(12)];
export const glyph = (index, isPlayStation) => (isPlayStation ? PS : XB)[index] ?? '';
const ok = i => Number.isInteger(i) && i >= 0 && i < PS.length && i !== PAUSE;
// A saved entry that is missing, broken or doubled gets its default back, or a spare button if that is taken.
export function load(G) {
  const s = G.settings.padMap, m = {}, used = new Set(), give = (a, i) => { m[a] = i; used.add(i); };
  for (const a in DEFAULT) if (ok(s?.[a]) && !used.has(s[a])) give(a, s[a]);
  for (const a in DEFAULT) if (!(a in m)) give(a, [DEFAULT[a], ...Object.values(DEFAULT), 8, 11, 13, 14, 15].find(i => !used.has(i)));
  return G.padMap = m;
}
// Kept with the other settings, the same way.
export function save(G) { G.settings.padMap = { ...G.padMap }; try { localStorage.axiom = JSON.stringify(G.settings); } catch { } }
// Every action is in play at once, so a button already in use is swapped over.
export function remap(G, action, index) {
  const m = G.padMap || load(G); if (!(action in DEFAULT) || !ok(index)) return false;
  const other = Object.keys(m).find(a => m[a] === index); if (other) m[other] = m[action]; m[action] = index; save(G); return true;
}
export function reset(G) { G.padMap = { ...DEFAULT }; save(G); }
