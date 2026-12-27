// The knight: 1.62 = model unit. All pose numbers in metres of his own root space (x = his left, z = forward), {w:true} = world.
import * as THREE from 'three'; import { Rig } from './rig.js'; import { model } from './assets.js'; import { ground } from './land.js';
export const KS = 1.62; const D = Math.PI / 180, mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export const REST = { handL: [.60, .80, .05], handR: [-.60, .80, .05], footL: [.235, .12, -.07], footR: [-.235, .12, -.07] };
export async function createKnight({ scene, helmet = 'helmet', E = null } = {}) {
  const root = new THREE.Group(); root.rotation.order = 'YXZ'; scene.add(root); const r = await Rig.load('knight'); r.mesh.scale.setScalar(KS); root.add(r.mesh);
  const neck = r.names.neck, h = new THREE.Group(); let hr = null; h.scale.setScalar(.80 / KS); if (helmet === 'helmet') { hr = await Rig.load('helmet'); h.add(hr.mesh); hr.mesh.position.set(0, -.10, -.13); } else { const m = await model(helmet); h.add(m); if (helmet === 'helm_b') { m.rotation.y = -Math.PI / 2; m.position.set(0, -.05, 0); m.scale.setScalar(.62); } else { m.position.set(0, -.06, .02); m.scale.setScalar(.66); } } neck.add(h);
  const sockets = {}; for (const s of ['L', 'R']) { const o = new THREE.Object3D(); r.names['hand' + s].add(o); o.position.set((s === 'L' ? 1 : -1) * .022, -.062, .012); sockets[s] = o; }
  const col = new THREE.Object3D(); neck.add(col); col.position.set(0, .0, 0);
  // P: see the names; anything missing = standing at rest
  function set(P) { r.reset(); if (P.quat) { root.quaternion.copy(P.quat); } else root.rotation.set((P.pitch || 0) * D, (P.yaw || 0) * D, (P.roll || 0) * D); root.position.fromArray(P.pos || [0, 0, 0]); const hp = P.hip || [0, 0, 0]; r.move('pelvis', hp[0] / KS, hp[1] / KS, hp[2] / KS); r.rot('pelvis', ...(P.pelvis || [0, 0, 0])); r.rot('chest', ...(P.chest || [0, 0, 0]));
    root.updateMatrixWorld(true); const rs = root;
    for (const s of ['L', 'R']) { const q = s === 'L' ? 1 : -1, L = P['leg' + s] || {}, f = L.p || REST['foot' + s]; const pole = L.pole || [q * .25, 0, 1]; const tgt = L.w ? f : f; r.ik('thigh' + s, 'shin' + s, 'foot' + s, tgt, pole, [0, 0, 1], L.w ? root.parent : rs); r.half('poleyn' + s, 'shin' + s); if (!L.free) r.orient('foot' + s, [L.pitch || 0, (L.yaw ?? 0), L.roll || 0], L.w ? root.parent : rs); else r.rot('foot' + s, L.pitch || 0);
      const A = P['arm' + s] || {}, t = A.p || REST['hand' + s]; r.ik('upper' + s, 'fore' + s, 'hand' + s, t, A.pole || [q * .5, -.25, -1], [q * .35, 0, -1], A.w ? root.parent : rs); r.half('couter' + s, 'fore' + s); r.half('pauldron' + s, 'upper' + s, .55); if (A.hand) r.orient('hand' + s, A.hand, A.w ? root.parent : rs); else if (A.twist) r.rot('hand' + s, ...A.twist); const c = A.curl ?? 14; r.rot('fing' + s, (A.curlx ?? 0), 0, -q * c);
      r.half('tasset' + s, 'thigh' + s, .5); }
    const cl = P.cloth || [0, 0], fw = (n) => { const v = new THREE.Vector3(0, -1, 0).applyQuaternion(r.names[n].quaternion); return Math.atan2(v.z, -v.y) / D; }; const mxf = Math.max(fw('thighL'), fw('thighR'), 0), mnf = Math.min(fw('thighL'), fw('thighR'), 0); r.rot('clothF', -mxf * .85 + cl[0], 0, cl[1]); r.rot('clothB', -mnf * .7 + cl[0], 0, cl[1]);
    const hd = P.head || [0, 0, 0]; r.rot('neck', ...hd); h.visible = P.helmet !== false; if (P.hoff) { h.position.fromArray(P.hoff); } else h.position.set(0, 0, 0); if (hr) { const p = P.plume || [0, 0, 0]; hr.reset(); hr.rot('p0', p[0] * .3, p[1] * .3, p[2] * .3); hr.rot('p1', p[0] * .4, p[1] * .4, p[2] * .4); hr.rot('p2', p[0] * .6, p[1] * .6, p[2] * .6); hr.rot('p3', p[0] * .8, p[1] * .8, p[2] * .8); }
    root.updateMatrixWorld(true); }
  return { root, rig: r, set, helmet: h, hr, sockets, collar: col };
}
// steps planted in the world: path(s) -> [x, z, yawDeg] ; s = metres travelled ; stride = length of a full two-step cycle. returns {L:{w,p,yaw,pitch}, R, bob, sway}
export function gait(path, s, { stride = 1.5, lift = .16, width = .20, duty = .56, top = ground, ankle = .12 } = {}) { const o = {}; const c = s / stride;
  for (const [k, ph, q] of [['L', 0, 1], ['R', .5, -1]]) { const u = c + ph, n = Math.floor(u), f = u - n; const at = (m) => { const ss0 = (m - ph + duty / 2) * stride, [x, z, y] = path(ss0), a = y * D; const px = x + q * width * Math.cos(a), pz = z - q * width * Math.sin(a); return [px, top(px, pz) + ankle, pz, y]; }; const A = at(n), B = at(n + 1); let p, pt;
    if (f < duty) { p = A.slice(0, 3); pt = 22 * ss(.72, 1, f / duty); p[1] += .10 * ss(.72, 1, f / duty); } else { const v = (f - duty) / (1 - duty), e = v * v * (3 - 2 * v); p = [0, 1, 2].map(i => mix(A[i], B[i], e)); p[1] += lift * Math.sin(Math.PI * Math.pow(v, .8)) + .10 * (1 - ss(0, .5, v)); pt = mix(22, -16, ss(0, .75, v)) * (1 - ss(.85, 1, v)); }
    o[k] = { w: true, p, yaw: mix(A[3], B[3], f < duty ? 0 : (f - duty) / (1 - duty)), pitch: pt }; }
  o.c = c; o.bob = Math.cos(c * 4 * Math.PI); o.sway = Math.sin(c * 2 * Math.PI); return o; }
