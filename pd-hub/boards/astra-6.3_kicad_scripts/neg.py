s=open('rt1').read()
s=s.replace('int dirs[]','''bool soft=false; int occ[K],voc[A],hist[K],vhist[A],pen=15;
struct Wire{int n;vector<int> path,add,vadd,vias;};
vector<Wire> wire[600];
int dirs[]''')
s=s.replace('if(d<.155)continue;','if(d<.153)continue; if(soft&&d<.15)continue;')
s=s.replace('add(h,k,c+dc);','if(soft)dc+=pen*min(occ[h],2)+hist[h];add(h,k,c+dc);')
s=s.replace('add(h,k,c+(hi','add(h,k,c+(soft?(pen*min(voc[k%A],3)+vhist[k%A]):0)+(hi')
s=s.replace('int best=1e9','int best=1e9').replace('int cc=c+(dv','int cc=c+(soft?(pen*min(voc[k%A],3)+vhist[k%A]):0)+(dv')
s=s.replace('if(pl&&!goal[v.back()]){doVia', '''if(soft){
 Wire w;w.n=n;w.path=v;
 if(pl&&!goal[v.back()])w.vias.push_back(v.back()%A);
 for(int i=1;i<v.size();i++)if(Z(v[i-1])!=Z(v[i]))w.vias.push_back(v[i]%A);
 auto occupy=[&](int k,bool via){
  int r=via?5:3;
  for(int x=-r;x<=r;x++)for(int y=-r;y<=r;y++){
   int d=x*x+y*y;
   int h=k+x+y*W;
   if(d<(via?8:4)){
    if(via)for(int z=0;z<3;z++)w.add.push_back(h%A+z*A);
    else w.add.push_back(h);
   }
   if(d<(via?21:8))w.vadd.push_back(h%A);
  }
 };
 for(int k:v)occupy(k,false);
 for(int k:w.vias)occupy(k,true);
 if(pl){for(int k:w.vias)for(int z=0;z<3;z++)mark(k+z*A);for(int k:v)mark(k);}
 wire[n].push_back(move(w));return;
 }
 if(pl&&!goal[v.back()]){doVia''')
s=s.replace('sort(order.begin(),order.end());','''sort(order.begin(),order.end());
 auto place=[](int n,int inc){for(auto &w:wire[n]){for(int k:w.add)occ[k]+=inc;for(int k:w.vadd)voc[k]+=inc;}};
 set<int> todo;
 for(int iter=-1;iter<=32;iter++){
 soft=iter>=0;
 if(iter>=0)pen=25+iter*12;
 int fails=0;set<int> bad;
 ''')
s=s.replace('auto s=nm[n];auto pp=pads[n];','''auto s=nm[n];auto pp=pads[n];
 bool hard=pr<120 && (power(n)>=3||pairnet(n)||n==vin||n==v5);
 if((iter<0)!=hard||(iter>0&&!todo.count(n)))continue;
 if(soft){place(n,-1);wire[n].clear();}
 ''')
s=s.replace('if(v.empty()){cerr','if(v.empty()){fails++;if(iter<1)cerr')
s=s.replace('if(!pl)con.push_back(a);\n }\n }','''if(!pl)con.push_back(a);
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
 cerr<<iter<<" conflicts "<<hits<<" nets "<<bad.size()<<" fails "<<fails<<"\\n";
 todo=bad;if(!hits)break;
 }
 soft=false;
 for(auto [pr,n]:order){
 for(auto &w:wire[n])for(int k:w.vias)if(via[k]>.27)doVia(k,n);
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
 }''')
s=s.replace('if(v.empty())v=findpath','if(v.empty())v=findpath')
s=s.replace('if(pr<120','if(pr<120')
open('rt.cpp','w').write(s)
