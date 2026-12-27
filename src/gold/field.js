// The hoard as a height field: coins are dropped one after another and each one rests on what already lies there.
import { floor, POT } from '../land.js'; import { gold } from './hill.js'; import { rng, ss, clamp } from '../lib/util.js';
export const X0 = -12.6, X1 = 12.6, Z0 = -25.6, Z1 = 14.4, GS = .08;                       // extent and the grid of the visible base surface
const s1 = Math.sin, wob = (x, z) => (s1(x * 11.3 + 2.1 * s1(z * 7.9)) + s1(z * 12.7 + 1.9 * s1(x * 8.7 + 1.3)) + .7 * s1((x + z) * 19.1 + 1.5 * s1((x - z) * 9.3))) * .0042 + (s1(x * 4.1 + 1.3 * s1(z * 3.3)) + s1(z * 4.7 + s1(x * 3.7))) * .008;
const flat = (x, z) => ss(.38, .75, Math.hypot(x - POT[0], z - POT[2]));                     // the vessel's place stays level
export const baseY = (x, z) => gold(x, z) - .016 + wob(x, z) * flat(x, z) * ss(.0, .08, gold(x, z));
export function makeField(x0, x1, z0, z1, cs, wrap = false) {
  const nx = Math.round((x1 - x0) / cs), nz = Math.round((z1 - z0) / cs), H = new Float32Array(nx * nz), B = new Uint8Array(nx * nz); const W = (i, n) => wrap ? ((i % n) + n) % n : i < 0 ? 0 : i >= n ? n - 1 : i;
  const F = { nx, nz, H, B, cs, x0, z0 }; const id = (x, z) => W(Math.floor((z - z0) / cs), nz) * nx + W(Math.floor((x - x0) / cs), nx); F.id = id;
  F.h = (x, z) => H[id(x, z)];
  F.lin = (x, z) => { const u = (x - x0) / cs - .5, v = (z - z0) / cs - .5, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, i0 = W(i, nx), i1 = W(i + 1, nx), j0 = W(j, nz) * nx, j1 = W(j + 1, nz) * nx; return (H[j0 + i0] * (1 - a) + H[j0 + i1] * a) * (1 - b) + (H[j1 + i0] * (1 - a) + H[j1 + i1] * a) * b; };
  // rest a disc (radius r, thickness th) at x, z: weighted plane through the highest supports. result in F.o = [y centre, slope x, slope z, support height]
  const SX = [0], SZ = [0]; for (let k = 0; k < 10; k++) { SX.push(Math.cos(k * .62832) * .86); SZ.push(Math.sin(k * .62832) * .86); } for (let k = 0; k < 5; k++) { SX.push(Math.cos(k * 1.25664 + .3) * .45); SZ.push(Math.sin(k * 1.25664 + .3) * .45); }
  const N = SX.length, e = new Float64Array(N), hh = new Float64Array(N); F.o = [0, 0, 0, 0];
  F.settle = (x, z, r, th) => { for (let k = 0; k < N; k++) hh[k] = H[id(x + SX[k] * r, z + SZ[k] * r)]; let c = 0, a = 0, b = 0;
    for (let it = 0; it < 3; it++) { let w0 = 0, wx = 0, wz = 0, xx = 0, zz = 0, xz = 0, h0 = 0, hx = 0, hz = 0; for (let k = 0; k < N; k++) { const px = SX[k] * r, pz = SZ[k] * r, w = it ? Math.exp(clamp((hh[k] - c - a * px - b * pz) / .0022, -5, 4)) : 1, y = hh[k]; w0 += w; wx += w * px; wz += w * pz; xx += w * px * px; zz += w * pz * pz; xz += w * px * pz; h0 += w * y; hx += w * y * px; hz += w * y * pz; }
      xx += r * r * .02 * w0; zz += r * r * .02 * w0; const D = w0 * (xx * zz - xz * xz) - wx * (wx * zz - xz * wz) + wz * (wx * xz - xx * wz); if (Math.abs(D) < 1e-16) break;
      c = (h0 * (xx * zz - xz * xz) - wx * (hx * zz - xz * hz) + wz * (hx * xz - xx * hz)) / D; a = (w0 * (hx * zz - xz * hz) - h0 * (wx * zz - xz * wz) + wz * (wx * hz - hx * wz)) / D; b = (w0 * (xx * hz - hx * xz) - wx * (wx * hz - hx * wz) + h0 * (wx * xz - xx * wz)) / D; const l = Math.hypot(a, b); if (l > 1.1) { a *= 1.1 / l; b *= 1.1 / l; } }
    let m = -1; for (let k = 0; k < N; k++) m = Math.max(m, hh[k] - c - a * SX[k] * r - b * SZ[k] * r); c += Math.max(0, m - .0012); F.o[0] = c + th * .5; F.o[1] = a; F.o[2] = b; F.o[3] = c; return F.o; };
  F.lay = (x, z, r, top, a, b) => { const k = Math.ceil(r / cs); const i0 = Math.floor((x - x0) / cs), j0 = Math.floor((z - z0) / cs); for (let j = -k; j <= k; j++) for (let i = -k; i <= k; i++) { const px = x0 + (i0 + i + .5) * cs - x, pz = z0 + (j0 + j + .5) * cs - z; if (px * px + pz * pz > r * r) continue; const q = W(j0 + j, nz) * nx + W(i0 + i, nx), y = top + a * px + b * pz; if (y > H[q]) H[q] = y; } };
  return F;
}
// quaternion of a coin lying on the plane y = a x + b z, spun by phi, w >= 0
export function lie(a, b, phi, o) { const l = Math.hypot(a, 1, b), nx = -a / l, ny = 1 / l, nz = -b / l; let qx = nz, qz = -nx, qw = 1 + ny, m = Math.hypot(qx, qz, qw); qx /= m; qz /= m; qw /= m; const s = Math.sin(phi / 2), c = Math.cos(phi / 2); /* tilt * spinY */ let X = qx * c - qz * s, Y = qw * s, Z = qz * c + qx * s, Wq = qw * c; if (Wq < 0) { X = -X; Y = -Y; Z = -Z; Wq = -Wq; } o[0] = X; o[1] = Y; o[2] = Z; o[3] = Wq; return o; }
export const KINDS = (h) => h < .60 ? 0 : h < .77 ? 1 : h < .91 ? 2 : h < .955 ? 3 : 4;             // gold, pale gold, red gold, silver, blackened
export const PER = 1150, CELL = .5, BL = 32;
// all coins of the hoard. -> {F, blocks, data (2 rgba texels per coin), n}
export function pour(F, avoid) {
  const r = rng(4711), cx = Math.round((X1 - X0) / CELL), cz = Math.round((Z1 - Z0) / CELL), cells = Array.from({ length: cx * cz }, () => []); const C = [], q = [0, 0, 0, 0]; const N = Math.round((X1 - X0) * (Z1 - Z0) * PER);
  const P = [], push = (x, y, z, rad, qx, qy, qz, kind, seed, top) => { P.push(x, y, z, rad, qx, qy, qz, kind, seed, top); };
  for (let i = 0; i < N; i++) {
    const x = r.range(X0 + .06, X1 - .06), z = r.range(Z0 + .06, Z1 - .06), g = gold(x, z), u = r(), sd = r(), kr = r(), rr = r(), ph = r() * 6.2832, od = r();
    let p = ss(.0, .05, g); if (p < 1) { let e = 0; for (const [a, b] of [[.35, 0], [-.35, 0], [0, .35], [0, -.35], [.9, .4], [-.9, -.4], [.4, -.9], [-.4, .9]]) e = Math.max(e, gold(x + a, z + b)); p = Math.max(p, .30 * ss(.0, .07, e) * (.35 + .65 * ss(-.6, .7, Math.sin(x * 2.3 + 2 * Math.sin(z * 1.7)) + Math.sin(z * 2.9 + 1.5 * Math.sin(x * 1.3))))); if (z > -7) p = Math.max(p, .0035 + .022 * ss(.45, .95, Math.sin(x * .9 + 2 * Math.sin(z * .55)) * Math.sin(z * .8 + 1.2 * Math.sin(x * .7)))); } if (z < -18.5) p *= .55; if (u > p) continue;
    if (Math.hypot(x - POT[0], z - POT[2]) < .115) continue;                                           // under the vessel nobody sees them
    const rad = .0165 + .0105 * Math.pow(rr, 1.3), th = rad * .15; const bl = F.B[F.id(x, z)]; if (bl === 1) continue; if (bl === 2 && od < .72) continue; let bad = false; for (let k = 0; k < 6 && !bad; k++) bad = F.B[F.id(x + Math.cos(k * 1.0472) * rad * .7, z + Math.sin(k * 1.0472) * rad * .7)] === 1; if (bad) continue;
    const o = F.settle(x, z, rad, th); let a = o[1], b = o[2], y = o[0]; if (od > .955 && g > .05) { const t = r.range(.25, .7), w = r() * 6.2832; a += Math.cos(w) * t; b += Math.sin(w) * t; y += rad * t * .55; } else if (od > .93) y += .001;
    F.lay(x, z, rad, y + th * .5, a, b); lie(a, b, ph, q); push(x, y, z, rad, q[0], q[1], q[2], KINDS(kr), sd, y + th * .5);
  }
  const n = P.length / 10; // how deep is every coin under the others
  for (let i = n - 1; i >= 0; i--) { const k = i * 10, x = P[k], z = P[k + 2], rad = P[k + 3], qx = P[k + 4], qy = P[k + 5], qz = P[k + 6], qw = Math.sqrt(Math.max(0, 1 - qx * qx - qy * qy - qz * qz)); const nx = 2 * (qx * qy - qw * qz), ny = 1 - 2 * (qx * qx + qz * qz), nz = 2 * (qy * qz + qw * qx); let oc = 0, cov = 0;
    for (let j = 0; j < 9; j++) { const px = j ? Math.cos(j * .7854) * rad * .75 : 0, pz = j ? Math.sin(j * .7854) * rad * .75 : 0, y = P[k + 9] - (nx * px + nz * pz) / ny, d = F.h(x + px, z + pz) - y; oc += clamp(d / .012); if (d > .0025) cov++; } if (cov === 9) continue; oc /= 9;
    const c = Math.min(cz - 1, Math.floor((z - Z0) / CELL)) * cx + Math.min(cx - 1, Math.floor((x - X0) / CELL)); cells[c].push(i, oc); }
  let nb = 0; for (const c of cells) nb += Math.ceil(c.length / 2 / BL); const TW = 2048, H = Math.ceil(nb * BL * 2 / TW), data = new Float32Array(TW * H * 4), blocks = []; let b = 0, tot = 0;
  for (let ci = 0; ci < cells.length; ci++) { const c = cells[ci], m = c.length / 2; if (!m) continue; tot += m; const x = X0 + (ci % cx + .5) * CELL, z = Z0 + (Math.floor(ci / cx) + .5) * CELL; const cell = { x, y: F.h(x, z), z, first: b, nb: Math.ceil(m / BL), m }; 
    for (let j = 0; j < m; j++) { const k = c[j * 2] * 10, w = (b * BL + j) * 8; data[w] = P[k]; data[w + 1] = P[k + 1]; data[w + 2] = P[k + 2]; data[w + 3] = Math.floor(P[k + 8] * 4095) + c[j * 2 + 1] * .98; data[w + 4] = P[k + 4]; data[w + 5] = P[k + 5]; data[w + 6] = P[k + 6]; data[w + 7] = P[k + 7] + P[k + 3] * 10; }
    for (let j = m; j < cell.nb * BL; j++) data[(b * BL + j) * 8 + 7] = -1; blocks.push(cell); b += cell.nb; }
  return { cells: blocks, data, TW, TH: H, n: tot, nb };
}
