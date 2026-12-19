struct Job {uint w,h,idx,count;float t,shutter,bloom,grade;float tmin,tmax,grain,reserved;};
inline uint filmPCG(uint x) {uint a=x*747796405u+2891336453u;uint b=((a>>((a>>28u)+4u))^a)*277803737u;return (b>>22u)^b;}
inline float filmUnif(uint h){return float(filmPCG(h))*2.3283064365e-10f;}
kernel void shotMain(texture2d<float,access::read_write> out [[texture(0)]],
     texture2d<float> type [[texture(1)]],texture2d<float> icons [[texture(2)]],texture2d<float> logo [[texture(3)]],texture2d<float> extra [[texture(4)]],
     constant Job& j [[buffer(0)]],uint2 xy [[thread_position_in_grid]]) {
    xy.y+=uint(j.reserved);
    float px=1.f/float(j.h);
    uint sid=xy.x+xy.y*j.w;
    float a=float(j.idx), total=float(j.count);
    uint r=filmPCG(sid+123761u);
    float4 noise=fract(float4(filmUnif(r),filmUnif(r+1),filmUnif(r+2),filmUnif(r+3))+a*float4(.8191725134,.6710436067,.5497004784,.4502995221));
    float2 jitter=fract(float2(filmUnif(r+4),filmUnif(r+5))+a*float2(.754877666,.56984029));
    if(j.count<=1)jitter=.5f;
    float2 p=(float2(xy)+.5f+(jitter-.5f)*.85f-.5f*float2(j.w,j.h))*px;
    float tm=j.t+((a+mix(.5f,filmUnif(r+6),.72f))/total-.5f)*j.shutter;
    tm=clamp(tm,j.tmin,j.tmax);
    float3 c=scene(p,tm,px,noise,type,icons,logo,extra);
    c=clamp(c,0.f,4.f);
#ifdef MIUIX_LENS_SAVE
    MIUIX_LENS_SAVE(out,xy,c,j.idx,j.count,j.t);
#else
    float3 prev=j.idx>0?out.read(xy).rgb:float3(0.f);
    out.write(float4(prev+c*c/total,1.f),xy);
#endif
}
kernel void filmBright(texture2d<float,access::read> src [[texture(0)]],
    texture2d<float,access::write> dest [[texture(1)]],uint2 xy [[thread_position_in_grid]]) {
    uint2 pt=xy*2;
    float3 c=(src.read(pt).xyz+src.read(pt+uint2(1,0)).xyz+src.read(pt+uint2(0,1)).xyz+src.read(pt+1).xyz)*.25f;
    float k=max(c.x,max(c.y,c.z));
    float3 b=c*(.014f+.9f*max(k-.80f,0.f)/max(k,.0001f));
    dest.write(float4(b,1.f),xy);
}
constexpr sampler glowSmp(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
inline float3 filmDiffusion(texture2d<float> tx,float2 uv,float2 siz,float lod) {
    float2 k=siz*exp2(lod)*.81f;
    float3 a=tx.sample(glowSmp,uv,level(lod)).rgb*4.f;
    for(int i=0;i<6;i++){
        float ang=float(i)*(TAU/6.f)+.37f*lod;
        a+=tx.sample(glowSmp,uv+k*float2(cos(ang),sin(ang)),level(lod)).rgb;
    }
    return a*.1f;
}
kernel void filmPost(texture2d<float,access::read> src [[texture(0)]],texture2d<float> glow [[texture(1)]],
    texture2d<float,access::write> dest [[texture(2)]],constant Job& j [[buffer(0)]],uint2 xy [[thread_position_in_grid]]){
    float2 sz=1.f/float2(j.w,j.h);
    float2 uv=(float2(xy)+.5f)*sz;
    float3 c=src.read(xy).xyz;
#ifdef MIUIX_LENS_FILTER
    c=MIUIX_LENS_FILTER(src,xy,c,j.count,j.t);
#endif
    if(j.bloom>0.f){
        float lod=log2(float(j.h)/1080.f);
        float3 s1=filmDiffusion(glow,uv,2.f*sz,1.5f+lod);
        float3 s2=filmDiffusion(glow,uv,2.f*sz,3.8f+lod);
        float3 s3=filmDiffusion(glow,uv,2.f*sz,5.9f+lod);
        float3 b=(s1*.105f+s2*.080f+s3*.094f)*j.bloom;
        c+=b*(.45f+.55f*saturate(sqrt(c)*4.f));
    }
    c=sqrt(max(c,0.f));
    float3 hi=max(c-.91f,0.f);
    c=min(.91f,c)+.09f*(1.f-exp(-hi/.09f));
    uint n=filmPCG(xy.x+xy.y*j.w+uint(j.t*60.f+.5f)*589887u);
    float grain=((filmUnif(n)+filmUnif(n+1)+filmUnif(n+2))-1.5f)*j.grain;
    c+=grain*(.3f+.7f*saturate(4.f*c)*(1.f-.80f*smoothstep(.7f,1.f,c)));
    dest.write(float4(saturate(c),1.f),xy);
}
