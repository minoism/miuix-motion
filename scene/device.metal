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

inline float3 stageDevices(float2 p,float t,float px,float4 rnd,texture2d<float> type,texture2d<float> ex){
    float a=cu(29.822f,31.28f,t);
    float b=cu(29.667f,31.257f,t);
    float line=sm(30.469f,31.057f,t);
    float drag=sm(31.22f,34.2f,t);
    float slide=cu(31.713f,32.269f,t);
    float out=cu(33.98f,34.631f,t);
    float scale=exp2(5.7f*out);
    p=rot(p,.39f*out)/scale+float2(.492f,.061f)*out;
    px/=scale;
    float3 c=desk(p,t);
    float3 ink=rgb(0xf8f9ff);
    float labels=0;
    float2 q=p-float2(0,-.346f+.062f*(1.f-line));
    float m=sm(.10f,.063f,abs(q.y));
    float h=.089f;
    float s1=textMask(type,T_One,q+float2(0,.159f*slide),h,px);
    float s2=textMask(type,T_Every,q-float2(0,.159f*(1.f-slide)),h,px);
    c=mix(c,ink,saturate(s1+s2)*m*line);
    float4 platform[]={T_Android,T_iOS,T_macOS,T_Desktop,T_Web};
    float fh=.034f;
    float2 ls[]={float2(-.435f,1.02f),float2(-.217f,1.f),float2(-.036f,1.f),float2(.192f,1.251f),float2(.43f,1.f)};
    for(int i=0;i<5;i++){
        float m=outE(31.26f+.084f*i,31.825f+.084f*i,t,3.f);
        float2 g=p-float2(ls[i].x,.406f+.059f*(1.f-m));
        labels+=textMask(type,platform[i],g,fh*ls[i].y,px)*m;
        if(i<4){
            float x=(ls[i].x+ls[i+1].x)*.5f + (txtW(platform[i],fh*ls[i].y)-txtW(platform[i+1],fh*ls[i+1].y))*.25f;
            labels+=aa(length(float2(p.x-x,g.y))-.0035f,px)*m*.62f;
        }
    }
    c=mix(c,rgb(0xd4e0f4),labels);
    Screen pc;pc.kind=1;
    pc.cen=float2(.035f-.075f*(1.f-b),.029f+.103f*(1.f-b)-.012f*drag);
    pc.h=.494f*(.42f+.58f*b)*(1.f+.048f*drag);
    pc.roll=.095f*(1.f-b);pc.tilt=-.075f*(1.f-b);pc.yaw=-1.352f*(1.f-b)+.046f*(.5f-drag);
    float d=sm(29.676f,30.14f,t);
    if(d>0.f) {
        float3 display=onScreen(c,p,pc,t,px,ex,0.f);
        float2 r=p-pc.cen-float2(0,.527f*pc.h);
        float dx=abs(r.x);
        float3 silver=mix(rgb(0x888d9a),rgb(0x313441),sm(-.003f,.015f,r.y));
        silver+=rgb(0xe0e7fe)*peak(r.y,-.0007f,.0023f)*.674f;
        silver+=rgb(0x989ebb)*peak(dx,.405f,.035f)*.572f;
        silver*=1.f-.67f*sm(.083f,.077f,dx)*sm(.008f,.002f,r.y);
        float deck=sdBox(r-float2(0,.004f),float2(pc.h*.86f,.0093f),.006f);
        display=mix(display,silver,aa(deck,px)*sm(.68f,.917f,b));
        c=mix(c,display,d);
    }
    Screen pad;pad.kind=2;
    float t1=cu(29.708f,31.295f,t);
    pad.cen=float2(-.622f*t1+.016f*drag,.072f+.053f*(1.f-t1)-.005f*drag);
    pad.h=.433f*(.79f+.21f*t1+.025f*drag);
    pad.roll=.27f*(1.f-t1)-.031f;pad.yaw=.135f+.961f*(1.f-t1)-.095f*drag;pad.tilt=.001f;
    if(t1>.001f)c=mix(c,onScreen(c,p,pad,t,px,ex,0.f),sm(.01f,.34f,t1));
    Screen phone=phoneAt(t);
    phone.h-=.074f*peak(t,30.441f,.438f);
    phone.cen.y-=.003f*drag;
    phone.h+=.013f*drag;
    phone.roll*=1.f-.485f*drag;
    c=onScreen(c,p,phone,t,px,ex,0.f);
    c*=1.f-sm(34.295f,34.475f,t);
    return c;
}
float3 scene(float2 p,float t,float px,float4 rnd,texture2d<float> type,texture2d<float> icons,texture2d<float> logo,texture2d<float> extra){
    return stageDevices(p,t,px,rnd,type,extra);
}
