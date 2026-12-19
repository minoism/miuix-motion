// Miuix Glass  |  optical bench
inline float ghSq(float x){return x*x;}
inline float ghG(float x){return exp(-x*x);}
inline float ghRise(float a,float b,float t){float x=saturate((t-a)/(b-a));return x*x*x*(x*(x*6.-15.)+10.);}
inline float ghSnap(float a,float b,float t){float x=saturate((t-a)/(b-a));return 1.-(1.-x)*(1.-x)*(1.-x)*(1.+3.*x);}
inline float ghKick(float x){return x>0.?exp(-x*7.6)*sin(17.*x):0.;}

inline float ghMacro(float t){return ghRise(17.92,18.704,t)-ghSnap(18.94,19.73,t);}
inline float ghDrift(float t){return ghRise(18.949,19.625,t)-ghRise(19.58,21.35,t);}
constant float3 GH_INK  = float3(.011,.013,.021);
constant float3 GH_BONE = float3(.974,.973,.962);

// Sandblasted wall and streaks of spectral light from a moving overhead projector.
inline float3 glassSky(float2 p,float t,float px){
    float intro=1.-ghRise(15.86,16.92,t);
    float second=ghRise(17.36,18.44,t);
    float beat=ghRise(18.94,19.70,t);
    float settle=ghRise(19.51,21.54,t);
    float u=p.x*.568+p.y*.825;
    float v=p.y*.568-p.x*.825;
    float macro=ghMacro(t);
    float k=(u-.143*v*v+.087*v)*(1.+.835*macro);
    k+=(.182-.331*ghRise(18.187,18.955,t))*macro;
    float floorRay=exp(-ghSq((u-.19)*1.71));
    float3 c=GH_BONE-.042*dot(p,p)-.034*floorRay*float3(1.03,.78,.37);
    c+=float3(.06,.062,.073)*ghG((k+.31)*4.);
    float l=k+.342-.28*intro-.256*second-.405*beat+.69*settle;

    float3 blues=mix(float3(.017,.026,.201),float3(.023,.196,1.032),smoothstep(-.34,-.013,l));
    blues=mix(blues,float3(.151,.13,.976),.57*ghG((l+.092)/.047));
    blues+=float3(.156,.515,.389)*ghG((l-.047)/.069);
    float3 pr=mix(c,blues,(1.-smoothstep(-.060,.151,l))*smoothstep(-.62,-.305,l));
    pr+=float3(.011,.187,.441)*ghG((l+.222)/.069);
    pr=mix(pr,float3(.718,.093,.95),.36*ghG((l+.377)/.083));
    float line=l-.052-.042*v;
    float weight=.52+.45*ghG((v+.29)*1.04);
    pr+=weight*float3(.537,.542,.481)*ghG(line/.026);
    pr+=weight*float3(.541,.439,.42)*ghG((line+.014)/.0068);
    pr=mix(pr,float3(1.139,.457,.216),weight*.81*ghG((line-.052)/.059));
    pr=mix(pr,float3(1.042,.181,.458),.22*ghG((line-.09)/.032));
    pr+=float3(.125,.127,.124)*ghG((l-.195)/.073);
    float incidence=ghG((l+.342+v*.049)*24.);
    pr+=float3(.139,.107,.318)*incidence;
    float teeth=cos((l+.046*v)*140.+v*v*5.);
    pr+=.018*teeth*float3(.62,.8,1.)*ghG((l+.216)*3.6);
    c=mix(c,pr,saturate(intro+second));
    return max(c,0.);
}

// Graphic on the back plane of the installation.
inline float ghType(float2 p,float t,float px, texture2d<float> type){
    float z=1.-ghSnap(15.78,16.83,t);
    float out=ghRise(17.58,18.53,t);
    float h=(1.478*T_MGlass.w/T_MGlass.z)*(1.+3.68*z+.058*(1.-smoothstep(16.35,17.65,t)))*(1.-out*.831);
    float2 q=p+float2(1.71*z,.037*z)-float2(.164,-.058)*ghRise(17.83,18.18,t);
    q=rot(q,.136*z);
    float stroke=textSDF(type,T_MGlass,q,h);
    float blur=.002*smoothstep(17.81,18.02,t)+.083*ghRise(17.939,18.343,t);
    return aa(stroke,min(.064*h,max(px,blur)))*(1.-ghRise(17.94,18.189,t));
}
inline float3 ghPlate(float2 p,float t,float px,texture2d<float> type){
    float3 bg=glassSky(p,t,px);
    if(t>18.19)return bg;
    float k=ghType(p,t,px,type);
    return mix(bg,GH_INK,k);
}

// Black flags, luminous strip boxes and colored cards in the studio.
inline float3 ghStudio(float3 rd,float2 p,float t){
    float a=rd.x*.77+rd.y*.56+.18*p.y+.092*sin((t-15.7)*.75);
    float b=rd.y*.91-rd.x*.38+.17*p.x;
    float z=rd.z;
    float3 env=float3(.067,.077,.119);
    env+=float3(.51,.69,1.02)*ghG((a-.34)*4.18);
    env+=float3(1.46,1.42,1.37)*ghG((b+.37)*12.6);
    env+=float3(1.48,1.49,1.52)*ghG((a+.401)*39.);
    env+=float3(.112,.261,1.24)*ghG((b-.765)*9.6);
    env+=float3(1.3,.492,.201)*ghG((a-.78)*21.0);
    env+=float3(.236,.345,.496)*ghG(z*6.);
    return env;
}

// A cylindrical optical array. Front and rear interfaces are solved analytically
// for three wavelengths and an internal reflection before the light hits the type.
inline float3 ghFlutes(float2 p,float t,float px,float4 rnd,texture2d<float> type){
    float td=t-15.75;
    float draw=ghRise(15.69,17.215,t);
    float push=ghSnap(15.72,16.95,t);
    float angle=-.63+.767*push;
    float stride=.348-.265*push;
    float left=-1.316+2.418*draw;
    float2 q=rot(p,angle);
    float cid=(q.x-left)/stride;
    float i=floor(cid);
    if(i<0.)return ghPlate(p,t,px,type);
    float x=fract(cid)*2.-1.;
    float width=.499*stride;
    float b=.54+.106*sin(i*.637+.35*td);
    float d=sqrt(max(0.,1.-x*x));
    float3 n=normalize(float3(x,0.,d/b));
    float3 eye=normalize(float3(.042,.063*q.y,-1.));
    float3 spec=ghStudio(reflect(eye,n),p,t);
    float iris=ghG((q.y-.14*i+.41+td*.57)*5.);
    spec+=float3(.319,.347,.447)*iris;
    float3 c=0.;
    float2 at=float2(x,d);
    float gap=width*(1.48+.31*sin(i*.426+td*.66));
    float aberr=1.+.16*cos(i);
    float rim=smoothstep(.73,.998,abs(x));
    float focus=.0011+.003*rim+.021*ghSq(.77*q.x+.4*q.y-.12)*(1.-push);
    float2 diffusion=(rnd.xy+rnd.zw-1.)*focus;
    for(int j=0;j<3;j++){
        float ior=1.502+.063*(float(j-1)+.841*(rnd.w-.5))*aberr;
        float3 inside=refract(eye,n,1./ior);
        float2 r=inside.xz/float2(1.,b);
        float path=-2.*dot(at,r)/dot(r,r);
        float2 exitAt=at+path*r;
        float3 rear=-normalize(float3(exitAt.x,0.,exitAt.y/b));
        float3 back=refract(inside,rear,ior);
        float3 ir=reflect(inside,rear);
        float f=pow(1.-saturate(-dot(inside,rear)),4.);
        bool tir=dot(back,back)<.01;
        if(tir)back=ir;
        float2 u=q+width*path*inside.xy;
        float slope=max(-back.z,.136);
        u+=gap*back.xy/slope;
        float2 lookup=rot(u,-angle)+diffusion;
        float v=ghPlate(lookup,t,px*(1.+rim*5.),type)[j];
        float e=ghStudio(ir,lookup,t)[j];
        float trans=mix(v,e,saturate(.053+f+(tir?.68:0.)));
        float reflectance=.057+.765*pow(1.-d,3.4);
        c[j]=mix(trans,spec[j],reflectance);
    }
    float shine=ghG((x-.968)*112.)+ghG((x+.938)*57.);
    c+=shine*float3(.77,.797,.895)*(.28+.56*ghG(q.y*1.66));
    c*=1.-.18*ghG((abs(x)-.996)*75.);
    c+=float3(1.12,1.23,1.39)*ghG((abs(x)-.966)*71.)*iris*(1.-push);
    return c;
}

// Hero slab. The outline, bevel and pressure wave are the same implicit surface
// for all entry, exit, reflection and shadow calculations.
struct GHLens{
   float2 c,s;
   float depth,bevel,radius,roll,yaw,tip,wave,grow,press,title;
   float key,velocity,crest;
};
inline GHLens ghLens(float t){
    GHLens g;
    float slide=ghRise(17.15,18.037,t);
    float hit=ghRise(17.838,18.615,t);
    float settle=ghSnap(17.57,18.77,t);
    float f=ghKick(t-18.49);
    float clicks=ghRise(18.776,18.993,t)-ghSnap(18.992,19.26,t);
    float body=ghSnap(19.0,19.798,t);
    float spring=ghKick(t-19.477);
    float orbit=ghMacro(t), tail=ghDrift(t);
    g.grow=body;
    g.press=clicks;
    g.title=1.-settle;
    g.c=float2(-1.77+2.035*slide-.265*hit+.047*f,
               .236*(1.-slide)-.086*(slide-hit)-.018*f+.011*spring);
    g.roll=-.416+.604*slide-.188*hit+.054*f-.036*spring;
    g.yaw=-.86+1.53*slide-.67*hit+.121*f+.31*spring;
    g.tip=.29-.65*slide+.36*hit+.036*f+.213*spring;
    g.roll+=-.174*orbit+.067*tail;
    g.yaw+=-.532*orbit+.179*tail;
    g.tip+=.319*orbit+.278*tail;
    g.c+=float2(-.021,.007)*orbit;
    float h=.193+.314*(1.-settle)-.024*clicks+.017*f;
    g.s=float2(mix(h,.56,body)+.052*spring,mix(h,.112,body)-.019*spring);
    g.depth=g.s.y*(.239+.059*settle-.027*body+.019*orbit);
    g.bevel=g.depth*(.925-.144*orbit);
    g.radius=g.s.y*(.618+.382*body);
    g.wave=ghRise(19.092,19.283,t)*(1.-ghRise(19.432,19.762,t));
    g.crest=.067+.369*ghRise(19.083,19.59,t);
    float fwd=ghRise(19.475,20.139,t);
    float rev=ghRise(20.325,21.126,t);
    g.key=.428*(fwd-rev)+.018*ghKick(t-20.06)-.014*ghKick(t-21.);
    g.velocity=sin(fwd*PI)+sin(rev*PI);
    return g;
}
inline float3 ghLocal(float3 p,GHLens g){
    p.xy=rot(p.xy,-g.roll);
    p.xz=rot(p.xz,g.yaw);
    p.yz=rot(p.yz,g.tip);
    return p;
}
inline float3 ghWorld(float3 p,GHLens g){
    p.yz=rot(p.yz,-g.tip);
    p.xz=rot(p.xz,-g.yaw);
    p.xy=rot(p.xy,g.roll);
    return p;
}
// Squircle corners travel continuously into the sides, flattening to a capsule.
inline float ghPlan(float2 p,GHLens g) {
    float2 b=g.s;
    float2 q=abs(p)-b+g.radius;
    float2 r=max(q,0.);
    float d=length(r);
    float polar=(r.x*r.y)/(dot(r,r)+1.e-8);
    d*=1.-.247*(1.-g.grow)*polar*polar;
    d+=min(0.,max(q.x,q.y))-g.radius;
    if(g.wave>.001){
        float z=(abs(p.x)-g.crest)*12.5;
        d-=g.wave*(.017*ghG(z)-.010*ghG(z+1.74));
    }
    return d;
}
inline float ghShape(float3 p,GHLens g){
    float d=ghPlan(p.xy,g);
    float b=g.bevel;
    float2 u=p.xy/g.s;
    float dome=g.depth*mix(.316,.164,g.grow)*(1.-min(1.,dot(u,u)*.67));
    float2 q=float2(d,abs(p.z)-g.depth-dome)+b;
    return length(max(q,0.))+min(max(q.x,q.y),0.)-b;
}
// Analytic surface derivatives keep refracted edges stable in macro shots.
inline float3 ghNormal(float3 p,GHLens g){
    float2 a=abs(p.xy)-g.s+g.radius;
    float2 r=max(a,0.);
    float norm2=dot(r,r)+1.e-8;
    float dir=r.x*r.y/norm2;
    float k=.247*(1.-g.grow);
    float len=sqrt(norm2);
    float d=len*(1.-k*dir*dir)+min(0.,max(a.x,a.y))-g.radius;
    float2 grad;
    if(max(a.x,a.y)<=0.){
        grad=a.x>a.y?float2(1.,0.):float2(0.,1.);
    }else{
        grad=(r*(1.-k*dir*dir)-2.*k*dir*(r.yx-2.*dir*r))/len;
    }
    if(g.wave>.001){
        float z=(abs(p.x)-g.crest)*12.5;
        float forward=.017*ghG(z), trail=.010*ghG(z+1.74);
        d-=g.wave*(forward-trail);
        grad.x+=25.*g.wave*(forward*z-trail*(z+1.74));
    }
    grad*=sign(p.xy);
    float2 u=p.xy/g.s;
    float dome=g.depth*mix(.316,.164,g.grow);
    float curvature=dot(u,u)*.67;
    float2 slope=curvature<1.?1.34*dome*u/g.s:float2(0.);
    float2 f=float2(d,abs(p.z)-g.depth-dome*(1.-min(1.,curvature)))+g.bevel;
    float2 weights=max(f,0.);
    if(max(f.x,f.y)<=0.) weights=f.x>f.y?float2(1.,0.):float2(0.,1.);
    return normalize(float3(weights.x*grad+weights.y*slope,weights.y*sign(p.z)));
}
inline float ghInner(float3 q,float3 d,GHLens g){
    float s=.28*g.depth;
    for(int k=0;k<12;k++){
        float f=ghShape(q+d*s,g);
        s-=f;
        if(abs(f)<.000035)break;
    }
    return s;
}
inline float3 ghShadow(float2 p, float3 back, GHLens g, float t){
    float2 pt=rot(p-g.c,-g.roll);
    float2 tilt=float2(sin(g.yaw),sin(g.tip));
    float2 zoom=max(float2(.51),float2(cos(g.yaw),cos(g.tip)));
    float2 shadowPos=(pt-float2(-.003,.044)+tilt*.011)/zoom;
    float d=ghPlan(shadowPos,g);
    float v=exp(-max(d,0.)*14.);
    float h=ghPlan(shadowPos+float2(.005,.027),g);
    float ao=exp(-max(h,0.)*63.);
    float3 c=back*(1.-float3(.194,.153,.128)*v-.154*ao);
    float dir=pt.x*.77+pt.y*.43;
    float cool=ghG((dir+.21)*5.1);
    float warm=ghG((dir-.21)*5.46);
    float rim=exp(-abs(d-.019)*58.);
    c+=float3(.043,.153,.329)*cool*ghG((h-.042)*41.);
    c+=float3(.239,.101,.051)*warm*ghG((h-.021)*55.);
    c+=(.079+.108*warm+.05*cool)*rim;
    c+=.195*ghG((d+.004)*78.)*ghG((dir-.062)*4.12)*float3(1.07,.96,.82);
    float fringe=ghG((h-.032)*34.)*ghG((pt.y-.108)*16.);
    float sweep=ghG((pt.x-.42*sin((t-18.61)*2.7))*10.);
    c+=fringe*sweep*float3(.49,.495,.53);
    c+=fringe*.11*float3(.108,.352,.838);
    return c;
}
inline float3 ghCrystal(float3 q,float3 d,float2 p,GHLens g,float t,float px,float4 rnd,texture2d<float> type){
    float3 normal=ghNormal(q,g);
    float facing=saturate(-dot(d,normal));
    float3 reflected=ghWorld(reflect(d,normal),g);
    float3 spec=ghStudio(reflected,p,t);
    float3 c=0.;
    float scale=g.s.y/.18;
    float edge=1.-smoothstep(.43,.975,facing);
    float2 rough=(rnd.xy+rnd.zw-1.)*(.00073+.0024*(1.-g.title)+.0006*edge)*min(1.,scale);
    float depth=.321+.332*g.title+.052*ghMacro(t);
    float2 key=q.xy-float2(g.key,0.);
    float bulge=ghG(length(key)*10.9)*g.grow;
    float rr=length(q.xy);
    float amp=ghRise(18.986,19.041,t)*(1.-ghRise(19.272,19.533,t));
    float phase=(rr-.867*(t-18.99))*29.1;
    float ripple=amp*ghG(phase*.65);
    float2 displacement=.051*(sin(phase)*ripple)*q.xy/max(rr,.023)-key*.87*bulge;
    float fresnel=.038+.912*pow(1.-facing,4.74);

    for(int j=0;j<3;j++){
        float ior=1.491+.056*(float(j-1)+.314*(rnd.w-.5));
        float3 inside=refract(d,normal,1./ior);
        float path=ghInner(q,inside,g);
        float3 q2=q+inside*path;
        float3 n2=-ghNormal(q2,g);
        float3 out=refract(inside,n2,ior);
        float3 bounce=reflect(inside,n2);
        float fr=pow(saturate(1.+dot(n2,inside)),4.);
        float ir=ghStudio(ghWorld(bounce,g),p,t)[j];
        bool tir=dot(out,out)<.001;
        if(tir){
            float dist=ghInner(q2,bounce,g);
            q2+=dist*bounce;
            path+=dist;
            n2=-ghNormal(q2,g);
            out=refract(bounce,n2,ior);
            fr=.28;
        }
        float3 lens=ghWorld(q2,g);
        float3 ray=ghWorld(out,g);
        float floorDist=(depth+lens.z)/max(.135,-ray.z);
        float2 u=lens.xy+g.c+ray.xy*floorDist;
        u+=displacement;
        float view=smoothstep(.09,.349,-ray.z);
        float env=ghStudio(ray,u,t)[j];
        float projected=ghPlate(u+rough,t,px*(1.+edge*4.5),type)[j];
        float through=mix(env,projected,view);
        through=mix(through,ir,.038+.73*fr);
        float density=float3(.075,.04,.013)[j]*path/(g.depth*2.);
        c[j]=through*exp(-density);
    }
    float bevel=saturate(1.+ghPlan(q.xy,g)/g.bevel);
    float dark=ghG((bevel-.849)*7.47);
    float3 base=mix(c,spec,fresnel);
    float arc=dot(reflected,float3(.43,.71,.28));
    c=mix(base,base*float3(.318,.437,.602),dark*(.762+.22*sin(arc*4.18)));
    c+=float3(.692,.79,.91)*ghG((bevel-.708)*17.56)*(.479+.4*sin(arc*4.718));
    c+=float3(.617,.692,.759)*ghG((bevel-.937)*49.)*saturate(.68-arc*.84);
    c+=float3(.091,.193,.31)*ghG((bevel-.524)*8.03);
    c=mix(c,float3(.919,.963,.991),(.125+.162*g.grow)*smoothstep(18.032,18.511,t)*(1.-bevel));
    float top=ghG((reflected.x*.512+reflected.y*.856-.22*sin(t*3.44)+.781)*26.);
    float bottom=ghG((reflected.y*.68-reflected.x*.737-.63)*32.);
    float band=ghG((reflected.x*.681+reflected.y*.711+.866)*16.);
    float gleam=(.066+.565*edge);
    c+=gleam*(top*1.32+bottom*.844+band*.5);
    c+=.218*ghG((facing-.212)*31.);
    float surface=ghG((dot(q.xy,float2(.71,-.52))-sin((t-18.53)*3.51)*.43)*12.);
    c+=surface*(.114+.23*bevel)*float3(.803,.918,1.);
    float sh=ghG((p.x*.7+p.y*.64+.81-1.64*fract((t-17.1)*.472)) *12.);
    c+=sh*.099*float3(.813,.908,1.);
    c+=float3(.035,.05,.068)*(.53+.47*reflected.y);
    c+=float3(.294,.333,.427)*ripple*ghG((phase-.07)*2.85);
    c+=float3(.075,.118,.24)*ripple;
    float sharp=ghG((bevel-.727)*12.)*ghG((reflected.x*.46+reflected.y*.871+.836)*19.);
    c+=float3(.925,1.13,1.41)*sharp;
    float blade=ghG((q.x-.61*q.y-.239*sin((t-18.514)*5.213))*30.)*ghMacro(t);
    c+=float3(.136,.142,.156)*blade*(.241+bevel*.913);
    return c;
}
inline float3 ghInterface(float2 q,float3 c,float t,float px, GHLens g, texture2d<float> icons){
    float ink=ghSnap(18.131,18.447,t);
    if(ink<.001)return c;
    float play=ghSnap(18.998,19.132,t);
    float halo=ghSnap(18.963,19.147,t);
    float2 key=q-float2(g.key,0.);
    float radius=(.082+.009*ghKick(t-19.13))*halo;
    float ball=length(key*float2(1.-g.velocity*.193,1.+g.velocity*.112))-radius;
    float blue=aa(ball,px);
    if(halo>.001){
        float2 b=key/max(.001,radius)*float2(1.-g.velocity*.193,1.+g.velocity*.112);
        float3 blueCol=mix(float3(.008,.095,.732),float3(.091,.436,1.043),saturate(.55-.26*b.x-.48*b.y));
        float sheen=ghG((ball+.003)*581.)*saturate(.53-.603*b.y-.378*b.x);
        blueCol+=float3(.473,.507,.549)*sheen;
        blueCol*=1.-.129*ghG((ball+.0012)*438.);
        blueCol+=float3(.108,.152,.193)*ghG((ball+.0007)*770.);
        float spark=ghG((ball+.005)*247.)*saturate(.37+.563*b.y+.261*b.x)*ghG((b.x-.34)*1.83);
        blueCol+=float3(.033,.177,.38)*spark;
        blueCol+=float3(.028,.106,.23)*ghG((b.x-.443*b.y+.42*sin((t-19.08)*4.12))*3.05);
        float shadow=length(key-float2(-.003,.008))-radius;
        c*=1.-.189*exp(-max(0.,shadow)*137.)*halo;
        c=mix(c,blueCol,blue);
    }
    q-=key*(.144*g.velocity*ghG(length(key)*11.3));
    float icon=0.;
    int id=t<18.998?IC_Play:IC_Pause;
    float size=mix(.154,.088,ghSnap(18.969,19.072,t))*(1.-.096*g.press);
    float collapse=ghRise(18.906,18.998,t);
    float stretch=t<18.998? 1.-collapse : play+.15*ghKick(t-19.081);
    float2 m=float2(q.x/max(.016,stretch),q.y/(.69+.31*stretch));
    m.x-=(1.-step(18.998,t))*.012;
    float weight=mix(441.,550.,play);
    float dist=iconSDF(icons,id,m,size,weight);
    float mark=aa(dist,px)*smoothstep(.015,.395,stretch);
    float embossed=0.;
    if(t<18.998){
        float shadow=iconSDF(icons,id,m+float2(.001,-.0042),size,weight);
        float lower=iconSDF(icons,id,m-float2(.0007,.0011),size,weight);
        c*=1.-ink*.22*aa(shadow,.011);
        embossed=ghG((dist+.00074)/.00063)*saturate(.39+(lower-dist)*594.);
    }
    icon=max(icon,mark);
    for(int i=-2;i<=2;i++){
        if(i==0)continue;
        float j=float(i);
        float f=abs(j);
        float a=ghSnap(19.06+f*.111,19.413+f*.122,t);
        if(a>.002){
            float jump=ghKick(t-19.256-.126*f);
            int sid=i<0?(i==-2?IC_Earphones:IC_JumpNext):(i==1?IC_JumpPrevious:IC_Favorites);
            float2 loc=float2(j*(.154+.060*a+jump*.011),0.);
            float2 x=q-loc;
            float mag=ghG((loc.x-g.key)*13.);
            float k=.082*a*(1.+.188*jump+.106*mag);
            float sym=iconMask(icons,sid,x,k,424.+81.*mag,px);
            if(i==2){
                float pulse=ghSnap(19.94,20.106,t)-ghRise(20.345,20.55,t);
                float filled=iconMask(icons,IC_FavoritesFill,x,k*(1.+.223*ghKick(t-19.94)),465.,px);
                sym=mix(sym,filled,pulse);
            }
            icon=max(icon,sym*a);
        }
    }
    float3 glyph=mix(GH_INK,float3(1.),blue);
    float pulse=ghG((t-19.008)/.054);
    c+=float3(.162,.294,.46)*pulse*ghG(length(q)*17.);
    glyph+=float3(.264,.312,.379)*embossed;
    return mix(c,glyph,icon*ink);
}
inline float3 glassScene(float2 p,float t,float px,float4 rnd,texture2d<float> type,texture2d<float> icons,texture2d<float> logo,texture2d<float> extra){
    if(t<17.225)return ghFlutes(p,t,px,rnd,type);
    GHLens g=ghLens(t);
    float zoom=1.+1.024*ghMacro(t)+.237*ghDrift(t);
    p/=zoom;px/=zoom;
    float3 o=ghLocal(float3(p-g.c,0.),g);
    float3 ray=ghLocal(normalize(float3(p*(.145+.451*ghMacro(t)+.171*ghDrift(t)),-1.)),g);
    float e=min(.00037,px*.31);
    float3 front=o+ray*((g.depth*1.376-o.z)/ray.z);
    bool solid=false;
    float2 cut=abs(front.xy)-g.s;
    if(max(cut.x,cut.y)<g.depth*4.5){
        for(int i=0;i<20;i++){
            float d=ghShape(front,g);
            if(d<e){solid=true;break;}
            front+=ray*d;
            if(front.z< -1.39*g.depth)break;
        }
    }
    if(!solid)return ghShadow(p,ghPlate(p,t,px,type),g,t);
    float3 body=ghCrystal(front,ray,p,g,t,px,rnd,type);
    return ghInterface(front.xy,body,t,px,g,icons);
}
#ifndef GLASS_NO_SCENE
float3 scene(float2 p,float t,float px,float4 rnd,texture2d<float> type,texture2d<float> icons,texture2d<float> logo,texture2d<float> extra){
    return glassScene(p,t,px,rnd,type,icons,logo,extra);
}
#endif
