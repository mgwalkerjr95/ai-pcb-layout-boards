#include <vector>
#include <cmath>
#include <queue>
#include <algorithm>
using namespace std;
constexpr int W=1001,H=801,S=W*H;
const int dd[8]={1,W+1,W,W-1,-1,-W-1,-W,-W+1};
struct item{int p,d,g,f;bool operator<(item const&b)const{return f>b.f;}};
extern "C" int route(unsigned char*occ,int a,int b,int di,int df,int *res){
 vector<int> cost(2*S,10000000),prev(2*S,-1);
 priority_queue<item> q;
 auto est=[&](int p){int x=abs(p%W-b%W),y=abs((p%S)/W-(b%S)/W);return 10*max(x,y)+4*min(x,y)+((p/S!=b/S)?600:0);};
 q.push({a,di,0,0});cost[a]=0;
 while(q.size()){
  auto [p,d,g,f]=q.top();q.pop();
  if(cost[p]!=g)continue;
  if(p==b){
   int i=0;while(p>=0){res[i++]=p;p=prev[p];}return i;
  }
  auto push=[&](int u,int j,int w){
    int ng=g+w;if(cost[u]<=ng)return;
    cost[u]=ng;prev[u]=p;q.push({u,j,ng,ng+est(u)});
  };
  int run=0;
  for(int i=p;prev[i]>=0&&i-prev[i]==dd[d]&&run<7;i=prev[i])run++;
  for(int t=-1;t<=1;t++){
    int j=(d+t+8)%8,u=p+dd[j];
    if(t&&run<3&&p!=a)continue;
    if(occ[u]|| (u==b&&abs(j-df)!=0&&abs(j-df)!=1&&abs(j-df)!=7))continue;
    push(u,j,10+4*(j%2)+(t?52:0)+(u==b&&j!=df?50:0));
  }
  if(run>=5&&!occ[2*S+p%S]){
   int u=p<S?p+S:p-S;if(!occ[u])push(u,d,765);
  }
 }
 return 0;
}
