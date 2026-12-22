#include <algorithm>
#include <cmath>
#include <vector>
#include <string>
#include <iostream>
#include <fstream>
#include <cstring>
#include <queue>
#include <sstream>
#include <map>
#include <array>
#include <set>
#include <random>
#include <cassert>
using namespace std;
constexpr int W=1001,H=801,L=W*H,M=L*2,INF=100000000;
int X(int p){return p%W;} int Y(int p){return p%L/W;} int Z(int p){return p/L;}
int flip(int p){return p>=L?p-L:p+L;}
int idx(int x,int y,int z){return x+y*W+z*L;}
int delta[]={1,W+1,W,W-1,-1,-W-1,-W,1-W};
int dist(int a,int b){int x=abs(X(a)-X(b)),y=abs(Y(a)-Y(b));return max(x,y)*10+min(x,y)*4;}
double rad[]={.5,1.15,2.25};
struct Cell{
 short pad[3],occ[3],hist,prox,viaforbid,ownvia;
 short attract;
 void block(int i,int n){if(!pad[i])pad[i]=n;else if(pad[i]!=n)pad[i]=-1;}
 bool free(int i,int n){return !pad[i]||pad[i]==n;}
};
Cell grid[M];
struct Node{int cost,prev,stamp;short dir,w;};
Node memo[M];
struct Step{int p,w;};
struct Pad{int p;bool thru;string key;};
struct Net{
 string name;int id=0,pair=0,priority=0;
 vector<Pad> pads;
 vector<vector<Step>> paths;
 bool bad=true,fail=false;
};
map<string,int> ids;
vector<Net> nets(1);
int netid(string name){
 if(name=="-")return -1;
 if(!ids.count(name)){
  Net n;n.name=name;n.id=nets.size();
  ids[name]=n.id;nets.push_back(n);
 }return ids[name];
}
void input(){
 string key,name,shape;double x,y,w,h,d;int z;
 while(cin>>key>>name>>x>>y>>w>>h>>z>>shape>>d){
   x*=10;y*=10;w*=5;h*=5;d*=5;
   int n=netid(name),center=idx(round(x),round(y),z%2);
   if(key=="Barrier"){grid[center].viaforbid=1;continue;}
   if(key=="J500.A5"||key=="J510.A5"||key=="J400.A5"){}
   else if(n>0 && z==2&&name.size()>3&&name[name.size()-2]=='_'&&(name.back()=='P'||name.back()=='N')){
      nets[n].pads.push_back({center+L,false,key});
   }else if(n>0&&key!="Fixed")nets[n].pads.push_back({center,z==2||key=="J400.A7"||key=="J500.A7"||key=="J510.A7"||key=="J500.A5"||key=="J510.A5"||key=="J400.A5",key});
   double r=(shape=="circle"||shape=="oval")?min(w,h):0;
   for(int i=max(0,int(x-w-7));i<=min(double(W-1),x+w+7);i++)
    for(int j=max(0,int(y-h-7));j<=min(double(H-1),y+h+7);j++){
     double dis=hypot(max(0.,abs(x-i)-w+r),max(0.,abs(y-j)-h+r))-r;
     if(dis>6)continue;
     for(int l=0;l<2;l++)if(z==2||l==z){
      auto &g=grid[idx(i,j,l)];
      for(int a=0;a<3;a++)if(dis<rad[a]+(z==2?(n<0?2.65:(key=="Fixed"||key=="Link")?1.06:1.55):1.09)-1e-5)g.block(a,n);
      if(z==2&&dis<(n<0?5.6:4.2))g.viaforbid=1;
      if(dis<3.2)g.prox++;
     }
    }
 }
 for(int p=0;p<M;p++){
   if(min({X(p),Y(p),W-1-X(p),H-1-Y(p)})<6)for(int i=0;i<3;i++)grid[p].pad[i]=-1;
 }
 for(auto &n:nets){
   auto s=n.name;
   if(n.id==0)continue;
   if(s=="GND"){n.priority=1;continue;}
   string mate=s;
   if(s.size()>2&&s[s.size()-2]=='_'&&(s.back()=='P'||s.back()=='N'))mate.back()=s.back()=='P'?'N':'P';
   else if(s.size()>3&&s.substr(s.size()-2,1)=="D"&&(s.back()=='P'||s.back()=='M'))mate.back()=s.back()=='P'?'M':'P';
   if(mate!=s&&ids.count(mate)){n.priority=5;n.pair=ids[mate];}
   else if(s=="VIN"||s=="DC_RAW"||s=="DC_IN"||s=="+5V"||s=="SW5"||s.find("_VBUS")!=string::npos||s.find("_RAW")!=string::npos||s.find("_SW")!=string::npos||s.find("_PRE")!=string::npos||s.find("_SRC")!=string::npos||s.find("_OUT")!=string::npos)n.priority=4;
   else if(s=="+3V3"||s=="+1V2"||s=="SW33"||s=="SW12")n.priority=3;
   else if(s.find("XT")!=string::npos||s.find("OSC")!=string::npos)n.priority=2;
 }
}
vector<int> offsets[3][3],halo,following;
void init(){
 for(int dx=-10;dx<=10;dx++)for(int dy=-10;dy<=10;dy++){
  double d=hypot(dx,dy);int off=dx+W*dy;
  for(int i=0;i<3;i++)for(int j=0;j<3;j++)
   if(d<rad[i]+rad[j]+1.-.00001)offsets[i][j].push_back(off);
  if(d<4.1)halo.push_back(off);
  if(d>=3.9&&d<=4.4) following.push_back(off);
 }
}
void mark(Net &n,int sign){
 for(auto &path:n.paths)for(auto t:path){
  int p=t.p;
  for(int i=0;i<3;i++)for(int a:offsets[t.w][i])grid[p+a].occ[i]+=sign;
  for(int a:halo)grid[p+a].prox+=sign;
 }
}
void attraction(Net &n,int sign){
 if(n.pair)for(auto &path:nets[n.pair].paths)for(auto t:path)
   for(int a:following)grid[t.p+a].attract+=sign;
}
struct Entry{int score,p,cost;bool operator<(const Entry&o)const{return score>o.score;}};
int stamp=0,pres=10,iter=0;
long long visits=0;
vector<int> tracktree,usedvias;
void viareserve(int p,int a){
 for(int d:offsets[2][2])grid[p%L+d].ownvia+=a;
}
int search(Net &n,Pad src,Pad dst,bool ground,vector<Step> &res){
 ++stamp;
 int net=n.id;
 priority_queue<Entry> q;
 bool ss=n.pair,pwr=n.priority==4,mid=n.priority==3;
 int want=pwr?2:(mid||ss)?1:0;
 int mult=ss?14:13;
 bool superspeed=ss&&n.name[n.name.size()-2]=='_';
 bool common=superspeed&&n.name[n.name.size()-3]>='A';
 bool front=common&&n.name.find("H_TX_")!=0;
 int viaCost=(front||(superspeed&&n.pads.size()==4))?5900:superspeed?1900:ss?460:pwr?430:310;
 auto put=[&](int p,int cost,int prev,int dir,int width){
    Node &a=memo[p];
    if(a.stamp==stamp&&cost>=a.cost)return;
    int h=ground?0:dist(p,dst.p)*mult/10+((Z(p)!=Z(dst.p)&&!dst.thru)?viaCost:0);
    a={cost,prev,stamp,(short)dir,(short)width};
    q.push({cost+h,p,cost});
 };
 auto start=[&](int p){put(p,0,-1,-1,0);};
 if(!ground&&tracktree.size())for(int p:tracktree)start(p);
 else {start(src.p);if(src.thru)start(flip(src.p));}
 int best=INF,end=-1;
 while(!q.empty()){
    auto [score,p,cost]=q.top();q.pop();
    if(score>=best)break;
    auto &a=memo[p];if(cost>a.cost)continue;
    ++visits;
    if(!ground&&((dst.key=="J500.B7"||dst.key=="J510.B7"||dst.key=="J400.B7")?p==dst.p+L:(p==dst.p||(dst.thru&&p%L==dst.p%L)))){end=p;break;}
    int other=flip(p);
    Cell &g=grid[p],&b=grid[other];
    if(g.free(2,net)&&b.free(2,net)&&!g.viaforbid&&!b.viaforbid&&!grid[p%L].ownvia&&a.dir!=8){
        int hit=!!(g.occ[2]||b.occ[2]);
        int vc=cost+(ground?0:viaCost)+hit*pres*5+(g.hist+b.hist)*2+(g.prox+b.prox>0?12:0);
        if(ground){
          if(vc<best){best=vc;end=p;}
        } else put(other,vc,p,8,2);
    }
    for(int i=0;i<8;i++){
      int u=p+delta[i];auto &ng=grid[u];
      if(!ng.free(0,net))continue;
      int cost2=cost+((i&1)?14:10);
      if(memo[u].stamp==stamp&&memo[u].cost<=cost2)continue;
      if(a.dir>=0&&a.dir<8&&a.dir!=i){
        int diff=abs(a.dir-i);diff=min(diff,8-diff);
        cost2+=(diff>1?68:0)+(ss?31:17);
      }
      int width=want;
      while(width>0&&(!ng.free(width,net)||(!ng.occ[width-1]&&ng.occ[width]&&pres>=(ss?48:25))))--width;
      if(width<want)cost2+=(ss?30:pwr?12:4)*(want-width);
      if(ng.occ[width])cost2+=superspeed&&iter<12?pres/4:pres;
      cost2+=(superspeed&&iter<20?ng.hist/5:ng.hist);
      if(ss&&nets[n.pair].paths.size()&&!ng.attract)cost2+=superspeed?40:15;
      if(ng.prox&&!ss)cost2+=pwr?3:1;
      put(u,cost2,p,i,width);
    }
 }
 if(end<0)return -1;
 if(ground){res.push_back({flip(end),2});res.push_back({end,2});}
 for(int u=end;u!=-1;){
    Node &a=memo[u];
    if(a.dir==8){res.push_back({u,2});res.push_back({a.prev,2});}
    else res.push_back({u,a.w});
    u=a.prev;
 }
 return end;
}
void route(Net &n){
 mark(n,-1);n.paths.clear();n.bad=n.fail=false;
 attraction(n,1);
 bool ground=n.name=="GND";
 tracktree.clear();usedvias.clear();
 vector<Pad> un=n.pads;
 auto add=[&](Pad b){tracktree.push_back(b.p);if(b.thru)tracktree.push_back(flip(b.p));};
 if(n.pair&&n.name[n.name.size()-2]=='_'&&n.pads.size()==4&&un[0].key[0]=='J'){
    if(dist(un[0].p,un[1].p)>dist(un[0].p,un[2].p))swap(un[1],un[2]);
 }
 if(ground){for(auto b:un)if(b.thru)add(b);}
 else{
    if(un.empty())return;
    add(un[0]);un.erase(un.begin());
 }
 while(!un.empty()){
    int minval=INF,j=0;
    if(!ground&&!(n.pair&&n.name[n.name.size()-2]=='_'&&n.pads.size()==4))for(int i=0;i<(int)un.size();++i){
      auto b=un[i];for(auto p:tracktree){
        int cost=dist(b.p,p)+((b.thru||Z(b.p)==Z(p))?0:190);
        if(cost<minval){j=i;minval=cost;}
      }
    }
    Pad b=un[j];un.erase(un.begin()+j);
    if(ground&&b.thru)continue;
    if(ground){
      bool close=false;
      for(int v:usedvias)if(dist(v,b.p)<56)close=true;
      if(close){
        for(int v:usedvias)if(dist(v,b.p)<56&&v%L==b.p%L){close=true;break;}else close=false;
        if(close)continue;
      }
    }
    vector<Step> path;
    if(search(n,b,b,ground,path)<0){
       n.fail=true;
       if(iter==0||iter%10==0)cerr<<"failed "<<n.name<<" "<<b.key<<"\n";
       if(!ground)add(b);
       continue;
    }
    if(n.pair&&n.name[n.name.size()-2]=='_'&&n.pads.size()==4)tracktree.clear();
    add(b);
    for(auto t:path){
      if(!n.pair||n.name[n.name.size()-2]!='_')tracktree.push_back(t.p);
      if(t.w==2){usedvias.push_back(t.p);viareserve(t.p,1);}
    }
    n.paths.push_back(move(path));
 }
 for(int v:usedvias)viareserve(v,-1);
 attraction(n,-1);mark(n,1);
}
int countbad(Net &n){
 mark(n,-1);int c=0;
 for(auto &path:n.paths)for(auto t:path){
   auto &g=grid[t.p];
   if(g.occ[t.w]){
     c++;
     g.hist=min<int>(1200,g.hist+18);
     for(int i=0;i<8;i++){
       auto &nb=grid[t.p+delta[i]];
       nb.hist=min<int>(1200,nb.hist+3);
     }
   }
 }
 n.bad=c;mark(n,1);return c;
}
void save(){
 ofstream out("route.tmp");
 for(auto &n:nets)for(auto &path:n.paths){
  out<<n.name;
  for(auto t:path)out<<" "<<X(t.p)<<","<<Y(t.p)<<","<<Z(t.p)<<","<<t.w;
  out<<"\n";
 }
 out.close();rename("route.tmp","route.txt");
}
int main(int argc,char **argv){
 init();input();
 vector<int> order;
 for(int i=1;i<nets.size();i++)order.push_back(i);
 stable_sort(order.begin(),order.end(),[](int a,int b){return nets[a].priority>nets[b].priority;});
 mt19937 rng(argc>1?atoi(argv[1]):12);
 int best=INF;
 if(argc>2){
   ifstream in(argv[2]);string l;
   while(getline(in,l)){
     istringstream str(l);
     string name;str>>name;int id=ids.at(name);
     vector<Step> path;int x,y,z,w;char c;
     while(str>>x>>c>>y>>c>>z>>c>>w)path.push_back({idx(x,y,z),w});
     nets[id].paths.push_back(path);
   }
   for(int id:order){mark(nets[id],1);nets[id].bad=false;}
   for(int i=3;i<argc;i++)nets[ids.at(argv[i])].bad=true;
 }
 for(iter=0;iter<100;iter++){
   pres=argc>2?min(2500,100+iter*55):min(1800,32+iter*18);
   int changed=0;
   for(auto id:order){
     auto &n=nets[id];
     if(n.bad||n.fail||argc<=2&&((iter==1&&n.pair)||(iter%12==10&&n.pair&&n.pads.size()>1&&iter<28))){route(n);changed++;}
   }
   int bad=0,c=0,failures=0;
   for(auto id:order){
     auto &n=nets[id];int v=countbad(n);bad+=!!v;c+=v;
     if(n.fail)failures++;
     if(v&&iter>=25)cerr<<n.name<<"("<<v<<") ";
   }
   cerr<<"iter "<<iter<<" rerouted "<<changed<<" conflicts "<<bad<<"/"<<c<<" fail "<<failures<<" visits "<<visits<<" time "<<double(clock())/CLOCKS_PER_SEC<<endl;
   if(c+failures*100<best){best=c+failures*100;save();}
   if(!bad||!changed)break;
   if(iter>=30&&iter%10==0){
    for(auto id:order)if(nets[id].bad){
      for(auto &path:nets[id].paths) for(auto t:path)if(grid[t.p].hist>150&&iter%20==10){
        for(auto id2:order)if(!nets[id2].bad){
          for(auto &q:nets[id2].paths)for(auto u:q)if(dist(t.p,u.p)<15){nets[id2].bad=true;break;}
        }
      }
    }
   }
   shuffle(order.begin(),order.end(),rng);
 }
}
