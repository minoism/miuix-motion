/*STAGE*/
// Obsidian induction bank. Units of 28 dp. Positive Z points up from the deck.
struct Button {float2 id;float2 q;float on;float cell;float advance;float time;float h;float radius;float2 center;float press;float flash;};
struct Travel {float t;int shot;float a,blend;float2 stride;float center;};
inline Button buttonAt(float2 point,Travel e) {
    float2 id=round(point/e.stride);
    if(e.shot==0)id=0.f;
    float seed=hash21(id+19.f);
    float off=0.f;
    float2 center=id*e.stride;
    float a=0.f,ring=0.f;
    if(e.shot==0){
        a=e.t-.983f;
    }else if(e.shot==1){
        a=e.t-1.403f-(id.x*.121f+id.y*.041f)+.03f*sin(id.y*1.9f);
        ring=1.f;
    }else{
        float r=length(center*float2(.83f,1.f));
        a=e.t-2.485f-r*.041f+.009f*sin(id.y+id.x);
        ring=1.f;
    }
    float press=peak(a,-.026f,.061f);
    float flash=peak(a,.105f,.078f);
    float k=spr(a,24.f,.634f);
    float v=spr(a+.006f,28.f,.86f);
    float r=.3571428f*(1.f+.127f*press);
    float2 c=center+float2(-.375f+.75f*k,0);
    Button o;o.id=id;o.q=point-center;o.on=v;o.cell=seed;o.advance=k;o.time=a;o.h=.143f-.053f*press+ring*.134f*flash+.017f*peak(a,.12f,.065f);o.radius=r;o.center=c;o.press=press;o.flash=flash;return o;
}
inline float capsuleD(float2 q){
    q.x=max(abs(q.x)-.375f,0.f);return length(q)-.5f;
}
inline float edgeD(float2 q) {
    return min(max(q.x,q.y),0.f)+length(max(q,0.f));
}
inline float3 mapSwitch(float3 p,Travel e){
    Button b=buttonAt(p.xy,e);
    float d=capsuleD(b.q);
    // Main extrusion, internal polished well, ceramic cap and two hairline inlaid rings.
    float ch=.044f;
    float pad=edgeD(float2(-d+.037f,p.z+.037f))-.037f;
    float frame=edgeD(float2(abs(d+.026f)-.010f,p.z+.008f))-.007f;
    float well=p.z+.047f;
    float floorD = min(min(pad,well),frame);
    float hdist=length(p.xy-b.center)-b.radius;
    float cap=edgeD(float2(hdist+ch,p.z-b.h+ch)) - ch;
    cap=max(cap,-p.z-.025f);
    return float3(min(cap,floorD),cap<floorD?3.f:floorD==frame?2.f:floorD==pad?0.f:1.f,d);
}
inline float3 switchNormal(float3 p,Travel e,float i,float d,Button b){
    float2 ax=b.q;ax.x-=clamp(ax.x,-.375f,.375f);
    float2 m=normalize(ax);
    if(i==1.f)return float3(0,0,1);
    if(i==0.f) return normalize(float3(-m*max(.037f-d,0.f),max(.0000001f,p.z+.037f)));
    if(i==2.f) return normalize(float3(m*sign(d+.026f)*max(abs(d+.026f)-.010f,0.f),max(.0000001f,p.z+.008f)));
    float2 sp=p.xy-b.center;
    float v=length(sp);
    float3 n=normalize(float3((sp/max(v,1.e-6f))*max(v-b.radius+.044f,0.f),max(p.z-b.h+.044f,1.e-7f)));
    return normalize(n+float3(sp*.075f,0.f));
}
inline float3 studio(float3 r,float3 po,float3 n,float3 rd,float t,float rough,float id,float key) {
    // ray exits into a studio of strip lights. Broad fresnels & prismatic coating.
    float3 dir=normalize(r+po*.135f);
    float s=dot(dir,normalize(float3(.34f,.94f,.17f)));
    float l=dot(dir,normalize(float3(.73f,-.6f,.28f)));
    float a=.84f*sin(t*2.28f-.34f);
    float3 c=rgb(0x090b10)*.48f;
    c+=rgb(0x97beff)*(.055f+.11f*pow(1.f-saturate(r.z),2.f));
    c+=prismSpec(s+.44f+a*.36f,.034f+rough*.42f,.004f)*(.96f+key*.64f);
    c+=rgb(0x94beff)*peak(s,-.56f-a*.36f,.16f+rough)*.63f;
    c+=rgb(0xf5f3fb)*peak(l,.56f-.3f*a,.15f+rough)*(.2f+.36f*key)*sm(.65f,.08f,s);
    c+=rgb(0x5184ff)*peak(l,-.48f+.33f*a,.035f+rough)*1.0f;
    c+=rgb(0xc4eaff)*prismSpec(s-.28f,.009f+rough*.18f,.003f)*1.16f;
    c+=rgb(0xffffff)*peak(dot(r,normalize(float3(.5f,-.46f,.73f))),1.f,.044f+rough*.4f)*.75f;
    c+=rgb(0x2251ff)*peak(dir.z,-.3f,.25f)*.29f;
    c*=.55f+.45f*sm(-.52f,.1f,dir.z);
    return c;
}
inline float3 traceSwitch(Eye cam,Travel e,float px,float4 rnd) {
    float3 rd=cam.rd,ro=cam.ro;
    float len=max(0.f,(ro.z-.303f)/max(-rd.z,.0001f));
    float lim=(ro.z+.056f)/max(-rd.z,.0001f);
    float3 p,hit;
    float eps=max(cam.px*.026f,.000004f);
    // SDF tracing near the array surface
    for(int i=0;i<74;i++){
        p=ro+rd*len;
        hit=mapSwitch(p,e);
        if(hit.x<eps||len>lim)break;
        len+=hit.x;
    }
    if(rd.z>=-.012f||len>lim+.02f) return rgb(0x030407);
    float id=hit.y,d=hit.z;
    Button b=buttonAt(p.xy,e);
    float3 n=switchNormal(p,e,id,d,b);
    float3 r=reflect(rd,n);
    float f=1.f-saturate(-dot(n,rd));
    float fres=pow(f,4.5f);
    float2 q=p.xy-b.center;float cd=length(q)-b.radius;
    float a=b.time;float on=b.on;
    float t=e.t;
    float2 loc=e.shot==0?p.xy:p.xy*.16f;
    float zone=dot(loc,float2(.83f,.38f));
    float keyShift=e.shot==0?mix(-.78f,1.45f,sm(-.21f,1.43f,t)):1.65f*sin(t*4.f);
    float key=peak(zone,keyShift,1.18f);
    float rim=peak(zone,keyShift-.22f,.14f);
    float rr=length(q);
    float fine=sm(.003f,.0002f,cam.px);
    float speck=hash21(floor((p.xy-float2(p.z*.38f,p.z*.51f))*911.f))-.5f;
    float brush=vnoise(p.xy*float2(85,1130))-.5f;
    float micro=(speck*.43f+brush*.57f)*fine;
    float3 env=studio(r,float3(loc,p.z),n,rd,t,id==3.f?.088f:.014f,id,key);
    float3 col=0;
    float3 arc=rgb(0x166cff),cyan=rgb(0x93ebff);
    float3 main=rgb(0x0940f8)*(1.f+.37f*key)+rgb(0x138aff)*(.32f+.54f*b.flash);
    if(id==0.f) {
        float3 base=rgb(0x0b0d12)*.54f+rgb(0xcccccf)*(.087f*key+.017f*rim);
        float3 sheenc=rgb(0x8c9ab9)*.105f*peak(zone,keyShift,-.5f);
        col=base+sheenc+(env+fine*brush*.051f)*(.014f+.035f*key+.84f*pow(max(0.f,1.f-n.z),.6f)+.15f*fres);
        col+=micro*float3(.06,.061,.07)*(.43f+key);
        float rimLight=exp(-abs(d)*7.f)*(.05f+.12f*key+.33f*b.flash);
        col+=main*on*rimLight*(.3f+.7f*(1.f-n.z));
        col+=cyan*peak(d,.072f,.0018f)*key*.08f;
        float shad=sm(-.14f,.27f,cd);
        col*=.68f+.32f*shad;
    } else if(id==1.f) {
        float edge=sm(-.17f,-.045f,d);
        float cover=sm(-.04f,.19f,cd);
        float3 neutral=rgb(0x131820)+rgb(0x272c34)*key;
        float3 back=main*(.84f+.16f*key);
        back+=cyan*edge*.28f+float3(.11,.15,.36)*b.flash;
        col=mix(neutral,back,on)*(.22f+.78f*cover);
        col+=env*(.058f+fres*.26f);
        col+=arc*peak(cd,.008f,.028f)*(.16f+.78f*on);
        col+=cyan*peak(cd,.001f,.009f)*.58f*on;
        col+=micro*.024f;
        col+=cyan*pow(sm(-.12f,-.036f,d),4.f)*.48f*on;
        col*=.72f+.28f*sm(-.035f,-.1f,d);
    } else if(id==2.f){
        col=env*(.74f+.31f*key)+rgb(0x080b0e);
        col+=main*on*(.3f+.42f*saturate(1.f-n.z));
        col+=rgb(0xd0f1ff)*peak(d,-.012f,.0015f)*.56f;
        col+=arc*peak(d,-.038f,.004f)*(.46f+.9f*on);
    } else {
        // Polished ceramic with a CNC-cut nickel lower rim
        float h=b.h-p.z;
        float theta=atan2(q.y,q.x);
        float spun=sin(rr*3240.f+vnoise(q*88.f)*.8f)*.26f+.5f*sin(rr*811.f);
        float top=saturate(n.z);
        float3 ceramic=mix(rgb(0x9eacc7),rgb(0xf6f8fa),sm(-.45f,.34f,q.y-.54f*q.x));
        float side=sm(.036f,.045f,h);
        float light=dot(n,normalize(float3(-.22f,-.48f,.85f)));
        float3 albedo=ceramic*(.25f+.76f*max(0.f,light));
        float lift=e.shot==0?(.06f+.94f*sm(.03f,.75f,t)):(.42f+.58f*key);
        float keyL=.12f+.68f*key+.19f*sm(-.3f,.32f,-q.y);
        albedo*=mix((lift*keyL),1.f,on*.86f);
        albedo+=rgb(0x363d4f)*(.19f+rim*.24f);
        albedo+=rgb(0x658dde)*max(0.f,dot(n,normalize(float3(.65,.41,.13))))*.21f;
        float3 metal=env*(.42f+.5f*key+fres*.5f)+rgb(0x14151a);
        col=mix(albedo+env*(.063f+.046f*key+fres*.46f),metal,sm(.013f,.043f,h));
        col+=peak(h,.0021f,.0016f)*env*.32f;
        col+=micro*.039f+spun*.014f*fine*top;
        col*=1.f-.57f*peak(h,.057f,.0021f);
        col+=env*peak(h,.062f,.002f)*.64f;
        float blade=peak(h,.068f,.0023f);
        col+=cyan*blade*(.31f+.83f*on);
        col+=arc*(.44f+on)*(.74f*sm(.054f,.137f,h)+.42f*b.flash);
        col+=rgb(0xb5eaff)*peak(h,.076f,.0014f)*(.55f+.46f*on);
        col+=rgb(0x0a38a8)*on*(1.f-top)*.55f;
        col+=rgb(0xd7ebff)*pow(f,7.f)*1.1f;
    }
    // grazing caustic traverses the front of the moving wave
    col+=main*peak(a,.115f,.063f)*.091f;
    if(e.shot==1){
        float fog=sm(6.f,23.f,len);
        col=mix(col,rgb(0x0b1230),fog*.77f);
    }
    return max(0.f,col);
}

inline float3 pressure(float2 p,float t,float px,float4 rnd) {
    Travel e;e.t=t;e.shot=t<1.492f?0:(t<2.492f?1:2);e.stride=float2(2.14f,1.39f);
    float v=0.f,d=0.f,h=0.f,yaw=0.f,pitch=0.f,roll=0.f,iris=0.f,focus=1.f;float3 pos=0.f;
    float3 col;
    if(e.shot==0){
        // Track the tangency of the ceramic and ramp to the whole switch
        v=cu(.32f,.984f,t);
        float run=sm(0.f,1.f,t);
        float dolly=inE(1.24f,1.54f,t,3.f);
        h=(.305f+.185f*run)*(1.f-v)+v*(1.67f+.245f*sm(.94f,1.38f,t))+dolly*.96f;
        d=1.33f+h*1.55f;
        yaw=mix(-.85f,.24f,sm(-.08f,1.35f,t))+dolly*.41f;
        pitch=mix(1.19f,.39f,cu(.12f,1.07f,t))+.32f*dolly;
        roll=mix(-.245f,.14f,run)+.25f*dolly;
        pos=mix(float3(-.658f+.42f*run,.190f+.11f*run,.096f),float3(-.03f+.063f*sm(.89f,1.4f,t),0,.071),v);
        iris=mix(.055f,.026f,v)+.055f*dolly;
        focus=1.f-.037f*(1.f-sm(-.15f,.45f,t));
    }else if(e.shot==1){
        v=t-1.5f;
        pos=float3(2.14f*(v*7.34f+.19f),1.39f*(1.f-2.1f*v),.083f);
        h=2.64f+2.03f*sm(0.f,1.02f,v)+.68f*inE(.74f,1.f,v);
        d=h*1.45f;
        pitch=mix(1.15f,.805f,sm(.18f,1.05f,v));
        yaw=mix(-.97f,-.51f,v);roll=.08f+.16f*sin(3.f*v);
        iris=.046f+.025f*sin(v*PI);
    }else{
        v=t-2.5f;
        float u=outE(0.f,.7f,v,2.6f);
        float dive=cv(.481f,1.04f,v,3.f);
        h=mix(5.82f,22.5f,u)*exp2(-5.38f*dive);
        d=2.6f*h+1.1f;
        pos=float3(.375f*sm(.59f,.995f,v),0,.139f);
        yaw=mix(.12f,.04f,u);roll=mix(-.37f,.17f,u)-.19f*dive;
        pitch=mix(.69f,.055f,u)-.045f*dive;
        iris=.012f*h;
    }
    Eye cam=camera(p,pos,d,h,yaw,pitch,roll,focus,iris,rnd.xy,px);
    col=traceSwitch(cam,e,px,rnd);
    col*=1.f-.24f*dot(p,p);
    if(e.shot==0){
        col+=rgb(0x3274ff)*peak(t,1.093f,.082f)*.086f;
        col+=rgb(0x639aff)*peak(p.y+.095f*p.x,.011f,.002f+.027f*peak(t,1.105f,.056f))*peak(t,1.105f,.056f)*.139f;
    }
    if(e.shot==2){
        float radius=.35714f/h;
        float k=sm(.889f,.997f,v);
        float3 ink=mix(blueBrand(p,t),float3(.995f),aa(length(p)-radius,px));
        col=mix(col,ink,k);
    }
    return col;
}
inline float3 wordCue(float2 p,float t,float px,texture2d<float> type){
    float3 c=blueBrand(p,t);
    float q=outE(3.49f,4.2f,t,3.7f);
    float size=mix(.391f,.311f,cu(4.215f,4.83f,t));
    float y=mix(.0f,-.073f,cu(4.217f,4.83f,t));
    float2 left=float2(-.35482f,-.38655f),right=float2(.69882f,-.38655f);
    float2 mid=float2(0,y);
    float zoom=exp2(5.48f*inE(5.45f,6.02f,t,3.45f));
    float2 xf=mix(float2(0),right*size+mid,sm(5.44f,6.f,t));
    p=p/zoom+xf;px/=zoom;
    float bend=length((p-float2(0,.58f))*float2(.85f,1.1f))-.22f*(p.x+p.y);
    float kslide=(t-3.5f)*1.14f;
    float stre=peak(bend,kslide,.36f)*.45f+peak(bend,kslide+.45f,.052f)*.19f;
    c+=rgb(0x309dff)*stre*.22f;
    c-=rgb(0x050a35)*peak(bend,kslide+.31f,.23f)*.47f;
    float r=.11375f*size;
    float2 dot1=mix(float2(0.f),left*size+mid,cu(3.66f,4.12f,t));
    float2 dot2=mix(float2(0.f),right*size+mid,cu(3.66f,4.12f,t));
    float r0=r+(.649f-r)*pow(1.f-ramp(3.5f,3.943f,t),3.2f);
    float mask=aa(min(length(p-dot1),length(p-dot2))-r0,px);
    float2 rel=(p-mid)/size;
    float ink=0.f;
    if(t>=3.73f) {
        float gap[6]={-1.57f,-.52f,-.223f,.54f,.813f,1.566f};
        float delay[5]={.063f,.0f,.031f,.045f,.097f};
        for(int i=0;i<5;i++){
            if(rel.x<gap[i]||rel.x>gap[i+1])continue;
            float k=spr(t-3.743f-delay[i],13.5f,.81f);
            float2 uv=rel-float2(0.f,(1.f-k)*.9f);
            float a=textMask(type,T_Miuix,uv,1.f,px/size);
            if((i==1||i==3)&&uv.y<-.245f)a=0.f;
            ink+=a*(1.f-sm(.48f,.52f,rel.y));
        }
    }
    float h=.052f;float z=0.f;
    for(int i=0;i<3;i++){
        float l[4]={-.42f,-.21612f,.02401f,.42f};
        float k=outE(4.335f+.071f*float(i),4.911f+.071f*float(i),t,4.f);
        if(p.x>=l[i]&&p.x<l[i+1]){
            z=textMask(type,T_Compose,p-float2(0,.178f+.078f*(1.f-k)),h,px)*sm(.26f,.203f,p.y)*sm(.0f,.78f,k);
        }
    }
    return mix(c,float3(.998f),saturate(max(mask,ink)+z));
}
float3 scene(float2 p,float t,float px,float4 rnd,texture2d<float> type,texture2d<float> icons,texture2d<float> logo,texture2d<float> extra){
    return t<3.5f?pressure(p,t,px,rnd):wordCue(p,t,px,type);
}
