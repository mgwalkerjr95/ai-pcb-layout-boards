#include <iostream>
#include <vector>
#include <string>
#include <fstream>
#include <algorithm>
#include <map>
#include <set>
#include <cmath>
#include <queue>
#include <random>
using namespace std;
const int W=2000,H=1600,L=W*H,M=L*2;
struct Cell{int pad=0,d=0,prev=0,hist=0,occ=0,stamp=0,via=0;};Cell g[L*3];
int X(int p){return p%W;}int Y(int p){return p%L/W;}
int dist(int a,int b){int x=abs(X(a)-X(b)),y=abs(Y(a)-Y(b));return 10*max(x,y)+4*min(x,y);}
using Path=vector<int>;
struct Net{string n;int id;vector<int> pads;vector<Path> paths;int bad=0;bool plane=false;};
map<string,int> ids;Net nets[500];vector<int> off[3];int t=0,iter;
void stamp(int p,int v){
 if(p>=M){for(int o:off[2])g[p+o].occ+=v;for(int o:off[1]){g[p-M+o].occ+=v;g[p-L+o].occ+=v;}}
 else{for(int o:off[0])g[p+o].occ+=v;for(int o:off[1])g[p%L+M+o].occ+=v;}
}
void plot(Net&n,int v){for(auto &path:n.paths)for(auto p:path)stamp(p,v);}
int dirs[]={1,-1,W,-W,W+1,W-1,-W+1,-W-1};
struct Node{int f,d,p;bool operator<(const Node&b)const{return f>b.f;}};
Path connect(int start,int end,Net&n){
 ++t;priority_queue<Node> q;
 q.push({0,0,start});g[start].stamp=t;g[start].d=0;g[start].prev=-1;
 int lim=0;
 while(!q.empty()){
  auto [f,d,p]=q.top();q.pop();if(g[p].d!=d)continue;
  if(++lim>1250000)break;
  if(p==end||(n.plane&&p>=L)){
   Path path;while(p>=0){path.push_back(p);int a=g[p].prev;if(a>=0&&a/L!=p/L){path.push_back(p%L+M);for(int o:off[2])g[p%L+M+o].via=p%L+1;}p=a;}return path;
  }
  for(int i=0;i<=8;i++){
   int u=i==8?(p+L)%M:p+dirs[i];auto &a=g[u];
   if(a.pad&&a.pad!=n.id)continue;
   int nd=d+(i==8?(n.plane?0:680):i<4?10:14);
   if(a.stamp==t&&a.d<=nd)continue;
   if(i==8){auto &v=g[M+p%L];if(v.pad||(v.via&&v.via!=p%L+1))continue;
    nd+=v.hist+(v.occ?600+iter*150:0);
   }else if(g[p].prev>=0&&p-g[p].prev!=dirs[i])nd+=32;
   nd+=a.hist+(a.occ?28+iter*14:0);
   if(a.stamp==t&&a.d<=nd)continue;
   a.stamp=t;a.d=nd;a.prev=p;
   q.push({nd+(n.plane?0:dist(u,end)*12/10+(u>=L?500:0)),nd,u});
  }
 }
 cerr<<"failed "<<n.n<<" "<<X(start)<<" "<<Y(start)<<" "<<lim<<endl;return {};
}
void route(Net&n){
 n.paths.clear();n.bad=0;auto a=n.pads;
 for(int j=n.plane?0:1;j<a.size();j++){
  int s=j,e=0,best=1e8;
  if(!n.plane)for(int i=j;i<a.size();i++)for(int k=0;k<j;k++)if(dist(a[i],a[k])<best){best=dist(a[i],a[k]);s=i;e=k;}
  swap(a[j],a[s]);auto path=connect(a[j],a[e],n);if(path.empty())n.bad++;
  n.paths.push_back(move(path));
 }
 for(auto &path:n.paths)for(int p:path)if(p>=M)for(int o:off[2])g[p+o].via=0;
}
int main(){
 for(int i=-12;i<=12;i++)for(int j=-12;j<=12;j++)for(int k=0;k<3;k++)if(hypot(i,j)<(k==0?4.5:k==1?7.8:11.2))off[k].push_back(i+j*W);
 for(int p=0;p<L;p++){int d=min({X(p),W-X(p),Y(p),H-Y(p)});if(d<12)g[p].pad=g[p+L].pad=-1;if(d<15)g[p+M].pad=-1;}
 string name,ref,pin;double x,y,w,h;int th;vector<int> todo;
 while(cin>>name>>x>>y>>w>>h>>th>>ref>>pin){
  if(!ids.count(name)){int id=ids.size()+1;ids[name]=id;nets[id]={name,id};if(name!="NC")todo.push_back(id);}
  int id=ids[name];auto&n=nets[id];n.plane=name=="GND"||name=="VIN24";
  x*=20;y*=20;w*=10;h*=10;
  int pp=round(x)+W*round(y);if(!(th&&n.plane))n.pads.push_back(pp);
  for(int i=max(0,int(x-w-12));i<min(double(W),x+w+12);i++)for(int j=max(0,int(y-h-12));j<min(double(H),y+h+12);j++){
   int p=i+j*W;double d=hypot(max(0.,abs(i-x)-w),max(0.,abs(j-y)-h));
   if(d<6.8)g[p+M].pad=-1;
   if(d<(th&&pin=="-"?5.5:3.4))for(int z=0;z<=th;z++){auto &v=g[p+z*L].pad;v=v&&v!=id?-1:id;}
  }
 }
 mt19937 rng(7);set<int> dirty(todo.begin(),todo.end());
 for(iter=0;iter<32;iter++){
  shuffle(todo.begin(),todo.end(),rng);
  for(int id:todo)if(dirty.count(id)){auto &n=nets[id];plot(n,-1);route(n);plot(n,1);}
  dirty.clear();int conflicts=0;
  ofstream out("tracks.new");
  for(int id:todo){auto&n=nets[id];plot(n,-1);if(n.bad)dirty.insert(id);
   for(auto&path:n.paths){out<<n.n;for(int p:path){
    out<<" "<<p;
    if(g[p].occ){dirty.insert(id);conflicts++;g[p].hist+=p>=M?500:65;}
   }out<<"\n";}
   plot(n,1);
  }
  out.close();rename("tracks.new","tracks");cerr<<iter<<" : "<<dirty.size()<<" nets, "<<conflicts<<endl;
  if(dirty.empty())break;
 }
}
