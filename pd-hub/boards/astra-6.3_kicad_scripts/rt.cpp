#include <algorithm>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <fstream>
#include <vector>
#include <queue>
#include <map>
#include <set>
#include <string>
#include <tuple>
using namespace std;
constexpr int W=1001,H=801,A=W*H,K=A*3;
map<string,int> ids;
string nm[600];
int id(string n){if(!ids.count(n)){int k=ids.size()+1;ids[n]=k;nm[k]=n;}return ids[n];}
struct Pt{double x,y;int z;int key(){return round(x*10)+W*round(y*10)+A*z;}};
struct Pad:Pt{double w,h;string r,p;};
vector<Pad> pads[600];
struct Ob{
 short a=0,b=0;float da=20,db=20;
 void add(float d,int n){
 if(d>=db)return;
 if(n==a){da=min(da,d);return;}
 if(d<da){db=da;b=a;da=d;a=n;}else {db=d;b=n;}}
 float dist(int n){return a==n?db:da;}
} ob[K];
float dv[A],via[A];int zone[A],pref[K];
int X(int k){return k%W;}int Y(int k){return k%A/W;}int Z(int k){return k/A;}
struct Seg{int n;double x,y,u,v;int z;double w;};
vector<Seg> tracks;
int power(int n){auto s=nm[n];if(s=="JACK")return 4;if(s=="VIN24"||s=="V5"||s=="V12"||s=="SW5"||s.substr(0,3)=="RAW"||s.substr(0,3)=="REG"||s.substr(0,3)=="SRC"||s.substr(0,2)=="IS"||s=="VBUS1"||s=="VBUS2"||s=="A1V"||s=="A2V"||s=="A1SW"||s=="A2SW")return 3;
 if(s=="GND"||s=="V33"||s=="SD5"||s=="SD_VDD"||s.substr(0,3)=="SWV")return 2;return 0;}
bool pairnet(int n){auto s=nm[n];return s.size()>=3&&s[s.size()-2]=='_'&&(s.back()=='P'||s.back()=='N');}
void draw(Seg s,bool pad=false,bool circ=false,bool fixed=false){
 int n=s.n,z=s.z;
 double x=s.x,y=s.y,u=s.u,v=s.v,w=s.w/2;
 double l2=pow(u-x,2)+pow(v-y,2);bool vp=z==4;
 double r=1.45+w;
 if(!pad)tracks.push_back(s);
 for(int j=max(0,int((min(y,v)-r)*10));j<=min(H-1,int((max(y,v)+r)*10+1));j++)
 for(int i=max(0,int((min(x,u)-r)*10));i<=min(W-1,int((max(x,u)+r)*10+1));i++){
 double a=i*.1,b=j*.1;
 double t=l2<1e-8?0:clamp(((a-x)*(u-x)+(b-y)*(v-y))/l2,0.,1.);
 double d=pad&&!circ?hypot(max({x-a,a-u,0.}),max({y-b,b-v,0.})):hypot(a-x-t*(u-x),b-y-t*(v-y))-w;
 int k=i+j*W;
 if(pad||vp)dv[k]=min(dv[k],float(d));
 if(z>2&&w!=.175||vp)via[k]=min(via[k],float(d));
 for(int h=0;h<3;h++)if(h==z||z>2){
 int m=k+h*A;
 ob[m].add(d,n);
 if(!pad&&pairnet(n)&&nm[n].back()=='P'&&d<.75){
  int nn=id(nm[n].substr(0,nm[n].size()-1)+"N");
  if(abs(d-.295)<.045)pref[m]=nn;else if(pref[m]!=nn)pref[m]=-nn;
 }
 }
 }
}
double vsize=.35;
bool viaok(int k,int n){
 k%=A;
 if(via[k]<.286)return false;
 for(int i=0;i<3;i++)if(ob[k+i*A].dist(n)<.278)return false;
 return true;
}
bool soft=false; int occ[K],voc[A],hist[K],vhist[A],pen=15;
struct Wire{int n;vector<int> path,add,vadd,vias;};
vector<Wire> wire[600];
int dirs[]={1,-1,W,-W,1+W,1-W,W-1,-W-1};
int closed[K],cost[K],prevv[K],seen[K],step=0;
bool goal[K];
struct Node{int k,c,t;bool operator<(const Node&b)const{return t==b.t?c<b.c:t>b.t;}};
vector<int> findpath(Pad p,Pad q,int n,int pl,int mode){
 step++;priority_queue<Node> qu;
 bool hi=pairnet(n);int pw=power(n);
 int start=p.key(),target=q.key();
 int dest=target%A;int tx=X(dest),ty=Y(dest);
 auto heur=[&](int k){
 if(pl){
 if(pl==1)return 0;
 int a=X(k),b=Y(k);
 if(n==4)return 10*(max({406-a,a-844,0})+max({266-b,b-474,0}));
 if(n==3)return 9*min(max(0,606-b),max({406-a,176-b,0}));
 return 0;
 }
 int a=abs(X(k)-tx),b=abs(Y(k)-ty);
 return (10*max(a,b)+4*min(a,b))*16/10;
 };
 auto add=[&](int k,int last,int c){
 if(closed[k]==step||seen[k]==step&&cost[k]<=c)return;
 seen[k]=step;cost[k]=c;prevv[k]=last;qu.push({k,c,c+heur(k)});
 };
 if(p.z==2){add(start-A,-1,0);add(start-2*A,-1,0);}
 else add(start,-1,0);
 int best=1e9,end=-1;int visits=0;
 while(qu.size()){
 auto [k,c,f]=qu.top();qu.pop();
 if(c!=cost[k]||closed[k]==step)continue;closed[k]=step;
 if(f>=best)break;
 if(++visits>(mode?2400000:300000))break;
 if(pl){
 if(goal[k]){best=c;end=k;break;}
 if((pl==1||zone[k%A]==n)&&viaok(k,n)){
 int cc=c+(soft?(pen*min(voc[k%A],3)+vhist[k%A]):0)+(dv[k%A]<.175?54:15);
 if(cc<best){best=cc;end=k;}
 }
 }else if(k==target||(q.z==2&&k%A==dest)){end=k;break;}
 int x=X(k),y=Y(k);
 for(int j=0;j<8;j++){
 int h=k+dirs[j];
 if(X(h)<4||X(h)>996||Y(h)<4||Y(h)>796)continue;
 if(seen[h]==step&&cost[h]<=c+10)continue;
 float d=ob[h].dist(n);
 if(d<.161)continue; if(soft&&d<.15)continue;
 int dc=j<4?10:14;
 if(prevv[k]>=0&&k-prevv[k]!=dirs[j])dc+=hi?16:9;
 if(Z(k)==2)dc+=(mode?7:25)+((x>390&&x<840&&y>250&&y<480)?28:0);
 if(hi){
 if(d<.218)dc+=18;
 if(d<.28)dc+=4;
 if(nm[n].back()=='N')dc+=pref[h]==n?0:(pref[h]==-n?9:13);
 else if(d<.57)dc+=5;
 }else if(pw>=2){
 if(d<.26)dc+=pw==3?20:5;
 if(d<.41&&pw>=3)dc+=12;
 if(d<.61&&pw>=3)dc+=7;
 }else if(d<.189)dc+=1;
 if(ob[h].a!=n&&pairnet(ob[h].a)&&d<.31)dc+=6;
 if(soft)dc+=pen*min(occ[h],2)+hist[h];add(h,k,c+dc);
 }
 if((prevv[k]<0||Z(prevv[k])==Z(k))&&viaok(k,n)){
 for(int zz=0;zz<3;zz++)if(zz!=Z(k)&&(!hi||zz<2)&&(mode||zz<2||(!hi&&!pw))){
 int h=k%A+zz*A;
 add(h,k,c+(soft?(pen*min(voc[k%A],3)+vhist[k%A]):0)+(hi?430:255)+(dv[k%A]<.175?100:0));
 }
 }
 }
 vector<int> path;
 for(int k=end;k>=0;k=prevv[k])path.push_back(k);
 reverse(path.begin(),path.end());return path;
}
double width(int k,int n){
 double d=ob[k].dist(n);
 d=min(d,.1*min({X(k),1000-X(k),Y(k),800-Y(k)})-.2);
 double m=2*(d-.110);
 if(pairnet(n))return m>=.22?.22:m>=.16?.16:.1;
 int pw=power(n);
 if(pw>=4&&m>=2.5)return 2.5;
 if(pw>=3&&m>=1.5)return 1.5;
 if(pw>=3&&m>=1.)return 1.;
 if(pw>=2&&m>=.65)return .65;
 if(pw>=2&&m>=.4)return .4;
 if(pw>=2&&m>=.26)return .26;
 return m>=.15&&pw?.15:.1;
}
void doVia(int k,int n){
 draw({n,.1*X(k),.1*Y(k),.1*X(k),.1*Y(k),4,vsize});
}
vector<int> marks;
void mark(int k){goal[k]=true;marks.push_back(k);}
void track(vector<int> &v,int n,int pl){
 if(soft){
 Wire w;w.n=n;w.path=v;
 if(pl&&!goal[v.back()])w.vias.push_back(v.back()%A);
 for(int i=1;i<v.size();i++)if(Z(v[i-1])!=Z(v[i]))w.vias.push_back(v[i]%A);
 auto occupy=[&](int k,bool via){
  int r=via?5:3;
  for(int x=-r;x<=r;x++)for(int y=-r;y<=r;y++){
   int d=x*x+y*y;
   int h=k+x+y*W;
   if(d<(via?11:4)){
    if(via)for(int z=0;z<3;z++)w.add.push_back(h%A+z*A);
    else w.add.push_back(h);
   }
   if(d<(via?21:11))w.vadd.push_back(h%A);
  }
 };
 for(int k:v)occupy(k,false);
 for(int k:w.vias)occupy(k,true);
 if(pl){for(int k:w.vias)for(int z=0;z<3;z++)mark(k+z*A);for(int k:v)mark(k);}
 wire[n].push_back(move(w));return;
 }
 if(pl&&!goal[v.back()]){doVia(v.back(),n);for(int z=0;z<3;z++)mark(v.back()%A+z*A);}
 int a=0;
 if(pl)for(auto k:v)mark(k);
 while(a+1<v.size()){
 int k=v[a],d=v[a+1]-k;
 if(abs(d)>=A){doVia(k,n);a++;continue;}
 int b=a+1;
 double w=min(width(k,n),width(k+d,n));
 while(b+1<v.size()&&v[b+1]-v[b]==d&&min(width(v[b],n),width(v[b+1],n))==w)b++;
 int h=v[b];draw({n,X(k)*.1,Y(k)*.1,X(h)*.1,Y(h)*.1,Z(k),w});a=b;
 }
}
int main(){
 fill_n(dv,A,100.);fill_n(via,A,100.);
 string t,r,p;
 int z,o;double x,y,w,h;int g=id("GND"),vin=id("VIN24"),v5=id("V5"),v12=id("V12");
 for(int i=0;i<A;i++){
 double x=.1*X(i),y=.1*Y(i);
 if(x<.8||x>99.2||y<.8||y>79.2)via[i]=-1;
 if(y<16.4||(x<39.4&&y<59.4)||(x>76.6&&y<24.4))zone[i]=vin;
 else if(x>40.6&&x<84.4&&y>(x>51?29.6:26.6)&&y<47.4)zone[i]=v12;
 else if((y>60.6||(x>40.6&&y>17.6))&&(x>85.6||y>48.6||y<25.4||(x>52.6&&y<28.4))&&(x<75.4||y>25.6))zone[i]=v5;
 }
 while(cin>>t>>r>>p>>x>>y>>w>>h>>z>>o){
 int n=id(t);
 if(t!="-"){
 if((t=="SRC1"||t=="SRC2"||t=="IS1"||t=="IS2"||t=="VBUS1"||t=="VBUS2")&&r[0]=='U'){
   int alias=id(t+"s");pads[alias].push_back({x,y,z,w,h,r,p});
 }else pads[n].push_back({x,y,z,w,h,r,p});}
 if(r[0]=='H')w=h=6.4;if(p=="."){w+=.28;h+=.28;}
 double rad=o?min(w,h)*.5:0;
 draw({n,x-w/2+rad,y-h/2+rad,x+w/2-rad,y+h/2-rad,z==2?3:z,rad*2},true,o);
 }
 for(int n=1;n<=ids.size();n++)for(auto a:pads[n]){
 if((a.r=="J5"||a.r=="J6")&&(a.p=="A5"||a.p=="B5") || (a.r=="D18"||a.r=="D19")&&a.p=="2" || (a.r=="D31"||a.r=="D33")&&a.p=="2" || (a.r=="U14"||a.r=="U11")&&(a.p=="16"||a.p=="17")) {
 double px=round(a.x*10)/10,py=round(a.y*10)/10;
 draw({n,px,py,px,py,3,.35},true,true);
 }}
 ifstream in("fixed");set<int> done;
 while(in>>t>>x>>y>>w>>h>>z>>o){break;}
 in.close();in.open("fixed");double ww;
 while(in>>t>>x>>y>>w>>h>>z>>ww){draw({id(t),x,y,w,h,z,ww},false,false,true);done.insert(id(t));}
 vector<pair<double,int>> order;
 map<string,int> override;ifstream pri("prior");int num;
 while(pri>>t>>num)override[t]=num;
 for(auto &[s,n]:ids){
 if(done.count(n)||pads[n].empty())continue;
 if(s.back()=='s'){
 auto &ls=pads[id(s.substr(0,s.size()-1))];
 for(auto a:ls)if((a.r[0]=='R'&&s.substr(0,3)!="SRC"&&a.w>=1.2)||(s.substr(0,3)=="SRC"&&a.r[0]=='Q'&&a.p=="2")){
 pads[n].push_back(a);break;
 }
 }
 double len=0;
 for(auto a:pads[n])for(auto b:pads[n])len=max(len,hypot(a.x-b.x,a.y-b.y));
 double pr=pairnet(n)?(80+len+(s.back()=='P'?0:.01)):(power(n)==3||s=="JACK")?30:(s.find("XI")!=string::npos||s.find("XO")!=string::npos)?120:300+len;
 if(pairnet(n)){double mx=0;int nn=id(s.substr(0,s.size()-1)+"P");for(auto a:pads[nn])for(auto b:pads[nn])mx=max(mx,hypot(a.x-b.x,a.y-b.y));pr=80+mx+(s.back()=='P'?0:.01);}
 if(n==vin||n==v5)pr=108;if(n==v12)pr=140;if(n==g)pr=390;if(s=="V33")pr=385;
 if(s.back()=='s')pr=222;if(override.count(s))pr=override[s];
 order.push_back({pr,n});
 }
 sort(order.begin(),order.end());
 auto place=[](int n,int inc){for(auto &w:wire[n]){for(int k:w.add)occ[k]+=inc;for(int k:w.vadd)voc[k]+=inc;}};
 set<int> todo;
 for(int iter=-1;iter<=38;iter++){
 soft=iter>=0;
 if(iter>=0)pen=26+iter*17;
 int fails=0;set<int> bad;
 
 for(auto [pr,n]:order){
 auto s=nm[n];auto pp=pads[n];
 bool hard=pr<120 && (power(n)>=3||pairnet(n)||n==vin||n==v5);
 if((iter<0)!=hard||(iter>0&&!todo.count(n)))continue;
 if(soft){place(n,-1);wire[n].clear();}
 int pl=n==g?1:(n==vin||n==v5||n==v12)?2:0;
 for(int k:marks)goal[k]=false;marks.clear();
 if(pl){
 sort(pp.begin(),pp.end(),[](Pad a,Pad b){return (a.r[0]=='U')>(b.r[0]=='U');});
 }
 vector<Pad> con;
 if(!pl){con.push_back(pp[0]);pp.erase(pp.begin());}
 while(pp.size()){
 int ii=0,jj=0;double mn=1e9;
 for(int i=0;i<pp.size();i++)for(int j=0;j<con.size();j++){
 double d=hypot(pp[i].x-con[j].x,pp[i].y-con[j].y);
 if(d<mn){mn=d;ii=i;jj=j;}
 }
 Pad a=pp[ii],b=pl?a:con[jj];pp.erase(pp.begin()+ii);
 if(pl&&a.z==2&&n==g)continue;
 int m=s.back()=='s'?id(s.substr(0,s.size()-1)):n; auto v=findpath(a,b,m,pl,0);
 if(v.empty())v=findpath(a,b,m,pl,1);
 if(v.empty()){if(soft)bad.insert(n);fails++;cerr<<"FAIL "<<s<<" "<<a.r<<"."<<a.p<<" "<<b.r<<"."<<b.p<<" "<<a.x<<","<<a.y<<"\n";}
 else track(v,n,pl);
 if(!pl)con.push_back(a);
 }
 if(soft)place(n,1);
 }
 if(!soft)continue;
 int hits=0;
 for(auto [pr,n]:order)if(wire[n].size()){
 place(n,-1);
 for(auto &w:wire[n]){
 for(int k:w.path)if(occ[k]){bad.insert(n);hist[k]+=32;hits++;}
 for(int k:w.vias)if(voc[k]){bad.insert(n);vhist[k]+=64;hits++;}
 }
 place(n,1);
 }
 cerr<<iter<<" conflicts "<<hits<<" nets "<<bad.size()<<" fails "<<fails<<"\n";
 todo=bad;if(!hits&&!fails)break;
 }
 soft=false;
 for(auto [pr,n]:order){
 for(auto &w:wire[n])for(int k:w.vias)if(via[k]>.20)doVia(k,n);else {
 for(auto ss:tracks)if(ss.n==n&&ss.z==4&&hypot(X(k)*.1-ss.x,Y(k)*.1-ss.y)<.38&&hypot(X(k)*.1-ss.x,Y(k)*.1-ss.y)>.01){
 for(int z=0;z<3;z++)if(find(w.path.begin(),w.path.end(),k+z*A)!=w.path.end())
  {tracks.push_back({n,X(k)*.1,Y(k)*.1,ss.x,ss.y,z,.1});}
 break;
 }
 }
 for(auto &w:wire[n]){
 for(int i=0;i+1<w.path.size();){
 int j=i+1,d=w.path[j]-w.path[i];
 if(abs(d)>=A){i++;continue;}
 while(j+1<w.path.size()&&w.path[j+1]-w.path[j]==d)j++;
 int k=w.path[i],h=w.path[j];
 draw({n,X(k)*.1,Y(k)*.1,X(h)*.1,Y(h)*.1,Z(k),.10});
 i=j;
 }
 }
 }
 for(auto s:tracks)cout<<(nm[s.n].back()=='s'?nm[s.n].substr(0,nm[s.n].size()-1):nm[s.n])<<" "<<s.x<<" "<<s.y<<" "<<s.u<<" "<<s.v<<" "<<s.z<<" "<<s.w<<"\n";
}
