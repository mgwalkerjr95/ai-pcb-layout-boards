#include<cmath>
#include<vector>
#include<map>
#include<sstream>
#include<iostream>
#include<fstream>
#include<set>
using namespace std;
const int W=2000,L=3200000,M=6400000;
using Path=vector<int>;
map<string,vector<Path>> nets;
int occ[M];
int X(int p){return p%W;}int Y(int p){return p%L/W;}
double length(string n){double l=0;set<int>via;for(auto&a:nets[n])for(int i=1;i<a.size();i++){if(a[i]>=M)via.insert(a[i]);else if(a[i-1]<M)l+=hypot(X(a[i])-X(a[i-1]),Y(a[i])-Y(a[i-1]));}return l+via.size()*32;}
void put(int p,int r,int sign){for(int x=-r;x<=r;x++)for(int y=-r;y<=r;y++)if(x*x+y*y<r*r){int u=p+x+y*W;if(u>=0&&u<M)occ[u]+=sign;}}
void stamp(Path&a,int v){for(int p:a)if(p<M)put(p,7,v);else{put(p-M,10,v);put(p-L,10,v);}}
int main(){
 string n,ref,pin,l;double x,y,w,h;int z;
 while(cin>>n>>x>>y>>w>>h>>z>>ref>>pin){
 for(int i=max(0,int(20*x-10*w-5));i<min(2000.,20*x+10*w+6);i++)
 for(int j=max(0,int(20*y-10*h-5));j<min(1600.,20*y+10*h+6);j++)
 for(int k=z<0;k<=abs(z);k++)occ[i+j*W+k*L]++;
 }
 ifstream input("tracks");
 while(getline(input,l)){istringstream s(l);s>>n;int p;Path a;while(s>>p)a.push_back(p);nets[n].push_back(a);stamp(a,1);}
 map<string,vector<string>> groups;
 for(auto&[n,v]:nets)if(n.size()<=5&&n.substr(n.size()-2)=="_P"&&n.substr(0,3)!="LED"){
 string a=n.substr(0,n.size()-2),b=a;if(a.substr(1)=="T0")b=a.substr(0,1)+"TX";if(a=="XRT"||a=="SRT")b=a.substr(0,1)+"RX";groups[b].push_back(a);
 }
 for(auto&[b,v]:groups){
 double delta=0;for(auto k:v)delta+=length(k+"_P")-length(k+"_N");string suf=delta>0?"_N":"_P";double rem=abs(delta);
 for(int rep=0;rep<6&&rem>3;rep++){
 double best=0;Path bestp;Path* bp=nullptr;
 for(auto n:v)for(auto &a:nets[n+suf]){
 stamp(a,-1);
 for(int i=2;i+14<a.size();i++){
 if(a[i]>=M||occ[a[i]])continue;
 int dx=X(a[i])-X(a[i-1]),dy=Y(a[i])-Y(a[i-1]),d=dx+dy*W;
 if(abs(dx)+abs(dy)==0||abs(dx)>1||abs(dy)>1||a[i-1]>=M)continue;
 int j=i;while(j+1<a.size()&&a[j+1]-a[j]==d&&!occ[a[j+1]])j++;
 if(j-i<13)continue;
 for(int side:{-1,1})for(int r=3;r<=min(12,(j-i-6)/2);r++)for(int height=0;height<=29;height++){
 int tx=-dy*side,ty=dx*side,c=tx+ty*W,div=abs(dx)+abs(dy);
 int diag1=(dx+tx)/div+(dy+ty)/div*W,diag2=(dx-tx)/div+(dy-ty)/div*W;
 int span=2*r+max(6,12-2*r);if(i+span>=j)continue;
 double extra=2*(r*(div==1?sqrt(2.)-1:2-sqrt(2.))+height*sqrt(div));
 if(extra>rem+1)break;if(extra<=best)continue;
 Path q;int p=a[i];auto go=[&](int n,int dir){while(n--){p+=dir;if(p<0||p>=M||occ[p]||X(p)<15||Y(p)<15||Y(p)>1584)return false;q.push_back(p);}return true;};
 if(!go(r*div,diag1)||!go(height,c)||!go(r*div,diag1==diag2?d:diag2))continue;
 // replace outer corner with softened turns for deeper offsets
 q.clear();p=a[i];
 if(!go(r*div,diag1)||!go(height,c))continue;
 if(height>0){int t=min(3,r);if(!go(t*div,diag1)||!go(span-2*r-2*t,d)||!go(t*div,diag2))continue;}
 else if(!go(span-2*r,d))continue;
 if(!go(height,-c)||!go(r*div,diag2)||p!=a[i+span])continue;
 if(height>0)extra+=6*(div==1?sqrt(2.)-1:2-sqrt(2.));
 if(extra>rem+1||extra<=best)continue;
 bool valid=true;for(int u=0;u<a.size();u++)if((u<i-7||u>i+span+7)&&a[u]<M&&a[u]/L==a[i]/L)for(int t:q)if(hypot(X(t)-X(a[u]),Y(t)-Y(a[u]))<7)valid=false;
 if(!valid)continue;
 best=extra;bp=&a;bestp=Path(a.begin(),a.begin()+i+1);bestp.insert(bestp.end(),q.begin(),q.end());bestp.insert(bestp.end(),a.begin()+i+span+1,a.end());
 }
 }
 stamp(a,1);
 }
 if(!bp)break;stamp(*bp,-1);*bp=bestp;stamp(*bp,1);rem-=best;
 }
 cerr<<b<<" "<<delta*.05<<" "<<rem*.05<<endl;
 }
 for(auto&[n,v]:nets)for(auto&a:v){cout<<n;for(auto p:a)cout<<" "<<p;cout<<"\n";}
}
