#include <cmath>
#include <cstdio>
#include <algorithm>
#include <iostream>
#include <vector>
#include <queue>
#include <map>
#include <fstream>
#include <string>
#include <array>
using namespace std;
constexpr int W=1001,H=801,S=W*H,K=S*3,INF=1000000000;
int X(int p){return p%W;}int Y(int p){return p%S/W;}
int index(int x,int y,int l){return l*S+y*W+x;}
const int dirs[8]={1,W+1,W,W-1,-1,-W-1,-W,-W+1};
struct Dist{
 int a=0,b=0;float x=20,y=20;
 inline void put(int n,float d){
 if(n==a){x=min(d,x);return;}
 if(d<x){b=a;y=x;a=n;x=d;}else if(d<y){b=n;y=d;}
 }
 inline float get(int n){return (a==n?y:x);}
};
Dist obs[K];bool nov[S];bool refplane[S];
float drill[S],vip[S];
int cost[K],prevv[K],way[K],widths[K],tar[K],guide[K],stamp=0;
map<string,int> ids;
int id(string n){if(!ids.count(n))ids[n]=ids.size()+1;return ids[n];}
void block(int n,int z,double x,double y,double x2,double y2,double w,int kind,bool ss=false){
 // kind 1 rect, 2 plated or NPTH, 3 via, 0 segment
 x*=10;y*=10;x2*=10;y2*=10;w*=5;
 double dx=x2-x,dy=y2-y,len=1/max(1e-6,dx*dx+dy*dy);
 int pad=(kind==1||kind==2);
 for(int i=max(0,int(min(x,x2)-w-11));i<=min(W-1,int(max(x,x2)+w+11));i++)
 for(int j=max(0,int(min(y,y2)-w-11));j<=min(H-1,int(max(y,y2)+w+11));j++){
 double d;
 if(pad){
  if(kind==2)d=hypot(i-(x+x2)*.5,j-(y+y2)*.5)-dx*.5;
  else d=hypot(max(0.,max(x-i,i-x2)),max(0.,max(y-j,j-y2)));
 }else{
 double t=clamp(((i-x)*dx+(j-y)*dy)*len,0.,1.);
 d=hypot(i-x-t*dx,j-y-t*dy)-w;
 }
 if(d>10)continue;
 int p=j*W+i;
 if(ss&&z==1&&d<7)refplane[p]=true;
 if(z==2){
 for(int l=0;l<3;l++)obs[p+l*S].put(n,d);
 if((kind==3&&d<2.51)||(kind!=3&&d<2.7))nov[p]=true;
 }else obs[p+(z==3?2:z)*S].put(n,d);
 if(pad&&d<2)vip[p]=max(vip[p],(float)(2-d));
 }
}
using Pts=vector<int>;
struct Net{string name;int pr;vector<Pts> parts;};
struct Q{int p,g,f; bool operator<(const Q&b)const{return f>b.f;}};
int D(int p,int q){
 int x=abs(X(p)-X(q)),y=abs(Y(p)-Y(q));
 return 10*max(x,y)+4*min(x,y);
}
int lay(int p){return p/S==2?3:p/S;}
void addvia(string name,int x,int y){
 cout<<"v "<<name<<" "<<x*.1<<" "<<y*.1<<" 0.4\n";
 block(id(name),2,x*.1,y*.1,x*.1,y*.1,.4,3);
}
int tw(int p,int n,int m){
 float d=obs[p].get(n);
 if(d<1.62-1e-4)return 0;
 if(d>=m*.05+1.12)return m;
 for(int w:{80,65,50,40,32,25,20,16,13,10})if(w<=m&&d>=w*.05+1.12-1e-4)return w;
 return 0;
}
bool canvia(int p,int n){if(nov[p])return false;for(int k=0;k<3;k++)if(obs[p+k*S].get(n)<3.02)return false;return true;}
bool join(Net& net,Pts& start,Pts& tree,bool ground,int alt){
 int n=id(net.name);stamp++;
 int m=15,pr=net.pr;
 string s=net.name;
 bool dif=pr==6;int mate=dif?id(s.substr(0,s.size()-1)+"P"):0;
 if(s=="B0SW"||s=="B1SW")m=70;
 if(s=="V5"||s=="VIN24"||s=="A1_5V"||s=="A2_5V")m=80;
 if(s=="V1V2")m=55;
 if(s=="GL5"||s=="GL33"||s=="GL12"||s=="SD_VCC")m=36;
 if(s=="V3V3"||ground)m=32;
 if(s.find("CC")!=string::npos)m=22;
 if(dif)m=24;
 int x0=9999,y0=9999,x1=-1,y1=-1,tn=0;
 for(int p:tree){
 if(tw(p,n,m)==0)continue;
 x0=min(x0,X(p));y0=min(y0,Y(p));x1=max(x1,X(p));y1=max(y1,Y(p));tar[p]=stamp;tn++;
 }
 if(!tn&&!ground)return false;
 auto h=[&](int p){
 if(ground)return 0;
 int x=max(0,max(x0-X(p),X(p)-x1)),y=max(0,max(y0-Y(p),Y(p)-y1));
 return int((10*max(x,y)+4*min(x,y))*1.85);
 };
 priority_queue<Q> q;
 static Pts touched;for(int i:touched)cost[i]=INF;touched.clear();
 for(int p:start){
  int w=tw(p,n,m);if(!w)continue;
  q.push({p,0,h(p)});prevv[p]=-1;way[p]=-1;cost[p]=0;widths[p]=w;touched.push_back(p);
 }
 int end=-1;int loops=0,best=INF;bool drillend=false;
 while(!q.empty()){
 auto [p,g,f]=q.top();q.pop();
 if(cost[p]!=g)continue;
 if(f>=best)break;
 if(tar[p]==stamp){end=p;drillend=false;break;}
 if(++loops>450000)break;
 auto push=[&](int u,int ng,int dir,int w){
 if(ng>=cost[u])return;
 if(cost[u]==INF)touched.push_back(u);
 cost[u]=ng;way[u]=dir;prevv[u]=p;widths[u]=w;q.push({u,ng,ng+h(u)});
 };
 for(int j=0;j<8;j++){
  int u=p+dirs[j];
  if(cost[u]<=g+9)continue;
  int w=tw(u,n,m);if(!w)continue;
  w=min(w,tw(p,n,m));if(!w)continue;
  if(u>=2*S&&refplane[u%S]&&!ground&&alt==0)continue;
  int delta=(j%2)?14:10;
  if(way[p]>=0&&way[p]!=j)delta+=26;
  if(w<m)delta+=(m-w)*(m>=45?2:1)/4+5;
  if(u>=2*S)delta+=refplane[u%S]?40:pr==8?5:2;
  if(dif&&mate!=n&&guide[u]==mate)delta-=6;
  if(obs[u].get(n)<2.3)delta+=2;
  push(u,g+delta,j,w);
 }
 int t=p%S;
 if((ground||g+150<best)&&canvia(t,n)){
 int vv=ground?140:(dif?440:275);
 vv+=int(vip[t]*(ground?32:45));
 if(ground){if(g+vv<best){end=p;best=g+vv;drillend=true;}}
 else for(int r=0;r<3;r++)if(r!=p/S&&(alt||r<2||!refplane[t]))push(r*S+t,g+vv,-1,tw(r*S+t,n,m));
 }
 }
 if(end==-1){cerr<<"visits "<<loops<<" ";return false;}
 if(drillend)addvia(s,X(end),Y(end));
 int p=end;
 tree.insert(tree.end(),start.begin(),start.end());
 while(p!=-1){
  tree.push_back(p);
  if(dif&&mate==n)for(int a=-5;a<=5;a++)for(int b=-5;b<=5;b++)if(a*a+b*b<=23)guide[p+a+b*W]=n;
  int u=prevv[p];if(u<0)break;
  if(p/S!=u/S){
   addvia(s,X(p),Y(p));
   for(int l=0;l<3;l++)tree.push_back(p%S+l*S);
   p=u;continue;
  }
  int w=widths[p];
  while(prevv[u]>=0&&way[p]==way[u]&&widths[u]==w){
    tree.push_back(u);
    if(dif&&mate==n)for(int a=-5;a<=5;a++)for(int b=-5;b<=5;b++)if(a*a+b*b<=23)guide[u+a+b*W]=n;
    u=prevv[u];
  }
  cout<<"t "<<s<<" "<<lay(p)<<" "<<w*.01<<" "<<X(p)*.1<<" "<<Y(p)*.1<<" "<<X(u)*.1<<" "<<Y(u)*.1<<"\n";
  block(n,lay(p),X(p)*.1,Y(p)*.1,X(u)*.1,Y(u)*.1,w*.01,0);
  p=u;
 }
 return true;
}
void run(Net net){
 auto &gs=net.parts;bool g=net.name=="GND";Pts tree;
 if(g){
  for(auto&pts:gs)if(pts.size()>1){bool thru=false;for(auto p:pts)if(p>=2*S)thru=true;if(thru){tree.insert(tree.end(),pts.begin(),pts.end());pts.clear();}}
 }else{tree=gs[0];gs[0].clear();}
 for(;;){
  int i=-1,dist=INF;
  for(int j=0;j<gs.size();j++)if(gs[j].size()){
   if(g){i=j;break;}
   for(int p:gs[j])for(int t:tree){
    int w=D(p,t)+((p/S==t/S)?0:50);
    if(w<dist){dist=w;i=j;}
   }
  }
  if(i<0)break;
  if(!join(net,gs[i],tree,g,0)&&!join(net,gs[i],tree,g,1)){
    int a=gs[i][0];cerr<<"MISS "<<net.name<<" "<<X(a)<<" "<<Y(a)<<" "<<a/S<<" to "<<X(tree[0])<<" "<<Y(tree[0])<<"\n";
    tree.insert(tree.end(),gs[i].begin(),gs[i].end());
  }
  gs[i].clear();
 }
}
int main(){
 fill(cost,cost+K,INF);
 for(int i=0;i<K;i++)if(min(min(X(i),1000-X(i)),min(Y(i),800-Y(i)))<5)obs[i].put(-1,0);
 vector<Net> nets;
 string k,n;int z,b;double x,y,u,v,w;
 while(cin>>k>>n){
 if(k=="p"){cin>>z>>x>>y>>u>>v>>b;block(id(n),z,x-u/2,y-v/2,x+u/2,y+v/2,0,b+1);}
 if(k=="t"){cin>>z>>x>>y>>u>>v>>w;block(id(n),z,x,y,u,v,w,0,n.back()=='N'||n.back()=='P');}
 if(k=="v"){cin>>z>>x>>y>>w;block(id(n),2,x,y,x,y,w,3);}
 if(k=="n"){
 int count,pr;cin>>count>>pr;Net net{n,pr};
 for(int j=0;j<count;j++){int sz;cin>>sz;Pts pts;
 for(int i=0;i<sz;i++){int a,c;cin>>a>>c>>z;
 if(z==2)for(int l=0;l<3;l++)pts.push_back(index(a,c,l));
 else pts.push_back(index(a,c,z==3?2:z));
 }net.parts.push_back(pts);}
 nets.push_back(net);
 }
 }
 ifstream fin("order");map<string,float> priority;float val;while(fin>>n>>val)priority[n]=val;
 auto pri=[&](const Net& t){return priority.count(t.name)?priority[t.name]:float(t.pr);};
 stable_sort(nets.begin(),nets.end(),[&](const Net&a,const Net&b){return pri(a)<pri(b);});
 for(auto &t:nets)run(t);
}
