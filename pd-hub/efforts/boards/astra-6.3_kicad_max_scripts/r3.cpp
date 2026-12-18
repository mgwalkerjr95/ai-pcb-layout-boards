#include <cmath>
#include <cstdio>
#include <iostream>
#include <algorithm>
#include <queue>
#include <vector>
#include <array>
#include <string>
#include <ctime>
using namespace std;
const int W=2001,H=1601,N=W*H,S=20,INF=1<<29;
struct Cell{
 short first=0,second=0;
 short a=2000,b=2000;
 void mark(int n,int radius){
  if(n==first){a=min<int>(a,radius);return;}
  if(radius<a){b=a;second=first;a=radius;first=n;return;}
  if(radius<b){b=radius;second=n;}
 }
 int room(int n){return first==n?b:a;}
};
Cell cells[N*3];
unsigned char drill[N],ss[N*3],gvia[N];
int cost[N*3],prevnode[N*3];bool dst[N*3];
int lay(int n){return n==3?2:n;}
int out(int n){return n==2?3:n;}
int xof(int i){return i%W;}int yof(int i){return i%N/W;}
int indexof(double x,double y,int b=0){return lround(x*S)+W*lround(y*S)+N*lay(b);}
template <typename F>void region(double x,double y,double X,double Y,double r,F visit){
 for(int j=max(0,int((min(y,Y)-r)*S));j<=min(H-1,int((max(y,Y)+r)*S)+1);j++)
 for(int i=max(0,int((min(x,X)-r)*S));i<=min(W-1,int((max(x,X)+r)*S)+1);i++)visit(j*W+i,i/double(S),j/double(S));
}
double rect(double x,double y,double w,double h,int circle){
 double r=circle?min(w,h)/2:0;
 double a=max(0.,abs(x)-w/2+r),b=max(0.,abs(y)-h/2+r);
 return sqrt(a*a+b*b)-r;
}
void pad(int id,int b,double x,double y,double w,double h,double dw,double dh,int cir){
 region(x-w/2,y-h/2,x+w/2,y+h/2,.68,[&](int i,double X,double Y){
  double r=rect(x-X,y-Y,w,h,cir)-.105;
  if(dw){
   double d=rect(x-X,y-Y,dw,dh,1);
   r=min(r,d-(dw>.23?.282:.203));
   if(d<.335)drill[i]=1;
  }
  int a=floor(2000*r+1e-5);
  if(b<0){for(int l=0;l<3;l++)cells[i+l*N].mark(id,a);}
  else cells[i+N*lay(b)].mark(id,a);
 });
}
void line(int id,int b,double x,double y,double X,double Y,double w,int hs){
 int l=lay(b);double dx=X-x,dy=Y-y,lsq=dx*dx+dy*dy;
 region(x,y,X,Y,.72+w/2,[&](int i,double a,double c){
  double t=lsq>0?clamp(((a-x)*dx+(c-y)*dy)/lsq,0.,1.):0;
  double u=a-x-t*dx,v=c-y-t*dy;
  double r=sqrt(u*u+v*v)-w/2;
  if(r>.69)return;
  int d=int(floor((r-.105)*2000+1e-5));
  cells[i+l*N].mark(id,d);
  if(hs){
   if(r<.34)ss[i+l*N]=1;
   if(b==1 && r<.52)ss[i+2*N]=2;
  }
 });
}
struct Node{int k,d,f;bool operator<(const Node&c)const{return f==c.f?d<c.d:f>c.f;}};
struct Pt{double x,y;int b;};
struct Job{int n,rank,width;string name;vector<Pt>a,b;};
int delta[8]={1,1+W,W,W-1,-1,-1-W,-W,1-W};
vector<int> touched,targets;
bool route(Job &job,int pass){
 auto &p=job.a;auto &q=job.b;
 int n=job.n,goal=job.width*10;
 bool ground=q.empty(),power=job.rank==2||job.rank==5,high=job.rank==0;
 int minw=pass==0?(high?147:(power?155:115)):100;
 int vs=pass==0?410:350,vdr=pass==0?200:150;
 priority_queue<Node>heap;
 int xmin=W,xmax=0,ymin=H,ymax=0;bool side[3]={};
 auto points=[&](vector<Pt>&pts,auto f){
  for(auto item:pts){
   for(int b=0;b<3;b++)if(item.b<0||lay(item.b)==b){
    int i=indexof(item.x,item.y,out(b));f(i);
   }
  }
 };
 points(q,[&](int k){dst[k]=true;targets.push_back(k);int x=xof(k),y=yof(k);xmin=min(xmin,x);xmax=max(xmax,x);ymin=min(ymin,y);ymax=max(ymax,y);side[k/N]=true;});
 int viapen=high?710:(power?285:385);
 auto heuristic=[&](int k){
  if(ground)return 0;
  int x=xof(k),y=yof(k);
  int dx=max({xmin-x,0,x-xmax}),dy=max({ymin-y,0,y-ymax});
  int est=(max(dx,dy)*10+min(dx,dy)*4);
  return int(est*(pass==0?1.38:1.62))+(side[k/N]?0:viapen);
 };
 auto push=[&](int k,int d,int parent){
  if(cost[k]<=d)return;
  if(cost[k]==INF)touched.push_back(k);cost[k]=d;prevnode[k]=parent;
  heap.push({k,d,d+heuristic(k)});
 };
 // cheap isolation test at the destination
 if(!ground){
  vector<int> frontier;
  for(auto k:targets)if(cells[k].room(n)>=minw){cost[k]=0;frontier.push_back(k);}
  for(int m=0;m<(int)frontier.size()&&m<3600;m++){
   int k=frontier[m],rp=k%N;
   for(int e:delta)if(cost[k+e]&&cells[k+e].room(n)>=minw){cost[k+e]=0;frontier.push_back(k+e);}
   if(!drill[rp]&&cells[rp].room(n)>=vs&&cells[rp+N].room(n)>=vs&&cells[rp+2*N].room(n)>=vs){
    for(int kk=rp;kk<N*3;kk+=N)if(cost[kk]){cost[kk]=0;frontier.push_back(kk);}
   }
  }
  bool ok=frontier.size()>=3600;points(p,[&](int k){if(!cost[k])ok=true;});
  for(auto k:frontier)cost[k]=INF;
  if(!ok){for(int k:targets)dst[k]=false;targets.clear();if(pass)cerr<<"blocked "<<frontier.size()<<" ";return false;}
 }
 points(p,[&](int k){if(cells[k].room(n)>=minw)push(k,0,-1);});
 int finish=-1;
 int maxnodes=pass?430000:(ground?18000:170000);
 while(!heap.empty()){
  auto [k,d,f]=heap.top();heap.pop();
  if(d>cost[k])continue;
  if(touched.size()>maxnodes)break;
  int rp=k%N;int b=k/N;
  if(dst[k]||(ground&&gvia[rp])){finish=k;break;}
  if(!drill[rp] && cells[rp].room(n)>=vs&&cells[rp+N].room(n)>=vs&&cells[rp+2*N].room(n)>=vs &&(pass||!ss[rp+2*N])){
   if(ground){finish=k;break;}
   int add=viapen+(ss[rp+2*N]?220:0);
   if(!pass&&(ss[rp]||ss[rp+N])&&!high)add+=190;
   for(int j=0;j<3;j++)if(j!=b){
    if(j==2&&!pass&&high)continue;
    push(rp+j*N,d+add+(j==2?110:0),k);
   }
  }
  int last=k-prevnode[k];
  int base=10;
  if(b==2)base=power?12:13;
  for(int m=0;m<8;m++){
   int v=k+delta[m];
   if(cost[v]<=d+base)continue;
   int ca=cells[v].room(n);
   if(ca<minw)continue;
   int gap=goal-ca;
   int add=base+(m%2?base*4/10:0);
   if(ss[v]){
    if(ss[v]==2&&!pass)continue;
    add+=(ss[v]==2?35:(high?0:12));
   }
   if(gap>0)add+=(power?19:high?12:4)*gap/goal;
   if(prevnode[k]!=-1&&last!=delta[m]&&abs(last)<N)add+=high?31:15;
   if(d+add<cost[v])push(v,d+add,k);
  }
 }
 vector<int> path;
 for(int v=finish;v!=-1;v=prevnode[v])path.push_back(v);
 int maxvisit=touched.size();for(auto k:touched)cost[k]=INF;
 for(auto k:targets)dst[k]=false;
 touched.clear();targets.clear();
 if(path.empty()){if(pass)cerr<<"visited "<<maxvisit<<" "; return false;}
 auto emitVia=[&](int k){
  double x=xof(k)*.05,y=yof(k)*.05;
  cout<<"V "<<job.name<<" "<<x<<" "<<y<<" "<<vs*.001<<" "<<vdr*.001<<"\n";
  pad(n,-1,x,y,vs*.001,vs*.001,vdr*.001,vdr*.001,1);if(ground)gvia[k%N]=1;
 };
 if(ground&&!gvia[finish%N])emitVia(finish);
 for(int i=0;i+1<path.size();){
  int k=path[i],dd=path[i+1]-k;
  if(abs(dd)==N||abs(dd)==2*N){emitVia(k);i++;continue;}
  int j=i+1,space=min({goal,cells[k].room(n),cells[path[j]].room(n)});
  while(j+1<path.size()&&path[j+1]-path[j]==dd){
   int av=min(goal,cells[path[j+1]].room(n));
   if(power&&j-i>5&&(av<space-65||av>space+140))break;
   space=min(space,av);j++;
  }
  int r=path[j];
  double w=floor(space/5)*.005,x=xof(k)*.05,y=yof(k)*.05,X=xof(r)*.05,Y=yof(r)*.05;
  cout<<"T "<<job.name<<" "<<out(r/N)<<" "<<w<<" "<<x<<" "<<y<<" "<<X<<" "<<Y<<"\n";
  line(n,out(r/N),x,y,X,Y,w,high);
  i=j;
 }
 return true;
}
int main(){
 fill(cost,cost+3*N,INF);
 for(int i=0;i<N;i++)if(xof(i)<16||yof(i)<16||xof(i)>W-17||yof(i)>H-17){
  for(int j=0;j<3;j++)cells[i+j*N].mark(-1,-2000);
 }
 string op;
 vector<Job>jobs;
 while(cin>>op){
  int id,b,s;double x,y,w,h,l,m;
  if(op=="route"){
   Job z;int a,c;
   cin>>z.n>>z.name>>z.rank>>z.width>>a>>c;
   for(int i=0;i<a+c;i++){Pt p;cin>>p.x>>p.y>>p.b;(i<a?z.a:z.b).push_back(p);}
   jobs.push_back(z);
  }else if(op=="pad"){
   cin>>id>>b>>x>>y>>w>>h>>l>>m>>s;pad(id,b,x,y,w,h,l,m,s);
  }else{
   cin>>id>>b>>x>>y>>l>>m>>w>>s;line(id,b,x,y,l,m,w,s);
  }
 }
 int idx=0,count=0;
 for(auto &job:jobs){
  if(!route(job,0)&&!route(job,1)){
   count++;cerr<<"fail "<<idx<<" "<<job.name<<" "<<job.a[0].x<<" "<<job.a[0].y;
   if(!job.b.empty())cerr<<" to "<<job.b[0].x<<" "<<job.b[0].y;
   cerr<<"\n";
  }
  idx++;if(idx%100==0)cerr<<idx<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
 }
 cerr<<count<<" failures\n";
}
