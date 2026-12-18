#include<iostream>
#include<vector>
#include<cmath>
#include<string>
#include<sstream>
#include<fstream>
#include<algorithm>
#include<map>
#include<set>
using namespace std;
const int W=2000,L=3200000,M=L*2;
struct C{int id=0;double r=0;};C a[M];
map<string,int> ids;
int id(string n){if(!ids.count(n))ids[n]=ids.size()+1;return ids[n];}
struct Path{string n;vector<int> p;double w;};
int main(int argc,char**argv){
 string n,line,ref,pin;double x,y,w,h;int th;
 while(cin>>n>>x>>y>>w>>h>>th>>ref>>pin){
 for(int i=max(0,int((x-w/2)*20));i<=min(W-1,int(ceil((x+w/2)*20)));i++)
 for(int j=max(0,int((y-h/2)*20));j<=min(1599,int(ceil((y+h/2)*20)));j++)
 for(int z=th<0;z<=abs(th);z++)a[i+j*W+z*L]={id(n),pin=="-"?.12:0.};
 }
 vector<Path> v;ifstream in(argv[1]);
 set<string>power={"VIN24","RAW","V5","SW","PS1","PS2","QS1","QS2","PVO","QVO","PIS","QIS","PREG","QREG","PSRC","QSRC","PBUS","QBUS","AOUT","BOUT","ABUS","BBUS"};
 set<int>vias;
 while(getline(in,line)){istringstream s(line);s>>n;int p;Path t={n,{},power.count(n)?1.2:n=="GND"?.45:n=="V33"||n=="V12"||n.find("SW")!=string::npos?.4:n.find('_')!=string::npos&&n.size()<=5&&n.substr(0,3)!="LED"?.39:.13};
 while(s>>p){t.p.push_back(p);if(p>=M){for(int k:{p-M,p-L})a[k]={id(n),.2};if(vias.insert(p).second)cout<<n<<" "<<p<<" "<<p<<" 0\n";}else if(a[p].r<.05)a[p]={id(n),.05};}
 v.push_back(t);}
 sort(v.begin(),v.end(),[](auto&l,auto&r){return l.w>r.w;});
 for(auto &t:v){
 bool diff=t.w==.39;
 string twin=t.n;twin.back()=twin.back()=='N'?'P':'N';int mate=diff?ids.at(twin):-1;
 int k=id(t.n);auto&p=t.p;
 for(int i=0;i+1<p.size();){
 if(p[i]>=M||p[i+1]>=M){i++;continue;}
 int j=i+1;while(j+1<p.size()&&p[j+1]-p[j]==p[i+1]-p[i]&&j-i<(diff?13:35))j++;
 double r=t.w/2;
 for(int u=i;u<=j;u++){
 int m=p[u],X=m%W,Y=m%L/W;r=min(r,min({X,Y,W-X,1600-Y})*.05-.42);
 double sep=1.5;for(int dx=-28;dx<=28;dx++)for(int dy=-28;dy<=28;dy++){
 int q=m+dx+dy*W;if(q<0||q>=M||m/L!=q/L||!a[q].id||a[q].id==k)continue;
 if(a[q].id==mate)sep=min(sep,.05*sqrt(dx*dx+dy*dy));
 r=min(r,.05*sqrt(dx*dx+dy*dy)-a[q].r-.109);
 }
 if(diff){
 double target=sep<.3?sep-.125:sep<.4?.175+(sep-.3)*.55:sep<.5?.23+(sep-.4)*.45:sep<.64?.275+(sep-.5)*.32:sep<.9?.32+(sep-.64)*.154:sep<1.2?.36+(sep-.9)*.067:.39;
 r=min(r,round(target*100)*.005);
 }
 }
 r=max(.05,floor(200*r+.0001)/200);
 for(int u=i;u<=j;u++)a[p[u]].r=max(a[p[u]].r,r);
 cout<<t.n<<" "<<p[i]<<" "<<p[j]<<" "<<r*2<<"\n";i=j;
 }
 }
}
