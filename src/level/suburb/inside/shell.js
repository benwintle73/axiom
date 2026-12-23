// The seam between the outside and the inside of the houses. Everything from the middle of a wall inwards (inner faces, sash, glass, reveal, curtains) is drawn by inside/*,
// everything from the middle of the wall outwards (cladding, outer trim, sill, shutters) by the outside. Both cut the same holes.
// side n s e w of the box; a..b along the wall (x for n/s, z for e/w), y0..y1. shut: the roller shutter is down. lamp: the one with the lamp behind it
export const WINDOWS = {
  marrin: [{ side: 'n', a: -38.6, b: -36.6, y0: .95, y1: 2.15, lamp: true }, { side: 'n', a: -31.4, b: -29.6, y0: 1.05, y1: 2.15 }, { side: 's', a: -37.6, b: -35.6, y0: .95, y1: 2.15 }, { side: 'e', a: 24, b: 25.8, y0: 1.1, y1: 2.15 }, { side: 'w', a: 24.6, b: 26.2, y0: .95, y1: 2.15 }],
  haddad: [{ side: 'w', a: 45.4, b: 47.2, y0: .95, y1: 2.15, lamp: true }, { side: 's', a: 33.4, b: 35.6, y0: .95, y1: 2.15 }, { side: 'e', a: 42.4, b: 44.2, y0: .95, y1: 2.15 }, { side: 'n', a: 33.8, b: 35.4, y0: .95, y1: 2.15 }],
  brandt: [{ side: 's', a: 29.6, b: 31.6, y0: 1.1, y1: 2.15, shut: true, lamp: true }, { side: 'w', a: -25.6, b: -23.6, y0: .95, y1: 2.15, shut: true }, { side: 'n', a: 31, b: 33, y0: .95, y1: 2.15, shut: true }, { side: 'e', a: -26.4, b: -24.6, y0: .95, y1: 2.15, shut: true }],
  school: [{ side: 's', a: -11.4, b: -8.6, y0: 1.1, y1: 3 }, { side: 's', a: -7.2, b: -4.4, y0: 1.1, y1: 3 }, { side: 's', a: 4.4, b: 7.2, y0: 1.1, y1: 3 }, { side: 's', a: 8.6, b: 11.4, y0: 1.1, y1: 3 }],
};
