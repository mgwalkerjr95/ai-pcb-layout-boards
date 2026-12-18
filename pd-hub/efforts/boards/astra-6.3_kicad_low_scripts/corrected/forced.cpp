#include <sstream>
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
unsigned char mate[M];
int slack[M];int weight=0,viaCost=0;
int dirs[]={1,-1,W,-W,W+1,W-1,-W+1,-W-1};
struct Node{int f,d,p;bool operator<(const Node&b)const{return f>b.f;}};
Path connect(int start,int end,Net&n){
 ++t;priority_queue<Node> q;
 q.push({0,0,start});g[start].stamp=t;g[start].d=0;g[start].prev=-1;
 int lim=0;bool paired=n.n.size()<=5&&n.n.substr(0,3)!="LED"&&n.n.find("_")!=string::npos;
 while(!q.empty()){
  auto [f,d,p]=q.top();q.pop();if(g[p].stamp==-t||g[p].d!=d)continue;
  g[p].stamp=-t;if(++lim>100000)break;
  if((!n.plane&&p==end)||(n.plane&&p/L!=start/L)){
   Path path;while(p>=0){path.push_back(p);int a=g[p].prev;if(a>=0&&a/L!=p/L){path.push_back(p%L+M);for(int o:off[2])g[p%L+M+o].via=p%L+1;}p=a;}return path;
  }
  for(int i=0;i<=8;i++){
   int u=i==8?(p+L)%M:p+dirs[i];auto &a=g[u];
   if(a.stamp==-t)continue;if(a.pad&&a.pad!=n.id)continue;
   int nd=d+(i==8?(n.plane?0:viaCost):i<4?10:14);
   if(a.stamp==t&&a.d<=nd)continue;
   if(i==8){auto &v=g[M+p%L];if((v.pad&&v.pad!=n.id)||(v.via&&v.via!=p%L+1))continue;
    if(v.occ)continue;
   }else if(g[p].prev>=0&&p-g[p].prev!=dirs[i])nd+=32;
   if(paired&&i!=8)nd+=min(13,abs((int)mate[u]-8)*2);
 if(a.occ)continue;if(slack[u])nd+=weight;
   if(a.stamp==t&&a.d<=nd)continue;
   a.stamp=t;a.d=nd;a.prev=p;
   q.push({nd+(n.plane?0:dist(u,end)*(paired?15:12)/10+(u/L!=end/L?500:0)),nd,u});
  }
 }
 cerr<<"failed "<<n.n<<" "<<X(start)<<" "<<Y(start)<<" "<<lim<<endl;return {};
}
void route(Net&n){
 n.paths.clear();n.bad=0;
 bool paired=n.n.size()<=5&&n.n.substr(0,3)!="LED"&&n.n.find("_")!=string::npos;
 if(paired){
 string m=n.n;m.back()=m.back()=='P'?'N':'P';
 fill(mate,mate+M,30);
 for(auto &path:nets[ids.at(m)].paths)for(int p:path)if(p<M)
 for(int dx=-13;dx<=13;dx++)for(int dy=-13;dy<=13;dy++){
 int q=p+dx+dy*W;if(q<0||q>=M)continue;int d=round(sqrt(dx*dx+dy*dy));
 mate[q]=min((int)mate[q],d);
 }
 }
 auto a=n.pads;
 for(int j=n.plane?0:1;j<a.size();j++){
  int s=j,e=0,best=1e8;
  if(!n.plane)for(int i=j;i<a.size();i++)for(int k=0;k<j;k++)if(dist(a[i],a[k])<best){best=dist(a[i],a[k]);s=i;e=k;}
  swap(a[j],a[s]);auto path=connect(a[j],a[e],n);if(path.empty())n.bad++;
  n.paths.push_back(move(path));
 }
 for(auto &path:n.paths)for(int p:path)if(p>=M)for(int o:off[2])g[p+o].via=0;
}
int main(){
 for(int i=-12;i<=12;i++)for(int j=-12;j<=12;j++)for(int k=0;k<3;k++)if(hypot(i,j)<(k==0?4.0:k==1?7.1:10.01))off[k].push_back(i+j*W);
 for(int p=0;p<L;p++){int d=min({X(p),W-X(p),Y(p),H-Y(p)});if(d<12)g[p].pad=g[p+L].pad=-1;if(d<15)g[p+M].pad=-1;}
 string name,ref,pin;double x,y,w,h;int th;vector<int> todo;
 while(cin>>name>>x>>y>>w>>h>>th>>ref>>pin){
  if(!ids.count(name)){int id=ids.size()+1;ids[name]=id;nets[id]={name,id};if(name!="NC")todo.push_back(id);}
  int id=ids[name];auto&n=nets[id];n.plane=name=="GND"||name=="VIN24";
  x*=20;y*=20;w*=10;h*=10;
  int pp=round(x)+W*round(y);if(th<0)pp+=L;if(!(th==1&&n.plane))n.pads.push_back(pp);
  for(int i=max(0,int(x-w-12));i<min(double(W),x+w+12);i++)for(int j=max(0,int(y-h-12));j<min(double(H),y+h+12);j++){
   int p=i+j*W;double d=hypot(max(0.,abs(i-x)-w),max(0.,abs(j-y)-h));
   if(d<(th==1?7:6.0-1e-6)){int &v=g[p+M].pad;v=th==1||(v&&v!=id)?-1:id;}
   if(d<(th&&pin=="-"?5.5:3.05))for(int z=th<0;z<=abs(th);z++){auto &v=g[p+z*L].pad;v=v&&v!=id?-1:id;}
  }
 }
 for(int x:{1000,1140,1600})for(int i=x-74;i<=x+74;i++)for(int j=1;j<=122;j++){
 int p=i+W*(x==1000?j:H-j);g[p+M].pad=-1;if(abs(i-x)<=72&&j<=120)g[p].pad=-1;
 }

 ifstream input("tracks");string ln;
 while(getline(input,ln)){istringstream is(ln);string a;is>>a;int k=ids[a];auto &n=nets[k];Path path;int p;while(is>>p)path.push_back(p);n.paths.push_back(path);}
 for(int i:todo)plot(nets[i],1);
 auto len=[](const Net& n){double l=0;set<int>vias;for(auto &a:n.paths)for(int j=1;j<a.size();j++){
 int u=a[j-1],v=a[j];if(v>=M)vias.insert(v);else if(u<M)l+=hypot(X(u)-X(v),Y(u)-Y(v));
 }return l+32*vias.size();};

 viaCost=500;weight=1;
 for(string name:{"ST0_N","STX_N","U1T_P","U2R_P"}){
 Net &n=nets[ids.at(name)];plot(n,-1);auto orig=n;
 string m=name;m.back()=m.back()=='P'?'N':'P';
 double target=len(nets[ids.at(m)]);if(name.substr(0,2)=="ST")target+=len(nets[ids[name=="ST0_N"?"STX_P":"ST0_P"]])-len(nets[ids[name=="ST0_N"?"STX_N":"ST0_N"]]);
 double best=abs(len(n)-target);Net final=n;
 for(int idx=0;idx<orig.paths.size();idx++){
 auto path=orig.paths[idx];if(path.size()<30)continue;
 int first=path.front(),last=path.back();
 for(int u=-40;u<=40;u+=4)for(int v=-40;v<=40;v+=4){
 int mid=((first%L+last%L)/2);mid=(X(first)+X(last))/2+((Y(first)+Y(last))/2)*W+L+u+v*W;
 if(g[mid].occ||g[mid].pad)continue;
 n=orig;n.paths[idx].clear();
 for(auto&a:n.paths)for(int p:a)if(p>=M)for(int o:off[2])g[p+o].via=p%L+1;
 auto a=connect(first,mid,n);auto b=connect(mid,last,n);
 for(auto* q:{&a,&b})for(int p:*q)if(p>=M)for(int o:off[2])g[p+o].via=0;
 for(auto&q:n.paths)for(int p:q)if(p>=M)for(int o:off[2])g[p+o].via=0;
 if(!a.size()||!b.size())continue;
 b.insert(b.end(),a.begin()+1,a.end());set<int>seen;
 bool good=true;
 for(int i=0;i<b.size();i++){if(!seen.insert(b[i]).second)good=false;
 for(int j=i+8;j<b.size();j++)if(b[i]/L==b[j]/L&&dist(b[i],b[j])<42)good=false;}
 if(!good)continue;
 n.paths[idx]=b;double diff=abs(len(n)-target);if(diff<best){best=diff;final=n;}
 }
 }
 n=final;plot(n,1);cerr<<name<<" skew "<<best/20<<endl;
 }
 for(int id:todo)for(auto &path:nets[id].paths){cout<<nets[id].n;for(int p:path)cout<<" "<<p;cout<<"\n";}
}
