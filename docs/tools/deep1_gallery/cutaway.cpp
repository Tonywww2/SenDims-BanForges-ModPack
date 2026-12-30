// Orthographic voxel renderer for cutaway.py. Only the clipped source blocks
// participate in ray traversal, lighting and framing. No meshes or world writes.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#endif
using std::max;
using std::min;

struct V {
    float x, y, z;
    V operator+(V b) const {return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b) const {return {x-b.x,y-b.y,z-b.z};}
    V operator*(float k) const {return {x*k,y*k,z*k};}
    V operator*(V b) const {return {x*b.x,y*b.y,z*b.z};}
    float dot(V b) const {return x*b.x+y*b.y+z*b.z;}
    V unit() const {return *this*(1.f/std::sqrt(dot(*this)));}
};
float clamp(float a){return min(1.f,max(0.f,a));}
float rnd(uint32_t &v){
    v ^= v << 13; v ^= v >> 17; v ^= v << 5;
    return float(v >> 8)/16777216.f;
}
uint32_t hash(unsigned i){
    i^=i>>16; i*=0x7feb352du; i^=i>>15; i*=0x846ca68bu; return i^(i>>16);
}
struct Material {uint8_t r,g,b,kind;};
struct Hit {
    float dist;
    int axis, sign, id, index;
    V normal() const {
        float s=float(sign);
        return axis==0 ? V{s,0,0} : axis==1 ? V{0,s,0} : V{0,0,s};
    }
};
int nx,ny,nz;
std::vector<uint16_t> blocks;
std::vector<Material> mats;
constexpr int Slice=32768;
inline int indexOf(int x,int y,int z){return (y*nz+z)*nx+x;}
inline int step(float f){return f<0 ? -1 : 1;}
inline float inv(float f){return 1.f/(std::abs(f)<1e-7f ? std::copysign(1e-7f,f) : f);}

// 3D grid walk; cut-away cells keep their original occupancy in a spare bit.
Hit trace(V s,V d,float limit){
    V a{inv(d.x),inv(d.y),inv(d.z)};
    float qx=((d.x<0?nx:0)-s.x)*a.x,qy=((d.y<0?ny:0)-s.y)*a.y,qz=((d.z<0?nz:0)-s.z)*a.z;
    float t=max(0.f,max(qx,max(qy,qz)));
    int axis=t==qx?0:t==qy?1:2;
    int sx=step(d.x),sy=step(d.y),sz=step(d.z);
    V r=s+d*(t+.0002f);
    int x=int(std::floor(r.x)),y=int(std::floor(r.y)),z=int(std::floor(r.z));
    float tx=(x+(sx>0)-s.x)*a.x,ty=(y+(sy>0)-s.y)*a.y,tz=(z+(sz>0)-s.z)*a.z;
    int i=indexOf(x,y,z);
    while(unsigned(x)<unsigned(nx)&&unsigned(y)<unsigned(ny)&&unsigned(z)<unsigned(nz)&&t<limit){
        int id=blocks[i];
        if(id&&id!=Slice) return {t,axis,-(axis==0?sx:axis==1?sy:sz),id,i};
        if(tx<=ty&&tx<=tz){x+=sx;i+=sx;t=tx;tx+=a.x*sx;axis=0;}
        else if(ty<=tz){y+=sy;i+=sy*nx*nz;t=ty;ty+=a.y*sy;axis=1;}
        else {z+=sz;i+=sz*nx;t=tz;tz+=a.z*sz;axis=2;}
    }
    return {limit,0,0,0,0};
}

float fade(float x){float v=clamp(x);return v*v*(3.f-2.f*v);}
float frac(float x){return x-std::floor(x);}
V sun;
V eye;
int quality;
V shade(V p,Hit h,uint32_t seed){
    V n=h.normal(),s=p+n*.0025f;
    V u=h.axis==0 ? V{0,0,1} : V{1,0,0};
    V v=h.axis==1 ? V{0,0,1} : V{0,1,0};
    auto m=mats[h.id];
    float f=frac(p.dot(u)),g=frac(p.dot(v));
    float edge=min(min(f,1-f),min(g,1-g));
    int ix=int(s.x),iy=int(s.y),iz=int(s.z);
    bool sliced=s.x<0||s.y<0||s.z<0||ix>=nx||iy>=ny||iz>=nz||
        blocks[indexOf(ix,iy,iz)]==Slice;
    // Hemispherical contact shadow, diffuse colour bounce and penumbra.
    float ao=0,acid=0,glow=0;
    const int N=quality?7:3;
    float angle=rnd(seed)*6.2831853f;
    for(int i=0;i<N;i++){
        float r=(i+rnd(seed))/N;
        V d=(u*std::cos(angle)+v*std::sin(angle))*std::sqrt(r)+n*std::sqrt(1-r);
        angle+=2.39996323f;
        Hit o=trace(s,d,17);
        if(!o.id)continue;
        float contact=1.f/(1.f+.26f*o.dist);
        ao+=contact;
        if(mats[o.id].kind==2)acid+=contact;
        if(mats[o.id].kind==3)glow+=contact;
    }
    ao/=N;
    float key=max(0.f,n.dot(sun));
    float shadow=1;
    if(key>0){
        V light=(sun+V{rnd(seed)-.5f,rnd(seed)-.5f,rnd(seed)-.5f}*.22f).unit();
        Hit o=trace(s,light,105);
        if(o.id)shadow=.2f+.26f*fade(o.dist/100);
    }
    float up=max(0.f,n.y);
    V base{float(m.r),float(m.g),float(m.b)};
    uint32_t id=hash(unsigned(h.index));
    float fleck=.94f+rnd(id)*.115f;
    float bevel=1.f-.10f*(1.f-fade(edge*11.f));
    if(m.kind==1||m.kind==4){
        float mortar=frac((p.dot(u)+.5f*float(int(p.dot(v))&1)));
        bevel*=.75f+.25f*fade(min(min(mortar,1-mortar),min(g,1-g))*9);
    }
    V light=V{.49f,.56f,.66f}+V{.21f,.25f,.29f}*up+V{.74f,.65f,.48f}*(key*shadow);
    float k=1.f-.94f*ao;
    V rgb=base*light*(k*fleck*bevel);
    if(sliced&&m.kind==0){
        float stratum=std::sin(p.y*.81f+.01f*p.x-.024f*p.z);
        rgb=rgb*V{.87f,.81f,.79f}*(.88f+stratum*.048f);
    }
    if(m.kind==1||m.kind==4)rgb=rgb*(sliced?1.21f:1.1f)+base*(.085f*k);
    if(m.kind==2){
        float ripples=std::sin(.2f*p.x+.9f*p.z)+std::cos(.27f*p.z-.12f*p.x);
        rgb=base*((.66f+.29f*up+.11f*key+.026f*ripples)*fleck*(1.f-.35f*ao));
    }
    if(m.kind==3)rgb=base*(1.08f-.15f*ao);
    rgb=rgb+V{95,153,26}*(acid/N)+V{215,181,89}*(glow/N);
    float underneath=1.f-fade((p.y-11.f)/15.f);
    rgb=rgb+V{14,23,1}*(underneath*(1-ao));
    return rgb;
}
static uint8_t channel(float a){return uint8_t(max(0.f,min(255.f,a+.5f)));}
int main(){
#ifdef _WIN32
    _setmode(_fileno(stdin),_O_BINARY);_setmode(_fileno(stdout),_O_BINARY);
#endif
    int header[7];
    if(fread(header,sizeof(int),7,stdin)!=7)return 1;
    nx=header[0]; ny=header[1]; nz=header[2];
    int count=header[3],w=header[4],h=header[5];
    quality=header[6];
    float angles[2];
    if(fread(angles,sizeof(float),2,stdin)!=2||count<1||count>=Slice||nx<=0||ny<=0||nz<=0
            ||1LL*nx*ny*nz>500000000||w<1||h<1||1LL*w*h>100000000)return 1;
    mats.resize(count);blocks.resize(nx*ny*nz);
    if(fread(mats.data(),sizeof(Material),count,stdin)!=mats.size()||
       fread(blocks.data(),2,blocks.size(),stdin)!=blocks.size())return 1;
    for(int id:blocks)if(id!=Slice&&id>=count)return 1;
    float yaw=angles[0],pitch=angles[1];
    V across{std::cos(yaw),0,-std::sin(yaw)};
    V depth{std::sin(yaw),0,std::cos(yaw)};
    const V vertical{0,1,0};
    V up=vertical*std::cos(pitch)-depth*std::sin(pitch);
    eye=depth*std::cos(pitch)+vertical*std::sin(pitch);
    sun=(vertical*1.3f-across*.81f+depth*.64f).unit();
    // Auto-frame the occupied voxels, not the rectangular source volume.
    float l=9999,r=-9999,b=9999,t=-9999;
    for(int y=0;y<ny;y++)for(int z=0;z<nz;z++)for(int x=0;x<nx;x++){
        int i=blocks[indexOf(x,y,z)];
        if(!i||i==Slice)continue;
        V p{x+.5f,y+.5f,z+.5f};
        float a=p.dot(across),v=p.dot(up);
        l=min(l,a);r=max(r,a);b=min(b,v);t=max(t,v);
    }
    if(l>r)return 2;
    float stepSize=max((r-l+2)/w,(t-b+2)/h)*1.083f;
    V cam=across*((l+r)/2)+up*((b+t)/2)+eye*(nx+ny+nz);
    V center{nx*.5f,ny*.5f,nz*.5f};
    std::vector<unsigned char> pixels(w*h*3);
    #pragma omp parallel for schedule(dynamic,8) num_threads(3)
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
        int k=j*w+i;
        uint32_t seed=hash(k+1);
        V start=cam+across*((i+.5f-w*.5f)*stepSize)+up*((h*.5f-j-.5f)*stepSize);
        Hit hit=trace(start,eye*(-1),3000);
        float dx=i/float(w)-.5f,dy=j/float(h)-.44f;
        float glow=std::exp(-(dx*dx*11+dy*dy*10));
        V bg=V{16,27,32}+V{14,22,26}*glow,rgb=bg;
        if(hit.id){
            V pos=start-eye*hit.dist;
            float fog=fade((52-(pos-center).dot(eye))*.0048f);
            rgb=shade(pos,hit,seed);
            rgb=rgb*(1.f-.38f*fog)+V{40,62,78}*(.38f*fog);
        }
        pixels[k*3]=channel(rgb.z);
        pixels[k*3+1]=channel(rgb.y);
        pixels[k*3+2]=channel(rgb.x);
    }
    fwrite(pixels.data(),1,pixels.size(),stdout);
    return 0;
}
