// The ground everybody agrees on. 1 unit = 1 metre. x right, y up, +z toward the entrance and the main camera.
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export const HALL = { x: 17, z0: -28, z1: 34, top: 19 };            // cave: walls about x = +-17, back wall z0, entrance wall z1, vault 19 high
export const POT = [0, 5.2, -14];                                   // the vessel stands here (its foot)
export const SUN = (() => { const v = [.17, .96, .24], l = Math.hypot(...v); return v.map(q => q / l); })();   // toward the light: a shaft falls through the hole in the vault
export const HOLE = { c: [POT[0] + SUN[0] / SUN[1] * (HALL.top - POT[1]), HALL.top, POT[2] + SUN[2] / SUN[1] * (HALL.top - POT[1])], r: 2.3 };
export const PUDDLE = { c: [3.4, 0, 9.2], r: 1.5 };                 // still water in a dip of the floor, level y = -.03
export const BRAZ = [[-7.2, 7.5], [7.6, 6.2], [-10.8, -4.5], [11.2, -6]]; // braziers x, z (bowl rim 1.7 m high)
export const COLS = [[-11.5, 16], [11.5, 16], [-12.6, 6], [12.6, 6], [-13.2, -12], [13.2, -12], [-11, 26], [11, 26]];
export const GATE = [0, 0, 33];
const n2 = (x, z) => Math.sin(x * 1.31 + 1.7 * Math.sin(z * .83)) * .5 + Math.sin(z * 1.73 + 1.3 * Math.sin(x * 1.07 + 2)) * .5;
// top surface of the treasure (0 on the bare floor)
export function gold(x, z) {
  const dx = x / 11.5, dz = (z - POT[2]) / (z > POT[2] ? 9.6 : 11), r = Math.hypot(dx, dz);
  let h = 5.2 * Math.pow(Math.max(0, 1 - r), 1.12) * (1 + .07 * n2(x * .9, z * .9) * ss(.08, .3, r)) + .10 * n2(x * 2.1, z * 2.1) * ss(1, .75, r) * ss(.06, .25, r);
  if (r < .07) h = 5.2 - .3 * r;                                    // small flat top
  const w = 3.4 + 1.2 * Math.sin(z * .5), t = Math.max(0, .16 + .10 * n2(x, z)) * ss(w + 2.2, w - 1.2, Math.abs(x - .8 * Math.sin(z * .35))) * ss(12, 4, z) * ss(-12, -6, z); // coins spilled along the hall
  return Math.max(0, h, t);
}
export function floor(x, z) { const d = Math.hypot(x - PUDDLE.c[0], (z - PUDDLE.c[2]) * 1.25) / PUDDLE.r; return -.11 * ss(1.15, .3, d); }
export const ground = (x, z) => Math.max(floor(x, z), gold(x, z));
