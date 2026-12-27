// Preview stage with the film's light and simple stand-ins for whatever is missing.
//   export const create = (o) => stage({ ...o, build: async ({THREE, scene, E, q}) => ({ update(t, i, n, cam) {}, prepare(t) {}, pass(ctx) {} }), views: { a: {pos, look, fov, ap, focus, Lr} } })   -> &view=a
//   any view by hand: &cam=px,py,pz,lx,ly,lz,fov,Lr
import * as THREE from 'three'; import { createEngine } from '../engine.js'; import { key as K0 } from '../light.js'; import { ground, HALL, HOLE } from '../land.js';
export async function stage({ canvas, q, build, views, room = true, key: kOpt = {}, envAt = [0, 3, 2] }) {
  const E = createEngine({ canvas }), S = E.scene; E.R.debug.checkShaderErrors = true;
  if (room) { const g = new THREE.PlaneGeometry(34, 62, 170, 310); g.rotateX(-Math.PI / 2); g.translate(0, 0, 3); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, ground(p.getX(i), p.getZ(i))); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x6b5a3a, roughness: .6, metalness: .3 })); m.receiveShadow = m.castShadow = true; S.add(m); const b = new THREE.Mesh(new THREE.BoxGeometry(34, 20, 62), new THREE.MeshStandardMaterial({ color: 0x3a4348, side: THREE.BackSide, roughness: 1 })); b.position.set(0, 9.5, 3); b.receiveShadow = true; S.add(b);
    const s = new THREE.Shape(); s.moveTo(-60, -60); s.lineTo(60, -60); s.lineTo(60, 60); s.lineTo(-60, 60); const h = new THREE.Path(); h.absarc(HOLE.c[0], -HOLE.c[2], HOLE.r, 0, Math.PI * 2); s.holes.push(h); const gg = new THREE.ShapeGeometry(s, 48); gg.rotateX(-Math.PI / 2); gg.translate(0, HALL.top, 0); S.add(E.sunOnly(new THREE.Mesh(gg))); }
  const part = await build({ THREE, scene: S, E, q }) || {}; const first = Object.keys(views)[0], num = q.get('cam')?.split(',').map(Number);
  const key = (t) => K0(t, typeof kOpt === 'function' ? kOpt(t) : kOpt);
  { const k = key(0); E.sun.color.setRGB(...k.col); part.update?.(0, 0, 1, E.cam); S.updateMatrixWorld(true); S.environment = E.capture(envAt, 512).env; }
  const vs = q.get('vs')?.split(','), W = (t) => vs ? ((t + .05) % 10) - .05 : t; // &vs=a,b,c : t 0..9 = first view, 10..19 = second
  const v = (t) => { if (vs) { const c = views[vs[Math.floor((t + .05) / 10)]]; return typeof c === 'function' ? c(W(t)) : c; } if (num) return { pos: num.slice(0, 3), look: num.slice(3, 6), fov: num[6] || 40, Lr: num[7] }; const c = views[q.get('view') || first]; return typeof c === 'function' ? c(t) : c; }; let i = 0, N = 1;
  const film = { view: (t) => { const c = v(t); return { L: { c: c.look, r: c.Lr || 26, far: 60 }, ...c }; }, update(t, cam) { part.update?.(W(t), i++ % N, N, cam); }, key, water: part.pass ? { group: { visible: true, children: [1] }, pass: (c) => part.pass(c) } : null };
  return { engine: E, frame: async (t, w, h, n) => { N = n; i = 0; await part.prepare?.(W(t)); return E.render(film, t, w, h, n); } };
}
