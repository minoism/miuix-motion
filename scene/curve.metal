/*STAGE*/
// Drafting a superellipse. Follow the dot into a three-dimensional extrusion.
inline float2 superPt(float a,float k){
    float2 z=float2(cos(a),sin(a));
    return z*rsqrt(max(.00001f,pow(pow(abs(z.x),k)+pow(abs(z.y),k),2.f/k)));
}
inline float3 blueprint(float2 p,float t,float px,texture2d<float> ty,texture2d<float> ic){
    float3 c=blueBrand(p,t);
    float3 ink=float3(1);
    float u=t-11.5f;
    float v=cu(.416f,.97f,u);
    float start=sm(.0f,.19f,u);
    float stretch=sm(.54f,1.04f,u);
    float drift=sin(u*PI)*.036f*stretch;
    float end=cu(1.78f,2.134f,u);
    float2 b=mix(float2(.329f),float2(.517f,.329f),stretch)*(1.f-.112f*end);
    float2 q=rot(p,.17f*sin(PI*u)*sin(PI*u)*(1.f-v)+drift+.482f*end);
    float radius=min(b.x,b.y);
    float k=mix(2.f,3.8f,spr(u-.043f,9.f,.63f));
    float2 tip=superPt(-PI*.50f+TAU*outE(.0f,.81f,u,1.61f),k);
    float2 pos=tip*radius+float2(sign(tip.x)*(b.x-radius),0);
    float2 norm=normalize(sign(tip)*pow(abs(tip),k-1.f));
    float2 tangent=float2(-norm.y,norm.x);
    float2 np=q-pos;
    float pa=fract((atan2(q.y,q.x)/TAU)+.25f);
    float progress=outE(.0f,.81f,u,1.61f);
    float d=superbox(q,b,radius,k);
    float a=aa(abs(d)-.00143f,px)*sm(pa-.01f,pa+.01f,progress)*start;
    float ico=iconMask(ic,IC_Play,q-float2(.031f*(1.f-v),0),.345f*(1.f-v),365.f,px);
    c=mix(c,float3(1),ico*(1.f-sm(.391f,.70f,u)));
    // The construction lines intersect at the animated handle.
    float grid=sm(.05f,.302f,u)*(1.f-sm(.56f,.88f,u));
    float gridInk=aa(min(abs(abs(q.x)-b.x),abs(abs(q.y)-b.y))-.00056f,px);
    float dash=sm(.0f,.021f,abs(fract((q.x+q.y)*55.f)-.5f)-.14f);
    c+=rgb(0x95c6ff)*grid*(gridInk*dash*.55f+.21f*aa(abs(length(q)-.329f)-.00074f,px));
    float lever=lineDist(q,pos-tangent*.109f,pos+tangent*.109f);
    float ends=min(length(np-tangent*.109f),length(np+tangent*.109f));
    c=mix(c,float3(.91f),grid*max(aa(lever-.00143f,px),aa(ends-.0052f,px)));
    float dotrad=.012f+.007f*peak(u,.556f,.062f);
    c+=rgb(0x7addff)*grid*exp(-length(np)*29.f);
    c=mix(c,ink,max(a,grid*aa(length(np)-dotrad,px)));
    // First offset curves are separating in depth.
    float s=sm(.381f,.78f,u);
    float v2=sm(.674f,1.47f,u);
    float nsteps=(sm(.55f,1.49f,u)*17.f+3.f);
    for (int i=1;i<24;i++){
        float id=float(i);
        float life=sm(.4f+.031f*id,.89f+.031f*id,u);
        if(life<=.0f)break;
        float twist=-.019f*id*s-.027f*id*end;
        twist*=1.f+.64f*sin(t*3.7f-.16f*id);
        float2 pos2=rot(q,twist);
        float shift=id*.0307f*life*(1.f-end*.41f);
        float dist=superbox(pos2,b+shift,radius+shift,k);
        float shine=peak(id,9.f*(u-.66f),4.2f);
        float alpha=(.34f+.6f*shine)*(1.f-.52f*id/24.f)*life*s;
        float light=aa(abs(dist)-(.00085f+.001f*shine+.0041f*end),px);
        c=mix(c,mix(rgb(0x75dcff),float3(.985f),shine),light*alpha);
        c+=rgb(0x5791fe)*exp(-abs(dist)*143.f)*shine*.159f;
    }
    float grow=spr(u-.71f,11.5f,.76f)*(1.f-end*.39f);
    if(grow>.01f){
        float2 vq=rot(p,drift+end*.45f);
        float h=.114f*grow;
        float y=.085f;
        float z1=sm(.704f,.89f,u),z2=sm(.822f,1.016f,u);
        float m=textMask(ty,T_Continuous,vq-float2(0,-y+.121f*(1.f-z1)),h,px)*z1;
        float m2=textMask(ty,T_Corners,vq-float2(0,y+.128f*(1.f-z2)),h*.914f,px)*z2;
        c=mix(c,ink,max(m,m2)*(1.f-sm(1.78f,2.016f,u)));
    }
    return c;
}
struct SqrFrame{float2 b;float r,angle,z,width,depth,bevel,rank,expn;float2 center;};
inline SqrFrame slab(int i,float t,int mode){
    float rank=float(i);
    float u=t-13.5f;
    SqrFrame f;f.rank=rank;
    float phi=rank*.192f;
    f.angle=.072f*rank+.165f*sin(phi*.93f+u*4.3f)-.51f*u;
    f.center=float2(.14f*cos(u*4.1f-phi),.111f*sin(u*4.f+phi));
    f.z=-.23f*rank;
    if(mode==0){
        f.angle=.061f*rank+.344f*sin(phi+u*4.7f)+.041f*u;
        f.center=float2(.2f*sin(u*4.f+phi),.071f*cos(u*4.13f+phi));
        f.z=-.246f*rank;
    }
    if(mode==2){f.angle+=.045f*rank+.268f*(u-1.f);}
    f.width=mode==0?.171f:.112f;
    f.depth=mode==0?.048f:.045f;
    f.bevel=.015f;
    f.b=float2(1.49f,1.12f)+(.115f*sin(phi*2.1f+u*5.1f));
    f.r=.859f;
    f.expn=2.375f+.24f*sin(phi-u*3.f);
    return f;
}
inline float sqDist(float2 q,SqrFrame f){
    return superbox(q,f.b,f.r,f.expn);
}
inline float3 capN(float3 p,SqrFrame f,float d){
    float2 n=normalize(float2(sqDist(p.xy+float2(.0004f,0),f)-sqDist(p.xy-float2(.0004f,0),f),sqDist(p.xy+float2(0,.0004f),f)-sqDist(p.xy-float2(0,.0004f),f)));
    float2 a=float2(abs(d)-f.width,abs(p.z)-f.depth)+f.bevel;
    float2 b=any(a>0.f)?normalize(max(a,0.f)):(a.x>a.y?float2(1,0):float2(0,1));
    float3 nn=normalize(float3(n*(sign(d)*b.x+d*.32f),b.y*sign(p.z)));
    nn.xy=rot(nn.xy,f.angle);return nn;
}
inline float3 sqShade(float3 rd,float3 p,float3 q,float3 n,SqrFrame f,float d,float t,int mode){
    float3 r=reflect(rd,n);
    float top=abs(n.z); float grazing=1.f-abs(dot(rd,n));
    float az=atan2(q.y,q.x);
    float u=t-13.5f;
    float h=f.rank;
    float phi=.14f*h+az*2.f+u*5.95f;
    float v=.48f*sin(phi)+.52f*cos(az*3.f-u*2.8f+q.z*.13f+h*.056f);
    float k=dot(normalize(r+float3(p.xy*.192f,p.z*.032f)),float3(.545f,.73f,.4f));
    float key=sin(.35f*h-3.f*u+az*1.f);
    float spec=dot(r,float3(.139f,.911f,.388f));
    float s=k+.21f*sin(2.f*az+1.8f*u+.091f*h)+.137f*h*.11f;
    float glint=peak(s,.157f,.026f)+peak(spec,-.123f,.012f);
    float lens1=peak(v,.4f,.32f);
    float pure=sm(-.82f,.78f,key);
    float3 core=mix(rgb(0x010307),rgb(0x0c3baf),sm(-1.f,.86f,v));
    float3 ice=mix(rgb(0x0e48ed),rgb(0xd3f4ff),sm(-.6f,1.f,v));
    float3 base=mix(core,ice,sm(.2f,.88f,key));
    float3 blue=mix(rgb(0x020412),rgb(0x081659),.64f+.32f*key);
    float fres=pow(grazing,3.f);
    float edge=p.z-f.z;
    float cut=abs(d)/f.width;
    float chase=peak(h,u*14.f-3.5f,1.8f);
    float mid=.5f+.5f*sin(phi*.84f+2.f*q.z);
    // cold glass with a mirror edge and warm glints on select faces
    float rim=sm(.794f,1.f,cut);
    float face=(.56f+.38f*top)*(.74f+.26f*mid);
    float3 c=mix(blue,base,face);
    float etch=sm(.85f,.995f,cut);
    c=mix(c,base*1.23f+rgb(0x3263ca)*.31f,etch*.67f);
    c+=rgb(0x4963ff)*(.19f+.5f*fres)*(.42f+.58f*pure);
    float polish=s+.249f*top+.317f*cut;
    c+=rgb(0x9feaff)*peak(polish,.57f,.096f)*(.36f+.21f*pure);
    c+=rgb(0xb9dbff)*peak(polish,.93f,.025f)*.35f;
    c+=rgb(0xfefbff)*prismSpec(polish-.64f,.011f,.0026f)*.91f;
    c+=rgb(0xc7edff)*prismSpec(spec+.19f,.022f,.003f)*.77f;
    c+=rgb(0xd8efff)*peak(cut,.782f,.022f)*(.34f+.5f*lens1)*top;
    c+=rgb(0xffffff)*peak(cut,.923f,.011f)*(.11f+.4f*mid);
    c+=rgb(0x2188ff)*peak(cut,.881f,.045f)*.57f;
    c+=rgb(0x91e9ff)*peak(q.z,.02f,.003f)*rim*.47f;
    c+=rgb(0xffffff)*peak(q.z,.036f,.0011f)*rim*.77f;
    c+=rgb(0xffffff)*glint*(.22f+.51f*rim);
    float heat=sm(.177f,.93f,sin(az-1.1f*u+.17f*h));
    float coral=heat*(.4f+.6f*sm(14.2f,15.58f,t))*peak(sin(az+f.angle*2.f-.41f*h+2.75f*u),.5f,.44f);
    float hot=sm(15.27f,15.79f,t);
    c=mix(c,rgb(0xff7648)*(.79f+.55f*rim)+c*.58f,(.35f+hot*.65f)*coral);
    float3 trace=mix(rgb(0x84d0ff),rgb(0xffdbb9),hot);
    c+=trace*(.05f+.25f*rim)*chase*(.9f+.12f*key);
    c*=.57f+.39f*top+.23f*rim;
    c+=rgb(0x9bc8ff)*fres*.52f;
    c+=rgb(0x5eb9ff)*peak(key,.62f,.29f)*peak(cut,.12f,.87f)*.14f;
    float ivory=1.f-sm(.17f,.65f,abs(sin(.412f*h+.24f*u-.19f)));
    float specularBand=peak(cut,.771f,.033f)*top +.12f*glint+.34f*rim*glint;
    float3 coat=mix(rgb(0x12172d),rgb(0xcbcee2),smoothstep(-.82f,.84f,v+.4f*key))*(.44f+.55f*top)+.9f*float3(.84,.9,1)*specularBand;
    coat+=rgb(0xff7242)*peak(k,-.47f,.20f)*.21f;
    c=mix(c*.72f,coat,.78f*ivory);
    c+=rgb(0xff643c)*peak(sin(az*2.f+.14f*h-u*1.7f),.267f,.112f)*(.5f+.46f*rim)*(.56f+.44f*key);
    c*=.66f+.32f*sm(-1.f,.34f,cos(az+f.angle*.77f+u*.68f));
    c+=rgb(0xeff8ff)*specularBand*.31f;
    return c;
}
inline float3 sqTrace(Eye eye,float t,int mode,float px){
    float3 rd=eye.rd,ro=eye.ro;
    float zspd=max(.015f,-rd.z);
    float spacing=mode==0?.246f:.23f;
    int i0=max(0,int(floor((-ro.z+.078f)/spacing)));
    float3 bg=mix(rgb(0x020209),rgb(0x101849),.29f*sm(.0f,.6f,length(rd.xy)));
    float start=sm(15.54f,15.77f,t);
    bg=mix(bg,rgb(0xfafaf8),start);
    for(int i=i0;i<min(89,i0+42);i++){
        SqrFrame f=slab(i,t,mode);
        float len=max(.001f,(ro.z-(f.z+f.depth))/zspd);
        float bound=(ro.z-(f.z-f.depth))/zspd;
        if(len>bound)continue;
        float3 q0=float3(rot(ro.xy-f.center,-f.angle),ro.z-f.z);
        float3 qv=float3(rot(rd.xy,-f.angle),rd.z);
        float3 q=q0+qv*len;
        if(abs(sqDist(q.xy,f))>f.width+length(rd.xy)*(bound-len)+.002f)continue;
        for(int j=0;j<28;j++){
            q=q0+qv*len;
            float d=sqDist(q.xy,f);
            float2 a=float2(abs(d)-f.width,abs(q.z)-f.depth)+f.bevel;
            float dist=min(max(a.x,a.y),0.f)+length(max(a,0.f))-f.bevel;
            if(dist<max(.000085f,eye.px*.055f)){
                float3 n=capN(q,f,d);
                float3 p=ro+rd*len;
                float3 c=sqShade(rd,p,q,n,f,d,t,mode);
                float far=sm(float(i0+6),float(i0+36),float(i));
                float shafts=sm(15.24f,15.8f,t);
                return mix(c,bg,far*(.58f+shafts*.38f));
            }
            len+=dist;
            if(len>bound+.001f)break;
        }
    }
    return bg;
}
inline float3 sculpture(float2 p,float t,float px,float4 rnd){
    float u=t-13.5f;
    int mode=(t<14.492f)?0:(t<14.992f?1:2);
    float h=1.f,yaw=0.f,pitch=.1f,roll=0.f,ap=.031f,dist=2.f;
    float3 point=0.f;
    if(mode==0){
        float g=sm(-.18f,1.18f,u);
        h=mix(.746f,1.63f,outE(-.019f,1.04f,u,1.31f));
        yaw=mix(-.64f,.12f,g);
        pitch=.96f+.21f*sin(u*3.4f);
        roll=mix(.52f,-.525f,g);
        point=mix(float3(-.793f,1.125f,-.21f),float3(1.13f,.63f,-1.36f),g);
        ap=.029f;
        dist=2.3f+h*.27f;
    }else if(mode==1){
        float v=u-1.f;
        point=float3(.30f,-.33f,-.31f-v*.86f);
        h=4.01f-2.55f*v;dist=4.97f;
        yaw=.641f+v*1.36f;pitch=.68f-.88f*v;
        roll=-.3f+v*1.92f;ap=.021f;
    }else{
        float v=ramp(14.998f,15.82f,t);
        h=2.4f+v*.2f;
        dist=1.96f;
        yaw=.48f;pitch=.045f+.171f*sin(v*3.47f);
        roll=.24f+.57f*v+1.14f*v*v;
        point=float3(.04f+.38f*sin(v*5.f),.14f*cos(v*4.f),-1.34f-3.44f*v-5.2f*v*v);
        ap=.008f;
    }
    Eye cam=camera(p,point,dist,h,yaw,pitch,roll,1.f,ap,rnd.xy,px);
    float3 c=sqTrace(cam,t,mode,px);
    float2 xh=float2(sin(yaw),cos(yaw));float3 front=float3(xh*sin(pitch),cos(pitch));
    float3 delta=float3(-point.xy,-8.7f);
    float2 hole=float2(dot(delta,float3(xh.y,-xh.x,0)),dot(delta,float3(xh*cos(pitch),-sin(pitch))));
    hole=rot(hole*dist/h/(dist-dot(delta,front)),-roll);
    float spot=length(p-hole)*1.18f;
    c+=rgb(0x8bafff)*sm(15.21f,15.7f,t)*exp(-spot*4.16f)*1.62f;
    c+=rgb(0xff8646)*sm(15.42f,15.74f,t)*exp(-spot*2.12f)*1.41f;
    c+=sm(15.68f,15.775f,t)*(.14f+prismSpec(p.x+.61f*p.y-.22f,.3f,.14f)*.64f);
    return c*(1.f-.095f*dot(p,p));
}
float3 scene(float2 p,float t,float px,float4 rnd,texture2d<float> type,texture2d<float> icons,texture2d<float> logo,texture2d<float> extra){
    if(t<13.492f)return blueprint(p,t,px,type,icons);
    return sculpture(p,t,px,rnd);
}
