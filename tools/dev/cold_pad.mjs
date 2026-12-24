// The prologue on a controller: torch button, taking the torch, pulling a plug, saying Wait. node tools/shot.mjs tools/dev/cold_pad.mjs --chapter 0 --q low --w 320 --h 180
export default async ({ ev, shot }) => {
  const r = await ev(() => {
    const G = __G, out = [], ok = (n, v, x = '') => out.push((v ? 'ok   ' : 'FAIL ') + n + ' ' + x), P = { id: 'DualSense', connected: true, mapping: 'standard', index: 0, axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ value: 0, pressed: false })) }; navigator.getGamepads = () => [P]; Object.defineProperty(document, 'hasFocus', { value: () => true });
    const step = s => { for (let i = 0; i < s; i += .05) { G.pad.update(.05); G.test.step(.05); } }, b = (i, v) => { P.buttons[i] = { value: v, pressed: !!v }; }, tap = i => { b(i, 1); step(.05); b(i, 0); step(.1); }, text = () => G.hud.prompt.firstChild.textContent, near = p => { G.player.pos.set(p[0], 0, p[2]); G.player.vel.set(0, 0, 0); step(.05); };
    G.test.start(0); G.input.locked = true; tap(13); ok('pad on', G.pad.on); G.mission.step = 2; const O = G.layout.objectives; near(O.torch.p); ok('prompt names Square', /Hold Square/.test(text()), text()); b(2, 1); step(.8); b(2, 0); ok('takes the torch', G.mission.have);
    G.test.start(1); step(.5); ok('objective names the pad button', /D-pad up: flashlight/.test(G.hud.objv.textContent), G.hud.objv.textContent); const t = G.mission.torch; tap(12); ok('D-pad up switches the torch', G.mission.torch !== t); tap(12); ok('and back', G.mission.torch === t);
    G.test.start(4); let n = 0; for (let i = 0; i < 1200 && !G.mission.ask?.on; i++) { step(.05); n++; } step(.05); ok('Wait names Square', /Square: Wait/.test(text()), text() + ' after ' + (n * .05).toFixed(0) + 's'); const k = G.mission.round; tap(2); ok('Square says wait', G.mission.round === k + 1); return out;
  }); console.log(r.join('\n'));
};
