# Credits

## Voices
Newer recordings (chapter 4 on; the others follow one by one): synthetic, made with Chatterbox by Resemble AI (MIT, https://github.com/resemble-ai/chatterbox) by `tools/audio/speak.py`. What each voice sounds like comes from made-up Kokoro voices (Apache 2.0, https://huggingface.co/hexgrad/Kokoro-82M), some mixed or pitched; no real person's voice was copied for a character. Only the resulting audio is shipped.

Older recordings:
All spoken lines are synthetic. They were generated with the Piper voice "en_US-libritts-high" (trained from scratch on LibriTTS), then re-pitched and processed by `tools/audio/speech.py` and `tools/audio/voices.py`. Changes were made to the generated speech.

- Training data: LibriTTS, by Heiga Zen, Viet Dang, Rob Clark, Yu Zhang, Ron J. Weiss, Ye Jia, Zhifeng Chen and Yonghui Wu, https://www.openslr.org/60/, licence CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). It is built from LibriVox recordings and Project Gutenberg texts, both public domain.
- Voice model: Piper, https://github.com/rhasspy/piper; the model card names the CC BY 4.0 dataset and training from scratch.
- Model speaker numbers: Echo 59, Kade 132, AXIOM 23, emergency band 38, Juno 73. They are synthetic characters and stand for no real person.
- Only the resulting audio is shipped. The text-to-speech software and the model are not part of the game.

## Sound effects and music
Everything else that can be heard is computed from scratch by the scripts in `tools/audio`. No recordings, samples or existing melodies are used.

## Lettering inside the buildings
Signs, posters and labels in the lobby, arcade, metro and platform are drawn by `tools/blender/in_tex.py` with Inter (https://rsms.me/inter/) and JetBrains Mono (https://www.jetbrains.com/lp/mono/), both under the SIL Open Font License 1.1. Only the rendered pictures are shipped. All shop names, posters and models are original.

## Chapter 2
The suburb's exterior, interiors, roof and boats (`sb_*`, `si_*`): original models and textures made for this game. Printed lettering: Inter (SIL OFL 1.1), only the rendered pictures are shipped.

Voices of chapter 2: synthetic, Piper libritts-high as above, speakers 132, 23, 101, 12, 27, 93, 163, 121, 22, 131 and 60; radio 73. Sounds and music of chapter 2 are computed from scratch by the scripts in `tools/audio`.

People of chapters 2 and 3 (`folk*`, `folk3*`): bodies start from the MakeHuman base mesh, targets and weights, CC0, Data Collection AB, Joel Palmius, Jonas Hauquier, https://github.com/makehumancommunity/mpfb2. Clothes, textures and movement were made for this game.

## Chapter 3
- Voices: synthetic, Piper libritts-high as above, speakers 132, 23, 131, 101, 12, 163 and 622 (Reyes); signal 73; crowd 261, 12, 121, 867, 93, 163, 22, 27; child 101. Sounds and music are computed from scratch by the scripts in `tools/audio`.
- All `ml_*` textures and models: made for this game with our own Blender and Python scripts (`tools/blender/ml_*.py`).
- Terminus models and textures (`mt_*`): made for this game. Lettering: Inter, SIL OFL.
- The Stalker (`enemy_stalker*`): made for this game, no outside sources.


## Prologue
- Voices: synthetic, Piper libritts-high as above, speakers 132 (Kade), 75 (Kade as a boy), 2 (Mum), 144 (Grace), 147 (the Steward), 1 and 8 (television and passers-by). Sounds and music are computed from scratch by the scripts in `tools/audio`.
- Hospital models, signs and textures (`mc_*`): made for this game by `tools/blender/mc_*.py`. The walls, lino, brick, quarry tiles and green paint start from Poly Haven scans, CC0: painted_plaster_wall, concrete_floor_worn_001, red_brick_03, terrazzo_tiles, green_metal_rust.
- People (`folk0*`): bodies from the MakeHuman base mesh as in chapter 2, CC0. Clothes and hair made for this game.

## Desktop surfaces
Photo-scanned materials from Poly Haven (polyhaven.com), CC0: asphalt_02, large_floor_tiles_02, dirty_concrete, plus long_white_tiles, concrete_wall_007, wood_floor_worn, rough_linen, brown_leather and blue_metal_plate. Recoloured and packed by `tools/hd_textures.py` and `tools/hd_detail.py`.

## Chapter 4
- Sky: kloppenheim_06_puresky, Poly Haven, CC0. Ground, rock and bark start from Poly Haven scans, CC0: leafy_grass, forest_ground_04, brown_mud_02, rock_face_03, river_small_rocks, gravel_road, withered_grass, pine_bark. Recoloured and packed for this game.
- Trees, plants, animals, machines, vehicles and buildings of this chapter: made for this game with our own scripts.
- Voices: synthetic, Piper libritts-high as above. Sounds and music are computed from scratch by the scripts in `tools/audio`.
- Printed signs (`rd_*`): Overpass, SIL OFL 1.1; only the rendered pictures are shipped.
- House, archive and moor models, cards and textures (`sg_*`): made for this game by `tools/blender/sg_*.py`. Paint, stone, planks, rock, iron and lino start from Poly Haven scans, CC0: blue_painted_planks, stone_wall_04, wood_planks_grey, lichen_rock, worn_corrugated_iron, linoleum_brown.

## Cars for the Unreal version (`tools/blender/ue_car_*.py`)
- All shapes, the wheels, the tyre pictures and lettering, the number plates and the cabin screens: made for this game by the scripts. No real make, badge, tyre brand or state plate is shown; all names on them are invented. Lettering: Inter, SIL OFL 1.1, only the rendered pictures are shipped.
- Surface scans, CC0, from Poly Haven (https://polyhaven.com): "Brown Leather" (`brown_leather`, seats and plastic grain), "Dirty Carpet" (`dirty_carpet`, floor and wheel-arch felt), "Fabric Pattern 07" (`fabric_pattern_07`, headlining weave), "Rusty Metal 04" (`rusty_metal_04`) and "Rust Coarse 01" (`rust_coarse_01`, burnt-out cars).
- Mesh thinning: pyfqmr (MIT, https://github.com/Kramer84/pyfqmr-Fast-Quadric-Mesh-Reduction), a tool only, not shipped.
