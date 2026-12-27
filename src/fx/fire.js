// Fire: the breath (jet), the fire that hits the lens (pov, the same stream seen from its end) and the braziers.
import { RAY } from './glsl.js';
// emission follows absorption (thick flames show their surface, thin ones glow through), so colour never piles up to flat white
const HOT = `uniform float uGain; vec3 heat(float T){ T = clamp(T, 0., 1.3); T = min(T, .72 + max(T - .72, 0.)*.52); return vec3(13., 7.4, 1.9)*pow(vec3(T), vec3(2.5, 4.6, 7.8)); }\n`;
export const JET = RAY + HOT + `
uniform vec3 uFrom, uDir, uU, uV, uShP, uShN; uniform float uLen, uR, uFront, uTail, uShR, uPow, uCool, uClear, uOff, uSc, uOpen, uFill; uniform vec4 uPh; uniform float uPh2;
float smax(float a, float b, float k){ float h = max(k-abs(a-b), 0.)/k; return max(a, b) + h*h*k*.25; }
float rad(float s){ return uR*(.16 + 1.0*pow(clamp(s/uLen, 0., 1.), .62)); }
// x: skip distance (m) or <0 inside, fills the sample
struct F { float f, T, soot, aft; };
float field(vec3 P, out F o){
  o = F(0., 0., 0., 0.); vec3 q = P - uFrom; float s = dot(q, uDir), R = rad(s); vec3 l = q - uDir*s;
  float ya = uFrom.y + uDir.y*s, up = smax(ya, .32*R, 1.2) - ya + uOff*uOff*.9; l.y -= up*sst(0., 2., s);
  float a = s, pet = 0., aft = 0., body = 1., spl = 0., near = 0.; vec3 lat = l;
  if (uShR > 0.) { vec3 m = P - uShP; float x = dot(m, uDir); vec3 ml = m - uDir*x; float rho = length(ml) + 1e-4, h = dot(m, uShN);
    vec4 wn = N3(ml/rho*.17 + uPh.w), wp = N3(ml/rho*.36 + vec3(.3, .6, .1) + uPh.w*2.); pet = (wp.g - .45)*1.1 + (wn.r - .5)*.9; float W = uShR*(1.05 + 1.5*wn.r*wn.r + .35*(wp.r - .5))*(1. - .75*sst(4.5, 9., x)); float rr = rho*rho - W*W*.5*(1. + x/sqrt(x*x + rho*rho*.55 + 1e-4)); spl = exp(-x*x/(uShR*uShR*1.4))*sst(3.2*uShR, .6*uShR, rho);
    if (rr < 0.) { if (h > 0.) { body = 1.; near = sst(.9*uShR, 0., h); rr = 0.; } else body = -sqrt(-rr)/W; } else body = h > 0. ? 1. : sqrt(rr)/(.35*W);
    l += ml*(sqrt(max(rr, 0.))/rho - 1.); aft = sst(-1.2*uShR, 1.5*uShR, x); a = s + rho*.9*aft + max(x + uShR, 0.)*.8; }
  float r = length(l), e = 1. - r/R; e = min(e, (uFront - s)/(R*1.4)); e = min(e, (s - uTail)/(R*1.2)); e = min(e, s/.12 + .4); e -= 1.5*sst(.62, 1.05, s/uLen);
  float skip = max(-e - .95, 0.)*R; if (skip > 0. || body < -.6) return max(skip, .06);
  float am = .22 + .60*sst(.2, 2., s) + .40*sst(2., 6., s); vec3 c = vec3(dot(lat, uU), dot(lat, uV), a); c *= uSc; c.xy /= 1. + .07*max(s, 0.);
  vec4 n1 = N3(vec3(c.xy*.24, c.z*.13 - uPh.x)); vec3 w = (n1.arb - .5)*vec3(1., 1., .5);
  vec4 n2 = N3(vec3(c.xy*.62, c.z*.34 - uPh.y) + w*.22 + .37); vec4 n3 = N3(vec3(c.xy*1.9, c.z*1.15 - uPh.z) + w*.5 + (n2.arb - .5)*.22 + .71);
  vec4 n4 = N3(vec3(c.xy*3.5, c.z*2.9 - uPh2) + (n3.arb - .5)*.35 + (n2.rab - .5)*.3 + .13);
  float d = e*1.05 + am*((n1.r - .5)*1.25 + (n1.g - .5)*.55 + (n2.g - .5)*.75 + (n2.r - .5)*.5) + am*(n3.g - .5)*.42 + (.35 + .65*am)*(n4.g - .5)*.26 + near*.18 + spl*pet*.9 - aft*.26 + uFill;
  d = min(d, body*1.4 + (n2.g - .5)*.7 + (n3.g - .5)*.3);
  float cool = uCool + .34*sst(.25, 1., s/uLen);
  o.aft = aft; o.f = d; o.T = .24 + .56*sst(-.05, 1.3, d) + (n4.b - .5)*.34 + (n2.b - .5)*.56 + (n3.b - .5)*.40 + (n1.a - .5)*.55 + spl*.06 - cool; o.soot = sst(-.60, .0, d + (n3.g - .5)*.7)*sst(.5, 4., s); return 0.; }
void main(){ if (!ray()) discard; vec3 C = vec3(0.); float A = 1., span = tB - tA, dm = clamp(span/48., .028, .18), t = tA + dm*jit; F o;
  for (int i = 0; i < 60; i++){ if (t > tB || A < .015) break; vec3 P = ro + rd*t; float sk = field(P, o), dt = dm*(.6 + .05*t); if (sk > 0.) { t += max(sk*.8, dt); continue; } dt = min(dt, tB - t + .001);
    if (uClear > 0.) o.T = .40 + (o.T - .40)*mix(.62, 1., sst(2.5, 9., t)); float cl = uClear > 0. ? sst(uClear*.45, uClear, t) : 1.; if (uOpen > 0.) cl *= 1. - uOpen*o.aft*sst(.1, -.5, dot(P - uShP, normalize(uShP - uCam)) - .25); float fl = sst(.0, .22, o.f)*cl, sg = fl*7.5*uPow, sm = o.soot*(1. - fl)*cl*3.2*uPow;
    vec3 e = heat(o.T)*uGain; vec3 glow = vec3(.75, .16, .025)*exp(min(o.f, 0.)*8.)*uGain*(1. - uCool);
    float k = sg + sm, al = 1. - exp(-k*dt); C += A*al*(e*sg + glow*sm)/max(k, 1e-4); A *= 1. - al; t += dt; }
  gl_FragColor = vec4(C, A); }`;
export const BRAZ_FS = RAY + HOT + `
uniform vec3 uFrom; uniform float uH, uSeed, uPow; uniform vec3 uPh; uniform vec2 uLean;
void main(){ if (!ray()) discard; vec3 C = vec3(0.); float A = 1.; const int N = 26; float dt = (tB - tA)/float(N), t = tA + dt*jit;
  for (int i = 0; i < N; i++, t += dt){ vec3 p = ro + rd*t - uFrom; float h = p.y/uH; if (h < -.12 || A < .02) continue; p.xz -= uLean*h*h; 
    vec4 a = N3(vec3(p.x*.42, p.y*.24 - uPh.x, p.z*.42) + uSeed); p.xz += (a.ra - .5)*.62*h*uH; vec4 b = N3(vec3(p.x*1.25, p.y*.62 - uPh.y, p.z*1.25) + (a.arg - .5)*.12 + uSeed*1.7); vec4 c = N3(vec3(p.x*3.4, p.y*1.5 - uPh.z, p.z*3.4) + (b.arg - .5)*.22);
    float r = length(p.xz), R = .33*sst(-.14, .10, h)*pow(max(1. - h*.82, 0.), .75) + .015; float f = 1. - r/R - 1.3*sst(.16, -.10, h + (c.r - .5)*.5 + (b.g - .5)*.3); f += (b.r - .5)*2.1*(.25 + h) + (b.g - .5)*.9*h + (c.r - .5)*.7*h - .55*h*(1. - a.g) ; f = min(f, (1.25 - h)*2.);
    float sg = sst(0., .30, f)*(9. - 4.*h)*sst(-.12, .06, h); float T = .47 + .33*sst(0., 1.1, f) + (c.b - .5)*.40 + (b.b - .5)*.42 - .30*h; float so = sst(-.5, 0., f)*(1. - sst(0., .3, f))*.25*h;
    float k = sg + so, al = 1. - exp(-k*dt); C += A*al*heat(T)*uGain*uPow*sg/max(k, 1e-4); A *= 1. - al; }
  gl_FragColor = vec4(C, A); }`;
