// CPU ray tracer for the exported chunk volume. World axes follow Minecraft.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace {
using std::min;
using std::max;
struct V {
    float x,y,z;
    float& operator[](int i) { return i==0?x:(i==1?y:z); }
    V operator+(V a) const {return {x+a.x,y+a.y,z+a.z};}
    V operator-(V a) const {return {x-a.x,y-a.y,z-a.z};}
    V operator*(V a) const {return {x*a.x,y*a.y,z*a.z};}
    V operator*(float k) const {return {x*k,y*k,z*k};}
    float dot(V a) const {return x*a.x+y*a.y+z*a.z;}
    V cross(V a) const {return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
    V unit() const {return *this*(1/std::sqrt(max(1e-10f,dot(*this))));}
};
float sat(float f) {return max(0.f,min(1.f,f));}
float rnd(uint32_t& v) {v ^= v<<13;v ^= v>>17;v ^= v<<5;return float(v>>8)*(1.f/16777216);}
struct Shape { V lo,hi; };
struct Mat { int kind,first,count,glow; };
struct Hit {V p,n,color;float t;int glow;};
struct Scene {
    int X,Y,Z;
    const uint16_t *vol;
    const uint8_t *tex;
    const Mat *mats;
    const Shape *shapes;
    std::vector<V> light;
    V center;
    int block(int x,int y,int z) const {
        return vol[(y*Z+z)*X+x];
    }
    bool trace(V o,V d,float limit,Hit *hit) const {
        int x=int(std::floor(o.x)),y=int(std::floor(o.y)),z=int(std::floor(o.z));
        int sx=d.x<0?-1:1, sy=d.y<0?-1:1, sz=d.z<0?-1:1;
        V inv{1/(d.x+1e-15f),1/(d.y+1e-15f),1/(d.z+1e-15f)};
        float dx=std::abs(inv.x),dy=std::abs(inv.y),dz=std::abs(inv.z);
        float nx=(x+(sx>0)-o.x)*inv.x, ny=(y+(sy>0)-o.y)*inv.y, nz=(z+(sz>0)-o.z)*inv.z;
        float t=0;
        int side=1;
        while (unsigned(x)<unsigned(X)&&unsigned(y)<unsigned(Y)&&unsigned(z)<unsigned(Z)&&t<limit) {
            int i=block(x,y,z); auto m=mats[i];
            if (m.kind) {
                if(!hit&&m.kind==1) return true;
                if(hit||m.kind==2) {
                    int a=side;
                    float entry=t;
                    V local=o-V{float(x),float(y),float(z)};
                    if(m.kind==2){
                        entry=limit;
                        for(int j=0;j<m.count;++j) {
                            Shape box=shapes[m.first+j];
                            V u=(box.lo-local)*inv,w=(box.hi-local)*inv;
                            V start{min(u.x,w.x),min(u.y,w.y),min(u.z,w.z)};
                            int major=start.x>start.y?0:1;
                            if(start.z>start[major]) major=2;
                            float finish=min(min(u.x,w.x),min(min(u.y,w.y),min(u.z,w.z)));
                            if(start[major]<entry&&start[major]>=0&&start[major]<=finish) {
                                entry=start[major]; a=major;
                            }
                        }
                    } else if(m.kind==3) {
                        float p=(local.z-local.x)/(d.x-d.z+1e-15f);
                        float q=(1-local.x-local.z)/(d.x+d.z+1e-15f);
                        float edge=min(nx,min(ny,nz));
                        entry=min(p>=t&&p<edge?p:limit,q>=t&&q<edge?q:limit);
                        a=2;
                    }
                    if(entry<limit) {
                        if(!hit) return true;
                        V f=local+d*entry;
                        V norm{0,0,0};norm[a]=d[a]<0?1:-1;
                        float u=a==0?f.z:f.x,v=a==1?f.z:1-f.y;
                        if((a==0&&norm.x>0)||(a==2&&norm.z<0)) u=1-u;
                        int tx=min(15,max(0,int(u*16))),ty=min(15,max(0,int(v*16)));
                        int face=a==1?(norm.y>0?1:2):0;
                        auto rgba=tex+((i*3+face)*256+ty*16+tx)*4;
                        if(rgba[3]>88||m.kind<=2) {
                            V color=V{float(rgba[0]),float(rgba[1]),float(rgba[2])}*(1.f/255);
                            if(m.kind==3)norm=V{-.5f*d.x,.64f,-.5f*d.z}.unit();
                            *hit={o+d*entry,norm,color*color,entry,m.glow};
                            return true;
                        }
                    }
                }
            }
            if(nx<ny&&nx<nz){x+=sx;t=nx;nx+=dx;side=0;}
            else if(ny<nz){y+=sy;t=ny;ny+=dy;side=1;}
            else {z+=sz;t=nz;nz+=dz;side=2;}
        }
        return false;
    }
    V shade(V from,V dir,uint32_t& seed,int samples) const {
        Hit h;
        V haze{.025f,.072f,.11f};
        if(!trace(from,dir,300,&h)) return haze*.82f;
        V p=h.p+h.n*.004f;
        V right=(std::abs(h.n.y)>.7f?V{0,0,1}:V{0,1,0}).cross(h.n).unit();
        V up=h.n.cross(right);
        // Cosine-weighted ambient visibility, with two distances for seams and overhangs.
        float vis=0;
        float theta=rnd(seed)*6.283185f;
        float ca=std::cos(theta),sa=std::sin(theta);
        for(int k=0;k<samples;k++){
            float r=(k+rnd(seed))/samples;
            V ray=h.n*std::sqrt(1-r)+(right*ca+up*sa)*std::sqrt(r);
            float newCa=-.737369f*ca-.67549f*sa;
            sa=.67549f*ca-.737369f*sa;ca=newCa;
            if(!trace(p,ray,(k%2?1.65f:6.f)*(rnd(seed)+.6f),nullptr))vis+=1;
        }
        float ao=vis/samples;
        V rel=p-center;
        float focal=std::exp(-.0013f*(rel.x*rel.x+rel.z*rel.z)-.00125f*rel.y*rel.y);
        V key=V{-.51f,.78f,.40f}.unit();
        V fill=V{.78f,.22f,-.59f}.unit();
        V lightColor=V{.44f,.64f,.81f}*(.65f+.25f*h.n.y)+V{1.23f,1.05f,.77f}*sat(h.n.dot(key))
            +V{.35f,.61f,.82f}*sat(h.n.dot(fill));
        float portal=std::exp(-.0019f*rel.x*rel.x-.006f*(rel.y-1)*(rel.y-1)
            -.004f*(std::abs(rel.z)-16)*(std::abs(rel.z)-16));
        lightColor=lightColor*(.11f+ao*1.05f)*(.38f+focal*.88f)
                 +V{1.46f,1.04f,.71f}*(portal*(.24f+ao)*(.15f+.85f*std::abs(h.n.z)));
        for(auto l:light) {
            V q=l-p;float d2=q.dot(q);
            if(d2>235||d2<.2f) continue;
            float len=std::sqrt(d2);
            V ray=q*(1/len);
            float cosine=h.n.dot(ray);
            if(cosine<=0||trace(p,ray,len-.60f,nullptr)) continue;
            lightColor=lightColor+V{.14f,1.25f,1.41f}*(21.f*cosine/(d2+.85f)*sat((15.3f-len)/6));
        }
        V rgb=h.color*lightColor;
        if(h.glow) {
            if(h.glow==1)rgb=rgb+V{.65f,3.5f,4.8f}*sat((h.color.y-.06f)*2.5f);
            else rgb=rgb+h.color*1.45f;
        }
        float fog=1-std::exp(-.000105f*h.t*h.t);
        return rgb*(1-fog)+haze*fog;
    }
};
}

extern "C" __declspec(dllexport) void render(int nx,int ny,int nz,const uint16_t* volume,
    const uint8_t* textures,const Mat *mats,const Shape *shapes,const V *lights,int nLights,
    const float *camera,int W,int H,int aa,int rays,int threads,uint8_t *out) {
    V origin{camera[0],camera[1],camera[2]},aim{camera[3],camera[4],camera[5]};
    Scene s{nx,ny,nz,volume,textures,mats,shapes,std::vector<V>(lights,lights+nLights),{camera[7],camera[8],camera[9]}};
    V forward=(aim-origin).unit(),right=forward.cross({0,1,0}).unit(),up=right.cross(forward);
    float f=2*std::tan(.00872664626f*camera[6])/W;
    std::vector<V> buffer(W*H), bloom(W*H), tmp(W*H);
    #pragma omp parallel for schedule(dynamic,4) num_threads(threads)
    for (int y=0;y<H;++y) for(int x=0;x<W;++x) {
        uint32_t rng=uint32_t(y*W+x)*0x9e3779b9u+93654u;
        V rgb{};
        for(int j=0;j<aa;j++)for(int i=0;i<aa;i++){
            float u=(x+(i+.24f+.52f*rnd(rng))/aa-W*.5f)*f, v=(H*.5f-y-(j+.24f+.52f*rnd(rng))/aa)*f;
            rgb=rgb+s.shade(origin,(forward+right*u+up*v).unit(),rng,rays);
        }
        float u=2.f*x/W-1, v=2.f*y/H-1;
        rgb=rgb*((1.f-.081f*(u*u+v*v))*camera[10]/(aa*aa));
        buffer[y*W+x]=rgb;
        bloom[y*W+x]=rgb*sat((max(rgb.x,max(rgb.y,rgb.z))-.5f)*1.9f);
    }
    int r=max(2,W/100);
    for (int iter=0;iter<3;++iter) {
        for(int y=0;y<H;++y){
            V sum{};
            for(int x=-r;x<W;++x){
                if(x+r<W)sum=sum+bloom[y*W+x+r];
                if(x>r)sum=sum-bloom[y*W+x-r-1];
                if(x>=0)tmp[y*W+x]=sum*(1.f/(2*r+1));
            }
        }
        for(int x=0;x<W;++x){
            V sum{};
            for(int y=-r;y<H;++y){
                if(y+r<H)sum=sum+tmp[(y+r)*W+x];
                if(y>r)sum=sum-tmp[(y-r-1)*W+x];
                if(y>=0)bloom[y*W+x]=sum*(1.f/(2*r+1));
            }
        }
    }
    for(int y=0;y<H;++y)for(int x=0;x<W;++x){
        V rgb=buffer[y*W+x]+bloom[y*W+x]*.34f;
        float gray=rgb.dot({.2126f,.7152f,.0722f});
        for(int k=0;k<3;k++){
            float c=max(.0f,rgb[k]*1.075f-gray*.075f);
            c=std::sqrt(c*(1+.22f*c)/(1+c*.94f));
            out[(y*W+x)*3+k]=uint8_t(255*sat((c-.035f)*1.084f));
        }
    }
}
