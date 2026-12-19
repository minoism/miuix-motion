#include <metal_stdlib>
using namespace metal;
constant float PI = 3.14159265358979323846f;
constant float TAU = 6.28318530717958647692f;

inline float2 rot(float2 p,float a) {float c=cos(a),s=sin(a);return float2(c*p.x-s*p.y,s*p.x+c*p.y);}
inline float sdBox(float2 p,float2 b,float r) {float2 q=abs(p)-b+r;return min(max(q.x,q.y),0.f)+length(max(q,0.f))-r;}
inline float aa(float d,float px){return saturate(0.5f-d/max(1.e-7f,px));}
inline float hash21(float2 p){float3 q=fract(p.xyx*float3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33f);return fract((q.x+q.y)*q.z);}
constexpr sampler filmSmpl(coord::normalized, address::clamp_to_edge,filter::linear);
inline float textSDF(texture2d<float> ty,float4 r,float2 p,float h) {
    float k=r.w/max(h,0.000001f);float2 pos=p*k;
    if(any(abs(pos)>r.zw*.5f+23.f))return 2.f;
    return (0.5f-ty.sample(filmSmpl,(r.xy+pos+.5f*r.zw)/float2(TY_W,TY_H)).x)*(255.f/5.5f)/k;
}
inline float textMask(texture2d<float> ty,float4 r,float2 p,float h,float px){
    return aa(textSDF(ty,r,p,h),min(px,42.f*h/r.w));
}
inline float iconSDF(texture2d<float> ic,int id,float2 p,float size,float w){
    float2 pos=p/max(size,1.e-7f)+.5f;
    if(any(pos<0.f)||any(pos>=1.f))return 2.f;
    float2 uv=(pos+float2(id%12,id/12))/float2(12,6);
    float4 a=ic.sample(filmSmpl,uv);
    float v=(w<330.f)?mix(a.r,a.g,saturate((w-150.f)/180.f)):(w<505.f?mix(a.g,a.b,(w-330.f)/175.f):mix(a.b,a.a,saturate((w-505.f)/195.f)));
    return (.5f-v)*(255.f/(5.5f*384.f))*size;
}
inline float iconMask(texture2d<float> ic,int id,float2 p,float size,float w,float px) {
    return aa(iconSDF(ic,id,p,size,w),min(px,.11f*size));
}
