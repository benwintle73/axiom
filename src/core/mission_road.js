import { Mission } from './mission.js';
export class RoadMission extends Mission { CP = [[[-.1, 0, -24], 180]]; begin(i, G) { G.player.frozen = false; } tick() {} }
