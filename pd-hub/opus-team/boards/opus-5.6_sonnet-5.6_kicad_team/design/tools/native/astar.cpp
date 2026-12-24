// Lattice A* with heading state, 45-degree turns only, 1..2 layers (layer change handled outside). Built as a shared library.
#include <vector>
#include <queue>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
static const int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
struct N{float f;int64_t s;bool operator<(const N&o)const{return f>o.f;}};
extern "C" int route(int W,int H,const uint8_t*block,const float*cost,int sx,int sy,int sd,int gx,int gy,int gd,
   float turn,int minrun,int maxout,int*out,float*total){
  // state: cell, heading, run (0..minrun): steps since last turn (a turn is allowed only when run>=minrun)
  int R=minrun+1; int64_t n=(int64_t)W*H*8*R; std::vector<float> g(n,1e30f); std::vector<int64_t> p(n,-1);
  auto id=[&](int x,int y,int d,int r){return (((int64_t)y*W+x)*8+d)*R+r;};
  auto h=[&](int x,int y){float a=std::abs(x-gx),b=std::abs(y-gy);return std::max(a,b)+0.41421356f*std::min(a,b);};
  std::priority_queue<N> q; int64_t s=id(sx,sy,sd,0); g[s]=0; q.push({h(sx,sy),s});
  while(!q.empty()){
    N t=q.top();q.pop(); int64_t S=t.s; int r=S%R; int d=(S/R)%8; int64_t c=S/R/8; int x=c%W,y=c/W;
    if(t.f>g[S]+h(x,y)+1e-3f) continue;
    if(x==gx&&y==gy&&d==gd){
      std::vector<int> P; for(int64_t k=S;k>=0;k=p[k]){int64_t cc=k/R/8;P.push_back(cc%W);P.push_back(cc/W);} int m=P.size()/2; if(m>maxout) return -2;
      for(int i=0;i<m;i++){out[2*i]=P[2*(m-1-i)];out[2*i+1]=P[2*(m-1-i)+1];} *total=g[S]; return m; }
    for(int k=-1;k<=1;k++){ if(k&&r<minrun) continue; int nd=(d+k+8)%8; int nx=x+DX[nd],ny=y+DY[nd];
      if(nx<0||ny<0||nx>=W||ny>=H||block[(int64_t)ny*W+nx]) continue;
      float st=(nd&1)?1.41421356f:1.f; float ng=g[S]+st*(1+cost[(int64_t)ny*W+nx])+(k?turn:0); int nr=k?1:std::min(r+1,minrun); if(nr>minrun)nr=minrun;
      int64_t T=id(nx,ny,nd,nr); if(ng<g[T]-1e-4f){g[T]=ng;p[T]=S;q.push({ng+h(nx,ny),T});}
    }
  }
  return -1;
}
// ---- raster helpers: mark cells whose centre is closer than r to a primitive
static inline float segd2(float px,float py,float ax,float ay,float bx,float by){float vx=bx-ax,vy=by-ay,wx=px-ax,wy=py-ay;float L=vx*vx+vy*vy;float t=L>0?(wx*vx+wy*vy)/L:0;t=t<0?0:t>1?1:t;float dx=wx-t*vx,dy=wy-t*vy;return dx*dx+dy*dy;}
extern "C" void rast_poly(int W,int H,float x0,float y0,float res,uint8_t*g,const float*p,int n,float r,int val){
  float a=1e9,b=1e9,c=-1e9,d=-1e9; for(int i=0;i<n;i++){a=std::min(a,p[2*i]);c=std::max(c,p[2*i]);b=std::min(b,p[2*i+1]);d=std::max(d,p[2*i+1]);}
  int i0=std::max(0,(int)std::floor((a-r-x0)/res)),i1=std::min(W-1,(int)std::ceil((c+r-x0)/res)),j0=std::max(0,(int)std::floor((b-r-y0)/res)),j1=std::min(H-1,(int)std::ceil((d+r-y0)/res));
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){ uint8_t&q=g[(int64_t)j*W+i]; if(q>=val)continue; float x=x0+i*res,y=y0+j*res; bool in=false; float m=1e9;
    for(int k=0,l=n-1;k<n;l=k++){float ax=p[2*k],ay=p[2*k+1],bx=p[2*l],by=p[2*l+1]; if(n>2&&((ay>y)!=(by>y))&&(x<(bx-ax)*(y-ay)/(by-ay)+ax))in=!in; m=std::min(m,segd2(x,y,ax,ay,bx,by));}
    if(in||m<r*r) q=val; }
}
