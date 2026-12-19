/*STAGE*/
struct Screen {float2 cen;float h;float yaw,tilt,roll;int kind;};
inline float3 worldToScreen(float3 v,Screen s){
    v.xy=rot(v.xy,-s.roll);
    v.yz=rot(v.yz,-s.tilt);
    v.xz=rot(v.xz,-s.yaw);
    return v;
}
inline float3 sampleApp(texture2d<float> ex, int kind, float2 uv){
    float2 size=kind==0?float2(1200,2592):kind==1?float2(2480,1600):float2(1520,2000);
    float col=kind==0?8.f:kind==1?1232.f:3736.f;
    return ex.sample(filmSmpl,(float2(col,1440)+clamp(uv,.0006f,.9994f)*size)/float2(ex.get_width(),ex.get_height())).rgb;
}
inline float3 machined(float d,float2 q,float radius,float edge,float tilt,float t,int kind) {
    float u=clamp(d/edge,0.f,1.f);
    float turn=atan2(q.y,q.x);
    float spl=sin(turn*3.f+t*.861f+.9f*tilt+u*1.3f);
    float glow=peak(spl,.331f,.114f);
    float3 base=mix(rgb(0x10121d),rgb(0x888b98),.49f+.42f*spl);
    base*=.72f+.28f*sin(u*12.1f+1.6f);
    base+=rgb(0xe8f2ff)*(.8f*peak(u,.216f,.102f)+.37f*peak(u,.848f,.143f));
    base+=rgb(0xb7caff)*glow*.552f;
    base+=rgb(0x6cb2ff)*.16f*saturate(tilt+.16f);
    return base;
}
inline float3 onScreen(float3 bg,float2 p,Screen s,float t,float px,texture2d<float> ex,float breakApart){
    int i=s.kind;float dis=3.51f;
    float3 ro=worldToScreen(float3(-s.cen,dis),s)/s.h;
    float3 rd=worldToScreen(float3(p,-dis),s);
    float2 q=ro.xy-rd.xy*ro.z/rd.z;
    float a=i==0?400.f/864.f:(i==1?1.55f:.76f);
    float2 b=float2(a*.5f,.5f);
    float radius=i==0?.057f:i==1?.02f:.036f;
    float bead=i==0?.0111f:i==1?.022f:.027f;
    float border=i==0?.0054f:.0076f;
    float side=i==0?.037f:.024f;
    float z=radius;
    float pp=px/s.h*(1.f+.55f*abs(s.yaw));
    float d=sdBox(q,b,radius);
    float frame=d-bead;
    float2 sp=q-rd.xy/rd.z*side;
    float db=sdBox(sp,b,radius)-bead;
    float zf=min(frame,db);
    float3 c=bg;
    float sh=sdBox(q-float2(.014f,.045f),b+bead,radius+bead);
    c*=1.f-.18f*exp(-max(sh,0.f)*19.f);
    if(zf<border+pp){
        float3 body=machined(frame,q,radius,border,s.yaw,t,i);
        float3 edge=rgb(0x242734)*(.61f+.62f*sin(q.y*12.f+q.x*3.f+t));
        edge+=float3(.45f)*peak(db,border*.55f,.0022f);
        c=mix(c,mix(edge,body,aa(frame-border,pp)),aa(zf-border,pp));
        float3 obsidian=rgb(0x08080b)+rgb(0x242734)*.54f*peak(q.x+.4f*q.y,.43f*sin(t),.12f);
        c=mix(c,obsidian,aa(frame,pp));
        float2 uv=q/(2.f*b)+.5f;
        float3 image=sampleApp(ex,i,uv);
        if(breakApart>0.f){
            image=mix(image,rgb(0xf5f5f6),breakApart*sm(.14f,.164f,uv.y)*sm(.977f,.948f,uv.y));
        }
        float glare=peak(q.x+.536f*q.y,-.526f+sin(t*2.2f)*.418f,.17f);
        image+=float3(.96,.98,1.f)*glare*.095f*(.4f+abs(s.yaw));
        if(i==0){
            float dot=aa(length(q-float2(0,-.475f))-.0091f,pp);
            image=mix(image,rgb(0x111114),dot);
            image+=rgb(0x285087)*peak(length(q-float2(-.002f,-.476f)),0.f,.00181f);
        }
        c=mix(c,image,aa(d,pp));
    }
    return c;
}
inline float3 desk(float2 p,float t){
    float off=sm(29.76f,31.07f,t);
    float3 c=mix(rgb(0xf0f1f4),rgb(0xc9ced8),smoothstep(-.545f,.422f,p.y));
    c+=float3(.065f)*peak(p.y,.25f,.23f);
    c+=float3(.033f)*peak(p.y+p.x*.35f,-.181f,.316f);
    c-=float3(.055f)*dot(p,p);
    float3 n=rgb(0x06070c);
    n+=rgb(0x243863)*.56f*peak(p.y,.156f,.246f);
    n+=rgb(0x5688fb)*.71f*exp(-sq(p.x*.84f)-sq((p.y-.265f)*7.7f));
    n+=rgb(0x91ccff)*.33f*exp(-sq(p.x*.89f)-sq((p.y-.255f)*23.f));
    n*=1.f-.33f*sm(.24f,.305f,p.y);
    return mix(c,n,off);
}
inline Screen phoneAt(float t){
    float f=sm(28.36f,29.56f,t);
    float f2=cu(29.81f,31.335f,t);
    Screen s;
    s.kind=0;
    s.cen=float2(.611f*f2,.012f+.065f*f2);
    s.h=mix(.849f,.414f,f2);
    s.yaw=mix(-.475f,.185f,f)-.291f*f2+.06f*sin((t-29.5f)*2.8f);
    s.tilt=.043f*(1.f-f)-.061f*f2;
    s.roll=-.041f*(1.f-f)+.039f*f2;
    return s;
}

inline float3 faders(float2 p,float t,float px){
    float a=t-25.5f;
    float spin=cu(.017f,.649f,a)-cu(.957f,1.75f,a);
    float out=sm(1.144f,1.743f,a); float light=sm(1.231f,1.731f,a);
    float purple=sm(.19f,.91f,a);
    float zoom=exp2(3.91f*(1.f-outE(.0f,.557f,a,2.45f))+.81f*out);
    float2 uv=rot(p,1.570796f*spin+.042f*sin(PI*spin));
    uv/=zoom;px/=zoom;
    float dist=.081f+.018f*out;
    float row=round(uv.y/dist);
    float2 q=float2(uv.x,uv.y-dist*row);
    float sh=sm(.033f,.269f,a);
    float v=.305f*sin(10.f*a-.727f*row)+.317f*sin(7.23f*a+.38f*row)+.15f*cos(9.f*a+1.f*row);
    float bar=.398f;
    float thumb=v*bar*sh;
    thumb=mix(thumb,.046f+.033f*cos(row*1.64f),out);
    float l=.039f+.023f*sh-.008f*out;
    float h=l*.5f;
    float3 off=rgb(0x1c0d2c);
    float3 bg=mix(off,rgb(0x090b15),purple);
    float3 c=mix(bg,rgb(0xfafafa),sm(length(p)-.09f,length(p)+.09f,light*1.51f-.16f));
    float m=sm(.01f,.39f,a);
    float3 tone=mix(rgb(0xbd91ff),rgb(0x1c62fe),(.5f+.5f*sin(.28f*row+3.17f*a))*m);
    tone=mix(tone,rgb(0x4acfff),peak(row,a*18.f-11.f,2.3f)*m);
    tone=mix(tone,rgb(0x3478ff),out);
    float height=aa(sdBox(q,float2(bar,h),h),px);
    float back=aa(sdBox(q-float2((thumb+h-bar)*.5f,0),float2((bar+thumb+h)*.5f,h),h),px);
    c=mix(c,mix(rgb(0x372643),rgb(0xeaeaf0),out),height);
    c=mix(c,tone,back);
    c=mix(c,float3(.999f),aa(length(q-float2(thumb,0))-.73f*h,px));
    return c;
}
inline float3 mobileRig(float2 p,float t,float px,texture2d<float> ex) {
    float3 bg=desk(p,t);
    float born=cu(27.32f,28.265f,t);
    float ride=cu(27.74f,28.912f,t);
    float stack=1.f-cu(28.516f,29.421f,t);
    float rel=sm(27.216f,27.582f,t);
    Screen s=phoneAt(t);
    float2 dest=s.cen;
    float height=s.h;
    s.h=mix(mix(4.048f,1.442f,born),height,ride);
    s.cen=mix(float2(.01f,-.134f),dest,ride)+float2(.067f,.375f)*peak(t,27.73f,.207f);
    s.yaw-=.192f*sin(born*PI);
    s.tilt+=.47f*peak(t,28.054f,.661f);
    s.roll-=.184f*peak(t,28.228f,.536f);
    float3 c=bg;
    if(t>27.785f){
        Screen body=s;
        float drop=cu(27.816f,28.855f,t);
        body.cen+=float2(.089f,.178f)*(1.f-drop);
        body.h*=.69f+.31f*drop;
        c=mix(c,onScreen(bg,p,body,t,px,ex,1.f),sm(27.814f,28.351f,t));
    }
    float4 panels[]={float4(16,148,384,328),float4(16,344,384,564),float4(16,580,384,708),float4(16,724,384,804)};
    // Tangible, independent planes converge onto the phone.
    for(int j=0;j<4;j++){
        int order[]={3,2,0,1};int i=order[j];
        float4 bounds=panels[i];
        float2 halfwh=(bounds.zw-bounds.xy)*.5f;
        float2 center=(bounds.xy+bounds.zw)*.5f;
        float depth[4]={.173f,.278f,.113f,.074f};
        float delay[4]={.16f,-.33f,.105f,.226f};
        float enter=cu(27.251f+delay[i],28.156f+delay[i],t);
        float k=stack*depth[i];
        float3 orig=worldToScreen(float3(-s.cen,3.51f),s)/s.h;
        float3 ray=worldToScreen(float3(p,-3.51f),s);
        float2 q=orig.xy-ray.xy*(orig.z-k)/ray.z;
        q=q*864.f+float2(200,432);
        float2 lift=float2(s.yaw*.5f,float(i-1)*.88f)*k*480.f;
        q-=lift;
        q.y-=(float(i)-1.f)*(1.f-enter)*417.f;
        q.x-=(i==1?0.f:(i==0?1.f:-1.f))*(1.f-enter)*275.f;
        float2 loc=q-center;
        float rad=22.f;
        float sdf=sdBox(loc,halfwh,rad);
        float aaW=px*864.f/s.h;
        float shad=sdBox(loc-float2(-8.f,13.f)*stack,halfwh,rad);
        c*=1.f-.23f*exp(-max(0.f,shad)*.067f)*stack;
        float side=sdBox(loc+float2(-5.f,6.f)*stack,halfwh,rad);
        c=mix(c,mix(rgb(0xccd5e8),rgb(0xffffff),saturate(loc.x*.007f+.52f)),aa(side,aaW)*stack);
        if(sdf<aaW){
            float3 fc=sampleApp(ex,0,q/float2(400,864));
            fc+=rgb(0xc2dfff)*peak(loc.x-.53f*loc.y,170.f*sin(t*3.49f),28.f)*.067f*stack;
            c=mix(c,fc,aa(sdf,aaW));
        }
    }
    return c;
}
float3 scene(float2 p,float t,float px,float4 rnd,texture2d<float> type,texture2d<float> icons,texture2d<float> logo,texture2d<float> extra){
    if(t<27.217f)return faders(p,t,px);
    return mobileRig(p,t,px,extra);
}
