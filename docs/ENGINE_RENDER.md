# Rendering

All of it lives in `src/render/`. Entry point: `createLighting(G)` in `lighting.js`.

**Real GPU speed has not been measured.** This was built on a machine with only a software rasteriser (SwiftShader). Pass counts, draw calls and triangles below are measured. Every millisecond figure is a reasoned estimate and needs checking on real hardware.

## Frame

1. Dynamic shadow tiles (0 to 3, 1024 x 1024 each) for the lights nearest the player that have a moving caster in range.
2. Planar mirror of the ground at reduced resolution, then two blur passes that make the long streaks on polished floors.
3. World into a half-float target with MSAA.
4. Fog light: ray march at quarter resolution through the real shadow maps, two blur passes, depth-aware upsample in the grade.
5. Ambient occlusion at half resolution, two blur passes (high and ultra).
6. Viewmodel into its own target, own depth, lit from the player's position in the world.
7. Bloom (6 levels down, 5 up), horizontal glint (2 passes).
8. Grade: chromatic aberration, exposure, filmic curve, vignette, colour grade, sRGB, grain.

## Lights

There are no three.js lights. `shader.js` hooks every MeshStandard and MeshPhysical material and adds one light loop. The light count is constant and every look is a uniform, so nothing recompiles at runtime. The hook is safe to reach twice (levels may chain hooks), and a pixel that comes out NaN is replaced, because one would spread through bloom and reflections.

- Anchors come from `layout.lights`; strength, cone and range per type or id are in `lightdefs.js`. All lights sit in one small float texture (`uTab`), not in uniform arrays. Limit 96.
- Extra fields: `axis` and `len` (tubes), `flicker`, `size` and `at` (fires). Types and defaults are listed in `lightdefs.js`.
- Shadow atlas: 4096 on PC, 2048 on phones, 8 x 8 cells. A full tile is 2 x 2 cells, a quarter tile one. About 12 full and 7 quarter tiles per group, plus 3 tiles for moving bodies.
- The world is split into 2 m cells of up to 8 lights each, with visibility baked in (most 11 before the cut, mean 3).
- Light grid, bounce volume follow `layout.bounds`.
- `KEY` in `lightdefs.js` is the bright side of the sky.

**After changing `layout.boxes`, `layout.lights`, `layout.doors` or the tables in `lightdefs.js`, run `node tools/dev/render/bake_gi.mjs`** (about 45 s). If you forget, the game still runs, logs "GI bake is stale" and falls back to flat ambient. Values in `looks.js` need no bake.

## Chapter 2: dawn and flood

Everything here is switched on by `dawnOf(layout)` in `lightdefs.js`, which is null for chapter 1. The dawn shader is made from the night shader by text replacement at start-up, so chapter 1 keeps its exact shader strings and pixels. If a replacement no longer finds its place, the console says "dawn hook missing".

- `dawn.js`: haze by direction with the sun in it, layered fog (even part, low layer, drifting banks; the same function lights the world, the water and the beacons), wet lines, light patterns under water, puddles, the sky disc, window lamps and machine lights as glows that carry through fog, the light grade, home lamps.
- `water.js`: one sheet at `layout.water` with holes for `layout.dry`, and a lower one at y -8 round the roof. Rings are a small height field that follows the camera (320 cells over 28 m, 192 over 19 m on phones). It listens to feet, shots, shells, grenades, bodies and machines. For any other ring emit `water:ripple {x, z, r, a, wait}` (radius, height in metres, delay).
- High mirrors the real scene in the water (planar mirror, cut at 40 m). Low has no mirror: it reads the sky, the sun and up to six glows from formulas.
- Depth: water is drawn at renderOrder -5 and writes depth. Anything transparent that lies under water needs renderOrder -10 or lower. `userData.noMirror` keeps an object out of the mirror.
- Fog per place is `fog` in `looks.js`; `zones.js` lets it breathe slowly. The camera and the mirror stop where the fog is closed.
- `lamp:out {id}` with `marrin`, `haddad` or `brandt` puts out that home: its lamps, window, glow in the fog and half of its bounced light. `lamp:on {id}` or the start of stage 0 or 1 brings it back. Nothing recompiles.
- Daylight in rooms: lights named `dy*` stand just inside the glass, and the bake takes the windows from `WINDOWS` in `src/level/suburb/inside/shell.js`. Brightness is `day` per room in `bake_gi.mjs`.

After changing boxes, lights, windows or doors of chapter 2 run `node tools/dev/render/bake_gi.mjs 2` (about two minutes). `look.mjs` and `budget.mjs` know both chapters (`--chapter 2`).

## Places

Six places, one strong idea each: lobby (one cold shaft through the broken ceiling, fire through the front), avenue (burning wrecks under moonlight, amber haze at the end), arcade (skylight shaft, paper lanterns, red alarm), plaza (fires round the fountain), metro (failing strips, then red when the Reaper comes), platform (almost dark, one warm lamp by the radio).

`looks.js` holds sky light, room light, haze, exposure and viewmodel fill for each place; start there to make a place brighter. `zones.js` picks the place from the camera and hides `zone_<id>` groups that cannot be seen. Lobby + avenue and arcade + plaza are pairs joined by a doorway; metro and platform stand alone. The player changes pair inside a cab, where shadow tiles are redrawn a few per frame. The two cabs of a pair must be lit the same.

Hesitation (`hesitate {dur}`) cools and sharpens the picture in `post.js`. `lighting.flash({ pos, color, intensity, dur, view })` is the pulse grenade; `view` washes the whole picture. `sky:blast {delay, intensity}` is a far explosion, heard later.

## Notes for other modules

- Standard and Physical materials are lit automatically.
- `mesh.castShadow` decides whether a moving object is drawn into dynamic shadows.
- Anything that appears later must exist in the scene (hidden is fine) during `warmup()`, so its program is compiled there.
- Reflection capture points must not be round numbers: a floor vertex exactly beside the camera gives NaN.

## Tiers

| | low | medium | high | ultra |
|---|---|---|---|---|
| Pixels at 1080p display | 0.59 M | 2.07 M | 2.07 M | 2.07 M (up to 8.3 M at 4K) |
| MSAA | none | 2x | 4x | 4x |
| Lights per pixel, cap | 3 | 4 | 6 | 8 |
| Shadow taps per light | 1 | 3 | 4 | 7 |
| Dynamic shadow lights | 1 | 1 | 2 | 3 |
| Mirror scale | off, analytic streaks | 0.35 | 0.5 | 0.6 |
| AO samples | off | off | 8 | 13 |
| Fog steps, resolution | 7, 0.2 | 10, 0.25 | 13, 0.25 | 20, 0.33 |

`auto` starts at high. It drops resolution first (100, 90, 80, 70 %), then the tier, and climbs back only after a long quiet spell. A setting that failed twice is not tried again. It uses GPU timer queries where the browser offers them, otherwise frame intervals. Simulated loads from 6 to 70 ms settled without endless switching; it has not run on a real GPU.

Above ultra there is `max`, which adds contact shadows, softer shadow edges and edges gathered over several frames. It switches itself on only after ultra has run with time to spare.

Measured on a software renderer with `tools/dev/render/budget.mjs`, all passes together, worst place of each chapter:

| | high | low, touch |
|---|---|---|
| Prologue | 365 draws, 1.0 M triangles | 259, 0.21 M |
| Chapter 1 | 307, 2.15 M | 191, 0.44 M |
| Chapter 2 | 392, 1.52 M | 237, 0.36 M |
| Chapter 3 | 365, 0.95 M | 231, 0.38 M |

Limits: 600 draws and 3 M triangles on desktop, 350 and 0.45 M with touch. They are judgements, not measurements.

Rooms with their own power (chapter 3 and the prologue) have their light baked per switch: `node tools/dev/render/bake_gi.mjs 3` or `0`.
