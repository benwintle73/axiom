# MERCER

**We built them. They ended us. We fight back.**

A sci-fi first-person shooter that runs in a web browser, on a computer, phone or iPad, with touch, mouse and keyboard, or a PlayStation or Xbox controller. Earth, 2065: the machines were built to protect us and have decided the world is better without us. You are Kade Mercer, who helped build them.

It is being made one chapter at a time. **Chapter 1: Blackout** is playable: the night the lights went out, from a ruined lobby to the last radio in the metro. **Chapter 2: The Fallen**: six months later, a flooded suburb in the fog, and the first people you have seen alive. AXIOM studies how you fight and sends machines built to beat it.

## Play

`npm start` (or `node tools/serve.mjs`), then open http://localhost:8080.

| | Mouse and keyboard | Controller |
|---|---|---|
| Move, look | WASD, mouse | sticks |
| Fire, aim | left, right button | R2, L2 |
| Dodge | Q | R1 |
| Pulse grenade | G | L1 |
| Reload, switch | R, wheel | Square, Triangle |
| Sprint, crouch, jump | Shift, C, Space | L3, Circle, Cross |

Dodge at the moment a machine strikes and they all hesitate.

## Inside

- `docs/ENGINE_RENDER.md` lighting; `docs/CREDITS.md` voices and fonts
- `src/core/learn.js` the mind that studies how you fight. `npm test` checks it
