s=open('r.cpp').read().replace('#include <iostream>','#include <sstream>\n#include <iostream>').replace('int dirs[]','''int slack[M];
int dirs[]''').replace('nd+=v.hist+(v.occ?600+iter*150:0);','if(v.occ)continue;').replace('nd+=a.hist+(a.occ?30+iter*12:0);','if(a.occ)continue;if(slack[u])nd+=28;').replace('6400000','240000').replace('min(6,abs','min(13,abs').replace('paired?17','paired?15').replace('n.plane?0:680','n.plane?0:820')
s=s[:s.index(' mt19937 rng')]+'''
 ifstream input("tracks");string ln;
 while(getline(input,ln)){istringstream is(ln);string a;is>>a;int k=ids[a];auto &n=nets[k];Path path;int p;while(is>>p)path.push_back(p);n.paths.push_back(path);}
 for(int i:todo)plot(nets[i],1);
 auto len=[](const Net& n){double l=0;set<int>vias;for(auto &a:n.paths)for(int j=1;j<a.size();j++){
 int u=a[j-1],v=a[j];if(v>=M)vias.insert(v);else if(u<M)l+=hypot(X(u)-X(v),Y(u)-Y(v));
 }return l+32*vias.size();};
 mt19937 rng(318);
 for(int iter=0;iter<4;iter++){
 shuffle(todo.begin(),todo.end(),rng);
 for(int i:todo){Net&n=nets[i];if(n.n.size()>5||n.n.substr(0,3)=="LED"||n.n.find('_')==string::npos)continue;
 auto old=n;plot(n,-1);
 fill(slack,slack+M,0);
 for(int k:todo)if(k!=i)for(auto &a:nets[k].paths)for(int p:a)if(p<M){
 for(int x=-7;x<=7;x++)for(int y=-7;y<=7;y++)if(x*x+y*y<51)slack[p+x+W*y]=1;}
 string m=n.n;m.back()=m.back()=='P'?'N':'P';double target=len(nets[ids.at(m)]);
 if(iter%2)reverse(n.pads.begin(),n.pads.end());
 route(n);
 auto score=[&](const Net& v){double l=len(v),q=l+abs(l-target)*3.8;
 for(auto &a:v.paths)for(int p:a)if(p<M)q+=slack[p]*1.1+min(.8,.15*abs(mate[p]-8));return q;};
 if(n.bad||score(n)>=score(old))n=old;
 plot(n,1);
 }
 ofstream out("optimized");
 for(int id:todo)for(auto &path:nets[id].paths){out<<nets[id].n;for(int p:path)out<<" "<<p;out<<"\\n";}
 cerr<<"done "<<iter<<endl;
 }
}
'''
open('opt.cpp','w').write(s)
