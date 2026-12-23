# AXIOM in Unreal: the parts that can be checked without Unreal
Not a game yet, and there is no .uproject here on purpose: nothing goes in that has not been run.

- `Core/AxiomPattern.h`: the machine that remembers a route, as plain C++17 for an Unreal component to call. `Tests/run.sh` compiles and tests it (30, 60 and 144 fps, warning time, forgetting, checkpoints).
- `SourceAssets/export_robots.py`: Reaper, Sentinel, Hunter and Scout as skinned FBX at real size, with textures. Each file is read back and checked. They have not been opened in Unreal.

Missing before anything can be built: Unreal Engine 5, and a machine with a graphics card to run it on.

The browser game stays the game. Unreal has to earn the move: one encounter rebuilt, and compared for play, picture and speed.
