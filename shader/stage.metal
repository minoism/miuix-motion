// Film maths
inline float ramp(float a,float b,float t){return saturate((t-a)/(b-a));}
inline float sm(float a,float b,float t){float v=ramp(a,b,t);return v*v*(3.f-2.f*v);}
inline float cu(float a,float b,float t){float v=ramp(a,b,t);return v<.5f?4.f*v*v*v:1.f-4.f*(1.f-v)*(1.f-v)*(1.f-v);}
inline float cv(float a,float b,float t,float k=3.f){float v=ramp(a,b,t);return v<.5f?.5f*pow(2.f*v,k):1.f-.5f*pow(2.f-2.f*v,k);}
inline float sq(float x){return x*x;}
inline float outE(float a,float b,float t,float k=3.f){return 1.f-pow(1.f-ramp(a,b,t),k);}
inline float inE(float a,float b,float t,float k=3.f){return pow(ramp(a,b,t),k);}
inline float spr(float t,float speed=19.f,float z=.67f){float q=max(t,0.f)*speed,w=sqrt(1.f-z*z);return 1.f-exp(-q*z)*(cos(q*w)+z/w*sin(q*w));}
inline float peak(float t,float a,float b){return exp(-sq((t-a)/b));}
inline float2 lens(float2 r){float a=r.x*TAU;return float2(cos(a),sin(a))*sqrt(r.y);}
inline float3 rgb(int c){return float3((c>>16)&255,(c>>8)&255,c&255)/255.f;}
inline float max3(float3 p){return max(p.x,max(p.y,p.z));}
inline float negPow(float u,float n){return exp2(-n*u*u);}
inline float3 hue(float t){return .50f+.50f*cos(TAU*(t+float3(.0f,.66f,.33f)));}
inline float lineDist(float2 p,float2 a,float2 b){float2 pa=p-a,ba=b-a;return length(pa-ba*saturate(dot(pa,ba)/dot(ba,ba)));}
inline float vnoise(float2 p) {float2 i=floor(p),f=fract(p);f=f*f*(3.f-2.f*f);return mix(mix(hash21(i),hash21(i+float2(1,0)),f.x),mix(hash21(i+float2(0,1)),hash21(i+1),f.x),f.y);}
inline float2 sdUnit(float2 p,float2 b,float r,float e){
    float2 q=abs(p)-b+r;float2 po=max(q,0.f);
    float dn=pow(pow(po.x,e)+pow(po.y,e),1.f/e);
    return float2(min(max(q.x,q.y),0.f)+dn-r,dn);
}
inline float superbox(float2 p,float2 b,float r,float e){return sdUnit(p,b,r,e).x;}
inline float3 blueBrand(float2 p,float t){
    float v=.5f+.35f*sin(1.7f*p.x-2.3f*p.y+t)+.14f*sin(2.7f*p.y+1.5f*p.x-.8f*t);
    return mix(rgb(0x082ede),rgb(0x1563ff),v);
}
struct Eye {float3 ro,rd;float px;};
inline Eye camera(float2 p,float3 target,float distance,float height,float yaw,float pitch,float roll,float focus,float aperture,float2 jitter,float px) {
    float2 u=float2(sin(yaw),cos(yaw));float3 f=float3(u*sin(pitch),cos(pitch));
    float3 rx=float3(u.y,-u.x,0), dy=float3(u*cos(pitch),-sin(pitch));
    float2 v=rot(p,roll);float3 aim=(v.x*rx+v.y*dy)*height-f*distance;
    float2 b=lens(jitter)*aperture;
    float3 dev=b.x*rx+b.y*dy;
    Eye c;c.ro=target+distance*f+dev;c.rd=normalize(aim*focus-dev);c.px=height*px;return c;
}
inline float txtW(float4 a,float h){return a.z*h/a.w;}
inline float insetTxt(texture2d<float> type,float4 txt,float2 p,float h,float px){return textMask(type,txt,p-float2(txtW(txt,h)*.5f,0),h,px);}
inline float centeredWidth(texture2d<float> type,float4 txt,float2 p,float w,float px){return textMask(type,txt,p,w*txt.w/txt.z,px);}
inline float3 prismSpec(float v,float b,float d){
    float3 uv=float3(v-d,v,v+d)/b;
    return exp(-uv*uv);
}
