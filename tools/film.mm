#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <algorithm>
#include <stdio.h>
#include <string>
#include <vector>
#include <unistd.h>
#include <chrono>
using namespace std;
struct Job {unsigned w,h,idx,count;float t,shutter,bloom,grade;float tmin,tmax,grain,reserved;};
static string getev(const char* name, const char *defaultv) {const char *v=getenv(name);return v?v:defaultv;}
static float fenv(const char* name, float defaultv) {const char *v=getenv(name);return v?atof(v):defaultv;}
static NSString* ns(const string& s){return [NSString stringWithUTF8String:s.c_str()];}
static NSString* load(const string& name){
    NSError *err=nil;
    NSString *s=[NSString stringWithContentsOfFile:ns(name) encoding:NSUTF8StringEncoding error:&err];
    if(!s){fprintf(stderr,"Cannot load %s: %s\n",name.c_str(),err.description.UTF8String);exit(1);}return s;
}
static id<MTLTexture> tx(id<MTLDevice> d, MTLPixelFormat format,NSUInteger w,NSUInteger h,MTLTextureUsage usage,bool mip=false,bool share=false) {
    auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format width:w height:h mipmapped:mip];
    desc.usage=usage;
    desc.storageMode=share?MTLStorageModeShared:MTLStorageModePrivate;
    auto o=[d newTextureWithDescriptor:desc];if(!o){fprintf(stderr,"tex issue\n");exit(1);}return o;
}
static id<MTLTexture> loadTex(id<MTLDevice> d, const string& p) {
    FILE *fp=fopen(p.c_str(),"rb");
    if(!fp){fprintf(stderr,"missing %s\n",p.c_str());exit(1);}
    unsigned a[3];fread(a,4,3,fp);
    auto t=tx(d,(a[2]==1?MTLPixelFormatR8Unorm:MTLPixelFormatRGBA8Unorm),a[0],a[1],MTLTextureUsageShaderRead,false,true);
    vector<unsigned char> v(a[0]*a[1]*a[2]);size_t count=fread(v.data(),1,v.size(),fp);fclose(fp);
    if(count!=v.size()){fprintf(stderr,"texture %s wrong size\n",p.c_str());exit(1);}
    [t replaceRegion:MTLRegionMake2D(0,0,a[0],a[1]) mipmapLevel:0 withBytes:v.data() bytesPerRow:a[0]*a[2]];
    return t;
}
static id<MTLComputePipelineState> pipeline(id<MTLDevice> d,id<MTLLibrary> lib,NSString* name){
    NSError *err=nil;auto fun=[lib newFunctionWithName:name];
    auto ps=[d newComputePipelineStateWithFunction:fun error:&err];
    if(!ps){fprintf(stderr,"Pipeline error %s\n",err.description.UTF8String);exit(1);}return ps;
}
int main(int argc,char**argv) {
@autoreleasepool{
    if(argc<5){fprintf(stderr,"usage: ./film scene width spp t1 t2 ... or t0:frames:fps\n");return 1;}
    string scene=argv[1];
    unsigned w=atoi(argv[2]),h=(w*9/16)&~1u;
    unsigned spp=atoi(argv[3]);
    vector<double> times;
    for(int i=4;i<argc;++i){
        double t=atof(argv[i]),fps=60.;int n=1;
        if(strchr(argv[i],':')){sscanf(argv[i],"%lf:%d:%lf",&t,&n,&fps);}
        for(int j=0;j<n;++j) times.push_back(t+(double)j/fps);
    }
    auto d=MTLCreateSystemDefaultDevice();if(!d){fprintf(stderr,"No Metal device\n");return 1;}
    auto cq=[d newCommandQueue];
    NSMutableString* code=[NSMutableString string];
    for(auto &file:vector<string>{"shader/type.idx","shader/icon.idx","shader/common.metal","scene/"+scene+".metal","shader/end.metal"}){
        [code appendFormat:@"\n#line 1 \"%@\"\n%@\n",ns(file),load(file)];
    }
    [code replaceOccurrencesOfString:@"/*GLASS*/" withString:([code containsString:@"/*GLASS*/"]?load("scene/glass.metal"):@"") options:0 range:NSMakeRange(0,code.length)];
    [code replaceOccurrencesOfString:@"/*STAGE*/" withString:([code containsString:@"/*STAGE*/"]?load("shader/stage.metal"):@"") options:0 range:NSMakeRange(0,code.length)];
    NSError *err=nil;
    MTLCompileOptions *opt=[MTLCompileOptions new];
    opt.mathMode=MTLMathModeFast;
    auto lib=[d newLibraryWithSource:code options:opt error:&err];
    if(!lib||getenv("VERBOSE")){fprintf(stderr,"%s\n",err.description.UTF8String);if(!lib)return 1;}
    auto shader=pipeline(d,lib,@"shotMain"),bright=pipeline(d,lib,@"filmBright"),post=pipeline(d,lib,@"filmPost");
    auto ty=loadTex(d,"media/type.bin"),ic=loadTex(d,"media/icons.bin"),lg=loadTex(d,"media/logo.bin");
    auto ex=getenv("EXTRA")?loadTex(d,getenv("EXTRA")):lg;
    const MTLTextureUsage rw=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
    auto acc=tx(d,MTLPixelFormatRGBA16Float,w,h,rw);
    auto gl=tx(d,MTLPixelFormatRGBA16Float,w/2,h/2,rw,true);
    bool wide=getenv("WIDE")!=nil;
    int bpp=wide?8:4;
    auto out=tx(d,wide?MTLPixelFormatRGBA16Unorm:MTLPixelFormatRGBA8Unorm,w,h,rw,false,true);
    vector<unsigned char> frame(w*h*bpp);
    Job j={w,h,0,spp,0,fenv("SHUTTER",.50f)/60.f,fenv("BLOOM",1.f),1.f,fenv("TMIN",-10.f),fenv("TMAX",200.f),fenv("GRAIN",.006f),0.f};
    int num=0;
    auto st=chrono::steady_clock::now();
    auto finish=[&](id<MTLCommandBuffer> b){
        [b commit];[b waitUntilCompleted];if(b.status==MTLCommandBufferStatusError){fprintf(stderr,"GPU ERROR %s\n",b.error.description.UTF8String);exit(1);}
    };
    unsigned rows=min(h, max(8u,((unsigned)fenv("TILE",2200000.f)/w/8u)*8u));
    for(double t:times) @autoreleasepool {
        j.t=t;
        int attempts=0;
        retry:
        attempts++;
        if(attempts>=10){fprintf(stderr,"Frame failed after multiple attempts %.6f\n",t);return 3;}
        NSMutableArray *queue=[NSMutableArray array];
        auto buf=[cq commandBuffer];
        for(unsigned z=0;z<spp;++z) {
            j.idx=z;
            for (unsigned y=0;y<h;y+=rows) {
            j.reserved=(float)y;
            auto enc=[buf computeCommandEncoder];[enc setComputePipelineState:shader];
            [enc setTexture:acc atIndex:0];[enc setTexture:ty atIndex:1];[enc setTexture:ic atIndex:2];[enc setTexture:lg atIndex:3];[enc setTexture:ex atIndex:4];
            [enc setBytes:&j length:sizeof(j) atIndex:0];
            [enc dispatchThreads:MTLSizeMake(w,min(h-y,rows),1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[enc endEncoding];
            if(y+rows<h || (z+1<spp && ((z+1)%max(1u,(unsigned)(fenv("TILE",2200000.f)/(float)(w*h))))==0)){
                [queue addObject:buf];[buf commit];buf=[cq commandBuffer];
                if(queue.count>=3){
                    id<MTLCommandBuffer> temp=queue.firstObject;
                    [temp waitUntilCompleted];
                    if(temp.status!=MTLCommandBufferStatusError)[queue removeObjectAtIndex:0];
                    else { [queue.lastObject waitUntilCompleted]; goto stopped; }
                }
            }
            }
        }
        stopped:
        auto enc=[buf computeCommandEncoder];[enc setComputePipelineState:bright];[enc setTexture:acc atIndex:0];[enc setTexture:gl atIndex:1];
        [enc dispatchThreads:MTLSizeMake(w/2,h/2,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[enc endEncoding];
        auto blit=[buf blitCommandEncoder];[blit generateMipmapsForTexture:gl];[blit endEncoding];
        enc=[buf computeCommandEncoder];[enc setComputePipelineState:post];[enc setTexture:acc atIndex:0];[enc setTexture:gl atIndex:1];[enc setTexture:out atIndex:2];[enc setBytes:&j length:sizeof(j) atIndex:0];
        [enc dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[enc endEncoding];
        [queue addObject:buf];[buf commit];[buf waitUntilCompleted];
        for (id<MTLCommandBuffer> b in queue) if(b.status==MTLCommandBufferStatusError) {
            fprintf(stderr,"GPU retry t=%.3f %s, resize tile\n",t,b.error.description.UTF8String);
            if(rows>48u)rows=max(48u,rows/2u);
            usleep(180000);goto retry;
        }
        [out getBytes:frame.data() bytesPerRow:w*bpp fromRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0];
        if(fwrite(frame.data(),1,frame.size(),stdout)!=frame.size())return 1;
        num++;
        if(num==1||num%30==0||num==times.size()){
            double el=chrono::duration<double>(chrono::steady_clock::now()-st).count();
            fprintf(stderr,"%s [%d/%zu] t=%.3f  %.3f s   %.2f fps\n",argv[1],num,times.size(),t,el,num/el);
        }
    }
    return 0;
}}
