// What the Graphics and Picture size choices mean to Unreal: a list of its console commands. Always the whole list, so nothing is left over from the choice before.
const GROUPS = ['ViewDistance', 'AntiAliasing', 'Shadow', 'GlobalIllumination', 'Reflection', 'PostProcess', 'Texture', 'Effects', 'Foliage', 'Shading'];
// base: Unreal's own level 0 to 3. The light that bounces and the reflections never go below 2: under that Unreal switches them off and the city goes dark. bias: sharpness of shadows, as in the streamed version at -2. scale: the size drawn before Unreal sharpens it up to the screen, in per cent. Rays always go to the card's own ray hardware: measured, every RTX card is quicker with it than without
const LEVEL = { max: { base: 3, bias: -2 }, ultra: { base: 3, bias: -1 }, high: { base: 2, bias: 0 }, medium: { base: 1, bias: 0, scale: 80 }, low: { base: 0, bias: 1, scale: 67 } };
export const QUALITY = ['auto', ...Object.keys(LEVEL)];
export const autoLevel = gb => !gb ? 'high' : gb >= 15 ? 'max' : gb >= 11 ? 'ultra' : gb >= 7.5 ? 'high' : 'medium';
export const pool = gb => !gb ? 3000 : Math.round(Math.min(8000, Math.max(1500, (gb - 4.5) * 1000)) / 100) * 100;
// the finer choices. Each is 'same' (follow Graphics) or a level of its own; which of Unreal's groups each one moves
export const PARTS = { light: ['GlobalIllumination', 'Reflection'], shadow: ['Shadow'], detail: ['ViewDistance', 'Texture', 'Foliage', 'Shading'], effects: ['Effects', 'PostProcess'] };
const BLUR = { off: 0, light: .25, full: .5 }; // motion blur: how much of the frame's time the shutter is open
export const clean = o => ({ quality: QUALITY.includes(o.quality) ? o.quality : 'auto', size: Math.max(0, Math.min(4320, Math.round(+o.size) || 0)), ...Object.fromEntries(Object.keys(PARTS).map(k => [k, Object.hasOwn(LEVEL, o[k]) ? o[k] : 'same'])), blur: Object.hasOwn(BLUR, o.blur) ? o.blur : 'off' });
export function commands({ quality = 'auto', size = 0, gb = 0, height = 1080, hz = 60, blur = 'off', ...own }) {
  const auto = quality === 'auto', q = LEVEL[auto ? autoLevel(gb) : quality] || LEVEL.high, pct = size > 0 && size < height ? Math.max(33, Math.round(size / height * 100)) : size ? 100 : q.scale || 100, mb = BLUR[blur] || 0; // no size chosen: what goes with the level
  const at = k => LEVEL[own[k]] || q, of = g => { const k = Object.keys(PARTS).find(k => PARTS[k].includes(g)), l = k ? at(k) : q; return ['GlobalIllumination', 'Reflection'].includes(g) ? Math.max(2, l.base) : g === 'Shadow' ? Math.max(1, l.base) : l.base; };
  return [...GROUPS.map(g => `sg.${g}Quality ${of(g)}`),
    `r.Lumen.HardwareRayTracing 1`, `r.Shadow.Virtual.ResolutionLodBiasLocal ${at('shadow').bias}`, `r.Streaming.PoolSize ${pool(gb)}`, `r.MotionBlurQuality ${mb ? 4 : 0}`, `r.MotionBlur.Amount ${mb}`, 'r.MotionBlur.TargetFPS 60',
    'r.VSync 0', `t.MaxFPS ${Math.round(Math.max(60, Math.min(360, hz || 60)) * 1.2)}`, /* Unreal waits for the page's next message, which sets the pace; the cap only stops it running wild, and must stay above the screen's own rate or the two would drift */ 'r.OneFrameThreadLag 0', 'RHI.MaximumFrameLatency 1', 't.IdleWhenNotForeground 0', // the shortest road from hand to screen
    `r.ScreenPercentage ${pct}`, `r.DynamicRes.MinScreenPercentage ${Math.min(50, pct)}`, `r.DynamicRes.MaxScreenPercentage ${pct}`, 'r.DynamicRes.FrameTimeBudget 15.5', `r.DynamicRes.OperationMode ${auto ? 2 : 0}`, 'DisableAllScreenMessages'];
}
