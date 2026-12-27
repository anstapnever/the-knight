// The gaffer. Cold cave, pale shaft of daylight on the treasure, everything alive is lit by fire.
import { SUN, BRAZ } from './land.js';
const fl = (t, s) => 1 + .10 * Math.sin(t * 9.1 + s) + .07 * Math.sin(t * 17.3 + s * 2.1) + .05 * Math.sin(t * 31.7 + s * 3.7);  // flicker
export const brazier = (k, t, p = 60) => { const [x, z] = BRAZ[k], f = fl(t, k * 2.4) * p; return { pos: [x + .05 * Math.sin(t * 7 + k), 2.15 + .06 * Math.sin(t * 11 + k), z], col: [f * 1.0, f * .47, f * .14], size: .32, tall: 1.6, fov: 1.35, far: 45 }; };
// dome: d = direction the light comes from. cold from above, a little more from the hole, faint warm bounce from the gold behind
export const dome = (d) => { const u = Math.max(0, d.y), h = Math.pow(Math.max(0, d.x * SUN[0] + d.y * SUN[1] + d.z * SUN[2]), 6), b = Math.max(0, -d.z) * (1 - u); return [.24 + .26 * u + .7 * h + .42 * b, .40 + .54 * u + 1.05 * h + .28 * b, .54 + .78 * u + 1.3 * h + .14 * b]; };
export const key = (t, o = {}) => ({ dir: SUN, col: [15, 16, 15.6], size: .02, dome, air: .0062, fog: .006, haze: [.020, .045, .062], glow: .00035, exp: 1.55, lights: [0, 1, 2, 3].map(k => brazier(k, t)), ...o });
