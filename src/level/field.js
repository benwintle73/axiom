// A height field on a regular grid, drawn and stood on as the same triangles. Vertices sit on multiples of `s`; the diagonal of every cell runs from (0,0) to (1,1).
export class Field {
  constructor(f, x0, x1, z0, z1, s, surface = () => 'snow') {
    const nx = this.nx = Math.round((x1 - x0) / s) + 1, nz = this.nz = Math.round((z1 - z0) / s) + 1, H = this.H = new Float32Array(nx * nz); Object.assign(this, { x0, x1, z0, z1, s, surface }); let top = -1e9;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) top = Math.max(top, H[j * nx + i] = f(x0 + i * s, z0 + j * s)); this.top = top;
  }
  at(x, z) {
    const { nx, nz, H } = this; let u = (x - this.x0) / this.s, v = (z - this.z0) / this.s; u = Math.min(nx - 1.001, Math.max(0, u)); v = Math.min(nz - 1.001, Math.max(0, v)); const i = u | 0, j = v | 0, k = j * nx + i; u -= i; v -= j; const a = H[k], d = H[k + nx + 1];
    return u > v ? a + (H[k + 1] - a) * u + (d - H[k + 1]) * v : a + (H[k + nx] - a) * v + (d - H[k + nx]) * u;
  }
  normal(x, z, out, e = this.s) { const a = this.at(x - e, z) - this.at(x + e, z), b = this.at(x, z - e) - this.at(x, z + e); return out.set(a, 2 * e, b).normalize(); }
}
