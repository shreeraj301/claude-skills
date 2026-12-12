// CIEDE2000 (unit parametric weights), CSS sRGB input. Unhandled color spaces never auto-pass.
function lab(css){
  if(!/^rgba?\(/i.test(css))return null;
  const [r,g,b,a=1]=css.match(/[\d.]+/g)?.map(Number)||[];
  if(![r,g,b,a].every(Number.isFinite)||[r,g,b].some(v=>v>255)||a>1)return null;
  const [R,G,B]=[r,g,b].map(v=>{v/=255;return v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4;});
  const f=n=>n>216/24389?Math.cbrt(n):((24389/27)*n+16)/116;
  const x=f((0.4124564*R+0.3575761*G+0.1804375*B)/0.95047);
  const y=f(0.2126729*R+0.7151522*G+0.0721750*B);
  const z=f((0.0193339*R+0.1191920*G+0.9503041*B)/1.08883);
  return [116*y-16,500*(x-y),200*(y-z),a];
}
export function deltaELab([L1,a1,b1],[L2,a2,b2]){
  const rad=Math.PI/180, cos=h=>Math.cos(h*rad), sin=h=>Math.sin(h*rad);
  const c=(Math.hypot(a1,b1)+Math.hypot(a2,b2))/2;
  const G=.5*(1-Math.sqrt(c**7/(c**7+25**7)));
  const [A1,A2]=[a1*(1+G),a2*(1+G)];
  const [C1,C2]=[Math.hypot(A1,b1),Math.hypot(A2,b2)];
  const hue=(a,b)=>(Math.atan2(b,a)/rad+360)%360;
  const [h1,h2]=[hue(A1,b1),hue(A2,b2)], prod=C1*C2, gap=h2-h1;
  const dh=!prod?0:Math.abs(gap)<=180?gap:gap>180?gap-360:gap+360;
  const H=!prod?h1+h2:Math.abs(gap)<=180?(h1+h2)/2:(h1+h2<360?h1+h2+360:h1+h2-360)/2;
  const L=(L1+L2)/2,C=(C1+C2)/2;
  const T=1-.17*cos(H-30)+.24*cos(2*H)+.32*cos(3*H+6)-.20*cos(4*H-63);
  const scaleL=1+(.015*(L-50)**2)/Math.sqrt(20+(L-50)**2);
  const scaleC=1+.045*C, scaleH=1+.015*C*T;
  const rot=-2*Math.sqrt(C**7/(C**7+25**7))*sin(60*Math.exp(-(((H-275)/25)**2)));
  const dl=(L2-L1)/scaleL, dc=(C2-C1)/scaleC, dH=2*Math.sqrt(prod)*sin(dh/2)/scaleH;
  return Math.sqrt(dl**2+dc**2+dH**2+rot*dc*dH);
}
export function deltaE(a,b){
  const aa=lab(a), bb=lab(b);
  return !aa||!bb||Math.abs(aa[3]-bb[3])>1e-6?Infinity:deltaELab(aa,bb);
}
