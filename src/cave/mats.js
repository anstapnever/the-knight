// Everything in the temple shares one place: the same dust, damp, moss under the hole and soot, whatever the surface is made of.
import * as THREE from 'three'; import { GLSL } from '../lib/mat.js'; import { mat } from '../assets.js'; import { SUN, HOLE, PUDDLE, BRAZ, POT } from '../land.js';
const f = (v) => v.toFixed(4), v3 = (a) => `vec3(${a.map(f).join(',')})`;
const TL = new THREE.TextureLoader(); const load = async (u, srgb) => { const t = await TL.loadAsync(u); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; return t; };
export const NG = 38; // small lights of the set (candle groups, mushrooms): xyz + power, colour. Soft pools of light, no shadows, they reach 3-5 m
export const U = { uT: { value: 0 }, uGP: { value: Array.from({ length: NG }, () => new THREE.Vector4(0, -99, 0, 0)) }, uGR: { value: new Float32Array(NG).fill(49) }, uGC: { value: Array.from({ length: NG }, () => new THREE.Vector3()) } };
export function setGlows(l) { if (l.length > NG) console.warn('[cave] too many glows', l.length); l.slice(0, NG).forEach(([x, y, z, p, c, rad = 7], i) => { U.uGR.value[i] = rad * rad; U.uGP.value[i].set(x, y, z, p); U.uGC.value[i].set(...c); }); }
const PLACE = `
float fb3(vec3 p){ return ns(p)*.55 + ns(NR*p*2.1+7.)*.29 + ns(NR*p*4.3+3.)*.16; }
float shaftDist(vec3 w){ vec3 q = w - ${v3(POT)}; return length(q - ${v3(SUN)}*dot(q, ${v3(SUN)})); }
void place(inout vec3 col, inout float rgh, vec3 w, vec3 n, float cav){
  float a = fb3(w*.55), b = fb3(w*2.7+4.);
  // damp streaks running down the walls
  float st = fb3(vec3(w.x*.9, w.y*.11, w.z*.9)+11.), wet = smoothstep(.56, .70, st)*smoothstep(.75, .2, n.y)*smoothstep(16., 9., abs(w.z+4.)*.5+a*6.); col *= 1.-.50*wet; rgh = mix(rgh, .30, wet*.8);
  // pale lime under the drips
  float lime = smoothstep(.68, .76, st)*smoothstep(.5,.7,b)*smoothstep(.7,.1,n.y); col = mix(col, vec3(.36,.39,.36), lime*.45);
  // dust lies on everything that looks up
  float up = smoothstep(.55, .92, n.y + (b-.5)*.35), du = up*(.35+.65*a); col = mix(col, vec3(.155,.145,.125), du*DUST); rgh = mix(rgh, .95, du*DUST);
  // moss where daylight falls
  float sd = shaftDist(w), mo = smoothstep(17., 5., sd + (a-.5)*9.)*smoothstep(-.15, .65, n.y + (b-.5)*1.1 + .25)*smoothstep(.36, .56, a*.6+b*.4)*step(2.7, sd+ step(17.5, w.y)*9.); mo *= 1. - smoothstep(-6., 2., w.z); col = mix(col, mix(vec3(.022,.050,.012), vec3(.085,.135,.028), b*b*1.6), mo*MOSS); rgh = mix(rgh, 1., mo*MOSS);
}
uniform vec4 uGP[${NG}]; uniform vec3 uGC[${NG}]; uniform float uGR[${NG}];
vec3 glows(vec3 w, vec3 n){ vec3 s = vec3(0.); for (int i = 0; i < ${NG}; i++){ vec3 d = uGP[i].xyz-w; float q = dot(d, d); if (q < uGR[i]) { float f = 1.+.06*sin(uT*8.+float(i)*2.)+.05*sin(uT*13.+float(i)*5.); s += uGC[i]*uGP[i].w*1.8*f*max(0., dot(d, n)/sqrt(q)*.85+.15)/(q+.18)*smoothstep(uGR[i], uGR[i]*.3, q); } } return s; }
float sootBraz(vec2 p){ float s = 0.; ${BRAZ.map(([x, z]) => `s += smoothstep(2.6, .3, length(p-vec2(${f(x)},${f(z)})));`).join(' ')} return s; }
`;
let id = 0;
function hook(m, { dust = .55, moss = 1, frag, vert = '', decl = '', norm = '', space = 'w', env = .55, uniforms = {} }) {
  const key = 'cave' + (id++); m.customProgramCacheKey = () => key;
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, U, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 cW, cN, cP, cO; varying vec2 cU; varying float cS; uniform float uT;${space === 'o' ? ' varying mat3 cM;' : ''}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n vec3 cOff = vec3(0.);`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n { ${vert} }`)
      .replace('#include <project_vertex>', `{ vec4 q = vec4(transformed, 1.); vec3 qn = objectNormal, sc = vec3(1.); cS = 0.;
      #ifdef USE_INSTANCING
        q = instanceMatrix*q; mat3 im = mat3(instanceMatrix); sc = vec3(length(im[0]), length(im[1]), length(im[2])); qn = im*(qn/(sc*sc)); cS = fract(float(gl_InstanceID)*.61803);
      #endif
      cW = (modelMatrix*q).xyz; cN = normalize(mat3(modelMatrix)*qn); cO = objectNormal; ${space === 'o' ? `{ mat3 mm = mat3(modelMatrix);\n#ifdef USE_INSTANCING\n mm = mm*mat3(im[0]/sc.x, im[1]/sc.y, im[2]/sc.z);\n#endif\n cM = mat3(normalize(mm[0]), normalize(mm[1]), normalize(mm[2])); }` : ''} cP = ${space === 'o' ? 'position*sc + cS*31.' : 'cW'}; cU = uv; }\n #include <project_vertex>`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n#define DUST ${f(dust)}\n#define MOSS ${f(moss)}\nvarying vec3 cW, cN, cP, cO; varying vec2 cU; varying float cS; uniform float uT; float cR;${space === 'o' ? ' varying mat3 cM;' : ''} vec3 cE = vec3(0.);\n${decl}\n${GLSL}\n${PLACE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n { vec3 w = cW, wn = normalize(cN); vec3 col = diffuseColor.rgb; float rgh = -1.; ${frag}\n diffuseColor.rgb = max(col, vec3(0.)); cR = rgh; }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n if (cR >= 0.) roughnessFactor = clamp(cR, .05, 1.);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n ${norm}`).replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>\n #if defined( RE_IndirectDiffuse )\n iblIrradiance *= ${f(env)};\n #endif\n #if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )\n radiance *= mix(${f(env)}, 1., smoothstep(.55, .15, material.roughness));\n #endif`).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += cE + diffuseColor.rgb*(1.-metalnessFactor*.6)*glows(cW, normalize(mix(normalize(cN), normalize((vec4(normal, 0.)*viewMatrix).xyz), .7)));'); };
  return m;
}
export async function loadMats() {
  const R = './tex/rock_boulder_dry/rock_boulder_dry_', [d, n, a, h] = await Promise.all([load(R + 'diff.jpg', true), load(R + 'nor_gl.jpg'), load(R + 'arm.jpg'), load(R + 'disp.jpg')]);
  const uni = { tD: { value: d }, tN: { value: n }, tA: { value: a }, tH: { value: h } };
  const decl = `uniform sampler2D tD, tN, tA, tH; vec3 cNW; vec3 cTri(sampler2D t, vec3 p, vec3 b){ return texture2D(t, p.zy).rgb*b.x + texture2D(t, p.xz).rgb*b.y + texture2D(t, p.xy).rgb*b.z; }
  vec3 cNor(vec3 p, vec3 b, vec3 n, float k){ vec3 x = texture2D(tN, p.zy).xyz*2.-1., y = texture2D(tN, p.xz).xyz*2.-1., z = texture2D(tN, p.xy).xyz*2.-1.; x.xy *= k; y.xy *= k; z.xy *= k;
    x = vec3(x.xy+n.zy, abs(x.z)*n.x); y = vec3(y.xy+n.xz, abs(y.z)*n.y); z = vec3(z.xy+n.xy, abs(z.z)*n.z); return normalize(x.zyx*b.x + y.xzy*b.y + z.xyz*b.z); }`;
  // natural and carved stone. extra: glsl that may change col, rgh (has w, wn, p, id = uv.x, ed = uv.y)
  const rock = ({ big = 5.2, small = 1.25, tint = [.62, .69, .73], gain = .42, nk = 1.2, extra = '', beds = 1, ids = 0, ...o } = {}) => hook(new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 }), { ...o, uniforms: { ...uni, ...(o.uniforms || {}) }, decl: decl + (o.decl || ''), frag: `
    float nks = 1.; vec3 p = cP; float id = cU.x, ed = cU.y; ${ids ? 'p += id*vec3(17.3, 5.1, 23.7);' : ''} vec3 gn = ${o.space === 'o' ? 'normalize(cO)' : 'wn'}; vec3 b = pow(abs(gn), vec3(5.)); b /= b.x+b.y+b.z;
    vec3 c1 = cTri(tD, p/${f(big)}, b), c2 = cTri(tD, p/${f(small)}+.37, b), ar = cTri(tA, p/${f(small)}+.37, b), a1 = cTri(tA, p/${f(big)}, b);
    float l1 = dot(c1, vec3(.33)), l2 = dot(c2, vec3(.33)); float lum = (.30+.70*smoothstep(.12, .62, l1))*(.45+1.15*l2); vec3 hue = mix(vec3(1.), c1/max(l1, .02), .55);
    float m1 = fb3(p*.16+3.), bd = ns(vec3(p.x*.06, (p.y+.16*p.z+.10*p.x)*1.7+1.4*ns(p*.3), p.z*.06)); vec3 tn = mix(${v3(tint)}, ${v3([tint[0] * .74, tint[1] * .84, tint[2] * 1.0])}, smoothstep(.35, .65, m1)); tn = mix(tn, ${v3([tint[0] * 1.25, tint[1] * 1.0, tint[2] * .88])}, smoothstep(.55, .8, bd)*${f(.7 * beds)});
    col = hue*lum*tn*${f(gain)}*(.72+.56*m1); ${ids ? 'col *= .74+.52*id;' : ''} col *= mix(.55, 1., ar.r*a1.r); rgh = clamp(.35+.75*ar.g, .4, 1.);
    ${extra}
    place(col, rgh, w, wn, ar.r);
    { vec3 q = cNor(p/${f(big)}, b, gn, ${f(nk)}); cNW = normalize(mix(gn, normalize(q + cNor(p/${f(small)}+.37, b, gn, ${f(nk * .9)})), nks)); ${o.space === 'o' ? 'cNW = cM*cNW;' : ''} }`,
    norm: 'normal = normalize((viewMatrix*vec4(cNW, 0.)).xyz);' });
  // Tripo stone: less blue, same dust and moss as the walls
  const tripo = async (name, { sat = .35, tint = [1, 1, 1], extra = '', metal, ...o } = {}) => { const m = (await mat(name)).clone(); if (metal !== undefined) m.metalness = metal; return hook(m, { ...o, frag: `float lu = dot(col, vec3(.25,.6,.15)); col = mix(vec3(lu), col, ${f(sat)})*${v3(tint)}; float r0 = texture2D(roughnessMap, vRoughnessMapUv).g; rgh = r0; ${extra} place(col, rgh, w, wn, 1.);` }); };
  return { rock, tripo, hook, uni, PLACE };
}
export const PUD = `length((w.xz-vec2(${f(PUDDLE.c[0])},${f(PUDDLE.c[2])}))*vec2(1.,1.25))`;
