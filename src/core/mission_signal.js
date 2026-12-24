import { Mission } from './mission.js'; import { LINES } from './story.js'; import { SIGNAL } from './lines_signal.js'; Object.assign(LINES, SIGNAL);
export class SignalMission extends Mission {
  CP = [[[0, 0, 149.6], 0], [[-22, 0, 47], 20], [[0, 0, 4], 0], [[4, 0, 2], -160], [[2.4, 0, -28.9], 90], [[4, 0, 6], -100], [[50, 0, 20], 100], [[0, 0, -36], 0], [[0, 0, -40], 0], [[0, 0, -40], 0]];
  begin(i, G) { G.snow = Object.assign(G.snow || {}, [{ tod: .1, wind: .3, white: 0, fall: .45 }, { tod: .7, wind: .25, white: 0, fall: .4 }, { tod: 1, wind: .3, white: 0, fall: .4 }, { tod: 1.4, wind: .4, white: 0, fall: .6 }, { tod: 2, wind: .8, white: 0, fall: 1 }, { tod: 2, wind: 1, white: 0, fall: 1 }, { tod: 2, wind: 1, white: 0, fall: 1 }, { tod: 2, wind: .7, white: 0, fall: .8 }, { tod: 2, wind: .3, white: 0, fall: .3 }, { tod: 2.999, wind: .06, white: 0, fall: 0 }][i], { snap: this.jump || this.respawning || i === 0 }); this.obj('Follow the posts', [0, 0, -2.6], 2); }
  tick() { }
}
