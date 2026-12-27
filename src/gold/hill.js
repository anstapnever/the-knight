// The hoard's own surface: gold(x, z) of land.js without the 0.4 m wall around the vessel's place, plus lobes left by old coin slides (within 5 cm).
import { gold as land, POT } from '../land.js'; const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, S = Math.sin;
export function gold(x, z) {
  const dx = x / 11.5, dz = (z - POT[2]) / (z > POT[2] ? 9.6 : 11), r = Math.hypot(dx, dz); let h = land(x, z);
  if (r < .17) { const k = .17 / Math.max(r, 1e-3), e = land(dx * k * 11.5, POT[2] + dz * k * (z > POT[2] ? 9.6 : 11)); const u = Math.max(0, (r - .047) / .123), v = u < .12 ? u * u / .24 : u - .06; h = 5.2 - .3 * Math.min(r, .047) + (e - 5.19) * v / .94; }
  if (h > .12 && r < 1) { const a = Math.atan2(dz, dx), w = r * 21 + 1.5 * S(a * 5 + 2 * S(r * 9)) + 1.1 * S(x * 1.9 + S(z * 1.3)) + .7 * S(z * 2.7 - x * 1.1), f = w - Math.floor(w), tooth = f < .74 ? f / .74 : 1 - (f - .74) / .26, amp = .5 + .5 * S(x * .83 + 2 * S(z * .61) + 1); h += (tooth * tooth * (3 - 2 * tooth) - .5) * .085 * amp * ss(.12, .24, r) * ss(1, .85, r) * ss(.12, .5, h); }
  return h;
}
