#include <vector>
#include <cmath>
#include <algorithm>
#include <queue>
#include <cstring>
using namespace std;
const int W=750,H=560,N=W*H;
int block[3*N],dist1[2*N],prev1[2*N],end1[2*N];
int dx[]={1,1,0,-1,-1,-1,0,1},dy[]={0,1,1,1,0,-1,-1,-1};
struct node{int c,a;bool operator<(const node &b)const{return c>b.c;}};
extern "C" int run(int len,double *p,double wd,int sx,int sy,int sz,int ex,int ey,int ez,int *out,int mode){
 memset(block,0,sizeof(block));memset(dist1,0x3f,sizeof(dist1));memset(end1,0,sizeof(end1));
 for(int j=0;j<len;j++,p+=9){
 int same=p[0],z=p[1],kind=p[8];double x=p[2],y=p[3],u=p[4],v=p[5],r=p[6]/2,h=p[7]/2;
 if(same&&kind!=2)continue;
 double pad=.11+max(.225,wd/2);
 for(int i=max(0,int((min(x,u)-r-pad)*20));i<=min(W-1,int((max(x,u)+r+pad)*20));++i)
 for(int k=max(0,int((min(y,v)-h-pad)*20));k<=min(H-1,int((max(y,v)+h+pad)*20));++k){
 double X=i*.05,Y=k*.05,dd;
 if(!kind)dd=hypot(max(0.,abs(X-x)-r),max(0.,abs(Y-y)-h));
 else{
 double a=u-x,b=v-y,t=clamp(((X-x)*a+(Y-y)*b)/(a*a+b*b+1e-20),0.,1.);
 dd=hypot(X-x-a*t,Y-y-b*t)-r;
 }
 int m=k*W+i;
 if(dd<.327)block[m+2*N]=1;
 if(!same&&dd<.106+wd/2){
 if(z!=1)block[m]=1;if(z!=0)block[m+N]=1;}
 if(same&&kind==2&&mode&&abs(X-x)<.0251&&abs(Y-y)<.0251)end1[m]=end1[m+N]=1;
 }
 }
 int from=sx+sy*W+N*sz,to=ex+ey*W+N*ez;
 if(!mode)end1[to]=1;
 priority_queue<node> q;q.push({0,from});dist1[from]=0;prev1[from]=-1;
 auto heuristic=[&](int i){if(mode)return 0; int a=abs(i%W-ex),b=abs(i%N/W-ey);return 10*max(a,b)+4*min(a,b)+(i/N!=ez?350:0);};
 int best=1<<30,goal=-1,newv=0;
 while(!q.empty()){
 auto [cost,a]=q.top();q.pop();if(cost>=best)break;
 int l=a/N,m=a%N,x=m%W,y=m/W,ds=dist1[a];
 if(cost>ds+heuristic(a))continue;
 if(end1[a]){best=ds;goal=a;newv=0;break;}
 if(mode&&!block[m+N*2]){
 double X=x*.05,Y=y*.05;
 bool ok=mode==1;
 if(mode==2)ok=(X>6.45&&Y>3.85&&!(X<18.75&&X>10.55&&Y>9.1&&Y<17.9)&&!(X>11.53&&X<15.7&&Y<10)&&!(X<20&&Y>17.05)&&!(X>19.45&&X<24.45&&Y<7.9))||X>24.6;
 if(mode==3)ok=X<4.98||Y<2.85||(X<5.65&&Y<17.25)||(X>20.52&&X<23.52&&Y<6.95);
 if(mode==4)ok=X>11.5&&X<17.75&&Y>10&&Y<16.85;
 if(ok&&ds+110<best){goal=a;best=ds+110;newv=1;}
 }
 for(int k=0;k<9;k++){
 int b;int nc=ds;
 if(k==8){
 if(block[2*N+m])continue;
 b=a+(l?-N:N);nc+=mode?680:435;
 }else{
 int X=x+dx[k],Y=y+dy[k];if(X<11||X>W-11||Y<11||Y>H-11)continue;
 b=a+dx[k]+dy[k]*W;nc+=k%2?14:10;
 if(prev1[a]!=-1&&a-prev1[a]!=b-a)nc+=33;
 }
 if(block[b]||nc>=dist1[b])continue;
 dist1[b]=nc;prev1[b]=a;q.push({nc+heuristic(b),b});
 }
 }
 if(goal<0)return 0;int n=0;
 out[n++]=newv;
 for(int a=goal;a>=0;a=prev1[a])out[n++]=a;
 return n;
}
