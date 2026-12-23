# The desktop picture: as far as a browser can go
The owner's order: the best looking game achievable on desktop. Phones keep the light version unchanged. Starts when chapter 3's builders have finished; one showcase scene first (before and after), then every scene of all three chapters.

## Where it stands (measured)
Most textures are 512 or 1024 px, seven are 2048. 4x MSAA, 8-sample ambient occlusion at half resolution, 4 to 7 shadow taps, planar floor mirror, baked bounce light, volumetric light, bloom, film curve. The automatic setting never goes above High, so a strong graphics card is never used.

## What gets better, in order of what the eye notices
1. **Materials.** Photo-scanned CC0 sets (colour, normal, roughness, height, occlusion) at 2K, 4K where the player stands close: `assets/hd/`, loaded on desktop only. Height gives real depth (parallax with self-shadow) on brick, rubble, tile, asphalt. Second detail normal at arm's length. Dirt, damp and edge wear by position, so no repeat is seen.
2. **People.** Skin that scatters light, eyes that catch it, hair cards, cloth weave, sharper faces and hands.
3. **Machines and guns.** 2K sets, clear coat, scratches, dust, fingerprints; bevels on every edge.
4. **Light.** Temporal anti-aliasing with sharpening; horizon-based occlusion with bent normals; screen-space reflections on every wet and polished surface, falling back to the mirror and probes; soft shadows that widen with distance (PCSS); contact shadows; one bounce of screen-space light; finer bake; more lights.
5. **Air and lens.** Finer volumetrics with temporal accumulation, depth of field when aiming and in story scenes, motion blur for fast turns (can be switched off), better bloom and tone curve.
6. **Density.** Small props, cables, litter, decals; more geometry near the player.

## Rules
- Quality `ultra` and a new `max` tier; the automatic setting may climb to them on a strong card and always comes back down when it cannot hold 60.
- Desktop assets are fetched after the first scene is playable where possible; no chapter over 120 MB on desktop. The phone download does not grow by a byte.
- Every step is judged by the same camera views before and after, at 1920 x 1080 and at 2560 x 1440.
- Every source in `docs/CREDITS.md`.

## Who it is for
Desktop with a controller comes first: judge the picture, the aim, the prompts and the menus that way, on a big screen from a chair as well as up close. Keyboard and mouse, and touch, stay fully supported. The phone version is small but the best a phone can hold.
- Controller feel is part of the pass: stick curves, aim help, vibration per event (each gun, each machine's step, the turbines), triggers, every prompt and card with the right button, every menu without a mouse.
