// Three-layer (0 L1, 1 L4, 2 L3) negotiated-congestion router (PathFinder style) on a 0.05 mm grid. Input/outputs are plain text; see route_io.py.
// Classes: 0 = signal track, 1 = wide (power stub). Via: one size.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <queue>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <string>
#include <algorithm>
#include <set>
#include <map>
using namespace std;
static const float RES=0.05f; static int W,H; typedef uint16_t u16;
static float TW[2]={0.15f,0.3f},CL=0.135f,VD=0.45f,VH=0.2f,HCL=0.205f,HH=0.255f;
static const int NL=3; static vector<u16> fixT[2][NL],fixV; // [class][layer]
static vector<float> costL[NL]; static vector<float> hist[NL]; static vector<uint8_t> pour[8]; // plane masks
static const int K=3; struct Occ{u16 id[K]={0,0,0};};
static vector<Occ> occT[2][NL],occV;
static inline float segd2(float px,float py,float ax,float ay,float bx,float by){float vx=bx-ax,vy=by-ay,wx=px-ax,wy=py-ay;float L=vx*vx+vy*vy;float t=L>0?(wx*vx+wy*vy)/L:0;t=t<0?0:t>1?1:t;float dx=wx-t*vx,dy=wy-t*vy;return dx*dx+dy*dy;}
template<class Fn> static void rast(const vector<float>&p,float r,Fn f){ int n=p.size()/2; float a=1e9,b=1e9,c=-1e9,d=-1e9; for(int i=0;i<n;i++){a=min(a,p[2*i]);c=max(c,p[2*i]);b=min(b,p[2*i+1]);d=max(d,p[2*i+1]);}
  int i0=max(0,(int)floor((a-r)/RES)),i1=min(W-1,(int)ceil((c+r)/RES)),j0=max(0,(int)floor((b-r)/RES)),j1=min(H-1,(int)ceil((d+r)/RES));
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float x=i*RES,y=j*RES;bool in=false;float m=1e9; for(int k=0,l=n-1;k<n;l=k++){float ax=p[2*k],ay=p[2*k+1],bx=p[2*l],by=p[2*l+1]; if(n>2&&((ay>y)!=(by>y))&&(x<(bx-ax)*(y-ay)/(by-ay)+ax))in=!in; m=min(m,segd2(x,y,ax,ay,bx,by));} if(in||m<r*r-1e-7f) f(j*W+i);} }
static void own(vector<u16>&g,int c,u16 net){ if(g[c]==0)g[c]=net; else if(g[c]!=net)g[c]=65535; }
struct Comp{vector<int> st; bool plane=false;}; // states: layer*W*H+cell
struct Net{string name;int cls=0;int plane=-1;int maxlen=0;vector<Comp> comp; vector<vector<int>> paths; bool ok=true; int ripped=0;};
static vector<Net> nets; static int NC;
static void addo(Occ&o,u16 n){for(int k=0;k<K;k++){if(o.id[k]==n)return; if(!o.id[k]){o.id[k]=n;return;}}}
static void delo(Occ&o,u16 n){for(int k=0;k<K;k++)if(o.id[k]==n){for(int m=k;m<K-1;m++)o.id[m]=o.id[m+1];o.id[K-1]=0;return;}}
static inline int cnt(const Occ&o,u16 n){int c=0;for(int k=0;k<K;k++)if(o.id[k]&&o.id[k]!=n)c++;return c;}
template<class Fn> static void disk(int c,float r,Fn f){int x=c%W,y=c/W,R=(int)ceil(r/RES);float q=(r/RES)*(r/RES)-1e-4f;for(int j=-R;j<=R;j++)for(int i=-R;i<=R;i++)if(i*i+j*j<q){int X=x+i,Y=y+j;if(X>=0&&Y>=0&&X<W&&Y<H)f(Y*W+X);}}
static void mark(int ni,bool add){ Net&n=nets[ni]; u16 id=ni+1; set<int> d[2]; // cells visited
  auto A=[&](Occ&o){add?addo(o,id):delo(o,id);};
  for(auto&p:n.paths)for(size_t i=0;i<p.size();i++){int l=p[i]/NC,c=p[i]%NC; 
    if(i%2==0||i+1==p.size()||p[i+1]/NC!=l) for(int k=0;k<2;k++)disk(c,TW[n.cls]/2+TW[k]/2+CL+0.02f,[&](int q){A(occT[k][l][q]);}), k==0?disk(c,TW[n.cls]/2+VD/2+CL+0.02f,[&](int q){A(occV[q]);}):(void)0;
    if((i+1<p.size()&&p[i+1]/NC!=l)||(p.size()==1)|| (i+1==p.size()&&n.plane>=0&&n.maxlen==-7)) {for(int k=0;k<2;k++)for(int L=0;L<NL;L++)disk(c,VD/2+TW[k]/2+CL,[&](int q){A(occT[k][L][q]);});disk(c,VD+CL,[&](int q){A(occV[q]);});}
  }}
struct Q{float f;int s;bool operator<(const Q&o)const{return f>o.f;}};
static vector<float> g; static vector<int> par; static vector<int> stamp,shut; static vector<uint8_t> goal; static int cur=0;
static const int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
static float VC=22,PEN=1; static const float HI=2.0f,HW=1.2f; // weighted A*: near-shortest paths, much smaller search
static bool viaok(int c,u16 id){return fixV[c]==0||fixV[c]==id;}
// search from set S to goal cells (or to a legal via inside plane mask). returns path
static vector<int> search(Net&n,int ni,const vector<int>&S,const vector<int>&G,int plane,float limit){
  u16 id=ni+1; cur++; priority_queue<Q> q; int x0=1e9,y0=1e9,x1=-1,y1=-1; for(int s:G){goal[s]=1;int c=s%NC;x0=min(x0,c%W);x1=max(x1,c%W);y0=min(y0,c/W);y1=max(y1,c/W);} bool H0=G.empty()||plane>=0;
  auto h=[&](int c){ if(H0)return 0.f; int x=c%W,y=c/W; float a=x<x0?x0-x:x>x1?x-x1:0,b=y<y0?y0-y:y>y1?y-y1:0; return HW*(max(a,b)+0.414f*min(a,b));};
  for(int s:S){g[s]=0;par[s]=-1;stamp[s]=cur;q.push({h(s%NC),s});}
  int end=-1; long it=0;
  while(!q.empty()){Q t=q.top();q.pop();int s=t.s,c=s%NC,l=s/NC; if(stamp[s]!=cur||shut[s]==cur)continue; shut[s]=cur; if(goal[s]&&g[s]>0){end=s;break;} if(limit>0&&g[s]>limit)break; if(++it>30000000)break;
    if(plane>=0&&pour[plane][c]&&viaok(c,id)&&g[s]>=0){ // finish with via here (only if soft-free or paid)
      int k=cnt(occV[c],id); if(k==0){end=s;break;} }
    int x=c%W,y=c/W; int pd=-1; if(par[s]>=0&&par[s]/NC==l){int pc=par[s]%NC;int dx=x-pc%W,dy=y-pc/W;for(int k=0;k<8;k++)if(DX[k]==dx&&DY[k]==dy)pd=k;}
    for(int k=0;k<8;k++){int X=x+DX[k],Y=y+DY[k];if(X<11||Y<11||X>=W-11||Y>=H-11)continue;int C=Y*W+X;u16 f=fixT[n.cls][l][C];if(f&&f!=id)continue; if(pd>=0){int df=abs(k-pd);df=min(df,8-df);if(df>2)continue;}
      float st=(k&1)?1.4142f:1.f; float w=g[s]+st*(1+costL[l][C]+hist[l][C]+PEN*cnt(occT[n.cls][l][C],id))+(pd>=0&&pd!=k?0.35f:0); int T=l*NC+C; if(shut[T]!=cur)if(stamp[T]!=cur||w<g[T]-1e-4f){stamp[T]=cur;g[T]=w;par[T]=s;q.push({w+h(C),T});}}
    if(viaok(c,id))for(int m=0;m<NL;m++)if(m!=l){int T=m*NC+c;u16 f=fixT[n.cls][m][c];if(!f||f==id){float w=g[s]+VC+PEN*6*cnt(occV[c],id);if(shut[T]!=cur)if(stamp[T]!=cur||w<g[T]-1e-4f){stamp[T]=cur;g[T]=w;par[T]=s;q.push({w+h(c),T});}}}
  }
  for(int s:G)goal[s]=0; vector<int> P; for(int s=end;s>=0;s=par[s])P.push_back(s); reverse(P.begin(),P.end()); return P;}
static bool routeNet(int ni){ Net&n=nets[ni]; n.paths.clear(); n.ok=true;
  if(n.plane>=0){ n.maxlen=-7; for(auto&c:n.comp){ if(c.plane)continue; auto P=search(n,ni,c.st,{},n.plane,1e9); if(P.empty()){n.ok=false;continue;} n.paths.push_back(P);} return n.ok; }
  vector<int> left; for(size_t i=1;i<n.comp.size();i++)left.push_back(i); vector<int> S=n.comp[0].st;
  while(!left.empty()){ vector<int> G; for(int i:left)G.insert(G.end(),n.comp[i].st.begin(),n.comp[i].st.end()); auto P=search(n,ni,S,G,-1,0); if(P.empty()){n.ok=false;return false;} n.paths.push_back(P); int e=P.back();
    for(size_t k=0;k<left.size();k++){auto&st=n.comp[left[k]].st; if(find(st.begin(),st.end(),e)!=st.end()){S.insert(S.end(),st.begin(),st.end());left.erase(left.begin()+k);break;}} S.insert(S.end(),P.begin(),P.end()); }
  return true;}
static int conflicts(int ni,set<int>*who=nullptr){Net&n=nets[ni];u16 id=ni+1;int k=0; auto add=[&](Occ&o){for(int m=0;m<K;m++)if(o.id[m]&&o.id[m]!=id&&who)who->insert(o.id[m]-1);};
  for(auto&p:n.paths)for(size_t i=0;i<p.size();i++){int l=p[i]/NC,c=p[i]%NC;int q=cnt(occT[n.cls][l][c],id);if(q){k+=q;add(occT[n.cls][l][c]);hist[l][c]+=HI;} bool v=(i+1<p.size()&&p[i+1]/NC!=l)||(i+1==p.size()&&n.plane>=0)||p.size()==1;if(v){q=cnt(occV[c],id);if(q){k+=q*3;add(occV[c]);hist[l][c]+=HI;}}}
  return k;}
int main(int ac,char**av){ FILE*f=fopen(av[1],"r");char cmd[32],nm[128];float bw,bh; int maxit=ac>3?atoi(av[3]):40; if(fscanf(f,"%f %f",&bw,&bh)!=2)return 1; W=(int)round(bw/RES)+1;H=(int)round(bh/RES)+1;NC=W*H;
  for(int k=0;k<2;k++)for(int l=0;l<NL;l++){fixT[k][l].assign(NC,0);occT[k][l].assign(NC,Occ());} fixV.assign(NC,0);occV.assign(NC,Occ()); for(int l=0;l<NL;l++){costL[l].assign(NC,0);hist[l].assign(NC,0);} for(auto&p:pour)p.assign(NC,0);
  auto poly=[&](int n){vector<float> p(2*n);for(auto&v:p)if(fscanf(f,"%f",&v)!=1)exit(2);return p;};
  while(fscanf(f,"%31s",cmd)==1){ string c=cmd; int net,lay,n; float r,v;
    if(c=="NET"){Net N;fscanf(f,"%127s %d %d",nm,&N.cls,&N.plane);N.name=nm;nets.push_back(N);}
    else if(c=="CU"){ // copper: net(1-based,65535=none) layer(0,1,2=both) radius npts pts
      fscanf(f,"%d %d %f %d",&net,&lay,&r,&n);auto p=poly(n);u16 id=net;for(int l=0;l<NL;l++)if(lay==9||lay==l)for(int k=0;k<2;k++)rast(p,r+TW[k]/2+CL,[&](int q){own(fixT[k][l],q,id);});rast(p,r+VD/2+CL,[&](int q){own(fixV,q,id);});}
    else if(c=="HOLE"){ // net radius x y : no via hole near (any net); tracks of other nets keep hole clearance
      float x,y;fscanf(f,"%d %f %f %f",&net,&r,&x,&y);vector<float>p={x,y};rast(p,r+VH/2+HH,[&](int q){fixV[q]=65535;});for(int l=0;l<NL;l++)for(int k=0;k<2;k++)rast(p,r+HCL+TW[k]/2,[&](int q){own(fixT[k][l],q,net);});}
    else if(c=="NOVIA"){fscanf(f,"%d",&n);auto p=poly(n);rast(p,0.0f,[&](int q){fixV[q]=65535;});}
    else if(c=="NOTRACK"){fscanf(f,"%d %d",&lay,&n);auto p=poly(n);for(int l=0;l<NL;l++)if(lay==9||lay==l)for(int k=0;k<2;k++)rast(p,0.0f,[&](int q){fixT[k][l][q]=65535;});}
    else if(c=="COST"){fscanf(f,"%d %f %d",&lay,&v,&n);auto p=poly(n);for(int l=0;l<NL;l++)if(lay==9||lay==l)rast(p,0.0f,[&](int q){costL[l][q]=max(costL[l][q],v);});}
    else if(c=="POUR"){int k;fscanf(f,"%d %f %d",&k,&r,&n);auto p=poly(n);rast(p,0.0f,[&](int q){pour[k][q]=1;}); }
    else if(c=="COMP"){int pl;fscanf(f,"%d %d %d",&net,&pl,&n);Comp C;C.plane=pl;for(int i=0;i<n;i++){float x,y;fscanf(f,"%d %f %f",&lay,&x,&y);C.st.push_back(lay*NC+(int)round(y/RES)*W+(int)round(x/RES));}nets[net-1].comp.push_back(C);}
  }
  g.assign(NL*NC,0);par.assign(NL*NC,-1);stamp.assign(NL*NC,0);shut.assign(NL*NC,0);goal.assign(NL*NC,0); int N=nets.size(); vector<int> ord(N);for(int i=0;i<N;i++)ord[i]=i;
  auto span=[&](int i){float a=1e9,b=1e9,c=-1,d=-1;for(auto&k:nets[i].comp)for(int s:k.st){int q=s%NC;a=min(a,(float)(q%W));c=max(c,(float)(q%W));b=min(b,(float)(q/W));d=max(d,(float)(q/W));}return nets[i].plane>=0?-1.f:(c-a)+(d-b);};
  vector<float> sp(N);for(int i=0;i<N;i++)sp[i]=span(i);sort(ord.begin(),ord.end(),[&](int a,int b){return sp[a]<sp[b];});
  if(ac>5){ // warm start: load finished tracks as movable, route only what is missing or in conflict
    FILE*q=fopen(av[4],"r"); int ni,m; while(fscanf(q,"%d %d",&ni,&m)==2){vector<int> P;for(int i=0;i<m;i++){int l;float x,y;if(fscanf(q,"%d %f %f",&l,&x,&y)!=3)return 3;P.push_back(l*NC+(int)round(y/RES)*W+(int)round(x/RES));}nets[ni].paths.push_back(P);} fclose(q);
    for(int i=0;i<N;i++){Net&n=nets[i];u16 id=i+1;bool bad=false;set<int> own;for(auto&c:n.comp)for(int s:c.st)own.insert(s%NC); // a changed rule or placement invalidates old tracks
      for(auto&p:n.paths){if(p.size()==1&&!viaok(p[0]%NC,id))bad=true;for(size_t k=1;k+1<p.size();k++){u16 f=fixT[n.cls][p[k]/NC][p[k]%NC];if(f&&f!=id&&!own.count(p[k]%NC))bad=true;}}
      if(bad){printf("DROPPED %s\n",n.name.c_str());n.paths.clear();}} fflush(stdout);
    for(int i=0;i<N;i++)mark(i,true); }
  else if(ac>4){ // smooth mode: av[4] holds finished single-layer runs and single-point vias; pull each run straight without touching anything
    FILE*q=fopen(av[4],"r"); int ni,m; while(fscanf(q,"%d %d",&ni,&m)==2){vector<int> P;for(int i=0;i<m;i++){int l;float x,y;if(fscanf(q,"%d %f %f",&l,&x,&y)!=3)return 3;P.push_back(l*NC+(int)round(y/RES)*W+(int)round(x/RES));}nets[ni].paths.push_back(P);} fclose(q);
    for(int i=0;i<N;i++)mark(i,true); double before=0,after=0;
    auto len=[&](const vector<int>&P){double L=0;for(size_t i=1;i<P.size();i++){int d=abs(P[i]-P[i-1]);L+=(d==1||d==W)?1:1.41421356;}return L;};
    auto turns=[&](const vector<int>&P){int t=0;for(size_t i=2;i<P.size();i++)if(P[i]-P[i-1]!=P[i-1]-P[i-2])t++;return t;};
    for(int round_=0;round_<2;round_++)for(int i:ord){Net&n=nets[i];u16 id=i+1; mark(i,false); map<int,int> ends; for(auto&P:n.paths){if(P.size()==1){for(int l=0;l<NL;l++)ends[l*NC+P[0]%NC]++;}else{ends[P[0]]++;ends[P.back()]++;}} for(auto&c:n.comp)for(int st:c.st)ends[st]++;
      for(auto&P:n.paths){if(P.size()<3)continue; if(!round_)before+=len(P); int l=P[0]/NC; auto cst=[&](int c){return 1+costL[l][c];};
        auto okc=[&](int c){u16 f=fixT[n.cls][l][c];return (!f||f==id)&&cnt(occT[n.cls][l][c],id)==0;};
        vector<int> R={P[0]}; size_t k=0; while(k+1<P.size()){ size_t lim=k+1;while(lim+1<P.size()&&!ends.count(P[lim]))lim++; size_t got=k+1; vector<int> best;
            for(size_t j=lim;j>k+1;j-=max<size_t>(1,(j-k)/12)){ int c0=P[k]%NC,c1=P[j]%NC;int dx=c1%W-c0%W,dy=c1/W-c0/W,sx=(dx>0)-(dx<0),sy=(dy>0)-(dy<0),ax=abs(dx),ay=abs(dy),dg=min(ax,ay),str=max(ax,ay)-dg; float o=0;for(size_t t=k+1;t<=j;t++){int e=abs(P[t]-P[t-1]);o+=((e==1||e==W)?1:1.41421356f)*cst(P[t]%NC);} vector<int> old(P.begin()+k,P.begin()+j+1);
              for(int v=0;v<2;v++){vector<int> Q;int c=c0;bool ok=true;float w=0; auto stepn=[&](int num,int d,float f){for(int t=0;t<num&&ok;t++){c+=d;if(!okc(c)){ok=false;break;}w+=f*cst(c);Q.push_back(l*NC+c);}}; int dd=sy*W+sx,ds=ax>ay?sx:sy*W; if(v==0){stepn(dg,dd,1.41421356f);stepn(str,ds,1);}else{stepn(str,ds,1);stepn(dg,dd,1.41421356f);} if(!ok||w>o*1.02f+0.01f)continue; if((dg?1:0)+(str?1:0)-1>=turns(old)&&w>o-0.01f)continue; best=Q;got=j;break;}
              if(best.size())break;}
            if(best.size()){R.insert(R.end(),best.begin(),best.end());k=got;} else {R.push_back(P[k+1]);k++;}}
        P=R; if(round_)after+=len(P);} mark(i,true);}
    int bad=0;for(int i=0;i<N;i++)bad+=conflicts(i); printf("smooth: length %.1f -> %.1f mm, conflicts %d\n",before*RES,after*RES,bad);
    FILE*o=fopen(av[2],"w");for(int i=0;i<N;i++)for(auto&p:nets[i].paths){fprintf(o,"PATH %d %d",i,(int)p.size());for(int st:p)fprintf(o," %d %.3f %.3f",st/NC,(st%NC%W)*RES,(st%NC/W)*RES);fprintf(o," 0\n");}fclose(o);return 0;}
  PEN=ac>6?atof(av[6]):0.6f; set<int> todo(ord.begin(),ord.end()); int best=1e9; vector<vector<vector<int>>> bp; if(ac>5)for(int i=0;i<N;i++)if(nets[i].paths.size())todo.erase(i);
  for(int it=0;it<maxit;it++){ int fail=0; for(int i:ord)if(todo.count(i)){ if(nets[i].paths.size())mark(i,false); if(!routeNet(i))fail++; mark(i,true);} 
    todo.clear();int tot=0,bad=0; for(int i:ord){set<int> w;int k=conflicts(i,&w);if(k){tot+=k;bad++;todo.insert(i);} else if(!nets[i].ok)todo.insert(i);}
    fprintf(stderr,"iter %d conflicts %d nets %d fail %d pen %.2f\n",it,tot,bad,fail,PEN); int sc=tot+1000*fail; if(sc<best){best=sc;bp.clear();for(auto&n:nets)bp.push_back(n.paths); if(ac>5){ // checkpoint: same format as the warm-start input, plus a conflict map
      string b=av[2];FILE*q=fopen((b+".best").c_str(),"w");for(int i=0;i<N;i++)for(auto&p:nets[i].paths){vector<int> r;auto fl=[&]{if(r.size()<2){r.clear();return;}fprintf(q,"%d %d",i,(int)r.size());for(int s:r)fprintf(q," %d %.3f %.3f",s/NC,(s%NC%W)*RES,(s%NC/W)*RES);fprintf(q,"\n");r.clear();};
        for(size_t k=0;k<p.size();k++){if(r.size()&&p[k]/NC!=r.back()/NC){int c=p[k]%NC;fl();fprintf(q,"%d 1 0 %.3f %.3f\n",i,(c%W)*RES,(c/W)*RES);} else if(k&&r.empty()&&p[k]/NC!=p[k-1]/NC){int c=p[k]%NC;fprintf(q,"%d 1 0 %.3f %.3f\n",i,(c%W)*RES,(c/W)*RES);} r.push_back(p[k]);} fl(); if(p.size()==1||nets[i].plane>=0&&nets[i].maxlen==-7){int c=p.back()%NC;fprintf(q,"%d 1 0 %.3f %.3f\n",i,(c%W)*RES,(c/W)*RES);}}fclose(q);
      q=fopen((b+".hot").c_str(),"w");for(int i=0;i<N;i++)for(auto&p:nets[i].paths)for(int s:p){int l=s/NC,c=s%NC;const Occ&o=occT[nets[i].cls][l][c];for(int m=0;m<K;m++)if(o.id[m]&&o.id[m]!=i+1)fprintf(q,"%d %.2f %.2f %s %s\n",l,(c%W)*RES,(c/W)*RES,nets[i].name.c_str(),nets[o.id[m]-1].name.c_str());}fclose(q);}} if(bad==0)break; PEN=min(PEN*1.2f,10.f);
  }
  FILE*o=fopen(av[2],"w"); for(int i=0;i<N;i++){Net&n=nets[i]; if(!n.ok)printf("FAILED %s\n",n.name.c_str()); set<int> w; if(conflicts(i,&w)){printf("CONFLICT %s with",n.name.c_str());for(int k:w)printf(" %s",nets[k].name.c_str());printf("\n");}
    for(auto&p:n.paths){ fprintf(o,"P %d %d",i,(int)p.size()); for(int s:p)fprintf(o," %d %.2f %.2f",s/NC,(s%NC%W)*RES,(s%NC/W)*RES); fprintf(o," %d\n",n.plane>=0?1:0);} } fclose(o); return 0;}
