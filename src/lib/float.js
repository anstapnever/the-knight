// Everything that loses its weight. add(target, opts): target = Object3D or [InstancedMesh, index]. Its transform at the moment of add() is the rest place.
// The motion is a pure function of time: it lets go, rises, drifts and turns, hangs still at t = HANG, falls after FALL and lands exactly where it was, with a small bounce.
import * as THREE from 'three'; import { T } from '../timeline.js'; import { clamp, ss, rng } from './util.js';
const H = new THREE.Vector3(), Q = new THREE.Quaternion(), M = new THREE.Matrix4(), A = new THREE.Matrix4(), B = new THREE.Matrix4();
export function motion(o, t) { // -> {y, x, z, a} offsets from rest
  const s = o.seed * 6.2832, ts = Math.min(t, T.HANG + (t - T.HANG) * 0); // the world stops dead in the silence
  const u = Math.max(0, ts - o.delay), k = 1 - Math.exp(-u * u / (2 * o.tau * o.tau)); const wob = ss(0, 3, u);
  let y = o.H * k + wob * (.5 * Math.sin(ts * .9 + s) + .25 * Math.sin(ts * 1.7 + s * 2.3)) * o.wob, x = wob * o.wob * (.8 * Math.sin(ts * .53 + s * 1.7) + o.dx * k), z = wob * o.wob * (.8 * Math.cos(ts * .47 + s * 2.9) + o.dz * k), a = o.spin * (u * k + .4 * wob * Math.sin(ts * .7 + s));
  if (t > T.FALL) { const f = t - T.FALL - o.lag, g = 34; if (f > 0) { const y0 = Math.max(y, .001), tf = Math.sqrt(2 * y0 / g), q = clamp(f / tf); if (f < tf) { y = y0 - .5 * g * f * f; } else { const b = f - tf, v = Math.min(4.5, Math.sqrt(2 * g * y0) * .16), T1 = 2 * v / g, T2 = T1 * .45; y = b < T1 ? v * b - .5 * g * b * b : b < T1 + T2 ? v * .45 * (b - T1) - .5 * g * (b - T1) ** 2 : 0; }
      const e = 1 - ss(0, 1, q); x *= e; z *= e; const turn = Math.round(a / 6.2832) * 6.2832; a = turn + (a - turn) * e + (f > tf ? .06 * Math.sin((f - tf) * 38) * Math.exp(-(f - tf) * 9) : 0); } }
  return { x, y, z, a };
}
export function createFloat() { const L = [], IM = new Set(); let n = 0;
  return { list: L, motion,
    // H = how high it goes, tau = how slowly, delay = when it lets go (s), spin = rad/s, wob = size of the drift (units), pivot = local point it turns about
    add(target, { H: h = 8, tau = 2.2, delay = 0, spin = .35, wob = 1, dx = 0, dz = 0, lag = null, pivot = null, seed = null, axis = null, on = null } = {}) { const r = rng(++n * 31 + 7), sd = seed ?? r(); const o = { target, H: h, tau, delay, spin: spin * (r() < .5 ? -1 : 1), wob, dx, dz, lag: lag ?? r() * .22, seed: sd, axis: axis ? new THREE.Vector3(...axis).normalize() : new THREE.Vector3(r() - .5, (r() - .5) * .7, r() - .5).normalize(), rest: new THREE.Matrix4(), pivot: new THREE.Vector3(), on };
      if (Array.isArray(target)) { target[0].getMatrixAt(target[1], o.rest); IM.add(target[0]); } else { target.updateMatrix(); o.rest.copy(target.matrix); target.matrixAutoUpdate = false; } if (pivot) o.pivot.set(...pivot); o.pivot.applyMatrix4(o.rest); L.push(o); return o; },
    matrixAt(o, t, out = new THREE.Matrix4()) { const m = motion(o, t); Q.setFromAxisAngle(o.axis, m.a); A.makeRotationFromQuaternion(Q); B.makeTranslation(-o.pivot.x, -o.pivot.y, -o.pivot.z); out.makeTranslation(o.pivot.x + m.x, o.pivot.y + m.y, o.pivot.z + m.z).multiply(A).multiply(B).multiply(o.rest); return out; },
    update(t) { for (const o of L) { this.matrixAt(o, t, M); if (o.on) o.on(M, t); if (Array.isArray(o.target)) o.target[0].setMatrixAt(o.target[1], M); else { o.target.matrix.copy(M); o.target.matrixWorldNeedsUpdate = true; } } for (const m of IM) m.instanceMatrix.needsUpdate = true; } };
}
