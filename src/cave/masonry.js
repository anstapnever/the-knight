// Cut stone: chipped blocks, arches, ribs, plinths, steps. Everything merged into one mesh; uv.x = a number per block.
import * as THREE from 'three'; import { rng, clamp, ss, mix } from '../lib/util.js';
const N = (x, y, z) => Math.sin(x * 2.1 + 1.7 * Math.sin(y * 1.9 + z)) * .5 + Math.sin(y * 3.3 + 1.3 * Math.sin(z * 2.7 + x * 1.3)) * .3 + Math.sin(z * 4.7 + 1.1 * Math.sin(x * 3.9 + y * 2.2)) * .2;
export function bag() { const P = [], T = [], I = []; let nv = 0; return { P, T, I, add(p, i, id = 0, ed) { for (let k = 0; k < p.length; k++) P.push(p[k]); const n = p.length / 3; for (let k = 0; k < n; k++) T.push(id, ed ? ed[k] : 1); for (let k = 0; k < i.length; k++) I.push(i[k] + nv); nv += n; }, geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(nv > 65535 ? new THREE.Uint32BufferAttribute(I, 1) : I); g.computeVertexNormals(); return g; } }; }
const lin = (n, b) => { const a = [-.5, -.5 + b]; for (let i = 1; i < n; i++) a.push(-.5 + b + (1 - 2 * b) * i / n); a.push(.5 - b, .5); return a; };
// worn block w,h,d; chip 0..1 how broken; map(v) -> places the vertex in the world
export function block(B, w, h, d, r, { chip = .5, seg = .42, bev = .045, m = null, map = null } = {}) {
  const s = r() * 900, nx = Math.max(1, Math.round(w / seg)), ny = Math.max(1, Math.round(h / seg)), nz = Math.max(1, Math.round(d / seg)), ax = lin(nx, bev / w), ay = lin(ny, bev / h), az = lin(nz, bev / d), key = new Map(), P = [], I = [], v = new THREE.Vector3(), X = ax.length, Y = ay.length, Z = az.length;
  const cor = [0, 1, 2, 3, 4, 5, 6, 7].map(() => r() < chip * .38 ? r.range(.10, .34) * Math.min(1.4, Math.max(w, h, d)) : 0);
  const id = (i, j, k) => { const q = i + X * (j + Y * k); let n = key.get(q); if (n !== undefined) return n; n = P.length / 3; key.set(q, n); let x = ax[i] * w, y = ay[j] * h, z = az[k] * d; const e = (i === 0 || i === X - 1) + (j === 0 || j === Y - 1) + (k === 0 || k === Z - 1);
    if (e > 1) { const q = bev * (e === 3 ? .60 : .42) * (1 + .9 * N(x * 3 + s, y * 3, z * 3)); if (i === 0) x += q; if (i === X - 1) x -= q; if (j === 0) y += q; if (j === Y - 1) y -= q; if (k === 0) z += q; if (k === Z - 1) z -= q; }
    const g = .018 * N(x * 1.4 + s, y * 1.7, z * 1.5); x += g * 1.2; y += g; z += g;
    const c = cor[(x > 0) + 2 * (y > 0) + 4 * (z > 0)]; if (c) { const sx = Math.sign(x), sy = Math.sign(y), sz = Math.sign(z), o = (w / 2 - Math.abs(x)) + (h / 2 - Math.abs(y)) + (d / 2 - Math.abs(z)), a = c + .05 * N(x * 5, y * 5 + s, z * 5) - o; if (a > 0) { x -= sx * a * .5; y -= sy * a * .5; z -= sz * a * .5; } }
    v.set(x, y, z); if (m) v.applyMatrix4(m); if (map) map(v, x / w + .5, y / h, z / d); P.push(v.x, v.y, v.z); return n; };
  const quad = (a, b, c, e) => I.push(a, b, c, a, c, e);
  for (let j = 0; j < Y - 1; j++) for (let k = 0; k < Z - 1; k++) { quad(id(X - 1, j, k), id(X - 1, j + 1, k), id(X - 1, j + 1, k + 1), id(X - 1, j, k + 1)); quad(id(0, j, k), id(0, j, k + 1), id(0, j + 1, k + 1), id(0, j + 1, k)); }
  for (let i = 0; i < X - 1; i++) for (let k = 0; k < Z - 1; k++) { quad(id(i, Y - 1, k), id(i, Y - 1, k + 1), id(i + 1, Y - 1, k + 1), id(i + 1, Y - 1, k)); quad(id(i, 0, k), id(i + 1, 0, k), id(i + 1, 0, k + 1), id(i, 0, k + 1)); }
  for (let i = 0; i < X - 1; i++) for (let j = 0; j < Y - 1; j++) { quad(id(i, j, Z - 1), id(i + 1, j, Z - 1), id(i + 1, j + 1, Z - 1), id(i, j + 1, Z - 1)); quad(id(i, j, 0), id(i, j + 1, 0), id(i + 1, j + 1, 0), id(i + 1, j, 0)); }
  B.add(P, I, r());
}
// blocks along a curve. pts: Vector3 curve; side: unit vector across; keep(u) -> bool
export function course(B, curve, side, { w = 1, h = .9, len = .95, off = 0, chip = .5, keep = () => true, r, lift = 0 }) {
  const L = curve.getLength(), n = Math.max(2, Math.round(L / len)), T = new THREE.Vector3(), P = new THREE.Vector3(), U = new THREE.Vector3(), S = new THREE.Vector3(...side);
  for (let i = 0; i < n; i++) { const um = (i + .5) / n; if (!keep(um)) continue; const jx = r.range(-.02, .02), gap = .012; block(B, L / n, h, w, r, { chip, map: (v, fx, fy, fz) => { const u = clamp((i + gap + fx * (1 - 2 * gap)) / n, 0, 1); curve.getPointAt(u, P); curve.getTangentAt(u, T); U.crossVectors(S, T).normalize(); if (lift && U.y < 0) U.negate(); v.copy(P).addScaledVector(U, fy * h + off + jx).addScaledVector(S, fz * w + jx); } }); }
}
export const arch = (a, b, top) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), M = A.clone().lerp(B, .5); M.y = top; const c = new THREE.CurvePath(), q = (p, s) => { const m = p.clone().lerp(M, .5), d = p.clone().lerp(M, .28); d.y = mix(p.y, top, .62); const e = p.clone().lerp(M, .62); e.y = mix(p.y, top, .90); return s ? [p, d, e, M] : [M, e, d, p]; }; return new THREE.CatmullRomCurve3([...q(A, 1), ...q(B, 0).slice(1)], false, 'centripetal'); };
