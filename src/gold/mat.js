// Shaders of the hoard: loose coins (static and flying) and the layer below them.
import * as THREE from 'three'; import { GLSL } from '../lib/mat.js';
export const NS = 6, NC = 4, TW = 2048;
const noise = GLSL.split('\n').filter(l => /float h13|float ns\(/.test(l)).join('\n') + '\nfloat n2(vec3 p){ return ns(p)*.65 + ns(p*2.7+5.3)*.35; }';
const DENT = `uniform vec4 uS0[${NS}], uS1[${NS}], uC0[${NC}], uC1[${NC}];
float dent(vec2 p, float y){ float d = 0.;
  for (int i = 0; i < ${NS}; i++){ if (uS0[i].w <= 0.) continue; float R = uS0[i].z, a = distance(p, uS0[i].xy)/R, b = distance(p, uS0[i].xy + uS1[i].xy*uS1[i].z)/(R*1.15); a = smoothstep(1., .55, a); b = max(0., 1.-b*b); d += uS0[i].w*(b*b*.95 - a); }
  for (int i = 0; i < ${NC}; i++){ if (uC1[i].x <= 0.) continue; vec2 q = uC0[i].zw - uC0[i].xy; float L = length(q); q /= L; vec2 e = p - uC0[i].xy; float s = dot(e, q), l = abs(dot(e, vec2(-q.y, q.x)))/uC1[i].y, f = uC1[i].x; float on = smoothstep(-.20, .10, s)*smoothstep(f+.03, f-.12, s), wv = .8+.2*sin(s*23.+3.*sin(s*9.));
    d += on*(-uC1[i].z*wv*smoothstep(1.12, .15, l) + uC1[i].z*.42*wv*smoothstep(.75, 1.15, l)*smoothstep(1.9, 1.25, l)); float g = (s-f-.10)/.17; d += uC1[i].w*exp(-g*g)*smoothstep(1.7, .2, l); }
  return max(d, -.72*max(y, 0.)); }`;
const HUE = `${noise}
// grime of the place: x soot, y dust, z redness
vec3 place(vec3 w){ float a = n2(vec3(w.xz*.62, 3.)), b = n2(vec3(w.xz*1.55, 9.)), c = n2(vec3(w.xz*.35, 21.)); vec2 q = (w.xz - vec2(.9, 6.2))/vec2(3.1, 3.8); float fire = exp(-dot(q, q)*1.6)*(.55 + .9*b); return vec3(clamp(smoothstep(.58, .82, a)*.55 + fire*.75, 0., 1.), smoothstep(.50, .78, b)*(.35+.65*smoothstep(2.2, .0, w.y)), c); }
void metal(float kind, float seed, vec3 pl, float open, float cav, float hi, out vec3 c, out float r, out float m){
  c = kind < .5 ? vec3(1.,.545,.135) : kind < 1.5 ? vec3(1.,.63,.22) : kind < 2.5 ? vec3(.95,.44,.14) : kind < 3.5 ? vec3(.70,.62,.50) : vec3(.30,.17,.07);
  float s2 = fract(seed*57.31), s3 = fract(seed*131.7), s4 = fract(seed*311.9); c *= .74+.24*s2; if (kind < 3.) c = mix(c, c*vec3(1.02,.90,.78), clamp(pl.z*1.5-.45, 0., .8));
  r = .20 + .22*s3*s3 + (kind > 3.5 ? .3 : 0.) + (s4 > .86 ? .2 : 0.); m = 1.;
  c *= pow(max(c, vec3(.02)), vec3((1.-open)*1.35))*mix(.22, 1., open);                                  // light that reached a crevice has bounced off gold several times
  float d = clamp(cav*(.55+.9*s4), 0., 1.); c = mix(c, vec3(.060,.030,.012), d*.82); r = mix(r, .85, d*.8); m = mix(m, .45, d); r = mix(r, r*.8, hi);
  float so = pl.x*(.55+.6*s3)*(1.-.45*hi); c = mix(c, c*vec3(.20,.16,.13)+.004, clamp(so, 0., .92)); r = mix(r, .62, clamp(so, 0., .8));
  float du = pl.y*(.25+.65*s2)*(1.-.6*hi); c = mix(c, vec3(.27,.165,.080), clamp(du*.45, 0., .6)); m = mix(m, .45, clamp(du*.7, 0., .7)); r = mix(r, .72, clamp(du*.9, 0., 1.)); }`;
const COINV = `attribute float aC; attribute vec3 aB; uniform highp sampler2D tCoin; uniform vec3 uEye; uniform float uZ, uT; ${DENT}
vec3 rot(vec4 q, vec3 v){ return v + 2.*cross(q.xyz, cross(q.xyz, v) + q.w*v); }
vec4 qm(vec4 a, vec4 b){ return vec4(a.w*b.xyz + b.w*a.xyz + cross(a.xyz, b.xyz), a.w*b.w - dot(a.xyz, b.xyz)); }
vec4 tx(int i){ return texelFetch(tCoin, ivec2(i % ${TW}, i / ${TW}), 0); }
vec3 cP, cN, cX, cZ, cC; float cSeed, cOcc, cKind;
void coin(){ vec3 c; vec4 q; float r, sc = 1.; vec4 a, b;
#ifdef DYN
  a = tx(int(aB.x)*${32} + int(aC)); int o = int(a.x), n = int(a.y); cSeed = floor(a.z)/4095.; cOcc = fract(a.z); cKind = floor(abs(a.w)); r = fract(abs(a.w))*.1; 
  int lo = 0, hi = n-1; vec4 k0 = tx(o); if (n < 1) sc = 0.; if (uT < k0.w){ if (a.w < 0.) sc = 0.; c = k0.xyz; q = tx(o+1); }
  else { for (int i = 0; i < 7; i++){ if (hi - lo <= 1) break; int m = (lo+hi)/2; if (tx(o+m*3).w <= uT) lo = m; else hi = m; } int e = o + lo*3; k0 = tx(e); vec4 k1 = tx(o + hi*3), w = tx(e+2); q = tx(e+1);
    if (uT >= k1.w){ c = k1.xyz; q = tx(o + hi*3 + 1); } else { float D = k1.w - k0.w, u = (uT - k0.w)/D; c = mix(k0.xyz, k1.xyz, u); c.y += w.w*4.905*u*(1.-u)*D*D; float an = length(w.xyz); if (an > 1e-5){ float h = an*u*.5; q = qm(vec4(w.xyz/an*sin(h), cos(h)), q); } }
    cOcc = mix(cOcc, .06, smoothstep(0., .15, uT - tx(o).w)); }
#else
  int w = (int(aB.x)*32 + int(aC))*2; a = tx(w); b = tx(w+1); c = a.xyz; cSeed = floor(a.w)/4095.; cOcc = fract(a.w); cKind = floor(b.w); r = fract(b.w)*.1; q = vec4(b.xyz, sqrt(max(0., 1.-dot(b.xyz, b.xyz))));
  float rk = aB.y + aC*aB.z, d = distance(c, uEye)*uZ, f = min(1.3, 1.3*pow(3.6/d, 1.18)); sc = 1.-smoothstep(f*.78, f, rk); if (b.w < 0.) sc = 0.; if (sc > 0.){ float y0 = c.y, d0 = dent(c.xz, y0); if (abs(d0) > .0005){ vec2 g = clamp(vec2(dent(c.xz+vec2(.03,0.), y0)-d0, dent(c.xz+vec2(0.,.03), y0)-d0)/.03, vec2(-1.3), vec2(1.3)); vec3 k = normalize(vec3(-g.x, 1., -g.y)); q = qm(normalize(vec4(k.z, 0., -k.x, 1.+k.y)), q); c.y += d0; } }
#endif
  if (sc <= 0.){ cP = vec3(0., -50., 0.); cN = vec3(0.,1.,0.); return; }
  vec3 p = position; float an = atan(p.z, p.x), h1 = fract(cSeed*17.13), h2 = fract(cSeed*71.7); p.xz *= 1. + .022*sin(3.*an + h1*6.28) + .013*sin(5.*an + h2*6.28) - (h2 > .8 ? .10*smoothstep(.86, 1., cos(an + h1*6.28)) : 0.);
  vec3 nn = normal; float bk = h1 > .84 ? (h2-.5)*.42 : (h2-.5)*.05; vec2 bd = vec2(cos(h2*40.), sin(h2*40.)); float bx = dot(p.xz, bd); p *= vec3(r, r*.075, r)*sc; p.y += bk*bx*bx*r*sc; nn.xz -= 2.*bk*bx*bd*normal.y; nn = normalize(nn);
  cX = rot(q, vec3(1.,0.,0.)); cZ = rot(q, vec3(0.,0.,1.)); cN = rot(q, nn); cP = c + rot(q, p); cC = c; }`;
export function coinMats(U, tCoin, tRel, dyn) {
  const own = { ...U, tCoin: { value: tCoin }, tRel: { value: tRel } }, D = dyn ? { DYN: 1 } : {};
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .3, metalness: 1 }); m.defines = { ...m.defines, ...D }; m.customProgramCacheKey = () => 'coin' + dyn;
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, own);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${COINV}\n${HUE}\nvarying vec2 vF; varying float vU, vLow; varying vec3 vTx, vTz; flat varying vec4 vId; flat varying vec3 vPl;`)
      .replace('#include <beginnormal_vertex>', 'coin(); vec3 objectNormal = cN;').replace('#include <begin_vertex>', 'vec3 transformed = cP; vF = position.xz; vU = normal.y; vTx = normalMatrix*cX; vTz = normalMatrix*cZ; vId = vec4(cKind, cSeed, cOcc, 0.); vPl = place(cC); vLow = cP.y - cC.y;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${HUE}\nuniform sampler2D tRel; varying vec2 vF; varying float vU, vLow; varying vec3 vTx, vTz; flat varying vec4 vId; flat varying vec3 vPl; vec4 cR; float cFl;`)
      .replace('#include <map_fragment>', `{ float ds = floor(fract(vId.y*7.77)*4.)*2. + (vU < 0. ? 1. : 0.); vec2 uv = (vec2(mod(ds, 4.), floor(ds/4.)) + vec2(vF.x, vU < 0. ? -vF.y : vF.y)*.5 + .5)/vec2(4., 2.); cR = texture2D(tRel, uv); cFl = smoothstep(.90, .995, abs(vU)); }
        float sHi, sR, sM; { float cav = cR.a*cFl + (1.-cFl)*.22, hi = clamp((cR.b-.42)*2.6, 0., 1.)*cFl; float sm = ns(vec3(vF*3.1, vId.y*91.)), fi = ns(vec3(vF*vec2(26., 5.), vId.y*37.)); vec3 c; float r, m; float open = clamp(1. - vId.z*1.15 + smoothstep(0., .012, vLow)*.25, .0, 1.); metal(vId.x, vId.y, vPl*vec3(1., .5+sm, 1.), open, cav, hi, c, r, m); sR = clamp(r*(.72 + .55*sm) + .09*fi + .14*(1.-cFl), .13, 1.); sM = m; c *= .90 + .2*sm; diffuseColor.rgb = c; }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = sR;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = sM;')
      .replace('#include <normal_fragment_maps>', `{ vec2 g = (cR.rg*2.-1.)*cFl*1.15; if (vU < 0.) g.y = -g.y; g += (vec2(ns(vec3(vF*2.3, vId.y*13.)), ns(vec3(vF*2.3+9., vId.y*17.)))-.5)*.20; normal = normalize(normal + normalize(vTx)*g.x + normalize(vTz)*g.y); }`).replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n { vec3 rw = inverseTransformDirection(reflect(-normalize(vViewPosition), normal), viewMatrix); material.specularColor *= mix(vec3(1.), vec3(.94,.56,.25), smoothstep(.70, -.25, rw.y)*sM); material.specularF90 = mix(1., .22, sM); }`); };
  const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); d.defines = { ...d.defines, ...D }; d.customProgramCacheKey = () => 'coinD' + dyn; d.onBeforeCompile = (s) => { Object.assign(s.uniforms, own); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${COINV}`).replace('#include <begin_vertex>', 'coin(); vec3 transformed = cP; transformed.y -= .007;'); };
  return { m, d, own };
}
export function baseMats(U, tCar) {
  const own = { ...U, tCar: { value: tCar } }, m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .4, metalness: 1 }); m.customProgramCacheKey = () => 'hoardbase';
  const VP = 'vec3 transformed = position; { float d = dent(position.xz, position.y); transformed.y += d; }';
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, own);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${DENT}\nvarying vec3 vW, vNw; varying float vDt;`).replace('#include <beginnormal_vertex>', `vec3 objectNormal; { float e = .05, y = position.y, d = dent(position.xz, y); vec3 n = normal; n.xz -= vec2(dent(position.xz+vec2(e,0.), y)-d, dent(position.xz+vec2(0.,e), y)-d)/e*n.y; objectNormal = normalize(n); vNw = objectNormal; }`).replace('#include <begin_vertex>', VP + ' vW = transformed; vDt = transformed.y - position.y;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${HUE}\nuniform sampler2D tCar; varying vec3 vW, vNw; varying float vDt; vec3 bN; float sR, sM;
      vec4 car(vec2 p, float a, float k, vec2 o){ float c = cos(a), s = sin(a); mat2 M = mat2(c, s, -s, c); vec2 q = M*p*k; vec4 t = texture2D(tCar, vec2(q.x, -q.y)*.5 + o); vec2 n = t.rg*2.-1.; t.rg = n*M; return t; }
      vec3 glint(vec2 p, float s, float k){ vec2 q = p/s; vec2 i = floor(q); float h = h13(vec3(i, k)), g = h13(vec3(i, k+7.)); float a = h*6.2832, t = pow(g, 1.6)*.62; return vec3(cos(a)*t, sin(a)*t, h13(vec3(i, k+3.))); }`)
      .replace('#include <map_fragment>', `{ vec2 p = vW.xz; { float nl = length(vNw.xz); p -= vNw.xz/max(nl, 1e-4)*vDt*smoothstep(.05, .35, nl); } vec4 A = car(p, .35, 1., vec2(0.)), B = car(p, 2.31, 1.09, vec2(.37, .61)); float w = ns(vec3(p*1.7, 4.)); float k = smoothstep(-.12, .12, (A.b + (w-.5)*1.5) - B.b); vec4 C = mix(B, A, k); vec2 n = C.rg*1.15; float id = C.a, op = C.b;
        vec2 fx = fwidth(p); float px = sqrt(fx.x*fx.y+1e-10); float far = smoothstep(.006, .020, px); if (far > 0.){ float l = log2(max(px*1.7, .04)/.04), l0 = floor(l), f = l - l0; vec3 g = mix(glint(p, .04*exp2(l0), l0), glint(p, .04*exp2(l0+1.), l0+1.), smoothstep(.25, .75, f)); n = mix(n, g.xy*1.1, far); id = mix(id, g.z, far); op = mix(op, .55+.45*fract(g.z*7.3), far*.8); }
        bN = normalize(vNw + vec3(n.x, 0., n.y)); float kd = floor(fract(id*3.71)*25.); kd = kd < 15. ? 0. : kd < 19. ? 1. : kd < 22. ? 2. : kd < 24. ? 3. : 4.; vec3 c; float r, m; metal(kd, id, place(vW), op*.82, .22, .25, c, r, m); diffuseColor.rgb = c; sR = max(r, .24); sM = m; }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = sR;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = sM;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix*vec4(bN, 0.)).xyz);').replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n { vec3 rw = inverseTransformDirection(reflect(-normalize(vViewPosition), normal), viewMatrix); material.specularColor *= mix(vec3(1.), vec3(.94,.56,.25), smoothstep(.70, -.25, rw.y)*sM); material.specularF90 = mix(1., .22, sM); }`); };
  const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); d.customProgramCacheKey = () => 'hoardbaseD'; d.onBeforeCompile = (s) => { Object.assign(s.uniforms, own); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${DENT}`).replace('#include <begin_vertex>', VP + ' transformed.y -= .012;'); };
  return { m, d };
}
