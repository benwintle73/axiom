// The bytes between the game and Unreal. Little-endian. One message is one frame; everything that has not changed since the last one is left out.
// blocks: u8 kind, u32 byte length, payload. Kinds are listed in KIND; tools/unreal/game/Source/Blackout/Link.cpp reads the same table.
export const MAGIC = 0x31584d41, KIND = { names: 1, cam: 2, movers: 3, bones: 4, hands: 5, insts: 6, pool: 7, lamps: 8, flash: 9, tint: 10, quads: 11, air: 12, pic: 13, pulse: 14, reset: 15, /* 16: a console line, only from the machine itself (server.mjs) */ joints: 17, state: 18, water: 20, splash: 21, cord: 22, hack: 23, /* chapter 3 */ dye: 24, coat: 25, steam: 26, dust: 27, lampc: 28 };
export class Writer {
  constructor(n = 1 << 16) { this.grow(n); }
  grow(n) { const b = new Uint8Array(n); if (this.b) b.set(this.b); this.b = b; this.d = new DataView(b.buffer); }
  need(n) { if (this.p + n > this.b.length) this.grow(Math.max(this.b.length * 2, this.p + n)); }
  start(seq) { this.p = 0; this.need(8); this.u32(MAGIC); this.u32(seq); }
  u8(v) { this.need(1); this.d.setUint8(this.p, v); this.p += 1; } u16(v) { this.need(2); this.d.setUint16(this.p, v, true); this.p += 2; } u32(v) { this.need(4); this.d.setUint32(this.p, v, true); this.p += 4; } f(v) { this.need(4); this.d.setFloat32(this.p, v, true); this.p += 4; }
  s16(v) { this.need(2); this.d.setInt16(this.p, v < -32767 ? -32767 : v > 32767 ? 32767 : Math.round(v), true); this.p += 2; }
  bytes(a) { this.need(a.length); this.b.set(a, this.p); this.p += a.length; }
  open(kind) { this.u8(kind); this.at = this.p; this.u32(0); this.countAt = -1; }
  count() { this.countAt = this.p; this.n = 0; this.u16(0); }
  close() { if (this.countAt >= 0) this.d.setUint16(this.countAt, this.n, true); this.d.setUint32(this.at, this.p - this.at - 4, true); }
  drop() { this.p = this.at - 1; }
  done() { return this.b.slice(0, this.p); }
}
// for the tests: the same bytes back into plain objects
export function read(u8) {
  const d = new DataView(u8.buffer, u8.byteOffset, u8.byteLength); let p = 8; const out = { magic: d.getUint32(0, true), seq: d.getUint32(4, true), blocks: [] }, f = () => { p += 4; return d.getFloat32(p - 4, true); }, u1 = () => d.getUint8(p++), u2 = () => { p += 2; return d.getUint16(p - 2, true); }, s2 = () => { p += 2; return d.getInt16(p - 2, true); }, F = n => Array.from({ length: n }, f), K = Object.fromEntries(Object.entries(KIND).map(([k, v]) => [v, k]));
  while (p < u8.length) {
    const k = K[u1()], len = d.getUint32(p, true); p += 4; const end = p + len, b = { k, len }; if (!k) throw new Error('bad block at ' + p);
    if (k === 'names') b.v = JSON.parse(new TextDecoder().decode(u8.subarray(p, end)));
    else if (k === 'cam') b.v = F(26); else if (k === 'air') b.v = F(5 + 32 + 24); else if (k === 'pic') b.v = [u1(), u8.subarray(p, end)];
    else if (k === 'pulse') b.v = F(12);
    else if (k === 'water') { b.v = { clock: f(), low: u1(), level: f(), lowLevel: f(), N: u2(), size: f(), c: f(), steps: [] }; for (let n = u2(); n > 0; n--) { const s = { o: F(2), drops: [] }; for (let i = u1(); i > 0; i--) s.drops.push(F(4)); b.v.steps.push(s); } } else if (k === 'hack') b.v = { on: u1(), a: F(3), b: F(3), k: F(4), ring: [[F(4), F(4)], [F(4), F(4)]], bead: F(4) };
    else if (k !== 'reset') { const n = u2(); b.v = []; for (let i = 0; i < n; i++) b.v.push(k === 'movers' ? { id: u2(), on: u1(), ...(d.getUint8(p - 1) ? { m: F(12) } : {}) } : k === 'bones' ? (() => { const r = { id: u2(), on: u1(), b: [] }; if (r.on) { r.root = F(3); r.s = f(); const m = u1(); for (let j = 0; j < m; j++) r.b.push({ i: u1(), p: [s2(), s2(), s2()].map(v => v / 2000), q: [s2(), s2(), s2(), s2()].map(v => v / 32767) }); } return r; })() : k === 'joints' ? (() => { const r = { id: u2(), lod: u1() - 1, b: [] }; if (r.lod < 0) return r; r.p = F(3); r.q = [s2(), s2(), s2(), s2()].map(v => v / 32767); const m = u1(); for (let j = 0; j < m; j++) r.b.push({ i: u1(), p: [s2(), s2(), s2()].map(v => v / 2000), q: [s2(), s2(), s2(), s2()].map(v => v / 32767) }); return r; })() : k === 'state' ? { i: u1(), v: F(u1()) } : k === 'hands' ? { m: F(12 * 17) } : k === 'insts' ? { set: u2(), i: u2(), m: F(12) } : k === 'pool' ? (() => { const q = u1(), i = u2(), c = u1(); return { q, i, v: F(c) }; })() : k === 'lamps' ? { i: u1(), k: f(), d: F(3) } : k === 'flash' ? { p: F(3), c: F(3), r: f() } : k === 'splash' ? { i: u2(), v: F(20) } : k === 'cord' ? F(3) : k === 'dye' ? { set: u2(), i: u2(), c: F(3) } : k === 'coat' ? { id: u2(), ghost: u1(), v: F(4) } : k === 'steam' ? F(8) : k === 'dust' ? (() => { const s = u1(); return { s, i: u2(), v: F(s === 2 ? 8 : 12) }; })() : k === 'lampc' ? { i: u1(), c: F(3) } : k === 'tint' ? { id: u2(), c: F(4) } : { kind: u1(), v: F(20) }); }
    if (k !== 'names' && k !== 'pic' && k !== 'reset' && p !== end) throw new Error(`block ${k}: read to ${p}, ends at ${end}`); p = end; out.blocks.push(b);
  }
  return out;
}
