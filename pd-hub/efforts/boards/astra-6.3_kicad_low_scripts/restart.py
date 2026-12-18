s=open('rev/r.cpp').read().replace('#include <iostream>','#include <iostream>\n#include <sstream>').replace('for(iter=0;iter<60;iter++){','''ifstream in("seed");string ln;
 while(getline(in,ln)){istringstream is(ln);string a;is>>a;auto &n=nets[ids[a]];Path path;int p;while(is>>p)path.push_back(p);n.paths.push_back(path);if(path.empty())n.bad++;}
 for(int i:todo)plot(nets[i],1);dirty.clear();
 for(iter=50;iter<180;iter++){''').replace('500:110','1200:180').replace('15+iter*6','600+(iter-50)*25').replace('600+iter*150','10000+iter*220').replace('conflicts++;','''conflicts++;if(p<M){for(int o:off[0])g[p+o].hist+=9;}else{for(int o:off[1])g[p+o].hist+=350;}''').replace('cerr<<iter','if(iter%5==0){for(int k:dirty)cerr<<nets[k].n<<" ";cerr<<endl;}cerr<<iter')
open('end/r.cpp','w').write(s)
