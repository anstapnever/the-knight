// Shared by all volumes: the baked noise, the half-resolution ray setup, light inside smoke.
import * as THREE from 'three';
// 128^3 tiling noise, baked once on the GPU. r: soft turbulence, g: billows (cauliflower), b: filaments (ridges), a: another turbulence for warps
export function bakeNoise(R, n = 128) {
  const rt = new THREE.WebGL3DRenderTarget(n, n, n, { format: THREE.RGBAFormat, type: THREE.UnsignedByteType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); rt.texture.wrapS = rt.texture.wrapT = rt.texture.wrapR = THREE.RepeatWrapping;
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { uZ: { value: 0 } }, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `precision highp float; varying vec2 vUv; uniform float uZ;
    vec3 hh(vec3 p, float s){ uvec3 v = uvec3(ivec3(p) + ivec3(17. + s*131., 59. + s*37., 83. + s*71.)); v = v*1664525u + 1013904223u; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; v ^= v >> 16u; v.x += v.y*v.z; v.y += v.z*v.x; v.z += v.x*v.y; return vec3(v & 0xffffu)/65535.; }
    float gr(vec3 i, vec3 f, vec3 o, float P, float s){ return dot(normalize(hh(mod(i+o, P), s)*2.-1.+1e-4), f-o); }
    float pn(vec3 x, float P, float s){ x *= P; vec3 i = floor(x), f = fract(x), u = f*f*f*(f*(f*6.-15.)+10.); vec2 e = vec2(0,1);
      return mix(mix(mix(gr(i,f,e.xxx,P,s), gr(i,f,e.yxx,P,s), u.x), mix(gr(i,f,e.xyx,P,s), gr(i,f,e.yyx,P,s), u.x), u.y), mix(mix(gr(i,f,e.xxy,P,s), gr(i,f,e.yxy,P,s), u.x), mix(gr(i,f,e.xyy,P,s), gr(i,f,e.yyy,P,s), u.x), u.y), u.z); }
    float wo(vec3 x, float P, float s){ x *= P; vec3 i = floor(x), f = fract(x); float d = 9.; for (int a=-1;a<=1;a++) for (int b=-1;b<=1;b++) for (int c=-1;c<=1;c++){ vec3 g = vec3(a,b,c), q = g + hh(mod(i+g, P), s) - f; d = min(d, dot(q,q)); } return 1. - min(sqrt(d), 1.); }
    void main(){ vec3 p = vec3(vUv, uZ); float r = 0., w = 0., a = 1., k = 4., b = 0., c = 0.;
      for (int i=0;i<3;i++){ r += a*pn(p, k, float(i)); b += a*(1.-2.4*abs(pn(p, k, 7.+float(i)))); w += a*pn(p, k, 13.+float(i)); a *= .55; k *= 2.; }
      c = wo(p, 5., 3.)*.58 + wo(p, 10., 4.)*.27 + wo(p, 21., 5.)*.15;
      gl_FragColor = clamp(vec4(.5 + r*.62, (c-.28)*1.9, (b-.55)*.82, .5 + w*.62), 0., 1.); }` });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m), c = new THREE.Camera(); q.frustumCulled = false; const old = R.getRenderTarget(), ac = R.autoClear; R.autoClear = false;
  for (let z = 0; z < n; z++) { m.uniforms.uZ.value = (z + .5) / n; R.setRenderTarget(rt, z); R.render(q, c); } R.setRenderTarget(old); R.autoClear = ac; m.dispose(); q.geometry.dispose(); return rt.texture;
}
// a quad that covers only the needed part of the screen; uRect in clip space
export const VS = 'uniform vec4 uRect; varying vec2 vUv; void main(){ vec2 q = mix(uRect.xy, uRect.zw, uv); vUv = q*.5+.5; gl_Position = vec4(q, 0., 1.); }';
export const HEAD = `precision highp float; precision highp int; precision highp sampler3D; varying vec2 vUv;
uniform sampler3D tN; uniform highp sampler2D tDep; uniform sampler2D tSh; uniform mat4 uSM, uIP, uCW; uniform vec3 uCam, uFwd; uniform vec2 uPz, uFull; uniform ivec2 uO; uniform float uI, uT;
const mat3 RT = mat3(.612, .354, -.707, -.127, .927, .354, .780, -.127, .612); // the noise grid never lines up with the camera or the stream
#define N3(p) textureLod(tN, RT*(p), 0.)
float ign(vec2 p){ return fract(52.9829189*fract(dot(p, vec2(.06711056,.00583715)))); }
float sst(float a, float b, float x){ x = clamp((x-a)/(b-a), 0., 1.); return x*x*(3.-2.*x); }
float zOf(ivec2 p){ return uPz.x/(texelFetch(tDep, p, 0).x*2. - 1. + uPz.y); }
`;
// one ray of the half-resolution picture: every exposure looks through another of the four full pixels
export const RAY = `uniform vec3 uB0, uB1; vec3 ro, rd; float tA, tB, jit;
bool ray(){ ivec2 fp = min(ivec2(gl_FragCoord.xy)*2 + uO, ivec2(uFull) - 1); vec2 u = (vec2(fp)+.5)/uFull; float d = texelFetch(tDep, fp, 0).x; vec4 v = uIP*vec4(vec3(u, d)*2.-1., 1.); vec3 w = (uCW*vec4(v.xyz/v.w, 1.)).xyz; ro = uCam; rd = w - ro; float L = length(rd); rd /= L;
  vec3 iv = 1./(rd + vec3(equal(rd, vec3(0.)))*1e-6), a = (uB0-ro)*iv, b = (uB1-ro)*iv, lo = min(a, b), hi = max(a, b); tA = max(max(lo.x, max(lo.y, lo.z)), .1); tB = min(min(hi.x, min(hi.y, hi.z)), L); { vec3 h = fract(vec3(gl_FragCoord.xyx)*.1031 ); h += dot(h, h.yzx + 33.33); jit = fract(fract((h.x+h.y)*h.z) + floor(uI*.25)*.61803399 + mod(uI, 4.)*.25); }; return tB > tA; }
`;
export const LIT = `uniform vec3 uSunC, uSunD, uLP[6], uLC[6], uAT, uAB;
float hg(float c, float g){ return (1.-g*g)/pow(1.+g*g-2.*g*c, 1.5); }
float phase(float c){ return mix(hg(c, .55), hg(c, -.15), .55); }
const vec4 UNP = vec4(255./256., 255./65536., 255./16777216., 1./16777216.);
float sunVis(vec3 p){ vec4 q = uSM*vec4(p, 1.); q.xyz /= q.w; if (q.x <= 0. || q.x >= 1. || q.y <= 0. || q.y >= 1. || q.z >= 1.) return 0.; return step(q.z - .001, dot(textureLod(tSh, q.xy, 0.), UNP)); }
`;
