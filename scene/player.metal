/*STAGE*/
#define GLASS_NO_SCENE
/*GLASS*/
constant float4 albums[]={T_Blue,T_Ember,T_Verd,T_Lilac};
inline float3 albumCover(float2 uv,int i,texture2d<float> ex){
    return ex.sample(filmSmpl,(float2(8+1416*i,8)+clamp(uv,.0006f,.9994f)*1400.f)/float2(ex.get_width(),ex.get_height())).rgb;
}
inline float3 albumColor(int mode){return rgb(mode==0?0x1658fc:mode==1?0xff642e:mode==2?0x008758:0xbd91ff);}
inline float3 fieldColor(int mode){return rgb(mode==0?0xe8efff:mode==1?0x260b09:mode==2?0xe5f9e7:0x1c0d2c);}
inline float3 LPDisk(float2 p,float t,float3 bg,int mode,float px,float k){
    float r=length(p);
    float3 color=albumColor(mode);
    float a=atan2(p.y,p.x)+t*.045f;
    float gloss=pow(abs(cos(a*2.f+.5f*sin(t*3.15f))),8.f);
    float edge=pow(abs(cos(a*2.f+.228f+.5f*sin(t*3.15f))),54.f);
    float grooves=sin(r*1118.f)*.035f+sin(r*814.f)*.029f+sin(r*104.f)*.017f;
    float3 c=rgb(0x0c0d13)+color*(.054f+.125f*gloss)+float3(.45,.46,.49)*(.72f*gloss+edge*.28f)+grooves;
    c+=rgb(0xe0ebff)*peak(r,.991f,.005f)*(.05f+gloss*.76f);
    c+=float3(.15f)*peak(r,.964f,.002f);
    c*=.57f+.43f*sm(.85f,1.f,r);
    c*=.19f+.81f*sm(.42f,.80f,r);
    float shadow=exp(-max(0.f,(length(p-float2(0,.078f))-1.f))*16.f)*.24f;
    return mix(bg*(1.f-shadow*k),c,aa(r-1.f,px)*k);
}
inline float3 discAndSleeve(float3 c,float2 p,float t,float px,float k,texture2d<float> ex){
    float2 mid=float2(-.437f,.009f);
    float n=t-21.5f;
    int mode=clamp(int(floor(n+.5f)),1,3);
    float s=n-float(mode);
    float angle=cu(-.151f,.151f,s)*PI;
    int track=s>=0.f?mode:mode-1;
    float2 center=mid-float2((1.f-k)*1.29f,0.f);
    float jump=peak(s,.0f,.175f);
    float2 vinyl=center+float2(.087f+.015f*sin(t*3.f),.0f);
    float r=.404f-.034f*jump;
    c=LPDisk((p-vinyl)/r,t,c,track,px/r,k);
    float2 uv=p-center;
    float tilt=mix(-.26f,-.068f,k)+.069f*sin(n*2.f-.3f)+.272f*jump;
    uv=rot(uv,-tilt);
    float yaw=.186f*sin(n*3.2f)*(1.f-jump)+angle;
    float rx=max(.009f,abs(cos(yaw)));
    float zscale=1.f/(1.f-uv.x*sin(yaw)*sign(cos(yaw))*.56f);
    uv*=zscale;
    float h=(.304f+.009f*sin(n*4.1f))*(1.f+.123f*jump);
    float2 m=uv;m.x/=rx;
    float d=superbox(m,float2(h),.067f,2.38f);
    float lip=sdBox(uv,float2(h*rx+.007f,h),.014f);
    float shadow=sdBox(uv-float2(.038f,.063f),float2(h*rx,h),.06f);
    c*=1.f-.39f*exp(-max(shadow,0.f)*17.f)*k;
    c=mix(c,mix(albumColor(track),float3(.38f),.54f),aa(lip,px)*sm(.44f,.04f,rx));
    float3 pic=albumCover(.5f*m/h+.5f,track,ex);
    pic+=rgb(0xf9fdff)*peak(d,-.00067f,.00095f)*.22f*sm(.31f,-.233f,m.y);
    pic+=rgb(0xf3f9ff)*peak(m.x-.3f*m.y,.71f*sin(yaw+.69f),.127f)*.135f;
    pic*=.77f+.23f*rx;
    return mix(c,pic,aa(d,px*(.72f+.28f/rx)));
}
inline float3 theme(float2 p,float t,float px,int mode,float spread,float2 ctrl,texture2d<float> ty,texture2d<float> ic){
    float3 accent=albumColor(mode),bg=fieldColor(mode);
    bool dark=mode==1||mode==3;
    float3 ink=dark?rgb(0xfffaf6):rgb(0x0f121c);
    float3 sub=mix(ink,bg,.31f);
    float3 c=bg;
    float b=dot(p,float2(.47f,-.70f));
    c+=accent*exp(-sq((b+.4f)/.45f))*(dark?.15f:.03f);
    c+=accent*peak(p.y-.47f*p.x,.58f+.16f*sin(3.f*t),.29f)*(dark?.27f:.036f);
    c-=float3(.026f)*dot(p,p);
    float2 u=p-float2(.418f,0.f);
    float enter=1.f-spread;
    u.x-=.67f*enter;
    float val=t-21.5f;
    float trs=peak(val,round(val),.123f)*sm(.0f,.38f,val);
    float2 a=u+float2(.294f,.313f);
    float smTitle=insetTxt(ty,T_Dynamic,a,.037f,px);
    for(int i=0;i<6;i++){float v=float(i);float nh=.007f+.016f*(.5f+.5f*sin(v*1.77f+t*17.7f))+.006f*sin(t*12.f+v*2.1f);smTitle+=aa(sdBox(a-float2(.525f+.0137f*v,0),float2(.0038f,nh),.00375f),px);}
    c=mix(c,accent,smTitle*spread);
    float4 song=albums[mode];
    float width=txtW(song,.094f);
    float h=.094f*min(1.f,.621f/width);
    float title=insetTxt(ty,song,a-float2(-.004f,.150f+.032f*trs),h,px);
    float by=insetTxt(ty,T_Single,a-float2(0,.247f+.02f*trs),.037f,px);
    c=mix(c,ink,title*spread);c=mix(c,sub,by*spread);
    // A 28dp Miuix progress track
    float y=.058f,l=.304f,th=.0186f;
    float rate=t/42.f;
    float stem=l*2.f*rate-l;
    float2 q=u-float2(0,y);
    float bar=aa(sdBox(q,float2(l,th),th),px);
    float fill=aa(sdBox(q+float2((l-stem)*.5f,0),float2((stem+l)*.5f,th),th),px);
    c=mix(c,mix(ink,bg,.87f),bar*spread);
    c=mix(c,accent,fill*spread);
    c=mix(c,float3(1.f),aa(length(q-float2(stem-th,0))-.01345f,px)*spread);
    float times=textMask(ty,T_Run,q-float2(l-.028f,.052f),.0213f,px);
    int sec=int(floor(t));
    float2 va=q-float2(-l+.025f,.052f);
    times+=textMask(ty,figures[0],va+float2(.019f,0),.0202f,px);
    times+=aa(length(float2(va.x+.0067f,abs(va.y)-.00397f))-.00147f,px);
    times+=textMask(ty,figures[sec/10],va-float2(.0062f,0),.0202f,px);
    times+=textMask(ty,figures[sec%10],va-float2(.0228f,0),.0202f,px);
    c=mix(c,sub,saturate(times)*spread);
    for(int i=0;i<5;i++){
        int ids[]={IC_Earphones,IC_JumpNext,IC_Pause,IC_JumpPrevious,IC_Favorites};
        float j=float(i-2);
        float2 pp=p-ctrl-float2(j*mix(.214f,.138f,spread),0);
        float z=1.f+.115f*peak(val,round(val),.087f);
        if(i==2){
            float rad=mix(.083f,.065f,spread)*z;
            c=mix(c,accent,aa(length(pp)-rad,px));
        }
        float size=mix(.082f,(i==2?.059f:.052f),spread);
        float mm=iconMask(ic,ids[i],pp,size,i==2?583.f:385.f,px);
        c=mix(c,i==2?(dark?bg:float3(1)):ink,mm);
    }
    return c;
}
float3 scene(float2 p,float t,float px,float4 rnd,texture2d<float> type,texture2d<float> icons,texture2d<float> logo,texture2d<float> extra){
    float u=t-21.5f;
    float v=cu(.008f,.604f,u);
    float intro=sm(.0f,.449f,u);
    float k=spr(u-.064f,11.27f,.78f);
    float dive=cu(3.68f,4.176f,u);
    float zoom=exp2(dive*4.89f);
    float2 ctr=float2(.418f+.608f*t/42.f-.304f-.0186f,.058f);
    float2 q=(p/zoom)+ctr*sm(3.605f,4.f,u);px/=zoom;
    int nm=clamp(int(floor(u+.5f)),1,3);
    float tick=u-float(nm);
    float wipe=1.978f*sm(-.083f,.144f,tick);
    float rr=length((q-float2(-.422f,.025f))*float2(1,.85f));
    int mode=rr<wipe?nm:nm-1;
    float2 vc=float2(.418f,.254f)*v;
    float3 c=theme(q,t,px,mode,v,vc,type,icons);
    c+=albumColor(nm)*peak(rr,wipe,.060f)*.126f;
    if(u<.454f){
        float3 g=glassScene(p-vc,21.5f,px,rnd,type,icons,logo,extra);
        c=mix(g,c,intro);
    }
    c=discAndSleeve(c,q,t,px,k,extra);
    return c;
}
