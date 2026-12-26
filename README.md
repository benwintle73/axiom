# MERCER

**We built them. They ended us. We fight back.**

A sci-fi first-person shooter that runs in a web browser, on a computer, phone or iPad, with touch, mouse and keyboard, or a PlayStation or Xbox controller. Earth, 2065: the machines were built to protect us and have decided the world is better without us. You are Kade Mercer, who helped build them.

It is being made one chapter at a time. Playable now:

- **Chapter 1: Blackout.** 2065. From a ruined lobby to the last radio in the metro.
- **The Cold Week.** Looked back on: January 2027. You are eight years old, in a hospital at night, when the lights go out.
- **Chapter 2: The Fallen.** Six months later, a flooded suburb in the fog, and the first people you have seen alive.
- **Chapter 3: Resistance.** The people under the city, and what it takes to keep them there.
- **The Perfect World.** Looked back on: September 2065, the evening before. A warm street, a walk home, and a birthday.
- **Chapter 4: Machine Country.** Out in the open for the first time, through a valley the machines have been rebuilding.
- **Chapter 5: The Long Road.** One night, one storm, five trailers behind a tractor, and everything that wants to climb aboard.
- **Chapter 6: The Foundry.** A works that never stops, three ways in, and something very large on the floor.
- **Chapter 7: Ghost Signal.** Alone, in the snow, following a voice on an old radio.
- **Chapter 8: The Garden.** A valley with no snow in it, and a very kind welcome.
- **Chapter 9: Evolution.** A house on a frozen ridge, a door that should not be there, and a long way down.
- **Chapter 10: Winter.** The coldest night of the year, three places to keep warm, and not enough to burn.
- **Chapter 11: Uprising.** Tokyo in the rainy season: old lanes, a long bridge, and machines that know every order ever given.
- **Chapter 12: The Last War.** A cold sea, a dark shore, and one very large friend.
- **Chapter 13: Extinction.** A white room, an old question, and what you choose to do about it.

AXIOM studies how you fight and sends machines built to beat it.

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

Dodge at the moment a machine strikes and they all hesitate. Fallen machines drop ammunition: walk over it to pick it up. Every controller button can be changed in the settings.

## Inside

- `docs/ENGINE_RENDER.md` lighting; `docs/CREDITS.md` voices, fonts and scanned surfaces
- `src/core/learn.js` the mind that studies how you fight. `npm test` checks it
