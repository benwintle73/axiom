// Which graphics cards this PC has, and whether one of them can draw the game. Windows itself is asked (its registry knows the true memory size); nothing is installed or changed.
import { execFile } from 'child_process';
const CLASS = 'HKLM\\SYSTEM\\CurrentControlSet\\Control\\Class\\{4d36e968-e325-11ce-bfc1-08002be10318}\\', GB = 2 ** 30;
const key = i => new Promise(r => execFile('reg.exe', ['query', CLASS + String(i).padStart(4, '0')], { windowsHide: true, timeout: 5000 }, (e, out) => r(out || '')));
export function parse(text) {
  const v = (n, t) => new RegExp(`^\\s+${n.replace(/\./g, '\\.')}\\s+${t}\\s+(.+?)\\s*$`, 'mi').exec(text)?.[1], name = v('DriverDesc', 'REG_SZ'); if (!name) return null;
  const id = /ven_([0-9a-f]{4})&dev_([0-9a-f]{4})/i.exec(v('MatchingDeviceId', 'REG_SZ') || ''), q = v('HardwareInformation.qwMemorySize', 'REG_QWORD'), d = v('HardwareInformation.MemorySize', 'REG_DWORD'), b = v('HardwareInformation.MemorySize', 'REG_BINARY');
  let bytes = (q ? Number(q) : d ? Number(d) : 0) || 0; if (!bytes && b && b.length === 8) bytes = parseInt(b.match(/../g).reverse().join(''), 16); return { name, vendor: id ? parseInt(id[1], 16) : 0, device: id ? parseInt(id[2], 16) : 0, gb: Math.round(bytes / GB * 10) / 10, driver: v('DriverVersion', 'REG_SZ') || '' };
}
// built into the processor: shares the computer's own memory
const small = c => /Intel/i.test(c.name) ? !/Arc.*\b[AB]\d{3}/i.test(c.name) : /^AMD Radeon(\s*\(TM\)|™)?\s*(R\d\s+)?(Graphics|Vega\s*\d*\s*Graphics|\d{3}M?)(\s+Graphics)?$/i.test(c.name);
const fake = c => /Basic (Display|Render)|Remote Display|Virtual|Parsec|Meta |Citrix|VMware|VirtualBox|Hyper-V|DisplayLink|IddCx|Mirage/i.test(c.name) || ![0x10de, 0x1002, 0x8086, 0].includes(c.vendor);
export function judge(cards) { // cards: [] means Windows named none; null means it could not be asked
  if (!cards) return { ok: true, card: null }; const real = cards.filter(c => !fake(c)), best = real.filter(c => !small(c)).sort((a, b) => b.gb - a.gb)[0];
  if (!real.length) return { ok: false, stop: true, card: null, title: 'No graphics card found', text: 'MERCER needs a gaming graphics card, and Windows does not see one on this computer.\n\nIf there is one, install its driver from NVIDIA, AMD or Intel, restart the computer, and try again.' };
  if (!best) return { ok: false, card: real[0], title: 'This computer has no gaming graphics card', text: `Windows only sees the small graphics chip built into the processor (${real[0].name}). MERCER needs a gaming graphics card with 6 GB of memory or more.\n\nYou can try, but it will be very slow or may not start.` };
  if (best.gb && best.gb < 5.5) return { ok: false, card: best, title: 'This graphics card is below what MERCER needs', text: `This computer has ${best.name} with ${Math.round(best.gb)} GB of memory. MERCER needs 6 GB or more, and 8 GB is better.\n\nYou can try, but it may be slow or stop.` };
  return { ok: true, card: best };
}
export async function cards(app) {
  if (process.platform !== 'win32') return null; const all = (await Promise.all(Array.from({ length: 16 }, (_, i) => key(i)))).map(parse).filter(Boolean); if (!all.length) return null;
  // the registry also remembers cards that were taken out: keep the ones that are here now
  let now = []; try { now = (await app.getGPUInfo('basic')).gpuDevice || []; } catch { } const here = all.filter(c => now.some(g => g.vendorId === c.vendor && g.deviceId === c.device)); return here.length ? here : all;
}
