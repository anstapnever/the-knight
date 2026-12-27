// Smoke (up to 8 soft clouds that melt into one), steam plumes and thin tea wisps. Lit by the real shaft (sun shadow map), all fires and the cold vault.
import { RAY, LIT } from './glsl.js';
export const SMOKE = RAY + LIT + `
uniform vec4 uBp[8], uBs[8]; uniform float uBl[8]; uniform int uNB; uniform vec3 uKey, uKeyN, uFl; uniform vec4 uHo[2]; uniform vec3 uPh;
float mass(vec3 p, out float lum){ float m = 0., l = 0.; for (int k = 0; k < 8; k++){ if (k >= uNB) break; vec3 q = (p - uBp[k].xyz)*uBs[k].xyz; float e = max(0., 1. - dot(q, q)); e *= e*uBp[k].w; m += e; l += e*uBl[k]; } lum = l/max(m, 1e-4); return m; }
float hol(vec3 p, float n){ float h = 1.; for (int k = 0; k < 2; k++) if (uHo[k].w > 0.) h *= sst(.72, 1.25, length(p - uHo[k].xyz)/uHo[k].w + (n-.5)*.5); return h; }
float shape(float m, float n){ return clamp((m*1.7 + (n - .46)*2.6*(1. - .3*min(m, 1.)) - .50)*2.2, 0., 1.); }
float coarse(vec3 p){ float l, m = mass(p, l); if (m < .03) return 0.; vec4 a = N3(vec3(p.x, p.y - uPh.x, p.z)*.15); return shape(m, mix(a.r, a.g, .6)); }
void main(){ if (!ray()) discard; vec3 C = vec3(0.); float A = 1., dm = clamp((tB - tA)/44., .04, .25), t = tA + dm*jit; float ps = phase(dot(rd, uSunD));
  for (int i = 0; i < 56; i++){ if (t > tB || A < .02) break; vec3 p = ro + rd*t; float lum, m = mass(p, lum); if (m < .03) { t += dm*1.3; continue; }
    vec4 a = N3(vec3(p.x, p.y - uPh.x, p.z)*.15), b = N3(vec3(p.x, p.y - uPh.y, p.z)*.46 + (a.arb - .5)*.30); vec4 c = N3(vec3(p.x, p.y - uPh.z, p.z)*1.5 + (b.arb - .5)*.34 + (a.rab - .5)*.3);
    vec4 e = N3(vec3(p.x, p.y - uPh.z*1.2, p.z)*4.3 + (c.arb - .5)*.4 + (b.rab - .5)*.4); float n = mix(a.r, a.g, .6)*.50 + mix(b.r, b.g, .75)*.31 + mix(c.r, c.g, .75)*.20 + (e.g - .5)*.12; float d = shape(m, n)*hol(p, n), dt = min(dm*(d > 0. ? .8 : 1.1), tB - t + .001); if (d <= .004) { t += dt; continue; }
    float sg = d*d*4.6 + d*.7; vec3 kd = uKey - p; float kl = length(kd); kd /= kl; float st = .5*kl/(kl + .7);
    float ok = (coarse(p + kd*st) + coarse(p + kd*st*2.6)*1.5)*st*2.3, ou = (coarse(p + vec3(.08, .45, .11)) + coarse(p + vec3(.25, 1.35, .33))*1.6)*1.05;
    vec3 L = uSunC*sunVis(p)*ps*(exp(-ou) + .25*exp(-ou*.3))*.10; for (int k = 0; k < 6; k++){ vec3 q = uLP[k] - p; float d2 = dot(q, q); if (uLC[k].x > 0.) L += uLC[k]/(d2 + .25)*phase(dot(rd, q/sqrt(d2)))*.10*(exp(-ok) + .22*exp(-ok*.25)); }
    L += mix(uAB, uAT, .35 + .65*exp(-ou*.8))*(.35 + .65*exp(-ou*.7))*(.7 + .5*n); vec3 al = mix(vec3(.10, .095, .09), vec3(.86, .87, .88), lum);
    float o = 1. - exp(-sg*dt); C += A*o*L*al; A *= 1. - o; t += dt; }
  gl_FragColor = vec4(C, A); }`;
export const STEAM = RAY + LIT + `
uniform vec3 uFrom, uDir, uU, uV; uniform float uSp, uFrontS, uTailS, uR0, uPow, uMode, uSeed, uBuoy, uH; uniform vec2 uPh; uniform vec3 uKey;
float plume(vec3 P, out float f){ vec3 q = P - uFrom; float s = dot(q, uDir); f = clamp(s/max(uFrontS, .01), 0., 1.); if (s < -.05 || s > uFrontS*1.15) return 0.; vec3 l = q - uDir*s; l.y -= uBuoy*s*s; float R = uR0 + uSp*s, r = length(l)/R; if (r > 1.5) return 0.;
  vec3 c = vec3(dot(l, uU), dot(l, uV), s); c.xy /= .35 + uSp*s*.9 + uR0; float k = 1./(.8 + uSp*s); vec4 a = N3(vec3(c.xy*.26, c.z*.42*k - uPh.x) + uSeed), b = N3(vec3(c.xy*.8, c.z*1.25*k - uPh.y) + (a.arb - .5)*.28 + uSeed), g = N3(vec3(c.xy*2.3, c.z*3.4*k - uPh.y*2.2) + (b.arb - .5)*.4 + uSeed);
  float e = 1. - r + (a.g - .5)*.9 + (b.g - .5)*.75 + (b.r - .5)*.35 + (g.g - .5)*.42; e = min(e, (1. - s/uFrontS)*2.2 + (a.r - .5)*1.1 + .1); e = min(e, (s - uTailS)/(R + .1)); e -= f*f*.55; return clamp(e*1.7, 0., 1.)*uPow*(1. - .55*f)*uR0/(uR0 + uSp*s*.45); }
float wisp(vec3 P, out float f){ vec3 q = P - uFrom; float h = q.y/uH; f = h; if (h < 0. || h > 1.) return 0.; float s = 0., w = .0035 + .016*h;
  for (int k = 0; k < 3; k++){ float g = float(k)*2.1 + uSeed*40.; vec2 c = vec2(sin(q.y*9. - uT*2.3 + g) + .5*sin(q.y*21. - uT*4.1 + g*2.), cos(q.y*7.6 - uT*1.9 + g*1.3))*(.004 + .050*h*h + .016*h) + vec2(cos(g), sin(g))*.006; vec2 l = q.xz - c; float an = q.y*7. - uT*1.7 + g; vec2 u = vec2(cos(an), sin(an)); float x = dot(l, u)/(w*2.6), y = dot(l, vec2(-u.y, u.x))/(w*.42); s += exp(-x*x - y*y)*(.6 + .8*N3(vec3(q.x*2., q.y*1.1 - uT*.30, q.z*2.) + g).r); }
  return s*uPow*sst(0., .06, h)*sst(1., .35, h)*(.55/(1. + 2.*h)); }
void main(){ if (!ray()) discard; vec3 C = vec3(0.); float A = 1.; const int N = 28; float dt = (tB - tA)/float(N), t = tA + dt*jit, ps = phase(dot(rd, uSunD)); float K = uMode > .5 ? 60. : 9.;
  for (int i = 0; i < N; i++, t += dt){ if (A < .02) break; vec3 p = ro + rd*t; float f, d = uMode > .5 ? wisp(p, f) : plume(p, f); if (d < .003) continue; float sg = d*K; vec3 kd = normalize(uKey - p); float g, ok = 0., ou = 0.; if (uMode < .5) { float st = uR0 + uSp*.35; ok = plume(p + kd*st*.7, g)*K*st; ou = plume(p + vec3(0., st*.8, 0.), g)*K*st; }
    vec3 L = uSunC*sunVis(p)*ps*(exp(-ou) + .3*exp(-ou*.3))*.12; for (int k = 0; k < 6; k++){ vec3 q = uLP[k] - p; float d2 = dot(q, q); if (uLC[k].x > 0.) L += uLC[k]/(d2 + .25)*phase(dot(rd, q/sqrt(d2)))*.12*(exp(-ok) + .35*exp(-ok*.25)); }
    L += mix(uAB, uAT, .4 + .6*exp(-ou*.7))*(.45 + .75*exp(-ou*.6)); float o = 1. - exp(-sg*dt); C += A*o*L*.95; A *= 1. - o; }
  gl_FragColor = vec4(C, A); }`;
