#include <sstream>
#include <iostream>
#include <fstream>
#include <vector>
#include <queue>
#include <cmath>
#include <map>
#include <algorithm>
#include <string>
#include <set>
using namespace std;
const int X=1001,Y=801,M=X*Y,L=3,N=M*L;
int x(int p){return p%X;}int y(int p){return p%M/X;}
int dist(int p,int q){int a=abs(x(p)-x(q)),b=abs(y(p)-y(q));return 10*max(a,b)+4*min(a,b);}
struct Node{int aura=0,fix=0,occ=0,hist=0,stamp=0,cost=0,prev=0,goal=0,near=0;};
Node t[N],v[M];int haloCost=8,pairCost=7,bend=30,viaCost=500;int ptid[N];int own[M],run,iter,pen;
struct Net{string name;int id;vector<int>pads;vector<vector<int>> paths;vector<int>vias;bool diff,power;};
map<string,Net> nets;
void block(Node& a,int id){if(!a.fix)a.fix=id;else if(a.fix!=id)a.fix=-1;}
vector<int> disk(int r){vector<int>w;for(int j=-r;j<=r;j++)for(int i=-r;i<=r;i++)if(i*i+j*j<r)w.push_back(i+j*X);return w;}
auto tr=disk(4),tv=disk(15),vv=disk(31),vo=disk(25),closeby=disk(27),halo=disk(13),small=disk(9),viahalo=disk(23),wide=disk(50);
void mark(Net& n,int d){
 for(auto& path:n.paths)for(int p:path){
  for(int a:tr)t[p+a].occ+=d;
  if(n.diff||n.power)for(int a:halo)t[p+a].aura+=d;
  else for(int a:small)t[p+a].aura+=d;
  for(int a:tv)v[p%M+a].occ+=d;
 }
 for(int p:n.vias){
  for(int a:tv)for(int l=0;l<L;l++)t[p+l*M+a].occ+=d;
  for(int a:vv)v[p+a].occ+=d;
  for(int a:viahalo)for(int l=0;l<L;l++)t[p+l*M+a].aura+=d;
 }
}
struct Q{int h,p,c;bool operator<(const Q&o)const{return h>o.h;}};
const int step[]={1,-1,X,-X,1+X,1-X,-1+X,-1-X};
bool route(Net&n,int src,int dst,vector<int>&tree,bool ground){
 run++;priority_queue<Q> q;
 int id=n.id;bool diff=n.diff;
 auto heur=[&](int p){return ground?0:dist(p,dst)*(n.power?8:10)/10;};
 if(!ground)for(int p:tree)t[p].goal=run;
 auto offer=[&](int p,int prev,int cost){
  Node& a=t[p];if(a.fix&&a.fix!=id)return;
  if(a.stamp==run&&a.cost<=cost)return;
  a.stamp=run;a.cost=cost;a.prev=prev;
  q.push({cost+(a.goal==run?0:heur(p)),p,cost});
 };
 offer(src,-1,0);int end=-1;
 while(!q.empty()){
  auto [h,p,c]=q.top();q.pop();Node &a=t[p];if(c!=a.cost)continue;
  int u=p%M;auto &b=v[u];int layer=p/M;
  if(a.goal==run){end=p;break;}
  if(ground&&(!b.fix||b.fix==id)&&!own[u]&&!b.occ&&!b.hist){end=p;break;}
  if(ground&&own[u]==id){end=p;break;}
  if(ground&&dist(src,p)>1300)continue;
  for(int i=0;i<8;i++){
   int j=p+step[i];auto &f=t[j];if(f.fix&&f.fix!=id)continue;
   int k=i<4?10:14;
   if(layer==2)k+=diff?100000:n.power?-3:6;
   if(f.near==id)k-=pairCost;
   if(f.aura)k+=diff?haloCost:n.power?8:4;
   if(a.prev>=0&&p-a.prev!=step[i])k+=diff?bend:16;
   k+=f.hist+(f.occ?pen:0);
   offer(j,p,c+k);
  }
  if(!ground&&ptid[u]==id)for(int l=0;l<L;l++)if(l!=layer)offer(u+l*M,p,c+32);
  if(!ground&&!b.fix&&(!own[u]||own[u]==id)){
   int k=own[u]==id?0:(diff?viaCost:360)+b.hist+(b.occ?pen*3:0);
   for(int l=0;l<L;l++)if(l!=layer)offer(u+l*M,p,c+k);
  }
 }
 if(end<0){cerr<<" failed "<<n.name<<" "<<x(src)<<" "<<y(src)<<"\n";return false;}
 vector<int> path;
 auto via=[&](int u){if(own[u]==id||ptid[u]==id)return;n.vias.push_back(u);for(int a:vo)if(own[u+a]!=id)own[u+a]=-1;own[u]=id;};
 if(ground)via(end%M);
 for(int p=end;p>=0;p=t[p].prev){
  path.push_back(p);tree.push_back(p);if(t[p].prev>=0&&p/M!=t[p].prev/M)via(p%M);
 }
 n.paths.push_back(move(path));return true;
}
void rebuild(Net& n){
 n.paths.clear();n.vias.clear();vector<int> tree;auto todo=n.pads;
 if(n.diff){
  auto m=n.name;m.back()=m.back()=='P'?'N':'P';for(auto &path:nets[m].paths)for(int p:path)for(int a:closeby)t[p+a].near=n.id;
 }
 if(n.name=="GND"){
  for(int p:todo)route(n,p,p,tree,true);
 }else{
 tree.push_back(todo.back());todo.pop_back();
 while(!todo.empty()){
  int best=1e9,k=0,d=0;
  for(int i=0;i<todo.size();i++)for(int p:tree){int b=dist(p,todo[i])+(p/M?170:0);if(b<best)best=b,k=i,d=p;}
  int s=todo[k];todo.erase(todo.begin()+k);route(n,s,d,tree,false);
 }
 }
 for(int p:n.vias)for(int a:vo)own[p+a]=0;
}
int main(){
 for(int p=0;p<M;p++)if(x(p)<6||x(p)>994||y(p)<6||y(p)>794){for(int l=0;l<L;l++)t[p+l*M].fix=-1;v[p].fix=-1;}
 string s,r,k;double a,b,w,h;int th;
 while(cin>>s>>a>>b>>w>>h>>th>>r>>k){
  auto&n=nets[s];if(!n.id){n.id=nets.size();n.name=s;n.diff=s.size()>2&&s[s.size()-2]=='_';n.power=set<string>{"5V1","24V","1V2","3V3","VBUS1","VBUS2","P1OUT","P2OUT","A1V","A2V"}.count(s);}
  int id=s=="-"?-1:n.id;
  if(th&&id>0)ptid[int(round(a*10)+X*round(b*10))]=id;
  if(id>0&&!(s=="GND"&&th))n.pads.push_back(round(a*10)+X*round(b*10));
  if(r[0]=='H')w=h=6.5;
  for(int j=max(0,int((b-h/2-1)*10));j<=min(800,int((b+h/2+1)*10));j++)for(int i=max(0,int((a-w/2-1)*10));i<=min(1000,int((a+w/2+1)*10));i++){
   int p=i+j*X;double d=hypot(max(0.,abs(i*.1-a)-w/2),max(0.,abs(j*.1-b)-h/2));
   if(d<.23)for(int l=0;l<(th?L:1);l++)t[p+l*M].aura++;
   if(d<(k=="x"?.37:.159))for(int l=0;l<(th?L:1);l++)block(t[p+l*M],id);
   if(d<(k=="x"?.53:.326))v[p].fix=-1;
  }
 }
 vector<Net*> order;
 for(auto &[s,n]:nets)if(n.pads.size())order.push_back(&n);
 stable_sort(order.begin(),order.end(),[](auto a,auto b){return (a->name=="GND"?0:a->diff?1:a->power?3:2)<(b->name=="GND"?0:b->diff?1:b->power?3:2);});
 for(int i=1;i<order.size();i++)if(order[i]->diff&&order[i]->name.back()=='P')swap(order[i],order[i-1]);
 ifstream resume("resume");string line;
 while(getline(resume,line)){istringstream ss(line);string key;ss>>key;auto&n=nets[key];ss>>ws;if(ss.peek()=='v'){char b;int j;ss>>b>>j;n.vias.push_back(j);}else{vector<int> path;int j;while(ss>>j)path.push_back(j);n.paths.push_back(path);}}
 for(auto n:order)mark(*n,1);

 auto length=[](Net&n){double sum=0;
 for(auto&p:n.paths)for(int i=1;i<p.size();i++)sum+=p[i]/M==p[i-1]/M?dist(p[i],p[i-1])*.01:1.53;
 return sum;};
 pen=1000000;
 for(int pass=0;pass<2;pass++)for(auto z:order)if(z->diff){
  auto&n=*z;auto key=n.name;key.back()=key.back()=='P'?'N':'P';auto&mate=nets[key];
  double other=length(mate);
  auto score=[&](Net& cand){
   if(cand.paths.size()!=cand.pads.size()-1)return 1e8;
   double len=length(cand);
   double cost=len+2.8*cand.vias.size()+3.1*abs(len-other)+1.6*abs(int(cand.vias.size())-int(mate.vias.size()));
   for(auto&path:cand.paths){int d=0;
    for(int i=0;i<path.size();i++){
     auto &a=t[path[i]];if(a.occ||path[i]/M==2)return 1e8;
     cost+=(a.aura?.089:0)+(a.near==n.id?0:.092);
     if(i>0){int j=path[i]-path[i-1];if(d&&j!=d)cost+=.18;d=j;}
    }}
   for(int p:cand.vias)if(v[p].occ)return 1e8;
   return cost;};
  mark(n,-1);
  for(auto&path:mate.paths)for(int p:path)for(int a:closeby)t[p+a].near=n.id;
  Net best=n;double low=score(n);
  for(int k=0;k<6;k++){
   pairCost=k%2?9:2;haloCost=k/2==0?3:k/2==1?12:17;bend=k/2==1?17:36;viaCost=k/2==0?210:690;
   if(k==2)reverse(n.pads.begin(),n.pads.end());
   if(k==4)rotate(n.pads.begin(),n.pads.begin()+1,n.pads.end());
   rebuild(n);double c=score(n);
   if(c<low){low=c;best=n;}
  }
  n=best;mark(n,1);
 }
 ofstream out("optimized");
 for(auto z:order){auto&n=*z;
 for(auto&path:n.paths){out<<n.name;for(int p:path)out<<" "<<p;out<<"\n";}
 for(int p:n.vias)out<<n.name<<" v "<<p<<"\n";}
}
