s=open('target.cpp').read().split(' mt19937 rng')[0]
s+='''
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
 for(int id:todo)for(auto &path:nets[id].paths){cout<<nets[id].n;for(int p:path)cout<<" "<<p;cout<<"\\n";}
}
'''
open('forced.cpp','w').write(s)
