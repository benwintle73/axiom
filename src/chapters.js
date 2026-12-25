// One entry per chapter. Everything a chapter needs is loaded only when it is played.
export const CHAPTERS = {
  0: { name: 'The Cold Week', place: "St. Columb's", load: async () => ({ layout: (await import('./level/cold/layout.js')).layout, createLevel: (await import('./level/cold/level.js')).createLevel, Mission: (await import('./core/mission_cold.js')).ColdMission }) },
  1: { name: 'Blackout', place: 'Downtown', load: async () => ({ layout: (await import('./level/layout.js')).layout, createLevel: (await import('./level/level.js')).createLevel, Mission: (await import('./core/mission_blackout.js')).BlackoutMission }) },
  2: { name: 'The Fallen', place: 'Alder Reach', load: async () => ({ layout: (await import('./level/suburb/layout.js')).layout, createLevel: (await import('./level/suburb/level.js')).createLevel, Mission: (await import('./core/mission_fallen.js')).FallenMission }) },
  3: { name: 'Resistance', place: 'Under the city', load: async () => ({ layout: (await import('./level/metro/layout.js')).layout, createLevel: (await import('./level/metro/level.js')).createLevel, Mission: (await import('./core/mission_resistance.js')).ResistanceMission }) },
  4: { name: 'Machine Country', place: 'The valley', load: async () => ({ layout: (await import('./level/country/layout.js')).layout, createLevel: (await import('./level/country/level.js')).createLevel, Mission: (await import('./core/mission_country.js')).CountryMission }) },
  5: { name: 'The Long Road', place: 'The interstate', load: async () => ({ layout: (await import('./level/road/layout.js')).layout, createLevel: (await import('./level/road/level.js')).createLevel, Mission: (await import('./core/mission_road.js')).RoadMission }) },
  6: { name: 'The Foundry', place: 'Regional Manufacturing', load: async () => ({ layout: (await import('./level/foundry/layout.js')).layout, createLevel: (await import('./level/foundry/level.js')).createLevel, Mission: (await import('./core/mission_foundry.js')).FoundryMission }) },
  7: { name: 'Ghost Signal', place: 'Tarn Head', load: async () => ({ layout: (await import('./level/signal/layout.js')).layout, createLevel: (await import('./level/signal/level.js')).createLevel, Mission: (await import('./core/mission_signal.js')).SignalMission }) },
  8: { name: 'The Garden', place: 'The valley', load: async () => ({ layout: (await import('./level/garden/layout.js')).layout, createLevel: (await import('./level/garden/level.js')).createLevel, Mission: (await import('./core/mission_garden.js')).GardenMission }) },
  9: { name: 'Evolution', place: 'Under the ice', load: async () => ({ layout: (await import('./level/evolution/layout.js')).layout, createLevel: (await import('./level/evolution/level.js')).createLevel, Mission: (await import('./core/mission_evolution.js')).EvolutionMission }) },
};
export const LAST = 9;
const KEY = 'axiom.done';
export const progress = { any() { try { return localStorage[KEY] !== undefined; } catch { return false; } }, get() { try { return +localStorage[KEY] || 0; } catch { return 0; } }, done(n) { try { localStorage[KEY] = Math.max(n, progress.get()); } catch { } } };
