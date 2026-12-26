// One September evening and the night after it, in the terms of garden.js' table (H, WHITE).
const TOWN = [.056, .050, .038, .20];
export const perfectHours = H => [
  // 0 ten to six: it has rained, and stopped as advertised. The sun comes up the street, flat
  H({ sky: [.88, .90, 1.00], amb: [.062, .062, .064], room: [.38, .31, .22], fog: [.0020, .0026, .12, 1.2], exp: 1.14, rim: [1.32, .96, .56], fill: [.60, .60, .62], far: .75 }, { z: [.12, .19, .32], h: [.56, .44, .30], g: [.72, .42, .16], r: [.60, .36, .14], dark: [.42, .40, .42], lit: [1.05, .84, .56], k: [4, 14] }, { sun: [6.8, 4.4, 2.05], at: [3.62, .30], day: [.42, .38, .33], clear: .86, photo: [1.0, .84, .62], bnc: TOWN, stm: [1, .3] }),
  // 1 seven: dusk
  H({ sky: [.34, .36, .52], amb: [.042, .042, .054], room: [.20, .15, .12], fog: [.0022, .0026, .10, 1.2], exp: 1.42, rim: [1.05, .62, .38], fill: [.40, .40, .50], far: .5 }, { z: [.05, .085, .18], h: [.42, .27, .20], g: [.66, .28, .09], r: [.52, .22, .08], dark: [.16, .14, .20], lit: [.70, .38, .24], k: [4, 14] }, { sun: [1.6, .72, .30], at: [3.9, .05], day: [.18, .16, .19], clear: .9, bnc: TOWN, stm: [.6, .2] }),
  // 2 twelve minutes past three: nobody, and the rails shining
  H({ sky: [.110, .145, .235], amb: [.022, .028, .044], room: [.03, .036, .052], fog: [.0020, .0022, .10, 1.2], exp: 1.86, rim: [.50, .48, .46], fill: [.24, .28, .38], far: .3 }, { z: [.007, .012, .028], h: [.026, .034, .058], dark: [.012, .016, .028], lit: [.034, .040, .058], k: [3, 9] }, { day: [.018, .025, .042], clear: .9, stars: .8, bnc: TOWN, stm: [.6, .2] }),
  // 3 seventeen minutes past
  H({ sky: [.150, .090, .130], amb: [.034, .020, .026], room: [.05, .022, .026], fog: [.0036, .0040, .10, 1.2], exp: 1.80, rim: [.95, .30, .22], fill: [.32, .20, .24], far: .3 }, { z: [.010, .010, .022], h: [.070, .024, .030], dark: [.022, .012, .020], lit: [.090, .034, .036], k: [3, 9] }, { day: [.030, .018, .026], clear: .9, stars: .6, bnc: [.05, .03, .03, .2], stm: [.6, .2] }),
];
