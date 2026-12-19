// Miuix | form the mark.  Real nested dye-glass solids, traced in object space.
// All coordinates are in multiples of the final mark's vertical radius.
struct FinLayer {
    float2 basis;
    float z, height, radius, corner, inner, taper;
};
struct FinRig {
    FinLayer crown, bezel, stone, iris, spacer;
    float light, time, energy;
};
inline float finSq(float x) { return x*x; }
inline float finGate(float a,float b,float x) {return saturate((x-a)/(b-a));}
inline float finEase(float a,float b,float x) {
    float f=finGate(a,b,x);return f*f*(3.-2.*f);
}
inline float finSofter(float a,float b,float x) {
    float f=finGate(a,b,x);return f*f*f*(10.+f*(6.*f-15.));
}
inline float finExpo(float a,float b,float x) {
    float f=1.-finGate(a,b,x);return 1.-f*f*f*f;
}
inline float finGlow(float d,float s) {return 1./(1.+finSq(d/s));}
inline float finStrip(float d,float s) {float x=finSq(d/s);return 1./(1.+x*x);}
inline float2 finCS(float x) {return float2(cos(x),sin(x));}
inline float2 finXY(float2 p,float2 cs) {
    return float2(p.x*cs.x-p.y*cs.y,p.y*cs.x+p.x*cs.y);
}
inline float finSMax(float x,float y,float k) {
    float h=max(0.,k-abs(x-y));return max(x,y)+.25*h*h/k;
}
// Fold rounded hex to its closest face.
inline float2 finFold(float2 p) {
    float2 q=abs(p);float along=dot(q,float2(.5,.8660254));
    return (along>q.x)?float2(along,abs(dot(q,float2(.8660254,-.5)))):q;
}
inline float finHexDist(float2 folded,float r) {
    float2 q=folded-float2(r,r*.577350269);
    return length(max(q,0.))+min(q.x,0.);
}
inline float finLocalDist(float3 p,FinLayer l) {
    float2 f=finFold(finXY(p.xy,l.basis));
    float d=finHexDist(f,l.radius-l.corner)-l.corner;
    if(l.inner>.0){
        float ri=l.inner*.216;
        d=max(d,ri-finHexDist(f,l.inner-ri));
    }
    float z=abs(p.z-l.z)-l.height;
    // A shallow optical curvature keeps long, flat facets alive under the softboxes.
    z+=.022*min(1.,dot(p.xy,p.xy))*l.taper;
    float2 face=float2(d,z);
    float diag=dot(face,float2(.70710678))+.035*l.taper;
    float girdle=dot(float2(max(d,z),min(d,z)),float2(.9238795,.3826834))+.025*l.taper;
    return finSMax(max(d,z),finSMax(diag,girdle,.009*l.taper),.016*l.taper);
}
inline float finDist(float3 p,thread const FinRig &rig,thread int &id) {
    float a=finLocalDist(p,rig.crown);
    float b=finLocalDist(p,rig.bezel);
    float c=finLocalDist(p,rig.stone);
    id=a<b?(a<c?0:2):(b<c?1:2);
    float d=min(a,min(b,c));
    float plates=abs(p.z-(rig.iris.z+rig.spacer.z)*.5)-.5*(rig.iris.z-rig.spacer.z)-.025;
    if(plates<d) {
        float g=finLocalDist(p,rig.iris),h=finLocalDist(p,rig.spacer);
        if(g<d){d=g;id=3;}
        if(h<d){d=h;id=4;}
    }
    return d*.996;
}
inline float3 finNormal(float3 p,FinLayer s,float h) {
    float2 e=float2(h,-h);
    float3 n=e.xyy*finLocalDist(p+e.xyy,s)
            +e.yyx*finLocalDist(p+e.yyx,s)
            +e.yxy*finLocalDist(p+e.yxy,s)
            +e.xxx*finLocalDist(p+e.xxx,s);
    return n*rsqrt(max(dot(n,n),1.e-17));
}
inline float3 finPrism(float u,float w,float shift) {
    return float3(finStrip(u-shift,w),finStrip(u,w),finStrip(u+shift,w));
}
// Black stage illuminated by a circular strip, two long softboxes and a cold edge kicker.
inline float3 finStudio(float3 hit,float3 ray,thread const FinRig &rig,float prism) {
    float t=rig.light;
    float3 r=normalize(ray+hit*.33);
    float2 st=finXY(r.xy,finCS(.41*t-.4));
    float a=r.z;
    float u=.951*st.x+.309*st.y;
    float v=.951*st.y-.309*st.x;
    float rise=.23*sin(t*.8);
    float3 c=float3(.00001,.00016,.00064);
    float3 blue=float3(.009,.079,.91);
    float3 white=float3(.80,.92,1.);
    float3 ice=float3(.29,.66,1.12);
    float3 violet=float3(.72,.29,1.);
    float key=st.y-.54*a+.15+rise;
    float cut=finEase(-.72,-.25,st.x)*finEase(1.03,.87,st.x)*(.24+.76*finEase(-.55,.22,a));
    c+=cut*(finStrip(key,.075)*white*9.1+finGlow(key,.19)*blue*1.2);
    c+=cut*finPrism(key-.12,.0065,.003*prism)*ice*5.;
    float kick=u-.57*a+.43-.36*rise;
    c+=finEase(.23,-.44,v)*(finGlow(kick,.063)*ice*7.4+finPrism(kick+.095,.015,.006*prism)*white*13.);
    float rim=v+.36*u-.2*a+.51;
    c+=finEase(.12,-.01,u)*(finStrip(rim,.13)*blue*4.+finPrism(rim-.11,.012,.003*prism)*white*10.);
    float soft=-st.x+.16*a-.78;
    c+=finGlow(soft,.057)*float3(.12,.16,.65)*.7;
    c+=finStrip(soft+.056,.029)*violet*2.4;
    float arc=r.z+.15*st.y+.035*st.x-.12*rise;
    c+=finPrism(arc,.021,.006*prism)*(finEase(-.91,.83,st.y)*white*2.+ice);
    c+=finStrip(arc+.064,.004)*white*.9;
    c+=finGlow(arc,.14)*blue*.08;
    float shine=abs(.81*v+.24*a-.52*u)-.29;
    c+=finPrism(shine,.009,.004*prism)*white*6.*finEase(.43,.96,-a);
    float back=u+.44*v+.19*a+.55*cos(t*1.37);
    c+=finEase(.46,.92,-a)*(finPrism(back,.025,.009*prism)*white*3.4+finGlow(back,.15)*float3(.075,.18,1.04));
    // Two opposing long strip reflections, staggered in time.
    float crown=dot(hit,float3(.79,.6,.15))-.91*r.x+.58*r.y+.33*r.z+.78*sin(t*1.2);
    float3 strip=finPrism(crown-.13,.019,.006*prism)*white*5. + finPrism(crown,.082,.008*prism)*ice*3.;
    strip+=finPrism(crown+.137,.005,.003*prism)*float3(1.,.52,.34)*2.3;
    c+=strip*finEase(.18,.82,a);
    float side=abs(dot(r,float3(.77,-.5,.24))+.15*sin(t))-.52;
    float curtain=dot(hit,float3(-.52,.35,1.21))+.7*sin(1.4*t);
    c+=finEase(-.09,.25,curtain)*finPrism(side,.014,.007*prism)*float3(.98,.62,.43)*6.;
    return c;
}
inline float finPow5(float x){return x*x*x*x*x;}
inline float3 finGrade(float3 linearLight) {
    float3 s=sqrt(max(linearLight,float3(0.)));
    s=s*(s+.045)/(s+.228)*1.07;
    // Filmic shoulder, retaining HDR for the lens pass.
    return min(s,.73)+.8*(1.-exp(-max(s-.73,.0)*1.25));
}
inline float3 finShade(float3 ro,float3 rd,thread const FinRig &rig,float3 background,float footprint) {
    float3 accum=0.,weight=1.;
    float mn=.000048+footprint*.061;
    float normH=.00024+footprint*.32;
    float3 p=ro;
    int cur=-1; bool inside=false;
    FinLayer s=rig.crown;
    for(int bounce=0;bounce<6;bounce++) {
        float d=0.,step=0.; int id=cur;
        int nsamps=(bounce==0?70:(inside?32:42));
        for(int j=0;j<nsamps;j++) {
            p=ro+rd*d;
            step=inside?-finLocalDist(p,s):finDist(p,rig,id);
            if(step<mn || d>8.)break;
            d+=step;
        }
        if(d>8. || step>mn*2.) {
            if(bounce==0)return background;
            float3 env=finStudio(ro,rd,rig,1.);
            accum+=weight*env*(inside?.057:.38);
            break;
        }
        if(!inside) {
            cur=id;
            s=id==0?rig.crown:(id==1?rig.bezel:(id==2?rig.stone:(id==3?rig.iris:rig.spacer)));
        }
        float3 outward=finNormal(p,s,normH);
        float3 n=inside?-outward:outward;
        float facing=saturate(-dot(n,rd));
        float3 rr=reflect(rd,n);
        float z=(p.z-s.z)/s.height;
        float2 loc=finXY(p.xy,s.basis);
        float2 q=finFold(loc);
        float r=q.x;
        float wave=dot(p,float3(.88,-.46,.12))+.85*sin(rig.light*2.);
        float glint=finGlow(wave,.12)*rig.energy;
        float ridges=finStrip(z+.4,.017)+finStrip(z+.48,.02)+finStrip(z+.63,.087)+finStrip(z-.235,.011);
        if(cur==1)ridges+=finStrip(z,.027)+finStrip(z-.13,.041);
        if(cur>=3)ridges=0.;
        ridges=saturate(ridges);
        float3 absorb=cur==0?float3(7.1,3.16,.84):(cur==1?float3(6.9,5.7,4.9):float3(.87,.72,.32));
        if(inside) {
            float3 trans=exp(-d*absorb);
            float3 body=cur==0?float3(.004,.016,.285):(cur==1?float3(.002,.014,.074):float3(.26,.56,1.04));
            float mult=.10+.38*finGlow(wave,.36)+.24*(.5+.5*loc.y);
            accum+=weight*(1.-trans)*body*mult;
            weight*=trans;
        }
        float eta=cur==0?1.54:(cur==1?1.68:1.43);
        float f0=finSq((eta-1.)/(eta+1.));
        float3 rt=refract(rd,n,inside?eta:1./eta);
        bool tir=dot(rt,rt)<.03;
        float fre=tir?1.:f0+(1.-f0)*finPow5(1.-facing);
        float3 env=finStudio(p,rr,rig,inside?1.:.2);
        float3 tint=cur==0?float3(.45,.67,1.):(cur==1?float3(.25,.36,.61):float3(.7,.91,1.));
        float plate=cur==1?.84:0.;
        float facet=finHexDist(q,s.radius-s.corner)-s.corner;
        float radiusLine=finStrip(facet+.049,.002)+finStrip(facet+.055,.001);
        float engraving=.5+.5*sin((q.x-dot(q,float2(0.,.001)))*753.);
        if(cur==1)plate*=.89+.11*engraving;
        if(cur==3){plate=.93;tint=float3(.61,.76,.95);}
        if(cur==4){plate=.88;tint=float3(.09,.23,.74);}
        if(cur==0)plate+=radiusLine*.24;
        if(cur==2)plate+=radiusLine*.21;
        plate+=ridges*.65;
        plate=min(plate,.93);
        float caustic=finGlow(q.y-.48*r,.031)*finEase(.19,.91,abs(n.z))*.49;
        if(!inside){
            float3 pearl=.83+.17*cos(float3(0.,1.8,4.1)+8.1*facing+z*1.28);
            float3 reflectColor=mix(float3(.94,.96,1.),pearl,.66)*mix(tint,float3(1.),facing*.81);
            float3 mat=fre*reflectColor+(1.-fre)*plate*tint;
            if(cur>=3) {
                float angle=atan2(loc.y,loc.x);
                float brush=.87+.13*cos(angle*512.);
                float3 thinFilm=.73+.27*cos(float3(0.,2.,4.)+17.*facing+3.*angle);
                mat*=mix(float3(.89),thinFilm,.71)*brush;
                accum+=weight*tint*(.042+.12*glint)*brush;
            }
            accum+=weight*env*mat;
            float radius=length(p.xy);
            float propagation=rig.time-37.23-radius*.246;
            float ignition=finEase(-.04,.15,propagation);
            float flash=finStrip(propagation,.046);
            float diamond=finEase(35.70,36.,rig.time)*finEase(36.37,35.95,rig.time)+.24*finGlow(rig.time-36.55,.26);
            if(cur==2)accum+=weight*float3(.82,.93,1.)*(ignition*.70+flash*.89+diamond*.48);
            if(cur==1)accum+=weight*float3(.16,.48,1.24)*(ignition*.074+flash*.39);
            if(cur==0)accum+=weight*float3(.05,.175,.87)*(ignition*(.75-.19*loc.y)+flash*.77);

            accum+=weight*radiusLine*tint*finGlow(wave,.32)*.23;
            // A second caustic catches at the edges of each cut.
            float caust=finGlow(facet+.028,.009)*finGlow(wave,.056);
            accum+=weight*float3(.31,.61,1.71)*caust*1.09;

            accum+=weight*tint*(glint*(1.-abs(n.z))*.14);
            weight*=(1.-fre)*(1.-plate);
        } else {
            float causticGlow=caustic*.034+.07*ridges;
            float3 color=cur==0?float3(.0015,.033,.83):(cur==1?float3(.01,.035,.16):float3(.32,.61,1.02));
            float mottled=finGlow(wave,.23)*.91+.17*sin(4.*p.y+rig.light)+.26;
            accum+=weight*color*(mottled*(cur==2?.54:.074)+causticGlow);
            if(tir) {
                accum+=weight*env*tint*.036;
                weight*=.95;
            } else {
                accum+=weight*env*tint*(fre+plate*.5);
                weight*=(1.-fre)*(1.-plate);
            }
        }
        if(max(weight.x,max(weight.y,weight.z))<.012)break;
        if(tir){
            rd=rr;
            ro=p+n*(mn*3.2);
        } else {
            inside=!inside;
            rd=rt;
            ro=p-n*(mn*3.2);
        }
    }
    return finGrade(accum);
}


inline float3 finFilm(float2 v,float t,float px,float4 rnd,float3 bg) {
    float time=t-34.5;
    float a,el,roll,h,dist,spread,blur;
    float3 target;
    float orientation=1.-finSofter(36.51,37.42,t);
    float split=(1.-finSofter(36.54,37.28,t));
    float zAng=.0;
    // Place each edit halfway between the adjacent 60 Hz shutter intervals.
    if(t<34.99167) {
        float u=finGate(34.5,35.,t);u=mix(u,finEase(0.,1.,u),.356);
        a=-.65-.51*u;el=1.45-.37*u;roll=.31-.19*u;
        h=.49+.075*u;dist=1.23;
        spread=.102;blur=.005;
        target=mix(float3(-.24,-1.03,.18),float3(.69,-.57,.13),u);
    } else if(t<35.49167) {
        float u=finGate(35.,35.5,t);
        float e=finEase(0.,1.,u);
        a=.29+.56*u;el=1.335+.245*u;roll=-.69+.74*u;
        h=.29+.32*e;dist=1.23;
        spread=.12+.28*e;blur=.0084;
        target=float3(.857-.17*u,.31+.21*u,spread-.136-.26*spread);
    } else if(t<35.99167) {
        float u=finGate(35.5,36.,t);
        a=2.25-.8*u;el=.69-.43*u;roll=.57-1.30*u;
        h=.87+.62*u;dist=2.5;
        spread=.313;blur=.012;
        target=float3(-.25+.25*u,-.06*u,-.025-.32*u);
        zAng=.19+.54*u;
    } else {
        float u=finGate(36.,37.5,t);
        float e=finExpo(36.,36.68,t);
        a=1.570796+1.34*orientation-.66*(1.-e);
        el=1.43*orientation-.09*(1.-e);
        roll=.6*(1.-e)+.18*orientation-.55*finSq(sin(PI*u));
        h=mix(1.83,2.51,e)+.07*finEase(36.68,37.53,t);
        dist=5.67;
        spread=.724*split;blur=.001;
        target=float3(0.,0.,.015+.08*(1.-e));
        zAng=1.26*orientation-.93*(1.-e);
    }
    FinRig f;
    f.time=t;
    float alignment=t<35.99167?1.:finEase(.22,.66,spread);
    f.crown=FinLayer{finCS(zAng),spread,.114,.892,.194,.543,.89};
    f.iris=FinLayer{finCS(zAng),spread*.76-.145,.017,.831,.171,.629,.129};
    f.spacer=FinLayer{finCS(zAng),spread*.56-.203,.019,.869,.182,.631,.16};
    f.bezel=FinLayer{finCS(zAng*(1.-2.51*alignment)),-.065-spread*.37,.092,.535,.111,.369,.60};
    f.stone=FinLayer{finCS(zAng*(1.+1.74*alignment)),-.116-spread,.081,.36,.084,0.,.7};
    f.light=1.12+time*1.75+.6*sin(2.*time)-.57*finEase(36.45,37.01,t);
    f.energy=.47+finGlow(time-.85,.2)+finGlow(time-1.68,.13)+finGlow(time-3.06,.25);
    float2 ang=finCS(a);
    float3 dir=float3(ang*sin(el),cos(el));
    float3 right=float3(ang.y,-ang.x,0.);
    float3 down=float3(ang*cos(el),-sin(el));
    float2 q=rot(v,roll);
    float2 lens=sqrt(rnd.x)*finCS(TAU*rnd.y)*blur;
    float3 ro=target+dir*dist+right*lens.x+down*lens.y;
    float3 rd=normalize(-dir*dist+right*(q.x*h-lens.x)+down*(q.y*h-lens.y));
    return finShade(ro,rd,f,bg,h*px);
}
inline float3 finLanding(float2 p,float t,float px,texture2d<float> logo,texture2d<float> type) {
    float land=finSofter(37.44,38.04,t);
    float y=-.183*land;
    float size=mix(.778,.205,land);
    float2 ip=p-float2(0.,y);
    float afterglow=finExpo(37.73,41.7,t);
    float3 bg=float3(.008,.011,.02)+float3(.009,.022,.056)*exp(-dot(p,p)*5.4)
        +float3(.018,.083,.18)*mix(1.17,.93,afterglow)*exp(-dot(ip,ip)*mix(27.,49.,afterglow));
    float2 st=ip/size+.5;
    float4 im=logo.sample(filmSmpl,st);
    float coverage=(all(st>=0.)&&all(st<=1.))?im.a:0.;
    float3 c=mix(bg,im.rgb,coverage);
    float letterT=t-.093*finEase(-.192,.185,p.x);
    float reveal=finExpo(38.01,38.58,letterT);
    float w=.134;
    float2 mp=p-float2(0.,.029+.061*(1.-reveal));
    float word=textMask(type,T_Miuix,mp,w,px);
    c=mix(c,float3(.985,.987,1.),word*finEase(38.,38.31,letterT));
    float url=finExpo(38.13,38.78,t);
    float repo=textMask(type,T_Repo,p-float2(0.,.175+.037*(1.-url)),.04785,px);
    c=mix(c,float3(.86,.91,.99),repo*finEase(38.13,38.57,t));
    float license=finExpo(38.29,38.84,t);
    float small=textMask(type,T_License,p-float2(0.,.252+.024*(1.-license)),.020,px);
    c=mix(c,float3(.55,.67,.86),small*finEase(38.25,38.82,t));
    return c;
}
float3 scene(float2 p, float t, float px, float4 rnd, texture2d<float> type, texture2d<float> icons, texture2d<float> logo, texture2d<float> extra) {
    if(t>=38.025)return finLanding(p,t,px,logo,type);
    float land=finSofter(37.44,38.04,t);
    float2 v=p-float2(0.,-.183*land);
    float scale=mix(.778,.205,land)/.778;
    float burst=finGlow(t-37.49,.092);
    float3 bg=float3(.003,.005,.012)+float3(.008,.034,.087)*exp(-dot(v,v)*4.);
    bg+=float3(.009,.074,.22)*burst*exp(-dot(v,v)*3.);
    float3 c=finFilm(v/scale,t,px/scale,rnd,bg);
    if(t>37.6){
        float phase=t-.027*(v.x-v.y)/scale;
        c=mix(c,finLanding(p,t,px,logo,type),finEase(37.65,37.983,phase));
    }
    c*=finEase(34.49,34.64,t)*(.61+.39*finEase(34.59,34.96,t));
    c+=float3(.17,.38,.87)*burst*burst*.33*exp(-dot(v,v)*3.9);
    return c;
}

// Keep the second moment of scene radiance in the alpha component.
// The bilateral weights shrink as the estimator converges, so lettering and
// sharp caustics are preserved and only the out-of-focus regions are averaged.
#define MIUIX_LENS_SAVE finMoment
#define MIUIX_LENS_FILTER finClean
inline void finMoment(texture2d<float,access::read_write> out,uint2 xy,float3 c,uint idx,uint count,float t) {
    float3 radiance=c*c;
    float4 prev=idx>0?out.read(xy):float4(0.);
    float moment=t<37.98?dot(radiance,radiance):0.;
    out.write(prev+float4(radiance,moment)/float(count),xy);
}
inline float finVariance(float4 sample,float norm) {
    return max(0.,(sample.a-dot(sample.rgb,sample.rgb)*1.002)*norm);
}
inline float3 finClean(texture2d<float,access::read> src,uint2 xy,float3 c,uint count,float t) {
    if(t>=37.98||count<3)return c;
    float scale=1./float(count-1);
    float centerVar=finVariance(src.read(xy),scale);
    if(t>=35.99167&&centerVar<.00000005)return c;
    float3 total=c;
    float ws=1.;
    float blur=t<35.99167?.190:.64;
    int r=t<35.99167?3:2;
    int2 high=int2(src.get_width()-1,src.get_height()-1);
    for(int j=-r;j<=r;j++)for(int i=-r;i<=r;i++) {
        if(i==0&&j==0)continue;
        int2 ij=clamp(int2(xy)+int2(i,j),int2(0),high);
        float4 v=src.read(uint2(ij));
        float var=centerVar+finVariance(v,scale);
        float3 diff=v.rgb-c;
        float d2=dot(diff,diff);
        float k=(t<35.99167?7.8:3.25)*var+1.e-8;
        float w=k/(k+d2);
        w=w*w*exp2(-blur*float(i*i+j*j));
        total+=v.rgb*w;
        ws+=w;
    }
    return total/ws;
}
