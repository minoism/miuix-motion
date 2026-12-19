/*STAGE*/
inline float token(texture2d<float> ty,float4 g,float2 p,float x,float y,float px){
    float h=g.w/225.f;
    return insetTxt(ty,g,p-float2(x,y+h*.5f),h,px);
}
inline float numDigits(texture2d<float> ty,float2 p,int n,float size,float px) {
    float ink=0.f;
    for (int i=0;i<3;i++){
        int id=(n/(i==0?100:i==1?10:1))%10;
        float4 r=figures[id];
        float2 rel=p-float2(float(i-1)*.572f*size,0);
        ink+=textMask(ty,r,rel,size*r.w/265.f,px);
    }
    return ink;
}
inline float3 codeStage(float2 p,float t,float px,texture2d<float> ty,texture2d<float> ic){
    float3 paper=rgb(0xfcfcfa),black=rgb(0x111117),cobalt=rgb(0x154aff),mauve=rgb(0x7441d6),gold=rgb(0xc8511c);
    float wide=cu(6.205f,6.92f,t);
    float spring=spr(t-6.67f,14.2f,.73f);
    float pan=cu(8.205f,8.768f,t);
    float radial=min(1.f,length(p));
    float em=.055f;
    float2 left=float2(-.705f,-.115f);
    float2 player=float2(.468f,.0f);
    float close=sm(6.026f,6.263f,t);
    float zoom=mix(6.6f-1.56f*close,1.f,wide)*(1.f+1.17f*pan);
    float2 shot=(1.f-wide)*(left+em*float2(.34f+1.66f*close,-.316f))+pan*player;
    p=p/zoom+shot;px/=zoom;
    float2 q=(p-left+float2(.155f*pan,0))/em;
    float tt=round(t*60.f)/60.f;float count=floor(ramp(6.048f,6.27f,tt)*7.99f);
    float3 c=paper-.009f*radial;
    float weight=150.f+550.f*cu(7.191f,7.663f,t)-370.f*cu(7.985f,8.31f,t);
    float select=sm(6.88f,7.18f,t);
    float2 numeric=float2(7.166f,3.987f);
    float d=sdBox(q-numeric-float2(.27f,0),float2(1.29f,.637f),.165f);
    c=mix(c,rgb(0xffe0cc),aa(d,px/em)*select);
    float2 loc=q;float ink=0.f;float blue=0.f;float violet=0.f;float goldm=0.f;
    float pxm=px/em;
    float cutoff=count*.572f;
    ink+=token(ty,T_Code1,q,.06778f,-.84f,pxm)*step(q.x,cutoff);
    float2 caret=float2(cutoff+.023f,-.336f);
    loc.y-=1.45f;
    loc.x-=2.f*.572f;
    float l2=floor(ramp(6.32f,6.654f,tt)*23.99f);
    float lineMask=step(loc.x,l2*.572f)*step(.5f,l2);
    violet+=token(ty,T_Code2,loc,.06778f,-.78222f,pxm)*lineMask;
    blue+=token(ty,T_Code3,loc,18.f*.572f+.08556f,-.73333f,pxm)*lineMask;
    ink+=token(ty,T_Code8,loc,22.f*.572f+.20556f,-.14667f,pxm)*lineMask;
    if(t>6.30f)caret=float2((l2+2.f)*.572f+.03f,1.11f);
    float l3=floor(ramp(6.673f,6.793f,tt)*7.99f);
    loc.y-=1.45f;
    lineMask=step(loc.x,l3*.572f)*step(.5f,l3);
    goldm+=token(ty,T_Code4,loc,.13444f,-.73333f,pxm)*lineMask;
    ink+=token(ty,T_Code8,loc,6.f*.572f+.20556f,-.14667f,pxm)*lineMask;
    if(t>6.664f)caret=float2((l3+2.f)*.572f+.03f,2.56f);
    loc.y-=1.45f;
    float l4=floor(ramp(6.795f,7.036f,tt)*13.99f);
    lineMask=step(loc.x,l4*.572f)*step(.5f,l4);
    // weight = 150f
    ink+=token(ty,T_Code5,loc,.02778f,-.78222f,pxm)*lineMask;
    ink+=token(ty,T_Code6,loc,.08111f+7.f*.572f,-.49778f,pxm)*lineMask;
    goldm+=numDigits(ty,loc-float2(10.5f*.572f,-.365f),int(round(150.f+550.f*cu(7.191f,7.663f,round(t*60.f)/60.f)-370.f*cu(7.985f,8.31f,round(t*60.f)/60.f))),1.f,pxm)*lineMask;
    goldm+=token(ty,T_Code9,loc,.05f+12.f*.572f,-.73333f,pxm)*lineMask;
    if(t>6.794f)caret=float2((l4+2.f)*.572f+.03f,4.015f);
    loc.x+=2.f*.572f;loc.y-=1.45f;
    ink+=token(ty,T_Code7,loc,.11222f,-.84f,pxm)*sm(7.01f,7.06f,t);
    if(t>7.04f)caret=float2(.572f,5.465f);
    float cursor=aa(sdBox(q-caret,float2(.045f,.59f),.04f),pxm);
    blue+=cursor*(1.f-sm(7.082f,7.155f,t));
    c=mix(c,black,ink);c=mix(c,mauve,violet);c=mix(c,cobalt,blue);c=mix(c,gold,goldm);
    // Invisible guides pull the shape to the rhythm of the variable outline.
    float gc=sm(6.53f,7.01f,t)*(1.f-sm(8.02f,8.487f,t));
    float2 v=p-player;
    float2 grid=abs(v-float2(.023f,0));
    float guide=0.f;
    float edge=.219f;
    float2 a=abs(grid-edge);
    float crossD=min(max(a.x-.00067f,a.y-.009f),max(a.y-.00067f,a.x-.009f));
    guide=aa(crossD,px)*.89f;
    guide+=aa(min(a.x,a.y)-.00042f,px)*sm(.319f,.22f,max(grid.x,grid.y))*.57f;
    guide+=aa(abs(length(v-float2(-.005f,0))-edge)-.00052f,px)*.47f;
    c=mix(c,rgb(0x8d98ae),gc*guide);
    float h=.034f;
    float label=insetTxt(ty,T_Built,p-float2(-.703f,-.273f+.037f*(1.f-gc)),h,px);
    c=mix(c,rgb(0x16181e),label*gc);
    if(spring>.008f){
        float symbolSize=.485f*spring*(1.f+.09f*peak(t,7.738f,.108f));
        float2 gv=v-float2(.026f*spring,0);
        gv=rot(gv,-.35f*(1.f-spring));
        int id=IC_Play;
        float im=iconMask(ic,id,gv,symbolSize,weight,px);
        c=mix(c,blueBrand(p,t),im);
    }
    return c;
}
// An entire type specimen is printed on a moving pleated surface.
inline int iconTable(float2 id) {
    int i=int(round(id.x));int j=int(round(id.y));
    int special[9]={IC_DisplayBrightness,IC_Earphones,IC_SoundWave,IC_Favorites,IC_Play,IC_Music1,IC_Compass,IC_Wlan,IC_Smile};
    if(j==0&&i>=-4&&i<=4)return special[i+4];
    return (abs(j*17+i*23+(i*j)*2+50000))%72;
}
inline float3 symbolsWave(float2 p,float t,float px,float4 rnd,texture2d<float> ty,texture2d<float> ic){
    float3 base=rgb(0x08090c),ink=rgb(0xf8f8f5),blue=rgb(0x295aff);
    float u=t-8.75f;
    float zoomOut=outE(0.f,.91f,u,2.15f);
    float push=cu(1.693f,2.015f,u);
    float open=cu(.297f,.90f,u)*(1.f-cu(1.52f,1.944f,u));
    float turn=sin(PI*zoomOut);
    float mag=exp2(mix(.23f,-3.16f,zoomOut)+.27f*smoothstep(1.03f,1.76f,u)+3.28f*push);
    float warp=sm(0.f,.43f,u)*(1.f-sm(1.63f,2.095f,u));
    float move=1.65f*sm(.0f,1.79f,u)*(1.f-sm(1.81f,2.004f,u));
    float roll=.454f*turn-.085f*sin(1.98f*u)+.31f*push;
    roll*=1.f-push;
    float bend=.084f*turn*sin(4.f*p.x+5.9f*u);
    float2 m=rot(p,roll);
    m.y+=bend;
    float2 lp=p;
    float focusBlur=(.005f+.008f*turn)*warp*pow(saturate(1.62f*abs(p.y)+.40f*abs(p.x)-.4f),2.f);
    m+=lens(rnd.zw)*focusBlur;
    float centerBand=.158f*open;
    float2 q=m;
    q.y=sign(m.y)*(abs(m.y)-centerBand);
    q/=mag;
    float wave=sin(2.5f*m.x-3.6f*m.y-u*5.f);
    float scale=1.f+warp*(.066f*wave-.17f*m.y+.1f*sin(u*5.f+2.f*m.x));
    q*=scale;
    q.x+=move+.31f*sin(q.y*1.43f+u*2.5f)*warp;
    q.y+=.32f*warp*sin(2.64f*m.x+u*4.0f);
    float2 id=round(q),g=q-id;
    float rw=.12f*length(id)-u*1.66f;
    float phase=.5f+.5f*cos(TAU*rw);
    int idx=iconTable(id);
    float heft=mix(330.f,150.f+550.f*phase,sm(0.f,.28f,u));
    float d=length(id);
    float tilt=sin(d*.72f-5.f*u)*warp;
    g.x/=1.f-.097f*sq(tilt);
    g=rot(g,.095f*tilt);
    float thick=1.f-.19f*sm(.315f,.59f,u);
    float size=.836f*thick*(1.f+.13f*phase);
    if(d==0.f){
        g-=float2(.046f,0.f)*(1.f-sm(.0f,.56f,u));
        size=mix(.88f,size,sm(.0f,.33f,u));
    }
    float im=iconMask(ic,idx,g,size,heft,px*scale/mag*1.04f);
    float light=mix(.48f,1.f,phase)*(.98f-.38f*sm(.32f,1.f,length(p)));
    float mark=peak(phase,.995f,.094f);
    float3 face=mix(ink*light,blue*(.89f+.18f*phase),mark*1.f);
    face=mix(face,ink,1.f-sm(.035f,.38f,u));
    if(d==0.f)face=mix(ink,blue,sm(.0f,.35f,u));
    // Rows part down the middle for the title.
    float bandMask=sm(centerBand+.007f*open,centerBand+.055f*open+.00001f,abs(m.y));
    float3 c=mix(base,face,im*mix(1.f,bandMask,sm(.001f,.185f,open))*mix(1.f,sm(-.01f,.14f,u),step(.5f,d)));
    float k=sm(.42f,.86f,u)*(1.f-sm(1.55f,1.858f,u));
    if(k>.0f){
        float2 vp=lp;
        vp.y+=.032f*(1.f-open)*sin(5.f*lp.x+u*4.f);
        vp=rot(vp,roll*.27f);
        vp.x*=1.f+.16f*(1.f-k);
        float fontSz=.174f*(.95f+.05f*k);
        float text=textMask(ty,T_VarSymbols,vp,fontSz,px);
        c=mix(c,ink,text*k);
    }
    return c;
}
inline float3 solo(float2 p,float t,float px,texture2d<float> ic){
    float k=t-10.75f;
    int mode=(k<.244f?0:(k<.494f?1:2));
    float s=k-float(mode)*.25f;
    float3 bg=mode==0?rgb(0xec7142):(mode==1?rgb(0xede9dd):blueBrand(p,t));
    float3 fg=mode==0?rgb(0x361020):(mode==1?rgb(0x140c19):rgb(0xffffff));
    int item=mode==0?IC_Favorites:mode==1?IC_Earphones:IC_Play;
    float size=.646f+.23f*(1.f-outE(.0f,.29f,s,3.3f));
    float thickness=mode==0?150.f+550.f*sm(-.05f,.244f,s):mode==1?650.f-465.f*sm(.0f,.22f,s):180.f+185.f*sm(.025f,.24f,s);
    if(mode==2){
        p.x-=.031f;
        size=mix(.755f,.345f,cu(-.033f,.277f,s));
    }
    float im=iconMask(ic,item,p,size,thickness,px);
    return mix(bg,fg,im);
}
float3 scene(float2 p,float t,float px,float4 rnd,texture2d<float> type,texture2d<float> icons,texture2d<float> logo,texture2d<float> extra){
    if(t<8.742f)return codeStage(p,t,px,type,icons);
    if(t<10.742f)return symbolsWave(p,t,px,rnd,type,icons);
    return solo(p,t,px,icons);
}
